// Checks that the dashboard's in-browser statistics give the same numbers as src/aggregate.py.
// The formulas exist twice (Python writes data/aggregates/category_shares.json, the page recomputes
// them so the half-life slider works); this test fails when the two copies drift apart.
//
//   node tools/check_dashboard.js        (run after src/aggregate.py)
const fs = require("fs");
const path = require("path");
const root = path.resolve(__dirname, "..");
const read = (p) => fs.readFileSync(path.join(root, p), "utf8");

const window = {};
eval(read("docs/data/dashboard.js"));
const html = read("docs/index.html");
const start = html.indexOf("/* ---------- statistics");
const end = html.indexOf("/* ---------- tooltip");
if (start < 0 || end < start) throw new Error("statistics block not found in docs/index.html");

const D = window.DASHBOARD;
const expected = JSON.parse(read("data/aggregates/category_shares.json"));
const state = { half: expected.half_life_days, thumbs: false };
const stats = new Function("D", "state", html.slice(start, end) + "; return { gameShares, studioShares };")(D, state);

const TOL = 1e-3; // the JSON is rounded to 4 decimals
let checked = 0;
const bad = [];
const compare = (name, cls, got, want) => {
  for (const [k, g] of [["share", got.p], ["ci_low", got.lo], ["ci_high", got.hi]]) {
    checked++;
    if (Math.abs(g - want[k]) > TOL) bad.push(`${name} ${cls} ${k}: page ${g.toFixed(4)} vs aggregate.py ${want[k]}`);
  }
};
for (const [game, exp] of Object.entries(expected.games)) {
  const got = stats.gameShares(game);
  if (Math.abs(got.neff - exp.n_eff) > 0.1) bad.push(`${game} n_eff: page ${got.neff.toFixed(1)} vs ${exp.n_eff}`);
  for (const c of expected.classes) compare(game, c, got.shares[c], exp.shares[c]);
}
for (const [studio, exp] of Object.entries(expected.studios)) {
  const got = stats.studioShares(exp.games);
  for (const c of expected.classes) compare(studio, c, got.shares[c], exp.shares[c]);
}
if (bad.length) {
  console.error(`MISMATCH in ${bad.length} of ${checked} values:\n` + bad.slice(0, 20).join("\n"));
  process.exit(1);
}
console.log(`ok: ${checked} values match (games and studios, half-life ${state.half} days)`);
