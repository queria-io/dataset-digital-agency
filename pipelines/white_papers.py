"""重点計画と活動報告の掲載ページから、PDF の一覧・原本・文字起こしを取り込む。

取り込みは shared/white_papers.py。掲載ページは決まっているので、リンク先のページはたどらない。
新しい活動報告のページができたら、REPORTS に足す。

出力: digital_agency._source.white_paper_links（1 行 = 掲載ページの PDF へのリンク）、
      digital_agency._source.white_paper_files（1 行 = 取得した PDF。ページごとの文字起こしを持つ）
"""

import os

from shared.white_papers import WhitePaper, ingest_white_papers

POLICIES = "https://www.digital.go.jp/policies/"
PLANS = ("priority-policy-program", "priority-policy-program-past")
# 前の年の報告へのリンクが載っている年があるので、古い順に並べる
REPORTS = ("report-202109-202208", "report-202209-202308", "report-202309-202408", "report-2025")


def pages(*names: str) -> tuple[str, ...]:
    return tuple(POLICIES + name for name in names)


PAPERS = [
    WhitePaper("デジタル社会の実現に向けた重点計画", POLICIES + PLANS[0], pages=pages(*PLANS), dated_files=True),
    WhitePaper("デジタル庁活動報告", POLICIES + REPORTS[-1], pages=pages(*REPORTS)),
    WhitePaper("デジタル庁四半期活動報告", POLICIES + "periodic-briefing", pages=pages("periodic-briefing")),
]
# これを超えたら次の PDF に進まず、残りを次の回に回す
MAX_MINUTES = int(os.environ.get("WHITE_PAPERS_MAX_MINUTES", "60"))


def download_white_papers() -> None:
    ingest_white_papers(
        "digital_agency", PAPERS, user_agent="queria-dataset-digital-agency (+https://queria.io/)", max_minutes=MAX_MINUTES
    )
