{{ config(alias='indicators_annual') }}

select *
from {{ ref('stg_nursing_care_indicators') }}
order by year
