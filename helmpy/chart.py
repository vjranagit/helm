"""
Helm chart loading, parsing, and packaging functionality.
"""

import os
import tarfile
from pathlib import Path
from typing import Any

import yaml

from helmpy.config import ChartMetadata


class Chart:
    """
    Represents a Helm chart with metadata and templates.
    """

    def __init__(self, path: str | Path) -> None:
        """
        Initialize chart from directory or .tgz file.

        Args:
            path: Path to chart directory or packaged .tgz file
        """
        self.path = Path(path)
        self.metadata: ChartMetadata | None = None
        self.templates: dict[str, str] = {}
        self.values: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """
        Load chart metadata, templates, and values.
        """
        if self.path.is_file() and self.path.suffix == ".tgz":
            self._load_from_archive()
        elif self.path.is_dir():
            self._load_from_directory()
        else:
            raise ValueError(f"Invalid chart path: {self.path}")

    def _load_from_directory(self) -> None:
        """
        Load chart from directory structure.
        """
        chart_yaml = self.path / "Chart.yaml"
        if not chart_yaml.exists():
            raise ValueError(f"Chart.yaml not found in {self.path}")

        # Load metadata
        with open(chart_yaml, "r", encoding="utf-8") as f:
            chart_data = yaml.safe_load(f)
            self.metadata = ChartMetadata(**chart_data)

        # Load values
        values_yaml = self.path / "values.yaml"
        if values_yaml.exists():
            with open(values_yaml, "r", encoding="utf-8") as f:
                self.values = yaml.safe_load(f) or {}

        # Load templates
        templates_dir = self.path / "templates"
        if templates_dir.exists():
            for template_file in templates_dir.rglob("*.yaml"):
                if template_file.is_file():
                    rel_path = template_file.relative_to(templates_dir)
                    with open(template_file, "r", encoding="utf-8") as f:
                        self.templates[str(rel_path)] = f.read()

            for template_file in templates_dir.rglob("*.yml"):
                if template_file.is_file():
                    rel_path = template_file.relative_to(templates_dir)
                    with open(template_file, "r", encoding="utf-8") as f:
                        self.templates[str(rel_path)] = f.read()

            # Load NOTES.txt
            notes_file = templates_dir / "NOTES.txt"
            if notes_file.exists():
                with open(notes_file, "r", encoding="utf-8") as f:
                    self.templates["NOTES.txt"] = f.read()

    def _load_from_archive(self) -> None:
        """
        Load chart from .tgz archive.
        """
        with tarfile.open(self.path, "r:gz") as tar:
            # Find Chart.yaml
            chart_yaml_path = None
            for member in tar.getmembers():
                if member.name.endswith("Chart.yaml"):
                    chart_yaml_path = member
                    break

            if not chart_yaml_path:
                raise ValueError("Chart.yaml not found in archive")

            # Load metadata
            chart_file = tar.extractfile(chart_yaml_path)
            if chart_file:
                chart_data = yaml.safe_load(chart_file.read())
                self.metadata = ChartMetadata(**chart_data)

            # Load values
            for member in tar.getmembers():
                if member.name.endswith("values.yaml"):
                    values_file = tar.extractfile(member)
                    if values_file:
                        self.values = yaml.safe_load(values_file.read()) or {}
                    break

            # Load templates
            for member in tar.getmembers():
                if "/templates/" in member.name and member.isfile():
                    template_file = tar.extractfile(member)
                    if template_file:
                        # Extract relative path from archive path
                        parts = member.name.split("/templates/")
                        if len(parts) == 2:
                            self.templates[parts[1]] = template_file.read().decode("utf-8")

    def set_version(self, version: str) -> None:
        """
        Override chart version.

        Args:
            version: New chart version
        """
        if self.metadata:
            self.metadata.version = version

    def set_app_version(self, app_version: str) -> None:
        """
        Override app version.

        Args:
            app_version: New application version
        """
        if self.metadata:
            self.metadata.app_version = app_version

    def package(self, output_dir: str | Path) -> Path:
        """
        Create .tgz package from chart.

        Args:
            output_dir: Directory where .tgz will be created

        Returns:
            Path to created .tgz file
        """
        if not self.metadata:
            raise ValueError("Chart metadata not loaded")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        package_name = f"{self.metadata.name}-{self.metadata.version}.tgz"
        package_path = output_dir / package_name

        with tarfile.open(package_path, "w:gz") as tar:
            if self.path.is_dir():
                # Add entire directory
                tar.add(self.path, arcname=self.metadata.name)
            else:
                # Chart is already packaged, just copy
                return self.path

        return package_path

    def get_template_names(self) -> list[str]:
        """
        Get list of all template names.

        Returns:
            List of template file names
        """
        return list(self.templates.keys())


def load_chart(path: str | Path) -> Chart:
    """
    Load a Helm chart from directory or archive.

    Args:
        path: Path to chart directory or .tgz file

    Returns:
        Chart instance
    """
    return Chart(path)
