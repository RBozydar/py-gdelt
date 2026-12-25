#!/usr/bin/env python3
"""Quick test runner for verifying the FileSource implementation."""

import asyncio
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
import respx

from py_gdelt.config import GDELTSettings
from py_gdelt.sources.files import MASTER_FILE_LIST_URL, FileSource


@respx.mock
async def test_basic_functionality(tmp_path: Path) -> None:
    """Test basic FileSource functionality."""
    print("Testing FileSource basic functionality...")

    respx.get(MASTER_FILE_LIST_URL).mock(
        return_value=httpx.Response(
            200,
            text=(
                "81628 hash-0000 https://data.gdeltproject.org/gdeltv2/"
                "20240101000000.export.CSV.zip\n"
                "81628 hash-0015 https://data.gdeltproject.org/gdeltv2/"
                "20240101001500.export.CSV.zip\n"
                "81628 hash-0030 https://data.gdeltproject.org/gdeltv2/"
                "20240101003000.export.CSV.zip\n"
            ),
        ),
    )

    settings = GDELTSettings(cache_dir=tmp_path)
    async with FileSource(settings=settings) as source:
        print("✓ FileSource initialized successfully")

        # Test URL generation
        urls = await source.get_files_for_date_range(
            start_date=datetime(2024, 1, 1, 0, 0, 0),
            end_date=datetime(2024, 1, 1, 0, 30, 0),
            file_type="export",
        )
        print(f"✓ Generated {len(urls)} URLs for date range")
        assert len(urls) == 3
        print(f"  First URL: {urls[0]}")

        # Test date extraction
        date = FileSource._extract_date_from_url(urls[0])
        print(f"✓ Extracted date from URL: {date}")

        print("\nAll basic tests passed!")


if __name__ == "__main__":
    with TemporaryDirectory() as cache_dir:
        asyncio.run(test_basic_functionality(Path(cache_dir)))
