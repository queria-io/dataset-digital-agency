{{ config(alias='utilities_annual') }}

select distinct
    fiscal_year,
    local_government_code,
    utility_name,
    business_type_code,
    business_type,
    operating_entity,
    supply_type,
    profit_status,
    population_category,
    household_use_category,
    water_source,
    similar_group_code,
    similar_group
from {{ ref('stg_survey_items') }}
order by fiscal_year, local_government_code, business_type_code
