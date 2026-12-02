"""Build data/learnsets.json from PokeAPI CSVs.

Prefers the Black 2 / White 2 learnset (version_group 14) because Boundless
Black 2 is a Gen 5 hack; species introduced after Gen 5 fall back to their
latest available learnset (Scarlet/Violet).

Output shape:
{
  "<species_id>": {
    "version_group": "black-2-white-2",
    "level":   [[level, name, type, power, accuracy, pp, class], ...],
    "machine": [[name, type, power, accuracy, pp, class], ...],
    "egg":     [...],
    "tutor":   [...]
  }
}
"""
import csv
import io
import json
import os
from collections import defaultdict

ROOT = r"d:\wangzhan\boundlessblack2"
CSV_DIR = os.path.join(ROOT, "downloads", "pokeapi")
OUT = os.path.join(ROOT, "data", "learnsets.json")
EN = 9
PREFERRED_VG = 14          # black-2-white-2
FALLBACK_VG = 25           # scarlet-violet
VG_LABEL = {14: "black-2-white-2", 25: "scarlet-violet"}

METHODS = {1: "level", 2: "egg", 3: "tutor", 4: "machine"}
CLASSES = {"1": "Status", "2": "Physical", "3": "Special"}


def load(name):
    path = os.path.join(CSV_DIR, name)
    with open(path, "rb") as f:
        raw = f.read()
    if not raw.endswith(b"\n"):
        raise SystemExit(f"{name} looks truncated ({len(raw):,} B)")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


types = {int(r["id"]): r["identifier"].capitalize() for r in load("types.csv")}
damage_class = {r["id"]: CLASSES.get(r["id"], "Status") for r in load("move_damage_classes.csv")}

move_info = {}
for r in load("moves.csv"):
    mid = int(r["id"])
    move_info[mid] = {
        "identifier": r["identifier"],
        "type": types.get(int(r["type_id"]), "Normal"),
        "power": int(r["power"]) if r.get("power") not in ("", None) else None,
        "pp": int(r["pp"]) if r.get("pp") not in ("", None) else None,
        "accuracy": int(r["accuracy"]) if r.get("accuracy") not in ("", None) else None,
        "class": damage_class.get(r.get("damage_class_id"), "Status"),
    }

move_names = {}
for r in load("move_names.csv"):
    if int(r["local_language_id"]) == EN:
        move_names[int(r["move_id"])] = r["name"]


def pretty(identifier):
    return " ".join(w.capitalize() for w in identifier.split("-"))


def move_name(mid):
    return move_names.get(mid) or pretty(move_info.get(mid, {}).get("identifier", str(mid)))


# species -> default pokemon id
species_default = {}
for r in load("pokemon.csv"):
    if r.get("is_default") == "1":
        species_default[int(r["species_id"])] = int(r["id"])

rows = load("pokemon_moves.csv")
by_pokemon = defaultdict(list)
for r in rows:
    by_pokemon[int(r["pokemon_id"])].append(r)

learnsets = {}
for sid, pid in species_default.items():
    entries = by_pokemon.get(pid, [])
    if not entries:
        continue
    versions = {int(e["version_group_id"]) for e in entries}
    if PREFERRED_VG in versions:
        vg = PREFERRED_VG
    elif FALLBACK_VG in versions:
        vg = FALLBACK_VG
    else:
        vg = max(versions)

    buckets = {"level": [], "machine": [], "egg": [], "tutor": []}
    seen = set()
    for e in entries:
        if int(e["version_group_id"]) != vg:
            continue
        method = METHODS.get(int(e["pokemon_move_method_id"]))
        if not method:
            continue
        mid = int(e["move_id"])
        info = move_info.get(mid)
        if not info:
            continue
        name = move_name(mid)
        lvl = int(e["level"]) if e.get("level") not in ("", None) else 0
        key = (method, mid)
        if key in seen:
            continue
        seen.add(key)
        base = [name, info["type"], info["power"], info["accuracy"], info["pp"], info["class"]]
        if method == "level":
            buckets["level"].append([lvl] + base)
        else:
            buckets[method].append(base)

    buckets["level"].sort(key=lambda x: (x[0], x[1]))
    for m in ("machine", "egg", "tutor"):
        buckets[m].sort(key=lambda x: x[0])

    learnsets[str(sid)] = {
        "version_group": VG_LABEL.get(vg, f"version-group-{vg}"),
        "level": buckets["level"],
        "machine": buckets["machine"],
        "egg": buckets["egg"],
        "tutor": buckets["tutor"],
    }

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(learnsets, f, indent=0, ensure_ascii=False)

total_moves = sum(len(v["level"]) + len(v["machine"]) + len(v["egg"]) + len(v["tutor"]) for v in learnsets.values())
print(f"Wrote {OUT}")
print(f"  species: {len(learnsets)}")
print(f"  move rows: {total_moves:,}")
print(f"  size: {os.path.getsize(OUT):,} bytes")
