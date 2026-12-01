"""Client for the creator-delegated Seed Signature attribution endpoint."""
import base64
import hashlib
import os
import re
from urllib.parse import quote, urlsplit

import httpx
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from .custody_attribution import canonical


def sha(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def verified_submission(accepted, response, pins, public_key):
    try:
        statement, payload, receipt = (response[k] for k in ('statement','payload','receipt'))
        evidence = payload['evidence_sha256']
        if not re.fullmatch('[0-9a-f]{64}', evidence):
            raise ValueError('Invalid evidence digest')
        expected_payload = dict(format='seed-signature.custody-attribution.v1', evidence_sha256=evidence,
            delegation_sha256=pins['delegation_sha256'], platform_id=pins['platform_id'], creator_id=pins['creator_id'],
            custody_creator_id=accepted['sponsor_id'], requester_id=accepted['principal_id'],
            project_id=accepted['project_id'], repository_id=accepted['repository_id'])
        expected_statement = dict(format='custody-core.attestation.v1', authority_id=pins['authority_id'],
            work_session_id=accepted['session_id'], subject_commit=accepted['commit'], claim='commit.attribution',
            issued_at=statement['issued_at'], payload_sha256=sha(expected_payload))
        expected_receipt = dict(kind='delegated_service_attestation', algorithm='Ed25519',
            authority_id=pins['authority_id'], key_version=pins['key_version'], issuance_id=pins['issuance_id'],
            delegation_sha256=pins['delegation_sha256'], statement_sha256=sha(expected_statement),
            receipt_id='CUSTODY-'+sha([pins['authority_id'],pins['issuance_id']]), signature=receipt['signature'])
        if (payload != expected_payload or statement != expected_statement or receipt != expected_receipt
                or not re.fullmatch('[A-Za-z0-9_-]{86}',receipt['signature'])):
            raise ValueError('Delegated attribution differs from trusted WorkCell bindings')
        public_key.verify(base64.urlsafe_b64decode(receipt['signature']+'=='),canonical(statement))
        return dict(authority_id=pins['authority_id'],claim='commit.attribution',subject_commit=accepted['commit'],
                    issued_at=statement['issued_at'],payload=payload,signature=dict(algorithm='Ed25519',value=receipt['signature']))
    except (InvalidSignature, KeyError, TypeError) as exc:
        raise ValueError('Invalid delegated attribution receipt') from exc


def configuration(accepted):
    env=lambda name: os.environ['SRT1_ATTRIBUTION_'+name]
    delegation=env('DELEGATION_ID')
    idem=sha(accepted)
    pins=dict(platform_id=env('PLATFORM_ID'),creator_id=env('CREATOR_ID'),authority_id=env('AUTHORITY_ID'),
              key_version=env('KEY_VERSION'),delegation_sha256=env('DELEGATION_SHA256'))
    pins['issuance_id']=sha([pins['platform_id'],delegation,idem])
    public=Ed25519PublicKey.from_public_bytes(base64.b64decode(env('PUBLIC_KEY_B64'),validate=True))
    return pins, public, delegation, idem


def submission(accepted, response):
    pins,public,_,_=configuration(accepted)
    return verified_submission(accepted,response,pins,public)


def request_signature(accepted):
    pins,public,delegation,idem=configuration(accepted)
    origin=os.environ['SRT1_ATTRIBUTION_BRIDGE_ORIGIN']
    url=urlsplit(origin)
    if (url.scheme!='https' or not url.hostname or url.username or url.password
            or url.path or url.query or url.fragment or any(c.isspace() for c in origin)):
        raise ValueError('Configured HTTPS Seed Signature origin required')
    if not re.fullmatch('[A-Za-z0-9_:-][A-Za-z0-9_.:-]{0,159}',delegation):
        raise ValueError('Invalid delegation identifier')
    path='/api/v1/bridge/custody/delegations/'+quote(delegation,safe='')+'/attestations'
    with httpx.Client(trust_env=False,follow_redirects=False,timeout=30) as client:
        response=client.post(origin+path,headers={'X-Platform-API-Key':os.environ['SRT1_ATTRIBUTION_PLATFORM_API_KEY']},
            json=dict(external_user_id=os.environ['SRT1_ATTRIBUTION_EXTERNAL_USER_ID'],session_id=accepted['session_id'],
                      subject_commit=accepted['commit'],idempotency_key=idem))
        response.raise_for_status()
        result=response.json()
    verified_submission(accepted,result,pins,public)
    return result
