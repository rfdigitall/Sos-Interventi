#!/usr/bin/env python3
"""Pagina dedicata a "Riparazioni idrauliche" (/idraulico/riparazioni-idrauliche/).

Parte da idraulico.html come le pagine citta, con titolo, H1 e testo scritti nel codice
(non cambiati da script). Solo servizi gia presenti sul sito: niente prezzi, tempi o numeri inventati.
Uso: python tools/build-riparazioni.py   (rilanciare se cambia idraulico.html)
"""
import html
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
URL = "https://sos-interventi.it/idraulico/riparazioni-idrauliche/"
PHONE = "388 809 1482"
TITLE = "Riparazioni idrauliche urgenti | 388 809 1482"
DESC = "Riparazioni idrauliche a domicilio: perdite, rubinetti, flessibili, WC e scarichi, scaldabagni. Chiama o scrivi su WhatsApp: 388 809 1482."
H1 = "Riparazioni idrauliche urgenti"
LEAD = "Perde un tubo o si è rotto un rubinetto? Chiamaci e dicci dove sei."

# Stesso design di idraulico.html, meno testo: via le due sezioni che ripetono le altre e metà delle domande.
DROP = ["sos-serr", "sos-proof", "idra-tips"]
FAQ = ["Che numero chiamo", "domenica", "Quanto costa", "perdita: cosa faccio"]


def lighten(h):
    def keep(m):
        cls = (re.search(r'class="([^"]*)"', m.group(1)) or [0, ""])[1].split()
        return "" if any(d in cls for d in DROP) else m.group(0)

    h = re.sub(r"<section([^>]*)>[\s\S]*?</section>", keep, h)
    for card in re.findall(r'<details class="idra-faq__card"[\s\S]*?</details>', h):
        if not any(w in card.split("</summary>")[0] for w in FAQ):
            h = h.replace(card, "")

    def faq_ld(m):
        data = json.loads(m.group(2))
        for node in data.get("@graph", [data]):
            if node.get("@type") == "FAQPage":
                node["mainEntity"] = [q for q in node["mainEntity"] if any(w in q["name"] for w in FAQ)]
        return m.group(1) + json.dumps(data, ensure_ascii=False) + m.group(3)

    h = re.sub(r'(<script type="application/ld\+json">)([\s\S]*?)(</script>)', faq_ld, h)
    return humanize(h)


# Meno "da manifesto": niente etichette sopra i titoli, niente numeri, niente "Chiama" ripetuto.
STRIP = [
    r'<p class="section__eyebrow"[^>]*>[\s\S]*?</p>',
    r'<p class="idra-midcta__label">[\s\S]*?</p>',
    r'<span class="idra-tile__k">[\s\S]*?</span>',
    r'<em>Chiama →</em>',
    r'<span class="idra-how__num">[\s\S]*?</span>',
    r'<p class="idra-how__lead">[\s\S]*?</p>',
    r'<p class="idra-faq__cta">[\s\S]*?</p>',
    r'<p>Le domande che ci fanno più spesso, con risposte brevi\.</p>',
]
TILES_DROP = ["Sifone e cattivo odore", "Altro o invia foto", "Scarico ostruito"]
TEXT = [
    ("Acqua che esce? Non aspettare.", "Perde acqua? Chiudi il rubinetto e chiamaci."),
    ('id="how-title">Come lavoriamo<', 'id="how-title">Come funziona<'),
    ("<h3>Ci contatti</h3>", "<h3>Ci chiami</h3>"),
    ("Ti chiediamo che cosa è successo e dove sei.", "Ci dici cosa è successo e dove sei."),
    ("<h3>Capiamo e partiamo</h3>", "<h3>Partiamo</h3>"),
    ("Se serve un pezzo o un attrezzo particolare lo capiamo subito, poi ci organizziamo per raggiungerti.", "Se serve un pezzo particolare te lo diciamo al telefono."),
    ("<h3>Interveniamo</h3>", "<h3>Ripariamo</h3>"),
    ("Fermiamo l’acqua, mettiamo in sicurezza e ripariamo. I lavori non urgenti li spieghiamo prima di farli.", "Prima fermiamo l’acqua. I lavori non urgenti te li spieghiamo prima."),
    ('id="faq-title">Prima di chiamare<', 'id="faq-title">Domande<'),
    ('id="prob-title">Riparazioni idrauliche urgenti<', 'id="prob-title">Riparazioni idrauliche: cosa si è rotto?<'),
]
STYLE = (
    "<style>.idra-problems .idra-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:.65rem!important}"
    ".idra-problems .idra-tile{grid-column:auto!important;min-height:0!important;padding:1rem .9rem!important;display:flex!important;flex-direction:column;gap:.3rem}"
    ".idra-problems .idra-tile strong{font-size:1.05rem!important;line-height:1.2}.idra-problems .idra-tile span{font-size:.86rem!important;line-height:1.35}"
    ".sos-zone{margin-top:1.4rem;line-height:2;color:#3d4a42}.sos-zone a{text-decoration:underline;text-underline-offset:3px;font-weight:600;color:#1b3a2e}"
    "@media(min-width:800px){.idra-problems .idra-grid{grid-template-columns:repeat(3,minmax(0,1fr))!important}}</style>"
)


# Zone con collegamenti alle pagine di città: percorsi risaliti dopo, come il resto.
CITIES = ["venezia", "mestre", "padova", "treviso", "vicenza", "verona", "rovigo", "belluno", "udine", "pordenone", "trieste"]
ZONES = (
    '\n        <p class="sos-zone">Riparazioni idrauliche a domicilio in Veneto e Friuli: '
    + ", ".join(f'<a href="idraulico/{c}/">{c.capitalize()}</a>' for c in CITIES)
    + ".</p>"
)


def humanize(h):
    for tile in re.findall(r'<a class="idra-tile[^"]*"[\s\S]*?</a>', h):
        if any(t in tile for t in TILES_DROP):
            h = h.replace(tile, "")
    for pattern in STRIP:
        h = re.sub(pattern, "", h)
    for old, new in TEXT:
        if old not in h:
            raise SystemExit("testo non trovato: " + old)
        h = h.replace(old, new)
    h = sub(r'(<section id="urgenza"[\s\S]*?)(\s*</div>\s*</section>)', r"\g<1>" + ZONES.replace("\\", "\\\\") + r"\g<2>", h)
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate([
            ("Home", "https://sos-interventi.it/"), ("Idraulico", "https://sos-interventi.it/idraulico.html"), ("Riparazioni idrauliche", URL)])]}
    ld = '<script type="application/ld+json">' + json.dumps(crumbs, ensure_ascii=False) + "</script>"
    return h.replace("</head>", STYLE + "\n" + ld + "\n</head>", 1)



def sub(pattern, repl, text, flags=0):
    new, n = re.subn(pattern, repl, text, count=1, flags=flags)
    if not n:
        raise SystemExit("pattern non trovato: " + pattern)
    return new


def main():
    with open(os.path.join(ROOT, "idraulico.html"), encoding="utf-8") as f:
        h = f.read()
    e = lambda s: html.escape(s, quote=True)
    h = sub(r"<title>.*?</title>", f"<title>{e(TITLE)}</title>", h)
    h = sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + e(DESC), h)
    h = sub(r'(<meta property="og:description" content=")[^"]*', r"\g<1>" + e(DESC), h)
    h = sub(r'(<meta property="og:title" content=")[^"]*', r"\g<1>" + e(H1) + " | Sos Interventi", h)
    h = sub(r'(<link rel="canonical" href=")[^"]*', r"\g<1>" + URL, h)
    h = sub(r'(<meta property="og:url" content=")[^"]*', r"\g<1>" + URL, h)
    h = sub(r'("url": ")https://sos-interventi\.it/idraulico\.html(",)', r"\g<1>" + URL + r"\g<2>", h)
    h = sub(r'("description": ")[^"]*(",)', r"\g<1>" + DESC + r"\g<2>", h)
    h = sub(r'(<h1 id="gf-hero-title">)[^<]*(</h1>)', r"\g<1>" + e(H1) + r"\g<2>", h)
    h = sub(r'(<p class="idra-hero__lead" id="gf-hero-sub">)[^<]*(</p>)', r"\g<1>" + e(LEAD) + r"\g<2>", h)
    h = sub(r'(id="gf-hero-eyebrow">)[^<]*(</span>)', r"\g<1>Riparazioni idrauliche\g<2>", h)

    h = lighten(h)
    # la pagina e due cartelle sotto: i percorsi relativi vanno risaliti
    h = re.sub(r'((?:href|src)=")(?!https?:|tel:|mailto:|#|/|\.\./|data:|wa\.me)([^"]+")', lambda m: m.group(1) + "../../" + m.group(2), h)
    out = os.path.join(ROOT, "idraulico", "riparazioni-idrauliche")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(h)

    sm = os.path.join(ROOT, "sitemap.xml")
    s = open(sm, encoding="utf-8").read()
    if URL not in s:
        s = s.replace("</urlset>", f"  <url><loc>{URL}</loc><changefreq>monthly</changefreq><priority>0.8</priority></url>\n</urlset>")
        open(sm, "w", encoding="utf-8", newline="\n").write(s)

    # collegamento interno dal piede di idraulico.html
    p = os.path.join(ROOT, "idraulico.html")
    s = open(p, encoding="utf-8", newline="").read()
    if "idraulico/riparazioni-idrauliche/" not in s:
        s = s.replace('<li><a href="idraulico/ricerca-perdite/">Ricerca perdite</a></li>', '<li><a href="idraulico/riparazioni-idrauliche/">Riparazioni idrauliche</a></li>\n          <li><a href="idraulico/ricerca-perdite/">Ricerca perdite</a></li>', 1)
        open(p, "w", encoding="utf-8", newline="").write(s)
    print("ok", URL)


if __name__ == "__main__":
    main()
