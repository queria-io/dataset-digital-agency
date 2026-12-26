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
    assert list(da.records(rows, 1)) == [{"年度": "2024", "名前": "水道"}]


def test_records_with_the_same_heading_stop():
    with pytest.raises(ValueError, match="同じ名前"):
        list(da.records([["年度", "年度"], ["1", "2"]], 0))
