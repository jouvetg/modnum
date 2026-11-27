"""Figures de la séance 9 (fond noir, SVG éditables).

Usage (depuis la racine) : python3 09_cours/fig/figures_s9.py
Écrit les SVG listés dans DEST, dans 09_cours/fig et les dossiers fig voisins.
"""

import os
import sys

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, FancyBboxPatch, Circle
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'utils'))
from style_figures import *  # noqa: E402,F401,F403

DOSSIER = os.path.dirname(os.path.abspath(__file__))

# figure -> fichiers SVG écrits (chemins relatifs à ce dossier)
DEST = {
    '9.2_theta': ['theta_s9.svg'],
    '9.9_vitesses_ex9': ['vitesses_ex9_s9.svg'],
    '9.4_matrices_booleens': ['matrices_booleens_s9.svg'],
    '9.7_masque_source': ['masque_zone_s9.svg'],
}

POS = ORANGE   # V > 0
NEG = BLEU     # V < 0
FOND_POS = "#4a3517"
POLLUANT = LinearSegmentedColormap.from_list("polluant", ["#000000", "#5a2d0c", ORANGE,
                                                          "#fff1d6"])
VITESSE = LinearSegmentedColormap.from_list("vitesse", ["#0b0b0b", BLEU_FOND, BLEU,
                                                        "#e8f6ff"])


def fleche(ax, p0, p1, color=BLANC, lw=1.6, ms=14, style="-|>", rad=0.0, **kw):
    a = FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms, lw=lw, color=color,
                        connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0, **kw)
    ax.add_patch(a)
    return a


def axes_vides(figsize, xlim, ylim):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax


def code(ax, x, y, s, color=BLANC, fs=14, ha="left", va="center", **kw):
    """ax peut aussi être une figure (coordonnées de figure)."""
    return ax.text(x, y, s, ha=ha, va=va, fontsize=fs, family=MONO, color=color, **kw)


# ---------------------------------------------------------------------------
# 9.4 Matrices de booléens
# ---------------------------------------------------------------------------
def fig_matrices_booleens():
    Vx = np.array([[2, 3, 2, 3, 4, 5],
                   [1, 2, 1, 2, 3, 4],
                   [0, 1, 0, 1, 2, 3],
                   [-1, 0, -1, 0, 1, 2],
                   [-2, -1, -2, -1, 0, 1],
                   [-3, -2, -1, -2, -1, 0]])
    n = 6
    W = 0.7
    larg = n * W
    esp = 1.9
    xs = [i * (larg + esp) for i in range(5)]
    xmin, xmax = -0.4, xs[-1] + larg + 0.4
    ymin, ymax = -1.3, n * W + 1.6
    h = 20 * (ymax - ymin) / (xmax - xmin)
    fig, ax = axes_vides((20, h), (xmin, xmax), (ymin, ymax))
    ax.set_aspect("equal")

    def matrice(x0, M, genre, titre, col_titre, sous_titre):
        for i in range(n):
            for j in range(n):
                v = M[i, j]
                yb = (n - 1 - i) * W
                if genre == "valeurs":
                    if v > 0:
                        fc, tc = POS, "black"
                    elif v < 0:
                        fc, tc = NEG, "black"
                    else:
                        fc, tc = GRIS_FOND, GRIS
                    txt = f"{v:d}"
                else:
                    fc, tc = (VERT, "black") if v else (GRIS_FOND, "#666666")
                    txt = "1" if v else "0"
                ax.add_patch(Rectangle((x0 + j * W, yb), W, W, fc=fc, ec="black", lw=1.5))
                code(ax, x0 + j * W + W / 2, yb + W / 2, txt, fs=14, ha="center",
                     color=tc, fontweight="bold")
        code(ax, x0 + larg / 2, n * W + 1.05, titre, fs=19, ha="center", color=col_titre)
        ax.text(x0 + larg / 2, n * W + 0.4, sous_titre, ha="center", va="center",
                fontsize=13, color=GRIS)

    matrice(xs[0], Vx, "valeurs", "Vx", BLANC, "une vitesse par interface")
    matrice(xs[1], Vx > 0, "masque", "Vx > 0", VERT, "True = 1, False = 0")
    matrice(xs[2], Vx * (Vx > 0), "valeurs", "Vx*(Vx > 0)", POS, "ne garde que les > 0")
    matrice(xs[3], Vx < 0, "masque", "Vx < 0", VERT, "True = 1, False = 0")
    matrice(xs[4], Vx * (Vx < 0), "valeurs", "Vx*(Vx < 0)", NEG, "ne garde que les < 0")

    ym = n * W / 2
    for k, s in ((0, "→"), (1, "× Vx ="), (3, "× Vx =")):
        ax.text(xs[k] + larg + esp / 2, ym, s, ha="center", va="center", fontsize=18,
                color=BLANC, family=MONO)
    ax.plot([xs[3] - esp / 2] * 2, [-0.2, n * W + 1.4], color=GRIS_BORD, lw=1, ls=":")

    ax.text(xs[0], -0.8, "taille (ny, nx-1)", ha="left", va="center", fontsize=14,
            color=GRIS)
    sauver_svg(fig, DOSSIER, DEST["9.4_matrices_booleens"])


# ---------------------------------------------------------------------------
# 9.7 Masque de la source : C[dist_src < r_src] = C_max
# ---------------------------------------------------------------------------
def fig_masque_source():
    Lx = Ly = 50.0
    nx, ny = 120, 110
    x = np.linspace(0, Lx, nx)
    y = np.linspace(0, Ly, ny)
    X, Y = np.meshgrid(x, y)
    x_src, y_src, r_src = Lx / 4, Ly / 4, 1.5
    dist_src = np.sqrt((X - x_src) ** 2 + (Y - y_src) ** 2)
    masque = dist_src < r_src
    nsrc = int(masque.sum())
    print(f"  source : {nsrc} nœuds dans le disque")
    # fenêtre autour de la source
    j0 = np.argmin(abs(x - x_src))
    i0 = np.argmin(abs(y - y_src))
    J = np.arange(j0 - 5, j0 + 6)
    I = np.arange(i0 - 5, i0 + 6)

    fig = plt.figure(figsize=(20, 8.6))
    a1 = fig.add_axes([0.02, 0.15, 0.3, 0.72])
    a2 = fig.add_axes([0.36, 0.15, 0.3, 0.72])
    at = fig.add_axes([0.69, 0.0, 0.31, 1.0])
    at.axis("off")
    at.set_xlim(0, 1)
    at.set_ylim(0, 1)
    for ax in (a1, a2):
        ax.set_aspect("equal")
        ax.set_xlim(x[J[0]] - 0.3, x[J[-1]] + 0.3)
        ax.set_ylim(y[I[0]] - 0.3, y[I[-1]] + 0.3)
        ax.set_xlabel("x, m")
        ax.tick_params(labelsize=12)
    a1.set_ylabel("y, m")
    # panneau 1 : distance et masque
    for ax in (a1, a2):
        ax.add_patch(Circle((x_src, y_src), r_src, fc="none", ec=BLANC, lw=1.6, ls="--",
                            zorder=2))
    for i in I:
        for j in J:
            if masque[i, j]:
                a1.plot(x[j], y[i], "s", ms=15, color=VERT, zorder=3)
                a1.text(x[j], y[i], "1", ha="center", va="center", fontsize=10,
                        family=MONO, color="black", zorder=4, fontweight="bold")
                a2.plot(x[j], y[i], "o", ms=15, color=ORANGE, zorder=3)
            else:
                a1.plot(x[j], y[i], "s", ms=15, mfc=GRIS_FOND, mec=GRIS_BORD, zorder=3)
                a1.text(x[j], y[i], "0", ha="center", va="center", fontsize=10,
                        family=MONO, color="#666666", zorder=4)
                a2.plot(x[j], y[i], "o", ms=13, mfc=BLEU_FOND, mec=BLEU, mew=1.5, zorder=3)
    a1.plot(x_src, y_src, "+", color=BLANC, ms=14, mew=2, zorder=5)
    fleche(a1, (x_src, y_src), (x_src + r_src * np.cos(0.6), y_src + r_src * np.sin(0.6)),
           color=BLANC, lw=1.4, ms=10)
    a1.text(x_src + 0.4, y_src + 1.05, "r", fontsize=13, family=MONO, color=BLANC,
            zorder=6, bbox=dict(fc="black", ec="none", pad=1))
    a1.set_title("d < r", fontsize=18, family=MONO, color=VERT, pad=10)
    a2.set_title("C après la 3e ligne ci-contre", fontsize=18, family=MONO, color=ORANGE,
                 pad=10)
    for sp in list(a1.spines.values()) + list(a2.spines.values()):
        sp.set_color(GRIS_BORD)

    code(at, 0.0, 0.88, "X, Y = np.meshgrid(x, y)", fs=14)
    code(at, 0.0, 0.80, "d = np.sqrt((X - x0)**2 + (Y - y0)**2)", fs=14)
    at.text(0.0, 0.68, "une distance par nœud : taille (ny, nx)", fontsize=13, color=GRIS)
    code(at, 0.0, 0.55, "d < r", fs=14, color=VERT)
    at.text(0.0, 0.49, "matrice de booléens, taille (ny, nx)", fontsize=13, color=GRIS)
    code(at, 0.0, 0.36, "C[d < r] = C0", fs=14, color=ORANGE)
    at.text(0.0, 0.30, "n'écrit que dans les cases True", fontsize=13, color=GRIS)
    fig.text(0.34, 0.95, "Imposer une valeur dans une zone circulaire, sans boucle",
             ha="center", fontsize=17)
    sauver_svg(fig, DOSSIER, DEST["9.7_masque_source"])


# ---------------------------------------------------------------------------
# 9.2 Construction de l'angle theta et du champ (Vx, Vy)
# ---------------------------------------------------------------------------
ANGLE = LinearSegmentedColormap.from_list("angle", [VERT, BLEU, ORANGE])   # 0°, 90°, 180°


def fig_theta():
    nx, ny = 9, 7
    Lx, Ly = 8.0, 6.0
    x = np.linspace(0, Lx, nx)
    y = np.linspace(0, Ly, ny)
    X, Y = np.meshgrid(x, y)
    theta = (1 - Y / np.max(Y)) * 180
    U, W = np.cos(np.radians(theta)), -np.sin(np.radians(theta))

    fig = plt.figure(figsize=(20, 8.6))
    a1 = fig.add_axes([0.06, 0.31, 0.30, 0.56])
    a2 = fig.add_axes([0.40, 0.31, 0.16, 0.56], sharey=a1)
    a3 = fig.add_axes([0.64, 0.10, 0.34, 0.80])

    # --- panneau 1 : theta sur la grille et vecteurs vitesse --------------------------
    yy = np.linspace(0, Ly, 200)
    a1.imshow((1 - yy / Ly)[:, None] * 180, extent=(-0.5, Lx + 0.5, 0, Ly), origin="lower",
              cmap=ANGLE, vmin=0, vmax=180, aspect="auto", alpha=0.28, zorder=0)
    a1.plot(X, Y, "o", ms=4, color=BLANC, zorder=2)
    a1.quiver(X, Y, U, W, theta, cmap=ANGLE, clim=(0, 180), angles="xy", scale_units="xy",
              scale=1.6, width=0.007, zorder=3)
    a1.set_xlim(-0.5, Lx + 0.5)
    a1.set_ylim(-0.5, Ly + 0.5)
    a1.set_xlabel("x")
    a1.set_ylabel("y", labelpad=4)
    a1.set_xticks([])
    a1.set_yticks([0, Ly / 2, Ly])
    a1.set_yticklabels(["0", "max(Y)/2", "max(Y)"], fontsize=12)
    for sp in a1.spines.values():
        sp.set_color(GRIS_BORD)
    a1.set_title("θ en chaque nœud, taille (ny, nx)", fontsize=17, pad=12)

    # --- panneau 2 : theta en fonction de y ---------------------------------------------
    a2.plot((1 - yy / Ly) * 180, yy, color=GRIS, lw=1.5, zorder=1)
    a2.scatter((1 - y / Ly) * 180, y, c=(1 - y / Ly) * 180, cmap=ANGLE, vmin=0, vmax=180,
               s=70, zorder=2)
    a2.set_xlim(-10, 190)
    a2.set_ylim(-0.5, Ly + 0.5)
    a2.set_xticks([0, 90, 180])
    a2.set_xticklabels(["0°", "90°", "180°"])
    a2.tick_params(labelleft=False)
    a2.set_xlabel("θ")
    for yv, tv, t, c in [(Ly, 0, "  θ = 0°", VERT), (Ly / 2, 90, "  θ = 90°", BLEU),
                         (0, 180, "θ = 180°  ", ORANGE)]:
        a2.text(tv, yv + 0.25, t, ha="right" if tv == 180 else "left", va="bottom",
                fontsize=13, color=c)
    a2.grid(color="#333333", lw=0.8)
    for sp in a2.spines.values():
        sp.set_color(GRIS_BORD)
    a2.set_title("θ varie linéairement avec y", fontsize=17, pad=12)
    etapes = [("Y / np.max(Y)", "0 en bas → 1 en haut"),
              ("1 - Y / np.max(Y)", "1 en bas → 0 en haut"),
              ("(1 - Y / np.max(Y)) * 180", "180° en bas → 0° en haut")]
    for k, (c, t) in enumerate(etapes):
        yk = 0.16 - 0.06 * k
        code(fig, 0.06, yk, c, fs=15, color=ORANGE if k == 2 else BLANC)
        fig.text(0.25, yk, t, va="center", fontsize=14, color=GRIS)

    # --- panneau 3 : cercle trigonométrique ----------------------------------------------
    a3.set_aspect("equal")
    a3.axis("off")
    a3.set_xlim(-1.75, 1.75)
    a3.set_ylim(-1.45, 1.25)
    tt = np.linspace(0, np.pi, 100)
    a3.plot(np.cos(tt), -np.sin(tt), color=GRIS_BORD, lw=1.2, ls="--")
    a3.plot([-1.3, 1.3], [0, 0], color=GRIS_BORD, lw=1)
    a3.plot([0, 0], [-1.25, 0.6], color=GRIS_BORD, lw=1)
    a3.text(1.33, 0, "x", va="center", fontsize=14, color=GRIS)
    a3.text(0, 0.65, "y", ha="center", fontsize=14, color=GRIS)
    for t in [0, 45, 90, 135, 180]:
        c = ANGLE(t / 180)
        u, w = np.cos(np.radians(t)), -np.sin(np.radians(t))
        fleche(a3, (0, 0), (u, w), color=c, lw=2.4, ms=18)
        a3.text(1.2 * u, 1.18 * w - (0.07 if t in (0, 180) else 0), f"{t}°", ha="center",
                va="center", fontsize=14, color=c)
    # sens de rotation
    ta = np.linspace(0.12, 0.88 * np.pi / 2, 40)
    a3.plot(0.42 * np.cos(ta), -0.42 * np.sin(ta), color=BLANC, lw=1.3)
    fleche(a3, (0.42 * np.cos(ta[-3]), -0.42 * np.sin(ta[-3])),
           (0.42 * np.cos(ta[-1]), -0.42 * np.sin(ta[-1])), color=BLANC, lw=1.3, ms=12)
    code(a3, -1.7, 1.08, "Vx =  cos(θ) V", fs=15)
    code(a3, -1.7, 0.86, "Vy = -sin(θ) V", fs=15)
    a3.text(0.15, 0.97, "le signe − fait tourner\nle vecteur vers le bas", fontsize=13,
            color=GRIS, va="center")
    a3.text(0, -1.4, "θ = 0° → 180° : la vitesse fait un demi-tour", ha="center",
            fontsize=14, color=BLANC)
    a3.set_title("direction du vecteur vitesse", fontsize=17, pad=12)

    fig.text(0.5, 0.95, "Construction de l'angle θ du courant : 0° en haut, 180° en bas",
             ha="center", fontsize=19)
    sauver_svg(fig, DOSSIER, DEST["9.2_theta"])


# ---------------------------------------------------------------------------
# 9.9 Champ de vitesse de l'exercice 9 : deux moitiés (Q2)
# ---------------------------------------------------------------------------
def fig_vitesses_ex9():
    Vx0, Vy0 = 0.36 / 3.6, 0.72 / 3.6          # m/s, comme 09_exercice_solution.ipynb
    ny, nx = 6, 7                               # petite grille pour les matrices
    fig = plt.figure(figsize=(20, 8.6))
    am = fig.add_axes([0.01, 0.20, 0.63, 0.70])
    am.axis("off")
    am.set_xlim(-0.9, 18.9)
    am.set_ylim(-1.0, 6.4)
    W, H = 0.66, 0.55

    def matrice(x0, M):
        nr, nc = M.shape
        for j in range(nr):
            for i in range(nc):
                v = M[j, i]
                fc, ec, tc = (FOND_POS, POS, POS) if v > 0 else (BLEU_FOND, NEG, NEG)
                am.add_patch(Rectangle((x0 + i * W, j * H), W, H, fc=fc, ec=ec, lw=1.2))
                am.text(x0 + i * W + W / 2, j * H + H / 2, f"{v:g}", ha="center",
                        va="center", family=MONO, fontsize=10, color=tc)
        for j in range(nr):
            am.text(x0 - 0.1, j * H + H / 2, f"{j}", ha="right", va="center", family=MONO,
                    fontsize=10, color=GRIS)
        return nc * W, nr * H

    Vx1 = Vx0 * np.ones((ny, nx - 1))
    Vx2 = Vx1.copy()
    Vx2[int(ny / 2):, :] = -Vx0
    Vy = Vy0 * np.ones((ny - 1, nx))
    x1, x2, x3 = 0.5, 6.4, 13.8
    w1, h1 = matrice(x1, Vx1)
    w2, _ = matrice(x2, Vx2)
    w3, h3 = matrice(x3, Vy)
    for x0, w, h, l1, l2, col in [
            (x1, w1, h1, "Vx = Vx0 * np.ones((ny, nx-1))", "① tout le domaine", POS),
            (x2, w2, h1, "Vx[int(ny/2):, :] = -Vx0", "② si Q == 2 : moitié haute", NEG),
            (x3, w3, h3, "Vy = Vy0 * np.ones((ny-1, nx))", "Vy : inchangé", POS)]:
        code(am, x0 + w / 2, h + 0.75, l1, fs=11.5, ha="center")
        am.text(x0 + w / 2, h + 0.3, l2, ha="center", va="center", fontsize=13, color=col)
    fleche(am, (x1 + w1 + 0.35, h1 / 2), (x2 - 0.6, h1 / 2), lw=2, ms=20)
    # repère de la ligne int(ny/2)
    yk = int(ny / 2) * H
    am.plot([x2 - 0.45, x2 + w2 + 0.2], [yk, yk], color=BLANC, lw=1.4, ls="--")
    am.text(x2 + w2 + 0.3, yk, f"ligne int(ny/2) = {int(ny / 2)}", va="center",
            fontsize=11.5, color=BLANC)
    am.text(x1 - 0.55, H / 2, "y = 0", ha="right", va="center", fontsize=11, color=GRIS)
    am.text(x1 - 0.55, (ny - 0.5) * H, "y = Ly", ha="right", va="center", fontsize=11,
            color=GRIS)
    am.text(x1 + w1 / 2, -0.35, "taille (ny, nx-1) : entre les colonnes", ha="center",
            va="top", fontsize=12, color=GRIS)
    am.text(x2 + w2 / 2, -0.35, "les lignes du haut changent de signe", ha="center",
            va="top", fontsize=12, color=GRIS)
    am.text(x3 + w3 / 2, -0.35, "taille (ny-1, nx) : entre les lignes", ha="center",
            va="top", fontsize=12, color=GRIS)

    # --- domaine réel, Q2 ------------------------------------------------------------------
    a2 = fig.add_axes([0.685, 0.13, 0.29, 0.72])
    Lx = Ly = 50.0
    a2.axhspan(Ly / 2, Ly, color=BLEU_FOND, alpha=0.6, lw=0)
    a2.axhspan(0, Ly / 2, color=FOND_POS, alpha=0.6, lw=0)
    a2.axhline(Ly / 2, color=BLANC, lw=1.4, ls="--")
    xq = np.linspace(5, Lx - 5, 7)
    yq = np.array([3.0, 10.0, 17.0, 28.0, 35.0, 42.0])
    Xq, Yq = np.meshgrid(xq, yq)
    U = np.where(Yq > Ly / 2, -Vx0, Vx0)
    Wv = Vy0 * np.ones_like(U)
    a2.quiver(Xq[Yq < Ly / 2], Yq[Yq < Ly / 2], U[Yq < Ly / 2], Wv[Yq < Ly / 2], color=POS,
              angles="xy", scale_units="xy", scale=0.06, width=0.008)
    a2.quiver(Xq[Yq > Ly / 2], Yq[Yq > Ly / 2], U[Yq > Ly / 2], Wv[Yq > Ly / 2], color=NEG,
              angles="xy", scale_units="xy", scale=0.06, width=0.008)
    a2.add_patch(Circle((Lx / 4, Ly / 4), 1.5, fc=ROUGE, ec="none", zorder=4))
    a2.set_xlim(0, Lx)
    a2.set_ylim(0, Ly)
    a2.set_aspect("equal")
    a2.set_xlabel("x, m")
    a2.set_ylabel("y, m")
    a2.tick_params(labelsize=12)
    for sp in a2.spines.values():
        sp.set_color(GRIS_BORD)
    a2.text(1.5, 47.8, "y > Ly/2 : Vx = -Vx0", ha="left", va="center", family=MONO,
            fontsize=14, color=NEG, bbox=dict(fc="black", ec="none", alpha=0.7))
    a2.text(1.5, 22.8, "y < Ly/2 : Vx = +Vx0", ha="left", va="center", family=MONO,
            fontsize=14, color=POS, bbox=dict(fc="black", ec="none", alpha=0.7))
    a2.text(Lx / 4 + 2.5, Ly / 4 - 2.5, "fuite", fontsize=12, color=ROUGE, va="top")
    a2.set_title("le courant en Q2 (en Q1 : partout comme en bas)", fontsize=15, pad=10)

    fig.text(0.03, 0.07, "orange : vitesse > 0 ;  bleu : vitesse < 0  "
             "→ (Vx > 0) et (Vx < 0) choisiront le bon schéma upwind dans chaque moitié",
             fontsize=13.5, color=GRIS, va="center")
    fig.text(0.5, 0.955, "Champ de vitesse de l'exercice 9 : Vx en deux morceaux, sans boucle",
             ha="center", fontsize=19)
    sauver_svg(fig, DOSSIER, DEST["9.9_vitesses_ex9"])


def main():
    fig_theta()
    fig_vitesses_ex9()
    fig_matrices_booleens()
    fig_masque_source()


if __name__ == "__main__":
    main()
