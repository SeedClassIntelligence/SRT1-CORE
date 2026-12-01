import unittest
from pathlib import Path


class TestOwnerSigningSession(unittest.TestCase):
    def test_launcher_uses_private_prompt_and_never_places_key_in_arguments(self):
        script = Path("scripts/start-owner-runtime.ps1").read_text(encoding="utf-8")
        engine = Path("srt1_code_indexer/engine.py").read_text(encoding="utf-8")

        self.assertIn("Read-Host", script)
        self.assertIn("-AsSecureString", script)
        self.assertIn('$env:FORGE_OWNER_KEY = $ownerKey', script)
        self.assertIn("Remove-Item Env:FORGE_OWNER_KEY", script)
        self.assertIn("ZeroFreeBSTR", script)
        self.assertNotIn('--owner-key', script)
        self.assertNotIn('owner_key=', script)
        self.assertIn('os.environ.pop("FORGE_OWNER_KEY", None)', engine)
        self.assertIn('"signing_session": "one_shot"', engine)


if __name__ == "__main__":
    unittest.main()
