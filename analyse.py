"""
Analyses statistiques du catalogue avec Pandas.

Toutes les fonctions acceptent un catalogue (liste de dictionnaires) ou
un DataFrame déjà aplati.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd

from label import Catalogue


def catalogue_en_dataframe(catalogue: Catalogue) -> pd.DataFrame:
    """Aplati le catalogue en un DataFrame album-par-ligne."""
    lignes: List[Dict] = []
    for artiste in catalogue:
        for album in artiste.get("albums", []):
            lignes.append(
                {
                    "id": artiste.get("id"),
                    "nom": artiste.get("nom"),
                    "genre": artiste.get("genre"),
                    "pays": artiste.get("pays"),
                    "titre": album.get("titre"),
                    "annee": album.get("annee"),
                    "streams": album.get("streams"),
                }
            )
    return pd.DataFrame(lignes)


def top5_streams(df: pd.DataFrame) -> pd.DataFrame:
    """Top 5 des artistes par streams cumulés."""
    agg = (
        df.groupby(["id", "nom", "genre", "pays"])["streams"]
        .sum()
        .reset_index()
        .sort_values("streams", ascending=False)
        .head(5)
    )
    return agg


def moyenne_streams_par_genre(df: pd.DataFrame) -> pd.DataFrame:
    """Moyenne des streams par genre musical."""
    return (
        df.groupby("genre")["streams"]
        .mean()
        .reset_index()
        .rename(columns={"streams": "streams_moyens"})
        .sort_values("streams_moyens", ascending=False)
    )


def nombre_albums_par_annee(df: pd.DataFrame) -> pd.DataFrame:
    """Nombre d'albums sortis par année."""
    return (
        df.groupby("annee")
        .size()
        .reset_index(name="nb_albums")
        .sort_values("annee")
    )


def generer_rapport(catalogue: Catalogue) -> Dict[str, pd.DataFrame]:
    """Calcule les différentes vues statistiques."""
    df = catalogue_en_dataframe(catalogue)
    if df.empty:
        raise ValueError("Catalogue vide, pas de statistiques à calculer.")
    return {
        "top5": top5_streams(df),
        "moyennes_genre": moyenne_streams_par_genre(df),
        "albums_par_annee": nombre_albums_par_annee(df),
    }


def exporter_rapport_csv(catalogue: Catalogue, chemin_csv: Path | str) -> Path:
    """
    Exporte un rapport multi-sections dans un CSV (UTF-8 avec BOM).
    Chaque section est précédée d'un titre commenté.
    """
    rapport = generer_rapport(catalogue)
    chemin = Path(chemin_csv)
    with chemin.open("w", encoding="utf-8-sig", newline="") as f:
        f.write("# Top 5 artistes par streams\n")
        rapport["top5"].to_csv(f, index=False)
        f.write("\n# Streams moyens par genre\n")
        rapport["moyennes_genre"].to_csv(f, index=False)
        f.write("\n# Nombre d'albums par annee\n")
        rapport["albums_par_annee"].to_csv(f, index=False)
    return chemin
