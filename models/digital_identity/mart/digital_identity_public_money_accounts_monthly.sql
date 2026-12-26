{{ config(alias='public_money_accounts_monthly') }}

select *
from {{ ref('stg_public_money_accounts') }}
order by month
