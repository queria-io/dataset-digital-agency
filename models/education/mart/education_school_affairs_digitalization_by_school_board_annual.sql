{{ config(alias='school_affairs_digitalization_by_school_board_annual') }}

select
    s.fiscal_year,
    {{ with_check_digit('m.city_code') }} as local_government_code,
    s.* exclude (fiscal_year)
from {{ ref('stg_school_affairs') }} as s
left join {{ ref('stg_municipalities') }} as m
    on s.prefecture = m.prefecture and {{ city_name('s.school_board') }} = m.city_and_county
order by s.fiscal_year, s.prefecture, s.school_board, s.category, s.item_name, s.digitalization_level
