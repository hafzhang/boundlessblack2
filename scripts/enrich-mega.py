"""
Enrich Mega Stone entries with full Mega Evolution form data from PokeAPI.

Inputs:
  data/mega-stones.json          (stone name, location, badge group, species_id)
  data/pokemon.json              (our documented dex, for internal links)
  downloads/pokeapi/*.csv        (PokeAPI CSV dumps)

Output:
  data/mega-evolution.json
"""
import csv
import json
import os
from datetime import datetime, timezone

ROOT = r"d:\wangzhan\boundlessblack2"
D = os.path.join(ROOT, "data")
CSV = os.path.join(ROOT, "downloads", "pokeapi")
EN = 9

STAT_KEYS = {
    "hp": "hp",
    "attack": "attack",
    "defense": "defense",
    "special-attack": "sp_atk",
    "special-defense": "sp_def",
    "speed": "speed",
}


def read(name):
    with open(os.path.join(CSV, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    # --- core pokemon table ---
    poke = read("pokemon.csv")
    by_id = {int(r["id"]): r for r in poke}
    species_default = {}
    mega_by_species = {}
    for r in poke:
        sid = int(r["species_id"])
        if r["is_default"] == "1":
            species_default[sid] = int(r["id"])
        ident = r["identifier"]
        if "-mega" in ident or "-primal" in ident:
            mega_by_species.setdefault(sid, []).append(int(r["id"]))

    species_name = {}
    for r in read("pokemon_species_names.csv"):
        if int(r["local_language_id"]) == EN:
            species_name[int(r["pokemon_species_id"])] = r["name"]

    # --- stats ---
    stat_ident = {int(r["id"]): r["identifier"] for r in read("stats.csv")}
    pstats = {}
    for r in read("pokemon_stats.csv"):
        key = STAT_KEYS.get(stat_ident[int(r["stat_id"])])
        if key:
            pstats.setdefault(int(r["pokemon_id"]), {})[key] = int(r["base_stat"])

    # --- types ---
    type_ident = {int(r["id"]): r["identifier"] for r in read("types.csv")}
    ptypes = {}
    for r in read("pokemon_types.csv"):
        ptypes.setdefault(int(r["pokemon_id"]), []).append(
            (int(r["slot"]), type_ident[int(r["type_id"])].capitalize())
        )
    for k in ptypes:
        ptypes[k] = [t for _, t in sorted(ptypes[k])]

    # --- abilities ---
    ab_ident = {int(r["id"]): r["identifier"] for r in read("abilities.csv")}
    ab_name = {}
    for r in read("ability_names.csv"):
        if int(r["local_language_id"]) == EN:
            ab_name[int(r["ability_id"])] = r["name"]
    pabilities = {}
    for r in read("pokemon_abilities.csv"):
        aid = int(r["ability_id"])
        pabilities.setdefault(int(r["pokemon_id"]), []).append(
            {
                "name": ab_name.get(aid, ab_ident.get(aid, "").replace("-", " ").title()),
                "hidden": r["is_hidden"] == "1",
                "slot": int(r["slot"]),
            }
        )
    for k in pabilities:
        pabilities[k] = [a for a in sorted(pabilities[k], key=lambda x: x["slot"])]

    def form_data(pid):
        s = pstats.get(pid, {})
        total = sum(s.values()) if s else None
        return {
            "pokeapi_id": pid,
            "identifier": by_id[pid]["identifier"],
            "types": ptypes.get(pid, []),
            "abilities": pabilities.get(pid, []),
            "base_stats": {**s, "total": total} if s else None,
            "height_m": round(int(by_id[pid]["height"]) / 10, 1),
            "weight_kg": round(int(by_id[pid]["weight"]) / 10, 1),
        }

    # --- our dex for internal linking ---
    dex = json.load(open(os.path.join(D, "pokemon.json"), encoding="utf-8"))
    dex_slug = {p["name"].lower(): p["slug"] for p in dex}

    # --- choose the right mega variant ---
    def choose_mega(sid, stone_name):
        ids = mega_by_species.get(sid, [])
        if not ids:
            return None
        up = stone_name.upper()

        def pref(pid):
            ident = by_id[pid]["identifier"]
            if up.endswith(" X") and ident.endswith("-x"):
                return 0
            if up.endswith(" Y") and ident.endswith("-y"):
                return 0
            if up.endswith(" Z") and ident.endswith("-z"):
                return 0
            if ident.endswith("-mega") or ident.endswith("-primal"):
                return 1
            return 2

        return min(ids, key=pref)

    def display_name(ident, species):
        suffix = ""
        if ident.endswith("-mega-x"):
            suffix = " X"
        elif ident.endswith("-mega-y"):
            suffix = " Y"
        elif ident.endswith("-mega-z"):
            suffix = " Z"
        elif ident.endswith("-mega"):
            suffix = ""
        elif ident.endswith("-primal"):
            return f"Primal {species}"
        elif "-male-" in ident:
            suffix = " (Male)"
        elif "-female-" in ident:
            suffix = " (Female)"
        return f"Mega {species}{suffix}"

    # --- build ---
    stones_doc = json.load(open(os.path.join(D, "mega-stones.json"), encoding="utf-8"))
    entries = []
    with_form = 0

    for group in stones_doc["groups"]:
        for st in group["stones"]:
            sid = st.get("species_id")
            species = st.get("mega_pokemon") or st["name"].replace("ite", "")
            mega_pid = choose_mega(sid, st["name"]) if sid else None

            entry = {
                "stone": st["name"],
                "location": st["location"],
                "icon": st.get("icon"),
                "badge": group["badge"],
                "badge_label": group["badge_label"],
                "obtain_note": group["note"],
                "species": species,
                "species_id": sid,
                "base_pokemon_slug": dex_slug.get(species.lower()),
            }

            if mega_pid:
                mega = form_data(mega_pid)
                mega["display_name"] = display_name(mega["identifier"], species)
                base_pid = species_default.get(sid)
                base = form_data(base_pid) if base_pid else None
                if base and mega.get("base_stats") and base.get("base_stats"):
                    delta = {}
                    for k in ("hp", "attack", "defense", "sp_atk", "sp_def", "speed", "total"):
                        mv = mega["base_stats"].get(k)
                        bv = base["base_stats"].get(k)
                        if mv is not None and bv is not None:
                            delta[k] = mv - bv
                    entry["stat_delta"] = delta
                entry["base_form"] = base
                entry["mega_form"] = mega
                entry["is_custom"] = False
                with_form += 1
            else:
                entry["mega_form"] = None
                entry["is_custom"] = True
                entry["note"] = "Custom Boundless Black 2 Mega Evolution — form stats are not published in the developer docs."

            entries.append(entry)

    # group by badge order
    def order(e):
        return (e["badge"] if e["badge"] is not None else 99, e["stone"])

    entries.sort(key=order)

    out = {
        "source": "Boundless Black 2 developer docs (Mega Stones) + PokeAPI",
        "source_url": "https://magickappy.github.io/boundless-black-2/docs/",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": len(entries),
        "with_form_data": with_form,
        "custom_megas": len(entries) - with_form,
        "entries": entries,
    }
    with open(os.path.join(D, "mega-evolution.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print(f"Total: {len(entries)} | with form data: {with_form} | custom (no stats): {len(entries)-with_form}")
    customs = [e["stone"] for e in entries if e["mega_form"] is None]
    print(f"Custom: {', '.join(customs)}")

    print("\nSamples:")
    for name in ("Scizorite", "Charizardite X", "Mewtwonite Y", "Pyroarite", "Zygardite", "Lucarionite Z", "Butterfreeite G"):
        e = next((x for x in entries if x["stone"] == name), None)
        if not e:
            continue
        if e["mega_form"]:
            m = e["mega_form"]
            print(f"  {name:16s} -> {m['display_name']:20s} {m['types']} BST={m['base_stats']['total']} "
                  f"delta={e.get('stat_delta', {}).get('total')} | {e['location'][:30]}")
        else:
            print(f"  {name:16s} -> CUSTOM ({e['species']}) | {e['location'][:30]}")


if __name__ == "__main__":
    main()
