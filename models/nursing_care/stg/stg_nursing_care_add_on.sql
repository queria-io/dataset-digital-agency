select
    cast("年" as integer) as year,
    "加算分類" as add_on_type,
    {{ number('"全介護事業者"', 'double') }} as all_facilities_ratio,
    {{ number('"特養"', 'double') }} as welfare_facility_ratio,
    {{ number('"老健"', 'double') }} as health_facility_ratio,
    {{ number('"特定"', 'double') }} as specified_facility_ratio,
    "取得元" as source_url
from {{ ref('raw_nursing_care_add_on') }}
