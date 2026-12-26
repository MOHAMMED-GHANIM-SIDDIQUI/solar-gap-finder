// This page only draws. The analysis runs in Python: see build_page_data.py.
const data = await (await fetch(new URL("data.json", import.meta.url))).json();

const LABEL = { "send a technician": "needs a technician", "fix the data feed": "needs a data check", "nothing to do": "working normally" };
const $ = (id) => document.getElementById(id);
const still = matchMedia("(prefers-reduced-motion:reduce)").matches;
const byId = new Map(data.plants.map((p) => [p.id, p]));
const canvas = $("map");
const ctx = canvas.getContext("2d");
const GAP = [84, 104, 224];
let zero = false;
let mix = 0; // 0 shows gaps, 1 shows them as zero
let picked = null;
let frame = 0;

const STOPS = [[0, [0, 0, 0]], [0.5, [122, 62, 5]], [0.78, [199, 122, 12]], [1, [247, 179, 52]], [1.15, [255, 226, 150]]];
function colour(v) {
  const i = Math.max(1, STOPS.findIndex(([at]) => at >= v) === -1 ? STOPS.length - 1 : STOPS.findIndex(([at]) => at >= v));
  const [a, ca] = STOPS[i - 1];
  const [b, cb] = STOPS[i];
  const t = Math.max(0, Math.min(1, (v - a) / (b - a)));
  return ca.map((c, k) => Math.round(c + (cb[k] - c) * t));
}
const COLOURS = new Map(data.plants.map((p) => [p.id, p.ratios.map((r) => (r === null ? null : `rgb(${colour(r)})`))]));
const place = (order) => new Map(order.map((id, i) => [id, i]));
const right = place(data.right);
const wrong = place(data.wrong);

function size() {
  const w = canvas.clientWidth;
  const row = w < 520 ? 5 : 8.4;
  const ratio = Math.min(2, devicePixelRatio || 1);
  canvas.style.height = `${row * data.plants.length}px`;
  canvas.width = w * ratio;
  canvas.height = row * data.plants.length * ratio;
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  return { w, row, cell: w / data.days };
}
let box = size();
const ease = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);
const rowOf = (id) => right.get(id) + (wrong.get(id) - right.get(id)) * ease(mix);

function draw() {
  const { w, row, cell } = box;
  ctx.clearRect(0, 0, w, row * data.plants.length);
  const t = ease(mix);
  const gap = `rgb(${GAP.map((c) => Math.round(c * (1 - t)))})`;
  const gx = cell > 5 ? 1 : 0.4;
  const gy = row > 6 ? 1.2 : 0.6;
  // Plants that move the furthest are drawn last, so they pass over the others.
  const order = [...data.plants].sort((a, b) => Math.abs(right.get(a.id) - wrong.get(a.id)) - Math.abs(right.get(b.id) - wrong.get(b.id)));
  for (const p of order) {
    const y = rowOf(p.id) * row;
    if (mix > 0 && mix < 1) { ctx.fillStyle = "#0d0f2b"; ctx.fillRect(0, y, w, row); }
    const cells = COLOURS.get(p.id);
    for (let d = 0; d < data.days; d++) {
      ctx.fillStyle = cells[d] ?? gap;
      ctx.fillRect(d * cell, y, cell - gx, row - gy);
    }
  }
  if (picked) {
    ctx.strokeStyle = "#f0f2ff";
    ctx.lineWidth = 2;
    ctx.strokeRect(1, rowOf(picked) * row - 1, w - 2, row + 1);
  }
}

function tags() {
  const order = zero ? data.wrong : data.right;
  const shown = zero ? order.slice(0, 10) : order.slice(0, 4);
  const step = 20;
  $("tags").innerHTML = shown.map((id, i) => {
    const p = byId.get(id);
    const at = i * box.row + box.row / 2;
    const y = Math.max(at, 10 + i * step);
    return `<span class="${p.fault_from === null ? "f" : ""}" style="top:${y}px"><b>${id}</b> ${p.fault_from === null ? "is healthy" : p.truth.toLowerCase()}</span>`;
  }).join("");
}

function verdict() {
  const healthy = data.wrong.slice(0, 10).filter((id) => byId.get(id).fault_from === null).length;
  $("verdict").innerHTML = zero
    ? `<span class="big">${healthy} of the 10 lowest plants have no fault</span>With gaps counted as zero, ${healthy} healthy plants rank above plants with real faults.`
    : `<span class="big">The 4 lowest plants all have a real fault</span>The other plants are working normally. Blue marks days with no reading.`;
}

function flip(to) {
  zero = to;
  document.querySelectorAll("[data-zero]").forEach((b) => b.setAttribute("aria-pressed", (b.dataset.zero === "1") === to));
  verdict();
  tags();
  cancelAnimationFrame(frame);
  if (still) { mix = to ? 1 : 0; return draw(); }
  const from = mix;
  const start = performance.now();
  const run = (now) => {
    const t = Math.min(1, (now - start) / 1300);
    mix = from + ((to ? 1 : 0) - from) * t;
    draw();
    if (t < 1) frame = requestAnimationFrame(run);
  };
  frame = requestAnimationFrame(run);
}
let touched = false;
document.querySelectorAll("[data-zero]").forEach((b) => (b.onclick = () => { touched = true; flip(b.dataset.zero === "1"); }));

/* ---------- pointing at a day ---------- */
function at(event) {
  const r = canvas.getBoundingClientRect();
  const day = Math.floor((event.clientX - r.left) / box.cell);
  const slot = Math.floor((event.clientY - r.top) / box.row);
  const id = (zero ? data.wrong : data.right)[slot];
  return id && day >= 0 && day < data.days ? { p: byId.get(id), day, x: event.clientX - r.left, y: event.clientY - r.top } : null;
}
canvas.onpointermove = (event) => {
  const hit = at(event);
  $("tip").hidden = !hit;
  if (!hit) return;
  const { p, day } = hit;
  const kwh = p.kwh[day];
  $("tip").innerHTML = `<strong>${p.id}</strong>, ${p.region}, day ${day + 1}<br>${kwh === null ? (zero ? "No reading, counted as 0 kWh" : "No reading") : `${kwh.toLocaleString("en")} kWh, ${Math.round(p.ratios[day] * 100)}% of normal`}`;
  const half = $("tip").offsetWidth / 2;
  $("tip").style.left = `${Math.max(half, Math.min(box.w - half, hit.x))}px`;
  $("tip").style.top = `${hit.y}px`;
};
canvas.onpointerleave = () => ($("tip").hidden = true);
canvas.onclick = (event) => { const hit = at(event); if (hit) pick(hit.p.id); };

/* ---------- one plant ---------- */
function pick(id) {
  picked = id;
  draw();
  document.querySelectorAll(".chips button").forEach((b) => b.setAttribute("aria-pressed", b.textContent === id));
  const p = byId.get(id);
  const W = 720, H = 250, L = 52;
  const x = (d) => L + (d / (data.days - 1)) * (W - L);
  const y = (r) => H - Math.min(1.25, r) * (H / 1.25);
  let line = "";
  let pen = false;
  let gaps = "";
  let start = null;
  p.ratios.forEach((r, d) => {
    if (r === null) { pen = false; start ??= d; }
    else {
      line += `${pen ? "L" : "M"}${x(d).toFixed(1)} ${y(r).toFixed(1)}`;
      if (!pen) line += `h.1`;
      pen = true;
    }
    if (start !== null && (r !== null || d === data.days - 1)) {
      const end = r === null ? d : d - 1;
      gaps += `<rect x="${x(start - 0.5)}" y="0" width="${x(end + 0.5) - x(start - 0.5)}" height="${H}" fill="var(--blue)"/>`;
      start = null;
    }
  });
  const text = p.fault_from !== null
    ? `Output dropped on day ${p.fault_from + 1} and stayed low. In this sample data the cause is: ${p.truth.toLowerCase()}.`
    : p.action === "fix the data feed" ? "Output is normal on the days with readings, so the issue is in the data connection." : "Working normally, with readings on almost every day.";
  $("detail").innerHTML = `<h3>${p.id}: ${LABEL[p.action] ?? p.action}</h3><p>${text}</p>
<svg viewBox="0 0 ${W} ${H + 34}" role="img" aria-label="Daily output of ${p.id} as a share of normal">${gaps}
${[0, 0.5, 1].map((r) => `<path d="M${L} ${y(r)}H${W}" stroke="var(--rule)"/><text x="${L - 10}" y="${y(r) + 6}" text-anchor="end">${r * 100}%</text>`).join("")}
<path d="${line}" fill="none" stroke="var(--ink)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>
${p.fault_from !== null ? `<path d="M${x(p.fault_from)} 0V${H}" stroke="var(--amber)" stroke-width="4"/>` : ""}
<text x="${L}" y="${H + 27}">Day 1</text><text x="${W}" y="${H + 27}" text-anchor="end">Day ${data.days}</text></svg>
<dl><div><dt>Performance</dt><dd>${Math.round(p.performance * 100)}%</dd></div><div><dt>Days with a reading</dt><dd>${Math.round(p.coverage * 100)}%</dd></div><div><dt>If gaps were zero</dt><dd>${Math.round((p.ratios.reduce((s, r) => s + (r ?? 0), 0) / data.days) * 100)}%</dd></div></dl>`;
}
for (const [box, action] of [["tech", "send a technician"], ["feed", "fix the data feed"]]) {
  $(box).append(...data.right.map((id) => byId.get(id)).filter((p) => p.action === action).map((p) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = p.id;
    b.onclick = () => pick(p.id);
    return b;
  }));
}

addEventListener("resize", () => { box = size(); draw(); tags(); });
verdict();
tags();
pick("P40");
picked = null;
draw();
if (!still) new IntersectionObserver((seen, o) => {
  if (!seen[0].isIntersecting) return;
  o.disconnect();
  setTimeout(() => touched || flip(true), 2600);
  setTimeout(() => touched || flip(false), 8200);
}, { threshold: 0.4 }).observe($("night"));
