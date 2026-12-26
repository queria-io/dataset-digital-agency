-- 市区町村のコードが付かない行も見つける
select fiscal_year, city_code
from {{ ref('childcare_enrollment_by_city_annual') }}
group by fiscal_year, city_code
having count(*) > 1 or city_code is null
