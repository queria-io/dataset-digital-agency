select
    cast("年度" as integer) as fiscal_year,
    "都道府県" as prefecture,
    {{ number('"リフィル処方箋を発行した医療機関"', 'bigint') }} as refill_issuing_facilities,
    {{ number('"全医療機関"', 'bigint') }} as medical_facilities,
    {{ number('"リフィル処方箋を発行した医療機関割合"', 'double') }} as refill_issuing_facility_ratio,
    {{ number('"リフィル処方箋の発行件数"', 'bigint') }} as refill_prescriptions,
    {{ number('"全処方箋の発行件数"', 'bigint') }} as prescriptions,
    {{ number('"リフィル処方箋の発行割合"', 'double') }} as refill_prescription_ratio,
    "取得元" as source_url
from {{ ref('raw_refill_prescriptions') }}
