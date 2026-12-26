{# 取得した PDF とページごとの文字起こし (digital_agency._source.council_files) を、取得したままの形で読む #}

select * from {{ source('source', 'council_files') }}
