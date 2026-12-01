import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from srt1_code_indexer.engine import SRT1Engine
from srt1_platform.forge_activation import ForgeProjectActivator
from srt1_platform.workcell import WorkCellRegistry


def activate_forge(project: Path) -> None:
    (project / ".srt1" / "foundry").mkdir(parents=True)
    (project / ".srt1" / "project_brief.json").write_text(
        json.dumps({"idea": "Build governed software."}), encoding="utf-8"
    )
    (project / ".srt1" / "foundry" / "forge_specification.draft.json").write_text(
        json.dumps({
            "status": "draft", "owner_approved": False, "requires_owner_approval": True,
            "capabilities": [{
                "id": "C1", "statement": "The governed feature works.",
                "required": True, "origin": "founder_brief",
            }],
        }), encoding="utf-8"
    )
    with patch.dict(os.environ, {"FORGE_OWNER_KEY": "22" * 32}, clear=False):
        ForgeProjectActivator(Path(".forge/forge.py")).activate(project)


class TestForgeAgentEnforcement(unittest.TestCase):
    def write_authority_fixture(self, project: Path, strict: bool, signed: bool) -> WorkCellRegistry:
        forge_dir = project / ".forge"
        forge_dir.mkdir(parents=True)
        (forge_dir / "forge.py").write_text(
            "print('spec ref: abcdef123456')\n", encoding="utf-8"
        )
        acknowledgement = ({
            "id": "A1", "kind": "spec", "ref": "abcdef123456", "sig": "signed-evidence"
        } if signed else None)
        (forge_dir / "forge.json").write_text(json.dumps({
            "strict": strict,
            "holds": [],
            "acks": [acknowledgement] if acknowledgement else [],
        }), encoding="utf-8")
        return WorkCellRegistry(repo_path=str(project))

    def engine_with_execution(self, project: Path, seed_id: str) -> SRT1Engine:
        registry = WorkCellRegistry(repo_path=str(project))
        registry.activate_execution(
            queue_seed_id=seed_id,
            objective="Change app.py",
            manifest={"file_manifest": [{"file_path": "app.py"}]},
        )
        registry.sponsor_execution(seed_id, "owner", "human", "Approve bounded work.")
        engine = object.__new__(SRT1Engine)
        engine.repo_path = str(project)
        engine.workcell_registry = registry
        return engine

    def test_dispatch_requires_signed_spec_but_not_completion_gate(self):
        with tempfile.TemporaryDirectory() as root:
            ungoverned = Path(root) / "ungoverned"
            ungoverned.mkdir()
            blocked = self.engine_with_execution(ungoverned, "seed_blocked")._check_workcell_dispatch_guard(
                "seed_blocked", ["app.py"]
            )
            self.assertFalse(blocked["allowed"])
            self.assertEqual(blocked["forge_authority"]["reason"], "forge_not_adopted")

            governed = Path(root) / "governed"
            governed.mkdir()
            activate_forge(governed)
            engine = self.engine_with_execution(governed, "seed_allowed")
            allowed = engine._check_workcell_dispatch_guard("seed_allowed", ["app.py"])
            completion = engine.workcell_registry.evaluate_forge_completion_gate()

            self.assertTrue(allowed["allowed"])
            self.assertEqual(allowed["forge_authority"]["reason"], "spec_authorized")
            self.assertFalse(completion["allowed"])
            self.assertEqual(completion["reason"], "no_gate_record")

    def test_dispatch_rejects_nonstrict_and_unsigned_forge_state(self):
        with tempfile.TemporaryDirectory() as root:
            nonstrict = Path(root) / "nonstrict"
            nonstrict.mkdir()
            nonstrict_gate = self.write_authority_fixture(nonstrict, strict=False, signed=True)
            self.assertEqual(
                nonstrict_gate.evaluate_forge_dispatch_gate()["reason"],
                "forge_strict_required",
            )

            unsigned = Path(root) / "unsigned"
            unsigned.mkdir()
            unsigned_gate = self.write_authority_fixture(unsigned, strict=True, signed=False)
            self.assertEqual(
                unsigned_gate.evaluate_forge_dispatch_gate()["reason"],
                "forge_spec_unapproved",
            )


if __name__ == "__main__":
    unittest.main()
