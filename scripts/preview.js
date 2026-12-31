// Pictures of diagrams as they look on a phone, and a check that no text spills out.
//   node scripts/preview.js <folder for the pictures> [diagram.svg ...]   every diagram if none are named
// Needs Playwright with Chromium.
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

(async () => {
  const root = path.join(__dirname, "..");
  const [out, ...named] = process.argv.slice(2);
  if (!out) throw new Error("Name a folder for the pictures");
  fs.mkdirSync(out, { recursive: true });
  const files = named.length ? named : fs.readdirSync(`${root}/diagrams`).filter((f) => f.endsWith(".svg")).map((f) => `${root}/diagrams/${f}`);
  const browser = await chromium.launch();
  await Promise.all(files.map(async (file) => {
    const page = await browser.newPage({ viewport: { width: 360, height: 700 }, deviceScaleFactor: 2 });
    await page.setContent(`<body style="margin:0">${fs.readFileSync(file, "utf8").replace(/ width="\d+" height="\d+" role/, ' width="100%" role')}`);
    const spilled = await page.evaluate(() => {
      const edges = [...document.querySelectorAll("rect")].map((r) => r.getBoundingClientRect());
      return [...document.querySelectorAll("text")].filter((t) => {
        const b = t.getBoundingClientRect(), x = b.x + b.width / 2, y = b.y + b.height / 2;
        const box = edges.filter((e) => e.left <= x && e.right >= x && e.top <= y && e.bottom >= y).sort((a, c) => a.width * a.height - c.width * c.height)[0];
        return b.width && (!box || b.left < box.left + 3 || b.right > box.right - 3);
      }).map((t) => t.textContent);
    });
    if (spilled.length) { console.error(`${file}: text spills out: ${spilled.join(", ")}`); process.exitCode = 1; }
    await page.locator("svg").screenshot({ path: path.join(out, path.basename(file, ".svg") + ".png") });
    console.log(`ok ${path.basename(file)}`);
  }));
  await browser.close();
})();
