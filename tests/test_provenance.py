from scripts.check_archive import check


def test_recorded_evidence():
    assert check()["zip_entries"] == 24626
