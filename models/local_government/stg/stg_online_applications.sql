select
    '市区町村' as government_level,
    cast("番号" as integer) as position,
    "団体名" as local_government_name,
    trim("区分") as category,
    trim("項目") as item_name,
    "値" as value,
    "取得元" as source_url
from {{ ref('raw_online_applications_cities') }}
union all
select
    '都道府県' as government_level,
    cast("番号" as integer) as position,
    "団体名" as local_government_name,
    trim("区分") as category,
    trim("項目") as item_name,
    "値" as value,
    "取得元" as source_url
from {{ ref('raw_online_applications_prefectures') }}
