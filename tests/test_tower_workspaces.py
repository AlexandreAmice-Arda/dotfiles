import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TowerWorkspaceTests(unittest.TestCase):
    def test_button_counts_windows_and_escapes_application_labels(self):
        source = ROOT / "private_dot_local/libexec/waybar/executable_workspace-indicator"
        indicator = runpy.run_path(str(source))["indicator"]
        self.assertEqual(indicator(4, [], "empty")["text"], "4")
        label = indicator(4, ["A&B", "A&B"], "visible")["text"]
        self.assertTrue(label.startswith("4 A&amp;B\n"))
        self.assertEqual(label.count("●"), 2)
        label = indicator(4, ["Editor", "Chrome"], "focused")["text"]
        self.assertTrue(label.startswith("4\n"))
        self.assertEqual(label.count("●"), 2)

    def test_bar_config_reads_sways_connector_assignments(self):
        source = ROOT / "private_dot_local/libexec/waybar/executable_workspace-bar-config"
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            def run_bar():
                return Path(subprocess.check_output(
                    [sys.executable, source], text=True,
                    env={**os.environ, "HOME": tmp, "XDG_RUNTIME_DIR": tmp},
                ).strip())
            helper = home / ".local/bin/display-layouts"
            helper.parent.mkdir(parents=True)
            helper.write_text('#!/bin/sh\n[ "$1" = workspace-outputs ] && echo "{}"\n')
            helper.chmod(0o755)
            self.assertEqual(run_bar(), home / ".config/waybar/config.json")
            for failure in ("exit 1", "echo invalid-json", "echo '[]'"):
                with self.subTest(failure=failure):
                    helper.write_text("#!/bin/sh\n" + failure + "\n")
                    self.assertEqual(run_bar(), home / ".config/waybar/config.json")
            base = home / ".config/waybar/config.json"
            base.parent.mkdir(parents=True)
            base.write_text(json.dumps({"modules-left": ["clock", "sway/workspaces", "tray"]}))
            helper.write_text("""#!/bin/sh
echo '{"10":"DP-7","2":"DP-7"}'
""")
            assigned, fallback = json.loads(run_bar().read_text())
            self.assertEqual(assigned["modules-left"], [
                "clock", "custom/workspace#2", "custom/workspace#10", "tray",
            ])
            self.assertEqual(assigned["output"], "DP-7")
            self.assertEqual(fallback["output"], ["!DP-7", "*"])

    def test_first_apply_without_swaylock_uses_gtklock_before_suspend(self):
        source = ROOT / "private_dot_local/bin/executable_lock-desktop.tmpl"
        rendered = subprocess.check_output(
            ["chezmoi", "--source", str(ROOT), "--override-data",
             '{"chezmoi":{"hostname":"duodrone-ThinkStation-P3-Tower-Gen-2"}}', "execute-template"],
            input=source.read_text(), text=True,
        )
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            bin_dir = home / ".local/bin"
            bin_dir.mkdir(parents=True)
            scripts = {
                "id": "echo 1000",
                "pgrep": 'test -f "$HOME/locked"',
                "gtklock": 'test "$1" = --daemonize && test "$GTK_OK" = yes && touch "$HOME/locked"',
                "touch": 'exec /usr/bin/touch "$@"',
                "systemctl": 'test "$1" = suspend && test -f "$HOME/locked" && touch "$HOME/suspended"',
                "sleep": "exit 0",
            }
            for name, body in scripts.items():
                path = bin_dir / name
                path.write_text("#!/bin/sh\n" + body + "\n")
                path.chmod(0o755)
            locker = bin_dir / "lock-desktop"
            locker.write_text(rendered)
            locker.chmod(0o755)
            command = ["/bin/bash", ROOT / "private_dot_local/bin/executable_session-action", "suspend"]
            env = dict(os.environ, HOME=tmp, PATH=str(bin_dir))
            failed = subprocess.run(command, env=dict(env, GTK_OK="no"))
            self.assertNotEqual(failed.returncode, 0)
            self.assertFalse((home / "suspended").exists())
            subprocess.run(command, env=dict(env, GTK_OK="yes"), check=True)
            self.assertTrue((home / "suspended").exists())

    def test_dell_and_bluetooth_handoff_order_and_failures(self):
        script = ROOT / "private_dot_config/sway/scripts/executable_switch-to-macbook"
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            log = home / "commands"
            env = dict(os.environ, PATH=tmp, HOME=tmp)
            for name in ("ddcutil", "solaar", "notify-send"):
                path = home / name
                path.write_text(f'#!/bin/sh\nprintf "%s|" {name} "$@" >> "$HOME/commands"\n'
                                f'echo >> "$HOME/commands"\n[ "$FAIL" != {name} ]\n')
                path.chmod(0o755)
            for fail in ("", "ddcutil", "solaar"):
                log.write_text("")
                result = subprocess.run(["/bin/sh", script], env=dict(env, FAIL=fail))
                lines = log.read_text().splitlines()
                self.assertEqual(lines[0], "ddcutil|--model=DELL U3824DW|--noverify|setvcp|60|0x1b|")
                self.assertEqual(result.returncode == 0, fail == "")
                if fail == "ddcutil":
                    self.assertEqual(len(lines), 1)
                else:
                    self.assertEqual(lines[1], "solaar|config|MX Master 4|change-host|2|")
                    if fail == "solaar":
                        self.assertTrue(lines[2].startswith("notify-send|"))
