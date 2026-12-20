from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugins" / "fde" / "hooks"))

import session_start  # noqa: E402


class SessionStartTests(unittest.TestCase):
    def test_cursor_adapter_emits_additional_context_json(self) -> None:
        for host_environment in (
            {"FDE_HOOK_HOST": "cursor"},
            {"CURSOR_VERSION": "3.17.21"},
        ):
            with self.subTest(host_environment=host_environment):
                with tempfile.TemporaryDirectory() as raw:
                    spec = Path(raw) / "001-example"
                    spec.mkdir()
                    (spec / "PLAN.md").write_text(
                        "- [x] **T1** First outcome\n- [ ] **T2** Next outcome\n",
                        encoding="utf-8",
                    )
                    output = io.StringIO()

                    with (
                        patch.object(
                            session_start, "store_dir", return_value=Path(raw)
                        ),
                        patch.object(
                            session_start, "active_spec_dirs", return_value=[spec]
                        ),
                        patch.dict(os.environ, host_environment, clear=True),
                        redirect_stdout(output),
                    ):
                        self.assertEqual(session_start.main(), 0)

                    payload = json.loads(output.getvalue())
                    self.assertIn(
                        "Active spec: 001-example", payload["additional_context"]
                    )
                    self.assertIn(
                        "Next task: **T2** Next outcome",
                        payload["additional_context"],
                    )

    def test_claude_adapter_emits_plain_text(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            spec = Path(raw) / "001-example"
            spec.mkdir()
            (spec / "PLAN.md").write_text(
                "- [ ] **T1** Next outcome\n", encoding="utf-8"
            )
            output = io.StringIO()

            with (
                patch.object(session_start, "store_dir", return_value=Path(raw)),
                patch.object(session_start, "active_spec_dirs", return_value=[spec]),
                patch.dict(os.environ, {}, clear=True),
                redirect_stdout(output),
            ):
                self.assertEqual(session_start.main(), 0)

            self.assertTrue(output.getvalue().startswith("Active spec: 001-example"))

    def test_grok_adapter_emits_system_message_json(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            spec = Path(raw) / "001-example"
            spec.mkdir()
            (spec / "PLAN.md").write_text(
                "- [x] **T1** First outcome\n- [ ] **T2** Next outcome\n",
                encoding="utf-8",
            )
            output = io.StringIO()

            with (
                patch.object(session_start, "store_dir", return_value=Path(raw)),
                patch.object(session_start, "active_spec_dirs", return_value=[spec]),
                patch.dict(
                    os.environ,
                    {
                        "GROK_HOOK_EVENT": "session_start",
                        "CURSOR_VERSION": "1.0.0",
                    },
                    clear=True,
                ),
                redirect_stdout(output),
            ):
                self.assertEqual(session_start.main(), 0)

            payload = json.loads(output.getvalue())
            self.assertIn("Active spec: 001-example", payload["systemMessage"])
            self.assertIn("Next task: **T2** Next outcome", payload["systemMessage"])
            self.assertNotIn("additional_context", payload)

    def test_grok_workspace_root_selects_the_session_repo(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repo = root / "repo"
            other = root / "other"
            store = root / "store"
            repo.mkdir()
            other.mkdir()
            self._git(repo, "init")
            self._git(repo, "remote", "add", "origin", "https://example.com/acme/app.git")
            self._git(other, "init")
            self._git(
                other, "remote", "add", "origin", "https://example.com/acme/other.git"
            )

            env = os.environ.copy()
            env["DEV_WORKFLOW_HOME"] = str(store)
            env["GROK_WORKSPACE_ROOT"] = str(repo)
            env["GROK_HOOK_EVENT"] = "session_start"
            env.pop("CURSOR_PROJECT_DIR", None)
            env.pop("CLAUDE_PROJECT_DIR", None)

            spec_dir = store / "specs" / "example.com__acme__app" / "001-example"
            spec_dir.mkdir(parents=True)
            (spec_dir / "SPEC.md").write_text("status: active\n", encoding="utf-8")
            (spec_dir / "PLAN.md").write_text(
                "- [ ] **T1** Next outcome\n", encoding="utf-8"
            )

            result = subprocess.run(
                [sys.executable, str(ROOT / "plugins" / "fde" / "hooks" / "session_start.py")],
                cwd=other,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertIn("Active spec: 001-example", payload["systemMessage"])

    @staticmethod
    def _git(repo: Path, *args: str) -> None:
        subprocess.run(
            ["git", *args],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        )


if __name__ == "__main__":
    unittest.main()
