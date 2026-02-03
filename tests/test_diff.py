"""
Tests for chart diff functionality.
"""

import pytest
from helmpy.diff import ChartDiff, DiffResult, diff_rendered, format_diff_output


def test_diff_result_repr():
    """Test DiffResult string representation."""
    result = DiffResult("deployment.yaml", ["+ added line"], True)
    assert "deployment.yaml" in str(result)
    assert "CHANGED" in str(result)

    result_unchanged = DiffResult("service.yaml", [], False)
    assert "UNCHANGED" in str(result_unchanged)


def test_diff_no_changes():
    """Test diff with no changes."""
    old_rendered = {
        "deployment.yaml": "apiVersion: apps/v1\nkind: Deployment\n",
        "service.yaml": "apiVersion: v1\nkind: Service\n",
    }
    new_rendered = old_rendered.copy()

    diff = ChartDiff(old_rendered, new_rendered)
    results = diff.diff()

    assert len(results) == 2
    assert all(not r.has_changes for r in results)


def test_diff_with_changes():
    """Test diff with changes."""
    old_rendered = {
        "deployment.yaml": "replicas: 1\nimage: nginx:1.19\n",
    }
    new_rendered = {
        "deployment.yaml": "replicas: 3\nimage: nginx:1.20\n",
    }

    diff = ChartDiff(old_rendered, new_rendered)
    results = diff.diff()

    assert len(results) == 1
    assert results[0].has_changes
    assert len(results[0].diff_lines) > 0


def test_diff_added_template():
    """Test diff with added template."""
    old_rendered = {
        "deployment.yaml": "content",
    }
    new_rendered = {
        "deployment.yaml": "content",
        "service.yaml": "new content",
    }

    diff = ChartDiff(old_rendered, new_rendered)
    summary = diff.summary()

    assert "service.yaml" in summary["added"]
    assert summary["changed"] == 1


def test_diff_removed_template():
    """Test diff with removed template."""
    old_rendered = {
        "deployment.yaml": "content",
        "configmap.yaml": "old content",
    }
    new_rendered = {
        "deployment.yaml": "content",
    }

    diff = ChartDiff(old_rendered, new_rendered)
    summary = diff.summary()

    assert "configmap.yaml" in summary["removed"]
    assert summary["changed"] == 1


def test_diff_modified_template():
    """Test diff with modified template."""
    old_rendered = {
        "deployment.yaml": "replicas: 1",
        "service.yaml": "port: 80",
    }
    new_rendered = {
        "deployment.yaml": "replicas: 3",
        "service.yaml": "port: 80",
    }

    diff = ChartDiff(old_rendered, new_rendered)
    summary = diff.summary()

    assert "deployment.yaml" in summary["modified"]
    assert summary["modified"] == 1
    assert summary["unchanged"] == 1


def test_diff_summary():
    """Test diff summary generation."""
    old_rendered = {
        "deployment.yaml": "old",
        "service.yaml": "same",
        "configmap.yaml": "to-remove",
    }
    new_rendered = {
        "deployment.yaml": "new",
        "service.yaml": "same",
        "ingress.yaml": "added",
    }

    diff = ChartDiff(old_rendered, new_rendered)
    summary = diff.summary()

    assert summary["total_templates"] == 4
    assert summary["changed"] == 3
    assert summary["unchanged"] == 1
    assert "ingress.yaml" in summary["added"]
    assert "configmap.yaml" in summary["removed"]
    assert "deployment.yaml" in summary["modified"]


def test_format_diff_output():
    """Test diff output formatting."""
    results = [
        DiffResult("deployment.yaml", ["- old", "+ new"], True),
        DiffResult("service.yaml", [], False),
    ]

    output = format_diff_output(results, show_unchanged=False)
    assert "deployment.yaml" in output
    assert "service.yaml" not in output

    output_all = format_diff_output(results, show_unchanged=True)
    assert "deployment.yaml" in output_all
    assert "service.yaml" in output_all


def test_diff_context_lines():
    """Test diff with different context line counts."""
    old_rendered = {
        "test.yaml": "line1\nline2\nline3\nline4\nline5\n",
    }
    new_rendered = {
        "test.yaml": "line1\nline2\nCHANGED\nline4\nline5\n",
    }

    diff = ChartDiff(old_rendered, new_rendered)

    # Test with 1 context line
    results = diff.diff(context_lines=1)
    assert results[0].has_changes

    # Test with 3 context lines
    results = diff.diff(context_lines=3)
    assert results[0].has_changes


def test_diff_rendered_convenience():
    """Test diff_rendered convenience function."""
    old = {"deployment.yaml": "old"}
    new = {"deployment.yaml": "new"}

    diff = diff_rendered(old, new, "test context")
    assert diff.context == "test context"
    results = diff.diff()
    assert len(results) == 1
    assert results[0].has_changes
