{{ config(alias='financial_institution_changes') }}

select *
from {{ ref('stg_financial_institution_changes') }}
order by updated_date, coalesce(financial_institution_code, previous_financial_institution_code), previous_name, previous_branch_name
