select
    cast("年度" as integer) as fiscal_year,
    "都道府県名" as prefecture,
    {{ number('"虐待相談対応件数"', 'bigint') }} as abuse_consultations,
    "取得元" as source_url
from {{ ref('raw_child_abuse_consultations') }}
-- 全国の行は都道府県の合計
where "都道府県名" <> '全国'
