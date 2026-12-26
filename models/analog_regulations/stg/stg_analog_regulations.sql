select
    {{ without_dash('"分類"') }} as list_name,
    cast("No." as integer) as list_number,
    {{ without_dash('"法令名"') }} as law_name,
    {{ without_dash('"所管省庁名"') }} as ministry,
    {{ without_dash('"条項"') }} as provision,
    {{ without_dash('"規制等の内容概要"') }} as regulation_summary,
    {{ without_dash('"規制等の類型"') }} as regulation_type,
    {{ without_dash('"現在Phase"') }} as current_phase,
    {{ without_dash('"見直後Phase"') }} as target_phase,
    columns('^見直し要否') like '要%' as is_review_required,
    {{ without_dash('"見直し完了時期"') }} as planned_completion,
    {{ without_dash('"工程表"') }} as schedule_type,
    {{ without_dash('"見直しの概要"') }} as review_method,
    nullif(columns('^見直しの状況'), '') as review_status,
    {{ without_dash('"見直しの内容"') }} as review_details,
    {{ without_dash('"見直し未了の理由"') }} as incomplete_reason,
    {{ without_dash('"新たな見直し完了時期"') }} as new_planned_completion,
    "取得元" as source_url
from {{ ref('raw_analog_regulations') }}
-- 表の下の注記は除く
where "法令名" <> '' and "条項" <> ''
