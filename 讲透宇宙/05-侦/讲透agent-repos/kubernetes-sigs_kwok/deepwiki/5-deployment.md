<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kwok · page 5 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/kwok/Chart.yaml](charts/kwok/Chart.yaml)
- [charts/kwok/conf/kwok.yaml](charts/kwok/conf/kwok.yaml)
- [charts/kwok/templates/flow_schema.yaml](charts/kwok/templates/flow_schema.yaml)
- [charts/kwok/templates/kwok.yaml](charts/kwok/templates/kwok.yaml)
- [charts/metrics-usage/Chart.yaml](charts/metrics-usage/Chart.yaml)
- [charts/stage-fast/Chart.yaml](charts/stage-fast/Chart.yaml)
- [hack/update-helm-charts.sh](hack/update-helm-charts.sh)
- [kustomize/kwok/deployment.yaml](kustomize/kwok/deployment.yaml)
- [kustomize/kwok/kustomization.yaml](kustomize/kwok/kustomization.yaml)
- [kustomize/kwok/kwok.yaml](kustomize/kwok/kwok.yaml)
- [kustomize/rbac/flow_schema.yaml](kustomize/rbac/flow_schema.yaml)
- [kustomize/rbac/kustomization.yaml](kustomize/rbac/kustomization.yaml)
- [site/content/en/docs/generated/kwok.md](site/content/en/docs/generated/kwok.md)
- [site/static/charts/index.yaml](site/static/charts/index.yaml)
- [test/e2e/kwok/single/kustomization.yaml](test/e2e/kwok/single/kustomization.yaml)

</details>



This document covers the various deployment methods available for KWOK (Kubernetes WithOut Kubelet), including container images, Helm charts, Kustomize manifests, and direct Kubernetes deployments. For information about cluster lifecycle management using `kwokctl`, see [Cluster Management](#4.1). For details about configuring KWOK's simulation behavior, see [Configuration System](#3).

## Overview

KWOK provides multiple deployment strategies to accommodate different environments and use cases:

- **Container Images**: Pre-built container images available from the official registry
- **Helm Charts**: Packaged charts for easy installation and configuration management
- **Kustomize Manifests**: Native Kubernetes manifests with customization capabilities
- **Direct Kubernetes Deployment**: Raw YAML manifests for manual deployment

```mermaid
graph TB
    subgraph "Deployment Methods"
        helm["Helm Charts"]
        kustomize["Kustomize Manifests"]
        direct["Direct Kubernetes Manifests"]
        container["Container Images"]
    end
    
    subgraph "Chart Repository"
        chart_repo["site/static/charts/index.yaml"]
        kwok_chart["charts/kwok/Chart.yaml"]
        metrics_chart["charts/metrics-usage/Chart.yaml"]
        stage_chart["charts/stage-fast/Chart.yaml"]
    end
    
    subgraph "Kustomize Resources"
        kust_main["kustomize/kwok/kustomization.yaml"]
        deployment["kustomize/kwok/deployment.yaml"]
        config["kustomize/kwok/kwok.yaml"]
        rbac["kustomize/rbac/"]
    end
    
    subgraph "Runtime Target"
        k8s_cluster["Kubernetes Cluster"]
    end
    
    helm --> chart_repo
    chart_repo --> kwok_chart
    chart_repo --> metrics_chart
    chart_repo --> stage_chart
    
    kustomize --> kust_main
    kust_main --> deployment
    kust_main --> config
    kust_main --> rbac
    
    kwok_chart --> k8s_cluster
    metrics_chart --> k8s_cluster
    stage_chart --> k8s_cluster
    kust_main --> k8s_cluster
    direct --> k8s_cluster
    
    container --> deployment
```

**Deployment Architecture Overview**

Sources: [site/static/charts/index.yaml:1-274](), [charts/kwok/Chart.yaml:1-17](), [kustomize/kwok/kustomization.yaml:1-24](), [kustomize/kwok/deployment.yaml:1-63]()

## Container Images

KWOK uses the official container image `registry.k8s.io/kwok/kwok` for deployment. The image is referenced in both Kustomize and Helm deployments.

### Image Configuration

The primary container image configuration is defined in the Kubernetes deployment manifest:

| Property | Value | Description |
|----------|-------|-------------|
| Image | `registry.k8s.io/kwok/kwok` | Official KWOK controller image |
| Pull Policy | `IfNotPresent` | Image pull strategy |
| Port | 10247 | Health check and node port |

The deployment uses environment variables for dynamic configuration:

```yaml
env:
- name: POD_IP
  valueFrom:
    fieldRef:
      fieldPath: status.podIP
- name: HOST_IP
  valueFrom:
    fieldRef:
      fieldPath: status.hostIP
```

Health checks are configured with startup, liveness, and readiness probes all targeting the `/healthz` endpoint on port 10247.

Sources: [kustomize/kwok/deployment.yaml:10-51](), [test/e2e/kwok/single/kustomization.yaml:4-7]()

## Helm Chart Repository

KWOK maintains a Helm chart repository with multiple chart types available for different deployment scenarios.

```mermaid
graph LR
    subgraph "Chart Repository Structure"
        index["index.yaml"]
        kwok_entries["kwok chart entries"]
        metrics_entries["metrics-usage chart entries"]
        stage_entries["stage-fast chart entries"]
    end
    
    subgraph "Chart Versions"
        v020["v0.2.0 (appVersion v0.7.0)"]
        v012["v0.1.2 (appVersion v0.6.1)"]
        v011["v0.1.1 (appVersion v0.6.1)"]
        v010["v0.1.0 (appVersion v0.6.0)"]
    end
    
    subgraph "Chart Types"
        main_chart["kwok - Main Controller"]
        metrics_chart["metrics-usage - Metrics Policy"]
        stage_chart["stage-fast - Stage Policies"]
    end
    
    index --> kwok_entries
    index --> metrics_entries
    index --> stage_entries
    
    kwok_entries --> v020
    kwok_entries --> v012
    kwok_entries --> v011
    kwok_entries --> v010
    
    main_chart --> kwok_entries
    metrics_chart --> metrics_entries
    stage_chart --> stage_entries
```

**Helm Chart Repository Structure**

### Available Charts

| Chart Name | Description | Latest Version | App Version |
|------------|-------------|----------------|-------------|
| `kwok` | Main KWOK controller | 0.2.0 | v0.7.0 |
| `metrics-usage` | Default metrics usage policy | 0.2.0 | v0.7.0 |
| `stage-fast` | Default stage policy | 0.2.0 | v0.7.0 |

### Chart Synchronization

The Helm charts are automatically synchronized from Kustomize manifests using the update script at [hack/update-helm-charts.sh:1-88](). This script performs several key transformations:

- **Template Conversion**: Converts static Kubernetes manifests to Helm templates using `sync_object_to_chart` function
- **Metadata Templating**: Replaces hardcoded names with Helm template expressions
- **Stage Processing**: Handles stage configurations with `sync_stage_to_chart` function for proper template escaping

Sources: [site/static/charts/index.yaml:1-274](), [charts/kwok/Chart.yaml:1-17](), [charts/metrics-usage/Chart.yaml:1-18](), [charts/stage-fast/Chart.yaml:1-18](), [hack/update-helm-charts.sh:24-85]()

## Kustomize Deployment

KWOK provides comprehensive Kustomize manifests for deployment with customization capabilities.

### Kustomization Structure

The main Kustomize configuration combines multiple resource types:

```yaml
resources:
- ../crd
- ../rbac
- service.yaml
- deployment.yaml

configMapGenerator:
- name: kwok
  namespace: kube-system
  files:
  - kwok.yaml
```

### Resource Organization

```mermaid
graph TB
    subgraph "Kustomize Resources"
        main_kust["kustomization.yaml"]
        deployment_res["deployment.yaml"]
        service_res["service.yaml"]
        config_res["kwok.yaml"]
    end
    
    subgraph "Referenced Resources"
        crd_dir["../crd/"]
        rbac_dir["../rbac/"]
    end
    
    subgraph "RBAC Components"
        sa["service_account.yaml"]
        role["role.yaml"]
        rb["role_binding.yaml"]
        fs["flow_schema.yaml"]
    end
    
    subgraph "Generated Resources"
        configmap["ConfigMap: kwok"]
        labels["Labels: app=kwok-controller"]
    end
    
    main_kust --> deployment_res
    main_kust --> service_res
    main_kust --> config_res
    main_kust --> crd_dir
    main_kust --> rbac_dir
    
    rbac_dir --> sa
    rbac_dir --> role
    rbac_dir --> rb
    rbac_dir --> fs
    
    main_kust --> configmap
    main_kust --> labels
```

**Kustomize Resource Dependencies**

### Configuration Management

The `KwokConfiguration` is embedded as a ConfigMap with key settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `manageAllNodes` | false | Node management scope |
| `manageNodesWithAnnotationSelector` | `kwok.x-k8s.io/node=fake` | Target fake nodes |
| `nodePort` | 10247 | Health check port |
| `cidr` | `10.0.0.1/24` | Pod IP range |
| `nodeLeaseDurationSeconds` | 40 | Node heartbeat interval |

Sources: [kustomize/kwok/kustomization.yaml:1-24](), [kustomize/kwok/kwok.yaml:1-31](), [kustomize/rbac/kustomization.yaml:1-8]()

## RBAC and Security

KWOK requires comprehensive RBAC permissions to simulate Kubernetes resources effectively.

### Service Account Configuration

The KWOK controller runs with a dedicated service account that has cluster-wide permissions through a `ClusterRole` and `ClusterRoleBinding`.

### Flow Schema Configuration

A `FlowSchema` resource provides API server request prioritization:

```yaml
spec:
  priorityLevelConfiguration:
    name: exempt
  matchingPrecedence: 1000
  rules:
  - resourceRules:
    - apiGroups: ['*']
      clusterScope: true
      resources: ['*']
      verbs: ['*']
```

This configuration ensures KWOK operations are not throttled by API server flow control.

Sources: [kustomize/rbac/flow_schema.yaml:1-30](), [charts/kwok/templates/flow_schema.yaml:1-32]()

## Deployment Configuration

The core deployment configuration defines how the KWOK controller runs within Kubernetes.

### Container Specification

```mermaid
graph LR
    subgraph "Container Configuration"
        image["registry.k8s.io/kwok/kwok"]
        args["--config=/root/.kwok/kwok.yaml<br/>--node-ip=$(POD_IP)"]
        env["POD_IP, HOST_IP"]
        probes["Startup, Liveness, Readiness"]
        volumes["kwok-config ConfigMap"]
    end
    
    subgraph "Health Monitoring"
        startup["startupProbe: /healthz:10247"]
        liveness["livenessProbe: /healthz:10247"]
        readiness["readinessProbe: /healthz:10247"]
    end
    
    subgraph "Configuration Mounting"
        configmap_vol["ConfigMap: kwok"]
        mount_path["/root/.kwok/kwok.yaml"]
    end
    
    image --> args
    args --> env
    env --> probes
    probes --> volumes
    
    probes --> startup
    probes --> liveness
    probes --> readiness
    
    volumes --> configmap_vol
    configmap_vol --> mount_path
```

**Container Configuration Dependencies**

### Resource Requirements

The deployment is configured for single replica operation with the following characteristics:

- **Replica Count**: 1 (single controller instance)
- **Restart Policy**: Always
- **Service Account**: `kwok-controller`
- **Namespace**: `kube-system` (default)

### Configuration Volume Mounting

The `KwokConfiguration` is mounted from a ConfigMap:

- **Volume Name**: `kwok-config`
- **Mount Path**: `/root/.kwok/kwok.yaml`
- **Source**: ConfigMap named `kwok`
- **Read Only**: true

Sources: [kustomize/kwok/deployment.yaml:1-63](), [charts/kwok/conf/kwok.yaml:1-31](), [charts/kwok/templates/kwok.yaml:1-11]()

---

