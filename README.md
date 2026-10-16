# metaheuristic-demo-py

Petite application web qui lance **Differential Evolution (DE)** via
[`mealpy`](https://github.com/thieu1995/mealpy) sur des fonctions de test, et
affiche le résultat et le graphe de convergence.

Inspiré du projet Java *MetaheuristicDemo*, mais volontairement simple :
on se concentre sur `mealpy` et l'algo `DE`.

| Brique | Choix |
|---|---|
| Algorithme | `mealpy` — `DE` (`OriginalDE`) |
| Fonctions de test | `core/functions.py` (Sphere, Rastrigin, Ackley…) |
| Graphes | `matplotlib` (via `mealpy`) |
| Interface | `streamlit` (`streamlit run app.py`) |

Le plan détaillé, étape par étape : **`PLAN.md`**.
Les explications de chaque étape : **`docs/`**.

## Prérequis

- Python 3.14 (testé), macOS Apple Silicon
- VS Code + extension **Python** (`ms-python.python`)

## Mise en place

```bash
bash setup_env.sh
```

Puis, dans VS Code : `Cmd+Shift+P` → **Python: Select Interpreter** → coller
`/Users/kadiri/dev/metaheuristic-demo-py/.venv/bin/python`.

## Lancer

```bash
source .venv/bin/activate
python run_de.py        # étape 1 : en ligne de commande
streamlit run app.py    # étape 2 : l'interface web
```

## Structure

| Dossier / fichier | Rôle |
|---|---|
| `core/functions.py` | les fonctions de test (formule, domaine, minimum connu) |
| `core/engine.py` | `run_de(...)` : enveloppe `mealpy`, renvoie un résultat propre |
| `run_de.py` | script terminal (étape 1) |
| `app.py` | interface Streamlit (étape 2) |
| `assets/` | graphes générés |
| `docs/` | un document d'explications par étape |

## Note d'installation (Python 3.14)

`mealpy 3.0.3` déclare à tort `numpy<=1.26.0` dans ses métadonnées ; on l'installe
donc avec `--no-deps` (son code fonctionne avec numpy 2.5). Voir `requirements.txt`,
`setup_env.sh` et `docs/00-environnement.md` §3.
