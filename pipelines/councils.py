"""デジタル庁のサイトの会議のページから、資料の PDF の一覧・原本・文字起こしを取り込む。

取り込みは shared/council_materials.py。

出力: digital_agency._source.council_links（1 行 = 会議のページの PDF へのリンク）、
      digital_agency._source.council_files（1 行 = 取得した PDF。ページごとの文字起こしを持つ）
"""

import os
import re

from shared.council_materials import Site, ingest_files, ingest_links

SITE = Site(
    catalog="digital_agency",
    index_url="https://www.digital.go.jp/councils",
    is_council=lambda url: re.fullmatch(r"https://www\.digital\.go\.jp/councils/[^/?#]+", url) is not None,
    user_agent="queria-dataset-digital-agency (+https://queria.io/)",
    # 開催回のページは会議のページの下にある。会議どうしのリンクはたどらない
    follows=lambda council, link: link.url.startswith(council + "/"),
)
# これを超えたら次の PDF に進まず、残りを次の回に回す
MAX_MINUTES = int(os.environ.get("COUNCILS_MAX_MINUTES", "90"))


def download_councils() -> None:
    ingest_files(SITE, ingest_links(SITE, skip_unchanged=True), max_minutes=MAX_MINUTES)
