-- Couche Gold : lignes de facture exploitables pour le reporting.
select
    ligne_id,
    facture,
    client_id,
    code_produit,
    description,
    pays,
    quantite,
    prix_unitaire,
    round(quantite * prix_unitaire, 2) as montant_total,
    date_facture,
    date_ingestion
from {{ ref('stg_ventes') }}
