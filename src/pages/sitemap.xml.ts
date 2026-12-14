import type { APIRoute } from "astro";
import { pokemon, regions, encounters, GENERATIONS, meta } from "../lib/data";

const STATIC_PATHS = [
  "/",
  "/docs/",
  "/install/",
  "/pokedex/",
  "/routes/",
  "/walkthrough/",
  "/special-encounters/",
  "/mega-evolution/",
  "/evolutions/",
  "/legendaries/",
  "/regional-forms/",
  "/patch/",
  "/level-caps/",
  "/living-dex/",
  "/items/",
  "/starters/",
  "/about/",
  "/contact/",
  "/privacy/",
  "/disclaimer/",
];

const LOCALE_PREFIXES = ["/es", "/pt", "/it"];
const LOCALIZED_PAGES = ["/", "/install/", "/patch/", "/pokedex/"];

export const GET: APIRoute = ({ site }) => {
  const base = (site?.toString() || "https://www.boundlessblack2.guide/").replace(/\/$/, "");
  const lastmod = new Date(meta.generated_at).toISOString().slice(0, 10);
  const encounterNames = new Set((encounters as any[]).map((e) => e.pokemon_name));
  const specialSlugs = (pokemon as any[])
    .filter((p) => p.is_mythical || (p.is_legendary && encounterNames.has(p.name)))
    .map((p) => `/special-encounters/${p.slug}/`);
  const urls = [
    ...STATIC_PATHS,
    ...LOCALE_PREFIXES.flatMap((prefix) => LOCALIZED_PAGES.map((page) => `${prefix}${page}`)),
    ...specialSlugs,
    ...GENERATIONS.map((g) => `/pokedex/gen-${g.gen}/`),
    ...pokemon.map((p: any) => `/pokedex/${p.slug}/`),
    ...regions.map((r: any) => `/routes/${r.slug}/`),
  ];
  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.map((u) => `  <url><loc>${base}${u}</loc><lastmod>${lastmod}</lastmod></url>`).join("\n")}
</urlset>`;
  return new Response(body, {
    headers: { "Content-Type": "application/xml; charset=utf-8" },
  });
};
