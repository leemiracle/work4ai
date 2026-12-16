<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 4 Kubernetes Integration · fetched 2026-11-19 -->

# Kubernetes Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/config.rst](docs/source/reference/config.rst)
- [sky/authentication.py](sky/authentication.py)
- [sky/catalog/kubernetes_catalog.py](sky/catalog/kubernetes_catalog.py)
- [sky/clouds/kubernetes.py](sky/clouds/kubernetes.py)
- [sky/models.py](sky/models.py)
- [sky/provision/kubernetes/instance.py](sky/provision/kubernetes/instance.py)
- [sky/provision/kubernetes/utils.py](sky/provision/kubernetes/utils.py)
- [sky/server/requests/continue_condition.py](sky/server/requests/continue_condition.py)
- [sky/skylet/constants.py](sky/skylet/constants.py)
- [sky/templates/kubernetes-ray.yml.j2](sky/templates/kubernetes-ray.yml.j2)
- [sky/utils/command_runner.py](sky/utils/command_runner.py)
- [sky/utils/command_runner.pyi](sky/utils/command_runner.pyi)
- [sky/utils/schemas.py](sky/utils/schemas.py)
- [tests/unit_tests/kubernetes/test_kubernetes_utils.py](tests/unit_tests/kubernetes/test_kubernetes_utils.py)
- [tests/unit_tests/kubernetes/test_provision.py](tests/unit_tests/kubernetes/test_provision.py)
- [tests/unit_tests/test_sky/clouds/test_kubernetes.py](tests/unit_tests/test_sky/clouds/test_kubernetes.py)
- [tests/unit_tests/test_sky/provision/test_provisioner_pause.py](tests/unit_tests/test_sky/provision/test_provisioner_pause.py)
- [tests/unit_tests/test_sky/utils/test_command_runner.py](tests/unit_tests/test_sky/utils/test_command_runner.py)

</details>



## Overview

SkyPilot's Kubernetes integration allows users to run AI workloads on Kubernetes clusters as if they were a cloud provider. SkyPilot treats each Kubernetes context as a cloud "region" and provisions Ray clusters as a set of pods (Head and Workers). This abstraction enables seamless multi-cloud workflows where tasks can failover from public clouds to on-premises Kubernetes or vice versa.

**Key capabilities:**
- **Multi-context support**: Manage multiple Kubernetes clusters simultaneously by treating contexts as regions. [sky/clouds/kubernetes.py:168-228]()
- **GPU/TPU detection**: Automatic discovery of accelerators via multiple labeling schemes (GKE, Karpenter, NVIDIA GFD). [sky/provision/kubernetes/utils.py:360-720]()
- **High-performance networking**: Support for GPUDirect-TCPX, RDMA, and InfiniBand (Nebius, CoreWeave, AWS EFA, OCI RoCE). [sky/provision/kubernetes/utils.py:76-118]()
- **Autoscaler integration**: Support for GKE and Karpenter to dynamically provision nodes, with intelligent timeout extensions when scale-up is detected via `TriggeredScaleUp` events. [sky/provision/kubernetes/instance.py:45-57](), [sky/provision/kubernetes/utils.py:774-952]()
- **Storage**: Integration with Kubernetes PersistentVolumeClaims (PVC), ephemeral storage, and FUSE-based mounting. [sky/provision/kubernetes/volume.py:1-60](), [sky/templates/kubernetes-ray.yml.j2:43-49]()
- **High-availability**: Support for HA controller deployments using Kubernetes Deployments and persistent volumes. [sky/provision/kubernetes/utils.py:66-71]()

Sources: [sky/clouds/kubernetes.py:1-50](), [sky/provision/kubernetes/utils.py:1-120](), [sky/provision/kubernetes/instance.py:1-60]()

---

## Architecture Overview

The integration maps SkyPilot's VM-based orchestration concepts onto Kubernetes native resources.

### System Mapping

| SkyPilot Entity | Kubernetes Entity | Code Entity |
|:---:|:---:|:---:|
| Cloud Region | Kubeconfig Context | `Kubernetes.existing_allowed_contexts()` [sky/clouds/kubernetes.py:168]() |
| VM Instance | Pod | `_create_pods()` in `sky/provision/kubernetes/instance.py` |
| Cluster | Head + Worker Pods | `sky/templates/kubernetes-ray.yml.j2` |
| Instance Type | Virtual Resource Spec | `KubernetesInstanceType` [sky/clouds/kubernetes.py:1510]() |
| Security Group | Service / NetworkPolicy | `network_utils.py` |

### Code Entity Space to Kubernetes Space

The following diagram bridges SkyPilot's internal provisioning logic with the Kubernetes resources it manages.

```mermaid
graph TB
    subgraph "SkyPilot Logic (Code Entity Space)"
        K8sCloud["Kubernetes Cloud Class<br/>sky/clouds/kubernetes.py"]
        Provisioner["Provisioner<br/>sky/provision/kubernetes/instance.py"]
        NetworkUtils["Network Utils<br/>sky/provision/kubernetes/network_utils.py"]
        Template["Jinja2 Template<br/>sky/templates/kubernetes-ray.yml.j2"]
        Auth["Authentication<br/>sky/authentication.py"]
    end

    subgraph "Kubernetes Cluster (Resource Space)"
        PodHead["Head Pod<br/>(Ray Head + SSH)"]
        PodWorker["Worker Pods<br/>(Ray Workers)"]
        SvcSSH["Service: SSH<br/>(NodePort/LoadBalancer)"]
        SvcRay["Service: Ray Dashboard"]
        PVC["PersistentVolumeClaim<br/>(for HA/Storage)"]
        RBAC["RBAC: ServiceAccount,<br/>Role, RoleBinding"]
    end

    K8sCloud -->|Generates| Template
    Template -->|Applied by| Provisioner
    Provisioner -->|Creates| PodHead
    Provisioner -->|Creates| PodWorker
    Provisioner -->|Provisions| PVC
    Provisioner -->|Configures| RBAC
    NetworkUtils -->|Creates| SvcSSH
    NetworkUtils -->|Creates| SvcRay
    Auth -->|Configures SSH keys| PodHead

    style K8sCloud stroke-dasharray: 5 5
    style Provisioner stroke-dasharray: 5 5
```

Sources: [sky/clouds/kubernetes.py:52-100](), [sky/provision/kubernetes/instance.py:1-40](), [sky/templates/kubernetes-ray.yml.j2:1-50](), [sky/authentication.py:46-55]()

---

## Cloud Provider Implementation

### Kubernetes Cloud Class
The `Kubernetes` class in `sky/clouds/kubernetes.py` implements the `Cloud` interface. It defines how SkyPilot interacts with the Kubernetes API to discover resources and validate credentials.

- **Cluster Name Limit**: Limited to 42 characters (`_MAX_CLUSTER_NAME_LEN_LIMIT`) to accommodate suffixes for internal services. [sky/clouds/kubernetes.py:60-62]()
- **Context Discovery**: `existing_allowed_contexts()` filters contexts from kubeconfig based on the user's `~/.sky/config.yaml` or workspace settings. [sky/clouds/kubernetes.py:168-228]()
- **Feature Support**: Kubernetes does not support `STOP` or `AUTOSTOP` by default, but supports `SPOT_INSTANCE` if specific labels (e.g., from GKE or Karpenter) are detected on nodes. [sky/clouds/kubernetes.py:73-94](), [sky/clouds/kubernetes.py:127-143]()
- **Preemption Handling**: Pod `terminationGracePeriodSeconds` is calculated based on preemption hook timeouts, capped at 600 seconds to align with cluster-autoscaler defaults. [sky/clouds/kubernetes.py:58-102]()

Sources: [sky/clouds/kubernetes.py:52-153]()

### Resource Detection Pipeline
The detection of available GPUs and CPUs happens through a multi-stage discovery process that queries the Kubernetes API and maps node labels to SkyPilot resource types.

```mermaid
graph LR
    subgraph "sky/provision/kubernetes/utils.py"
        GetNodes["get_kubernetes_nodes()<br/>Lists K8s Node objects"]
        DetectFormatter["detect_gpu_label_formatter()<br/>Identifies labeling scheme"]
        CalcAllocated["get_allocated_resources_by_node()<br/>Calculates current usage"]
        GPUKey["get_gpu_resource_key()<br/>Finds nvidia.com/gpu or similar"]
    end

    subgraph "Data Structures"
        NodeInfo["KubernetesNodeInfo<br/>(CPU, Mem, GPU, Free)"]
        NodesInfo["KubernetesNodesInfo<br/>(Map of all nodes)"]
    end

    GetNodes --> DetectFormatter
    DetectFormatter --> GPUKey
    GPUKey --> CalcAllocated
    CalcAllocated --> NodeInfo
    NodeInfo --> NodesInfo
```

Sources: [sky/provision/kubernetes/utils.py:1402-1650](), [sky/models.py:61-101](), [tests/unit_tests/kubernetes/test_kubernetes_utils.py:36-101]()

---

## High-Level Features

### 1. Kubernetes Cloud Provider
This component manages the lifecycle of pods and services. It handles SSH access via port-forwarding or external services (LoadBalancer/Ingress) and configures the necessary RBAC (Roles and ServiceAccounts) so that the Ray head node can manage worker pods.
For details, see [Kubernetes Cloud Provider](#4.1).

### 2. GPU Detection and Networking
SkyPilot supports a variety of GPU labeling formats (GKE, NVIDIA GPU Feature Discovery, Karpenter) to ensure it can correctly schedule workloads on heterogeneous clusters. It also configures high-performance networking for distributed training, including support for GPUDirect-TCPX on GKE and InfiniBand/RoCE on providers like Nebius, CoreWeave, and OCI.
For details, see [GPU Detection and High-Performance Networking](#4.2).

### 3. Helm Chart Deployment
Administrators can deploy the SkyPilot API server directly into a Kubernetes cluster using the official Helm chart. This allows for a centralized SkyPilot instance that manages workloads for multiple users, with support for persistent state and cloud credential management.
For details, see [Helm Chart Deployment](#4.3).

### 4. High-Availability Controllers
For managed jobs (`sky jobs`) and services (`sky serve`), SkyPilot can deploy the controller as a Kubernetes `Deployment` with a `PersistentVolumeClaim`. This ensures that if the controller pod is evicted or crashes, it is automatically restarted by Kubernetes and resumes its state from the persistent volume mounted at `HIGH_AVAILABILITY_DEPLOYMENT_VOLUME_MOUNT_PATH`. [sky/provision/kubernetes/utils.py:66-71](), [sky/provision/kubernetes/instance.py:137-157]()

Sources: [sky/provision/kubernetes/utils.py:60-112](), [sky/templates/kubernetes-ray.yml.j2:56-150](), [sky/provision/kubernetes/instance.py:106-127]()

---

## Configuration Summary

The Kubernetes integration is configured via the `kubernetes` section in `~/.sky/config.yaml`.

| Key | Description | Default |
|:---|:---|:---|
| `allowed_contexts` | List of kubeconfig contexts SkyPilot is allowed to use. [docs/source/reference/config.rst:72]() | `None` (current context) |
| `ports` | How to expose ports: `loadbalancer`, `ingress`, or `podip`. [docs/source/reference/config.rst:70]() | `loadbalancer` |
| `remote_identity` | Custom ServiceAccount name for pods. [docs/source/reference/config.rst:71]() | `skypilot-service-account` |
| `pod_config` | Custom pod spec overrides (labels, annotations, runtimeClassName). [docs/source/reference/config.rst:85]() | `{}` |
| `autoscaler` | Type of cluster autoscaler: `gke` or `generic`. [docs/source/reference/config.rst:84]() | `generic` |
| `kueue` | Configuration for Kueue-based job queuing. [docs/source/reference/config.rst:93]() | `None` |
| `dws` | Dynamic Workload Scheduling configuration. [docs/source/reference/config.rst:95]() | `None` |

Sources: [sky/utils/schemas.py:88-101](), [docs/source/reference/config.rst:67-117]()

---

