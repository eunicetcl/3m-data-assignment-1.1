{{ config(materialized='view') }}

with vix as (
    select
        'VIX' as source,
        cast(date as date) as sentiment_date,
        safe_cast(close as float64) as value,
        null as rating,
        _sdc_batched_at as loaded_at
    from `{{ env_var('BIGQUERY_PROJECT_ID') }}`.`{{ var('raw_dataset') }}`.`tap_vix_sentiment_vix_history`
),
fear_greed as (
    select
        'CNN_FEAR_GREED' as source,
        date(timestamp_seconds(timestamp)) as sentiment_date,
        safe_cast(score as float64) as value,
        rating,
        _sdc_batched_at as loaded_at
    from `{{ env_var('BIGQUERY_PROJECT_ID') }}`.`{{ var('raw_dataset') }}`.`tap_fear_greed_fear_greed_daily`
)

select * from vix
union all
select * from fear_greed
