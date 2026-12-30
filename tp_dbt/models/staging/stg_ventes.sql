-- Nettoyage de la couche Bronze : typage explicite et déduplication.
with source as (
    select * from read_csv_auto('../data/ventes_brutes.csv', header = true)
),
typee as (
    select
        cast(id_vente as integer) as id_vente,
        trim(cast(client_id as varchar)) as client_id,
        trim(cast(produit as varchar)) as produit,
        trim(cast(ville as varchar)) as ville,
        cast(quantite as integer) as quantite,
        cast(prix_unitaire as double) as prix_unitaire,
        cast(date_vente as timestamp) as date_vente
    from source
)
select * from typee
qualify row_number() over (partition by id_vente order by date_vente desc) = 1
