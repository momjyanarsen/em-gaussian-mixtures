"""Figure 1: a 50/50 mixture of N(-d/2, 1) and N(d/2, 1) for d = 1, 2, 3.

For equal weights and equal variances the mixture has two modes exactly when
d > 2 sigma. At d = 2 the density is flat at the centre; below it, one mode.
Output: paper/figures/fig1-bimodality.svg
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm

import style

style.use()
OUT = Path(__file__).resolve().parents[1] / "paper" / "figures" / "fig1-bimodality.svg"

x = np.linspace(-5, 5, 801)
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.2), sharey=True)
for ax, d in zip(axes, [1.0, 2.0, 3.0]):
    f1 = 0.5 * norm.pdf(x, -d / 2, 1)
    f2 = 0.5 * norm.pdf(x, d / 2, 1)
    ax.fill_between(x, f1, color=style.C1, alpha=0.15, lw=0)
    ax.fill_between(x, f2, color=style.C2, alpha=0.15, lw=0)
    ax.plot(x, f1, color=style.C1, lw=1.4)
    ax.plot(x, f2, color=style.C2, lw=1.4)
    ax.plot(x, f1 + f2, color=style.INK, lw=2)
    ax.set_title(f"Δ = {d:g}σ")
    ax.set_xticks([-4, -2, 0, 2, 4])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
axes[0].text(-4.8, 0.33, "մեկ գագաթ", color=style.MUTED, fontsize=9)
axes[2].text(-4.8, 0.33, "երկու գագաթ", color=style.MUTED, fontsize=9)
fig.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT)
print("wrote", OUT)

# numeric check of the d > 2 sigma rule: count local maxima of the mixture
for d in [1.0, 1.9, 2.0, 2.1, 3.0]:
    f = 0.5 * norm.pdf(x, -d / 2, 1) + 0.5 * norm.pdf(x, d / 2, 1)
    peaks = np.sum((f[1:-1] > f[:-2]) & (f[1:-1] > f[2:]))
    print(f"d = {d}: {peaks} mode(s)")
