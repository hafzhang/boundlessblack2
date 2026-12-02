"""
Enrich pokemon.json with PokeAPI data: base stats, types, abilities,
national dex id, height/weight, genus, dex entries, evolution chain,
type defenses.

Inputs : data/pokemon.json + downloads/pokeapi/*.csv
Outputs: data/pokemon.json (in place, enriched)
         data/evolutions.json (species-level evolution graph)
         data/type-efficacy.json (18x18 type chart)
"""
import csv
import io
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict

ROOT = r"d:\wangzhan\boundlessblack2"
CSV_DIR = os.path.join(ROOT, "downloads", "pokeapi")
DATA_DIR = os.path.join(ROOT, "data")
EN = 9  # English language id in PokeAPI


# --------------------------------------------------------------------------
# CSV helpers
# --------------------------------------------------------------------------
def load_csv(name):
    path = os.path.join(CSV_DIR, name)
    if not os.path.exists(path):
        print(f"  [warn] missing {name}, skipping related data")
        return []
    with open(path, "rb") as f:
        raw = f.read()
    # Truncated download detection: a complete CSV ends with a newline
    if raw and not raw.endswith(b"\n"):
        print(f"  [warn] {name} looks incomplete ({len(raw):,} B, no trailing newline) — download still running? Skipping.")
        return []
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        print(f"  [warn] {name} is not valid UTF-8 ({e}); skipping")
        return []
    return list(csv.DictReader(io.StringIO(text)))


def normalize(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


print("Loading PokeAPI CSVs ...")
pokemon_rows = load_csv("pokemon.csv")
pokemon_stats = load_csv("pokemon_stats.csv")
stats_rows = load_csv("stats.csv")
pokemon_types = load_csv("pokemon_types.csv")
types_rows = load_csv("types.csv")
pokemon_abilities = load_csv("pokemon_abilities.csv")
abilities_rows = load_csv("abilities.csv")
ability_names = load_csv("ability_names.csv")
species_rows = load_csv("pokemon_species.csv")
species_names = load_csv("pokemon_species_names.csv")
flavor_rows = load_csv("pokemon_species_flavor_text.csv")
evo_rows = load_csv("pokemon_evolution.csv")
evo_trigger_rows = load_csv("evolution_triggers.csv")
items_rows = load_csv("items.csv")
item_names = load_csv("item_names.csv")
versions_rows = load_csv("versions.csv")
type_efficacy_rows = load_csv("type_efficacy.csv")

# --------------------------------------------------------------------------
# Build lookups
# --------------------------------------------------------------------------
stat_id_name = {int(r["id"]): r["identifier"] for r in stats_rows}
STAT_MAP = {
    "hp": "hp", "attack": "attack", "defense": "defense",
    "special-attack": "sp_atk", "special-defense": "sp_def", "speed": "speed",
}

type_id_name = {int(r["id"]): r["identifier"] for r in types_rows}

ability_id_name = {int(r["id"]): r["identifier"] for r in abilities_rows}
ability_display = {}
for r in ability_names:
    if int(r["local_language_id"]) == EN:
        ability_display[int(r["ability_id"])] = r["name"]

version_id_name = {int(r["id"]): r["identifier"] for r in versions_rows}

item_id_name = {int(r["id"]): r["identifier"] for r in items_rows}
item_display = {}
for r in item_names:
    if int(r["local_language_id"]) == EN:
        item_display[int(r["item_id"])] = r["name"]

evo_trigger_name = {int(r["id"]): r["identifier"] for r in evo_trigger_rows}

# pokemon id -> row
poke_by_id = {int(r["id"]): r for r in pokemon_rows}
# identifier -> pokemon id (first/default match wins)
poke_by_identifier = {}
for r in pokemon_rows:
    ident = r["identifier"]
    if ident not in poke_by_identifier:
        poke_by_identifier[ident] = int(r["id"])
    # also index normalized
# normalized identifier -> pokemon id
poke_by_norm = defaultdict(list)
for r in pokemon_rows:
    poke_by_norm[normalize(r["identifier"])].append(int(r["id"]))

# stats per pokemon
stats_by_poke = defaultdict(dict)
for r in pokemon_stats:
    pid = int(r["pokemon_id"])
    sid = int(r["stat_id"])
    key = STAT_MAP.get(stat_id_name.get(sid, ""))
    if key:
        stats_by_poke[pid][key] = int(r["base_stat"])

# types per pokemon (ordered by slot)
types_by_poke = defaultdict(list)
for r in sorted(pokemon_types, key=lambda x: int(x["slot"])):
    pid = int(r["pokemon_id"])
    t = type_id_name.get(int(r["type_id"]))
    if t:
        types_by_poke[pid].append(t.capitalize())

# abilities per pokemon
abilities_by_poke = defaultdict(list)
for r in pokemon_abilities:
    pid = int(r["pokemon_id"])
    aid = int(r["ability_id"])
    name = ability_display.get(aid, ability_id_name.get(aid, "?"))
    hidden = r.get("is_hidden", "0") == "1"
    slot = int(r.get("slot", 0) or 0)
    abilities_by_poke[pid].append({"name": name, "hidden": hidden, "slot": slot})
for pid in abilities_by_poke:
    abilities_by_poke[pid].sort(key=lambda x: (x["hidden"], x["slot"]))

# species by id
species_by_id = {int(r["id"]): r for r in species_rows}

species_name_en = {}
species_genus_en = {}
for r in species_names:
    if int(r["local_language_id"]) == EN:
        sid = int(r["pokemon_species_id"])
        species_name_en[sid] = r["name"]
        species_genus_en[sid] = r.get("genus", "")

# flavor text: species -> [(version_id, text)]
flavor_by_species = defaultdict(list)
for r in flavor_rows:
    if int(r["language_id"]) == EN:
        sid = int(r["species_id"])
        text = re.sub(r"[\x0c\n\r]+", " ", r["flavor_text"]).strip()
        text = re.sub(r"\s+", " ", text)
        flavor_by_species[sid].append((int(r["version_id"]), text))

# evolution graph (species level)
# pokemon_evolution.csv: evolved_species_id, evolution_trigger_id, minimum_level, trigger_item_id, ...
evo_by_species = {}
for r in evo_rows:
    sid = int(r["evolved_species_id"])
    trigger = evo_trigger_name.get(int(r["evolution_trigger_id"]), "level-up") if r.get("evolution_trigger_id") else "level-up"

    parts = []
    if trigger == "level-up":
        lvl = r.get("minimum_level") or ""
        if lvl and lvl != "":
            parts.append(f"Level {lvl}")
        else:
            parts.append("Level up")
        if r.get("time_of_day"):
            parts.append(f"at {r['time_of_day']}")
        if r.get("minimum_happiness") and r["minimum_happiness"] not in ("", "0"):
            parts.append(f"with friendship ≥{r['minimum_happiness']}")
        if r.get("known_move_id"):
            parts.append("knowing a specific move")
        if r.get("location_id") and r["location_id"] != "":
            parts.append("at a specific location")
    elif trigger == "use-item":
        item = item_display.get(int(r["trigger_item_id"])) if r.get("trigger_item_id") else None
        parts.append(f"Use {item}" if item else "Use an item")
    elif trigger == "trade":
        parts.append("Trade")
        if r.get("held_item_id"):
            item = item_display.get(int(r["held_item_id"]))
            if item:
                parts.append(f"holding {item}")
        if r.get("trade_species_id"):
            parts.append("for a specific Pokémon")
    else:
        parts.append(trigger.replace("-", " ").capitalize())

    method = " ".join(parts).strip() or trigger

    # Trigger item may also be set for level-up (e.g. held item evolutions)
    if r.get("trigger_item_id") and trigger == "level-up":
        item = item_display.get(int(r["trigger_item_id"]))
        if item:
            method += f" holding {item}"

    evo_by_species[sid] = {
        "from_species_id": None,  # filled below from species.evolves_from_species_id
        "method": method,
    }

# fill from_species_id from species table
for sid, info in evo_by_species.items():
    sp = species_by_id.get(sid)
    if sp and sp.get("evolves_from_species_id"):
        info["from_species_id"] = int(sp["evolves_from_species_id"])

# build children map
evo_children = defaultdict(list)
for sid, info in evo_by_species.items():
    parent = info["from_species_id"]
    if parent:
        evo_children[parent].append({
            "species_id": sid,
            "name": species_name_en.get(sid, "?"),
            "method": info["method"],
        })

# Ensure every referenced species (especially chain roots) has a node
_referenced = set(evo_by_species.keys())
for _info in list(evo_by_species.values()):
    if _info["from_species_id"]:
        _referenced.add(_info["from_species_id"])
for _sid in _referenced:
    if _sid not in evo_by_species:
        evo_by_species[_sid] = {"from_species_id": None, "method": None}

# type efficacy: (attacking_type_id, defending_type_id) -> factor
type_efficacy = {}
for r in type_efficacy_rows:
    atk = type_id_name.get(int(r["damage_type_id"]))
    dfn = type_id_name.get(int(r["target_type_id"]))
    if atk and dfn:
        type_efficacy[(atk, dfn)] = int(r["damage_factor"]) / 100.0

ALL_TYPES = ["normal", "fire", "water", "electric", "grass", "ice", "fighting",
             "poison", "ground", "flying", "psychic", "bug", "rock", "ghost",
             "dragon", "dark", "steel", "fairy"]


def compute_defenses(types_lower):
    """Return dict defending-type -> multiplier when hit by each attacking type."""
    result = {}
    for atk in ALL_TYPES:
        mult = 1.0
        for dfn in types_lower:
            mult *= type_efficacy.get((atk, dfn), 1.0)
        result[atk.capitalize()] = mult
    return result


# --------------------------------------------------------------------------
# Name -> PokeAPI identifier matching
# --------------------------------------------------------------------------
REGIONAL = {
    "Alolan": "alola",
    "Galarian": "galar",
    "Hisuian": "hisui",
    "Paldean": "paldea",
}

# explicit overrides: our display name -> pokeapi identifier
EXPLICIT = {
    "Farfetch'd": "farfetchd",
    "Sirfetch'd": "sirfetchd",
    "Galarian Farfetch'd": "farfetchd-galar",
    "Pa'u Oricorio": "oricorio-pau",
    "Type: Null": "type-null",
    "Mr. Mime": "mr-mime",
    "Mr. Rime": "mr-rime",
    "Mime Jr.": "mime-jr",
    "Galarian Mr. Mime": "mr-mime-galar",
    "Battle Bond Greninja": "greninja-battle-bond",
    "Blue Plumage Squawkabilly": "squawkabilly-blue-plumage",
    "Bloodmoon Ursaluna": "ursaluna-bloodmoon",
    "Standard Galarian Darmanitan": "darmanitan-galar-standard",
    "Autumn Deerling": "deerling",
    "Autumn Sawsbuck": "sawsbuck",
    "Summer Deerling": "deerling",
    "Summer Sawsbuck": "sawsbuck",
    "Winter Deerling": "deerling",
    "Winter Sawsbuck": "sawsbuck",
    "Paldean Tauros (Aqua Breed)": "tauros-paldea-aqua-breed",
    "Paldean Tauros (Blaze Breed)": "tauros-paldea-blaze-breed",
    "Paldean Tauros (Combat Breed)": "tauros-paldea-combat-breed",
    "Blue-Striped Basculin": "basculin-blue-striped",
    "White Plumage Squawkabilly": "squawkabilly-white-plumage",
    "Yellow Plumage Squawkabilly": "squawkabilly-yellow-plumage",
    "Pom-pom Oricorio": "oricorio-pom-pom",
    "Sensu Oricorio": "oricorio-sensu",
    "Droopy Form Tatsugiri": "tatsugiri-droopy",
    "Stretchy Form Tatsugiri": "tatsugiri-stretchy",
    "Sandy Wormadam": "wormadam-sandy",
    "Midnight Lycanroc": "lycanroc-midnight",
    "Therian Tornadus": "tornadus-therian",
    "Therian Thundurus": "thundurus-therian",
    "Own Tempo Rockruff": "rockruff-own-tempo",
    "Original Cap Pikachu": "pikachu-original-cap",
    "Wash Rotom": "rotom-wash",
    "East Gastrodon": "gastrodon",
}


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def to_identifier(name: str) -> str:
    """Convert a display name to a PokeAPI identifier."""
    s = name.replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u2640", "-f").replace("\u2642", "-m")  # Nidoran♀/♂
    if s in EXPLICIT:
        return EXPLICIT[s]
    # regional prefix
    for prefix, suffix in REGIONAL.items():
        if s.startswith(prefix + " "):
            base = s[len(prefix) + 1:]
            base_id = to_identifier(base)
            return f"{base_id}-{suffix}"
    # generic
    s = strip_accents(s).lower()
    s = re.sub(r"['.]", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def find_default_form(base_ident: str):
    """Find the default-form pokemon for a species-like identifier.

    e.g. 'aegislash' -> 'aegislash-shield', 'zygarde' -> 'zygarde-50'.
    Prefers entries flagged is_default=1.
    """
    prefix = base_ident + "-"
    candidates = [
        (pid, r) for ident, pid in poke_by_identifier.items()
        if ident.startswith(prefix)
        for r in [poke_by_id.get(pid, {})]
    ]
    if not candidates:
        return None
    defaults = [c for c in candidates if c[1].get("is_default") == "1"]
    return (defaults or candidates)[0][0]


def match_pokemon(name: str):
    """Return (pokemon_id, matched_identifier) or (None, None)."""
    ident = to_identifier(name)
    if ident in poke_by_identifier:
        return poke_by_identifier[ident], ident
    # try normalized
    norm = normalize(ident)
    candidates = poke_by_norm.get(norm, [])
    if candidates:
        return candidates[0], ident
    # try direct normalized of original name
    norm2 = normalize(name)
    if norm2 in poke_by_norm:
        return poke_by_norm[norm2][0], ident
    # fall back to the species' default form
    default_pid = find_default_form(ident)
    if default_pid is not None:
        return default_pid, ident
    return None, None


# --------------------------------------------------------------------------
# Enrich
# --------------------------------------------------------------------------
print("\nEnriching pokemon ...")
with open(os.path.join(DATA_DIR, "pokemon.json"), encoding="utf-8") as f:
    pokemon = json.load(f)

# --------------------------------------------------------------------------
# Make sure every national-dex species has a page (1,025 total).
# Regional forms found in the docs stay as extra pages on top of these.
# --------------------------------------------------------------------------
def species_slug(text: str) -> str:
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = text.replace("\u2640", "-f").replace("\u2642", "-m")
    text = strip_accents(text).lower()
    text = re.sub(r"['.]", "", text)
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text


species_name_by_slug = {species_slug(name): name for name in species_name_en.values()}
deduped = {}
for p in pokemon:
    key = species_slug(p["name"])
    if key not in deduped:
        deduped[key] = p
        continue
    existing = deduped[key]
    for flag in ("seen_in_wild", "seen_in_trainers"):
        existing[flag] = bool(existing.get(flag) or p.get(flag))
    if key in species_name_by_slug:
        existing["name"] = species_name_by_slug[key].replace("\u2019", "'").replace("\u2018", "'")
        existing["slug"] = key

removed_duplicates = len(pokemon) - len(deduped)
pokemon = list(deduped.values())
if removed_duplicates:
    print(f"  Removed {removed_duplicates} duplicate name entries")

used_slugs = {p["slug"] for p in pokemon if p.get("slug")}
known_names = {species_slug(p["name"]) for p in pokemon}
added_species = 0
for sid in sorted(species_by_id):
    nm = species_name_en.get(sid)
    if not nm or species_slug(nm) in known_names:
        continue
    slug = species_slug(nm)
    if slug in used_slugs:
        n = 2
        while f"{slug}-{n}" in used_slugs:
            n += 1
        slug = f"{slug}-{n}"
    used_slugs.add(slug)
    known_names.add(species_slug(nm))
    pokemon.append({
        "name": nm,
        "slug": slug,
        "types": [],
        "abilities": [],
        "moves": [],
        "is_regional_form": False,
        "seen_in_wild": False,
        "seen_in_trainers": False,
        "base_stats": None,
        "evolution": None,
        "dex_entries": None,
        "national_id": sid,
    })
    added_species += 1

print(f"  Added {added_species} national-dex species absent from the docs "
      f"(now {len(pokemon)} entries)")

matched = 0
unmatched = []
enriched = []

for p in pokemon:
    pid, ident = match_pokemon(p["name"])
    if pid is None:
        unmatched.append(p["name"])
        p["pokeapi_match"] = None
        enriched.append(p)
        continue

    matched += 1
    row = poke_by_id.get(pid, {})
    species_id = int(row.get("species_id", 0) or 0)
    sp = species_by_id.get(species_id, {})

    # base stats
    st = stats_by_poke.get(pid, {})
    if st:
        total = sum(st.get(k, 0) for k in ("hp", "attack", "defense", "sp_atk", "sp_def", "speed"))
        p["base_stats"] = {
            "hp": st.get("hp", 0),
            "attack": st.get("attack", 0),
            "defense": st.get("defense", 0),
            "sp_atk": st.get("sp_atk", 0),
            "sp_def": st.get("sp_def", 0),
            "speed": st.get("speed", 0),
            "total": total,
        }
    else:
        p["base_stats"] = None

    # types (overwrite; PokeAPI is authoritative)
    tps = types_by_poke.get(pid, [])
    if tps:
        p["types"] = tps

    # abilities
    ab = abilities_by_poke.get(pid, [])
    if ab:
        p["abilities_detail"] = ab
        p["abilities"] = [a["name"] for a in ab]

    # physical data
    p["national_id"] = species_id or p.get("national_id")
    p["pokeapi_id"] = pid
    p["pokeapi_match"] = ident
    try:
        p["height_m"] = round(int(row.get("height", 0)) / 10.0, 1)
        p["weight_kg"] = round(int(row.get("weight", 0)) / 10.0, 1)
    except (ValueError, TypeError):
        p["height_m"] = None
        p["weight_kg"] = None
    be = row.get("base_experience", "")
    p["base_experience"] = int(be) if be not in ("", None) else None

    # species-level
    p["species_id"] = species_id
    p["species_name"] = species_name_en.get(species_id, p["name"])
    p["genus"] = species_genus_en.get(species_id)
    p["is_legendary"] = sp.get("is_legendary", "0") == "1"
    p["is_mythical"] = sp.get("is_mythical", "0") == "1"
    p["is_baby"] = sp.get("is_baby", "0") == "1"
    gen = sp.get("generation_id", "")
    p["generation"] = int(gen) if gen not in ("", None) else None
    p["capture_rate"] = int(sp["capture_rate"]) if sp.get("capture_rate") not in ("", None) else None
    p["base_happiness"] = int(sp["base_happiness"]) if sp.get("base_happiness") not in ("", None) else None
    p["growth_rate"] = sp.get("growth_rate_id")
    p["is_mythical_flag"] = sp.get("is_mythical", "0") == "1"

    # dex entries: latest unique English texts
    entries = flavor_by_species.get(species_id, [])
    seen_text = set()
    dex = []
    for vid, text in sorted(entries, key=lambda x: -x[0]):
        if text in seen_text:
            continue
        seen_text.add(text)
        dex.append({"version": version_id_name.get(vid, str(vid)), "text": text})
        if len(dex) >= 6:
            break
    p["dex_entries"] = dex

    # type defenses
    p["type_defenses"] = compute_defenses([t.lower() for t in p["types"]])

    # evolution chain (species level)
    parent = sp.get("evolves_from_species_id", "")
    evo = {
        "species_id": species_id,
        "evolves_from": None,
        "evolves_to": [],
    }
    if parent not in ("", None):
        p_sid = int(parent)
        info = evo_by_species.get(species_id, {})
        evo["evolves_from"] = {
            "species_id": p_sid,
            "name": species_name_en.get(p_sid, "?"),
            "method": info.get("method", "?"),
        }
    for child in evo_children.get(species_id, []):
        evo["evolves_to"].append({
            "species_id": child["species_id"],
            "name": species_name_en.get(child["species_id"], "?"),
            "method": child["method"],
        })
    p["evolution"] = evo

    enriched.append(p)

# 标记条目是否出现在野外或训练家文档中；不代表玩家可获取
for p in enriched:
    p["in_bb2"] = bool(p.get("seen_in_wild") or p.get("seen_in_trainers"))

print(f"  Matched: {matched} / {len(pokemon)}")
print(f"  Unmatched: {len(unmatched)}")
if unmatched:
    print("  Unmatched names:")
    for n in unmatched:
        print(f"    - {n}")

# --------------------------------------------------------------------------
# Write outputs
# --------------------------------------------------------------------------
with open(os.path.join(DATA_DIR, "pokemon.json"), "w", encoding="utf-8") as f:
    json.dump(enriched, f, indent=2, ensure_ascii=False)
print(f"\nWrote pokemon.json ({len(enriched)} entries)")

# evolution graph file
evo_out = {
    "generated_at": None,
    "source": "PokeAPI evolution data (species level)",
    "chains": {},
}
for sid, info in evo_by_species.items():
    node = {
        "species_id": sid,
        "name": species_name_en.get(sid, "?"),
        "evolves_from": info["from_species_id"],
        "method": info["method"],
        "evolves_to": evo_children.get(sid, []),
    }
    evo_out["chains"][str(sid)] = node
with open(os.path.join(DATA_DIR, "evolutions.json"), "w", encoding="utf-8") as f:
    json.dump(evo_out, f, indent=2, ensure_ascii=False)
print(f"Wrote evolutions.json ({len(evo_out['chains'])} species nodes)")

# type efficacy matrix
type_out = {
    "types": [t.capitalize() for t in ALL_TYPES],
    "efficacy": {f"{a.capitalize()}|{d.capitalize()}": v for (a, d), v in type_efficacy.items()},
}
with open(os.path.join(DATA_DIR, "type-efficacy.json"), "w", encoding="utf-8") as f:
    json.dump(type_out, f, indent=2, ensure_ascii=False)
print(f"Wrote type-efficacy.json ({len(type_out['efficacy'])} entries)")

# update meta
meta_path = os.path.join(DATA_DIR, "meta.json")
with open(meta_path, encoding="utf-8") as f:
    meta = json.load(f)
national_ids = {p["national_id"] for p in enriched if p.get("national_id")}
documented = [p for p in enriched if p.get("in_bb2")]
meta["stats"]["total_pokemon"] = len(enriched)
meta["stats"]["national_dex_species"] = len(national_ids)
meta["stats"]["form_and_variant_entries"] = len(enriched) - len(national_ids)
meta["stats"]["pokemon_in_bb2"] = len(documented)
meta["stats"]["documented_entries"] = len(documented)
meta["stats"]["documented_species"] = len({p["national_id"] for p in documented if p.get("national_id")})
meta["stats"]["pokemon_with_base_stats"] = sum(1 for p in enriched if p.get("base_stats"))
meta["stats"]["pokemon_with_evolution"] = sum(1 for p in enriched if p.get("evolution"))
meta["stats"]["pokemon_with_dex_entries"] = sum(1 for p in enriched if p.get("dex_entries"))
meta["stats"]["pokemon_with_types"] = sum(1 for p in enriched if p.get("types"))
meta["stats"]["pokemon_with_abilities"] = sum(1 for p in enriched if p.get("abilities"))
meta["stats"]["pokemon_matched_pokeapi"] = matched
meta["stats"]["pokemon_unmatched_pokeapi"] = len(unmatched)
meta["enriched_from"] = "PokeAPI CSV dumps (data/v2/csv)"
with open(meta_path, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2, ensure_ascii=False)
print("Updated meta.json")

# write unmatched report
with open(os.path.join(DATA_DIR, "_unmatched.json"), "w", encoding="utf-8") as f:
    json.dump(unmatched, f, indent=2, ensure_ascii=False)
