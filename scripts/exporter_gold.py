"""Exporte la table Gold conforme vers un CSV prêt pour Power BI."""
from pathlib import Path

import duckdb

RACINE = Path(__file__).resolve().parent.parent

con = duckdb.connect(str(RACINE / "data" / "warehouse.duckdb"), read_only=True)
sortie = RACINE / "data" / "gold_ventes.csv"
con.execute(
    f"COPY (SELECT * FROM gold_ventes ORDER BY id_vente) "
    f"TO '{sortie}' (HEADER, DELIMITER ',')"
)
nb, ca, panier = con.execute(
    "SELECT count(*), round(sum(montant_total), 2), "
    "round(avg(montant_total), 2) FROM gold_ventes"
).fetchone()
print(f"Export Power BI : {nb} lignes -> {sortie.name}")
print(f"Chiffre d'affaires total : {ca:,.2f} MAD | Panier moyen : {panier:,.2f} MAD")
print("\nChiffre d'affaires par ville :")
for ville, total, lignes in con.execute(
    "SELECT ville, round(sum(montant_total), 2), count(*) FROM gold_ventes "
    "GROUP BY ville ORDER BY 2 DESC"
).fetchall():
    print(f"  {ville:<14} {lignes:>4} ventes   {total:>12,.2f} MAD")
