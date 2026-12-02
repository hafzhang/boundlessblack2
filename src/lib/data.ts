/**
 * Shared data loaders — all pages import from here.
 * JSON files are in /data at the project root (imported via Astro's rootDir).
 */
import pokemonData from "../../data/pokemon.json" with { type: "json" };
import regionsData from "../../data/regions.json" with { type: "json" };
import encountersData from "../../data/encounters.json" with { type: "json" };
import metaData from "../../data/meta.json" with { type: "json" };
import evolutionsData from "../../data/evolutions.json" with { type: "json" };
import megaEvolutionData from "../../data/mega-evolution.json" with { type: "json" };

export const pokemon = pokemonData;
export const regions = regionsData;
export const encounters = encountersData;
export const meta = metaData;
export const evolutions = evolutionsData;
export const megaEvolution = megaEvolutionData;

// Build lookup maps
export const pokemonBySlug = new Map(pokemon.map((p) => [p.slug, p]));
export const pokemonByName = new Map(pokemon.map((p) => [p.name, p]));
export const regionBySlug = new Map(regions.map((r) => [r.slug, r]));

// Phase label
export const phaseLabels = {
  "unova-pre-game": "Unova — Pre-Hall of Fame",
  "unova-post-game": "Unova — Post-Hall of Fame",
  "johto": "Johto",
};

// Phase short label
export const phaseShort = {
  "unova-pre-game": "Pre-HoF",
  "unova-post-game": "Post-HoF",
  "johto": "Johto",
};
