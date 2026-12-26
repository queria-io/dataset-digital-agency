select
    "団体コード" as local_government_code,
    "団体名" as local_government_name,
    {{ presence('"自治体サイトのオープンデータページURL"') }} as open_data_page_url,
    {{ presence('"オープンデータ掲載サイトのURL1"') }} as catalog_1_url,
    {{ without_dash('"オープンデータ掲載サイトのURL1の名称"') }} as catalog_1_name,
    {{ without_dash('"オープンデータ掲載サイトのURL1の概要"') }} as catalog_1_description,
    {{ presence('"オープンデータ掲載サイトのURL2"') }} as catalog_2_url,
    {{ without_dash('"オープンデータ掲載サイトのURL2の名称"') }} as catalog_2_name,
    {{ without_dash('"オープンデータ掲載サイトのURL2の概要"') }} as catalog_2_description,
    {{ presence('"オープンデータ掲載サイトのURL3"') }} as catalog_3_url,
    {{ without_dash('"オープンデータ掲載サイトのURL3の名称"') }} as catalog_3_name,
    {{ without_dash('"オープンデータ掲載サイトのURL3の概要"') }} as catalog_3_description,
    {{ without_dash('"主な分類"') }} as topics,
    {{ without_dash('"ライセンス"') }} as license,
    case "API有無" when '有' then true when '無' then false end as has_api,
    try_cast("初回登録日" as date) as registered_date,
    try_cast("更新日" as date) as updated_date,
    "取得元" as source_url
from {{ ref('raw_open_data_sites') }}
-- 表の下の注記は除く
where regexp_full_match("団体コード", '\d{6}')
