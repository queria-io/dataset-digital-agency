-- 店舗を限って登録できる漁協は「金融機関名（全角空白）店舗名」の形で書かれている
select
    cast("更新日" as date) as updated_date,
    "更新内容" as change_type,
    {{ financial_institution_code(without_dash('"金融機関コード_更新後"')) }} as financial_institution_code,
    split_part({{ without_dash('"金融機関名_更新後"') }}, '　', 1) as name,
    {{ presence("split_part(" ~ without_dash('"金融機関名_更新後"') ~ ", '　', 2)") }} as branch_name,
    {{ financial_institution_code(without_dash('"金融機関コード_更新前"')) }} as previous_financial_institution_code,
    split_part({{ without_dash('"金融機関名_更新前"') }}, '　', 1) as previous_name,
    {{ presence("split_part(" ~ without_dash('"金融機関名_更新前"') ~ ", '　', 2)") }} as previous_branch_name,
    "取得元" as source_url
from {{ ref('raw_financial_institution_changes') }}
