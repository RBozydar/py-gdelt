"""Live availability and response contract for the GEO 2.0 API."""

import httpx
import pytest

from py_gdelt import GDELTClient
from py_gdelt.exceptions import APIUnavailableError


@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.timeout(60)
async def test_geo_search_returns_points(gdelt_client: GDELTClient) -> None:
    """Report the upstream route outage separately from invalid GEO responses."""
    try:
        result = await gdelt_client.geo.search("earthquake", timespan="7d", max_points=20)

        assert 0 < len(result.points) <= 20, "Expected GEO points for a week of earthquake coverage"
        for point in result.points:
            assert -90 <= point.lat <= 90
            assert -180 <= point.lon <= 180
            assert point.count > 0

        geojson = await gdelt_client.geo.to_geojson("earthquake", timespan="7d", max_points=20)
    except APIUnavailableError as exc:
        cause = exc.__cause__
        while cause is not None:
            if (
                isinstance(cause, httpx.HTTPStatusError)
                and cause.response.status_code == 404
                and str(cause.request.url.copy_with(query=None))
                == "https://api.gdeltproject.org/api/v2/geo/geo"
            ):
                pytest.xfail("Upstream GDELT GEO 2.0 route unavailable (HTTP 404)")
            cause = cause.__cause__
        raise

    assert geojson["type"] == "FeatureCollection"
    assert 0 < len(geojson["features"]) <= 20
    assert geojson["features"][0]["geometry"]["type"] == "Point"
