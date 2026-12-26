{{ config(alias='recording_media_provisions') }}

select *
from {{ ref('stg_recording_media_regulations') }}
order by list_number
