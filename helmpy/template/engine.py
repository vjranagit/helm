"""
Jinja2-based template rendering engine for Helm charts.
"""

from datetime import datetime
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from helmpy.chart import Chart
from helmpy.template.functions import TEMPLATE_FUNCTIONS
from helmpy.template.values import load_values_file, merge_values, parse_set_values


class TemplateEngine:
    """
    Template rendering engine using Jinja2.
    """

    def __init__(self) -> None:
        """
        Initialize template engine with Helm-compatible functions.
        """
        self.env = Environment(undefined=StrictUndefined)

        # Register template functions
        for name, func in TEMPLATE_FUNCTIONS.items():
            self.env.filters[name] = func
            self.env.globals[name] = func

    def render_template(self, template: str, context: dict[str, Any]) -> str:
        """
        Render a single template with given context.

        Args:
            template: Template string
            context: Template context variables

        Returns:
            Rendered template
        """
        tmpl = self.env.from_string(template)
        return tmpl.render(**context)

    def render_chart(
        self,
        chart: Chart,
        release_name: str = "RELEASE-NAME",
        namespace: str = "default",
        values_override: dict[str, Any] | None = None,
    ) -> dict[str, str]:
        """
        Render all templates in a chart.

        Args:
            chart: Chart to render
            release_name: Release name for context
            namespace: Target namespace
            values_override: Additional values to merge

        Returns:
            Dictionary mapping template names to rendered output
        """
        # Build template context
        context = self._build_context(
            chart=chart,
            release_name=release_name,
            namespace=namespace,
            values_override=values_override,
        )

        # Render each template
        rendered = {}
        for template_name, template_content in chart.templates.items():
            try:
                rendered[template_name] = self.render_template(template_content, context)
            except Exception as e:
                rendered[template_name] = f"# Error rendering template: {e}"

        return rendered

    def _build_context(
        self,
        chart: Chart,
        release_name: str,
        namespace: str,
        values_override: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Build template rendering context.

        Args:
            chart: Chart instance
            release_name: Release name
            namespace: Target namespace
            values_override: Override values

        Returns:
            Template context dictionary
        """
        # Merge values: chart values + overrides
        values = chart.values.copy()
        if values_override:
            values = merge_values(values, values_override)

        # Build context matching Helm's built-in objects
        context = {
            "Values": values,
            "Chart": {
                "Name": chart.metadata.name if chart.metadata else "",
                "Version": chart.metadata.version if chart.metadata else "",
                "AppVersion": chart.metadata.app_version if chart.metadata else "",
                "Description": chart.metadata.description if chart.metadata else "",
            },
            "Release": {
                "Name": release_name,
                "Namespace": namespace,
                "Service": "Helm",
                "Time": datetime.now().isoformat(),
            },
            "Capabilities": {
                "KubeVersion": {"Version": "v1.28.0"},
            },
        }

        return context


def render_chart(
    chart: Chart,
    release_name: str = "RELEASE-NAME",
    namespace: str = "default",
    values_files: tuple[str | Path, ...] = (),
    set_values: tuple[str, ...] = (),
) -> dict[str, str]:
    """
    Render a chart with values files and overrides.

    Args:
        chart: Chart to render
        release_name: Release name
        namespace: Target namespace
        values_files: Paths to values files
        set_values: --set style value overrides

    Returns:
        Dictionary mapping template names to rendered output
    """
    engine = TemplateEngine()

    # Load and merge values files
    all_values = chart.values.copy()

    for values_file in values_files:
        file_values = load_values_file(values_file)
        all_values = merge_values(all_values, file_values)

    # Parse and merge --set values
    if set_values:
        set_dict = parse_set_values(set_values)
        all_values = merge_values(all_values, set_dict)

    return engine.render_chart(
        chart=chart,
        release_name=release_name,
        namespace=namespace,
        values_override=all_values,
    )
