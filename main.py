"""
Application console pour gérer le catalogue du label SahelSound Records.

Menus :
1. Consulter le catalogue
2. Ajouter un artiste
3. Ajouter un album à un artiste
4. Statistiques et rapport CSV
5. Quitter
"""

from __future__ import annotations

from pathlib import Path

from label import (
    ajouter_album,
    ajouter_artiste,
    charger_catalogue,
    lister_artistes,
    rechercher_artiste,
    sauvegarder_catalogue,
    trouver_artiste_par_id,
)

BASE_DIR = Path(__file__).parent
CATALOGUE_PATH = BASE_DIR / "catalogue.json"
RAPPORT_PATH = BASE_DIR / "rapport.csv"


def prompt_int(message: str, min_val: int | None = None) -> int:
    """Demande un entier à l'utilisateur avec validation."""
    while True:
        try:
            value = int(input(message))
            if min_val is not None and value < min_val:
                print(f"Entrez une valeur >= {min_val}.")
                continue
            return value
        except ValueError:
            print("Entrée invalide, veuillez saisir un entier.")


def pause() -> None:
    input("\nAppuyez sur Entrée pour continuer...")


def afficher_tous(catalogue) -> None:
    print("\n--- Catalogue complet ---")
    for art in lister_artistes(catalogue):
        print(
            f"{art['id']} - {art['nom']} ({art['genre']}, {art['pays']}) "
            f"{art['nb_albums']} album(s)"
        )
    if not catalogue:
        print("Catalogue vide.")
    pause()


def afficher_detail_artiste(catalogue) -> None:
    identifiant = input("ID de l'artiste (ex: ART-003) : ").strip()
    artiste = trouver_artiste_par_id(catalogue, identifiant)
    if not artiste:
        print("Artiste introuvable.")
        pause()
        return
    print(f"\n{artiste['nom']} - {artiste['genre']} - {artiste['pays']}")
    albums = artiste.get("albums", [])
    if not albums:
        print("Aucun album pour l'instant.")
    else:
        for al in albums:
            print(
                f"- {al['titre']} ({al['annee']}) "
                f"- {al['streams']:,} streams".replace(",", " ")
            )
    pause()


def sous_menu_consulter(catalogue) -> None:
    while True:
        print(
            "\n1) Afficher tous les artistes\n"
            "2) Rechercher par nom\n"
            "3) Rechercher par genre\n"
            "4) Détail d'un artiste (par ID)\n"
            "0) Retour"
        )
        choix = input("Choix : ").strip().lstrip("\ufeff")
        if choix == "":
            continue
        if choix == "1":
            afficher_tous(catalogue)
        elif choix == "2":
            terme = input("Nom ou fragment : ")
            resultats = rechercher_artiste(catalogue, "nom", terme)
            for art in resultats:
                print(f"{art['id']} - {art['nom']} ({art['genre']})")
            if not resultats:
                print("Aucun artiste trouvé.")
            pause()
        elif choix == "3":
            genre = input("Genre : ")
            resultats = rechercher_artiste(catalogue, "genre", genre)
            for art in resultats:
                print(f"{art['id']} - {art['nom']} ({art['genre']})")
            if not resultats:
                print("Aucun artiste trouvé.")
            pause()
        elif choix == "4":
            afficher_detail_artiste(catalogue)
        elif choix == "0":
            return
        else:
            print("Choix invalide.")


def ajouter_nouvel_artiste(catalogue) -> None:
    print("\n--- Ajout d'un artiste ---")
    identifiant = input("ID (ex: ART-013) : ").strip()
    nom = input("Nom de scène : ").strip()
    genre = input("Genre musical : ").strip()
    pays = input("Pays d'origine : ").strip()
    nb_albums = prompt_int("Nombre d'albums à ajouter maintenant (0 par défaut) : ", 0)

    albums = []
    for i in range(nb_albums):
        print(f"Album #{i+1}")
        titre = input("Titre : ").strip()
        annee = prompt_int("Année : ", 1)
        streams = prompt_int("Streams : ", 0)
        albums.append({"titre": titre, "annee": annee, "streams": streams})

    artiste = {
        "id": identifiant,
        "nom": nom,
        "genre": genre,
        "pays": pays,
        "albums": albums,
    }
    try:
        ajouter_artiste(catalogue, artiste)
        sauvegarder_catalogue(catalogue, CATALOGUE_PATH)
        print("Artiste ajouté et sauvegardé.")
    except Exception as exc:  # pylint: disable=broad-except
        print(f"Erreur: {exc}")
    pause()


def ajouter_un_album(catalogue) -> None:
    print("\n--- Ajout d'un album ---")
    identifiant = input("ID de l'artiste cible : ").strip()
    titre = input("Titre de l'album : ").strip()
    annee = prompt_int("Année : ", 1)
    streams = prompt_int("Streams : ", 0)
    album = {"titre": titre, "annee": annee, "streams": streams}
    try:
        ajouter_album(catalogue, identifiant, album)
        sauvegarder_catalogue(catalogue, CATALOGUE_PATH)
        print("Album ajouté et sauvegardé.")
    except Exception as exc:  # pylint: disable=broad-except
        print(f"Erreur: {exc}")
    pause()


def afficher_df(df, titre: str) -> None:
    print(f"\n--- {titre} ---")
    if df.empty:
        print("Aucune donnée.")
    else:
        print(df.to_string(index=False))


def sous_menu_stats(catalogue) -> None:
    try:
        import analyse
    except ImportError:
        print("Le module pandas est requis pour les statistiques.")
        print("Installez pandas avec 'pip install pandas' puis relancez.")
        pause()
        return

    while True:
        print(
            "\n1) Top 5 artistes par streams\n"
            "2) Moyenne des streams par genre\n"
            "3) Nombre d'albums par année\n"
            "4) Exporter rapport.csv\n"
            "0) Retour"
        )
        choix = input("Choix : ").strip().lstrip("\ufeff")
        if choix == "":
            continue

        try:
            df = analyse.catalogue_en_dataframe(catalogue)
        except Exception as exc:  # pylint: disable=broad-except
            print(f"Erreur: {exc}")
            pause()
            continue

        if choix == "1":
            afficher_df(analyse.top5_streams(df), "Top 5")
            pause()
        elif choix == "2":
            afficher_df(analyse.moyenne_streams_par_genre(df), "Streams moyens par genre")
            pause()
        elif choix == "3":
            afficher_df(analyse.nombre_albums_par_annee(df), "Albums par année")
            pause()
        elif choix == "4":
            try:
                chemin = analyse.exporter_rapport_csv(catalogue, RAPPORT_PATH)
                print(f"rapport.csv généré : {chemin}")
            except Exception as exc:  # pylint: disable=broad-except
                print(f"Erreur: {exc}")
            pause()
        elif choix == "0":
            return
        else:
            print("Choix invalide.")


def menu_principal() -> None:
    try:
        catalogue = charger_catalogue(CATALOGUE_PATH)
    except FileNotFoundError:
        print("catalogue.json introuvable. Un nouveau catalogue vide sera créé.")
        catalogue = []
        sauvegarder_catalogue(catalogue, CATALOGUE_PATH)
    except Exception as exc:  # pylint: disable=broad-except
        print(f"Erreur de chargement du catalogue: {exc}")
        return

    while True:
        print(
            "\n=== SahelSound Records ===\n"
            "1) Consulter le catalogue\n"
            "2) Ajouter un artiste\n"
            "3) Ajouter un album\n"
            "4) Statistiques & rapport\n"
            "5) Quitter"
        )
        choix = input("Choix : ").strip().lstrip("\ufeff")
        if choix == "":
            continue
        if choix == "1":
            sous_menu_consulter(catalogue)
        elif choix == "2":
            ajouter_nouvel_artiste(catalogue)
        elif choix == "3":
            ajouter_un_album(catalogue)
        elif choix == "4":
            sous_menu_stats(catalogue)
        elif choix == "5":
            print("À bientôt !")
            break
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    menu_principal()
