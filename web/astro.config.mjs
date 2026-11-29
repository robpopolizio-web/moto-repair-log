import { defineConfig } from "astro/config";
import cloudflare from "@astrojs/cloudflare";
import sitemap from "@astrojs/sitemap";
import tailwindcss from "@tailwindcss/vite";
import { readFileSync } from "node:fs";

// Pages too thin to index stay out of the sitemap (they carry noindex too).
const noindex = new Set(JSON.parse(readFileSync(new URL("./src/data/noindex.json", import.meta.url), "utf8")));

export default defineConfig({
  site: "https://motorcycleproblems.com",
  output: "static",
  adapter: cloudflare(),
  trailingSlash: "always",
  build: { format: "directory" },
  integrations: [
    sitemap({
      filter: (page) => {
        const p = new URL(page).pathname;
        return !noindex.has(p) && !p.startsWith("/log/");
      },
    }),
  ],
  vite: { plugins: [tailwindcss()] },
});
