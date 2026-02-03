"""
Configuration models and settings for helm-py.
"""

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ChartMetadata(BaseModel):
    """
    Helm chart metadata from Chart.yaml.
    """

    api_version: str = Field(alias="apiVersion", default="v2")
    name: str
    version: str
    app_version: str | None = Field(alias="appVersion", default=None)
    description: str | None = None
    keywords: list[str] = Field(default_factory=list)
    home: str | None = None
    sources: list[str] = Field(default_factory=list)
    maintainers: list[dict[str, str]] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class RepositoryConfig(BaseModel):
    """
    Chart repository configuration.
    """

    name: str
    url: str
    username: str | None = None
    password: str | None = None
    cert_file: str | None = None
    key_file: str | None = None
    ca_file: str | None = None
    insecure_skip_verify: bool = False


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """

    # Repository settings
    repo_username: str | None = Field(default=None, alias="HELM_REPO_USERNAME")
    repo_password: str | None = Field(default=None, alias="HELM_REPO_PASSWORD")
    repo_access_token: str | None = Field(default=None, alias="HELM_REPO_ACCESS_TOKEN")
    repo_auth_header: str | None = Field(default=None, alias="HELM_REPO_AUTH_HEADER")
    repo_context_path: str | None = Field(default=None, alias="HELM_REPO_CONTEXT_PATH")
    repo_use_http: bool = Field(default=False, alias="HELM_REPO_USE_HTTP")
    repo_ca_file: str | None = Field(default=None, alias="HELM_REPO_CA_FILE")
    repo_cert_file: str | None = Field(default=None, alias="HELM_REPO_CERT_FILE")
    repo_key_file: str | None = Field(default=None, alias="HELM_REPO_KEY_FILE")
    repo_insecure: bool = Field(default=False, alias="HELM_REPO_INSECURE")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


def get_settings() -> Settings:
    """
    Get application settings instance.
    """
    return Settings()
