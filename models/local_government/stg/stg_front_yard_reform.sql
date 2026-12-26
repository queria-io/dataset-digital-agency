select
    "都道府県名" as prefecture,
    "項目" as item_name,
    {{ number('"実施数の合計"', 'bigint') }} as numerator,
    {{ number('"分母の合計"', 'bigint') }} as denominator,
    {{ number('"割合"', 'double') }} as ratio,
    "取得元" as source_url
from {{ ref('raw_front_yard_reform') }}
