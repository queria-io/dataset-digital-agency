{{ config(alias='my_number_card_local_services_annual') }}

select *
from {{ ref('stg_my_number_services') }}
order by fiscal_year, service_name
