"""デジタル庁のデータパイプライン。

1. デジタル庁のサイトの掲載ページからファイルをたどって取得し、data/ に書く
2. 重点計画・活動報告と会議の資料の PDF を取得し、文字起こしを _source の表に入れる
3. dbt: dbt ビルド
"""

import logging
from pathlib import Path

from dbt.cli.main import dbtRunner

from pipelines import councils, digital_agency, white_papers

logging.basicConfig(level=logging.INFO, format="%(message)s")


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbt.invoke(command).success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def fetch():
    digital_agency.fetch_all(Path("data"))
    white_papers.download_white_papers()
    councils.download_councils()


def main():
    fetch()
    dbt_build()


if __name__ == "__main__":
    main()
