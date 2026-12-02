#!/usr/bin/env python3
"""Add official trainer, pickup-item and document-order data to regions.json."""

from collections import defaultdict
from html import unescape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DOCS_PATH = ROOT / "downloads" / "docs_full.html"
REGIONS_PATH = ROOT / "data" / "regions.json"


def slugify(text: str) -> str:
    text = unescape(text).lower()
    text = re.sub(r"['’‘\"″]", "", text)
    text = re.sub(r"[^\w\s-]", " ", text)
    text = re.sub(r"\s+", "-", text.strip())
    return re.sub(r"-+", "-", text)


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", value))).strip()


def match_text(pattern: str, body: str, default: str = "") -> str:
    match = re.search(pattern, body, re.DOTALL)
    return clean_text(match.group(1)) if match else default


def parse_trainers(html: str) -> dict[str, list[dict]]:
    by_place: dict[str, list[dict]] = {}
    places = re.finditer(r'<section class="place"[^>]*>(.*?)</section>', html, re.DOTALL)
    for place_match in places:
        body = place_match.group(1)
        place_name = match_text(r"<h2[^>]*>(.*?)</h2>", body)
        trainers = []
        for article in re.finditer(r'<article class="trainer"[^>]*>(.*?)</article>', body, re.DOTALL):
            trainer_body = article.group(1)
            trainer_class = match_text(r'class="tclass"[^>]*>(.*?)</p>', trainer_body)
            trainer_name = match_text(r'class="tname"[^>]*>(.*?)</p>', trainer_body)
            stage = match_text(r'class="cap"[^>]*>(.*?)</span>', trainer_body)
            party = []
            seen_party = set()
            for pokemon in re.finditer(
                r'class="pname">([^<]+)<span[^>]*data-lv="(\d+)"', trainer_body, re.DOTALL
            ):
                name = clean_text(pokemon.group(1))
                level = int(pokemon.group(2))
                key = (name, level)
                if key not in seen_party:
                    party.append({"name": name, "level": level})
                    seen_party.add(key)
            trainers.append({
                "name": trainer_name,
                "trainer_class": trainer_class,
                "label": f"{trainer_class} {trainer_name}".strip(),
                "stage": stage or None,
                "party": party,
            })
        by_place[place_name] = trainers
    return by_place


def main() -> None:
    html = DOCS_PATH.read_text(encoding="utf-8")
    with REGIONS_PATH.open(encoding="utf-8") as file:
        regions = json.load(file)
    region_by_slug = {region["slug"]: region for region in regions}
    trainers_by_place = parse_trainers(html)

    route_matches = list(re.finditer(
        r'<section class="route"([^>]*)>(.*?)</section>', html, re.DOTALL
    ))
    occurrences: defaultdict[tuple[str, str], int] = defaultdict(int)
    records = []
    for order, route_match in enumerate(route_matches):
        attrs, body = route_match.groups()
        name = match_text(r"<h2[^>]*>(.*?)</h2>", body)
        phase_raw = match_text(r'data-phase="([^"]+)"', attrs)
        phase = {"pre": "unova-pre-game", "post": "unova-post-game", "johto": "johto"}.get(
            phase_raw, "unova-pre-game"
        )
        base_slug = slugify(name)
        occurrence_key = (base_slug, phase)
        occurrences[occurrence_key] += 1
        occurrence = occurrences[occurrence_key]
        slug = base_slug if occurrence == 1 else f"{base_slug}-{occurrence}"
        if slug not in region_by_slug:
            raise ValueError(f"Parsed route does not match regions.json: {slug}")

        item_match = re.search(r'<p class="items">(.*?)</p>', body, re.DOTALL)
        items = []
        if item_match:
            item_text = re.sub(r"^Items\s*", "", clean_text(item_match.group(1)))
            items = [item.strip() for item in item_text.split(",") if item.strip()]

        place_name = name if name in trainers_by_place else name.split(":", 1)[0]
        trainers = trainers_by_place.get(place_name, [])
        repeated_name = sum(1 for record in records if record["name"] == name) > 0
        repeated_name = repeated_name or any(
            match_text(r"<h2[^>]*>(.*?)</h2>", match.group(2)) == name
            for match in route_matches[order + 1:]
        )
        trainer_scope = None
        if trainers and (place_name != name or repeated_name):
            trainer_scope = (
                f"The official trainer table is labelled {place_name} and is not split by individual "
                "map section. Confirm the relevant party and progression stage before battling."
            )

        records.append({
            "slug": slug,
            "name": name,
            "phase": phase,
            "source_order": order,
            "items": items,
            "trainers": trainers,
            "trainer_place_name": place_name if trainers else None,
            "trainer_scope": trainer_scope,
        })

    for index, record in enumerate(records):
        previous_record = records[index - 1] if index > 0 else None
        next_record = records[index + 1] if index + 1 < len(records) else None
        record["previous_slug"] = (
            previous_record["slug"]
            if previous_record and previous_record["phase"] == record["phase"]
            else None
        )
        record["next_slug"] = (
            next_record["slug"]
            if next_record and next_record["phase"] == record["phase"]
            else None
        )

    records_by_slug = {record["slug"]: record for record in records}
    for record in records:
        base_name = record["name"].split(":", 1)[0]
        record["related_slugs"] = [
            other["slug"] for other in records
            if other["slug"] != record["slug"]
            and (other["name"] == record["name"] or other["name"].split(":", 1)[0] == base_name)
        ]

    enriched = []
    for region in regions:
        record = records_by_slug.get(region["slug"])
        if not record:
            raise ValueError(f"Region missing from official route sections: {region['slug']}")
        enriched.append({**region, **{key: value for key, value in record.items() if key not in {"slug", "name", "phase"}}})

    with REGIONS_PATH.open("w", encoding="utf-8") as file:
        json.dump(enriched, file, indent=2, ensure_ascii=False)
        file.write("\n")

    print(f"Enriched {len(enriched)} routes")
    print(f"  Routes with trainer data: {sum(bool(route['trainers']) for route in enriched)}")
    print(f"  Trainer parties linked: {sum(len(route['trainers']) for route in enriched)}")
    print(f"  Routes with pickup items: {sum(bool(route['items']) for route in enriched)}")


if __name__ == "__main__":
    main()
