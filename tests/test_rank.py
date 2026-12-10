from rank import cluster, rank
from flags import flags


def offer(model, storage, ram, sim, price, stock="https://schema.org/InStock"):
    return {"model": model, "storage": storage, "ram": ram, "sim": sim,
            "price": price, "currency": "EGP", "stock": stock,
            "url": "https://btech.com/ar/p/x?price=" + str(price), "source": "btech"}


def test_same_variant_clusters_together():
    offers = [offer("ايفون 17", "256", "8", "esim", "72164"),
              offer("ايفون 17", "256", "8", "esim", "73000")]
    assert len(cluster(offers)) == 1


def test_cheapest_wins_and_rows_sorted():
    offers = [offer("ايفون 17", "256", "8", "esim", "90000"),
              offer("ايفون 17", "256", "8", "esim", "70000"),
              offer("ايفون 17", "512", "8", "dual", "95000")]
    rows = rank(cluster(offers))
    assert len(rows) == 2
    assert rows[0]["best"]["price"] == "70000"
    assert rows[1]["best"]["price"] == "95000"


def test_unpriced_offer_is_kept_not_dropped():
    bad = {"model": "ايفون 17", "storage": "256", "ram": "8", "sim": "dual",
           "price": None, "currency": None, "stock": None, "url": "https://btech.com/ar/p/fail"}
    offers = [offer("ايفون 17", "256", "8", "dual", "80000"), bad]
    rows = rank(cluster(offers))
    assert len(rows) == 1
    assert len(rows[0]["unpriced"]) == 1
    assert rows[0]["count"] == 2


def test_missing_specs_flag_match():
    o = offer("ايفون 17", None, None, "?", "80000")
    assert "match?" in flags(o, [80000.0])


def test_out_of_stock_flag():
    o = offer("ايفون 17", "256", "8", "dual", "80000", stock="https://schema.org/OutOfStock")
    assert "stock?" in flags(o, [80000.0])


def test_installment_flag():
    o = offer("ايفون 17", "256", "8", "dual", "3000")
    assert "installment?" in flags(o, [80000.0, 82000.0])


def test_clean_row_has_no_flags():
    o = offer("ايفون 17", "256", "8", "dual", "80000")
    assert flags(o, [80000.0, 81000.0]) == []
