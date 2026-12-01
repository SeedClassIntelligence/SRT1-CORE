import json
import unittest

from srt1_platform.custody_attestation import (
    CustodyAttestationStatement,
    SeedSignatureCustodyBridge,
)


class CustodySeedSignatureTests(unittest.TestCase):
    def statement(self):
        return CustodyAttestationStatement(
            authority_id="123e4567-e89b-42d3-a456-426614174000",
            work_session_id="223e4567-e89b-42d3-a456-426614174000",
            claim="owner.reviewed",
            subject_commit="a" * 40,
            payload={"review": {"approved": True, "risk": "low"}},
            issued_at="2026-11-10T21:30:00Z",
        )

    def test_canonical_input_matches_custody_attestation_v1(self):
        statement = self.statement()
        expected_payload = '{"review":{"approved":true,"risk":"low"}}'
        self.assertEqual(statement.payload_json(), expected_payload)
        expected = {
            "authority_id": statement.authority_id,
            "claim": "owner.reviewed",
            "format": "custody-core.attestation.v1",
            "issued_at": statement.issued_at,
            "payload_sha256": statement.payload_sha256(),
            "subject_commit": "a" * 40,
            "work_session_id": statement.work_session_id,
        }
        self.assertEqual(statement.signing_input(), json.dumps(expected, sort_keys=True, separators=(",", ":")))

    def test_bridge_returns_exact_custody_submission_and_separate_receipt(self):
        captured = {}

        def sign(request):
            captured.update(request)
            return {
                "signature_id": "seed_sig_1",
                "authority_id": request["authority_id"],
                "algorithm": "Ed25519",
                "signature": "detached-base64url-signature",
                "signed_input_sha256": request["signing_input_sha256"],
            }

        result = SeedSignatureCustodyBridge(sign).create_attestation(self.statement())
        self.assertEqual(captured["purpose"], "custody-core.attestation.v1")
        self.assertNotIn("private_key", captured)
        self.assertEqual(result["status"], "signed")
        self.assertEqual(result["custody_submission"]["signature"], {
            "algorithm": "Ed25519", "value": "detached-base64url-signature"
        })
        self.assertNotIn("signature_id", result["custody_submission"])
        self.assertEqual(result["seed_signature_receipt"]["signature_id"], "seed_sig_1")

    def test_bridge_fails_closed_on_mismatched_signed_input(self):
        result = SeedSignatureCustodyBridge(lambda request: {
            "signature_id": "seed_sig_bad",
            "authority_id": request["authority_id"],
            "algorithm": "Ed25519",
            "signature": "value",
            "signed_input_sha256": "0" * 64,
        }).create_attestation(self.statement())
        self.assertEqual(result["status"], "signing_failed")
        self.assertNotIn("custody_submission", result)


if __name__ == "__main__":
    unittest.main()
