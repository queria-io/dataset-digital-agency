{{ config(alias='electronic_prescription_adoption_by_prefecture_monthly') }}

select *
from {{ ref('stg_prescription_adoption_by_prefecture') }}
-- 全国の数は indicators_monthly にある
where prefecture <> '全国'
order by month, prefecture, facility_type
