# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：glossary_search_glossary({'query': '3レベル'})
- STEP 3 の [tool call]：
- STEP 4 の [tool call]：
- 気づき・疑問：

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎
- やったこと：`app/mcp_server.py` に `server.tool()(tools.get_lecture_summary)` を 1 行足した。エージェント側（`app/mcp_servers.json`、`app/mcp_agent.py`）は変えていない。
- 結果：
  - `--list-tools` のツールが 1 個から 2 個になり、`glossary_get_lecture_summary` が増えた（引数: `{"lecture": {"title": "Lecture", "type": "integer"}}`）
  - 「第2回では何を学びますか？」の [tool call]：`glossary_get_lecture_summary({'lecture': 2})`
  - [usage]：入力 1,264 tokens / 出力 251 tokens / モデル応答 2 回
  - `uv run pytest -q`：21 passed
- 気づき・疑問：エージェントは起動ごとにサーバーへツール一覧を問い合わせるので、サーバー側の 1 行だけで新しいツールが使えた。モデルは docstring の「第3回では何を学ぶ？のように…」という説明を見て、`search_glossary` ではなく `get_lecture_summary` を選んでいた。説明文がツール選択を決めている。
