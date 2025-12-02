{{ config(materialized='table', schema=var('curated_dataset')) }}

with sources as (
    select distinct source from {{ ref('stg_sentiment') }}
    union distinct
    select distinct source from {{ ref('stg_news') }}
)

select
    to_hex(sha256(cast(source as string))) as source_key,
    source
from sources
