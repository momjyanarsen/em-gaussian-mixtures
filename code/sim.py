"""Fast one-dimensional EM, SQUAREM and helpers for the simulation study (section 7).

The general d-dimensional code is in em_gmm.py; this file has a vectorised
1-D version of the same formulas (4)-(6), which is much faster in the loops
of the experiments. `check_against_em_gmm()` confirms the two agree.

Parameters are kept as three arrays: weights w (K,), means mu (K,), variances v (K,).
"""
from __future__ import annotations

import numpy as np

LOG_2PI = np.log(2 * np.pi)


# ---------------------------------------------------------------- EM itself
def e_step(x, w, mu, v):
    """Responsibilities (n, K) and log-likelihood, with log-sum-exp."""
    logp = np.log(w) - 0.5 * (LOG_2PI + np.log(v)) - 0.5 * (x[:, None] - mu) ** 2 / v
    m = logp.max(axis=1, keepdims=True)
    lse = m[:, 0] + np.log(np.exp(logp - m).sum(axis=1))
    return np.exp(logp - lse[:, None]), float(lse.sum())


def loglik(x, w, mu, v):
    return e_step(x, w, mu, v)[1]


def m_step(x, r, reg=1e-6):
    """Formulas (6). `reg` is added to every variance (reg=0: no protection)."""
    nk = r.sum(axis=0)
    w = nk / len(x)
    mu = (r * x[:, None]).sum(axis=0) / nk
    v = (r * (x[:, None] - mu) ** 2).sum(axis=0) / nk + reg
    return w, mu, v


def em_map(x, w, mu, v, reg=1e-6):
    """One EM step theta -> M(theta); also returns l(theta) (of the input)."""
    r, ll = e_step(x, w, mu, v)
    return (*m_step(x, r, reg), ll)


def run_em(x, w, mu, v, tol=1e-10, max_iter=50_000, reg=1e-6, keep_path=False, per_obs_tol=None):
    """EM until the gain in log-likelihood of the last update is small.

    Stops when |l(theta_t) - l(theta_{t-1})| <= tol * |l(theta_t)|, or, if
    per_obs_tol is given, when that gain divided by n is <= per_obs_tol (the
    rule scikit-learn uses). Returns dict(w, mu, v, ll, n_iter, converged,
    decreased, path); n_iter counts EM updates; `decreased` flags a drop of the
    likelihood larger than rounding (Theorem 3.1 says it should never happen,
    up to the small `reg`); path (optional) is the list of theta_t.
    """
    w, mu, v = (np.asarray(a, float).copy() for a in (w, mu, v))
    r, ll = e_step(x, w, mu, v)
    path = [pack(w, mu, v)] if keep_path else None
    decreased = False
    for it in range(1, max_iter + 1):
        w, mu, v = m_step(x, r, reg)
        r, ll_new = e_step(x, w, mu, v)
        if keep_path:
            path.append(pack(w, mu, v))
        gain = ll_new - ll
        if not np.isfinite(ll_new):
            return dict(w=w, mu=mu, v=v, ll=ll_new, n_iter=it, converged=False, decreased=decreased, path=path)
        if gain < -1e-9 * abs(ll_new):
            decreased = True
        ll = ll_new
        small = abs(gain) <= (per_obs_tol * len(x) if per_obs_tol is not None else tol * abs(ll_new))
        if small:
            return dict(w=w, mu=mu, v=v, ll=ll, n_iter=it, converged=True, decreased=decreased, path=path)
    return dict(w=w, mu=mu, v=v, ll=ll, n_iter=max_iter, converged=False, decreased=decreased, path=path)


# ------------------------------------------------------------------ SQUAREM
def pack(w, mu, v):
    return np.concatenate([w, mu, v])


def unpack(t, k):
    return t[:k], t[k:2 * k], t[2 * k:]


def _valid(t, k):
    w, _, v = unpack(t, k)
    return bool(np.all(np.isfinite(t)) and np.all(w > 0) and np.all(w < 1) and np.all(v > 0))


def run_squarem(x, w, mu, v, tol=1e-10, max_passes=150_000, reg=1e-6, per_obs_tol=None):
    """SQUAREM, scheme S3 of Varadhan & Roland (2008), with their global safeguard.

    One cycle from theta0: theta1 = M(theta0), theta2 = M(theta1),
    r = theta1 - theta0, u = theta2 - 2 theta1 + theta0, alpha = min(-1, -|r|/|u|),
    theta' = theta0 - 2 alpha r + alpha^2 u, then one stabilising EM step
    theta'' = M(theta'). If theta' or theta'' is not a valid parameter, or
    l(theta'') < l(theta0), alpha is moved halfway to -1 and the cycle is
    retried; alpha = -1 gives theta'' = M(theta2), plain EM. The stopping rule
    is the same as in run_em, applied to the gain of one cycle.
    Cost is counted in E-step passes over the data (each EM map or likelihood
    evaluation is one pass), so it is comparable with EM's one pass per update.
    """
    k = len(w)
    t0 = pack(*(np.asarray(a, float) for a in (w, mu, v)))
    ll0 = loglik(x, *unpack(t0, k))
    passes = 1

    def M(t):
        nonlocal passes
        passes += 1
        return pack(*em_map(x, *unpack(t, k), reg)[:3])

    while passes < max_passes:
        t1 = M(t0)
        t2 = M(t1)
        r, u = t1 - t0, t2 - 2 * t1 + t0
        nr, nu = np.linalg.norm(r), np.linalg.norm(u)
        alpha = -1.0 if nu == 0 else min(-1.0, -nr / nu)
        while True:
            tp = t0 - 2 * alpha * r + alpha ** 2 * u
            if _valid(tp, k):
                t3 = M(tp)
                if _valid(t3, k):
                    ll3 = loglik(x, *unpack(t3, k))
                    passes += 1
                    if np.isfinite(ll3) and ll3 >= ll0:
                        break
            if alpha == -1.0:          # plain EM could not go wrong; guard anyway
                t3 = M(t2)
                ll3 = loglik(x, *unpack(t3, k))
                passes += 1
                break
            alpha = (alpha - 1.0) / 2.0 if alpha < -1.01 else -1.0
        gain = ll3 - ll0
        t0, ll0 = t3, ll3
        small = gain <= (per_obs_tol * len(x) if per_obs_tol is not None else tol * abs(ll3))
        if small:
            w, mu, v = unpack(t0, k)
            return dict(w=w, mu=mu, v=v, ll=ll0, n_passes=passes, converged=True)
    w, mu, v = unpack(t0, k)
    return dict(w=w, mu=mu, v=v, ll=ll0, n_passes=passes, converged=False)


def fixed_point_residual(x, w, mu, v, reg=1e-6):
    """|M(theta) - theta|: how far theta is from being an EM fixed point."""
    return float(np.linalg.norm(pack(*em_map(x, w, mu, v, reg)[:3]) - pack(w, mu, v)))


# -------------------------------------------------- rates (section 4, Thm 4.4)
def em_jacobian(x, w, mu, v, h=1e-6, reg=1e-6):
    """Numerical Jacobian of the EM map at theta, in the free coordinates
    (w_1..w_{K-1}, mu, v). Its largest eigenvalue is the DLR rate."""
    k = len(w)

    def free(w, mu, v):
        return np.concatenate([w[:-1], mu, v])

    def full(f):
        wf = np.append(f[:k - 1], 1 - f[:k - 1].sum())
        return wf, f[k - 1:2 * k - 1], f[2 * k - 1:]

    f0 = free(w, mu, v)
    J = np.empty((len(f0), len(f0)))
    for j in range(len(f0)):
        e = np.zeros_like(f0)
        e[j] = h
        fp = free(*em_map(x, *full(f0 + e), reg)[:3])
        fm = free(*em_map(x, *full(f0 - e), reg)[:3])
        J[:, j] = (fp - fm) / (2 * h)
    return J


def dlr_rate(x, w, mu, v, reg=1e-6, h=None):
    """Spectral radius of the EM Jacobian. The step h defaults to 1e-6 times
    the data's standard deviation, so the result does not depend on units."""
    h = 1e-6 * float(np.std(x)) if h is None else h
    return float(np.max(np.abs(np.linalg.eigvals(em_jacobian(x, w, mu, v, h=h, reg=reg)))))


def measured_rate(path, lo=1e-11, hi=1e-4, min_pairs=3):
    """Median ratio |theta_{t+1}-theta_t| / |theta_t-theta_{t-1}| over the
    consecutive steps that are both in [lo, hi] (the linear phase, above
    rounding noise). NaN if fewer than min_pairs such pairs."""
    steps = np.linalg.norm(np.diff(np.asarray(path), axis=0), axis=1)
    ratios = [steps[t + 1] / steps[t] for t in range(len(steps) - 1)
              if lo <= steps[t] <= hi and lo <= steps[t + 1] <= hi]
    return float(np.median(ratios)) if len(ratios) >= min_pairs else float("nan")


# ------------------------------------------------------------------ helpers
def kmeanspp_start(x, k, rng, iters=10):
    """Start: k-means++ seeds, a few Lloyd rounds, equal weights, pooled variance."""
    c = [x[rng.integers(len(x))]]
    for _ in range(1, k):
        d2 = np.min((x[:, None] - np.array(c)) ** 2, axis=1)
        c.append(x[rng.choice(len(x), p=d2 / d2.sum())])
    c = np.array(c)
    for _ in range(iters):
        lab = np.argmin((x[:, None] - c) ** 2, axis=1)
        c = np.array([x[lab == j].mean() if np.any(lab == j) else c[j] for j in range(k)])
    return np.full(k, 1 / k), np.sort(c), np.full(k, x.var())


def random_start(x, k, rng):
    """Start: k distinct data points as means, equal weights, the sample variance."""
    return np.full(k, 1 / k), np.sort(rng.choice(x, size=k, replace=False)), np.full(k, x.var())


def sample(n, w, mu, sd, rng):
    z = rng.choice(len(w), size=n, p=w)
    return rng.normal(np.asarray(mu)[z], np.asarray(sd)[z]), z


def align(w, mu, v):
    """Fix label switching: order the components by their means."""
    o = np.argsort(mu)
    return w[o], mu[o], v[o]


def check_against_em_gmm(seed=1):
    """Our 1-D code and the general em_gmm.fit_gmm give the same answer."""
    import em_gmm
    rng = np.random.default_rng(seed)
    x, _ = sample(800, [0.4, 0.6], [-1.5, 1.5], [1.0, 0.8], rng)
    w0, mu0, v0 = kmeanspp_start(x, 2, rng)
    a = run_em(x, w0, mu0, v0, tol=1e-12)
    b = em_gmm.fit_gmm(x, k=2, start=(w0, mu0[:, None], v0[:, None, None]), tol=1e-12)
    assert abs(a["ll"] - b.loglik) < 1e-6, (a["ll"], b.loglik)
    assert np.allclose(a["mu"], b.means[:, 0], atol=1e-5)
    return a["ll"], b.loglik


if __name__ == "__main__":
    print("1-D EM matches em_gmm:", check_against_em_gmm())
