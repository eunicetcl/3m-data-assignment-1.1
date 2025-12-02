{{ config(materialized='table', schema=var('curated_dataset')) }}

with news as (
    select
        source,
        headline,
        url,
        cast(published_at as timestamp) as published_at,
        summary,
        tickers,
        sentiment_score_placeholder,
        loaded_at,
        date(published_at) as published_date
    from {{ ref('stg_news') }}
),
joined as (
    select
        ds.source_key,
        dd.date_key,
        n.source,
        n.published_at,
        n.headline,
        n.url,
        n.summary,
        n.tickers,
        n.sentiment_score_placeholder as sentiment_score,
        n.loaded_at
    from news n
    join {{ ref('dim_source') }} ds using (source)
    join {{ ref('dim_date') }} dd on n.published_date = dd.date_day
)

select * from joined
