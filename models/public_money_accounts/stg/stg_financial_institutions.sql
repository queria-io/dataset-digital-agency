with types as (
    select
        {{ financial_institution_code('"金融機関コード"') }} as financial_institution_code,
        any_value(
            case regexp_extract(file, 'financial_institutions_(\w+)\.parquet$', 1)
                when 'bank' then '銀行'
                when 'shinkin' then '信用金庫'
                when 'shinkumi' then '信用組合'
                when 'ja' then 'JAバンク等'
                when 'jf' then 'JFマリンバンク等'
                when 'others' then 'その他の金融機関'
            end
        ) as institution_type,
        any_value({{ presence('"都道府県"') }}) as prefecture
    from {{ ref('raw_financial_institutions_by_type') }}
    group by all
)

select
    financial_institution_code,
    "金融機関名" as name,
    {{ presence('"店舗名"') }} as branch_name,
    institution_type,
    prefecture,
    -- ファイル名の先頭にある更新日
    cast(strptime(regexp_extract("取得元", '/(\d{8})_[^/]+$', 1), '%Y%m%d') as date) as as_of,
    "取得元" as source_url
from (
    select *, {{ financial_institution_code('"金融機関コード"') }} as financial_institution_code
    from {{ ref('raw_financial_institutions') }}
)
left join types using (financial_institution_code)
