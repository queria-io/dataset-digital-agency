{{ config(alias='medical_subsidies_by_prefecture') }}

select *
from {{ ref('stg_medical_subsidies_by_prefecture') }}
order by prefecture, subsidy_name
