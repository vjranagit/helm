"""
HTTP client for chart repository operations.
"""

import ssl
from pathlib import Path
from typing import Any

import httpx

from helmpy.repository.auth import AuthProvider, BasicAuthProvider, NoAuthProvider, TokenAuthProvider


class RepositoryClient:
    """
    HTTP client for ChartMuseum and compatible chart repositories.
    """

    def __init__(
        self,
        url: str,
        auth_provider: AuthProvider | None = None,
        ca_file: str | None = None,
        cert_file: str | None = None,
        key_file: str | None = None,
        insecure: bool = False,
        timeout: int = 30,
        context_path: str | None = None,
    ) -> None:
        """
        Initialize repository client.

        Args:
            url: Base repository URL
            auth_provider: Authentication provider
            ca_file: CA certificate bundle path
            cert_file: Client certificate path
            key_file: Client private key path
            insecure: Skip TLS verification
            timeout: Request timeout in seconds
            context_path: Additional context path for proxy setups
        """
        self.url = url.rstrip("/")
        self.auth_provider = auth_provider or NoAuthProvider()
        self.timeout = timeout
        self.context_path = context_path

        # Build SSL context
        verify: bool | ssl.SSLContext | str = True
        if insecure:
            verify = False
        elif ca_file:
            verify = ca_file

        # Build client certificate
        cert: tuple[str, str] | None = None
        if cert_file and key_file:
            cert = (cert_file, key_file)

        self.client = httpx.Client(
            verify=verify,
            cert=cert,
            timeout=timeout,
            follow_redirects=True,
        )

    def upload_chart(self, chart_path: Path, force: bool = False) -> httpx.Response:
        """
        Upload chart package to repository.

        Args:
            chart_path: Path to .tgz chart package
            force: Force upload even if version exists

        Returns:
            HTTP response

        Raises:
            FileNotFoundError: If chart file doesn't exist
            httpx.HTTPError: On upload failure
        """
        if not chart_path.exists():
            raise FileNotFoundError(f"Chart package not found: {chart_path}")

        # Build upload URL
        url = self._build_url("/api/charts")

        # Prepare multipart upload
        with open(chart_path, "rb") as f:
            files = {"chart": (chart_path.name, f, "application/gzip")}

            # Add force parameter if needed
            data = {}
            if force:
                data["force"] = "true"

            # Build request
            request = self.client.build_request(
                method="POST",
                url=url,
                files=files,
                data=data,
            )

            # Apply authentication
            request = self.auth_provider.apply_auth(request)

            # Send request
            response = self.client.send(request)

        return response

    def download_file(self, file_path: str) -> httpx.Response:
        """
        Download file from repository.

        Args:
            file_path: Relative file path (e.g., 'index.yaml', 'charts/foo-1.0.0.tgz')

        Returns:
            HTTP response
        """
        url = self._build_url(f"/{file_path}")

        request = self.client.build_request(method="GET", url=url)
        request = self.auth_provider.apply_auth(request)

        return self.client.send(request)

    def get_index(self) -> dict[str, Any]:
        """
        Get repository index.yaml.

        Returns:
            Parsed index.yaml content

        Raises:
            httpx.HTTPError: On download failure
        """
        import yaml

        response = self.download_file("index.yaml")
        response.raise_for_status()

        return yaml.safe_load(response.text)

    def _build_url(self, path: str) -> str:
        """
        Build full URL with context path.

        Args:
            path: URL path

        Returns:
            Complete URL
        """
        if self.context_path:
            return f"{self.url}{self.context_path}{path}"
        return f"{self.url}{path}"

    def close(self) -> None:
        """
        Close HTTP client and cleanup resources.
        """
        self.client.close()

    def __enter__(self) -> "RepositoryClient":
        """
        Context manager entry.

        Returns:
            Self
        """
        return self

    def __exit__(self, *args: Any) -> None:
        """
        Context manager exit - cleanup resources.
        """
        self.close()


def create_client(
    url: str,
    username: str | None = None,
    password: str | None = None,
    access_token: str | None = None,
    auth_header: str | None = None,
    **kwargs: Any,
) -> RepositoryClient:
    """
    Create repository client with authentication.

    Args:
        url: Repository URL
        username: Basic auth username
        password: Basic auth password
        access_token: Bearer token
        auth_header: Custom auth header name
        **kwargs: Additional client options

    Returns:
        Configured RepositoryClient
    """
    auth_provider: AuthProvider

    # Determine auth method
    if access_token:
        header = auth_header or "Authorization"
        auth_provider = TokenAuthProvider(token=access_token, header=header)
    elif username and password:
        auth_provider = BasicAuthProvider(username=username, password=password)
    else:
        auth_provider = NoAuthProvider()

    return RepositoryClient(url=url, auth_provider=auth_provider, **kwargs)
