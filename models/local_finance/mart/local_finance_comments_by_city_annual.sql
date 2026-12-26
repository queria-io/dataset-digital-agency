{{ config(alias='comments_by_city_annual') }}

select
    fiscal_year,
    {{ with_check_digit('city_code') }} as local_government_code,
    * exclude (fiscal_year)
from {{ ref('stg_finance_comments_by_city') }}
order by fiscal_year, city_code, indicator_name
