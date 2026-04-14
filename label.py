"""
Logique métier pour le catalogue du label musical.

Toutes les fonctions sont pures (pas de variables globales) et se contentent
de manipuler les structures de données Python (listes/dictionnaires).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

Catalogue = List[Dict[str, Any]]
Artiste = Dict[str, Any]
Album = Dict[str, Any]


def charger_catalogue(chemin: Path | str) -> Catalogue:
    """Charge et retourne les données du catalogue depuis un fichier JSON."""
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("Le catalogue doit être une liste JSON.")
            return data
    except FileNotFoundError:
        raise
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON invalide dans {chemin}") from exc


def sauvegarder_catalogue(data: Catalogue, chemin: Path | str) -> None:
    """Écrit les données du catalogue dans le fichier JSON cible."""
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def lister_artistes(catalogue: Catalogue) -> List[Dict[str, Any]]:
    """Retourne une vue résumée des artistes."""
    return [
        {
            "id": art.get("id"),
            "nom": art.get("nom"),
            "genre": art.get("genre"),
            "pays": art.get("pays"),
            "nb_albums": len(art.get("albums", [])),
        }
        for art in catalogue
    ]


def _match(valeur: str, recherche: str) -> bool:
    return recherche.lower() in valeur.lower()


def rechercher_artiste(
    catalogue: Catalogue, critere: str, valeur: str
) -> List[Artiste]:
    """Recherche par nom ou genre (insensible à la casse)."""
    if critere not in {"nom", "genre"}:
        raise ValueError("Critère invalide : utiliser 'nom' ou 'genre'.")
    return [art for art in catalogue if _match(str(art.get(critere, "")), valeur)]


def trouver_artiste_par_id(catalogue: Catalogue, id_artiste: str) -> Optional[Artiste]:
    """Retourne l'artiste correspondant à l'identifiant fourni."""
    for art in catalogue:
        if str(art.get("id")).lower() == id_artiste.lower():
            return art
    return None


def _valider_artiste(artiste: Artiste) -> None:
    champs = ["id", "nom", "genre", "pays", "albums"]
    for champ in champs:
        if champ not in artiste:
            raise ValueError(f"Champ manquant pour l'artiste : {champ}")
    if not isinstance(artiste["albums"], list):
        raise ValueError("Le champ 'albums' doit être une liste.")


def _valider_album(album: Album) -> None:
    champs = ["titre", "annee", "streams"]
    for champ in champs:
        if champ not in album:
            raise ValueError(f"Champ manquant pour l'album : {champ}")
    if not isinstance(album["annee"], int) or album["annee"] <= 0:
        raise ValueError("L'année doit être un entier positif.")
    if not isinstance(album["streams"], int) or album["streams"] < 0:
        raise ValueError("Les streams doivent être un entier >= 0.")


def ajouter_artiste(catalogue: Catalogue, artiste: Artiste) -> None:
    """Ajoute un artiste après validation et vérification d'unicité de l'id."""
    _valider_artiste(artiste)
    if trouver_artiste_par_id(catalogue, artiste["id"]):
        raise ValueError(f"Un artiste avec l'id {artiste['id']} existe déjà.")
    catalogue.append(artiste)


def ajouter_album(catalogue: Catalogue, id_artiste: str, album: Album) -> None:
    """Ajoute un album à l'artiste ciblé."""
    _valider_album(album)
    artiste = trouver_artiste_par_id(catalogue, id_artiste)
    if not artiste:
        raise LookupError(f"Artiste {id_artiste} introuvable.")
    artiste.setdefault("albums", []).append(album)
