"""
Command-line interface for helm-py utilities.
"""

import sys
from pathlib import Path
from typing import NoReturn

import click

from helmpy import __version__


@click.group()
@click.version_option(version=__version__, prog_name="helm-py")
@click.pass_context
def main(ctx: click.Context) -> None:
    """
    helm-py: Python-based Helm chart utilities

    Provides template rendering, chart repository management, validation, and diffing
    for Kubernetes Helm charts.
    """
    ctx.ensure_object(dict)


@main.command()
@click.argument("chart", type=click.Path(exists=True))
@click.option(
    "--set",
    "set_values",
    multiple=True,
    help="Set values on the command line (can be specified multiple times)",
)
@click.option(
    "-f",
    "--values",
    "values_files",
    multiple=True,
    type=click.Path(exists=True),
    help="Specify values in a YAML file (can be specified multiple times)",
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Show the computed values as well",
)
@click.option(
    "--notes",
    is_flag=True,
    help="Show the computed NOTES.txt file",
)
@click.option(
    "-r",
    "--release",
    default="RELEASE-NAME",
    help="Release name",
)
@click.option(
    "-n",
    "--namespace",
    default="default",
    help="Target namespace",
)
@click.option(
    "-x",
    "--execute",
    "execute_templates",
    multiple=True,
    help="Only execute specific templates",
)
def template(
    chart: str,
    set_values: tuple[str, ...],
    values_files: tuple[str, ...],
    verbose: bool,
    notes: bool,
    release: str,
    namespace: str,
    execute_templates: tuple[str, ...],
) -> None:
    """
    Render chart templates locally and display output.

    This renders Helm chart templates without requiring a Kubernetes
    cluster or Tiller. Values can be overridden via --set and --values.
    """
    from helmpy.chart import load_chart
    from helmpy.template import render_chart

    try:
        # Load chart
        chart_obj = load_chart(chart)

        # Render templates
        rendered = render_chart(
            chart=chart_obj,
            release_name=release,
            namespace=namespace,
            values_files=values_files,
            set_values=set_values,
        )

        # Show merged values if verbose
        if verbose:
            import yaml

            click.echo("---")
            click.echo("# Merged values")
            # Rebuild merged values for display
            from helmpy.template.values import load_values_file, merge_values, parse_set_values

            all_values = chart_obj.values.copy()
            for vf in values_files:
                all_values = merge_values(all_values, load_values_file(vf))
            if set_values:
                all_values = merge_values(all_values, parse_set_values(set_values))
            click.echo(yaml.dump(all_values, default_flow_style=False))

        # Output rendered templates
        for template_name, content in sorted(rendered.items()):
            # Skip NOTES.txt unless requested
            if template_name == "NOTES.txt" and not notes:
                continue

            # Skip hidden templates (starting with _)
            if template_name.startswith("_"):
                continue

            # Filter templates if -x specified
            if execute_templates and template_name not in execute_templates:
                continue

            click.echo("---")
            click.echo(f"# Source: {chart_obj.metadata.name if chart_obj.metadata else 'chart'}/templates/{template_name}")
            click.echo(content)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("chart", type=click.Path(exists=True))
@click.option(
    "--strict",
    is_flag=True,
    help="Fail on warnings (exit code 1)",
)
def lint(chart: str, strict: bool) -> None:
    """
    Validate and lint a Helm chart.

    Checks chart structure, metadata, templates, and best practices.
    Reports errors, warnings, and suggestions for improvement.
    """
    from helmpy.chart import load_chart
    from helmpy.lint import lint_chart

    try:
        # Load chart
        chart_obj = load_chart(chart)

        # Run lint
        results = lint_chart(chart_obj)

        # Display results
        if not results:
            click.echo("✓ Chart looks good!")
            return

        errors = [r for r in results if r.severity == "ERROR"]
        warnings = [r for r in results if r.severity == "WARNING"]
        infos = [r for r in results if r.severity == "INFO"]

        if errors:
            click.echo("\n==> ERRORS")
            for result in errors:
                click.echo(f"  {result}", err=True)

        if warnings:
            click.echo("\n==> WARNINGS")
            for result in warnings:
                click.echo(f"  {result}")

        if infos:
            click.echo("\n==> INFO")
            for result in infos:
                click.echo(f"  {result}")

        # Summary
        click.echo(
            f"\n==> SUMMARY: {len(errors)} error(s), "
            f"{len(warnings)} warning(s), {len(infos)} suggestion(s)"
        )

        # Exit with error if there are errors or strict mode with warnings
        if errors or (strict and warnings):
            sys.exit(1)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("chart1", type=click.Path(exists=True))
@click.argument("chart2", type=click.Path(exists=True))
@click.option(
    "-r",
    "--release",
    default="RELEASE-NAME",
    help="Release name",
)
@click.option(
    "-n",
    "--namespace",
    default="default",
    help="Target namespace",
)
@click.option(
    "--set1",
    "set_values1",
    multiple=True,
    help="Set values for chart1",
)
@click.option(
    "--set2",
    "set_values2",
    multiple=True,
    help="Set values for chart2",
)
@click.option(
    "-f1",
    "--values1",
    "values_files1",
    multiple=True,
    type=click.Path(exists=True),
    help="Values file for chart1",
)
@click.option(
    "-f2",
    "--values2",
    "values_files2",
    multiple=True,
    type=click.Path(exists=True),
    help="Values file for chart2",
)
@click.option(
    "--show-unchanged",
    is_flag=True,
    help="Show unchanged templates",
)
@click.option(
    "--summary-only",
    is_flag=True,
    help="Show only summary statistics",
)
def diff(
    chart1: str,
    chart2: str,
    release: str,
    namespace: str,
    set_values1: tuple[str, ...],
    set_values2: tuple[str, ...],
    values_files1: tuple[str, ...],
    values_files2: tuple[str, ...],
    show_unchanged: bool,
    summary_only: bool,
) -> None:
    """
    Compare two charts and show differences in rendered output.

    Renders both charts and displays a unified diff of the templates.
    Useful for reviewing changes before upgrades.
    """
    from helmpy.chart import load_chart
    from helmpy.diff import diff_charts, format_diff_output

    try:
        # Load charts
        chart_obj1 = load_chart(chart1)
        chart_obj2 = load_chart(chart2)

        # Perform diff
        chart_diff = diff_charts(
            chart1=chart_obj1,
            chart2=chart_obj2,
            release_name=release,
            namespace=namespace,
            values_files1=values_files1,
            values_files2=values_files2,
            set_values1=set_values1,
            set_values2=set_values2,
        )

        # Show summary
        summary = chart_diff.summary()
        click.echo(f"\n==> DIFF SUMMARY")
        click.echo(f"Total templates: {summary['total_templates']}")
        click.echo(f"Changed: {summary['changed']}")
        click.echo(f"Unchanged: {summary['unchanged']}")

        if summary['added']:
            click.echo(f"Added templates: {', '.join(summary['added'])}")
        if summary['removed']:
            click.echo(f"Removed templates: {', '.join(summary['removed'])}")
        if summary['modified']:
            click.echo(f"Modified templates: {', '.join(summary['modified'])}")

        if summary_only:
            return

        # Show detailed diff
        diff_results = chart_diff.diff()
        output = format_diff_output(diff_results, show_unchanged)

        if output:
            click.echo(output)
        else:
            click.echo("\nNo changes found.")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("chart", type=click.Path(exists=True))
@click.argument("repo")
@click.option(
    "-v",
    "--version",
    help="Override chart version",
)
@click.option(
    "-a",
    "--app-version",
    help="Override app version",
)
@click.option(
    "-u",
    "--username",
    envvar="HELM_REPO_USERNAME",
    help="Repository username",
)
@click.option(
    "-p",
    "--password",
    envvar="HELM_REPO_PASSWORD",
    help="Repository password",
)
@click.option(
    "--access-token",
    envvar="HELM_REPO_ACCESS_TOKEN",
    help="Access token for authentication",
)
@click.option(
    "-f",
    "--force",
    is_flag=True,
    help="Force upload even if version exists",
)
@click.option(
    "--insecure",
    is_flag=True,
    envvar="HELM_REPO_INSECURE",
    help="Skip TLS certificate verification",
)
def push(
    chart: str,
    repo: str,
    version: str | None,
    app_version: str | None,
    username: str | None,
    password: str | None,
    access_token: str | None,
    force: bool,
    insecure: bool,
) -> None:
    """
    Push chart to ChartMuseum repository.

    Push a packaged chart (.tgz) or chart directory to a ChartMuseum
    compatible chart repository.
    """
    import tempfile
    from pathlib import Path

    from helmpy.chart import load_chart
    from helmpy.repository.client import create_client

    try:
        # Load chart
        chart_obj = load_chart(chart)

        # Apply version overrides
        if version:
            chart_obj.set_version(version)
        if app_version:
            chart_obj.set_app_version(app_version)

        # Package chart if needed
        chart_path = Path(chart)
        if chart_path.is_dir():
            with tempfile.TemporaryDirectory() as tmpdir:
                package_path = chart_obj.package(tmpdir)
                click.echo(f"Packaging chart to {package_path.name}")

                # Upload
                _upload_chart(
                    package_path=package_path,
                    repo_url=repo,
                    username=username,
                    password=password,
                    access_token=access_token,
                    force=force,
                    insecure=insecure,
                )
        else:
            # Already packaged
            _upload_chart(
                package_path=chart_path,
                repo_url=repo,
                username=username,
                password=password,
                access_token=access_token,
                force=force,
                insecure=insecure,
            )

        click.echo("Done.")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


def _upload_chart(
    package_path: Path,
    repo_url: str,
    username: str | None,
    password: str | None,
    access_token: str | None,
    force: bool,
    insecure: bool,
) -> None:
    """
    Upload chart package to repository.
    """
    click.echo(f"Pushing {package_path.name} to {repo_url}...")

    with create_client(
        url=repo_url,
        username=username,
        password=password,
        access_token=access_token,
        insecure=insecure,
    ) as client:
        response = client.upload_chart(package_path, force=force)

        if response.status_code not in (201, 202):
            raise RuntimeError(
                f"Upload failed with status {response.status_code}: {response.text}"
            )


if __name__ == "__main__":
    main()
