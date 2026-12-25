#!/usr/bin/env python3
"""Find recent articles with a matching sentence using GDELT Context 2.0."""

import asyncio

from py_gdelt import GDELTClient


async def main() -> None:
    """Print each matching sentence alongside its source and surrounding text."""
    async with GDELTClient() as client:
        articles = await client.context.search("earthquake", timespan="24h", max_results=5)

    print(f"Found {len(articles)} articles")
    for article in articles:
        print(article.title or article.domain, article.url)
        print(article.sentence)
        if article.context:
            print(article.context)


if __name__ == "__main__":
    asyncio.run(main())
