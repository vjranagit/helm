"""
Tests for chart loading and manipulation.
"""

import tempfile
from pathlib import Path

import pytest
import yaml

from helmpy.chart import Chart, load_chart
from helmpy.config import ChartMetadata


def create_test_chart(tmpdir: Path) -> Path:
    """Create a minimal test chart."""
    chart_dir = tmpdir / "test-chart"
    chart_dir.mkdir()

    # Chart.yaml
    chart_yaml = {
        "apiVersion": "v2",
        "name": "test-chart",
        "version": "1.0.0",
        "appVersion": "1.0",
        "description": "Test chart",
    }
    with open(chart_dir / "Chart.yaml", "w") as f:
        yaml.dump(chart_yaml, f)

    # values.yaml
    values_yaml = {"replicaCount": 1, "image": {"repository": "nginx", "tag": "latest"}}
    with open(chart_dir / "values.yaml", "w") as f:
        yaml.dump(values_yaml, f)

    # templates/
    templates_dir = chart_dir / "templates"
    templates_dir.mkdir()

    with open(templates_dir / "deployment.yaml", "w") as f:
        f.write("apiVersion: apps/v1\nkind: Deployment\n")

    return chart_dir


def test_load_chart_from_directory() -> None:
    """Test loading chart from directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        chart_dir = create_test_chart(Path(tmpdir))

        chart = load_chart(chart_dir)

        assert chart.metadata is not None
        assert chart.metadata.name == "test-chart"
        assert chart.metadata.version == "1.0.0"
        assert "deployment.yaml" in chart.templates


def test_set_version() -> None:
    """Test chart version override."""
    with tempfile.TemporaryDirectory() as tmpdir:
        chart_dir = create_test_chart(Path(tmpdir))
        chart = load_chart(chart_dir)

        chart.set_version("2.0.0")

        assert chart.metadata is not None
        assert chart.metadata.version == "2.0.0"


def test_get_template_names() -> None:
    """Test retrieving template names."""
    with tempfile.TemporaryDirectory() as tmpdir:
        chart_dir = create_test_chart(Path(tmpdir))
        chart = load_chart(chart_dir)

        names = chart.get_template_names()

        assert "deployment.yaml" in names
