#!/usr/bin/env node
// look.mjs [--url file.html] [--w 1920] [--h 1080] [--scale .5] [--out dir] [--sheet name.jpg] [--cols 4] [--eval js] t1 t2 a-b:step ...
import { spawn, execFileSync } from "node:child_process";
import { mkdirSync, writeFileSync, rmSync } from "node:fs";
import http from "node:http"; import { readFile } from "node:fs/promises"; import path from "node:path"; import os from "node:os";
const a = process.argv.slice(2), o = { url: "index.html", w: 1920, h: 1080, scale: 0.5, out: "", sheet: "", cols: 4, eval: "", page: 0, q: 0.92 }, ts = [];
for (let i = 0; i < a.length; i++) { if (a[i].startsWith("--")) { const k = a[i].slice(2); o[k] = a[++i]; } else { const m = a[i].match(/^([\d.]+)-([\d.]+):([\d.]+)$/); if (m) for (let t = +m[1]; t <= +m[2] + 1e-6; t += +m[3]) ts.push(+t.toFixed(4)); else ts.push(+a[i]); } }
const root = path.resolve(import.meta.dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".woff2": "font/woff2", ".png": "image/png", ".jpg": "image/jpeg", ".mp4": "video/mp4", ".glsl": "text/plain", ".bin": "application/octet-stream" };
const srv = http.createServer(async (q, r) => { try { const n = decodeURIComponent(q.url.split("?")[0]), p = path.join(root, n === "/vertical.html" ? ".." : "", n); const b = await readFile(p); r.writeHead(200, { "content-type": types[path.extname(p)] || "application/octet-stream", "content-length": b.length }); r.end(b); } catch { r.writeHead(404); r.end(); } });
await new Promise(r => srv.listen(0, "127.0.0.1", r)); const port = srv.address().port;
const prof = path.join(os.tmpdir(), "look-" + process.pid);
const ch = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist", "--hide-scrollbars", "--mute-audio", "--no-first-run", "--remote-debugging-port=0", "--user-data-dir=" + prof, `--window-size=${o.w},${o.h}`, "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const quit = c => { try { ch.kill("SIGKILL"); } catch {} srv.close(); setTimeout(() => { try { rmSync(prof, { recursive: true, force: true }); } catch {} process.exit(c); }, 150); };
setTimeout(() => { console.error("look: 55 s limit"); quit(3); }, 55000);
const ws1 = await new Promise((r, j) => { let s = ""; ch.stderr.on("data", d => { s += d; const m = s.match(/ws:\/\/[^\s]+/); if (m) r(m[0]); }); setTimeout(() => j("no chrome"), 12000); });
const hp = new URL(ws1).host; const list = await (await fetch(`http://${hp}/json`)).json();
const ws = new WebSocket(list.find(x => x.type === "page").webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let dead = false; let id = 0; const pend = new Map(); ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { pend.get(m.id)?.(m); pend.delete(m.id); } else if (m.method === "Runtime.consoleAPICalled") console.log("[page]", m.params.args.map(x => x.value ?? x.description).join(" ")); else if (m.method === "Runtime.exceptionThrown") { console.log("[error]", String(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 1800)); dead = true; } if (m.method === "Runtime.consoleAPICalled" && String(m.params.args[0]?.value).startsWith("BOOT")) dead = true; };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async x => { const r = await send("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) { console.log("[eval]", r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text); return null; } return r.result?.result?.value; };
await send("Runtime.enable"); await send("Page.enable"); await send("Emulation.setDeviceMetricsOverride", { width: +o.w, height: +o.h, deviceScaleFactor: 1, mobile: false });
await send("Page.navigate", { url: `http://127.0.0.1:${port}/${o.url}` });
for (let i = 0; i < 600; i++) { if (dead) quit(1); if (await ev("!!(window.FILM&&window.FILM.ready===true)||document.readyState==='complete'&&!window.FILM_EXPECTED")) break; await new Promise(r => setTimeout(r, 40)); }
await ev("document.fonts.ready.then(()=>1)");
if (o.eval) console.log(await ev(o.eval));
const dir = o.out || path.join(os.tmpdir(), "lookf-" + process.pid); mkdirSync(dir, { recursive: true }); const files = [];
if (+o.page || !ts.length) { const s = await send("Page.captureScreenshot", { format: "png" }); const f = o.sheet || path.join(dir, "page.png"); writeFileSync(f, Buffer.from(s.result.data, "base64")); console.log(f); quit(0); }
else { const T0 = Date.now(); for (const t of ts) { const u = await ev(`(async()=>{if(window.G&&G.prep)await G.prep(${t});FILM.renderAt(${t});const c=document.createElement('canvas');c.width=${o.w}*${o.scale};c.height=${o.h}*${o.scale};const x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(FILM.canvas,0,0,c.width,c.height);if(${ts.length>1?1:0}){x.font='600 ${Math.round(20*o.scale*1.6)}px sans-serif';x.fillStyle='#ff0';x.fillText('${t.toFixed(2)}',8,${Math.round(22*o.scale*1.6)})}return c.toDataURL('image/jpeg',${o.q})})()`); if (!u) { quit(1); break; } const f = path.join(dir, `f_${String(files.length).padStart(3, "0")}.jpg`); writeFileSync(f, Buffer.from(u.split(",")[1], "base64")); files.push(f); }
  console.log(`${files.length} frames, ${((Date.now() - T0) / Math.max(1, files.length)).toFixed(0)} ms each`);
  if (o.sheet && files.length) { const cols = Math.min(+o.cols, files.length), rows = Math.ceil(files.length / cols); execFileSync("ffmpeg", ["-v", "error", "-y", "-i", path.join(dir, "f_%03d.jpg"), "-vf", `tile=${cols}x${rows}:padding=4:color=gray`, "-frames:v", "1", "-q:v", "3", o.sheet]); console.log(o.sheet); if (!o.out) rmSync(dir, { recursive: true }); }
  quit(0); }
