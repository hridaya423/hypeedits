// path.mjs out.json [fps] : the camera path as data for the sun bake
import "../path.js"; import { writeFileSync } from "node:fs"; const { P, at } = G.path, a = Math.round(P.go * 60), b = Math.round((P.end + .5) * 60), o = [];
for (let f = a; f < b; f++) { const q = at((f + .5) / 60); if (q.sun > 0) o.push([f, q.V, q.cx, q.cy, q.m]); }
writeFileSync(process.argv[2], JSON.stringify(o)); console.log(o.length, "frames from", o[0][0], "to", o.at(-1)[0]);
