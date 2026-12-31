#!/bin/bash
#
# This file is part of REANA.
# Copyright (C) 2025, 2026 CERN.
#
# REANA is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

# Kueue Management Script
# Install, configure, or remove a single Kueue cluster

set -e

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

# Colours for the items and events of the status report.
if [ "$STDOUT_COLOUR" = true ]; then
    BLUE=$'\033[34m'
    GREEN=$'\033[32m'
    YELLOW=$'\033[33m'
    RED=$'\033[31m'
    NC=$'\033[0m'
else
    BLUE='' GREEN='' YELLOW='' RED='' NC=''
fi

# Default config for configure command
BATCH_CPU=2
BATCH_MEMORY=3Gi
JOB_CPU=4
JOB_MEMORY=7Gi

# Default config for monitor command
MONITOR_REFRESH_INTERVAL_SECS=3

# Default config for remove command
REMOVE_ALL=false
REMOVE_WORKLOADS=false
REMOVE_RESOURCES=false
REMOVE_KUEUE=false

# Print a plain detail line
print_info() {
    printf '%s\n' "$1"
}

# Print an indented item, optionally in the colour $2
print_item() {
    printf '  %s%s%s\n' "${2:-}" "$1" "$NC"
}

# Check if Kueue is installed
is_kueue_installed() {
    kubectl get namespace kueue-system &>/dev/null
}

# Wait for resource cleanup with timeout
wait_for_cleanup() {
    local resource_type="$1"
    local namespace_flag="$2"
    local timeout=30
    local count=0

    print_info "Waiting for $resource_type cleanup..."
    while [ $count -lt $timeout ]; do
        if [ "$(kubectl get "$resource_type" ${namespace_flag:+$namespace_flag} --no-headers 2>/dev/null | wc -l)" -eq 0 ]; then
            return 0
        fi
        sleep 1
        ((count++))
    done
    return 1
}

# Delete resources with error handling
delete_resources() {
    local resource_type="$1"
    local namespace_flag="$2"

    # Delete all resources of this type
    kubectl get "$resource_type" ${namespace_flag:+$namespace_flag} --no-headers 2>/dev/null | while read -r namespace_or_name name_or_rest rest; do
        if [[ "$namespace_flag" == "-A" ]]; then
            local ns_arg="-n $namespace_or_name"
            local name="$name_or_rest"
        else
            local ns_arg=""
            local name="$namespace_or_name"
        fi

        run_cmd kubectl delete "$resource_type" "$name" ${ns_arg:+$ns_arg} --ignore-not-found=true --timeout=20s
    done
}

# Force delete resources
force_delete_resources() {
    local resource_type="$1"
    local namespace_flag="$2"

    print_command "kubectl get $resource_type${namespace_flag:+ $namespace_flag} --no-headers"
    kubectl get "$resource_type" ${namespace_flag:+$namespace_flag} --no-headers 2>/dev/null | while read -r namespace_or_name name_or_rest rest; do
        if [[ "$namespace_flag" == "-A" ]]; then
            local ns_arg="-n $namespace_or_name"
            local name="$name_or_rest"
        else
            local ns_arg=""
            local name="$namespace_or_name"
        fi

        print_command "kubectl patch $resource_type $name${ns_arg:+ $ns_arg} --type merge --patch '{\"metadata\":{\"finalizers\":[]}}'"
        kubectl patch "$resource_type" "$name" ${ns_arg:+$ns_arg} --type merge --patch '{"metadata":{"finalizers":[]}}' 2>/dev/null || true
        print_command "kubectl delete $resource_type $name${ns_arg:+ $ns_arg} --force --grace-period=0 --ignore-not-found=true"
        kubectl delete "$resource_type" "$name" ${ns_arg:+$ns_arg} --force --grace-period=0 --ignore-not-found=true 2>/dev/null || true
    done
}

# Count and display resources
count_and_display_resources() {
    local resource_type="$1"
    local namespace_flag="$2"
    local display_name="$3"
    local absence_style="${4:-success}"

    local raw_count
    raw_count=$(kubectl get "$resource_type" ${namespace_flag:+$namespace_flag} --no-headers 2>/dev/null | wc -l)

    # Trim the raw count output
    local count
    count=$(echo "$raw_count" | tr -d '[:space:]')

    if [ "$count" -gt 0 ]; then
        print_info "$display_name ($count found):"
        kubectl get "$resource_type" ${namespace_flag:+$namespace_flag} --no-headers 2>/dev/null | while read -r line; do
            print_item "$line"
        done
        return 0 # Success - resources found
    else
        if [ "$absence_style" = "info" ]; then
            print_info "No $display_name found"
        else
            print_success "No $display_name found"
        fi
        return 1 # No resources found
    fi
}

# Comprehensive resource verification
verify_kueue_resources() {
    local mode="$1" # "check" or "final"

    if [ "$mode" = "final" ]; then
        print_heading "Final verification of Kueue resources..."
    else
        print_heading "Checking Kueue resources..."
    fi

    local has_resources=false

    # Check each resource type
    if count_and_display_resources "clusterqueues.kueue.x-k8s.io" "" "ClusterQueues"; then
        has_resources=true
    fi

    if count_and_display_resources "localqueues.kueue.x-k8s.io" "-A" "LocalQueues"; then
        has_resources=true
    fi

    if count_and_display_resources "resourceflavors.kueue.x-k8s.io" "" "ResourceFlavors"; then
        has_resources=true
    fi

    if count_and_display_resources "workloads.kueue.x-k8s.io" "-A" "Workloads" "info"; then
        has_resources=true
    fi

    # Return whether resources were found
    if [ "$has_resources" = "true" ]; then
        return 0 # Resources found
    else
        return 1 # No resources found
    fi
}

# Install Kueue
install_kueue() {
    if is_kueue_installed; then
        print_success "Kueue is already installed"
        return 0
    fi

    print_heading "Installing Kueue..."
    run_cmd helm install kueue oci://registry.k8s.io/kueue/charts/kueue \
        --version=0.17.0 \
        --namespace kueue-system \
        --create-namespace
    run_cmd kubectl rollout status deployment/kueue-controller-manager \
        -n kueue-system --timeout=300s
    # On first boot the controller may crash before the apiserver has cached the
    # CRD conversion webhook configuration, causing a bootstrapping deadlock.
    # Detect CrashLoopBackOff and delete the pod once to trigger a clean restart.
    sleep 5
    local pod
    pod=$(kubectl get pod -n kueue-system -l app.kubernetes.io/name=kueue \
        -o jsonpath='{.items[0].metadata.name}' 2>/dev/null)
    local restarted=false
    if kubectl get pod -n kueue-system "$pod" \
        -o jsonpath='{.status.containerStatuses[0].state.waiting.reason}' 2>/dev/null |
        grep -q "CrashLoopBackOff\|Error"; then
        print_warning "Controller crashed on first boot (known bootstrapping issue) — restarting..."
        kubectl delete pod -n kueue-system "$pod" 2>/dev/null
        restarted=true
    fi
    # Wait for the cert-rotator to patch the CRD conversion webhook caBundle.
    # The webhook fails with "x509: unknown authority" until the
    # cert-rotator updates the CRD spec.
    print_heading "Waiting for webhook certificates to propagate..."
    local timeout=60
    local count=0
    until kubectl get crd clusterqueues.kueue.x-k8s.io \
        -o jsonpath='{.spec.conversion.webhook.clientConfig.caBundle}' 2>/dev/null | grep -q .; do
        sleep 1
        ((count++))
        [ $count -ge $timeout ] && break
    done
    if [ $count -ge $timeout ]; then
        print_warning "Webhook may not be ready yet — configure may fail if run immediately."
    fi
    # If the pod was restarted, wait for it to become ready again
    if [ "$restarted" = "true" ]; then
        run_cmd kubectl rollout status deployment/kueue-controller-manager \
            -n kueue-system --timeout=120s
    fi

    # Use `check_crds_installed "false"` to verify installation
    if check_crds_installed "check"; then
        print_success "Kueue installed successfully"
    else
        print_error "Kueue was installed, but some CRDs are missing. Please run '$0 remove' and try installing again."
    fi
}

# Configure Kueue
configure_kueue() {
    if ! is_kueue_installed; then
        print_error "Kueue is not installed. Please run 'install' command first."
        return 1
    fi

    print_heading "Applying Kueue resource manifests..."
    print_info "Batch : ${BATCH_CPU} CPU | ${BATCH_MEMORY} memory"
    print_info "Job   : ${JOB_CPU} CPU | ${JOB_MEMORY} memory"

    print_command "kubectl apply -f -"
    cat <<EOF | kubectl apply -f -
---
apiVersion: kueue.x-k8s.io/v1beta2
kind: ResourceFlavor
metadata:
  name: "default-flavor"
---
apiVersion: kueue.x-k8s.io/v1beta2
kind: LocalQueue
metadata:
  namespace: "default"
  name: "local-queue-batch"
spec:
  clusterQueue: "cluster-queue-reana-run-batch"
---
apiVersion: kueue.x-k8s.io/v1beta2
kind: ClusterQueue
metadata:
  name: "cluster-queue-reana-run-batch"
spec:
  namespaceSelector: {}
  resourceGroups:
  - coveredResources: ["cpu", "memory"]
    flavors:
    - name: "default-flavor"
      resources:
      - name: "cpu"
        nominalQuota: ${BATCH_CPU}
      - name: "memory"
        nominalQuota: ${BATCH_MEMORY}
---
apiVersion: kueue.x-k8s.io/v1beta2
kind: LocalQueue
metadata:
  namespace: "default"
  name: "local-queue-job"
spec:
  clusterQueue: "cluster-queue-reana-run-job"
---
apiVersion: kueue.x-k8s.io/v1beta2
kind: ClusterQueue
metadata:
  name: "cluster-queue-reana-run-job"
spec:
  namespaceSelector: {}
  resourceGroups:
  - coveredResources: ["cpu", "memory"]
    flavors:
    - name: "default-flavor"
      resources:
      - name: "cpu"
        nominalQuota: ${JOB_CPU}
      - name: "memory"
        nominalQuota: ${JOB_MEMORY}
EOF

    print_info "ClusterQueue, LocalQueue, and ResourceFlavor applied"
    sleep 2
    verify_kueue_resources "check"
    print_success "Kueue resources verified"
}

# Handle workload removal/preservation
remove_workloads() {
    local workload_count
    workload_count=$(kubectl get workloads.kueue.x-k8s.io -A --no-headers 2>/dev/null | wc -l)

    print_heading "Removing active Kueue workloads and associated jobs..."

    if [ "$workload_count" -gt 0 ]; then
        print_info "Found $workload_count workload(s), removing workloads and their parent jobs..."
        count_and_display_resources "workloads.kueue.x-k8s.io" "-A" "Active workloads"

        # First, find and remove the associated Jobs to prevent workload recreation
        print_info "Identifying and removing parent Jobs..."
        kubectl get jobs -A -o json 2>/dev/null | jq -r '.items[] | select(.metadata.labels["kueue.x-k8s.io/queue-name"] != null or .metadata.annotations["kueue.x-k8s.io/queue-name"] != null) | "\(.metadata.namespace) \(.metadata.name)"' | while read -r namespace job_name; do
            if [ -n "$namespace" ] && [ -n "$job_name" ]; then
                run_cmd kubectl delete job "$job_name" -n "$namespace" --ignore-not-found=true --timeout=30s
            fi
        done

        # Also remove any jobs that might have workloads associated (broader search)
        kubectl get workloads.kueue.x-k8s.io -A --no-headers 2>/dev/null | while read -r namespace workload_name rest; do
            # Extract potential job name from workload name (workloads are often named after their jobs)
            # Common pattern: job-<jobname>-<hash> becomes workload job-<jobname>-<hash>-<suffix>
            local potential_job_name
            if [[ "$workload_name" =~ ^(.+)-[a-f0-9]{5}$ ]]; then
                potential_job_name="${BASH_REMATCH[1]}"
            elif [[ "$workload_name" =~ ^(.+)-[a-f0-9]{8,}$ ]]; then
                potential_job_name="${BASH_REMATCH[1]}"
            else
                potential_job_name="$workload_name"
            fi

            # Check if a job with this name exists
            if kubectl get job "$potential_job_name" -n "$namespace" &>/dev/null; then
                run_cmd kubectl delete job "$potential_job_name" -n "$namespace" --ignore-not-found=true --timeout=30s
            fi
        done

        # Now delete the workloads themselves
        print_info "Removing workloads..."
        delete_resources "workloads.kueue.x-k8s.io" "-A"

        # Wait for workload cleanup
        print_info "Waiting for workload and job cleanup..."
        local cleanup_timeout=60
        local count=0
        while [ $count -lt $cleanup_timeout ]; do
            local remaining_workloads
            remaining_workloads=$(kubectl get workloads.kueue.x-k8s.io -A --no-headers 2>/dev/null | wc -l)
            local remaining_kueue_jobs
            remaining_kueue_jobs=$(kubectl get jobs -A -o json 2>/dev/null | jq -r '.items[] | select(.metadata.labels["kueue.x-k8s.io/queue-name"] != null or .metadata.annotations["kueue.x-k8s.io/queue-name"] != null)' 2>/dev/null | jq -s length 2>/dev/null || echo "0")

            if [ "$remaining_workloads" -eq 0 ] && [ "$remaining_kueue_jobs" -eq 0 ]; then
                break
            fi

            if [ $((count % 10)) -eq 0 ]; then
                print_info "Still waiting... Workloads: $remaining_workloads, Kueue Jobs: $remaining_kueue_jobs"
            fi

            sleep 1
            ((count++))
        done

        # Force cleanup if needed
        local remaining
        remaining=$(kubectl get workloads.kueue.x-k8s.io -A --no-headers 2>/dev/null | wc -l)

        if [ "$remaining" -gt 0 ]; then
            print_warning "Some workloads still exist, forcing deletion..."
            force_delete_resources "workloads.kueue.x-k8s.io" "-A"

            # Force delete any remaining Kueue jobs
            kubectl get jobs -A -o json 2>/dev/null | jq -r '.items[] | select(.metadata.labels["kueue.x-k8s.io/queue-name"] != null or .metadata.annotations["kueue.x-k8s.io/queue-name"] != null) | "\(.metadata.namespace) \(.metadata.name)"' | while read -r namespace job_name; do
                if [ -n "$namespace" ] && [ -n "$job_name" ]; then
                    print_info "Force deleting Job $job_name in namespace $namespace..."
                    kubectl patch job "$job_name" -n "$namespace" --type merge --patch '{"metadata":{"finalizers":[]}}' 2>/dev/null || true
                    kubectl delete job "$job_name" -n "$namespace" --force --grace-period=0 --ignore-not-found=true 2>/dev/null || true
                fi
            done
        fi

        # Final check
        remaining=$(kubectl get workloads.kueue.x-k8s.io -A --no-headers 2>/dev/null | wc -l)
        local remaining_jobs
        remaining_jobs=$(kubectl get jobs -A -o json 2>/dev/null | jq -r '.items[] | select(.metadata.labels["kueue.x-k8s.io/queue-name"] != null or .metadata.annotations["kueue.x-k8s.io/queue-name"] != null)' 2>/dev/null | jq -s length 2>/dev/null || echo "0")

        if [ "$remaining" -eq 0 ] && [ "$remaining_jobs" -eq 0 ]; then
            print_info "All workloads and associated jobs removed"
        else
            print_warning "$remaining workloads and $remaining_jobs Kueue jobs still exist after cleanup"
            if [ "$remaining" -gt 0 ]; then
                print_info "Remaining workloads:"
                kubectl get workloads.kueue.x-k8s.io -A 2>/dev/null || true
            fi
            if [ "$remaining_jobs" -gt 0 ]; then
                print_info "Remaining Kueue jobs:"
                kubectl get jobs -A -o json 2>/dev/null | jq -r '.items[] | select(.metadata.labels["kueue.x-k8s.io/queue-name"] != null or .metadata.annotations["kueue.x-k8s.io/queue-name"] != null) | "\(.metadata.namespace)\t\(.metadata.name)"' 2>/dev/null || true
            fi
        fi
    else
        print_info "No active workloads found"
    fi
}

# Remove Kueue resources (queues, flavors, etc.)
remove_kueue_resources() {
    print_heading "Removing LocalQueues..."
    force_delete_resources "localqueues.kueue.x-k8s.io" "-A"

    print_heading "Removing ClusterQueues..."
    force_delete_resources "clusterqueues.kueue.x-k8s.io" ""

    print_heading "Removing ResourceFlavors..."
    force_delete_resources "resourceflavors.kueue.x-k8s.io" ""

    print_info "Kueue resources removed"
}

# Remove Kueue helm installation
remove_kueue_installation() {
    if ! is_kueue_installed; then
        print_info "Kueue is not installed, nothing to uninstall"
        return 0
    fi

    print_heading "Uninstalling Kueue..."
    # Announce the command here, as a timeout is handled below.
    print_command helm uninstall kueue -n kueue-system --wait --timeout 10s
    if ! helm uninstall kueue -n kueue-system --wait --timeout 10s; then
        # Check if error was a timeout
        if helm status kueue -n kueue-system >/dev/null 2>&1; then
            print_warning "Helm uninstall timed out, retrying again..."
            run_cmd helm uninstall kueue -n kueue-system --wait --timeout 10s
            print_info "Kueue uninstalled successfully"
        else
            print_info "Release already gone"
        fi
    fi

    print_heading "Removing Kueue namespace..."
    force_delete_resources "namespace" "kueue-system"

    # Wait for Kueue CRDs to be fully deleted. If stuck (e.g. finalizer not
    # cleared due to conversion webhook being gone), force-remove finalizers.
    print_heading "Waiting for Kueue CRDs to be fully deleted..."
    local kueue_crds
    kueue_crds=$(kubectl get crd -o name 2>/dev/null | grep kueue.x-k8s.io || true)
    for crd in $kueue_crds; do
        local timeout=30
        local count=0
        while kubectl get "$crd" &>/dev/null; do
            sleep 1
            ((count++))
            if [ $count -ge $timeout ]; then
                print_warning "$crd stuck terminating — force-removing finalizers..."
                run_cmd kubectl patch "$crd" -p '{"metadata":{"finalizers":[]}}' --type=merge
                break
            fi
        done
    done
}

# Main remove function with granular options
remove_kueue() {
    print_heading "Removing Kueue components..."

    # Determine what to remove based on flags
    local should_remove_workloads=$REMOVE_WORKLOADS
    local should_remove_resources=$REMOVE_RESOURCES
    local should_remove_kueue=$REMOVE_KUEUE

    # If --all is specified, remove everything
    if [ "$REMOVE_ALL" = "true" ]; then
        should_remove_workloads=true
        should_remove_resources=true
        should_remove_kueue=true
    fi

    # If no specific flags are set, default to the original behavior (remove all)
    if [ "$REMOVE_WORKLOADS" = "false" ] && [ "$REMOVE_RESOURCES" = "false" ] &&
        [ "$REMOVE_KUEUE" = "false" ] &&
        [ "$REMOVE_ALL" = "false" ]; then
        should_remove_workloads=true
        should_remove_resources=true
        should_remove_kueue=true
    fi

    # Remove workloads first if requested
    if [ "$should_remove_workloads" = "true" ]; then
        remove_workloads
    fi

    # Remove Kueue resources if requested
    if [ "$should_remove_resources" = "true" ]; then
        remove_kueue_resources
    fi

    # Remove Kueue installation if requested
    if [ "$should_remove_kueue" = "true" ]; then
        remove_kueue_installation
    fi

    # Final resource check if everything was supposed to be removed
    if [ "$should_remove_workloads" = "true" ] && [ "$should_remove_resources" = "true" ] &&
        [ "$should_remove_kueue" = "true" ]; then
        if verify_kueue_resources "final"; then
            print_warning "Some Kueue resources may still exist"
        else
            print_info "All Kueue resources removed"
        fi
    fi

    print_success "Kueue removal completed"
}

handle_remove() {
    # Build confirmation message based on what will be removed
    local confirm_msg="Are you sure you want to remove the following Kueue components?"
    local components=""

    # Determine what will be removed
    local will_remove_resources=$REMOVE_RESOURCES
    local will_remove_kueue=$REMOVE_KUEUE
    local will_remove_workloads=$REMOVE_WORKLOADS

    if [ "$REMOVE_ALL" = "true" ]; then
        will_remove_resources=true
        will_remove_kueue=true
        will_remove_workloads=true
    fi

    # If no specific flags, default to all
    if [ "$REMOVE_WORKLOADS" = "false" ] && [ "$REMOVE_RESOURCES" = "false" ] &&
        [ "$REMOVE_KUEUE" = "false" ] &&
        [ "$REMOVE_ALL" = "false" ]; then
        will_remove_resources=true
        will_remove_kueue=true
        will_remove_workloads=true
    fi

    # Build component list
    [ "$will_remove_resources" = "true" ] && components="${components}\n  Kueue resources (queues, flavors)"
    [ "$will_remove_kueue" = "true" ] && components="${components}\n  Kueue installation (Helm chart and namespace)"
    [ "$will_remove_workloads" = "true" ] && components="${components}\n  Workloads"

    echo -e "$confirm_msg$components"
    echo ""
    read -rp "Continue? (y/N): " CONFIRM
    if [[ "$CONFIRM" =~ ^[Yy]$ ]]; then
        remove_kueue
    else
        echo "Removal cancelled."
        exit 0
    fi
}

check_crds_installed() {
    local print_output="$1"

    local kueue_crds=("clusterqueues.kueue.x-k8s.io" "localqueues.kueue.x-k8s.io" "resourceflavors.kueue.x-k8s.io" "workloads.kueue.x-k8s.io")
    local crd_count=0

    for crd in "${kueue_crds[@]}"; do
        if kubectl get crd "$crd" &>/dev/null; then
            local version
            version=$(kubectl get crd "$crd" -o jsonpath='{.spec.versions[0].name}' 2>/dev/null || echo "unknown")
            if [ "$print_output" = "true" ]; then
                print_success "$crd (version: $version)"
            fi
            ((crd_count++))
        else
            if [ "$print_output" = "true" ]; then
                print_error "$crd - not found"
            fi
        fi
    done

    if [ $crd_count -eq ${#kueue_crds[@]} ]; then
        return 0
    else
        return 1
    fi
}

# Status check for Kueue
status_kueue() {
    print_heading "Kueue Status Report"
    echo ""

    # Check if Kueue is enabled in values.yaml
    print_heading "Configuration Check"
    local values_file="helm/reana/values.yaml"
    local kueue_enabled_in_config=false
    if [[ -f "$values_file" ]]; then
        if grep -q "kueue:" "$values_file" && grep -A1 "kueue:" "$values_file" | grep -q "enabled: true"; then
            print_success "Kueue is enabled in values.yaml"
            kueue_enabled_in_config=true
        else
            print_warning "Kueue is not enabled in values.yaml"
        fi
    else
        print_error "values.yaml file not found at $values_file"
    fi
    echo ""

    # Check Kueue installation
    print_heading "Installation Status"
    if is_kueue_installed; then
        print_success "Kueue is installed"

        # Check Helm release info
        if helm list -n kueue-system | grep -q kueue; then
            local version
            version=$(helm list -n kueue-system -o json | jq -r '.[] | select(.name=="kueue") | .app_version' 2>/dev/null || echo "unknown")
            print_info "Helm release found (version: $version)"
        else
            print_warning "Kueue namespace exists but Helm release not found"
        fi

        # Check pod status in kueue-system namespace
        print_info "Pod status in kueue-system:"
        kubectl get pods -n kueue-system --no-headers 2>/dev/null | while read -r name ready status age; do
            if [[ "$status" == "Running" ]]; then
                print_item "$name: $status ($ready ready)" "$GREEN"
            else
                print_item "$name: $status ($ready ready)" "$YELLOW"
            fi
        done
    else
        print_error "Kueue is not installed"
    fi
    echo ""

    # Check CRDs
    print_heading "Custom Resource Definitions (CRDs)"
    if check_crds_installed "true"; then
        print_success "All Kueue CRDs are present"
    else
        print_warning "Some Kueue CRDs are missing"
    fi
    echo ""

    # Check ResourceFlavors
    print_heading "ResourceFlavors"
    local rf_count
    rf_count=$(kubectl get resourceflavors.kueue.x-k8s.io --no-headers 2>/dev/null | wc -l)

    if [ "$rf_count" -gt 0 ]; then
        print_info "Found $rf_count ResourceFlavor(s):"
        kubectl get resourceflavors.kueue.x-k8s.io --no-headers 2>/dev/null | while read -r name age; do
            print_item "$name (age: $age)"
        done
    else
        print_warning "No ResourceFlavors found"
    fi
    echo ""

    # Check ClusterQueues
    print_heading "ClusterQueues"
    local cq_count
    cq_count=$(kubectl get clusterqueues.kueue.x-k8s.io --no-headers 2>/dev/null | wc -l)

    if [ "$cq_count" -gt 0 ]; then
        print_info "Found $cq_count ClusterQueue(s):"
        kubectl get clusterqueues.kueue.x-k8s.io -o custom-columns="NAME:.metadata.name,COHORT:.spec.cohort,PENDING:.status.pendingWorkloads,ADMITTED:.status.admittedWorkloads" --no-headers 2>/dev/null | while read -r line; do
            print_item "$line"
        done

        # Show resource quotas for each ClusterQueue
        echo ""
        print_info "Resource quotas per ClusterQueue:"
        kubectl get clusterqueues.kueue.x-k8s.io -o json 2>/dev/null | jq -r '.items[] | "\(.metadata.name): " + (.spec.resourceGroups[0].flavors[0].resources | map("\(.name)=\(.nominalQuota)") | join(", "))' | while read -r line; do
            print_item "$line"
        done
    else
        print_warning "No ClusterQueues found"
    fi
    echo ""

    # Check LocalQueues
    print_heading "LocalQueues"
    local lq_count
    lq_count=$(kubectl get localqueues.kueue.x-k8s.io -A --no-headers 2>/dev/null | wc -l)

    if [ "$lq_count" -gt 0 ]; then
        print_info "Found $lq_count LocalQueue(s):"
        kubectl get localqueues.kueue.x-k8s.io -A -o custom-columns="NAMESPACE:.metadata.namespace,NAME:.metadata.name,CLUSTERQUEUE:.spec.clusterQueue,PENDING:.status.pendingWorkloads,ADMITTED:.status.admittedWorkloads" --no-headers 2>/dev/null | while read -r line; do
            print_item "$line"
        done
    else
        print_warning "No LocalQueues found"
    fi
    echo ""

    # Check active Workloads
    print_heading "Active Workloads"
    local workload_count
    workload_count=$(kubectl get workloads.kueue.x-k8s.io -A --no-headers 2>/dev/null | wc -l)

    if [ "$workload_count" -gt 0 ]; then
        print_info "Found $workload_count active workload(s):"
        kubectl get workloads.kueue.x-k8s.io -A -o custom-columns="NAMESPACE:.metadata.namespace,NAME:.metadata.name,QUEUE:.spec.queueName,ADMITTED:.status.conditions[?(@.type=='Admitted')].status" --no-headers 2>/dev/null | while read -r line; do
            if [[ "$line" == *"True"* ]]; then
                print_item "$line" "$GREEN"
            else
                print_item "$line" "$YELLOW"
            fi
        done
    else
        print_info "No active workloads"
    fi
    echo ""

    # Check Kueue-managed Jobs
    print_heading "Kueue-managed Jobs"
    local kueue_jobs
    kueue_jobs=$(kubectl get jobs -A -o json 2>/dev/null | jq -r '.items[] | select(.metadata.labels["kueue.x-k8s.io/queue-name"] != null or .metadata.annotations["kueue.x-k8s.io/queue-name"] != null)' 2>/dev/null | jq -s length 2>/dev/null || echo "0")

    if [ "$kueue_jobs" -gt 0 ]; then
        print_info "Found $kueue_jobs Kueue-managed job(s):"
        kubectl get jobs -A -o json 2>/dev/null | jq -r '.items[] | select(.metadata.labels["kueue.x-k8s.io/queue-name"] != null or .metadata.annotations["kueue.x-k8s.io/queue-name"] != null) | "\(.metadata.namespace) \(.metadata.name) \(.metadata.labels["kueue.x-k8s.io/queue-name"] // .metadata.annotations["kueue.x-k8s.io/queue-name"] // "N/A") \(.status.conditions[-1].type // "Unknown")"' 2>/dev/null | while read -r namespace name queue status; do
            if [[ "$status" == "Complete" ]]; then
                print_item "$namespace/$name (queue: $queue, status: $status)" "$GREEN"
            elif [[ "$status" == "Failed" ]]; then
                print_item "$namespace/$name (queue: $queue, status: $status)" "$RED"
            else
                print_item "$namespace/$name (queue: $queue, status: $status)" "$YELLOW"
            fi
        done
    else
        print_info "No Kueue-managed jobs found"
    fi
    echo ""

    # Check recent Kueue events
    print_heading "Recent Kueue Events (last 10)"
    local events
    events=$(kubectl get events -A --field-selector reason=Admitted,reason=QuotaReserved,reason=Preempted,reason=Evicted --sort-by='.lastTimestamp' 2>/dev/null | tail -10)

    if [[ -n "$events" && "$events" != *"No resources found"* ]]; then
        echo "$events" | while IFS= read -r line; do
            if [[ "$line" == *"LAST SEEN"* ]]; then
                printf '%s%s%s\n' "$BLUE" "$line" "$NC"
            elif [[ "$line" == *"Admitted"* ]]; then
                printf '%s%s%s\n' "$GREEN" "$line" "$NC"
            elif [[ "$line" == *"Preempted"* || "$line" == *"Evicted"* ]]; then
                printf '%s%s%s\n' "$RED" "$line" "$NC"
            else
                printf '%s%s%s\n' "$YELLOW" "$line" "$NC"
            fi
        done
    else
        print_info "No recent Kueue events found"
    fi
    echo ""

    # Summary
    print_heading "Summary"
    if is_kueue_installed; then
        local rf_count cq_count lq_count wl_count
        rf_count=$(kubectl get resourceflavors.kueue.x-k8s.io --no-headers 2>/dev/null | wc -l || echo 0)
        rf_count=$(echo "$rf_count" | tr -d '[:space:]')

        cq_count=$(kubectl get clusterqueues.kueue.x-k8s.io --no-headers 2>/dev/null | wc -l || echo 0)
        cq_count=$(echo "$cq_count" | tr -d '[:space:]')

        lq_count=$(kubectl get localqueues.kueue.x-k8s.io -A --no-headers 2>/dev/null | wc -l || echo 0)
        lq_count=$(echo "$lq_count" | tr -d '[:space:]')

        wl_count=$(kubectl get workloads.kueue.x-k8s.io -A --no-headers 2>/dev/null | wc -l || echo 0)
        wl_count=$(echo "$wl_count" | tr -d '[:space:]')

        if [ "$rf_count" -gt 0 ] && [ "$cq_count" -gt 0 ] && [ "$lq_count" -gt 0 ]; then
            if $kueue_enabled_in_config; then
                print_success "Kueue is installed, enabled in config, and configured with $rf_count ResourceFlavor(s), $cq_count ClusterQueue(s), and $lq_count LocalQueue(s)"
            else
                print_warning "Kueue is installed and configured but NOT enabled in values.yaml so Kueue will not be used. Enable it and redeploy your cluster to use Kueue."
            fi

            if [ "$wl_count" -gt 0 ]; then
                print_info "Currently processing $wl_count workload(s)"
            else
                print_info "No active workloads"
            fi
        elif [ "$rf_count" -eq 0 ] || [ "$cq_count" -eq 0 ] || [ "$lq_count" -eq 0 ]; then
            print_warning "Kueue is installed but not fully configured (missing queues or flavors)"
        fi
    else
        print_error "Kueue is not installed"
        print_info "Run '$0 install' to install Kueue" >&2
    fi
}

# Monitor Kueue
monitor_kueue() {
    while true; do
        clear
        print_heading "Kueue workload monitoring at $(date -u +%Y-%m-%dT%H:%M:%SZ)"
        echo
        print_heading "Kueue workloads"
        kubectl get workloads.kueue.x-k8s.io -A 2>/dev/null || echo "No workloads found"
        echo
        print_heading "Jobs with Kueue labels or annotations"
        kubectl get jobs -A -o json 2>/dev/null | jq -r '.items[] | select(.metadata.labels["kueue.x-k8s.io/queue-name"] != null or .metadata.annotations["kueue.x-k8s.io/queue-name"] != null) | "\(.metadata.namespace)\t\(.metadata.name)\t\(.metadata.labels["kueue.x-k8s.io/queue-name"] // .metadata.annotations["kueue.x-k8s.io/queue-name"] // "N/A")"' 2>/dev/null || echo "No Kueue-managed jobs"
        echo
        print_heading "Queue status"
        kubectl get localqueues.kueue.x-k8s.io,clusterqueues.kueue.x-k8s.io -A 2>/dev/null || echo "No queue resources found"
        echo
        print_heading "Recent Kueue events"
        kubectl get events -A --field-selector reason=Admitted,reason=QuotaReserved,reason=Preempted --sort-by='.lastTimestamp' 2>/dev/null | tail -5
        sleep "${MONITOR_REFRESH_INTERVAL_SECS}s"
    done
}

validate_num_greater_than_zero() {
    local value="$1"
    local param_name="$2"

    if [[ -z "$value" ]]; then
        print_error "$param_name cannot be empty"
        return 1
    fi

    if [[ ! "$value" =~ ^[0-9]+(\.[0-9]+)?$ ]]; then
        print_error "$param_name must be a valid number (e.g., '4', '2.5')"
        return 1
    fi

    if (($(echo "$value <= 0" | bc -l))); then
        print_error "$param_name must be greater than 0"
        return 1
    fi
}

# Validation functions (kept same as original)
validate_cpu() {
    local value="$1"
    local param_name="$2"

    validate_num_greater_than_zero "$value" "$param_name"

    if (($(echo "$value > 1000" | bc -l))); then
        print_warning "$param_name value ($value) seems unusually high"
    fi

    return 0
}

validate_memory() {
    local value="$1"
    local param_name="$2"

    if [[ -z "$value" ]]; then
        print_error "$param_name cannot be empty"
        return 1
    fi

    if [[ ! "$value" =~ ^[0-9]+(\.[0-9]+)?(E|P|T|G|M|K|Ei|Pi|Ti|Gi|Mi|Ki)?$ ]]; then
        print_error "$param_name must be in valid Kubernetes format"
        echo "  Valid examples: '1Gi', '512Mi', '2Ti', '1000000000' (bytes), '129e6' (bytes)" >&2
        echo "  Supported units: E, P, T, G, M, K | OR | Ei, Pi, Ti, Gi, Mi, Ki" >&2
        return 1
    fi

    if [[ "$value" =~ ^([0-9]+(\.[0-9]+)?)([A-Za-z]*)$ ]]; then
        local numeric_part="${BASH_REMATCH[1]}"
        local unit="${BASH_REMATCH[3]}"

        if (($(echo "$numeric_part <= 0" | bc -l))); then
            print_error "$param_name must be greater than 0"
            return 1
        fi

        case "$unit" in
        "Ei" | "E") multiplier="1000000000000000000" ;;
        "Pi" | "P") multiplier="1000000000000000" ;;
        "Ti" | "T") multiplier="1000000000000" ;;
        "Gi" | "G") multiplier="1000000000" ;;
        "Mi" | "M") multiplier="1000000" ;;
        "Ki" | "K") multiplier="1000" ;;
        "") multiplier="1" ;;
        *) multiplier="1" ;;
        esac

        local bytes
        bytes=$(echo "$numeric_part * $multiplier" | bc -l)
        local ten_ti
        ten_ti=$(echo "10 * 1000000000000" | bc -l)
        if (($(echo "$bytes > $ten_ti" | bc -l))); then
            print_warning "$param_name value ($value) seems unusually high"
        fi
    fi

    return 0
}

# Help
usage() {
    local command="$1"

    echo "A helper script to manage the optional Kueue workload system alongside REANA deployments."
    echo ""
    echo "IMPORTANT:"
    echo "This script is meant for development purposes only and should not be used in production."
    echo ""

    case "$command" in
    install)
        echo "USAGE:"
        echo "  $0 install [--help]"
        echo ""
        echo "DESCRIPTION:"
        echo "  Install Kueue via Helm"
        echo ""
        echo "OPTIONS:"
        echo "  --help, -h           : Display this help message"
        ;;
    configure)
        echo "USAGE:"
        echo "  $0 configure [OPTIONS] [--help]"
        echo ""
        echo "DESCRIPTION:"
        echo "  Configure queues, quotas, and flavors"
        echo ""
        echo "OPTIONS:"
        echo "  --batch-cpu          : Set batch queue CPU core quota (default: ${BATCH_CPU})"
        echo "  --batch-memory       : Set batch queue memory quota (default: ${BATCH_MEMORY})"
        echo "  --job-cpu            : Set job queue CPU quota (default: ${JOB_CPU})"
        echo "  --job-memory         : Set job queue memory quota (default: ${JOB_MEMORY})"
        echo "  --help, -h           : Display this help message"
        echo ""
        echo "RESOURCE QUOTA GUIDELINES:"
        echo "  Resource quotas represent the TOTAL resources available across your entire cluster"
        echo "  for each queue type, not per-node or per-pod limits."
        echo ""
        echo "  Example:"
        echo "    - Cluster: 5 nodes × 8 CPUs each = 40 total CPUs"
        echo "    - Allocation: 3 CPUs for batch jobs, 30 CPUs for regular jobs, (7 reserved for system)"
        ;;
    monitor)
        echo "USAGE:"
        echo "  $0 monitor [OPTIONS] [--help]"
        echo ""
        echo "DESCRIPTION:"
        echo "  Monitor active Kueue workloads and jobs"
        echo ""
        echo "OPTIONS:"
        echo "  --refresh-interval   : Set monitor refresh interval in seconds (default: ${MONITOR_REFRESH_INTERVAL_SECS}s)"
        echo "  --help, -h           : Display this help message"
        ;;
    remove)
        echo "USAGE:"
        echo "  $0 remove [OPTIONS] [--help]"
        echo ""
        echo "DESCRIPTION:"
        echo "  Remove Kueue components"
        echo ""
        echo "OPTIONS:"
        echo "  --all                : Remove all Kueue components (default if no specific flags)"
        echo "  --kueue              : Remove Kueue installation (Helm chart) only"
        echo "  --resources          : Remove Kueue resources (queues, flavors) only"
        echo "  --workloads          : Remove active workloads only"
        echo "  --help, -h           : Display this help message"
        ;;
    *)
        echo "USAGE:"
        echo "  $0 <command> [options]"
        echo ""
        echo "COMMANDS:"
        echo "  install              : Install Kueue via Helm"
        echo "  configure            : Configure queues, quotas, and flavors"
        echo "  monitor              : Monitor active Kueue workloads and jobs"
        echo "  remove               : Remove Kueue components"
        echo ""
        echo "GLOBAL OPTIONS:"
        echo "  --help, -h           : Show help for command or general usage"
        echo ""
        echo "EXAMPLES:"
        echo "  $0 install"
        echo "  $0 configure --batch-cpu 4 --job-memory 8Gi"
        echo "  $0 monitor --refresh-interval 5"
        echo "  $0 remove --kueue --resources"
        echo "  $0 remove --workloads"
        echo ""
        echo "PREREQUISITES:"
        echo "  - kubectl configured and connected to your cluster"
        echo "  - Helm 3.x installed"
        echo "  - Cluster admin permissions"
        echo "  - Internet access (for downloading Helm chart)"
        ;;
    esac
}

# Parse command and options
if [[ $# -eq 0 ]]; then
    print_error "Missing command."
    usage >&2
    exit 1
fi

COMMAND="$1"
shift

VALIDATION_ERRORS=0
HELP_REQUESTED=false

# Parse options based on command
while [[ $# -gt 0 ]]; do
    case $1 in
    --batch-cpu)
        if [[ "$COMMAND" != "configure" ]]; then
            print_error "--batch-cpu is only valid for the 'configure' command"
            VALIDATION_ERRORS=1
        elif [[ -z "$2" ]]; then
            print_error "--batch-cpu requires a value"
            VALIDATION_ERRORS=1
        else
            if validate_cpu "$2" "batch CPU"; then
                BATCH_CPU="$2"
            else
                VALIDATION_ERRORS=1
            fi
            shift
        fi
        ;;
    --batch-memory)
        if [[ "$COMMAND" != "configure" ]]; then
            print_error "--batch-memory is only valid for the 'configure' command"
            VALIDATION_ERRORS=1
        elif [[ -z "$2" ]]; then
            print_error "--batch-memory requires a value"
            VALIDATION_ERRORS=1
        else
            if validate_memory "$2" "batch memory"; then
                BATCH_MEMORY="$2"
            else
                VALIDATION_ERRORS=1
            fi
            shift
        fi
        ;;
    --job-cpu)
        if [[ "$COMMAND" != "configure" ]]; then
            print_error "--job-cpu is only valid for the 'configure' command"
            VALIDATION_ERRORS=1
        elif [[ -z "$2" ]]; then
            print_error "--job-cpu requires a value"
            VALIDATION_ERRORS=1
        else
            if validate_cpu "$2" "job CPU"; then
                JOB_CPU="$2"
            else
                VALIDATION_ERRORS=1
            fi
            shift
        fi
        ;;
    --job-memory)
        if [[ "$COMMAND" != "configure" ]]; then
            print_error "--job-memory is only valid for the 'configure' command"
            VALIDATION_ERRORS=1
        elif [[ -z "$2" ]]; then
            print_error "--job-memory requires a value"
            VALIDATION_ERRORS=1
        else
            if validate_memory "$2" "job memory"; then
                JOB_MEMORY="$2"
            else
                VALIDATION_ERRORS=1
            fi
            shift
        fi
        ;;
    --all)
        if [[ "$COMMAND" != "remove" ]]; then
            print_error "--all is only valid for the 'remove' command"
            VALIDATION_ERRORS=1
        else
            REMOVE_ALL=true
        fi
        ;;
    --workloads)
        if [[ "$COMMAND" != "remove" ]]; then
            print_error "--workloads is only valid for the 'remove' command"
            VALIDATION_ERRORS=1
        else
            REMOVE_WORKLOADS=true
        fi
        ;;
    --resources)
        if [[ "$COMMAND" != "remove" ]]; then
            print_error "--resources is only valid for the 'remove' command"
            VALIDATION_ERRORS=1
        else
            REMOVE_RESOURCES=true
        fi
        ;;
    --kueue)
        if [[ "$COMMAND" != "remove" ]]; then
            print_error "--kueue is only valid for the 'remove' command"
            VALIDATION_ERRORS=1
        else
            REMOVE_KUEUE=true
        fi
        ;;
    --refresh-interval)
        if [[ "$COMMAND" != "monitor" ]]; then
            print_error "--refresh-interval is only valid for the 'monitor' command"
            VALIDATION_ERRORS=1
        elif [[ -z "$2" ]]; then
            print_error "--refresh-interval requires a value"
            VALIDATION_ERRORS=1
        else
            if validate_num_greater_than_zero "$2" "refresh interval"; then
                MONITOR_REFRESH_INTERVAL_SECS="$2"
            else
                VALIDATION_ERRORS=1
            fi
            shift
        fi
        ;;
    --help | -h)
        HELP_REQUESTED=true
        ;;
    *)
        print_error "Unknown option: $1"
        echo "Use '--help' to see available options for the '$COMMAND' command" >&2
        exit 1
        ;;
    esac
    shift
done

# Handle help request
if [[ "$HELP_REQUESTED" = true ]]; then
    usage "$COMMAND"
    exit 0
fi

# Exit if validation errors occurred
if [[ $VALIDATION_ERRORS -eq 1 ]]; then
    echo "" >&2
    echo "Please fix the validation errors above and try again." >&2
    echo "Use '$0 $COMMAND --help' to see available options." >&2
    exit 1
fi

# Execute command
case $COMMAND in
install)
    install_kueue
    ;;
configure)
    configure_kueue
    ;;
monitor)
    monitor_kueue
    ;;
remove)
    handle_remove
    ;;
status)
    status_kueue
    ;;
help | h | --help | -h)
    usage
    ;;
*)
    print_error "Unknown command: $COMMAND"
    echo "" >&2
    usage >&2
    exit 1
    ;;
esac
