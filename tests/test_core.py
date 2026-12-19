import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core import (Batch, Recipient, inclusion_proof, load_batch, merkle_root,
                  pseudonym, verify_proof)

SALT = "desa-wates-demo-salt"


def demo():
    return load_batch(os.path.join(os.path.dirname(__file__),
                                   "..", "data", "demo_batch.json"), SALT)


def test_pseudonym_hides_id_and_is_stable():
    a = pseudonym("DEMO-00001", SALT)
    assert a == pseudonym("DEMO-00001", SALT)
    assert "DEMO" not in a and len(a) == 32
    assert a != pseudonym("DEMO-00001", "other-village")


def test_quota_balance_clean():
    b = demo()
    assert b.validate() == []
    s = b.summary()
    assert s["eligible"] == 397 and s["replaced"] == 12
    assert len(s["by_rt"]) == 19


def test_quota_break_detected():
    b = demo()
    b.recipients[0].status = "ineligible"
    assert any("quota" in p for p in b.validate())


def test_duplicate_detected():
    b = demo()
    b.recipients.append(b.recipients[0])
    assert any("duplicate" in p for p in b.validate())


def test_inclusion_proof_roundtrip_and_tamper():
    b = demo()
    leaves = [r.leaf() for r in b.recipients]
    root = merkle_root(leaves)
    for r in (b.recipients[0], b.recipients[200], b.recipients[-1]):
        proof = inclusion_proof(leaves, r.leaf())
        assert verify_proof(r.leaf(), proof, root)
        forged = Recipient(r.pseudo, r.rt, r.program, 1, r.status).leaf()
        if forged != r.leaf():
            assert not verify_proof(forged, proof, root)


def test_root_changes_when_list_changes():
    b = demo()
    before = b.root()
    b.recipients[5].desil = 9
    assert b.root() != before
