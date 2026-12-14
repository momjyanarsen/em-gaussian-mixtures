"""Section 8: four real data sets.

1. Pearson's crabs (data/pearson_crabs.csv): 1000 ratios in 29 bins.
2. Adult heights, NHANES 2017-2020 (data/nhanes_heights.csv): sex hidden.
3. Galaxy velocities (data/galaxies.csv): how many components?
4. Palmer penguins (data/penguins.csv): bill length and depth, species hidden.

Output: results/real/real_data.json and paper/figures/fig5-real-data.svg.
Run: python real_data.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import adjusted_rand_score

import em_gmm
import sim
import style

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "results" / "real"
FIG = ROOT / "paper" / "figures" / "fig5-real-data.svg"
rng = np.random.default_rng(1894)


def best_fit_1d(x, k, starts=20, ratio=1e-3, tol=1e-12, max_iter=200_000):
    """Best of k-means++ and random starts; fits with a collapsed variance
    (min/max variance < ratio) or without convergence are discarded. The
    variance floor added in the M-step is 1e-6 * var(x), so it does not depend
    on the units of x."""
    reg = 1e-6 * x.var()
    if k == 1:
        w, mu, v = np.ones(1), np.array([x.mean()]), np.array([x.var()])
        return dict(w=w, mu=mu, v=v, ll=sim.loglik(x, w, mu, v), n_iter=0, converged=True)
    fits = [sim.run_em(x, *sim.kmeanspp_start(x, k, rng), tol=tol, max_iter=max_iter, reg=reg)]
    fits += [sim.run_em(x, *sim.random_start(x, k, rng), tol=tol, max_iter=max_iter, reg=reg) for _ in range(starts - 1)]
    good = [f for f in fits if f["converged"] and not f["decreased"] and f["v"].min() >= ratio * f["v"].max()]
    if not good:
        raise RuntimeError(f"no usable fit for K = {k}")
    f = max(good, key=lambda f: f["ll"])
    f["resid"] = sim.fixed_point_residual(x, f["w"], f["mu"], f["v"], reg)
    f["w"], f["mu"], f["v"] = sim.align(f["w"], f["mu"], f["v"])
    f["n_good"] = len(good)
    return f


def bic_icl(x, f, k):
    p = 3 * k - 1
    b = -2 * f["ll"] + p * np.log(len(x))
    r, _ = sim.e_step(x, f["w"], f["mu"], f["v"])
    ent = -np.sum(r * np.log(np.clip(r, 1e-300, None)))
    return float(b), float(b + 2 * ent)


def jsonable(f):
    return {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in f.items() if k not in ("path",)}


# ------------------------------------------------------------------ 1. crabs
def crabs():
    d = pd.read_csv(DATA / "pearson_crabs.csv", comment="#")
    x = np.repeat(d["ratio"].values, d["freq"].values)          # bin midpoints
    out = dict(n=len(x))
    fits = {k: best_fit_1d(x, k) for k in (1, 2, 3)}
    for k, f in fits.items():
        out[f"K{k}"] = dict(**jsonable(f), bic_icl=bic_icl(x, f, k))
    f2 = fits[2]
    out["rate_dlr_K2"] = sim.dlr_rate(x, f2["w"], f2["mu"], f2["v"], reg=1e-6 * x.var())
    # EM from a simple start, as one would run it: how many iterations?
    s = sim.kmeanspp_start(x, 2, np.random.default_rng(1))
    run = sim.run_em(x, *s, tol=1e-12, max_iter=200_000, reg=1e-6 * x.var())
    out["iters_from_kmeanspp"] = run["n_iter"]
    out["iters_converged"] = run["converged"]
    # one skewed distribution instead of two groups
    a, loc, sc = stats.skewnorm.fit(x)
    ll_sn = float(stats.skewnorm.logpdf(x, a, loc, sc).sum())
    out["skewnormal"] = dict(a=float(a), loc=float(loc), scale=float(sc), ll=ll_sn, bic=float(-2 * ll_sn + 3 * np.log(len(x))))
    # check with the grouped-data likelihood sum_j n_j log P(bin j), bins of width 0.004
    mid, cnt = d["ratio"].values, d["freq"].values
    lo, hi = mid - 0.002, mid + 0.002
    P2 = sum(f2["w"][j] * (stats.norm.cdf(hi, f2["mu"][j], np.sqrt(f2["v"][j]))
                           - stats.norm.cdf(lo, f2["mu"][j], np.sqrt(f2["v"][j]))) for j in range(2))
    Psn = stats.skewnorm.cdf(hi, a, loc, sc) - stats.skewnorm.cdf(lo, a, loc, sc)
    out["grouped_bic"] = dict(K2=float(-2 * np.sum(cnt * np.log(P2)) + 5 * np.log(len(x))),
                              skewnormal=float(-2 * np.sum(cnt * np.log(Psn)) + 3 * np.log(len(x))))
    return x, fits, (a, loc, sc), out


# ---------------------------------------------------------------- 2. heights
def heights():
    d = pd.read_csv(DATA / "nhanes_heights.csv", comment="#")
    x = d["height_cm"].values
    male = (d["sex"] == "male").values
    truth = dict(p_female=float(1 - male.mean()), mu=[float(x[~male].mean()), float(x[male].mean())],
                 sd=[float(x[~male].std()), float(x[male].std())])
    sd_pooled = np.sqrt(((~male).sum() * x[~male].var() + male.sum() * x[male].var()) / len(x))
    truth["delta_over_sd"] = float((truth["mu"][1] - truth["mu"][0]) / sd_pooled)
    f1, f2 = best_fit_1d(x, 1), best_fit_1d(x, 2)
    r, _ = sim.e_step(x, f2["w"], f2["mu"], f2["v"])
    lab = r.argmax(axis=1)                      # component 2 = taller = "male"
    acc = float(np.mean(lab == male))
    out = dict(n=len(x), truth=truth, K2=jsonable(f2), bic=[bic_icl(x, f1, 1)[0], bic_icl(x, f2, 2)[0]],
               accuracy=acc, accuracy_supervised_plugin=_bayes_acc(x, male, truth),
               rate_dlr=sim.dlr_rate(x, f2["w"], f2["mu"], f2["v"], reg=1e-6 * x.var()))
    return x, male, f2, out


def _bayes_acc(x, male, t):
    """In-sample accuracy of the Gaussian plug-in rule fitted with the sex labels."""
    w = np.array([t["p_female"], 1 - t["p_female"]])
    r, _ = sim.e_step(x, w, np.array(t["mu"]), np.array(t["sd"]) ** 2)
    return float(np.mean(r.argmax(axis=1) == male))


# --------------------------------------------------------------- 3. galaxies
def galaxies():
    v = pd.read_csv(DATA / "galaxies.csv", comment="#")["velocity_kms"].values / 1000.0   # 1000 km/s
    rows, fits = [], {}
    for k in range(1, 7):
        f = best_fit_1d(v, k, starts=50)
        fits[k] = f
        b, i = bic_icl(v, f, k)
        rows.append(dict(k=k, ll=f["ll"], bic=b, icl=i, w=f["w"].tolist(), mu=f["mu"].tolist(),
                         sd=np.sqrt(f["v"]).tolist(), n_good=f.get("n_good", 1)))
    kb = min(rows, key=lambda r: r["bic"])["k"]
    ki = min(rows, key=lambda r: r["icl"])["k"]
    return v, fits, kb, dict(n=len(v), rows=rows, k_bic=kb, k_icl=ki)


# --------------------------------------------------------------- 4. penguins
def penguins():
    d = pd.read_csv(DATA / "penguins.csv", comment="#").dropna(subset=["bill_length_mm", "bill_depth_mm"])
    X = d[["bill_length_mm", "bill_depth_mm"]].values
    species = d["species"].values
    rows, fits = [], {}
    for k in range(1, 7):
        best = None
        for s in range(30):
            init = "kmeans" if s % 2 == 0 else "random"
            try:
                f = em_gmm.fit_gmm(X, k, rng=rng, init=init, tol=1e-10, max_iter=20_000)
            except np.linalg.LinAlgError:
                continue
            eig = np.linalg.eigvalsh(f.covs)
            if not f.converged or eig.min() < 1e-3 * eig.max():
                continue
            if best is None or f.loglik > best.loglik:
                best = f
        if best is None:
            raise RuntimeError(f"no usable fit for K = {k}")
        fits[k] = best
        b = em_gmm.bic(best, len(X))
        ent = -np.sum(best.resp * np.log(np.clip(best.resp, 1e-300, None)))
        ari = float(adjusted_rand_score(species, best.resp.argmax(axis=1)))
        rows.append(dict(k=k, ll=best.loglik, bic=float(b), icl=float(b + 2 * ent), ari=ari))
    kb = min(rows, key=lambda r: r["bic"])["k"]
    ki = min(rows, key=lambda r: r["icl"])["k"]
    km = _kmeans_ari(X, species)
    km_std = _kmeans_ari((X - X.mean(0)) / X.std(0), species)
    return X, species, fits, kb, dict(n=len(X), rows=rows, k_bic=kb, k_icl=ki, ari_kmeans3=km,
                                      ari_kmeans3_standardized=km_std)


def _kmeans_ari(X, species, starts=30):
    best, best_ss = None, np.inf
    for _ in range(starts):
        c = em_gmm._kmeans(X, 3, rng, iters=50)
        lab = np.argmin(((X[:, None] - c[None]) ** 2).sum(-1), axis=1)
        ss = sum(((X[lab == j] - c[j]) ** 2).sum() for j in range(3))
        if ss < best_ss:
            best, best_ss = lab, ss
    return float(adjusted_rand_score(species, best))


# ------------------------------------------------------------------ figure
def figure(cr, he, ga, pe):
    style.use()
    fig, ax = plt.subplots(1, 4, figsize=(10.2, 2.55))
    # (a) crabs
    x, fits, (a, loc, sc), _ = cr
    edges = np.r_[x.min() - 0.002, np.unique(x) + 0.002]
    ax[0].hist(x, bins=np.arange(0.5815, 0.6996, 0.004), density=True, color=style.BAR, edgecolor="white", lw=0.4)
    g = np.linspace(0.575, 0.705, 400)
    f2 = fits[2]
    for j, c in enumerate([style.C1, style.C2]):
        ax[0].plot(g, f2["w"][j] * stats.norm.pdf(g, f2["mu"][j], np.sqrt(f2["v"][j])), color=c, lw=1)
    ax[0].plot(g, sum(f2["w"][j] * stats.norm.pdf(g, f2["mu"][j], np.sqrt(f2["v"][j])) for j in range(2)), color=style.INK, lw=1.4)
    ax[0].plot(g, stats.skewnorm.pdf(g, a, loc, sc), color=style.MUTED, lw=1.1, ls="--")
    ax[0].set_title("Խեցգետիններ")
    ax[0].set_xlabel("ճակատ / մարմին")
    # (b) heights
    x, male, f, _ = he
    ax[1].hist(x, bins=60, density=True, color=style.BAR, edgecolor="white", lw=0.3)
    g = np.linspace(135, 205, 400)
    for j, c in enumerate([style.C2, style.C1]):
        ax[1].plot(g, f["w"][j] * stats.norm.pdf(g, f["mu"][j], np.sqrt(f["v"][j])), color=c, lw=1)
    ax[1].plot(g, sum(f["w"][j] * stats.norm.pdf(g, f["mu"][j], np.sqrt(f["v"][j])) for j in range(2)), color=style.INK, lw=1.4)
    ax[1].set_title("Հասակ")
    ax[1].set_xlabel("սմ")
    # (c) galaxies
    v, fits, kb, _ = ga
    ax[2].hist(v, bins=np.arange(8, 36, 1), density=True, color=style.BAR, edgecolor="white", lw=0.4)
    g = np.linspace(7, 36, 600)
    f = fits[kb]
    ax[2].plot(g, sum(f["w"][j] * stats.norm.pdf(g, f["mu"][j], np.sqrt(f["v"][j])) for j in range(kb)), color=style.INK, lw=1.4)
    ax[2].set_title(f"Գալակտիկաներ, K = {kb}")
    ax[2].set_xlabel("արագություն, 1000 կմ/վ")
    # (d) penguins
    X, species, fits, kb, _ = pe
    f = fits[kb]
    lab = f.resp.argmax(axis=1)
    cols = [style.C1, style.C2, "#C98A1B", "#3E8E6A", style.MUTED, style.INK]
    for j in range(kb):
        ax[3].scatter(X[lab == j, 0], X[lab == j, 1], s=5, color=cols[j], lw=0)
        _ellipse(ax[3], f.means[j], f.covs[j], cols[j])
    ax[3].set_title(f"Պինգվիններ, K = {kb}")
    ax[3].set_xlabel("կտուցի երկարություն, մմ")
    ax[3].set_ylabel("կտուցի խորություն, մմ")
    for a_ in ax[:3]:
        a_.set_yticks([])
    fig.tight_layout(w_pad=1.2)
    FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG)
    print(f"wrote {FIG}")


def _ellipse(ax, m, S, c):
    t = np.linspace(0, 2 * np.pi, 100)
    vals, vecs = np.linalg.eigh(S)
    pts = m[:, None] + vecs @ (2 * np.sqrt(vals)[:, None] * np.vstack([np.cos(t), np.sin(t)]))
    ax.plot(pts[0], pts[1], color=c, lw=0.9)


if __name__ == "__main__":
    cr, he, ga, pe = crabs(), heights(), galaxies(), penguins()
    OUT.mkdir(parents=True, exist_ok=True)
    res = dict(crabs=cr[-1], heights=he[-1], galaxies=ga[-1], penguins=pe[-1])
    (OUT / "real_data.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float)[:6000])
    figure(cr, he, ga, pe)
