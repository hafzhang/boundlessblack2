import { defineConfig } from "astro/config";
import tailwind from "@astrojs/tailwind";

// https://astro.build/config
export default defineConfig({
  site: "https://www.boundlessblack2.guide",
  integrations: [tailwind()],
  build: {
    // Static output (default), SSR not needed
  },
});
