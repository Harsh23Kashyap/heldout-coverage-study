import { readFileSync } from "node:fs";
import { defineConfig, type Plugin } from "vite";

// Static figures come from build/render_figures.py; each <!--figure:name--> marker in the HTML is replaced by its file.
const figures = (): Plugin => ({
  name: "inline-figures",
  // the source indentation is dropped from the built page (about 2 KB the first screen no longer waits for)
  transformIndexHtml: (html) => html.replace(/<!--figure:([a-z-]+)-->/g, (_, name: string) => readFileSync(`build/figures/${name}.html`, "utf8")).replace(/\n[ \t]+/g, "\n"),
});

// SITE_URL is the production origin with a trailing slash. When set, og:image and the canonical link become absolute
// The existing noindex/robots policy is retained; without SITE_URL, share links stay relative.
const siteUrl = (process.env.SITE_URL ?? "").replace(/\/?$/, "/");
const productionUrl = (): Plugin => ({
  name: "production-url",
  transformIndexHtml: (html, ctx) => siteUrl === "/" || !ctx.filename.endsWith("index.html") ? html : html
    .replace('content="share.jpg"', `content="${siteUrl}share.jpg"`)
    .replace("</head>", `<link rel="canonical" href="${siteUrl}">\n</head>`),
  generateBundle() {
    this.emitFile({ type: "asset", fileName: "robots.txt", source: "User-agent: *\nDisallow: /\n" });
  },
});

// Preload the two text fonts the first screen uses, so they load beside the CSS instead of after it.
const preloadFonts = (): Plugin => ({
  name: "preload-fonts",
  enforce: "post",
  transformIndexHtml: { order: "post", handler: (html, ctx) => {
    if (!ctx.bundle || !ctx.filename.endsWith("index.html")) return html;
    const files = Object.keys(ctx.bundle).filter((f) => /instrument-(sans-wght|serif-400)-subset-[\w-]+\.woff2$/.test(f)).sort();
    const links = files.map((f) => `<link rel="preload" href="./${f}" as="font" type="font/woff2" crossorigin>`).join("\n");
    return html.replace("</head>", `${links}\n</head>`);
  } },
});

// SITE_BASE is the path served by the host.
export default defineConfig({
  base: process.env.SITE_BASE ?? "/",
  plugins: [figures(), productionUrl(), preloadFonts()],
  build: { outDir: "dist", emptyOutDir: true, assetsDir: "app", assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
