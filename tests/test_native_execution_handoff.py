import json
import tempfile
import unittest
from pathlib import Path

from srt1_platform.native_execution_runtime import (
    NativeExecutionBoundaryError,
    NativeExecutionPackage,
    SRT1NativeExecutionRuntime,
)
from srt1_platform.workcell import WorkCellRegistry


class NativeExecutionHandoffTests(unittest.TestCase):
    def _runtime_package(self, repo: str, registry: WorkCellRegistry) -> NativeExecutionPackage:
        Path(repo, "app.py").write_text("value = 1\n", encoding="utf-8")
        execution = registry.activate_execution(
            queue_seed_id="seed_handoff",
            objective="Update the bounded application file",
            manifest={
                "file_manifest": [{"file_path": "app.py"}],
                "integrity": {"manifest_hash": "manifest-handoff"},
            },
        )
        current = registry.get_execution_for_seed("seed_handoff")
        return NativeExecutionPackage(
            queue_seed_id="seed_handoff",
            objective=current["objective"],
            repo_path=repo,
            workcell_package_path=execution.package_path,
            allowed_paths=current["workspace"]["allowed_paths"] or ["app.py"],
            restricted_paths=current["workspace"]["restricted_paths"],
            verification_commands=["python -m unittest"],
            acceptance_criteria=["The bounded change has verification evidence."],
        )

    def test_local_handoff_writes_contract_and_records_workcell_activity(self):
        with tempfile.TemporaryDirectory() as repo:
            registry = WorkCellRegistry(repo_path=repo)
            runtime = SRT1NativeExecutionRuntime(
                repo,
                activity_recorder=registry.record_execution_event,
            )
            package = self._runtime_package(repo, registry)

            execution_id = runtime.create_execution(package)
            handoff = runtime.handoff(execution_id)

            execution_dir = Path(handoff["execution_directory"])
            self.assertEqual(handoff["protocol_version"], 1)
            self.assertTrue((execution_dir / "request.json").is_file())
            self.assertTrue((execution_dir / "state.json").is_file())
            self.assertTrue((execution_dir / "handoff.json").is_file())
            self.assertTrue((execution_dir / "result.template.json").is_file())
            self.assertTrue((execution_dir / "runner.md").is_file())
            self.assertEqual(
                handoff["workcell_package_path"],
                str(Path(package.workcell_package_path).resolve()),
            )

            current = registry.get_execution_for_seed("seed_handoff")
            event_types = [event["event_type"] for event in current["activity_events"]]
            self.assertIn("native_execution.handoff_created", event_types)

    def test_local_runner_result_is_validated_and_projected_once(self):
        with tempfile.TemporaryDirectory() as repo:
            registry = WorkCellRegistry(repo_path=repo)
            runtime = SRT1NativeExecutionRuntime(
                repo,
                activity_recorder=registry.record_execution_event,
            )
            package = self._runtime_package(repo, registry)
            execution_id = runtime.create_execution(package)
            runtime.start(execution_id)
            result_path = Path(runtime.handoff(execution_id)["result_path"])
            result_path.write_text(json.dumps({
                "execution_id": execution_id,
                "queue_seed_id": "seed_handoff",
                "status": "completed",
                "summary": "Updated the bounded file.",
                "files_changed": ["app.py"],
                "tests_run": [{"command": "python -m unittest", "status": "passed"}],
                "verification_evidence": [{"type": "test", "status": "passed"}],
                "proposed_changes": [{"file_path": "app.py", "action": "modify"}],
            }), encoding="utf-8")

            first = runtime.collect_result(execution_id)
            second = runtime.collect_result(execution_id)

            self.assertEqual(first.status, "completed")
            self.assertEqual(second.status, "completed")
            current = registry.get_execution_for_seed("seed_handoff")
            events = [
                event for event in current["activity_events"]
                if event["event_type"] == "native_execution.result_received"
            ]
            self.assertEqual(len(events), 1)
            self.assertEqual(current["status"], "awaiting_review")
            self.assertEqual(events[0]["metadata"]["files_changed"], ["app.py"])

    def test_handoff_rejects_incomplete_workcell_package(self):
        with tempfile.TemporaryDirectory() as repo:
            registry = WorkCellRegistry(repo_path=repo)
            runtime = SRT1NativeExecutionRuntime(repo)
            package = self._runtime_package(repo, registry)
            Path(package.workcell_package_path, "filecells.json").unlink()

            with self.assertRaises(NativeExecutionBoundaryError):
                runtime.create_execution(package)


if __name__ == "__main__":
    unittest.main()
