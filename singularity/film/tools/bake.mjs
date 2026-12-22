import { readFileSync, writeFileSync } from "node:fs"; import vm from "node:vm"; const which = process.argv[2];
const eng = readFileSync(new URL("../engine.js", import.meta.url), "utf8"); const M = vm.runInThisContext("(" + eng.slice(eng.indexOf("const M = {") + 10, eng.indexOf("};\n\nconst HEAD") + 1) + ")");
globalThis.M = M; const G = { M, scenes: {}, compile: () => ({}), frag: () => ({}), gl: {} }; globalThis.G = G;
vm.runInThisContext(readFileSync(new URL(`../scenes/${which}.js`, import.meta.url), "utf8"));
const T = Date.now(), d = which === "city" ? G.scenes.city.cast() : G.scenes.talk.solve(), out = which === "city" ? "city" : "sand"; writeFileSync(new URL(`../assets/bake/${out}.bin`, import.meta.url), Buffer.from(d.buffer)); console.log(out, d.length, ((Date.now() - T) / 1000).toFixed(1) + " s");
