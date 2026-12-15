"""Offline regression checks for each stage."""

import pytest
from src.ingest import validate, SOURCES


def test_csv():
    assert (
        len(
            validate(
                "water.csv", b"state,sector,date,value\nSarawak,domestic,2024-01-01,599"
            )
        )
        == 64
    )
    with pytest.raises(ValueError):
        validate("water.csv", b"<html>access denied</html>")


def test_sources():
    assert len(SOURCES) == 11
    assert all(
        url.startswith(
            ("https://catalog.sarawak.gov.my/", "https://storage.data.gov.my/")
        )
        for url in SOURCES.values()
    )
