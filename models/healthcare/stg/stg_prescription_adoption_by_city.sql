{% for facility_type in ['病院', '医科診療所', '歯科診療所', '薬局'] %}
select
    cast("年月" as date) as month,
    "都道府県" as prefecture,
    "市区町村" as city_and_county,
    '{{ facility_type }}' as facility_type,
    {{ number('"' ~ facility_type ~ '_電子処方箋の導入施設数"', 'bigint') }} as electronic_prescription_facilities,
    {{ number('"' ~ facility_type ~ '_オンライン資格確認システムの導入施設数"', 'bigint') }} as online_verification_facilities,
    {{ number('"' ~ facility_type ~ '_電子処方箋の導入率"') }} as electronic_prescription_ratio,
    "取得元" as source_url
from {{ ref('raw_prescription_adoption_by_city') }}
{{ 'union all' if not loop.last }}
{% endfor %}
