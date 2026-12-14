"""Simulation study of section 7: experiments 1-7 and the scikit-learn check.

Run all:        python experiments.py
Run some:       python experiments.py 1 4 7
Results go to results/sim/expN.json (summaries only; the raw runs are not kept).
Every replicate has its own seed from SeedSequence(2026), so the numbers are
reproducible and do not depend on the number of worker processes.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import optimize, stats

import sim

OUT = Path(__file__).resolve().parents[1] / "results" / "sim"
ROOT_SEED = 2026


def seeds(exp, setting, n):
    """n independent generators for one setting of one experiment."""
    ss = np.random.SeedSequence([ROOT_SEED, exp, setting])
    return [np.random.default_rng(s) for s in ss.spawn(n)]


def pmap(fn, tasks, workers=None, progress=None):
    """Parallel map in task order. With progress="name", prints how many tasks
    are done (about every 5%) and the elapsed time, so a long run can be watched."""
    with ProcessPoolExecutor(max_workers=workers) as ex:
        if progress is None:
            return list(ex.map(fn, tasks, chunksize=1))
        out, t0, step = [], time.time(), max(1, len(tasks) // 20)
        for i, r in enumerate(ex.map(fn, tasks, chunksize=1), 1):
            out.append(r)
            if i % step == 0 or i == len(tasks):
                print(f"  {progress}: {i}/{len(tasks)} done, {time.time() - t0:.0f} s", flush=True)
        return out


def mc_se(p, n):
    """Monte Carlo standard error of an observed proportion p over n runs."""
    return float(np.sqrt(p * (1 - p) / n))


def q(a, qs=(25, 50, 75)):
    a = np.asarray(a, float)
    return [float(np.nanpercentile(a, k)) for k in qs]


def save(name, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, ensure_ascii=False))
    print(f"wrote {OUT / (name + '.json')}")


# ======================================================================
# Experiment 1. Separation and speed: EM vs SQUAREM, measured vs DLR rate.
# 0.5 N(-D/2, 1) + 0.5 N(D/2, 1), n = 1000, five free parameters.
# ======================================================================
E1_DELTAS = [1.0, 1.5, 2.0, 2.5, 3.0, 4.0]
E1_N, E1_REPS = 1000, 500


def _e1(task):
    D, rng = task
    x, _ = sim.sample(E1_N, [0.5, 0.5], [-D / 2, D / 2], [1, 1], rng)
    s = sim.kmeanspp_start(x, 2, rng)
    t = time.perf_counter()
    a = sim.run_em(x, *s, keep_path=True)
    ta = time.perf_counter() - t
    t = time.perf_counter()
    b = sim.run_squarem(x, *s)
    tb = time.perf_counter() - t
    # rate only at a genuine fixed point of a converged, non-degenerate fit
    resid = sim.fixed_point_residual(x, a["w"], a["mu"], a["v"])
    good = a["converged"] and _ok(a) and resid < 1e-4
    dlr = sim.dlr_rate(x, a["w"], a["mu"], a["v"]) if good else float("nan")
    meas = sim.measured_rate(a["path"]) if good else float("nan")
    return dict(em_iter=a["n_iter"], em_conv=a["converged"], sq_passes=b["n_passes"], sq_conv=b["converged"],
                t_em=ta, t_sq=tb, ll_gap=b["ll"] - a["ll"], rate_meas=meas, rate_dlr=dlr, em_decreased=a["decreased"])


def exp1():
    tasks = [(D, g) for i, D in enumerate(E1_DELTAS) for g in seeds(1, i, E1_REPS)]
    res = pmap(_e1, tasks)
    out = []
    for D in E1_DELTAS:
        r = [z for (d, _), z in zip(tasks, res) if d == D]
        # speed: only runs where both methods converged to the same solution
        same = [z for z in r if z["em_conv"] and z["sq_conv"] and abs(z["ll_gap"]) < 1e-3]
        em, sq = np.array([z["em_iter"] for z in same]), np.array([z["sq_passes"] for z in same])
        te, ts = np.array([z["t_em"] for z in same]), np.array([z["t_sq"] for z in same])
        meas, dlr = np.array([z["rate_meas"] for z in r]), np.array([z["rate_dlr"] for z in r])
        ok = np.isfinite(meas) & np.isfinite(dlr)
        out.append(dict(delta=D, n_same=len(same), em_not_conv=sum(not z["em_conv"] for z in r),
                        sq_not_conv=sum(not z["sq_conv"] for z in r), em_decreased=sum(z["em_decreased"] for z in r),
                        em_iter_q=q(em), sq_passes_q=q(sq), pass_ratio_median=float(np.median(em / sq)),
                        time_ratio_median=float(np.median(te / ts)),
                        ll_gap_q=q([z["ll_gap"] for z in r], (5, 50, 95)),
                        rate_dlr_q=q(dlr[ok]), rate_meas_q=q(meas[ok]),
                        rate_absdiff_median=float(np.median(np.abs(meas[ok] - dlr[ok]))), n_rate=int(ok.sum())))
    save("exp1", dict(n=E1_N, reps=E1_REPS, tol=1e-10, rows=out))


# ======================================================================
# Experiment 2. Starting points: four well separated components.
# 0.25 each, means 0, 4, 8, 12, sd 1, n = 1000.
# ======================================================================
E2_MU, E2_N, E2_REPS, E2_STARTS = [0, 4, 8, 12], 1000, 500, 10


def _ok(fit, ratio=1e-3):
    """A usable fit: no variance has collapsed (min/max variance >= ratio)."""
    return np.all(np.isfinite(fit["v"])) and fit["v"].min() >= ratio * fit["v"].max()


def _e2(rng):
    x, _ = sim.sample(E2_N, [0.25] * 4, E2_MU, [1] * 4, rng)
    starts = [sim.random_start(x, 4, rng) for _ in range(E2_STARTS)]
    rand = [sim.run_em(x, *s, tol=1e-9) for s in starts]
    kpp = sim.run_em(x, *sim.kmeanspp_start(x, 4, rng), tol=1e-9)
    truth = sim.run_em(x, np.full(4, .25), np.array(E2_MU, float), np.ones(4), tol=1e-9)
    usable = lambda f: f["converged"] and _ok(f)
    best = max(f["ll"] for f in rand + [kpp, truth] if usable(f))   # truth start is always usable here
    hit = [bool(usable(f) and f["ll"] >= best - 1e-2) for f in rand]
    best_of = [any(hit[:m]) for m in range(1, E2_STARTS + 1)]      # best usable of the first m starts
    gaps = [best - f["ll"] for f in rand if usable(f)]
    # every miss: is the stopping point a saddle (spectral radius of the EM
    # Jacobian > 1), and does EM reach the best fit if run with tol = 1e-15?
    misses = []
    for s, f, h in zip(starts, rand, hit):
        if h or not usable(f):
            continue
        rho = sim.dlr_rate(x, f["w"], f["mu"], f["v"])
        g = sim.run_em(x, *s, tol=1e-15, max_iter=400_000)
        misses.append(dict(rho=rho, iters=f["n_iter"], iters_long=g["n_iter"], long_conv=g["converged"],
                           reached=bool(g["ll"] >= best - 1e-2), gap=best - f["ll"]))
    return dict(rand_hit=hit, kpp_hit=bool(usable(kpp) and kpp["ll"] >= best - 1e-2), best_of=best_of,
                gap_when_missed=[g for g in gaps if g > 1e-2], unusable=sum(not usable(f) for f in rand),
                misses=misses)


def exp2():
    res = pmap(_e2, seeds(2, 0, E2_REPS))
    per_data = np.array([np.mean(z["rand_hit"]) for z in res])
    single = per_data.mean()
    kpp = np.mean([z["kpp_hit"] for z in res])
    best_of = np.mean([z["best_of"] for z in res], axis=0)
    gaps = [g for z in res for g in z["gap_when_missed"]]
    ms = [m for z in res for m in z["misses"]]
    save("exp2", dict(n=E2_N, reps=E2_REPS, starts=E2_STARTS, means=E2_MU,
                      p_single_random=float(single), p_single_random_se=float(per_data.std(ddof=1) / np.sqrt(E2_REPS)),
                      p_kmeanspp=float(kpp), p_kmeanspp_se=mc_se(kpp, E2_REPS),
                      p_best_of_m=[float(p) for p in best_of],
                      p_best_of_m_se=[mc_se(float(p), E2_REPS) for p in best_of],
                      unusable_random_fits=int(sum(z["unusable"] for z in res)),
                      gap_when_missed_q=q(gaps) if gaps else None,
                      n_misses=len(ms), misses_saddle=sum(m["rho"] > 1 for m in ms),
                      misses_reached_with_tol_1e15=sum(m["reached"] for m in ms),
                      misses_rho_q=q([m["rho"] for m in ms], (0, 50, 100)) if ms else None,
                      misses_iters_q=q([m["iters"] for m in ms]) if ms else None,
                      misses_iters_long_q=q([m["iters_long"] for m in ms]) if ms else None,
                      note="hit = log-likelihood within 0.01 of the best fit found for that data set"))


# ======================================================================
# Experiment 3. Collapse sigma -> 0 without protection (reg = 0).
# Data N(0,1), fit K = 3 from one random start.
# ======================================================================
E3_NS, E3_REPS = [10, 20, 50, 100, 200, 500], 500


def _e3(task):
    n, rng = task
    x = rng.normal(size=n)
    with np.errstate(all="ignore"):
        f = sim.run_em(x, *sim.random_start(x, 3, rng), reg=0.0, tol=1e-9, max_iter=5000)
    v = f["v"]
    if not (np.all(np.isfinite(v)) and np.isfinite(f["ll"])):
        return "numerical"            # a variance hit exactly 0: log-likelihood = +inf / nan
    if v.min() < 1e-8:
        return "tiny"                 # variance below 1e-8 at the end
    return "ok" if f["converged"] else "cap"


def exp3():
    tasks = [(n, g) for i, n in enumerate(E3_NS) for g in seeds(3, i, E3_REPS)]
    res = pmap(_e3, tasks)
    rows = []
    for n in E3_NS:
        r = [c for (m, _), c in zip(tasks, res) if m == n]
        p = float(np.mean([c in ("numerical", "tiny") for c in r]))
        rows.append(dict(n=n, p_collapse=p, se=mc_se(p, E3_REPS), numerical=r.count("numerical"),
                         tiny=r.count("tiny"), cap=r.count("cap"), ok=r.count("ok")))
    save("exp3", dict(k=3, reps=E3_REPS, rows=rows))


# ======================================================================
# Experiment 4. Overfitted component: symmetric model (11).
# Data N(0,1) (theta* = 0) versus 0.5 N(-1,1) + 0.5 N(1,1) (theta* = 1).
# ======================================================================
E4_NS = [100, 316, 1000, 3162, 10_000, 31_623, 100_000]
E4_REPS, E4_REPS_ITER = 500, 200


def _mle_sym(x):
    """MLE of (11): the positive root of h(t) = mean(x tanh(t x))/t - 1, or 0.

    h decreases on t > 0 from h(0+) = mean(x^2) - 1, and h(mean|x|) <= 0, so
    there is a positive root iff mean(x^2) > 1, and it lies in (0, mean|x|].
    """
    m2 = np.mean(x ** 2)
    if m2 <= 1:
        return 0.0
    h = lambda t: np.mean(x * np.tanh(t * x)) / t - 1.0
    hi = np.mean(np.abs(x))
    lo = 1e-6 * hi
    if h(lo) <= 0:                  # root below lo: use the small-t expansion
        return float(np.sqrt(max(3 * (m2 - 1) / np.mean(x ** 4), 0.0)))
    return optimize.brentq(h, lo, hi, xtol=1e-14)


def _iters_to(x, target, theta0=1.0, max_iter=200_000):
    """EM steps (11) from theta0 until |theta - theta_hat| <= 0.1 theta_hat;
    None if the cap is reached (reported separately)."""
    t = theta0
    if abs(t - target) <= 0.1 * target:
        return 0
    for it in range(1, max_iter + 1):
        t = np.mean(x * np.tanh(t * x))
        if abs(t - target) <= 0.1 * target:
            return it
    return None


def _e4(task):
    n, i, rng = task
    x0 = rng.normal(size=n)
    x1 = rng.normal(size=n) + rng.choice([-1.0, 1.0], size=n)
    t0, t1 = _mle_sym(x0), _mle_sym(x1)
    it = _iters_to(x0, t0) if (i < E4_REPS_ITER and t0 > 0) else "skip"
    return dict(err_over=t0, err_well=abs(t1 - 1.0), iters=it)


def exp4():
    tasks = [(n, i, g) for j, n in enumerate(E4_NS) for i, g in enumerate(seeds(4, j, E4_REPS))]
    res = pmap(_e4, tasks)
    rows = []
    for n in E4_NS:
        r = [z for (m, _, _), z in zip(tasks, res) if m == n]
        eo, ew = np.array([z["err_over"] for z in r]), np.array([z["err_well"] for z in r])
        its = [z["iters"] for z in r if z["iters"] not in ("skip", None)]
        caps = sum(z["iters"] is None for z in r)
        rows.append(dict(n=n, mean_err_over=float(eo.mean()), se_over=float(eo.std(ddof=1) / np.sqrt(len(eo))),
                         p_zero=float(np.mean(eo == 0)), mean_err_well=float(ew.mean()),
                         se_well=float(ew.std(ddof=1) / np.sqrt(len(ew))), iters_q=q(its) if its else None,
                         n_iter_runs=len(its), iter_caps=caps))
    ln = np.log([r["n"] for r in rows])
    slope_over = float(np.polyfit(ln, np.log([r["mean_err_over"] for r in rows]), 1)[0])
    slope_well = float(np.polyfit(ln, np.log([r["mean_err_well"] for r in rows]), 1)[0])
    slope_iter = float(np.polyfit(ln, np.log([r["iters_q"][1] for r in rows]), 1)[0])
    save("exp4", dict(reps=E4_REPS, reps_iter=E4_REPS_ITER, rows=rows, slope_over=slope_over,
                      slope_well=slope_well, slope_iters=slope_iter,
                      note="iterations: first 200 data sets per n with theta_hat > 0, from theta0 = 1, until within 10% of theta_hat"))


# ======================================================================
# Experiment 5. One skewed or heavy-tailed group: how many components do
# BIC and ICL choose? K = 1..4, best of 5 starts, collapsed fits discarded.
# ======================================================================
E5_DISTS = {
    "normal": lambda n, g: g.normal(size=n),
    "t5": lambda n, g: stats.t.rvs(5, size=n, random_state=g),
    "skewnormal": lambda n, g: stats.skewnorm.rvs(5, size=n, random_state=g),
    "lognormal": lambda n, g: g.lognormal(0.0, 0.5, size=n),
}
E5_NS, E5_REPS, E5_KMAX, E5_STARTS = [200, 1000, 5000], 100, 4, 5
E5_MAX_ITER = 5000   # an extra component makes EM creep (section 6.2); the cap bounds the run time.
                     # A capped fit is kept: its log-likelihood is already close to the limit.


def _fit_k(x, k, rng):
    if k == 1:
        return dict(w=np.ones(1), mu=np.array([x.mean()]), v=np.array([x.var()]),
                    ll=sim.loglik(x, np.ones(1), np.array([x.mean()]), np.array([x.var()])), converged=True)
    fits = [sim.run_em(x, *sim.kmeanspp_start(x, k, rng), tol=1e-9, max_iter=E5_MAX_ITER)]
    fits += [sim.run_em(x, *sim.random_start(x, k, rng), tol=1e-9, max_iter=E5_MAX_ITER) for _ in range(E5_STARTS - 1)]
    fits = [f for f in fits if np.isfinite(f["ll"]) and _ok(f)]
    return max(fits, key=lambda f: f["ll"]) if fits else None


def _e5(task):
    name, n, rng = task
    x = E5_DISTS[name](n, rng)
    bic, icl, missing, capped = [], [], [], []
    for k in range(1, E5_KMAX + 1):
        f = _fit_k(x, k, rng)
        if f is None:
            bic.append(np.inf); icl.append(np.inf); missing.append(k); continue
        if not f["converged"]:
            capped.append(k)
        p = 3 * k - 1
        b = -2 * f["ll"] + p * np.log(n)
        r, _ = sim.e_step(x, f["w"], f["mu"], f["v"])
        ent = -np.sum(r * np.log(np.clip(r, 1e-300, None)))
        bic.append(b); icl.append(b + 2 * ent)
    return int(np.argmin(bic)) + 1, int(np.argmin(icl)) + 1, missing, capped


def exp5():
    tasks = [(d, n, g) for i, d in enumerate(E5_DISTS) for j, n in enumerate(E5_NS) for g in seeds(5, 10 * i + j, E5_REPS)]
    res = pmap(_e5, tasks, progress="experiment 5")
    rows = []
    for d in E5_DISTS:
        for n in E5_NS:
            r = [z for (dd, m, _), z in zip(tasks, res) if dd == d and m == n]
            kb, ki = np.array([z[0] for z in r]), np.array([z[1] for z in r])
            rows.append(dict(dist=d, n=n, bic_k=[float(np.mean(kb == k)) for k in range(1, E5_KMAX + 1)],
                             icl_k=[float(np.mean(ki == k)) for k in range(1, E5_KMAX + 1)],
                             no_usable_fit=[sum(k in z[2] for z in r) for k in range(1, E5_KMAX + 1)],
                             best_fit_capped=[sum(k in z[3] for z in r) for k in range(1, E5_KMAX + 1)]))
    save("exp5", dict(reps=E5_REPS, kmax=E5_KMAX, starts=E5_STARTS, max_iter=E5_MAX_ITER, rows=rows))


# ======================================================================
# Experiment 6. Confidence intervals.
# (a) right model 0.4 N(-1.5,1) + 0.6 N(1.5,1): Wald interval for mu_1 from
#     the observed information vs percentile bootstrap (B = 199).
# (b) wrong model: t5 data, one normal; interval for the variance (target
#     5/3): ordinary vs sandwich standard error.
# ======================================================================
E6_NS, E6_REPS, E6_B = [200, 1000], 500, 199
E6_W, E6_MU = [0.4, 0.6], [-1.5, 1.5]


def _obs_info_se_mu1(x, w, mu, v, h=1e-4):
    """SE of mu_1 from the numerical Hessian of l in (w1, mu1, mu2, v1, v2)."""
    f0 = np.array([w[0], mu[0], mu[1], v[0], v[1]])

    def ll(f):
        return sim.loglik(x, np.array([f[0], 1 - f[0]]), f[1:3], f[3:5])

    H = np.empty((5, 5))
    for i in range(5):
        for j in range(5):
            ei, ej = np.eye(5)[i] * h, np.eye(5)[j] * h
            H[i, j] = (ll(f0 + ei + ej) - ll(f0 + ei - ej) - ll(f0 - ei + ej) + ll(f0 - ei - ej)) / (4 * h * h)
    if not np.all(np.isfinite(H)) or np.any(np.linalg.eigvalsh(-(H + H.T) / 2) <= 0):
        return float("nan")             # information not positive definite: no Wald interval
    return float(np.sqrt(np.linalg.inv(-H)[1, 1]))


def _e6a(task):
    n, rng = task
    x, _ = sim.sample(n, E6_W, E6_MU, [1, 1], rng)
    f = sim.run_em(x, *sim.kmeanspp_start(x, 2, rng), tol=1e-11)
    if not (f["converged"] and _ok(f)):
        return None
    w, mu, v = sim.align(f["w"], f["mu"], f["v"])
    se = _obs_info_se_mu1(x, w, mu, v)
    boot = []
    for _ in range(E6_B):
        xb = rng.choice(x, size=n, replace=True)
        g = sim.run_em(xb, w, mu, v, tol=1e-9)
        if g["converged"] and _ok(g):
            boot.append(sim.align(g["w"], g["mu"], g["v"])[1][0])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return dict(wald=None if np.isnan(se) else bool(abs(mu[0] - E6_MU[0]) <= 1.96 * se),
                boot=bool(lo <= E6_MU[0] <= hi), se=se, err=float(mu[0] - E6_MU[0]),
                wald_len=float(2 * 1.96 * se), boot_len=float(hi - lo), n_boot=len(boot))


def _e6b(task):
    n, rng = task
    x = stats.t.rvs(5, size=n, random_state=rng)
    s2 = x.var()
    m4 = np.mean((x - x.mean()) ** 4)
    se_ord, se_sand = np.sqrt(2 * s2 ** 2 / n), np.sqrt((m4 - s2 ** 2) / n)
    target = 5 / 3
    return bool(abs(s2 - target) <= 1.96 * se_ord), bool(abs(s2 - target) <= 1.96 * se_sand)


def exp6():
    ta = [(n, g) for i, n in enumerate(E6_NS) for g in seeds(6, i, E6_REPS)]
    ra = pmap(_e6a, ta)
    tb_reps = 5000
    tb = [(n, g) for i, n in enumerate([200, 2000, 20_000]) for g in seeds(6, 10 + i, tb_reps)]
    rb = pmap(_e6b, tb)
    rows_a = []
    for n in E6_NS:
        allr = [z for (m, _), z in zip(ta, ra) if m == n]
        r = [z for z in allr if z is not None]
        rw = [z for z in r if z["wald"] is not None]
        pw, pb = np.mean([z["wald"] for z in rw]), np.mean([z["boot"] for z in r])
        rows_a.append(dict(n=n, runs=len(allr), bad_fit=len(allr) - len(r), no_wald=len(r) - len(rw),
                           cover_wald=float(pw), se_wald=mc_se(float(pw), len(rw)),
                           cover_boot=float(pb), se_boot=mc_se(float(pb), len(r)),
                           mean_se=float(np.mean([z["se"] for z in rw])), sd_err=float(np.std([z["err"] for z in r], ddof=1)),
                           wald_len=float(np.mean([z["wald_len"] for z in rw])), boot_len=float(np.mean([z["boot_len"] for z in r])),
                           min_boot=int(min(z["n_boot"] for z in r))))
    rows_b = []
    for n in [200, 2000, 20_000]:
        r = [z for (m, _), z in zip(tb, rb) if m == n]
        po, ps = np.mean([z[0] for z in r]), np.mean([z[1] for z in r])
        rows_b.append(dict(n=n, cover_ordinary=float(po), se_ordinary=mc_se(float(po), len(r)),
                           cover_sandwich=float(ps), se_sandwich=mc_se(float(ps), len(r))))
    save("exp6", dict(reps_a=E6_REPS, B=E6_B, rows_a=rows_a, reps_b=tb_reps, rows_b=rows_b,
                      asymptotic_ordinary=float(2 * stats.norm.cdf(0.98) - 1)))


# ======================================================================
# Experiment 7. Censored exponential data: measured EM rate vs (n - r)/n.
# theta = 1, n = 100, fixed censoring time c with P(X > c) = p.
# ======================================================================
E7_PS, E7_N, E7_REPS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9], 100, 500


def _e7(task):
    p, rng = task
    c = np.log(1 / p)
    x = rng.exponential(1.0, size=E7_N)
    cens = x > c
    r = int((~cens).sum())
    if r == 0:
        return None
    S = x[~cens].sum() + c * cens.sum()
    th_hat = S / r
    th0 = 0.5 * th_hat
    th1 = (S + (E7_N - r) * th0) / E7_N
    meas = abs(th1 - th_hat) / abs(th0 - th_hat)       # first error ratio
    lam = (E7_N - r) / E7_N
    iters = int(np.ceil(np.round(np.log(1e-8) / np.log(lam), 9))) if lam > 0 else 1
    return dict(meas=float(meas), lam=lam, frac=float(cens.mean()), iters_1e8=iters)


def exp7():
    tasks = [(p, g) for i, p in enumerate(E7_PS) for g in seeds(7, i, E7_REPS)]
    res = pmap(_e7, tasks)
    rows = []
    for p in E7_PS:
        allr = [z for (pp, _), z in zip(tasks, res) if pp == p]
        r = [z for z in allr if z is not None]
        rows.append(dict(p=p, all_censored=len(allr) - len(r), meas_mean=float(np.mean([z["meas"] for z in r])),
                         lam_mean=float(np.mean([z["lam"] for z in r])),
                         max_absdiff=float(np.max([abs(z["meas"] - z["lam"]) for z in r])),
                         iters_q=q([z["iters_1e8"] for z in r])))
    save("exp7", dict(n=E7_N, reps=E7_REPS, rows=rows))


# ======================================================================
# Check. Our EM vs scikit-learn GaussianMixture from the same start.
# ======================================================================
def _e8(task):
    D, rng = task
    from sklearn.mixture import GaussianMixture
    x, _ = sim.sample(1000, [0.5, 0.5], [-D / 2, D / 2], [1, 1], rng)
    w0, mu0, v0 = sim.kmeanspp_start(x, 2, rng)
    tol = 1e-10                            # the same rule: gain in mean log-likelihood <= tol
    t = time.perf_counter()
    a = sim.run_em(x, w0, mu0, v0, per_obs_tol=tol)
    ta = time.perf_counter() - t
    gm = GaussianMixture(2, covariance_type="full", tol=tol, reg_covar=1e-6, max_iter=50_000,
                         weights_init=w0, means_init=mu0[:, None], precisions_init=(1 / v0)[:, None, None])
    t = time.perf_counter()
    gm.fit(x[:, None])
    tb = time.perf_counter() - t
    ll_b = float(gm.score(x[:, None]) * len(x))
    wb, mub, vb = sim.align(gm.weights_, gm.means_[:, 0], gm.covariances_[:, 0, 0])
    wa, mua, va = sim.align(a["w"], a["mu"], a["v"])
    return dict(ll_diff=ll_b - a["ll"], max_param_diff=float(np.max(np.abs(np.r_[wa - wb, mua - mub, va - vb]))),
                it_ours=a["n_iter"], it_sk=int(gm.n_iter_), t_ours=ta, t_sk=tb,
                conv_ours=a["converged"], conv_sk=bool(gm.converged_))


def exp8():
    tasks = [(D, g) for i, D in enumerate([2.0, 3.0, 4.0]) for g in seeds(8, i, 100)]
    res = pmap(_e8, tasks, workers=4)
    rows = []
    for D in [2.0, 3.0, 4.0]:
        r = [z for (d, _), z in zip(tasks, res) if d == D]
        rows.append(dict(delta=D, ll_diff_q=q([z["ll_diff"] for z in r], (0, 50, 100)),
                         max_param_diff_q=q([z["max_param_diff"] for z in r], (50, 100)),
                         it_ours_q=q([z["it_ours"] for z in r]), it_sk_q=q([z["it_sk"] for z in r]),
                         t_ours_med=float(np.median([z["t_ours"] for z in r])),
                         t_sk_med=float(np.median([z["t_sk"] for z in r])),
                         not_conv_ours=sum(not z["conv_ours"] for z in r), not_conv_sk=sum(not z["conv_sk"] for z in r)))
    save("exp8_sklearn", dict(n=1000, reps=100, rows=rows))


ALL = {1: exp1, 2: exp2, 3: exp3, 4: exp4, 5: exp5, 6: exp6, 7: exp7, 8: exp8}

if __name__ == "__main__":
    which = [int(a) for a in sys.argv[1:]] or sorted(ALL)
    for k in which:
        t = time.time()
        ALL[k]()
        print(f"experiment {k}: {time.time() - t:.0f} s", flush=True)
