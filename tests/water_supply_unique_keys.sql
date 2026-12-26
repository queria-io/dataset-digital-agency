-- どの表も、事業者・事業の種別・年度で 1 行に決まる。調査項目の表は項目も加える
select 'indicators' as table_name, fiscal_year, local_government_code
from {{ ref('water_supply_indicators_by_utility_annual') }}
group by fiscal_year, local_government_code, business_type
having count(*) > 1
union all
select 'utilities', fiscal_year, local_government_code
from {{ ref('water_supply_utilities_annual') }}
group by fiscal_year, local_government_code, business_type_code
having count(*) > 1
union all
select 'survey_items', fiscal_year, local_government_code
from {{ ref('water_supply_survey_items_by_utility_annual') }}
group by fiscal_year, local_government_code, business_type_code, survey_table_number, survey_column, item_name
having count(*) > 1
