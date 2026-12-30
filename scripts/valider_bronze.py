"""Validation des données entrantes (Bronze) avec Great Expectations.

Code de sortie 0 si les 8 attentes sont respectées, 1 sinon :
le pipeline s'arrête alors avant la transformation.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("GX_ANALYTICS_ENABLED", "false")

import great_expectations as gx
import pandas as pd

VILLES_AUTORISEES = ["Tanger", "Tétouan", "Martil", "Chefchaouen", "Larache"]


def main() -> int:
    chemin = Path(__file__).resolve().parent.parent / "data" / "ventes_brutes.csv"
    df = pd.read_csv(chemin)

    contexte = gx.get_context(mode="ephemeral")
    source = contexte.data_sources.add_pandas("bronze")
    actif = source.add_dataframe_asset(name="ventes_brutes")
    lot = actif.add_batch_definition_whole_dataframe("lot_complet").get_batch(
        batch_parameters={"dataframe": df}
    )

    suite = contexte.suites.add(gx.ExpectationSuite(name="ventes_bronze"))
    attentes = [
        gx.expectations.ExpectTableRowCountToBeBetween(min_value=1, max_value=100000),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="id_vente"),
        gx.expectations.ExpectColumnValuesToBeUnique(column="id_vente"),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="client_id"),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="produit"),
        gx.expectations.ExpectColumnValuesToBeBetween(column="quantite", min_value=1),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="prix_unitaire", min_value=0.01
        ),
        gx.expectations.ExpectColumnValuesToBeInSet(
            column="ville", value_set=VILLES_AUTORISEES
        ),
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
