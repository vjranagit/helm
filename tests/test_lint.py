"""
Tests for chart linting functionality.
"""

import pytest
from pathlib import Path
from helmpy.chart import Chart
from helmpy.lint import ChartLinter, lint_chart, LintResult


def test_lint_result_repr():
    """Test LintResult string representation."""
    result = LintResult("ERROR", "Test message", "Chart.yaml")
    assert "[ERROR]" in str(result)
    assert "Test message" in str(result)
    assert "Chart.yaml" in str(result)


def test_lint_valid_chart(tmp_path):
    """Test linting a valid chart."""
    # Create a valid chart structure
    chart_path = tmp_path / "test-chart"
    chart_path.mkdir()

    (chart_path / "Chart.yaml").write_text("""
apiVersion: v2
name: test-chart
description: A test chart
version: 1.0.0
type: application
""")

    (chart_path / "values.yaml").write_text("""
replicaCount: 1
image:
  repository: nginx
  tag: latest
""")

    templates_dir = chart_path / "templates"
    templates_dir.mkdir()

    (templates_dir / "deployment.yaml").write_text("""
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}
  namespace: {{ .Release.Namespace }}
spec:
  replicas: {{ .Values.replicaCount }}
""")

    (templates_dir / "NOTES.txt").write_text("Installation successful!")

    # Lint the chart
    chart = Chart(chart_path)
    results = lint_chart(chart)

    # Should have minimal issues
    errors = [r for r in results if r.severity == "ERROR"]
    assert len(errors) == 0


def test_lint_missing_name(tmp_path):
    """Test linting chart with missing name."""
    chart_path = tmp_path / "bad-chart"
    chart_path.mkdir()

    (chart_path / "Chart.yaml").write_text("""
apiVersion: v2
version: 1.0.0
""")

    chart = Chart(chart_path)
    linter = ChartLinter(chart)
    results = linter.lint()

    errors = [r for r in results if r.severity == "ERROR"]
    assert any("name is required" in r.message for r in errors)


def test_lint_invalid_version(tmp_path):
    """Test linting chart with invalid version."""
    chart_path = tmp_path / "test-chart"
    chart_path.mkdir()

    (chart_path / "Chart.yaml").write_text("""
apiVersion: v2
name: test-chart
version: invalid
""")

    chart = Chart(chart_path)
    linter = ChartLinter(chart)
    results = linter.lint()

    warnings = [r for r in results if r.severity == "WARNING"]
    assert any("not valid SemVer" in r.message for r in warnings)


def test_lint_uppercase_name(tmp_path):
    """Test linting chart with uppercase name."""
    chart_path = tmp_path / "test-chart"
    chart_path.mkdir()

    (chart_path / "Chart.yaml").write_text("""
apiVersion: v2
name: TestChart
version: 1.0.0
""")

    chart = Chart(chart_path)
    linter = ChartLinter(chart)
    results = linter.lint()

    warnings = [r for r in results if r.severity == "WARNING"]
    assert any("lowercase" in r.message for r in warnings)


def test_lint_no_templates(tmp_path):
    """Test linting chart with no templates."""
    chart_path = tmp_path / "test-chart"
    chart_path.mkdir()

    (chart_path / "Chart.yaml").write_text("""
apiVersion: v2
name: test-chart
version: 1.0.0
""")

    chart = Chart(chart_path)
    linter = ChartLinter(chart)
    results = linter.lint()

    warnings = [r for r in results if r.severity == "WARNING"]
    assert any("no templates" in r.message for r in warnings)


def test_lint_hardcoded_namespace(tmp_path):
    """Test detection of hardcoded namespaces."""
    chart_path = tmp_path / "test-chart"
    chart_path.mkdir()

    (chart_path / "Chart.yaml").write_text("""
apiVersion: v2
name: test-chart
version: 1.0.0
""")

    templates_dir = chart_path / "templates"
    templates_dir.mkdir()

    (templates_dir / "deployment.yaml").write_text("""
apiVersion: apps/v1
kind: Deployment
metadata:
  name: test
  namespace: default
""")

    chart = Chart(chart_path)
    linter = ChartLinter(chart)
    results = linter.lint()

    warnings = [r for r in results if r.severity == "WARNING"]
    assert any("Hardcoded namespace" in r.message for r in warnings)


def test_semver_validation():
    """Test SemVer validation."""
    from helmpy.lint import ChartLinter

    assert ChartLinter._is_valid_semver("1.0.0")
    assert ChartLinter._is_valid_semver("1.2.3")
    assert ChartLinter._is_valid_semver("0.0.1")
    assert not ChartLinter._is_valid_semver("invalid")
    assert not ChartLinter._is_valid_semver("1.0")
    assert not ChartLinter._is_valid_semver("v1.0.0")
