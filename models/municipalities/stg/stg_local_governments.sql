-- 市区町村と都道府県を、それぞれコードの順に並べて番号を付けたもの。名前が横に並ぶファイルにコードを付けるときに使う
select
    '市区町村' as government_level,
    row_number() over (order by city_code) as position,
    city_and_county as local_government_name,
    prefecture,
    city_code as area_code
from {{ ref('stg_municipalities') }}
union all
select
    '都道府県',
    row_number() over (order by min(city_code)),
    prefecture,
    prefecture,
    left(min(city_code), 2) || '000'
from {{ ref('stg_municipalities') }}
group by prefecture
