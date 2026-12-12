"""Figure 2: EM on one simulated data set, after 0, 1, 5 iterations and at convergence.

Data: n = 500 from 0.4 N(-1.25, 1) + 0.6 N(1.25, 1) (centres 2.5 sigma apart),
the same setting as the live demo on the project site.
Output: paper/figures/fig2-em-iterations.svg
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm

import style
from em_gmm import e_step, fit_gmm, m_step, sample_gmm

style.use()
OUT = Path(__file__).resolve().parents[1] / "paper" / "figures" / "fig2-em-iterations.svg"

rng = np.random.default_rng(7)
x, z = sample_gmm(500, [0.4, 0.6], [[-1.25], [1.25]], [[[1.0]], [[1.0]]], rng)
# a deliberately poor start: both means on the right, wide components
start = (np.array([0.5, 0.5]), np.array([[0.6], [1.2]]), np.array([[[3.0]], [[3.0]]]))

final = fit_gmm(x, k=2, start=start)
stops = [0, 1, 5, final.n_iter]

grid = np.linspace(-5, 5, 600)
fig, axes = plt.subplots(1, 4, figsize=(7.4, 2.0), sharey=True)
w, mu, cov = start
it = 0
for ax, stop in zip(axes, stops):
    while it < stop:
        resp, _ = e_step(x, w, mu, cov)
        w, mu, cov = m_step(x, resp)
        it += 1
    _, ll = e_step(x, w, mu, cov)
    ax.hist(x[:, 0], bins=40, range=(-5, 5), density=True, color=style.BAR, lw=0)
    f1 = w[0] * norm.pdf(grid, mu[0, 0], np.sqrt(cov[0, 0, 0]))
    f2 = w[1] * norm.pdf(grid, mu[1, 0], np.sqrt(cov[1, 0, 0]))
    ax.plot(grid, f1, color=style.C1, lw=1.4)
    ax.plot(grid, f2, color=style.C2, lw=1.4)
    ax.plot(grid, f1 + f2, color=style.INK, lw=1.8)
    ax.set_title(f"t = {stop}" + (" (վերջ)" if stop == final.n_iter else ""))
    ax.text(0.03, 0.92, f"ℓ = {ll:.1f}", transform=ax.transAxes, fontsize=8, color=style.MUTED)
    ax.set_yticks([])
    ax.set_xticks([-4, 0, 4])
    ax.spines["left"].set_visible(False)
fig.tight_layout()
fig.savefig(OUT)
print("wrote", OUT, "| converged in", final.n_iter, "iterations")
print("estimates:", np.round(final.weights, 3), np.round(final.means[:, 0], 3), np.round(final.covs[:, 0, 0], 3))
