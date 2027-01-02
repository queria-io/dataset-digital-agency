{{ config(severity='warn') }}
-- 業態別のファイルと全体のファイルは別の日に更新されることがあるので、差は警告にする
select
    (select count(*) from {{ ref('stg_financial_institutions') }}) as all_rows,
    (select count(*) from {{ ref('raw_financial_institutions_by_type') }}) as rows_by_type
where all_rows <> rows_by_type
