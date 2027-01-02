{# 空欄を NULL にする #}
{% macro presence(column) -%}
nullif({{ column }}, '')
{%- endmacro %}

{# 空欄を NULL にして数値にする。読めない値はエラーにする #}
{% macro number(column, type='double') -%}
cast({{ presence(column) }} as {{ type }})
{%- endmacro %}

{# 「001:末端給水事業」「1 申請等」のような値の、先頭の番号を除く。「; 」で区切った複数の値はそれぞれ除く #}
{% macro without_number(column) -%}
nullif(regexp_replace({{ column }}, '(^|; )\d+(-\d+)?[: ]', '\1', 'g'), '')
{%- endmacro %}

{# 5 桁の市区町村コードに検査数字を付けて、6 桁の全国地方公共団体コードにする #}
{% macro with_check_digit(column) -%}
{{ column }} || (
    (11 - (
        cast({{ column }}[1] as integer) * 6 + cast({{ column }}[2] as integer) * 5 + cast({{ column }}[3] as integer) * 4
        + cast({{ column }}[4] as integer) * 3 + cast({{ column }}[5] as integer) * 2
    ) % 11) % 10
)
{%- endmacro %}

{# ファイルによって字体が違う市区町村の名前をそろえる #}
{% macro city_name(column) -%}
replace({{ column }}, '梼原町', '檮原町')
{%- endmacro %}

{# 「72%」を 0.72 にする #}
{% macro percent(column) -%}
cast(nullif(rtrim({{ column }}, '%'), '') as double) / 100
{%- endmacro %}

{# 「-」「×」など、値が無いことを表す記号を NULL にする #}
{% macro without_dash(column) -%}
case when trim({{ column }}) in ('', '-', '－', '―', 'ー', '×') then null else {{ column }} end
{%- endmacro %}

{# Excel が数値にした金融機関コードを 4 桁に戻す。4 桁を超える値と数字でない値はエラーにする #}
{% macro financial_institution_code(column) -%}
case
    when {{ column }} is null then null
    when regexp_full_match({{ column }}, '\d{1,4}') then lpad({{ column }}, 4, '0')
    else error('金融機関コードではない値: ' || {{ column }})
end
{%- endmacro %}
