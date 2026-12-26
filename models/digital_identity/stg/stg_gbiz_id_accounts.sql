select
    cast(date_trunc('month', strptime("法人アカウントと個人アカウントの数", '%Y年%m月%d日')) as date) as month,
    {{ number('"法人アカウントの数"', 'bigint') }} as corporate_accounts,
    {{ number('"個人事業主アカウントの数"', 'bigint') }} as sole_proprietor_accounts,
    "取得元" as source_url
from {{ ref('raw_gbiz_id_accounts') }}
