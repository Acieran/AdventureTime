#!/bin/bash
# Descarga todas las fuentes en raw/. Volver a ejecutarlo refresca los datos.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p raw
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
SHOW=tt1305826

echo "== IMDb (ficheros oficiales; la web devuelve 202 vacío a cualquier cliente que no sea un navegador)"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
for f in title.episode title.basics title.ratings; do
  curl -s -o "$tmp/$f.tsv.gz" "https://datasets.imdbws.com/$f.tsv.gz"
done
gzcat "$tmp/title.episode.tsv.gz" | awk -F'\t' -v s="$SHOW" '$2==s' > raw/at_episodes.tsv
cut -f1 raw/at_episodes.tsv > "$tmp/ids"
# los .gz completos pesan 280 MB, así que solo se guarda la parte de la serie
gzcat "$tmp/title.basics.tsv.gz"  | awk -F'\t' 'NR==FNR{a[$1];next} $1 in a' "$tmp/ids" - > raw/at_basics.tsv
gzcat "$tmp/title.ratings.tsv.gz" | awk -F'\t' 'NR==FNR{a[$1];next} $1 in a' "$tmp/ids" - > raw/at_ratings.tsv
echo "   $(wc -l < raw/at_episodes.tsv) episodios, $(wc -l < raw/at_ratings.tsv) con nota"

echo "== seriesgraph (su API interna; la página monta la tabla en el cliente)"
curl -s -A "$UA" "https://seriesgraph.com/api/shows/15260/seasons"          -o raw/seriesgraph_seasons.json
curl -s -A "$UA" "https://seriesgraph.com/api/community-ratings/15260"      -o raw/seriesgraph_community.json

echo "== Overly Animated"
curl -s -A "$UA" -L "https://www.overlyanimated.com/2018/09/04/mathematical-an-adventure-time-series-ranking/" -o raw/overlyanimated.html
python3 - <<'PY'
import html, re, pathlib
h = pathlib.Path("raw/overlyanimated.html").read_text()
t = re.sub(r"(?s)<(script|style).*?</\1>", "", h)
t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
pathlib.Path("raw/overlyanimated.txt").write_text(re.sub(r"\n{2,}", "\n", t).strip())
PY

echo "== atchronology (resuelve el reto de cookie con JavaScript que protege el sitio)"
curl -sk -A "$UA" https://atchronology.com/aes.js -o raw/aes.js
python3 scripts/fetch_atchronology.py

echo "== Reddit (devuelve 403 en www, en old y en .json; el feed Atom del hilo es la única vía)"
for id in ge52c8 15bc22h 1oejz87 2057tg ophfb8; do
  for intento in 1 2 3 4 5; do
    curl -s -A "$UA" -L "https://www.reddit.com/r/adventuretime/comments/$id.rss" -o "raw/rss_$id.xml" || true
    if grep -q '<entry>' "raw/rss_$id.xml" 2>/dev/null; then echo "   $id ok"; break; fi
    sleep 20
  done
done

echo "== tvshows.denialof.services (solo para comprobar que es un espejo de IMDb)"
curl -s -A "$UA" -L "https://tvshows.denialof.services/adventure-time-t1305826" -o raw/denialof.html
