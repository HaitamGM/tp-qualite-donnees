-- Nettoyage de la couche Bronze (données réelles Online Retail II) :
-- typage explicite, exclusion des annulations (factures « C... »),
-- des quantités et prix non positifs, clients invités étiquetés,
-- déduplication sur ligne_id.
with source as (
    select * from read_csv_auto('../data/ventes_brutes.csv', header = true)
),
typee as (
    select
        cast(ligne_id as integer) as ligne_id,
        trim(cast(facture as varchar)) as facture,
        trim(cast(code_produit as varchar)) as code_produit,
        coalesce(nullif(trim(cast(description as varchar)), ''), 'NON RENSEIGNE') as description,
        cast(quantite as integer) as quantite,
        cast(date_facture as timestamp) as date_facture,
        cast(prix_unitaire as double) as prix_unitaire,
        coalesce(cast(cast(client_id as integer) as varchar), 'INVITE') as client_id,
        trim(cast(pays as varchar)) as pays,
        cast(date_ingestion as timestamp) as date_ingestion
    from source
    where facture not like 'C%'
      and quantite > 0
      and prix_unitaire > 0
)
select * from typee
qualify row_number() over (partition by ligne_id order by date_facture desc) = 1
