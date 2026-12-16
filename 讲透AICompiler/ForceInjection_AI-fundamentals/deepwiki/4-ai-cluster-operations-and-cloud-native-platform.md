<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 4 AI Cluster Operations and Cloud-Native Platform · fetched 2026-11-17 -->

# AI Cluster Operations and Cloud-Native Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_gpu_programming/01_environment/01_nvidia_container_setup.md](02_gpu_programming/01_environment/01_nvidia_container_setup.md)
- [03_ai_cluster_ops/02_infiniband/health/README.md](03_ai_cluster_ops/02_infiniband/health/README.md)
- [03_ai_cluster_ops/02_infiniband/monitor/README.md](03_ai_cluster_ops/02_infiniband/monitor/README.md)
- [03_ai_cluster_ops/03_nccl/k8s/README.md](03_ai_cluster_ops/03_nccl/k8s/README.md)
- [03_ai_cluster_ops/README.md](03_ai_cluster_ops/README.md)
- [04_cloud_native_ai_platform/README.md](04_cloud_native_ai_platform/README.md)
- [04_cloud_native_ai_platform/gpu_manager/README.md](04_cloud_native_ai_platform/gpu_manager/README.md)
- [04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md](04_cloud_native_ai_platform/k8s/01_nvidia_container_toolkit_analysis.md)
- [04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md](04_cloud_native_ai_platform/k8s/02_nvidia_k8s_device_plugin_analysis.md)
- [04_cloud_native_ai_platform/k8s/03_kueue_hami_integration.md](04_cloud_native_ai_platform/k8s/03_kueue_hami_integration.md)
- [04_cloud_native_ai_platform/k8s/05_llm_d_intro.md](04_cloud_native_ai_platform/k8s/05_llm_d_intro.md)
- [04_cloud_native_ai_platform/k8s/06_containerd_log_analysis.md](04_cloud_native_ai_platform/k8s/06_containerd_log_analysis.md)
- [04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md](04_cloud_native_ai_platform/storage/deepseek_3fs/01_deepseek_3fs_design_notes.md)
- [04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md](04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md)
- [04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md](04_cloud_native_ai_platform/storage/juicefs/01_juicefs_file_modification_mechanism_analysis.md)
- [04_cloud_native_ai_platform/storage/juicefs/README.md](04_cloud_native_ai_platform/storage/juicefs/README.md)

</details>



## Purpose and Scope
This page provides an overview of day-2 operations for multi-GPU clusters and Kubernetes-based AI platforms. Managing single-node workloads differs fundamentally from operating a cluster of hundreds of accelerators where network topology, synchronization overhead, scheduling policies, and resource isolation dictate system stability. For details on individual components, see the linked child pages below.

---

## 4.1. GPU Operations and Monitoring
Ensuring hardware visibility across an AI cluster requires a combination of real-time telemetry, driver management, and health verification. Metrics such as `GPU-Util` reported by standard utilities do not always reflect actual Streaming Multiprocessor (SM) engagement, necessitating deeper diagnostic workflows.

For details, see [GPU Operations and Monitoring](03_ai_cluster_ops/01_gpu_ops/README.md) and related guides on device queries `[03_ai_cluster_ops/README.md:18-30]()`.

Diagram Title: GPU Telemetry Pipeline and Monitoring Entities
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        A["DeviceCapabilityQuery"] --> B["UtilizationVerification"]
        B --> C["HealthDiagnostics"]
    end
    subgraph CodeEntitySpace
        D["nvidia_smi_guide.md"] --> E["nvtop_guide.md"]
        E --> F["dcgm_monitoring.md"]
        F --> G["gpu_driver_troubleshooting.md"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `03_ai_cluster_ops/README.md:18-30`

---

## 4.2. NCCL and InfiniBand Networking
Distributed training and serving architectures rely heavily on high-speed interconnects like InfiniBand and RoCE, paired with the NVIDIA Collective Communications Library (NCCL). Monitoring physical port status, tracking performance counters, and executing path benchmarks help isolate latency degradation before jobs fail.

For details, see [InfiniBand High-Performance Network](03_ai_cluster_ops/02_infiniband/README.md) and [NCCL Distributed Communication Testing](03_ai_cluster_ops/03_nccl/README.md) `[03_ai_cluster_ops/README.md:33-60]()`, `[03_ai_cluster_ops/02_infiniband/monitor/README.md:1-50]()`, `[03_ai_cluster_ops/02_infiniband/health/README.md:1-30]()`.

Diagram Title: InfiniBand Monitoring and NCCL Testing Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        A["NetworkTopology"] --> B["BandwidthMonitoring"]
        B --> C["CollectiveCommunication"]
    end
    subgraph CodeEntitySpace
        D["ib_bandwidth_monitor.sh"] --> E["ib_health_check.sh"]
        E --> F["allreduce_perf"]
        F --> G["nccl_debug_output.md"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `03_ai_cluster_ops/README.md:33-60`, `03_ai_cluster_ops/02_infiniband/monitor/README.md:1-50`, `03_ai_cluster_ops/02_infiniband/health/README.md:1-30`

---

## 4.3. GPU Scheduling and Datacenter Capacity
At scale, default Kubernetes scalar resource models are insufficient for deep learning workflows. Topology-aware scheduling, Gang Scheduling (All-or-Nothing execution via Volcano or Coscheduling), and GPU sharing mechanisms (MIG, MPS, time-slicing) optimize hardware utilization and reduce fragmentation.

For details, see [GPU Scheduling](03_ai_cluster_ops/04_gpu_scheduling/README.md) and [Datacenter Market and Capacity](03_ai_cluster_ops/04_datacenter/README.md) `[03_ai_cluster_ops/README.md:63-78]()`.

Sources: `03_ai_cluster_ops/README.md:63-79`

---

## 4.4. GPU Manager: Virtualization and Resource Management
The `gpu_manager` platform layer handles hardware virtualization, partitioning, runtime interception, and remote execution. It implements abstractions to share expensive accelerators across multiple containerized inference and training tasks via technologies like HAMi.

For details, see [GPU Management Technical Deep Dive](04_cloud_native_ai_platform/gpu_manager/README.md) `[04_cloud_native_ai_platform/gpu_manager/README.md:1-80]()`.

Diagram Title: GPU Virtualization and Resource Management Components
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        A["GPUVirtualization"] --> B["ResourcePartitioning"]
        B --> C["RemoteGPUAccess"]
    end
    subgraph CodeEntitySpace
        D["unified_memory_manager.c"] --> E["cuda_api_intercept.c"]
        E --> F["remote_gpu_protocol.c"]
        F --> G["mig_device_plugin.go"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `04_cloud_native_ai_platform/gpu_manager/README.md:1-80`

---

## 4.5. Kubernetes Integration and Storage
Integrating GPUs into container runtimes requires tools such as the NVIDIA Container Toolkit and Kubernetes Device Plugin. Furthermore, high-throughput storage engines like JuiceFS, DeepSeek 3FS, and NVIDIA Inference Context Memory Storage (ICMS) provide critical data paths and KV cache offloading tiers for large language models.

For details, see [Cloud-Native AI Platform](04_cloud_native_ai_platform/README.md), [Kubernetes GPU Management](04_cloud_native_ai_platform/k8s/README.md), and [NVIDIA ICMS Architecture](04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md) `[04_cloud_native_ai_platform/README.md:26-70]`, `[04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:1-15]()`.

Sources: `04_cloud_native_ai_platform/README.md:26-70`, `04_cloud_native_ai_platform/storage/inference_context_memory_storage/01_icms_architecture.md:1-15`

---

