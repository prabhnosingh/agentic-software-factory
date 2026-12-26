"""Exercise the entry points offline without starting Docker or calling a model."""

import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from engineering_team import main


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.team_factory = self.enterContext(patch.object(main, "_team"))
        self.team = self.team_factory.return_value
        self.sandbox = Mock()
        self.enterContext(patch.dict(sys.modules, {
            "engineering_team.tools.sandbox_tools": self.sandbox,
        }))

    def test_preview_does_not_start_crew_or_reset_workspace(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main.run(["--dry-run"])
        self.assertEqual(out.getvalue().strip(), main.requirements.strip())
        self.team_factory.assert_not_called()
        self.sandbox.reset_sandbox.assert_not_called()

    def test_plain_run_keeps_the_default_brief(self):
        main.run([])
        self.sandbox.reset_sandbox.assert_called_once_with()
        self.team.kickoff.assert_called_once_with(inputs={"requirements": main.requirements})

    def test_custom_file_replaces_the_default(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "project brief.md"
            path.write_text("Build a reading list.", encoding="utf-8-sig")
            main.run(["--requirements", str(path)])
        self.team.kickoff.assert_called_once_with(inputs={"requirements": "Build a reading list."})

    def test_bad_inputs_leave_workspace_alone(self):
        with TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()):
            path = Path(tmp) / "requirements.md"
            for content in (None, b"  ", b"\xff"):
                if content is not None:
                    path.write_bytes(content)
                with self.assertRaises(SystemExit) as stop:
                    main.run(["--requirements", str(path)])
                self.assertEqual(stop.exception.code, 2)
        self.sandbox.reset_sandbox.assert_not_called()
        self.team_factory.assert_not_called()

    def test_initialization_failure_keeps_existing_work(self):
        self.team_factory.side_effect = RuntimeError("setup failed")
        with self.assertRaises(RuntimeError):
            main.run([])
        self.sandbox.reset_sandbox.assert_not_called()

    def test_training_and_evaluation_receive_the_project_brief(self):
        with patch.object(sys, "argv", ["train", "2", "team.pkl"]):
            main.train()
        with patch.object(sys, "argv", ["test", "1", "evaluation-model"]):
            main.test()
        for method in (self.team.train, self.team.test):
            self.assertEqual(method.call_args.kwargs["inputs"], {"requirements": main.requirements})

    def test_trigger_keeps_payload_and_supplies_required_field(self):
        with patch.object(sys, "argv", ["run_with_trigger", '{"id":7,"requirements":"Build a timer."}']):
            main.run_with_trigger()
        inputs = self.team.kickoff.call_args.kwargs["inputs"]
        self.assertEqual(inputs["requirements"], "Build a timer.")
        self.assertEqual(inputs["crewai_trigger_payload"]["id"], 7)

    def test_trigger_accepts_legacy_payload(self):
        with patch.object(sys, "argv", ["run_with_trigger", '{"id":7}']):
            main.run_with_trigger()
        self.assertEqual(self.team.kickoff.call_args.kwargs["inputs"]["requirements"], main.requirements)
