# X-postmachine Lowlands Press

Vier X-accounts van uitgeverij Lowlands Press, één per taal: @CMRThorneNL, @CMRThorneEN, @CMRThorneDE, @CMRThorneES (accountnamen met Thorne, maar ze promoten het hele fonds van Lowlands Press). Elk hoogstens 3 posts per dag. De accounts promoten het hele fonds (alle auteurs), in de stem van de uitgeverij: 'uit ons fonds', auteur altijd bij naam.

- **wachtrij.json**: geplande posts (`id`, `account` nl/en/de/es, `tijd` ISO met tijdzone, `tekst`, `beeld` pad in deze repo of null).
- **geplaatst.json**: logboek; wat hierin staat wordt nooit opnieuw geplaatst.
- **plaats.py**: draait elk half uur via `.github/workflows/x-posten.yml` en plaatst wat aan de beurt is (tot 6 uur te laat).
- **koppel-account.py**: eenmalig per account op de Mac; vangt de X-autorisatie op via 127.0.0.1:8765 en zet de tokens zelf als GitHub-secrets (niemand ziet ze).

Alles leeft op tak `x-wachtrij`; Claude vult de wachtrij wekelijks bij door naar die tak te pushen. Er hoeft niets naar main gemerged te worden om posts in te plannen.

Huisregels (in de code afgedwongen waar het kan): geen links in de tekst (link staat in de bio; een post met link kost $0,20 i.p.v. $0,015), max. 280 tekens, alleen flapteksten (geen spoilers), geen nepreviews of verzonnen claims, niets over Nora Stille tot haar boek verschenen is (daarna wel: het fonds groeit met meer auteurs), geen automatische reacties bij andere accounts.

Secrets (GitHub Actions): `X_API_KEY`, `X_API_SECRET`, `X_NL_TOKEN`, `X_NL_SECRET`, `X_EN_TOKEN`, `X_EN_SECRET`, `X_DE_TOKEN`, `X_DE_SECRET`, `X_ES_TOKEN`, `X_ES_SECRET`.

## Wekelijks bijvullen (taak voor Claude)
- Per account per dag 3 posts op 08:15, 12:45 en 19:30 (Europe/Amsterdam, ISO met offset); id `JJJJ-MM-DD-taal-1/2/3`. geplaatst.json niet aanraken.
- Als geplaatst.json nog leeg is en de komende week al gevuld is: niets toevoegen (accounts nog niet gekoppeld).
- Stem van de uitgeverij ('uit ons fonds'), auteur altijd bij naam. Bronnen: alleen `_boekdata.json`, `_nora.json` en beelden in `mockups/` en `covers/`.
- Vormen afwisselen: hook uit de flaptekst, vraag aan lezers, sfeerzin + mockup, reeks- of fondsoverzicht, 'welk boek lees jij nu', cover met korte tagline, af en toe iets over de uitgeverij (onafhankelijk, vier talen).
- Taal van het account, natuurlijk, max 280 tekens, 2-3 hashtags, eindigen met 'Link in bio' (vertaald). Geen spoilers buiten de flaptekst, geen verzonnen reviews/sterren/prijzen/bestsellerclaims. Alleen boeken die op de site als verschenen staan.
- Daarna `python3 -I _social/x/plaats.py --controle` tot 0 fouten, committen en pushen naar `x-wachtrij` (niet naar main).
