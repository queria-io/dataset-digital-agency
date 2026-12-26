select
    cast(left("年", 4) as integer) as fiscal_year,
    "サービス名" as service_name,
    {{ number('"値"', 'bigint') }} as local_governments,
    "取得元" as source_url
from {{ ref('raw_my_number_services') }}
