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
            self.assertEqual(run_bar(), home / ".config/waybar/config.json")
            base = home / ".config/waybar/config.json"
            base.parent.mkdir(parents=True)
            base.write_text(json.dumps({"modules-left": ["clock", "sway/workspaces", "tray"]}))
            rules = home / ".local/state/sway/workspace-outputs.conf"
            rules.parent.mkdir(parents=True)
            rules.write_text('workspace "10" output "DP-7"\nworkspace "2" output "DP-7"\n')
            assigned, fallback = json.loads(run_bar().read_text())
            self.assertEqual(assigned["modules-left"], [
                "clock", "custom/workspace#2", "custom/workspace#10", "tray",
            ])
            self.assertEqual(assigned["output"], "DP-7")
            self.assertEqual(fallback["output"], ["!DP-7", "*"])
