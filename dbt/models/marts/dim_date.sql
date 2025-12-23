{{ config(materialized='table', schema=var('curated_dataset')) }}

with date_bounds as (
    select
        least(
            (select min(trade_date) from {{ ref('stg_prices') }}),
            (select min(sentiment_date) from {{ ref('stg_sentiment') }}),
            (select min(date(published_at)) from {{ ref('stg_news') }})
        ) as min_date,
        greatest(
            (select max(trade_date) from {{ ref('stg_prices') }}),
            (select max(sentiment_date) from {{ ref('stg_sentiment') }}),
            (select max(date(published_at)) from {{ ref('stg_news') }})
        ) as max_date
),
calendar as (
    select date_day
    from date_bounds, unnest(generate_date_array(min_date, max_date)) as date_day
)

select
    to_hex(sha256(cast(date_day as string))) as date_key,
    date_day,
    extract(year from date_day) as year,
    extract(quarter from date_day) as quarter,
    extract(month from date_day) as month,
    extract(day from date_day) as day,
    format_date('%A', date_day) as day_of_week,
    format_date('%F', date_day) as date_iso
from calendar
