"""GDELT REST API endpoints.

This package contains implementations for all GDELT REST API endpoints.
All endpoint classes inherit from BaseEndpoint and provide type-safe,
async interfaces to GDELT data sources.
"""

from py_gdelt.endpoints.base import BaseEndpoint
from py_gdelt.endpoints.context import (
    ContextArticle,
    ContextEndpoint,
    ContextEntity,
    ContextResult,
    ContextTheme,
    ContextTone,
)
from py_gdelt.endpoints.doc import DocEndpoint
from py_gdelt.endpoints.events import EventsEndpoint
from py_gdelt.endpoints.geo import GeoEndpoint, GeoPoint, GeoResult
from py_gdelt.endpoints.gkg import GKGEndpoint
from py_gdelt.endpoints.gkg_geojson import (
    GKGGeoJSONEndpoint,
    GKGGeoJSONFeature,
    GKGGeoJSONResult,
)
from py_gdelt.endpoints.graphs import GraphEndpoint
from py_gdelt.endpoints.lowerthird import LowerThirdClip, LowerThirdEndpoint
from py_gdelt.endpoints.mentions import MentionsEndpoint
from py_gdelt.endpoints.ngrams import NGramsEndpoint
from py_gdelt.endpoints.radio_ngrams import RadioNGramsEndpoint
from py_gdelt.endpoints.tv import (
    TVAIEndpoint,
    TVClip,
    TVEndpoint,
    TVStationChart,
    TVStationData,
    TVTimeline,
    TVTimelinePoint,
)
from py_gdelt.endpoints.tv_gkg import TVGKGEndpoint
from py_gdelt.endpoints.tv_ngrams import TVNGramsEndpoint
from py_gdelt.endpoints.tvv import ChannelInfo, TVVEndpoint
from py_gdelt.endpoints.vgkg import VGKGEndpoint


__all__ = [
    "BaseEndpoint",
    "ChannelInfo",
    "ContextArticle",
    "ContextEndpoint",
    "ContextEntity",
    "ContextResult",
    "ContextTheme",
    "ContextTone",
    "DocEndpoint",
    "EventsEndpoint",
    "GKGEndpoint",
    "GKGGeoJSONEndpoint",
    "GKGGeoJSONFeature",
    "GKGGeoJSONResult",
    "GeoEndpoint",
    "GeoPoint",
    "GeoResult",
    "GraphEndpoint",
    "LowerThirdClip",
    "LowerThirdEndpoint",
    "MentionsEndpoint",
    "NGramsEndpoint",
    "RadioNGramsEndpoint",
    "TVAIEndpoint",
    "TVClip",
    "TVEndpoint",
    "TVGKGEndpoint",
    "TVNGramsEndpoint",
    "TVStationChart",
    "TVStationData",
    "TVTimeline",
    "TVTimelinePoint",
    "TVVEndpoint",
    "VGKGEndpoint",
]
