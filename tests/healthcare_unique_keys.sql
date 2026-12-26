-- どの表も、自治体・種類・月で 1 行に決まる。市区町村の行にはコードが付く
select 'electronic_prescription_adoption_by_city' as table_name, city_code as key
from {{ ref('healthcare_electronic_prescription_adoption_by_city_monthly') }}
group by city_code, facility_type, month
having count(*) > 1 or city_code is null
union all
select 'electronic_prescription_adoption_by_prefecture', prefecture
from {{ ref('healthcare_electronic_prescription_adoption_by_prefecture_monthly') }}
group by prefecture, facility_type, month
having count(*) > 1
union all
select 'medical_subsidies_by_city', city_code
from {{ ref('healthcare_medical_subsidies_by_city') }}
group by city_code, subsidy_name
having count(*) > 1 or city_code is null
union all
select 'medical_subsidy_facilities', medical_institution_code
from {{ ref('healthcare_medical_subsidy_facilities') }}
group by medical_institution_code
having count(*) > 1 or count(city_code) = 0
union all
select 'medical_subsidy_verifications', city_and_county
from {{ ref('healthcare_medical_subsidy_verifications_by_local_government_monthly') }}
group by prefecture, city_code, city_and_county, month
having count(*) > 1 or (city_code is null) <> (city_and_county is null)
