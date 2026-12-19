# BansosTerang — transparent village aid ledger on Stellar

Village social-aid lists (bansos) in Indonesia are verified household by
household, then printed and pinned to a board. Citizens cannot check whether
the published list is the list that was verified, and publishing names plus
national IDs would leak personal data.

BansosTerang fixes both sides:

- **Pseudonymised recipients.** Household IDs are HMAC-hashed with a village
  salt; no names or national IDs ever leave the village office.
- **Quota rules enforced in code.** Fixed-quota programs must balance
  exactly (eligible == quota); duplicates and out-of-range welfare deciles
  are flagged before publication. Replaced recipients stay in the batch as
  an audit trail.
- **Merkle commitment anchored on Stellar.** Each disbursement batch is
  committed as a Merkle root in a Stellar transaction memo (hash type).
  Anyone can fetch the transaction from Horizon and confirm the list they
  see today is the list committed at disbursement time.
- **Citizen self-verification.** A household checks its own inclusion with
  a Merkle proof (`/api/verify?id=...`) without seeing anyone else's data.

## Live on Stellar testnet

- Anchor transaction: `0fde707dd5cb7b6a64308c5d9dae6d85837fbfc79ca387fb2b3a8ae025bda83a`
  (ledger 6302026, memo type `hash`)
- Demo account: `GDK5MIUPOVTAV6NGX6JLC6BK6CAESICTEBXV4PCFALXH7V2I357XVP6L`
- Batch: Bapang food aid, period 2026-12, quota 397, 19 neighbourhood
  units (RT), 12 replaced recipients in the audit trail
- Merkle root: `8bc390f82285f0c42ca4cb83519f316df75f13362d93a453356e800f5cda5a22`

Verify it yourself:
`https://horizon-testnet.stellar.org/transactions/0fde707dd5cb7b6a64308c5d9dae6d85837fbfc79ca387fb2b3a8ae025bda83a`
(the memo is the base64 of the Merkle root above).

All demo household IDs are synthetic (`DEMO-xxxxx`); no real citizen data.

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install stellar-sdk pytest
cd bansosterang
../.venv/bin/python make_demo.py        # synthetic batch, 409 recipients
../.venv/bin/python -m pytest tests -q # 6 tests
../.venv/bin/python app.py             # dashboard on localhost:8790
../.venv/bin/python anchor_demo.py     # anchor root on testnet (Friendbot)
```

## Benchmark (demo batch, 409 recipients)

- Merkle root: 3.70 ms per root
- Verify all 409 inclusion proofs: 409/409 valid in 0.72 s

## Who it is for

Village governments and aid officers who must prove a recipient list was
not altered after verification, and citizens who want to check their own
status without a public list of names. Built during Stellar Hacks: Full
Orbit (14–29 Dec 2026). AI-assisted build, disclosed honestly.
