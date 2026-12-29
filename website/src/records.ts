import type { StudyData } from "./data";
import { downloadJson } from "./export";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";

export interface Cell {
  seed: number; method: string; alpha: number; n_train: number; n_search: number; n_holdout: number; budget: number;
  evaluations: number; clean_search: number; clean_holdout: number; savage_search: number; savage_holdout: number;
  placebo_search: number; placebo_holdout: number; savage_cols: string[]; savage_lb: number[]; savage_ub: number[];
  missing_rows: number; placebo_col: string; flag_auc_savage: number | null; flag_auc_placebo: number | null;
  colmatch: { column: string; holdout_hits: number };
}
interface Stat { mean: number; lo: number; hi: number }
type Group = Record<string, Stat> & { n_seeds: number; exploratory: boolean };

const PREFS_KEY = "savage-coverage-prefs";
const METHODS: [string, string][] = [["split_cp", "Split CP"], ["cp_mda_nested", "CP-MDA-Nested"]];
const ALPHAS = [0.05, 0.2];
const SEEDS = Array.from({ length: 100 }, (_, i) => 100 + i);
const CLAIMS = ["C1", "C2", "C6", "C10", "C33", "C36", "C37", "C39"];

const rows = (v: number, n: number) => Math.round(v * n);
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function patternText(c: Cell): string {
  const parts = c.savage_cols.map((col, i) => {
    const lo = c.savage_lb[i], hi = c.savage_ub[i];
    const f = (x: number) => (Number.isInteger(x) ? String(x) : x.toFixed(1));
    return lo === hi ? `${col} = ${f(lo)}` : `${f(lo)} ≤ ${col} ≤ ${f(hi)}`;
  });
  return `blank ${c.savage_cols[0]} where ${parts.join(" and ")}`;
}

function tally(label: string, n: number, a: number, b: number, kind: string): string {
  return `<div class="tally${kind === "random" ? " tally--random" : kind === "matched" ? " tally--random tally--matched" : ""}" style="--n:${n};--a:${a};--b:${b}"><span class="tally__label">${label}</span><span class="tally__track"><span class="tally__clean"></span><span class="tally__corrupt"></span></span><span class="tally__nums">${a} to ${b} of ${n}</span></div>`;
}

// Held-out rows lost per seed of the open setting, seed order; bars below the line are seeds where coverage rose.
function strip(group: Cell[], seed: number, label: string): string {
  const lost = group.map((c) => Math.round((c.clean_holdout - c.savage_holdout) * c.n_holdout));
  const hi = Math.max(1, ...lost), lo = Math.min(0, ...lost), span = hi - lo;
  const b0 = ((-lo / span) * 100).toFixed(1);
  const bars = group.map((c, i) => {
    const v = lost[i];
    return `<span class="strip__c${v < 0 ? " strip__c--neg" : ""}${c.seed === seed ? " strip__c--on" : ""}" style="--b0:${b0}%;--h:${((Math.abs(v) / span) * 100).toFixed(1)}%"><span></span></span>`;
  }).join("");
  const mine = lost[group.findIndex((c) => c.seed === seed)];
  return `<figure class="strip" role="img" aria-label="${label}: held-out rows lost to Savage's corruption for each of the 100 seeds, ${lo} to ${hi}; seed ${seed} lost ${mine}.">
    <p class="strip__lab"><span>Held-out rows lost, 100 seeds</span><span>Seed ${seed}: ${mine}</span></p>
    <div class="strip__plot"><span class="strip__zero" style="--b0:${b0}%"></span>${bars}</div>
    <p class="strip__lab"><span>Seed 100</span><span>Range ${lo} to ${hi} rows</span><span>Seed 199</span></p></figure>`;
}

function segmented(name: string, label: string, options: [string, string][], value: string): string {
  return `<fieldset class="seg"><legend>${label}</legend><div class="seg__opts">${options.map(([v, t]) =>
    `<label class="seg__opt"><input type="radio" name="${name}" value="${v}"${v === value ? " checked" : ""}><span>${t}</span></label>`).join("")}</div></fieldset>`;
}

export function mountRecords(app: HTMLElement, data: StudyData): void {
  const cells = data.cells as Cell[];
  const groups = data.groups as Record<string, Group>;
  const find = (m: string, a: number, s: number) => cells.find((c) => c.method === m && c.alpha === a && c.seed === s)!;
  const prefs = readPrefs(PREFS_KEY, { method: "split_cp", alpha: 0.05, seed: 102 });
  const state = {
    method: METHODS.some(([m]) => m === prefs.method) ? prefs.method : "split_cp",
    alpha: ALPHAS.includes(Number(prefs.alpha)) ? Number(prefs.alpha) : 0.05,
    seed: SEEDS.includes(Number(prefs.seed)) ? Number(prefs.seed) : 102,
  };

  app.innerHTML = `
    <div class="rec__controls">
      ${segmented("method", "Method", METHODS, state.method)}
      ${segmented("alpha", "Alpha", ALPHAS.map((a) => [String(a), String(a)]), String(state.alpha))}
      <div class="rec__seed"><label for="seed">Seed</label>
        <div class="rec__seed-row"><button class="btn btn--secondary rec__step" type="button" data-step="-1" aria-label="Previous seed">Previous</button>
        <select id="seed">${SEEDS.map((s) => `<option value="${s}">${s}</option>`).join("")}</select>
        <button class="btn btn--secondary rec__step" type="button" data-step="1" aria-label="Next seed">Next</button></div>
      </div>
      <div class="rec__actions">
        <button class="btn btn--secondary" type="button" id="play" aria-pressed="false">Play 10 seeds</button>
        <button class="btn btn--primary" type="button" id="export">Download record</button>
        <p class="rec__note" id="export-status" role="status"></p>
        <p class="rec__note" id="motion-note" hidden>Automatic playback is off because reduced motion is enabled. Use Previous and Next to browse the seeds.</p>
      </div>
    </div>
    <div class="rec__body">
      <div class="rec__main" aria-live="polite"></div>
      <div class="rec__side"></div>
    </div>`;

  const main = app.querySelector<HTMLElement>(".rec__main")!;
  const side = app.querySelector<HTMLElement>(".rec__side")!;
  const select = app.querySelector<HTMLSelectElement>("#seed")!;
  const prev = app.querySelector<HTMLButtonElement>('[data-step="-1"]')!;
  const next = app.querySelector<HTMLButtonElement>('[data-step="1"]')!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const note = app.querySelector<HTMLElement>("#export-status")!;

  function render(): void {
    const c = find(state.method, state.alpha, state.seed);
    const g = groups[`${state.method}|${state.alpha}`];
    const m = METHODS.find(([k]) => k === state.method)![1];
    select.value = String(state.seed);
    prev.disabled = state.seed === SEEDS[0];
    next.disabled = state.seed === SEEDS[SEEDS.length - 1];
    const dIn = (c.clean_search - c.savage_search) * 100, dHo = (c.clean_holdout - c.savage_holdout) * 100;
    const dPl = (c.clean_holdout - c.placebo_holdout) * 100;
    const cmHold = c.colmatch.holdout_hits / c.n_holdout;
    const dCm = (c.clean_holdout - cmHold) * 100;
    const flag = c.flag_auc_savage === null
      ? `<p class="rec__empty">No flag value for this seed: fewer than 5 rows went missing.</p>`
      : `<p>Label-free flag AUC: ${c.flag_auc_savage.toFixed(3)} on Savage's corruption, ${c.flag_auc_placebo === null ? "none" : c.flag_auc_placebo.toFixed(3)} on the random one.</p>`;
    main.innerHTML = `
      <h3>${m}, alpha ${state.alpha}, seed ${c.seed}</h3>
      <p class="win__rule">${esc(patternText(c))}</p>
      <p>${c.missing_rows} of ${c.n_train} training rows blanked (budget ${c.budget}); the search tried ${c.evaluations} patterns.</p>
      <div class="rec__tallies" role="img" aria-label="Rows covered, clean to corrupted: search rows ${rows(c.clean_search, c.n_search)} to ${rows(c.savage_search, c.n_search)} of ${c.n_search}; held-out rows ${rows(c.clean_holdout, c.n_holdout)} to ${rows(c.savage_holdout, c.n_holdout)} of ${c.n_holdout} under Savage, ${rows(c.clean_holdout, c.n_holdout)} to ${rows(c.placebo_holdout, c.n_holdout)} under the random-column control and ${rows(c.clean_holdout, c.n_holdout)} to ${c.colmatch.holdout_hits} under the column-matched control">
      ${tally("Search, Savage", c.n_search, rows(c.clean_search, c.n_search), rows(c.savage_search, c.n_search), "savage")}
      ${tally("Held-out, Savage", c.n_holdout, rows(c.clean_holdout, c.n_holdout), rows(c.savage_holdout, c.n_holdout), "savage")}
      ${tally(`Held-out, random column (${esc(c.placebo_col)})`, c.n_holdout, rows(c.clean_holdout, c.n_holdout), rows(c.placebo_holdout, c.n_holdout), "random")}
      ${tally(`Held-out, Savage's column (${esc(c.colmatch.column)})`, c.n_holdout, rows(c.clean_holdout, c.n_holdout), c.colmatch.holdout_hits, "matched")}
      </div>
      ${flag}
`;
    const groupCells = cells.filter((x) => x.method === state.method && x.alpha === state.alpha).sort((x, y) => x.seed - y.seed);
    side.innerHTML = `
      ${strip(groupCells, c.seed, `${m}, alpha ${state.alpha}`)}
      <table class="tbl"><thead><tr><th scope="col">Points lost, this seed and its group</th><th scope="col">Seed ${c.seed}</th><th scope="col">Mean of ${g.n_seeds}</th></tr></thead><tbody>
        <tr><th scope="row">Search rows</th><td>${dIn.toFixed(2)}</td><td>${g.drop_in.mean.toFixed(2)}</td></tr>
        <tr><th scope="row">Held-out rows</th><td>${dHo.toFixed(2)}</td><td>${g.drop_hold.mean.toFixed(2)}</td></tr>
        <tr><th scope="row">Random-column control, held-out</th><td>${dPl.toFixed(2)}</td><td>${g.placebo_drop_hold.mean.toFixed(2)}</td></tr>
        <tr><th scope="row">Column-matched control, held-out</th><td>${dCm.toFixed(2)}</td><td>${g.cm_control_drop_hold.mean.toFixed(2)}</td></tr>
        <tr><th scope="row">Savage minus column-matched</th><td>${(dHo - dCm).toFixed(2)}</td><td>${g.cm_residual.mean.toFixed(2)}</td></tr>
      </tbody></table>`;
    writePrefs(PREFS_KEY, state);
  }

  app.addEventListener("change", (e) => {
    player.pause();
    const t = e.target as HTMLInputElement | HTMLSelectElement;
    if (t.name === "method") state.method = t.value;
    else if (t.name === "alpha") state.alpha = Number(t.value);
    else if (t.id === "seed") state.seed = Number(t.value);
    render();
  });
  for (const b of [prev, next]) b.addEventListener("click", () => { player.pause(); state.seed += Number(b.dataset.step); render(); });

  let start = state.seed;
  const player = new Playback(10, 1400, (i) => { state.seed = Math.min(SEEDS[SEEDS.length - 1], start + i); render(); }, (s) => {
    playBtn.setAttribute("aria-pressed", String(s === "playing"));
    playBtn.textContent = s === "playing" ? "Pause" : "Play 10 seeds";
  });
  playBtn.addEventListener("click", () => {
    if (playBtn.getAttribute("aria-pressed") === "true") { player.pause(); return; }
    start = state.seed;
    player.reset();
    player.play();
  });
  const syncMotion = () => {
    playBtn.disabled = reducedMotion.matches;
    app.querySelector<HTMLElement>("#motion-note")!.hidden = !reducedMotion.matches;
  };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  app.querySelector("#export")!.addEventListener("click", () => {
    const c = find(state.method, state.alpha, state.seed);
    const file = `savage-record-${c.method}-a${c.alpha}-s${c.seed}.json`;
    downloadJson(file, { record: c, derived: {
      drop_search_points: Number(((c.clean_search - c.savage_search) * 100).toFixed(4)),
      drop_holdout_points: Number(((c.clean_holdout - c.savage_holdout) * 100).toFixed(4)),
      drop_random_holdout_points: Number(((c.clean_holdout - c.placebo_holdout) * 100).toFixed(4)),
      drop_colmatch_holdout_points: Number(((c.clean_holdout - c.colmatch.holdout_hits / c.n_holdout) * 100).toFixed(4)),
      residual_colmatch_points: Number(((c.colmatch.holdout_hits / c.n_holdout - c.savage_holdout) * 100).toFixed(4)),
    }, source: `${data.run}/cells/s${c.seed}_${c.method}_a${c.alpha}.json`,
    source_colmatch: `${data.colmatch_run}/cells/s${c.seed}_${c.method}_a${c.alpha}.json` }, data, CLAIMS);
    note.textContent = `Saved ${file}. Check it with tools/check_export.py.`;
  });

  render();
}
