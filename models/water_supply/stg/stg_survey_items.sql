select
    cast(fiscal_year as integer) as fiscal_year,
    local_public_enterprise_code as local_government_code,
    local_public_enterprise_name as utility_name,
    facility_code as business_type_code,
    {{ without_number('facility_code_name') }} as business_type,
    {{ without_number('cond_2_operating_entity') }} as operating_entity,
    {{ without_number('cond_1_business_type') }} as supply_type,
    {{ without_number('cond_3_profit_status') }} as profit_status,
    {{ without_number('cond_45_water_supply_population_category') }} as population_category,
    {{ without_number('cond_6_domestic_water_ratio') }} as household_use_category,
    {{ without_number('cond_7_water_source_type') }} as water_source,
    {{ presence('similar_org_code') }} as similar_group_code,
    -- 「A6: 給水人口規模1.5万人以上3万人未満」の記号を除く
    nullif(regexp_replace(similar_org_code_label, '^[A-Z]\d?: ', ''), '') as similar_group,
    {{ presence('statistical_table_number') }} as survey_table_number,
    -- 「01 施設及び業務概況に関する調」の番号を除く
    {{ without_number('statistical_table_name') }} as survey_table_name,
    {{ presence('item_key') }} as survey_column,
    trim(item_name) as item_name,
    {{ number('item_value') }} as value,
    -- 同じ単位の別の書き方をそろえる
    case item_unit when 'm3/day' then 'm³/日' when 'm3' then 'm³' when 'ratio' then '比率' else item_unit end as unit,
    source_url
from {{ ref('raw_survey_items') }}
