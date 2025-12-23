{{ config(materialized='view') }}

with google as (
    select
        'Google News' as source,
        title as headline,
        link as url,
        pubDate as published_at,
        description as summary,
        null as tickers,
        _sdc_batched_at as loaded_at
    from `{{ env_var('BIGQUERY_PROJECT_ID') }}`.`{{ var('raw_dataset') }}`.`tap_news_rss_google_finance`
),
cnbc as (
    select
        'CNBC' as source,
        title as headline,
        link as url,
        pubDate as published_at,
        description as summary,
        null as tickers,
        _sdc_batched_at as loaded_at
    from `{{ env_var('BIGQUERY_PROJECT_ID') }}`.`{{ var('raw_dataset') }}`.`tap_news_rss_cnbc_top`
)

select *, null as sentiment_score_placeholder from google
union all
select *, null as sentiment_score_placeholder from cnbc
