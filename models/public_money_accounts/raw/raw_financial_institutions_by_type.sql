-- 業態別の 6 つのファイル。都道府県は JA、店舗名は JF のファイルだけにある
select *
from read_parquet('data/financial_institutions_*.parquet', union_by_name = true, filename = 'file')
