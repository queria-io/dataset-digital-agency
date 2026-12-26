# ビルドと更新

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
uv run python -m pytest -q tests
scripts/build.sh   # fdl checkout → python main.py → fdl commit
```

`pipelines/digital_agency.py` が掲載ページのリンクからファイルを取得し、表ごとに 1 つの Parquet を `data/` に書きます。列名は元の見出しのまま、値は文字列のままです。数値への変換と、「001:」のような番号の除去は dbt の `stg` で行います。

ファイルを足すときは `SOURCES` に掲載ページ、ファイル名、見出しの行を書きます。Excel と CSV の両方があるときは Excel を選びます。CSV は値が丸められていて、㎥ などの文字が読めないものがあります。

月ごとの数字と財政の分析コメントのファイル（`ACCUMULATED`）には直近の分だけが載っています。`shared/ingest.py` で月などの単位ごとに `_source` の表に入れ、載らなくなった分の行も残します。PR のビルド確認では 1 単位だけを入れます。

重点計画と活動報告の PDF は `pipelines/white_papers.py` が取り込みます。新しい活動報告のページができたら `REPORTS` に足します。会議の資料は `pipelines/councils.py` が取り込みます。
