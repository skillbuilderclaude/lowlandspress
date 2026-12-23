#!/usr/bin/env python3
"""Bouwt de boekpagina van Standaard (Cristian Bergwerff, non-fictie):
/standaard/, /en/the-standard/, /de/der-standard/, /es/el-estandar/.

Teksten en winkellinks staan in _standaard.json (NL = achterflap uit ~/Boeken/standaard/paratekst,
EN/DE/ES = vertaling/achterflap-*.md). Opmaak in css/standaard.css, los van de Thorne-pagina's.

    python3 bouw-standaard.py
    python3 bouw-talen.py          # voorpagina-verwijsblok
    python3 bouw-analytics.py      # daarna altijd, anders valt de teller weg
    python3 bouw-sitemap.py
"""
import json, os, html as H

HIER = os.path.dirname(os.path.abspath(__file__))
BASIS = 'https://lowlandspress.com/'
TALEN = ['nl', 'en', 'de', 'es']
HOME = {'nl': '', 'en': 'en/', 'de': 'de/', 'es': 'es/'}
LOCALE = {'nl': 'nl_NL', 'en': 'en_GB', 'de': 'de_DE', 'es': 'es_ES'}
INLANG = {'nl': 'nl-NL', 'en': 'en-GB', 'de': 'de-DE', 'es': 'es-ES'}
PIJL = ('<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" '
        'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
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

T = json.load(open(os.path.join(HIER, '_standaard.json'), encoding='utf-8'))


def e(s):
    return H.escape(s, quote=True)


def url(taal):
    return BASIS + T[taal]['map']


def beeld(taal):
    return 'covers/standaard-%s.jpg' % taal


def schema(taal, d):
    boek = {"@context": "https://schema.org", "@type": "Book",
            "name": '%s – %s' % (d['titel'], d['ondertitel']),
            "author": {"@type": "Person", "name": "Cristian Bergwerff"},
            "publisher": {"@type": "Organization", "name": "Lowlands Press", "url": BASIS},
            "inLanguage": INLANG[taal], "genre": d['feiten'][1][1],
            "image": BASIS + beeld(taal), "url": url(taal), "description": d['lead'],
            "workTranslation" if taal == 'nl' else "translationOfWork":
                [{"@type": "Book", "url": url(t)} for t in TALEN if t != 'nl'] if taal == 'nl'
                else {"@type": "Book", "url": url('nl')}}
    return '<script type="application/ld+json">%s</script>' % json.dumps(boek, ensure_ascii=False)


def pagina(taal):
    d = T[taal]
    voor = '../' if taal == 'nl' else '../../'
    thuis = voor + HOME[taal]
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s"/>' % (t, url(t)) for t in TALEN)
    alt += '<link rel="alternate" hreflang="x-default" href="%s"/>' % url('nl')
    talen = ''.join(
        ('<a class="actief" aria-current="page" href="./">%s</a>' % t.upper()) if t == taal else
        ('<a hreflang="%s" href="%s%s">%s</a>' % (t, voor, T[t]['map'], t.upper()))
        for t in TALEN)
    flap = ''.join('<p>%s</p>' % e(p) for p in d['flap'])
    lijst = ''.join('<li>%s</li>' % e(p) for p in d['lijst'])
    feiten = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (e(k), e(v)) for k, v in d['feiten'])
    winkels = ''.join('<a class="std-winkel" href="%s" target="_blank" rel="noreferrer">%s%s</a>'
                      % (e(u), e(l), PIJL) for l, u in d['winkels'])
    vertalingen = ' · '.join('<a hreflang="%s" href="%s%s">%s</a>' % (t, voor, T[t]['map'], e(T[t]['titel']))
                             for t in TALEN if t != taal)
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
<meta property="og:type" content="book"/>
<meta property="og:locale" content="{LOCALE[taal]}"/>
<meta property="og:image" content="{BASIS}{beeld(taal)}"/>
<meta property="og:image:alt" content="{e(d['cover_alt'])}"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="stylesheet" href="{voor}css/standaard.css?v=3"/>
{alt}<link rel="canonical" href="{url(taal)}"/>
{schema(taal, d)}
</head><body class="std"><div class="std-pagina">
<header class="std-kop"><a class="std-uitgever" href="{thuis}"><img src="{voor}img/lowlands-press.png" alt="" width="52" height="52"/>{e(d['terug'])}</a>
<nav class="std-talen" aria-label="Language">{talen}</nav></header>
<main>
<article class="std-boek" aria-labelledby="std-titel">
<div class="std-beeld"><img src="{voor}{beeld(taal)}" alt="{e(d['cover_alt'])}" width="800" height="1280"/></div>
<div class="std-tekst"><p class="std-eyebrow">{e(d['eyebrow'])}</p>
<h1 id="std-titel">{e(d['titel'])}<span class="std-onder">{e(d['ondertitel'])}</span></h1>
<p class="std-lead">{e(d['lead'])}</p>
<div class="std-flap">{flap}<p class="std-lijstkop">{e(d['lijst_kop'])}</p><ul>{lijst}</ul></div>
<p class="std-slot">{e(d['slot'])}</p>
<div class="std-winkels"><p class="std-klein">{e(d['winkels_kop'])}</p><div class="std-winkelrij">{winkels}</div>
<p class="std-noot">{e(d['winkels_noot'])}</p></div>
<dl class="std-feiten">{feiten}</dl>
<p class="std-noot">{e(d['andere_talen'])}: {vertalingen}</p></div></article>
</main>
<footer class="std-voet"><nav aria-label="{e(PAGINA_LABEL[taal][0])}">{voetlinks}</nav>
<p>© 2026 Cristian Bergwerff · Lowlands Press</p><p>{e(VOETREGEL[taal])}</p></footer>
</div></body></html>
'''


if __name__ == '__main__':
    for taal in TALEN:
        pad = os.path.join(HIER, T[taal]['map'], 'index.html')
        os.makedirs(os.path.dirname(pad), exist_ok=True)
        open(pad, 'w', encoding='utf-8').write(pagina(taal))
        print('%s -> %s' % (taal, os.path.relpath(pad, HIER)))
