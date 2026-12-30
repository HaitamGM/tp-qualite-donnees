# TP — Pipeline de qualité des données

**Réalisé par :** Haitam Gmira & Mohamed Ahakam — Bachelor IDBI, EST Tétouan
**Module :** Ingénierie des Pipelines et DataOps

Pipeline : données brutes (Bronze) → Great Expectations → dbt → dbt tests →
données exploitables (Gold) → Soda (volume, fraîcheur, complétude, unicité,
validité, schéma) → PASS : Power BI / FAIL : alerte au Data Engineer.
Planification automatique : GitHub Actions (`.github/workflows/pipeline_qualite.yml`).

## Exécution locale

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/generer_donnees.py propre      # ou : erreurs | anciennes
python scripts/valider_bronze.py              # Great Expectations (8 attentes)
cd tp_dbt && dbt run --profiles-dir . && dbt test --profiles-dir . && cd ..
cd soda && soda scan -d warehouse -c configuration.yml checks.yml && cd ..
python scripts/exporter_gold.py               # CSV Gold pour Power BI
```

## Scénarios de test

| Scénario | Great Expectations | dbt | Soda | Résultat |
|---|---|---|---|---|
| `propre` (250 ventes récentes) | 8/8 | 2 modèles, 6 tests | 8/8 | PASS, export Power BI |
| `erreurs` (251 lignes, 5 anomalies) | 3/8 | non exécuté | non exécuté | FAIL dès l'entrée |
| `anciennes` (ventes de 10 jours) | 8/8 | 2 modèles | 7/8, fraîcheur FAIL | FAIL, alerte |

Les journaux d'exécution sont dans `resultats/`.
