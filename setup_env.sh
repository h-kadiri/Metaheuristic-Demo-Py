#!/usr/bin/env bash
# Recrée l'environnement depuis zéro. À lancer depuis la racine du projet :
#   bash setup_env.sh
set -e

python3 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip setuptools wheel

# 1) cœur scientifique + interface (wheels Python 3.14 disponibles)
./.venv/bin/pip install \
    numpy==2.5.3 scipy==1.18.1 matplotlib==3.11.1 pandas==3.0.5 \
    streamlit==1.63.0 plotly==7.0.0

# 2) mealpy SANS ses dépendances (voir requirements.txt pour le pourquoi)
./.venv/bin/pip install --no-deps mealpy==3.0.3

echo
echo "OK. Activer l'environnement :  source .venv/bin/activate"
echo "Tester DE en ligne de commande :  python run_de.py"
echo "Lancer l'interface (étape 2)   :  streamlit run app.py"
