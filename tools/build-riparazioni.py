#!/usr/bin/env python3
"""Pagina dedicata a "Riparazioni idrauliche" (/idraulico/riparazioni-idrauliche/).

Parte da idraulico.html come le pagine citta, con titolo, H1 e testo scritti nel codice
(non cambiati da script). Solo servizi gia presenti sul sito: niente prezzi, tempi o numeri inventati.
Uso: python tools/build-riparazioni.py   (rilanciare se cambia idraulico.html)
"""
import html
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
URL = "https://sos-interventi.it/idraulico/riparazioni-idrauliche/"
PHONE = "388 809 1482"
TITLE = "Riparazioni idrauliche urgenti | 388 809 1482"
DESC = "Riparazioni idrauliche a domicilio: perdite, rubinetti, flessibili, WC e scarichi, scaldabagni. Chiama o scrivi su WhatsApp: 388 809 1482."
H1 = "Riparazioni idrauliche urgenti"
LEAD = "Rubinetto rotto, tubo che perde o flessibile scoppiato? Chiamaci: ci servono solo il guasto e il comune."

ITEMS = [
    ("Perdite d’acqua", "Tubi, raccordi e sifoni che perdono. Chiudi il rubinetto d’arresto e chiamaci."),
    ("Rubinetti e miscelatori", "Non chiudono, gocciolano o hanno la maniglia spezzata."),
    ("Flessibili", "Flessibile scoppiato di lavatrice, lavastoviglie o scaldabagno."),
    ("WC e scarichi", "WC che non scarica, lavandino, doccia o piletta ostruiti."),
    ("Scaldabagni", "Perdite o mancanza di acqua calda: dicci che modello hai."),
    ("Allagamenti", "Acqua sul pavimento da fermare subito."),
]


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

    items = "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in ITEMS)
    section = f"""
    <section class="sos-rip" id="riparazioni" aria-labelledby="rip-title">
      <style>.sos-rip{{background:#fffcf7;padding:3rem 0;border-top:1px solid #d9d0c3}}.sos-rip ul{{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.8rem;list-style:none;padding:0;margin:1.2rem 0 1.6rem}}.sos-rip li{{border:1px solid #d9d0c3;border-radius:14px;padding:1rem 1.1rem;background:#f3ede4}}.sos-rip h3{{margin:0 0 .35rem;font-size:1.1rem}}.sos-rip li p{{margin:0;font-size:.96rem;line-height:1.5}}.sos-rip>div>p{{max-width:44rem;line-height:1.6}}</style>
      <div class="wrap idra-wrap">
        <p class="section__eyebrow">Riparazioni idrauliche</p>
        <h2 id="rip-title">Cosa ripariamo</h2>
        <p>Al telefono ci dici cosa si è rotto e dove sei. Ti spieghiamo cosa serve e il costo prima di iniziare; per una foto del guasto va bene WhatsApp, sullo stesso numero.</p>
        <ul>{items}</ul>
        <p class="idra-faq__cta"><a href="tel:+393888091482">Chiama {PHONE} →</a></p>
      </div>
    </section>
"""
    h = sub(r'(<section id="urgenza")', section.replace("\\", "\\\\") + r"    \g<1>", h)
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
