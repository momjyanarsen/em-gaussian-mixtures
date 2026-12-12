"""Figure 3: the light-bulb example of section 4.2.

Ten bulbs are tested for 1000 hours. Six fail (at known times), four are
still working when the test stops: their lifetimes are censored at 1000.
Left: the data. Right: the EM error |theta_t - theta_hat| on a log scale;
it falls by exactly the censored fraction (n - r)/n = 0.4 at every step.
Output: paper/figures/fig3-censored.svg
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import style

style.use()
OUT = Path(__file__).resolve().parents[1] / "paper" / "figures" / "fig3-censored.svg"

C = 1000.0
failed = np.array([120, 340, 410, 560, 780, 930], float)
n_cens = 4
n, r = len(failed) + n_cens, len(failed)
S = failed.sum() + n_cens * C            # total time on test
theta_hat = S / r                        # MLE

# EM: theta <- (S + (n - r) theta) / n
theta = [500.0]
for _ in range(14):
    theta.append((S + (n - r) * theta[-1]) / n)
theta = np.array(theta)
err = np.abs(theta - theta_hat)
ratios = err[1:] / err[:-1]
assert np.allclose(ratios, (n - r) / n), ratios

fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 2.5), gridspec_kw={"width_ratios": [1.15, 1]})

# (a) the data: one line per bulb
order = [930, None, 120, 560, None, 340, 780, None, 410, None]
for y, t in enumerate(order):
    yy = len(order) - y
    if t is None:
        a.plot([0, C], [yy, yy], color=style.C2, lw=2)
        a.annotate("", xy=(C + 130, yy), xytext=(C - 5, yy),
                   arrowprops=dict(arrowstyle="-|>", color=style.C2, lw=1.4, ls=(0, (2, 2))))
    else:
        a.plot([0, t], [yy, yy], color=style.C1, lw=2)
        a.plot(t, yy, "o", color=style.C1, ms=5)
a.axvline(C, color=style.MUTED, lw=1, ls="--")
a.text(C + 15, 9.45, "փորձի\nավարտ", color=style.MUTED, fontsize=8.5, va="bottom")
a.set_xlim(0, 1250)
a.set_ylim(0.2, 12.4)
a.set_yticks([])
a.spines["left"].set_visible(False)
a.set_xlabel("ժամ")
a.set_title("10 լամպ, 1000 ժամ")
a.text(0, 11.6, "● այրվել է", color=style.C1, fontsize=8.5)
a.text(330, 11.6, "→ դեռ աշխատում է", color=style.C2, fontsize=8.5)

# (b) EM error on a log scale
t = np.arange(len(err))
b.semilogy(t, err, "o", color=style.INK, ms=4)
b.semilogy(t, err[0] * ((n - r) / n) ** t, color=style.MUTED, lw=1, zorder=0)
b.set_xlabel("իտերացիա, t")
b.set_title("Սխալը EM-ի ընթացքում")
b.set_ylabel("սխալ, ժամ")
b.set_yticks([1000, 100, 10, 1, 0.1, 0.01])
b.set_yticklabels(["1000", "100", "10", "1", "0.1", "0.01"])
b.minorticks_off()
b.text(4.2, err[0] * 0.4 ** 3.0, "ամեն քայլում × 0.4", color=style.MUTED, fontsize=8.5)

fig.tight_layout()
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT)
print("wrote", OUT)
print(f"n={n} r={r} S={S:g} theta_hat={theta_hat:g}")
print("first iterates:", np.round(theta[:5], 1))
print("naive: mean of failures", failed.mean(), "| censored as failures", (failed.sum() + n_cens * C) / n)
