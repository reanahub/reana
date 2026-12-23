# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2020, 2021, 2022, 2023, 2024, 2025, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""`reana-dev`'s run commands."""

import os
import re
import functools
import shlex
import shutil
import subprocess
import sys
import time
from typing import List
from urllib.parse import urlsplit, urlunsplit

import yaml

import click

from reana.config import (
    CLIENT_FLAVOUR_DEFAULT,
    CLIENT_FLAVOUR_EXECUTABLES,
    COMPUTE_BACKEND_LIST_ALL,
    EXAMPLE_LOG_MESSAGES,
    EXAMPLE_NON_STANDARD_REANA_YAML_FILENAME,
    EXAMPLE_OUTPUT_FILENAMES,
    TIMECHECK,
    TIMEOUT,
    WORKFLOW_ENGINE_LIST_ALL,
)
from reana.reana_dev.client import get_missing_go_build_tools
from reana.reana_dev.utils import (
    display_command,
    display_error,
    display_heading,
    display_message,
    display_success,
    display_warning,
    get_srcdir,
    print_colima_start_help,
    reana_dev_command,
    run_command,
    select_components,
    validate_mode_option,
)


def is_cluster_created(kubernetes="kind"):
    """Return True/False based on whether there is a cluster created already.

    :param kubernetes: What Kubernetes cluster to use? (kind, colima/k3s) [default=kind]
    :return: True/False
    """
    if kubernetes == "colima/k3s":
        cmd = "colima status --json"
        try:
            output = run_command(cmd, "reana", return_output=True, exit_on_error=False)
        except subprocess.CalledProcessError:
            display_error("Colima does not seem to be running.")
            print_colima_start_help()
            sys.exit(1)
        if '"kubernetes":false' in output:
            display_error("Colima is running without '--kubernetes' option.")
            print_colima_start_help()
            sys.exit(1)
        elif '"kubernetes":true' in output:
            return True
    elif kubernetes == "kind":
        cmd = "kind get clusters"
        output = run_command(cmd, "reana", return_output=True)
        if "kind" in output:
            return True
    else:
        display_error(
            f"Unsupported --kubernetes option value '{kubernetes}'. Must be 'kind' [default] or 'colima/k3s'."
        )
        sys.exit(1)
    return False


def construct_workflow_name(example, workflow_engine, compute_backend):
    """Construct suitable workflow name for given REANA example.

    :param example: REANA example (e.g. reana-demo-root6-roofit)
    :param workflow_engine: workflow engine to use (cwl, serial, yadage, snakemake)
    :param compute_backend: compute backend to use (kubernetes, htcondorcern, slurmcern)
    :type example: str
    :type workflow_engine: str
    :type compute_backend: str
    """
    output = "{0}-{1}-{2}".format(
        example.replace("reana-demo-", ""), workflow_engine, compute_backend
    )
    return output


def get_expected_log_messages_for_example(example):
    """Return expected log messages for given example.

    :param example: name of the component
    :return: Tuple with output log messages(s)
    """
    try:
        output = EXAMPLE_LOG_MESSAGES[example]
    except KeyError:
        output = EXAMPLE_LOG_MESSAGES["*"]
    return output


def get_expected_output_filenames_for_example(example):
    """Return expected output file names for given example.

    :param example: name of the component
    :return: Tuple with output file name(s)
    """
    try:
        output = EXAMPLE_OUTPUT_FILENAMES[example]
    except KeyError:
        output = EXAMPLE_OUTPUT_FILENAMES["*"]
    return output


def select_workflow_engines(workflow_engines):
    """Return known workflow engine names that REANA supports.

    :param workflow_engines: A list of workflow engine names such as 'cwl'.
    :type components: list

    :return: Unique workflow engine names.
    :rtype: list

    """
    output = set([])
    for workflow_engine in workflow_engines:
        if workflow_engine in WORKFLOW_ENGINE_LIST_ALL:
            output.add(workflow_engine)
        else:
            display_warning(
                "Ignoring unknown workflow engine {0}.".format(workflow_engine)
            )
    return list(output)


def select_compute_backends(compute_backends, client_executable):
    """Return known compute backends names that REANA supports.

    :param workflow_engines: A list of compute backends names such as 'slurmcern'.
    :type components: list

    :return: Unique compute backend names.
    :rtype: list

    """

    def _has_cern_secrets():
        """Check whether the test user has the correct CERN secrets?."""
        output = subprocess.check_output([client_executable, "secrets-list"]).decode(
            "UTF-8"
        )
        required_cern_secrets = [
            "CERN_KEYTAB",
            "CERN_USER",
        ]
        return all(sec in output for sec in required_cern_secrets)

    output = set([])
    has_selected_cern_compute_backend = False
    for compute_backend in compute_backends:
        if compute_backend in COMPUTE_BACKEND_LIST_ALL:
            if "cern" in compute_backend:
                has_selected_cern_compute_backend = True
            output.add(compute_backend)
        elif compute_backend.upper() == "ALL":
            output = COMPUTE_BACKEND_LIST_ALL
            has_selected_cern_compute_backend = True
            break
        else:
            display_warning(
                "Ignoring unknown compute backend {0}.".format(compute_backend)
            )

    if has_selected_cern_compute_backend and not _has_cern_secrets():
        display_error(
            "You are trying to use a CERN compute backend but you don't have "
            "the correct secrets setup.\nPlease follow "
            "http://docs.reana.io/advanced-usage/access-control/kerberos/#uploading-secrets."
        )
        sys.exit(1)
    return list(output)


def get_example_reana_yaml_file_path(example, workflow_engine, compute_backend):
    """Get absolute path to ``reana.yaml`` file for the specified example, workflow engine and compute backend.

    :param example: Example where find the ``reana.yaml`` file (one of ``reana.config.REPO_LIST_DEMO``).
    :param workflow_engine: Workflow engine used by the example (one of ``reana.config.WORKFLOW_ENGINE_LIST_ALL``).
    :param components: Compute backend used by the example (one of ``reana.config.COMPUTE_BACKEND_LIST_ALL``).
    :return: Absolute path to ``reana.yaml`` that fulfills the specified characteristics. Empty string otherwise.
    :type example: str
    :type workflow_engine: str
    :type compute_backend: str
    :rtype: str

    """
    reana_yaml_filename = (
        EXAMPLE_NON_STANDARD_REANA_YAML_FILENAME.get(example, {})
        .get(workflow_engine, {})
        .get(compute_backend, {})
    )
    if not reana_yaml_filename:
        reana_yaml_filename = "reana{workflow_engine}{compute_backend}.yaml".format(
            workflow_engine=(
                "" if workflow_engine == "serial" else "-{}".format(workflow_engine)
            ),
            compute_backend=(
                "" if compute_backend == "kubernetes" else "-{}".format(compute_backend)
            ),
        )
    reana_yaml_filename_path = get_srcdir(example) + os.sep + reana_yaml_filename
    try:
        # check whether example contains recipe for given engine
        subprocess.check_output(
            [
                "grep",
                "-q",
                "type: {}".format(workflow_engine),
                reana_yaml_filename_path,
            ],
            stderr=subprocess.DEVNULL,
        )
        return reana_yaml_filename_path
    except subprocess.CalledProcessError:
        return ""


@click.group()
def run_commands():
    """Run commands group."""


def client_option(func):
    """Add a command line client flavour option to a command."""
    return click.option(
        "--client",
        "client_flavour",
        type=click.Choice(list(CLIENT_FLAVOUR_EXECUTABLES)),
        default=CLIENT_FLAVOUR_DEFAULT,
        show_default=True,
        help="Which command line client to drive?",
    )(func)


def validate_ci_client(client_flavour):
    """Check build prerequisites for the client selected for CI."""
    if client_flavour == "go":
        missing_tools = get_missing_go_build_tools()
        if missing_tools:
            display_error(
                "Cannot run CI with the Go client because these "
                f"build tools were not found: {', '.join(missing_tools)}. "
                "Install them and rerun `reana-dev run-ci --client go`."
            )
            sys.exit(1)


def _format_duration(started):
    """Return the time elapsed since ``started`` as, for example, ``1h 02m 03s``."""
    seconds = int(time.monotonic() - started)
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    if hours:
        return f"{hours}h {minutes:02d}m {seconds:02d}s"
    if minutes:
        return f"{minutes}m {seconds:02d}s"
    return f"{seconds}s"


def _report_duration(name):
    """Report how long a command took when it ends, also when it fails."""

    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            started = time.monotonic()
            outcome = "failed"
            try:
                result = fn(*args, **kwargs)
                outcome = "finished"
                return result
            except SystemExit as err:
                if err.code in (None, 0):
                    outcome = "finished"
                raise
            except (KeyboardInterrupt, click.Abort):
                outcome = "interrupted"
                raise
            finally:
                elapsed = _format_duration(started)
                if outcome == "finished":
                    display_success(f"{name} finished in {elapsed}.")
                else:
                    display_error(f"{name} {outcome} after {elapsed}.")

        return wrapper

    return decorator


@click.option(
    "--build-arg",
    "-b",
    multiple=True,
    help="Any build arguments? (e.g. `-b COMPUTE_BACKENDS=kubernetes,htcondorcern,slurmcern`)",
)
@click.option(
    "--mode",
    default="latest",
    callback=validate_mode_option,
    help="In which mode to run REANA cluster? (releasehelm,releasepypi,latest,debug) [default=latest]",
)
@click.option(
    "--exclude-components",
    default="",
    help="Which components to exclude from build? [c1,c2,c3]",
)
@click.option(
    "-m",
    "--mount",
    "mounts",
    multiple=True,
    help="Which local directories to mount in the cluster nodes? [local_path:cluster_node_path]",
)
@click.option(
    "-j",
    "--job-mounts",
    multiple=True,
    help="Which directories from the Kubernetes nodes to mount inside the job pods? "
    "cluster_node_path:job_pod_mountpath, e.g /var/reana/mydata:/mydata",
)
@click.option(
    "--hostport",
    default=30443,
    type=int,
    help="Port number to use for cluster creation. Defaults to 30443.",
)
@click.option("--no-cache", is_flag=True, help="Do not use Docker image layer cache.")
@click.option(
    "--component",
    "-c",
    multiple=True,
    default=["DEMO"],
    help="Which examples to run? [default=DEMO]",
)
@click.option(
    "--admin-email",
    required=True,
    help="Admin user email address",
)
@click.option(
    "--admin-password",
    required=True,
    help="Admin user password",
)
@click.option(
    "--workflow-engine",
    "-w",
    multiple=True,
    default=WORKFLOW_ENGINE_LIST_ALL,
    help="Which workflow engine to run? [default={}]".format(
        ",".join(WORKFLOW_ENGINE_LIST_ALL)
    ),
)
@click.option(
    "--disable-default-cni",
    is_flag=True,
    help="Disable default CNI and use e.g. Calico.",
)
@click.option(
    "--parallel",
    default=1,
    type=click.IntRange(min=1),
    help="Number of docker images to build in parallel.",
)
@click.option(
    "--namespace", "-n", default="default", help="Kubernetes namespace [default]"
)
@click.option(
    "--kubernetes",
    "-k",
    default="kind",
    help="What Kubernetes cluster to use? (kind, colima/k3s). [default=kind]",
)
@client_option
@run_commands.command(name="run-ci")
@_report_duration("run-ci")
def run_ci(
    build_arg,
    mode,
    exclude_components,
    mounts,
    job_mounts,
    hostport,
    no_cache,
    component,
    admin_email,
    admin_password,
    workflow_engine,
    disable_default_cni,
    parallel,
    namespace,
    kubernetes,
    client_flavour,
):  # noqa: D301
    """Run CI build.

    Builds and installs REANA and runs a demo example.

    Selecting the Go client requires Go and make to rebuild it from source.

    \b
    Basically it runs the following sequence of commands:
       $ reana-dev client-install
       $ reana-dev cluster-undeploy
       $ reana-dev cluster-build
       $ reana-dev cluster-deploy
       $ reana-dev run-example --client CLIENT --server https://localhost:30443 --no-tls-verify

    in the appropriate order and with the appropriate mounting or debugging
    arguments.

    \b
    Example:
       $ reana-dev run-ci -m /var/reana:/var/reana
                          -m /usr/share/local/mydata:/mydata
                          -j /mydata:/mydata
                          -c r-d-helloworld
                          --exclude-components=r-ui,r-a-krb5,r-a-rucio,r-a-vomsproxy
                          --mode debug
                          --hostport 30443
                          --namespace myreana
                          --admin-email john.doe@example.org
                          --admin-password mysecretpassword
    """
    validate_ci_client(client_flavour)
    # parse arguments
    components = select_components(component)
    # create cluster if needed
    if not is_cluster_created(kubernetes):
        cmd = reana_dev_command(
            f"cluster-create --kubernetes {kubernetes} --mode {mode} --extra-ports {hostport}"
        )
        for mount in mounts:
            cmd += " -m {}".format(mount)
        if disable_default_cni:
            cmd += " --disable-default-cni"
        run_command(cmd, "reana")
    # prefetch and load images for selected demo examples
    if mode in ("releasepypi", "latest", "debug"):
        for component in components:
            for cmd in [
                reana_dev_command("docker-pull -c {}".format(component)),
            ]:
                run_command(cmd, "reana")
            if kubernetes == "kind":
                for cmd in [
                    reana_dev_command("kind-load-docker-image -c {}".format(component)),
                ]:
                    run_command(cmd, "reana")
    # undeploy cluster and install latest client
    for cmd in [
        reana_dev_command(f"cluster-undeploy --kubernetes {kubernetes}"),
        reana_dev_command("client-install"),
    ]:
        run_command(cmd, "reana")
    # build cluster
    if mode in ("releasepypi", "latest", "debug"):
        cmd = reana_dev_command(
            f"cluster-build --kubernetes {kubernetes} --mode {mode}"
        )
        if exclude_components:
            cmd += " --exclude-components {}".format(exclude_components)
        for arg in build_arg:
            cmd += " -b {0}".format(arg)
        if no_cache:
            cmd += " --no-cache"
        cmd += f" --parallel {parallel}"
        run_command(cmd, "reana")
    # deploy cluster
    cmd = reana_dev_command(
        f"cluster-deploy --kubernetes {kubernetes} --mode {mode}"
        f" --namespace {namespace}"
        f" --admin-email {admin_email} --admin-password {admin_password}"
    )
    if exclude_components:
        cmd += " --exclude-components {}".format(exclude_components)
    for job_mount in job_mounts:
        cmd += " -j {}".format(job_mount)
    run_command(
        cmd,
        "reana",
        display_cmd=cmd.replace(
            f"--admin-password {admin_password}", "--admin-password ***"
        ),
    )
    # run demo examples
    display_heading(
        f"Deployment ready. If a browser window opens asking you to "
        f"authenticate, please log in as {admin_email}.",
        component="reana",
    )
    cmd = reana_dev_command(
        f"run-example --client {client_flavour} "
        f"--server https://localhost:{hostport} --no-tls-verify"
    )
    for component in components:
        cmd += " -c {}".format(component)
    for a_workflow_engine in workflow_engine:
        cmd += " -w {}".format(a_workflow_engine)
    run_command(cmd, "reana")


def _normalise_client_server_url(url):
    """Compare destinations using the clients' default scheme and spelling."""
    parsed = urlsplit(url if "://" in url else f"https://{url}")
    return urlunsplit(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            parsed.path.rstrip("/"),
            parsed.query,
            parsed.fragment,
        )
    )


def _client_probe_output(probe):
    """Combine the client's normal output and error diagnostic."""
    return "\n".join(
        stream.strip() for stream in (probe.stdout, probe.stderr) if stream.strip()
    )


def _client_probe_server(probe):
    """Read the selected server from ping output, without opening its store."""
    output = _client_probe_output(probe)
    match = re.search(r"^REANA server: (\S+)", output, re.MULTILINE)
    if not match:
        match = re.search(
            r"(https?://\S+) \(from (?:saved login|environment|login option)\)", output
        )
    return _normalise_client_server_url(match[1]) if match else None


def ensure_client_login(client_executable, server=None, no_tls_verify=False):
    """Probe saved credentials before login, respecting an explicit destination.

    The client owns connection settings. Read its diagnostics, never its store.
    An explicit bypass is forwarded to login; it is never inferred from a host.
    """

    def ping():
        return subprocess.run(
            [client_executable, "ping"], capture_output=True, text=True
        )

    probe = ping()
    selected = _client_probe_server(probe)
    target = _normalise_client_server_url(server) if server else selected
    if probe.returncode == 0 and selected and (not target or selected == target):
        return
    server_url = target or "https://localhost:30443"
    token_is_set = bool(os.environ.get("REANA_ACCESS_TOKEN"))
    rerun_args = [os.path.basename(sys.argv[0]), *sys.argv[1:], "--server", server_url]
    if no_tls_verify and "--no-tls-verify" not in rerun_args:
        rerun_args.append("--no-tls-verify")
    rerun_command = shlex.join(rerun_args)
    if token_is_set:
        rerun_command = f"env -u REANA_ACCESS_TOKEN {rerun_command}"
    login_args = [client_executable, "login", "--server", server_url]
    if no_tls_verify:
        login_args.append("--no-tls-verify")
    resume_hint = (
        f"To resume without rebuilding, run:\n"
        f"  $ {shlex.join(login_args)}\n"
        f"  $ {rerun_command}\n"
        "Add `--headless` to the login on machines without a browser."
    )

    if not target and not no_tls_verify:
        resume_hint += (
            "\nIf this local development cluster uses a self-signed certificate, "
            "add `--no-tls-verify` to the login command."
        )

    def abort(message, probe_result=None):
        # Keep the client diagnostic next to the error it explains.
        if probe_result is not None:
            click.echo(_client_probe_output(probe_result), err=True)
        display_error(f"{message}\n{resume_hint}")
        sys.exit(1)

    output = _client_probe_output(probe)
    if not target and "No REANA server is configured" not in output:
        abort(
            "Could not determine the selected server. Resolve the client diagnostic before continuing.",
            probe,
        )
    if "no longer client inputs" in output:
        abort(
            "Remove the retired client environment variables before continuing.", probe
        )
    # Retrying authentication cannot repair a network failure. An explicit TLS
    # choice can repair a certificate failure, so allow that login attempt.
    if (
        selected == server_url
        and "Could not connect to" in output
        and not (no_tls_verify and "TLS certificate" in output)
    ):
        abort("Resolve the connection problem before logging in again.", probe)
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        abort(
            f"Client is not authenticated against {server_url} and no "
            "interactive terminal is available to start a login.",
            probe,
        )
    if token_is_set:
        display_warning(
            "REANA_ACCESS_TOKEN is set and overrides login credentials, "
            f"but it did not authenticate against {server_url}:\n{output}\n"
            "Note that the failure may also have another cause, such as "
            "the server being unavailable."
        )
        if not click.confirm(
            "Drop REANA_ACCESS_TOKEN for this run and use login credentials "
            "instead? (Your shell environment is not affected.)",
            default=True,
        ):
            abort("Keeping REANA_ACCESS_TOKEN as requested.")
        os.environ.pop("REANA_ACCESS_TOKEN")
    display_message(
        f"Starting `{client_executable} login`; please authenticate.", component="reana"
    )
    login = subprocess.run(login_args)
    if login.returncode != 0:
        abort("Login did not succeed.")
    confirmation = ping()
    if confirmation.returncode != 0 or _client_probe_server(confirmation) != server_url:
        abort(
            f"Login did not establish a working connection to {server_url}; "
            "see the diagnostic above.",
            confirmation,
        )
    display_success(f"Logged in to {server_url}.")


@click.option(
    "--component",
    "-c",
    multiple=True,
    default=["DEMO"],
    help="Which examples to run? [default=DEMO]",
)
@click.option(
    "--workflow-engine",
    "-w",
    multiple=True,
    default=WORKFLOW_ENGINE_LIST_ALL,
    help="Which workflow engine to run? [default={}]".format(
        ",".join(WORKFLOW_ENGINE_LIST_ALL)
    ),
)
@click.option(
    "--compute-backend",
    "-b",
    multiple=True,
    default=["kubernetes"],
    help="Which compute backend to run? specify ALL if you want to select "
    "all compute backends ({}) [default=kubernetes]".format(
        ",".join(COMPUTE_BACKEND_LIST_ALL)
    ),
)
@click.option("--file", "-f", multiple=True, help="Expected output file?")
@click.option(
    "--timecheck",
    default=TIMECHECK,
    help="Checking frequency in seconds for results? [{0}]".format(TIMECHECK),
)
@click.option(
    "--timeout",
    default=TIMEOUT,
    help="Maximum timeout to wait for results? [{0}]".format(TIMEOUT),
)
@click.option(
    "--parameter",
    "-p",
    "parameters",
    multiple=True,
    help="Additional input parameters to override "
    "original ones from reana.yaml. "
    "E.g. -p myparam1=myval1 -p myparam2=myval2.",
)
@click.option(
    "-o",
    "--option",
    "options",
    multiple=True,
    help="Additional operational options for the workflow execution. "
    "E.g. CACHE=off.",
)
@click.option(
    "--submit-only", is_flag=True, help="Do not wait for workflows to finish."
)
@click.option(
    "--check-only", is_flag=True, help="Wait for previously submitted workflows."
)
@click.option(
    "--server", help="REANA server to use; otherwise reuse the saved selection."
)
@click.option(
    "--no-tls-verify",
    is_flag=True,
    help="Explicitly disable certificate verification when login is needed.",
)
@client_option
@run_commands.command(name="run-example")
def run_example(  # noqa: C901
    component,
    workflow_engine,
    compute_backend,
    file,
    timecheck,
    timeout,
    parameters,
    options,
    submit_only,
    check_only,
    client_flavour,
    server,
    no_tls_verify,
):  # noqa: D301
    """Run given REANA example with given workflow engine.

    \b
    Example:
       $ reana-dev run-example -c r-d-r-roofit

    \b
    :param component: The option ``component`` can be repeated. The value is
                      the repository name of the example. The special value `DEMO`
                      will run all examples.
                      [default=reana-demo-root6-roofit]
    :param workflow_engine: The option ``workflow_engine`` can be repeated. The
                            value is the workflow engine to use to run the
                            example. [default=cwl,serial,yadage,snakemake]
    :param compute_backend: The option ``compute_backend`` can be repeated. The
                            value is the compute backend to use to run the
                            example. [default=kubernetes,htcondorcern,slurmcern]
    :param file: The option ``file`` can be repeated. The value is the expected
                 output file the workflow should produce. [default=plot.png]
    :param timecheck: Checking frequency in seconds for results.
                      [default=5 (TIMECHECK)]
    :param timeout: Maximum timeout to wait for results.
                    [default=300 (TIMEOUT)]
    :param parameters: Additional input parameters to override original ones
                       from reana.yaml.
                       E.g. -p myparam1=myval1 -p myparam2=myval2.
    :param options: Additional operational options for the workflow execution.
                    E.g. CACHE=off.
    :param submit_only: Do not wait for workflows to finish.
    :param check_only: Wait for previously submitted workflows.

    :type component: str
    :type workflow_engine: list
    :type compute_backend: list
    :type file: list
    :type timecheck: int
    :type timeout: int
    :type parameters: list
    :type options: list
    :type submit_only: bool
    :type check_only: bool
    """
    if submit_only and check_only:
        display_error(
            "Options --submit-only and --check-only are mutually exclusive. "
            "Choose only one."
        )
        sys.exit(1)

    client_executable = CLIENT_FLAVOUR_EXECUTABLES[client_flavour]
    if not shutil.which(client_executable):
        installation_hint = "Please run `reana-dev client-install` first."
        if client_flavour == "go":
            installation_hint = (
                "Please ensure Go and make are available, then run "
                "`reana-dev client-install`."
            )
        display_error(
            f"Could not find '{client_executable}' executable. " f"{installation_hint}"
        )
        sys.exit(1)

    ensure_client_login(client_executable, server, no_tls_verify)

    components = sorted(select_components(component))
    workflow_engines = sorted(select_workflow_engines(workflow_engine))
    compute_backends = sorted(
        select_compute_backends(compute_backend, client_executable)
    )

    def _format_report(elements) -> str:
        return f": {', '.join(elements)}" if elements else ""

    def _get_test_matrix() -> str:
        return (
            "Test matrix:\n"
            f"  - {len(components)} demo example(s){_format_report(components)}\n"
            f"  - {len(workflow_engines)} workflow engine(s){_format_report(workflow_engines)}\n"
            f"  - {len(compute_backends)} compute backend(s){_format_report(compute_backends)}"
        )

    try:
        original_command = shlex.join([os.path.basename(sys.argv[0]), *sys.argv[1:]])
    except IndexError:
        original_command = ""
    display_command(f"{original_command}\n{_get_test_matrix()}", component="reana")

    run_statistics = {
        "queued": [],
        "pending": [],
        "failed": [],
        "passed": [],
        "running": [],
    }
    # Workflows that finished but did not pass their checks.
    failed_checks = set()

    for component in components:
        for workflow_engine in workflow_engines:
            for compute_backend in compute_backends:
                reana_yaml_file_path = get_example_reana_yaml_file_path(
                    component, workflow_engine, compute_backend
                )
                if not reana_yaml_file_path:
                    msg = "Skipping example {0} with workflow engine {1} and compute backend {2}.".format(
                        component, workflow_engine, compute_backend
                    )
                    display_message(msg, component)
                    continue
                workflow_name = construct_workflow_name(
                    component, workflow_engine, compute_backend
                )

                if not check_only:
                    create_workflow_cmd = f"{client_executable} create -f {reana_yaml_file_path} -n {workflow_name}"
                    run_command(create_workflow_cmd, component)

                    upload_inputs_cmd = f"{client_executable} upload -w {workflow_name}"
                    run_command(upload_inputs_cmd, component)

                    # run workflow
                    input_parameters = " ".join(
                        ["-p " + parameter for parameter in parameters]
                    )
                    operational_options = " ".join(
                        ["-o " + option for option in options]
                    )
                    run_workflow_cmd = f"{client_executable} start -w {workflow_name} {input_parameters} {operational_options}"
                    run_command(run_workflow_cmd, component)

                if not submit_only and not check_only:
                    # verify whether job finished within time limits
                    time_start = time.time()
                    while time.time() - time_start <= timeout:
                        time.sleep(timecheck)
                        cmd = f"{client_executable} status -w {workflow_name}"
                        status = run_command(cmd, component, return_output=True)
                        click.secho(status)
                        if (
                            "finished" in status
                            or "failed" in status
                            or "stopped" in status
                        ):
                            break

                # check only is here
                if not submit_only:
                    cmd = f"{client_executable} status -w {workflow_name}"
                    status = run_command(cmd, component, return_output=True)
                    click.secho(status)

                    if "pending" in status:
                        run_statistics["pending"].append(workflow_name)
                    elif "queued" in status:
                        run_statistics["queued"].append(workflow_name)
                    elif "running" in status:
                        run_statistics["running"].append(workflow_name)
                    elif "failed" in status:
                        run_statistics["failed"].append(workflow_name)
                    elif "finished" in status or "stopped" in status:
                        with open(reana_yaml_file_path) as f:
                            reana_yaml = yaml.safe_load(f)
                        if not reana_yaml.get("tests"):
                            passed = True
                            for log_message in get_expected_log_messages_for_example(
                                component
                            ):
                                cmd = f"{client_executable} logs -w {workflow_name} | grep '{log_message}' | wc -l"
                                cmd_output = run_command(
                                    cmd, component, return_output=True
                                )
                                click.secho(cmd_output)
                                if int(cmd_output) == 0:
                                    passed = False
                            if passed:
                                cmd = f"{client_executable} ls -w {workflow_name}"
                                listing = run_command(
                                    cmd, component, return_output=True
                                )
                                click.secho(listing)
                                expected_files = (
                                    file
                                    or get_expected_output_filenames_for_example(
                                        component
                                    )
                                )
                                for expected_file in expected_files:
                                    if expected_file not in listing:
                                        passed = False
                            if passed:
                                run_statistics["passed"].append(workflow_name)
                            else:
                                run_statistics["failed"].append(workflow_name)
                                failed_checks.add(workflow_name)
                        else:
                            # Rely on the exit status of `test`, which is not
                            # zero when a test fails, and show its report.
                            try:
                                run_command(
                                    f"{client_executable} test -w {workflow_name}",
                                    component,
                                    exit_on_error=False,
                                )
                                run_statistics["passed"].append(workflow_name)
                            except subprocess.CalledProcessError:
                                run_statistics["failed"].append(workflow_name)
                                failed_checks.add(workflow_name)
                    else:
                        run_statistics["failed"].append(workflow_name)

    if not submit_only:
        exit_status = 0

        any_running_left = any(
            [
                run_statistics["running"],
                run_statistics["pending"],
                run_statistics["queued"],
            ]
        )
        if any_running_left:
            exit_status = 1

        if run_statistics["failed"]:
            exit_status = 2

        # Like pytest, show only the outcomes that occurred.
        outcomes = ("passed", "failed", "running", "pending", "queued")
        verdict = ", ".join(
            f"{len(run_statistics[outcome])} {outcome}"
            for outcome in outcomes
            if run_statistics[outcome]
        )
        # Repeat the command, a section title now, over its results.
        display_heading(
            f"{original_command or 'Summary'}\n{_get_test_matrix()}\n\n"
            f"{verdict or '0 passed'}",
            component="reana",
        )
        for outcome in ("running", "pending", "queued"):
            for workflow_name in sorted(run_statistics[outcome]):
                display_warning(f"Workflow {workflow_name} is still {outcome}.")
        for workflow_name in sorted(run_statistics["failed"]):
            if workflow_name in failed_checks:
                message = f"Checks failed for workflow {workflow_name}."
            else:
                message = f"Workflow {workflow_name} failed."
            display_error(message)
        sys.exit(exit_status)


run_commands_list = list(run_commands.commands.values())
