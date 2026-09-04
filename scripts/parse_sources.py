#!/usr/bin/env python3
"""Convierte cada fuente en bruto a una lista de {titulo, dato} normalizada."""
import html, json, pathlib, re
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / "raw", ROOT / "data"


def overly_animated():
    """Ranking posicional 1-280 y tier 1(A)-5(F) de Michael Smith."""
    txt = (RAW / "overlyanimated.txt").read_text()
    rows = re.findall(r"^S(\d+)E(\d+):\s*(.+?)\s*\(T(\d)\)\s*$", txt, re.M)
    out = []
    for pos, (s, n, title, tier) in enumerate(rows, 1):
        out.append({"title": title, "prod_season": int(s), "prod_number": int(n),
                    "rank": pos, "tier": int(tier)})
    return out


def seriesgraph():
    """Nota media de la comunidad de seriesgraph, con numero de votantes."""
    d = json.loads((RAW / "seriesgraph_community.json").read_text())
    seasons = json.loads((RAW / "seriesgraph_seasons.json").read_text())
    names = {}
    for s in seasons:
        for e in s["episodes"]:
            names[f"S{e['seasonNumber']}E{e['episodeNumber']}"] = e["name"]
    out = []
    for key, r in d["episodeRatings"].items():
        out.append({"key": key, "title": names.get(key, ""),
                    "avg": r["avg"], "count": r["count"],
                    "bayesian": r.get("bayesian")})
    return out


def atchronology():
    """Cuantas veces cita la cronologia del multiverso a cada fuente."""
    h = (RAW / "atchronology.html").read_text()
    cites = re.findall(r"\[<em>(.*?)</em>", h, re.S)
    cites = [html.unescape(re.sub(r"<[^>]+>", "", c)).replace("\xa0", " ").strip()
             for c in cites]
    return Counter(cites)


def reddit_guide():
    """Hilo ge52c8: cada episodio clasificado Required/Recommended/Filler."""
    threads = json.loads((DATA / "reddit_threads.json").read_text())
    txt = threads["ge52c8"]["entries"][0]["text"]
    pat = re.compile(
        r"S(\d+)E(\d+)(?:-(\d+))?:\s*(.+?)\s+[-–]\s*(Required|Recommended|Filler)\.?\s*"
        r"(.*?)(?=\s*S\d+E\d+(?:-\d+)?:|\s*SEASON |\s*I hope you found|$)", re.S)
    out = []
    for m in pat.finditer(txt):
        s, n, n2, title, cat, reason = m.groups()
        reason = re.sub(r"\s+", " ", reason).strip()
        out.append({"season": int(s), "number": int(n),
                    "number_end": int(n2) if n2 else None,
                    "title": title.strip(), "category": cat,
                    "reason": reason})
    return out


def reddit_plot():
    """Hilo 15bc22h: lista de 'plot episodes' dada solo por numero (S10 temporadas)."""
    threads = json.loads((DATA / "reddit_threads.json").read_text())
    txt = threads["15bc22h"]["entries"][0]["text"]
    txt = txt.split("edit:")[0]
    out, bad = [], []
    for m in re.finditer(r"S(\d+)\s*E(\w+)", txt):
        s, n = m.group(1), m.group(2)
        if n.isdigit():
            out.append({"season": int(s), "number": int(n)})
        else:
            bad.append(m.group(0))          # "S8 El": errata sin resolver
    return out, bad


if __name__ == "__main__":
    oa = overly_animated()
    sg = seriesgraph()
    at = atchronology()
    rg = reddit_guide()
    rp, bad = reddit_plot()
    print(f"overly animated : {len(oa)} entradas, tiers {Counter(x['tier'] for x in oa)}")
    print(f"seriesgraph     : {len(sg)} episodios, votos {min(x['count'] for x in sg)}-{max(x['count'] for x in sg)}")
    print(f"atchronology    : {sum(at.values())} citas / {len(at)} fuentes")
    print(f"reddit guide    : {len(rg)} entradas, {Counter(x['category'] for x in rg)}")
    print(f"                  rangos: {[(x['season'], x['number'], x['number_end'], x['title']) for x in rg if x['number_end']]}")
    print(f"reddit plot     : {len(rp)} episodios, erratas sin resolver: {bad}")


def reddit_essential():
    """Hilo 2057tg: lista 'essential' de u/kaijujube, con opcionales entre ()."""
    threads = json.loads((DATA / "reddit_threads.json").read_text())
    txt = threads["2057tg"]["entries"][0]["text"]
    txt = txt.split("EPISODE LIST", 1)[1].split("Edit-The Formatting", 1)[0]
    out = []
    for line in re.split(r"\n\s*[-*]\s*|\n\s*(?=\*S)", txt):
        line = re.sub(r"\s+", " ", line).strip().lstrip("*").strip()
        m = re.match(r"(\(?)S(\d+)E([\d+ ]+?)\s*[-–]\s*(.+)", line)
        if not m:
            continue
        optional = m.group(1) == "("
        rest = m.group(4)
        # el titulo va hasta el siguiente " -" o " _", que abre el motivo
        m2 = re.match(r"(.+?)\)?\s+[-–_]\s*(.*)", rest)
        titles_raw, reason = (m2.group(1), m2.group(2)) if m2 else (rest.rstrip(")"), "")
        parts = [x.strip().rstrip(")").strip() for x in re.split(r"\s*\+\s*", titles_raw)]
        # "Holly Jolly Secrets 1+2" y "Lemonhope Pt.1+2": el segundo trozo es
        # solo el numero de parte y hay que devolverle el nombre del primero
        for i, t in enumerate(parts):
            if i and re.fullmatch(r"\d+", t):
                t = re.sub(r"\d+$", t, parts[0])
            if t:
                out.append({"title": t, "optional": optional,
                            "reason": re.sub(r"\s+", " ", reason).strip()})
    return out


def reddit_pb_marcy():
    """Hilo ophfb8: episodios del arco Bubblegum-Marceline, de u/noodle-kid."""
    threads = json.loads((DATA / "reddit_threads.json").read_text())
    txt = threads["ophfb8"]["entries"][0]["text"]
    txt = txt.split("Here’s what I have so far:", 1)[1].split("submitted by", 1)[0]
    out = []
    for line in re.split(r"\n\s*[-]\s*|(?=\s-\sS\d)", txt):
        for m in re.finditer(r"S(\d+)\.?E(\d+)\s+([^-(\n]+?)(?:\s*\(([^)]*)\))?(?=\s*[-\n]|$)", line):
            out.append({"title": m.group(3).strip(), "note": (m.group(4) or "").strip()})
    return out
