import numpy as np
import plotly.graph_objects as go

from core.functions import FUNCTIONS, evaluer_tranche_2d


def compute_grid(func_name, resolution=150, n_dim=2):
    bf = FUNCTIONS[func_name]

    # 'resolution' valeurs régulièrement espacées, de la borne basse à la borne haute
    axe = np.linspace(bf.lower, bf.upper, resolution)

    # meshgrid : toutes les combinaisons (x, y) de la grille
    X, Y = np.meshgrid(axe, axe)

    # on applique NOTRE fonction (celle que DE optimise) en chaque point de la grille
    Z = np.empty_like(X)                       # tableau 2D vide, même forme que X
    for i in range(resolution):
        for j in range(resolution):
            Z[i, j] = evaluer_tranche_2d(bf, X[i, j], Y[i, j], n_dim)

    return X, Y, Z


def contour_2d_figure(func_name, X, Y, Z, show_optimum=True):

    bf = FUNCTIONS[func_name]

    # Plotly (et non plus matplotlib) : affiché via st.plotly_chart, le
    # graphe suit automatiquement le thème clair/sombre de l'appli -- une
    # image matplotlib gardait toujours son fond blanc, même en thème sombre.
    #
    # contours rempli : 50 bandes de couleur, palette viridis
    # (sombre = f petit = proche du minimum ; clair = f grand)
    # Pas de barre de couleur : l'appli Java n'en affiche pas non plus sur son Plot2D.
    fig = go.Figure(go.Contour(
        x=X[0, :], y=Y[:, 0], z=Z,
        colorscale="Viridis", showscale=False, ncontours=50,
        contours=dict(coloring="fill", showlines=False),
        name=bf.name,
    ))

    # le minimum connu de nos 3 fonctions : l'origine (0, 0)  -> "Show Optima"
    if show_optimum:
        fig.add_trace(go.Scatter(
            x=[0.0], y=[0.0], mode="markers", name="known minimum (0, 0)",
            marker=dict(size=9, color="white", line=dict(color="black", width=1)),
        ))

    # Pas de marqueur "meilleur point trouvé" : vérifié dans le Java
    # (TwoDimensionalFunctionPlot.java) qu'aucun marqueur distinct n'existe
    # pour "la meilleure solution actuelle" -- seuls (a) un nuage de points
    # UNIFORME (les dernières solutions évaluées, toutes identiques
    # visuellement) et (b) le minimum connu (optionnel, "Show Optima") sont
    # dessinés. Voir docs/04g pour le détail de cette vérification.

    fig.update_layout(
        title=f"{bf.name} — 2D Contour",
        xaxis_title="x₁", yaxis_title="x₂",
        height=600, margin=dict(l=10, r=10, t=50, b=60),
        # légende horizontale, centrée, SOUS le graphe (comme pour le Run
        # Graph, voir docs/04c) -- pour ne chevaucher ni la surface ni le titre.
        showlegend=show_optimum,
        legend=dict(orientation="h", yanchor="top", y=-0.12, xanchor="center", x=0.5),
    )
    # même échelle en x et en y -> domaine carré
    fig.update_xaxes(constrain="domain")
    fig.update_yaxes(scaleanchor="x", scaleratio=1, constrain="domain")
    return fig


def surface_3d_resultat_figure(func_name, X, Y, Z, meilleur_point=None, population=None,
                                show_optimum=True, wireframe=False, transition_ms=0, n_dim=2):
    bf = FUNCTIONS[func_name]
    z_bas = float(np.min(Z))

    # Les marqueurs (point, essaim) sont calculés avec LA MÊME fonction que la
    # surface -> leur hauteur tombe exactement SUR le maillage, ce qui les
    # ferait disparaître derrière elle (« z-fighting », voir docs/03k). On les
    # soulève donc d'un tout petit peu (1.5 % de la hauteur totale) -- invisible
    # à l'œil, mais assez pour qu'ils restent toujours visibles.
    z_offset = (float(np.max(Z)) - z_bas) * 0.015

    # "wireframe" : contrairement à une première version qui cachait
    # complètement le remplissage (hidesurface=True), ce qui ne laissait
    # que quelques lignes clairsemées, quasi invisibles (voir comparaison
    # avec le rendu Java, docs/04f) -- on GARDE le remplissage coloré, juste
    # rendu translucide (opacity réduite), et on superpose un maillage plus
    # dense (beaucoup de lignes x/y rapprochées, via `size`) par-dessus.
    # C'est ce que fait le Java : une surface semi-transparente texturée
    # d'un maillage fin, pas une poignée de courbes flottant dans le vide.
    # Pas de barre de couleur (showscale=False) : l'appli Java n'en affiche pas non plus.
    if wireframe:
        pas_maillage = (bf.upper - bf.lower) / 40   # ~40 lignes par axe -> maillage dense
        contours = dict(
            x=dict(show=True, color="white", width=1, size=pas_maillage),
            y=dict(show=True, color="white", width=1, size=pas_maillage),
        )
    else:
        contours = dict()

    surface = go.Surface(
        x=X, y=Y, z=Z, colorscale="Viridis",
        showscale=False,
        opacity=(0.55 if wireframe else 0.92),
        contours=contours,
        name=bf.name,
    )
    data = [surface]

    if population is not None:
        xs = [ind[0] for ind in population]
        ys = [ind[1] for ind in population]
        # `evaluer_tranche_2d` (et non `bf.func([ind[0], ind[1]])` directement) :
        # pour n_dim > 2, un individu a plus de 2 coordonnées -- on ne
        # regarde que les deux premières (x1, x2), les autres étant
        # ignorées pour le PLACEMENT (comme pour la surface elle-même,
        # une tranche 2D), afin que les points restent visuellement SUR
        # le maillage plutôt que de "flotter" au-dessus/en-dessous à une
        # hauteur qui ne correspondrait à aucune ligne du graphe.
        zs = [evaluer_tranche_2d(bf, ind[0], ind[1], n_dim) + z_offset for ind in population]
        data.append(go.Scatter3d(
            x=xs, y=ys, z=zs, mode="markers",
            marker=dict(size=3, color="orange", opacity=0.9,
                        line=dict(color="black", width=0.5)),
            name="population",
        ))

    if show_optimum:
        z_opt = evaluer_tranche_2d(bf, 0.0, 0.0, n_dim) + z_offset
        data.append(go.Scatter3d(
            x=[0.0], y=[0.0], z=[z_opt], mode="markers",
            marker=dict(size=5, color="white", symbol="circle",
                        line=dict(color="black", width=1)),
            name="known minimum",
        ))

    fig = go.Figure(data=data)
    titre = f"{bf.name} — result" if meilleur_point is not None else f"{bf.name} — preview"
    fig.update_layout(
        title=titre,
        scene=dict(xaxis_title="x₁", yaxis_title="x₂", zaxis_title="f(x₁, x₂)"),
        height=620, margin=dict(l=0, r=0, t=60, b=0),
        transition=dict(duration=transition_ms, easing="cubic-in-out"),
        # uirevision CONSTANT : si l'utilisateur a pivoté/zoomé la vue pendant
        # la progression en direct, Plotly garde CET angle de caméra à chaque
        # redessin au lieu de le réinitialiser -- sinon, chaque nouvelle
        # génération "sauterait" visuellement à la vue par défaut, cassant
        # toute impression de fluidité.
        uirevision="surface_3d",
    )
    return fig


def run_graph_figure(fitness_min, fitness_mean, fitness_max, convergence, fonction, dimension,
                      log_scale=False):
    n = len(fitness_min)
    x = list(range(n))

    fig = go.Figure()
    # ordre de tracé : les courbes larges (Max/Mean) d'abord, en-dessous ;
    # les courbes fines et importantes (Min/BestOfRun) par-dessus.
    fig.add_trace(go.Scatter(x=x, y=fitness_max, mode="lines",
                              name="Max", line=dict(color="green", width=1.5)))
    fig.add_trace(go.Scatter(x=x, y=fitness_mean, mode="lines",
                              name="Mean", line=dict(color="blue", width=1.5)))
    fig.add_trace(go.Scatter(x=x, y=fitness_min, mode="lines",
                              name="Min", line=dict(color="red", width=2)))
    fig.add_trace(go.Scatter(x=x, y=fitness_min, mode="lines",
                              name="BestInPop", line=dict(color="goldenrod", width=2, dash="dot")))
    fig.add_trace(go.Scatter(x=x, y=convergence, mode="lines",
                              name="BestOfRun", line=dict(color="magenta", width=2)))

    fig.update_layout(
        title=f"Run Graph — {fonction} (dim {dimension})",
        xaxis_title="Generation", yaxis_title="Objective Function",
        height=490, margin=dict(l=10, r=10, t=50, b=60),
        # légende sous le graphe (et non plus collée au titre, où elle se
        # chevauchait) : orientation horizontale, centrée, ancrée par le
        # HAUT de la légende à une position SOUS la zone de tracé (y < 0).
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5),
        hovermode="x unified",
    )
    if log_scale:
        fig.update_yaxes(type="log")
    return fig


# Test direct : python plots.py
#   -> sauve un HTML (contour 2D et surface 3D) par fonction dans assets/
if __name__ == "__main__":
    for cle in FUNCTIONS:
        X, Y, Z = compute_grid(cle, resolution=120)

        fig2d = contour_2d_figure(cle, X, Y, Z)
        fig2d.write_html(f"assets/contour_{cle}.html", include_plotlyjs="cdn")
        print(f"assets/contour_{cle}.html")

        # aperçu (sans résultat) puis résultat bidon (population fictive autour de l'origine)
        apercu = surface_3d_resultat_figure(cle, X, Y, Z)
        apercu.write_html(f"assets/apercu_{cle}.html", include_plotlyjs="cdn")
        print(f"assets/apercu_{cle}.html")

        import numpy as _np
        population_bidon = [[0.3 * _np.cos(t), 0.3 * _np.sin(t)] for t in _np.linspace(0, 6.28, 20)]
        resultat = surface_3d_resultat_figure(cle, X, Y, Z, meilleur_point=[0.0, 0.0],
                                              population=population_bidon)
        resultat.write_html(f"assets/resultat_{cle}.html", include_plotlyjs="cdn")
        print(f"assets/resultat_{cle}.html")
