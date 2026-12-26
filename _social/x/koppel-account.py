#!/usr/bin/env python3
"""Koppelt een X-account aan de app (OAuth 2.0 met PKCE). Eenmalig, op Cristians eigen Mac.

Gebruik:  python3 koppel-account.py nl     (of en / de / es)

Opent de toestemmingspagina van X. Cristian klikt daar zelf op 'Authorize app', ingelogd als het
juiste account. Het script controleert of het echt dat account is, versleutelt het
verversingstoken en zet het op tak x-wachtrij. Tokens worden nergens getoond.
De sleutel staat in ~/.lowlandspress-x-key (alleen leesbaar voor hem) en als GitHub-secret
X_TOKEN_KEY. Vereist: gh (ingelogd) en openssl. Callback in de app: http://127.0.0.1:8765/callback
"""
import base64
import hashlib
import http.server
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.parse
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xauth  # noqa: E402

REPO, TAK = "skillbuilderclaude/lowlandspress", "x-wachtrij"
CALLBACK = "http://127.0.0.1:8765/callback"
SLEUTEL = Path.home() / ".lowlandspress-x-key"

if len(sys.argv) != 2 or sys.argv[1] not in xauth.ACCOUNTS:
    sys.exit("Gebruik: koppel-account.py nl|en|de|es")
taal = sys.argv[1]
naam = xauth.ACCOUNTS[taal]


def gh(*args, stdin=None, check=True):
    return subprocess.run(["gh", *args], input=stdin, capture_output=True, check=check)


gh("auth", "status")
if not SLEUTEL.exists():
    fd = os.open(SLEUTEL, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(secrets.token_hex(32))
os.environ["X_TOKEN_KEY"] = SLEUTEL.read_text().strip()
gh("secret", "set", "X_TOKEN_KEY", "-R", REPO, stdin=os.environ["X_TOKEN_KEY"].encode())

verifier, state = secrets.token_urlsafe(64), secrets.token_urlsafe(24)
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
antwoord = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        ok = u.path == "/callback" and secrets.compare_digest(q.get("state", ""), state)
        if ok:
            antwoord.update(q)
        self.send_response(200 if ok else 400)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(("Ontvangen. Je kunt dit tabblad sluiten." if ok else "Ongeldig verzoek.").encode())

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", 8765), H)
srv.timeout = 5
print(f"Klik in de browser op 'Authorize app', ingelogd als @{naam}.", flush=True)
webbrowser.open("https://x.com/i/oauth2/authorize?" + urllib.parse.urlencode({
    "response_type": "code", "client_id": xauth.CLIENT_ID, "redirect_uri": CALLBACK,
    "scope": xauth.SCOPES, "state": state, "code_challenge": challenge,
    "code_challenge_method": "S256"}, quote_via=urllib.parse.quote))
einde = time.time() + 1800
while not antwoord and time.time() < einde:
    srv.handle_request()
if "code" not in antwoord:
    sys.exit("Geen toestemming ontvangen; niets gekoppeld.")

t = xauth.token_verzoek(grant_type="authorization_code", code=antwoord["code"],
                        redirect_uri=CALLBACK, code_verifier=verifier)
wie = xauth.api("/users/me", t["access_token"])["data"]["username"]
if wie.lower() != naam.lower():
    sys.exit(f"Verkeerd account: ingelogd als @{wie}, nodig is @{naam}. Niets gekoppeld.")

pad = f"repos/{REPO}/contents/_social/x/tokens/{taal}.enc"
body = {"message": f"X: account {taal} gekoppeld", "branch": TAK,
        "content": base64.b64encode(xauth.versleutel({"refresh_token": t["refresh_token"]})).decode()}
oud = gh("api", f"{pad}?ref={TAK}", check=False)
if oud.returncode == 0:
    body["sha"] = json.loads(oud.stdout)["sha"]
gh("api", "-X", "PUT", pad, "--input", "-", stdin=json.dumps(body).encode())
print(f"Klaar: @{wie} is gekoppeld.")
