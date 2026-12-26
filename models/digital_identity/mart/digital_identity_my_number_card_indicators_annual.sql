{{ config(alias='my_number_card_indicators_annual') }}

select *
from {{ ref('stg_my_number_annual') }}
order by service_name, indicator_name, year
