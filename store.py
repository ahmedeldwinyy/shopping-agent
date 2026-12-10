import os, sqlite3
from datetime import datetime, timedelta

DB = "data/shop.db"

SCHEMA = """
create table if not exists offers (
  url text not null,
  seen_day text not null,
  store text,
  model text,
  storage text,
  ram text,
  sim text,
  color text,
  price integer,
  currency text,
  stock text,
  error text,
  fetched_at text not null,
  primary key (url, seen_day)
);
create index if not exists offers_model on offers(model, storage);
create table if not exists price_points (
  url text not null,
  fetched_at text not null,
  price integer not null,
  primary key (url, fetched_at)
);
create table if not exists searches (
  query text not null,
  seen_day text not null,
  url text not null,
  fetched_at text not null,
  primary key (query, seen_day, url)
);
"""


def connect(path=DB):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    return con


def save(offers, path=DB, when=None, query=None):
    now = when or datetime.now()
    stamp = now.isoformat(timespec="seconds")
    day = stamp[:10]
    con = connect(path)
    saved = 0
    for o in offers:
        if not o.get("url"):
            continue
        price = o.get("price")
        try:
            price = int(float(price)) if price else None
        except Exception:
            price = None
        con.execute(
            "insert or replace into offers "
            "(url, seen_day, store, model, storage, ram, sim, color, price, currency,"
            " stock, error, fetched_at) values (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (o.get("url"), day, o.get("source"), o.get("model"), o.get("storage"),
             o.get("ram"), o.get("sim"), o.get("color"), price, o.get("currency"),
             o.get("stock"), o.get("error"), stamp))
        if price:
            con.execute("insert or ignore into price_points (url, fetched_at, price) "
                        "values (?,?,?)", (o.get("url"), stamp, price))
        if query:
            con.execute(
                "insert or replace into searches (query, seen_day, url, fetched_at) "
                "values (?,?,?,?)", (query, day, o.get("url"), stamp))
        saved += 1
    con.commit()
    con.close()
    return saved


def cached(query, path=DB, hours=6, now=None):
    now = now or datetime.now()
    cutoff = (now - timedelta(hours=hours)).isoformat(timespec="seconds")
    con = connect(path)
    rows = con.execute(
        "select o.url, o.store, o.model, o.storage, o.ram, o.sim, o.color, o.price,"
        " o.currency, o.stock, o.error from searches s join offers o"
        " on o.url = s.url and o.seen_day = s.seen_day"
        " where s.query = ? and s.fetched_at >= ?", (query, cutoff)).fetchall()
    con.close()
    out = []
    for r in rows:
        out.append({"url": r[0], "source": r[1], "model": r[2], "storage": r[3],
                    "ram": r[4], "sim": r[5], "color": r[6], "price": r[7],
                    "currency": r[8], "stock": r[9], "error": r[10], "name": None})
    return out


def movement(url, path=DB):
    con = connect(path)
    rows = con.execute(
        "select price, fetched_at from price_points where url = ? order by fetched_at",
        (url,)).fetchall()
    con.close()
    if len(rows) < 2 or rows[0][0] == rows[-1][0]:
        return None
    return rows[0][0], rows[-1][0], len(rows)


def history(model, storage=None, path=DB):
    con = connect(path)
    sql = ("select seen_day, store, min(price), count(*) from offers "
           "where model = ? and price is not null")
    args = [model]
    if storage:
        sql += " and storage = ?"
        args.append(storage)
    sql += " group by seen_day, store order by seen_day, min(price)"
    rows = con.execute(sql, args).fetchall()
    con.close()
    return rows
