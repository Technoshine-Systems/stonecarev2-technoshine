"""Technoshine AI Assistant - chat widget server (standard library only).

Run:  python3 server.py        then open http://localhost:8000
"""
import hmac
import json
import mimetypes
import os
import re
import time
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent


def load_env(path=ROOT / ".env"):
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                v = v.strip()
                if v[:1] in "\"'" and v[:1] and v.count(v[0]) >= 2:
                    v = v[1:v.index(v[0], 1)]          # quoted value: take what is inside the quotes
                else:
                    v = re.split(r"\s+#", v, 1)[0].strip()  # unquoted: drop trailing " # comment"
                os.environ.setdefault(k.strip(), v)


load_env()

from API import assistant, inquiry  # noqa: E402  (after env is loaded)
from Connection import llm  # noqa: E402
from Database import store  # noqa: E402

PORT = int(os.environ.get("PORT", "8000"))
ALLOWED_ORIGINS = [o.strip().rstrip("/") for o in os.environ.get("ALLOWED_ORIGIN", "").split(",") if o.strip()]  # your website(s), comma-separated
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")
MAX_BODY = 16_000
mimetypes.add_type("font/woff2", ".woff2")
WEB = ROOT / "web"
SESSION_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")

# Simple sliding-window rate limit per client IP: (max requests, seconds)
LIMITS = {"chat": (20, 60), "inquiry": (5, 600), "other": (60, 60)}
_hits = defaultdict(deque)


def rate_limited(ip, bucket):
    limit, window = LIMITS[bucket]
    now = time.time()
    q = _hits[(ip, bucket)]
    while q and q[0] < now - window:
        q.popleft()
    if len(q) >= limit:
        return True
    q.append(now)
    return False


class Handler(BaseHTTPRequestHandler):
    server_version = "TechnoshineAssistant"

    # ---- helpers -------------------------------------------------------
    def _headers(self, status, ctype, length):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(length))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self._cors()
        self.end_headers()

    def _cors(self):
        origin = (self.headers.get("Origin") or "").rstrip("/")
        if origin and origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")

    def _json(self, status, obj):
        body = json.dumps(obj).encode()
        self._headers(status, "application/json; charset=utf-8", len(body))
        self.wfile.write(body)

    def _read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length <= 0 or length > MAX_BODY:
            return None
        try:
            data = json.loads(self.rfile.read(length))
            return data if isinstance(data, dict) else None
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None

    def _ip(self):
        return self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()

    def log_message(self, fmt, *args):  # quieter logs, no message bodies
        print(f"[{self.log_date_time_string()}] {self.address_string()} {fmt % args}")

    # ---- routes --------------------------------------------------------
    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/config":
            if rate_limited(self._ip(), "other"):
                return self._json(429, {"error": "Too many requests."})
            return self._json(200, assistant.welcome())
        if path == "/api/health":
            return self._json(200, {"status": "ok", "local_llm_running": llm.available(), "local_llm": llm.describe()})
        if path == "/api/admin/stats":
            supplied = self.headers.get("Authorization", "").removeprefix("Bearer ").strip()
            if not ADMIN_TOKEN or not hmac.compare_digest(supplied, ADMIN_TOKEN):
                return self._json(401, {"error": "Unauthorized."})
            return self._json(200, store.stats())
        if path in ("/", "/index.html"):
            host = self.headers.get("Host", f"localhost:{PORT}")
            body = (f"Technoshine AI Assistant is running.\n\nAdd this line to your website, before </body>:\n\n"
                    f'<script src="http://{host}/web/widget.js" data-api="http://{host}" defer></script>\n').encode()
            self._headers(200, "text/plain; charset=utf-8", len(body))
            self.wfile.write(body)
            return
        return self._static(path)

    def _static(self, path):
        """Serve the widget files from web/ (widget.js, widget.css, privacy.html). Anything starting with '_' or '.' is never served."""
        rel = unquote(path).lstrip("/")
        if rel.startswith("web/"):  # /web/widget.js is the same file as /widget.js
            rel = rel[4:]
        parts = [x for x in rel.split("/") if x]
        if any(x.startswith((".", "_")) or x == ".." for x in parts):
            return self._json(404, {"error": "Not found."})
        target = (WEB / "/".join(parts)).resolve()
        if target.is_dir():
            target = target / "index.html"
        if not target.is_relative_to(WEB.resolve()) or not target.is_file():
            return self._json(404, {"error": "Not found."})
        body = target.read_bytes()
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype.endswith("javascript"):
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        if "/assets/" in "/" + rel:
            self.send_header("Cache-Control", "public, max-age=86400")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        path = self.path.split("?")[0]
        routes = {"/api/chat": "chat", "/api/inquiry": "inquiry", "/api/feedback": "other", "/api/event": "other"}
        if path not in routes:
            return self._json(404, {"error": "Not found."})
        if rate_limited(self._ip(), routes[path]):
            return self._json(429, {"error": "Too many requests. Please try again shortly."})
        data = self._read_json()
        if data is None:
            return self._json(400, {"error": "Invalid request."})
        sid = str(data.get("session_id", ""))
        if not SESSION_RE.match(sid):
            return self._json(400, {"error": "Invalid session."})

        if path == "/api/chat":
            msg = str(data.get("message", "")).strip()
            if not msg:
                return self._json(400, {"error": "Empty message."})
            return self._json(200, assistant.respond(sid, msg, str(data.get("page", ""))[:200]))
        if path == "/api/inquiry":
            result = inquiry.submit(sid, data)
            return self._json(200 if result["ok"] else 422, result)
        if path == "/api/feedback":
            if data.get("rating") not in (0, 1):
                return self._json(400, {"error": "Invalid rating."})
            store.save_feedback(sid, data["rating"], str(data.get("comment", "")))
            return self._json(200, {"ok": True})
        if path == "/api/event":
            if data.get("name") not in ("chat_opened",):
                return self._json(400, {"error": "Unknown event."})
            store.log_event(sid, data["name"])
            return self._json(200, {"ok": True})


def main():
    store.init_db()
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    mode = (f"local AI ready: {llm.describe()}" if llm.available()
            else f"local AI not reachable ({llm.describe()}), using knowledge-base answers")
    print(f"Technoshine AI Assistant running on http://localhost:{PORT}  [{mode}]")
    print(f"Database: {store.describe()}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
