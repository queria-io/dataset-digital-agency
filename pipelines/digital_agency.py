"""デジタル庁のサイトのファイルを取得し、表ごとに 1 つの Parquet にする。

ファイルの URL は更新のたびに変わるので、掲載ページのリンクからたどる。Excel と CSV の両方があるときは、
値が丸められていない Excel を読む。列名は元の見出しのまま、値は文字列のままにする。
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
from itertools import batched, chain, islice
from pathlib import Path
from urllib.parse import urljoin

import pyarrow as pa
import pyarrow.parquet as pq
from python_calamine import CalamineWorkbook

from shared.fetch import fetch, replacing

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


SOURCES = {
    "water_supply_indicators": Source("govdashboard/watersupply", r"watersupply_table_01\.zip"),
    "water_supply_survey_items": Source("govdashboard/watersupply", r"watersupply_table_02\.zip", r"\d{4}\.csv"),
    # 1 行目は調査項目の番号
    "administrative_procedures": Source("procedures-survey-results", r"procedures_survey_result_outline_02\.xlsx", header=1),
    "childcare": Source("govdashboard/childcare", r"childcare\.zip"),
    # 市区町村の名前とコードの対応に使う
    "municipalities": Source("japandashboard/municipal-finance", r"municipal-finance\.zip", r"finance_data_table_master\.csv"),
}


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


def records(rows: Iterable[Row], header: int) -> Iterator[dict[str, str]]:
    body = islice(rows, header, None)
    names = next(body)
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


def download(url: str) -> bytes:
    time.sleep(INTERVAL)
    return fetch(url, user_agent=USER_AGENT)


def read_source(source: Source) -> Iterator[dict[str, str]]:
    page_url = urljoin(SITE, source.page)
    url = file_url(page_url, download(page_url).decode("utf-8"), source.link)
    content = download(url)
    files = list(members(content, source.member)) if url.endswith(".zip") else [(url, content)]
    for name, data in files:
        yield from (row | {"取得元": url} for row in records(read_rows(name, data), source.header))


def fetch_all(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, source in SOURCES.items():
        write(read_source(source), folder / f"{name}.parquet")
