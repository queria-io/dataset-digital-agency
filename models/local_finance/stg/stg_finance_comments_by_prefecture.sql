select
    cast("年度" as integer) as fiscal_year,
    "都道府県名" as prefecture,
    "指標" as indicator_name,
    {{ presence('"分析コメント"') }} as comment,
    "取得元" as source_url
from {{ ref('raw_finance_comments_by_prefecture') }}
