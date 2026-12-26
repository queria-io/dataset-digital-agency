-- 2 つのファイルとも、都道府県・割合・分類の 3 列
{% for name, technology in [('raw_nursing_care_technology', 'ICT・介護ロボット等'), ('raw_nursing_care_plan_exchange', 'ケアプランデータ連携システム')] %}
select
    "都道府県" as prefecture,
    '{{ technology }}' as technology,
    "分類" as category,
    {{ number('"割合"') }} as ratio,
    "取得元" as source_url
from {{ ref(name) }}
{{ 'union all' if not loop.last }}
{% endfor %}
