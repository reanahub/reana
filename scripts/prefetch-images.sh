#!/bin/bash
#
# This file is part of REANA.
# Copyright (C) 2020, 2021, 2022, 2023, 2024, 2025, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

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

# Are we using Kind for local developments? (kind, colima/k3s)
if [ -z "$1" ]; then
    kubernetes=kind
else
    kubernetes="$1"
fi

for image in \
    docker.io/maildev/maildev:2.2.1 \
    docker.io/library/postgres:18.7 \
    docker.io/library/redis:8.10.3 \
    docker.io/library/traefik:v3.7.19 \
    docker.io/reanahub/reana-job-controller:0.95.0-alpha.7 \
    docker.io/reanahub/reana-message-broker:0.95.0-alpha.4 \
    docker.io/reanahub/reana-server:0.95.0-alpha.8 \
    docker.io/reanahub/reana-ui:0.95.0-alpha.6 \
    docker.io/reanahub/reana-workflow-controller:0.95.0-alpha.9 \
    docker.io/reanahub/reana-workflow-engine-cwl:0.95.0-alpha.7 \
    docker.io/reanahub/reana-workflow-engine-serial:0.95.0-alpha.7 \
    docker.io/reanahub/reana-workflow-engine-snakemake:0.95.0-alpha.7 \
    docker.io/reanahub/reana-workflow-engine-yadage:0.95.0-alpha.7 \
    docker.io/reanahub/reana-workflow-validator:0.95.0-alpha.2 \
    docker.io/reanahub/reana-dask-kubernetes-operator:0.95.0-alpha.5 \
    ghcr.io/cloudnative-pg/pgbouncer:1.26.1 \
    quay.io/jupyter/scipy-notebook:notebook-7.6.3 \
    quay.io/keycloak/keycloak:26.8.2-3; do
    run_cmd docker pull "$image"
    if [ "$kubernetes" == "kind" ]; then
        run_cmd kind load docker-image "$image"
    fi
done
