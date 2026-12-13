"""MoMo Transactions REST API — plain Python http.server + Basic Auth."""
import base64, hmac, json, os, re, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "transactions.json")
USERNAME = os.getenv("MOMO_API_USER", "admin")
PASSWORD = os.getenv("MOMO_API_PASS", "password123")   # demo only; env vars in production
REQUIRED = {"type", "amount", "timestamp"}
VALID_TYPES = {"received", "transfer", "payment", "deposit", "withdrawal",
               "bill_payment", "merchant", "bank_transfer", "reversal",
               "failed", "otp", "promo", "other"}

with open(DATA_FILE, encoding="utf-8") as f:
    _list = json.load(f)
STORE = {t["id"]: t for t in _list}          # dict: O(1) lookup (see DSA task)
NEXT_ID = max(STORE) + 1
LOCK = threading.Lock()

def persist():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(list(STORE.values()), f, indent=2, ensure_ascii=False)

def validate(payload):
    """Return an error string, or None if the payload is acceptable."""
    if not isinstance(payload, dict):
        return "Body must be a JSON object"
    missing = REQUIRED - payload.keys()
    if missing:
        return f"Missing required fields: {sorted(missing)}"
    if payload["type"] not in VALID_TYPES:
        return f"type must be one of {sorted(VALID_TYPES)}"
    if not isinstance(payload["amount"], (int, float)) or payload["amount"] < 0:
        return "amount must be a non-negative number"
    return None

class MoMoHandler(BaseHTTPRequestHandler):
    ITEM_RE = re.compile(r"^/transactions/(\d+)$")

    # ---------- helpers ----------
    def _send(self, code, body=None, extra_headers=None):
        self.send_response(code)
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body is not None:
            self.wfile.write(data)

    def _authorized(self):
        header = self.headers.get("Authorization", "")
        if not header.startswith("Basic "):
            return False
        try:
            user, _, pwd = base64.b64decode(header[6:]).decode("utf-8").partition(":")
        except Exception:
            return False
        # constant-time comparison prevents timing side-channel attacks
        return hmac.compare_digest(user, USERNAME) and hmac.compare_digest(pwd, PASSWORD)

    def _require_auth(self):
        if self._authorized():
            return True
        self._send(401, {"error": "Unauthorized", "message": "Valid Basic credentials required"},
                   {"WWW-Authenticate": 'Basic realm="MoMo API"'})
        return False

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            return json.loads(self.rfile.read(length) or b"{}"), None
        except json.JSONDecodeError:
            return None, "Request body is not valid JSON"

    # ---------- GET ----------
    def do_GET(self):
        if not self._require_auth():
            return
        if self.path.split("?")[0] == "/transactions":
            with LOCK:
                items = list(STORE.values())
            self._send(200, {"count": len(items), "transactions": items})
            return
        m = self.ITEM_RE.match(self.path)
        if m:
            with LOCK:
                txn = STORE.get(int(m.group(1)))     # O(1) dictionary lookup
            self._send(200, txn) if txn else self._send(404, {"error": "Transaction not found"})
            return
        self._send(404, {"error": "Unknown route"})

    # ---------- POST ----------
    def do_POST(self):
        global NEXT_ID
        if not self._require_auth():
            return
        if self.path != "/transactions":
            self._send(405, {"error": "POST is only allowed on /transactions"})
            return
        payload, err = self._read_json()
        if err:
            self._send(400, {"error": err}); return
        err = validate(payload)
        if err:
            self._send(400, {"error": err}); return
        with LOCK:
            payload["id"] = NEXT_ID
            NEXT_ID += 1
            STORE[payload["id"]] = payload
            persist()
        self._send(201, payload, {"Location": f"/transactions/{payload['id']}"})

    # ---------- PUT ----------
    def do_PUT(self):
        if not self._require_auth():
            return
        m = self.ITEM_RE.match(self.path)
        if not m:
            self._send(405, {"error": "PUT requires /transactions/{id}"}); return
        txn_id = int(m.group(1))
        payload, err = self._read_json()
        if err:
            self._send(400, {"error": err}); return
        err = validate(payload)
        if err:
            self._send(400, {"error": err}); return
        with LOCK:
            if txn_id not in STORE:
                self._send(404, {"error": "Transaction not found"}); return
            payload["id"] = txn_id            # id is immutable
            STORE[txn_id] = payload
            persist()
        self._send(200, payload)

    # ---------- DELETE ----------
    def do_DELETE(self):
        if not self._require_auth():
            return
        m = self.ITEM_RE.match(self.path)
        if not m:
            self._send(405, {"error": "DELETE requires /transactions/{id}"}); return
        with LOCK:
            removed = STORE.pop(int(m.group(1)), None)
            if removed:
                persist()
        if removed:
            self._send(204)
        else:
            self._send(404, {"error": "Transaction not found"})

if __name__ == "__main__":
    print("MoMo API running on http://localhost:8000 (user=admin)")
    ThreadingHTTPServer(("localhost", 8000), MoMoHandler).serve_forever()