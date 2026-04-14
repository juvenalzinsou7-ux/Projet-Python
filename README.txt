Projet : SahelSound Records – Gestion de catalogue (Python console)
===================================================================

Contenu
- main.py : point d’entrée, menus console.
- label.py : logique métier (chargement JSON, recherche, ajouts).
- analyse.py : statistiques Pandas et export rapport.csv.
- catalogue.json : données persistantes (12 artistes).
- rapport.csv : généré à la demande depuis le menu Statistiques.

Prérequis
- Python 3.10+ recommandé.
- Dépendance : pandas (`pip install pandas`).

Lancer l’application
1) (Optionnel) créer un environnement virtuel :
   python -m venv .venv && .\.venv\Scripts\activate
2) Installer les dépendances :
   pip install pandas
3) Démarrer :
   python main.py

Fonctionnement des menus
- Consulter : liste, recherche (nom/genre), détail par ID.
- Ajouter un artiste : saisie ID/nom/genre/pays (+ albums initiaux éventuels). Sauvegarde immédiate.
- Ajouter un album : cibler un artiste par ID puis saisir titre/année/streams.
- Statistiques : top 5 streams, moyennes par genre, nombre d’albums par année, export rapport.csv (UTF‑8‑SIG).
- Quitter : termine l’application.

Contraintes respectées
- Mode console uniquement, aucune variable globale.
- Persistance JSON entre les exécutions.
- Gestion d’erreurs de saisie et messages clairs.
- Docstrings sur les fonctions clés.

Extension possible
- Ajout d’un graphique (matplotlib) des streams par genre : à coder dans analyse.py si besoin.
