import base64
import hashlib
import unittest
from copy import deepcopy
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from srt1_platform.custody_attribution import canonical
from srt1_platform.custody_bridge import verified_submission


class BridgeReceiptTests(unittest.TestCase):
    def setUp(self):
        self.accepted = dict(session_id='session', commit='a'*40, project_id='project',
                             repository_id='repo', sponsor_id='owner', principal_id='requester')
        self.key = Ed25519PrivateKey.generate()
        self.pins = dict(platform_id='platform', creator_id='creator', authority_id='authority',
                         key_version='v1', delegation_sha256='b'*64, issuance_id='c'*64)
        sha = lambda obj: hashlib.sha256(canonical(obj)).hexdigest()
        payload = dict(format='seed-signature.custody-attribution.v1', platform_id='platform',
                       creator_id='creator', custody_creator_id='owner', requester_id='requester',
                       project_id='project', repository_id='repo', delegation_sha256='b'*64,
                       evidence_sha256='d'*64)
        statement = dict(format='custody-core.attestation.v1', work_session_id='session',
                         subject_commit='a'*40, authority_id='authority', claim='commit.attribution',
                         issued_at='2026-11-16T12:00:00Z', payload_sha256=sha(payload))
        signature = base64.urlsafe_b64encode(self.key.sign(canonical(statement))).decode().rstrip('=')
        receipt = dict(kind='delegated_service_attestation', algorithm='Ed25519', authority_id='authority',
                       key_version='v1', issuance_id='c'*64, delegation_sha256='b'*64,
                       receipt_id='CUSTODY-'+sha(['authority','c'*64]), statement_sha256=sha(statement),
                       signature=signature)
        self.response = dict(statement=statement, payload=payload, receipt=receipt)

    def verify(self, response):
        return verified_submission(self.accepted, response, self.pins, self.key.public_key())

    def test_verified_submission_preserves_authority_signature(self):
        body=self.verify(self.response)
        self.assertEqual(body['signature'],dict(algorithm='Ed25519',value=self.response['receipt']['signature']))
        self.assertEqual(body['payload'],self.response['payload'])
        self.assertEqual(body['subject_commit'],self.accepted['commit'])

    def test_server_receipt_cannot_override_local_bindings(self):
        for part,field in [('receipt','signature'),('receipt','key_version'),('receipt','receipt_id'),
                           ('payload','delegation_sha256'),('statement','work_session_id')]:
            changed=deepcopy(self.response)
            changed[part][field]='different'
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.verify(changed)
        for field in ['commit','session_id','project_id','repository_id','sponsor_id','principal_id']:
            with self.subTest(field=field), self.assertRaises(ValueError):
                verified_submission({**self.accepted,field:'other'},self.response,self.pins,self.key.public_key())
