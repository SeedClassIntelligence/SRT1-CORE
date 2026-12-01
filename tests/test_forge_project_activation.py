import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from srt1_platform.forge_activation import ForgeActivationError, ForgeProjectActivator


class TestForgeProjectActivation(unittest.TestCase):
    def test_reviewed_draft_becomes_strict_signed_forge_project(self):
        source_forge = Path(".forge/forge.py").resolve()
        with tempfile.TemporaryDirectory() as root:
            project = Path(root) / "governed-studio"
            project.mkdir()
            (project / ".srt1" / "foundry").mkdir(parents=True)
            (project / ".srt1" / "project_brief.json").write_text(json.dumps({
                "idea": "Build a governed creator studio."
            }), encoding="utf-8")
            (project / ".srt1" / "foundry" / "forge_specification.draft.json").write_text(json.dumps({
                "status": "draft",
                "owner_approved": False,
                "requires_owner_approval": True,
                "capabilities": [{
                    "id": "C1",
                    "statement": "Creators can plan governed software.",
                    "required": True,
                    "origin": "founder_brief",
                }],
            }), encoding="utf-8")

            with patch.dict(os.environ, {"FORGE_OWNER_KEY": "11" * 32}, clear=False):
                result = ForgeProjectActivator(source_forge).activate(project)

            state = json.loads((project / ".forge" / "forge.json").read_text("utf-8"))
            draft = json.loads((project / ".srt1" / "foundry" / "forge_specification.draft.json").read_text("utf-8"))
            self.assertEqual(result["status"], "activated")
            self.assertTrue(state["strict"])
            self.assertEqual(state["capabilities"]["C1"]["statement"], "Creators can plan governed software.")
            self.assertTrue(any(ack["kind"] == "spec" and ack.get("sig") for ack in state["acks"]))
            self.assertEqual(draft["status"], "activated")
            self.assertTrue(draft["owner_approved"])
            self.assertNotIn("11" * 32, json.dumps(state))
            self.assertNotIn("11" * 32, json.dumps(draft))

    def test_activation_fails_closed_without_local_owner_key(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ForgeActivationError, "local owner key"):
                ForgeProjectActivator(Path(".forge/forge.py")).activate(Path(root))

    def test_http_secret_fields_are_rejected(self):
        for payload in ({"owner_key": "secret"}, {"FORGE_OWNER_KEY": "secret"}, {"key": "secret"}):
            with self.assertRaisesRegex(ForgeActivationError, "must never be sent"):
                ForgeProjectActivator.reject_http_secrets(payload)


if __name__ == "__main__":
    unittest.main()
