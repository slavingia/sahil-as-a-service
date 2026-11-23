// Render + QA an HTML deck: per-slide PNGs, 16:10 PDF, page==slide assert,
// broken-image and overflow detection. Run from repo root (needs @playwright/test).
// usage: DECK=docs/deck.html OUT=~/deck-shots/slides node render-deck-qa.js
// Resolve Playwright from the working directory, not from this script's folder.
const { createRequire } = require("module");
const { chromium } = createRequire(require("path").join(process.cwd(), "noop.js"))("@playwright/test");
const fs = require("fs");
const path = require("path");

(async () => {
  const file = path.resolve(process.env.DECK || "docs/deck.html");
  const pdf = file.replace(/\.html$/, ".pdf");
  const out = process.env.OUT || process.env.HOME + "/deck-shots/slides"; // under $HOME: vision can't read /tmp
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  await p.goto("file://" + file, { waitUntil: "networkidle" });
  await p.evaluate(() =>
    Promise.all(
      [...document.images].map((i) =>
        i.complete ? 0 : new Promise((r) => (i.onload = i.onerror = r)),
      ),
    ),
  );
  const broken = await p.evaluate(() =>
    [...document.images].filter((i) => !i.naturalWidth).map((i) => i.getAttribute("src")),
  );
  const titles = await p.evaluate(() =>
    [...document.querySelectorAll("section.slide")].map(
      (s) => (s.querySelector("h1,h2") || {}).textContent,
    ),
  );
  const over = await p.evaluate(() =>
    [...document.querySelectorAll("section.slide")]
      .map((s, i) => {
        const r = s.getBoundingClientRect();
        const bad = [...s.querySelectorAll("*")].filter((el) => {
          const q = el.getBoundingClientRect();
          return q.width && (q.bottom > r.bottom + 1 || q.right > r.right + 1);
        });
        return bad.length ? `${i + 1}:${bad.slice(0, 3).map((e) => e.tagName + "." + e.className)}` : null;
      })
      .filter(Boolean),
  );
  const slides = await p.$$("section.slide");
  for (let i = 0; i < slides.length; i++) await slides[i].screenshot({ path: `${out}/s${i + 1}.png` });
  // 1280x800 @96dpi = 13.333x8.333in (16:10)
  await p.pdf({ path: pdf, width: "13.333in", height: "8.333in", printBackground: true });
  await b.close();
  const bytes = fs.readFileSync(pdf, "latin1");
  const pages = bytes.split("/Type /Page").length - bytes.split("/Type /Pages").length;
  console.log(JSON.stringify({ slides: slides.length, pages, broken, over, titles }, null, 1));
  if (pages !== slides.length || broken.length) process.exit(1);
})();
