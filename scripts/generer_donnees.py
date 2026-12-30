"""Prépare la couche Bronze à partir du jeu de données réel Online Retail II.

Source : UCI Machine Learning Repository, « Online Retail II »
(transactions réelles d'un détaillant en ligne britannique,
décembre 2010 à décembre 2011, 541 910 lignes de facture).
Nous utilisons l'extrait de novembre 2011 : 84 711 lignes réelles,
conservé tel quel dans data/source_online_retail_nov2011.csv.gz.

Usage : python scripts/generer_donnees.py [propre|erreurs|anciennes]
- propre    : l'extrait réel, ingéré maintenant ;
- erreurs   : l'extrait réel + 6 anomalies volontaires ;
- anciennes : l'extrait réel, mais ingéré il y a 10 jours
              (pour tester le contrôle de fraîcheur Soda).
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "data" / "source_online_retail_nov2011.csv.gz"


def preparer(mode: str) -> pd.DataFrame:
    brut = pd.read_csv(SOURCE, dtype={"Invoice": str, "StockCode": str})
    maintenant = datetime.now().replace(second=0, microsecond=0)
    ingestion = maintenant - timedelta(days=10) if mode == "anciennes" else maintenant
    df = pd.DataFrame(
        {
            "ligne_id": range(1, len(brut) + 1),
            "facture": brut["Invoice"],
            "code_produit": brut["StockCode"],
            "description": brut["Description"],
            "quantite": brut["Quantity"],
            "date_facture": pd.to_datetime(brut["InvoiceDate"]),
            "prix_unitaire": brut["Price"],
            "client_id": brut["Customer ID"],
            "pays": brut["Country"],
            "date_ingestion": ingestion,
        }
    )
    if mode == "erreurs":
        df.loc[1, "facture"] = None                    # complétude
        df.loc[2, "quantite"] = 999999                 # validité (quantité aberrante)
        df.loc[3, "prix_unitaire"] = -150.00           # validité (prix négatif)
        df.loc[4, "pays"] = "Atlantis"                 # validité (pays hors référentiel)
        df.loc[5, "date_facture"] = pd.Timestamp("2020-01-01")  # cohérence temporelle
        df = pd.concat([df, df.iloc[[0]]], ignore_index=True)   # doublon de ligne_id
    return df


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "propre"
    if mode not in {"propre", "erreurs", "anciennes"}:
        raise SystemExit(f"Mode inconnu : {mode} (propre | erreurs | anciennes)")
    sortie = RACINE / "data" / "ventes_brutes.csv"
    donnees = preparer(mode)
    donnees.to_csv(sortie, index=False)
    print(f"Mode {mode} : {len(donnees)} lignes réelles écrites dans {sortie.name}")
    print(f"Période des factures : {donnees['date_facture'].min()} -> "
          f"{donnees['date_facture'].max()}")
    print(f"Date d'ingestion du lot : {donnees['date_ingestion'].iloc[0]}")
