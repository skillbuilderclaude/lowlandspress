#!/usr/bin/env python3
"""Bouwt de Engelse, Duitse en Spaanse versie van de voorpagina uit index.html (NL)
en _teksten.json. De Nederlandse pagina is de bron; die wordt alleen voorzien van
hreflang-verwijzingen."""
import json, os, re, html as H

HIER = os.path.dirname(os.path.abspath(__file__))
TALEN = ['nl', 'en', 'de', 'es']
LOCALE = {'nl': 'nl_NL', 'en': 'en_US', 'de': 'de_DE', 'es': 'es_ES'}
HREF = {'nl': 'nl', 'en': 'en', 'de': 'de', 'es': 'es'}
BASIS = 'https://lowlandspress.com/'

D = json.load(open(os.path.join(HIER, '_teksten.json'), encoding='utf-8'))
_sp = os.path.join(HIER, '_slugs.json')
SLUGS = json.load(open(_sp, encoding='utf-8')) if os.path.exists(_sp) else {}
UI = D['ui']
# X-account van de uitgeverij per taal. Niet op de pagina's van Nora Stille, Standaard en Lucas:
# die accounts plaatsen ook Thorne-posts.
X = json.load(open(os.path.join(HIER, '_x.json'), encoding='utf-8'))
BOEKEN = sorted(D['boeken'], key=lambda b: b['n'])
# deel 7 staat niet in _teksten.json; dat komt uit EXTRA hieronder
BOEKEN = BOEKEN + [{'n': 7}]

# ---- deel 7: aangekondigd, staat niet in _teksten.json ----
EXTRA = {
 7: {'omslag': True, 'status': 'voorbereiding',
     'mockups': {'nl': 'mockups/nl-ze-zag-hem-rennen-mockup-v1.png',
                 'en': 'mockups/en-she-saw-him-run-mockup-v1.png',
                 'de': 'mockups/de-sie-sah-ihn-rennen-mockup-v1.png',
                 'es': 'mockups/es-ella-lo-vio-correr-mockup-v1.png'},
     'nl': ('Ze Zag Hem Rennen', 'Een schoolpasje registreerde wie er die middag naar binnen ging. Haar eigen scan staat op het verkeerde uur.',
            'Deel zeven wordt geschreven. Verschijningsdatum nog niet bekend.'),
     'en': ('She Saw Him Run', 'A school pass logged who went in that afternoon. Her own scan is at the wrong hour.',
            'Book seven is being written. No publication date yet.'),
     'de': ('Sie sah ihn rennen', 'Ein Schulausweis hat festgehalten, wer an jenem Nachmittag hineinging. Ihr eigener Scan steht auf der falschen Uhrzeit.',
            'Band sieben entsteht gerade. Ein Erscheinungstermin steht noch nicht fest.'),
     'es': ('Ella lo vio correr', 'Una tarjeta escolar registró quién entró aquella tarde. Su propio escaneo marca una hora que no encaja.',
            'El séptimo libro se está escribiendo. Todavía sin fecha de publicación.')},
}
LABEL = {
 'binnenkort':   {'nl': 'Binnenkort',      'en': 'Coming soon',  'de': 'Demnächst',  'es': 'Próximamente'},
 'voorbereiding':{'nl': 'In voorbereiding','en': 'In progress',  'de': 'In Arbeit',  'es': 'En preparación'},
}
OMSLAG_VOLGT = {'nl': 'OMSLAG<br/>VOLGT', 'en': 'COVER<br/>TO COME',
                'de': 'COVER<br/>FOLGT', 'es': 'PORTADA<br/>PENDIENTE'}
# Opening van de voorpagina: de uitgeverij, niet één auteur. Bewust zonder aantallen of namen,
# zodat de tekst blijft kloppen als er een auteur of boek bij komt.
OPENING = {
 'nl': ('UITGEVERIJ LOWLANDS PRESS', 'Boeken met een eigen stem.',
        'Fictie en non-fictie, voor volwassenen en kinderen. De meeste titels verschijnen in het '
        'Nederlands, Engels, Duits en Spaans.'),
 'en': ('LOWLANDS PRESS · PUBLISHER', 'Books with a voice of their own.',
        'Fiction and non-fiction, for adults and children. Most titles are published in Dutch, '
        'English, German and Spanish.'),
 'de': ('VERLAG LOWLANDS PRESS', 'Bücher mit eigener Stimme.',
        'Belletristik und Sachbuch, für Erwachsene und Kinder. Die meisten Titel erscheinen auf '
        'Niederländisch, Englisch, Deutsch und Spanisch.'),
 'es': ('EDITORIAL LOWLANDS PRESS', 'Libros con voz propia.',
        'Ficción y no ficción, para adultos y niños. La mayoría de los títulos se publican en '
        'neerlandés, inglés, alemán y español.'),
}
# kop van het Thorne-deel, onder de auteurs: zeven delen, zes te koop
THORNE = {
 'nl': ('DE THORNE-THRILLERS', 'Zeven zaken. Eén terugkerende rechercheur.',
        'Psychologische thrillers van C.M.R. Thorne, in vier talen. In elk deel keek er een '
        'apparaat mee.'),
 'en': ('THE THORNE THRILLERS', 'Seven cases. One recurring detective.',
        'Psychological thrillers by C.M.R. Thorne, in four languages. In every book, a device '
        'was watching.'),
 'de': ('DIE THORNE-THRILLER', 'Sieben Fälle. Eine Ermittlerin, die wiederkommt.',
        'Psychothriller von C.M.R. Thorne, in vier Sprachen. In jedem Band hat ein Gerät '
        'mitgesehen.'),
 'es': ('LOS THRILLERS DE THORNE', 'Siete casos. Una investigadora que siempre vuelve.',
        'Thrillers psicológicos de C.M.R. Thorne, en cuatro idiomas. En cada libro había un '
        'aparato mirando.'),
}
KOP = {
 'en': ('Seven villages where a device was watching.', 'Seven cases. One recurring detective.',
        'The first six books are published in Dutch, English, German and Spanish. Which editions are on sale, ebook or print, differs per store and per language.'),
 'de': ('Sieben Dörfer, in denen ein Gerät mitgesehen hat.', 'Sieben Fälle. Eine Ermittlerin, die wiederkommt.',
        'Die ersten sechs Bände erscheinen auf Niederländisch, Englisch, Deutsch und Spanisch. Welche Ausgaben lieferbar sind, E-Book oder Print, hängt von Shop und Sprache ab.'),
 'es': ('Siete pueblos donde un aparato estaba mirando.', 'Siete casos. Una investigadora que siempre vuelve.',
        'Los seis primeros libros se publican en neerlandés, inglés, alemán y español. Qué ediciones hay a la venta, digital o en papel, depende de la tienda y del idioma.'),
}
# Titel en omschrijving van de voorpagina per taal: het hele fonds. Genres staan vooraan,
# want daarop zoeken lezers; Google toont ongeveer 60 tekens titel en 155 tekens omschrijving.
META = {
 'nl': ('Lowlands Press | Thrillers, non-fictie en kinderboeken',
        'Onafhankelijke uitgeverij met psychologische thrillers van C.M.R. Thorne, spanning van Nora Stille, non-fictie en kinderboeken. E-book en print.'),
 'en': ('Lowlands Press | Psychological thrillers and non-fiction',
        'Independent Dutch publisher of psychological thrillers by C.M.R. Thorne, suspense by Nora Stille and non-fiction. In ebook and print, in four languages.'),
 'de': ('Lowlands Press | Psychothriller und Sachbücher',
        'Unabhängiger niederländischer Verlag: Psychothriller von C.M.R. Thorne, Spannung von Nora Stille und Sachbücher. Als E-Book und gedruckt.'),
 'es': ('Lowlands Press | Thrillers psicológicos y no ficción',
        'Editorial independiente neerlandesa: thrillers psicológicos de C.M.R. Thorne, suspense de Nora Stille y no ficción. En ebook y en papel.'),
}
GENRE = {'nl': 'psychologische thriller', 'en': 'psychological thriller',
         'de': 'Psychothriller', 'es': 'thriller psicológico'}
PAGINAS = {'nl': ('over.html', 'contact.html', 'privacy.html', 'voorwaarden.html'),
           'en': ('about.html', 'contact.html', 'privacy.html', 'terms.html'),
           'de': ('ueber.html', 'kontakt.html', 'datenschutz.html', 'nutzungsbedingungen.html'),
           'es': ('sobre.html', 'contacto.html', 'privacidad.html', 'condiciones.html')}
MEER = {'nl': 'Over dit boek en een leesfragment',
        'en': 'About this book and an excerpt',
        'de': 'Über dieses Buch und eine Leseprobe',
        'es': 'Sobre este libro y un fragmento'}
VOETREGEL = {
 'nl': 'Lowlands Press · KvK 52231895 · Klundert, Nederland',
 'en': 'Lowlands Press · Chamber of Commerce 52231895 · Klundert, the Netherlands',
 'de': 'Lowlands Press · Handelsregister (KvK) 52231895 · Klundert, Niederlande',
 'es': 'Lowlands Press · Registro Mercantil (KvK) 52231895 · Klundert, Países Bajos',
}
VOET = {'nl': '© 2026 Lowlands Press en de auteurs', 'en': '© 2026 Lowlands Press and the authors',
        'de': '© 2026 Lowlands Press und die Autoren', 'es': '© 2026 Lowlands Press y los autores'}
PAGINA_LABEL = {
 'nl': ('Over Lowlands Press','Contact','Privacy','Voorwaarden'),
 'en': ('About Lowlands Press','Contact','Privacy','Terms'),
 'de': ('Über Lowlands Press','Kontakt','Datenschutz','Nutzungsbedingungen'),
 'es': ('Sobre Lowlands Press','Contacto','Privacidad','Condiciones'),
}

def e(s):
    return H.escape(s, quote=True)

RECENSIE = {
 'nl': ('EEN PAAR REGELS', 'Een boek uit?',
        'Winkels laten vooral zien wat gelezen en besproken wordt, en zonder dat blijft een '
        'onbekende auteur onzichtbaar. Een paar eerlijke regels zijn genoeg. Schrijf ze waar u '
        'het boek kocht; voor Amazon staan de directe links hieronder.',
        'Schrijf een recensie:'),
 'en': ('A FEW LINES', 'Finished a book?',
        'Stores show what is being read and talked about, and an unknown author depends on that '
        'more than on anything else. A few honest lines are enough. Leave them wherever you '
        'bought the book; the direct links for Amazon are below.',
        'Write a review:'),
 'de': ('EIN PAAR ZEILEN', 'Ein Buch ausgelesen?',
        'Die Händler zeigen vor allem, was gelesen und besprochen wird, und wer noch keinen Namen '
        'hat, kann sich auf wenig anderes verlassen. Ein paar ehrliche Zeilen reichen. Schreiben '
        'Sie sie dort, wo Sie das Buch gekauft haben; für Amazon stehen die Links unten.',
        'Rezension schreiben:'),
 'es': ('UNAS LÍNEAS', '¿Has terminado un libro?',
        'Las tiendas enseñan sobre todo lo que se lee y se comenta, y quien todavía no tiene '
        'nombre depende de eso más que de nada. Bastan unas líneas sinceras. Déjalas donde '
        'compraste el libro; abajo están los enlaces directos de Amazon.',
        'Escribe una reseña:'),
}


# ---- bericht bij deel 7: aanmelden per mail, geen mailingdienst (zie privacyverklaring) ----
ADRES = 'info@lowlandspress.com'
NIEUWS = {
 'nl': ('DEEL ZEVEN', 'Als eerste weten wanneer Ze Zag Hem Rennen verschijnt?',
        'Stuur een mail met het onderwerp ‘Deel 7’. U krijgt één bericht zodra het boek te koop '
        'is, en daarna alleen bij een volgend deel. Afmelden kan met één mail.',
        'Mail ‘Deel 7’', 'Deel 7',
        'Graag een bericht als Ze Zag Hem Rennen verschijnt.'),
 'en': ('BOOK SEVEN', 'Want to know first when She Saw Him Run comes out?',
        'Send an email with the subject ‘Book 7’. You get one message when the book goes on '
        'sale, and after that only when the next one does. One email takes you off the list.',
        'Email ‘Book 7’', 'Book 7',
        'Please let me know when She Saw Him Run comes out.'),
 'de': ('BAND SIEBEN', 'Als Erste erfahren, wann Sie sah ihn rennen erscheint?',
        'Schicken Sie eine E-Mail mit dem Betreff „Band 7“. Sie erhalten eine Nachricht, sobald das '
        'Buch erhältlich ist, und danach nur beim nächsten Band. Abmelden geht mit einer E-Mail.',
        'E-Mail „Band 7“', 'Band 7',
        'Bitte benachrichtigen Sie mich, wenn Sie sah ihn rennen erscheint.'),
 'es': ('LIBRO SIETE', '¿Quieres saber antes que nadie cuándo sale Ella lo vio correr?',
        'Envía un correo con el asunto «Libro 7». Recibirás un único aviso cuando el libro esté a la '
        'venta, y después solo con el siguiente. Para darte de baja basta un correo.',
        'Escribe «Libro 7»', 'Libro 7',
        'Avisadme cuando salga Ella lo vio correr, por favor.'),
}


def nieuwsblok(taal):
    """Aanmelding voor bericht bij deel 7, als mailto-link met vast onderwerp."""
    from urllib.parse import quote
    eyebrow, kop, tekst, knop, onderwerp, body = NIEUWS[taal]
    href = 'mailto:%s?subject=%s&body=%s' % (ADRES, quote(onderwerp), quote(body))
    return ('<section class="nieuws" id="nieuws" aria-labelledby="nieuws-titel">'
            '<div class="eyebrow">%s</div><h2 id="nieuws-titel">%s</h2><p>%s</p>'
            '<div class="nieuws-knoppen"><a class="primary" href="%s">%s</a>'
            '<a class="instagram" href="https://www.instagram.com/cmr.thorne/" target="_blank" rel="noreferrer">'
            '<span aria-hidden="true">\u25ce</span> %s</a></div></section>'
            % (e(eyebrow), e(kop), e(tekst), e(href), e(knop), e(UI[taal]['volgOpInstagram'])))


# ---- kopje Auteurs: één kaart per auteur, elk in de eigen letter en kleur ----
STANDAARD = json.load(open(os.path.join(HIER, '_standaard.json'), encoding='utf-8'))
AUTEURS_KOP = {'nl': 'Auteurs', 'en': 'Authors', 'de': 'Autoren', 'es': 'Autores'}
# klasse, naam, doel per taal, omslag, en per taal: genre, titel, tekst, link
AUTEURS = [
 {'klasse': 'thorne', 'naam': 'C.M.R. Thorne', 'doel': lambda t: '#thorne',
  'omslag': lambda t: 'covers/%s-1.jpg' % t,
  'nl': ('Psychologische thrillers', 'De Thorne-thrillers',
         'Zeven zaken met rechercheur Saskia Bruins. Zes delen zijn verkrijgbaar, het zevende is in voorbereiding.',
         'Naar de boeken'),
  'en': ('Psychological thrillers', 'The Thorne thrillers',
         'Seven cases with detective Saskia Bruins. Six books are available, the seventh is in progress.',
         'Go to the books'),
  'de': ('Psychothriller', 'Die Thorne-Thriller',
         'Sieben Fälle mit Ermittlerin Saskia Bruins. Sechs Bände sind erhältlich, der siebte ist in Arbeit.',
         'Zu den Büchern'),
  'es': ('Thrillers psicológicos', 'Los thrillers de Thorne',
         'Siete casos con la investigadora Saskia Bruins. Seis libros ya están a la venta y el séptimo está en preparación.',
         'Ir a los libros')},
 {'klasse': 'nora', 'naam': 'Nora Stille', 'doel': lambda t: 'nora-stille/',
  'omslag': lambda t: 'covers/nora-stille-1-%s.jpg' % t,
  'nl': ('Psychologische spanning', 'Zolang ik voor je zorg',
         'Spanning bij daglicht, verteld door één vrouw in één huis. Nu verkrijgbaar als e-book.',
         'Naar Nora Stille'),
  'en': ('Psychological suspense', 'While I Look After You',
         'Suspense in broad daylight, told by one woman in one house. Out now as an e-book.',
         'Go to Nora Stille'),
  'de': ('Psychologische Spannung', 'Solange ich für dich sorge',
         'Spannung bei Tageslicht, erzählt von einer Frau in einem Haus. Jetzt als E-Book erhältlich.',
         'Zu Nora Stille'),
  'es': ('Suspense psicológico', 'Mientras yo te cuide',
         'Suspense a plena luz del día, contado por una mujer en una casa. Ya a la venta en ebook.',
         'Ir a Nora Stille')},
 {'klasse': 'standaard', 'naam': 'Cristian Bergwerff',
  'doel': lambda t: STANDAARD[t]['map'] if t == 'nl' else STANDAARD[t]['map'][len(t) + 1:],
  'omslag': lambda t: 'covers/standaard-%s.jpg' % t,
  **{t: (g, STANDAARD[t]['titel'], STANDAARD[t]['home_tekst'], STANDAARD[t]['home_link'])
     for t, g in (('nl', 'Non-fictie'), ('en', 'Non-fiction'), ('de', 'Sachbuch'), ('es', 'No ficción'))}},
 {'klasse': 'lucas', 'naam': 'Lucas',
  'doel': lambda t: ('' if t == 'nl' else '../') + 'hoe-adhd-voor-mij-voelt/',
  'omslag': lambda t: 'covers/lucas-adhd-nl.jpg',
  'nl': ('Kinderboek · vanaf 8 jaar', 'Hoe ADHD voor mij voelt',
         'Lucas laat zien wat anderen niet kunnen zien: de storm in zijn hoofd, de grote gevoelens en de kracht die daarin verstopt zit.',
         'Over het boek'),
  'en': ('Children’s book · ages 8 and up', 'Hoe ADHD voor mij voelt',
         'Lucas shows what others cannot see: the storm in his head, the big feelings and the strength hidden inside them. In Dutch only.',
         'About the book (in Dutch)'),
  'de': ('Kinderbuch · ab 8 Jahren', 'Hoe ADHD voor mij voelt',
         'Lucas zeigt, was andere nicht sehen können: den Sturm in seinem Kopf, die großen Gefühle und die Kraft, die darin steckt. Nur auf Niederländisch.',
         'Über das Buch (auf Niederländisch)'),
  'es': ('Libro infantil · a partir de 8 años', 'Hoe ADHD voor mij voelt',
         'Lucas muestra lo que otros no pueden ver: la tormenta en su cabeza, las grandes emociones y la fuerza que esconden. Solo en neerlandés.',
         'Sobre el libro (en neerlandés)')},
]


def auteursblok(taal, voor):
    """Overzicht van alle auteurs van het fonds, met een link naar hun boeken."""
    kaarten = ''
    for a in AUTEURS:
        genre, titel, tekst, link = a[taal]
        kaarten += ('<li><a class="auteur auteur-%s" href="%s"><img src="%s%s" alt="" width="800" height="1280" loading="lazy"/>'
                    '<span class="auteur-tekst"><span class="auteur-genre">%s</span><strong class="auteur-naam">%s</strong>'
                    '<span class="auteur-titel">%s</span><span class="auteur-p">%s</span>'
                    '<span class="auteur-link">%s</span></span></a></li>'
                    % (a['klasse'], a['doel'](taal), voor, a['omslag'](taal), e(genre), e(a['naam']),
                       e(titel), e(tekst), e(link)))
    return ('<section class="auteurs" id="auteurs" aria-labelledby="auteurs-titel"><h2 id="auteurs-titel">%s</h2>'
            '<ul class="auteurs-lijst">%s</ul></section>' % (e(AUTEURS_KOP[taal]), kaarten))


def recensieblok(taal):
    """Sectie met het recensieverzoek plus een directe recensielink per editie."""
    eyebrow, kop, tekst, label = RECENSIE[taal]
    links = []
    for b in BOEKEN:
        if b['n'] in EXTRA:
            continue
        ed = b['ed'][taal]
        adres = (ed.get('links') or {}).get('amazon')
        if not adres:
            continue
        markt = adres.split('/dp/')[0]
        asin = adres.rsplit('/', 1)[-1]
        links.append('<a href="%s/review/create-review?asin=%s" target="_blank" rel="noreferrer">'
                     '%s<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg></a>' % (markt, asin, e(ed['titel'])))
    if not links:
        return ''
    return ('<section class="recensie" aria-labelledby="recensie-titel">'
            '<div class="eyebrow">%s</div><h2 id="recensie-titel">%s</h2><p>%s</p>'
            '<p class="recensie-label">%s</p><div class="recensie-links">%s</div></section>'
            % (e(eyebrow), e(kop), e(tekst), e(label), ''.join(links)))


# ---- kerstaanbieding (20-12-2026 t/m 3-1-2027) ----
# Het blok verdwijnt vanzelf: KERST_TOT staat als data-attribuut in de HTML en een
# klein script verbergt het vanaf die dag. Na afloop KERST op {} zetten en opnieuw bouwen.
KERST_TOT = '2027-01-04'
# Duits loopt langer: Das Haus sieht alles staat in de winkels t/m 31-1-2027 op 0,99.
KERST_TOT_TAAL = {'de': '2027-02-01'}
KERST = {
 'nl': ('KERSTAANBIEDING · T/M 3 JANUARI', 'Begin bij dossier 01 voor €0,99.',
        'Het Huis Weet Het, het eerste deel van de Thorne-thrillers, kost als e-book tijdelijk '
        '€0,99 in plaats van €4,99. Het nieuwste deel, Bekend Gezicht, staat op €2,99. Voor wie '
        'een e-reader of een cadeaubon onder de boom vond.',
        [(1, 'Het Huis Weet Het · €0,99'), (6, 'Bekend Gezicht · €2,99')],
        'Actieprijs voor de e-books, bij Amazon en de andere winkels. Paperbacks houden hun gewone prijs.'),
 'en': ('CHRISTMAS OFFER · UNTIL 3 JANUARY', 'Start with case file 01 for $0.99.',
        'The House Never Lies, the first Thorne thriller, is a $0.99 ebook for a limited time '
        '(£0.99 in the UK, €0.99 in Europe; normally $4.99). The newest book, Familiar Face, '
        'is $2.99. For anyone who found an e-reader or a gift card under the tree.',
        [(1, 'The House Never Lies · $0.99'), (6, 'Familiar Face · $2.99')],
        'Sale price for the ebooks, on Amazon and other stores. Paperbacks keep their regular price.'),
 'de': ('JANUAR-ANGEBOT · BIS 31. JANUAR', 'Fangen Sie mit Akte 01 an, für 0,99 €.',
        'Das Haus sieht alles, der erste Thorne-Thriller, kostet als E-Book bis 31. Januar 0,99 € '
        'statt 4,99 €.',
        [(1, 'Thalia / tolino · 0,99 €', 'thalia'), (1, 'Amazon · 0,99 €')],
        'Aktionspreis für das E-Book, in allen Shops gleich. Taschenbücher behalten ihren regulären Preis.'),
 'es': ('OFERTA DE NAVIDAD · HASTA EL 3 DE ENERO', 'Empieza por el expediente 01 por 0,99 €.',
        'La Casa Lo Ve Todo, el primer thriller de Thorne, cuesta 0,99 € en ebook por tiempo '
        'limitado, en lugar de 4,99 €. Para quien haya encontrado un lector electrónico o una '
        'tarjeta regalo bajo el árbol.',
        [(1, 'La Casa Lo Ve Todo · 0,99 €')],
        'Precio de oferta para el ebook, en Amazon y otras tiendas. Las ediciones en papel mantienen su precio habitual.'),
}


# korte regel direct onder de opening, met een sprong naar het hele kerstblok bij Thorne
KERST_REGEL = {
 'nl': ('Kerstaanbieding t/m 3 januari', 'Het Huis Weet Het als e-book voor €0,99'),
 'en': ('Christmas offer until 3 January', 'The House Never Lies, $0.99 ebook'),
 'de': ('Angebot bis 31. Januar', 'Das Haus sieht alles als E-Book für 0,99 €'),
 'es': ('Oferta de Navidad hasta el 3 de enero', 'La Casa Lo Ve Todo en ebook por 0,99 €'),
}


THALIA = json.load(open(os.path.join(HIER, '_thalia.json'), encoding='utf-8'))


def thalia(n):
    nummer = THALIA.get(str(n))
    return 'https://www.thalia.de/shop/home/artikeldetails/' + nummer if nummer else None


def kerstregel(taal):
    if not KERST.get(taal):
        return ''
    kop, tekst = KERST_REGEL[taal]
    return ('<a class="kerstregel" href="#kerst" data-tot="%s"><strong>%s</strong><span>%s</span></a>'
            % (KERST_TOT_TAAL.get(taal, KERST_TOT), e(kop), e(tekst)))


def kerstblok(taal):
    """Kerstaanbieding boven de Thorne-boeken; verbergt zichzelf (en de regel onder de
    opening) na KERST_TOT."""
    d = KERST.get(taal)
    if not d:
        return ''
    eyebrow, kop, tekst, knoppen, klein = d
    per_n = {b['n']: b for b in BOEKEN if b['n'] not in EXTRA}
    links = []
    for i, (n, label, *winkel) in enumerate(knoppen):
        adres = (thalia(n) if winkel == ['thalia']
                 else (per_n[n]['ed'][taal].get('links') or {}).get('amazon'))
        if not adres:
            continue
        links.append('<a class="%s" href="%s" target="_blank" rel="noreferrer">%s<span aria-hidden="true"> ↗</span></a>'
                     % ('primary' if i == 0 else 'secundair', e(adres), e(label)))
    return ('<section class="kerst" id="kerst" data-tot="%s" aria-labelledby="kerst-titel">'
            '<div class="eyebrow">%s</div><h2 id="kerst-titel">%s</h2><p>%s</p>'
            '<div class="kerst-knoppen">%s</div><p class="kerst-klein">%s</p></section>'
            '<script>document.querySelectorAll("[data-tot]").forEach(function(k){'
            'if(new Date()>=new Date(k.getAttribute("data-tot")+"T00:00:00"))k.hidden=true;});</script>'
            % (KERST_TOT_TAAL.get(taal, KERST_TOT), e(eyebrow), e(kop), e(tekst), ''.join(links), e(klein)))


def kaart(taal, boek, voor):
    """Eén dossierkaart. `voor` is '' voor de hoofdmap, '../' voor een taalmap."""
    ui = UI[taal]
    n = boek['n']
    nr = '%02d' % n
    if n in EXTRA:
        x = EXTRA[n]
        titel, pitch, status = x[taal]
        mockup = (x.get('mockups') or {}).get(taal)
        if mockup:
            beeld = ('<img src="%s%s" alt="%s, C.M.R. Thorne" class="cover mockup" '
                     'width="1122" height="1402" loading="lazy"/>'
                     % (voor, mockup, e(titel)))
        elif x['omslag']:
            beeld = ('<img src="%scovers/%s-%d.jpg" alt="%s, C.M.R. Thorne" class="cover" width="625" height="1000" loading="lazy"/>'
                     % (voor, taal, n, e(titel)))
        else:
            beeld = ('<div class="cover-volgt" aria-label="%s"><span>%s</span></div>'
                     % (e(LABEL[x['status']][taal]), OMSLAG_VOLGT[taal]))
        vl = (x.get('links') or {}).get(taal) or {}
        if vl.get('paperback'):
            knop = ('<a class="primary" href="%s" target="_blank" rel="noreferrer">%s<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg></a>'
                    '<div class="format-group" aria-label="%s"><a href="%s" target="_blank" rel="noreferrer">%s</a></div>'
                    % (vl['paperback'], e(ui['bekijkOpAmazon']), e(ui['paperback']),
                       vl['paperback'], e(ui['paperback'])))
            merk = '<span class="availability"><i></i>%s</span>' % e(ui['nuVerkrijgbaar'])
        else:
            knop = ''
            merk = '<span class="availability upcoming"><i></i>%s</span>' % e(LABEL[x['status']][taal])
        meer = SLUGS.get('%d-%s' % (n, taal))
        if meer:
            knop += '<a class="meer" href="%s%s">%s</a>' % (voor, meer, e(MEER[taal]))
        return ('<article class="book"><div class="cover-wrap"><span class="case-number">%s %s</span>%s</div>'
                '<div class="book-copy">%s<h2>%s</h2><p>%s</p>%s<p class="status-regel">%s</p></div></article>'
                % (e(ui['dossier']), nr, beeld, merk, e(titel), e(pitch), knop, e(status)))

    ed = boek['ed'][taal]
    titel, pitch, links = ed['titel'], ed['pitch'], ed['links']
    mock = (boek.get('mockups') or {}).get(taal) or (boek.get('mockup') if taal == 'nl' else None)
    if mock:
        beeld = '<img src="%s%s" alt="%s, C.M.R. Thorne" class="cover mockup"/>' % (voor, mock, e(titel))
    else:
        beeld = ('<img src="%scovers/%s-%d.jpg" alt="%s, C.M.R. Thorne" class="cover" width="625" height="1000" loading="lazy"/>'
                 % (voor, taal, n, e(titel)))

    knoppen = []
    if not links.get('amazon') and links.get('paperback'):
        # Editie die alleen als paperback te koop is: dan is dat de hoofdknop.
        knoppen.append('<a class="primary" href="%s" target="_blank" rel="noreferrer">%s<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg></a>'
                       % (links['paperback'], e(ui['bekijkOpAmazon'])))
        knoppen.append('<div class="format-group" aria-label="%s"><a href="%s" target="_blank" rel="noreferrer">%s</a></div>'
                       % (e(ui['paperback']), links['paperback'], e(ui['paperback'])))
    if links.get('amazon'):
        knoppen.append('<a class="primary" href="%s" target="_blank" rel="noreferrer">%s<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg></a>'
                       % (links['amazon'], e(ui['bekijkOpAmazon'])))
        uitvoeringen = ['<a href="%s" target="_blank" rel="noreferrer">%s</a>' % (links['amazon'], e(ui['ebook']))]
        if links.get('paperback'):
            uitvoeringen.append('<a href="%s" target="_blank" rel="noreferrer">%s</a>'
                                % (links['paperback'], e(ui['paperback'])))
        knoppen.append('<div class="format-group" aria-label="%s">%s</div>'
                       % (e(ui['ebook']), ''.join(uitvoeringen)))
    winkels = []
    if taal == 'de' and thalia(n):
        winkels.append('<a href="%s" target="_blank" rel="noreferrer">Thalia / tolino<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg></a>'
                       % thalia(n))
    if links.get('overig'):
        winkels.append('<a href="%s" target="_blank" rel="noreferrer">%s<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg></a>'
                       % (links['overig'], e(ui['andereWinkels'])))
    if links.get('googleplay'):
        winkels.append('<a href="%s" target="_blank" rel="noreferrer">Google Play<svg class="pijl" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M2.6 7.4 7.4 2.6M3.8 2.6h3.6v3.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg></a>'
                       % links['googleplay'])
    if winkels:
        knoppen.append('<div class="store-group" aria-label="%s">%s</div>' % (e(ui['andereWinkels']), ''.join(winkels)))

    meer = SLUGS.get('%d-%s' % (n, taal))
    if meer:
        knoppen.append('<a class="meer" href="%s%s">%s%s</a>' % (voor, meer, e(MEER[taal]), ''))
    return ('<article class="book"><div class="cover-wrap"><span class="case-number">%s %s</span>%s</div>'
            '<div class="book-copy"><span class="availability"><i></i>%s</span><h2>%s</h2><p>%s</p>%s</div></article>'
            % (e(ui['dossier']), nr, beeld, e(ui['nuVerkrijgbaar']), e(titel), e(pitch), ''.join(knoppen)))

def hreflangs():
    r = ['<link rel="alternate" hreflang="%s" href="%s"/>'
         % (HREF[t], BASIS if t == 'nl' else BASIS + t + '/') for t in TALEN]
    r.append('<link rel="alternate" hreflang="x-default" href="%s"/>' % BASIS)
    return ''.join(r)

def taalnav(actief, voor):
    stuk = []
    for t in TALEN:
        doel = (voor or './') if t == 'nl' else (voor + t + '/')
        if t == 'nl' and not voor:
            doel = './'
        if t == actief:
            stuk.append('<a class="active" aria-current="page" href="%s">%s</a>' % (doel, t.upper()))
        else:
            stuk.append('<a class="" hreflang="%s" href="%s">%s</a>' % (HREF[t], doel, t.upper()))
    return '<nav class="languages" aria-label="Language">%s</nav>' % ''.join(stuk)

def voet(taal, voor):
    """De zakelijke pagina's staan in dezelfde map als de voorpagina van die taal."""
    paden = PAGINAS[taal]
    labels = PAGINA_LABEL[taal]
    links = ''.join('<a href="%s">%s</a>' % (p, e(l)) for p, l in zip(paden, labels))
    return ('<footer><a href="%s" target="_blank" rel="noreferrer" class="instagram">%s</a>'
            '<nav class="voetlinks" aria-label="%s">%s</nav><p>%s</p>'
            '<p class="voet-kvk">%s</p></footer>'
            % (X[taal]['url'], e(X[taal]['label']), e(labels[0]), links, e(VOET[taal]),
               e(VOETREGEL[taal])))


def schema(taal):
    delen = []
    for b in BOEKEN:
        t = EXTRA[b['n']][taal][0] if b['n'] in EXTRA else b['ed'][taal]['titel']
        deel = {"@type": "Book", "name": t, "position": b['n'],
                "author": {"@type": "Person", "name": "C.M.R. Thorne"},
                "inLanguage": LOCALE[taal].replace('_', '-')}
        pad = SLUGS.get('%d-%s' % (b['n'], taal))
        if pad:
            deel["url"] = BASIS + pad
        delen.append(deel)
    reeks = {"@context": "https://schema.org", "@type": "BookSeries", "name": "Thorne Thrillers",
             "genre": GENRE[taal],
             "url": BASIS if taal == 'nl' else BASIS + taal + '/',
             "author": {"@type": "Person", "name": "C.M.R. Thorne",
                        "sameAs": ["https://www.instagram.com/cmr.thorne/"]},
             "publisher": {"@type": "Organization", "name": "Lowlands Press"},
             "inLanguage": [LOCALE[t].replace('_', '-') for t in TALEN], "hasPart": delen}
    return '<script type="application/ld+json">%s</script>' % json.dumps(reeks, ensure_ascii=False)

# ---------------------------------------------------------------- bouwen
# Vaste bron. Nooit index.html lezen: dat is de uitvoer, en dan stapelt elke draai zich op.
bron = open(os.path.join(HIER, '_sjabloon.html'), encoding='utf-8').read()

def bouw(taal):
    voor = '' if taal == 'nl' else '../'
    h = bron
    ui = UI[taal]

    # kaarten
    a = h.find('<section class="shelf"')
    b = h.find('<section class="series-note"')
    assert a != -1 and b > a, 'shelf of reeksblok niet gevonden in het sjabloon'
    kaarten = ''.join(kaart(taal, bk, voor) for bk in BOEKEN)
    h = h[:a] + '<section class="shelf" aria-label="%s">%s</section>' % (e(ui['heroSub']), kaarten) + h[b:]

    # opening: de uitgeverij, dan de auteurs, en daaronder het Thorne-deel met eigen kop
    a = h.find('<section class="intro"'); b = h.find('</section>', a) + 10
    h = h[:a] + ('<section class="intro" id="top"><div class="eyebrow">%s</div><h1>%s</h1>'
                 '<p class="uitleg">%s</p>%s</section>'
                 % (*map(e, OPENING[taal]), kerstregel(taal))
                 + auteursblok(taal, voor)
                 + '<section class="thornekop" id="thorne"><div class="eyebrow">%s</div><h2>%s</h2>'
                   '<p class="uitleg">%s</p></section>' % tuple(map(e, THORNE[taal]))
                 + kerstblok(taal)) + h[b:]

    # feitenblok: zonder eigen kop (die staat in het Thorne-deel) en vóór de boekenlijst
    a = h.find('<section class="series-note"'); b = h.find('</section>', a) + 10
    talentekst = (KOP[taal][2] if taal != 'nl' else
                  'De eerste zes delen zijn verkrijgbaar in het Nederlands, Engels, Duits '
                  'en Spaans. Het aanbod van e-book en print verschilt per winkel en taal.')
    feiten = ('<section class="series-note" id="series"><dl class="series-facts">'
              '<div><dt>%s</dt><dd>%s</dd></div><div><dt>%s</dt><dd>%s</dd></div>'
              '<div><dt>%s</dt><dd>%s</dd></div><div><dt>%s</dt><dd>%s</dd></div></dl></section>'
              % (e(ui['leesvolgordeKop']), e(ui['leesvolgordeTekst']),
                 e(ui['talenKop']), e(talentekst),
                 e(ui['auteurKop']), e(ui['auteurTekst']),
                 e(ui['rodeDraadKop']), e(ui['rodeDraadTekst'])))
    h = h[:a] + h[b:]                                   # oude plek leeghalen
    j = h.find('<section class="shelf"')
    h = h[:j] + feiten + ('<p class="kiesboek">%s</p>' % e(ui['heroSub'])) + h[j:]

    # bericht bij deel 7, direct na de boekenplank
    j = h.find('<section class="series-note"')
    j = h.find('</section>', h.find('<section class="shelf"', j)) + 10
    h = h[:j] + nieuwsblok(taal) + h[j:]

    # recensieverzoek, achter het reeksblok
    rb = recensieblok(taal)
    if rb:
        merk = '<footer>'
        j = h.rfind(merk)
        h = h[:j] + rb + h[j:]

    # taalnav en voet
    a = h.find('<nav class="languages"'); b = h.find('</nav>', a) + 6
    h = h[:a] + taalnav(taal, voor) + h[b:]
    a = h.rfind('<footer'); b = h.find('</footer>', a) + 9
    h = h[:a] + voet(taal, voor) + h[b:]

    # merkverwijzing in de kop van de pagina
    h = h.replace('<a class="brand" href="#top"', '<a class="brand" href="%s"' % (voor + 'index.html' if voor else '#top'), 1)

    titel, oms = META[taal]
    h = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % e(titel), h)
    for naam in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        h = re.sub(r'<meta %s content="[^"]*"/>' % naam, '<meta %s content="%s"/>' % (naam, e(oms)), h)
    for naam in ('property="og:title"', 'name="twitter:title"'):
        h = re.sub(r'<meta %s content="[^"]*"/>' % naam, '<meta %s content="%s"/>' % (naam, e(titel)), h)
    if taal != 'nl':
        h = h.replace('<meta property="og:locale" content="nl_NL"/>',
                      '<meta property="og:locale" content="%s"/>' % LOCALE[taal])
        h = h.replace('<meta property="og:url" content="https://lowlandspress.com"/>',
                      '<meta property="og:url" content="%s%s/"/>' % (BASIS, taal))
        h = h.replace('<link rel="canonical" href="https://lowlandspress.com/"/>',
                      '<link rel="canonical" href="%s%s/"/>' % (BASIS, taal))
        h = h.replace('<html lang="nl">', '<html lang="%s">' % taal)
        # paden een niveau omhoog
        for pad in ('css/', 'img/', 'covers/', 'mockups/', 'fonts/'):
            h = h.replace('href="%s' % pad, 'href="../%s' % pad)
            h = h.replace('src="%s' % pad, 'src="../%s' % pad)
            h = h.replace('url(%s' % pad, 'url(../%s' % pad)

    # schema vervangen (de BookSeries, niet het organisatieblok)
    a = h.find('<script type="application/ld+json">{"@context":"https://schema.org","@type":"BookSeries"')
    if a == -1:
        a = h.rfind('<script type="application/ld+json">')
    b = h.find('</script>', a) + 9
    h = h[:a] + schema(taal) + h[b:]

    # hreflang: eerst alle oude verwijzingen weg (het sjabloon bevatte ze al vijf keer), dan één set
    h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', h)
    h = h.replace('<link rel="canonical"', hreflangs() + '<link rel="canonical"', 1)
    return h

for taal in TALEN:
    doel = os.path.join(HIER, 'index.html') if taal == 'nl' else os.path.join(HIER, taal, 'index.html')
    os.makedirs(os.path.dirname(doel), exist_ok=True)
    open(doel, 'w', encoding='utf-8').write(bouw(taal))
    print('%s -> %s' % (taal, os.path.relpath(doel, HIER)))
