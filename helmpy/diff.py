"""
Chart diff functionality for comparing rendered templates.
"""

import difflib
from pathlib import Path
from typing import Any

from helmpy.chart import Chart
from helmpy.template import render_chart


class DiffResult:
    """Result of a template diff."""

    def __init__(self, template_name: str, diff_lines: list[str], has_changes: bool):
        self.template_name = template_name
        self.diff_lines = diff_lines
        self.has_changes = has_changes

    def __repr__(self) -> str:
        status = "CHANGED" if self.has_changes else "UNCHANGED"
        return f"DiffResult({self.template_name}, {status})"


class ChartDiff:
    """
    Compare two rendered charts or template outputs.
    """

    def __init__(
        self,
        old_rendered: dict[str, str],
        new_rendered: dict[str, str],
        context: str = "",
    ):
        self.old_rendered = old_rendered
        self.new_rendered = new_rendered
        self.context = context

    def diff(self, unified: bool = True, context_lines: int = 3) -> list[DiffResult]:
        """
        Generate diff between old and new rendered templates.

        Args:
            unified: Use unified diff format (default: True)
            context_lines: Number of context lines to show

        Returns:
            List of diff results
        """
        results = []

        # Find all unique template names
        all_templates = set(self.old_rendered.keys()) | set(self.new_rendered.keys())

        for template_name in sorted(all_templates):
            old_content = self.old_rendered.get(template_name, "")
            new_content = self.new_rendered.get(template_name, "")

            if old_content == new_content:
                results.append(DiffResult(template_name, [], False))
                continue

            # Generate diff
            old_lines = old_content.splitlines(keepends=True)
            new_lines = new_content.splitlines(keepends=True)

            if unified:
                diff_lines = list(
                    difflib.unified_diff(
                        old_lines,
                        new_lines,
                        fromfile=f"old/{template_name}",
                        tofile=f"new/{template_name}",
                        lineterm="",
                        n=context_lines,
                    )
                )
            else:
                diff_lines = list(
                    difflib.context_diff(
                        old_lines,
                        new_lines,
                        fromfile=f"old/{template_name}",
                        tofile=f"new/{template_name}",
                        lineterm="",
                        n=context_lines,
                    )
                )

            results.append(DiffResult(template_name, diff_lines, True))

        return results

    def summary(self) -> dict[str, Any]:
        """
        Generate a summary of changes.

        Returns:
            Dictionary with change statistics
        """
        diff_results = self.diff()

        changed = [r for r in diff_results if r.has_changes]
        unchanged = [r for r in diff_results if not r.has_changes]

        added = [
            name
            for name in self.new_rendered.keys()
            if name not in self.old_rendered
        ]
        removed = [
            name
            for name in self.old_rendered.keys()
            if name not in self.new_rendered
        ]
        modified = [
            r.template_name
            for r in changed
            if r.template_name not in added and r.template_name not in removed
        ]

        return {
            "total_templates": len(diff_results),
            "changed": len(changed),
            "unchanged": len(unchanged),
            "added": added,
            "removed": removed,
            "modified": modified,
        }


def format_diff_output(results: list[DiffResult], show_unchanged: bool = False) -> str:
    """
    Format diff results for display.

    Args:
        results: List of diff results
        show_unchanged: Whether to show unchanged templates

    Returns:
        Formatted diff output
    """
    output_lines = []

    for result in results:
        if not result.has_changes and not show_unchanged:
            continue

        output_lines.append(f"\n{'=' * 80}")
        output_lines.append(f"Template: {result.template_name}")
        output_lines.append("=" * 80)

        if not result.has_changes:
            output_lines.append("No changes")
        else:
            output_lines.extend(result.diff_lines)

    return "\n".join(output_lines)


def diff_charts(
    chart1: Chart,
    chart2: Chart,
    release_name: str = "RELEASE-NAME",
    namespace: str = "default",
    values_files1: tuple[str, ...] = (),
    values_files2: tuple[str, ...] = (),
    set_values1: tuple[str, ...] = (),
    set_values2: tuple[str, ...] = (),
) -> ChartDiff:
    """
    Compare two charts by rendering them and diffing the output.

    Args:
        chart1: First chart (old)
        chart2: Second chart (new)
        release_name: Release name for rendering
        namespace: Namespace for rendering
        values_files1: Values files for chart1
        values_files2: Values files for chart2
        set_values1: Set values for chart1
        set_values2: Set values for chart2

    Returns:
        ChartDiff instance
    """
    # Render both charts
    rendered1 = render_chart(
        chart=chart1,
        release_name=release_name,
        namespace=namespace,
        values_files=values_files1,
        set_values=set_values1,
    )

    rendered2 = render_chart(
        chart=chart2,
        release_name=release_name,
        namespace=namespace,
        values_files=values_files2,
        set_values=set_values2,
    )

    return ChartDiff(rendered1, rendered2, f"{chart1.path} vs {chart2.path}")


def diff_rendered(
    rendered1: dict[str, str],
    rendered2: dict[str, str],
    context: str = "",
) -> ChartDiff:
    """
    Create a diff from two pre-rendered template dictionaries.

    Args:
        rendered1: First rendered templates
        rendered2: Second rendered templates
        context: Context description

    Returns:
        ChartDiff instance
    """
    return ChartDiff(rendered1, rendered2, context)
