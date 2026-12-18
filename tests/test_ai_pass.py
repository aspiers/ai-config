import io
import os
import runpy
import select
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "bin/ai-pass"
ARGS = ["Registry token", "Check packages", "sample/item", "--", "consumer", "arg"]
READ = "pass show -- sample/item\n"


class PassTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.log = self.root / "events"
        self.log.touch()
        self.store = self.root / "store"
        (self.store / "sample").mkdir(parents=True)
        (self.store / "sample/item.gpg").touch()
        self.runtime = self.root / "runtime"
        self.runtime.mkdir(mode=0o700)
        # No real tools, desktop session, GPG agent or home directory.
        env = {
            "PATH": str(self.root),
            "HOME": str(self.root),
            "PASSWORD_STORE_DIR": str(self.store),
            "XDG_RUNTIME_DIR": str(self.runtime),
            "PI_SESSION_ID": "session-one",
            "LOG": str(self.log),
        }
        self.enterContext(patch.dict(os.environ, env, clear=True))
        self.main = runpy.run_path(str(SCRIPT))["main"]
        self.ask = Mock(return_value=(True, 0))
        self.enterContext(patch.dict(self.main.__globals__, ask=self.ask))
        self.stub(
            "pass",
            r"""
            echo "pass $*" >> "$LOG"
            [ -z "${PASSWORD_STORE_GPG_OPTS:-}" ] || exit 1
            echo "simulated private diagnostic" >&2
            printf '%s\n' "${FIRST-sample value}" 'other fields'
            exit "${PASS_STATUS:-0}"
            """,
        )
        self.stub(
            "consumer",
            r"""
            echo "consumer $*" >> "$LOG"
            IFS= read -r first && [ "$first" = 'sample value' ] || exit 2
            if IFS= read -r extra; then exit 3; fi
            exit "${CONSUMER_STATUS:-0}"
            """,
        )

    def stub(self, name: str, script: str) -> None:
        path = self.root / name
        path.write_text("#!/bin/sh\n" + script + "\n")
        path.chmod(0o755)

    def invoke(self, args: list[str] = ARGS, **env: str) -> int:
        output = io.StringIO()
        with (
            patch.dict(os.environ, env),
            redirect_stdout(output),
            redirect_stderr(output),
        ):
            try:
                code = self.main(args)
            except SystemExit as exc:
                output.write(str(exc))
                code = 1
        for private in (ARGS[2], "sample value", "other fields", "private diagnostic"):
            self.assertNotIn(private, output.getvalue())
        return code

    def test_one_shot_asks_again_and_preserves_consumer_status(self) -> None:
        self.assertEqual(self.invoke(), 0)
        self.ask.assert_called_once_with(*ARGS[:2], True)
        self.assertEqual(self.invoke(CONSUMER_STATUS="17"), 17)
        self.assertEqual(self.ask.call_count, 2)
        self.assertEqual(self.log.read_text(), (READ + "consumer arg\n") * 2)

    def test_deny_close_or_dialog_error_never_reads(self) -> None:
        self.ask.side_effect = [(False, 0), RuntimeError("no display")]
        self.assertNotEqual(self.invoke(), 0)
        self.assertNotEqual(self.invoke(), 0)
        self.assertEqual(self.log.read_text(), "")

    def test_both_decisions_expire_without_sliding_or_caching_secrets(self) -> None:
        self.ask.side_effect = [(True, 5), (False, 2), (True, 0)]
        now = Mock()
        with patch.dict(self.main.__globals__, now_ns=now):
            for second, allowed in [
                (0, True),
                (299, True),
                (300, False),
                (419, False),
                (420, True),
            ]:
                now.return_value = second * 10**9
                self.assertEqual(self.invoke() == 0, allowed)
                for file in self.runtime.iterdir():
                    self.assertEqual(file.stat().st_mode & 0o777, 0o600)
                    self.assertRegex(file.read_text(), r"^(?:(allow|deny) [0-9]+)?$")
        self.assertEqual(self.ask.call_count, 3)
        self.assertEqual(self.log.read_text(), (READ + "consumer arg\n") * 3)

    def test_remembered_allow_is_specific_to_session_and_request(self) -> None:
        self.ask.return_value = (True, 5)
        self.assertEqual(self.invoke(), 0)
        self.ask.return_value = (False, 0)
        for index in (0, 1, 2, 4, 5):
            changed = ARGS.copy()
            changed[index] += "2"
            self.assertNotEqual(self.invoke(changed), 0)
        self.assertNotEqual(self.invoke(PI_SESSION_ID="session-two"), 0)
        self.assertNotEqual(self.invoke(PASSWORD_STORE_DIR=str(self.root)), 0)
        with patch("os.getcwd", return_value=str(self.root)):
            self.assertNotEqual(self.invoke(), 0)
        self.assertEqual(self.ask.call_count, 9)
        self.assertEqual(self.log.read_text(), READ + "consumer arg\n")

    def test_ambiguous_scope_disables_reuse(self) -> None:
        self.ask.return_value = (True, 5)
        self.assertEqual(self.invoke(), 0)
        self.ask.return_value = (False, 0)
        self.assertNotEqual(self.invoke(PI_SESSION_ID=""), 0)
        self.assertNotEqual(self.invoke(CODEX_THREAD_ID="another"), 0)
        self.runtime.chmod(0o755)
        self.assertNotEqual(self.invoke(), 0)
        for call in self.ask.call_args_list[1:]:
            self.assertEqual(call.args, (*ARGS[:2], False))

    def test_cancelled_read_with_partial_output_or_empty_secret_stops(self) -> None:
        self.assertNotEqual(self.invoke(PASS_STATUS="2"), 0)
        self.assertNotEqual(self.invoke(FIRST=""), 0)
        self.assertEqual(self.log.read_text(), READ * 2)

    def test_rejects_unsafe_labels_and_non_entries(self) -> None:
        for label in ("", "  ", ARGS[2], "bad\nlabel"):
            self.assertNotEqual(self.invoke([label, *ARGS[1:]]), 0)
        for entry in ("", "/", "../item", "sample/"):
            self.assertNotEqual(self.invoke([*ARGS[:2], entry, *ARGS[3:]]), 0)
        self.ask.assert_not_called()
        self.assertNotEqual(self.invoke([*ARGS[:4], "missing-command"]), 0)
        self.assertNotEqual(self.invoke([*ARGS[:2], "sample", *ARGS[3:]]), 0)
        self.assertEqual(self.log.read_text(), "")


@unittest.skipUnless(shutil.which("Xvfb"), "needs an isolated virtual display")
class DialogTests(unittest.TestCase):
    def setUp(self) -> None:
        home = self.enterContext(tempfile.TemporaryDirectory())
        display = self.enterContext(
            subprocess.Popen(
                ["Xvfb", "-displayfd", "1", "-nolisten", "tcp"],
                stdout=subprocess.PIPE,
                env={"HOME": home},
            )
        )
        self.addCleanup(display.terminate)
        assert display.stdout is not None
        self.assertTrue(select.select([display.stdout], [], [], 5)[0])
        number = int(display.stdout.readline())
        self.env = {
            "HOME": home,
            "DISPLAY": f":{number}",
            "GDK_BACKEND": "x11",
            "GSK_RENDERER": "cairo",
            "GTK_A11Y": "none",
        }

    @unittest.skipUnless(shutil.which("xdotool"), "needs X11 keyboard support")
    def test_shortcuts_on_virtual_display(self) -> None:
        for keys, expected in [
            (["alt+a"], "(True, 0)"),
            (["alt+r", "alt+m", "alt+a"], "(True, 5)"),
            (["alt+r", "alt+m", "7", "alt+d"], "(False, 7)"),
            (["alt+r", "alt+m", "Up", "alt+d"], "(False, 6)"),
            (["alt+r", "alt+m", "Down", "alt+d"], "(False, 4)"),
            (["alt+r", "alt+m", "1", "Down", "alt+d"], "(False, 1)"),
            (["alt+r", "alt+m", "Escape"], "(False, 0)"),
        ]:
            dialog = self.enterContext(
                subprocess.Popen(
                    [sys.executable, __file__, "--virtual-keyboard"],
                    env=self.env,
                    stdout=subprocess.PIPE,
                    text=True,
                )
            )
            self.addCleanup(dialog.terminate)
            subprocess.run(
                [
                    "xdotool",
                    "search",
                    "--sync",
                    "--onlyvisible",
                    "--name",
                    "^Permission to read from pass$",
                    "windowfocus",
                    "key",
                    *keys,
                ],
                env=self.env,
                check=True,
                timeout=5,
            )
            output, _ = dialog.communicate(timeout=4)
            self.assertEqual(output.strip(), expected)

    def test_modal_buttons_duration_and_close(self) -> None:
        # GTK keeps a process-wide display, so isolate it from the test runner.
        subprocess.run(
            [sys.executable, __file__, "--virtual-display"],
            env=self.env,
            check=True,
            timeout=10,
        )

    def check_dialog(self) -> None:
        from importlib import import_module

        import gi

        gi.require_version("Gtk", "4.0")
        GLib = import_module("gi.repository.GLib")
        Gtk = import_module("gi.repository.Gtk")

        def respond(action: str, minutes: str | None) -> None:
            (window,) = Gtk.Window.list_toplevels()
            self.assertTrue(window.get_modal())
            panel = window.get_child()
            labels = [w.get_text() for w in panel if isinstance(w, Gtk.Label)]
            self.assertIn("Use Registry token?", labels)
            self.assertIn("Purpose: Check packages", labels)
            actions = panel.get_last_child()
            buttons = {
                button.get_label().split()[0].lstrip("_"): button for button in actions
            }
            self.assertIn("Alt+D", buttons["Deny"].get_label())
            self.assertIn("Alt+A", buttons["Allow"].get_label())
            self.assertEqual(window.get_focus(), buttons["Deny"])
            self.assertGreaterEqual(actions.get_height(), 40)
            if action == "close":
                window.close()
                return
            check, unit, entry = next(w for w in panel if isinstance(w, Gtk.Box))
            self.assertIn("Alt+R", check.get_label())
            self.assertIn("Alt+M", unit.get_text())
            self.assertEqual(unit.get_mnemonic_widget(), entry)
            self.assertEqual(entry.get_text(), "5")
            self.assertFalse(check.get_active())
            button = buttons[action]
            if minutes:
                check.set_active(True)
                entry.set_text("0")
                button.emit("clicked")
                self.assertIn("positive", actions.get_prev_sibling().get_text())
                entry.set_text(minutes)
            button.emit("clicked")

        ask = runpy.run_path(str(SCRIPT))["ask"]
        for action, minutes, expected in [
            ("Allow", None, (True, 0)),
            ("Allow", "5", (True, 5)),
            ("Deny", "3", (False, 3)),
            ("close", None, (False, 0)),
        ]:
            GLib.timeout_add(150, respond, action, minutes)
            self.assertEqual(ask(*ARGS[:2], action != "close"), expected)


if __name__ == "__main__":
    if sys.argv[1:] == ["--virtual-keyboard"]:
        print(runpy.run_path(str(SCRIPT))["ask"](*ARGS[:2], True))
    elif sys.argv[1:] == ["--virtual-display"]:
        DialogTests().check_dialog()
    else:
        unittest.main()
