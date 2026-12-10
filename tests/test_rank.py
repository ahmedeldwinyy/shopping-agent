from rank import cluster, rank
from flags import flags, conflict
from core import parse

BTECH = "ابل ايفون 17، 256 جيجا، رام 8، شريحة الكترونية - ازرق"
AMAZON = "Apple iPhone 17 (256 GB) - Black with Face ID | Tax Paid | 2 Years Official Warranty"


def offer(model, storage, ram, sim, price, stock="https://schema.org/InStock", source="btech"):
    return {"model": model, "storage": storage, "ram": ram, "sim": sim,
            "price": price, "currency": "EGP", "stock": stock,
            "url": "https://example.com/p?price=" + str(price), "source": source}


def test_two_stores_parse_to_the_same_model():
    a = parse(BTECH)
    b = parse(AMAZON)
    assert a["model"] == b["model"]
    assert a["storage"] == b["storage"] == "256"


def test_same_variant_from_two_stores_clusters():
    a = parse(BTECH)
    b = parse(AMAZON)
    offers = [offer(a["model"], a["storage"], a["ram"], a["sim"], "72164"),
              offer(b["model"], b["storage"], b["ram"], b["sim"], "73027", source="amazon")]
    assert len(cluster(offers)) == 1


def test_different_storage_does_not_cluster():
    offers = [offer("apple iphone 17", "256", "8", "dual", "72164"),
              offer("apple iphone 17", "512", "8", "dual", "73748")]
    assert len(cluster(offers)) == 2


def test_cheapest_wins_and_rows_sorted():
    offers = [offer("apple iphone 17", "256", "8", "esim", "90000"),
              offer("apple iphone 17", "256", "8", "esim", "70000"),
              offer("apple iphone 17", "512", "8", "dual", "95000")]
    rows = rank(cluster(offers))
    assert len(rows) == 2
    assert rows[0]["best"]["price"] == "70000"
    assert rows[1]["best"]["price"] == "95000"


def test_unpriced_offer_is_kept_not_dropped():
    bad = {"model": "apple iphone 17", "storage": "256", "ram": "8", "sim": "dual",
           "price": None, "currency": None, "stock": None, "url": "https://example.com/fail"}
    offers = [offer("apple iphone 17", "256", "8", "dual", "80000"), bad]
    rows = rank(cluster(offers))
    assert len(rows) == 1
    assert len(rows[0]["unpriced"]) == 1
    assert rows[0]["count"] == 2


def test_out_of_stock_flag():
    o = offer("apple iphone 17", "256", "8", "dual", "80000",
              stock="https://schema.org/OutOfStock")
    assert "stock?" in flags(o, [80000.0])


def test_installment_flag():
    o = offer("apple iphone 17", "256", "8", "dual", "3000")
    assert "installment?" in flags(o, [80000.0, 82000.0])


def test_clean_row_has_no_flags():
    o = offer("apple iphone 17", "256", "8", "dual", "80000")
    assert flags(o, [80000.0, 81000.0]) == []


def test_disagreeing_sim_is_a_conflict():
    offers = [offer("apple iphone 17", "256", "8", "dual", "80000"),
              offer("apple iphone 17", "256", "8", "esim", "81000")]
    assert conflict(offers) is True


def test_same_sim_is_not_a_conflict():
    offers = [offer("apple iphone 17", "256", "8", "dual", "80000"),
              offer("apple iphone 17", "256", "8", "dual", "81000")]
    assert conflict(offers) is False
