"""Validation des données entrantes (Bronze) avec Great Expectations.

Les seuils sont adaptés aux données réelles Online Retail II :
annulations (factures « C... »), quantités négatives et clients
manquants existent dans la source ; ils seront traités par dbt,
mais le lot entrant doit rester dans des bornes plausibles.

Code de sortie 0 si les 11 attentes sont respectées, 1 sinon :
le pipeline s'arrête alors avant la transformation.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("GX_ANALYTICS_ENABLED", "false")

import great_expectations as gx
import pandas as pd

PAYS_AUTORISES = [
    "Australia", "Austria", "Belgium", "Channel Islands", "Cyprus",
    "Czech Republic", "Denmark", "EIRE", "Finland", "France", "Germany",
    "Hong Kong", "Italy", "Japan", "Malta", "Netherlands", "Norway",
    "Poland", "Portugal", "Spain", "Sweden", "Switzerland",
    "United Kingdom", "Unspecified",
]


def main() -> int:
    chemin = Path(__file__).resolve().parent.parent / "data" / "ventes_brutes.csv"
    df = pd.read_csv(chemin, dtype={"facture": str, "code_produit": str})
    df["date_facture"] = pd.to_datetime(df["date_facture"])

    contexte = gx.get_context(mode="ephemeral")
    source = contexte.data_sources.add_pandas("bronze")
    actif = source.add_dataframe_asset(name="ventes_brutes")
    lot = actif.add_batch_definition_whole_dataframe("lot_complet").get_batch(
        batch_parameters={"dataframe": df}
    )

    suite = contexte.suites.add(gx.ExpectationSuite(name="ventes_bronze"))
    attentes = [
        gx.expectations.ExpectTableRowCountToBeBetween(min_value=50000, max_value=100000),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="ligne_id"),
        gx.expectations.ExpectColumnValuesToBeUnique(column="ligne_id"),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="facture"),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="code_produit"),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="quantite", min_value=-2000, max_value=20000),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="prix_unitaire", min_value=0, max_value=10000),
        gx.expectations.ExpectColumnValuesToBeInSet(
            column="pays", value_set=PAYS_AUTORISES),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="date_facture",
            min_value=pd.Timestamp("2011-11-01"),
            max_value=pd.Timestamp("2011-12-01")),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="client_id", mostly=0.70),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="description", mostly=0.99),
    ]
    for attente in attentes:
        suite.add_expectation(attente)

    resultat = lot.validate(suite)
    stats = resultat.statistics
    for res in resultat.results:
        etat = "PASS" if res.success else "FAIL"
        print(f"[{etat}] {res.expectation_config.type} "
              f"({res.expectation_config.kwargs.get('column', 'table')})")
    print(f"\nGreat Expectations : {stats['successful_expectations']}/"
          f"{stats['evaluated_expectations']} attentes respectées")
    if resultat.success:
        print("Données Bronze ACCEPTÉES -> passage à dbt")
        return 0
    print("Données Bronze REJETÉES -> pipeline interrompu, alerte au Data Engineer")
    return 1


if __name__ == "__main__":
    sys.exit(main())
