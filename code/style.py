"""Matplotlib style shared by all figures, matching the site and the paper."""
import matplotlib as mpl

PAPER = "#FFFFFF"
INK = "#17222B"
MUTED = "#55626C"
RULE = "#C6CFD4"
BAR = "#D3DADE"
C1 = "#2D5DA8"   # component 1, lapis
C2 = "#B23A63"   # component 2, madder


def use():
    mpl.rcParams.update({
        "figure.facecolor": PAPER,
        "axes.facecolor": PAPER,
        "axes.edgecolor": RULE,
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
        "font.family": ["Noto Sans Armenian", "Noto Sans", "DejaVu Sans"],
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titleweight": "semibold",
        "legend.frameon": False,
        "svg.fonttype": "none",
        "mathtext.fontset": "dejavusans",  # log-axis labels and symbols such as θ
        "savefig.bbox": "tight",
        "savefig.dpi": 200,
    })
