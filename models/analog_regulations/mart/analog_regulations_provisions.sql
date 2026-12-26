{{ config(alias='provisions') }}

select *
from {{ ref('stg_analog_regulations') }}
order by list_name, ministry, law_name, list_number
