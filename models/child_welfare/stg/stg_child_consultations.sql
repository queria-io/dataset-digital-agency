select
    cast("年度" as integer) as fiscal_year,
    "都道府県名" as prefecture,
    "経路名" as consultation_route,
    {{ number('"件数"', 'bigint') }} as consultations,
    "取得元" as source_url
from {{ ref('raw_child_consultations') }}
-- 全国の行は都道府県の合計
where "都道府県名" <> '全国'
