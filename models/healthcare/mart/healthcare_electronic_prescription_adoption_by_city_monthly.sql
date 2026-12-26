{{ config(alias='electronic_prescription_adoption_by_city_monthly') }}

select
    {{ with_check_digit('m.city_code') }} as local_government_code,
    m.city_code,
    s.*
from {{ ref('stg_prescription_adoption_by_city') }} as s
left join {{ ref('stg_municipalities') }} as m
    on s.prefecture = m.prefecture and {{ city_name('s.city_and_county') }} = m.city_and_county
-- その種類の施設が無い市区町村は、元のファイルで空欄になっている
where s.online_verification_facilities is not null
order by s.month, m.city_code, s.facility_type
