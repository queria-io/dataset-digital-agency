-- 指標の行は、事業者の区分の表に必ずある
select fiscal_year, local_government_code, business_type
from {{ ref('water_supply_indicators_by_utility_annual') }}
anti join {{ ref('water_supply_utilities_annual') }} using (fiscal_year, local_government_code, business_type)
