"""Public audit dashboard (stdlib only): python3 app.py -> localhost:8790"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from core import inclusion_proof, load_batch, pseudonym, verify_proof

SALT = "desa-wates-demo-salt"
batch = load_batch("data/demo_batch.json", SALT)
try:
    anchor = json.load(open("data/anchor.json"))
except FileNotFoundError:
    anchor = {}


class H(BaseHTTPRequestHandler):
    def _send(self, body, ctype="text/html"):
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/api/summary"):
            return self._send(json.dumps({**batch.summary(), "anchor": anchor}),
                              "application/json")
        if self.path.startswith("/api/verify?id="):
            hid = self.path.split("=", 1)[1]
            pseudo = pseudonym(hid, SALT)
            leaves = [r.leaf() for r in batch.recipients]
            match = [r for r in batch.recipients if r.pseudo == pseudo]
            if not match:
                return self._send(json.dumps({"found": False}),
                                  "application/json")
            r = match[0]
            proof = inclusion_proof(leaves, r.leaf())
            return self._send(json.dumps({
                "found": True, "rt": r.rt, "program": r.program,
                "status": r.status,
                "proof_valid": verify_proof(r.leaf(), proof, batch.root()),
                "merkle_root": batch.root()}), "application/json")
        s = batch.summary()
        rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>"
                       for k, v in s["by_rt"].items())
        tx = anchor.get("tx_hash", "not anchored yet")
        self._send(f"""<!doctype html><meta charset=utf-8>
<title>BansosTerang — transparent village aid ledger</title>
<body style="font-family:system-ui;max-width:760px;margin:40px auto;padding:0 16px">
<h1>BansosTerang</h1>
<p>Transparent village social-aid ledger anchored on Stellar testnet.
Recipients are pseudonymised; anyone can verify a household is on the list
without seeing anyone else's data.</p>
<p><b>Program:</b> {s['program']} · <b>Period:</b> {s['period']} ·
<b>Eligible:</b> {s['eligible']} / quota {s['quota']} ·
<b>Replaced (audit trail):</b> {s['replaced']}</p>
<p><b>Merkle root:</b> <code>{s['merkle_root']}</code><br>
<b>Stellar testnet tx:</b> <code>{tx}</code></p>
<h2>Recipients per neighbourhood (RT)</h2>
<table border=1 cellspacing=0 cellpadding=6>{rows}</table>
<p>Verify a household: <code>/api/verify?id=DEMO-00001</code></p>
</body>""")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("http://localhost:8790")
    HTTPServer(("127.0.0.1", 8790), H).serve_forever()
