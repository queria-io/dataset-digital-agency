select
    cast("年度" as integer) as fiscal_year,
    "都道府県名" as prefecture,
    "カテゴリ名" as category,
    "指標名" as indicator_name,
    {{ number('"値"', 'double') }} as value,
    "分子名" as numerator_name,
    {{ number('"分子"', 'double') }} as numerator,
    "分母名" as denominator_name,
    {{ number('"分母"', 'double') }} as denominator,
    "取得元" as source_url
from {{ ref('raw_family_support_indicators') }}
