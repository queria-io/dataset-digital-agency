select
    cast("No" as integer) as list_number,
    {{ without_dash('"法令名"') }} as law_name,
    {{ without_dash('"所管省庁"') }} as ministry,
    {{ without_dash('"条項"') }} as provision,
    {{ without_dash('"規制等の内容概要"') }} as regulation_summary,
    columns('^見直し要否') like '要%' as is_review_required,
    {{ without_dash('"見直し方針_オンライン手続等の規定の整備"') }} as online_provision_status,
    {{ without_dash('"具体の記録媒体規定の見直し"') }} as media_provision_status,
    {{ without_dash('"見直し完了時期"') }} as planned_completion,
    {{ without_dash('"見直しの概要"') }} as review_method,
    {{ without_dash('"見直しの状況"') }} as review_status,
    {{ without_dash('"見直しの内容"') }} as review_details,
    "取得元" as source_url
from {{ ref('raw_recording_media_regulations') }}
-- 表の下の注記は除く
where "法令名" <> '' and "条項" <> ''
