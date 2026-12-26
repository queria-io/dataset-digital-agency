-- 市区町村の名前と 5 桁のコード。名前だけのファイルにコードを付けるときに使う
select distinct
    "都道府県名" as prefecture,
    {{ city_name('"市区町村名"') }} as city_and_county,
    "市区町村コード" as city_code
from {{ ref('raw_municipalities') }}
