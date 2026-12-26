-- 過去の分を残していく表は、期間と指標で 1 行に決まる
select 'my_number_card_indicators' as table_name, month::varchar as period, service_name || indicator_name as key
from {{ ref('digital_identity_my_number_card_indicators_monthly') }}
group by all
having count(*) > 1
union all
select 'public_money_accounts', month::varchar, null
from {{ ref('digital_identity_public_money_accounts_monthly') }}
group by all
having count(*) > 1
union all
select 'gbiz_ids', month::varchar, null
from {{ ref('digital_identity_gbiz_ids_monthly') }}
group by all
having count(*) > 1 or count(corporation_ratio) = 0 or count(service_uses) = 0
union all
select 'comments_by_city', fiscal_year::varchar, city_code || indicator_name
from {{ ref('local_finance_comments_by_city_annual') }}
group by all
having count(*) > 1
