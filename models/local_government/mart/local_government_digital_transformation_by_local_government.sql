{{ config(alias='digital_transformation_by_local_government') }}

select
    {{ with_check_digit('g.area_code') }} as local_government_code,
    s.government_level,
    g.prefecture,
    s.local_government_name,
    s.category,
    s.item_name,
    case s.value when '実施' then true when '未実施' then false end as is_implemented,
    case when s.value like '%\%' escape '\' then {{ percent('s.value') }} end as ratio,
    try_cast(s.value as integer) as procedures,
    s.source_url
from {{ ref('stg_dx') }} as s
-- 同じ名前の町村があるので、並び順と名前の両方で合わせる
left join {{ ref('stg_local_governments') }} as g
    on s.government_level = g.government_level and s.position = g.position
    and {{ city_name('s.local_government_name') }} = {{ city_name('g.local_government_name') }}
order by local_government_code, s.item_name
