/* EM for a two-component 1-D Gaussian mixture.
   Shared by the project site (index.html) and the slides.
   No dependencies. Exposes window.EMCore. */
(function () {
  "use strict";

  const LOG_SQRT_2PI = 0.5 * Math.log(2 * Math.PI);

  // Small seeded generator (mulberry32), so a demo can be repeated.
  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function normal(rand) {
    // Box–Muller
    let u = 0;
    while (u === 0) u = rand();
    const v = rand();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }

  function logPdf(x, mu, sigma) {
    const z = (x - mu) / sigma;
    return -LOG_SQRT_2PI - Math.log(sigma) - 0.5 * z * z;
  }

  function pdf(x, mu, sigma) {
    return Math.exp(logPdf(x, mu, sigma));
  }

  /* truth = { pi: weight of component 1, mu: [m1, m2], sigma: [s1, s2] } */
  function sample(truth, n, rand) {
    const xs = new Float64Array(n);
    const z = new Uint8Array(n);
    for (let i = 0; i < n; i++) {
      const k = rand() < truth.pi ? 0 : 1;
      z[i] = k;
      xs[i] = truth.mu[k] + truth.sigma[k] * normal(rand);
    }
    return { x: xs, z: z };
  }

  /* Starting point: two data points as means, the overall sd as both sds. */
  function init(x, rand) {
    const n = x.length;
    let m = 0;
    for (let i = 0; i < n; i++) m += x[i];
    m /= n;
    let v = 0;
    for (let i = 0; i < n; i++) v += (x[i] - m) * (x[i] - m);
    const sd = Math.sqrt(v / n);
    const a = x[Math.floor(rand() * n)];
    let b = x[Math.floor(rand() * n)];
    if (Math.abs(a - b) < 1e-9) b = a + 0.1 * sd;
    return { pi: 0.5, mu: [a, b], sigma: [sd, sd] };
  }

  /* One EM iteration. Returns the new parameters, the responsibilities of
     component 1 for every point (E-step), and the log-likelihood of the
     parameters the step started from. */
  function step(x, theta) {
    const n = x.length;
    const r = new Float64Array(n);
    let ll = 0;
    const lp = Math.log(theta.pi), lq = Math.log(1 - theta.pi);
    for (let i = 0; i < n; i++) {
      const a = lp + logPdf(x[i], theta.mu[0], theta.sigma[0]);
      const b = lq + logPdf(x[i], theta.mu[1], theta.sigma[1]);
      const m = Math.max(a, b);
      const lse = m + Math.log(Math.exp(a - m) + Math.exp(b - m));
      ll += lse;
      r[i] = Math.exp(a - lse);
    }
    // M-step
    let n1 = 0, s1 = 0, s2 = 0;
    for (let i = 0; i < n; i++) { n1 += r[i]; s1 += r[i] * x[i]; s2 += (1 - r[i]) * x[i]; }
    const n2 = n - n1;
    const mu1 = s1 / n1, mu2 = s2 / n2;
    let v1 = 0, v2 = 0;
    for (let i = 0; i < n; i++) {
      v1 += r[i] * (x[i] - mu1) * (x[i] - mu1);
      v2 += (1 - r[i]) * (x[i] - mu2) * (x[i] - mu2);
    }
    const floor = 1e-3; // keeps the demo away from the sigma -> 0 collapse
    return {
      theta: {
        pi: n1 / n,
        mu: [mu1, mu2],
        sigma: [Math.max(Math.sqrt(v1 / n1), floor), Math.max(Math.sqrt(v2 / n2), floor)]
      },
      resp: r,
      loglik: ll
    };
  }

  function logLik(x, theta) {
    let ll = 0;
    for (let i = 0; i < x.length; i++) {
      const a = Math.log(theta.pi) + logPdf(x[i], theta.mu[0], theta.sigma[0]);
      const b = Math.log(1 - theta.pi) + logPdf(x[i], theta.mu[1], theta.sigma[1]);
      const m = Math.max(a, b);
      ll += m + Math.log(Math.exp(a - m) + Math.exp(b - m));
    }
    return ll;
  }

  window.EMCore = { rng, normal, pdf, logPdf, sample, init, step, logLik };
})();
