#!/usr/bin/env python3
"""Compacta episodes.json a la forma que consume la pagina y la inyecta en el HTML."""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, WEB = ROOT / "data", ROOT / "web"

d = json.loads((DATA / "episodes.json").read_text())
SRC_KEY = {"guide": "g", "plot": "p", "essential": "e", "lore": "l", "pbmarcy": "m"}

eps = []
for e in d["episodes"]:
    sc = e["scores"]
    eps.append({
        "s": e["season"],
        "n": e["number"],
        "t": e["title"],
        "d": e.get("airdate") or "",
        "r": e.get("runtime") or 11,
        "o": (e.get("overview") or "")[:400],
        "i": sc.get("imdb", {}).get("raw"),
        "iv": sc.get("imdb", {}).get("votes"),
        "sg": sc.get("seriesgraph", {}).get("raw"),
        "sv": sc.get("seriesgraph", {}).get("votes"),
        "oa": sc.get("overlyanimated", {}).get("raw"),
        "op": sc.get("overlyanimated", {}).get("rank"),
        "avg": e["score_avg"],
        "min": e["score_min"],
        "lc": e["lore_citations"],
        "lev": e["lore_events"],
        "lore": e["lore"],
        "f": 1 if e.get("guide_filler") else 0,
        "req": 1 if e["required"] else 0,
        "nr": e["rec_count"],
        "recs": [[SRC_KEY[r["source"]], r["category"], r["reason"], r["voice"]]
                 for r in e["recs"]],
    })

ERA_ES = {"The Past": "El pasado", "The Present": "El presente",
          "The Future": "El futuro", "Comic Timelines": "Los cómics"}

payload = {
    "src": {SRC_KEY[k]: {"n": v["name"], "a": v["author"], "u": v["url"], "d": v["desc"]}
            for k, v in d["sources"].items()},
    # los pasajes van una sola vez y cada episodio guarda sus índices: un mismo
    # pasaje se apoya de media en dos episodios distintos
    "pas": [[ERA_ES.get(p["era"], p["era"]), p["date"], p["event"],
             p["text"], p["speaker"], 1 if p["quote"] else 0, p["kind"]]
            for p in d["passages"]],
    "eras": list(ERA_ES.values()),
    "eps": eps,
}
WEB.mkdir(exist_ok=True)
blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
(WEB / "data.json").write_text(blob)

tpl = (WEB / "template.html").read_text()
body = tpl.replace("/*__DATA__*/null", blob)

# artifact.html va sin doctype ni <html>: el publicador pone su propia envoltura
(WEB / "artifact.html").write_text(body)

# index.html es el fichero que se abre en el navegador desde el disco. HTML5
# permite omitir <head> y <body>: el parser los infiere y coloca cada etiqueta
# donde toca, asi que el template sirve tal cual para las dos salidas.
head = ('<!DOCTYPE html>\n<html lang="es">\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n')
(WEB / "index.html").write_text(head + body + "\n</html>\n")

print(f"data.json {len(blob)//1024} KB")
print(f"web/index.html {(WEB / 'index.html').stat().st_size//1024} KB")
print(f"web/artifact.html {(WEB / 'artifact.html').stat().st_size//1024} KB")
