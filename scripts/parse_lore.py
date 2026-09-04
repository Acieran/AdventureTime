#!/usr/bin/env python3
"""Saca de atchronology.com los pasajes de la cronología, no solo el recuento.

Contar cuántas veces citan a un episodio dice que pesa, pero no qué cuenta, y
para averiguarlo hay que irse a la página y buscarlo. Aquí se extrae el texto:
cada pasaje con su era, su fecha en el universo, el evento al que pertenece y
los episodios en los que se apoya.

El texto de esa página está publicado por su autor, Jagm, bajo licencia
Creative Commons Attribution 4.0, así que se puede reproducir citándolo.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / "raw", ROOT / "data"

# secciones introductorias que no son cronología
SALTAR = {"Special thanks", "Sources", "Date system"}


# Un <span class="eltype"> al principio del parrafo dice de que tipo es: una
# nota del autor, o material que el no da por canonico. Distinguirlo importa,
# porque quien busca la historia de Ooo no quiere que le cuelen los comics.
TIPOS = {"note": "nota", "non-canon": "no canónico",
         "non-canon information": "no canónico",
         "non-canon alternate timeline": "línea temporal alternativa"}


def limpia(frag: str) -> str:
    t = re.sub(r"<[^>]+>", "", frag)
    return re.sub(r"\s+", " ", html.unescape(t)).replace("\xa0", " ").strip()


def tipo_y_cuerpo(frag: str):
    """Separa la etiqueta del bloque del texto que la sigue."""
    m = re.match(r'\s*<span class="eltype">(.*?)</span>\s*(?:<br\s*/?>)?', frag, re.S)
    if not m:
        return "", frag
    return TIPOS.get(limpia(m.group(1)).lower(), limpia(m.group(1))), frag[m.end():]


def extraer():
    h = (RAW / "atchronology.html").read_text()

    # Se recorre la página en orden. Los bloques de cita se tratan enteros:
    # dentro llevan el diálogo en unos <p> y a quién pertenece, con su fuente,
    # en el <p class="quotesrc"> final.
    trozos = re.split(
        r'(<h[134][^>]*>.*?</h[134]>|<div class="quote">.*?</div>|<p[^>]*>.*?</p>)',
        h, flags=re.S)

    era = fecha = evento = ""
    pasajes = []
    for t in trozos:
        m = re.match(r"<h([134])[^>]*>(.*?)</h\1>", t, re.S)
        if m:
            nivel, txt = m.group(1), limpia(m.group(2))
            if nivel == "1":
                era = txt.title()
            elif nivel == "4":
                fecha = txt
            elif txt not in SALTAR:
                evento = txt
            continue
        if not evento:
            continue

        if t.startswith('<div class="quote">'):
            partes = re.findall(r"<p[^>]*>.*?</p>", t, re.S)   # con la etiqueta
            attrib = re.search(r'<p class="quotesrc">(.*?)</p>', t, re.S)
            if not attrib:
                continue
            fuentes = [limpia(x) for x in re.findall(r"<em>(.*?)</em>", attrib.group(1), re.S)]
            dialogo = " ".join(
                limpia(x) for x in partes
                if "quotesrc" not in x and "eltype" not in x)
            quien = re.sub(r"\s*\[.*", "", limpia(attrib.group(1))).strip()
            if not fuentes or not dialogo:
                continue
            pasajes.append({"era": era, "date": fecha, "event": evento,
                            "text": dialogo, "speaker": quien,
                            "sources": fuentes, "quote": True, "kind": ""})
            continue

        m = re.match(r"<p[^>]*>(.*?)</p>", t, re.S)
        if not m:
            continue
        kind, cuerpo = tipo_y_cuerpo(m.group(1))
        fuentes = [limpia(x) for x in re.findall(r"<em>(.*?)</em>", cuerpo, re.S)]
        if not fuentes:
            continue
        # la lista de fuentes va al final entre corchetes y ya se guarda aparte
        texto = re.sub(r"\s*\[[^\[\]]*\]\s*$", "", limpia(cuerpo)).strip()
        if len(texto) < 40:
            continue
        pasajes.append({"era": era, "date": fecha, "event": evento,
                        "text": texto, "speaker": "", "sources": fuentes,
                        "quote": False, "kind": kind})
    return pasajes


if __name__ == "__main__":
    ps = extraer()
    DATA.mkdir(exist_ok=True)
    (DATA / "lore.json").write_text(json.dumps(ps, indent=2, ensure_ascii=False))
    from collections import Counter
    print(f"{len(ps)} pasajes con fuente")
    print("eras:", Counter(p["era"] for p in ps))
    print("eventos distintos:", len({p["event"] for p in ps}))
    print("citas de diálogo:", sum(1 for p in ps if p["quote"]))
    print("tipos:", Counter(p["kind"] for p in ps))
    print("longitud media del pasaje:", sum(len(p["text"]) for p in ps) // len(ps))
    print()
    for p in ps[:2]:
        print(f"  [{p['era']} · {p['date']}] {p['event']}")
        print(f"    {p['text'][:150]}…")
        print(f"    fuentes: {p['sources']}")
