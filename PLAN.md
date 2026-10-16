# Plan du projet — DE (mealpy) + interface Streamlit

## Objectif

Une petite **application web locale** (Streamlit) qui :

1. laisse choisir une **fonction de test** et régler les paramètres de
   **Differential Evolution (DE)** ;
2. lance l'optimisation avec **mealpy** ;
3. affiche le **meilleur résultat trouvé** et le **graphe de convergence**
   (+ un aperçu 2D de la fonction quand c'est possible).

Version volontairement **simple** : on se concentre sur `mealpy` et l'algo `DE`.
Pas de portage fidèle de l'appli Java, pas de bibliothèque de fonctions externe.

## Bibliothèques réellement utilisées

| Lib | Rôle |
|---|---|
| **mealpy** | l'algorithme **DE** (`mealpy.evolutionary_based.DE.OriginalDE`) et ses graphes |
| **streamlit** | l'interface (menus, boutons, affichage) — `streamlit run app.py` |
| **matplotlib** | les graphes (mealpy s'en sert ; on s'en sert aussi pour le contour 2D) |
| **numpy** | calcul sur des tableaux de nombres (dépendance de mealpy ; on l'utilise dans les fonctions de test) |

*(`opfunu`, `scipy`, `pandas` sont installés mais on ne s'en servira pas
directement. On ne les désinstalle pas, ça ne gêne pas.)*

## Structure finale du projet

```
metaheuristic-demo-py/
├── core/
│   ├── __init__.py        # rend "core" importable
│   ├── functions.py       # 3+ fonctions de test (Sphere, Rastrigin, Ackley…)
│   └── engine.py          # run_de(...) : enveloppe mealpy, renvoie un résultat propre
├── run_de.py              # script terminal : lance DE une fois, imprime, sauve un graphe   [Étape 1]
├── app.py                 # l'interface Streamlit                                            [Étape 2]
├── assets/                # graphes générés (PNG)
├── docs/
│   ├── 00-environnement.md
│   ├── 01-fonctions-et-DE.md
│   └── 02-interface-streamlit.md
├── PLAN.md   README.md   requirements.txt   setup_env.sh
```

---

## Étape 0 — Environnement ✅ (fait, vérifié le 2026-09-10)

venv `.venv/`, install de `mealpy` / `streamlit` / `matplotlib` / `numpy`,
projet dans `~/dev/metaheuristic-demo-py` (hors iCloud), VS Code configuré.
Test : DE tourne, `mealpy 3.0.3`. Détails : `docs/00-environnement.md`.

---

## Étape 1 — DE qui tourne, en ligne de commande ✅ (fait le 2026-09-10)

**But :** DE (via mealpy) optimise une fonction de test, affiche le meilleur
point trouvé, et sauve le graphe de convergence — lancé depuis le terminal.

**Résultat :** `python run_de.py` → Sphere-2D, meilleure valeur ≈ 4e-19,
`assets/convergence.png` créé (courbe qui plonge vers 0). Explications
détaillées : `docs/01-fonctions-et-DE.md`.

**Fichiers créés**

| Fichier | Contenu |
|---|---|
| `core/__init__.py` | vide (rend le dossier importable) |
| `core/functions.py` | 3 fonctions : **Sphere**, **Rastrigin**, **Ackley**. Pour chacune : la formule (numpy), son domaine `[borne_min, borne_max]`, son minimum connu (0 à l'origine). Un dictionnaire `FUNCTIONS` pour les retrouver par nom. |
| `core/engine.py` | `run_de(func_name, n_dim=2, pop_size=50, epoch=100, wf=0.8, cr=0.9)` : construit le `problem` mealpy, crée `OriginalDE`, appelle `.solve()`, renvoie un objet résultat simple (meilleure solution, meilleure fitness, liste de convergence, objet mealpy complet). |
| `run_de.py` | appelle `run_de("sphere", n_dim=2)`, imprime le résultat, sauve `assets/convergence.png`. |

**Notions Python abordées**

- `import` et modules ; `from mealpy import ...`
- une **fonction** : `def nom(paramètres): ... return valeur`
- **numpy** : `np.array`, calcul vectorisé (`x**2`, `np.sum`, `np.cos`), pourquoi c'est mieux qu'une boucle
- un **dictionnaire** comme registre : `FUNCTIONS = {"sphere": ..., "rastrigin": ...}`
- une **dataclass** (`@dataclass`) pour ranger le résultat
- **arguments nommés** et valeurs par défaut
- lire l'objet mealpy : `model.g_best.solution`, `model.g_best.target.fitness`, `model.history`
- lancer un script : `python run_de.py`

**Vérification :** `python run_de.py` → meilleur ≈ 0 pour Sphere, et
`assets/convergence.png` montre une courbe qui descend.

**Document produit :** `docs/01-fonctions-et-DE.md` — c'est quoi DE en clair,
c'est quoi chaque fonction de test, explication **ligne par ligne** de
`functions.py` et `engine.py`.

---

## Étape 2 — L'interface Streamlit ✅ (fait le 2026-09-10)

**But :** la même chose, pilotée depuis une page web avec menus et bouton.

**Résultat :** `streamlit run app.py` → barre latérale (fonction, dimension,
population, epoch, F, CR, seed) + bouton « Lancer DE » → métriques + graphe de
convergence (matplotlib, échelle log). Testé en headless (`AppTest`).
Explications : `docs/02-interface-streamlit.md`.

**Fichier créé :** `app.py`

- **barre latérale** : `st.selectbox` (fonction), `st.slider` (dimension 2→10,
  taille de population, générations), `st.slider` (F = `wf`, CR = `cr`)
- **zone principale** : bouton `st.button("Lancer DE")` → appelle
  `run_de(...)` → affiche la meilleure solution, la meilleure fitness
  (`st.metric`), le graphe de convergence
- **bonus si dimension = 2** : contour de la fonction avec le point trouvé

**Notions Python / Streamlit**

- **le modèle clé** : le script `app.py` est **ré-exécuté du début à chaque
  interaction** (chaque clic, chaque changement de menu)
- `import streamlit as st`
- un widget **renvoie une valeur** : `n_dim = st.slider("Dimension", 2, 10, 2)`
- `st.sidebar` pour ranger les réglages
- `if st.button("Lancer"):` → bloc exécuté seulement au clic
- afficher : `st.write`, `st.metric`, `st.pyplot(fig)`, `st.image(...)`
- lancer : `streamlit run app.py` (ouvre le navigateur)

**Vérification :** `streamlit run app.py` → on choisit Sphere, on clique
Lancer, on voit le résultat et le graphe.

**Document produit :** `docs/02-interface-streamlit.md` — le modèle
« ré-exécution », chaque widget, explication ligne par ligne de `app.py`.

---

## Étape 3 — Finitions (une sous-étape par échange)

Cible confirmée : reproduire l'esprit du *Plot3D* de l'appli Java —
**surface 3D pivotable à la souris** + **animation de la recherche** au fil des
générations. Outil : **Plotly** (`st.plotly_chart`).

> **Note (2026-09-16) :** le dossier `docs/` (un fichier détaillé par
> sous-étape) a été retiré -- trop de temps passé à les rédiger pour peu
> de valeur ajoutée. Ce tableau (`PLAN.md`) est désormais la SEULE trace
> du travail effectué ; les liens `docs/...` ci-dessous sont historiques
> et ne pointent plus vers rien.

| Sous-étape | Amélioration | Notions | Doc | État |
|---|---|---|---|---|
| **3a** | garder le résultat affiché après un changement de curseur | `st.session_state` | `docs/03a-session-state.md` | ✅ 2026-09-10 |
| **3b** | **contour 2D** de la fonction + meilleur point (dimension = 2) — échauffement pour la 3D | `numpy.linspace`/`meshgrid`, `ax.contourf`, `@st.cache_data` | `docs/03b-contour-2d.md` | ✅ 2026-09-10 |
| **3c** | **surface 3D Plotly**, pivotable/zoomable à la souris, avec le meilleur point posé dessus (dimension = 2) | `plotly.graph_objects`, `Surface`, `Scatter3d`, `st.plotly_chart` | `docs/03c-surface-3d.md` | ✅ 2026-09-10 |
| **3d** | **animation** : le meilleur point se déplace sur la surface au fil des générations, bouton ▶ Lecture + curseur | `mealpy` `history.list_global_best`, Plotly `frames` / `updatemenus` / `sliders`, compréhension de liste | `docs/03d-animation.md` | ✅ 2026-09-10 |
| **3e** | panneau « Affichage » (= Control Panel Java) : Show Optima, Wireframe, GridResolution, Speed(ms) | `go.Surface(hidesurface, contours)`, widgets hors du `if button` | `docs/03e-panneau-affichage.md` | ✅ 2026-09-11 |
| **3f** | organisation en onglets `st.tabs` (*Surface 3D · Contour 2D · Convergence*) | `st.tabs`, `with tab:` | `docs/03f-onglets.md` | ✅ 2026-09-11 |
| **3g** | conditions d'arrêt (= Stop Conditions Java) : Total Evaluations, Run Time, No Improvement, Objectif atteint | `mealpy.Termination` (max_fe/max_time/max_early_stop), boucle `solve()` reproduite à la main pour l'objectif atteint | `docs/03g-conditions-arret.md` | ✅ 2026-09-11 |
| **3h** | **points multiples** : toute la population (pas juste le meilleur) animée, en essaim de points oranges qui se resserre vers l'optimum | `save_population`, nouvelle trace `Scatter3d` + `frames`/`traces=[...]` étendus, case à cocher « Afficher toute la population » | `docs/03h-points-multiples.md` | ✅ 2026-09-11 |
| **3i** | **Run Graph** : Min/Mean/Max/BestInPop/BestOfRun par génération (parité avec le `PopulationQualityLineGraph` Java), légende cliquable, échelle log en bonus | statistiques `agent.target.fitness` par génération, `go.Scatter` multi-traces | `docs/03i-run-graph.md` | ✅ 2026-09-14 |
| **3j** | **valeurs par défaut** alignées sur le vrai code Java (CR, seed, Show Optima, GridResolution, Speed, Total Evaluations, Run Time, No Improvement) | lecture directe du code source Java (`DifferentialEvolution.java`, `GenerateGrid.java`, `stopcondition/*.java`) | `docs/03j-valeurs-par-defaut-java.md` | ✅ 2026-09-14 |
| **3k** | **bug** : le point/essaim étaient invisibles (z-fighting avec le maillage de la surface) — corrigé en soulevant légèrement les marqueurs | rendu 3D WebGL, `z_offset` | `docs/03k-points-invisibles-zfighting.md` | ✅ 2026-09-14 |
| **3l** | **3 Stop Conditions manquantes** : Convergence (Evaluations), Located Optimal Coordinate, Located Optimal Score — ajoutées à l'identique de Java (égalité stricte comprise), « Objectif atteint » gardé à part comme notre ajout | boucle maison généralisée (`_solve_avec_conditions_maison`), `deque(maxlen=...)` | `docs/03l-conditions-arret-completes.md` | ✅ 2026-09-14 |
| **3m** | **simplification** : retrait de l'UI d'« Objectif atteint », de l'« Échelle log (Run Graph) » et du texte d'accompagnement des Stop Conditions — le panneau ne montre plus que les 6 cases Java, sans commentaire. Capacités gardées en Python (`run_de(target_epsilon=...)`, `run_graph_figure(log_scale=...)`), juste retirées de l'interface | — | `docs/03m-simplification-interface.md` | ✅ 2026-09-14 |
| **3n** | retrait de la **barre de couleur** (Surface 3D + Contour 2D) : absente de l'appli Java sur les deux vues | `go.Surface(showscale=False)`, `ax.contourf(...)` sans `fig.colorbar(...)` | — | ✅ 2026-09-14 |
| **3o** | **aperçu de la fonction avant "Start"** (3D/2D/Run Graph), Lecture/Pause renommés Start/Stop, menu **Algorithme** (DE seul, structurel), bloc **Optimization Control** (Start/Stop/Clear) après les Conditions d'arrêt, option **"Choisir"** par défaut (fonction ET algorithme) | `trajectoire=None` en mode aperçu, `resultat_a_jour`, `pret_a_lancer` | `docs/03o-apercu-algorithme-startstop.md` | ✅ 2026-09-15 |
| **3p** | **contrôle unique** : plus de Start/Stop ni de curseur DANS le graphe 3D (retour à un résultat statique) ; Optimization Control rapproché des onglets (zone principale, plus la sidebar) ; "?" retiré du menu Algorithme | `surface_3d_resultat_figure` (remplace `surface_3d_animation_figure` + `surface_3d_figure`), `st.rerun()` après Start | `docs/03p-controle-unique-optimization-control.md` | ✅ 2026-09-15 |
| **3q** | diagnostic « Start ne fait rien » (en fait si — l'arrondi à 5 décimales cachait le changement réel) ; retrait du bloc de valeurs chiffrées, remplacé par un bandeau de confirmation `st.success(...)` | comparaison de deux runs consécutifs, `st.success` | `docs/03q-diagnostic-start-et-retrait-valeurs.md` | ✅ 2026-09-15 |
| **3r** | **vraie progression en direct** (comme Java) : `run_de` devient un générateur (`iterer_de`) qui cède l'état après CHAQUE génération, affiché en direct via `st.empty()` + `time.sleep(vitesse)` ; Speed(ms) de retour ; Optimization Control déplacé dans une colonne à gauche du graphe | générateurs Python (`yield`/`StopIteration.value`), `st.empty()`, `st.columns([1,3])` | `docs/03r-progression-en-direct.md` | ✅ 2026-09-15 |
| **3s** | **fin du saut en haut de page** au clic sur Start (tout le bloc résultat passe dans un `@st.fragment`) + **transition douce** entre deux générations (`Plotly transition`), sans perdre le principe d'une image par itération | `@st.fragment`, `st.rerun(scope="fragment")` (+ repli sécurisé), `fig.update_layout(transition=...)` | `docs/03s-fragment-fluidite-et-scroll.md` | ✅ 2026-09-15 |
| **3t** | **bug de fraîcheur** : les réglages (epoch, etc.) pouvaient être périmés dans le fragment lors d'un Start — corrigé en lisant `st.session_state` par clé À L'INTÉRIEUR du fragment plutôt que les variables de fermeture. Plus de `st.rerun()` du tout (mise à jour directe des variables locales + `st.empty()`) | `key=` sur chaque widget, lecture `st.session_state.k_xxx` dans `zone_resultat()` | `docs/03t-staleness-fragment-session-state.md` | ✅ 2026-09-15 |
| **3u** | **vrai Stop** qui interrompt le calcul À TOUT MOMENT (plus de boucle bloquante : avance d'UNE génération par "tick" via `run_every`) ; page plus compacte (descriptions retirées) ; `uirevision` pour la fluidité de la caméra 3D | `st.fragment(run_every=...)`, `doit_arreter` (nouvelle condition d'arrêt dans `iterer_de`), `uirevision` Plotly | `docs/03u-stop-reel-et-page-compacte.md` | ✅ 2026-09-15 |
| **3v** | retrait du **bandeau d'état** (dernière description restante) ; fluidité accrue via une **grille allégée** (100×100 au lieu de la résolution choisie) pendant le calcul seulement | `min(resolution, 100)` pendant `en_cours`, `transition_ms` à 90 % | `docs/03v-retrait-bandeau-et-fluidite.md` | ✅ 2026-09-15 |
| **3w** | encore plus de fluidité : grille en direct réduite à 60×60, et surtout une **`key=` stable** sur `st.plotly_chart` (Streamlit met à jour le même composant au lieu de le recréer à chaque tick) | `key="graphe_3d"` identique sur les 3 variantes (aperçu/direct/résultat) | `docs/03w-fluidite-cle-stable-et-grille-legere.md` | ✅ 2026-09-15 |
| **3x** | boutons **"⚙️ Configure"** (Fonction + Algorithme, comme Java) : les réglages DE sont masqués tant qu'on ne clique pas dessus | `st.sidebar.popover(...)` | `docs/03x-boutons-configure.md` | ✅ 2026-09-15 |
| **3y** | panneau **"Affichage"** déplacé de la barre latérale à juste en dessous d'Optimization Control ; bloc (Optimization Control + Affichage) rendu **étroit et collé à gauche** (contre la barre latérale) pour laisser l'essentiel de la place aux graphes ; titre renommé **"Metaheuristic Demo"** | `st.columns([1, 3])`, widgets Affichage déplacés dans le fragment | `docs/03y-centrage-et-titre.md` | ✅ 2026-09-15 |
| **3z** | bloc de contrôle **encore plus étroit** (`[1, 4]`, était `[1, 3]`) ; titre remonté (`padding-top` réduit) ; coupure de mots propre pour "Optimization Control" (CSS `word-break: normal`) ; tooltip "?" retiré sur Speed(ms) | CSS injecté via `st.markdown(..., unsafe_allow_html=True)` | `docs/03z-encore-plus-a-gauche.md` | ✅ 2026-09-15 |
| **4a** | `layout="wide"` (supprime l'immense marge vide du mode "centered" par défaut) ; libellés (Show Optima, Afficher toute la population...) qui ne sont plus jamais tronqués avec "..." ; titre détaché, plus haut et centré | `st.set_page_config(layout="wide")`, CSS ciblant `stMarkdownContainer` | `docs/04a-layout-wide-et-troncature.md` | ✅ 2026-09-15 |
| **4b** | interface entièrement en **anglais** (barre latérale, Optimization Control, Display, onglets, titres/légendes des graphes) -- code, commentaires et `docs/` restent en français | traduction des libellés `st.*` et des titres Plotly/Matplotlib | `docs/04b-interface-en-anglais.md` | ✅ 2026-09-15 |
| **4c** | légende du Run Graph déplacée **sous** le graphe (chevauchait le titre) | `legend=dict(orientation="h", yanchor="top", y=-0.18, ...)` | `docs/04c-legende-run-graph-en-bas.md` | ✅ 2026-09-15 |
| **4d** | légende du Plot 2D (Matplotlib) déplacée sous le graphe, comme le Run Graph ; onglets renommés "Surface 3D"/"Contour 2D" → **"Plot 3D"/"Plot 2D"** | `ax.legend(bbox_to_anchor=(0.5, -0.12), ...)`, `fig.subplots_adjust(bottom=...)` | `docs/04d-legende-contour-et-renommage-onglets.md` | ✅ 2026-09-16 |
| **4e** | population toujours affichée sur le Plot 3D (plus de case "Show entire population") -- comme en Java, où ce nuage de points n'est pas optionnel (`GenerateGrid.java` : `particleNumber`/`QUEUE_SIZE`, sans interrupteur) | `show_swarm = True` (constante, plus un widget) | `docs/04e-population-toujours-affichee.md` | ✅ 2026-09-16 |
| **4f** | wireframe corrigé pour ressembler au Java (remplissage translucide + maillage dense, au lieu de quasi invisible) ; image de la surface parfaitement stable pendant le calcul (plus de grille allégée 60x60, seuls les points transitionnent) | `opacity` + `contours(size=...)`, réutilisation de la grille mise en cache | `docs/04f-wireframe-fidele-et-image-stable.md` | ✅ 2026-09-16 |
| **4g** | marqueur "best point" retiré (3D + 2D, absent du Java) ; composant Streamlit **maison** (`Plotly.newPlot` une fois + `Plotly.restyle` par tick) pour que la surface 3D en direct reste parfaitement stable, seule la population transitionne -- `st.plotly_chart` ne fait jamais que du `Plotly.newPlot`, redessinant tout à chaque tick | `components/live_surface3d/index.html`, `live_view.py`, protocole `postMessage` (`isStreamlitMessage`) | `docs/04g-retrait-best-point-et-composant-live.md` | ✅ 2026-09-16 |
| **4h** | "Optimization Control" plus compact : boutons Start/Stop/Clear à la taille de leur texte (`width="content"`), colonne encore plus étroite (`[1, 4]`) ; libellés "Affichage" autorisés à revenir à la ligne pour ne plus déborder sur les graphes | `width="content"`, CSS `white-space: normal` sur le `<p>` du libellé | `docs/04h-optimization-control-compact.md` | ✅ 2026-09-16 |
| **4i** | titres "Optimization Control"/"Display" réduits (28px → 17.6px, 1-2 tailles au-dessus du texte courant) | CSS `!important` (la règle Streamlit, plus spécifique, gagnait sinon la cascade) | `docs/04i-titres-plus-petits.md` | ✅ 2026-09-16 |
| **4j** | `live_view.py` : `z_offset` (np.min/np.max sur toute la grille) était recalculé à CHAQUE tick pour rien -- mis en cache, calculé une seule fois par surface | `st.session_state["_z_offset_live"]` | `docs/04j-live-view-z-offset-en-cache.md` | ✅ 2026-09-16 |
| **4k** | Run Graph visible **en direct** pendant le calcul (comme Plot 3D/Plot 2D), plus seulement après Stop -- `iterer_de` cède aussi les stats Min/Mean/Max/BestOfRun de chaque génération | `run_graph_figure(...)` prend des listes brutes ; `ss["historique_run"]` accumulé tick par tick | `docs/04k-run-graph-en-direct.md` | ✅ 2026-09-16 |
| **4l** | Plot 3D et Plot 2D disponibles pour **toute dimension** (2 à 10), plus seulement dim=2 -- affichent une "tranche" selon x₁/x₂ (autres dimensions fixées à 0) | `evaluer_tranche_2d(...)` (core/functions.py), `n_dim` propagé à `compute_grid`/`surface_3d_resultat_figure`/`afficher_surface_live` | `docs/04l-graphes-toutes-dimensions.md` | ✅ 2026-09-16 |
| **4m** | retour en arrière (demandé) : Plot 3D/Plot 2D **cachés** hors dim=2 (un simple message) -- le calcul DE et le Run Graph, eux, continuent de fonctionner à toute dimension (2 à 10) | gating `if n_dim == 2` restauré dans `app.py` | `docs/04m-plots-caches-hors-dimension-2.md` | ✅ 2026-09-16 |
| **4n** | fond du Plot 3D en direct : redevenait **blanc** pendant le calcul (le composant maison n'héritait pas du thème sombre de `st.plotly_chart`) -- fixé en fixant `paper_bgcolor`/`scene.bgcolor`/`font.color` en dur dans `components/live_surface3d/index.html`, aux mêmes valeurs que le thème Streamlit (`#0e1117`) | `#0e1117` | — | ✅ 2026-09-16 |
| **4o** | **bug corrigé** : Plot 3D en direct disparaissait complètement (plus de surface, plus d'interaction) -- le composant maison chargeait Plotly depuis `cdn.plot.ly` (réseau externe, contrairement à `st.plotly_chart` qui l'embarque déjà) ; un raté réseau = composant mort. Fixé en vendorisant `plotly-2.35.2.min.js` en LOCAL dans `components/live_surface3d/`, servi par Streamlit lui-même, sans appel externe | fichier JS local, plus de dépendance réseau à l'exécution | — | ✅ 2026-09-17 |
| **4p** | **caméra 3D jamais réinitialisée** : aperçu, calcul en direct et résultat final utilisent désormais TOUS LES TROIS le même composant maison (`live_view.py`), avec la même `key=` -- plus jamais `st.plotly_chart` pour ce graphe. Avant : `st.plotly_chart` (aperçu/résultat) et le composant "live" (calcul) étaient deux éléments Streamlit différents -- en basculer de l'un à l'autre remontait une iframe différente, donc réinitialisait la caméra, à chaque clic sur Start ET à chaque fin de calcul. Un pivot fait à la souris survit maintenant à Start/Stop, comme demandé | `population=None` (mode aperçu, trace vide plutôt qu'absente -- évite de reconstruire la scène), `Plotly.relayout` pour le titre seul (preview→result) sans toucher la caméra | — | ✅ 2026-09-17 |
| **4p-bis** | **bug** (retour utilisateur) : la rotation à la souris marchait très bien avant "Start" mais restait bloquée PENDANT le calcul -- `Plotly.restyle` (population, à chaque génération) coupe la prise en main de la caméra par Plotly en plein milieu d'un clic-glisser ; à 200ms/génération (Speed par défaut), un clic-glisser humain (>200ms) tombait presque toujours dedans. Corrigé en mettant les mises à jour "en pause" pendant qu'un clic est maintenu sur le graphe, appliquées d'un coup au relâchement -- vérifié : 3 pivots à la souris consécutifs, PENDANT le calcul, à la vitesse par défaut, tous pris en compte | `mousedown`/`mouseup` en phase de capture (`addEventListener(..., true)`, avant tout `stopPropagation()` de Plotly), minuterie de secours (relâchement hors de l'iframe) | — | ✅ 2026-09-17 |
| **4p-ter** | **bug** (retour utilisateur) : avec 4p-bis, la vue REVENAIT à sa position de départ au relâchement du clic. Cause : l'écouteur `mouseup` (phase de capture sur `window`, pour ne rien manquer) se déclenchait AVANT que Plotly ait fini d'enregistrer la nouvelle caméra dans sa propre mise en page interne -- le `restyle` posé "en attente" redessinait donc la scène avec l'ANCIENNE caméra, jamais mise à jour. Corrigé en se branchant sur les évènements PLOTLY eux-mêmes (`plotly_relayouting` pendant le pivot, `plotly_relayout` seulement une fois la caméra RÉELLEMENT enregistrée) au lieu de deviner via mousedown/mouseup bruts -- vérifié : caméra lue juste après relâchement (`_fullLayout.scene.camera.eye`), déjà correcte, stable jusqu'à la fin du calcul | `gd.on("plotly_relayouting"/"plotly_relayout", ...)` (API d'évènements Plotly, posée une fois dans le `.then()` de `Plotly.newPlot`) | — | ✅ 2026-09-17 |
| **4p-quater** | essayé puis ABANDONNÉ (retour utilisateur) : laisser passer UNE mise à jour de la population toutes les 600ms PENDANT le pivot (`THROTTLE_DRAG_MS`), pour ne pas figer l'image -- au lieu d'améliorer les choses, la vue pivotait à peine puis REVENAIT au point de départ, encore pire que la pause totale. Cause : tant que Plotly n'a pas fini le pivot (`plotly_relayout` pas encore reçu), la caméra "vécue" pendant le glissé n'est enregistrée NULLE PART dans la mise en page que Plotly relit pour redessiner après un restyle -- un restyle déclenché EN PLEIN PIVOT, à N'IMPORTE quelle fréquence, redessine donc avec l'ANCIENNE caméra. Retour à la pause TOTALE (4p-ter) : demandé explicitement par l'utilisateur -- pouvoir pivoter entièrement et de façon fiable, quitte à ce que l'image de la population reste figée pendant le geste. Revérifié : caméra stable après relâchement, jusqu'à la fin du calcul | retour à la version 4p-ter (pause totale, `plotly_relayouting`/`plotly_relayout`) | — | ✅ 2026-09-17 |
| **4p-cinq** | retour utilisateur : la pause totale (4p-ter) fonctionne mais fige l'image pendant tout le pivot -- il préfère voir les points avancer même en pivotant, quitte à une qualité moindre. Corrige la VRAIE cause de l'échec de 4p-quater (caméra jamais enregistrée pendant le pivot) plutôt que de l'ignorer : `plotly_relayouting` fournit la caméra "vécue" en direct dans sa charge (`eventdata["scene.camera"]`) -- enregistrée à chaque évènement, puis écrite explicitement (`Plotly.relayout`) juste AVANT chaque restyle de population fait pendant le pivot, avec un drapeau pour que ce relayout "checkpoint" ne soit pas pris pour un vrai relâchement de clic par notre propre écouteur. **Confirmé par l'utilisateur : ça marche** 🎉 | `plotly_relayouting` → `eventdata["scene.camera"]`, `Plotly.relayout` de "checkpoint" + drapeau `ignorerProchainRelayout` | — | ✅ 2026-09-17 |
| **4p-six** | essayé puis ANNULÉ (retour utilisateur) : `THROTTLE_DRAG_MS` descendu de 600ms à 250ms pour plus de fluidité. Résultat CONSTATÉ (vrai clic-glisser) : régression complète -- retour au TOUT PREMIER bug, la caméra ne répond quasiment plus pendant le pivot. Les tests de non-régression de l'agent (drag automatisé unique, rapide) n'avaient rien vu -- ils n'exercent pas assez le chemin "plusieurs mises à jour PENDANT un pivot prolongé" pour révéler le problème. Compris : même avec la bonne caméra (checkpoint), chaque mise à jour perturbe un peu la prise en main de la caméra par Plotly -- à 600ms c'est rare/discret, à 250ms c'est trop fréquent. Revenu à 600ms (dernière valeur confirmée fiable par l'utilisateur) | `THROTTLE_DRAG_MS = 600` (`components/live_surface3d/index.html`) -- toute nouvelle tentative de baisse devra se faire par petits paliers, revérifiés par l'utilisateur avec un VRAI clic-glisser prolongé (pas testable de façon fiable en automatisé, voir 4p-cinq) | — | ✅ 2026-09-17 (retour à l'état stable) |
| **4p-sept** | retour utilisateur (jour suivant) : "je n'arrive plus à pivoter" -- après redémarrage propre + rafraîchissement dur, confirmé que ce n'était PAS une régression de code (testé identique). Puis nouveau retour : "c'est pas fluide du tout". Tentative de fluidité structurelle (`Plotly.update` combinant checkpoint caméra + restyle population en UN appel) -- **détectée par l'agent lui-même AVANT de la montrer** (2 clics-glisser de suite pendant un calcul, caméra relue par script) : régression, caméra retombait à la valeur par défaut. Revenu aux deux appels séparés -- MAIS le même test montrait ENCORE la régression avec le code pourtant identique à la version confirmée fiable. Racine du problème enfin identifiée par INSTRUMENTATION (logs horodatés `console.log` temporaires, retirés ensuite) : Plotly ne fournit une caméra "vivante" fiable qu'**UNE SEULE FOIS par pivot**, tout au début du geste (souvent encore proche du point de départ) -- les `plotly_relayouting` suivants, PENDANT le MÊME pivot, arrivent presque toujours avec une charge VIDE (sans caméra). Tout "checkpoint" fait en cours de geste réutilise donc quasi toujours cette caméra de départ, ramenant la vue en arrière -- quelle que soit la fréquence choisie. Ce n'était pas réglable : Plotly ne fournit simplement pas l'info nécessaire pendant le geste, seulement à la fin (`plotly_relayout`). **Conclusion définitive** : la pause totale pendant le pivot (4p-ter) est la SEULE approche fiable avec cette API -- abandon définitif de toute mise à jour de la population pendant un pivot en cours. Au passage, détecté et corrigé un bug distinct : Plotly déclenche lui-même un faux `plotly_relayouting`/`plotly_relayout` juste après CHAQUE construction de la scène 3D (avant toute action de l'utilisateur) -- ajout d'une fenêtre de grâce (400ms) pour l'ignorer. Revérifié : 3 pivots consécutifs pendant un calcul, tous corrects, caméra stable jusqu'à la fin | retour définitif à la pause totale (plus de `THROTTLE_DRAG_MS`/checkpoint), + fenêtre de grâce `ignorerEvenementsCameraJusqua` contre les faux évènements post-construction | — | ✅ 2026-09-18 |
| **4p-huit** | **refonte architecturale** (demandée après validation explicite du coût/risque par l'utilisateur) : la population n'est plus JAMAIS une trace Plotly -- elle est désormais dessinée sur un **calque `<canvas>` 2D séparé**, posé par-dessus le graphe Plotly (`pointer-events:none`), avec notre propre calcul de projection 3D→2D (matrices vue/projection reconstruites à partir de `scene._scene.camera.matrix`, `dataScale`, `fovy`/`zNear`/`zFar` -- tous lus en DIRECT sur l'objet Plotly interne, à CHAQUE image via `requestAnimationFrame`, jamais via un évènement). Plotly ne gère plus QUE la surface et le marqueur "known minimum" -- jamais touché pendant un calcul, donc le pivot n'est PLUS JAMAIS perturbé, ET la population peut enfin bouger en continu, y compris pendant qu'on pivote. Toute la mécanique de pause/checkpoint des tentatives 4p-bis à 4p-sept devient obsolète et est supprimée. **Validation rigoureuse avant livraison** : la projection a été calibrée en comparant, à l'écran, un cercle-test calculé par notre formule à la position RÉELLE du marqueur "known minimum" (rendu nativement par Plotly) -- alignement parfait vérifié sous 3 angles de caméra différents (vue par défaut, quasi zénithale, oblique extrême) avant de considérer la fonctionnalité correcte. Fiabilité de la rotation revérifiée aussi (3 pivots consécutifs pendant un calcul, aucun retour en arrière) | calque `<canvas>` (`components/live_surface3d/index.html`), pipeline `dataScale` → `camera.matrix` → projection perspective (`fovy`), boucle `requestAnimationFrame` continue, calibration par marqueur de référence -- **aucun changement côté Python** (`live_view.py` envoyait déjà les bonnes données) | — | ✅ 2026-09-18 |
| 4p-neuf | sur le calque 2D (4p-huit), ajout d'une **animation 3D** du déplacement de la population : au lieu de "sauter" d'une génération à l'autre, les points interpolent leurs coordonnées x/y/z RÉELLES (pas leur position écran) entre position de départ et cible, durée ajustée automatiquement sur le rythme réel des ticks | `positionInterpolee(...)`, `populationDepart`/`populationArrivee`/`transitionDuree` | — | ✅ 2026-09-18 (puis abandonné avec 4p-huit, voir 4p-dix) |
| **4p-dix** | **le calque 2D entier (4p-huit/4p-neuf) abandonné, sur demande explicite de l'utilisateur** : "ce n'est pas du tout ce que je voulais... reviens à juste avant le calque 2D". Diagnostic mené avant l'abandon (retour utilisateur "je ne vois pas de réelles itérations, revient au départ où l'image figeait") : instrumentation précise (chronométrage de 148 réceptions de données pendant une séquence de pivots) n'a trouvé AUCUNE coupure prolongée côté réception -- l'hypothèse la plus probable était une convergence déjà atteinte (piège dans lequel l'agent est lui-même tombé deux fois pendant les tests, avec Sphere ET Rastrigin aux réglages par défaut) plutôt qu'un vrai bug de rendu. Plutôt que de continuer à itérer sur une piste que l'utilisateur ne voulait plus, retour PUR ET SIMPLE à la version d'avant le calque (4p-sept : population en trace Plotly `scatter3d`, pause totale pendant un pivot) -- revérifié : 2 pivots consécutifs pendant un calcul, caméra stable, aucune régression | retour intégral à la version 4p-sept de `components/live_surface3d/index.html` -- **aucun changement côté Python** | — | ✅ 2026-09-18 (état stable retenu) |
| **4p-onze** | **bug corrigé** (retour utilisateur : "ça marche uniquement avec la sphère et seulement quand je commence avec"). Root cause trouvée par instrumentation (écouteur de diagnostic posé sur `plotly_relayouting`/`plotly_relayout`, comparé avant/après un changement de fonction) : `attacherEcouteursCamera(gd)` ne posait les écouteurs qu'**une seule fois pour toute la page** (drapeau `ecouteursCameraPrets`), en pensant que `gd` (le même `<div id="plot">`) restait valable pour toujours. Faux : chaque `Plotly.newPlot` (déclenché par un changement de fonction/résolution/wireframe/Show Optima) fait un `purge` interne qui réinitialise le système d'évènements de Plotly -- prouvé : un écouteur posé AVANT un changement de fonction ne reçoit plus RIEN après. Conséquence concrète : dès qu'on quittait la toute première fonction chargée, `dragEnCours` ne passait plus jamais à `true`, la pause pendant le pivot ne s'activait plus, et les restyle de population recommençaient à couper la caméra en plein geste -- exactement le tout premier bug (4p-bis), réapparu silencieusement à chaque changement de fonction. Corrigé en retirant le drapeau "une seule fois" : les écouteurs sont maintenant reposés à CHAQUE reconstruction de la scène. Revérifié : Rastrigin → Ackley → Sphere → calcul lancé → pivot pendant l'exécution, caméra stable, écouteur de diagnostic confirme la réception des évènements après le changement | `attacherEcouteursCamera` (`components/live_surface3d/index.html`) -- suppression du drapeau `ecouteursCameraPrets` | — | ✅ 2026-09-18 |
| 4q | choix de la variante DE (`JADE`, `SHADE`…), export CSV, onglet Journal | dict de classes, `st.download_button` | — | à faire (si voulu) |

**Limite (comme l'appli Java) :** la 2D/3D d'une fonction ne se dessine
qu'en **dimension 2**. Au-delà, on ne montre que le Run Graph (courbe de
convergence), qui lui fonctionne à toute dimension. (Étape 4l avait
tenté d'afficher une tranche x₁/x₂ au-delà de dim=2 -- revenu en arrière
à l'étape 4m, sur demande : mieux vaut ne rien montrer qu'un affichage
partiel.)

**Nécessite** que `core/engine.py` renvoie, en plus, la **trajectoire** du
meilleur point par génération (pour 3d) — petite extension à faire en 3d.

---

## Méthode de travail

- **Une étape par échange.** J'explique → on écrit le(s) fichier(s) → tu lances
  la vérification → tu me dis → étape suivante.
- Chaque étape a **son document dans `docs/`** (explications détaillées).
- Si une étape est trop grosse, on la coupe en deux.
- Tu poses autant de questions que tu veux **avant** qu'on écrive une ligne.

## Repères par rapport à l'appli Java

| Java (MetaheuristicDemo) | Ici |
|---|---|
| un algorithme choisi dans un menu | `mealpy`, focalisé sur **DE** (`OriginalDE`) |
| une fonction de benchmark | `core/functions.py` (Sphere, Rastrigin, Ackley…) |
| bouton « Start » + conditions d'arrêt | paramètres DE + bouton « Lancer » (Streamlit) |
| onglets Plot2D / Run Graph / Run Log | graphe de convergence (+ contour 2D) dans Streamlit |
| la fenêtre Swing | la page web Streamlit (`streamlit run app.py`) |
