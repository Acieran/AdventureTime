#!/usr/bin/env python3
"""Emparejador de titulos de episodio entre fuentes.

Las fuentes no comparten numeracion: IMDb y el hilo ge52c8 usan las 10
temporadas de emision, Overly Animated usa las 9 del guion de produccion, y
ophfb8 usa una tercera. Lo unico comun es el titulo, asi que el titulo
normalizado es la clave de union y el numero solo sirve de comprobacion.
"""
import difflib, json, pathlib, re, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Prefijos de miniserie que unas fuentes ponen y otras no
PART = re.compile(
    r"^(stakes|islands|elements|the vault|graybles)\s*(part\s*)?\d*\s*[:\-]\s*",
    re.I)

ALIASES = {
    # alias -> titulo IMDb
    "boom boom mountain": "Memories of Boom Boom Mountain",
    "enchiridion": "The Enchiridion!",
    "the enchiridion": "The Enchiridion!",
    "jake vs me mow": "Jake vs. Me-Mow",
    "daddy daughter car wars": "Daddy-Daughter Card Wars",
    "daddy daughter card wars": "Daddy-Daughter Card Wars",
    "simon & marcy": "Simon & Marcy",
    "simon and marcy": "Simon & Marcy",
    "earth & water": "Earth & Water",
    "frost & fire": "Frost & Fire",
    "marcy & hunson": "Marcy & Hunson",
    "joshua and margaret investigations": "Joshua & Margaret Investigations",
    "wizards only fools": "Wizards Only, Fools",
    "wizard s only fools": "Wizards Only, Fools",
    "come along with me": "Come Along with Me",
    "another five more short graybles": "Another Five More Short Graybles",
    "lemonhope part 1": "Lemonhope Part One",
    "lemonhope part 2": "Lemonhope Part Two",
    "lemonhope part i": "Lemonhope Part One",
    "lemonhope part ii": "Lemonhope Part Two",
    "lemonhope story i": "Lemonhope Part One",
    "lemonhope story ii": "Lemonhope Part Two",
    "the lich": "The Lich",
    "mortal recoil": "Mortal Recoil",
    "her parents": "Her Parents",
    "conquest of cuteness": "Conquest of Cuteness",
    "the prince who wanted everything": "The Prince Who Wanted Everything",
    "come along with me part 1": "Come Along with Me",
    # IMDb parte este episodio de 22 minutos en dos entradas de 11
    "the more you moe the moe you know part 1": "The More You Moe",
    "the more you moe the moe you know part 2": "The Moe You Know",
    # al reves: IMDb fusiona en una sola entrada el doble de Holly Jolly Secrets
    "holly jolly secrets part i": "Holly Jolly Secrets",
    "holly jolly secrets part ii": "Holly Jolly Secrets",
    "holly holly secrets part ii": "Holly Jolly Secrets",   # errata del hilo ge52c8
    "holly jolly secrets 1": "Holly Jolly Secrets",
    "holly jolly secrets 2": "Holly Jolly Secrets",
    "dairy": "The Diary",        # errata de Overly Animated por "The Diary"
}


def norm(title: str) -> str:
    """Forma canonica de un titulo para comparar entre fuentes."""
    t = unicodedata.normalize("NFKD", title)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.replace("’", "'").replace("‘", "'").replace("\xa0", " ")
    t = t.lower().strip()
    t = PART.sub("", t)                       # "stakes part 2: everything stays"
    t = re.sub(r"^\(|\)$", "", t).strip()
    t = t.replace("&", " and ")
    t = re.sub(r"\bpt\.?\s*(\d)", r"part \1", t)
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    t = re.sub(r"^(the|a) ", "", t)
    return re.sub(r"\s+", " ", t).strip()


class Matcher:
    def __init__(self, episodes):
        self.eps = episodes
        self.by_norm = {}
        for e in episodes:
            self.by_norm.setdefault(norm(e["title"]), e)
        # los alias apuntan al titulo IMDb, que ya esta indexado
        self.alias = {norm(k): norm(v) for k, v in ALIASES.items()}
        self.unmatched = []
        self.fuzzy = []          # emparejamientos que no fueron exactos

    def by_num(self, season, number):
        for e in self.eps:
            if e["season"] == season and e["number"] == number:
                return e
        return None

    def find(self, title, season=None, number=None, trust_number=False):
        """Busca el episodio de un titulo.

        trust_number solo lo ponen las fuentes que numeran igual que IMDb. En
        ellas el numero manda sobre el parecido del titulo, porque hay titulos
        que son subcadena de otro ("Another Five More Short Graybles" contiene
        "Five Short Graybles", que es otro episodio distinto).
        """
        n = norm(title)
        if n in self.alias:
            n = self.alias[n]
        if n in self.by_norm:
            return self.by_norm[n]
        if trust_number and season is not None and number is not None:
            e = self.by_num(season, number)
            if e:
                self.fuzzy.append(("por numero", title, e["title"]))
                return e
        cands = [k for k in self.by_norm if n and (n in k or k in n)]
        if len(cands) == 1:
            self.fuzzy.append(("subcadena", title, self.by_norm[cands[0]]["title"]))
            return self.by_norm[cands[0]]
        close = difflib.get_close_matches(n, self.by_norm, n=1, cutoff=0.88)
        if close:
            self.fuzzy.append(("parecido", title, self.by_norm[close[0]]["title"]))
            return self.by_norm[close[0]]
        if season is not None and number is not None:
            e = self.by_num(season, number)
            if e:
                self.fuzzy.append(("por numero", title, e["title"]))
                return e
        self.unmatched.append({"title": title, "norm": n,
                               "season": season, "number": number})
        return None


def load_episodes():
    return json.loads((DATA / "imdb.json").read_text())


if __name__ == "__main__":
    eps = load_episodes()
    m = Matcher(eps)
    print(f"{len(eps)} episodios, {len(m.by_norm)} titulos normalizados unicos")
    dup = len(eps) - len(m.by_norm)
    if dup:
        seen = {}
        for e in eps:
            seen.setdefault(norm(e["title"]), []).append(
                f"S{e['season']}E{e['number']} {e['title']}")
        for k, v in seen.items():
            if len(v) > 1:
                print("  colision:", k, v)
