"""Shared chart style: bone paper, black ink, one burgundy accent."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
PAPER, INK, ACCENT, SOFT = "#f6f4f0", "#14110f", "#6d1326", "#b9b2a8"
plt.rcParams.update({"figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER, "font.size": 12, "axes.edgecolor": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 17, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 16, "text.color": INK})
def save(fig, path): fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)
