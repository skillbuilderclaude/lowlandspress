#!/usr/bin/env python3
"""Bouwt de boekpagina van Hoe ADHD voor mij voelt (Lucas): /hoe-adhd-voor-mij-voelt/.

Het boek is er alleen in het Nederlands, dus er is één pagina. Teksten staan in _lucas.json,
opmaak in css/lucas.css. De kaart op de voorpagina staat in AUTEURS
(bouw-talen.py). Zonder bezoekersteller
(zie OVERSLAAN in bouw-analytics.py). Winkelknoppen: alleen Amazon.

    python3 bouw-lucas.py
    python3 bouw-talen.py
    python3 bouw-analytics.py
    python3 bouw-sitemap.py
"""
import json, os, html as H

HIER = os.path.dirname(os.path.abspath(__file__))
BASIS = 'https://lowlandspress.com/'
D = json.load(open(os.path.join(HIER, '_lucas.json'), encoding='utf-8'))
URL = BASIS + D['map']
OMSLAG = 'covers/lucas-adhd-nl.jpg'
PIJL = ('<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" '
        'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def e(s):
    return H.escape(s, quote=True)


def pagina():
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "Book", "name": D['titel'],
        "author": {"@type": "Person", "name": "Lucas"},
        "publisher": {"@type": "Organization", "name": "Lowlands Press"},
        "inLanguage": "nl-NL", "isbn": D['isbn'], "typicalAgeRange": "8-", "image": BASIS + OMSLAG, "url": URL,
        "description": D['meta_oms']}, ensure_ascii=False)
    flap = ''.join('<p>%s</p>' % e(p) for p in D['flap'])
    winkels = ''.join('<a class="lucas-winkel" href="%s" target="_blank" rel="noreferrer">%s%s</a>'
                      % (e(u), e(l), PIJL) for l, u in D['winkels'])
    feiten = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (e(k), e(v)) for k, v in D['feiten'])
    return f'''<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{e(D['meta_titel'])}</title>
<meta name="description" content="{e(D['meta_oms'])}"/>
<meta name="robots" content="index, follow"/>
<meta property="og:title" content="{e(D['meta_titel'])}"/>
<meta property="og:description" content="{e(D['meta_oms'])}"/>
<meta property="og:url" content="{URL}"/>
<meta property="og:site_name" content="Lowlands Press"/>
<meta property="og:type" content="book"/>
<meta property="og:locale" content="nl_NL"/>
<meta property="og:image" content="{BASIS}{OMSLAG}"/>
<meta property="og:image:alt" content="{e(D['cover_alt'])}"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="stylesheet" href="../css/lucas.css?v=2"/>
<link rel="canonical" href="{URL}"/>
<script type="application/ld+json">{schema}</script>
</head><body class="lucas"><div class="lucas-pagina">
<header class="lucas-kop"><a class="lucas-uitgever" href="../"><img src="../img/lowlands-press.png" alt="" width="52" height="52"/>Lowlands Press</a></header>
<main><article class="lucas-boek" aria-labelledby="lucas-titel">
<div class="lucas-beeld"><img src="../{OMSLAG}" alt="{e(D['cover_alt'])}" width="800" height="1280"/></div>
<div class="lucas-tekst"><h1 id="lucas-titel">{D['titel_html']}</h1>
<p class="lucas-auteur">{e(D['auteurregel'])}</p>
<p class="lucas-lead">{e(D['lead'])}</p>
<div class="lucas-flap">{flap}</div>
<div class="lucas-winkelrij">{winkels}</div>
<dl class="lucas-feiten">{feiten}</dl></div></article></main>
<footer class="lucas-voet"><p>© 2026 Lucas · Lowlands Press</p><p>Lowlands Press · KvK 52231895 · Klundert, Nederland · <a href="mailto:info@lowlandspress.com">info@lowlandspress.com</a></p></footer>
</div></body></html>
'''


if __name__ == '__main__':
    pad = os.path.join(HIER, D['map'], 'index.html')
    os.makedirs(os.path.dirname(pad), exist_ok=True)
    open(pad, 'w', encoding='utf-8').write(pagina())
    print('nl -> %s' % os.path.relpath(pad, HIER))
