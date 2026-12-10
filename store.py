import os, sqlite3
from datetime import datetime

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
"""


def connect(path=DB):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    return con


def save(offers, path=DB, when=None):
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
        saved += 1
    con.commit()
    con.close()
    return saved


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
