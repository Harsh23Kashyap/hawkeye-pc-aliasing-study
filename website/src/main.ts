import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Row {
  seed: number; alias: number; accesses: number; lru_misses: number; hawkeye_misses: number;
  nopc_misses: number; gain: number; gain_nopc: number; scan_friendly_rate: number;
}
interface Bench { seed: number; a: number; b: number }

const PREFS_KEY = "hawkeye-alias-bench";
const BENCH_CLAIMS = ["C1", "C5", "C6", "C7", "C13"];
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const int = (n: number) => n.toLocaleString("en-US");
const dec = (n: number) => (n < 0 ? "-" : "") + Math.abs(n).toFixed(3);
const aliasLabel = (a: number) => (a === 1 ? "1.0" : String(a));

let data: StudyData;
let rows: Row[] = [];
let bench: Bench = { seed: 1000, a: 0.25, b: 0 };
let playback: Playback | undefined;

function meanAt(alias: number): number {
  const means = data.mean_gain_by_alias as Record<string, number>;
  return means[Object.keys(means).find((k) => Number(k) === alias)!];
}

function findRow(seed: number, alias: number): Row {
  return rows.find((r) => r.seed === seed && r.alias === alias)!;
}

function svgEl(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  if (text !== undefined) el.textContent = text;
  return el;
}

function drawChart(): void {
  const levels = data.alias_levels as number[];
  const W = 640, H = 300, L = 70, R = 90, T = 20, B = 44;
  const lo = -0.1, hi = 0.35;
  const x = (i: number) => L + (i * (W - L - R)) / (levels.length - 1);
  const y = (g: number) => T + ((hi - g) / (hi - lo)) * (H - T - B);
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-title chart-desc", class: "chart" });
  svg.append(svgEl("title", { id: "chart-title" }, "Gain over LRU by alias level"));
  const desc = levels.map((a) => `alias ${aliasLabel(a)}: mean ${dec(meanAt(a))}`).join("; ");
  svg.append(svgEl("desc", { id: "chart-desc" }, `Mean of 8 seeds per level. ${desc}.`));
  svg.append(svgEl("line", { x1: L - 8, x2: W - R + 8, y1: y(0), y2: y(0), class: "zero" }));
  svg.append(svgEl("text", { x: L - 14, y: y(0) + 4, class: "axis", "text-anchor": "end" }, "LRU"));
  svg.append(svgEl("text", { x: L - 14, y: T + 10, class: "axis", "text-anchor": "end" }, "better"));
  svg.append(svgEl("text", { x: L - 14, y: H - B, class: "axis", "text-anchor": "end" }, "worse"));
  const meanPts: string[] = [];
  levels.forEach((a, i) => {
    svg.append(svgEl("text", { x: x(i), y: H - 14, class: "axis", "text-anchor": "middle" }, `alias ${aliasLabel(a)}`));
    for (const r of rows.filter((r) => r.alias === a)) {
      svg.append(svgEl("line", { x1: x(i) - 9, x2: x(i) + 9, y1: y(r.gain), y2: y(r.gain), class: "tick" }));
    }
    meanPts.push(`${x(i)},${y(meanAt(a))}`);
    svg.append(svgEl("text", { x: x(i) + 14, y: y(meanAt(a)) + (meanAt(a) < 0.02 ? 20 : -8), class: "mean-label" }, dec(meanAt(a))));
  });
  svg.append(svgEl("polyline", { points: meanPts.join(" "), class: "mean" }));
  const sel = findRow(bench.seed, bench.a);
  const si = levels.indexOf(bench.a);
  svg.append(svgEl("circle", { cx: x(si), cy: y(sel.gain), r: 9, class: "ring" }));
  const box = $("#chart");
  box.replaceChildren(svg);
}

function renderExample(): void {
  const a0 = findRow(1000, 0), a25 = findRow(1000, 0.25);
  const box = $("#example");
  box.innerHTML = "";
  const pre = document.createElement("dl");
  pre.className = "pair-list mono";
  const add = (k: string, v: string) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; pre.append(dt, dd); };
  add("trace seed", String(a0.seed));
  add("accesses", int(a0.accesses));
  add("LRU misses", int(a0.lru_misses));
  add("Hawkeye, alias 0", `${int(a0.hawkeye_misses)} misses, gain ${dec(a0.gain)}`);
  add("Hawkeye, alias 0.25", `${int(a25.hawkeye_misses)} misses, gain ${dec(a25.gain)}`);
  box.append(pre);
  const p = document.createElement("p");
  p.className = "small";
  p.textContent = "LRU misses do not change with the alias level, because aliasing only relabels PCs.";
  box.append(p);
}

function renderBench(): void {
  const ra = findRow(bench.seed, bench.a), rb = findRow(bench.seed, bench.b);
  $("#col-a").textContent = `Run A, alias ${aliasLabel(bench.a)}`;
  $("#col-b").textContent = `Run B, alias ${aliasLabel(bench.b)}`;
  const lines: [string, (r: Row) => string][] = [
    ["Accesses", (r) => int(r.accesses)],
    ["LRU misses", (r) => int(r.lru_misses)],
    ["Hawkeye misses", (r) => int(r.hawkeye_misses)],
    ["No-PC Hawkeye misses", (r) => int(r.nopc_misses)],
    ["Hawkeye gain over LRU", (r) => dec(r.gain)],
    ["No-PC gain over LRU", (r) => dec(r.gain_nopc)],
    ["Scan accesses predicted friendly", (r) => dec(r.scan_friendly_rate)],
  ];
  const tbody = $("#compare tbody");
  tbody.replaceChildren(...lines.map(([label, f]) => {
    const tr = document.createElement("tr");
    const th = document.createElement("th"); th.scope = "row"; th.textContent = label;
    const ta = document.createElement("td"); ta.textContent = f(ra);
    const tb = document.createElement("td"); tb.textContent = f(rb);
    tr.append(th, ta, tb);
    return tr;
  }));
  const diff = rb.hawkeye_misses - ra.hawkeye_misses;
  const who = ra.hawkeye_misses < ra.lru_misses ? "fewer" : "more";
  $("#result").textContent = `Seed ${bench.seed}: run A (alias ${aliasLabel(bench.a)}) has ${int(Math.abs(ra.lru_misses - ra.hawkeye_misses))} ${who} misses than LRU. Run B has ${int(Math.abs(diff))} ${diff >= 0 ? "more" : "fewer"} Hawkeye misses than run A.`;
  drawChart();
}

function fillSelect(sel: HTMLSelectElement, values: number[], label: (v: number) => string, current: number): void {
  sel.replaceChildren(...values.map((v) => { const o = document.createElement("option"); o.value = String(v); o.textContent = label(v); o.selected = v === current; return o; }));
}

function setBench(next: Partial<Bench>): void {
  bench = { ...bench, ...next };
  writePrefs(PREFS_KEY, bench);
  ($("#seed") as HTMLSelectElement).value = String(bench.seed);
  ($("#alias-a") as HTMLSelectElement).value = String(bench.a);
  ($("#alias-b") as HTMLSelectElement).value = String(bench.b);
  renderBench();
}

function render(d: StudyData): void {
  data = d;
  rows = d.rows as Row[];
  const seeds = d.cohort as number[];
  const levels = d.alias_levels as number[];
  const saved = readPrefs<Bench>(PREFS_KEY, bench);
  if (seeds.includes(saved.seed) && levels.includes(saved.a) && levels.includes(saved.b)) bench = saved;
  fillSelect($("#seed"), seeds, String, bench.seed);
  fillSelect($("#alias-a"), levels, aliasLabel, bench.a);
  fillSelect($("#alias-b"), levels, aliasLabel, bench.b);
  $("#seed").onchange = (e) => setBench({ seed: Number((e.target as HTMLSelectElement).value) });
  $("#alias-a").onchange = (e) => setBench({ a: Number((e.target as HTMLSelectElement).value) });
  $("#alias-b").onchange = (e) => setBench({ b: Number((e.target as HTMLSelectElement).value) });
  renderExample();
  renderBench();

  $("#export").onclick = () => {
    const pick = (r: Row) => ({ ...r });
    downloadJson(`hawkeye-alias-case-seed${bench.seed}.json`, {
      kind: "hawkeye alias case comparison",
      run_a: pick(findRow(bench.seed, bench.a)),
      run_b: pick(findRow(bench.seed, bench.b)),
    }, data, BENCH_CLAIMS);
  };

  const playBtn = $("#play"), pauseBtn = $("#pause"), state = $("#playstate");
  if (reducedMotion.matches) { playBtn.hidden = true; pauseBtn.hidden = true; state.textContent = "off (reduced motion); every level is shown in the chart"; }
  playback = new Playback(levels.length, 700, (i) => setBench({ a: levels[i] }), (s) => { state.textContent = s; });
  playBtn.onclick = () => { playback!.reset(); playback!.play(); };
  pauseBtn.onclick = () => playback!.pause();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const d = await loadData();
    if (!Array.isArray(d.rows) || !Array.isArray(d.alias_levels)) throw new Error("unexpected data shape");
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
