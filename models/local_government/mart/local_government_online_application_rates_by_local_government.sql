{{ config(alias='online_application_rates_by_local_government') }}

select
    {{ with_check_digit('g.area_code') }} as local_government_code,
    s.government_level,
    g.prefecture,
    s.local_government_name,
    s.category,
    s.item_name,
    {{ percent('s.value') }} as online_application_ratio,
    s.source_url
from {{ ref('stg_online_applications') }} as s
-- 同じ名前の町村があるので、並び順と名前の両方で合わせる
left join {{ ref('stg_local_governments') }} as g
    on s.government_level = g.government_level and s.position = g.position
    and {{ city_name('s.local_government_name') }} = {{ city_name('g.local_government_name') }}
where s.value <> ''
order by local_government_code, s.item_name
