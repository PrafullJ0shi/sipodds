// sipodds page: reads per-start-month XIRR values computed by the Python CLI and counts them.
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const state = { index: null, fund: null, cache: {} };

  const fdEffective = (pct) => Math.pow(1 + pct / 100 / 4, 4) - 1;
  const pct = (x) => (x >= 0 ? "+" : "") + (x * 100).toFixed(1) + "%";
  const inr = (x) => "Rs " + Math.round(x).toLocaleString("en-IN");
  const month = (s) => {
    const [y, m] = s.split("-").map(Number);
    return new Date(y, m - 1, 1).toLocaleString("en-IN", { month: "short", year: "numeric" });
  };
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

  async function getJSON(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error(url + " " + r.status);
    return r.json();
  }

  async function loadFund(code) {
    if (!state.cache[code]) state.cache[code] = await getJSON("data/" + code + ".json");
    return state.cache[code];
  }

  function fillYears(f) {
    const sel = $("years");
    const keep = sel.value || "5";
    sel.innerHTML = "";
    Object.keys(f.horizons).forEach((y) => {
      const o = document.createElement("option");
      o.value = y; o.textContent = y + " years";
      sel.appendChild(o);
    });
    sel.value = f.horizons[keep] ? keep : Object.keys(f.horizons)[0];
  }

  function chart(h, hurdle) {
    const W = 860, H = 300, L = 48, R = 8, T = 12, B = 32;
    const xs = h.xirr, n = xs.length;
    const lo = Math.min(0, Math.min(...xs), hurdle), hi = Math.max(...xs, hurdle);
    const pad = (hi - lo) * 0.06;
    const y0 = lo - pad, y1 = hi + pad;
    const Y = (v) => T + (H - T - B) * (1 - (v - y0) / (y1 - y0));
    const bw = (W - L - R) / n;
    const acc = css("--accent"), mut = css("--muted"), rule = css("--rule"), ink = css("--ink");
    let s = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" font-family="IBM Plex Sans, sans-serif" font-size="12">`;
    const step = (y1 - y0) > 0.4 ? 0.1 : 0.05;
    for (let g = Math.ceil(y0 / step) * step; g <= y1; g += step) {
      const yy = Y(g).toFixed(1);
      s += `<line x1="${L}" x2="${W - R}" y1="${yy}" y2="${yy}" stroke="${rule}" stroke-width="1"/>`;
      s += `<text x="${L - 6}" y="${(+yy + 4).toFixed(1)}" text-anchor="end" fill="${mut}">${Math.round(g * 100)}%</text>`;
    }
    const zy = Y(0);
    xs.forEach((v, i) => {
      const x = L + i * bw, y = Y(v);
      const top = Math.min(y, zy), hgt = Math.max(1, Math.abs(zy - y));
      s += `<rect x="${(x + bw * 0.12).toFixed(2)}" y="${top.toFixed(2)}" width="${Math.max(0.6, bw * 0.76).toFixed(2)}" height="${hgt.toFixed(2)}" fill="${v > hurdle ? acc : mut}"><title>${month(h.start[i])}: ${pct(v)}</title></rect>`;
    });
    const hy = Y(hurdle).toFixed(1);
    s += `<line x1="${L}" x2="${W - R}" y1="${hy}" y2="${hy}" stroke="${ink}" stroke-width="1"/>`;
    const lab = `FD ${(hurdle * 100).toFixed(2)}%`;
    s += `<rect x="${W - R - 74}" y="${(+hy - 19).toFixed(1)}" width="74" height="17" fill="${css("--paper")}" stroke="${ink}" stroke-width="1"/>`;
    s += `<text x="${W - R - 37}" y="${(+hy - 6).toFixed(1)}" text-anchor="middle" fill="${ink}">${lab}</text>`;
    const years = [...new Set(h.start.map((d) => d.slice(0, 4)))];
    const every = Math.ceil(years.length / 10);
    years.forEach((yr, k) => {
      if (k % every) return;
      const i = h.start.findIndex((d) => d.startsWith(yr));
      const x = (L + i * bw).toFixed(1);
      s += `<line x1="${x}" x2="${x}" y1="${H - B}" y2="${H - B + 4}" stroke="${mut}"/>`;
      s += `<text x="${x}" y="${H - B + 18}" fill="${mut}">${yr}</text>`;
    });
    return s + "</svg>";
  }

  function rows(tbody, idx, h) {
    tbody.innerHTML = idx.map((i) => `<tr><td>${month(h.start[i])}</td><td>${pct(h.xirr[i])}</td><td>${inr(h.invested)}</td><td>${inr(h.value[i])}</td></tr>`).join("");
  }

  function render() {
    const f = state.fund; if (!f) return;
    const y = $("years").value, h = f.horizons[y];
    let fd = parseFloat($("fd").value); if (!isFinite(fd) || fd < 0) fd = 0;
    const hurdle = fdEffective(fd);
    const n = h.xirr.length;
    const beat = h.xirr.filter((x) => x > hurdle).length;
    const lost = h.value.filter((v) => v < h.invested).length;
    const order = [...h.xirr.keys()].sort((a, b) => h.xirr[a] - h.xirr[b]);
    const sorted = order.map((i) => h.xirr[i]);
    const med = n % 2 ? sorted[(n - 1) / 2] : (sorted[n / 2 - 1] + sorted[n / 2]) / 2;
    $("beat").textContent = beat + " of " + n;
    $("beatText").textContent = `${y}-year SIPs in ${f.short} beat a ${fd.toFixed(1)}% FD (started ${month(h.start[0])} to ${month(h.start[n - 1])}).`;
    $("worst").textContent = pct(sorted[0]);
    $("median").textContent = pct(med);
    $("best").textContent = pct(sorted[n - 1]);
    $("lost").textContent = lost + " of " + n;
    $("chart").innerHTML = chart(h, hurdle);
    $("caption").textContent = `One bar per start month: the XIRR of a ${y}-year SIP of Rs 10,000 a month. Blue bars beat the FD line. ${f.name}. NAVs ${f.first} to ${f.last}.`;
    rows($("worstT").tBodies[0], order.slice(0, 5), h);
    rows($("bestT").tBodies[0], order.slice(-5).reverse(), h);
    $("dataDate").textContent = f.last;
    goal(f, y, h);
    const q = new URLSearchParams({ fund: f.code, years: y, fd: fd.toFixed(1) });
    history.replaceState(null, "", "?" + q.toString());
  }

  function goal(f, y, h) {
    const target = parseFloat($("target").value), sip = parseFloat($("sip").value);
    const body = $("goalT").tBodies[0];
    if (!(target > 0)) { body.innerHTML = ""; $("goalReached").textContent = ""; return; }
    // final value scales with the monthly amount, so each start month gives the SIP it needed
    const need = h.value.map((v) => target * f.amount / v).sort((a, b) => a - b);
    const n = need.length;
    const at = (q) => need[Math.min(n - 1, Math.ceil(q * n) - 1)];
    body.innerHTML = [["Every one (" + n + " of " + n + ")", need[n - 1]], ["Three in four", at(0.75)], ["Half", at(0.5)], ["Only the best start month", need[0]]]
      .map(([k, v]) => `<tr><td>${k}</td><td>${inr(Math.ceil(v / 100) * 100)}</td></tr>`).join("");
    if (sip > 0) {
      const ok = need.filter((x) => x <= sip).length;
      $("goalReached").innerHTML = `<span class="big">${ok} of ${n}</span> ${y}-year start months reached ${inr(target)} with ${inr(sip)} a month.`;
    } else $("goalReached").textContent = "";
  }

  async function selectFund(code) {
    state.fund = await loadFund(code);
    fillYears(state.fund);
    render();
  }

  async function init() {
    state.index = await getJSON("data/index.json");
    const sel = $("fund");
    state.index.funds.forEach((f) => {
      const o = document.createElement("option");
      o.value = f.code; o.textContent = f.short;
      sel.appendChild(o);
    });
    const p = new URLSearchParams(location.search);
    if (p.get("fd")) $("fd").value = p.get("fd");
    const code = p.get("fund") && state.index.funds.some((f) => String(f.code) === p.get("fund")) ? p.get("fund") : String(state.index.funds[0].code);
    sel.value = code;
    if (p.get("years")) { $("years").innerHTML = `<option value="${p.get("years")}">${p.get("years")}</option>`; $("years").value = p.get("years"); }
    await selectFund(code);
    sel.addEventListener("change", () => selectFund(sel.value));
    $("years").addEventListener("change", render);
    $("fd").addEventListener("input", render);
    $("target").addEventListener("input", render);
    $("sip").addEventListener("input", render);
  }

  init().catch((e) => { $("beatText").textContent = "Could not load the data: " + e.message; });
})();
