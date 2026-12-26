{{ config(alias='enrollment_by_city_annual') }}

select
    e.fiscal_year,
    {{ with_check_digit('m.city_code') }} as local_government_code,
    m.city_code,
    e.* exclude (fiscal_year, source_url),
    e.source_url
from {{ ref('stg_enrollment') }} as e
left join {{ ref('stg_municipalities') }} as m
    on e.prefecture = m.prefecture and {{ city_name('e.city_and_county') }} = m.city_and_county
order by e.fiscal_year, m.city_code
