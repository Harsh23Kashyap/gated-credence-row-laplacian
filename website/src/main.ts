import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Laplacian = "row" | "unnormalized";
type Point = "E" | "F";
interface Row { ps: number; b_x02: number; hub_weight_share: number; hub_source_admit_rate: number; K: number; settled: boolean; n_admitted: number }
interface Arm { rows: Row[]; delta: number }
interface Realization { id: number; N: number; p_edge: number; points: Record<Point, Record<Laplacian, Arm>> }
type Data = StudyData & { realizations: Realization[] };

const PREFS_KEY = "regimes-of-influence-log";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

const f3 = (v: number) => (v < 0 ? "-" : "") + Math.abs(v).toFixed(3);
const claimIds = ["C1", "C2", "C3", "C5", "C6", "C7", "C10"];

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function fillClaims(data: Data): void {
  const byId = new Map(data.claims.map((c) => [c.id, c.text]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((node) => {
    node.textContent = byId.get(node.dataset.claim!) ?? "";
  });
}

function drawStrip(data: Data): void {
  const host = document.querySelector("#strip")!;
  host.replaceChildren();
  const rows = data.realizations;
  const all = rows.flatMap((r) => (["E", "F"] as Point[]).flatMap((p) => (["row", "unnormalized"] as Laplacian[]).map((l) => r.points[p][l].delta)));
  const lo = Math.floor(Math.min(...all) * 2) / 2;
  const hi = Math.ceil(Math.max(...all) * 2) / 2;
  const W = 640, left = 64, right = 16, rowH = 26, top = 30, H = top + rows.length * rowH + 30;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Per-realization Delta at point E (right of zero) and point F (left of zero) under the row-normalized and unnormalized Laplacians. The table below lists the same values.");
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const n = document.createElementNS(SVG, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text !== undefined) n.textContent = text;
    svg.appendChild(n);
    return n;
  };
  for (let t = lo; t <= hi + 1e-9; t += 0.5) {
    const isZero = Math.abs(t) < 1e-9;
    add("line", { x1: x(t), x2: x(t), y1: top - 8, y2: H - 24, class: isZero ? "zero" : "grid" });
    if (Math.abs(t - Math.round(t)) < 1e-9) add("text", { x: x(t), y: H - 8, class: "tick", "text-anchor": "middle" }, f3(t).replace(".000", ""));
  }
  add("text", { x: x(lo / 2), y: 16, class: "axis-label", "text-anchor": "middle" }, "F");
  add("text", { x: x(hi / 2), y: 16, class: "axis-label", "text-anchor": "middle" }, "E");
  rows.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    add("text", { x: left - 10, y: y + 4, class: "tick", "text-anchor": "end" }, `r${r.id}`);
    add("line", { x1: left, x2: W - right, y1: y, y2: y, class: "rowrule" });
    for (const p of ["E", "F"] as Point[]) {
      add("circle", { cx: x(r.points[p].unnormalized.delta), cy: y, r: 5.5, class: "ring" });
      add("circle", { cx: x(r.points[p].row.delta), cy: y, r: 4.5, class: "lamp" });
    }
  });
  host.appendChild(svg);

  const table = document.querySelector<HTMLTableElement>("#strip-table")!;
  table.replaceChildren();
  const cap = el("caption", "Delta at x = 0.2 per realization");
  const head = el("tr");
  ["Realization", "E row-normalized", "E unnormalized", "F row-normalized", "F unnormalized"].forEach((h) => { const th = el("th", h); th.scope = "col"; head.appendChild(th); });
  const thead = el("thead"); thead.appendChild(head);
  const tbody = el("tbody");
  rows.forEach((r) => {
    const tr = el("tr");
    const th = el("th", `r${r.id}`); th.scope = "row"; tr.appendChild(th);
    for (const p of ["E", "F"] as Point[]) for (const l of ["row", "unnormalized"] as Laplacian[]) tr.appendChild(el("td", f3(r.points[p][l].delta), "num"));
    tbody.appendChild(tr);
  });
  table.append(cap, thead, tbody);
}

function render(data: Data): void {
  fillClaims(data);
  drawStrip(data);
  const saved = data.realizations.find((r) => r.id === 100)!;
  document.querySelector("#saved-example")!.textContent =
    `Delta ${f3(saved.points.F.row.delta)} row-normalized against ${f3(saved.points.F.unnormalized.delta)} unnormalized; both negative, as at every F realization.`;

  const prefs = readPrefs(PREFS_KEY, { id: 100, point: "F" as Point });
  const ids = data.realizations.map((r) => r.id);
  if (!ids.includes(Number(prefs.id))) prefs.id = 100;
  if (prefs.point !== "E" && prefs.point !== "F") prefs.point = "F";
  const state = { id: Number(prefs.id), point: prefs.point as Point, highlight: -1 };

  const select = document.querySelector<HTMLSelectElement>("#real-select")!;
  select.replaceChildren(...ids.map((id) => { const o = el("option", `Realization ${id}`); o.value = String(id); return o; }));
  const pointButtons = [...document.querySelectorAll<HTMLButtonElement>("[data-point]")];
  const table = document.querySelector<HTMLTableElement>("#evidence")!;
  const compare = document.querySelector<HTMLElement>("#compare")!;
  const playstate = document.querySelector<HTMLElement>("#playstate")!;

  const current = () => data.realizations.find((r) => r.id === state.id)!;

  function drawTable(): void {
    const r = current();
    const row = r.points[state.point].row.rows;
    const un = r.points[state.point].unnormalized.rows;
    table.replaceChildren();
    table.appendChild(el("caption", `Realization ${r.id}, point ${state.point}, x = 0.2`));
    const head = el("tr");
    ["p_s", "b* row-normalized", "b* unnormalized", "Difference", "Hub weight share, row", "Hub weight share, unnorm.", "Settled, K"].forEach((h) => { const th = el("th", h); th.scope = "col"; head.appendChild(th); });
    const thead = el("thead"); thead.appendChild(head);
    const tbody = el("tbody");
    row.forEach((c, i) => {
      const u = un[i];
      const tr = el("tr");
      if (i === state.highlight) tr.className = "hl";
      const th = el("th", c.ps.toFixed(2)); th.scope = "row"; tr.appendChild(th);
      tr.append(el("td", f3(c.b_x02), "num lampnum"), el("td", f3(u.b_x02), "num"), el("td", f3(c.b_x02 - u.b_x02), "num"),
        el("td", f3(c.hub_weight_share), "num"), el("td", f3(u.hub_weight_share), "num"),
        el("td", `${c.settled && u.settled ? "yes" : "no"}, ${c.K}`, "num"));
      tbody.appendChild(tr);
    });
    table.append(thead, tbody);
    const dr = r.points[state.point].row.delta, du = r.points[state.point].unnormalized.delta;
    compare.textContent = `Delta from p_s 0.05 to 1: ${f3(dr)} row-normalized, ${f3(du)} unnormalized, difference ${f3(dr - du)}. Admitted ties: ${row[0].n_admitted} at p_s 0.05, the same set under both Laplacians.`;
  }

  function sync(): void {
    select.value = String(state.id);
    pointButtons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.point === state.point)));
    drawTable();
    writePrefs(PREFS_KEY, { id: state.id, point: state.point });
  }

  select.addEventListener("change", () => { state.id = Number(select.value); sync(); });
  pointButtons.forEach((b) => b.addEventListener("click", () => { state.point = b.dataset.point as Point; sync(); }));

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const resetBtn = document.querySelector<HTMLButtonElement>("#reset")!;
  const playback = new Playback(6, 700, (i) => { state.highlight = i; drawTable(); }, (s) => { playstate.textContent = s; });
  const motionPath = () => {
    const reduced = reducedMotion.matches;
    playBtn.hidden = reduced; pauseBtn.hidden = reduced; resetBtn.hidden = reduced;
    playstate.hidden = reduced;
  };
  motionPath();
  reducedMotion.addEventListener("change", motionPath);
  playBtn.addEventListener("click", () => playback.play());
  pauseBtn.addEventListener("click", () => playback.pause());
  resetBtn.addEventListener("click", () => { playback.reset(); state.highlight = -1; drawTable(); });

  document.querySelector("#export")!.addEventListener("click", () => {
    const r = current();
    downloadJson(`regimes-of-influence-r${r.id}-${state.point}.json`, {
      realization_id: r.id, point: state.point, x: 0.2,
      row: r.points[state.point].row, unnormalized: r.points[state.point].unnormalized,
    }, data, claimIds);
  });

  sync();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.realizations) || data.realizations.length === 0) throw new Error("no realizations");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
