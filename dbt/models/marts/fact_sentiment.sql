{{ config(materialized='table', schema=var('curated_dataset')) }}

with sentiment as (
    select * from {{ ref('stg_sentiment') }}
),
joined as (
    select
        ds.source_key,
        dd.date_key,
        s.source,
        s.sentiment_date,
        s.value,
        s.rating,
        s.loaded_at
    from sentiment s
    join {{ ref('dim_source') }} ds using (source)
    join {{ ref('dim_date') }} dd on s.sentiment_date = dd.date_day
)

select * from joined
