#  Copyright (C) 2026 Artorias
#  Author: Artorias
#  Repository: https://github.com/artorias-developer/cobalt
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Optional, Dict, Any, Literal

from aiohttp import ClientSession, ClientTimeout, ContentTypeError

from application.contracts.clients import AbstractHttpClient
from application.contracts.loggers import AbstractLogger


class AiohttpClient(AbstractHttpClient):
    """
    HTTP client built on aiohttp.
    """
    _session: Optional[ClientSession]

    logger: AbstractLogger
    timeout: ClientTimeout

    def __init__(
        self,
        logger: Any,
        timeout: float = 60.0,
    ):
        self.logger = logger
        self.timeout = ClientTimeout(total=timeout)

        self._session = None

    def _get_session(self) -> ClientSession:
        """
        Lazily create and return the underlying aiohttp session. ClientSession must be created inside a running event
        loop, so it is instantiated on first use rather than in __init__.

        Parameters:
        - None.

        Returns:
        - ClientSession: an open session ready for requests
        """
        if self._session is None or self._session.closed:
            self._session = ClientSession(timeout=self.timeout)

        return self._session

    async def initialize(self) -> None:
        """
        Open the underlying session and prepare the client for use. Should be called on application startup if the
        client isn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        self._get_session()

    async def close(self) -> None:
        """
        Close the underlying session and free its connections. Should be called on application shutdown if the client
        wasn't used as an async context manager.

        Parameters:
        - None.

        Returns:
        - None.
        """
        if self._session is not None and not self._session.closed:
            await self._session.close()

    async def __aenter__(self) -> "AiohttpClient":
        """
        Enter the async context manager. Ensures the underlying session is created.

        Parameters:
        - None.

        Returns:
        - AiohttpClient: Self, ready to make requests.
        """
        self._get_session()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """
        Exit the async context manager. Closes the underlying session regardless of whether an exception occurred inside
        the `with` block.

        Parameters:
        - exc_type: Exception type, if any.
        - exc_val: Exception value, if any.
        - exc_tb: Exception traceback, if any.

        Returns:
        - None.
        """
        await self.close()

    async def request(
        self,
        url: str,
        method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"] = "GET",
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Any] = None,
        json: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
        proxy: Optional[str] = None,
        timeout: Optional[float] = None
    ) -> Optional[Any]:
        """
        Performs a request of any method. All other calls of the client are built on it.

        Parameters:
        - url: Request URL.
        - method: HTTP method.
        - params: Query params.
        - data: Raw body / form-data / bytes.
        - json: JSON body.
        - headers: Extra headers.
        - proxy: Proxy URL to route the request through.
        - timeout: Per-request timeout in seconds. Overrides the client's default timeout if set.

        Returns:
        - Any: Decoded JSON (an object or a list) or text, None on error.
        """
        session = self._get_session()
        request_timeout = ClientTimeout(total=timeout) if timeout is not None else self.timeout

        try:
            async with session.request(
                method=method,
                url=url,
                params=params,
                data=data,
                json=json,
                headers=headers,
                proxy=proxy,
                timeout=request_timeout
            ) as response:
                response.raise_for_status()

                try:
                    return await response.json()
                except ContentTypeError:
                    return await response.text()
        except Exception:
            self.logger.exception(f"HTTP {method} request failed: {url}")
            return None