select
    "制度名" as subsidy_name,
    "都道府県" as prefecture,
    "対応状況" as support_status,
    -- 市区町村が行わない制度は「対象外」
    cast(nullif("市区町村の対応割合(予定含む)", '対象外') as double) as municipality_support_ratio,
    "取得元" as source_url
from {{ ref('raw_medical_subsidies_by_prefecture') }}
