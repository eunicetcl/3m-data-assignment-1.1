{{ config(materialized='table', schema=var('curated_dataset')) }}

with assets as (
    select distinct ticker
    from {{ ref('stg_prices') }}
    where ticker is not null
),
classified as (
    select
        to_hex(sha256(cast(ticker as string))) as asset_key,
        ticker,
        case
            when ticker in ('SPY', 'QQQ') then 'benchmark'
            when ticker in ('AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA') then 'mag7'
            else 'other'
        end as asset_category
    from assets
)

select * from classified
