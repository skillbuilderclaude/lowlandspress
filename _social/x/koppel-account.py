#!/usr/bin/env python3
"""Koppelt één X-account aan de app (OAuth 1.0a, PIN-methode). Eenmalig per account.

Stap 1:  python koppel-account.py start
         -> geeft een link. Open die terwijl je in X bent ingelogd als het juiste account,
            klik 'Autoriseer app' en noteer de PIN.
Stap 2:  python koppel-account.py pin <PIN>
         -> geeft token en secret; die gaan als GitHub-secrets X_<TAAL>_TOKEN / X_<TAAL>_SECRET.
Vereist X_API_KEY en X_API_SECRET in de omgeving. Tussenstand staat in /tmp (niet in de repo).
"""
import json
import os
import sys
from requests_oauthlib import OAuth1Session

TMP = "/tmp/x-koppel.json"
KEY, SECRET = os.environ["X_API_KEY"], os.environ["X_API_SECRET"]

if sys.argv[1] == "start":
    s = OAuth1Session(KEY, client_secret=SECRET, callback_uri="oob")
    t = s.fetch_request_token("https://api.x.com/oauth/request_token")
    json.dump(t, open(TMP, "w"))
    print(s.authorization_url("https://api.x.com/oauth/authorize"))
elif sys.argv[1] == "pin":
    t = json.load(open(TMP))
    s = OAuth1Session(KEY, client_secret=SECRET, resource_owner_key=t["oauth_token"],
                      resource_owner_secret=t["oauth_token_secret"], verifier=sys.argv[2])
    a = s.fetch_access_token("https://api.x.com/oauth/access_token")
    os.remove(TMP)
    print(json.dumps({"account": a.get("screen_name"), "token": a["oauth_token"],
                      "secret": a["oauth_token_secret"]}))
