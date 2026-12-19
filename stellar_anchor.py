"""Anchor a batch Merkle root on Stellar testnet.

The root travels in the transaction memo (hash type), so anyone can later
fetch the transaction from Horizon and check that the published recipient
list matches the root committed at disbursement time. Testnet only in this
hackathon build; the demo account is funded by Friendbot, no real funds.
"""
import json
import urllib.request

from stellar_sdk import Asset, HashMemo, Keypair, Network, Server, TransactionBuilder

HORIZON = "https://horizon-testnet.stellar.org"
FRIENDBOT = "https://friendbot.stellar.org"


def fund_testnet_account(public_key):
    url = f"{FRIENDBOT}/?addr={public_key}"
    req = urllib.request.Request(url, headers={"User-Agent": "BansosTerang/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def anchor_root(secret, merkle_root_hex):
    server = Server(HORIZON)
    kp = Keypair.from_secret(secret)
    account = server.load_account(kp.public_key)
    tx = (
        TransactionBuilder(account, Network.TESTNET_NETWORK_PASSPHRASE,
                           base_fee=100)
        .append_payment_op(kp.public_key, Asset.native(), "0.0000001")
        .add_memo(HashMemo(bytes.fromhex(merkle_root_hex)))
        .set_timeout(60)
        .build()
    )
    tx.sign(kp)
    resp = server.submit_transaction(tx)
    return {"tx_hash": resp["hash"], "ledger": resp["ledger"],
            "account": kp.public_key, "memo_hash": merkle_root_hex}


def fetch_anchor(tx_hash):
    with urllib.request.urlopen(f"{HORIZON}/transactions/{tx_hash}",
                                timeout=30) as r:
        data = json.load(r)
    return {"hash": data["hash"], "ledger": data["ledger"],
            "memo_type": data.get("memo_type"), "memo": data.get("memo"),
            "successful": data["successful"], "created_at": data["created_at"]}
