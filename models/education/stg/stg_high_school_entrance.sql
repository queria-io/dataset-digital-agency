select
    "都道府県名" as prefecture,
    "取組" as initiative,
    "回答" = '実施' as is_implemented,
    "取得元" as source_url
from {{ ref('raw_high_school_entrance') }}
