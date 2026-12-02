#!/usr/bin/env python3
"""
Parse Boundless Black 2 developer docs HTML into 5 JSON data files.

Input:  downloads/docs_full.html  (magickappy.github.io/boundless-black-2/docs/index.html)
Output:
  data/regions.json       - 所有区域（route section）
  data/encounters.json     - 所有野生遭遇（反向关联 region + pokemon）
  data/pokemon.json        - 所有出现过的宝可梦（从野生遭遇 + 训练家队伍合并，含属性/特性）
  data/evolutions.json     - 进化链（此 HTML 不含，输出空结构）
  data/patches.json        - 版本更新（此 HTML 不含，输出空结构）
  data/meta.json           - 元数据（数据源版本、生成时间、统计）
"""

import json
import re
import os
from html import unescape
from datetime import datetime, timezone
from collections import defaultdict

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Auto-find the latest HTML in downloads/
_DOWNLOADS_DIR = r"d:\wangzhan\boundlessblack2\downloads"
_html_files = sorted(
    (os.path.join(_DOWNLOADS_DIR, f) for f in os.listdir(_DOWNLOADS_DIR) if f.endswith(".html")),
    key=lambda p: os.path.getsize(p),  # largest = likely the complete one
    reverse=True,
)
INPUT_PATH = _html_files[0] if _html_files else r"d:\wangzhan\boundlessblack2\downloads\docs_full.html"
print(f"Auto-selected input: {INPUT_PATH} ({os.path.getsize(INPUT_PATH):,} bytes)")
OUTPUT_DIR = r"d:\wangzhan\boundlessblack2\data"
DATA_VERSION = "v1.0.8"  # Developer docs version stated in docs

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

PHASE_MAP = {
    "pre": "unova-pre-game",
    "post": "unova-post-game",
    "johto": "johto",
    "pre post": "unova-pre-game",  # appears on shared routes; treat as pre-game primary
}

def slugify(text: str) -> str:
    """Convert a display name to a URL slug."""
    # HTML entity decode
    text = unescape(text)
    # Remove anything after colon (sub-region indicator), keep the whole thing
    # Lowercase, replace non-alnum with hyphen
    text = text.lower()
    # Handle special chars
    text = re.sub(r"[''\"″]", "", text)  # curly quotes
    text = re.sub(r"[^\w\s-]", " ", text)
    text = re.sub(r"\s+", "-", text.strip())
    text = re.sub(r"-+", "-", text)
    return text

def clean_name(raw: str) -> str:
    """Clean a pokemon name from HTML."""
    name = unescape(raw).strip()
    # Remove trailing form qualifiers like "(Aqua Breed)" for now
    # But keep them for disambiguation - Paldean Tauros variants are distinct entries
    return name

def parse_lv(text: str) -> tuple[int | None, int | None]:
    """Parse 'Lv 36–41' or 'Lv 5' into (min, max)."""
    text = text.strip()
    m = re.search(r"Lv\s*(\d+)(?:\s*[–\-~]\s*(\d+))?", text)
    if not m:
        return None, None
    lo = int(m.group(1))
    hi = int(m.group(2)) if m.group(2) else lo
    return lo, hi

def parse_rate(text: str) -> int | None:
    """Parse '60%' into 60."""
    m = re.search(r"(\d+)%", text)
    return int(m.group(1)) if m else None

def strip_tags(text: str) -> str:
    """Remove HTML tags."""
    return re.sub(r"<[^>]+>", "", text)

# ---------------------------------------------------------------------------
# Load HTML
# ---------------------------------------------------------------------------

print(f"Loading {INPUT_PATH} ...")
with open(INPUT_PATH, "r", encoding="utf-8", errors="replace") as f:
    html = f.read()
print(f"  {len(html):,} chars")

# ---------------------------------------------------------------------------
# 1. Parse Regions & Wild Encounters
# ---------------------------------------------------------------------------

print("\n=== Parsing regions & wild encounters ===")

regions = []
encounters = []

# Find all <section class="route" data-phase="..."> blocks
# Use a simple regex to find boundaries
route_pat = re.compile(
    r'<section class="route"([^>]*)>(.*?)</section>',
    re.DOTALL
)

for m in route_pat.finditer(html):
    attrs = m.group(1)
    body = m.group(2)

    phase_raw = re.search(r'data-phase="([^"]+)"', attrs)
    phase_raw = phase_raw.group(1) if phase_raw else "pre"
    phase = PHASE_MAP.get(phase_raw, phase_raw.split()[0])

    # Extract region name from <header><h2>...</h2></header>
    h2_m = re.search(r'<h2[^>]*>([^<]+)</h2>', body)
    if not h2_m:
        continue
    region_name = unescape(h2_m.group(1))
    region_slug = slugify(region_name)

    region_entry = {
        "slug": region_slug,
        "name": region_name,
        "phase": phase,
        "encounter_methods": [],
        "level_min": None,
        "level_max": None,
        "encounter_count": 0,
    }

    # Parse encounter methods
    methods = body.split('<div class="method">')
    seen_methods = set()

    for method_block in methods[1:]:  # skip first (empty or before first method)
        # Method name
        h3_m = re.search(r'<h3[^>]*>([^<]+)</h3>', method_block)
        if not h3_m:
            continue
        method_name = unescape(h3_m.group(1)).strip()

        # Skip "Same as X" markers
        same_m = re.search(r'class="same"[^>]*>([^<]+)', method_block)
        if same_m:
            # Still record the method name but skip encounter parsing
            if method_name not in seen_methods:
                seen_methods.add(method_name)
                region_entry["encounter_methods"].append(method_name)
            continue

        if method_name not in seen_methods:
            seen_methods.add(method_name)
            region_entry["encounter_methods"].append(method_name)

        # Parse each <li> in the ordered list
        for li_m in re.finditer(r'<li([^>]*)>(.*?)</li>', method_block, re.DOTALL):
            li_attrs = li_m.group(1)
            li_body = li_m.group(2)

            # Pokemon name
            name_m = re.search(r'class="name">([^<]+)', li_body)
            if not name_m:
                continue
            poke_name = clean_name(name_m.group(1))

            # Encounter rate
            odds_m = re.search(r'class="odds">([^<]+)', li_body)
            rate = parse_rate(odds_m.group(1)) if odds_m else None

            # Level range
            lv_m = re.search(r'class="lv"[^>]*>(.*?)</span>', li_body, re.DOTALL)
            if lv_m:
                lv_text = strip_tags(lv_m.group(1))
                lo, hi = parse_lv(lv_text)
            else:
                lo, hi = None, None

            # Image alt (sometimes contains pokemon name, but we have it already)
            img_m = re.search(r'<img[^>]*alt="([^"]*)"', li_body)
            img_alt = img_m.group(1) if img_m else None

            encounters.append({
                "region_slug": region_slug,
                "region_name": region_name,
                "pokemon_name": poke_name,
                "encounter_method": method_name,
                "rate_percent": rate,
                "level_min": lo,
                "level_max": hi,
                "phase": phase,
                "new_band": "new-band" in li_attrs,
            })

            # Update region level range
            if lo is not None:
                if region_entry["level_min"] is None or lo < region_entry["level_min"]:
                    region_entry["level_min"] = lo
            if hi is not None:
                if region_entry["level_max"] is None or hi > region_entry["level_max"]:
                    region_entry["level_max"] = hi
            region_entry["encounter_count"] += 1

    regions.append(region_entry)

print(f"  Regions parsed: {len(regions)}")
print(f"  Encounters parsed: {len(encounters)}")

# ---------------------------------------------------------------------------
# 2. Parse Trainer Parties -> Pokemon data (types, abilities, moves)
# ---------------------------------------------------------------------------

print("\n=== Parsing trainer parties ===")

# Build pokemon data dict from trainer encounters
pokemon_from_trainers = {}

# Find all <section class="place" ...> blocks
place_pat = re.compile(
    r'<section class="place"([^>]*)>(.*?)</section>',
    re.DOTALL
)

poke_pat = re.compile(
    r'class="poke">(.*?)</div>\s*</div>\s*<ul class="pmoves">(.*?)</ul>',
    re.DOTALL
)

# Also catch pokes where pmoves might be missing or structured differently
poke_pat2 = re.compile(
    r'class="poke">(.*?)(?:</div>\s*</div>\s*<ul class="pmoves">|\s*(?:</div>){2})',
    re.DOTALL
)

for place_m in place_pat.finditer(html):
    place_body = place_m.group(2)

    # Find all trainer parties within
    for poke_m in poke_pat.finditer(place_body):
        poke_body = poke_m.group(1)
        moves_body = poke_m.group(2)

        # Name + level
        pname_m = re.search(r'class="pname">([^<]+)', poke_body)
        if not pname_m:
            continue
        pname_raw = strip_tags(pname_m.group(1)).strip()
        # Split name from level
        parts = pname_raw.split("Lv")
        poke_name = clean_name(parts[0].strip())

        # Level
        lv = None
        if len(parts) > 1:
            lv_m = re.search(r'(\d+)', parts[1])
            if lv_m:
                lv = int(lv_m.group(1))

        # Types
        types = []
        for t_m in re.finditer(r'class="type"[^>]*>([^<]+)', poke_body):
            types.append(t_m.group(1).strip())

        # Facts (ability, held item, nature)
        facts = []
        for f_m in re.finditer(r'class="fact">([^<]+)', poke_body):
            facts.append(f_m.group(1).strip())

        # Moves
        moves = []
        for mv_m in re.finditer(r'>([^<]+)</li>', moves_body):
            move = mv_m.group(1).strip()
            if move and not move.startswith("<"):
                moves.append(move)

        # Image alt
        img_m = re.search(r'<img[^>]*alt="([^"]*)"', poke_body)
        img_alt = img_m.group(1) if img_m else None

        entry = pokemon_from_trainers.setdefault(poke_name, {
            "name": poke_name,
            "types": set(),
            "abilities": set(),
            "moves": set(),
            "seen_levels": [],
        })
        for t in types:
            entry["types"].add(t)
        # First fact is usually ability
        if facts:
            entry["abilities"].add(facts[0])
        for m in moves:
            entry["moves"].add(m)
        if lv is not None:
            entry["seen_levels"].append(lv)

# Convert sets to sorted lists
for name, entry in pokemon_from_trainers.items():
    entry["types"] = sorted(entry["types"])
    entry["abilities"] = sorted(entry["abilities"])
    entry["moves"] = sorted(entry["moves"])
    if entry["seen_levels"]:
        entry["level_seen_min"] = min(entry["seen_levels"])
        entry["level_seen_max"] = max(entry["seen_levels"])
    entry.pop("seen_levels", None)

print(f"  Unique pokemon from trainer parties: {len(pokemon_from_trainers)}")

# ---------------------------------------------------------------------------
# 3. Parse Wild Encounters to also get unique pokemon names
# ---------------------------------------------------------------------------

print("\n=== Building pokemon list from encounters ===")

wild_pokemon_names = set()
for enc in encounters:
    wild_pokemon_names.add(enc["pokemon_name"])

print(f"  Unique pokemon from wild encounters: {len(wild_pokemon_names)}")

# ---------------------------------------------------------------------------
# 4. Merge -> Final pokemon.json
# ---------------------------------------------------------------------------

print("\n=== Merging pokemon data ===")

# Start with trainer data (richer: types, abilities, moves)
# Then add wild-only pokemon (no type data from this HTML)
all_poke_names = set(wild_pokemon_names) | set(pokemon_from_trainers.keys())

pokemon_list = []

for name in sorted(all_poke_names):
    entry = pokemon_from_trainers.get(name, {
        "name": name,
        "types": [],
        "abilities": [],
        "moves": [],
    })

    # Compute slug
    slug = slugify(name)
    # Handle special cases for regional forms
    if name in ("Standard Galarian Darmanitan",):
        slug = slugify(name.replace("Standard ", ""))
    if name.startswith("Autumn ") or name.startswith("Spring ") or name.startswith("Summer ") or name.startswith("Winter "):
        slug = slug  # keep full seasonal form name as slug

    entry["slug"] = slug

    # Is regional form?
    form_keywords = ["Alolan", "Galarian", "Hisuian", "Paldean", "Standard", "Autumn", "Spring", "Summer", "Winter"]
    is_form = any(k in name for k in form_keywords)
    entry["is_regional_form"] = is_form

    # Has wild encounters?
    entry["seen_in_wild"] = name in wild_pokemon_names
    entry["seen_in_trainers"] = name in pokemon_from_trainers

    # Note: Base stats, evolution chain, dex data NOT in this HTML
    entry["base_stats"] = None
    entry["evolution"] = None
    entry["dex_entries"] = None

    pokemon_list.append(entry)

pokemon_by_name = {p["name"]: p for p in pokemon_list}

print(f"  Total unique pokemon: {len(pokemon_list)}")
print(f"  With types: {sum(1 for p in pokemon_list if p['types'])}")
print(f"  With abilities: {sum(1 for p in pokemon_list if p['abilities'])}")
print(f"  Regional forms: {sum(1 for p in pokemon_list if p['is_regional_form'])}")

# ---------------------------------------------------------------------------
# 5. De-duplicate regions (same name in same phase)
# ---------------------------------------------------------------------------

print("\n=== De-duplicating regions ===")

# Some regions appear multiple times in the same phase (e.g. Relic Passage has 2 sections)
# Merge encounters under one region entry
region_key = lambda r: (r["slug"], r["phase"])

merged_regions = {}
for r in regions:
    key = region_key(r)
    if key not in merged_regions:
        merged_regions[key] = r
    else:
        # Merge methods and update counts
        existing = merged_regions[key]
        for m in r["encounter_methods"]:
            if m not in existing["encounter_methods"]:
                existing["encounter_methods"].append(m)
        existing["encounter_count"] += r["encounter_count"]
        if r["level_min"] is not None:
            if existing["level_min"] is None or r["level_min"] < existing["level_min"]:
                existing["level_min"] = r["level_min"]
        if r["level_max"] is not None:
            if existing["level_max"] is None or r["level_max"] > existing["level_max"]:
                existing["level_max"] = r["level_max"]

regions = sorted(merged_regions.values(), key=lambda r: (r["phase"], r["name"]))
print(f"  Regions after merge: {len(regions)}")

# Also de-duplicate encounters (same pokemon + same method in same region)
encounter_key = lambda e: (e["region_slug"], e["pokemon_name"], e["encounter_method"])
seen_encounters = {}
unique_encounters = []
for enc in encounters:
    key = encounter_key(enc)
    if key not in seen_encounters:
        seen_encounters[key] = enc
        unique_encounters.append(enc)
    else:
        # Take the one with more specific level range
        existing = seen_encounters[key]
        if existing["level_min"] is None or (enc["level_min"] is not None and enc["level_min"] < existing["level_min"]):
            existing["level_min"] = enc["level_min"]
        if existing["level_max"] is None or (enc["level_max"] is not None and enc["level_max"] > existing["level_max"]):
            existing["level_max"] = enc["level_max"]
        # Keep lower rate if different (conservative)
        if existing["rate_percent"] is None or (enc["rate_percent"] is not None and enc["rate_percent"] < existing["rate_percent"]):
            existing["rate_percent"] = enc["rate_percent"]

encounters = unique_encounters
print(f"  Encounters after de-dup: {len(encounters)}")

# ---------------------------------------------------------------------------
# 6. Evolutions (not in this HTML - output empty structure with note)
# ---------------------------------------------------------------------------

print("\n=== Evolutions ===")

evolutions = {
    "_note": "Evolution chain data is not present in the developer docs HTML. "
             "This needs to be sourced from pokemondb.net, veekun, or pokeapi.co separately.",
    "version": DATA_VERSION,
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "evolution_chains": [],
}

print("  (not available in source HTML)")

# ---------------------------------------------------------------------------
# 7. Patches (not in this HTML - output empty structure with note)
# ---------------------------------------------------------------------------

print("\n=== Patch notes ===")

patches = {
    "_note": "Patch notes are not present in the developer docs HTML. "
             "Version update logs need to be maintained manually or sourced from GitHub releases.",
    "patches": [],
}

print("  (not available in source HTML)")

# ---------------------------------------------------------------------------
# 8. Meta
# ---------------------------------------------------------------------------

meta = {
    "source": "magickappy.github.io/boundless-black-2/docs/",
    "source_html": "github.com/magickappy/boundless-black-2/blob/main/docs/index.html",
    "data_version": DATA_VERSION,
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "stats": {
        "total_pokemon": len(pokemon_list),
        "pokemon_with_types": sum(1 for p in pokemon_list if p["types"]),
        "pokemon_with_abilities": sum(1 for p in pokemon_list if p["abilities"]),
        "regional_forms": sum(1 for p in pokemon_list if p["is_regional_form"]),
        "regions": len(regions),
        "encounters": len(encounters),
        "encounters_by_phase": {},
        "regions_by_phase": {},
    },
    "phase_counts": {},
}

# Phase breakdown
phase_map_defaults = {
    "unova-pre-game": {"name": "Unova (Pre-Hall of Fame)", "regions": 0, "encounters": 0},
    "unova-post-game": {"name": "Unova (Post-Hall of Fame)", "regions": 0, "encounters": 0},
    "johto": {"name": "Johto", "regions": 0, "encounters": 0},
}

for r in regions:
    phase_map_defaults[r["phase"]]["regions"] += 1
for e in encounters:
    phase_map_defaults[e["phase"]]["encounters"] += 1

meta["phase_breakdown"] = phase_map_defaults

# ---------------------------------------------------------------------------
# Write JSON files
# ---------------------------------------------------------------------------

print(f"\n=== Writing JSON to {OUTPUT_DIR} ===")
os.makedirs(OUTPUT_DIR, exist_ok=True)

outputs = {
    "regions.json": regions,
    "encounters.json": encounters,
    "pokemon.json": pokemon_list,
    "evolutions.json": evolutions,
    "patches.json": patches,
    "meta.json": meta,
}

for fname, data in outputs.items():
    fpath = os.path.join(OUTPUT_DIR, fname)
    with open(fpath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    size = os.path.getsize(fpath)
    print(f"  {fname}: {size:,} bytes")

print("\nDone!")
