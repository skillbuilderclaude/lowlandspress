#!/usr/bin/env python3
"""Koppelt de X-accounts aan de Lowlands Press-app. Eenmalig, draait op je eigen computer (Mac of Windows, met Python, requests-oauthlib en gh).

Gebruik:  python3 koppel-account.py nl     (of en / de / es)

1. Leest X_API_KEY en X_API_SECRET uit ~/lowlandspress-x-app.txt (in je gebruikersmap, Mac of Windows) (twee regels: KEY=..., SECRET=...).
2. Opent de X-autorisatiepagina. Wees in die browser ingelogd als het juiste taalaccount
   en klik 'Autoriseer app'.
3. X stuurt terug naar http://127.0.0.1:8765/callback; het script vangt dat op, haalt de
   tokens op en zet ze met `gh secret set` direct als GitHub-secrets in de site-repo.
   Tokens worden nergens getoond of opgeslagen; alleen de accountnaam wordt geprint.
Callback-URL die in de app (console.x.com) moet staan: http://127.0.0.1:8765/callback
"""
import http.server
import subprocess
import sys
import urllib.parse
import webbrowser
from pathlib import Path
from requests_oauthlib import OAuth1Session

REPO = "skillbuilderclaude/lowlandspress"
CALLBACK = "http://127.0.0.1:8765/callback"
taal = sys.argv[1].lower()
assert taal in ("nl", "en", "de", "es"), "taal moet nl, en, de of es zijn"

cfg = dict(r.split("=", 1) for r in (Path.home() / "lowlandspress-x-app.txt").read_text().split() if "=" in r)
KEY, SECRET = cfg["KEY"].strip(), cfg["SECRET"].strip()


def zet_secret(naam, waarde):
    subprocess.run(["gh", "secret", "set", naam, "-R", REPO], input=waarde.encode(), check=True)


zet_secret("X_API_KEY", KEY)
zet_secret("X_API_SECRET", SECRET)

s = OAuth1Session(KEY, client_secret=SECRET, callback_uri=CALLBACK)
rt = s.fetch_request_token("https://api.x.com/oauth/request_token")
verifier = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        verifier["v"] = (q.get("oauth_verifier") or [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write("Gekoppeld. Je kunt dit tabblad sluiten.".encode())

    def log_message(self, *a):
        pass


url = s.authorization_url("https://api.x.com/oauth/authorize")
print(f"Open deze link als het {taal.upper()}-account en klik 'Autoriseer app':\n{url}")
webbrowser.open(url)
srv = http.server.HTTPServer(("127.0.0.1", 8765), H)
while "v" not in verifier:
    srv.handle_request()
if not verifier["v"]:
    sys.exit("Geen toestemming gegeven; niets gekoppeld.")

s = OAuth1Session(KEY, client_secret=SECRET, resource_owner_key=rt["oauth_token"],
                  resource_owner_secret=rt["oauth_token_secret"], verifier=verifier["v"])
at = s.fetch_access_token("https://api.x.com/oauth/access_token")
zet_secret(f"X_{taal.upper()}_TOKEN", at["oauth_token"])
zet_secret(f"X_{taal.upper()}_SECRET", at["oauth_token_secret"])
print(f"Klaar: @{at.get('screen_name')} is gekoppeld als {taal.upper()}-account.")
