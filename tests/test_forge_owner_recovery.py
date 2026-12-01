import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "scripts" / "forge_owner_recovery.py"
FORGE_SOURCE = ROOT / ".forge" / "forge.py"


def import_forge(path):
    spec = importlib.util.spec_from_file_location("test_recovery_forge", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ForgeOwnerRecoveryTests(unittest.TestCase):
    def test_recovery_preserves_evidence_and_starts_explicit_new_trust_epoch(self):
        old_key = "11" * 32
        new_key = "22" * 32
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            forge_dir = project / ".forge"
            forge_dir.mkdir()
            forge_path = forge_dir / "forge.py"
            forge_path.write_bytes(FORGE_SOURCE.read_bytes())
            forge = import_forge(forge_path)

            state = forge.new_state("Recovery Test", "preserve evidence", "builder", strict=True)
            forge.register_owner(state, old_key)
            state["capabilities"]["C1"] = {
                "statement": "Evidence survives recovery",
                "status": "passed",
                "runs": [{"exit": 0, "tail": "OK"}],
            }
            ack = {"id": "A1", "kind": "spec", "ref": "old-spec", "note": "old decision", "by": "owner", "at": forge.now(), "sig": None}
            ack["sig"] = forge.sign(old_key, forge.p_ack(state, ack))
            state["acks"].append(ack)
            forge.save(project, state, cmd="fixture", create=".forge/forge.json")
            old_fp = forge.fingerprint(old_key)

            env = os.environ.copy()
            env["FORGE_RECOVERY_NEW_OWNER_KEY"] = new_key
            result = subprocess.run(
                [sys.executable, str(HELPER), "--project", str(project), "--expected-fingerprint", old_fp, "--reason", "test lost key"],
                env=env,
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

            recovered = json.loads((forge_dir / "forge.json").read_text())
            self.assertEqual(recovered["capabilities"]["C1"], state["capabilities"]["C1"])
            self.assertEqual(recovered["keys"]["owner"], forge.fingerprint(new_key))
            self.assertEqual(recovered["acks"], [])
            self.assertEqual(recovered["retired_owner_acks"][0]["acks"][0]["id"], "A1")
            self.assertEqual(recovered["retired_owner_keys"][0]["fp"], old_fp)
            epoch = recovered["owner_trust_epochs"][0]
            self.assertEqual(epoch["continuity"], "broken-lost-owner-key")
            self.assertFalse(epoch["prior_key_signature_available"])
            self.assertEqual(forge.tamper_problems(project), [])
            entries = forge.read_log(forge.log_path(project))
            self.assertEqual(entries[-1]["cmd"], "owner-key-recovery")
            self.assertEqual(forge.chain_problems(entries), [])

    def test_recovery_refuses_wrong_expected_fingerprint_without_mutation(self):
        old_key = "33" * 32
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            forge_dir = project / ".forge"
            forge_dir.mkdir()
            forge_path = forge_dir / "forge.py"
            forge_path.write_bytes(FORGE_SOURCE.read_bytes())
            forge = import_forge(forge_path)
            state = forge.new_state("Recovery Test", "refuse mismatch", "builder", strict=True)
            forge.register_owner(state, old_key)
            forge.save(project, state, cmd="fixture", create=".forge/forge.json")
            before_state = (forge_dir / "forge.json").read_bytes()
            before_log = forge.log_path(project).read_bytes()

            env = os.environ.copy()
            env["FORGE_RECOVERY_NEW_OWNER_KEY"] = "44" * 32
            result = subprocess.run(
                [sys.executable, str(HELPER), "--project", str(project), "--expected-fingerprint", "0" * 16, "--reason", "test"],
                env=env,
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((forge_dir / "forge.json").read_bytes(), before_state)
            self.assertEqual(forge.log_path(project).read_bytes(), before_log)


if __name__ == "__main__":
    unittest.main()
