"""Figures for the paper.

Loads data/*.json and writes figures/fig*.pdf and .png.

Run from the repository root:
    python src/figures.py
"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

plt.rcParams.update({
    "font.size": 9,
    "font.family": "serif",
    "mathtext.fontset": "cm",
    "axes.linewidth": 0.8,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "figure.dpi": 150,
})

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

COLORS = {
    "topological": "#c0392b",
    "trivial": "#2471a3",
    "uniform": "#7f8c8d",
    "bulk": "#2c3e50",
}


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), bbox_inches="tight")
    plt.close(fig)
    print("wrote figures/" + name)


# ---------------------------------------------------------------- fig 1 model
def fig_model():
    fig, axes = plt.subplots(2, 1, figsize=(7.0, 2.2))
    n_sites = 10
    for ax, (phase, t1, t2, label) in zip(
            axes,
            [("topological", 0.3, 0.7, r"topological phase ($t_1<t_2$)"),
             ("trivial", 0.7, 0.3, r"trivial phase ($t_1>t_2$)")]):
        ax.set_xlim(-1.6, n_sites + 0.4)
        ax.set_ylim(-0.9, 0.9)
        ax.axis("off")
        y = 0.0
        for i in range(n_sites):
            ax.add_patch(Circle((i, y), 0.16, facecolor="white", edgecolor="black", lw=0.9, zorder=3))
        for j in range(1, n_sites):
            t = t1 if j % 2 == 1 else t2
            ax.plot([j - 1, j], [y, y], color="black", lw=0.8 + 2.2 * t, solid_capstyle="round", zorder=2)
            if j in (1, 2):
                ax.text(j - 0.5, y + 0.30, rf"${'t_1' if j == 1 else 't_2'}$", ha="center", fontsize=8)
        # probe
        ax.add_patch(Circle((-1.1, y), 0.18, facecolor="#f39c12", edgecolor="black", lw=0.8, zorder=4))
        ax.plot([-1.1, 0], [y, y], ls="--", color="#f39c12", lw=1.2, zorder=1)
        ax.text(-1.1, y - 0.42, "probe", ha="center", fontsize=8, color="#b9770e")
        ax.text(-0.62, y + 0.18, r"$J_s$", color="#b9770e", fontsize=8)
        ax.text(0.0, y + 0.62, label, fontsize=9)
        ax.text(n_sites + 0.1, y, "chain", va="center", fontsize=8)
    save(fig, "fig1_model")


# ---------------------------------------------------------------- fig 2 LDOS
def fig_ldos():
    d = load("ldos.json")
    om = np.array(d["omega"])
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.5), sharey=True)
    ax = axes[0]
    ax.plot(om, d["topological"]["edge"], color=COLORS["topological"], lw=1.2,
            label=r"topological, edge")
    ax.plot(om, d["trivial"]["edge"], color=COLORS["trivial"], lw=1.2,
            label=r"trivial, edge")
    ax.set_xlabel(r"$\omega$")
    ax.set_ylabel(r"$A_i(\omega)$")
    ax.set_yscale("log")
    ax.set_ylim(1e-3, 40)
    ax.set_xlim(-0.8, 0.8)
    ax.axvline(0.0, color="0.7", lw=0.6, ls=":")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax.set_title(r"(a) edge site $i=1$", fontsize=9)
    ax.text(0.03, 20, "zero mode", fontsize=7.5, color=COLORS["topological"])

    ax = axes[1]
    ax.plot(om, d["topological"]["bulk"], color=COLORS["topological"], lw=1.2,
            label=r"topological, bulk")
    ax.plot(om, d["trivial"]["bulk"], color=COLORS["trivial"], lw=1.2,
            label=r"trivial, bulk")
    ax.set_xlabel(r"$\omega$")
    ax.set_yscale("log")
    ax.set_ylim(1e-3, 40)
    ax.set_xlim(-0.8, 0.8)
    ax.axvline(0.0, color="0.7", lw=0.6, ls=":")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax.set_title(r"(b) bulk site $i=31$", fontsize=9)
    fig.tight_layout()
    save(fig, "fig2_ldos")


# ------------------------------------------------------------- fig 3 dynamics
def fig_dynamics():
    d = load("dynamics.json")
    t = np.array(d["times"])
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    ax.axvspan(d["late_window"][0], d["late_window"][1], color="0.92", zorder=0)
    ax.plot(t, d["topological_edge"]["ds"], color=COLORS["topological"], lw=1.0,
            label=r"edge probe, topological phase")
    ax.plot(t, d["trivial_edge"]["ds"], color=COLORS["trivial"], lw=1.0,
            label=r"edge probe, trivial phase")
    ax = ax  # keep reference; plot both bulk phases explicitly
    ax.plot(t, d["trivial_bulk"]["ds"], color=COLORS["bulk"], lw=0.9, ls=":",
            label=r"bulk probe, trivial")
    ax.plot(t, d["topological_bulk"]["ds"], color=COLORS["bulk"], lw=0.9, ls="--",
            label=r"bulk probe, topological")
    ax.set_xlabel(r"$t$")
    ax.set_ylabel(r"$\Delta S_{\mathcal{P}}(t)$")
    ax.set_xlim(0, t[-1])
    ax.set_ylim(0, 0.72)
    ax.legend(frameon=False, fontsize=8, loc="center right")
    ax.text(np.mean(d["late_window"]), 0.70, "late-time window", ha="center", fontsize=7, color="0.4")
    axins = ax.inset_axes([0.10, 0.52, 0.30, 0.42])
    for k, c, ls in [("topological_edge", COLORS["topological"], "-"),
                     ("trivial_edge", COLORS["trivial"], "-"),
                     ("topological_bulk", COLORS["bulk"], "--")]:
        axins.plot(t, d[k]["ds"], color=c, lw=0.9, ls=ls)
    axins.set_xlim(0, 40)
    axins.set_ylim(0, 0.72)
    axins.set_xticks([0, 20, 40])
    axins.set_yticks([0, 0.5])
    axins.tick_params(labelsize=6.5)
    axins.set_title(r"early times", fontsize=7)
    fig.tight_layout()
    save(fig, "fig3_dynamics")


# ---------------------------------------------------------- fig 4 robustness
def fig_robustness():
    pj = load("stats_js.json")
    fs = load("finite_size.json")
    Js = np.array(pj["Js_list"])
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.0))

    # (a) min Delta S vs Js
    ax = axes[0, 0]
    ax.plot(Js, pj["topological_edge"]["min"], "o-", color=COLORS["topological"],
            ms=4, lw=1.0, label="edge, topological")
    ax.plot(Js, pj["trivial_edge"]["min"], "s-", color=COLORS["trivial"],
            ms=4, lw=1.0, label="edge, trivial")
    ax.plot(Js, pj["topological_bulk"]["min"], "^-", color=COLORS["bulk"],
            ms=4, lw=1.0, label="bulk")
    ax.set_xlabel(r"$J_s$")
    ax.set_ylabel(r"$\Delta S_{\mathcal{P}}^{\min}$")
    ax.set_ylim(-0.03, 0.75)
    ax.axhline(0.0, color="0.8", lw=0.6)
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("(a)", fontsize=9)

    # (b) restoration fraction vs Js
    ax = axes[0, 1]
    ax.plot(Js, pj["topological_edge"]["frac_low"], "o-", color=COLORS["topological"], ms=4, lw=1.0)
    ax.plot(Js, pj["trivial_edge"]["frac_low"], "s-", color=COLORS["trivial"], ms=4, lw=1.0)
    ax.plot(Js, pj["topological_bulk"]["frac_low"], "^-", color=COLORS["bulk"], ms=4, lw=1.0)
    ax.set_xlabel(r"$J_s$")
    ax.set_ylabel(r"fraction of time with $\Delta S_{\mathcal{P}}<0.1$")
    ax.set_ylim(-0.03, 1.0)
    ax.set_title("(b)", fontsize=9)

    # (c) min Delta S vs L
    ax = axes[1, 0]
    Ls = np.array(fs["Ls"])
    ax.plot(Ls, fs["topological_edge"]["min"], "o-", color=COLORS["topological"], ms=5, lw=1.0,
            label="edge, topological")
    ax.plot(Ls, fs["trivial_edge"]["min"], "s-", color=COLORS["trivial"], ms=4, lw=1.0,
            label="edge, trivial")
    ax.plot(Ls, fs["topological_bulk"]["min"], "^-", color=COLORS["bulk"], ms=4, lw=1.0,
            label="bulk")
    ax.set_xlabel(r"$L$")
    ax.set_ylabel(r"$\Delta S_{\mathcal{P}}^{\min}$")
    ax.set_ylim(-0.03, 0.75)
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("(c)", fontsize=9)

    # (d) oscillation frequency vs Js
    ax = axes[1, 1]
    om = np.array([pj["omega_topological_edge"][str(x)] for x in Js])
    slope = pj["omega_expected_slope"]
    ax.plot(Js, om, "o", color=COLORS["topological"], ms=5, label="edge, topological")
    ax.plot(Js, slope * Js, "-", color="0.4", lw=0.9, label=r"$2\sqrt{w_0}\,J_s$")
    ax.set_xlabel(r"$J_s$")
    ax.set_ylabel(r"dominant $\omega$")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("(d)", fontsize=9)
    ax.set_xlim(0, 0.52)
    ax.set_ylim(0, 0.9)

    fig.tight_layout()
    save(fig, "fig4_robustness")


if __name__ == "__main__":
    fig_model()
    fig_ldos()
    fig_dynamics()
    fig_robustness()
