-- 名前が横に並ぶファイルから、どの行にもコードが付き、自治体と項目で 1 行に決まる
select 'digital_transformation' as table_name, local_government_code, item_name
from {{ ref('local_government_digital_transformation_by_local_government') }}
group by all
having count(*) > 1 or local_government_code is null
union all
select 'online_application_rates', local_government_code, category || item_name
from {{ ref('local_government_online_application_rates_by_local_government') }}
group by all
having count(*) > 1 or local_government_code is null
union all
select 'open_data_sites', local_government_code, null
from {{ ref('local_government_open_data_sites') }}
group by all
having count(*) > 1
