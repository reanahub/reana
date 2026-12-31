# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Regression tests for the git merge command."""

from unittest.mock import patch

from reana.reana_dev.git import git_merge


@patch("reana.reana_dev.git.run_command")
def test_unknown_component_is_ignored_with_a_warning(mock_run, capsys):
    """An unknown -b component is skipped instead of failing with a traceback."""
    git_merge.callback(branch=(("nonsense", "1"),), base="master", push=False)

    mock_run.assert_not_called()
    assert capsys.readouterr().err == "Warning: Ignoring unknown component nonsense.\n"


def test_components_are_resolved_before_any_command_runs():
    """A later ``-b .`` refers to the starting directory, not the last repository."""
    calls = []
    resolved = {"r-server": ["reana-server"], ".": ["reana-ui"]}

    def select(components):
        calls.append(("select", components[0]))
        return resolved[components[0]]

    def run(cmd, component):
        calls.append(("run", component))

    with (
        patch("reana.reana_dev.git.select_components", side_effect=select),
        patch("reana.reana_dev.git.run_command", side_effect=run),
    ):
        git_merge.callback(
            branch=(("r-server", "10"), (".", "20")), base="master", push=False
        )

    expected = ["reana-server"] * 6 + ["reana-ui"] * 6
    assert calls[:2] == [("select", "r-server"), ("select", ".")]
    assert [component for _, component in calls[2:]] == expected
