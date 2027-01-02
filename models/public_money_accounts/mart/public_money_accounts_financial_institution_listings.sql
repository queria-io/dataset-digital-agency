{{ config(alias='financial_institution_listings') }}

-- 一覧に載っていた名前と期間。今の一覧の行と、更新履歴の更新前の行を合わせ、始まりを更新履歴の更新後から探す
with listings as (
    select financial_institution_code, name, branch_name, cast(null as date) as listed_until, source_url
    from {{ ref('stg_financial_institutions') }}
    union all
    select previous_financial_institution_code, previous_name, previous_branch_name, updated_date, source_url
    from {{ ref('stg_financial_institution_changes') }}
    where previous_financial_institution_code is not null
),

starts as (
    select financial_institution_code, name, branch_name, updated_date
    from {{ ref('stg_financial_institution_changes') }}
    where financial_institution_code is not null
)

select
    listings.financial_institution_code,
    listings.name,
    listings.branch_name,
    max(starts.updated_date) as listed_from,
    listings.listed_until,
    listings.source_url
from listings
left join starts
    on listings.financial_institution_code = starts.financial_institution_code
    and listings.name = starts.name
    and listings.branch_name is not distinct from starts.branch_name
    and starts.updated_date < coalesce(listings.listed_until, date '9999-12-31')
group by all
order by financial_institution_code, listed_until, name, branch_name
