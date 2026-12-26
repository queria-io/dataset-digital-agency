select * from {{ source('source', 'finance_comments_by_prefecture') }}
