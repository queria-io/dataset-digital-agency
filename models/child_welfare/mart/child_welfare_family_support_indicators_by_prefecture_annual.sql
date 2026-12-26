{{ config(alias='family_support_indicators_by_prefecture_annual') }}

select *
from {{ ref('stg_family_support_indicators') }}
order by fiscal_year, prefecture, category, indicator_name
