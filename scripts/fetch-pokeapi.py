"""Download PokeAPI CSV data dumps into downloads/pokeapi/ (cached)."""
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = "https://raw.githubusercontent.com/PokeAPI/pokeapi/master/data/v2/csv/"
OUT_DIR = r"d:\wangzhan\boundlessblack2\downloads\pokeapi"

FILES = [
    "pokemon.csv",
    "pokemon_stats.csv",
    "stats.csv",
    "pokemon_types.csv",
    "types.csv",
    "pokemon_abilities.csv",
    "abilities.csv",
    "ability_names.csv",
    "pokemon_species.csv",
    "pokemon_species_names.csv",
    "pokemon_species_flavor_text.csv",
    "pokemon_forms.csv",
    "pokemon_form_names.csv",
    "evolution_chains.csv",
    "pokemon_evolution.csv",
    "evolution_triggers.csv",
    "items.csv",
    "item_names.csv",
    "versions.csv",
    "version_groups.csv",
    "type_efficacy.csv",
    "pokemon_moves.csv",
    "moves.csv",
    "move_names.csv",
    "move_learn_methods.csv",
    "move_damage_classes.csv",
]

os.makedirs(OUT_DIR, exist_ok=True)


def fetch(fname: str, force: bool = False) -> tuple[str, str]:
    dst = os.path.join(OUT_DIR, fname)
    if os.path.exists(dst) and os.path.getsize(dst) > 100 and not force:
        return fname, f"cached ({os.path.getsize(dst):,} B)"
    url = BASE + fname
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            with open(dst, "wb") as f:
                f.write(data)
            return fname, f"ok ({len(data):,} B)"
        except Exception as e:
            if attempt == 2:
                return fname, f"FAIL: {e}"
            time.sleep(2 * (attempt + 1))
    return fname, "FAIL"


if __name__ == "__main__":
    force = "--force" in sys.argv
    print(f"Downloading {len(FILES)} CSV files from PokeAPI ...")
    t0 = time.time()
    failed = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(fetch, f, force): f for f in FILES}
        for fut in as_completed(futs):
            name, status = fut.result()
            print(f"  {name:38s} {status}")
            if status.startswith("FAIL"):
                failed.append(name)
    print(f"\nDone in {time.time()-t0:.1f}s. Failed: {len(failed)}")
    if failed:
        print("  " + ", ".join(failed))
        sys.exit(1)
