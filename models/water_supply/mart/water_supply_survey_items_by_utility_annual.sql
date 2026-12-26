{{ config(alias='survey_items_by_utility_annual') }}

select
    fiscal_year,
    local_government_code,
    utility_name,
    business_type_code,
    business_type,
    survey_table_number,
    survey_table_name,
    survey_column,
    item_name,
    value,
    unit,
    source_url
from {{ ref('stg_survey_items') }}
order by survey_table_number nulls last, item_name, fiscal_year, local_government_code, business_type_code
