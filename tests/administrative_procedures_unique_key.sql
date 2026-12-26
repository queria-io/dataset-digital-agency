select procedure_id
from {{ ref('administrative_procedures_procedures') }}
group by procedure_id
having count(*) > 1 or procedure_id is null
