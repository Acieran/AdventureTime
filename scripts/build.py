#!/usr/bin/env python3
"""Une las fuentes en un unico dataset de episodios y escribe JSON, CSV y TSV.

Cada nota se lleva a una escala comun de 0 a 5 para poder decir "minimo 4/5":
  IMDb y seriesgraph  ->  nota sobre 10 dividida entre 2
  Overly Animated     ->  su tier 1..5 (1=A, 5=F) invertido a 6-tier
"""
import csv, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import parse_sources as ps
from match import Matcher, load_episodes, norm

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

SOURCES = {
    "guide": {
        "name": "Guía Fuller-Reduced",
        "author": "u/reapertuesday",
        "url": "https://www.reddit.com/r/adventuretime/comments/ge52c8/adventure_time_fullerreduced_viewing_guide_long/",
        "desc": "Clasifica los 279 episodios en Required, Recommended y Filler, con el motivo de cada uno.",
    },
    "plot": {
        "name": "Lista de episodios de trama",
        "author": "u/aurkellie",
        "url": "https://www.reddit.com/r/adventuretime/comments/15bc22h/adventure_time_plot_episodes/",
        "desc": "Los episodios que hacen avanzar la trama, recopilados durante años para enganchar a gente nueva.",
    },
    "essential": {
        "name": "Lista de esenciales",
        "author": "u/kaijujube y comentaristas",
        "url": "https://www.reddit.com/r/adventuretime/comments/2057tg/trying_to_put_together_a_list_of_essential/",
        "desc": "Episodios con peso en la trama, con los añadidos que propusieron otros usuarios en los comentarios.",
    },
    "lore": {
        "name": "Arco de Lumpy Space Princess",
        "author": "u/Single-Purpose-7608",
        "url": "https://www.reddit.com/r/adventuretime/comments/1oejz87/important_lorecanon_episodes_season_14/",
        "desc": "Respuesta a una pregunta sobre episodios de canon: los que siguen a Lumpy Space Princess.",
    },
    "pbmarcy": {
        "name": "Arco de Bubblegum y Marceline",
        "author": "u/noodle-kid y comentaristas",
        "url": "https://www.reddit.com/r/adventuretime/comments/ophfb8/help_needed_putting_together_a_list_of_pb_and/",
        "desc": "Los episodios que siguen la relación entre Princess Bubblegum y Marceline, en orden.",
    },
}

eps = load_episodes()
m = Matcher(eps)
by_id = {e["tconst"]: dict(e, scores={}, recs=[], lore_citations=0) for e in eps}
problems = []


# Titulos que en una fuente son un episodio doble y en IMDb son dos entradas
DOBLES = {
    "hot diggity doom the comet": ["Hot Diggity Doom", "The Comet"],
    "more you moe the moe you know": ["The More You Moe", "The Moe You Know"],
}


def hits(title, season=None, number=None, ctx="", trust_number=False):
    """Como hit, pero devuelve varios episodios si el titulo es un doble."""
    partes = DOBLES.get(norm(title))
    if partes:
        return [r for r in (hit(t, ctx=ctx) for t in partes) if r]
    r = hit(title, season, number, ctx, trust_number)
    return [r] if r else []


def hit(title, season=None, number=None, ctx="", trust_number=False):
    e = m.find(title, season, number, trust_number)
    if e is None:
        problems.append({"ctx": ctx, "title": title, "season": season, "number": number})
        return None
    return by_id[e["tconst"]]

# ---------- notas ----------
for e in eps:
    by_id[e["tconst"]]["scores"]["imdb"] = {
        "raw": e["imdb_rating"], "votes": e["imdb_votes"],
        "norm": round(e["imdb_rating"] / 2, 2)}

for r in ps.seriesgraph():
    s, n = (int(x) for x in r["key"][1:].split("E"))
    rec = hit(r["title"], s, n, "seriesgraph", trust_number=True)
    if rec:
        rec["scores"]["seriesgraph"] = {
            "raw": r["avg"], "votes": r["count"], "norm": round(r["avg"] / 2, 2)}

for r in ps.overly_animated():
    rec = hit(r["title"], ctx="overlyanimated")
    if rec:
        rec["scores"]["overlyanimated"] = {
            "raw": r["tier"], "rank": r["rank"], "norm": float(6 - r["tier"])}

# ---------- datos descriptivos de TMDB via seriesgraph ----------
for season in json.loads((ROOT / "raw" / "seriesgraph_seasons.json").read_text()):
    for e in season["episodes"]:
        rec = hit(e["name"], e["seasonNumber"], e["episodeNumber"], "seriesgraph-meta",
                  trust_number=True)
        if rec:
            rec["overview"] = e.get("overview") or ""
            rec["airdate"] = e.get("airDate")
            rec["still"] = e.get("stillPath")

# ---------- lore: los pasajes de la cronologia, no solo el recuento ----------
import parse_lore

pasajes = parse_lore.extraer()
for rec in by_id.values():
    rec["lore"] = []
for i, pas in enumerate(pasajes):
    for fuente in set(pas["sources"]):
        e = m.by_norm.get(norm(fuente))
        if e:
            by_id[e["tconst"]]["lore"].append(i)

# El recuento que se usa para filtrar cuenta solo los momentos con material
# canonico: las notas del autor y lo que el marca como no canonico se siguen
# viendo en la ficha, pero no inflan el numero.
def es_canon(pa):
    return pa["kind"] == "" and pa["era"] != "Comic Timelines"


for rec in by_id.values():
    rec["lore_citations"] = len(rec["lore"])
    rec["lore_events"] = len({pasajes[i]["event"] for i in rec["lore"]
                              if es_canon(pasajes[i])})
    rec["lore_eras"] = sorted({pasajes[i]["era"] for i in rec["lore"]})

# ---------- recomendaciones ----------
def add(rec, source, category, reason, voice=""):
    if rec is None:
        return
    rec["recs"].append({"source": source, "category": category,
                        "reason": reason, "voice": voice})

curated = json.loads((DATA / "curated_reddit.json").read_text())
MINI = curated["miniseries"]

for r in ps.reddit_guide():
    if r["category"] == "Filler":
        targets = []
    elif r["number_end"]:
        targets = [by_id[e["tconst"]] for e in eps
                   if e["season"] == r["season"]
                   and r["number"] <= e["number"] <= r["number_end"]]
    else:
        targets = hits(r["title"], r["season"], r["number"], "guide",
                       trust_number=True)
    for t in targets:
        add(t, "guide", r["category"], r["reason"])
    if r["category"] == "Filler":
        for t in hits(r["title"], r["season"], r["number"], "guide-filler",
                      trust_number=True):
            t["guide_filler"] = True
            t["guide_filler_reason"] = r["reason"]

plot, plot_bad = ps.reddit_plot()
for r in plot:
    t = next((by_id[e["tconst"]] for e in eps
              if e["season"] == r["season"] and e["number"] == r["number"]), None)
    add(t, "plot", "Trama", "Hace avanzar la trama principal")

for r in ps.reddit_essential():
    add(hit(r["title"], ctx="essential"), "essential",
        "Opcional" if r["optional"] else "Esencial", r["reason"], "u/kaijujube")

for r in ps.reddit_pb_marcy():
    add(hit(r["title"], ctx="pbmarcy"), "pbmarcy", "Arco PB/Marcy",
        r["note"] or "Momento del arco entre Bubblegum y Marceline", "u/noodle-kid")

SRC_OF_THREAD = {"2057tg": "essential", "1oejz87": "lore", "ophfb8": "pbmarcy"}
CAT_OF_THREAD = {"2057tg": "Esencial", "1oejz87": "Arco LSP", "ophfb8": "Arco PB/Marcy"}
for block in curated["bloques"]:
    src = SRC_OF_THREAD[block["thread"]]
    for t in block["titles"]:
        add(hit(t["title"], ctx=f"curated/{block['author']}"), src,
            CAT_OF_THREAD[block["thread"]], t["reason"], block["author"])

for mm in curated["miniseries_mentions"]:
    r = MINI[mm["name"]]
    for e in eps:
        if e["season"] == r["season"] and r["from"] <= e["number"] <= r["to"]:
            add(by_id[e["tconst"]], SRC_OF_THREAD[mm["thread"]],
                CAT_OF_THREAD[mm["thread"]], mm["reason"], "u/noodle-kid")

# ---------- agregados ----------
for rec in by_id.values():
    norms = [s["norm"] for s in rec["scores"].values()]
    rec["score_avg"] = round(sum(norms) / len(norms), 2) if norms else None
    rec["score_min"] = round(min(norms), 2) if norms else None
    rec["score_max"] = round(max(norms), 2) if norms else None
    rec["rec_sources"] = sorted({r["source"] for r in rec["recs"]})
    rec["rec_count"] = len(rec["rec_sources"])
    rec["required"] = any(r["source"] == "guide" and r["category"] == "Required"
                          for r in rec["recs"])

out = sorted(by_id.values(),
             key=lambda e: (e["season"], e["number"] if e["number"] is not None else 999))
(DATA / "episodes.json").write_text(json.dumps(
    {"sources": SOURCES, "miniseries": MINI, "passages": pasajes, "episodes": out},
    indent=2, ensure_ascii=False))

print(f"{len(out)} episodios")
print(f"con las 3 notas: {sum(1 for e in out if len(e['scores']) == 3)}")
print(f"recomendados por al menos una fuente: {sum(1 for e in out if e['rec_count'])}")
for n in range(6):
    c = sum(1 for e in out if e["rec_count"] == n)
    if c:
        print(f"  recomendados por {n} fuente(s): {c}")
print(f"errata sin resolver en la lista de trama: {plot_bad}")
if m.fuzzy:
    from collections import Counter
    seen = sorted({f for f in m.fuzzy})
    print(f"\nEMPAREJAMIENTOS NO EXACTOS ({len(seen)} distintos):")
    for kind, src, dst in seen:
        print(f"  [{kind}] {src!r} -> {dst!r}")
if problems:
    print(f"\nSIN EMPAREJAR ({len(problems)}):")
    for p in problems:
        print("  ", p)


# ---------- exportacion a texto ----------
CAT_ORDER = {"Required": 0, "Esencial": 1, "Trama": 2, "Arco PB/Marcy": 3,
             "Arco LSP": 4, "Recommended": 5, "Opcional": 6}

COLS = ["temporada", "episodio", "codigo", "titulo", "estreno",
        "imdb", "imdb_votos", "seriesgraph", "seriesgraph_votos",
        "oa_tier", "oa_puesto",
        "nota_media", "nota_minima", "nota_maxima",
        "n_recomendaciones", "recomendado_por", "imprescindible", "relleno",
        "momentos_lore", "pasajes_lore", "eras_lore"]


def row(e):
    sc = e["scores"]
    imdb = sc.get("imdb", {})
    sg = sc.get("seriesgraph", {})
    oa = sc.get("overlyanimated", {})
    num = e["number"]
    code = f"S{e['season']:02}E{num:02}" if num is not None else f"S{e['season']:02}-ESP"
    return [e["season"], num if num is not None else "", code, e["title"],
            e.get("airdate") or "",
            imdb.get("raw", ""), imdb.get("votes", ""),
            sg.get("raw", ""), sg.get("votes", ""),
            oa.get("raw", ""), oa.get("rank", ""),
            e["score_avg"] if e["score_avg"] is not None else "",
            e["score_min"] if e["score_min"] is not None else "",
            e["score_max"] if e["score_max"] is not None else "",
            e["rec_count"], "+".join(e["rec_sources"]),
            "si" if e["required"] else "no",
            "si" if e.get("guide_filler") else "no",
            e["lore_events"], e["lore_citations"], "+".join(e["lore_eras"])]


for name, delim in (("episodes.tsv", "\t"), ("episodes.csv", ",")):
    with open(DATA / name, "w", newline="") as f:
        w = csv.writer(f, delimiter=delim)
        w.writerow(COLS)
        w.writerows(row(e) for e in out)

# guia en texto plano, ya ordenada y con el porque de cada recomendacion
with open(DATA / "guia.txt", "w") as f:
    f.write("GUIA DE ADVENTURE TIME\n")
    f.write("Notas normalizadas sobre 5. Generado por scripts/build.py\n\n")
    f.write("Fuentes de nota:\n")
    f.write("  IMDb            nota publica sobre 10, dividida entre 2\n")
    f.write("  seriesgraph     nota de su comunidad sobre 10, dividida entre 2\n")
    f.write("  Overly Animated tier 1(A) a 5(F) del ranking de Michael Smith, invertido\n\n")
    f.write("Fuentes de recomendacion:\n")
    for k, v in SOURCES.items():
        f.write(f"  {k:10} {v['name']} ({v['author']})\n              {v['url']}\n")
    f.write("\n" + "=" * 78 + "\n")
    season = None
    for e in out:
        if e["season"] != season:
            season = e["season"]
            f.write(f"\n--- TEMPORADA {season} ---\n\n")
        num = e["number"]
        code = f"S{e['season']:02}E{num:02}" if num is not None else f"S{e['season']:02}-ESP"
        avg = f"{e['score_avg']:.2f}" if e["score_avg"] is not None else "  - "
        marca = "*" if e["required"] else (" " if e["rec_count"] else ".")
        f.write(f"{marca} {code}  {avg}/5  {e['rec_count']} fuentes  {e['title']}\n")
        for k, s in e["scores"].items():
            f.write(f"      {k:15} {s['norm']:.2f}/5  (bruto {s['raw']})\n")
        for r in sorted(e["recs"], key=lambda r: CAT_ORDER.get(r["category"], 9)):
            quien = f" [{r['voice']}]" if r["voice"] else ""
            razon = f": {r['reason']}" if r["reason"] else ""
            f.write(f"      + {SOURCES[r['source']]['name']}{quien} -> {r['category']}{razon}\n")
        if e.get("guide_filler"):
            f.write(f"      - Guía Fuller-Reduced -> Filler{': ' + e['guide_filler_reason'] if e['guide_filler_reason'] else ''}\n")
        if e["lore_citations"]:
            f.write(f"      ~ {e['lore_events']} momentos de la cronología se apoyan en él"
                    f" ({e['lore_citations']} pasajes): {', '.join(e['lore_eras'])}\n")
            for i in e["lore"][:3]:
                pa = pasajes[i]
                f.write(f"        · [{pa['date']}] {pa['event']}: {pa['text'][:150]}…\n")
        f.write("\n")

print(f"\nescrito: episodes.json, episodes.tsv, episodes.csv, guia.txt")
