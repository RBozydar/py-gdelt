"""Tests for FileSource module."""

import gzip
import io
import zipfile
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import httpx
import pytest
import respx

from py_gdelt.cache import Cache
from py_gdelt.config import GDELTSettings
from py_gdelt.exceptions import APIError, APIUnavailableError, DataError
from py_gdelt.sources.files import (
    MASTER_FILE_LIST_URL,
    TRANSLATION_FILE_LIST_URL,
    FileSource,
)


@pytest.fixture
def mock_settings(tmp_path: Path) -> GDELTSettings:
    """Create test settings with temporary cache."""
    return GDELTSettings(
        cache_dir=tmp_path / "cache",
        cache_ttl=3600,
        max_concurrent_downloads=5,
        timeout=30,
    )


@pytest.fixture
def mock_cache(tmp_path: Path) -> Cache:
    """Create test cache."""
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return Cache(cache_dir=cache_dir, default_ttl=3600)


@pytest.fixture
async def file_source(
    mock_settings: GDELTSettings,
    mock_cache: Cache,
) -> FileSource:
    """Create FileSource instance for testing."""
    async with httpx.AsyncClient() as client:
        source = FileSource(
            settings=mock_settings,
            client=client,
            cache=mock_cache,
        )
        yield source


class TestFileSourceInit:
    """Test FileSource initialization."""

    def test_init_with_defaults(self) -> None:
        """Test initialization with default parameters."""
        source = FileSource()

        assert source.settings is not None
        assert source.cache is not None
        assert source._client is None
        assert source._owns_client is True

    def test_init_with_custom_settings(self, mock_settings: GDELTSettings) -> None:
        """Test initialization with custom settings."""
        source = FileSource(settings=mock_settings)

        assert source.settings is mock_settings

    async def test_context_manager(self, mock_settings: GDELTSettings) -> None:
        """Test async context manager."""
        async with FileSource(settings=mock_settings) as source:
            assert source._client is not None
            assert source._owns_client is True

        # Client should be closed after exit
        # Note: We can't directly check if closed, but no errors should occur

    async def test_context_manager_with_external_client(
        self,
        mock_settings: GDELTSettings,
    ) -> None:
        """Test context manager with externally provided client."""
        async with httpx.AsyncClient() as client:
            async with FileSource(settings=mock_settings, client=client) as source:
                assert source._client is client
                assert source._owns_client is False

    def test_client_property_without_init(self) -> None:
        """Test accessing client property before initialization."""
        source = FileSource()

        with pytest.raises(RuntimeError, match="not initialized"):
            _ = source.client


class TestGetMasterFileList:
    """Test master file list retrieval."""

    @pytest.mark.asyncio
    async def test_get_master_file_list_success(
        self,
        file_source: FileSource,
    ) -> None:
        """Test successful master file list retrieval."""
        mock_content = (
            "81628 af22b14e0992cf9118794cbe49e643ec https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip\n"
            "82345 bf33c25f1aa3dg0229895dce5ae754fd https://data.gdeltproject.org/gdeltv2/20240101001500.export.CSV.zip\n"
        )

        async with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=mock_content),
            )

            urls = await file_source.get_master_file_list()

            assert len(urls) == 2
            assert urls[0] == "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"
            assert urls[1] == "https://data.gdeltproject.org/gdeltv2/20240101001500.export.CSV.zip"

    @pytest.mark.asyncio
    async def test_get_master_file_list_with_translation(
        self,
        file_source: FileSource,
    ) -> None:
        """Test master file list with translation files."""
        master_content = "81628 af22b14e0992cf9118794cbe49e643ec https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip\n"
        trans_content = "49305 xyz789abc123def456ghi789jkl012mn https://data.gdeltproject.org/gdeltv2/20240101000000.translation.export.CSV.zip\n"

        async with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=master_content),
            )
            respx.get(TRANSLATION_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=trans_content),
            )

            urls = await file_source.get_master_file_list(include_translation=True)

            assert len(urls) == 2

    @pytest.mark.asyncio
    async def test_get_master_file_list_http_error(
        self,
        file_source: FileSource,
    ) -> None:
        """Test master file list with HTTP error."""
        async with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(503, text="Service Unavailable"),
            )

            with pytest.raises(APIUnavailableError):
                await file_source.get_master_file_list()

    @pytest.mark.asyncio
    async def test_get_master_file_list_network_error(
        self,
        file_source: FileSource,
    ) -> None:
        """Test master file list with network error."""
        async with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                side_effect=httpx.ConnectError("Connection failed"),
            )

            with pytest.raises(APIError, match="Network error"):
                await file_source.get_master_file_list()

    @pytest.mark.asyncio
    async def test_get_master_file_list_caching(
        self,
        file_source: FileSource,
    ) -> None:
        """Test that master file list is cached."""
        mock_content = "81628 af22b14e0992cf9118794cbe49e643ec https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip\n"

        async with respx.mock:
            mock_route = respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=mock_content),
            )

            # First call should hit network
            urls1 = await file_source.get_master_file_list()
            assert mock_route.called
            assert len(urls1) == 1

            # Second call should use cache
            mock_route.reset()
            urls2 = await file_source.get_master_file_list()
            assert not mock_route.called
            assert urls2 == urls1


class TestGetFilesForDateRange:
    """Test file URL generation for date ranges."""

    @pytest.mark.parametrize(
        "start",
        [
            datetime(2024, 1, 1, tzinfo=UTC),
            datetime(2023, 12, 31, 19, tzinfo=timezone(timedelta(hours=-5))),
            datetime(2024, 1, 1),
        ],
    )
    async def test_range_bounds_use_utc(self, file_source: FileSource, start: datetime) -> None:
        """Include both UTC boundaries across dates and timezone offsets."""
        end = datetime(2024, 1, 1, 2, 15, tzinfo=timezone(timedelta(hours=2)))
        urls = [
            f"https://data.gdeltproject.org/gdeltv2/{timestamp}.export.CSV.zip"
            for timestamp in (
                "20231231234500",
                "20240101000000",
                "20240101001500",
                "20240101003000",
            )
        ]
        with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).respond(text="\n".join(urls))
            assert await file_source.get_files_for_date_range(start, end, "export") == urls[1:3]

        generated = await file_source.get_files_for_date_range(start, end, "ngrams")
        assert [url.split("/")[-1] for url in generated] == [
            "20240101000000.webngrams.json.gz",
            "20240101001500.webngrams.json.gz",
        ]

    @pytest.mark.asyncio
    async def test_get_files_for_date_range_export(
        self,
        file_source: FileSource,
    ) -> None:
        """Test getting export files for date range from master list."""
        start = datetime(2024, 1, 1, 0, 0, 0)
        end = datetime(2024, 1, 1, 0, 30, 0)

        master_content = (
            "81628 abc123def456ghi789jkl012mno345 https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip\n"
            "82000 def456ghi789jkl012mno345pqr678 https://data.gdeltproject.org/gdeltv2/20240101000000.mentions.CSV.zip\n"
            "83000 ghi789jkl012mno345pqr678stu901 https://data.gdeltproject.org/gdeltv2/20240101001500.export.CSV.zip\n"
            "84000 jkl012mno345pqr678stu901vwx234 https://data.gdeltproject.org/gdeltv2/20240101001500.mentions.CSV.zip\n"
            "85000 mno345pqr678stu901vwx234yza567 https://data.gdeltproject.org/gdeltv2/20240101003000.export.CSV.zip\n"
            "86000 pqr678stu901vwx234yza567bcd890 https://data.gdeltproject.org/gdeltv2/20240101003000.gkg.csv.zip\n"
        )

        async with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=master_content),
            )
            urls = await file_source.get_files_for_date_range(
                start_date=start,
                end_date=end,
                file_type="export",
            )

        # Should have 3 export files (0:00, 0:15, 0:30)
        assert len(urls) == 3
        assert "20240101000000.export.CSV.zip" in urls[0]
        assert "20240101001500.export.CSV.zip" in urls[1]
        assert "20240101003000.export.CSV.zip" in urls[2]

    @pytest.mark.asyncio
    async def test_get_files_for_date_range_mentions(
        self,
        file_source: FileSource,
    ) -> None:
        """Test getting mentions files from master list."""
        start = datetime(2024, 1, 1, 0, 0, 0)
        end = datetime(2024, 1, 1, 0, 0, 0)

        master_content = (
            "81628 abc123def456ghi789jkl012mno345 https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip\n"
            "82000 def456ghi789jkl012mno345pqr678 https://data.gdeltproject.org/gdeltv2/20240101000000.mentions.CSV.zip\n"
            "83000 ghi789jkl012mno345pqr678stu901 https://data.gdeltproject.org/gdeltv2/20240101000000.gkg.csv.zip\n"
        )

        async with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=master_content),
            )
            urls = await file_source.get_files_for_date_range(
                start_date=start,
                end_date=end,
                file_type="mentions",
            )

        assert len(urls) == 1
        assert "20240101000000.mentions.CSV.zip" in urls[0]

    @pytest.mark.asyncio
    async def test_get_files_for_date_range_gkg(
        self,
        file_source: FileSource,
    ) -> None:
        """Test getting GKG files from master list."""
        start = datetime(2024, 1, 1, 0, 0, 0)
        end = datetime(2024, 1, 1, 0, 0, 0)

        master_content = (
            "81628 abc123def456ghi789jkl012mno345 https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip\n"
            "82000 def456ghi789jkl012mno345pqr678 https://data.gdeltproject.org/gdeltv2/20240101000000.mentions.CSV.zip\n"
            "83000 ghi789jkl012mno345pqr678stu901 https://data.gdeltproject.org/gdeltv2/20240101000000.gkg.csv.zip\n"
        )

        async with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=master_content),
            )
            urls = await file_source.get_files_for_date_range(
                start_date=start,
                end_date=end,
                file_type="gkg",
            )

        assert len(urls) == 1
        assert "20240101000000.gkg.csv.zip" in urls[0]

    @pytest.mark.asyncio
    async def test_get_files_for_date_range_ngrams(
        self,
        file_source: FileSource,
    ) -> None:
        """Test getting NGrams files."""
        start = datetime(2024, 1, 1, 0, 0, 0)
        end = datetime(2024, 1, 1, 0, 0, 0)

        urls = await file_source.get_files_for_date_range(
            start_date=start,
            end_date=end,
            file_type="ngrams",
        )

        assert len(urls) == 1
        assert "20240101000000.webngrams.json.gz" in urls[0]
        assert "gdeltv3/webngrams" in urls[0]

    @pytest.mark.asyncio
    async def test_get_files_for_date_range_with_translation(
        self,
        file_source: FileSource,
    ) -> None:
        """Test getting files with translation from master lists."""
        start = datetime(2024, 1, 1, 0, 0, 0)
        end = datetime(2024, 1, 1, 0, 0, 0)

        master_content = "81628 abc123def456ghi789jkl012mno345 https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip\n"
        trans_content = "49305 xyz789abc123def456ghi789jkl012 https://data.gdeltproject.org/gdeltv2/20240101000000.translation.export.CSV.zip\n"

        async with respx.mock:
            respx.get(MASTER_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=master_content),
            )
            respx.get(TRANSLATION_FILE_LIST_URL).mock(
                return_value=httpx.Response(200, text=trans_content),
            )
            urls = await file_source.get_files_for_date_range(
                start_date=start,
                end_date=end,
                file_type="export",
                include_translation=True,
            )

        # Should have 2 files (regular + translation)
        assert len(urls) == 2
        assert "20240101000000.export.CSV.zip" in urls[0]
        assert "20240101000000.translation.export.CSV.zip" in urls[1]

    @pytest.mark.asyncio
    async def test_get_files_for_date_range_graph_uses_patterns(
        self,
        file_source: FileSource,
    ) -> None:
        """Test that graph file types use pattern generation, not master list."""
        start = datetime(2024, 1, 1, 0, 0, 0)
        end = datetime(2024, 1, 1, 0, 0, 0)

        # No HTTP mocks needed - pattern generation does not make network calls
        urls = await file_source.get_files_for_date_range(
            start_date=start,
            end_date=end,
            file_type="gqg",
        )

        assert len(urls) == 1
        assert "gdeltv3/gqg" in urls[0]

    @pytest.mark.asyncio
    async def test_get_files_for_date_range_invalid_dates(
        self,
        file_source: FileSource,
    ) -> None:
        """Test invalid date range."""
        start = datetime(2024, 1, 2, 0, 0, 0)
        end = datetime(2024, 1, 1, 0, 0, 0)

        with pytest.raises(ValueError, match="must be <="):
            await file_source.get_files_for_date_range(
                start_date=start,
                end_date=end,
                file_type="export",
            )

    @pytest.mark.asyncio
    async def test_get_files_for_date_range_invalid_type(
        self,
        file_source: FileSource,
    ) -> None:
        """Test invalid file type."""
        start = datetime(2024, 1, 1, 0, 0, 0)
        end = datetime(2024, 1, 1, 0, 0, 0)

        with pytest.raises(ValueError, match="Unknown file_type"):
            await file_source.get_files_for_date_range(
                start_date=start,
                end_date=end,
                file_type="invalid",  # type: ignore[arg-type]
            )


class TestParseMasterFileLine:
    """Test master file line parsing."""

    def test_parse_normal_line(self) -> None:
        """Test parsing a standard 3-column master file line."""
        result = FileSource._parse_master_file_line(
            "81628 af22b14e0992cf9118794cbe49e643ec https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"
        )
        assert result == "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"

    def test_parse_blank_line(self) -> None:
        """Test that blank lines return None."""
        assert FileSource._parse_master_file_line("") is None
        assert FileSource._parse_master_file_line("   ") is None

    def test_parse_url_only_line(self) -> None:
        """Test fallback parsing of a line containing only a URL."""
        result = FileSource._parse_master_file_line(
            "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"
        )
        assert result == "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"

    def test_parse_malformed_line(self) -> None:
        """Test that malformed lines without a URL return None."""
        assert FileSource._parse_master_file_line("just_two_columns values") is None


class TestFilterUrlsByTypeAndRange:
    """Test URL filtering by file type and date range."""

    def test_filter_by_type(self, file_source: FileSource) -> None:
        """Test filtering URLs by file type suffix."""
        urls = [
            "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101000000.mentions.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101000000.gkg.csv.zip",
        ]
        result = file_source._filter_urls_by_type_and_range(
            urls,
            "export",
            datetime(2024, 1, 1),
            datetime(2024, 1, 2),
        )
        assert len(result) == 1
        assert "export" in result[0]

    def test_filter_by_date_range(self, file_source: FileSource) -> None:
        """Test filtering URLs by date range boundaries."""
        urls = [
            "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240102000000.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240103000000.export.CSV.zip",
        ]
        result = file_source._filter_urls_by_type_and_range(
            urls,
            "export",
            datetime(2024, 1, 1),
            datetime(2024, 1, 2),
        )
        assert len(result) == 2
        assert "20240101" in result[0]
        assert "20240102" in result[1]

    def test_filter_empty_list(self, file_source: FileSource) -> None:
        """Test filtering an empty URL list."""
        result = file_source._filter_urls_by_type_and_range(
            [],
            "export",
            datetime(2024, 1, 1),
            datetime(2024, 1, 2),
        )
        assert result == []

    def test_filter_sorted_by_timestamp(self, file_source: FileSource) -> None:
        """Test that filtered results are sorted by timestamp."""
        # Provide URLs in reverse order
        urls = [
            "https://data.gdeltproject.org/gdeltv2/20240101003000.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101001500.export.CSV.zip",
        ]
        result = file_source._filter_urls_by_type_and_range(
            urls,
            "export",
            datetime(2024, 1, 1),
            datetime(2024, 1, 2),
        )
        assert len(result) == 3
        assert "000000" in result[0]
        assert "001500" in result[1]
        assert "003000" in result[2]


class TestDownloadFile:
    """Test file download."""

    @pytest.mark.asyncio
    async def test_download_file_success(
        self,
        file_source: FileSource,
    ) -> None:
        """Test successful file download."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"
        mock_data = b"test data"

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(200, content=mock_data),
            )

            data = await file_source.download_file(url)

            assert data == mock_data

    @pytest.mark.asyncio
    async def test_download_file_404(
        self,
        file_source: FileSource,
    ) -> None:
        """Test download with 404 error."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(404, text="Not Found"),
            )

            with pytest.raises(APIError, match="File not found"):
                await file_source.download_file(url)

    @pytest.mark.asyncio
    async def test_download_file_server_error(
        self,
        file_source: FileSource,
    ) -> None:
        """Test download with server error."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(500, text="Internal Server Error"),
            )

            with pytest.raises(APIUnavailableError):
                await file_source.download_file(url)

    @pytest.mark.asyncio
    async def test_download_file_caching(
        self,
        file_source: FileSource,
    ) -> None:
        """Test that downloaded files are cached."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"
        mock_data = b"test data"

        async with respx.mock:
            mock_route = respx.get(url).mock(
                return_value=httpx.Response(200, content=mock_data),
            )

            # First download
            data1 = await file_source.download_file(url)
            assert mock_route.called
            assert data1 == mock_data

            # Second download should use cache
            mock_route.reset()
            data2 = await file_source.download_file(url)
            assert not mock_route.called
            assert data2 == mock_data


class TestDownloadAndExtract:
    """Test file download and extraction."""

    @pytest.mark.asyncio
    async def test_download_and_extract_zip(
        self,
        file_source: FileSource,
    ) -> None:
        """Test downloading and extracting ZIP file."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"
        original_data = b"test data content"

        # Create ZIP in memory
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("20240101000000.export.CSV", original_data)
        zip_data = zip_buffer.getvalue()

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(200, content=zip_data),
            )

            data = await file_source.download_and_extract(url)

            assert data == original_data

    @pytest.mark.asyncio
    async def test_download_and_extract_gzip(
        self,
        file_source: FileSource,
    ) -> None:
        """Test downloading and extracting GZIP file."""
        url = "https://data.gdeltproject.org/gdeltv3/webngrams/20240101000000.webngrams.json.gz"
        original_data = b'{"test": "data"}'

        # Create GZIP in memory
        gzip_buffer = io.BytesIO()
        with gzip.GzipFile(fileobj=gzip_buffer, mode="wb") as gz:
            gz.write(original_data)
        gzip_data = gzip_buffer.getvalue()

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(200, content=gzip_data),
            )

            data = await file_source.download_and_extract(url)

            assert data == original_data

    @pytest.mark.asyncio
    async def test_download_and_extract_uncompressed(
        self,
        file_source: FileSource,
    ) -> None:
        """Test downloading uncompressed file."""
        url = "https://data.gdeltproject.org/gdeltv2/masterfilelist.txt"
        original_data = b"test data"

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(200, content=original_data),
            )

            data = await file_source.download_and_extract(url)

            assert data == original_data

    @pytest.mark.asyncio
    async def test_download_and_extract_bad_zip(
        self,
        file_source: FileSource,
    ) -> None:
        """Test extraction of invalid ZIP file."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"
        bad_zip_data = b"not a valid zip file"

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(200, content=bad_zip_data),
            )

            with pytest.raises(DataError, match="Invalid archive format"):
                await file_source.download_and_extract(url)

    @pytest.mark.asyncio
    async def test_download_and_extract_gzip_bomb(
        self,
        file_source: FileSource,
    ) -> None:
        """Test that decompression is aborted when size exceeds limit."""
        url = "https://data.gdeltproject.org/gdeltv3/webngrams/20240101000000.webngrams.json.gz"

        # Create a gzip bomb: small compressed data that expands to >500MB
        # We'll simulate this by creating a gzip file that will trigger the size check
        # Use a high compression ratio with repeated data
        large_data = b"0" * (10 * 1024 * 1024)  # 10MB of zeros (compresses well)

        gzip_buffer = io.BytesIO()
        with gzip.GzipFile(fileobj=gzip_buffer, mode="wb") as gz:
            # Write 51 chunks of 10MB each = 510MB total (exceeds 500MB limit)
            for _ in range(51):
                gz.write(large_data)
        gzip_bomb = gzip_buffer.getvalue()

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(200, content=gzip_bomb),
            )

            with pytest.raises(DataError, match="Decompressed size exceeds 500MB limit"):
                await file_source.download_and_extract(url)


class TestStreamFiles:
    """Test concurrent file streaming."""

    @pytest.mark.asyncio
    async def test_stream_files_success(
        self,
        file_source: FileSource,
    ) -> None:
        """Test streaming multiple files successfully."""
        urls = [
            "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101001500.export.CSV.zip",
        ]

        original_data = b"test data"
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("test.csv", original_data)
        zip_data = zip_buffer.getvalue()

        async with respx.mock:
            for url in urls:
                respx.get(url).mock(
                    return_value=httpx.Response(200, content=zip_data),
                )

            results = []
            async for url, data in file_source.stream_files(urls):
                results.append((url, data))

            assert len(results) == 2
            for url, data in results:
                assert url in urls
                assert data == original_data

    @pytest.mark.asyncio
    async def test_stream_files_with_failures(
        self,
        file_source: FileSource,
    ) -> None:
        """Test streaming with some failed downloads."""
        urls = [
            "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101001500.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101003000.export.CSV.zip",
        ]

        original_data = b"test data"
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("test.csv", original_data)
        zip_data = zip_buffer.getvalue()

        async with respx.mock:
            # First URL succeeds
            respx.get(urls[0]).mock(
                return_value=httpx.Response(200, content=zip_data),
            )
            # Second URL fails with 404
            respx.get(urls[1]).mock(
                return_value=httpx.Response(404, text="Not Found"),
            )
            # Third URL succeeds
            respx.get(urls[2]).mock(
                return_value=httpx.Response(200, content=zip_data),
            )

            results = []
            async for url, data in file_source.stream_files(urls):
                results.append((url, data))

            # Should only get 2 successful results (order is non-deterministic)
            assert len(results) == 2
            result_urls = {r[0] for r in results}
            assert urls[0] in result_urls  # First URL succeeded
            assert urls[1] not in result_urls  # Second URL failed (404)
            assert urls[2] in result_urls  # Third URL succeeded
            # Verify data integrity
            for url, data in results:
                assert data == original_data

    @pytest.mark.asyncio
    async def test_stream_files_strict_mode_propagates_server_error(
        self,
        file_source: FileSource,
    ) -> None:
        """Strict streaming surfaces outages so callers can activate fallback."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(503, text="Service Unavailable"),
            )

            with pytest.raises(APIUnavailableError):
                async for _url, _data in file_source.stream_files(
                    [url],
                    raise_on_error=True,
                ):
                    pass

    @pytest.mark.asyncio
    async def test_stream_files_strict_mode_keeps_missing_slots_ignored(
        self,
        file_source: FileSource,
    ) -> None:
        """Strict streaming still tolerates absent GDELT time slots."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(404, text="Not Found"),
            )

            results = [
                item
                async for item in file_source.stream_files(
                    [url],
                    raise_on_error=True,
                )
            ]

        assert results == []

    @pytest.mark.asyncio
    async def test_stream_files_strict_mode_propagates_corrupt_archive(
        self,
        file_source: FileSource,
    ) -> None:
        """Strict streaming surfaces corrupt archives as data failures."""
        url = "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip"

        async with respx.mock:
            respx.get(url).mock(
                return_value=httpx.Response(200, content=b"not a zip archive"),
            )

            with pytest.raises(DataError, match="Invalid archive format"):
                async for _url, _data in file_source.stream_files(
                    [url],
                    raise_on_error=True,
                ):
                    pass

    @pytest.mark.asyncio
    async def test_stream_files_custom_concurrency(
        self,
        file_source: FileSource,
    ) -> None:
        """Test streaming with custom concurrency limit."""
        urls = [
            f"https://data.gdeltproject.org/gdeltv2/2024010100{i:02d}00.export.CSV.zip"
            for i in range(10)
        ]

        original_data = b"test data"
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("test.csv", original_data)
        zip_data = zip_buffer.getvalue()

        async with respx.mock:
            for url in urls:
                respx.get(url).mock(
                    return_value=httpx.Response(200, content=zip_data),
                )

            results = []
            async for url, data in file_source.stream_files(urls, max_concurrent=2):
                results.append((url, data))

            assert len(results) == 10

    @pytest.mark.asyncio
    async def test_stream_files_yields_before_all_complete(
        self,
        file_source: FileSource,
    ) -> None:
        """Test that stream_files yields results as they complete, not after all complete.

        This verifies true streaming behavior - results should be yielded incrementally
        as downloads complete, rather than waiting for ALL downloads to finish first.
        """
        import asyncio

        urls = [
            "https://data.gdeltproject.org/gdeltv2/20240101000000.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101001500.export.CSV.zip",
            "https://data.gdeltproject.org/gdeltv2/20240101003000.export.CSV.zip",
        ]

        original_data = b"test data"
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("test.csv", original_data)
        zip_data = zip_buffer.getvalue()

        # Track which downloads have completed
        download_completed = dict.fromkeys(urls, False)
        first_yield_time = None
        all_complete_time = None

        async def delayed_response(url: str) -> httpx.Response:
            """Simulate delayed download with different delays per URL."""
            # First URL completes quickly, last URL takes longer
            delay = 0.1 if url == urls[0] else 0.5
            await asyncio.sleep(delay)
            download_completed[url] = True
            if all(download_completed.values()):
                nonlocal all_complete_time
                all_complete_time = asyncio.get_event_loop().time()
            return httpx.Response(200, content=zip_data)

        async with respx.mock:
            for url in urls:
                respx.get(url).mock(
                    side_effect=lambda request, url=url: delayed_response(url),
                )

            results = []
            async for url, data in file_source.stream_files(urls):
                if first_yield_time is None:
                    first_yield_time = asyncio.get_event_loop().time()
                results.append((url, data))

            # Verify we got all results
            assert len(results) == 3

            # Verify true streaming: first result was yielded BEFORE all downloads completed
            # This would fail with TaskGroup which waits for all tasks before yielding
            assert first_yield_time is not None
            assert all_complete_time is not None
            assert first_yield_time < all_complete_time, (
                "First yield should happen before all downloads complete (true streaming)"
            )


class TestHelperMethods:
    """Test helper and utility methods."""

    def test_extract_date_from_url(self) -> None:
        """Test extracting date from GDELT URL."""
        url = "https://data.gdeltproject.org/gdeltv2/20240115123000.export.CSV.zip"
        date = FileSource._extract_date_from_url(url)

        assert date is not None
        assert date.year == 2024
        assert date.month == 1
        assert date.day == 15
        assert date.hour == 12
        assert date.minute == 30
        assert date.second == 0

    def test_extract_date_from_url_no_match(self) -> None:
        """Test extracting date from URL without timestamp."""
        url = "https://data.gdeltproject.org/gdeltv2/masterfilelist.txt"
        date = FileSource._extract_date_from_url(url)

        assert date is None

    def test_extract_date_from_url_invalid_timestamp(self) -> None:
        """Test extracting invalid timestamp from URL."""
        url = "https://data.gdeltproject.org/gdeltv2/99999999999999.export.CSV.zip"
        date = FileSource._extract_date_from_url(url)

        assert date is None
