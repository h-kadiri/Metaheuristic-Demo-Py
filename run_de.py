from core.engine import run_de

# Réglages : change ces valeurs librement et relance le script
FONCTION  = "sphere"     # "sphere", "rastrigin" ou "ackley"
DIMENSION = 2
POP_SIZE  = 50
EPOCH     = 100

# On lance l'optimisation
resultat = run_de(FONCTION, n_dim=DIMENSION, pop_size=POP_SIZE, epoch=EPOCH, seed=42)

# On affiche le résultat
print(f"Fonction         : {resultat.fonction}  (dimension {resultat.dimension})")
print(f"Meilleur point   : {[round(v, 5) for v in resultat.meilleure_solution]}")
print(f"Meilleure valeur : {resultat.meilleure_valeur:.3e}   (on vise 0)")
print(f"Generations      : {len(resultat.convergence)}")

# On sauve le graphe de convergence (fourni par mealpy) dans assets/
resultat.modele.history.save_global_best_fitness_chart(
    filename="assets/convergence",   # mealpy ajoutera l'extension
    exts=(".png",),                  # seulement le PNG (pas le PDF)
    verbose=False,
)
print("Graphe sauve     : assets/convergence.png")
