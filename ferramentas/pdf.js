// Converte pares "entrada.html saida.pdf" em PDF com o Chromium do Playwright.
// Uso: node ferramentas/pdf.js guia.html guia.pdf [workflow.html workflow.pdf ...]
const { chromium } = require("playwright");
(async () => {
  const a = process.argv.slice(2);
  if (!a.length || a.length % 2) { console.error("Uso: node pdf.js entrada.html saida.pdf [...]"); process.exit(1); }
  const b = await chromium.launch();
  const p = await b.newPage();
  for (let i = 0; i < a.length; i += 2) {
    await p.goto("file://" + require("path").resolve(a[i]), { waitUntil: "networkidle" });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: a[i + 1], preferCSSPageSize: true, printBackground: true });
  }
  await b.close();
})();
