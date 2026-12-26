{{ config(alias='medical_subsidy_verifications_by_local_government_monthly') }}

select
    {{ with_check_digit('m.city_code') }} as local_government_code,
    m.city_code,
    s.*
from {{ ref('stg_medical_subsidy_verifications') }} as s
left join {{ ref('stg_municipalities') }} as m
    on s.prefecture = m.prefecture and {{ city_name('s.city_and_county') }} = m.city_and_county
order by s.month, s.prefecture, m.city_code nulls first
