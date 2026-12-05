import "./base.css";
import "./styles.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type LabelCounts = { "0": string; "1": string };
interface Case {
  id: string; record: string; record_sha256: string; spam: string; div: string; n_items: string;
  observed: string; unobserved: string; nutmeg_observed_right: string; per_group_observed_right: string;
  nutmeg_only_right: string; per_group_only_right: string;
  nutmeg_unobserved_labels: LabelCounts; per_group_unobserved_labels: LabelCounts;
  nutmeg_unobserved_right: string; per_group_unobserved_right: string; competence_r: string;
}
interface Chart { levels: string[]; datasets_per_level: string; nutmeg: string[]; per_group: string[] }
type Data = StudyData & { cases: Case[]; chart: Chart; default_case: string; compare_case: string };

const PREFS_KEY = "nutmeg-study-prefs";
const SVG_NS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, ...kids: (Node | string)[]): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  node.append(...kids);
  return node;
}

function svg(tag: string, attrs: Record<string, string | number> = {}, text?: string): SVGElement {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

const caseName = (c: Case) => `Spam rate ${c.spam}, divisiveness ${c.div}`;
const unique = (xs: string[]) => xs.filter((x, i) => xs.indexOf(x) === i);

function pairs(rows: [string, string][]): HTMLElement {
  const dl = el("dl", { class: "pair-list" });
  for (const [k, v] of rows) dl.append(el("dt", {}, k), el("dd", {}, v));
  return dl;
}

function strip(c: Case): HTMLElement[] {
  const bar = el("div", { class: "strip", role: "img", "aria-label": `${c.observed} of ${c.n_items} items had a minority annotator and ${c.unobserved} had none` });
  const seen = el("span", { class: "seen" });
  const unseen = el("span", { class: "unseen" });
  seen.style.flexGrow = c.observed;
  unseen.style.flexGrow = c.unobserved;
  bar.append(seen, unseen);
  const key = el("div", { class: "strip-key" },
    el("p", {}, el("span", { class: "swatch seen", "aria-hidden": "true" }), `${c.observed} of ${c.n_items} items with a minority annotator`),
    el("p", {}, el("span", { class: "swatch unseen", "aria-hidden": "true" }), `${c.unobserved} of ${c.n_items} with none`));
  return [bar, key];
}

function caseView(c: Case, role: "selected" | "compared"): HTMLElement {
  const hid = `case-${role}-title`;
  const labels = (l: LabelCounts) => `label 0 on ${l["0"]}, label 1 on ${l["1"]}`;
  return el("article", { class: `case ${role}`, "aria-labelledby": hid },
    el("p", { class: "case-role" }, role === "selected" ? "Selected dataset" : "Compared dataset"),
    el("h3", { id: hid }, caseName(c)),
    ...strip(c),
    el("h4", {}, `Items with a minority annotator (${c.observed})`),
    pairs([
      ["NUTMEG right", `${c.nutmeg_observed_right} of ${c.observed}`],
      ["Per-subpopulation fit right", `${c.per_group_observed_right} of ${c.observed}`],
      ["Only NUTMEG right", c.nutmeg_only_right],
      ["Only the per-subpopulation fit right", c.per_group_only_right],
    ]),
    el("h4", {}, `Items no minority annotator labelled (${c.unobserved})`),
    pairs([
      ["NUTMEG", `${labels(c.nutmeg_unobserved_labels)}; right on ${c.nutmeg_unobserved_right} of ${c.unobserved}`],
      ["Per-subpopulation fit", `${labels(c.per_group_unobserved_labels)}; right on ${c.per_group_unobserved_right} of ${c.unobserved}`],
    ]),
    el("h4", {}, "Annotator competence in this dataset"),
    pairs([["Correlation between the two fits", c.competence_r]]));
}

function renderExample(c: Case): void {
  const box = document.querySelector<HTMLElement>("#example")!;
  box.replaceChildren(
    el("p", { class: "ex-title" }, `Saved example: spam rate ${c.spam}, divisiveness ${c.div}`),
    el("p", {}, `${c.observed} of ${c.n_items} items had a minority annotator. On those, NUTMEG gave the right minority label on ${c.nutmeg_observed_right} and the per-subpopulation fit on ${c.per_group_observed_right}; only the fit was right on ${c.per_group_only_right} and only NUTMEG on ${c.nutmeg_only_right}.`));
}

function renderChart(ch: Chart): void {
  const W = 640, H = 340, L = 56, R = 176, T = 20, B = 52;
  const x = (i: number) => L + (i * (W - L - R)) / (ch.levels.length - 1);
  const yTicks = ["0.6", "0.8", "1.0"];
  const y = (v: string) => T + ((1 - parseFloat(v)) / 0.4) * (H - T - B);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-labelledby": "chart-t chart-d" });
  root.append(svg("title", { id: "chart-t" }, "Minority accuracy over all 500 items, by divisiveness"));
  root.append(svg("desc", { id: "chart-d" }, `NUTMEG from ${ch.nutmeg[0]} to ${ch.nutmeg[ch.nutmeg.length - 1]}; the per-subpopulation fit from ${ch.per_group[0]} to ${ch.per_group[ch.per_group.length - 1]}; mean of ${ch.datasets_per_level} datasets per level.`));
  for (const t of yTicks) {
    root.append(svg("line", { class: "grid", x1: L, x2: W - R, y1: y(t), y2: y(t) }));
    root.append(svg("text", { class: "axis-text", x: L - 10, y: y(t) + 4, "text-anchor": "end" }, t));
  }
  ch.levels.forEach((lv, i) => root.append(svg("text", { class: "axis-text", x: x(i), y: H - B + 22, "text-anchor": "middle" }, lv)));
  root.append(svg("text", { class: "axis-text", x: (L + W - R) / 2, y: H - 8, "text-anchor": "middle" }, "Divisiveness"));
  const series: [string, string[], string][] = [["control", ch.per_group, "Per-subpopulation fit"], ["nutmeg", ch.nutmeg, "NUTMEG"]];
  for (const [key, vals, name] of series) {
    root.append(svg("polyline", { class: `s-${key}`, points: vals.map((v, i) => `${x(i)},${y(v)}`).join(" ") }));
    vals.forEach((v, i) => {
      const mark = key === "nutmeg"
        ? svg("circle", { class: `m-${key}`, cx: x(i), cy: y(v), r: 5 })
        : svg("rect", { class: `m-${key}`, x: x(i) - 4.5, y: y(v) - 4.5, width: 9, height: 9 });
      mark.append(svg("title", {}, `${name}, divisiveness ${ch.levels[i]}: ${v}`));
      root.append(mark);
    });
    const last = vals[vals.length - 1];
    root.append(svg("text", { class: `series-text t-${key}`, x: x(vals.length - 1) + 12, y: y(last) + 5 }, `${name} ${last}`));
  }
  document.querySelector("#chart")!.replaceChildren(root);

  const table = el("table", {},
    el("caption", {}, `Minority accuracy over all 500 items, mean of ${ch.datasets_per_level} datasets per level`),
    el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Divisiveness"), el("th", { scope: "col" }, "NUTMEG"), el("th", { scope: "col" }, "Per-subpopulation fit"))));
  const body = el("tbody");
  ch.levels.forEach((lv, i) => body.append(el("tr", {}, el("th", { scope: "row" }, lv), el("td", {}, ch.nutmeg[i]), el("td", {}, ch.per_group[i]))));
  table.append(body);
  document.querySelector("#chart-table")!.replaceChildren(el("div", { class: "scroll-region", role: "region", "aria-label": "Chart values", tabindex: "0" }, table));
}

function renderEvidence(data: Data): void {
  const list = el("ol", { class: "claims" });
  for (const c of data.claims) {
    list.append(el("li", {}, el("p", {}, el("span", { class: "claim-id" }, c.id), c.text), el("p", { class: "claim-label" }, `Evidence label: ${c.label}`)));
  }
  document.querySelector("#evidence")!.replaceChildren(list);
}

function renderExplorer(data: Data): void {
  const byId = new Map(data.cases.map((c) => [c.id, c]));
  const spams = unique(data.cases.map((c) => c.spam));
  const divs = unique(data.cases.map((c) => c.div));
  const find = (spam: string, div: string) => data.cases.find((c) => c.spam === spam && c.div === div)!;
  const saved = readPrefs(PREFS_KEY, { a: data.default_case, b: data.compare_case });
  let a = byId.get(saved.a) ?? byId.get(data.default_case)!;
  let b = byId.get(saved.b) ?? byId.get(data.compare_case)!;

  const picker = el("fieldset", { class: "picker" }, el("legend", { class: "picker-head" }, "Pick a dataset: one row per spam rate, one button per divisiveness level"));
  const buttons: HTMLButtonElement[] = [];
  for (const spam of spams) {
    const rowId = `row-${spam.replace(".", "-")}`;
    const cells = el("div", { class: "cells", role: "group", "aria-labelledby": rowId });
    for (const div of divs) {
      const c = find(spam, div);
      const btn = el("button", { type: "button", "data-case": c.id, "aria-label": caseName(c), "aria-pressed": "false" }, div);
      btn.addEventListener("click", () => { playback.pause(); select(c); });
      buttons.push(btn);
      cells.append(btn);
    }
    picker.append(el("div", { class: "grid-row" }, el("p", { class: "row-label", id: rowId }, `Spam rate ${spam}`), cells));
  }

  const compare = el("select", { id: "compare" });
  for (const c of data.cases) compare.append(el("option", { value: c.id }, caseName(c)));
  compare.addEventListener("change", () => { b = byId.get(compare.value)!; update(); });

  const play = el("button", { id: "play", type: "button" }, "Play divisiveness 0 to 1.0");
  const playState = el("p", { id: "playstate", role: "status" }, "Playback paused");
  let playing = false;
  let finished = false;
  const playback = new Playback(divs.length, 1200, (i) => select(find(a.spam, divs[i])), (s) => {
    playing = s === "playing";
    finished = s === "done";
    play.textContent = playing ? "Pause" : finished ? "Play again" : "Play divisiveness 0 to 1.0";
    playState.textContent = playing ? `Playing at spam rate ${a.spam}` : finished ? "Playback finished" : "Playback paused";
  });
  play.addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    playback.jump(0);
    playback.play();
  });
  const syncMotion = () => { play.hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  const panes = el("div", { class: "case-pair", "aria-live": "polite" });
  const exportBtn = el("button", { id: "export", type: "button", class: "primary" }, "Export the two datasets");
  const exportStatus = el("p", { id: "export-status", role: "status" });
  exportBtn.addEventListener("click", () => {
    const name = `nutmeg-cases-${a.id}-vs-${b.id}.json`;
    downloadJson(name, { cases: [a, b], description: "Two datasets from the sealed run, as shown in the case explorer" }, data, ["C19"]);
    exportStatus.textContent = `Saved ${name}. The checker in website/tools/check_export.py accepts it if every count matches the saved results.`;
  });

  function select(c: Case): void { a = c; update(); }
  function update(): void {
    for (const btn of buttons) btn.setAttribute("aria-pressed", String(btn.dataset.case === a.id));
    compare.value = b.id;
    panes.replaceChildren(caseView(a, "selected"), caseView(b, "compared"));
    writePrefs(PREFS_KEY, { a: a.id, b: b.id });
  }

  app.replaceChildren(
    el("p", {}, "Each dataset is one cell of the reduced grid. The counts come from that dataset's record in the sealed run; the export carries both datasets and the data's hash."),
    picker,
    el("div", { class: "controls" },
      el("div", { class: "field" }, el("label", { for: "compare" }, "Compare with"), compare),
      el("div", { class: "play" }, play, playState)),
    panes,
    el("div", { class: "export-row" }, exportBtn, exportStatus));
  update();
}

function render(data: Data): void {
  renderExample(data.cases.find((c) => c.id === data.default_case)!);
  renderChart(data.chart);
  renderEvidence(data);
  renderExplorer(data);
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (data.cases.length !== 18) throw new Error("unexpected number of cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
