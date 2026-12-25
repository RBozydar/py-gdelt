"""Offline regression tests for the weekly raw schema checks."""

from __future__ import annotations

import warnings

import pytest

from py_gdelt.models.articles import Article
from tests.integration.test_schema_drift import (
    SchemaDriftWarning,
    UnknownCodeWarning,
    archive_sample,
    check_country_codes,
    check_doc_payload,
    check_tsv_layout,
)


@pytest.fixture
def article() -> dict[str, str]:
    """A raw DOC result with wire aliases and an optional mobile URL."""
    return {
        "url": "https://example.test/article",
        "url_mobile": "",
        "title": "Climate",
        "domain": "example.test",
        "seendate": "20240101T000000Z",
        "sourcecountry": "United States",
        "language": "English",
    }


def test_wire_aliases_and_optional_keys(article: dict[str, str]) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error", SchemaDriftWarning)
        check_doc_payload({"articles": [article]})


def test_detects_drift_hidden_by_model_defaults(article: dict[str, str]) -> None:
    changed = {**article, "newfield": "unexpected"}
    del changed["sourcecountry"]
    parsed = Article.model_validate(changed)
    assert parsed.source_country is None
    assert "newfield" not in parsed.model_dump()
    with pytest.warns(SchemaDriftWarning, match=r"missing=.*sourcecountry.*extra=.*newfield"):
        check_doc_payload({"articles": [article, changed]})


@pytest.mark.parametrize("payload", [{}, {"articles": []}, {"articles": ["error"]}])
def test_bad_doc_results_fail(payload: object) -> None:
    with pytest.raises(AssertionError, match="DOC"):
        check_doc_payload(payload)


@pytest.mark.parametrize(("source", "width"), [("Events", 61), ("GKG", 27)])
def test_reports_short_and_extended_rows_before_parsing(source: str, width: int) -> None:
    valid = b"data" + b"\t" * (width - 1)
    sample = b"\r\n".join([valid, valid[:-1], valid + b"\tnew"])
    with pytest.warns(SchemaDriftWarning, match=rf"{source}.*{width - 1}: 1.*{width + 1}: 1"):
        rows = check_tsv_layout(sample, source=source, width=width)
    assert rows == [[b"data", *([b""] * (width - 1))]]


def test_rejects_empty_or_invalid_tsv() -> None:
    with pytest.raises(AssertionError, match="no records"):
        check_tsv_layout(b"\n", source="GKG", width=27)
    with pytest.warns(SchemaDriftWarning), pytest.raises(AssertionError, match="no 61-column"):
        check_tsv_layout(b"error", source="Events", width=61)


def test_rejects_unexpected_archive_source() -> None:
    manifest = "100 hash https://example.test/gdeltv2/20240101000000.gkg.csv.zip"
    with pytest.raises(AssertionError, match="Unexpected gkg archive URL"):
        archive_sample(manifest, "gkg", 50)


def test_region_codes_are_specific_to_actor_affiliations() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error", UnknownCodeWarning)
        check_country_codes({"AFR", "USA"}, {"US"})
    with pytest.warns(UnknownCodeWarning, match=r"actors=\[\], geography=\['AFR'\]"):
        check_country_codes({"AFR"}, {"AFR"})


def test_unknown_actor_and_geographic_codes_are_reported() -> None:
    with pytest.warns(UnknownCodeWarning, match=r"actors=\['ZZZ'\], geography=\['ZZ'\]"):
        check_country_codes({"USA", "ZZZ"}, {"US", "ZZ"})
