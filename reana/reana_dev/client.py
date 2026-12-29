# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2020, 2022, 2023, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""`reana-dev`'s command line client commands."""

import importlib.metadata
import os
from pathlib import Path
import shutil
import sys
import sysconfig

import click

from reana.config import CLIENT_FLAVOUR_EXECUTABLES, REPO_LIST_CLIENT
from reana.reana_dev.utils import (
    display_error,
    display_warning,
    get_srcdir,
    run_command,
)


@click.group()
def client_commands():
    """Client commands group."""


def get_scripts_dir():
    """Return the scripts directory of the environment running ``reana-dev``."""
    if sys.prefix == sys.base_prefix:
        display_error(
            "`reana-dev` is not running inside a virtual environment. "
            "Please activate the `reana` virtual environment first."
        )
        sys.exit(1)
    return Path(sysconfig.get_path("scripts"))


def is_component_go_package(component):
    """Return whether the component is a Go package."""
    return os.path.exists(os.path.join(get_srcdir(component), "go.mod"))


def _ensure_client_components_checked_out():
    """Exit if an expected client component is not checked out."""
    for component in REPO_LIST_CLIENT:
        srcdir = get_srcdir(component)
        if not os.path.isdir(srcdir):
            display_error(
                f"Expected client component '{component}' is not "
                f"checked out at {srcdir}."
            )
            sys.exit(1)


def get_missing_go_build_tools():
    """Return unavailable executables required to build the Go client."""
    return [tool for tool in ("go", "make") if not shutil.which(tool)]


def _get_python_client_components():
    """Return checked-out client components containing Python packages."""
    components = []
    for component in REPO_LIST_CLIENT:
        srcdir = get_srcdir(component)
        if os.path.exists(os.path.join(srcdir, "setup.py")) or os.path.exists(
            os.path.join(srcdir, "pyproject.toml")
        ):
            components.append(component)
    return components


FORMER_CLIENT_PACKAGES = ["reana-db"]
"""Python packages that former versions of ``client-install`` also installed."""


def _get_installed_former_client_packages():
    """Return the former client packages that are still installed."""
    installed = []
    for package in FORMER_CLIENT_PACKAGES:
        try:
            importlib.metadata.distribution(package)
        except importlib.metadata.PackageNotFoundError:
            continue
        installed.append(package)
    return installed


def _install_go_clients(scripts_dir):
    """Install checked-out Go clients into the current scripts directory."""
    for component in REPO_LIST_CLIENT:
        if is_component_go_package(component):
            missing_tools = get_missing_go_build_tools()
            if missing_tools:
                display_warning(
                    "Skipping Go client installation because these "
                    f"build tools were not found: {', '.join(missing_tools)}. "
                    "Install them and rerun `reana-dev client-install`."
                )
                return
            executable = scripts_dir / CLIENT_FLAVOUR_EXECUTABLES["go"]
            run_command(
                ["make", "install", f"BINDIR={scripts_dir}"],
                component,
            )
            run_command([str(executable), "version"], component)


@client_commands.command(name="client-install")
def client_install():  # noqa: D301
    """Install latest REANA command line clients and their dependencies.

    Python components are installed in a single pip invocation so that
    pip can resolve version constraints from all local source
    directories together, avoiding conflicts when local branches
    have different dependency pins than published PyPI versions. The Go
    client is built into the current virtual environment's scripts directory
    when Go and make are available; otherwise its installation is skipped
    with a warning.
    """
    scripts_dir = get_scripts_dir()
    _ensure_client_components_checked_out()

    paths = [get_srcdir(component) for component in _get_python_client_components()]
    if paths:
        run_command(
            [sys.executable, "-m", "pip", "install", "--upgrade", *paths],
            "reana",
        )
    run_command([sys.executable, "-m", "pip", "check"], "reana")
    _install_go_clients(scripts_dir)


@client_commands.command(name="client-uninstall")
def client_uninstall():  # noqa: D301
    """Uninstall REANA command line clients and their dependencies.

    Packages that former versions of ``client-install`` also installed, such as
    reana-db, are uninstalled too, so that the remaining packages stay
    consistent. Go client removal is skipped with a warning if make is
    unavailable.
    """
    scripts_dir = get_scripts_dir()
    _ensure_client_components_checked_out()

    python_packages = (
        _get_python_client_components() + _get_installed_former_client_packages()
    )
    if python_packages:
        run_command(
            [sys.executable, "-m", "pip", "uninstall", "-y", *python_packages],
            "reana",
        )
    run_command([sys.executable, "-m", "pip", "check"], "reana")

    for component in REPO_LIST_CLIENT:
        if is_component_go_package(component):
            if not shutil.which("make"):
                display_warning(
                    "Skipping Go client removal because `make` was "
                    "not found. Any installed Go client binary remains. "
                    "Install make and rerun `reana-dev client-uninstall`."
                )
                return
            run_command(
                ["make", "uninstall", f"BINDIR={scripts_dir}"],
                component,
            )


@client_commands.command(name="client-setup-environment")
@click.option("--server-hostname", help="Set customised REANA Server hostname.")
@click.option(
    "--no-tls-verify",
    is_flag=True,
    help="Print a login command for a self-signed development server.",
)
def client_setup_environment(server_hostname, no_tls_verify):
    """Display a login command for the user; do not evaluate this output."""
    import shlex

    command = [
        "reana-client",
        "login",
        "--server",
        server_hostname or "https://localhost:30443",
    ]
    if no_tls_verify:
        command.append("--no-tls-verify")
    click.echo(shlex.join(command))


client_commands_list = list(client_commands.commands.values())
