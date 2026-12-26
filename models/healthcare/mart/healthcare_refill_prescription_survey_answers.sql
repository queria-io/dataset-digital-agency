{{ config(alias='refill_prescription_survey_answers') }}

select *
from {{ ref('stg_refill_prescription_survey') }}
order by respondent_type, stage, item_name
