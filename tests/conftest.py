# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2017, 2018, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Pytest configuration for REANA."""

from __future__ import absolute_import, print_function

import pytest
from click.testing import CliRunner


@pytest.fixture(autouse=True)
def plain_output_environment(monkeypatch):
    """Keep reana-dev output independent of the CI and NO_COLOR settings.

    Tests that check timestamps or colour enable them explicitly.
    """
    from reana.reana_dev import utils

    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("NO_COLOR", raising=False)
    saved = utils.timestamps_enabled()
    utils.set_timestamps(False)
    yield
    utils.set_timestamps(saved)


@pytest.fixture()
def streams_runner():
    """Return a factory of Click runners that keep standard error apart."""

    def make(**kwargs):
        try:
            return CliRunner(mix_stderr=False, **kwargs)
        except TypeError:
            # Click 8.2 and later always keep standard error apart.
            return CliRunner(**kwargs)

    return make
