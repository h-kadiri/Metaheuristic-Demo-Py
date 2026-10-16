from dataclasses import dataclass
from typing import Callable

import numpy as np


# Les fonctions elles-mêmes
def sphere(x):
    """Somme des carrés :  f(x) = x1^2 + x2^2 + ..."""
    x = np.asarray(x, dtype=float)        # S'assurer que x est un tableau numpy de flottants
    return float(np.sum(x ** 2))          # x ** 2 élève CHAQUE coordonnée au carré, np.sum additionne


def rastrigin(x):
    """f(x) = 10*n + somme( xi^2 - 10*cos(2*pi*xi) )"""
    x = np.asarray(x, dtype=float)
    n = x.size                            # nombre de coordonnées (la dimension)
    return float(10 * n + np.sum(x ** 2 - 10 * np.cos(2 * np.pi * x)))


def ackley(x):
    """f(x) = -20*exp(-0.2*sqrt(moyenne(xi^2))) - exp(moyenne(cos(2*pi*xi))) + 20 + e"""
    x = np.asarray(x, dtype=float)
    n = x.size
    somme_carres = np.sum(x ** 2)
    somme_cos = np.sum(np.cos(2 * np.pi * x))
    terme1 = -20.0 * np.exp(-0.2 * np.sqrt(somme_carres / n))
    terme2 = -np.exp(somme_cos / n)
    return float(terme1 + terme2 + 20.0 + np.e)   # np.e = 2.718...


# Une "fiche" pour décrire une fonction : son nom, la fonction, son domaine
@dataclass
class BenchmarkFunction:
    name: str            # nom affichable, ex. "Sphere"
    func: Callable       # la fonction Python à minimiser
    lower: float         # borne basse, la même pour chaque coordonnée
    upper: float         # borne haute
    best_known: float = 0.0   # valeur minimale connue (0 pour nos 3, atteinte à l'origine)


# Le "registre" : un dictionnaire nom -> fiche, pour retrouver une fonction
# par une simple chaîne de caractères (utile pour un menu déroulant plus tard)
FUNCTIONS = {
    "sphere":    BenchmarkFunction("Sphere",    sphere,    -5.12,   5.12),
    "rastrigin": BenchmarkFunction("Rastrigin", rastrigin, -5.12,   5.12),
    "ackley":    BenchmarkFunction("Ackley",    ackley,    -32,     32),
}


def evaluer_tranche_2d(bf, x1, x2, n_dim):
    return float(bf.func([x1, x2] + [0.0] * (n_dim - 2)))


# Petit test : on ne l'exécute QUE si on lance ce fichier directement
# (python core/functions.py). Il ne s'exécute pas quand le fichier est importé.
if __name__ == "__main__":
    for key, bf in FUNCTIONS.items():
        valeur_a_l_origine = bf.func(np.zeros(3))   # f([0, 0, 0])
        print(f"{bf.name:10}  f(origine) = {valeur_a_l_origine:.6f}   "
              f"(minimum connu : {bf.best_known})   domaine [{bf.lower}, {bf.upper}]")
