# -*- coding: utf-8 -*-
#
# This file is part of REANA
# Copyright (C) 2024, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""REANA CLI cluster command tests."""

from __future__ import absolute_import, print_function

from io import StringIO

import pytest

from click.testing import CliRunner
from mock import patch, mock_open
from unittest.mock import call

helm_command = """cat <<EOF | helm install reana helm/reana -n default --create-namespace --wait -f -
components:
  reana_ui:
    enabled: false
debug:
  enabled: true

EOF"""


@pytest.mark.parametrize(
    "options, run_command_calls, run_command_side_effects, exit_code, open_calls, open_mock_read_value",
    [
        (
            [
                "--admin-email",
                "john.doe@reana.io",
                "--admin-password",
                "admin",
                "--values",
                "alternative-values-dev.yaml",
                "--mode",
                "debug",
                "--exclude-components",
                "reana-ui,reana-workflow-controller",
            ],
            [
                call("reana-dev python-install-eggs", "reana"),
                call("reana-dev git-submodule --update", "reana"),
                call("helm dep update helm/reana", "reana"),
                call(helm_command, "reana"),
                call(
                    "kubectl config set-context --current --namespace=default", "reana"
                ),
                call(
                    "/code/src/reana/scripts/create-admin-user.sh default reana john.doe@reana.io admin",
                    "reana",
                ),
            ],
            [None] * 6,
            0,
            [call("/code/src/reana/alternative-values-dev.yaml")],
            "",
        ),
        (
            [
                "--admin-email",
                "john.doe@reana.io",
                "--admin-password",
                "admin",
            ],
            [
                call("helm dep update helm/reana", "reana"),
                call(
                    "cat <<EOF | helm install reana helm/reana -n default --create-namespace --wait -f -\ncomponents:\n  reana_workflow_controller:\n    environment:\n      REANA_OPENSEARCH_ENABLED: true\ndebug:\n  enabled: true\n\nEOF",
                    "reana",
                ),
                call(
                    "kubectl config set-context --current --namespace=default", "reana"
                ),
                call(
                    "/code/src/reana/scripts/create-admin-user.sh default reana john.doe@reana.io admin",
                    "reana",
                ),
            ],
            [None] * 4,
            0,
            [call("/code/src/reana/helm/configurations/values-dev.yaml")],
            "debug:\n  enabled: true\ncomponents:\n  reana_workflow_controller:\n    environment:\n      REANA_OPENSEARCH_ENABLED: true\n",
        ),
        (
            [
                "--admin-email",
                "john.doe@reana.io",
                "--admin-password",
                "admin",
                "--mode",
                "releasehelm",
            ],
            [
                call("helm dep update helm/reana", "reana"),
                call(
                    "cat <<EOF | helm install reana helm/reana -n default --create-namespace --wait -f -\n\nEOF",
                    "reana",
                ),
                call(
                    "kubectl config set-context --current --namespace=default", "reana"
                ),
                call(
                    "/code/src/reana/scripts/create-admin-user.sh default reana john.doe@reana.io admin",
                    "reana",
                ),
            ],
            [None] * 4,
            0,
            [],
            "",
        ),
        (
            [
                "--admin-email",
                "john.doe@reana.io",
                "--admin-password",
                "admin",
            ],
            [
                call("helm dep update helm/reana", "reana"),
                call(
                    "cat <<EOF | helm install reana helm/reana -n default --create-namespace --wait -f -\n\nEOF",
                    "reana",
                ),
                call(
                    "kubectl config set-context --current --namespace=default", "reana"
                ),
                call(
                    "/code/src/reana/scripts/create-admin-user.sh default reana john.doe@reana.io admin",
                    "reana",
                ),
            ],
            [None, None, None, ValueError()],
            1,
            [call("/code/src/reana/helm/configurations/values-dev.yaml")],
            "",
        ),
    ],
)
@patch("reana.reana_dev.cluster.get_srcdir")
@patch("reana.reana_dev.cluster.run_command")
@patch("builtins.open", new_callable=mock_open)
def test_cluster_deploy(
    open_mock,
    run_command_mock,
    get_srcdir_mock,
    options,
    run_command_calls,
    run_command_side_effects,
    exit_code,
    open_calls,
    open_mock_read_value,
):
    """Test cluster-deploy command."""
    from reana.reana_dev.cluster import cluster_deploy

    run_command_count = len(run_command_calls)
    open_mock.return_value.read.return_value = open_mock_read_value

    run_command_mock.side_effect = run_command_side_effects
    get_srcdir_mock.return_value = "/code/src/reana"
    runner = CliRunner()
    result = runner.invoke(cluster_deploy, options)
    assert run_command_mock.call_count == run_command_count
    # Compare the commands; `display_cmd` is checked separately.
    assert [c.args for c in run_command_mock.call_args_list] == [
        c.args for c in run_command_calls
    ]
    assert result.exit_code == exit_code
    assert open_mock.call_count == len(open_calls)
    assert open_mock.call_args_list == open_calls


@patch("reana.reana_dev.cluster.get_srcdir")
@patch("reana.reana_dev.cluster.run_command")
@patch("builtins.open")
def test_cluster_deploy_with_multiple_values(
    open_mock,
    run_command_mock,
    get_srcdir_mock,
):
    """Test cluster-deploy command with multiple layered values files."""
    from reana.reana_dev.cluster import cluster_deploy

    open_mock.side_effect = [
        StringIO(
            "components:\n"
            "  reana_server:\n"
            "    environment:\n"
            "      REANA_RATELIMIT_SLOW: old\n"
        ),
        StringIO(
            "components:\n"
            "  reana_server:\n"
            "    environment:\n"
            "      REANA_RATELIMIT_SLOW: new\n"
            "  reana_ui:\n"
            "    enabled: false\n"
        ),
    ]
    get_srcdir_mock.return_value = "/code/src/reana"

    runner = CliRunner()
    result = runner.invoke(
        cluster_deploy,
        [
            "--admin-email",
            "john.doe@reana.io",
            "--admin-password",
            "admin",
            "--mode",
            "debug",
            "-f",
            "base.yaml",
            "-f",
            "override.yaml",
        ],
    )

    assert result.exit_code == 0
    assert (
        run_command_mock.call_args_list[3].args
        == call(
            "cat <<EOF | helm install reana helm/reana -n default --create-namespace --wait -f -\n"
            "components:\n"
            "  reana_server:\n"
            "    environment:\n"
            "      REANA_RATELIMIT_SLOW: new\n"
            "  reana_ui:\n"
            "    enabled: false\n"
            "debug:\n"
            "  enabled: true\n"
            "\n"
            "EOF",
            "reana",
        ).args
    )
    assert open_mock.call_args_list == [
        call("/code/src/reana/base.yaml"),
        call("/code/src/reana/override.yaml"),
    ]


@patch("reana.reana_dev.cluster.get_srcdir")
@patch("reana.reana_dev.cluster.run_command")
@patch("builtins.open", new_callable=mock_open)
def test_cluster_deploy_passes_helm_set_values_after_values_files(
    open_mock,
    run_command_mock,
    get_srcdir_mock,
):
    """Test repeatable Helm overrides used by external-issuer profiles."""
    from reana.reana_dev.cluster import cluster_deploy

    open_mock.side_effect = [
        StringIO("debug:\n  enabled: true\n"),
        StringIO("auth:\n  issuer: https://iam.local\n"),
    ]
    get_srcdir_mock.return_value = "/code/src/reana"

    runner = CliRunner()
    result = runner.invoke(
        cluster_deploy,
        [
            "--admin-email",
            "john.doe@reana.io",
            "--admin-password",
            "admin",
            "--mode",
            "debug",
            "-f",
            "helm/configurations/values-dev.yaml",
            "-f",
            "helm/configurations/values-escape.yaml",
            "--set",
            "auth.clientId=seeded-client",
            "--set",
            "auth.webClientId=seeded-client",
            "--set",
            "secrets.auth.REANA_AUTH_WEB_CLIENT_SECRET=secret;value",
        ],
    )

    assert result.exit_code == 0
    helm_install = run_command_mock.call_args_list[3].args[0]
    assert "-f - --set auth.clientId=seeded-client" in helm_install
    assert "--set auth.webClientId=seeded-client" in helm_install
    assert (
        "--set 'secrets.auth.REANA_AUTH_WEB_CLIENT_SECRET=secret;value'" in helm_install
    )
    assert (
        run_command_mock.call_args_list[3]
        .kwargs["display_cmd"]
        .endswith(
            " -f - --set 'auth.clientId=***' --set 'auth.webClientId=***'"
            " --set 'secrets.auth.REANA_AUTH_WEB_CLIENT_SECRET=***'"
        )
    )


@patch("reana.reana_dev.cluster.get_srcdir")
@patch("reana.reana_dev.cluster.run_command")
@patch("builtins.open", new_callable=mock_open)
def test_cluster_deploy_colima_prepares_var_reana(
    open_mock,
    run_command_mock,
    get_srcdir_mock,
):
    """Test cluster-deploy makes /var/reana group-writable on Colima."""
    from reana.reana_dev.cluster import cluster_deploy

    open_mock.return_value.read.return_value = ""
    get_srcdir_mock.return_value = "/code/src/reana"

    runner = CliRunner()
    result = runner.invoke(
        cluster_deploy,
        [
            "--admin-email",
            "john.doe@reana.io",
            "--admin-password",
            "admin",
            "--kubernetes",
            "colima/k3s",
        ],
    )

    assert result.exit_code == 0
    assert [c.args for c in run_command_mock.call_args_list[:2]] == [
        (
            "colima exec -- sh -c 'sudo mkdir -p /var/reana && sudo chmod g+rwx /var/reana'",
            "reana",
        ),
        ("helm dep update helm/reana", "reana"),
    ]


@patch("reana.reana_dev.cluster.run_command")
def test_cluster_deploy_rejects_unsupported_kubernetes(run_command_mock):
    """Test cluster-deploy exits on an unsupported Kubernetes flavour."""
    from reana.reana_dev.cluster import cluster_deploy

    runner = CliRunner()
    result = runner.invoke(
        cluster_deploy,
        [
            "--admin-email",
            "john.doe@reana.io",
            "--admin-password",
            "admin",
            "--mode",
            "releasehelm",
            "--kubernetes",
            "minikube",
        ],
    )

    assert result.exit_code == 1
    assert "Unsupported --kubernetes option value 'minikube'" in result.output
    run_command_mock.assert_not_called()


@pytest.mark.parametrize(
    "kubernetes, cleanup_command",
    [
        (
            "kind",
            "docker exec -i -t kind-control-plane sh -c '/bin/rm -rf /var/reana/*'",
        ),
        ("colima/k3s", "colima exec -- sh -c 'sudo /bin/rm -rf /var/reana/*'"),
    ],
)
@patch("reana.reana_dev.cluster.run_command")
def test_cluster_undeploy_waits_for_release_deletion_before_cleanup(
    run_command_mock, kubernetes, cleanup_command
):
    """Test cluster-undeploy waits for release resources before wiping data."""
    from reana.reana_dev.cluster import cluster_undeploy

    run_command_mock.side_effect = lambda cmd, component, return_output=False: (
        "reana\n" if cmd.startswith("helm ls") else ""
    )

    result = CliRunner().invoke(cluster_undeploy, ["--kubernetes", kubernetes])

    assert result.exit_code == 0
    commands = [c.args[0] for c in run_command_mock.call_args_list]
    uninstall_cmd = "helm uninstall reana -n default --cascade foreground --wait"
    assert commands.index(uninstall_cmd) < commands.index(cleanup_command)
    assert commands[-1] == cleanup_command


@patch("reana.reana_dev.cluster.run_command")
def test_cluster_undeploy_deletes_user_workloads(run_command_mock):
    """Test cluster-undeploy deletes user workloads in main and runtime namespaces."""
    from reana.reana_dev.cluster import cluster_undeploy

    responses = {
        "helm ls --short -n default": "reana\n",
        "helm get values reana -n default --all -o yaml": "namespace_runtime: reana-runtime\n",
        "kubectl api-resources -o name": "jobs.batch\ndaskclusters.kubernetes.dask.org\ndaskautoscalers.kubernetes.dask.org\nmiddlewares.traefik.io\n",
        'kubectl get job -n default -o jsonpath="{.items[*].metadata.name}"': "reana-run-batch-1 other-job",
        'kubectl get ingress -n default -o jsonpath="{.items[*].metadata.name}"': "reana-run-session-1 reana-ingress",
        'kubectl get daskclusters -n default -o jsonpath="{.items[*].metadata.name}"': "reana-run-dask-1",
        'kubectl get job -n reana-runtime -o jsonpath="{.items[*].metadata.name}"': "reana-run-job-2",
    }
    run_command_mock.side_effect = lambda cmd, *a, **kw: responses.get(cmd, "")

    result = CliRunner().invoke(cluster_undeploy, [])

    assert result.exit_code == 0
    cmds = [c.args[0] for c in run_command_mock.call_args_list]
    flags = "--cascade=foreground --wait=true --ignore-not-found"

    assert f"kubectl delete job -n default {flags} reana-run-batch-1" in cmds
    assert f"kubectl delete ingress -n default {flags} reana-run-session-1" in cmds
    assert f"kubectl delete daskclusters -n default {flags} reana-run-dask-1" in cmds
    assert f"kubectl delete job -n reana-runtime {flags} reana-run-job-2" in cmds
    assert (
        f"kubectl delete daskautoscalers -n default -l reana-run-dask-workflow-uuid {flags}"
        in cmds
    )
    assert (
        f"kubectl delete middlewares -n reana-runtime -l reana-run-dask-workflow-uuid {flags}"
        in cmds
    )
    assert not any("other-job" in c or "reana-ingress" in c for c in cmds)


@patch("reana.reana_dev.cluster.run_command")
def test_cluster_undeploy_skips_missing_crds(run_command_mock):
    """Test cluster-undeploy skips Dask/Traefik CRDs when not installed."""
    from reana.reana_dev.cluster import cluster_undeploy

    responses = {
        "helm ls --short -n default": "reana\n",
        "kubectl api-resources -o name": "jobs.batch\ningresses.networking.k8s.io\n",
    }
    run_command_mock.side_effect = lambda cmd, *a, **kw: responses.get(cmd, "")

    result = CliRunner().invoke(cluster_undeploy, [])

    assert result.exit_code == 0
    cmds = [c.args[0] for c in run_command_mock.call_args_list]
    assert not any("dask" in c and "delete dask" in c for c in cmds)
    assert not any("middlewares" in c for c in cmds)
    
    
@patch("builtins.open", new_callable=mock_open, read_data="")
@patch("reana.reana_dev.cluster.get_srcdir", return_value="/code/src/reana")
@patch("reana.reana_dev.cluster.run_command")
def test_cluster_deploy_hides_admin_password_and_helm_values(
    run_command_mock, get_srcdir_mock, open_mock
):
    """Show neither the admin password nor the Helm values in headings."""
    from reana.reana_dev.cluster import cluster_deploy

    result = CliRunner().invoke(
        cluster_deploy,
        ["--admin-email", "john.doe@reana.io", "--admin-password", "s3cr3t"],
    )
    assert result.exit_code == 0, result.output
    shown = {
        c.args[0]: c.kwargs.get("display_cmd") for c in run_command_mock.call_args_list
    }
    helm_install = next(cmd for cmd in shown if "helm install" in cmd)
    assert shown[helm_install] == (
        "helm install reana helm/reana -n default --create-namespace --wait -f -"
    )
    create_admin_user = next(cmd for cmd in shown if "create-admin-user" in cmd)
    assert create_admin_user.endswith(" s3cr3t")
    assert shown[create_admin_user].endswith(" john.doe@reana.io ***")
