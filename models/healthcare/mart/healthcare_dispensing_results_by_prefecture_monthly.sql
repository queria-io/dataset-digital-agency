{{ config(alias='dispensing_results_by_prefecture_monthly') }}

select *
from {{ ref('stg_dispensing_results') }}
order by month, prefecture
