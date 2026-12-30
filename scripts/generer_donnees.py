"""Génère le jeu de ventes brutes (couche Bronze).

Usage : python scripts/generer_donnees.py [propre|erreurs|anciennes]
"""
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

VILLES = ["Tanger", "Tétouan", "Martil", "Chefchaouen", "Larache"]
PRODUITS = {
    "Ordinateur portable": (4500, 12000),
    "Smartphone": (1500, 9000),
    "Tablette": (1200, 4500),
    "Écran": (900, 3500),
    "Casque audio": (250, 1800),
    "Imprimante": (700, 2800),
    "Clavier": (150, 900),
    "Souris": (80, 600),
}
NB_LIGNES = 250


def generer(mode: str) -> pd.DataFrame:
    rng = random.Random(20261230)
    maintenant = datetime.now().replace(second=0, microsecond=0)
    decalage = timedelta(days=10) if mode == "anciennes" else timedelta(0)
    lignes = []
    for i in range(1, NB_LIGNES + 1):
        produit = rng.choice(list(PRODUITS))
        bas, haut = PRODUITS[produit]
        lignes.append(
            {
                "id_vente": i,
                "client_id": f"C{rng.randint(1, 80):03d}",
                "produit": produit,
                "ville": rng.choice(VILLES),
                "quantite": rng.randint(1, 5),
                "prix_unitaire": round(rng.uniform(bas, haut), 2),
                "date_vente": maintenant - decalage - timedelta(minutes=rng.randint(5, 1100)),
            }
        )
    df = pd.DataFrame(lignes)
    if mode == "erreurs":
        df.loc[1, "client_id"] = None          # complétude
        df.loc[2, "prix_unitaire"] = -150.00   # validité (prix)
        df.loc[3, "ville"] = "Paris"           # validité (ville hors référentiel)
        df.loc[4, "quantite"] = 0              # validité (quantité)
        df = pd.concat([df, df.iloc[[0]]], ignore_index=True)  # doublon d'id
    return df


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "propre"
    if mode not in {"propre", "erreurs", "anciennes"}:
        raise SystemExit(f"Mode inconnu : {mode} (propre | erreurs | anciennes)")
    sortie = Path(__file__).resolve().parent.parent / "data" / "ventes_brutes.csv"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    donnees = generer(mode)
    donnees.to_csv(sortie, index=False)
    print(f"Mode {mode} : {len(donnees)} lignes écrites dans {sortie.name}")
    print(f"Vente la plus récente : {donnees['date_vente'].max()}")
