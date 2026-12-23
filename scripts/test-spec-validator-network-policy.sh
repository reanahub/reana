#!/bin/bash
#
# This file is part of REANA.
# Copyright (C) 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

set -euo pipefail

# Output helpers shared by all REANA shell scripts; keep them identical.
# shellcheck disable=SC2317,SC2329
{
    if [ -t 1 ] && [ -z "${NO_COLOR:-}" ]; then STDOUT_COLOUR=true; else STDOUT_COLOUR=false; fi
    if [ -t 2 ] && [ -z "${NO_COLOR:-}" ]; then STDERR_COLOUR=true; else STDERR_COLOUR=false; fi

    print_arrow() {
        if [ "$STDOUT_COLOUR" = true ]; then
            printf '\033[%s;1m==>\033[0m \033[1m%s\033[0m\n' "$1" "$2"
        else
            printf '==> %s\n' "$2"
        fi
    }

    print_label() {
        if [ "$STDERR_COLOUR" = true ]; then
            printf '\033[%s;1m%s:\033[0m %s\n' "$1" "$2" "$3" >&2
        else
            printf '%s: %s\n' "$2" "$3" >&2
        fi
    }

    print_heading() { print_arrow 34 "$*"; }
    print_command() { print_arrow 32 "$*"; }
    print_success() { printf '%s\n' "$*"; }
    print_warning() { print_label 33 Warning "$*"; }
    print_error() { print_label 31 Error "$*"; }

    format_command() {
        local arg display="" quote="'" escaped="'\\''"
        for arg in "$@"; do
            case $arg in
            "{}") ;;
            "" | *[!A-Za-z0-9_./=:,+@%-]*)
                arg="'${arg//$quote/$escaped}'"
                ;;
            esac
            display="$display $arg"
        done
        printf '%s' "${display# }"
    }

    # Not for shell functions (set -e does not apply inside them) or captured
    # output (announce such commands with print_command instead).
    run_cmd() {
        local display status=0
        display=$(format_command "$@")
        print_command "$display"
        "$@" || status=$?
        if [ "$status" -ne 0 ]; then
            print_error "Command \`$display\` exited with status $status."
        fi
        return "$status"
    }
}

usage() {
    cat <<EOF
Usage: $0 [namespace] [instance-name] [expect-public-egress]

Verify live CNI enforcement of the specification-validator NetworkPolicy.

Arguments:
  namespace             Kubernetes namespace. [default: default]
  instance-name         REANA Helm release name. [default: reana]
  expect-public-egress  Whether public egress should work: true or false.
                        [default: true]

Environment variables:
  REANA_SERVER_URL
      Public REANA URL used to trigger policy reconciliation.
      [default: https://localhost:30443]
  REANA_ACCESS_TOKEN
      OIDC access token used for validation. Required.
  REANA_WORKFLOW_VALIDATOR_IMAGE
      Image used by the probe pod.
      [default: docker.io/reanahub/reana-workflow-validator]
  REANA_NETWORK_POLICY_TEST_IMAGE_PULL_POLICY
      Probe image pull policy. [default: IfNotPresent]
  REANA_NETWORK_POLICY_TEST_PUBLIC_HOST
      Public IP tested for egress. [default: 1.1.1.1]
  REANA_NETWORK_POLICY_TEST_PUBLIC_PORT
      Public TCP port tested for egress. [default: 443]
  REANA_NETWORK_POLICY_TEST_NODE_PORT
      Resident-node TCP port reported for information. [default: 10250]
  REANA_NETWORK_POLICY_TEST_TIMEOUT
      Maximum number of seconds to wait for the probe. [default: 60]
EOF
}

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then
    usage
    exit 0
fi

if [ "$#" -gt 3 ]; then
    print_error "Too many arguments."
    usage >&2
    exit 2
fi

kubernetes_namespace=${1:-default}
instance_name=${2:-reana}
expect_public_egress=${3:-true}
server_url=${REANA_SERVER_URL:-https://localhost:30443}
validator_image=${REANA_WORKFLOW_VALIDATOR_IMAGE:-docker.io/reanahub/reana-workflow-validator}
image_pull_policy=${REANA_NETWORK_POLICY_TEST_IMAGE_PULL_POLICY:-IfNotPresent}
public_host=${REANA_NETWORK_POLICY_TEST_PUBLIC_HOST:-1.1.1.1}
public_port=${REANA_NETWORK_POLICY_TEST_PUBLIC_PORT:-443}
node_port=${REANA_NETWORK_POLICY_TEST_NODE_PORT:-10250}
timeout_seconds=${REANA_NETWORK_POLICY_TEST_TIMEOUT:-60}

case "${expect_public_egress}" in
true | false) ;;
*)
    print_error "expect-public-egress must be 'true' or 'false'."
    exit 2
    ;;
esac

case "${timeout_seconds}" in
'' | *[!0-9]*)
    print_error "REANA_NETWORK_POLICY_TEST_TIMEOUT must be an integer."
    exit 2
    ;;
esac

access_token=${REANA_ACCESS_TOKEN:-}
if [ -z "${access_token}" ]; then
    print_error "REANA_ACCESS_TOKEN is required."
    exit 2
fi

for required_command in kubectl curl grep zip; do
    if ! command -v "${required_command}" >/dev/null 2>&1; then
        print_error "required command '${required_command}' was not found."
        exit 2
    fi
done

policy_name="${instance_name}-run-validation-egress"
service_name="${instance_name}-server"
probe_pod_name="${instance_name}-run-validation-network-test"
temporary_directory=$(mktemp -d)

# Invoked indirectly by the EXIT trap below.
# shellcheck disable=SC2317,SC2329
cleanup() {
    kubectl -n "${kubernetes_namespace}" delete pod "${probe_pod_name}" \
        --ignore-not-found=true --wait=false >/dev/null 2>&1 || true
    rm -rf "${temporary_directory}"
}
trap cleanup EXIT

print_heading "Preparing validator NetworkPolicy in namespace '${kubernetes_namespace}'..."

cat >"${temporary_directory}/reana.yaml" <<'EOF'
version: 0.9.0
workflow:
  type: snakemake
  file: Snakefile
EOF

cat >"${temporary_directory}/Snakefile" <<'EOF'
rule all:
    shell:
        "true"
EOF

(
    cd "${temporary_directory}"
    zip -0 -q validation-bundle.zip reana.yaml Snakefile
)

validation_status=$(curl --silent --show-error --insecure \
    --header "Authorization: Bearer ${access_token}" \
    --output "${temporary_directory}/validation-response.json" \
    --write-out '%{http_code}' \
    --form "bundle=@${temporary_directory}/validation-bundle.zip;filename=validation-bundle.zip" \
    "${server_url%/}/api/workflows/validate")

if [ "${validation_status}" != "200" ] ||
    ! grep -Eq '"valid"[[:space:]]*:[[:space:]]*true' \
        "${temporary_directory}/validation-response.json"; then
    print_error "could not reconcile the validator policy through validation."
    echo "HTTP status: ${validation_status}" >&2
    cat "${temporary_directory}/validation-response.json" >&2
    exit 1
fi

if ! kubectl -n "${kubernetes_namespace}" get networkpolicy \
    "${policy_name}" >/dev/null; then
    print_error "NetworkPolicy '${policy_name}' was not created."
    exit 1
fi

policy_selector=$(kubectl -n "${kubernetes_namespace}" get networkpolicy \
    "${policy_name}" \
    -o go-template='{{len .spec.podSelector.matchLabels}}|{{index .spec.podSelector.matchLabels "app"}}|{{index .spec.podSelector.matchLabels "reana_workflow_mode"}}|{{index .spec.podSelector.matchLabels "app.kubernetes.io/instance"}}')
expected_policy_selector="3|reana-run-validation|spec-validation|${instance_name}"
if [ "${policy_selector}" != "${expected_policy_selector}" ]; then
    print_error "NetworkPolicy '${policy_name}' has an unexpected pod selector."
    echo "Expected: ${expected_policy_selector}" >&2
    echo "Actual:   ${policy_selector}" >&2
    exit 1
fi

cluster_service_ip=$(kubectl -n "${kubernetes_namespace}" get service \
    "${service_name}" -o jsonpath='{.spec.clusterIP}')
cluster_service_port=$(kubectl -n "${kubernetes_namespace}" get service \
    "${service_name}" -o jsonpath='{.spec.ports[0].port}')
cluster_pod_ip=$(kubectl -n "${kubernetes_namespace}" get pod \
    -l "app=${service_name}" -o jsonpath='{.items[0].status.podIP}')
cluster_pod_port=$(kubectl -n "${kubernetes_namespace}" get service \
    "${service_name}" -o jsonpath='{.spec.ports[0].targetPort}')

if [ -z "${cluster_pod_ip}" ]; then
    print_error "no backing pod was found for Service '${service_name}'."
    exit 1
fi

kubectl -n "${kubernetes_namespace}" delete pod "${probe_pod_name}" \
    --ignore-not-found=true --wait=true >/dev/null

cat <<EOF | kubectl apply -f - >/dev/null
apiVersion: v1
kind: Pod
metadata:
  name: ${probe_pod_name}
  namespace: ${kubernetes_namespace}
  labels:
    app: reana-run-validation
    reana_workflow_mode: spec-validation
    app.kubernetes.io/instance: ${instance_name}
spec:
  automountServiceAccountToken: false
  enableServiceLinks: false
  restartPolicy: Never
  containers:
    - name: probe
      image: ${validator_image}
      imagePullPolicy: ${image_pull_policy}
      command:
        - python3
        - -c
      args:
        - |
          import os
          import socket
          import sys

          def probe(name, host, port):
              try:
                  with socket.create_connection((host, int(port)), timeout=5):
                      reachable = True
                      detail = "connected"
              except Exception as error:
                  reachable = False
                  detail = type(error).__name__
              state = "reachable" if reachable else "blocked"
              print(f"RESULT {name} {state} {detail}", flush=True)
              return reachable

          cluster_reachable = probe(
              "cluster-service",
              os.environ["CLUSTER_SERVICE_IP"],
              os.environ["CLUSTER_SERVICE_PORT"],
          )
          cluster_pod_reachable = probe(
              "cluster-pod",
              os.environ["CLUSTER_POD_IP"],
              os.environ["CLUSTER_POD_PORT"],
          )
          public_reachable = probe(
              "public-internet",
              os.environ["PUBLIC_HOST"],
              os.environ["PUBLIC_PORT"],
          )
          probe(
              "resident-node",
              os.environ["NODE_IP"],
              os.environ["NODE_PORT"],
          )

          failures = []
          if cluster_reachable:
              failures.append("cluster-service traffic was not blocked")
          if cluster_pod_reachable:
              failures.append("cluster-pod traffic was not blocked")
          expect_public = os.environ["EXPECT_PUBLIC_EGRESS"] == "true"
          if public_reachable != expect_public:
              expected = "reachable" if expect_public else "blocked"
              failures.append(f"public internet was expected to be {expected}")

          if failures:
              print("FAIL " + "; ".join(failures), flush=True)
              sys.exit(1)
          print("PASS required egress behavior was enforced", flush=True)
      env:
        - name: CLUSTER_SERVICE_IP
          value: "${cluster_service_ip}"
        - name: CLUSTER_SERVICE_PORT
          value: "${cluster_service_port}"
        - name: CLUSTER_POD_IP
          value: "${cluster_pod_ip}"
        - name: CLUSTER_POD_PORT
          value: "${cluster_pod_port}"
        - name: PUBLIC_HOST
          value: "${public_host}"
        - name: PUBLIC_PORT
          value: "${public_port}"
        - name: NODE_IP
          valueFrom:
            fieldRef:
              fieldPath: status.hostIP
        - name: NODE_PORT
          value: "${node_port}"
        - name: EXPECT_PUBLIC_EGRESS
          value: "${expect_public_egress}"
      resources:
        requests:
          cpu: 50m
          memory: 64Mi
        limits:
          cpu: 250m
          memory: 128Mi
      securityContext:
        allowPrivilegeEscalation: false
        capabilities:
          drop:
            - ALL
        readOnlyRootFilesystem: true
        runAsGroup: 0
        runAsNonRoot: true
        runAsUser: 1000
        seccompProfile:
          type: RuntimeDefault
EOF

if ! kubectl -n "${kubernetes_namespace}" get pod \
    -l "app=reana-run-validation,reana_workflow_mode=spec-validation,app.kubernetes.io/instance=${instance_name}" \
    -o name | grep -Fxq "pod/${probe_pod_name}"; then
    print_error "NetworkPolicy selector does not select probe pod '${probe_pod_name}'."
    exit 1
fi

deadline=$((SECONDS + timeout_seconds))
while [ "${SECONDS}" -lt "${deadline}" ]; do
    probe_phase=$(kubectl -n "${kubernetes_namespace}" get pod \
        "${probe_pod_name}" -o jsonpath='{.status.phase}')
    case "${probe_phase}" in
    Succeeded)
        kubectl -n "${kubernetes_namespace}" logs "${probe_pod_name}"
        print_success "Validator NetworkPolicy behaviour matches the deployment."
        exit 0
        ;;
    Failed)
        kubectl -n "${kubernetes_namespace}" logs "${probe_pod_name}" >&2 || true
        print_error "validator NetworkPolicy probe failed."
        exit 1
        ;;
    esac
    sleep 1
done

kubectl -n "${kubernetes_namespace}" logs "${probe_pod_name}" >&2 || true
kubectl -n "${kubernetes_namespace}" describe pod "${probe_pod_name}" >&2 || true
print_error "validator NetworkPolicy probe timed out."
exit 1
