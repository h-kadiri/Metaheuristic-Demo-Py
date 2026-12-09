# Metaheuristic Demo (Python)

An interactive web app that runs **Differential Evolution (DE)** with
[`mealpy`](https://github.com/thieu1995/mealpy) on classic benchmark functions,
and lets you watch the population converge toward the minimum, live, in 2D and 3D.

Inspired by the Java *MetaheuristicDemo* project, but intentionally simple:
the focus is on `mealpy` and the `DE` algorithm.

| Component | Choice |
|---|---|
| Algorithm | `mealpy` — `DE` (`OriginalDE`) |
| Benchmark functions | `core/functions.py` — Sphere, Rastrigin, Ackley |
| Plots | `plotly` (3D surface, 2D contour, run graph), `matplotlib` |
| Interface | `streamlit` |

## Features

- **Configurable function**: Sphere, Rastrigin or Ackley, in 2 to 10 dimensions.
- **Tunable DE parameters**: population size, number of generations,
  F (mutation amplitude), CR (crossover rate), random seed.
- **Stop conditions**: total evaluations, run time, no improvement,
  convergence, located optimal score or coordinate.
- **Live visualization** while the algorithm runs:
  - 🌐 **Plot 3D** — rotatable surface with the population moving on it
  - 🗺️ **Plot 2D** — contour map with the population
  - 📊 **Run Graph** — best-so-far, min, mean and max fitness per generation
- **Controls**: Start / Stop / Clear, show the known optimum, wireframe mode,
  grid resolution and animation speed.

## Requirements

- Python 3.14 (tested on macOS, Apple Silicon)
- VS Code with the **Python** extension (`ms-python.python`) — recommended

## Setup

```bash
bash setup_env.sh
```

This creates a `.venv` virtual environment and installs every dependency.
In VS Code, the project is already configured to use `.venv/bin/python`
(`.vscode/settings.json`).

## Run

```bash
source .venv/bin/activate
python run_de.py        # command line: one DE run, prints the result
streamlit run app.py    # web interface, opens at http://localhost:8501
```

> If you get `ModuleNotFoundError: No module named 'mealpy'`, Streamlit is
> running from your global Python instead of the virtual environment.
> Activate `.venv` first (your prompt should show `(.venv)`), or run
> `.venv/bin/python -m streamlit run app.py`.

## Project structure

| File / folder | Role |
|---|---|
| `app.py` | Streamlit interface |
| `core/functions.py` | benchmark functions (formula, domain, known minimum) |
| `core/engine.py` | `run_de(...)` and `iterer_de(...)`: wrap `mealpy` and return a clean result |
| `live_view.py` | live 3D surface rendering during a run |
| `plots.py` | 3D surface, 2D contour and run graph figures |
| `components/live_surface3d/` | custom Streamlit component for the live 3D plot |
| `run_de.py` | command-line script |
| `assets/` | generated plots (not tracked by git) |
| `PLAN.md` | step-by-step development plan |

## Installation note (Python 3.14)

`mealpy 3.0.3` wrongly declares `numpy<=1.26.0` in its metadata, and numpy 1.26
has no wheel for Python 3.14. It is therefore installed with `--no-deps`
(its code works fine with numpy 2.5). See `requirements.txt` and `setup_env.sh`.
