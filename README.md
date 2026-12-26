# DashboardAero26

Dashboard aéronautique interactif (Streamlit, Pandas, Plotly) protégé par une page de connexion.
Il analyse 600 vols : KPI, retards, routes, flotte, carburant, CO₂, corrélations et carte des flux.

## Fichiers
- `app.py` : l'application
- `flights_aero.csv` : les données
- `requirements.txt` : les bibliothèques

## Installation (Windows, Python 3.12)
Ouvrir un terminal dans le dossier du projet :

    py -3.12 -m pip install -r requirements.txt

## Lancement

    py -3.12 -m streamlit run app.py

Les identifiants se modifient en haut de `app.py` (`USERNAME` et `PASSWORD`).

## Déploiement
Sur https://share.streamlit.io : choisir le dépôt GitHub, le fichier `app.py`,
puis Python 3.12 dans les paramètres avancés.
