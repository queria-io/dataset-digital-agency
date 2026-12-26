{{ config(alias='technology_adoption_by_prefecture') }}

select *
from {{ ref('stg_nursing_care_adoption') }}
order by prefecture, technology, category
