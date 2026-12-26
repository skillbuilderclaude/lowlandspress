#!/usr/bin/env python3
"""Plaatst geplande posts uit wachtrij.json op de vier X-accounts (NL/EN/DE/ES).

Draait elk half uur via GitHub Actions (.github/workflows/x-posten.yml) op tak x-wachtrij.
Aanmelden gaat met OAuth 2.0, zie xauth.py. Vernieuwde tokens en het logboek worden meteen
gecommit en gepusht: een verloren verversingstoken betekent opnieuw koppelen, een verloren
logregel een dubbele post.

Regels die de code afdwingt:
  - hoogstens MAX_PER_DAG posts per account per kalenderdag (Amsterdam);
  - geen URL's in de tekst (kost $0,20 i.p.v. $0,015 per post; link staat in de bio);
  - tekst hoogstens 280 tekens;
  - elke post één keer (geplaatst.json is het logboek).
"""
import base64
import datetime as dt
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xauth  # noqa: E402

HIER = Path(__file__).resolve().parent
REPO = HIER.parent.parent
WACHTRIJ = HIER / "wachtrij.json"
LOG = HIER / "geplaatst.json"
TOKENS = HIER / "tokens"
TZ = ZoneInfo("Europe/Amsterdam")
MAX_PER_DAG = 3
ACCOUNTS = tuple(xauth.ACCOUNTS)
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


def bewaar(bericht):
    """Commit en push tokens en logboek; probeert het opnieuw als de tak intussen is bijgewerkt."""
    def git(*a):
        return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True)
    git("add", str(LOG), *([str(TOKENS)] if TOKENS.exists() else []))
    if git("diff", "--cached", "--quiet").returncode == 0:
        return
    if git("commit", "-m", bericht).returncode:
        raise SystemExit("STOP: commit mislukt; niet verder geplaatst.")
    for poging in range(5):
        if git("push", "origin", "HEAD:x-wachtrij").returncode == 0:
            return
        time.sleep(2 * (poging + 1))
        git("pull", "--rebase", "origin", "x-wachtrij")
    raise SystemExit("STOP: push mislukt; niet verder geplaatst om dubbele posts te voorkomen.")


def toegang(account, cache):
    """Geeft een geldig toegangstoken; vernieuwt hoogstens een keer per run per account."""
    if account not in cache:
        pad = TOKENS / f"{account}.enc"
        nieuw = xauth.token_verzoek(grant_type="refresh_token",
                                    refresh_token=xauth.ontsleutel(pad.read_bytes())["refresh_token"])
        pad.write_bytes(xauth.versleutel({"refresh_token": nieuw["refresh_token"]}))
        bewaar(f"X: token {account} vernieuwd")
        cache[account] = nieuw["access_token"]
    return cache[account]


def plaats(post, access):
    payload = {"text": post["tekst"]}
    if post.get("beeld"):
        beeld = base64.b64encode((REPO / post["beeld"]).read_bytes()).decode()
        r = xauth.api("/media/upload", access, {"media": beeld, "media_category": "tweet_image"})
        payload["media"] = {"media_ids": [r["data"]["id"]]}
    return xauth.api("/tweets", access, payload)["data"]["id"]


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

    geplaatst = mislukt = 0
    cache = {}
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
        if not (TOKENS / f"{p['account']}.enc").is_file():
            print(f"OVERGESLAGEN {p['id']}: account {p['account']} nog niet gekoppeld")
            continue
        try:
            tid = plaats(p, toegang(p["account"], cache))
        except Exception as e:
            mislukt += 1
            print(f"MISLUKT {p['id']}: {e}")
            continue
        log[p["id"]] = {"account": p["account"], "tijd": nu.isoformat(timespec="minutes"), "tweet": tid}
        per_dag[k] = per_dag.get(k, 0) + 1
        geplaatst += 1
        LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", "utf-8")
        bewaar(f"X: geplaatst {p['id']}")
        print(f"GEPLAATST {p['id']} ({p['account']}) -> https://x.com/i/status/{tid}")

    print(f"Klaar: {geplaatst} geplaatst, {mislukt} mislukt.")
    sys.exit(1 if mislukt else 0)  # rood in Actions, zodat een storing opvalt


if __name__ == "__main__":
    main()
