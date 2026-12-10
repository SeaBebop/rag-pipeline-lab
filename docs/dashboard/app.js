"use strict";

const TABS = ["story", "scoreboard", "explorer", "grid", "repeats"];
let DATA = null;
const state = { qid: "q8", mode: "vector", cell: null };

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

const svgBox = (svg) => { const box = h("div"); box.innerHTML = svg; return box; };
const pct = (x) => `${Math.round(x * 100)}%`;
const f2 = (x) => Number(x).toFixed(2);
const short = (name) => (name.startsWith("2017_Benavoli") ? "Benavoli 2017" : name.replace(/\.pdf$/, ""));
const cellParts = (cell) => cell.split(" | ");

function setTab(name) {
  if (!TABS.includes(name)) name = "story";
  for (const b of document.querySelectorAll("#tabs button")) b.setAttribute("aria-selected", String(b.dataset.tab === name));
  for (const t of TABS) document.getElementById(`panel-${t}`).hidden = t !== name;
  if (location.hash.slice(1) !== name) history.replaceState(null, "", `#${name}`);
}

/* ---------- the story ---------- */

function histSvg(title, hist, maxCount) {
  const w = 440, ht = 190, pad = { l: 30, r: 8, t: 26, b: 40 };
  const n = hist.counts.length, bw = (w - pad.l - pad.r) / n, plotH = ht - pad.t - pad.b;
  let s = `<svg viewBox="0 0 ${w} ${ht}" role="img" aria-label="${escapeHtml(title)}"><text x="${pad.l}" y="14" class="svg-title">${escapeHtml(title)}</text>`;
  hist.counts.forEach((c, i) => {
    const bh = plotH * c / maxCount, x = pad.l + i * bw, y = ht - pad.b - bh;
    s += `<rect x="${x + 1}" y="${y}" width="${bw - 2}" height="${bh}" class="${i >= hist.limit_bin ? "bar-over" : "bar-ok"}"><title>${escapeHtml(hist.labels[i])} tokens: ${Number(c)} chunks</title></rect>`;
    if (c > 0) s += `<text x="${x + bw / 2}" y="${y - 3}" text-anchor="middle">${Number(c)}</text>`;
    if (i % 2 === 0) s += `<text x="${x}" y="${ht - pad.b + 14}">${i * 32}</text>`;
  });
  const lx = pad.l + hist.limit_bin * bw;
  s += `<line x1="${lx}" x2="${lx}" y1="${pad.t - 4}" y2="${ht - pad.b}" class="limit"/><text x="${lx + 4}" y="${pad.t + 8}" style="fill:#cf222e">256-token limit</text>`;
  s += `<text x="${pad.l}" y="${ht - 6}">chunk length in tokens (red = over the limit; the part past it is left out of the embedding)</text></svg>`;
  return s;
}

function renderStory(root) {
  const d = DATA.decisions, ch = d.chars, tk = d.tokens, cur = d.current;
  const maxCount = Math.max(...ch.histogram.counts, ...tk.histogram.counts, 1);
  const cutPct = ((ch.chars_cut / ch.chars_total) * 100).toFixed(1);
  const ex = d.example;
  const visible = ex.text.slice(0, ex.cut_at), cutText = ex.text.slice(ex.cut_at);

  root.append(
    h("p", { class: "muted" }, "Three decisions that changed the results, what each looked like, and what it did. Not every result was good news."),
    h("div", { class: "card" },
      h("h2", {}, "1. Size chunks in tokens, not characters"),
      h("p", {}, `The embedding model reads only the first 256 tokens of a chunk and silently drops the rest. With a 1000-character limit, ${ch.over_limit} of ${ch.chunks} chunks (${pct(ch.over_limit / ch.chunks)}) ran over, and ${cutPct}% of all chunk text fell past the limit and was left out of its chunk's embedding. Equations written in LaTeX use many tokens per character, which is why characters were a poor yardstick.`),
      h("div", { class: "row" }, svgBox(histSvg(`Before: 1000-character chunks (${ch.chunks} chunks)`, ch.histogram, maxCount)), svgBox(histSvg(`After: 256-token chunks (${tk.chunks} chunks)`, tk.histogram, maxCount))),
      h("h3", {}, `One real chunk: ${ex.tokens} tokens, so ${ex.chars_cut} characters (red) were left out of its embedding`),
      h("pre", { class: "chunktext" }, visible, h("span", { class: "cut" }, cutText)),
      h("div", { class: "result warn" }, h("strong", {}, "Result, mixed: "), `hybrid evidence MRR ${f2(d.hybrid_evidence_mrr.before)} → ${f2(d.hybrid_evidence_mrr.after)}, but page MRR ${f2(d.hybrid_page_mrr.before)} → ${f2(d.hybrid_page_mrr.after)}. The two scoring methods disagree here; I report both.`)),

    h("div", { class: "card" },
      h("h2", {}, "2. Add hybrid (keyword + vector) retrieval: one question, traced"),
      h("p", {}, "Question q8: ", h("em", {}, d.q8_question)),
      h("p", { class: "muted" }, `The chunk that holds the answer (${short(d.q8_target_source)}, p. ${d.q8_target_page}):`),
      h("pre", { class: "chunktext" }, d.q8_target_text.slice(0, 420) + (d.q8_target_text.length > 420 ? " ..." : "")),
      h("div", { class: "ranks" },
        h("div", { class: "rank-box" }, h("div", { class: "big bad" }, `#${d.q8_target_rank.vector}`), h("div", { class: "muted" }, "vector search rank")),
        h("span", { class: "arrow" }, "→"),
        h("div", { class: "rank-box" }, h("div", { class: "big good" }, `#${d.q8_target_rank.hybrid}`), h("div", { class: "muted" }, "hybrid search rank"))),
      h("p", {}, `Vector search ranked it ${d.q8_target_rank.vector}th. A likely reason: the question's words ("derived", "variance estimator", "ratio") sit closer to sections of the first paper, and all five vector results are from that paper. A keyword match on the rare author names lifted the chunk to rank ${d.q8_target_rank.hybrid} and into the top 5.`),
      h("div", { class: "result warn" }, h("strong", {}, "Result: "), `retrieval fixed, answers not reliably. The answer passed in ${d.q8_passes.hybrid} of 3 hybrid repeats (${d.q8_passes.vector} of 3 with vector). Hybrid also broke another question: q7 passed ${d.q7_passes.vector} of 3 with vector and ${d.q7_passes.hybrid} of 3 with hybrid, while q6 went from ${d.q6_passes.vector} to ${d.q6_passes.hybrid} of 3. Retrieval and answering fail separately.`),
      h("button", { class: "btn", onclick: () => { state.qid = "q8"; renderExplorer(); setTab("explorer"); } }, "Open q8 in the question explorer →")),

    h("div", { class: "card" },
      h("h2", {}, "3. Tell the answer model to stay strictly within the sources"),
      h("p", {}, `Same question, same retrieved chunks, same model (gpt-5.4-mini), only the prompt differs. Across the 14 questions, answers containing a claim the sources don't support fell from ${d.prompt_forbidden.vector.current} to ${d.prompt_forbidden.vector.strict} (vector retrieval) and from ${d.prompt_forbidden.hybrid.current} to ${d.prompt_forbidden.hybrid.strict} (hybrid).`),
      h("p", {}, h("strong", {}, d.prompt_example.qid + ": "), d.prompt_example.question),
      h("div", { class: "row" }, answerBox("Current prompt", d.prompt_example.current), answerBox("Strict prompt", d.prompt_example.strict)),
      h("div", { class: "result" }, h("strong", {}, "Caveat: "), "the strict prompt's rules were written from the same failures that the forbidden claims describe, so part of this effect may be teaching to the test. It was measured on 14 questions with one judge model.")),

    h("div", { class: "also" }, h("strong", {}, "Also tried, no gain: "),
      `keeping an equation in one chunk with the sentence that introduces it. It removed most chunks that start with a bare equation but added ${cur.over_limit} deliberate over-limit chunks, and retrieval did not improve (evidence MRR ${f2(d.leadin.evidence_mrr_before)} → ${f2(d.leadin.evidence_mrr_after)}).`));
}

function answerBox(title, a) {
  return h("div", {},
    h("h3", {}, title, " ", h("span", { class: `pill ${a.forbidden ? "bad" : "good"}` }, a.forbidden ? "unsupported claim found" : "no forbidden claim")),
    h("div", { class: "answer" }, a.answer),
    a.reasons.length ? h("ul", { class: "claims" }, a.reasons.map((r) => h("li", {}, r))) : null);
}

/* ---------- scoreboard ---------- */

function scoreSvg(rows) {
  const w = 760, ht = 260, pad = { l: 36, r: 10, t: 24, b: 70 };
  const gw = (w - pad.l - pad.r) / rows.length, plotH = ht - pad.t - pad.b, bw = Math.min(26, gw / 2 - 4);
  let s = `<svg viewBox="0 0 ${w} ${ht}" role="img" aria-label="Page MRR and evidence MRR by version">`;
  for (const t of [0, 0.25, 0.5, 0.75, 1]) {
    const y = ht - pad.b - plotH * t;
    s += `<line x1="${pad.l}" x2="${w - pad.r}" y1="${y}" y2="${y}" stroke="#d8dee4"/><text x="4" y="${y + 4}">${t}</text>`;
  }
  rows.forEach((r, i) => {
    const cx = pad.l + i * gw + gw / 2;
    [["page_mrr", "bar-page", -bw - 1], ["evidence_mrr", "bar-evid", 1]].forEach(([key, cls, dx]) => {
      const bh = plotH * r[key], x = cx + dx, y = ht - pad.b - bh;
      s += `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" class="${cls}"><title>${escapeHtml(r.version)} ${key}: ${Number(r[key])}</title></rect><text x="${x + bw / 2}" y="${y - 3}" text-anchor="middle" style="font-size:10px">${Number(r[key]).toFixed(2)}</text>`;
    });
    s += `<text transform="translate(${cx + 4},${ht - pad.b + 12}) rotate(35)">${escapeHtml(r.version)}</text>`;
  });
  s += `<rect x="${pad.l}" y="4" width="10" height="10" class="bar-page"/><text x="${pad.l + 14}" y="13">page MRR</text><rect x="${pad.l + 80}" y="4" width="10" height="10" class="bar-evid"/><text x="${pad.l + 94}" y="13">evidence MRR (does the answer text appear in a retrieved chunk?)</text></svg>`;
  return s;
}

function renderScoreboard(root) {
  const rows = DATA.scoreboard;
  const fa = (f) => (f && f.strict ? `${f.first || "-"} / ${f.strict}` : f && f.note ? f.note : "-");
  root.append(
    h("h2", {}, "Retrieval quality by version"),
    h("p", { class: "muted" }, "Each row changed one thing from the row before it, except where the retrieval mode differs (shown in the table). Page MRR credits a chunk to the page it starts on; evidence MRR checks whether the answer text is in the retrieved chunk. They disagree on the ranking, which is why both are shown."),
    svgBox(scoreSvg(rows)),
    h("div", { class: "tablewrap" }, h("table", {},
      h("thead", {}, h("tr", {}, ["Version", "Change", "Retrieval", "hit@1", "hit@5", "Page MRR", "Evidence MRR", "Faithful (first / strict re-review)"].map((t, i) => h("th", { class: i >= 3 && i <= 6 ? "num" : "" }, t)))),
      h("tbody", {}, rows.map((r) => h("tr", {}, h("td", {}, h("code", {}, r.version)), h("td", {}, r.change), h("td", {}, r.retrieval),
        h("td", { class: "num" }, `${r.hit1}/${r.n_answerable}`), h("td", { class: "num" }, `${r.hit5}/${r.n_answerable}`), h("td", { class: "num" }, f2(r.page_mrr)), h("td", { class: "num" }, f2(r.evidence_mrr)), h("td", {}, fa(r.faithful))))))),
    h("p", { class: "muted" }, DATA.faithful_footnote));
}

/* ---------- question explorer ---------- */

function marked(text, marks) {
  const frag = document.createDocumentFragment();
  let pos = 0;
  for (const [s, e] of marks) {
    if (s > pos) frag.append(document.createTextNode(text.slice(pos, s)));
    frag.append(h("mark", {}, text.slice(s, e)));
    pos = e;
  }
  if (pos < text.length) frag.append(document.createTextNode(text.slice(pos)));
  return frag;
}

function chunkCard(c, rank, mode) {
  const score = mode === "hybrid" ? `distance ${c.distance} · fused ${c.rrf}` : `distance ${c.distance}`;
  return h("div", { class: "chunk" }, h("header", {}, h("span", {}, h("strong", {}, `#${rank}`), ` ${short(c.source)} · p.${c.page}`), h("span", { class: "muted" }, score)),
    h("div", { class: "chunktext" }, marked(c.text, c.marks)));
}

function renderExplorer() {
  const root = document.getElementById("panel-explorer");
  root.replaceChildren();
  const q = DATA.questions.find((x) => x.id === state.qid);
  const select = h("select", { id: "qselect", "aria-label": "Choose a question", onchange: (e) => { state.qid = e.target.value; renderExplorer(); } },
    DATA.questions.map((x) => h("option", { value: x.id, selected: x.id === state.qid }, `${x.id}: ${x.question.slice(0, 80)}${x.question.length > 80 ? "..." : ""}`)));
  const marksTotal = (mode) => q.retrieval[mode].reduce((n, c) => n + c.marks.length, 0);
  root.append(
    h("h2", {}, "Question explorer"),
    h("p", { class: "muted" }, "The top 5 chunks the answer model was shown, for vector search and for hybrid search. Highlighted text is an exact phrase from the paper that the gold answer relies on. These are the same chunks used to generate the answers in the Generator grid."),
    select,
    h("h3", {}, q.question),
    h("p", { class: "muted" }, `${q.difficulty} · ${q.answerable ? "answerable from the papers" : "not answerable from the papers"}`),
    h("details", {}, h("summary", {}, "What a good answer must and must not say (gold labels)"),
      q.must_include.length ? h("div", {}, h("strong", {}, "Must include"), h("ul", { class: "claims" }, q.must_include.map((m) => h("li", {}, m)))) : h("p", { class: "muted" }, q.refuse_if_missing ? "A good answer says the sources do not cover this." : ""),
      q.must_not_include.length ? h("div", {}, h("strong", {}, "Must not include"), h("ul", { class: "claims" }, q.must_not_include.map((m) => h("li", {}, m)))) : null),
    h("div", { class: "row" },
      h("div", {}, h("h3", {}, `Vector search (${marksTotal("vector")} gold-phrase hits in the top 5)`), q.retrieval.vector.map((c, i) => chunkCard(c, i + 1, "vector"))),
      h("div", {}, h("h3", {}, `Hybrid search (${marksTotal("hybrid")} gold-phrase hits in the top 5)`), q.retrieval.hybrid.map((c, i) => chunkCard(c, i + 1, "hybrid")))));
}

/* ---------- generator grid ---------- */

function renderGrid() {
  const root = document.getElementById("panel-grid");
  root.replaceChildren();
  const g = DATA.grid[state.mode], cells = Object.keys(g.summary);
  if (!state.cell || !cells.includes(state.cell)) state.cell = cells[cells.length - 1];
  const qids = DATA.questions.map((q) => q.id);
  const ids = state.cell ? state.cell : cells[0];
  const sel = state.sel || "q8";
  const detail = g.answers[state.cell][sel];
  const qtext = DATA.questions.find((q) => q.id === sel).question;

  root.append(
    h("h2", {}, "Generator grid: prompt × model × retrieval"),
    h("p", { class: "muted" }, "Same retrieved chunks, 14 questions per cell, one run per cell. Differences of one or two answers are noise (see Repeat spread). gpt-6.1-terra runs at its default temperature, so its answers vary between runs."),
    h("div", {}, "Retrieval: ", ["vector", "hybrid"].map((m) => h("button", { class: "btn", style: m === state.mode ? "font-weight:700;background:#eef4ff" : "", onclick: () => { state.mode = m; renderGrid(); } }, m)), " "),
    h("div", { class: "tablewrap" }, h("table", {},
      h("thead", {}, h("tr", {}, ["Generator", "Prompt", "Answers passing /14", "Claim recall", "Answers with a forbidden claim", "Full refusals on questions expecting an answer /11"].map((t, i) => h("th", { class: i >= 2 ? "num" : "" }, t)))),
      h("tbody", {}, cells.map((c) => { const s = g.summary[c], [model, prompt] = cellParts(c);
        return h("tr", {}, h("td", {}, model), h("td", {}, prompt), h("td", { class: "num" }, s.passing), h("td", { class: "num" }, pct(s.recall)), h("td", { class: "num" }, s.forbidden), h("td", { class: "num" }, s.full_refusals)); })))),
    h("h3", {}, "Pass / fail by question (click a square to read the answer)"),
    h("div", { class: "tablewrap" }, h("table", {},
      h("thead", {}, h("tr", {}, h("th", {}, "Question"), cells.map((c) => h("th", { class: "num" }, cellParts(c).map((p, i) => h("div", {}, p.replace(" prompt", "")))) ))),
      h("tbody", {}, qids.map((id) => h("tr", {}, h("td", {}, id), cells.map((c) => { const a = g.answers[c][id];
        return h("td", { class: "num" }, h("button", { class: `cell ${a.pass ? "pass" : "fail"} ${id === sel && c === state.cell ? "sel" : ""}`, "aria-label": `${id} ${c} ${a.pass ? "pass" : "fail"}`, onclick: () => { state.sel = id; state.cell = c; renderGrid(); } }, a.pass ? "✓" : "✗")); })))))),
    h("div", { class: "card" },
      h("h3", {}, `${sel} · ${state.cell} · ${state.mode} retrieval`, " ", h("span", { class: `pill ${detail.pass ? "good" : "bad"}` }, detail.pass ? "pass" : "fail")),
      h("p", { class: "muted" }, qtext),
      h("div", { class: "answer" }, detail.answer),
      detail.reasons.length ? h("div", {}, h("strong", {}, "Why it failed"), h("ul", { class: "claims" }, detail.reasons.map((r) => h("li", {}, r)))) : h("p", { class: "muted" }, "Every required claim was made and no forbidden claim was found.")));
}

/* ---------- repeat spread ---------- */

function renderRepeats(root) {
  const r = DATA.repeats;
  const range = (v, f = (x) => x) => `${f(Math.min(...v))} to ${f(Math.max(...v))}`;
  const med = (v) => { const s = [...v].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };
  const row = (label, key, f = (x) => x) => h("tr", {}, h("td", {}, label),
    ["vector", "hybrid"].flatMap((m) => [h("td", {}, r[m][key].map(f).join(", ")), h("td", { class: "num" }, f(med(r[m][key]))), h("td", {}, range(r[m][key], f))]));
  root.append(
    h("h2", {}, "Repeat spread: how much does one cell vary?"),
    h("p", { class: "muted" }, "The best cell (gpt-6.1-terra with the strict prompt) was run three times with vector retrieval and three times with hybrid retrieval. A single run of this cell can land anywhere in these ranges."),
    h("div", { class: "tablewrap" }, h("table", {},
      h("thead", {}, h("tr", {}, h("th", {}, "Metric"), h("th", {}, "Vector repeats"), h("th", { class: "num" }, "median"), h("th", {}, "range"), h("th", {}, "Hybrid repeats"), h("th", { class: "num" }, "median"), h("th", {}, "range"))),
      h("tbody", {}, row("Answers passing /14", "passing"), row("Claim recall", "recall", pct), row("Answers with a forbidden claim", "forbidden"), row("Full refusals on questions expecting an answer", "refusals")))),
    h("div", { class: "result" }, h("strong", {}, "Verdict (rule fixed before the vector repeats were run): "), `answers passing: ${r.verdicts["answers passing"]}; claim recall: ${r.verdicts["claim recall"]}. `, r.rule,
      " So hybrid retrieval is not reported as improving this cell."),
    h("h3", {}, "Which questions passed, per repeat (P = pass)"),
    h("div", { class: "tablewrap" }, h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, "Question"), h("th", {}, "Vector r1-r3"), h("th", {}, "Hybrid r1-r3"))),
      h("tbody", {}, Object.keys(r.matrix.vector).map((q) => { const a = r.matrix.vector[q], b = r.matrix.hybrid[q];
        return h("tr", {}, h("td", {}, q), h("td", {}, h("code", {}, a)), h("td", {}, h("code", {}, b), a !== b ? h("span", { class: "muted" }, "  ← differs") : null)); })))),
    h("p", { class: "muted" }, `In these three repeats per mode, hybrid passed q6 ${r.matrix.hybrid.q6.split("P").length - 1} of 3 times (vector ${r.matrix.vector.q6.split("P").length - 1} of 3) and q7 ${r.matrix.hybrid.q7.split("P").length - 1} of 3 (vector ${r.matrix.vector.q7.split("P").length - 1} of 3). Overall passes overlap (vector ${range(r.vector.passing)}, hybrid ${range(r.hybrid.passing)}), so the totals do not separate the two modes. Three repeats is a small sample.`));
}

/* ---------- footer, start-up ---------- */

function renderFooter() {
  const m = DATA.meta;
  document.getElementById("footer").replaceChildren(
    h("p", {}, `Snapshot built ${m.built} from commit ${m.git_commit}; index of ${m.index.n_chunks} chunks (${m.index.chunking}). ${m.note}`),
    h("p", {}, h("a", { href: "https://github.com/SeaBebop/rag-pipeline-lab" }, "Source code and full write-up on GitHub")));
}

async function start() {
  for (const b of document.querySelectorAll("#tabs button")) b.addEventListener("click", () => setTab(b.dataset.tab));
  window.addEventListener("hashchange", () => setTab(location.hash.slice(1)));
  try {
    const res = await fetch("data.json");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    DATA = await res.json();
  } catch (err) {
    document.getElementById("panel-story").replaceChildren(h("p", { class: "bad" }, `Could not load data.json (${err.message}). If you opened this file directly, serve the folder over HTTP, for example: python -m http.server`));
    return;
  }
  const story = document.getElementById("panel-story");
  story.replaceChildren();
  renderStory(story);
  renderScoreboard(document.getElementById("panel-scoreboard"));
  renderExplorer();
  renderGrid();
  renderRepeats(document.getElementById("panel-repeats"));
  renderFooter();
  setTab(location.hash.slice(1));
}

start();
