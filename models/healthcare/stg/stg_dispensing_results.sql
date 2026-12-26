select
    cast("年月" as date) as month,
    "都道府県" as prefecture,
    {{ number('"調剤結果登録数"', 'bigint') }} as dispensing_results,
    {{ number('"薬局で調剤した処方箋枚数"', 'bigint') }} as dispensed_prescriptions,
    {{ number('"調剤結果登録率"', 'double') }} as dispensing_result_ratio,
    "取得元" as source_url
from {{ ref('raw_dispensing_results') }}
