#!/usr/bin/env python3
"""Base canonica de episodios: temporada, numero, titulo, nota y votos de IMDb.

Sale de los datasets oficiales de IMDb (datasets.imdbws.com) en vez de scrapear
la web, que devuelve 202 vacio a cualquier cliente que no sea un navegador.
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / "raw", ROOT / "data"
SHOW = "tt1305826"

# IMDb deja sin temporada ni numero diez entradas de la serie: los nueve cortos
# de Frog Seasons y el crossover con Minecraft. Los cortos se quedan fuera de la
# guia; el crossover entra como especial porque si tiene nota y ranking.
SPECIALS = {"tt7653054": {"season": 10, "number": None, "special": True}}

episodes = {}
with open(RAW / "at_episodes.tsv") as f:
    for tconst, parent, season, num in csv.reader(f, delimiter="\t"):
        if season == "\\N" or num == "\\N":
            if tconst in SPECIALS:
                episodes[tconst] = {"tconst": tconst, **SPECIALS[tconst]}
            continue
        episodes[tconst] = {"tconst": tconst, "season": int(season),
                            "number": int(num), "special": False}

with open(RAW / "at_basics.tsv", encoding="utf-8") as f:
    for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
        if row[0] in episodes:
            episodes[row[0]]["title"] = row[2]
            episodes[row[0]]["year"] = None if row[5] == "\\N" else int(row[5])
            episodes[row[0]]["runtime"] = None if row[7] == "\\N" else int(row[7])

with open(RAW / "at_ratings.tsv", encoding="utf-8") as f:
    for tconst, rating, votes in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
        if tconst in episodes:
            episodes[tconst]["imdb_rating"] = float(rating)
            episodes[tconst]["imdb_votes"] = int(votes)

eps = sorted(episodes.values(), key=lambda e: (e["season"], e["number"] if e["number"] is not None else 999))
DATA.mkdir(exist_ok=True)
(DATA / "imdb.json").write_text(json.dumps(eps, indent=2, ensure_ascii=False))

sin_nota = [e for e in eps if "imdb_rating" not in e]
print(f"{len(eps)} episodios, {len(eps) - len(sin_nota)} con nota")
for s in sorted({e['season'] for e in eps}):
    n = [e for e in eps if e['season'] == s]
    nums = [x['number'] for x in n if x['number'] is not None]
    extra = f" +{len(n) - len(nums)} especial" if len(n) > len(nums) else ""
    print(f"  T{s}: {len(n)} eps, num {min(nums)}-{max(nums)}{extra}")
if sin_nota:
    print("Sin nota:", [(e['season'], e['number'], e.get('title')) for e in sin_nota])
