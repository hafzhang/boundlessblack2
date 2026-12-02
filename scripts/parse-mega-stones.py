"""
Extract the "Mega Stones" section from the Boundless Black 2 developer docs HTML.

Structure (per docs):
  <h2>Mega Stones</h2>
  <div class="kigroup"><b>3 badges</b><span>after Burgh</span><i>18</i></div>
  <div class="kigrid">
    <div class="kirow">
      <span class="kicon"><img src="img/....png"></span>
      <div class="kiwhere"><b>Scizorite</b><span>Burgh, after his Gym battle.</span></div>
      <img class="kishot" ...>            (optional screenshot)
    </div>
    ...
  </div>
  ...

Output: data/mega-stones.json
"""
import csv
import html
import json
import os
import re
from datetime import datetime, timezone

ROOT = r"d:\wangzhan\boundlessblack2"
DOCS = os.path.join(ROOT, "downloads", "docs_full.html")
CSV_DIR = os.path.join(ROOT, "downloads", "pokeapi")
OUT = os.path.join(ROOT, "data", "mega-stones.json")
EN = 9

# HTTP header overrides for awkward stone stems
STEM_OVERRIDES = {
    "heracron": "Heracross",
    "glalit": "Glalie",
    "manect": "Manectric",
    "houndoomin": "Houndoom",
    "sabley": "Sableye",
    "sablen": "Sableye",
    "mawil": "Mawile",
    "lopunn": "Lopunny",
    "steelix": "Steelix",
    "camerupt": "Camerupt",
    "gallad": "Gallade",
    "salamenc": "Salamence",
    "beedrill": "Beedrill",
    "dianc": "Diancie",
    "blastoisin": "Blastoise",
    "starmin": "Starmie",
    "scraftin": "Scrafty",
    "dragonin": "Dragonite",
    "baxcalibr": "Baxcalibur",
    "darkran": "Darkrai",
}


def load_species_names():
    """Return list of (species_id, english_name)."""
    path = os.path.join(CSV_DIR, "pokemon_species_names.csv")
    out = []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if int(r["local_language_id"]) == EN:
                out.append((int(r["pokemon_species_id"]), r["name"]))
    return out


SPECIES = load_species_names()


def match_pokemon(stone_name: str):
    """Best-effort: map a Mega Stone name to the Pokémon it mega-evolves."""
    # Z-Crystal that triggers Ultra Necrozma
    if stone_name.lower().startswith("ultranecrozium"):
        for sid, nm in SPECIES:
            if nm.lower() == "necrozma":
                return "Necrozma", sid
        return "Necrozma", None

    base = stone_name
    for suf in (" X", " Y", " G"):
        if base.endswith(suf):
            base = base[: -len(suf)]
    if base.endswith("ite"):
        stem = base[:-3]
    elif base.endswith("ite "):
        stem = base[:-4]
    else:
        stem = base
    stem_l = stem.lower()

    if stem_l in STEM_OVERRIDES:
        target = STEM_OVERRIDES[stem_l]
        for sid, nm in SPECIES:
            if nm.lower() == target.lower():
                return nm, sid
        return target, None

    # exact
    for sid, nm in SPECIES:
        if nm.lower() == stem_l:
            return nm, sid
    # prefix either direction, prefer longest match
    best = (None, None, 0)
    for sid, nm in SPECIES:
        nl = nm.lower()
        if nl.startswith(stem_l) or stem_l.startswith(nl):
            score = len(nl)
            if score > best[2]:
                best = (nm, sid, score)
    if best[0]:
        return best[0], best[1]
    return None, None


def clean(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    with open(DOCS, encoding="utf-8", errors="replace") as f:
        txt = f.read()

    m = re.search(r"<h2[^>]*>\s*Mega Stones\s*</h2>", txt, re.I)
    if not m:
        raise SystemExit("Mega Stones heading not found")

    # section ends at the next h1/h2
    nxt = re.search(r"<h[12][^>]*>.*?</h[12]>", txt[m.end():], re.S | re.I)
    end = m.end() + nxt.start() if nxt else len(txt)
    section = txt[m.start():end]

    # split by group blocks
    segments = re.split(r'<div class="kigroup">', section)[1:]
    groups = []
    total = 0

    for seg in segments:
        gm = re.match(r"(.*?)</div>", seg, re.S)
        if not gm:
            continue
        header = gm.group(1)
        rest = seg[gm.end():]

        b = re.search(r"<b>(.*?)</b>", header, re.S)
        i = re.search(r"<i>(.*?)</i>", header, re.S)
        sp = re.search(r"<span>(.*?)</span>", header, re.S)
        badge_label = clean(b.group(1)) if b else ""
        note = clean(sp.group(1)) if sp else ""
        declared = int(re.sub(r"\D", "", i.group(1)) or 0) if i else 0
        badge_num = int(re.search(r"(\d+)", badge_label).group(1)) if re.search(r"(\d+)", badge_label) else None

        rows = re.findall(
            r'<div class="kirow">(.*?)(?=<div class="kirow">|<div class="kigroup">|$)',
            rest,
            re.S,
        )
        stones = []
        for row in rows:
            wm = re.search(r'<div class="kiwhere">\s*<b>(.*?)</b>\s*<span>(.*?)</span>', row, re.S)
            if not wm:
                continue
            name = clean(wm.group(1))
            location = clean(wm.group(2))
            im = re.search(r'src="(img/[^"]+)"', row)
            icon = im.group(1) if im else None
            pk, sid = match_pokemon(name)
            stones.append({
                "name": name,
                "location": location,
                "icon": icon,
                "mega_pokemon": pk,
                "species_id": sid,
            })

        if stones:
            groups.append({
                "badge": badge_num,
                "badge_label": badge_label,
                "note": note,
                "declared_count": declared,
                "count": len(stones),
                "stones": stones,
            })
            total += len(stones)

    result = {
        "source": "Boundless Black 2 developer docs — Mega Stones section",
        "source_url": "https://magickappy.github.io/boundless-black-2/docs/",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_stones": total,
        "group_count": len(groups),
        "groups": groups,
    }

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"Groups: {len(groups)} | Stones: {total}")
    unmatched = [s["name"] for g in groups for s in g["stones"] if not s["mega_pokemon"]]
    print(f"Pokemon matched: {total - len(unmatched)}/{total}")
    if unmatched:
        print("Unmatched stones:", ", ".join(unmatched))
    print("\nGroups:")
    for g in groups:
        print(f"  {g['badge_label']:>12s}  {g['note']:<28s} declared={g['declared_count']:<3d} parsed={g['count']}")
    print(f"\nWrote {OUT}")


if __name__ == "__main__":
    main()
