"""Figure 4 of the paper: six panels from results/sim/*.json (made by experiments.py)."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import style

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results" / "sim"
FIG = ROOT / "paper" / "figures" / "fig4-simulations.svg"
load = lambda k: json.loads((R / f"{k}.json").read_text())


def main():
    style.use()
    fig, ax = plt.subplots(2, 3, figsize=(10.2, 5.4))
    a = ax.ravel()

    # (a) cost: EM iterations vs SQUAREM data passes
    e1 = load("exp1")["rows"]
    D = [r["delta"] for r in e1]
    for key, c, lab in [("em_iter_q", style.C1, "EM"), ("sq_passes_q", style.C2, "SQUAREM")]:
        m = [r[key][1] for r in e1]
        lo = [r[key][1] - r[key][0] for r in e1]
        hi = [r[key][2] - r[key][1] for r in e1]
        a[0].errorbar(D, m, yerr=[lo, hi], color=c, marker="o", ms=3.5, lw=1.2, capsize=2, label=lab)
    a[0].set_yscale("log")
    a[0].set_xlabel("Δ (միջինների հեռավորություն / σ)")
    a[0].set_title("ա) Իտերացիաներ մինչև կանգառ")
    a[0].legend(frameon=False)

    # (b) rate: DLR (Jacobian) vs measured from the path
    for key, c, mk, lab in [("rate_dlr_q", style.INK, "o", "յակոբյանից"), ("rate_meas_q", style.C2, "x", "Քայլերից")]:
        m = [1 - r[key][1] for r in e1]
        a[1].plot(D, m, color=c, marker=mk, ms=4, lw=1 if mk == "o" else 0, label=lab)
    a[1].set_yscale("log")
    a[1].set_xlabel("Δ")
    a[1].set_title("բ) 1 − λ, λ-ն արագությունն է")
    a[1].legend(frameon=False)

    # (c) starting points
    e2 = load("exp2")
    m = np.arange(1, e2["starts"] + 1)
    a[2].plot(m, e2["p_best_of_m"], color=style.C1, marker="o", ms=3.5, lw=1.2, label="m պատահական սկզբնակետ")
    a[2].axhline(e2["p_kmeanspp"], color=style.C2, lw=1, ls="--", label="մեկ k-means++")
    a[2].set_ylim(0.9, 1.005)
    a[2].set_xlabel("m")
    a[2].set_title("գ) Կանգառ լավագույն լուծման վրա")
    a[2].legend(frameon=False, loc="lower right")

    # (d) collapse without the variance floor
    e3 = load("exp3")["rows"]
    n = [r["n"] for r in e3]
    p = np.array([r["p_collapse"] for r in e3])
    se = np.array([r["se"] for r in e3])
    a[3].errorbar(n, p, yerr=1.96 * se, color=style.C2, marker="o", ms=3.5, lw=1.2, capsize=2)
    a[3].set_xscale("log")
    a[3].set_ylim(0, 0.55)
    a[3].set_xlabel("n")
    a[3].set_title("դ) σ → 0, K = 3, տվյալները՝ N(0, 1)")

    # (e) overfitting: error rate in n
    e4 = load("exp4")
    n = np.array([r["n"] for r in e4["rows"]])
    for key, c, lab, sl in [("mean_err_over", style.C2, "θ* = 0 (ավելորդ բաղադրիչ)", e4["slope_over"]),
                            ("mean_err_well", style.C1, "θ* = 1", e4["slope_well"])]:
        y = np.array([r[key] for r in e4["rows"]])
        a[4].plot(n, y, color=c, marker="o", ms=3.5, lw=1.2, label=f"{lab}, թեքություն {sl:.2f}")
    a[4].set_xscale("log")
    a[4].set_yscale("log")
    a[4].set_xlabel("n")
    a[4].set_title("ե) E|θ̂ − θ*|, մոդել (11)")
    a[4].legend(frameon=False, fontsize=7.5)

    # (f) misspecification: BIC picks K >= 2 for one non-normal group
    e5 = load("exp5")
    names = {"normal": "նորմալ", "t5": "t₅", "skewnormal": "շեղ նորմալ", "lognormal": "լոգնորմալ"}
    cols = {"normal": style.MUTED, "t5": style.C1, "skewnormal": "#C98A1B", "lognormal": style.C2}
    for d in names:
        rows = [r for r in e5["rows"] if r["dist"] == d]
        a[5].plot([r["n"] for r in rows], [1 - r["bic_k"][0] for r in rows], color=cols[d], marker="o", ms=3.5,
                  lw=1.2, label=names[d])
    a[5].set_xscale("log")
    a[5].set_ylim(-0.03, 1.03)
    a[5].set_xlabel("n")
    a[5].set_title("զ) BIC-ն ընտրում է K ≥ 2")
    a[5].legend(frameon=False, fontsize=7.5)

    fig.tight_layout(h_pad=1.6, w_pad=1.4)
    FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG)
    print(f"wrote {FIG}")


if __name__ == "__main__":
    main()
