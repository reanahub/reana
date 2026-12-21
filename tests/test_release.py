# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Tests for release commands."""

import shlex
import sys

import pytest
from click.testing import CliRunner

from reana.reana_dev import release
from reana.reana_dev.cli import reana_dev


def test_pypi_release_commands():
    """Build, check and upload both distributions with the active environment."""
    python = shlex.quote(sys.executable)

    # Without --sdist or --wheel, build creates both distributions.
    assert release._pypi_release_commands() == [
        "rm -rf dist",
        f"{python} -m build",
        f"{python} -m twine check --strict ./dist/*",
        f"{python} -m twine upload ./dist/*",
    ]


def test_pypi_release_requires_release_tools(monkeypatch):
    """Fail before release work when the active environment lacks tools."""
    monkeypatch.setattr(
        release.importlib.util,
        "find_spec",
        lambda module: None if module == "twine" else object(),
    )

    with pytest.raises(release.click.ClickException, match="twine") as error:
        release._ensure_pypi_release_tools()

    assert "pip install --editable" in str(error.value)
    assert "<reana-source-directory>[release]" in str(error.value)


def test_pypi_release_checks_tools_before_cleaning(monkeypatch):
    """Do not clean release trees when the active environment lacks tooling."""
    cleaned = []

    def reject_missing_tools():
        raise release.click.ClickException("missing release tools")

    monkeypatch.setattr(release, "_ensure_pypi_release_tools", reject_missing_tools)
    monkeypatch.setattr(release, "select_components", lambda component: ["reana"])
    monkeypatch.setattr(
        release, "is_component_releasable", lambda *args, **kwargs: True
    )
    monkeypatch.setattr(
        release.git_clean,
        "callback",
        lambda **kwargs: cleaned.append(kwargs),
    )
    monkeypatch.setattr(release, "_pypi_release_commands", lambda: [])
    monkeypatch.setattr(release, "fetch_latest_pypi_version", lambda component: "1")
    monkeypatch.setattr(
        release,
        "get_current_component_version_from_source_files",
        lambda component: "1",
    )

    result = CliRunner().invoke(reana_dev, ["release-pypi", "-c", "reana"])

    assert result.exit_code != 0
    assert "missing release tools" in result.output
    assert cleaned == []


@pytest.mark.parametrize("options, dry_run", [([], False), (["--dry-run"], True)])
def test_release_docker_copy_preserves_digests(monkeypatch, options, dry_run):
    """Copy the source manifest as it is and push only to the destination."""
    commands = []
    monkeypatch.setattr(release, "select_components", lambda *args: ["reana-ui"])
    monkeypatch.setattr(release, "is_component_dockerised", lambda component: True)
    monkeypatch.setattr(
        release, "is_component_releasable", lambda *args, **kwargs: True
    )
    monkeypatch.setattr(release, "get_docker_tag", lambda component: "1.0.0")
    monkeypatch.setattr(
        release,
        "run_command",
        lambda cmd, *args, **kwargs: commands.append((cmd, kwargs.get("dry_run"))),
    )

    def report_missing_destination(cmd, **kwargs):
        raise release.subprocess.CalledProcessError(1, cmd)

    monkeypatch.setattr(release.subprocess, "check_output", report_missing_destination)

    result = CliRunner().invoke(
        reana_dev, ["release-docker-copy", "-c", "reana-ui", *options]
    )

    assert result.exit_code == 0, result.output
    command = [
        "docker",
        "buildx",
        "imagetools",
        "create",
        "--prefer-index=false",
        "-t",
        "registry.cern.ch/reanahub/reana-ui:1.0.0",
        "docker.io/reanahub/reana-ui:1.0.0",
    ]
    assert commands[-1] == (command, dry_run)
