{{ config(alias='my_number_card_indicators_monthly') }}

select *
from {{ ref('stg_my_number_monthly') }}
order by month, service_name, indicator_name
