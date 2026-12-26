select
    "制度名" as subsidy_name,
    "都道府県" as prefecture,
    "市区町村" as city_and_county,
    "対応状況" as support_status,
    "取得元" as source_url
from {{ ref('raw_medical_subsidies_by_city') }}
