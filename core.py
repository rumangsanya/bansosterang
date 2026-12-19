"""BansosTerang core: privacy-preserving village aid ledger.

Recipients are never stored in plaintext. Each household id is HMAC-hashed
with a village salt, batches are committed as a Merkle root, and any
citizen can verify inclusion with a short proof -- without seeing anyone
else's data. The root is anchored on Stellar (see stellar_anchor.py).
"""
import hashlib
import hmac
import json
from dataclasses import dataclass, field


def pseudonym(household_id: str, village_salt: str) -> str:
    return hmac.new(village_salt.encode(), household_id.encode(),
                    hashlib.sha256).hexdigest()[:32]


@dataclass
class Recipient:
    pseudo: str
    rt: str            # neighbourhood unit, e.g. "Krajan RT3/RW1"
    program: str       # e.g. "Bapang" (food aid), "PKH", "BPNT", "PBI"
    desil: int         # welfare decile 1 (poorest) .. 10
    status: str = "eligible"   # eligible | replaced | ineligible

    def leaf(self) -> str:
        raw = f"{self.pseudo}|{self.rt}|{self.program}|{self.desil}|{self.status}"
        return hashlib.sha256(raw.encode()).hexdigest()


def merkle_root(leaves):
    if not leaves:
        return hashlib.sha256(b"empty").hexdigest()
    level = sorted(leaves)
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(hashlib.sha256((a + b).encode()).hexdigest())
        level = nxt
    return level[0]


def inclusion_proof(leaves, leaf):
    """Return [(sibling_hash, side), ...] proving leaf is in the tree."""
    level = sorted(leaves)
    if leaf not in level:
        return None
    idx = level.index(leaf)
    proof = []
    while len(level) > 1:
        if idx % 2 == 0:
            sib = level[idx + 1] if idx + 1 < len(level) else level[idx]
            proof.append((sib, "R"))
        else:
            proof.append((level[idx - 1], "L"))
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(hashlib.sha256((a + b).encode()).hexdigest())
        idx //= 2
        level = nxt
    return proof


def verify_proof(leaf, proof, root):
    cur = leaf
    for sib, side in proof:
        pair = cur + sib if side == "R" else sib + cur
        cur = hashlib.sha256(pair.encode()).hexdigest()
    return cur == root


@dataclass
class Batch:
    program: str
    period: str
    quota: int | None          # fixed quota only for quota programs
    recipients: list = field(default_factory=list)

    def validate(self):
        """Return list of rule violations (empty = clean)."""
        problems = []
        seen = set()
        for r in self.recipients:
            if r.pseudo in seen:
                problems.append(f"duplicate recipient {r.pseudo[:8]}")
            seen.add(r.pseudo)
            if not 1 <= r.desil <= 10:
                problems.append(f"desil out of range: {r.desil}")
        eligible = [r for r in self.recipients if r.status == "eligible"]
        if self.quota is not None and len(eligible) != self.quota:
            problems.append(
                f"quota balance broken: {len(eligible)} eligible vs quota {self.quota}")
        return problems

    def root(self):
        return merkle_root([r.leaf() for r in self.recipients])

    def summary(self):
        by_rt = {}
        for r in self.recipients:
            if r.status == "eligible":
                by_rt[r.rt] = by_rt.get(r.rt, 0) + 1
        return {
            "program": self.program, "period": self.period,
            "quota": self.quota,
            "eligible": sum(1 for r in self.recipients if r.status == "eligible"),
            "replaced": sum(1 for r in self.recipients if r.status == "replaced"),
            "by_rt": dict(sorted(by_rt.items())),
            "merkle_root": self.root(),
            "problems": self.validate(),
        }


def load_batch(path, village_salt):
    data = json.load(open(path))
    recips = [Recipient(pseudonym(r["household_id"], village_salt), r["rt"],
                        data["program"], r["desil"], r.get("status", "eligible"))
              for r in data["recipients"]]
    return Batch(data["program"], data["period"], data.get("quota"), recips)
