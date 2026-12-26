select
    cast(left("年", 4) as integer) as year,
    substr("年", 5) as period_type,
    split_part("指標名", '_', 1) as service_name,
    replace(substr("指標名", strpos("指標名", '_') + 1), '（単位：千人）', '') as indicator_name,
    {{ number('"値"') }} * if("指標名" like '%（単位：千人）', 1000, 1) as value,
    "取得元" as source_url
from {{ ref('raw_my_number_annual') }}
