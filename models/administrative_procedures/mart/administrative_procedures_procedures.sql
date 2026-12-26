{{ config(alias='procedures') }}

select *
from {{ ref('stg_procedures') }}
order by ministry, law_name, procedure_id
