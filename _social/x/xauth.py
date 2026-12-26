"""OAuth 2.0 voor de X-postmachine (alleen standaardbibliotheek + openssl).

X geeft apps van na 1 december 2026 geen OAuth 1.0a meer. Een OAuth 2.0-toegangstoken is twee uur
geldig en wordt met een verversingstoken vernieuwd; X geeft daarbij een nieuw verversingstoken.
De tokens staan daarom versleuteld in tokens/<taal>.enc op tak x-wachtrij. De sleutel is het
GitHub-secret X_TOKEN_KEY. Onversleutelde tokens worden nooit weggeschreven of geprint.
"""
import base64
import json
import os
import subprocess
import urllib.error
import urllib.parse
import urllib.request

CLIENT_ID = "VndaUEVIck9IS2RLQWhjV3pzVV86MTpjaQ"  # publieke client (Native app): geen geheim
ACCOUNTS = {"nl": "CMRThorneNL", "en": "CMRThorneEN", "de": "CMRThorneDE", "es": "CMRThorneES"}
SCOPES = "tweet.read tweet.write users.read media.write offline.access"
API = "https://api.x.com/2"


class XFout(RuntimeError):
    pass


def _openssl(extra, data):
    r = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-md", "sha256",
                        "-pass", "env:X_TOKEN_KEY", *extra], input=data, capture_output=True)
    if r.returncode:
        raise XFout("tokenbestand kan niet worden ver- of ontsleuteld (X_TOKEN_KEY juist?)")
    return r.stdout


def versleutel(tokens):
    return base64.encodebytes(_openssl(["-salt"], json.dumps(tokens).encode()))


def ontsleutel(blob):
    try:
        return json.loads(_openssl(["-d"], base64.b64decode(blob)))
    except ValueError:
        raise XFout("tokenbestand is beschadigd")


def _verstuur(req, timeout=60):
    req.add_header("User-Agent", "scheduled-poster/1.0")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        # Alleen status en foutsoort: het antwoord komt in een openbaar logboek terecht.
        try:
            body = json.load(e)
            uitleg = body.get("detail") or body.get("error_description") or body.get("title") or ""
        except Exception:
            uitleg = ""
        raise XFout(f"HTTP {e.code} {uitleg}"[:300]) from None


def token_verzoek(**velden):
    req = urllib.request.Request(f"{API}/oauth2/token", method="POST",
                                 data=urllib.parse.urlencode({"client_id": CLIENT_ID, **velden}).encode())
    return _verstuur(req)


def api(pad, access, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(f"{API}{pad}", data=data, method="GET" if data is None else "POST")
    req.add_header("Authorization", f"Bearer {access}")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    return _verstuur(req, 120)
