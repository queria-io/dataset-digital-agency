{{ config(alias='high_school_entrance_digitalization_by_prefecture') }}

select *
from {{ ref('stg_high_school_entrance') }}
order by prefecture, initiative
