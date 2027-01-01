# -*- coding: utf-8 -*-
#
# This file is part of REANA.
# Copyright (C) 2021, 2023, 2026, 2027 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Tests for reana-dev helm-* commands."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

HELM_CHART = Path(__file__).parent.parent / "helm" / "reana"
HELM_VALUES_DEV = (
    Path(__file__).parent.parent / "helm" / "configurations" / "values-dev.yaml"
)
PREFETCH_SCRIPT = Path(__file__).parent.parent / "scripts" / "prefetch-images.sh"
HELM_TEST_SECRETS = {
    "cache": {"user": "test", "password": "test"},
    "database": {"user": "test", "password": "test"},
    "message_broker": {"user": "test", "password": "test"},
    "reana": {"REANA_SECRET_KEY": "test"},
}
HELM_TEST_AUTH = {
    "issuer": "https://issuer.example.org",
    "bffEnabled": False,
}


def _render_helm_chart(tmp_path, values=None, namespace="default", check=True):
    """Render the REANA Helm chart with common test secrets."""
    values_file = tmp_path / "values.yaml"
    chart_values = {"auth": HELM_TEST_AUTH, "secrets": HELM_TEST_SECRETS}
    chart_values.update(values or {})
    values_file.write_text(yaml.safe_dump(chart_values))

    if not any((HELM_CHART / "charts").glob("*.tgz")):
        subprocess.run(
            ["helm", "dependency", "update", str(HELM_CHART)],
            capture_output=True,
            check=True,
        )

    return subprocess.run(
        [
            "helm",
            "template",
            "reana",
            str(HELM_CHART),
            "--namespace",
            namespace,
            "--kube-version",
            "1.30.0",
            "-f",
            str(values_file),
        ],
        capture_output=True,
        text=True,
        check=check,
    )


def _rendered_documents(rendered):
    """Return non-empty resources from Helm output."""
    return [document for document in yaml.safe_load_all(rendered.stdout) if document]


@pytest.mark.parametrize(
    "original,docker_images, expected",
    [
        (
            "docker.io/reanahub/reana-job-controller:0.8.0-alpha.3 \\\n"
            " docker.io/reanahub/reana-message-broker:0.8.0-alpha.1 \\",
            [
                "docker.io/reanahub/reana-job-controller:0.8.1",
                "docker.io/reanahub/reana-message-broker:0.8.0-alpha.1",
            ],
            "docker.io/reanahub/reana-job-controller:0.8.1 \\\n"
            " docker.io/reanahub/reana-message-broker:0.8.0-alpha.1 \\",
        ),
        (
            "image: docker.io/reanahub/reana-server:0.8.0-alpha.2\nenvironment:",
            ["docker.io/reanahub/reana-server:0.8.1"],
            "image: docker.io/reanahub/reana-server:0.8.1\nenvironment:",
        ),
        (
            "dask-kubernetes-operator:\n"
            "  image:\n"
            "    name: docker.io/reanahub/reana-dask-kubernetes-operator\n"
            "    tag: 0.95.0-alpha.2\n"
            "  serviceAccount:\n",
            ["reanahub/reana-dask-kubernetes-operator:0.95.0-alpha.4"],
            "dask-kubernetes-operator:\n"
            "  image:\n"
            "    name: docker.io/reanahub/reana-dask-kubernetes-operator\n"
            "    tag: 0.95.0-alpha.4\n"
            "  serviceAccount:\n",
        ),
        (
            "image:\n"
            "  name: docker.io/reanahub/reana-dask-kubernetes-operator\n"
            "  pullPolicy: IfNotPresent\n"
            "tag: 0.95.0-alpha.2\n",
            ["reanahub/reana-dask-kubernetes-operator:0.95.0-alpha.4"],
            "image:\n"
            "  name: docker.io/reanahub/reana-dask-kubernetes-operator\n"
            "  pullPolicy: IfNotPresent\n"
            "tag: 0.95.0-alpha.2\n",
        ),
        (
            "image:\n"
            "  name: docker.io/reanahub/reana-dask-kubernetes-operator\n"
            "tag: 0.95.0-alpha.2\n",
            ["reanahub/reana-dask-kubernetes-operator:0.95.0-alpha.4"],
            "image:\n"
            "  name: docker.io/reanahub/reana-dask-kubernetes-operator\n"
            "tag: 0.95.0-alpha.2\n",
        ),
    ],
)
def test_replace_docker_images(original, docker_images, expected):
    """
    Purpose of the test is to check if internal _replace_docker_images function
    properly replaces docker images (name + tag) followed by empty space or a new line
    """
    from reana.reana_dev.helm import _replace_docker_images

    assert _replace_docker_images(original, docker_images) == expected


@pytest.mark.parametrize(
    "name_line,tag_line,expected_tag_line",
    [
        (
            "name: docker.io/reanahub/reana-dask-kubernetes-operator ",
            "tag: 0.95.0-alpha.2",
            "tag: 0.95.0-alpha.4",
        ),
        (
            "name: docker.io/reanahub/reana-dask-kubernetes-operator  # ours",
            "tag: 0.95.0-alpha.2",
            "tag: 0.95.0-alpha.4",
        ),
        (
            "name: docker.io/reanahub/reana-dask-kubernetes-operator",
            "tag: 0.95.0-alpha.2 ",
            "tag: 0.95.0-alpha.4 ",
        ),
        (
            "name: docker.io/reanahub/reana-dask-kubernetes-operator",
            "tag: 0.95.0-alpha.2  # pinned",
            "tag: 0.95.0-alpha.4  # pinned",
        ),
        (
            "name: docker.io/reanahub/reana-dask-kubernetes-operator",
            'tag: "0.95.0-alpha.2"  # pinned',
            'tag: "0.95.0-alpha.4"  # pinned',
        ),
        (
            "name: docker.io/reanahub/reana-dask-kubernetes-operator",
            "tag: '0.95.0-alpha.2'",
            "tag: '0.95.0-alpha.4'",
        ),
        (
            'name: "docker.io/reanahub/reana-dask-kubernetes-operator"',
            "tag: 0.95.0-alpha.2",
            "tag: 0.95.0-alpha.4",
        ),
        (
            "name:  docker.io/reanahub/reana-dask-kubernetes-operator",
            "tag:  0.95.0-alpha.2",
            "tag:  0.95.0-alpha.4",
        ),
    ],
)
def test_replace_docker_images_split_tag_formatting(
    name_line, tag_line, expected_tag_line
):
    """Test that split image tags are bumped regardless of YAML formatting."""
    from reana.reana_dev.helm import _replace_docker_images

    original = f"image:\n  {name_line}\n  {tag_line}\n"
    expected = f"image:\n  {name_line}\n  {expected_tag_line}\n"

    assert (
        _replace_docker_images(
            original, ["reanahub/reana-dask-kubernetes-operator:0.95.0-alpha.4"]
        )
        == expected
    )


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_nginx_config_quoted_origins(tmp_path):
    """Quoted origins in a security header value must be escaped correctly in the rendered nginx config."""
    values_file = tmp_path / "values.yaml"
    values_file.write_text(
        yaml.dump(
            {
                "auth": HELM_TEST_AUTH,
                "components": {
                    "reana_ui": {
                        "nginx": {
                            "security_headers": {
                                "permissions_policy": 'geolocation=(self "https://example.org")'
                            }
                        }
                    }
                },
                "secrets": {
                    "cache": {"user": "test", "password": "test"},
                    "database": {"user": "test", "password": "test"},
                    "message_broker": {"user": "test", "password": "test"},
                    "reana": {"REANA_SECRET_KEY": "test"},
                },
            }
        )
    )

    # Fetch charts if they are missing
    if not any((HELM_CHART / "charts").glob("*.tgz")):
        subprocess.run(
            ["helm", "dependency", "update", str(HELM_CHART)],
            capture_output=True,
            check=True,
        )

    rendered = subprocess.run(
        ["helm", "template", "reana", str(HELM_CHART), "-f", str(values_file)],
        capture_output=True,
        text=True,
        check=True,
    )

    nginx_conf = None
    for doc in yaml.safe_load_all(rendered.stdout):
        if (
            doc
            and doc.get("kind") == "ConfigMap"
            and "nginx" in doc["metadata"]["name"]
        ):
            nginx_conf = doc["data"]["reana-ui.conf"]
            break

    assert nginx_conf is not None, "nginx ConfigMap not found in rendered chart"
    assert (
        r'add_header Permissions-Policy "geolocation=(self \"https://example.org\")" always;'
        in nginx_conf
    )


def _render_ui_nginx_blocks(tmp_path, security_headers=None):
    """Render the REANA-UI nginx config, split into server and viewer headers."""
    rendered = _render_helm_chart(
        tmp_path,
        {
            "components": {
                "reana_ui": {"nginx": {"security_headers": security_headers or {}}}
            }
        },
    )
    nginx_conf = next(
        doc["data"]["reana-ui.conf"]
        for doc in _rendered_documents(rendered)
        if doc["kind"] == "ConfigMap"
        and doc["metadata"]["name"].endswith("-ui-nginx-config")
    )
    server_block, viewer_block = nginx_conf.split("location /root-viewer/ {")
    return (
        [line.strip() for line in server_block.splitlines() if "add_header" in line],
        [line.strip() for line in viewer_block.splitlines() if "add_header" in line],
    )


def _header(headers, name):
    """Return the value of the given header, or ``None`` if it is not sent."""
    prefix = f"add_header {name} "
    values = [line[len(prefix) :] for line in headers if line.startswith(prefix)]
    assert len(values) <= 1, f"{name} is sent more than once"
    return values[0] if values else None


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_nginx_config_hides_nginx_version(tmp_path):
    """REANA-UI does not send the Nginx version."""
    rendered = _render_helm_chart(tmp_path)
    nginx_conf = next(
        doc["data"]["reana-ui.conf"]
        for doc in _rendered_documents(rendered)
        if doc["kind"] == "ConfigMap"
        and doc["metadata"]["name"].endswith("-ui-nginx-config")
    )

    assert "server_tokens off;" in nginx_conf


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_nginx_config_root_viewer_headers(tmp_path):
    """The ROOT file viewer can be embedded and is sandboxed, while the UI cannot be framed."""
    server, viewer = _render_ui_nginx_blocks(tmp_path)

    assert "frame-ancestors 'none'" in _header(server, "Content-Security-Policy")
    assert _header(server, "X-Frame-Options") == '"DENY" always;'
    assert _header(server, "Cross-Origin-Resource-Policy") == '"same-origin" always;'

    viewer_csp = _header(viewer, "Content-Security-Policy")
    assert viewer_csp.startswith('"sandbox allow-scripts ')
    assert "allow-same-origin" not in viewer_csp
    assert "frame-ancestors 'self'" in viewer_csp
    assert _header(viewer, "X-Frame-Options") == '"SAMEORIGIN" always;'
    assert _header(viewer, "Cross-Origin-Resource-Policy") == '"cross-origin" always;'

    # `add_header` in the viewer location replaces the server-level headers,
    # so the viewer must repeat the other ones
    shared = [
        "Strict-Transport-Security",
        "X-Content-Type-Options",
        "Cross-Origin-Opener-Policy",
        "Referrer-Policy",
        "Permissions-Policy",
    ]
    for name in shared:
        assert _header(server, name) is not None, name
        assert _header(viewer, name) == _header(server, name), name


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "value, header, removed_from_ui",
    [
        ("x_frame_options", "X-Frame-Options", True),
        ("cross_origin_resource_policy", "Cross-Origin-Resource-Policy", True),
        ("root_viewer_csp", "Content-Security-Policy", False),
    ],
)
def test_nginx_config_root_viewer_empty_headers(
    tmp_path, value, header, removed_from_ui
):
    """An empty value removes the header from the ROOT file viewer, without fallback."""
    server, viewer = _render_ui_nginx_blocks(tmp_path, {value: ""})

    assert _header(viewer, header) is None
    assert (_header(server, header) is None) == removed_from_ui


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "job_controller_environment",
    [
        pytest.param({}, id="no-operator-override"),
        pytest.param(
            {
                "REANA_VETTED_CONTAINER_IMAGES": (
                    '{"enabled": false, "allowlist": ["stale.example/image"]}'
                )
            },
            id="chart-policy-overrides-operator-environment",
        ),
    ],
)
def test_job_controller_receives_vetted_container_images(
    tmp_path, job_controller_environment
):
    """Vetted-image settings must reach job-controller as nested JSON."""
    values_file = tmp_path / "values.yaml"
    vetted_images = {
        "enabled": True,
        "allowlist": ["docker.io/snakemake/snakemake:v9.22.0"],
    }
    values_file.write_text(
        yaml.dump(
            {
                "auth": HELM_TEST_AUTH,
                "components": {
                    "reana_job_controller": {
                        "environment": job_controller_environment,
                    }
                },
                "secrets": {
                    "cache": {"user": "test", "password": "test"},
                    "database": {"user": "test", "password": "test"},
                    "message_broker": {"user": "test", "password": "test"},
                    "reana": {"REANA_SECRET_KEY": "test"},
                },
                "vetted_container_images": vetted_images,
            }
        )
    )

    if not any((HELM_CHART / "charts").glob("*.tgz")):
        subprocess.run(
            ["helm", "dependency", "update", str(HELM_CHART)],
            capture_output=True,
            check=True,
        )

    rendered = subprocess.run(
        ["helm", "template", "reana", str(HELM_CHART), "-f", str(values_file)],
        capture_output=True,
        text=True,
        check=True,
    )

    workflow_controller_env = None
    for document in yaml.safe_load_all(rendered.stdout):
        if not document or document.get("kind") != "Deployment":
            continue
        for container in document["spec"]["template"]["spec"]["containers"]:
            for env_var in container.get("env", []):
                if env_var["name"] == "REANA_JOB_CONTROLLER_ENV_VARS":
                    workflow_controller_env = env_var["value"]
                    break

    assert workflow_controller_env is not None
    job_controller_env = json.loads(workflow_controller_env)
    assert (
        json.loads(job_controller_env["REANA_VETTED_CONTAINER_IMAGES"]) == vetted_images
    )


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_database_settings_reach_all_components(tmp_path):
    """Database settings must reach the infrastructure and the job controllers."""
    rendered = _render_helm_chart(
        tmp_path,
        {
            "components": {
                "reana_db": {
                    "environment": {
                        "SQLALCHEMY_MAX_OVERFLOW": 3,
                        "SQLALCHEMY_POOL_PRE_PING": True,
                        "SQLALCHEMY_POOL_RECYCLE": None,
                        "SQLALCHEMY_POOL_SIZE": 10,
                        "SQLALCHEMY_POOL_TIMEOUT": 60,
                    }
                },
                "reana_job_controller": {
                    "environment": {
                        "SQLALCHEMY_MAX_OVERFLOW": 0,
                        "SQLALCHEMY_POOL_PRE_PING": False,
                        "SQLALCHEMY_POOL_TIMEOUT": None,
                    }
                },
            }
        },
    )
    documents = _rendered_documents(rendered)

    config_map = next(
        document
        for document in documents
        if document["metadata"]["name"] == "reana-database-config"
    )
    settings = {
        name: value
        for name, value in config_map["data"].items()
        if name.startswith("SQLALCHEMY_")
    }
    assert settings == {
        "SQLALCHEMY_MAX_OVERFLOW": "3",
        "SQLALCHEMY_POOL_PRE_PING": "true",
        "SQLALCHEMY_POOL_SIZE": "10",
        "SQLALCHEMY_POOL_TIMEOUT": "60",
    }

    job_controller_env = next(
        json.loads(env_var["value"])
        for document in documents
        if document["metadata"]["name"] == "reana-workflow-controller"
        and document["kind"] == "Deployment"
        for container in document["spec"]["template"]["spec"]["containers"]
        for env_var in container.get("env", [])
        if env_var["name"] == "REANA_JOB_CONTROLLER_ENV_VARS"
    )
    del job_controller_env["REANA_VETTED_CONTAINER_IMAGES"]
    assert job_controller_env == {
        "SQLALCHEMY_MAX_OVERFLOW": 0,
        "SQLALCHEMY_POOL_PRE_PING": False,
        "SQLALCHEMY_POOL_TIMEOUT": 60,
    }


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize("name", ["REANA_SQLALCHEMY_DATABASE_URI", "REANA_DB_HOST"])
def test_unsupported_database_settings_are_rejected(tmp_path, name):
    """Other database settings must be rejected without showing their value."""
    rendered = _render_helm_chart(
        tmp_path,
        {"components": {"reana_db": {"environment": {name: "dummy-value"}}}},
        check=False,
    )

    assert rendered.returncode != 0
    assert f"components.reana_db.environment.{name} is not supported" in rendered.stderr
    assert "dummy-value" not in rendered.stdout + rendered.stderr


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "shared_storage",
    [
        pytest.param({"backend": "cephfs"}, id="default-storage-class"),
        pytest.param(
            {"backend": "cephfs", "storage_class_name": None},
            id="null-storage-class",
        ),
    ],
)
def test_runtime_namespace_renders_static_cephfs_resources(tmp_path, shared_storage):
    """A separate runtime namespace should share the static CephFS volume."""
    rendered = _render_helm_chart(
        tmp_path,
        {
            "namespace_runtime": "runtime",
            "shared_storage": shared_storage,
        },
        namespace="infrastructure",
    )
    documents = _rendered_documents(rendered)

    runtime_namespace = next(
        document
        for document in documents
        if document["kind"] == "Namespace" and document["metadata"]["name"] == "runtime"
    )
    assert runtime_namespace["metadata"]["labels"] == {
        "app.kubernetes.io/component": "runtime",
        "app.kubernetes.io/instance": "reana",
        "app.kubernetes.io/managed-by": "Helm",
        "app.kubernetes.io/part-of": "reana",
    }

    infrastructure_volume = next(
        document
        for document in documents
        if document["kind"] == "PersistentVolume"
        and document["metadata"]["name"].endswith("-shared-persistent-volume-storage")
    )
    runtime_volume = next(
        document
        for document in documents
        if document["kind"] == "PersistentVolume"
        and document["metadata"]["name"].endswith("-runtime-storage")
    )
    infrastructure_csi = infrastructure_volume["spec"]["csi"]
    runtime_csi = runtime_volume["spec"]["csi"]
    assert infrastructure_csi["volumeHandle"] != runtime_csi["volumeHandle"]
    assert runtime_volume["spec"]["csi"]["volumeHandle"].endswith("-runtime")
    for attribute in ("shareID", "shareAccessID"):
        assert (
            infrastructure_csi["volumeAttributes"][attribute]
            == runtime_csi["volumeAttributes"][attribute]
        )

    runtime_claim = next(
        document
        for document in documents
        if document["kind"] == "PersistentVolumeClaim"
        and document["metadata"].get("namespace") == "runtime"
    )
    assert runtime_claim["spec"]["storageClassName"] == ""
    assert runtime_claim["spec"]["volumeName"] == runtime_volume["metadata"]["name"]

    runtime_service_account = next(
        document
        for document in documents
        if document["kind"] == "ServiceAccount"
        and document["metadata"].get("namespace") == "runtime"
    )
    assert any(
        document["kind"] == "ConfigMap"
        and document["metadata"].get("namespace") == "runtime"
        and document["metadata"]["name"].endswith("-krb5-conf")
        for document in documents
    )
    runtime_worker_binding = next(
        document
        for document in documents
        if document["kind"] == "RoleBinding"
        and document["metadata"]["name"].endswith("-runtime-worker")
    )
    assert runtime_worker_binding["metadata"]["namespace"] == "runtime"
    assert {
        "kind": "ServiceAccount",
        "name": runtime_service_account["metadata"]["name"],
        "namespace": "runtime",
    } in runtime_worker_binding["subjects"]


def test_workflow_validator_environment_and_network_policy_rbac(tmp_path):
    """Validator settings and reconciliation permissions reach the controller."""
    values_file = tmp_path / "values.yaml"
    values_file.write_text(
        yaml.dump(
            {
                "auth": HELM_TEST_AUTH,
                "components": {
                    "reana_workflow_validator": {
                        "environment": {
                            "REANA_LOG_LEVEL": "DEBUG",
                            "FEATURE_FLAG": True,
                        }
                    }
                },
                "secrets": {
                    "cache": {"user": "test", "password": "test"},
                    "database": {"user": "test", "password": "test"},
                    "message_broker": {"user": "test", "password": "test"},
                    "reana": {"REANA_SECRET_KEY": "test"},
                },
            }
        )
    )

    if not any((HELM_CHART / "charts").glob("*.tgz")):
        subprocess.run(
            ["helm", "dependency", "update", str(HELM_CHART)],
            capture_output=True,
            check=True,
        )

    rendered = subprocess.run(
        ["helm", "template", "reana", str(HELM_CHART), "-f", str(values_file)],
        capture_output=True,
        text=True,
        check=True,
    )

    controller_env = None
    network_policy_verbs = None
    for document in yaml.safe_load_all(rendered.stdout):
        if not document:
            continue
        if document.get("kind") == "Deployment" and document["metadata"][
            "name"
        ].endswith("-workflow-controller"):
            container = document["spec"]["template"]["spec"]["containers"][0]
            controller_env = {
                entry["name"]: entry["value"]
                for entry in container.get("env", [])
                if "value" in entry
            }
        if (
            document.get("kind") == "Role"
            and document["metadata"]["name"] == "reana-deployment-manager"
        ):
            for rule in document.get("rules", []):
                if rule.get("resources") == ["networkpolicies"]:
                    network_policy_verbs = rule["verbs"]

    assert json.loads(controller_env["REANA_WORKFLOW_VALIDATOR_ENV_VARS"]) == {
        "REANA_LOG_LEVEL": "DEBUG",
        "FEATURE_FLAG": True,
    }
    assert network_policy_verbs == ["create", "get", "update"]


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "shared_storage,error_message",
    [
        pytest.param(
            {"backend": "cephfs", "storage_class_name": "rook-cephfs"},
            "namespace_runtime cannot be used together with "
            "shared_storage.storage_class_name",
            id="custom-storage-class",
        ),
        pytest.param(
            {"backend": "nfs"},
            "namespace_runtime is supported only with shared_storage.backend=cephfs",
            id="nfs",
        ),
    ],
)
def test_runtime_namespace_rejects_unsupported_pvc_storage(
    tmp_path, shared_storage, error_message
):
    """A runtime PVC must not silently target a different shared volume."""
    rendered = _render_helm_chart(
        tmp_path,
        {
            "namespace_runtime": "runtime",
            "shared_storage": shared_storage,
        },
        check=False,
    )

    assert rendered.returncode != 0
    assert error_message in rendered.stderr


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_runtime_namespace_hostpath_does_not_create_pvc(tmp_path):
    """Hostpath storage should not require a namespace-scoped PVC."""
    rendered = _render_helm_chart(
        tmp_path,
        {"namespace_runtime": "runtime"},
    )
    documents = _rendered_documents(rendered)

    assert any(
        document["kind"] == "Namespace" and document["metadata"]["name"] == "runtime"
        for document in documents
    )
    assert not any(
        document["kind"] == "PersistentVolumeClaim"
        and document["metadata"].get("namespace") == "runtime"
        for document in documents
    )


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "namespace_runtime",
    [
        pytest.param(None, id="unset"),
        pytest.param("infrastructure", id="release-namespace"),
    ],
)
def test_runtime_namespace_disabled_does_not_create_resources(
    tmp_path, namespace_runtime
):
    """An unset or same-as-release value should not duplicate namespaced resources."""
    values = {}
    if namespace_runtime:
        values["namespace_runtime"] = namespace_runtime
    rendered = _render_helm_chart(
        tmp_path,
        values,
        namespace="infrastructure",
    )
    documents = _rendered_documents(rendered)

    assert not any(
        document["kind"] == "Namespace"
        and document["metadata"]["name"] == "infrastructure"
        for document in documents
    )
    # The runtime ServiceAccount is always created (PR976-17), but without a
    # dedicated namespace it must land alongside infrastructure, not in a
    # duplicated one.
    runtime_service_account = next(
        document
        for document in documents
        if document["kind"] == "ServiceAccount"
        and document["metadata"]["name"].endswith("-runtime")
    )
    assert runtime_service_account["metadata"]["namespace"] == "infrastructure"


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_custom_storage_class_without_runtime_namespace(tmp_path):
    """Custom shared StorageClasses should retain their existing behaviour."""
    rendered = _render_helm_chart(
        tmp_path,
        {
            "shared_storage": {
                "backend": "cephfs",
                "storage_class_name": "rook-cephfs",
            }
        },
        namespace="infrastructure",
    )
    documents = _rendered_documents(rendered)

    infrastructure_claim = next(
        document
        for document in documents
        if document["kind"] == "PersistentVolumeClaim"
        and document["metadata"].get("namespace") == "infrastructure"
        and document["metadata"]["name"].endswith("-shared-persistent-volume")
    )
    assert infrastructure_claim["spec"]["storageClassName"] == "rook-cephfs"


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_null_storage_class_without_runtime_namespace(tmp_path):
    """A null StorageClass should retain static CephFS volume binding."""
    rendered = _render_helm_chart(
        tmp_path,
        {
            "shared_storage": {
                "backend": "cephfs",
                "storage_class_name": None,
            }
        },
        namespace="infrastructure",
    )
    documents = _rendered_documents(rendered)

    infrastructure_volume = next(
        document
        for document in documents
        if document["kind"] == "PersistentVolume"
        and document["metadata"]["name"].endswith("-shared-persistent-volume-storage")
    )
    infrastructure_claim = next(
        document
        for document in documents
        if document["kind"] == "PersistentVolumeClaim"
        and document["metadata"].get("namespace") == "infrastructure"
        and document["metadata"]["name"].endswith("-shared-persistent-volume")
    )
    assert infrastructure_claim["spec"]["storageClassName"] == ""
    assert (
        infrastructure_claim["spec"]["volumeName"]
        == infrastructure_volume["metadata"]["name"]
    )


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_infrastructure_cephfs_binds_static_volume(tmp_path):
    """Infrastructure CephFS storage should bind its own static volume."""
    rendered = _render_helm_chart(
        tmp_path,
        {
            "infrastructure_storage": {
                "backend": "cephfs",
                "access_modes": "ReadWriteMany",
                "volume_size": 20,
                "cephfs": {
                    "os_secret_name": "os-trustee",
                    "os_secret_namespace": "kube-system",
                    "cephfs_os_share_id": "infrastructure-share",
                    "cephfs_os_share_access_id": "infrastructure-share-access",
                },
            }
        },
        namespace="infrastructure",
    )
    documents = _rendered_documents(rendered)

    volume = next(
        document
        for document in documents
        if document["kind"] == "PersistentVolume"
        and document["metadata"]["name"].endswith(
            "-infrastructure-persistent-volume-storage"
        )
    )
    claim = next(
        document
        for document in documents
        if document["kind"] == "PersistentVolumeClaim"
        and document["metadata"]["name"].endswith("-infrastructure-persistent-volume")
    )
    assert claim["spec"]["storageClassName"] == ""
    assert claim["spec"]["volumeName"] == volume["metadata"]["name"]
    assert volume["spec"]["csi"]["volumeHandle"] == "infrastructure-share"

    # The legacy Manila provisioner StorageClass is unreachable on every
    # Kubernetes version the chart supports and must no longer be rendered.
    assert not any(
        document["kind"] == "StorageClass"
        and document["metadata"]["name"].endswith("-volume-storage-class")
        for document in documents
    )


def test_workflow_validator_reserved_environment_is_rejected():
    """The chart rejects attempts to replace the sandbox filesystem contract."""
    rendered = subprocess.run(
        [
            "helm",
            "template",
            "reana",
            str(HELM_CHART),
            "--set",
            "components.reana_workflow_validator.environment.PYTHONPATH=/tmp/inject",
            "--set",
            "auth.issuer=https://issuer.example.org",
            "--set",
            "auth.bffEnabled=false",
        ],
        capture_output=True,
        text=True,
    )

    assert rendered.returncode != 0
    assert "PYTHONPATH is reserved by the validation sandbox" in rendered.stderr


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_mail_service_targets_the_ports_maildev_listens_on(tmp_path):
    """The mail service must target the ports MailDev is configured to listen on."""
    documents = _rendered_documents(
        _render_helm_chart(tmp_path, {"debug": {"enabled": True}})
    )

    service = next(
        document
        for document in documents
        if document["kind"] == "Service"
        and document["metadata"]["name"].endswith("-mail")
    )
    deployment = next(
        document
        for document in documents
        if document["kind"] == "Deployment"
        and document["metadata"]["name"].endswith("-mail")
    )

    container = deployment["spec"]["template"]["spec"]["containers"][0]
    listening_on = {
        variable["name"]: int(variable["value"]) for variable in container["env"]
    }
    targeted = {port["name"]: port["targetPort"] for port in service["spec"]["ports"]}

    assert targeted["smtp"] == listening_on["MAILDEV_SMTP_PORT"]
    assert targeted["ui"] == listening_on["MAILDEV_WEB_PORT"]

    # Node ports are part of the cluster contract and must not change.
    assert {port["port"] for port in service["spec"]["ports"]} == {30025, 32580}


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_database_keeps_its_data_in_the_mounted_directory(tmp_path):
    """PostgreSQL must store its data in the directory the chart mounts."""
    documents = _rendered_documents(_render_helm_chart(tmp_path))

    deployment = next(
        document
        for document in documents
        if document["kind"] == "Deployment"
        and document["metadata"]["name"].endswith("-db")
    )

    container = deployment["spec"]["template"]["spec"]["containers"][0]
    environment = {
        variable["name"]: variable.get("value") for variable in container["env"]
    }
    mount_paths = {mount["mountPath"] for mount in container["volumeMounts"]}

    assert environment["PGDATA"] in mount_paths


@pytest.mark.parametrize(
    "exclude_components, exit_code",
    [
        ("", 1),
        ("r-a-krb5,reana-datastore-s3fs", 0),
    ],
)
def test_helm_upgrade_components_exclude_components(exclude_components, exit_code):
    """Test helm-upgrade-components skips excluded untagged components."""
    from click.testing import CliRunner
    from unittest.mock import MagicMock, patch

    from reana.reana_dev.helm import helm_upgrade_components

    untagged = {"reana-auth-krb5", "reana-datastore-s3fs"}
    upgrade_mock = MagicMock()
    with patch(
        "reana.reana_dev.helm.is_component_dockerised", return_value=True
    ), patch(
        "reana.reana_dev.helm.git_is_current_version_tagged",
        side_effect=lambda component: component not in untagged,
    ), patch(
        "reana.reana_dev.helm.get_docker_tag", return_value="1.0.0"
    ), patch(
        "reana.reana_dev.helm.get_srcdir", return_value="/code/reana"
    ), patch(
        "reana.reana_dev.helm._upgrade_docker_images", upgrade_mock
    ), patch(
        "reana.reana_dev.helm.git_diff", MagicMock()
    ):
        result = CliRunner().invoke(
            helm_upgrade_components,
            ["--exclude-components", exclude_components],
        )

    assert result.exit_code == exit_code
    if exit_code:
        assert "reana-auth-krb5\nreana-datastore-s3fs" in result.output
        upgrade_mock.assert_not_called()
    else:
        images = upgrade_mock.call_args_list[0].args[1]
        assert "reanahub/reana-server:1.0.0" in images
        assert not any("krb5" in i or "s3fs" in i for i in images)


@pytest.mark.parametrize(
    "values, expected_limit",
    [
        ({}, "5Gi"),
        # Helm removes a null value, as with old values reused on upgrade
        ({"kubernetes_jobs_scratch_volume_size_limit": None}, "5Gi"),
        ({"kubernetes_jobs_scratch_volume_size_limit": ""}, ""),
        ({"kubernetes_jobs_scratch_volume_size_limit": "10Gi"}, "10Gi"),
    ],
)
def test_scratch_volume_size_limit_rendering(tmp_path, values, expected_limit):
    """Test that only an explicit empty string disables the scratch limit."""
    values = {"kubernetes_jobs_read_only_root_filesystem": True, **values}
    rendered = _render_helm_chart(tmp_path, values)

    controller = next(
        document
        for document in _rendered_documents(rendered)
        if document["kind"] == "Deployment"
        and document["metadata"]["name"] == "reana-workflow-controller"
    )
    container = next(
        container
        for container in controller["spec"]["template"]["spec"]["containers"]
        if container["name"] == "rest-api"
    )
    environment = {item["name"]: item.get("value") for item in container["env"]}
    assert environment["REANA_KUBERNETES_JOBS_READ_ONLY_ROOT_FILESYSTEM"] == "true"
    assert (
        environment["REANA_KUBERNETES_JOBS_SCRATCH_VOLUME_SIZE_LIMIT"] == expected_limit
    )


@pytest.mark.parametrize(
    "traefik, expected",
    (
        ({}, ("true", "false")),
        ({"enabled": False}, ("false", "false")),
        ({"enabled": False, "external": True}, ("false", "true")),
    ),
)
def test_workflow_controller_containers_share_traefik_settings(
    tmp_path, traefik, expected
):
    """Dask dashboards are cleaned up with the settings they were created with."""
    rendered = _render_helm_chart(
        tmp_path, {"dask": {"enabled": True}, "traefik": traefik}
    )

    controller = next(
        document
        for document in _rendered_documents(rendered)
        if document["kind"] == "Deployment"
        and document["metadata"]["name"] == "reana-workflow-controller"
    )
    for name in ("rest-api", "job-status-consumer"):
        container = next(
            container
            for container in controller["spec"]["template"]["spec"]["containers"]
            if container["name"] == name
        )
        environment = {item["name"]: item.get("value") for item in container["env"]}
        assert (
            environment.get("TRAEFIK_ENABLED"),
            environment.get("TRAEFIK_EXTERNAL"),
        ) == expected, name


@pytest.mark.parametrize(
    "kind, workload, container, read_only",
    (
        ("Deployment", "reana-server", "rest-api", False),
        ("Deployment", "reana-workflow-controller", "rest-api", False),
        ("Deployment", "reana-workflow-controller", "job-status-consumer", True),
        ("CronJob", "reana-resource-quota-update", None, True),
        ("CronJob", "reana-retention-rules-apply", None, False),
    ),
)
@pytest.mark.parametrize(
    "node_labels",
    (
        {},
        {"node_label_infrastructure": "reana.io/system=infrastructure"},
        {"node_label_infrastructurewc": "reana.io/system=infrastructurewc"},
    ),
)
def test_additional_workspaces_reach_containers_that_read_them(
    tmp_path, kind, workload, container, read_only, node_labels
):
    """Disk accounting and retention rules see every workspace."""
    rendered = _render_helm_chart(
        tmp_path,
        {
            "workspaces": {"paths": ["/var/reana:/var/reana", "/mnt/data:/analysis"]},
            **node_labels,
        },
    )

    document = next(
        document
        for document in _rendered_documents(rendered)
        if document["kind"] == kind and document["metadata"]["name"] == workload
    )
    if kind == "CronJob":
        document = document["spec"]["jobTemplate"]
    pod = document["spec"]["template"]["spec"]
    containers = pod["containers"]
    if container:
        containers = [item for item in containers if item["name"] == container]
    assert len(containers) == 1
    workspace_mounts = [
        mount
        for mount in containers[0]["volumeMounts"]
        if mount["mountPath"] in ("/var/reana", "/analysis")
    ]
    expected_mount = {"name": "mntdata", "mountPath": "/analysis"}
    if read_only:
        expected_mount["readOnly"] = True
    assert workspace_mounts == [
        {"name": "reana-shared-volume", "mountPath": "/var/reana"},
        expected_mount,
    ]
    assert {"name": "mntdata", "hostPath": {"path": "/mnt/data"}} in pod["volumes"]


def _server_env_values(rendered, name):
    """Return the value of env var ``name`` in every REANA-Server container."""
    values = []
    for document in _rendered_documents(rendered):
        if document.get("kind") != "Deployment":
            continue
        if not document["metadata"]["name"].endswith("reana-server"):
            continue
        for container in document["spec"]["template"]["spec"]["containers"]:
            for env_var in container.get("env", []):
                if env_var["name"] == name:
                    values.append(env_var["value"])
    return values


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "concurrency_limits,environment,expected",
    [
        # Nothing configured: the chart's own default applies.
        pytest.param(None, None, "30", id="default"),
        # The deprecated cluster-wide variable is honoured as the Kubernetes cap
        # rather than being silently overridden by the chart default.
        pytest.param(
            None,
            {"REANA_MAX_CONCURRENT_BATCH_WORKFLOWS": 10},
            "10",
            id="legacy-value",
        ),
        # An explicit limit wins over the deprecated variable.
        pytest.param(
            {"kubernetes": 7},
            {"REANA_MAX_CONCURRENT_BATCH_WORKFLOWS": 10},
            "7",
            id="explicit-wins",
        ),
        # Zero means "backend closed" and must survive resolution: `default`
        # would treat it as empty and fall back to the deprecated value.
        pytest.param(
            {"kubernetes": 0},
            {"REANA_MAX_CONCURRENT_BATCH_WORKFLOWS": 10},
            "0",
            id="explicit-zero",
        ),
        # A deprecated value of 0 still renders the explicit limit; the legacy
        # variable reaches the containers too, where it pauses all scheduling.
        pytest.param(
            {"kubernetes": 30},
            {"REANA_MAX_CONCURRENT_BATCH_WORKFLOWS": 0},
            "30",
            id="explicit-with-legacy-zero",
        ),
    ],
)
def test_server_kubernetes_concurrency_limit(
    tmp_path, concurrency_limits, environment, expected
):
    """The Kubernetes cap resolves explicit value > deprecated value > default."""
    reana_server = {}
    if concurrency_limits is not None:
        reana_server["concurrency_limits"] = concurrency_limits
    if environment is not None:
        reana_server["environment"] = environment

    rendered = _render_helm_chart(
        tmp_path, values={"components": {"reana_server": reana_server}}
    )

    values = _server_env_values(rendered, "REANA_MAX_CONCURRENT_K8S_BATCH_WORKFLOWS")
    # Both the REST API and the scheduler container must agree.
    assert len(values) == 2
    assert set(values) == {expected}
    if environment is not None:
        legacy = _server_env_values(rendered, "REANA_MAX_CONCURRENT_BATCH_WORKFLOWS")
        assert legacy == [str(environment["REANA_MAX_CONCURRENT_BATCH_WORKFLOWS"])] * 2


def _render_backend_limits(tmp_path, compute_backends, concurrency_limits):
    """Render the chart with the given compute backends and concurrency limits."""
    return _render_helm_chart(
        tmp_path,
        values={
            "compute_backends": compute_backends,
            "components": {"reana_server": {"concurrency_limits": concurrency_limits}},
        },
        check=False,
    )


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "concurrency_limits,expected",
    [
        # Each external backend gets its own limit.
        (
            {"htcondorcern": 3, "slurmcern": 4},
            {"htcondorcern": 3, "slurmcern": 4},
        ),
        # An explicit 0 is kept and closes that backend.
        (
            {"htcondorcern": 0, "slurmcern": 4},
            {"htcondorcern": 0, "slurmcern": 4},
        ),
    ],
)
def test_server_per_backend_concurrency_limits(tmp_path, concurrency_limits, expected):
    """The limits of the enabled external backends reach both containers."""
    rendered = _render_backend_limits(
        tmp_path, ["kubernetes", "htcondorcern", "slurmcern"], concurrency_limits
    )

    assert rendered.returncode == 0, rendered.stderr
    values = _server_env_values(
        rendered, "REANA_MAX_CONCURRENT_BATCH_WORKFLOWS_PER_BACKEND"
    )
    assert len(values) == 2
    assert [json.loads(value) for value in values] == [expected, expected]
    assert (
        _server_env_values(rendered, "REANA_MAX_CONCURRENT_EXTERNAL_BATCH_WORKFLOWS")
        == []
    )


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "concurrency_limits,error_message",
    [
        # A missing limit of an enabled external backend.
        (
            {"htcondorcern": 3},
            "concurrency_limits.slurmcern must be set",
        ),
        # A null limit counts as missing.
        (
            {"htcondorcern": 3, "slurmcern": None},
            "concurrency_limits.slurmcern must be set",
        ),
        # A misspelt or disabled backend is refused instead of being ignored.
        (
            {"htcondorcern": 3, "slurmcern": 4, "htcondor-cern": 3},
            '"htcondor-cern" is not one of the enabled compute_backends',
        ),
    ],
)
def test_server_per_backend_concurrency_limits_errors(
    tmp_path, concurrency_limits, error_message
):
    """Missing or unknown backend limits fail the rendering, naming the key."""
    rendered = _render_backend_limits(
        tmp_path, ["kubernetes", "htcondorcern", "slurmcern"], concurrency_limits
    )

    assert rendered.returncode != 0
    assert error_message in rendered.stderr


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_server_legacy_zero_with_explicit_backend_limits(tmp_path):
    """A deprecated limit of 0 reaches the containers next to explicit limits."""
    rendered = _render_helm_chart(
        tmp_path,
        values={
            "compute_backends": ["kubernetes", "htcondorcern"],
            "components": {
                "reana_server": {
                    "concurrency_limits": {"kubernetes": 30, "htcondorcern": 200},
                    "environment": {"REANA_MAX_CONCURRENT_BATCH_WORKFLOWS": 0},
                }
            },
        },
    )

    assert _server_env_values(rendered, "REANA_MAX_CONCURRENT_BATCH_WORKFLOWS") == [
        "0",
        "0",
    ]
    assert set(
        _server_env_values(rendered, "REANA_MAX_CONCURRENT_K8S_BATCH_WORKFLOWS")
    ) == {"30"}
    assert set(
        _server_env_values(rendered, "REANA_MAX_CONCURRENT_BATCH_WORKFLOWS_PER_BACKEND")
    ) == {'{"htcondorcern":200}'}


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_server_concurrency_limit_defaults_match_reana_commons(tmp_path):
    """The chart defaults must match the defaults documented in reana-commons."""
    rendered = _render_helm_chart(tmp_path)

    assert set(_server_env_values(rendered, "REANA_MAX_CONCURRENT_DASK_WORKFLOWS")) == {
        "5"
    }
    assert set(
        _server_env_values(rendered, "REANA_MAX_CONCURRENT_BATCH_WORKFLOWS_PER_BACKEND")
    ) == {"{}"}


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "traefik,enabled,external",
    [
        ({}, "true", "false"),
        ({"enabled": False}, "false", "false"),
        ({"enabled": False, "external": True}, "false", "true"),
    ],
)
def test_traefik_environment(tmp_path, traefik, enabled, external):
    """The Traefik settings must reach the workflow controller as strings."""
    rendered = _render_helm_chart(tmp_path, values={"traefik": traefik})

    controller = next(
        document
        for document in _rendered_documents(rendered)
        if document["kind"] == "Deployment"
        and document["metadata"]["name"] == "reana-workflow-controller"
    )
    environment = {
        variable["name"]: variable.get("value")
        for container in controller["spec"]["template"]["spec"]["containers"]
        for variable in container.get("env", [])
    }
    assert environment["TRAEFIK_ENABLED"] == enabled
    assert environment["TRAEFIK_EXTERNAL"] == external


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_bundled_traefik_service_and_tls(tmp_path):
    """The bundled Traefik must be a NodePort service with TLS on websecure."""
    rendered = _render_helm_chart(tmp_path)
    documents = {
        (document["kind"], document["metadata"]["name"]): document
        for document in _rendered_documents(rendered)
    }

    service = documents[("Service", "reana-traefik")]["spec"]
    assert service["type"] == "NodePort"
    assert {port["name"]: port["nodePort"] for port in service["ports"]} == {
        "web": 30080,
        "websecure": 30443,
    }

    deployment = documents[("Deployment", "reana-traefik")]
    # Catch a stale chart archive left in the charts directory.
    dependencies = yaml.safe_load((HELM_CHART / "Chart.yaml").read_text())[
        "dependencies"
    ]
    (version,) = [
        dependency["version"]
        for dependency in dependencies
        if dependency["name"] == "traefik"
    ]
    assert deployment["metadata"]["labels"]["helm.sh/chart"] == f"traefik-{version}"
    (container,) = deployment["spec"]["template"]["spec"]["containers"]
    assert "--entryPoints.websecure.http.tls=true" in container["args"]
    # The middleware references rely on the legacy naming scheme.
    assert "--providers.kubernetescrd.safeNaming=false" in container["args"]


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "uwsgi",
    [
        {},
        # previous chart defaults, which may be copied in deployment values
        {
            "idle": 0,
            "max_requests": 1999,
            "max_worker_lifetime": 0,
            "reload_on_rss": 250,
        },
    ],
)
def test_job_controller_worker_is_not_recycled(tmp_path, uwsgi):
    """The only job controller worker runs for as long as the workflow."""
    rendered = _render_helm_chart(
        tmp_path,
        values={
            "namespace_runtime": "reana-runtime",
            "components": {"reana_job_controller": {"uwsgi": uwsgi}},
        },
    )
    configs = {
        doc["metadata"]["namespace"]: doc["data"]["uwsgi.ini"]
        for doc in _rendered_documents(rendered)
        if doc["kind"] == "ConfigMap"
        and doc["metadata"]["name"] == "uwsgi-config-reana-job-controller"
    }

    assert set(configs) == {"default", "reana-runtime"}
    for uwsgi_ini in configs.values():
        settings = dict(
            line.split(" = ", 1) for line in uwsgi_ini.splitlines() if " = " in line
        )
        assert settings["processes"] == "1"
        assert not settings.keys() & {
            "idle",
            "max-requests",
            "max-requests-delta",
            "max-worker-lifetime",
            "reload-on-rss",
        }


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_pgbouncer_configuration(tmp_path):
    """PgBouncer must get its settings and its user list from mounted files."""
    rendered = _render_helm_chart(
        tmp_path,
        values={
            "pgbouncer": {
                "enabled": True,
                "max_client_conn": 2000000,
                "max_db_connections": "25O",  # letter O, must not become zero
                "settings": {
                    "server_tls_sslmode": "require",
                    "server_round_robin": True,
                    "max_packet_size": 2147483647,
                    "query_wait_timeout": 0.5,
                },
            }
        },
    )
    documents = {
        (document["kind"], document["metadata"]["name"]): document
        for document in _rendered_documents(rendered)
    }

    config = documents[("Secret", "reana-pgbouncer-config")]["stringData"]
    settings = [line.strip() for line in config["pgbouncer.ini"].splitlines()]
    for setting in (
        "reana = host=reana-db port=5432",
        "listen_port = 6432",
        "auth_type = scram-sha-256",
        "auth_file = /etc/pgbouncer/userlist.txt",
        "max_client_conn = 2000000",
        "max_db_connections = 25O",
        "default_pool_size = 25O",
        "server_tls_sslmode = require",
        "server_round_robin = 1",
        "max_packet_size = 2147483647",
        "query_wait_timeout = 0.5",
    ):
        assert setting in settings

    pod = documents[("Deployment", "reana-pgbouncer")]["spec"]["template"]["spec"]
    (container,) = pod["containers"]
    assert "env" not in container and "envFrom" not in container
    assert container["volumeMounts"][0]["mountPath"] == "/etc/pgbouncer"
    config_source, secret_source = pod["volumes"][0]["projected"]["sources"]
    assert config_source["secret"]["name"] == "reana-pgbouncer-config"
    assert secret_source["secret"]["items"] == [
        {"key": "userlist", "path": "userlist.txt"}
    ]
    assert "userlist" in documents[("Secret", "reana-pgbouncer-secrets")]["data"]


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
@pytest.mark.parametrize(
    "values, error",
    [
        (
            {"environment": {"PGBOUNCER_SERVER_TLS_SSLMODE": "require"}},
            "pgbouncer.environment is no longer supported",
        ),
        (
            {"image": "docker.io/bitnamilegacy/pgbouncer:1.24.1"},
            "docker.io/bitnamilegacy/pgbouncer:1.24.1 is no longer supported",
        ),
    ],
)
def test_previous_pgbouncer_configuration_is_refused(tmp_path, values, error):
    """The previous PgBouncer image and its settings must be refused clearly."""
    rendered = _render_helm_chart(
        tmp_path, values={"pgbouncer": {"enabled": True, **values}}, check=False
    )

    assert rendered.returncode != 0
    assert error in rendered.stderr


@pytest.mark.skipif(
    not shutil.which("helm"),
    reason="helm must be installed",
)
def test_prefetched_images_cover_local_deployment(tmp_path):
    """The prefetch lists must contain the external images deployed locally."""
    from reana.config import DOCKER_PREFETCH_IMAGES

    rendered = _render_helm_chart(
        tmp_path, values=yaml.safe_load(HELM_VALUES_DEV.read_text())
    )
    deployed = set()
    for document in _rendered_documents(rendered):
        pod = (document.get("spec") or {}).get("template", {}).get("spec", {})
        for container in pod.get("initContainers", []) + pod.get("containers", []):
            # official images may omit the `library` namespace
            image = container["image"]
            if image.startswith("docker.io/") and image.count("/") == 1:
                image = image.replace("docker.io/", "docker.io/library/")
            if not image.startswith("docker.io/reanahub/"):
                deployed.add(image)

    # run the prefetch script with a fake Docker that prints its arguments
    docker = tmp_path / "docker"
    docker.write_text('#!/bin/sh\necho "$@"\n')
    docker.chmod(0o755)
    commands = subprocess.run(
        ["bash", str(PREFETCH_SCRIPT), "colima/k3s"],
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    prefetched = {command.split()[-1] for command in commands}

    assert "docker.io/library/postgres" in {image.split(":")[0] for image in deployed}
    assert deployed <= set(DOCKER_PREFETCH_IMAGES["reana"])
    assert deployed <= prefetched
