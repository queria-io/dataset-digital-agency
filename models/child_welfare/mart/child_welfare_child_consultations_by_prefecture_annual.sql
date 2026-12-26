{{ config(alias='child_consultations_by_prefecture_annual') }}

select *
from {{ ref('stg_child_consultations') }}
order by fiscal_year, prefecture, consultation_route
