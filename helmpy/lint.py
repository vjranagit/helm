"""
Chart validation and linting functionality.
"""

from pathlib import Path
from typing import Any

import yaml

from helmpy.chart import Chart
from helmpy.config import ChartMetadata


class LintResult:
    """Result of a lint check."""

    def __init__(self, severity: str, message: str, path: str | None = None):
        self.severity = severity  # ERROR, WARNING, INFO
        self.message = message
        self.path = path

    def __repr__(self) -> str:
        location = f" [{self.path}]" if self.path else ""
        return f"[{self.severity}]{location} {self.message}"


class ChartLinter:
    """
    Validates and lints Helm charts for best practices and correctness.
    """

    def __init__(self, chart: Chart):
        self.chart = chart
        self.results: list[LintResult] = []

    def lint(self) -> list[LintResult]:
        """
        Run all lint checks on the chart.

        Returns:
            List of lint results
        """
        self.results = []

        self._check_metadata()
        self._check_values()
        self._check_templates()
        self._check_required_files()
        self._check_best_practices()

        return self.results

    def _add_result(self, severity: str, message: str, path: str | None = None) -> None:
        """Add a lint result."""
        self.results.append(LintResult(severity, message, path))

    def _check_metadata(self) -> None:
        """Validate Chart.yaml metadata."""
        if not self.chart.metadata:
            self._add_result("ERROR", "Chart.yaml is missing or invalid", "Chart.yaml")
            return

        meta = self.chart.metadata

        # Required fields
        if not meta.name:
            self._add_result("ERROR", "Chart.yaml: name is required", "Chart.yaml")
        elif not meta.name.islower():
            self._add_result("WARNING", "Chart name should be lowercase", "Chart.yaml")

        if not meta.version:
            self._add_result("ERROR", "Chart.yaml: version is required", "Chart.yaml")
        elif not self._is_valid_semver(meta.version):
            self._add_result("WARNING", f"Version '{meta.version}' is not valid SemVer", "Chart.yaml")

        if not meta.description:
            self._add_result("INFO", "Chart.yaml: description is recommended", "Chart.yaml")

        # API version check
        if meta.apiVersion not in ("v1", "v2"):
            self._add_result("WARNING", f"apiVersion '{meta.apiVersion}' may not be supported", "Chart.yaml")

        # Type validation
        if meta.type and meta.type not in ("application", "library"):
            self._add_result("WARNING", f"Unknown chart type '{meta.type}'", "Chart.yaml")

    def _check_values(self) -> None:
        """Validate values.yaml structure."""
        if not self.chart.values:
            self._add_result("INFO", "values.yaml is empty or missing", "values.yaml")
            return

        # Check for common anti-patterns
        self._check_dict_depth(self.chart.values, "values.yaml", max_depth=5)

    def _check_templates(self) -> None:
        """Validate template files."""
        if not self.chart.templates:
            self._add_result("WARNING", "Chart has no templates", "templates/")
            return

        for template_name, content in self.chart.templates.items():
            # Check for common template errors
            if not content.strip():
                self._add_result("WARNING", f"Template is empty", f"templates/{template_name}")

            # Check for problematic patterns
            if "{{ .Values.image.tag | default .Chart.AppVersion }}" in content:
                self._add_result(
                    "INFO",
                    "Using .Chart.AppVersion is a best practice",
                    f"templates/{template_name}",
                )

            # Check for hardcoded values
            if "namespace: default" in content or "namespace: kube-system" in content:
                self._add_result(
                    "WARNING",
                    "Hardcoded namespace found - use .Release.Namespace",
                    f"templates/{template_name}",
                )

    def _check_required_files(self) -> None:
        """Check for recommended files."""
        chart_path = self.chart.path

        if not (chart_path / "README.md").exists():
            self._add_result("INFO", "README.md is recommended for chart documentation")

        if not (chart_path / "values.yaml").exists():
            self._add_result("WARNING", "values.yaml is recommended even if empty")

        if not (chart_path / "templates" / "NOTES.txt").exists():
            self._add_result("INFO", "NOTES.txt is recommended for post-install instructions")

    def _check_best_practices(self) -> None:
        """Check for Helm best practices."""
        # Check if templates use recommended labels
        has_app_labels = False
        for template_name, content in self.chart.templates.items():
            if "app.kubernetes.io/name" in content:
                has_app_labels = True
                break

        if not has_app_labels:
            self._add_result(
                "INFO",
                "Consider using recommended Kubernetes labels (app.kubernetes.io/*)",
            )

    def _check_dict_depth(
        self, d: dict[str, Any], path: str, current_depth: int = 0, max_depth: int = 5
    ) -> None:
        """Check dictionary nesting depth."""
        if current_depth > max_depth:
            self._add_result(
                "WARNING",
                f"Deep nesting detected (depth > {max_depth})",
                path,
            )
            return

        for key, value in d.items():
            if isinstance(value, dict):
                self._check_dict_depth(value, f"{path}.{key}", current_depth + 1, max_depth)

    @staticmethod
    def _is_valid_semver(version: str) -> bool:
        """Basic SemVer validation."""
        parts = version.split(".")
        if len(parts) != 3:
            return False

        for part in parts:
            if not part.isdigit() and "-" not in part:
                return False

        return True


def lint_chart(chart: Chart) -> list[LintResult]:
    """
    Lint a chart and return results.

    Args:
        chart: Chart to lint

    Returns:
        List of lint results
    """
    linter = ChartLinter(chart)
    return linter.lint()
