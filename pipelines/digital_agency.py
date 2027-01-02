"""デジタル庁のサイトのファイルを取得し、表ごとに 1 つの Parquet にする。

ファイルの URL は更新のたびに変わるので、掲載ページのリンクからたどる。Excel と CSV の両方があるときは、
値が丸められていない Excel を読む。列名は元の見出しのまま、値は文字列のままにする。

月ごとの数字などのファイルには直近の分しか載らないので、shared.ingest で月などの単位ごとに _source の表に入れ、
載らなくなった分の行も残す。
"""

import csv
import datetime
import hashlib
import html
import io
import re
import time
import zipfile
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import cache
from itertools import accumulate as accumulate_values
from itertools import batched, chain, dropwhile, groupby, islice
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
    header: int | str = 0  # 見出しの行の番号。文字列なら、その見出しのある最初の行
    header_rows: int = 1  # 見出しの行の数。2 なら上下の見出しを「_」でつなぐ
    merged_header: bool = False  # 上の見出しが右の列まで結合されている
    sheet: int = 0  # シートの番号
    transposed: bool = False  # 団体が横に並ぶ表。団体と項目の組ごとに 1 行にする
    unit: tuple[str, ...] = ("年月",)  # ACCUMULATED で行を入れ替える単位の列


PMH, PMH_FILE = "govdashboard/pmh-medical-expense-subsidies", r"pmh-medical-expense-subsidies\.zip"
NURSING, NURSING_FILE = "govdashboard/nursing-care-productivity", r"nursing-care-productivity\.zip"
PRESCRIPTION, PRESCRIPTION_FILE = "govdashboard/electronic-prescription", r"electronic_prescription_table\.zip"
DX, DX_FILE = "govdashboard/local-government-dx", r"local_governmentdx_table_01\.zip"
FAMILY, FAMILY_FILE = "govdashboard/municipal-child-family-support", r"municipalchildfamilysupport\.zip"
REGULATIONS, REGULATIONS_FILE = "govdashboard/administrative_research", r"administrative-research-committee_02\.xlsx"
MY_NUMBER = "govdashboard/mynumber_card_penetration_usage"
GBIZ_ID, GBIZ_ID_FILE = "govdashboard/gbiz-id", r"gbiz-id\.zip"
ACCOUNTS = "/policies/account_registration/list-registerable-account"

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
    "school_affairs": Source("govdashboard/school-affairs-dx", r"school-affairs-dx\.zip"),
    "high_school_entrance": Source("govdashboard/high-school-entrance-examinations-digitalization", r"digitalization_table\.zip"),
    "front_yard_reform": Source("govdashboard/front-yard-reform", r"front-yard-reform_table_01\.zip"),
    "dx_cities": Source(DX, DX_FILE, r".*市区町村比較\.xlsx", transposed=True),
    "dx_prefectures": Source(DX, DX_FILE, r".*都道府県比較\.xlsx", transposed=True),
    "online_applications_cities": Source(DX, DX_FILE, r"市区町村毎.*申請率\.xlsx", transposed=True),
    "online_applications_prefectures": Source(DX, DX_FILE, r"都道府県の.*申請率\.xlsx", transposed=True),
    "joint_procurements": Source("govdashboard/prefecture_local_government_system_joint_prefecture", r"joint-prefecture_table\.xlsx"),
    "open_data_sites": Source("data_local_governments", r"opendata_lg_list_01\.xlsx", header=2),
    "family_support_indicators": Source(FAMILY, FAMILY_FILE, r"こども家庭相談.*\.xlsx"),
    "child_consultations": Source(FAMILY, FAMILY_FILE, r"児童相談受付件数.*\.xlsx"),
    "child_abuse_consultations": Source(FAMILY, FAMILY_FILE, r"虐待相談対応件数\.xlsx"),
    "analog_regulations": Source(REGULATIONS, REGULATIONS_FILE, header=1),
    "recording_media_regulations": Source(REGULATIONS, REGULATIONS_FILE, header=1, header_rows=2, sheet=2),
    # 公金受取口座を登録できる金融機関。業態と都道府県は業態別のファイルだけにある
    "financial_institutions": Source(ACCOUNTS, r"account_registration_finance_01\.xlsx", header="金融機関コード"),
    "financial_institution_changes": Source(
        ACCOUNTS, r"account_registration_finance_outline_02\.xlsx", header="金融機関コード", header_rows=2, merged_header=True
    ),
    "financial_institutions_bank": Source(f"{ACCOUNTS}/bank", r"account_registration_bank_01\.xlsx", header="金融機関コード"),
    "financial_institutions_shinkin": Source(f"{ACCOUNTS}/shinkin", r"account_registration_shinkin_01\.xlsx", header="金融機関コード"),
    "financial_institutions_shinkumi": Source(f"{ACCOUNTS}/shinkumi", r"account_registration_shinkumi_01\.xlsx", header="金融機関コード"),
    "financial_institutions_ja": Source(f"{ACCOUNTS}/ja", r"account_registration_ja_01\.xlsx", header="金融機関コード"),
    "financial_institutions_jf": Source(f"{ACCOUNTS}/jf", r"account_registration_jf_01\.xlsx", header="金融機関コード"),
    "financial_institutions_others": Source(f"{ACCOUNTS}/others", r"account_registration_other_01r?\.xlsx", header="金融機関コード"),
    "my_number_annual": Source(MY_NUMBER, r"usage_table_annual\.xlsx"),
    "my_number_services": Source(MY_NUMBER, r"usage_table_local_government\.xlsx"),
}

# 単位ごとに入れ替える表
ACCUMULATED = {
    "healthcare_indicators": Source("govdashboard/healthcare-dx", r"healthcare_dx\.xlsx", header_rows=2),
    "prescription_adoption_by_prefecture": Source(PRESCRIPTION, PRESCRIPTION_FILE, r"都道府県別の導入状況\.xlsx", header_rows=2),
    "prescription_adoption_by_city": Source(PRESCRIPTION, PRESCRIPTION_FILE, r"市区町村別の導入状況\.xlsx", header_rows=2),
    "dispensing_results": Source(PRESCRIPTION, PRESCRIPTION_FILE, r"都道府県別の活用状況\.xlsx"),
    "medical_subsidy_verifications": Source(PMH, PMH_FILE, r"医療機関等の利用件数\.xlsx", unit=("時点",)),
    # 指標によって載っている月の範囲が違う
    "my_number_monthly": Source(MY_NUMBER, r"usage_table_monthly\.xlsx", unit=("年月", "指標名")),
    "public_money_accounts": Source("govdashboard/account_registration_status", r"account_registration_status\.xlsx"),
    "gbiz_id_accounts": Source(GBIZ_ID, GBIZ_ID_FILE, r"法人アカウントと個人アカウントの数\.xlsx", unit=("法人アカウントと個人アカウントの数",)),
    "gbiz_id_corporations": Source(GBIZ_ID, GBIZ_ID_FILE, r"法人割合\.xlsx", unit=("GビズIDを取得している法人割合",)),
    "gbiz_id_uses": Source(GBIZ_ID, GBIZ_ID_FILE, r"連携サービスの利用回数\.xlsx"),
    "finance_comments_by_city": Source("japandashboard/municipal-finance", r"municipal-finance\.zip", r"finance_data_table_comments\.xlsx", unit=("年度",)),
    "finance_comments_by_prefecture": Source("japandashboard/prefectural-finance", r"prefectural-finance\.zip", r"分析コメント.*\.xlsx", unit=("年度",)),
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
    try:
        return info.filename.encode("cp437").decode("cp932")
    except UnicodeEncodeError:  # 拡張フィールドにある UTF-8 の名前を zipfile が読んでいる
        return info.filename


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


def read_rows(name: str, content: bytes, sheet: int = 0) -> Iterator[Row]:
    """Excel の 1 シートか CSV の行。"""
    if name.endswith(".csv"):
        yield from csv.reader(io.StringIO(decode(content), newline=""))
    else:
        for row in CalamineWorkbook.from_filelike(io.BytesIO(content)).get_sheet_by_index(sheet).iter_rows():
            yield [text(cell) for cell in row]


def headings(rows: list[Row]) -> Row:
    """列名。見出しの中の改行と空白は除き、見出しの無い列は空のままにする。"""
    return ["_".join(re.sub(r"\s", "", cell) for cell in cells if cell) for cells in zip(*rows, strict=True)]


def filled(row: Row) -> Row:
    """結合されたセルの値を、空になっている右の列に写す。"""
    return list(accumulate_values(row, lambda left, cell: cell or left))


def transposed(rows: Iterable[Row]) -> Iterator[dict[str, str]]:
    """「区分・項目・団体ごとの値…」の行を、団体と項目の組ごとの行にする。同じ名前の団体があるので、並び順も残す。"""
    (_, _, *names), *body = rows
    for category, item, *values in body:
        for number, (name, value) in enumerate(zip(names, values, strict=True), 1):
            yield {"区分": category, "項目": item, "番号": str(number), "団体名": name, "値": value}


def records(rows: Iterable[Row], source: Source) -> Iterator[dict[str, str]]:
    if source.transposed:
        yield from transposed(rows)
        return
    if isinstance(source.header, str):
        body = dropwhile(lambda row: source.header not in row, rows)
    else:
        body = islice(rows, source.header, None)
    top, *below = islice(body, source.header_rows)
    names = headings([filled(top) if source.merged_header else top, *below])
    if len(set(filter(None, names))) != len([*filter(None, names)]):
        raise ValueError(f"見出しに同じ名前の列がある: {names}")
    yield from ({name: cell for name, cell in zip(names, row, strict=True) if name} for row in body if any(row))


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
        yield from (row | {"取得元": url} for row in records(read_rows(name, data, source.sheet), source))


def grouped(rows: Iterable[dict[str, str]], columns: tuple[str, ...]) -> dict[str, list[dict[str, str]]]:
    def key(row: dict[str, str]) -> str:
        # 単位はフォルダの名前になる。長い指標名はハッシュにして、上限の 255 バイトに収める
        first, *rest = (row[column] for column in columns)
        return " ".join([first, *(hashlib.sha256(value.encode()).hexdigest()[:12] for value in rest)])

    return {unit: list(group) for unit, group in groupby(sorted(rows, key=key), key=key)}


def with_month(name: str, rows: Iterable[dict[str, str]]) -> Iterator[dict[str, str]]:
    """年月の無いファイルに、同じ ZIP のほかのファイルから年月を付ける。"""
    if name == "prescription_adoption_by_city":
        # 都道府県別のファイルの最新の月と同じ時点
        latest = max(row["年月"] for row in read_source(ACCUMULATED["prescription_adoption_by_prefecture"]))
        yield from ({"年月": latest} | row for row in rows)
    elif name == "gbiz_id_uses":
        # 「12月」のように月だけが書かれている。アカウントの数のファイルと同じ 12 か月
        months = [row["法人アカウントと個人アカウントの数"] for row in read_source(ACCUMULATED["gbiz_id_accounts"])]
        for month, row in zip(months, rows, strict=True):
            if f"年{row['連携サービスの利用回数']}" not in month:
                raise ValueError(f"{name}: {month} と {row['連携サービスの利用回数']} の月が違う")
            yield {"年月": month} | row
    else:
        yield from rows


def accumulate(name: str) -> None:
    source = ACCUMULATED[name]
    units = grouped(with_month(name, read_source(source)), source.unit)
    columns = pa.schema([(column, pa.string()) for column in next(iter(units.values()))[0]])
    ingest(
        f"digital_agency._source.{name}",
        dict.fromkeys(units, source_url(source)),
        lambda unit, out: write_rows(units[unit], out, columns),
    )


def fetch_all(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, source in SOURCES.items():
        write(read_source(source), folder / f"{name}.parquet")
    for name in ACCUMULATED:
        accumulate(name)
