import streamlit as st

from core.engine import iterer_de
from core.functions import FUNCTIONS
from live_view import afficher_surface_live
from plots import compute_grid, contour_2d_figure, run_graph_figure


@st.cache_data
def grille(func_name, resolution=150, n_dim=2):
    return compute_grid(func_name, resolution, n_dim)

st.set_page_config(page_title="Metaheuristic Demo", page_icon="🧬", layout="wide")
# Sans layout="wide", Streamlit centre le contenu dans une colonne étroite à
# largeur fixe, quelle que soit la taille de la fenêtre -- c'était la cause
# de l'immense marge vide à gauche/droite. "wide" fait utiliser toute la
# largeur disponible.
st.markdown(
    "<style>"
    # Streamlit laisse ~6rem d'espace vide au-dessus du contenu par défaut
    # (pour la barre d'outils) -- réduit encore pour un titre plus haut.
    ".block-container { padding-top: 1rem; }"
    # Titre détaché (marge en dessous) et centré.
    "h1 { text-align: center; margin-bottom: 2rem; }"
    # Les titres de section ("Optimization Control", "Display") ne
    # doivent revenir à la ligne qu'entre deux mots entiers, jamais au
    # milieu d'un mot. Taille réduite aussi (demandé) : par défaut un
    # <h3> (~1.75rem) est bien plus gros que nécessaire à côté d'un
    # libellé de case à cocher (~0.875rem) -- ramené à environ 1-2
    # "tailles" au-dessus de ce texte, pas plus.
    # `!important` nécessaire : Streamlit pose sa propre règle
    # (`.st-emotion-cache-XXXX h3 { font-size: 1.75rem }`) avec une classe
    # -- plus spécifique qu'un simple sélecteur `h3`, elle gagnerait sinon
    # la cascade (vérifié via `document.styleSheets`).
    "h3, h3 span { word-break: normal; overflow-wrap: normal; font-size: 1.1rem !important; }"
    # Les libellés de case à cocher/slider ne doivent jamais être coupés
    # avec "..." -- le vrai coupable n'est pas le <p> lui-même mais son
    # conteneur (`stMarkdownContainer`), qui applique overflow:hidden +
    # text-overflow:ellipsis par défaut. La colonne de contrôle étant
    # maintenant étroite (demandé), on autorise le retour à la ligne
    # (`white-space: normal`) plutôt que de forcer une seule ligne qui
    # déborderait par-dessus les graphes.
    "[data-testid='stWidgetLabel'] [data-testid='stMarkdownContainer'], "
    "[data-testid='stWidgetLabel'] [data-testid='stMarkdownContainer'] p "
    "{ overflow: visible; text-overflow: unset; white-space: normal; }"
    "</style>",
    unsafe_allow_html=True,
)
st.title("Metaheuristic Demo")

# --------------------------------------------------------------------------
# Barre latérale (chaque widget a une `key=` explicite -> on peut relire sa
# valeur FRAÎCHE via st.session_state, peu importe quel bout de page a
# déclenché le dernier rafraîchissement -- voir docs/03t).
# --------------------------------------------------------------------------
st.sidebar.header("Function to Optimize")
st.sidebar.selectbox(
    "Function to Optimize",
    options=["Choose"] + list(FUNCTIONS.keys()),
    format_func=lambda cle: "Choose" if cle == "Choose" else FUNCTIONS[cle].name,
    key="k_func",
)
# "Configure" -> comme le bouton Java à côté de "Function to Optimize" : les
# réglages propres au PROBLÈME (ici, juste la dimension) restent cachés tant
# qu'on ne clique pas dessus, au lieu d'être toujours affichés.
with st.sidebar.popover("⚙️ Configure", width="stretch"):
    st.slider("Dimension (number of variables)", 2, 10, 2, key="k_ndim")

st.sidebar.header("Algorithm")
st.sidebar.selectbox(
    "Algorithm Properties",
    options=["Choose", "Differential Evolution (DE)"],
    index=0,
    key="k_algo",
)
# "Configure" -> comme le bouton Java à côté de "Algorithm Properties" : les
# réglages propres à DE (population, générations, F, CR, seed).
with st.sidebar.popover("⚙️ Configure", width="stretch"):
    st.slider("Population size", 10, 200, 50, step=10, key="k_pop")
    st.slider("Generations (epoch)", 20, 500, 100, step=10, key="k_epoch")
    st.slider("F — mutation amplitude", 0.1, 1.0, 0.8, step=0.05, key="k_wf")
    st.slider("CR — crossover rate", 0.1, 1.0, 0.8, step=0.05, key="k_cr")
    st.number_input("Seed (0 = random)", min_value=0, value=0, step=1, key="k_seed")

st.sidebar.header("Stop Conditions")
use_conv = st.sidebar.checkbox("Convergence (Evaluations)", key="k_use_conv")
if use_conv:
    st.sidebar.number_input("Window (evaluations)", 2, 100_000, 500, step=10, key="k_val_conv")
use_coord = st.sidebar.checkbox("Located Optimal Coordinate", key="k_use_coord")
use_score = st.sidebar.checkbox("Located Optimal Score", key="k_use_score")
use_noimp = st.sidebar.checkbox("No Improvement (Evaluations)", key="k_use_noimp")
if use_noimp:
    st.sidebar.number_input("Evaluations without improvement", 10, 100_000, 1000, step=10, key="k_val_noimp")
use_time = st.sidebar.checkbox("Run Time", key="k_use_time")
if use_time:
    st.sidebar.number_input("Max seconds", 1, 3600, 3600, step=1, key="k_val_time")
use_fe = st.sidebar.checkbox("Total Evaluations", key="k_use_fe")
if use_fe:
    st.sidebar.number_input("Max number of evaluations", 100, 1_000_000, 1000, step=100, key="k_val_fe")

# Le panneau "Affichage" (Show Optima, GridResolution, Speed...) n'est plus
# ici : déplacé juste en dessous d'Optimization Control (voir plus bas),
# comme demandé.

# --------------------------------------------------------------------------
# Tout le reste (bandeau, Optimization Control, graphes) vit dans UN SEUL
# FRAGMENT, boutons compris. Pourquoi les boutons AUSSI dans le fragment :
# pendant un calcul, ce fragment se redessine tout seul plusieurs fois par
# seconde (`run_every`) -- si Start/Stop/Clear étaient EN DEHORS, leur état
# activé/désactivé ne se rafraîchirait qu'au prochain rechargement COMPLET
# de la page (jamais pendant le calcul lui-même) : "Stop" resterait grisé
# tout du long, impossible à cliquer. En les mettant DANS le fragment, ils
# se redessinent (et redeviennent cliquables) à chaque tick.
#
# Pour que "Start" reste fiable même déclenché depuis un tick du fragment,
# on relit les réglages DIRECTEMENT depuis st.session_state (via les `key=`
# posées ci-dessus), jamais via une variable Python classique -- c'est la
# même précaution qu'à l'étape 3t.
#
# Comment "Stop" interrompt VRAIMENT le calcul : on ne boucle plus sur
# toutes les générations d'un coup. "Start" prépare juste un générateur
# (voir iterer_de dans engine.py) et note qu'on est "en cours". Ensuite,
# CE FRAGMENT avance le générateur d'UNE SEULE génération à chaque tick.
# Entre deux ticks, le serveur est libre de traiter un clic sur "Stop", qui
# se contente de lever un drapeau (`stop_demande`) -- vérifié par le
# générateur lui-même à la génération suivante (`doit_arreter`).
# --------------------------------------------------------------------------
ss = st.session_state
intervalle = max(0.02, ss.get("k_vitesse", 200) / 1000) if ss.get("en_cours") else None


@st.fragment(run_every=intervalle)
def zone_resultat():
    ss = st.session_state
    func_name = ss.k_func
    fonction_choisie = func_name != "Choose"
    algo_choisi = ss.k_algo != "Choose"
    n_dim = ss.k_ndim

    resultat = ss.get("resultat")
    reglages = ss.get("reglages")
    en_cours = ss.get("en_cours", False)

    # --- avancer le calcul d'UNE génération, si un run est en cours ---
    if en_cours:
        generateur = ss.get("generateur_live")
        if generateur is not None:
            try:
                _, meilleur_point, population_gen, stats_gen = next(generateur)
                ss["derniere_frame"] = (meilleur_point, population_gen)
                # Historique du Run Graph EN DIRECT (voir docs/04k) : on
                # accumule les statistiques de CHAQUE génération au fur et
                # à mesure, au lieu d'attendre la fin du calcul -- c'est ce
                # qui permet à l'onglet "Run Graph" de se remplir pendant
                # que ça tourne, comme les onglets Plot 3D/Plot 2D.
                historique = ss["historique_run"]
                gmin, gmean, gmax, gbest = stats_gen
                historique["min"].append(gmin)
                historique["mean"].append(gmean)
                historique["max"].append(gmax)
                historique["convergence"].append(gbest)
            except StopIteration as fin:
                resultat = fin.value
                reglages = ss.get("reglages_en_cours")
                ss["resultat"] = resultat
                ss["reglages"] = reglages
                ss["en_cours"] = False
                ss["generateur_live"] = None
                en_cours = False
                st.rerun()   # un seul redémarrage complet, pour désarmer le tick (run_every)

    resultat_a_jour = (
        fonction_choisie
        and resultat is not None
        and reglages is not None
        and reglages["func_key"] == func_name
        and resultat.dimension == n_dim
    )
    pret_a_lancer = fonction_choisie and algo_choisi

    # --- Optimization Control (+ Affichage juste en dessous), collé à
    # GAUCHE (contre la barre latérale), pour laisser presque toute la
    # largeur restante aux graphes. ---
    col_controle, col_graphe = st.columns([1, 4])
    with col_controle:
        st.subheader("Optimization Control")
        # `width="content"` (et non plus "stretch") : les boutons ne
        # prennent que la largeur de leur texte, au lieu de s'étirer sur
        # toute la colonne -- demandé pour que "Optimization Control"
        # occupe moins de place, au profit des graphes.
        lancer = st.button(
            "▶ Start", type="primary", width="content",
            disabled=not pret_a_lancer or en_cours,
            help=None if pret_a_lancer else "Choose a function and an algorithm first.",
        )
        stopper = st.button(
            "⏹ Stop", width="content", disabled=not en_cours,
            help="Stops the search after the current generation.",
        )
        effacer = st.button("Clear", width="content", disabled=(resultat is None or en_cours))

        # --- Affichage (équivalent du "Control Panel" Java), juste en
        # dessous d'Optimization Control. Valeurs par défaut lues dans
        # GenerateGrid.java (voir docs/03j) : Show Optima et Wireframe
        # décochés, GridResolution = 200, Speed(ms) = 200.
        st.subheader("Display")
        show_optima = st.checkbox("Show Optima (known minimum)", value=False, key="k_show_optima")
        # Pas de case à cocher pour la population : en Java, ce nuage de
        # points (jusqu'à 100 solutions évaluées, GenerateGrid.java
        # `particleNumber`) est TOUJOURS affiché, sans interrupteur -> on
        # fait pareil ici, toujours activé (voir la question de l'utilisateur
        # à ce sujet).
        show_swarm = True
        wireframe = st.checkbox("Wireframe (3D surface)", value=False, key="k_wireframe")
        resolution = st.slider("GridResolution", 50, 300, 200, step=10, key="k_resolution")
        vitesse = st.slider("Speed (ms)", 20, 500, 200, step=10, key="k_vitesse")

    if lancer:
        ss["stop_demande"] = False
        ss["derniere_frame"] = None
        # Remis à zéro à CHAQUE nouveau run -- rempli génération par
        # génération dans la boucle ci-dessus, lu par l'onglet "Run Graph"
        # pendant que ça tourne (voir docs/04k).
        ss["historique_run"] = {"min": [], "mean": [], "max": [], "convergence": []}
        # PAS de remise à zéro de "_cle_surface_live_envoyee" ici (il y en
        # avait une avant) : le composant "live" (voir live_view.py) reste
        # maintenant le MÊME du premier aperçu jusqu'au résultat final --
        # la surface déjà envoyée avant "Start" est encore valable, la
        # réenvoyer inutilement reconstruirait la scène 3D pour rien et
        # réinitialiserait l'angle de caméra choisi par l'utilisateur.
        ss["generateur_live"] = iterer_de(
            func_name, n_dim=n_dim, pop_size=ss.k_pop, epoch=ss.k_epoch, wf=ss.k_wf, cr=ss.k_cr,
            seed=(None if ss.k_seed == 0 else int(ss.k_seed)),
            max_fe=ss.get("k_val_fe") if ss.k_use_fe else None,
            max_time=ss.get("k_val_time") if ss.k_use_time else None,
            max_no_improve_eval=ss.get("k_val_noimp") if ss.k_use_noimp else None,
            convergence_window=ss.get("k_val_conv") if ss.k_use_conv else None,
            stop_located_score=ss.k_use_score,
            stop_located_coordinate=ss.k_use_coord,
            doit_arreter=lambda: st.session_state.get("stop_demande", False),
        )
        ss["reglages_en_cours"] = {
            "func_key": func_name,
            "fonction": FUNCTIONS[func_name].name,
            "dimension": n_dim,
            "population": ss.k_pop,
            "epoch": ss.k_epoch,
            "F": ss.k_wf,
            "CR": ss.k_cr,
            "seed": ("aléatoire" if ss.k_seed == 0 else int(ss.k_seed)),
        }
        ss["en_cours"] = True
        # Redémarrage COMPLET (pas "scope=fragment") : `run_every` est figé
        # au moment où `@st.fragment(run_every=...)` s'exécute, DANS le
        # script extérieur -- un redémarrage scopé au fragment ne repasse
        # jamais par cette ligne, donc ne pourrait jamais activer le tick.
        # Seul un vrai redémarrage complet relit `en_cours` et réarme le
        # tick avec un intervalle réel.
        st.rerun()

    if stopper:
        ss["stop_demande"] = True

    if effacer:
        ss.pop("resultat", None)
        ss.pop("reglages", None)
        st.rerun()

    # --- graphes ---
    with col_graphe:
        if not fonction_choisie:
            return

        tab_3d, tab_2d, tab_run = st.tabs(["🌐 Plot 3D", "🗺️ Plot 2D", "📊 Run Graph"])

        # Le calcul DE lui-même (et le Run Graph, plus bas) fonctionnent à
        # N'IMPORTE QUELLE dimension (2 à 10) -- c'est déjà le cas, rien à
        # changer ici. Mais Plot 3D/Plot 2D, EUX, ne s'affichent QUE si la
        # dimension le permet vraiment (2) : un graphe ne peut montrer que
        # 2 variables à la fois -- une "tranche" (autres dimensions
        # fixées à 0) a été essayée puis explicitement écartée (demandé) :
        # ces deux graphes doivent rester cachés au-delà de dim=2, plutôt
        # que d'afficher quelque chose qui ne représente pas fidèlement la
        # fonction réelle.
        if n_dim == 2:
            X, Y, Z = grille(func_name, resolution, n_dim)

        with tab_3d:
            if n_dim != 2:
                st.caption("ℹ️ The 3D surface is only shown in dimension 2.")
            else:
                # Aperçu, calcul en direct ET résultat final passent tous les
                # trois par le MÊME composant maison (voir live_view.py),
                # avec la MÊME `key=` -- plus jamais st.plotly_chart pour ce
                # graphe. Avant : st.plotly_chart pour l'aperçu/résultat, le
                # composant "live" seulement pendant le calcul -- basculer
                # entre les deux remontait une iframe différente à chaque
                # fois, donc une caméra par défaut à chaque Start et à
                # chaque fin de calcul. En gardant UN SEUL composant tout du
                # long, un pivot fait à la souris (aperçu, en direct, ou
                # résultat) n'est plus jamais perdu.
                if en_cours and ss.get("derniere_frame") is not None:
                    _, population_gen = ss["derniere_frame"]
                elif resultat_a_jour and show_swarm:
                    population_gen = resultat.populations[-1]
                else:
                    population_gen = None   # aperçu : pas encore de population
                afficher_surface_live(
                    func_name, X, Y, Z,
                    population=population_gen,
                    resolution=resolution, wireframe=wireframe, show_optimum=show_optima,
                    n_dim=n_dim, key="graphe_3d",
                )

        with tab_2d:
            if n_dim == 2:
                fig2 = contour_2d_figure(func_name, X, Y, Z, show_optimum=show_optima)
                st.plotly_chart(fig2, width="stretch", key="graphe_2d")
            else:
                st.caption("ℹ️ The 2D contour is only shown in dimension 2.")

        with tab_run:
            # Comme le Plot 3D et le Plot 2D, le Run Graph est maintenant
            # visible pendant le calcul aussi -- pas seulement une fois
            # terminé (voir docs/04k) : il se remplit génération par
            # génération à partir de `ss["historique_run"]`, alimenté dans
            # la boucle plus haut.
            historique = ss.get("historique_run") or {}
            if resultat_a_jour:
                fig_run = run_graph_figure(
                    resultat.fitness_min, resultat.fitness_mean, resultat.fitness_max,
                    resultat.convergence, resultat.fonction, resultat.dimension,
                )
                st.plotly_chart(fig_run, width="stretch", key="graphe_run")
            elif en_cours and historique.get("min"):
                fig_run = run_graph_figure(
                    historique["min"], historique["mean"], historique["max"],
                    historique["convergence"], FUNCTIONS[func_name].name, n_dim,
                )
                st.plotly_chart(fig_run, width="stretch", key="graphe_run")
            else:
                st.info("Run the algorithm (**Start** button) to see the Run Graph.")


zone_resultat()
