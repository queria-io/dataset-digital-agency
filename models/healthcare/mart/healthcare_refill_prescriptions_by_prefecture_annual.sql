{{ config(alias='refill_prescriptions_by_prefecture_annual') }}

select *
from {{ ref('stg_refill_prescriptions') }}
order by fiscal_year, prefecture
