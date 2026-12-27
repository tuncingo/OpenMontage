// Kullanım: node tools/3d/render_three.js <klasör (mesh.bin, sahne.json, node_modules/three)> <cikti> <kare,kare,...|hepsi>
const { chromium } = require("playwright");
const http = require("http"), fs = require("fs"), path = require("path");
const [dir, out, hangi] = process.argv.slice(2);
const tip = { ".js": "text/javascript", ".json": "application/json", ".html": "text/html" };
const srv = http.createServer((q, s) => {
  const u = q.url === "/" ? path.join(__dirname, "render_three.html") : path.join(dir, path.normalize(q.url));
  s.writeHead(200, { "content-type": tip[path.extname(u)] || "application/octet-stream" });
  fs.createReadStream(u).pipe(s);
});
srv.listen(0, async () => {
  const t0 = Date.now();
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on("pageerror", (e) => console.log("HATA", e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`);
  await p.waitForFunction("window.hazir", null, { timeout: 300000 });
  const kareler = hangi === "hepsi" ? [...Array(240).keys()] : hangi.split(",").map(Number);
  await p.evaluate("kare(0)");
  console.log("açılış sn", ((Date.now() - t0) / 1000).toFixed(1));
  const t1 = Date.now();
  for (const i of kareler) {
    const u = await p.evaluate((i) => window.kare(i), i);
    fs.writeFileSync(path.join(out, `k_${String(i).padStart(4, "0")}.jpg`), Buffer.from(u.split(",")[1], "base64"));
  }
  console.log("kare başı sn", ((Date.now() - t1) / 1000 / kareler.length).toFixed(2), "kare", kareler.length);
  await b.close(); srv.close();
});
