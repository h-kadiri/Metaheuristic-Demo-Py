import math
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from mealpy import FloatVar, DE

# Import qui fonctionne des deux façons de lancer :
#   - depuis la racine du projet  (python run_de.py)      -> "from core.functions"
#   - ce fichier lancé directement (python core/engine.py) -> "from functions"
try:
    from core.functions import FUNCTIONS
except ModuleNotFoundError:
    from functions import FUNCTIONS


@dataclass
class ResultatDE:
    fonction: str                 # nom de la fonction testée
    dimension: int                # nombre de variables
    meilleure_solution: list      # le meilleur point trouvé, ex. [0.001, -0.002]
    meilleure_valeur: float       # f(meilleure_solution) : plus c'est proche de 0, mieux c'est
    convergence: list             # meilleure valeur connue à CHAQUE génération (= "BestOfRun" du Run Graph Java)
    trajectoire_best: list        # [x1, x2, ...] du MEILLEUR point à chaque génération (pour l'animation)
    populations: list             # TOUTE la population à chaque génération : populations[gen][individu] = [x1, x2, ...]
    fitness_min: list             # min de f(x) DANS la population, à chaque génération (= "Min" / "BestInPop")
    fitness_mean: list            # moyenne de f(x) dans la population, à chaque génération (= "Mean")
    fitness_max: list             # max de f(x) dans la population, à chaque génération (= "Max")
    generations_effectuees: int   # peut être < epoch si une condition d'arrêt a déclenché tôt
    arret: str                    # pourquoi ça s'est arrêté : "epoch" / "objectif atteint" / "mealpy (FE/TB/ES)"
    modele: Any = field(repr=False)   # l'objet mealpy complet, gardé pour tracer ses graphes
                                      # (repr=False : on ne l'affiche pas quand on imprime le résultat)


def _construire_resultat(bf, n_dim, model, g_best, arret):
    """Transforme l'historique mealpy (model.history) en ResultatDE -- la
    même extraction, qu'on soit passé par la boucle native de mealpy ou par
    notre générateur `iterer_de`."""
    trajectoire = [
        [float(v) for v in agent.solution]
        for agent in model.history.list_global_best
    ]
    populations = [
        [[float(v) for v in agent.solution] for agent in generation]
        for generation in model.history.list_population
    ]
    fitness_min, fitness_mean, fitness_max = [], [], []
    for generation in model.history.list_population:
        fitnesses = [agent.target.fitness for agent in generation]
        fitness_min.append(float(min(fitnesses)))
        fitness_mean.append(float(sum(fitnesses) / len(fitnesses)))
        fitness_max.append(float(max(fitnesses)))

    return ResultatDE(
        fonction=bf.name,
        dimension=n_dim,
        meilleure_solution=[float(v) for v in g_best.solution],
        meilleure_valeur=float(g_best.target.fitness),
        convergence=[float(v) for v in model.history.list_global_best_fit],
        trajectoire_best=trajectoire,
        populations=populations,
        fitness_min=fitness_min,
        fitness_mean=fitness_mean,
        fitness_max=fitness_max,
        generations_effectuees=len(model.history.list_global_best_fit),
        arret=arret,
        modele=model,
    )


def iterer_de(func_name, n_dim=2, pop_size=50, epoch=100, wf=0.8, cr=0.9, seed=None,
              max_fe=None, max_time=None, max_no_improve_eval=None, target_epsilon=None,
              convergence_window=None, stop_located_score=False, stop_located_coordinate=False,
              doit_arreter=None):
    
    bf = FUNCTIONS[func_name]

    problem = {
        "obj_func": bf.func,
        "bounds": FloatVar(lb=[bf.lower] * n_dim, ub=[bf.upper] * n_dim),
        "minmax": "min",
        "log_to": None,
        "save_population": True,
    }

    termination = {}
    if max_fe:
        termination["max_fe"] = int(max_fe)
    if max_time:
        termination["max_time"] = float(max_time)
    if max_no_improve_eval:
        # mealpy compte en GÉNÉRATIONS, pas en évaluations brutes -> on convertit
        termination["max_early_stop"] = max(1, math.ceil(max_no_improve_eval / pop_size))
    termination = termination if termination else None

    model = DE.OriginalDE(epoch=epoch, pop_size=pop_size, wf=wf, cr=cr)

    model.check_problem(problem, seed)
    model.check_mode_and_workers("single", None)
    model.check_termination("start", termination, None)
    model.initialize_variables()
    model.before_initialization(None)
    model.initialization()
    model.after_initialization()
    model.before_main_loop()

    # "Convergence (Evaluations)" : une fenêtre glissante des dernières
    # fitnesses évaluées, tous individus confondus -> comme la LinkedList<Double>
    # queue de EvaluationConvergenceStopCondition.java.
    fenetre = deque(maxlen=convergence_window) if convergence_window else None
    if fenetre is not None:
        fenetre.extend(agent.target.fitness for agent in model.pop)

    origine = [0.0] * n_dim

    arret = "epoch"                          # hypothèse par défaut : on ira jusqu'au bout
    for epoch_num in range(1, model.epoch + 1):
        debut = time.perf_counter()
        model.evolve(epoch_num)                                          # 1 génération de DE
        pop_temp, model.g_best = model.update_global_best_agent(model.pop)
        if model.sort_flag:
            model.pop = pop_temp
        model.track_optimize_step(model.pop, epoch_num, time.perf_counter() - debut)

        # Statistiques de fitness de CETTE génération -- les mêmes valeurs
        # que celles extraites après coup par `_construire_resultat` à
        # partir de `model.history`, mais calculées ICI pour permettre
        # d'afficher le Run Graph EN DIRECT, pas seulement une fois le
        # calcul terminé (voir app.py, onglet "Run Graph").
        fitnesses_gen = [agent.target.fitness for agent in model.pop]
        stats_gen = (
            float(min(fitnesses_gen)),           # Min / BestInPop
            float(sum(fitnesses_gen) / len(fitnesses_gen)),   # Mean
            float(max(fitnesses_gen)),           # Max
            float(model.g_best.target.fitness),  # BestOfRun (meilleur jusqu'ici)
        )

        # <- ICI qu'on cède l'état de CETTE génération à qui nous consomme
        yield (
            epoch_num,
            [float(v) for v in model.g_best.solution],
            [[float(v) for v in agent.solution] for agent in model.pop],
            stats_gen,
        )

        if fenetre is not None:
            fenetre.extend(agent.target.fitness for agent in model.pop)
            if len(fenetre) == fenetre.maxlen and len(set(fenetre)) == 1:
                arret = "Convergence (Evaluations)"
                break

        if target_epsilon is not None and model.g_best.target.fitness <= target_epsilon:
            arret = "objectif atteint"
            break

        if stop_located_score and model.g_best.target.fitness == bf.best_known:
            arret = "Located Optimal Score"
            break

        if stop_located_coordinate and [float(v) for v in model.g_best.solution] == origine:
            arret = "Located Optimal Coordinate"
            break

        if model.check_termination("end", None, epoch_num):              # conditions natives mealpy
            arret = "mealpy (FE/TB/ES)"
            break

        if doit_arreter is not None and doit_arreter():
            arret = "Stop (utilisateur)"
            break

    model.track_optimize_process()
    return _construire_resultat(bf, n_dim, model, model.g_best, arret)


def run_de(func_name, n_dim=2, pop_size=50, epoch=100, wf=0.8, cr=0.9, seed=None,
           max_fe=None, max_time=None, max_no_improve_eval=None, target_epsilon=None,
           convergence_window=None, stop_located_score=False, stop_located_coordinate=False):
    generateur = iterer_de(
        func_name, n_dim=n_dim, pop_size=pop_size, epoch=epoch, wf=wf, cr=cr, seed=seed,
        max_fe=max_fe, max_time=max_time, max_no_improve_eval=max_no_improve_eval,
        target_epsilon=target_epsilon, convergence_window=convergence_window,
        stop_located_score=stop_located_score, stop_located_coordinate=stop_located_coordinate,
    )
    # On "vide" le générateur sans se servir des valeurs intermédiaires (on
    # veut juste le résultat final) -- Python range le "return" du
    # générateur dans StopIteration.value quand il se termine.
    while True:
        try:
            next(generateur)
        except StopIteration as fin:
            return fin.value


# Petit test direct : python core/engine.py
if __name__ == "__main__":
    print("--- sans condition d'arrêt particulière ---")
    r = run_de("sphere", n_dim=2, epoch=50, seed=42)
    print(f"{r.fonction} (dim {r.dimension}) -> meilleure valeur = {r.meilleure_valeur:.3e}")
    print(f"  générations : {r.generations_effectuees}/50  (arrêt : {r.arret})")

    print()
    print("--- avec 'objectif atteint', epsilon large (doit s'arrêter tôt) ---")
    r2 = run_de("sphere", n_dim=2, epoch=200, seed=42, target_epsilon=0.5)
    print(f"  générations : {r2.generations_effectuees}/200  (arrêt : {r2.arret})")
    print(f"  meilleure valeur = {r2.meilleure_valeur:.4f}  (<= 0.5 ? {r2.meilleure_valeur <= 0.5})")

    print()
    print("--- avec 'No Improvement' = 300 évaluations ---")
    r3 = run_de("rastrigin", n_dim=2, epoch=300, seed=42, pop_size=30, max_no_improve_eval=300)
    print(f"  générations : {r3.generations_effectuees}/300  (arrêt : {r3.arret})")

    print()
    print("--- iterer_de(...) directement : progression generation par generation ---")
    gen = iterer_de("sphere", n_dim=2, epoch=10, seed=42)
    try:
        while True:
            num, point, pop, stats_gen = next(gen)
            print(f"  génération {num:3d} : meilleur point = {[round(v, 4) for v in point]}, "
                  f"population = {len(pop)} individus, stats (min/mean/max/best) = "
                  f"{tuple(round(v, 4) for v in stats_gen)}")
    except StopIteration as fin:
        r4 = fin.value
        print(f"  -> résultat final : {r4.meilleure_valeur:.3e}")
