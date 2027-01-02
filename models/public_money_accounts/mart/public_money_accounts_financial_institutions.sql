{{ config(alias='financial_institutions') }}

select *
from {{ ref('stg_financial_institutions') }}
order by financial_institution_code, name, branch_name
