#!/usr/bin/env python3
"""Verkoophulp op de boekpagina's van Thorne. Draaien NA bouw-boekpaginas.py, VOOR bouw-analytics.py.

Zet op elke boekpagina:
  - een koopblok en het volgende deel direct na het leesfragment;
  - de actieprijs uit ACTIE, die vanzelf terugspringt naar de gewone prijs op ACTIE_TOT;
  - een knop naar Thalia op de Duitse pagina's;
  - een verwijzing naar de logboekpuzzel bij deel 1.
Bouwt ook de logboekpuzzel zelf (vier talen). Alles staat tussen merktekens, dus het script
mag vaker draaien zonder te stapelen. Regels in de puzzel komen uit de proloog en hoofdstuk 1,
dezelfde bladzijden die al als leesfragment op de site staan.
"""
import html, json, os, re

HIER = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HIER, '_slugs.json'), encoding='utf-8'))
TALEN = ('nl', 'en', 'de', 'es')
CSSV = 11

# Kerstactie: prijzen gelijk aan KERST in bouw-talen.py. Na afloop ACTIE leegmaken.
# Een langere einddatum per boek kan in ACTIE_TOT (tekst: actie_lang).
ACTIE_TOT = {}  # bijv. {(1, 'de'): '2027-02-01'}; pas invullen als de winkels zover staan
ACTIE_TOT_GEWOON = '2027-01-04'
ACTIE = {(1, 'nl'): '€ 0,99', (1, 'en'): '$0.99', (1, 'de'): '€ 0,99', (1, 'es'): '€ 0,99',
         (6, 'nl'): '€ 2,99', (6, 'en'): '$2.99', (6, 'de'): '€ 2,99'}
THALIA = {1: 'A1080930333', 2: 'A1081344629', 3: 'A1081570223',
          4: 'A1081855212', 5: 'A1082043328', 6: 'A1082814405'}

UI = {
 'nl': dict(verder='Verder lezen?', zin='Dit was het begin van %s. De rest lees je hier:',
            volgend='Hierna: deel %d', opnieuw='Begin bij deel 1', bekijk='Bekijk dit boek',
            actie='Actieprijs t/m 3 januari.', puzzel='Lees het logboek van die nacht',
            puzzelzin='Drie vragen, één minuut. Zie jij wat er niet klopt?'),
 'en': dict(verder='Keep reading?', zin='That was the opening of %s. Read the rest here:',
            volgend='Up next: book %d', opnieuw='Start with book 1', bekijk='See this book',
            actie='Sale price until 3 January.', puzzel='Read the log of that night',
            puzzelzin='Three questions, one minute. Can you see what doesn’t add up?'),
 'de': dict(verder='Weiterlesen?', zin='Das war der Anfang von %s. Den Rest lesen Sie hier:',
            volgend='Danach: Band %d', opnieuw='Mit Band 1 beginnen', bekijk='Zum Buch',
            actie='Aktionspreis bis 3. Januar.', actie_lang='Aktionspreis bis 31. Januar.', puzzel='Lesen Sie das Protokoll dieser Nacht',
            puzzelzin='Drei Fragen, eine Minute. Sehen Sie, was nicht stimmt?'),
 'es': dict(verder='¿Quieres seguir leyendo?', zin='Este era el comienzo de %s. El resto, aquí:',
            volgend='Después: libro %d', opnieuw='Empieza por el libro 1', bekijk='Ver este libro',
            actie='Precio de oferta hasta el 3 de enero.', puzzel='Lee el registro de aquella noche',
            puzzelzin='Tres preguntas, un minuto. ¿Ves lo que no encaja?'),
}

PUZZEL_PAD = {'nl': 'logboek.html', 'en': 'en/house-log.html',
              'de': 'de/hausprotokoll.html', 'es': 'es/registro.html'}
P = {
 'nl': dict(
  titel='Het logboek van 03:12', omschrijving='Het huis schreef die nacht alles op. Lees het logboek uit Het Huis Weet Het en zoek de regel die niet kan kloppen. Drie vragen, één minuut.',
  eyebrow='Uit Het Huis Weet Het', intro='Een vrouw ligt onder aan de trap. Haar man sliep. Zijn dochter ook. Maar het huis schreef alles op. Tik in het logboek de juiste regel aan.',
  log=['beweging overloop', 'keukenlamp uit', 'storing sensor achterdeur', 'laatste beweging in de hal', 'gegevens gewist in meterkast', 'thermostaat 18,5 graden', 'voordeur geopend', 'voordeur vergrendeld'],
  vragen=[('Marit maakte haar laatste rondje door het huis. Welke regel is haar laatste spoor in de keuken?', 'Klopt. Daarna duurt het nog negen minuten tot de eerste storing.'),
          ('De politie las de kast in de meterkast uit en vond na 02:44 niets meer. Wanneer is dat gebeurd?', 'Klopt. Alleen bewaarde de fabrikant een kopie. Dat wist bijna niemand.'),
          ('Daniël sliep. Zijn dochter sliep. Marit bewoog niet meer. Welke deur kan dan niet zijn opengegaan?', 'Klopt. Geen braak, en om 03:14 zat hij weer op slot.')],
  vraag='Vraag %d van 3', fout='Nee. Kijk nog eens naar de tijden.', verder='Volgende vraag',
  slotkop='Je ziet wat de politie miste.', slot='Om 03:12 ging de voordeur open. Wie dat was, staat niet in het logboek. Wel in het boek.',
  lees='Lees gratis het begin', deel='Stuur de puzzel door', gekopieerd='Link gekopieerd', koop='E-book', alle='Alle boeken'),
 'en': dict(
  titel='The 3:12 log', omschrijving='The house wrote everything down that night. Read the log from The House Never Lies and find the line that can’t be right. Three questions, one minute.',
  eyebrow='From The House Never Lies', intro='A woman lies at the bottom of the stairs. Her husband was asleep. So was his daughter. But the house wrote everything down. Tap the right line in the log.',
  log=['motion, upstairs landing', 'kitchen light off', 'back-door sensor fault', 'last motion in the hallway', 'data erased, utility closet', 'thermostat 18.5 degrees', 'front door opened', 'front door locked'],
  vragen=[('Marit made her last round through the house. Which line is her last trace in the kitchen?', 'Right. Nine minutes later comes the first fault.'),
          ('The police read out the box in the utility closet and found nothing after 02:44. When did that happen?', 'Right. But the manufacturer kept a copy. Almost nobody knew that.'),
          ('Daniël was asleep. His daughter was asleep. Marit was no longer moving. Which door can’t have opened?', 'Right. No forced entry, and at 03:14 it was locked again.')],
  vraag='Question %d of 3', fout='No. Take another look at the times.', verder='Next question',
  slotkop='You see what the police missed.', slot='At 3:12 a.m., the front door opened. The log doesn’t say who it was. The book does.',
  lees='Read the opening for free', deel='Send this puzzle to a friend', gekopieerd='Link copied', koop='Ebook', alle='All books'),
 'de': dict(
  titel='Das Protokoll von 3:12 Uhr', omschrijving='Das Haus hat in jener Nacht alles aufgeschrieben. Lesen Sie das Protokoll aus Das Haus sieht alles und finden Sie die Zeile, die nicht stimmen kann.',
  eyebrow='Aus Das Haus sieht alles', intro='Eine Frau liegt unten an der Treppe. Ihr Mann schlief. Seine Tochter auch. Aber das Haus hat alles aufgeschrieben. Tippen Sie im Protokoll auf die richtige Zeile.',
  log=['Bewegung, oberer Flur', 'Küchenlampe aus', 'Störung Sensor Hintertür', 'letzte Bewegung im Flur', 'Daten gelöscht, Technikschrank', 'Thermostat 18,5 Grad', 'Haustür geöffnet', 'Haustür verriegelt'],
  vragen=[('Marit machte ihre letzte Runde durchs Haus. Welche Zeile ist ihre letzte Spur in der Küche?', 'Richtig. Neun Minuten später kommt die erste Störung.'),
          ('Die Polizei hat den Hub im Technikschrank ausgelesen und nach 02:44 nichts mehr gefunden. Wann ist das passiert?', 'Richtig. Nur hat der Hersteller eine Kopie behalten. Das wusste fast niemand.'),
          ('Daniël schlief. Seine Tochter schlief. Marit bewegte sich nicht mehr. Welche Tür kann dann nicht aufgegangen sein?', 'Richtig. Kein Einbruch, und um 03:14 war sie wieder verriegelt.')],
  vraag='Frage %d von 3', fout='Nein. Sehen Sie sich die Uhrzeiten noch einmal an.', verder='Nächste Frage',
  slotkop='Sie sehen, was die Polizei übersehen hat.', slot='Um 3:12 Uhr ging die Haustür auf. Wer das war, steht nicht im Protokoll. Aber im Buch.',
  lees='Den Anfang kostenlos lesen', deel='Rätsel weiterschicken', gekopieerd='Link kopiert', koop='E-Book', alle='Alle Bücher'),
 'es': dict(
  titel='El registro de las 3:12', omschrijving='La casa lo anotó todo aquella noche. Lee el registro de La Casa Lo Ve Todo y encuentra la línea que no puede ser cierta. Tres preguntas, un minuto.',
  eyebrow='De La Casa Lo Ve Todo', intro='Una mujer yace al pie de la escalera. Su marido dormía. La hija de él, también. Pero la casa lo anotó todo. Toca la línea correcta del registro.',
  log=['movimiento, rellano', 'luz de la cocina apagada', 'fallo del sensor, puerta trasera', 'último movimiento en el recibidor', 'datos borrados, cuarto de contadores', 'termostato 18,5 grados', 'puerta de la calle abierta', 'puerta de la calle bloqueada'],
  vragen=[('Marit hizo su última ronda por la casa. ¿Qué línea es su último rastro en la cocina?', 'Correcto. Nueve minutos después llega el primer fallo.'),
          ('La policía volcó el hub del cuarto de contadores y no encontró nada después de las 02:44. ¿Cuándo ocurrió eso?', 'Correcto. Pero el fabricante guardaba una copia. Casi nadie lo sabía.'),
          ('Daniël dormía. Su hija dormía. Marit ya no se movía. ¿Qué puerta no pudo abrirse?', 'Correcto. Sin forzar, y a las 03:14 estaba bloqueada otra vez.')],
  vraag='Pregunta %d de 3', fout='No. Vuelve a mirar las horas.', verder='Siguiente pregunta',
  slotkop='Has visto lo que se le escapó a la policía.', slot='A las 3:12 se abrió la puerta de la calle. El registro no dice quién fue. El libro, sí.',
  lees='Lee gratis el comienzo', deel='Envía el enigma a alguien', gekopieerd='Enlace copiado', koop='Ebook', alle='Todos los libros'),
}
TIJDEN = ['02:41', '02:44', '02:53', '03:07', '03:09', '03:10', '03:12', '03:14']
GOED = [1, 4, 6]


def tot(n, t):
    return ACTIE_TOT.get((n, t), ACTIE_TOT_GEWOON)


def actietekst(n, t):
    return UI[t]['actie_lang' if (n, t) in ACTIE_TOT else 'actie']


def script_actie(n, t):
    return ('<script>(function(){if(new Date()<new Date("%sT00:00:00"))return;'
            'document.querySelectorAll("[data-gewoon]").forEach(function(k){k.textContent=k.getAttribute("data-gewoon");});'
            'document.querySelectorAll("[data-tot]").forEach(function(k){k.hidden=true;});})();</script>' % tot(n, t))


def e(s):
    return html.escape(html.unescape(str(s)), quote=True)


def lees(pad):
    return open(os.path.join(HIER, pad), encoding='utf-8').read()


def schrijf(pad, h):
    open(os.path.join(HIER, pad), 'w', encoding='utf-8').write(h)


def zoek(p, t):
    m = re.search(p, t, re.S)
    return m.group(1) if m else ''


def tussen(naam, inhoud):
    return '<!-- %s -->%s<!-- /%s -->' % (naam, inhoud, naam)


def schoon(h):
    for naam in ('verkoop', 'puzzellink', 'thalia', 'actiescript', 'actieregel'):
        h = re.sub(r'<!-- %s -->.*?<!-- /%s -->' % (naam, naam), '', h, flags=re.S)
    return re.sub(r'<span class="prijs" data-gewoon="([^"]*)">.*?</span>',
                  lambda m: '<span class="prijs">%s</span>' % m.group(1), h)


def kenmerken(n, t):
    h = schoon(lees(S['%d-%s' % (n, t)]))
    pitch = zoek(r'class="pitch">([^<]*)', h)
    if not pitch:      # deel 6 heeft geen pitch: de slotzin van de flaptekst
        flap = zoek(r'boekflap">(.*?)</section>', h)
        pitch = re.sub('<[^>]+>', '', re.findall(r'<p>(.*?)</p>', flap, re.S)[-1])
    return dict(titel=zoek(r'<h1>([^<]*)', h), pitch=pitch)


def main():
    info = {(n, t): kenmerken(n, t) for n in range(1, 7) for t in TALEN}
    pijl = zoek(r'(<svg class="pijl".*?</svg>)', lees(S['1-nl']))
    for t in TALEN:
        u = UI[t]
        voor = '../' if t == 'nl' else '../../'
        for n in range(1, 7):
            pad = S['%d-%s' % (n, t)]
            h = schoon(lees(pad))
            h = re.sub(r'aanpassingen\.css\?v=\d+', 'aanpassingen.css?v=%d' % CSSV, h)
            actie = ACTIE.get((n, t))
            if actie:
                h, k = re.subn(r'(<a class="koop hoofd"[^>]*>[^<]*)<span class="prijs">([^<]*)</span>',
                               lambda m: '%s<span class="prijs" data-gewoon="%s">%s</span>'
                               % (m.group(1), m.group(2), actie), h, count=1)
                assert k == 1, pad
            if t == 'de':
                knop = ('<a class="koop" href="https://www.thalia.de/shop/home/artikeldetails/%s" '
                        'target="_blank" rel="noreferrer">Thalia / tolino%s</a>' % (THALIA[n], pijl))
                h, k = re.subn(r'(<a class="koop hoofd".*?</a>)', lambda m: m.group(1) + tussen('thalia', knop),
                               h, count=1, flags=re.S)
                assert k == 1, pad
            blok = zoek(r'(<div class="koopblok">.*?</div>)', h)
            assert blok, pad
            if actie:
                regel = tussen('actieregel', '<p class="actieregel" data-tot="%s">%s</p>' % (tot(n, t), e(actietekst(n, t))))
                h = h.replace(blok, blok + regel, 1)
                blok_onder = blok.replace('<!-- thalia -->', '').replace('<!-- /thalia -->', '') + \
                    '<p class="actieregel" data-tot="%s">%s</p>' % (tot(n, t), e(actietekst(n, t)))
            else:
                blok_onder = blok.replace('<!-- thalia -->', '').replace('<!-- /thalia -->', '')
            m = n + 1 if n < 6 else 1
            i = info[(m, t)]
            kop = u['volgend'] % m if n < 6 else u['opnieuw']
            verkoop = ('<section class="verder" aria-labelledby="verder-kop"><h2 id="verder-kop">%s</h2><p>%s</p>%s'
                       '<a class="volgend" href="%s%s"><img src="%scovers/%s-%d.jpg" alt="" width="625" height="1000" loading="lazy"/>'
                       '<span><small>%s</small><strong>%s</strong><em>%s</em><b>%s</b></span></a></section>'
                       % (e(u['verder']), e(u['zin'] % html.unescape(info[(n, t)]['titel'])), blok_onder,
                          voor, S['%d-%s' % (m, t)], voor, t, m, e(kop), e(i['titel']), e(i['pitch']), e(u['bekijk'])))
            h, k = re.subn(r'\n*<footer>', lambda _: '\n' + tussen('verkoop', verkoop) + '\n\n<footer>', h, count=1)
            assert k == 1, pad
            if n == 1:
                link = ('<a class="puzzellink" href="%s%s"><strong>%s</strong><span>%s</span></a>'
                        % (voor, PUZZEL_PAD[t], e(u['puzzel']), e(u['puzzelzin'])))
                h = h.replace('<section class="fragment"', tussen('puzzellink', link) + '<section class="fragment"', 1)
            if actie:
                h = h.replace('</main>', tussen('actiescript', script_actie(n, t)) + '</main>', 1)
            schrijf(pad, h)
        puzzel(t, info)
    print('24 boekpagina\'s en 4 puzzelpagina\'s bijgewerkt')


def puzzel(t, info):
    p, voor = P[t], '' if t == 'nl' else '../'
    basis = 'https://lowlandspress.com/'
    boek = lees(S['1-%s' % t])
    amazon = zoek(r'class="koop hoofd" href="([^"]*)"', boek)
    gewoon = zoek(r'class="prijs" data-gewoon="([^"]*)"', boek) or zoek(r'koop hoofd".*?class="prijs">([^<]*)', boek)
    actie = ACTIE.get((1, t))
    prijs = ('<span class="prijs" data-gewoon="%s">%s</span>' % (e(gewoon), actie) if actie
             else '<span class="prijs">%s</span>' % e(gewoon))
    knoppen = '<a class="koop hoofd" href="%s" target="_blank" rel="noreferrer">%s %s</a>' % (amazon, e(p['koop']), prijs)
    if t == 'de':
        knoppen += ('<a class="koop" href="https://www.thalia.de/shop/home/artikeldetails/%s" target="_blank" '
                    'rel="noreferrer">Thalia / tolino</a>' % THALIA[1])
    knoppen += '<a class="koop" href="%s%s#fragment-1">%s</a>' % (voor, S['1-%s' % t], e(p['lees']))
    knoppen += '<button type="button" class="koop" id="deel">%s</button>' % e(p['deel'])
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s%s"/>' % (x, basis, PUZZEL_PAD[x]) for x in TALEN)
    alt += '<link rel="alternate" hreflang="x-default" href="%s%s"/>' % (basis, PUZZEL_PAD['nl'])
    url = basis + PUZZEL_PAD[t]
    regels = ''.join('<li><button type="button" data-i="%d"><time>%s</time> %s</button></li>' % (i, tijd, e(r))
                     for i, (tijd, r) in enumerate(zip(TIJDEN, p['log'])))
    data = json.dumps(dict(v=p['vragen'], g=GOED, vraag=p['vraag'], fout=p['fout'], kop=p['gekopieerd'], url=url,
                           titel=p['titel']), ensure_ascii=False).replace('</', '<\\/')
    h = f'''<!DOCTYPE html><html lang="{t}"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<link rel="stylesheet" href="{voor}css/site.css"/><link rel="stylesheet" href="{voor}css/aanpassingen.css?v={CSSV}"/>
<title>{e(p['titel'])} | C.M.R. Thorne</title>
<meta name="description" content="{e(p['omschrijving'])}"/>
<meta name="robots" content="index, follow, max-image-preview:large"/>
<meta property="og:title" content="{e(p['titel'])}"/><meta property="og:description" content="{e(p['omschrijving'])}"/>
<meta property="og:url" content="{url}"/><meta property="og:type" content="website"/><meta property="og:site_name" content="Lowlands Press"/>
<meta property="og:image" content="{basis}covers/{t}-1.jpg"/><meta name="twitter:card" content="summary_large_image"/>
{alt}<link rel="canonical" href="{url}"/></head>
<body><main>
<header class="masthead"><a class="brand" href="{voor}index.html" aria-label="Lowlands Press">
<img src="{voor}img/lowlands-press.png" alt="Lowlands Press"/><span><strong>LOWLANDS</strong><small>PRESS</small></span></a>
<nav class="languages" aria-label="{e(p['alle'])}"><a class="terug" href="{voor}index.html">{e(p['alle'])}</a></nav></header>
<section class="puzzel">
<div class="eyebrow">{e(p['eyebrow'])}</div><h1>{e(p['titel'])}</h1><p class="puzzelintro">{e(p['intro'])}</p>
<div id="spel"><div class="opdracht" aria-live="polite"><small id="teller"></small><p id="vraag"></p><p id="antwoord"></p>
<button type="button" class="koop hoofd" id="verder" hidden>{e(p['verder'])}</button></div>
<ol class="logboek" id="logboek">{regels}</ol></div>
<div class="puzzelslot" id="slot" tabindex="-1" hidden><h2>{e(p['slotkop'])}</h2><p>{e(p['slot'])}</p><div class="koopblok">{knoppen}</div>{'<p class="actieregel" data-tot="%s">%s</p>' % (tot(1, t), e(actietekst(1, t))) if actie else ''}</div>
</section>
<script>(function(){{var D={data},n=0,klaar=false,$=function(i){{return document.getElementById(i);}};
function toon(){{klaar=false;$('teller').textContent=D.vraag.replace('%d',n+1);$('vraag').textContent=D.v[n][0];$('antwoord').textContent='';$('verder').hidden=true;
document.querySelectorAll('#logboek button').forEach(function(b){{b.className='';}});}}
$('logboek').addEventListener('click',function(ev){{var b=ev.target.closest('button');if(!b||klaar)return;
if(+b.dataset.i===D.g[n]){{klaar=true;b.className='goed';$('antwoord').textContent=D.v[n][1];
if(n<2)$('verder').hidden=false;else{{$('slot').hidden=false;$('slot').scrollIntoView({{behavior:'smooth',block:'nearest'}});}}}}
else{{b.className='fout';$('antwoord').textContent=D.fout;}}}});
$('verder').addEventListener('click',function(){{n++;toon();}});
$('deel').addEventListener('click',function(){{var k=this;if(navigator.share){{navigator.share({{title:D.titel,url:D.url}}).catch(function(){{}});}}
else if(navigator.clipboard){{navigator.clipboard.writeText(D.url).then(function(){{k.textContent=D.kop;}});}}}});toon();}})();</script>
{script_actie(1, t) if actie else ''}
<footer><p>&copy; 2026 C.M.R. Thorne &middot; Lowlands Press</p></footer>
</main></body></html>
'''
    schrijf(PUZZEL_PAD[t], h)


if __name__ == '__main__':
    main()
