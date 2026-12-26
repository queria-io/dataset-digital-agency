{{ config(alias='child_abuse_consultations_by_prefecture_annual') }}

select *
from {{ ref('stg_child_abuse_consultations') }}
order by fiscal_year, prefecture
