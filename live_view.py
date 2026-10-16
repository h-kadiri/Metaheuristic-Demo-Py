import os

import numpy as np
import streamlit as st
import streamlit.components.v1 as components

# Pas de repli `from functions import FUNCTIONS` ici (contrairement à
# core/engine.py) : ce fichier vit à la RACINE du projet, comme plots.py
# -- il n'est jamais exécuté depuis l'intérieur de core/, donc ce cas ne
# peut pas se produire.
from core.functions import FUNCTIONS, evaluer_tranche_2d


# `components.declare_component(...)` sert le contenu du dossier
# `components/live_surface3d/` (juste un `index.html`, pas de React ni
# d'étape de build -- voir ce fichier pour le détail) comme un petit widget
# à part entière, avec sa propre `key=`.
_DOSSIER_COMPOSANT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "components", "live_surface3d")
_composant_surface_live = components.declare_component("live_surface3d", path=_DOSSIER_COMPOSANT)


def afficher_surface_live(func_name, X, Y, Z, population, resolution, wireframe, show_optimum,
                           n_dim=2, height=620, key=None):
    bf = FUNCTIONS[func_name]

    # Une "clé" qui résume tout ce qui oblige à reconstruire la surface --
    # comparée, côté JS, à celle du tick précédent : si elle est identique,
    # le composant sait qu'un simple restyle des points suffit.
    cle_surface = f"{func_name}|{resolution}|{bool(wireframe)}|{bool(show_optimum)}|{n_dim}"

    ss = st.session_state
    nouvelle_surface = cle_surface != ss.get("_cle_surface_live_envoyee")
    if nouvelle_surface:
        ss["_cle_surface_live_envoyee"] = cle_surface
        # z_offset ne dépend que de Z, qui ne change PAS tant que la
        # surface ne change pas (voir docs/04f -- la même grille est
        # réutilisée à chaque tick). Le calculer ici, UNE SEULE FOIS par
        # surface, au lieu de refaire un np.min/np.max sur toute la
        # grille (potentiellement des dizaines de milliers de points, si
        # GridResolution est élevé) à CHAQUE tick pour rien -- c'était le
        # problème : ce recalcul inutile tournait plusieurs fois par
        # seconde pendant toute la durée du calcul.
        z_bas = float(np.min(Z))
        ss["_z_offset_live"] = (float(np.max(Z)) - z_bas) * 0.015

    # Même formule de décalage que `surface_3d_resultat_figure` (plots.py)
    # -- pour que les points tombent à la même hauteur visuelle qu'à
    # l'aperçu ou au résultat final (voir docs/03k, z-fighting).
    z_offset = ss["_z_offset_live"]

    # population=None (mode aperçu, avant "Start") -> nuage de points vide,
    # PAS l'absence de la trace elle-même (voir index.html : la trace
    # "population" est toujours créée, à un INDEX FIXE -- lui envoyer des
    # listes vides plutôt que de la faire disparaître/réapparaître évite
    # tout besoin de reconstruire la surface, donc tout besoin de
    # réinitialiser la caméra, quand on passe aperçu -> direct -> résultat).
    if population is None:
        population_x, population_y, population_z = [], [], []
    else:
        population_x = [float(ind[0]) for ind in population]
        population_y = [float(ind[1]) for ind in population]
        # `evaluer_tranche_2d` : comme dans plots.py, on ne regarde que les
        # deux premières coordonnées de chaque individu -- pour n_dim > 2,
        # les autres sont ignorées pour le placement (tranche 2D, comme la
        # surface elle-même), pas la fitness RÉELLE à N dimensions.
        population_z = [evaluer_tranche_2d(bf, ind[0], ind[1], n_dim) + z_offset for ind in population]

    # Même convention de titre que l'ancien `surface_3d_resultat_figure`
    # (plots.py) : "preview" tant qu'aucune population n'a encore été
    # calculée, "result" dès qu'il y en a une (pendant le calcul ET une
    # fois terminé -- ce composant ne distingue pas les deux, comme avant).
    titre = f"{bf.name} — {'preview' if population is None else 'result'}"

    _composant_surface_live(
        surface_key=cle_surface,
        # None si la surface a déjà été envoyée : on évite de retransmettre
        # une grille de plusieurs dizaines de milliers de points à chaque
        # génération pour rien.
        x=(X.tolist() if nouvelle_surface else None),
        y=(Y.tolist() if nouvelle_surface else None),
        z=(Z.tolist() if nouvelle_surface else None),
        wireframe=bool(wireframe),
        pas_maillage=((bf.upper - bf.lower) / 40 if wireframe else None),
        show_optimum=bool(show_optimum),
        optimum_z=(evaluer_tranche_2d(bf, 0.0, 0.0, n_dim) + z_offset if show_optimum else None),
        titre=titre,
        population_x=population_x,
        population_y=population_y,
        population_z=population_z,
        height=height,
        key=key,
    )
