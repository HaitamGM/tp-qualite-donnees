# TP — Pipeline de qualité des données

**Réalisé par :** Haitam Gmira & Mohamed Ahakam — Bachelor IDBI, EST Tétouan
**Module :** Ingénierie des Pipelines et DataOps

Pipeline : données brutes (Bronze) → Great Expectations → dbt → dbt tests →
données exploitables (Gold) → Soda (volume, fraîcheur, complétude, unicité,
validité, schéma) → PASS : Power BI / FAIL : alerte au Data Engineer.
Planification automatique : GitHub Actions (`.github/workflows/pipeline_qualite.yml`).

## Jeu de données réel

**Online Retail II** (UCI Machine Learning Repository) : transactions réelles
d'un détaillant en ligne britannique, décembre 2010 à décembre 2011
(541 910 lignes de facture). Nous utilisons l'extrait de **novembre 2011 :
84 711 lignes réelles**, 24 pays, conservé tel quel dans
`data/source_online_retail_nov2011.csv.gz`. Les données contiennent les
défauts réels de la source : annulations (factures « C... »), quantités
négatives, prix nuls, clients manquants (22,6 %) — le nettoyage dbt les traite
et produit une couche Gold de 83 369 lignes (CA : 1 509 496,33 GBP).

## Exécution locale

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/generer_donnees.py propre      # ou : erreurs | anciennes
python scripts/valider_bronze.py              # Great Expectations (11 attentes)
cd tp_dbt && dbt run --profiles-dir . && dbt test --profiles-dir . && cd ..
cd soda && soda scan -d warehouse -c configuration.yml checks.yml && cd ..
python scripts/exporter_gold.py               # CSV Gold pour Power BI
```

## Scénarios de test

| Scénario | Great Expectations | dbt | Soda | Résultat |
|---|---|---|---|---|
| `propre` (84 711 lignes réelles, ingérées maintenant) | 11/11 | 2 modèles, 7 tests | 9/9 | PASS, export Power BI |
| `erreurs` (84 712 lignes, 6 anomalies volontaires) | 5/11 | non exécuté | non exécuté | FAIL dès l'entrée |
| `anciennes` (lot ingéré il y a 10 jours) | 11/11 | 2 modèles | 8/9, fraîcheur FAIL | FAIL, alerte |

Les journaux d'exécution sont dans `resultats/`.
