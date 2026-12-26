{{ config(alias='indicators_by_utility_annual') }}

select *
from {{ ref('stg_indicators') }}
order by fiscal_year, local_government_code, business_type
