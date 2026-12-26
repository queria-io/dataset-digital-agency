{{ config(alias='joint_procurements') }}

select *
from {{ ref('stg_joint_procurements') }}
order by procurement_id
