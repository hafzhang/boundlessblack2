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
import learnsetsData from "../../data/learnsets.json" with { type: "json" };

export const pokemon = pokemonData;
export const regions = regionsData;
export const encounters = encountersData;
export const meta = metaData;
export const evolutions = evolutionsData;
export const megaEvolution = megaEvolutionData;
export const learnsets = learnsetsData as Record<string, any>;

const nationalIds = new Set(pokemon.map((p) => p.national_id).filter(Boolean));
const documentedPokemon = pokemon.filter((p) => p.in_bb2);
const documentedNationalIds = new Set(documentedPokemon.map((p) => p.national_id).filter(Boolean));

export const POKEDEX_STATS = {
  species: nationalIds.size,
  entries: pokemon.length,
  variants: pokemon.length - nationalIds.size,
  documentedEntries: documentedPokemon.length,
  documentedSpecies: documentedNationalIds.size,
};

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

// Generation metadata (national dex)
export const GENERATIONS = [
  { gen: 1, label: "Generation I", region: "Kanto", range: [1, 151] },
  { gen: 2, label: "Generation II", region: "Johto", range: [152, 251] },
  { gen: 3, label: "Generation III", region: "Hoenn", range: [252, 386] },
  { gen: 4, label: "Generation IV", region: "Sinnoh", range: [387, 493] },
  { gen: 5, label: "Generation V", region: "Unova", range: [494, 649] },
  { gen: 6, label: "Generation VI", region: "Kalos", range: [650, 721] },
  { gen: 7, label: "Generation VII", region: "Alola", range: [722, 809] },
  { gen: 8, label: "Generation VIII", region: "Galar", range: [810, 905] },
  { gen: 9, label: "Generation IX", region: "Paldea", range: [906, 1025] },
];

export function getGenerationName(gen: number | null): string {
  return GENERATIONS.find((g) => g.gen === gen)?.label ?? "";
}

// Official artwork (PokeAPI sprites mirror) — used for og:image
export function artworkUrl(nationalId: number | null): string | null {
  if (!nationalId) return null;
  return `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/${nationalId}.png`;
}
