/* The last move, one flame to the whole sun. Units are pixels of NASA's 4096 px frame; one flame stands on each. */
(() => { const B = 60 / 130 * 4, bar = n => n * B, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = x => (x = cl(x)) * x * (3 - 2 * x);
/** monotone cubic through [x, y] keys, flat outside */
const curve = K => { const n = K.length, h = [], d = [], m = []; for (let i = 0; i < n - 1; i++) { h.push(K[i + 1][0] - K[i][0]); d.push((K[i + 1][1] - K[i][1]) / h[i]); } for (let i = 0; i < n; i++) m.push(i === 0 ? 0 : i === n - 1 ? 0 : d[i - 1] * d[i] <= 0 ? 0 : (() => { const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; return (a + b) / (a / d[i - 1] + b / d[i]); })());
  return x => { if (x <= K[0][0]) return K[0][1]; if (x >= K[n - 1][0]) return K[n - 1][1]; let i = 0; while (x > K[i + 1][0]) i++; const t = (x - K[i][0]) / h[i], u = 1 - t; return K[i][1] * (1 + 2 * t) * u * u + m[i] * h[i] * t * u * u + K[i + 1][1] * t * t * (3 - 2 * t) - m[i + 1] * h[i] * t * t * u; }; };
const SH = 332 / 60, P = { quiet: bar(22) + SH, go: bar(23) + SH, land: bar(27) + SH, end: bar(23) + SH + 11.6, V0: 5, V1: 8300, F: [1050, 2655], C: [2048.5, 2048.5], R: 1580 };
const LV = curve([[0, 5], [.5, 6.6], [1, 16], [1.5, 50], [2, 170], [2.5, 560], [3, 1200], [3.7, 1800], [4.7, 2600], [5.9, 4500], [6.9, 7100], [7.7, 8300]].map(q => [q[0], Math.log(q[1])]));
const MIN = curve([[0, 6], [2, 6.6], [3, 11], [4, 17.5], [5, 24], [6, 30], [7.4, 38], [9, 44.5], [13, 57]]);
const at = T => { const u = T - P.go, drift = cl((T - P.quiet) / (P.go - P.quiet)), V = u < 0 ? P.V0 * (1.16 - .16 * sm(drift)) : Math.exp(LV(u)), k = cl((V - P.V0) / (P.V1 - P.V0));
  return { u, V: V * (1 + .003 * Math.max(0, u - 7.7)), phi: 4 + 86 * sm((u - .12) / 1.95) ** .9, cx: P.F[0] + (P.C[0] - P.F[0]) * k, cy: P.F[1] + (P.C[1] - P.F[1]) * k, m: MIN(u), sun: sm(Math.log(V / 170) / Math.log(620 / 170)) }; };
(globalThis.G ??= {}).path = { P, at, bar, curve }; })();
