from datetime import datetime
import store


def offer(url, price, model="apple iphone 17", storage="256"):
    return {"url": url, "source": "btech", "model": model, "storage": storage,
            "ram": "8", "sim": "dual", "color": None, "price": price,
            "currency": "EGP", "stock": "InStock", "error": None}


def test_same_url_same_day_is_one_row(tmp_path):
    db = str(tmp_path / "t.db")
    day1 = datetime(2026, 12, 10, 9, 0, 0)
    store.save([offer("u1", "80000")], path=db, when=day1)
    store.save([offer("u1", "79000")], path=db, when=day1)
    con = store.connect(db)
    rows = con.execute("select count(*) from offers").fetchone()[0]
    price = con.execute("select price from offers").fetchone()[0]
    con.close()
    assert rows == 1
    assert price == 79000


def test_new_day_keeps_a_second_row(tmp_path):
    db = str(tmp_path / "t.db")
    store.save([offer("u1", "80000")], path=db, when=datetime(2026, 12, 10, 9, 0, 0))
    store.save([offer("u1", "76000")], path=db, when=datetime(2026, 12, 11, 9, 0, 0))
    con = store.connect(db)
    rows = con.execute("select count(*) from offers").fetchone()[0]
    con.close()
    assert rows == 2


def test_history_returns_each_day_cheapest(tmp_path):
    db = str(tmp_path / "t.db")
    store.save([offer("u1", "80000"), offer("u2", "78000")], path=db,
               when=datetime(2026, 12, 10, 9, 0, 0))
    store.save([offer("u1", "70000")], path=db, when=datetime(2026, 12, 11, 9, 0, 0))
    rows = store.history("apple iphone 17", "256", path=db)
    assert len(rows) == 2
    assert rows[0][2] == 78000
    assert rows[1][2] == 70000


def test_unpriced_offer_is_stored_not_dropped(tmp_path):
    db = str(tmp_path / "t.db")
    bad = offer("u3", None)
    bad["error"] = "blocked: cloudflare"
    store.save([bad], path=db, when=datetime(2026, 12, 10, 9, 0, 0))
    con = store.connect(db)
    row = con.execute("select price, error from offers").fetchone()
    con.close()
    assert row[0] is None
    assert row[1] == "blocked: cloudflare"


def test_cached_returns_recent_query(tmp_path):
    db = str(tmp_path / "t.db")
    store.save([offer("u1", "80000")], path=db, query="iphone 17",
               when=datetime(2026, 12, 10, 9, 0, 0))
    rows = store.cached("iphone 17", path=db, hours=6,
                        now=datetime(2026, 12, 10, 11, 0, 0))
    assert len(rows) == 1
    assert rows[0]["price"] == 80000


def test_cached_is_empty_when_old(tmp_path):
    db = str(tmp_path / "t.db")
    store.save([offer("u1", "80000")], path=db, query="iphone 17",
               when=datetime(2026, 12, 10, 9, 0, 0))
    rows = store.cached("iphone 17", path=db, hours=6,
                        now=datetime(2026, 12, 10, 20, 0, 0))
    assert rows == []


def test_cached_ignores_other_queries(tmp_path):
    db = str(tmp_path / "t.db")
    store.save([offer("u1", "80000")], path=db, query="iphone 17",
               when=datetime(2026, 12, 10, 9, 0, 0))
    rows = store.cached("samsung a55", path=db, hours=6,
                        now=datetime(2026, 12, 10, 10, 0, 0))
    assert rows == []


def test_movement_is_none_with_one_point(tmp_path):
    db = str(tmp_path / "t.db")
    store.save([offer("u1", "80000")], path=db, when=datetime(2026, 12, 10, 9, 0, 0))
    assert store.movement("u1", path=db) is None


def test_movement_reports_first_and_last(tmp_path):
    db = str(tmp_path / "t.db")
    store.save([offer("u1", "80000")], path=db, when=datetime(2026, 12, 10, 9, 0, 0))
    store.save([offer("u1", "75000")], path=db, when=datetime(2026, 12, 10, 12, 0, 0))
    moved = store.movement("u1", path=db)
    assert moved == (80000, 75000, 2)


def test_movement_is_none_when_price_did_not_change(tmp_path):
    db = str(tmp_path / "t.db")
    store.save([offer("u1", "80000")], path=db, when=datetime(2026, 12, 10, 9, 0, 0))
    store.save([offer("u1", "80000")], path=db, when=datetime(2026, 12, 10, 12, 0, 0))
    assert store.movement("u1", path=db) is None
