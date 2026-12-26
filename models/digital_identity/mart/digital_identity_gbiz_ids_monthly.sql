{{ config(alias='gbiz_ids_monthly') }}

select
    month,
    a.corporate_accounts,
    a.sole_proprietor_accounts,
    c.new_corporations,
    c.corporation_ratio,
    u.service_uses,
    u.service_uses_a_year_earlier,
    a.source_url
from {{ ref('stg_gbiz_id_accounts') }} as a
left join {{ ref('stg_gbiz_id_corporations') }} as c using (month)
left join {{ ref('stg_gbiz_id_uses') }} as u using (month)
order by month
