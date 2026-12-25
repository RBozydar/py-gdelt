"""Integration test for the GDELT Context 2.0 ArtList response."""

import pytest

from py_gdelt import GDELTClient


@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.timeout(60)
async def test_context_search_returns_matching_sentences(gdelt_client: GDELTClient) -> None:
    """Verify that a frequent term returns real articles with contextual snippets."""
    articles = await gdelt_client.context.search("earthquake", timespan="24h", max_results=5)

    assert 0 < len(articles) <= 5
    for article in articles:
        assert article.url.startswith(("https://", "http://"))
        assert article.sentence.strip()
    assert any(article.context for article in articles)
