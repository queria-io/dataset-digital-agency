{{ config(alias='indicators_monthly') }}

select *
from {{ ref('stg_healthcare_indicators') }}
order by month
