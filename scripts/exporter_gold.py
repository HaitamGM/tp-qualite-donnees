"""Exporte la table Gold conforme vers un CSV prêt pour Power BI."""
from pathlib import Path

import duckdb

RACINE = Path(__file__).resolve().parent.parent

con = duckdb.connect(str(RACINE / "data" / "warehouse.duckdb"), read_only=True)
sortie = RACINE / "data" / "gold_ventes.csv"
con.execute(
    f"COPY (SELECT * FROM gold_ventes ORDER BY ligne_id) "
    f"TO '{sortie}' (HEADER, DELIMITER ',')"
)
nb, factures, ca = con.execute(
    "SELECT count(*), count(distinct facture), round(sum(montant_total), 2) "
    "FROM gold_ventes"
).fetchone()
print(f"Export Power BI : {nb} lignes -> {sortie.name}")
print(f"Chiffre d'affaires total : {ca:,.2f} GBP | {factures} factures | "
      f"Panier moyen par facture : {ca / factures:,.2f} GBP")
print("\nChiffre d'affaires par pays (top 6) :")
for pays, total, lignes in con.execute(
    "SELECT pays, round(sum(montant_total), 2), count(*) FROM gold_ventes "
    "GROUP BY pays ORDER BY 2 DESC LIMIT 6"
).fetchall():
    print(f"  {pays:<16} {lignes:>6} lignes   {total:>12,.2f} GBP")
