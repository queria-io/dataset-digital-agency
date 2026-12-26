-- 市区町村の施設の数を足すと、同じ月の都道府県の数になる
with cities as (
    select month, prefecture, facility_type, sum(electronic_prescription_facilities) as facilities
    from {{ ref('healthcare_electronic_prescription_adoption_by_city_monthly') }}
    group by all
)
select c.*
from cities as c
join {{ ref('healthcare_electronic_prescription_adoption_by_prefecture_monthly') }} as p using (month, prefecture, facility_type)
where c.facilities <> p.electronic_prescription_facilities
