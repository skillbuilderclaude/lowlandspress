# X-postmachine Lowlands Press

Vier X-auteursaccounts van C.M.R. Thorne (uitgeverij Lowlands Press), één per taal: @CMRThorneNL, @CMRThorneEN, @CMRThorneDE, @CMRThorneES. Elk hoogstens 3 posts per dag. Alleen Thorne-boeken; andere auteurs (zoals Nora Stille) krijgen eigen accounts. Een apart Lowlands Press-account als etalage kan later.

- **wachtrij.json**: geplande posts (`id`, `account` nl/en/de/es, `tijd` ISO met tijdzone, `tekst`, `beeld` pad in deze repo of null).
- **geplaatst.json**: logboek; wat hierin staat wordt nooit opnieuw geplaatst.
- **plaats.py**: draait elk half uur via `.github/workflows/x-posten.yml` en plaatst wat aan de beurt is (tot 6 uur te laat).
- **koppel-account.py**: eenmalig per account op de Mac. Cristian klikt zelf op 'Authorize app'; het script zet het token versleuteld in `tokens/`.
- **xauth.py**: OAuth 2.0 en versleuteling. X biedt OAuth 1.0a niet meer aan voor apps van na 1 december 2026.

Alles leeft op tak `x-wachtrij`; Claude vult de wachtrij wekelijks bij door naar die tak te pushen. Er hoeft niets naar main gemerged te worden om posts in te plannen.

Huisregels (in de code afgedwongen waar het kan): geen links in de tekst (link staat in de bio; een post met link kost $0,20 i.p.v. $0,015), max. 280 tekens, alleen flapteksten (geen spoilers), geen nepreviews of verzonnen claims, niets over Nora Stille tot haar boek verschenen is (daarna wel: het fonds groeit met meer auteurs), geen automatische reacties bij andere accounts.

Secret (GitHub Actions): `X_TOKEN_KEY`, de sleutel van `tokens/*.enc`. Is een token kwijt of ingetrokken, draai dan koppel-account.py opnieuw voor dat account.

## Wekelijks bijvullen (taak voor Claude)
- Per account per dag 3 posts op 08:15, 12:45 en 19:30 (Europe/Amsterdam, ISO met offset); id `JJJJ-MM-DD-taal-1/2/3`. geplaatst.json niet aanraken.
- Als geplaatst.json nog leeg is en de komende week al gevuld is: niets toevoegen (accounts nog niet gekoppeld).
- Stem van het auteursaccount van C.M.R. Thorne; alleen Thorne-boeken. Bronnen: alleen `_boekdata.json` en beelden in `mockups/` en `covers/`.
- Vormen afwisselen: hook uit de flaptekst, vraag aan lezers, sfeerzin + mockup, reeks- of fondsoverzicht, 'welk boek lees jij nu', cover met korte tagline.
- Taal van het account, natuurlijk, max 280 tekens, 2-3 hashtags, eindigen met 'Link in bio' (vertaald). Geen spoilers buiten de flaptekst, geen verzonnen reviews/sterren/prijzen/bestsellerclaims. Alleen boeken die op de site als verschenen staan.
- Daarna `python3 -I _social/x/plaats.py --controle` tot 0 fouten, committen en pushen naar `x-wachtrij` (niet naar main).
