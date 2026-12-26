from lunchlever.catalogue import products, search


def test_a_match_names_its_source_and_its_words():
    best = search("Do you have something vegan?")[0]
    assert (best["id"], best["matched"]) == ("P-04", ["vegan"])


def test_german_words_find_the_same_product():
    assert search("Kühlschrank für die Schichtarbeit")[0]["id"] == "P-03"


def test_nothing_fitting_gives_nothing():
    assert search("We need printer paper") == []
    assert search("") == []


def test_ids_are_unique_and_versioned():
    assert len(products()) == 8
    assert all(p["version"] for p in products().values())
