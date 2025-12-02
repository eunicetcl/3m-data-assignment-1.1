{{ config(materialized='view') }}

with source as (
    select *
    from `{{ env_var('BIGQUERY_PROJECT_ID') }}`.`{{ var('raw_dataset') }}`.`tap_yfinance`
),
renamed as (
    select
        symbol as ticker,
        cast(date as date) as trade_date,
        safe_cast(open as float64) as open_price,
        safe_cast(high as float64) as high_price,
        safe_cast(low as float64) as low_price,
        safe_cast(close as float64) as close_price,
        safe_cast(volume as int64) as volume,
        _sdc_batched_at as loaded_at
    from source
)

select * from renamed
