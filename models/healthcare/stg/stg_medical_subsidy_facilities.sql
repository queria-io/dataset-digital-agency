select
    "医療機関等コード" as medical_institution_code,
    "医療機関等名" as name,
    "医療機関等区分" as facility_type,
    "都道府県" as prefecture,
    "市区町村" as city_and_county,
    replace("郵便番号", '-', '') as postal_code,
    "住所" as address,
    "導入有無" = '導入済み' as is_adopted,
    cast("時点" as date) as month,
    "取得元" as source_url
from {{ ref('raw_medical_subsidy_facilities') }}
