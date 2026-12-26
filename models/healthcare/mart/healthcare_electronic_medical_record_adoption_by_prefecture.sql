{{ config(alias='electronic_medical_record_adoption_by_prefecture') }}

select *
from {{ ref('stg_electronic_medical_records') }}
order by month, prefecture, facility_type
