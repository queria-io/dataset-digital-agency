select
    cast(date_trunc('month', cast("年月" as date)) as date) as month,
    {{ number('"公金受取口座の登録_登録数_累計"', 'bigint') }} as registered_accounts,
    {{ number('"公金受取口座の登録_登録率"', 'double') }} as registration_ratio,
    {{ number('"公金受取口座の登録_登録数_月次"', 'bigint') }} as net_new_registrations,
    "取得元" as source_url
from {{ ref('raw_public_money_accounts') }}
