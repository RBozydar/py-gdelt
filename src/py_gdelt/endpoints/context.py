"""Context 2.0 API endpoint for sentence-level article searches.

See: https://blog.gdeltproject.org/announcing-the-gdelt-context-2-0-api/
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, ValidationError

from py_gdelt.endpoints.base import BaseEndpoint
from py_gdelt.exceptions import APIError
from py_gdelt.models.articles import Article


__all__ = [
    "ContextArticle",
    "ContextEndpoint",
    "ContextEntity",
    "ContextResult",
    "ContextTheme",
    "ContextTone",
]


class ContextArticle(Article):
    """Article with a matching sentence and its surrounding text.

    Attributes:
        sentence: Sentence that matched the query.
        context: Surrounding text supplied by GDELT.
        is_quote: Whether the matching sentence contains a quotation mark.
    """

    sentence: str
    context: str | None = None
    is_quote: bool | None = Field(default=None, alias="isquote")


class ContextTheme(BaseModel):
    """Theme mentioned in context.

    Represents a GDELT theme that appears in articles related to the search query.
    Themes are standardized categories that GDELT assigns to content.

    Attributes:
        theme: Theme identifier (e.g., "ENV_CLIMATE", "POLITICS")
        count: Number of times the theme appears
        score: Optional relevance score (0.0 to 1.0)
    """

    theme: str
    count: int
    score: float | None = None


class ContextEntity(BaseModel):
    """Entity mentioned in context.

    Represents a named entity (person, organization, location) extracted from
    articles related to the search query.

    Attributes:
        name: Entity name
        entity_type: Type of entity (PERSON, ORG, LOCATION, UNKNOWN)
        count: Number of mentions
    """

    name: str
    entity_type: str
    count: int


class ContextTone(BaseModel):
    """Tone analysis for context.

    Sentiment analysis aggregated across all articles related to the search query.

    Attributes:
        average_tone: Average tone score (negative = negative sentiment)
        positive_count: Number of articles with positive tone
        negative_count: Number of articles with negative tone
        neutral_count: Number of articles with neutral tone
    """

    average_tone: float
    positive_count: int
    negative_count: int
    neutral_count: int


class ContextResult(BaseModel):
    """Result from Context API query.

    ArtList returns matching articles. The legacy analysis fields are
    populated only when the response explicitly provides them.

    Attributes:
        query: Original search query
        article_count: Number of articles returned or a legacy aggregate count
        articles: Matching articles with snippets
        themes: List of themes found in the context
        entities: List of entities found in the context
        tone: Aggregate tone analysis (if available)
        related_queries: Suggested related search terms
    """

    query: str
    article_count: int = 0
    articles: list[ContextArticle] = Field(default_factory=list)
    themes: list[ContextTheme] = []
    entities: list[ContextEntity] = []
    tone: ContextTone | None = None
    related_queries: list[str] = []


class ContextEndpoint(BaseEndpoint):
    """Search for terms appearing together in a sentence using Context 2.0.

    Attributes:
        BASE_URL: Base URL for the Context API endpoint

    Example:
        async with ContextEndpoint() as ctx:
            articles = await ctx.search("climate change", timespan="24h")
            for article in articles:
                print(article.sentence, article.url)
    """

    BASE_URL = "https://api.gdeltproject.org/api/v2/context/context"

    async def __aenter__(self) -> ContextEndpoint:
        """Async context manager entry.

        Returns:
            Self for use in async with statement.
        """
        await super().__aenter__()
        return self

    async def _build_url(self, **kwargs: Any) -> str:
        """Build Context API URL.

        The Context API uses a single endpoint URL with query parameters.

        Args:
            **kwargs: Unused, included for BaseEndpoint compatibility.

        Returns:
            Base URL for Context API.
        """
        return self.BASE_URL

    def _build_params(
        self,
        query: str,
        timespan: str | None = None,
    ) -> dict[str, str]:
        """Build query parameters for Context API request.

        Args:
            query: Search term to analyze
            timespan: Recent time range, for example "24h"

        Returns:
            Dictionary of query parameters for the API request.
        """
        params: dict[str, str] = {
            "query": query,
            "format": "json",
            "mode": "artlist",  # GDELT Context API only supports 'artlist' mode
        }

        if timespan:
            params["timespan"] = timespan

        return params

    async def search(
        self,
        query: str,
        *,
        timespan: str | None = None,
        max_results: int = 75,
    ) -> list[ContextArticle]:
        """Find articles matching the query within a single sentence.

        Args:
            query: Search terms or a quoted phrase.
            timespan: Recent time range, for example "24h".
            max_results: Maximum number of matches to return (1-200).

        Returns:
            Matching articles, each with a representative sentence.
        """
        result = await self.analyze(query, timespan=timespan, max_results=max_results)
        return result.articles

    async def analyze(
        self,
        query: str,
        *,
        timespan: str | None = None,
        max_results: int = 75,
    ) -> ContextResult:
        """Return Context article matches and any legacy analysis fields.

        Args:
            query: Search term to analyze
            timespan: Recent time range, for example "24h".
            max_results: Maximum number of matches to return (1-200).

        Returns:
            ContextResult with the returned articles and their count.

        Raises:
            ValueError: If max_results is outside the supported range.
            RateLimitError: On 429 response
            APIUnavailableError: On 5xx response or connection error
            APIError: On other HTTP errors or invalid JSON
        """
        if not 1 <= max_results <= 200:
            msg = "max_results must be between 1 and 200"
            raise ValueError(msg)
        params = self._build_params(query, timespan)
        params["maxrecords"] = str(max_results)
        data = await self._get_json(await self._build_url(), params=params)
        if not isinstance(data, dict):
            msg = "Expected a Context response object"
            raise APIError(msg)
        if "error" in data:
            raise APIError(str(data["error"]))
        if data and not data.keys() & (ContextResult.model_fields.keys() - {"query"}):
            msg = "Unexpected Context response fields"
            raise APIError(msg)

        raw_articles = data.get("articles", [])
        if not isinstance(raw_articles, list):
            msg = "Expected a list of Context articles"
            raise APIError(msg)
        try:
            articles = [ContextArticle.model_validate(item) for item in raw_articles[:max_results]]
        except ValidationError as exc:
            msg = "Invalid Context article"
            raise APIError(msg) from exc

        # Parse themes
        themes: list[ContextTheme] = [
            ContextTheme(
                theme=item.get("theme", ""),
                count=item.get("count", 0),
                score=item.get("score"),
            )
            for item in data.get("themes", [])
        ]

        # Parse entities
        entities: list[ContextEntity] = [
            ContextEntity(
                name=item.get("name", ""),
                entity_type=item.get("type", "UNKNOWN"),
                count=item.get("count", 0),
            )
            for item in data.get("entities", [])
        ]

        # Parse tone
        tone: ContextTone | None = None
        if "tone" in data:
            t = data["tone"]
            tone = ContextTone(
                average_tone=t.get("average", 0.0),
                positive_count=t.get("positive", 0),
                negative_count=t.get("negative", 0),
                neutral_count=t.get("neutral", 0),
            )

        # Parse related queries
        related = data.get("related_queries", [])
        related_queries = [str(q) for q in related] if isinstance(related, list) else []

        return ContextResult(
            query=query,
            article_count=len(articles) if "articles" in data else data.get("article_count", 0),
            articles=articles,
            themes=themes,
            entities=entities,
            tone=tone,
            related_queries=related_queries,
        )

    async def get_themes(
        self,
        query: str,
        *,
        timespan: str | None = None,
        limit: int = 10,
    ) -> list[ContextTheme]:
        """Get top themes for a search term.

        ArtList does not provide theme counts. This returns an empty list
        unless the response includes legacy theme data.

        Args:
            query: Search term
            timespan: Time range
            limit: Max themes to return

        Returns:
            List of top themes sorted by count (descending)

        Raises:
            RateLimitError: On 429 response
            APIUnavailableError: On 5xx response or connection error
            APIError: On other HTTP errors or invalid JSON
        """
        result = await self.analyze(query, timespan=timespan)
        sorted_themes = sorted(result.themes, key=lambda t: t.count, reverse=True)
        return sorted_themes[:limit]

    async def get_entities(
        self,
        query: str,
        *,
        timespan: str | None = None,
        entity_type: str | None = None,
        limit: int = 10,
    ) -> list[ContextEntity]:
        """Get top entities for a search term.

        ArtList does not provide entities. This returns an empty list
        unless the response includes legacy entity data.

        Args:
            query: Search term
            timespan: Time range
            entity_type: Filter by type (PERSON, ORG, LOCATION)
            limit: Max entities to return

        Returns:
            List of top entities sorted by count (descending)

        Raises:
            RateLimitError: On 429 response
            APIUnavailableError: On 5xx response or connection error
            APIError: On other HTTP errors or invalid JSON
        """
        result = await self.analyze(query, timespan=timespan)

        entities = result.entities
        if entity_type:
            entities = [e for e in entities if e.entity_type == entity_type]

        sorted_entities = sorted(entities, key=lambda e: e.count, reverse=True)
        return sorted_entities[:limit]
