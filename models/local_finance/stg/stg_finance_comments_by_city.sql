select
    cast("年度" as integer) as fiscal_year,
    lpad("市区町村コード", 5, '0') as city_code,
    "都道府県名" as prefecture,
    "市区町村名" as city_and_county,
    "指標" as indicator_name,
    {{ presence('"分析コメント"') }} as comment,
    "取得元" as source_url
from {{ ref('raw_finance_comments_by_city') }}
