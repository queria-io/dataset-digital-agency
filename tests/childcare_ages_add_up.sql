-- 年齢別の人数を足すと合計になる
select fiscal_year, city_code
from {{ ref('childcare_enrollment_by_city_annual') }}
where applicants <> applicants_age_0 + applicants_age_1_2 + applicants_age_3_5
    or enrolled_children <> enrolled_children_age_0 + enrolled_children_age_1_2 + enrolled_children_age_3_5
    or waitlisted_children <> waitlisted_children_age_0 + waitlisted_children_age_1_2 + waitlisted_children_age_3_5
