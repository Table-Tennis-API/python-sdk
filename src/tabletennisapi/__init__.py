"""The official Python client for the Table Tennis API (https://tabletennisapi.com).

Table tennis results, game scores, live scores, points, draws, league tables, world rankings, players and head to head.

>>> from tabletennisapi import Client
>>> tt = Client("...")
>>> for match in tt.matches.yesterday().items():
...     print(match["sides"][0]["name"], match["score"]["a"], match["score"]["b"], match["sides"][1]["name"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    TableTennisAPIError,
    UpgradeRequiredError,
    ValidationError,
)
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "TableTennisAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
    "__version__",
]
