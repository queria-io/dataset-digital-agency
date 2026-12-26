{% for facility_type in ['病院', '医科診療所'] %}
select
    cast("医療施設_年月" as date) as month,
    "都道府県" as prefecture,
    '{{ facility_type }}' as facility_type,
    {{ number('"' ~ facility_type ~ '_導入施設数"', 'bigint') }} as adopting_facilities,
    {{ number('"' ~ facility_type ~ '_回答施設数"', 'bigint') }} as surveyed_facilities,
    {{ number('"' ~ facility_type ~ '_導入率"') }} as adoption_ratio,
    {{ number('"' ~ facility_type ~ '_アンケート回答率"') }} as response_ratio,
    "取得元" as source_url
from {{ ref('raw_electronic_medical_records') }}
{{ 'union all' if not loop.last }}
{% endfor %}
