# X-postmachine Lowlands Press

Vier X-accounts van uitgeverij Lowlands Press, één per taal: @lowlandspressnl, @lowlandspressen, @lowlandspressde, @lowlandspresses. Elk hoogstens 3 posts per dag. De accounts promoten het hele fonds (alle auteurs), in de stem van de uitgeverij: 'uit ons fonds', auteur altijd bij naam.

- **wachtrij.json**: geplande posts (`id`, `account` nl/en/de/es, `tijd` ISO met tijdzone, `tekst`, `beeld` pad in deze repo of null).
- **geplaatst.json**: logboek; wat hierin staat wordt nooit opnieuw geplaatst.
- **plaats.py**: draait elk half uur via `.github/workflows/x-posten.yml` en plaatst wat aan de beurt is (tot 6 uur te laat).
- **koppel-account.py**: eenmalig per account op de Mac; vangt de X-autorisatie op via 127.0.0.1:8765 en zet de tokens zelf als GitHub-secrets (niemand ziet ze).

Alles leeft op tak `x-wachtrij`; Claude vult de wachtrij wekelijks bij door naar die tak te pushen. Er hoeft niets naar main gemerged te worden om posts in te plannen.

Huisregels (in de code afgedwongen waar het kan): geen links in de tekst (link staat in de bio; een post met link kost $0,20 i.p.v. $0,015), max. 280 tekens, alleen flapteksten (geen spoilers), geen nepreviews of verzonnen claims, niets over Nora Stille tot haar boek verschenen is (daarna wel: het fonds groeit met meer auteurs), geen automatische reacties bij andere accounts.

Secrets (GitHub Actions): `X_API_KEY`, `X_API_SECRET`, `X_NL_TOKEN`, `X_NL_SECRET`, `X_EN_TOKEN`, `X_EN_SECRET`, `X_DE_TOKEN`, `X_DE_SECRET`, `X_ES_TOKEN`, `X_ES_SECRET`.
