"""
Static files utilities for FastAPI
"""

import os
from typing import Sequence, Union
from fastapi.staticfiles import StaticFiles
from starlette.responses import Response
from starlette.types import Scope


class StaticFilesCache(StaticFiles):
    """
    StaticFiles subclass with configurable cache control headers by file suffix
    """

    def __init__(
        self,
        *args,
        cachecontrol="no-cache, no-store, must-revalidate",
        cache_extensions: Union[str, Sequence[str]] = (".html", ".txt"),
        **kwargs,
    ):
        """
        Initialize StaticFilesCache

        Args:
            *args: Arguments passed to StaticFiles
            cachecontrol: Cache control header value for matching files
            cache_extensions: A single suffix or sequence of suffixes; empty disables it
            **kwargs: Keyword arguments passed to StaticFiles
        """
        self.cachecontrol = cachecontrol
        if isinstance(cache_extensions, str):
            self.cache_extensions = (cache_extensions,) if cache_extensions else ()
        else:
            self.cache_extensions = tuple(cache_extensions)
        super().__init__(*args, **kwargs)

    def file_response(
        self,
        full_path,
        stat_result: os.stat_result,
        scope: Scope,
        status_code: int = 200,
    ) -> Response:
        """
        Create a file response with cache control headers for configured file suffixes

        Args:
            full_path: Full path to the file
            stat_result: File stat result
            scope: ASGI scope
            status_code: HTTP status code

        Returns:
            Response object
        """
        resp = super().file_response(full_path, stat_result, scope, status_code)
        if full_path.endswith(self.cache_extensions):
            resp.headers.setdefault("Cache-Control", self.cachecontrol)
        return resp
