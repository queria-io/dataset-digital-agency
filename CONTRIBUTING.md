# ビルドと更新

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
uv run python -m pytest -q tests
scripts/build.sh   # fdl checkout → python main.py → fdl commit
```

`pipelines/digital_agency.py` が掲載ページのリンクからファイルを取得し、表ごとに 1 つの Parquet を `data/` に書きます。列名は元の見出しのまま、値は文字列のままです。数値への変換と、「001:」のような番号の除去は dbt の `stg` で行います。

ファイルを足すときは `SOURCES` に掲載ページ、ファイル名、見出しの行を書きます。Excel と CSV の両方があるときは Excel を選びます。CSV は値が丸められていて、㎥ などの文字が読めないものがあります。

月ごとの数字のファイル（`MONTHLY`）には直近の 12 か月分か最新の月だけが載っています。`shared/ingest.py` で月ごとに `_source` の表に入れ、載らなくなった月の行も残します。PR のビルド確認では最新の月だけを入れます。
