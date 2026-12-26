select
    "画面名" as respondent_type,
    -- 「[認知]リフィル処方箋を知っている」を、段階と項目に分ける
    regexp_extract("項目", '^\[(.+?)\]', 1) as stage,
    trim(regexp_replace("項目", '^\[.+?\]', '')) as item_name,
    {{ number('"数値"') }} as ratio,
    "取得元" as source_url
from {{ ref('raw_refill_prescription_survey') }}
