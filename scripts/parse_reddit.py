#!/usr/bin/env python3
"""Convierte los feeds RSS de Reddit en texto plano (post + comentarios).

Reddit devuelve 403 a curl y a WebFetch en www, old y en su .json; el feed
Atom del hilo es la unica via que responde sin autenticacion.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / "raw", ROOT / "data"

URLS = {
    "ge52c8":  "https://www.reddit.com/r/adventuretime/comments/ge52c8/adventure_time_fullerreduced_viewing_guide_long/",
    "15bc22h": "https://www.reddit.com/r/adventuretime/comments/15bc22h/adventure_time_plot_episodes/",
    "1oejz87": "https://www.reddit.com/r/adventuretime/comments/1oejz87/important_lorecanon_episodes_season_14/",
    "2057tg":  "https://www.reddit.com/r/adventuretime/comments/2057tg/trying_to_put_together_a_list_of_essential/",
    "ophfb8":  "https://www.reddit.com/r/adventuretime/comments/ophfb8/help_needed_putting_together_a_list_of_pb_and/",
}


def strip_html(raw: str) -> str:
    t = html.unescape(html.unescape(raw))
    t = re.sub(r"</(p|li|div|h\d|blockquote)>", "\n", t)
    t = re.sub(r"<li>", "- ", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


threads = {}
for pid, url in URLS.items():
    x = (RAW / f"rss_{pid}.xml").read_text()
    feed_title = html.unescape(re.search(r"<title>(.*?)</title>", x, re.S).group(1))
    entries = []
    for e in re.findall(r"<entry>(.*?)</entry>", x, re.S):
        author = re.search(r"<name>(.*?)</name>", e)
        content = re.search(r'<content type="html">(.*?)</content>', e, re.S)
        link = re.search(r'<link href="(.*?)"', e)
        entries.append({
            "author": html.unescape(author.group(1)) if author else "",
            "text": strip_html(content.group(1)) if content else "",
            "link": html.unescape(link.group(1)) if link else "",
        })
    threads[pid] = {"url": url, "title": feed_title, "entries": entries}

DATA.mkdir(exist_ok=True)
(DATA / "reddit_threads.json").write_text(json.dumps(threads, indent=2, ensure_ascii=False))
for pid, t in threads.items():
    total = sum(len(e["text"]) for e in t["entries"])
    print(f"{pid}: {len(t['entries'])} entradas, {total} caracteres")
