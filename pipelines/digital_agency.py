"""デジタル庁のサイトのファイルを取得し、表ごとに 1 つの Parquet にする。

ファイルの URL は更新のたびに変わるので、掲載ページのリンクからたどる。Excel と CSV の両方があるときは、
値が丸められていない Excel を読む。列名は元の見出しのまま、値は文字列のままにする。

月ごとの数字のファイルには直近の 12 か月分しか載らないので、shared.ingest で月ごとに _source の表に入れ、
載らなくなった月の行も残す。
"""

import csv
import datetime
import html
import io
import re
import time
import zipfile
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import cache
from itertools import batched, chain, groupby, islice
from pathlib import Path
from urllib.parse import urljoin

import pyarrow as pa
import pyarrow.parquet as pq
from python_calamine import CalamineWorkbook

from shared.fetch import fetch, replacing
from shared.ingest import ingest, write_rows

SITE = "https://www.digital.go.jp/resources/"
USER_AGENT = "queria-dataset-digital-agency (+https://queria.io/)"
# 続けて取得するときの間隔（秒）
INTERVAL = 1
# 一度に Parquet に書く行の数
BATCH = 100_000

Row = list[str]


@dataclass(frozen=True)
class Source:
    page: str  # 掲載ページ（SITE からの相対パス）
    link: str  # ファイルの URL の末尾に当てはまる正規表現
    member: str = r".*\.xlsx"  # ZIP の中のファイル名に当てはまる正規表現
    header: int = 0  # 見出しの行の番号
    header_rows: int = 1  # 見出しの行の数。2 なら上下の見出しを「_」でつなぐ


PMH, PMH_FILE = "govdashboard/pmh-medical-expense-subsidies", r"pmh-medical-expense-subsidies\.zip"
NURSING, NURSING_FILE = "govdashboard/nursing-care-productivity", r"nursing-care-productivity\.zip"
PRESCRIPTION, PRESCRIPTION_FILE = "govdashboard/electronic-prescription", r"electronic_prescription_table\.zip"

SOURCES = {
    "water_supply_indicators": Source("govdashboard/watersupply", r"watersupply_table_01\.zip"),
    "water_supply_survey_items": Source("govdashboard/watersupply", r"watersupply_table_02\.zip", r"\d{4}\.csv"),
    # 1 行目は調査項目の番号
    "administrative_procedures": Source("procedures-survey-results", r"procedures_survey_result_outline_02\.xlsx", header=1),
    "childcare": Source("govdashboard/childcare", r"childcare\.zip"),
    # 市区町村の名前とコードの対応に使う
    "municipalities": Source("japandashboard/municipal-finance", r"municipal-finance\.zip", r"finance_data_table_master\.csv"),
    "electronic_medical_records": Source("govdashboard/electronic-medical-record", r"electronic_medical_record\.xlsx", header_rows=2),
    "refill_prescriptions": Source("govdashboard/refill-prescription", r"refill_data\.zip", r".*refill_data\.xlsx"),
    "refill_prescription_survey": Source("govdashboard/refill-prescription", r"refill_data\.zip", r".*refill_Indicator\.xlsx"),
    "medical_subsidies_by_city": Source(PMH, PMH_FILE, r"自治体の対応状況.*\.xlsx"),
    "medical_subsidies_by_prefecture": Source(PMH, PMH_FILE, r"自治体の対応割合.*\.xlsx"),
    "medical_subsidy_facilities": Source(PMH, PMH_FILE, r"医療機関等の導入状況\.xlsx"),
    "nursing_care_indicators": Source(NURSING, NURSING_FILE, r"主要指標.*\.xlsx"),
    "nursing_care_technology": Source(NURSING, NURSING_FILE, r"ICT.*\.xlsx"),
    "nursing_care_plan_exchange": Source(NURSING, NURSING_FILE, r"ケアプラン.*\.xlsx"),
    "nursing_care_add_on": Source(NURSING, NURSING_FILE, r"生産性向上推進体制加算.*\.xlsx"),
}

# 月ごとに入れ替える表。どれも「年月」か「時点」の列がある
MONTHLY = {
    "healthcare_indicators": Source("govdashboard/healthcare-dx", r"healthcare_dx\.xlsx", header_rows=2),
    "prescription_adoption_by_prefecture": Source(PRESCRIPTION, PRESCRIPTION_FILE, r"都道府県別の導入状況\.xlsx", header_rows=2),
    "prescription_adoption_by_city": Source(PRESCRIPTION, PRESCRIPTION_FILE, r"市区町村別の導入状況\.xlsx", header_rows=2),
    "dispensing_results": Source(PRESCRIPTION, PRESCRIPTION_FILE, r"都道府県別の活用状況\.xlsx"),
    "medical_subsidy_verifications": Source(PMH, PMH_FILE, r"医療機関等の利用件数\.xlsx"),
}
MONTH_COLUMNS = ("年月", "時点")


def text(cell: object) -> str:
    """セルを文字列にする。整数は小数点を付けず、日付は ISO 8601 の形にする。"""
    if isinstance(cell, float) and cell.is_integer():
        return str(int(cell))
    if isinstance(cell, datetime.datetime | datetime.date):
        return cell.isoformat()[:10]
    return str(cell).strip()


def file_url(page_url: str, page: str, link: str) -> str:
    """掲載ページにあるファイルの URL。過去のファイルも載っているときは、ファイル名の先頭の日付が最も新しいもの。"""
    urls = {urljoin(page_url, html.unescape(href)) for href in re.findall(r'href="([^"]+)"', page)}
    found = [url for url in urls if re.search(rf"(?:{link})$", url)]
    if not found:
        raise ValueError(f"{page_url} に {link} のファイルが無い")
    return max(found, key=lambda url: url.rsplit("/", 1)[-1])


def member_name(info: zipfile.ZipInfo) -> str:
    """ZIP の中のファイル名。UTF-8 の印が無い名前は Shift_JIS で書かれている。"""
    if info.flag_bits & 0x800:
        return info.filename
    return info.filename.encode("cp437").decode("cp932")


def members(content: bytes, pattern: str) -> Iterator[tuple[str, bytes]]:
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        for info in archive.infolist():
            name = member_name(info).rsplit("/", 1)[-1]
            if re.fullmatch(pattern, name):
                yield name, archive.read(info)


def decode(content: bytes) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return content.decode("cp932")


def read_rows(name: str, content: bytes) -> Iterator[Row]:
    """Excel の最初のシートか CSV の行。"""
    if name.endswith(".csv"):
        yield from csv.reader(io.StringIO(decode(content), newline=""))
    else:
        for row in CalamineWorkbook.from_filelike(io.BytesIO(content)).get_sheet_by_index(0).iter_rows():
            yield [text(cell) for cell in row]


def headings(rows: list[Row]) -> Row:
    return ["_".join(filter(None, cells)) for cells in zip(*rows, strict=True)]


def records(rows: Iterable[Row], source: Source) -> Iterator[dict[str, str]]:
    body = islice(rows, source.header, None)
    names = headings(list(islice(body, source.header_rows)))
    if len(set(names)) != len(names):
        raise ValueError(f"見出しに同じ名前の列がある: {names}")
    yield from (dict(zip(names, row, strict=True)) for row in body if any(row))


def write(rows: Iterable[dict[str, str]], path: Path) -> None:
    first = next(rows := iter(rows), None)
    if first is None:
        raise ValueError(f"{path.stem} に行が無い")
    schema = pa.schema([(name, pa.string()) for name in first])
    with replacing(path) as target, pq.ParquetWriter(target, schema, compression="zstd") as writer:
        for batch in batched(chain([first], rows), BATCH):
            writer.write_table(pa.Table.from_pylist(list(batch), schema=schema))


@cache
def download(url: str) -> bytes:
    time.sleep(INTERVAL)
    return fetch(url, user_agent=USER_AGENT)


def source_url(source: Source) -> str:
    page_url = urljoin(SITE, source.page)
    return file_url(page_url, download(page_url).decode("utf-8"), source.link)


def read_source(source: Source) -> Iterator[dict[str, str]]:
    url = source_url(source)
    content = download(url)
    files = list(members(content, source.member)) if url.endswith(".zip") else [(url, content)]
    for name, data in files:
        yield from (row | {"取得元": url} for row in records(read_rows(name, data), source))


def month_of(row: dict[str, str]) -> str:
    return next(row[name] for name in MONTH_COLUMNS if name in row)


def by_month(rows: Iterable[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    return {month: list(group) for month, group in groupby(sorted(rows, key=month_of), key=month_of)}


def read_monthly(name: str) -> dict[str, list[dict[str, str]]]:
    rows = read_source(MONTHLY[name])
    if name != "prescription_adoption_by_city":
        return by_month(rows)
    # 市区町村別のファイルには年月が無い。同じ ZIP の都道府県別のファイルの最新の月と同じ時点
    latest = max(read_monthly("prescription_adoption_by_prefecture"))
    return by_month({"年月": latest} | row for row in rows)


def ingest_monthly(name: str) -> None:
    months = read_monthly(name)
    columns = pa.schema([(column, pa.string()) for column in next(iter(months.values()))[0]])
    ingest(
        f"digital_agency._source.{name}",
        dict.fromkeys(months, source_url(MONTHLY[name])),
        lambda month, out: write_rows(months[month], out, columns),
    )


def fetch_all(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, source in SOURCES.items():
        write(read_source(source), folder / f"{name}.parquet")
    for name in MONTHLY:
        ingest_monthly(name)
