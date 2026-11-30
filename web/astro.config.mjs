import { defineConfig } from "astro/config";
import cloudflare from "@astrojs/cloudflare";
import sitemap from "@astrojs/sitemap";
import tailwindcss from "@tailwindcss/vite";
import { readFileSync } from "node:fs";

// Pages too thin to index stay out of the sitemap (they carry noindex too).
const noindex = new Set(JSON.parse(readFileSync(new URL("./src/data/noindex.json", import.meta.url), "utf8")));

export default defineConfig({
  site: "https://motorcycleproblems.org",
  output: "static",
  adapter: cloudflare(),
  trailingSlash: "always",
  // CSS goes inside each page, so no stylesheet request blocks rendering
  build: { format: "directory", inlineStylesheets: "always" },
  integrations: [
    sitemap({
      filter: (page) => !noindex.has(new URL(page).pathname),
      customPages: ["https://motorcycleproblems.org/log/"], // a static file in public/, not an Astro page
    }),
  ],
  vite: { plugins: [tailwindcss()] },
});
