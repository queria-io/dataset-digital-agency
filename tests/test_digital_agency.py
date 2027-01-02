import datetime
import io
import zipfile

import pytest

from pipelines import digital_agency as da

PAGE_URL = "https://www.digital.go.jp/resources/example"


def test_text():
    assert [da.text(cell) for cell in (3320.0, 0.5, datetime.date(2026, 4, 1), " 水道 ")] == ["3320", "0.5", "2026-04-01", "水道"]


def test_file_url_takes_the_latest():
    page = '<a href="/a/20250401_table.zip">旧</a><a href="/b/20260401_table.zip">新</a><a href="/c/20270401_other.zip">別</a>'
    assert da.file_url(PAGE_URL, page, r"table\.zip") == "https://www.digital.go.jp/b/20260401_table.zip"
    with pytest.raises(ValueError, match="無い"):
        da.file_url(PAGE_URL, page, r"missing\.zip")


def test_members_match_the_file_name():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("folder/2024.csv", "a")
        archive.writestr("folder/読み方.txt", "b")
    assert list(da.members(buffer.getvalue(), r"\d{4}\.csv")) == [("2024.csv", b"a")]


@pytest.mark.parametrize("encoding", ["utf-8-sig", "cp932"])
def test_records_skip_blank_rows(encoding):
    rows = da.read_rows("a.csv", "番号,\n年度,名前\n2024,水道\n,\n".encode(encoding))
    assert list(da.records(rows, da.Source("", "", header=1))) == [{"年度": "2024", "名前": "水道"}]


def test_records_with_the_same_heading_stop():
    with pytest.raises(ValueError, match="同じ名前"):
        list(da.records([["年度", "年度"], ["1", "2"]], da.Source("", "")))


def test_records_join_two_heading_rows():
    rows = [["", "病院", "病院"], ["年月", "導入率", "導入施設数"], ["2026-11-01", "0.5", "2"]]
    assert list(da.records(rows, da.Source("", "", header_rows=2))) == [{"年月": "2026-11-01", "病院_導入率": "0.5", "病院_導入施設数": "2"}]


def test_records_find_and_fill_merged_headings():
    rows = [["一覧", "", "", "", ""], ["更新日", "コード", "", "名前", ""], ["", "更新後", "更新前", "更新後", "更新前"], ["2026-12-01", "47", "-", "A銀行", "-"]]
    assert list(da.records(rows, da.Source("", "", header="コード", header_rows=2, merged_header=True))) == [
        {"更新日": "2026-12-01", "コード_更新後": "47", "コード_更新前": "-", "名前_更新後": "A銀行", "名前_更新前": "-"}
    ]


def test_grouped():
    rows = [{"時点": month, "値": value} for month, value in (("2026-11-01", "1"), ("2026-10-01", "2"), ("2026-11-01", "3"))]
    assert {unit: [row["値"] for row in group] for unit, group in da.grouped(rows, ("時点",)).items()} == {"2026-10-01": ["2"], "2026-11-01": ["1", "3"]}


def test_transposed_keeps_the_order_of_same_names():
    rows = [["", "", "池田町", "池田町"], ["体制", "CIOの任命", "実施", "未実施"]]
    assert [(row["番号"], row["団体名"], row["値"]) for row in da.records(rows, da.Source("", "", transposed=True))] == [("1", "池田町", "実施"), ("2", "池田町", "未実施")]
