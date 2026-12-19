"""Anchor the demo batch root on Stellar testnet (Friendbot-funded)."""
import json
import os

from stellar_sdk import Keypair

from core import load_batch
from stellar_anchor import anchor_root, fetch_anchor, fund_testnet_account

batch = load_batch("data/demo_batch.json", "desa-wates-demo-salt")
print(json.dumps(batch.summary(), indent=1))
assert batch.validate() == []

key_file = "data/testnet_key.json"
if os.path.exists(key_file):
    secret = json.load(open(key_file))["secret"]
else:
    kp = Keypair.random()
    secret = kp.secret
    json.dump({"public": kp.public_key, "secret": secret},
              open(key_file, "w"))
    print("friendbot:", fund_testnet_account(kp.public_key).get("hash"))
if True:
    from stellar_sdk import Server
    from stellar_sdk.exceptions import NotFoundError
    pub = Keypair.from_secret(secret).public_key
    try:
        Server("https://horizon-testnet.stellar.org").load_account(pub)
    except NotFoundError:
        print("friendbot:", fund_testnet_account(pub).get("hash"))

result = anchor_root(secret, batch.root())
print("anchored:", json.dumps(result, indent=1))
check = fetch_anchor(result["tx_hash"])
print("horizon check:", json.dumps(check, indent=1))
assert check["successful"] and check["memo_type"] == "hash"
json.dump({**result, "horizon": check}, open("data/anchor.json", "w"),
          indent=1)
