"""Check the upstream DOC wire format, v2 archive layouts and lookup coverage.

Run with pytest tests/integration/test_schema_drift.py -m integration.
The file checks share one sample per type from the latest completed update.
"""

from __future__ import annotations

import io
import re
import warnings
import zipfile
from collections import Counter
from itertools import islice
from typing import TYPE_CHECKING

import httpx
import pytest

from py_gdelt.exceptions import RateLimitError
from py_gdelt.filters import DocFilter
from py_gdelt.lookups import CAMEOCodes, Countries, GKGThemes
from py_gdelt.models.articles import Article
from py_gdelt.models.events import Event
from py_gdelt.models.gkg import GKGRecord
from py_gdelt.parsers.events import EventsParser
from py_gdelt.parsers.gkg import GKGParser
from py_gdelt.sources.files import FILE_TYPE_PATTERNS, LAST_UPDATE_URL
from py_gdelt.utils.urls import normalize_data_url


if TYPE_CHECKING:
    from py_gdelt import GDELTClient


pytestmark = [pytest.mark.integration, pytest.mark.timeout(90)]

# Actor affiliations can be regions. Geographic fields use country codes.
# CAMEO 1.1b3, Table 3.3 https://data.gdeltproject.org/documentation/CAMEO.Manual.1.1b3.pdf#page=105
ACTOR_REGIONS = frozenset(
    [
        "AFR",
        "ASA",
        "BLK",
        "CRB",
        "CAU",
        "CFR",
        "CAS",
        "CEU",
        "EIN",
        "EAF",
        "EEU",
        "EUR",
        "LAM",
        "MEA",
        "MDT",
        "NAF",
        "NMR",
        "PGS",
        "SCN",
        "SAM",
        "SAS",
        "SEA",
        "SAF",
        "WAF",
        "WST",
    ]
)


class SchemaDriftWarning(UserWarning):
    """The upstream JSON or TSV format has changed."""


class UnknownCodeWarning(UserWarning):
    """A code found in live data is absent from a local lookup."""


def check_doc_payload(payload: object) -> None:
    """Check all raw articles before Pydantic drops extra keys or fills defaults."""
    assert isinstance(payload, dict), "DOC response must be an object"
    articles = payload.get("articles")
    assert isinstance(articles, list), "DOC response must contain an articles array"
    assert articles, "DOC returned no articles to inspect"

    expected = {"url", "title", "seendate", "domain", "sourcecountry", "language"}
    optional = {"url_mobile", "socialimage", "tone", "sharecount"}
    missing: set[str] = set()
    extra: set[str] = set()
    for article in articles:
        assert isinstance(article, dict), "Expected an object for each DOC article"
        missing.update(expected - article.keys())
        extra.update(article.keys() - expected - optional)
    if missing or extra:
        warnings.warn(
            f"DOC article fields missing={sorted(missing)}, extra={sorted(extra)}",
            SchemaDriftWarning,
            stacklevel=2,
        )
    for article in articles:
        assert Article.model_validate(article).url, "DOC article has an empty URL"


def check_tsv_layout(data: bytes, *, source: str, width: int) -> list[list[bytes]]:
    """Inspect raw column counts including trailing empties and rows parsers would skip."""
    rows = [line.split(b"\t") for line in data.splitlines() if line]
    assert rows, f"{source} archive has no records to inspect"
    unexpected = Counter(len(row) for row in rows if len(row) != width)
    if unexpected:
        warnings.warn(
            f"{source} expected {width} TSV columns, unexpected widths (width: rows) "
            f"{dict(unexpected)}",
            SchemaDriftWarning,
            stacklevel=2,
        )
    valid = [row for row in rows if len(row) == width]
    assert valid, f"{source} has no {width}-column records"
    return valid


@pytest.fixture(scope="module")
def latest_manifest() -> str:
    """Fetch the small current update manifest once, without the historical index."""
    response = httpx.get(LAST_UPDATE_URL, timeout=30)
    response.raise_for_status()
    return response.text


def archive_sample(manifest: str, file_type: str, limit: int) -> bytes:
    """Read the first records of a single archive from the official data host."""
    suffix = FILE_TYPE_PATTERNS[file_type]
    urls = [line.split()[-1] for line in manifest.splitlines() if line.endswith(suffix)]
    assert len(urls) == 1, f"Expected one {file_type} archive in {LAST_UPDATE_URL}"
    url = normalize_data_url(urls[0])
    assert re.fullmatch(
        r"https://data\.gdeltproject\.org/gdeltv2/\d{14}" + re.escape(suffix), url
    ), f"Unexpected {file_type} archive URL"
    response = httpx.get(url, timeout=60)
    response.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        assert len(archive.namelist()) == 1, f"Expected one TSV file in {url}"
        with archive.open(archive.namelist()[0]) as stream:
            return b"".join(islice(stream, limit))


@pytest.fixture(scope="module")
def events_sample(latest_manifest: str) -> bytes:
    """Share one Events archive between the layout and lookup tests."""
    return archive_sample(latest_manifest, "export", 100)


@pytest.fixture(scope="module")
def gkg_sample(latest_manifest: str) -> bytes:
    """Share one GKG archive between the layout and lookup tests."""
    return archive_sample(latest_manifest, "gkg", 50)


@pytest.mark.asyncio
async def test_doc_api_schema_drift(gdelt_client: GDELTClient) -> None:
    """Inspect DOC article keys as sent on the wire, including sourcecountry."""
    doc = gdelt_client.doc
    params = doc._build_params(DocFilter(query="climate", timespan="24h", max_results=10))
    try:
        payload = await doc._get_json(doc.BASE_URL, params=params)
    except RateLimitError:
        pytest.skip("DOC probe unavailable (HTTP 429)")
    check_doc_payload(payload)


def test_events_file_schema_drift(events_sample: bytes) -> None:
    """Verify positional identifiers, dates and event codes in the v2 export."""
    rows = check_tsv_layout(events_sample, source="Events", width=61)
    for row in rows:
        assert row[0].isdigit(), "Expected GLOBALEVENTID in column 1"
        assert re.fullmatch(rb"\d{8}", row[1]), "Expected SQLDATE in column 2"
        assert row[26].isdigit(), "Expected EventCode in column 27"
        assert re.fullmatch(rb"\d{14}", row[59]), "Expected DATEADDED in column 60"


def test_gkg_file_schema_drift(gkg_sample: bytes) -> None:
    """Verify positional identifiers, timestamps and sources in the v2.1 export."""
    rows = check_tsv_layout(gkg_sample, source="GKG", width=27)
    for row in rows:
        assert re.fullmatch(rb"\d{14}-T?\d+", row[0]), "Expected GKGRECORDID in column 1"
        assert re.fullmatch(rb"\d{14}", row[1]), "Expected DATE in column 2"
        assert row[2].isdigit(), "Expected SourceCollectionIdentifier in column 3"
        assert row[4], "Expected DocumentIdentifier in column 5"


@pytest.fixture(scope="module")
def events(events_sample: bytes) -> list[Event]:
    """Parse the same sampled records for the two lookup checks."""
    records = [Event.from_raw(raw) for raw in EventsParser().parse(events_sample)]
    assert records, "No Events records could be parsed for lookup checks"
    return records


def test_cameo_codes_coverage(events: list[Event]) -> None:
    """Compare the live CAMEO codes with the bundled lookup."""
    event_codes = {
        code
        for event in events
        for code in (event.event_code, event.event_base_code, event.event_root_code)
        if code
    }
    cameo = CAMEOCodes()
    unknown_codes = [code for code in sorted(event_codes) if code not in cameo]
    if unknown_codes:
        warnings.warn(
            f"Unknown CAMEO codes found in live data: {unknown_codes}",
            UnknownCodeWarning,
            stacklevel=2,
        )
    assert any(code in cameo for code in event_codes), "No known CAMEO codes found"


def check_country_codes(actor_codes: set[str], geo_codes: set[str]) -> None:
    """Validate CAMEO affiliations separately from geographic FIPS codes."""
    countries = Countries()
    unknown_actors = {code for code in actor_codes - ACTOR_REGIONS if code not in countries}
    unknown_geos = {code for code in geo_codes if len(code) != 2 or code not in countries}
    if unknown_actors or unknown_geos:
        warnings.warn(
            f"Unknown country codes in actors={sorted(unknown_actors)}, geography={sorted(unknown_geos)}",
            UnknownCodeWarning,
            stacklevel=2,
        )
    assert (actor_codes - unknown_actors) or (geo_codes - unknown_geos), (
        "No known country codes found"
    )


def test_country_codes_coverage(events: list[Event]) -> None:
    """Compare actor and geographic country codes with the bundled lookup."""
    actor_codes = {
        actor.country_code
        for event in events
        for actor in (event.actor1, event.actor2)
        if actor and actor.country_code
    }
    geo_codes = {
        geo.country_code
        for event in events
        for geo in (event.actor1_geo, event.actor2_geo, event.action_geo)
        if geo and geo.country_code
    }
    check_country_codes(actor_codes, geo_codes)


def test_gkg_themes_coverage(gkg_sample: bytes) -> None:
    """Compare themes from the same GKG archive with the bundled lookup."""
    theme_codes = {
        theme.name
        for raw in GKGParser().parse(gkg_sample)
        for theme in GKGRecord.from_raw(raw).themes
        if theme.name
    }
    themes = GKGThemes()
    unknown_themes = [code for code in sorted(theme_codes) if code not in themes]
    if unknown_themes:
        warning_list = unknown_themes[:20]
        if len(unknown_themes) > 20:
            warning_list.append(f"... and {len(unknown_themes) - 20} more")
        warnings.warn(
            f"Unknown GKG themes found in live data: {warning_list}",
            UnknownCodeWarning,
            stacklevel=2,
        )
    assert any(code in themes for code in theme_codes), "No known GKG themes found"
