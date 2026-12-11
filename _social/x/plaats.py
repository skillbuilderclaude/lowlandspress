#!/usr/bin/env python3
"""Plaatst geplande posts uit wachtrij.json op de vier X-accounts (NL/EN/DE/ES).

Draait elk half uur via GitHub Actions (.github/workflows/x-posten.yml).
Gebruikt OAuth 1.0a-gebruikerstokens (verlopen niet) per account, uit omgevingsvariabelen:
  X_API_KEY, X_API_SECRET                    (de app, console.x.com)
  X_NL_TOKEN, X_NL_SECRET, X_EN_TOKEN, ...   (per account)

Regels die de code afdwingt:
  - hoogstens MAX_PER_DAG posts per account per kalenderdag (Amsterdam);
  - geen URL's in de tekst (kost $0,20 i.p.v. $0,015 per post; link staat in de bio);
  - tekst hoogstens 280 tekens;
  - elke post één keer (geplaatst.json is het logboek).
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

HIER = Path(__file__).resolve().parent
REPO = HIER.parent.parent
WACHTRIJ = HIER / "wachtrij.json"
LOG = HIER / "geplaatst.json"
TZ = ZoneInfo("Europe/Amsterdam")
MAX_PER_DAG = 3
ACCOUNTS = ("nl", "en", "de", "es")
URL_RE = re.compile(r"(https?://|www\.|\b[a-z0-9-]+\.(com|nl|de|es|net|org)\b)", re.I)


def laad(pad, standaard):
    return json.loads(pad.read_text("utf-8")) if pad.exists() else standaard


def controleer(post):
    fouten = []
    if post.get("account") not in ACCOUNTS:
        fouten.append(f"onbekend account {post.get('account')!r}")
    tekst = post.get("tekst", "")
    if not tekst.strip():
        fouten.append("lege tekst")
    if len(tekst) > 280:
        fouten.append(f"tekst te lang ({len(tekst)} tekens)")
    if URL_RE.search(tekst):
        fouten.append("tekst bevat een link (niet toegestaan: kost $0,20 per post, link staat in bio)")
    beeld = post.get("beeld")
    if beeld and not (REPO / beeld).is_file():
        fouten.append(f"beeld niet gevonden: {beeld}")
    try:
        t = dt.datetime.fromisoformat(post["tijd"])
        if t.tzinfo is None:
            fouten.append("tijd zonder tijdzone")
    except Exception:
        fouten.append(f"ongeldige tijd {post.get('tijd')!r}")
    return fouten


def sessie(account):
    from requests_oauthlib import OAuth1Session
    a = account.upper()
    return OAuth1Session(
        os.environ["X_API_KEY"], os.environ["X_API_SECRET"],
        os.environ[f"X_{a}_TOKEN"], os.environ[f"X_{a}_SECRET"],
    )


def upload_beeld(s, pad):
    with open(pad, "rb") as f:
        r = s.post("https://api.x.com/2/media/upload",
                   files={"media": f}, data={"media_category": "tweet_image"}, timeout=120)
    r.raise_for_status()
    body = r.json()
    return (body.get("data") or {}).get("id") or body.get("media_id_string")


def plaats(post):
    s = sessie(post["account"])
    payload = {"text": post["tekst"]}
    if post.get("beeld"):
        payload["media"] = {"media_ids": [upload_beeld(s, REPO / post["beeld"])]}
    r = s.post("https://api.x.com/2/tweets", json=payload, timeout=60)
    if r.status_code >= 300:
        raise RuntimeError(f"{r.status_code}: {r.text[:500]}")
    return r.json()["data"]["id"]


def main():
    alleen_controle = "--controle" in sys.argv
    wachtrij = laad(WACHTRIJ, [])
    log = laad(LOG, {})
    nu = dt.datetime.now(TZ)

    ids = [p.get("id") for p in wachtrij]
    dubbel = {i for i in ids if ids.count(i) > 1}
    totaal_fout = 0
    for p in wachtrij:
        f = controleer(p) + ([f"dubbel id {p.get('id')}"] if p.get("id") in dubbel else [])
        if f:
            totaal_fout += 1
            print(f"FOUT {p.get('id')}: " + "; ".join(f))
    if alleen_controle:
        print(f"{len(wachtrij)} posts gecontroleerd, {totaal_fout} met fouten.")
        sys.exit(1 if totaal_fout else 0)

    per_dag = {}
    for pid, info in log.items():
        k = (info["account"], info["tijd"][:10])
        per_dag[k] = per_dag.get(k, 0) + 1

    geplaatst = 0
    for p in sorted(wachtrij, key=lambda x: x.get("tijd", "")):
        if p.get("id") in log or controleer(p) or p.get("id") in dubbel:
            continue
        t = dt.datetime.fromisoformat(p["tijd"])
        if t > nu or nu - t > dt.timedelta(hours=6):
            continue  # nog niet aan de beurt, of te oud om nog te plaatsen
        k = (p["account"], nu.date().isoformat())
        if per_dag.get(k, 0) >= MAX_PER_DAG:
            print(f"OVERGESLAGEN {p['id']}: dagmaximum voor {p['account']} bereikt")
            continue
        if not os.environ.get(f"X_{p['account'].upper()}_TOKEN"):
            print(f"OVERGESLAGEN {p['id']}: account {p['account']} nog niet gekoppeld")
            continue
        try:
            tid = plaats(p)
        except Exception as e:
            print(f"MISLUKT {p['id']}: {e}")
            continue
        log[p["id"]] = {"account": p["account"], "tijd": nu.isoformat(timespec="minutes"), "tweet": tid}
        per_dag[k] = per_dag.get(k, 0) + 1
        geplaatst += 1
        print(f"GEPLAATST {p['id']} ({p['account']}) -> https://x.com/i/status/{tid}")

    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(f"Klaar: {geplaatst} geplaatst.")


if __name__ == "__main__":
    main()
