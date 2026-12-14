import numpy as np
import matplotlib.pyplot as plt
from i18n import tr


def creer_graphique(A, b, c, solution, objectif, signes, langue="fr"):
    A, b = np.asarray(A, float), np.asarray(b, float)
    signes = [{"≤": "<=", "≥": ">="}.get(s, s) for s in signes]
    tailles = [[abs(bi / a) for a, bi in zip(A[:, j], b) if abs(a) > 1e-9] for j in (0, 1)]
    xmax, ymax = (max([solution[j], 1] + tailles[j]) * 1.25 for j in (0, 1))
    x, y = np.linspace(0, xmax, 500), np.linspace(0, ymax, 500)
    X, Y = np.meshgrid(x, y)
    region = np.ones_like(X, dtype=bool)
    for (a1, a2), bi, s in zip(A, b, signes):
        v = a1 * X + a2 * Y
        if s == "<=":
            region &= v <= bi + 1e-9
        elif s == ">=":
            region &= v >= bi - 1e-9
        else:
            region &= np.abs(v - bi) <= (abs(a1) * xmax + abs(a2) * ymax) / 998 + 1e-9
    fig, ax = plt.subplots(figsize=(9, 6))
    if region.any() and not region.all():
        ax.contourf(X, Y, region.astype(float), levels=[0.5, 1.5], colors=["#7FB3C8"], alpha=0.4)
    for i, ((a1, a2), bi, s) in enumerate(zip(A, b, signes)):
        etiquette = f"C{i+1}: {a1:g}x1 + {a2:g}x2 {s} {bi:g}"
        if abs(a2) > 1e-9:
            ax.plot(x, (bi - a1 * x) / a2, label=etiquette, color=f"C{i % 10}")
        elif abs(a1) > 1e-9:
            ax.axvline(bi / a1, label=etiquette, color=f"C{i % 10}")
    if np.any(np.abs(c) > 1e-9):
        Z = c[0] * X + c[1] * Y
        if Z.min() < objectif < Z.max():
            ax.contour(X, Y, Z, levels=[objectif], colors="black", linestyles="--")
    ax.scatter(*solution, color="#C0392B", s=90, zorder=5,
               label=f"({solution[0]:.2f}, {solution[1]:.2f})")
    ax.set(xlim=(0, xmax), ylim=(0, ymax), xlabel="x1", ylabel="x2")
    ax.set_title(tr("region", langue))
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    return fig
