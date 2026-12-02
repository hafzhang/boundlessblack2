import type { APIRoute } from "astro";
import { pokemon, regions, GENERATIONS, meta } from "../lib/data";

const STATIC_PATHS = [
  "/",
  "/install/",
  "/pokedex/",
  "/routes/",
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

export const GET: APIRoute = ({ site }) => {
  const base = (site?.toString() || "https://www.boundlessblack2.guide/").replace(/\/$/, "");
  const lastmod = new Date(meta.generated_at).toISOString().slice(0, 10);
  const urls = [
    ...STATIC_PATHS,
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
