"""
Authentication providers for chart repositories.
"""

from abc import ABC, abstractmethod
from typing import Any

import httpx


class AuthProvider(ABC):
    """
    Base class for authentication providers.
    """

    @abstractmethod
    def apply_auth(self, request: httpx.Request) -> httpx.Request:
        """
        Apply authentication to HTTP request.

        Args:
            request: HTTP request to authenticate

        Returns:
            Authenticated request
        """
        pass


class BasicAuthProvider(AuthProvider):
    """
    HTTP Basic authentication provider.
    """

    def __init__(self, username: str, password: str) -> None:
        """
        Initialize basic auth provider.

        Args:
            username: Username
            password: Password
        """
        self.username = username
        self.password = password

    def apply_auth(self, request: httpx.Request) -> httpx.Request:
        """
        Apply basic authentication header.

        Args:
            request: HTTP request

        Returns:
            Request with Authorization header
        """
        auth = httpx.BasicAuth(username=self.username, password=self.password)
        return auth(request)


class TokenAuthProvider(AuthProvider):
    """
    Bearer token authentication provider.
    """

    def __init__(self, token: str, header: str = "Authorization") -> None:
        """
        Initialize token auth provider.

        Args:
            token: Access token
            header: Header name (default: Authorization)
        """
        self.token = token
        self.header = header

    def apply_auth(self, request: httpx.Request) -> httpx.Request:
        """
        Apply token authentication header.

        Args:
            request: HTTP request

        Returns:
            Request with auth header
        """
        if self.header == "Authorization":
            request.headers[self.header] = f"Bearer {self.token}"
        else:
            request.headers[self.header] = self.token
        return request


class NoAuthProvider(AuthProvider):
    """
    No authentication provider.
    """

    def apply_auth(self, request: httpx.Request) -> httpx.Request:
        """
        Pass through request without authentication.

        Args:
            request: HTTP request

        Returns:
            Unmodified request
        """
        return request
