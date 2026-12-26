{{ config(alias='medical_subsidies_by_city') }}

select
    {{ with_check_digit('m.city_code') }} as local_government_code,
    m.city_code,
    s.*
from {{ ref('stg_medical_subsidies_by_city') }} as s
left join {{ ref('stg_municipalities') }} as m
    on s.prefecture = m.prefecture and {{ city_name('s.city_and_county') }} = m.city_and_county
order by m.city_code, s.subsidy_name
