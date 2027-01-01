#!/usr/bin/env python3
"""Bouwt de afdeling van Nora Stille: /nora-stille/ en /en|de|es/nora-stille/.

Teksten staan in _nora.json (NL is de bron, EN/DE/ES vertaald). Opmaak in css/nora.css,
bewust los van de Thorne-pagina's: daglicht, kalkwit, Instrument Serif en Lora, links
uitgelijnd (zie de huisstijl van Nora Stille). Geen kruisverwijzing naar andere auteurs.

    python3 bouw-nora.py
    python3 bouw-analytics.py      # daarna altijd, anders valt de teller weg
"""
import json, os, html as H
from urllib.parse import quote

HIER = os.path.dirname(os.path.abspath(__file__))
BASIS = 'https://lowlandspress.com/'
TALEN = ['nl', 'en', 'de', 'es']
MAP = {'nl': 'nora-stille/', 'en': 'en/nora-stille/', 'de': 'de/nora-stille/', 'es': 'es/nora-stille/'}
HOME = {'nl': '', 'en': 'en/', 'de': 'de/', 'es': 'es/'}
LOCALE = {'nl': 'nl_NL', 'en': 'en_GB', 'de': 'de_DE', 'es': 'es_ES'}
INLANG = {'nl': 'nl-NL', 'en': 'en-GB', 'de': 'de-DE', 'es': 'es-ES'}
ADRES = 'info@lowlandspress.com'
BEELD = {t: 'covers/nora-stille-1-%s.jpg' % t for t in TALEN}
# Datum waarop het e-book uitkwam.
VERSCHIJNT = {'nl': '2026-12-25', 'en': '2026-12-25', 'de': '2026-12-25', 'es': '2026-12-25'}
# Winkels in de volgorde waarin de knoppen staan. Een knop verschijnt vanzelf zodra
# de link onder "winkels" in _nora.json staat.
WINKELS = [('amazon', 'Amazon'), ('kobo', 'Kobo'), ('bol', 'bol'), ('apple', 'Apple Books'),
           ('googleplay', 'Google Play'), ('overig', None)]
# "overig" is de Books2Read-link met alle overige winkels; die knop heeft geen prijs.
ANDERE = {'nl': 'Andere winkels', 'en': 'Other stores', 'de': 'Weitere Shops', 'es': 'Otras tiendas'}
PRIJS = '4.99'
# De Engelse pagina verwijst naar Amazon.com en toont dollars, net als de andere Engelse pagina's.
VALUTA = {'nl': 'EUR', 'en': 'USD', 'de': 'EUR', 'es': 'EUR'}
KNOP = {'nl': 'E-book bij %s · € 4,99', 'en': 'E-book at %s · $4.99',
        'de': 'E-Book bei %s · 4,99 €', 'es': 'Ebook en %s · 4,99 €'}
PAGINAS = {'nl': ('over.html', 'contact.html', 'privacy.html', 'voorwaarden.html'),
           'en': ('about.html', 'contact.html', 'privacy.html', 'terms.html'),
           'de': ('ueber.html', 'kontakt.html', 'datenschutz.html', 'nutzungsbedingungen.html'),
           'es': ('sobre.html', 'contacto.html', 'privacidad.html', 'condiciones.html')}
PAGINA_LABEL = {'nl': ('Over Lowlands Press', 'Contact', 'Privacy', 'Voorwaarden'),
                'en': ('About Lowlands Press', 'Contact', 'Privacy', 'Terms'),
                'de': ('Über Lowlands Press', 'Kontakt', 'Datenschutz', 'Nutzungsbedingungen'),
                'es': ('Sobre Lowlands Press', 'Contacto', 'Privacidad', 'Condiciones')}
VOETREGEL = {
 'nl': 'Lowlands Press · KvK 52231895 · Klundert, Nederland',
 'en': 'Lowlands Press · Chamber of Commerce 52231895 · Klundert, the Netherlands',
 'de': 'Lowlands Press · Handelsregister (KvK) 52231895 · Klundert, Niederlande',
 'es': 'Lowlands Press · Registro Mercantil (KvK) 52231895 · Klundert, Países Bajos',
}

T = json.load(open(os.path.join(HIER, '_nora.json'), encoding='utf-8'))


def e(s):
    return H.escape(s, quote=True)


def url(taal):
    return BASIS + MAP[taal]


def schema(taal, d):
    boek = {"@context": "https://schema.org", "@type": "Book", "name": d['titel'],
            "author": {"@type": "Person", "name": "Nora Stille", "url": url(taal)},
            "publisher": {"@type": "Organization", "name": "Lowlands Press", "url": BASIS},
            "inLanguage": INLANG[taal], "genre": d['kop'].rstrip('.'),
            "image": BASIS + BEELD[taal], "url": url(taal) + '#boek-1',
            "description": d['tagline']}
    if taal in VERSCHIJNT:
        boek["datePublished"] = VERSCHIJNT[taal]
    links = [d['winkels'][w] for w, naam in WINKELS if naam and d['winkels'].get(w)]
    if links:
        boek["bookFormat"] = "https://schema.org/EBook"
        boek["offers"] = [{"@type": "Offer", "url": l, "price": PRIJS, "priceCurrency": VALUTA[taal],
                           "availability": "https://schema.org/InStock"} for l in links]
    return '<script type="application/ld+json">%s</script>' % json.dumps(boek, ensure_ascii=False)


def winkelknoppen(taal, d):
    knoppen = ''.join('<a class="nora-knop" href="%s" target="_blank" rel="noopener">%s</a>'
                      % (e(d['winkels'][w]), e(KNOP[taal] % naam if naam else ANDERE[taal]))
                      for w, naam in WINKELS if d['winkels'].get(w))
    return '<div class="nora-winkels">%s</div>\n' % knoppen if knoppen else ''


def pagina(taal):
    d = T[taal]
    voor = '../' if taal == 'nl' else '../../'
    thuis = voor + HOME[taal]
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s"/>' % (t, url(t)) for t in TALEN)
    alt += '<link rel="alternate" hreflang="x-default" href="%s"/>' % url('nl')
    talen = ''.join(
        ('<a class="actief" aria-current="page" href="./">%s</a>' % t.upper()) if t == taal else
        ('<a hreflang="%s" href="%s%s">%s</a>' % (t, voor, MAP[t], t.upper()))
        for t in TALEN)
    flap = ''.join('<p>%s</p>' % e(p) for p in d['flap'])
    href = 'mailto:%s?subject=%s&body=%s' % (ADRES, quote(d['nieuws_onderwerp']), quote(d['nieuws_body']))
    voetlinks = ''.join('<a href="%s%s">%s</a>' % (thuis, p, e(l))
                        for p, l in zip(PAGINAS[taal], PAGINA_LABEL[taal]))
    return f'''<!DOCTYPE html><html lang="{taal}"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{e(d['meta_titel'])}</title>
<meta name="description" content="{e(d['meta_oms'])}"/>
<meta name="robots" content="index, follow"/>
<meta property="og:title" content="{e(d['meta_titel'])}"/>
<meta property="og:description" content="{e(d['meta_oms'])}"/>
<meta property="og:url" content="{url(taal)}"/>
<meta property="og:site_name" content="Lowlands Press"/>
<meta property="og:type" content="profile"/>
<meta property="og:locale" content="{LOCALE[taal]}"/>
<meta property="og:image" content="{BASIS}{BEELD[taal]}"/>
<meta property="og:image:alt" content="{e(d['cover_alt'])}"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="preload" href="{voor}fonts/instrumentserif-italic.woff2" as="font" type="font/woff2" crossorigin/>
<link rel="stylesheet" href="{voor}css/nora.css?v=4"/>
{alt}<link rel="canonical" href="{url(taal)}"/>
{schema(taal, d)}
</head><body class="nora"><div class="nora-pagina">
<header class="nora-kop"><a class="nora-uitgever" href="{thuis}"><img src="{voor}img/lowlands-press.png" alt="" width="52" height="52"/>{e(d['terug'])}</a>
<nav class="nora-talen" aria-label="Language">{talen}</nav></header>
<main>
<section class="nora-intro"><p class="nora-naam">{e(d['eyebrow'])}</p>
<h1>{e(d['kop'])}</h1><p class="nora-lead">{e(d['intro'])}</p></section>
<article class="nora-boek" id="boek-1" aria-labelledby="boek-1-titel">
<div class="nora-beeld"><img src="{voor}{BEELD[taal]}" alt="{e(d['cover_alt'])}" width="800" height="1280"/></div>
<div class="nora-tekst"><p class="nora-status"><span>{e(d['boek_label'])}</span> · {e(d['status'])}</p>
<h2 id="boek-1-titel">{e(d['titel'])}</h2>
<p class="nora-tagline">{e(d['tagline'])}</p>
{winkelknoppen(taal, d)}<div class="nora-flap">{flap}</div>
<p class="nora-verschijning">{e(d['verschijning'])}</p></div></article>
<section class="nora-nieuws" id="bericht" aria-labelledby="bericht-titel"><p class="nora-klein">{e(d['nieuws_eyebrow'])}</p>
<h2 id="bericht-titel">{e(d['nieuws_kop'])}</h2><p>{e(d['nieuws_tekst'])}</p>
<a class="nora-knop" href="{e(href)}">{e(d['nieuws_knop'])}</a></section>
<section class="nora-meer" aria-labelledby="meer-titel"><h2 id="meer-titel">{e(d['meer_kop'])}</h2><p>{e(d['meer_tekst'])}</p></section>
</main>
<footer class="nora-voet"><nav aria-label="{e(PAGINA_LABEL[taal][0])}">{voetlinks}</nav>
<p>© 2026 Nora Stille · Lowlands Press</p><p class="nora-kvk">{e(VOETREGEL[taal])}</p></footer>
</div></body></html>
'''


if __name__ == '__main__':
    for taal in TALEN:
        pad = os.path.join(HIER, MAP[taal], 'index.html')
        os.makedirs(os.path.dirname(pad), exist_ok=True)
        open(pad, 'w', encoding='utf-8').write(pagina(taal))
        print('%s -> %s' % (taal, os.path.relpath(pad, HIER)))
