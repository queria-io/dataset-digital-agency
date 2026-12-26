{{ config(alias='productivity_add_on_annual') }}

select *
from {{ ref('stg_nursing_care_add_on') }}
order by year, add_on_type
