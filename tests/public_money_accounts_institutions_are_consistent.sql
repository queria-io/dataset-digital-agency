-- 金融機関・店舗で 1 行に決まり、業態がすべて付き、更新履歴は今の一覧につながる
select 'duplicate' as problem, financial_institution_code, name, branch_name
from {{ ref('public_money_accounts_financial_institutions') }}
group by all
having count(*) > 1
union all
select 'no type', financial_institution_code, name, branch_name
from {{ ref('public_money_accounts_financial_institutions') }}
where institution_type is null or as_of is null or name is null
union all
-- 店舗を限る漁協のほかは、1 つのコードに 1 つの名前
select 'shared code', financial_institution_code, null, null
from {{ ref('public_money_accounts_financial_institutions') }}
where institution_type <> 'JFマリンバンク等'
group by all
having count(*) > 1
union all
-- 更新後の名前は、後の更新で変わったか、今の一覧にある
select 'change not in the list', changes.financial_institution_code, changes.name, changes.branch_name
from {{ ref('public_money_accounts_financial_institution_changes') }} as changes
where changes.financial_institution_code is not null
    and not exists (
        from {{ ref('public_money_accounts_financial_institution_listings') }} as listings
        where listings.financial_institution_code = changes.financial_institution_code
            and listings.name = changes.name
            and listings.branch_name is not distinct from changes.branch_name
            and listings.listed_from = changes.updated_date
    )
union all
-- 更新前の名前は、更新の日に掲載が終わっている
select 'previous name not in the listings', changes.previous_financial_institution_code, changes.previous_name, changes.previous_branch_name
from {{ ref('public_money_accounts_financial_institution_changes') }} as changes
where changes.previous_financial_institution_code is not null
    and not exists (
        from {{ ref('public_money_accounts_financial_institution_listings') }} as listings
        where listings.financial_institution_code = changes.previous_financial_institution_code
            and listings.name = changes.previous_name
            and listings.branch_name is not distinct from changes.previous_branch_name
            and listings.listed_until = changes.updated_date
    )
union all
select 'code is not four digits', financial_institution_code, name, branch_name
from {{ ref('public_money_accounts_financial_institution_listings') }}
where not regexp_full_match(financial_institution_code, '\d{4}')
