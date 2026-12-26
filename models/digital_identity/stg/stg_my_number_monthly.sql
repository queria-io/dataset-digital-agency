select
    cast("年月" as date) as month,
    split_part("指標名", '_', 1) as service_name,
    substr("指標名", strpos("指標名", '_') + 1) as indicator_name,
    {{ number('"値"', 'double') }} as value,
    "取得元" as source_url
from {{ ref('raw_my_number_monthly') }}
