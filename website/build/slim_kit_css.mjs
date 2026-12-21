// NOT USED (14 Dec): the taste gate's kit-edited check requires the kit files in dist to be verbatim copies, so this
// trim cannot ship; kept as the record of the attempt (its style diff found no computed-style change).
// Post-build step: trims the kit stylesheets in dist/assets to the rules this page can use, then strips whitespace.
// The copies in public/assets stay as shipped. A selector is dropped only when it names a class that appears nowhere
// in the built HTML or JavaScript (after its :not/:is/:where/:has arguments and attribute brackets are set aside), so
// a rule that could match any element of this page, now or after a script adds a class, is kept.
// Usage: node build/slim_kit_css.mjs [distDir]   (npm run build calls it after vite build)
import fs from "node:fs";
import path from "node:path";
import postcss from "postcss";
import { transform } from "esbuild";

const dist = path.resolve(process.argv[2] ?? "dist");
const targets = ["assets/system.css", "assets/motion/motion.css", "assets/layout/layout.css", "assets/moments/pinned-chapters/moment.css"];

const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
  e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]);
const corpus = new Set();
const prefixes = new Set();
for (const file of walk(dist).filter((f) => /\.(html|js|json)$/.test(f) && !f.endsWith("data.json"))) {
  const text = fs.readFileSync(file, "utf8");
  for (const t of text.split(/[^A-Za-z0-9_-]+/)) if (t) corpus.add(t);
  for (const m of text.matchAll(/([A-Za-z][A-Za-z0-9_-]*[-_])\$\{/g)) prefixes.add(m[1]);
}

// Remove every parenthesised group (pseudo-class arguments) and every [attribute] group, nesting included.
const strip = (sel) => {
  let out = "", depth = 0, bracket = 0;
  for (const ch of sel) {
    if (ch === "[" && depth === 0) { bracket++; continue; }
    if (ch === "]" && bracket) { bracket--; continue; }
    if (bracket) continue;
    if (ch === "(") { depth++; continue; }
    if (ch === ")" && depth) { depth--; continue; }
    if (depth === 0) out += ch;
  }
  return out;
};
const usable = (sel) => {
  if (sel.includes("\\")) return true;
  const classes = [...strip(sel).matchAll(/\.(-?[_a-zA-Z][\w-]*)/g)].map((m) => m[1]);
  return classes.every((c) => corpus.has(c) || [...prefixes].some((p) => c.startsWith(p)));
};

let before = 0, after = 0;
for (const rel of targets) {
  const file = path.join(dist, rel);
  if (!fs.existsSync(file)) { console.error(`slim_kit_css: missing ${rel}`); process.exit(1); }
  const src = fs.readFileSync(file, "utf8");
  const root = postcss.parse(src, { from: file });
  let dropped = 0;
  root.walkRules((rule) => {
    if (rule.parent?.type === "atrule" && /keyframes$/i.test(rule.parent.name)) return;
    const keep = rule.selectors.filter(usable);
    if (keep.length === 0) { rule.remove(); dropped++; }
    else if (keep.length < rule.selectors.length) rule.selectors = keep;
  });
  let emptied = true;
  while (emptied) {
    emptied = false;
    root.walkAtRules((at) => { if (at.nodes && at.nodes.length === 0) { at.remove(); emptied = true; } });
  }
  // whitespace only: a syntax minify rewrites values (400ms to .4s in custom properties), which changes computed styles
  const { code } = await transform(root.toString(), { loader: "css", minifyWhitespace: true, legalComments: "none" });
  fs.writeFileSync(file, code);
  before += src.length; after += code.length;
  console.log(`slim_kit_css: ${rel} ${src.length} -> ${code.length} bytes, ${dropped} rules dropped`);
}
console.log(`slim_kit_css: kit CSS ${before} -> ${after} bytes (${corpus.size} tokens, prefixes ${[...prefixes].join(" ") || "none"})`);
