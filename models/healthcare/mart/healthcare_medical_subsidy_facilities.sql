{{ config(alias='medical_subsidy_facilities') }}

select
    {{ with_check_digit('m.city_code') }} as local_government_code,
    m.city_code,
    s.*
from {{ ref('stg_medical_subsidy_facilities') }} as s
left join {{ ref('stg_municipalities') }} as m
    on s.prefecture = m.prefecture and {{ city_name('s.city_and_county') }} = m.city_and_county
order by s.medical_institution_code
