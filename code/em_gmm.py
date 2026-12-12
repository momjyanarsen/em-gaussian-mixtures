"""EM for Gaussian mixtures, written from scratch with NumPy.

Works for d-dimensional data with full covariance matrices (d = 1 included).
The code follows the formulas of Section 2 of the paper:

    E-step:  r_ik = pi_k N(x_i | mu_k, Sigma_k) / sum_j pi_j N(x_i | mu_j, Sigma_j)
    M-step:  N_k = sum_i r_ik,  pi_k = N_k / n,  mu_k = sum_i r_ik x_i / N_k,
             Sigma_k = sum_i r_ik (x_i - mu_k)(x_i - mu_k)^T / N_k

Example:
    >>> import numpy as np
    >>> from em_gmm import fit_gmm, sample_gmm
    >>> rng = np.random.default_rng(1)
    >>> x, z = sample_gmm(500, [0.4, 0.6], [[-1.5], [1.5]], [[[1.0]], [[1.0]]], rng)
    >>> res = fit_gmm(x, k=2, rng=rng)
    >>> res.converged
    True
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

LOG_2PI = np.log(2 * np.pi)


@dataclass
class GMMResult:
    weights: np.ndarray          # (k,)
    means: np.ndarray            # (k, d)
    covs: np.ndarray             # (k, d, d)
    loglik: float                # final log-likelihood
    history: list = field(default_factory=list)  # log-likelihood after every iteration
    n_iter: int = 0
    converged: bool = False
    resp: np.ndarray | None = None  # (n, k) responsibilities at the end


def _as_2d(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return x[:, None] if x.ndim == 1 else x


def log_gauss(x: np.ndarray, mean: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Log density of N(mean, cov) at every row of x, via a Cholesky factor."""
    d = x.shape[1]
    chol = np.linalg.cholesky(cov)
    sol = np.linalg.solve(chol, (x - mean).T)          # (d, n)
    maha = np.sum(sol**2, axis=0)
    logdet = 2.0 * np.sum(np.log(np.diag(chol)))
    return -0.5 * (d * LOG_2PI + logdet + maha)


def e_step(x, weights, means, covs):
    """Responsibilities and log-likelihood (log-sum-exp for stability)."""
    k = len(weights)
    logp = np.column_stack([np.log(weights[j]) + log_gauss(x, means[j], covs[j]) for j in range(k)])
    m = logp.max(axis=1, keepdims=True)
    lse = m[:, 0] + np.log(np.exp(logp - m).sum(axis=1))
    resp = np.exp(logp - lse[:, None])
    return resp, float(lse.sum())


def m_step(x, resp, reg=1e-6):
    """Closed-form maximisers of Q. `reg` is added to the diagonal of every
    covariance; set reg=0 to see the sigma -> 0 collapse (Experiment 3)."""
    n, d = x.shape
    nk = resp.sum(axis=0)
    weights = nk / n
    means = (resp.T @ x) / nk[:, None]
    covs = np.empty((len(nk), d, d))
    for j in range(len(nk)):
        diff = x - means[j]
        covs[j] = (resp[:, j, None] * diff).T @ diff / nk[j] + reg * np.eye(d)
    return weights, means, covs


def init_params(x, k, rng, method="random"):
    """Starting values. 'random': k data points as means, the overall
    covariance for every component, equal weights. 'kmeans': a few rounds of
    k-means from k-means++ seeds."""
    n, d = x.shape
    cov = np.cov(x.T).reshape(d, d) + 1e-6 * np.eye(d)
    if method == "random":
        means = x[rng.choice(n, size=k, replace=False)]
    elif method == "kmeans":
        means = _kmeans(x, k, rng)
    else:
        raise ValueError(method)
    return np.full(k, 1.0 / k), means.copy(), np.repeat(cov[None], k, axis=0)


def _kmeans(x, k, rng, iters=20):
    # k-means++ seeding
    centers = [x[rng.integers(len(x))]]
    for _ in range(1, k):
        d2 = np.min([np.sum((x - c) ** 2, axis=1) for c in centers], axis=0)
        centers.append(x[rng.choice(len(x), p=d2 / d2.sum())])
    c = np.array(centers)
    for _ in range(iters):
        lab = np.argmin(((x[:, None, :] - c[None]) ** 2).sum(-1), axis=1)
        c = np.array([x[lab == j].mean(0) if np.any(lab == j) else c[j] for j in range(k)])
    return c


def fit_gmm(x, k=2, rng=None, init="random", start=None, tol=1e-8, max_iter=5000, reg=1e-6):
    """Run EM until the relative gain in log-likelihood is below `tol`.

    `start` = (weights, means, covs) overrides `init`.
    Raises np.linalg.LinAlgError if a covariance collapses (only when reg=0).
    """
    x = _as_2d(x)
    rng = np.random.default_rng() if rng is None else rng
    w, mu, cov = start if start is not None else init_params(x, k, rng, init)
    w, mu, cov = np.asarray(w, float), _as_2d(np.asarray(mu, float)), np.asarray(cov, float).reshape(len(w), x.shape[1], x.shape[1])
    resp, ll = e_step(x, w, mu, cov)
    history = [ll]
    converged = False
    it = 0
    for it in range(1, max_iter + 1):
        w, mu, cov = m_step(x, resp, reg)
        resp, ll_new = e_step(x, w, mu, cov)
        history.append(ll_new)
        if abs(ll_new - ll) <= tol * abs(ll_new):
            ll = ll_new
            converged = True
            break
        ll = ll_new
    return GMMResult(w, mu, cov, ll, history, it, converged, resp)


def fit_best_of(x, k, n_starts, rng, **kw):
    """Several random starts, keep the one with the highest log-likelihood."""
    best = None
    for _ in range(n_starts):
        try:
            r = fit_gmm(x, k, rng=rng, **kw)
        except np.linalg.LinAlgError:
            continue
        if best is None or r.loglik > best.loglik:
            best = r
    return best


def sample_gmm(n, weights, means, covs, rng):
    """Draw n points; returns (x, z) with z the true component labels."""
    weights = np.asarray(weights, float)
    means = _as_2d(np.asarray(means, float))
    covs = np.asarray(covs, float)
    z = rng.choice(len(weights), size=n, p=weights)
    x = np.empty((n, means.shape[1]))
    for j in range(len(weights)):
        idx = z == j
        x[idx] = rng.multivariate_normal(means[j], covs[j], size=idx.sum())
    return x, z


def bic(result: GMMResult, n: int) -> float:
    """BIC = -2 loglik + p log n, with p the number of free parameters."""
    k, d = result.means.shape
    p = (k - 1) + k * d + k * d * (d + 1) / 2
    return -2 * result.loglik + p * np.log(n)


if __name__ == "__main__":
    # Quick self-check: recover a known two-component mixture.
    rng = np.random.default_rng(2026)
    x, z = sample_gmm(2000, [0.4, 0.6], [[-1.5], [1.5]], [[[1.0]], [[0.6]]], rng)
    res = fit_best_of(x, 2, n_starts=5, rng=rng)
    order = np.argsort(res.means[:, 0])
    print("converged:", res.converged, "in", res.n_iter, "iterations")
    print("weights:", np.round(res.weights[order], 3), " true: [0.4 0.6]")
    print("means:  ", np.round(res.means[order, 0], 3), " true: [-1.5  1.5]")
    print("vars:   ", np.round(res.covs[order, 0, 0], 3), " true: [1.0  0.6]")
    print("log-likelihood never decreased:", bool(np.all(np.diff(res.history) >= -1e-9)))
