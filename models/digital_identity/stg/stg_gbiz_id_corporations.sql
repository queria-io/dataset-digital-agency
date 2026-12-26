select
    cast(date_trunc('month', cast("GビズIDを取得している法人割合" as date)) as date) as month,
    {{ number('"新規に取得した法人数"', 'bigint') }} as new_corporations,
    {{ number('"取得している法人割合"', 'double') }} as corporation_ratio,
    "取得元" as source_url
from {{ ref('raw_gbiz_id_corporations') }}
-- 表の下の空の行は除く
where "GビズIDを取得している法人割合" <> ''
