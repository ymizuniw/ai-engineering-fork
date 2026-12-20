"""第5回 宿題（実装）: 前後ページを付ける処理のテスト。APIもDBも使わない。"""

import json

from app import retrieval, tools


def _page(document_id, number):
    return {"page_id": f"{document_id}-p{number:03d}", "document_id": document_id,
            "page": number, "content": f"{document_id} p.{number}"}


PAGES = [_page("lec01-main", n) for n in (1, 2, 3)] + [_page("lec02-main", n) for n in (1, 2, 3, 4)]


def _ids(results):
    return [(r["page_id"], r["role"]) for r in results]


def test_adds_previous_and_next_page():
    hit = {**PAGES[4], "distance": 0.1}  # lec02 p.2
    results = retrieval.add_neighbors([hit], PAGES, width=1)
    assert _ids(results) == [("lec02-main-p002", "hit"), ("lec02-main-p001", "neighbor"),
                             ("lec02-main-p003", "neighbor")]
    assert results[0]["distance"] == 0.1
    assert results[1]["neighbor_of"] == "lec02-main-p002"
    assert results[1]["content"] == "lec02-main p.1"


def test_does_not_cross_documents():
    results = retrieval.add_neighbors([PAGES[2], PAGES[3]], PAGES, width=1)  # lec01 p.3, lec02 p.1
    assert _ids(results) == [("lec01-main-p003", "hit"), ("lec01-main-p002", "neighbor"),
                             ("lec02-main-p001", "hit"), ("lec02-main-p002", "neighbor")]


def test_no_duplicates_and_hits_stay_hits():
    # p.2 と p.3 がどちらも当たった。p.3 は前後ページとして重複させない。
    results = retrieval.add_neighbors([PAGES[4], PAGES[5]], PAGES, width=1)
    assert _ids(results) == [("lec02-main-p002", "hit"), ("lec02-main-p001", "neighbor"),
                             ("lec02-main-p003", "hit"), ("lec02-main-p004", "neighbor")]


def test_width_zero_returns_hits_only():
    assert _ids(retrieval.add_neighbors([PAGES[4]], PAGES, width=0)) == [("lec02-main-p002", "hit")]


def test_tool_uses_neighbors_when_enabled(monkeypatch):
    monkeypatch.setattr("app.config.RAG_NEIGHBORS", 1)
    monkeypatch.setattr(retrieval, "search", lambda *_: [PAGES[4]])
    monkeypatch.setattr(retrieval, "load_pages", lambda *_: PAGES)
    results = json.loads(tools.search_materials("質問"))["results"]
    assert [r["page_id"] for r in results] == ["lec02-main-p002", "lec02-main-p001", "lec02-main-p003"]


def test_duplicate_hits_and_unknown_page():
    unknown = {"page_id": "other-p001", "document_id": "other", "page": 1}
    results = retrieval.add_neighbors([PAGES[0], PAGES[0], unknown], PAGES, width=1)
    assert _ids(results) == [("lec01-main-p001", "hit"), ("lec01-main-p002", "neighbor"),
                             ("other-p001", "hit")]


def test_tool_uses_plain_search_when_disabled(monkeypatch):
    monkeypatch.setattr("app.config.RAG_NEIGHBORS", 0)
    monkeypatch.setattr(retrieval, "search", lambda *_: [PAGES[4]])
    results = json.loads(tools.search_materials("質問"))["results"]
    assert results == [PAGES[4]]
