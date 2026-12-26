select
    cast("年度" as integer) as fiscal_year,
    "都道府県" as prefecture,
    "学校設置者" as school_board,
    "カテゴリー名" as category,
    "項目名" as item_name,
    "デジタル化状況" as digitalization_level,
    {{ number('"デジタル化率"', 'double') }} as ratio,
    "取得元" as source_url
from {{ ref('raw_school_affairs') }}
