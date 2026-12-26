select
    cast("時点" as date) as month,
    "都道府県" as prefecture,
    -- 空欄は都道府県が行う制度の分
    {{ presence('"市区町村"') }} as city_and_county,
    {{ number('"利用件数"', 'bigint') }} as verifications,
    "取得元" as source_url
from {{ ref('raw_medical_subsidy_verifications') }}
