select
    cast(date_trunc('month', strptime("年月", '%Y年%m月%d日')) as date) as month,
    {{ number('"直近1年の利用回数"', 'bigint') }} as service_uses,
    {{ number('"前年の利用回数"', 'bigint') }} as service_uses_a_year_earlier,
    "取得元" as source_url
from {{ ref('raw_gbiz_id_uses') }}
