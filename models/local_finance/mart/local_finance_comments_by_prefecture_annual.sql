{{ config(alias='comments_by_prefecture_annual') }}

select *
from {{ ref('stg_finance_comments_by_prefecture') }}
order by fiscal_year, prefecture, indicator_name
