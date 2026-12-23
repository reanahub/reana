#!/usr/bin/env bash
#
# This file is part of REANA.
# Copyright (C) 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

# Manage CERN reverse-DNS forwarding for local k3s development clusters.

set -o errexit
set -o nounset
set -o pipefail

# Output helpers shared by all REANA shell scripts; keep them identical.
# shellcheck disable=SC2329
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

readonly COREDNS_NAMESPACE="kube-system"
readonly COREDNS_CONFIGMAP="coredns-custom"
readonly COREDNS_DEPLOYMENT="coredns"
readonly COREDNS_DATA_KEY="cern-reverse.server"
SCRIPT_DIRECTORY="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
readonly SCRIPT_DIRECTORY
readonly MANIFEST_PATH="${SCRIPT_DIRECTORY}/../etc/cern-coredns-local.yaml"

usage() {
    echo "Usage: $0 {install|status|remove}"
    echo
    echo "Manage CERN reverse-DNS forwarding in a local k3s cluster."
    echo "The cluster must be connected to the CERN VPN."
}

require_kubectl() {
    if ! command -v kubectl >/dev/null 2>&1; then
        print_error "kubectl is required."
        exit 1
    fi
}

check_supported_cluster() {
    local corefile

    if ! corefile=$(kubectl get configmap coredns \
        --namespace "${COREDNS_NAMESPACE}" \
        --output go-template='{{ index .data "Corefile" }}'); then
        print_error "Cannot read the CoreDNS configuration."
        exit 1
    fi

    if [[ "${corefile}" != *'import /etc/coredns/custom/*.server'* ]]; then
        print_error "CoreDNS does not import coredns-custom server files; this helper supports local k3s clusters only."
        exit 1
    fi
}

get_installed_fragment() {
    kubectl get configmap "${COREDNS_CONFIGMAP}" \
        --namespace "${COREDNS_NAMESPACE}" \
        --ignore-not-found \
        --output "go-template={{ with .data }}{{ with index . \"${COREDNS_DATA_KEY}\" }}{{ . }}{{ end }}{{ end }}"
}

restart_coredns() {
    run_cmd kubectl rollout restart "deployment/${COREDNS_DEPLOYMENT}" \
        --namespace "${COREDNS_NAMESPACE}"
    run_cmd kubectl rollout status "deployment/${COREDNS_DEPLOYMENT}" \
        --namespace "${COREDNS_NAMESPACE}" \
        --timeout 60s
}

install_configuration() {
    local configmap

    check_supported_cluster
    configmap=$(kubectl get configmap "${COREDNS_CONFIGMAP}" \
        --namespace "${COREDNS_NAMESPACE}" \
        --ignore-not-found \
        --output name)

    # Create the ConfigMap when it is absent, and merge the fragment into it
    # otherwise. A merge patch keeps unrelated entries, whilst a server-side
    # apply would prune them when the ConfigMap was created by a client-side
    # apply.
    if [[ -z "${configmap}" ]]; then
        run_cmd kubectl create --filename "${MANIFEST_PATH}"
    else
        run_cmd kubectl patch configmap "${COREDNS_CONFIGMAP}" \
            --namespace "${COREDNS_NAMESPACE}" \
            --type merge \
            --patch-file "${MANIFEST_PATH}"
    fi

    restart_coredns
    print_success "CERN reverse-DNS forwarding is installed."
}

show_status() {
    local fragment
    fragment=$(get_installed_fragment)

    if [[ -n "${fragment}" ]]; then
        echo "CERN reverse-DNS forwarding is installed."
        kubectl get "deployment/${COREDNS_DEPLOYMENT}" \
            --namespace "${COREDNS_NAMESPACE}"
    else
        echo "CERN reverse-DNS forwarding is not installed."
    fi
}

remove_configuration() {
    local fragment
    fragment=$(get_installed_fragment)

    if [[ -z "${fragment}" ]]; then
        echo "CERN reverse-DNS forwarding is not installed."
        return
    fi

    run_cmd kubectl patch configmap "${COREDNS_CONFIGMAP}" \
        --namespace "${COREDNS_NAMESPACE}" \
        --type json \
        --patch "[{\"op\":\"remove\",\"path\":\"/data/${COREDNS_DATA_KEY}\"}]"
    restart_coredns
    print_success "CERN reverse-DNS forwarding is removed."
}

if [[ $# -ne 1 ]]; then
    print_error "Expected exactly one command."
    usage >&2
    exit 1
fi

case "$1" in
-h | --help)
    usage
    exit 0
    ;;
install | status | remove) ;;
*)
    print_error "Unknown command '$1'."
    usage >&2
    exit 1
    ;;
esac

require_kubectl
print_heading "Using Kubernetes context $(kubectl config current-context)"

case "$1" in
install) install_configuration ;;
status) show_status ;;
remove) remove_configuration ;;
esac
