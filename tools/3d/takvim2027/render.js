// node render.js <çalışma klasörü> <ilk> <son> [adım]  ya da  <klasör> 12,40,99: kareleri <klasör>/k/ içine yazar (1920x1080)
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path");
const [dir, a, b, st] = process.argv.slice(2), liste = a.includes(",") || b === undefined ? a.split(",").filter((x) => x !== "").map(Number) : null, tip = { ".js": "text/javascript", ".json": "application/json" };
const srv = http.createServer((q, s) => { const y = decodeURIComponent(q.url.split("?")[0]), u = y === "/" ? path.join(__dirname, "sahne.html") : y === "/sablonlar.js" ? path.join(__dirname, "sablonlar.js") : path.join(dir, path.normalize(y));
  if (!fs.existsSync(u)) { s.writeHead(404); return s.end(); } s.writeHead(200, { "content-type": y === "/" ? "text/html" : tip[path.extname(u)] || "application/octet-stream" }); fs.createReadStream(u).pipe(s); });
srv.listen(0, "127.0.0.1", async () => {
  fs.mkdirSync(path.join(dir, "k"), { recursive: true });
  const br = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const p = await br.newPage({ viewport: { width: 1920, height: 1080 } }); p.on("pageerror", (e) => console.log("HATA", e.message)); p.on("console", (m) => m.type() === "error" && console.log("KONSOL", m.text().slice(0, 600)));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction("window.hazir", null, { timeout: 120000 });
  const t = Date.now(); let n = 0;
  const L = liste || []; if (!liste) for (let i = +a; i <= +b; i += +(st || 1)) L.push(i);
  for (const i of L) { const ad = path.join(dir, "k", String(i).padStart(5, "0") + ".jpg"); const u = await p.evaluate((i) => window.kare(i), i); fs.writeFileSync(ad, Buffer.from(u.split(",")[1], "base64")); n++; }
  console.log(`${a}-${b}: ${n} kare, ${((Date.now() - t) / 1000 / n).toFixed(2)} sn/kare`); await br.close(); srv.close();
});
