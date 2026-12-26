{{ config(alias='open_data_sites') }}

select *
from {{ ref('stg_open_data_sites') }}
order by local_government_code
