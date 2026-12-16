<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · page 9 Cluster Deployment and Kubernetes · fetched 2026-11-13 -->

# Cluster Deployment and Kubernetes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/env/install-core-prerelease-dependencies.sh](ci/env/install-core-prerelease-dependencies.sh)
- [doc/source/serve/doc_code/fake_email_creator.yaml](doc/source/serve/doc_code/fake_email_creator.yaml)
- [doc/source/serve/doc_code/fault_tolerance/k8s_config.yaml](doc/source/serve/doc_code/fault_tolerance/k8s_config.yaml)
- [python/ray/autoscaler/_private/kuberay/autoscaling_config.py](python/ray/autoscaler/_private/kuberay/autoscaling_config.py)
- [python/ray/autoscaler/_private/kuberay/node_provider.py](python/ray/autoscaler/_private/kuberay/node_provider.py)
- [python/ray/autoscaler/_private/kuberay/run_autoscaler.py](python/ray/autoscaler/_private/kuberay/run_autoscaler.py)
- [python/ray/autoscaler/batching_node_provider.py](python/ray/autoscaler/batching_node_provider.py)
- [python/ray/autoscaler/kuberay/ray-cluster.complete.yaml](python/ray/autoscaler/kuberay/ray-cluster.complete.yaml)
- [python/ray/autoscaler/v2/BUILD.bazel](python/ray/autoscaler/v2/BUILD.bazel)
- [python/ray/autoscaler/v2/instance_manager/cloud_providers/kuberay/cloud_provider.py](python/ray/autoscaler/v2/instance_manager/cloud_providers/kuberay/cloud_provider.py)
- [python/ray/autoscaler/v2/instance_manager/cloud_providers/kuberay/ippr_provider.py](python/ray/autoscaler/v2/instance_manager/cloud_providers/kuberay/ippr_provider.py)
- [python/ray/autoscaler/v2/instance_manager/subscribers/cloud_resource_monitor.py](python/ray/autoscaler/v2/instance_manager/subscribers/cloud_resource_monitor.py)
- [python/ray/autoscaler/v2/tests/test_ippr_provider.py](python/ray/autoscaler/v2/tests/test_ippr_provider.py)
- [python/ray/autoscaler/v2/tests/test_node_provider.py](python/ray/autoscaler/v2/tests/test_node_provider.py)
- [python/ray/autoscaler/v2/tests/test_priority_selection.py](python/ray/autoscaler/v2/tests/test_priority_selection.py)
- [python/ray/tests/kuberay/test_autoscaling_config.py](python/ray/tests/kuberay/test_autoscaling_config.py)
- [python/ray/tests/kuberay/test_files/podlist1.yaml](python/ray/tests/kuberay/test_files/podlist1.yaml)
- [python/ray/tests/kuberay/test_files/podlist2.yaml](python/ray/tests/kuberay/test_files/podlist2.yaml)
- [python/ray/tests/kuberay/test_kuberay_node_provider.py](python/ray/tests/kuberay/test_kuberay_node_provider.py)
- [python/ray/tests/kuberay/test_run_autoscaler_logging.py](python/ray/tests/kuberay/test_run_autoscaler_logging.py)
- [python/ray/tests/test_batch_node_provider_unit.py](python/ray/tests/test_batch_node_provider_unit.py)
- [release/k8s_tests/ray_rayservice_template.yaml](release/k8s_tests/ray_rayservice_template.yaml)

</details>



This page provides an overview of deploying Ray clusters on Kubernetes using the KubeRay operator, as well as general cluster management concepts and cloud-native integrations. Ray is designed to run seamlessly on Kubernetes, providing cloud-native abstractions for distributed computing.

## KubeRay: Ray on Kubernetes

KubeRay is the recommended way to deploy Ray on Kubernetes. It provides a Kubernetes operator that manages the lifecycle of Ray clusters, jobs, and services through Custom Resource Definitions (CRDs).

### Core Custom Resources

KubeRay defines three primary resources to manage different workload types:

| Resource | Purpose | Key Features |
| :--- | :--- | :--- |
| `RayCluster` | Foundation | Manages a head Pod and a set of worker Pods. [doc/source/cluster/kubernetes/user-guides/config.md:15-18]() |
| `RayJob` | Batch Workloads | Automatically creates a `RayCluster`, submits a job via `ray job submit`, and optionally cleans up resources upon completion. |
| `RayService` | Model Serving | Manages a `RayCluster` and Ray Serve applications with support for zero-downtime upgrades and high availability. |

### System Interaction

The following diagram shows how KubeRay components interact within a Kubernetes namespace, bridging high-level Kubernetes operator concepts with internal modules.

**KubeRay Resource Orchestration and Entities**
```mermaid
graph TD
    subgraph "Kubernetes_Control_Plane"
        [KubeRay_Operator]
        [RayCluster_CR]
        [RayJob_CR]
        [RayService_CR]
    end

    subgraph "Ray_Cluster_Pods"
        [Ray_Head_Pod]
        [Ray_Worker_Pod]
        [Autoscaler_Sidecar]
    end

    subgraph "Code_Entities"
        [AutoscalingConfigProducer]
        [KubeRayNodeProvider]
        [KubeRayProvider]
    end

    [RayJob_CR] --> [KubeRay_Operator]
    [RayService_CR] --> [KubeRay_Operator]
    [KubeRay_Operator] --> [RayCluster_CR]
    [RayCluster_CR] --> [Ray_Head_Pod]
    [RayCluster_CR] --> [Ray_Worker_Pod]
    
    [Ray_Head_Pod] -->|Reports_Demand| [Autoscaler_Sidecar]
    [Autoscaler_Sidecar] -->|Reads_CR| [AutoscalingConfigProducer]
    [AutoscalingConfigProducer] -->|Patches| [KubeRayProvider]
```
Sources: [python/ray/autoscaler/_private/kuberay/autoscaling_config.py:44-57](), [python/ray/autoscaler/v2/instance_manager/cloud_providers/kuberay/cloud_provider.py:56-63]()

For details on resource configuration, operator usage, GCS fault tolerance, and ecosystem integrations, see [KubeRay and Kubernetes Integration](#9.1).

---

## Cluster Management and Autoscaling

Ray clusters can scale dynamically based on the resource requirements of the workload (tasks, actors, and placement groups). 

### Ray Autoscaler and Node Providers
On Kubernetes, the Ray Autoscaler typically runs as a sidecar container within the Ray head Pod, initiated via `run_kuberay_autoscaler` [python/ray/autoscaler/_private/kuberay/run_autoscaler.py:68-70](). It monitors resource demands and adjusts cluster size using either the v1 `KubeRayNodeProvider` [python/ray/autoscaler/_private/kuberay/node_provider.py:87-97]() or the v2 `KubeRayProvider` [python/ray/autoscaler/v2/instance_manager/cloud_providers/kuberay/cloud_provider.py:56-63](). 

The autoscaler configuration is derived dynamically from the `RayCluster` custom resource via `AutoscalingConfigProducer` [python/ray/autoscaler/_private/kuberay/autoscaling_config.py:44-57](), which queries the Kubernetes API server and constructs the internal autoscaling parameters [python/ray/autoscaler/_private/kuberay/autoscaling_config.py:65-68]().

**Autoscaling and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Python_Autoscaler_Modules"
        [AutoscalingConfigProducer]
        [KubeRayNodeProvider]
        [KubeRayProvider]
        [KubernetesHttpApiClient]
    end

    subgraph "K8s_API_Server"
        [RayCluster_CR]
        [WorkerGroupSpecs]
    end

    [AutoscalingConfigProducer] -->|Calls| [KubernetesHttpApiClient]
    [KubernetesHttpApiClient] -->|GET_RayCluster| [RayCluster_CR]
    [KubeRayNodeProvider] -->|Submit_Scale_Request| [WorkerGroupSpecs]
    [KubeRayProvider] -->|Patch_Spec| [WorkerGroupSpecs]
```
Sources: [python/ray/autoscaler/_private/kuberay/autoscaling_config.py:44-68](), [python/ray/autoscaler/_private/kuberay/node_provider.py:87-97](), [python/ray/autoscaler/v2/instance_manager/cloud_providers/kuberay/cloud_provider.py:56-63]()

For details on autoscaling policies, in-place pod resize (IPPR), and node providers, see [KubeRay and Kubernetes Integration](#9.1).

---

## Ecosystem Integration and Observability

Ray on Kubernetes integrates with a variety of cloud-native tools to provide a production-ready environment:

*   **Observability & Logging:** Integrates with Prometheus and Grafana for metrics collection, alongside structured log streaming managed by `run_kuberay_autoscaler` [python/ray/autoscaler/_private/kuberay/run_autoscaler.py:133-141]().
*   **Service Mesh & Scheduling:** Supports ingress management via Istio and works alongside advanced batch schedulers like Volcano, Yunikorn, and Kueue.
*   **Security:** Leverages Kubernetes RBAC, token-based authentication, and dedicated service accounts.

For full details on logging infrastructures, distributed tracing, and security models, see [Logging, Tracing, and Security](#9.2).

---

## Child Pages
*   [KubeRay and Kubernetes Integration](#9.1) — Detailed documentation on KubeRay CRDs (`RayCluster`, `RayJob`, `RayService`), autoscaling configuration, GCS fault tolerance, IPPR, and ecosystem integrations.
*   [Logging, Tracing, and Security](#9.2) — Covers Ray's logging infrastructure, distributed tracing with OpenTelemetry, and security models including Kubernetes RBAC and token-based authentication.

---

