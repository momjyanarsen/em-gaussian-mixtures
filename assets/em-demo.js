/* Live EM demo widget. Needs em-core.js.
   Usage: EMDemo.mount(element, { compact: false, n: 500 }) */
(function () {
  "use strict";
  const C = window.EMCore;

  const COLORS = {
    c1: [45, 93, 168],   // --c1 lapis
    c2: [178, 58, 99],   // --c2 madder
    ink: "#17222B",
    muted: "#55626C",
    bar: "#D3DADE",
    rule: "#C6CFD4"
  };
  const rgb = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a == null ? 1 : a})`;
  const mix = (t) => [0, 1, 2].map((j) => Math.round(COLORS.c1[j] * t + COLORS.c2[j] * (1 - t)));

  const fmt = (v, d) => (Math.round(v * 10 ** d) / 10 ** d).toFixed(d).replace("-", "−");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function el(tag, attrs, html) {
    const e = document.createElement(tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (html != null) e.innerHTML = html;
    return e;
  }

  function mount(root, opts) {
    opts = Object.assign({ compact: false, n: 500, delta: 2.5 }, opts || {});
    const X0 = -6, X1 = 6;

    root.classList.add("emd");
    if (opts.compact) root.classList.add("emd--compact");
    root.innerHTML = "";

    const plot = el("div", { class: "emd-plot" });
    const main = el("canvas", { class: "emd-main", role: "img",
      "aria-label": "Տվյալների հիստոգրամ և EM ալգորիթմի երկու բաղադրիչները, որոնք թարմացվում են ամեն իտերացիայում" });
    plot.appendChild(main);

    const side = el("div", { class: "emd-side" });
    const status = el("p", { class: "emd-status", "aria-live": "polite" });
    const traceWrap = el("figure", { class: "emd-trace" });
    const trace = el("canvas", { role: "img", "aria-label": "Լոգ-ճշմարտանմանությունը ըստ իտերացիաների" });
    traceWrap.appendChild(trace);
    traceWrap.appendChild(el("figcaption", {}, "Լոգ-ճշմարտանմանությունը ըստ իտերացիաների. այն երբեք չի նվազում։"));
    side.appendChild(status);
    side.appendChild(traceWrap);

    const table = el("table", { class: "emd-table" });
    if (!opts.compact) side.appendChild(table);

    const controls = el("div", { class: "emd-controls" });
    const sliderId = "emd-delta-" + Math.random().toString(36).slice(2, 7);
    const sliderBox = el("div", { class: "emd-slider" });
    sliderBox.innerHTML =
      `<label for="${sliderId}">Կենտրոնների հեռավորությունը</label>` +
      `<input id="${sliderId}" type="range" min="0.5" max="5" step="0.25" value="${opts.delta}">` +
      `<output for="${sliderId}"></output>`;
    const slider = sliderBox.querySelector("input");
    const out = sliderBox.querySelector("output");
    const btnPlay = el("button", { type: "button", class: "btn btn--primary" }, "Դադար");
    const btnStep = el("button", { type: "button", class: "btn" }, "Մեկ քայլ");
    const btnInit = el("button", { type: "button", class: "btn" }, "Նոր սկզբնակետ");
    const btnData = el("button", { type: "button", class: "btn" }, "Նոր տվյալներ");
    controls.append(sliderBox, btnPlay, btnStep, btnInit, btnData);

    root.append(plot, side, controls);

    // ---------- state ----------
    let truth, data, theta, resp, history, iter, done, running = !reduceMotion, acc = 0, last = 0;
    let hist, yMax, jitter;

    function newData() {
      const d = +slider.value;
      truth = { pi: 0.4, mu: [-d / 2, d / 2], sigma: [1, 1] };
      const rand = C.rng((Math.random() * 2 ** 32) >>> 0);
      data = C.sample(truth, opts.n, rand);
      jitter = Array.from({ length: opts.n }, () => rand());
      // histogram, density scale
      const bins = 48, w = (X1 - X0) / bins;
      hist = new Float64Array(bins);
      for (const v of data.x) {
        const b = Math.floor((v - X0) / w);
        if (b >= 0 && b < bins) hist[b] += 1;
      }
      for (let b = 0; b < bins; b++) hist[b] /= opts.n * w;
      yMax = Math.max(...hist) * 1.18;
      newStart();
    }

    function newStart() {
      const rand = C.rng((Math.random() * 2 ** 32) >>> 0);
      theta = C.init(data.x, rand);
      resp = null;
      history = [C.logLik(data.x, theta)];
      iter = 0;
      done = false;
      if (reduceMotion) runToEnd();
      draw();
    }

    function oneStep() {
      if (done) return;
      const s = C.step(data.x, theta);
      theta = s.theta;
      resp = s.resp;
      iter += 1;
      const ll = C.logLik(data.x, theta);
      const gain = ll - history[history.length - 1];
      history.push(ll);
      if (Math.abs(gain) < 1e-7 * Math.abs(ll) || iter >= 3000) done = true;
    }

    function runToEnd() { while (!done) oneStep(); }

    function interval() {
      if (iter < 20) return 380;
      if (iter < 80) return 70;
      return 12;
    }

    function tick(t) {
      if (!last) last = t;
      const dt = t - last;
      last = t;
      if (running && !done) {
        acc += dt;
        let guard = 0;
        while (acc >= interval() && !done && guard < 50) { acc -= interval(); oneStep(); guard++; }
        if (guard) draw();
      }
      if (done && running) { running = false; syncButtons(); draw(); }
      requestAnimationFrame(tick);
    }

    // ---------- drawing ----------
    function fit(canvas) {
      const r = canvas.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      const w = Math.max(1, Math.round(r.width * dpr)), h = Math.max(1, Math.round(r.height * dpr));
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      const g = canvas.getContext("2d");
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      return { g, w: r.width, h: r.height };
    }

    function drawMain() {
      const { g, w, h } = fit(main);
      g.clearRect(0, 0, w, h);
      const padL = 8, padR = 8, padT = 10, axisH = 22, rugH = 18;
      const plotB = h - axisH - rugH;
      const sx = (x) => padL + ((x - X0) / (X1 - X0)) * (w - padL - padR);
      const sy = (y) => plotB - (Math.min(y, yMax) / yMax) * (plotB - padT);

      // histogram
      const bins = hist.length, bw = (X1 - X0) / bins;
      g.fillStyle = COLORS.bar;
      for (let b = 0; b < bins; b++) {
        const x0 = sx(X0 + b * bw) + 0.5, x1 = sx(X0 + (b + 1) * bw) - 0.5;
        g.fillRect(x0, sy(hist[b]), x1 - x0, plotB - sy(hist[b]));
      }

      const N = 260;
      const xs = Array.from({ length: N + 1 }, (_, i) => X0 + (i / N) * (X1 - X0));

      // true mixture, dashed
      g.setLineDash([4, 4]);
      g.strokeStyle = COLORS.muted;
      g.lineWidth = 1.2;
      g.beginPath();
      xs.forEach((x, i) => {
        const y = truth.pi * C.pdf(x, truth.mu[0], truth.sigma[0]) + (1 - truth.pi) * C.pdf(x, truth.mu[1], truth.sigma[1]);
        i ? g.lineTo(sx(x), sy(y)) : g.moveTo(sx(x), sy(y));
      });
      g.stroke();
      g.setLineDash([]);

      // components
      const comps = [
        { w: theta.pi, mu: theta.mu[0], s: theta.sigma[0], c: COLORS.c1 },
        { w: 1 - theta.pi, mu: theta.mu[1], s: theta.sigma[1], c: COLORS.c2 }
      ];
      for (const k of comps) {
        g.beginPath();
        g.moveTo(sx(X0), plotB);
        xs.forEach((x) => g.lineTo(sx(x), sy(k.w * C.pdf(x, k.mu, k.s))));
        g.lineTo(sx(X1), plotB);
        g.closePath();
        g.fillStyle = rgb(k.c, 0.16);
        g.fill();
        g.beginPath();
        xs.forEach((x, i) => {
          const y = sy(k.w * C.pdf(x, k.mu, k.s));
          i ? g.lineTo(sx(x), y) : g.moveTo(sx(x), y);
        });
        g.strokeStyle = rgb(k.c);
        g.lineWidth = 2;
        g.stroke();
      }

      // fitted mixture
      g.beginPath();
      xs.forEach((x, i) => {
        const y = sy(comps[0].w * C.pdf(x, comps[0].mu, comps[0].s) + comps[1].w * C.pdf(x, comps[1].mu, comps[1].s));
        i ? g.lineTo(sx(x), y) : g.moveTo(sx(x), y);
      });
      g.strokeStyle = COLORS.ink;
      g.lineWidth = 2.4;
      g.stroke();

      // rug coloured by responsibility
      const r0 = plotB + 4;
      for (let i = 0; i < data.x.length; i++) {
        const t = resp ? resp[i] : 0.5;
        g.strokeStyle = rgb(mix(t), resp ? 0.85 : 0.35);
        g.lineWidth = 1;
        const x = sx(data.x[i]);
        const y = r0 + jitter[i] * (rugH - 8);
        g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 6); g.stroke();
      }

      // axis
      g.fillStyle = COLORS.muted;
      g.font = "12px 'EM Sans', 'Noto Sans Armenian', system-ui, sans-serif";
      g.textAlign = "center";
      for (let v = -6; v <= 6; v += 2) {
        g.fillText(String(v).replace("-", "−"), sx(v), h - 6);
      }
      g.strokeStyle = COLORS.rule;
      g.beginPath(); g.moveTo(padL, plotB + 0.5); g.lineTo(w - padR, plotB + 0.5); g.stroke();
    }

    function drawTrace() {
      const { g, w, h } = fit(trace);
      g.clearRect(0, 0, w, h);
      const pad = 6;
      const lo = history[0], hi = Math.max(...history);
      const span = Math.max(hi - lo, 1e-9);
      const nIt = Math.max(history.length - 1, 10);
      const sx = (i) => pad + (i / nIt) * (w - 2 * pad);
      const sy = (v) => h - pad - ((v - lo) / span) * (h - 2 * pad);
      g.strokeStyle = COLORS.rule;
      g.lineWidth = 1;
      g.beginPath(); g.moveTo(pad, h - pad + 0.5); g.lineTo(w - pad, h - pad + 0.5); g.stroke();
      g.beginPath();
      history.forEach((v, i) => (i ? g.lineTo(sx(i), sy(v)) : g.moveTo(sx(i), sy(v))));
      g.strokeStyle = COLORS.ink;
      g.lineWidth = 1.8;
      g.stroke();
      const lx = sx(history.length - 1), ly = sy(history[history.length - 1]);
      g.fillStyle = COLORS.ink;
      g.beginPath(); g.arc(lx, ly, 3, 0, 2 * Math.PI); g.fill();
    }

    function drawText() {
      out.textContent = fmt(+slider.value, 2) + " σ";
      const ll = fmt(history[history.length - 1], 1);
      if (done) {
        status.innerHTML = `Զուգամիտեց <b>${iter}</b> իտերացիայում։ ℓ = ${ll}`;
      } else if (!running) {
        status.innerHTML = `Իտերացիա <b>${iter}</b>, դադար։ ℓ = ${ll}`;
      } else {
        status.innerHTML = `Իտերացիա <b>${iter}</b>։ ℓ = ${ll}`;
      }
      if (opts.compact) return;
      // match fitted components to the true ones (labels may switch)
      const straight = Math.abs(theta.mu[0] - truth.mu[0]) + Math.abs(theta.mu[1] - truth.mu[1]);
      const swapped = Math.abs(theta.mu[0] - truth.mu[1]) + Math.abs(theta.mu[1] - truth.mu[0]);
      const p = straight <= swapped ? [0, 1] : [1, 0];
      const tw = [truth.pi, 1 - truth.pi];
      const ew = [theta.pi, 1 - theta.pi];
      const row = (k, cls) =>
        `<tr class="${cls}"><th scope="row"><span class="swatch"></span>${k === 0 ? "Առաջին" : "Երկրորդ"}</th>` +
        `<td>${fmt(theta.mu[k], 2)}</td><td>${fmt(truth.mu[p[k]], 2)}</td>` +
        `<td>${fmt(theta.sigma[k], 2)}</td><td>${fmt(truth.sigma[p[k]], 2)}</td>` +
        `<td>${fmt(ew[k], 2)}</td><td>${fmt(tw[p[k]], 2)}</td></tr>`;
      table.innerHTML =
        `<caption>Գնահատական և իրական արժեք</caption>` +
        `<thead><tr><th scope="col">Բաղադրիչ</th><th scope="col">μ̂</th><th scope="col">μ</th>` +
        `<th scope="col">σ̂</th><th scope="col">σ</th><th scope="col">π̂</th><th scope="col">π</th></tr></thead>` +
        `<tbody>${row(0, "k1")}${row(1, "k2")}</tbody>`;
    }

    function draw() { drawMain(); drawTrace(); drawText(); }

    function syncButtons() {
      btnPlay.textContent = running ? "Դադար" : done ? "Նորից" : "Շարունակել";
      btnStep.disabled = running || done;
    }

    btnPlay.addEventListener("click", () => {
      if (done) { newStart(); running = !reduceMotion; }
      else running = !running;
      acc = 0; syncButtons(); draw();
    });
    btnStep.addEventListener("click", () => { oneStep(); syncButtons(); draw(); });
    btnInit.addEventListener("click", () => { newStart(); running = !reduceMotion; syncButtons(); });
    btnData.addEventListener("click", () => { newData(); running = !reduceMotion; syncButtons(); });
    slider.addEventListener("input", () => { out.textContent = fmt(+slider.value, 2) + " σ"; });
    slider.addEventListener("change", () => { newData(); running = !reduceMotion; syncButtons(); });

    let rz;
    window.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(draw, 80); });
    if ("ResizeObserver" in window) new ResizeObserver(() => draw()).observe(plot);

    newData();
    syncButtons();
    requestAnimationFrame(tick);
  }

  window.EMDemo = { mount };
})();
