{{ config(materialized='table', schema=var('curated_dataset')) }}

with prices as (
    select * from {{ ref('stg_prices') }}
),
joined as (
    select
        da.asset_key,
        dd.date_key,
        p.ticker,
        p.trade_date,
        p.open_price,
        p.high_price,
        p.low_price,
        p.close_price,
        p.volume,
        p.loaded_at
    from prices p
    join {{ ref('dim_asset') }} da using (ticker)
    join {{ ref('dim_date') }} dd on p.trade_date = dd.date_day
)

select * from joined
