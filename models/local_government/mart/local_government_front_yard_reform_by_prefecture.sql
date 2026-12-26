{{ config(alias='front_yard_reform_by_prefecture') }}

select *
from {{ ref('stg_front_yard_reform') }}
order by prefecture, item_name
