import importlib.machinery
import importlib.util
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch


source = Path(__file__).resolve().parents[1] / "private_dot_local/libexec/aerospace/executable_workspace-session"
loader = importlib.machinery.SourceFileLoader("workspace_session", str(source))
spec = importlib.util.spec_from_loader(loader.name, loader)
session = importlib.util.module_from_spec(spec)
loader.exec_module(session)
Window = session.Window


def moves(saved, current, placed=()):
    return sorted((window.id, workspace) for _, window, workspace
                  in session.match_windows(saved, current, placed) if window.workspace != workspace)


def finished_progress(state, launch="launch"):
    (state / "restore.json").write_text(session.json.dumps({"launch": launch, "finished": True, "placed": []}))


class AeroSpaceSessionTests(unittest.TestCase):
    def test_matches_reopened_code_projects_by_title(self):
        saved = [
            Window(11, 100, "com.microsoft.VSCode", "old.py — alpha", "2"),
            Window(12, 100, "com.microsoft.VSCode", "README — beta", "3"),
        ]
        current = [
            Window(81, 200, "com.microsoft.VSCode", "README — beta", "1"),
            Window(82, 200, "com.microsoft.VSCode", "old.py — alpha", "1"),
        ]
        self.assertEqual(moves(saved, current), [(81, "3"), (82, "2")])

    def test_login_can_collect_all_windows_on_workspace_ten(self):
        saved = [
            Window(11, 100, "terminal", "Shell", "1"),
            Window(12, 101, "editor", "Project", "2"),
            Window(13, 102, "chat", "Channel", "10"),
        ]
        current = [
            Window(81, 200, "terminal", "Shell", "10"),
            Window(82, 201, "editor", "Project", "10"),
            Window(83, 202, "chat", "Channel", "10"),
            Window(84, 203, "music", "Player", "10"),
        ]
        self.assertEqual(moves(saved, current), [(81, "1"), (82, "2")])

    def test_profile_suffix_does_not_match_unrelated_code_projects(self):
        saved = [Window(11, 100, "com.microsoft.VSCode", "alpha — Work Profile", "2")]
        current = [Window(81, 200, "com.microsoft.VSCode", "beta — Work Profile", "1")]
        self.assertEqual(moves(saved, current), [])

    def test_matches_sole_window_of_an_app_despite_a_new_title(self):
        saved = [Window(11, 100, "music", "Artist - Song", "9")]
        current = [Window(81, 200, "music", "Music Premium", "1")]
        self.assertEqual(moves(saved, current), [(81, "9")])

    def test_ambiguous_windows_follow_their_app_to_its_only_saved_workspace(self):
        saved = [
            Window(11, 100, "browser", "Inbox", "7"),
            Window(12, 100, "browser", "Inbox", "7"),
        ]
        current = [
            Window(81, 200, "browser", "Who's using Chrome?", "1"),
            Window(82, 200, "browser", "Loading", "10"),
            Window(83, 200, "browser", "Calendar", "7"),
        ]
        self.assertEqual(moves(saved, current), [(81, "7"), (82, "7")])

    def test_ambiguous_windows_stay_when_their_app_used_several_workspaces(self):
        saved = [
            Window(11, 100, "browser", "New tab", "2"),
            Window(12, 100, "browser", "New tab", "7"),
        ]
        current = [
            Window(81, 200, "browser", "New tab", "1"),
            Window(82, 200, "browser", "New tab", "1"),
        ]
        self.assertEqual(moves(saved, current), [])

    def test_windows_on_any_workspace_are_restored(self):
        saved = [Window(11, 100, "terminal", "build", "1"), Window(12, 101, "chat", "DM", "10")]
        current = [Window(81, 200, "terminal", "build", "10"), Window(82, 201, "chat", "DM", "10")]
        self.assertEqual(moves(saved, current), [(81, "1")])

    def test_placed_windows_are_not_moved_again(self):
        saved = [Window(11, 100, "mail", "Mail", "4"), Window(12, 101, "notes", "Notes", "6")]
        current = [Window(81, 200, "mail", "Mail", "1")]
        placed = {(saved_id, window.id) for saved_id, window, _ in session.match_windows(saved, current)}
        self.assertEqual(placed, {(11, 81)})
        # The person moved mail elsewhere; notes reopened since the previous run.
        current = [Window(81, 200, "mail", "Mail", "3"), Window(82, 201, "notes", "Notes", "1")]
        self.assertEqual(moves(saved, current, placed), [(82, "6")])

    def test_run_restores_as_windows_reopen_then_resumes_saving(self):
        saved = [Window(11, 100, "mail", "Mail", "4"), Window(12, 101, "notes", "Notes", "6")]
        with tempfile.TemporaryDirectory() as root:
            state = Path(root)
            snapshot = state / "workspaces.json"
            session.write_snapshot(snapshot, saved)
            with patch.object(session, "aerospace") as command:
                with patch.object(session, "read_windows", return_value=[]):
                    session.run(state, "launch", 1)
                command.assert_not_called()
                with patch.object(session, "read_windows", return_value=[Window(81, 200, "mail", "Mail", "1")]):
                    session.run(state, "launch", 4)
                command.assert_called_once_with("move-node-to-workspace", "--window-id", "81", "--", "4")
                command.reset_mock()
                later = [Window(81, 200, "mail", "Mail", "3"), Window(82, 201, "notes", "Notes", "1")]
                with patch.object(session, "read_windows", return_value=later):
                    session.run(state, "launch", session.RESTORE_SECONDS)
                command.assert_called_once_with("move-node-to-workspace", "--window-id", "82", "--", "6")
            self.assertEqual(session.read_snapshot(snapshot), saved, "no saving while restoring")
            final = [Window(81, 200, "mail", "Mail", "3"), Window(82, 201, "notes", "Notes", "6")]
            with patch.object(session, "read_windows", return_value=final), \
                 patch.object(session, "aerospace") as command:
                session.run(state, "launch", session.RESTORE_SECONDS + 3)
                command.assert_not_called()
            self.assertEqual(session.read_snapshot(snapshot), final)

    def test_new_launch_ignores_progress_from_an_earlier_launch(self):
        saved = [Window(11, 100, "mail", "Mail", "4")]
        with tempfile.TemporaryDirectory() as root:
            state = Path(root)
            session.write_snapshot(state / "workspaces.json", saved)
            finished_progress(state, "earlier")
            with patch.object(session, "read_windows", return_value=[Window(81, 200, "mail", "Mail", "1")]), \
                 patch.object(session, "aerospace") as command:
                session.run(state, "launch", 5)
                command.assert_called_once_with("move-node-to-workspace", "--window-id", "81", "--", "4")
            self.assertEqual(session.read_snapshot(state / "workspaces.json"), saved)

    def test_invalid_snapshot_shapes_are_ignored(self):
        valid = Window(11, 100, "mail", "Mail", "2").to_row()
        invalid = [
            None, {"version": 1}, [None], [{}],
            [dict(valid, workspace=2)], [dict(valid, **{"window-id": True})], [valid, valid],
        ]
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "workspaces.json"
            for value in invalid:
                with self.subTest(value=value):
                    path.write_text(session.json.dumps(value))
                    self.assertIsNone(session.read_snapshot(path))

    def test_same_launch_clears_snapshot_when_all_windows_close(self):
        with tempfile.TemporaryDirectory() as root:
            state = Path(root)
            path = state / "workspaces.json"
            saved = [Window(11, 100, "mail", "Mail", "2")]
            session.write_snapshot(path, saved)
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(session.read_snapshot(path), saved)
            finished_progress(state)
            with patch.object(session, "read_windows", return_value=[]), \
                 patch.object(session, "restore") as restore:
                session.run(state, "launch", 0)
                restore.assert_not_called()
            self.assertEqual(path.read_text(), "[]")

    def test_failed_aerospace_query_keeps_snapshot(self):
        with tempfile.TemporaryDirectory() as root:
            state = Path(root)
            path = state / "workspaces.json"
            saved = [Window(11, 100, "mail", "Mail", "2")]
            session.write_snapshot(path, saved)
            finished_progress(state)
            with patch.object(session, "read_windows", side_effect=ValueError):
                with self.assertRaises(ValueError):
                    session.run(state, "launch", 0)
            self.assertEqual(session.read_snapshot(path), saved)

    def test_live_windows_that_are_still_opening_are_skipped(self):
        ready = Window(11, 100, "mail", "Mail", "2").to_row()
        opening = [dict(ready, **{"window-id": 12, "workspace": ""}),
                   dict(ready, **{"window-id": 13, "app-bundle-id": None})]
        with patch.object(session, "aerospace", return_value=session.json.dumps([ready, *opening])):
            self.assertEqual(session.read_windows(), [Window(11, 100, "mail", "Mail", "2")])

    def test_launch_identity_includes_start_time(self):
        started = time.strftime("%a %b %d %H:%M:%S %Y", time.localtime(time.time() - 45))
        with patch.object(session.subprocess, "check_output", return_value=started + "\n"):
            launch, age = session.read_launch(321)
        self.assertEqual(launch, "321 " + started)
        self.assertGreaterEqual(age, 44)
        self.assertLess(age, 60)


if __name__ == "__main__":
    unittest.main()
