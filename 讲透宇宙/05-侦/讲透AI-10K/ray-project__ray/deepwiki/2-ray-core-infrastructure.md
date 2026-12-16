<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · page 2 Ray Core Infrastructure · fetched 2026-11-19 -->

# Ray Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/ray/runtime/task/local_mode_task_submitter.cc](cpp/src/ray/runtime/task/local_mode_task_submitter.cc)
- [python/ray/_private/custom_types.py](python/ray/_private/custom_types.py)
- [python/ray/_private/gcs_utils.py](python/ray/_private/gcs_utils.py)
- [python/ray/_private/state.py](python/ray/_private/state.py)
- [python/ray/_raylet.pyx](python/ray/_raylet.pyx)
- [python/ray/includes/global_state_accessor.pxd](python/ray/includes/global_state_accessor.pxd)
- [python/ray/includes/global_state_accessor.pxi](python/ray/includes/global_state_accessor.pxi)
- [python/ray/includes/libcoreworker.pxd](python/ray/includes/libcoreworker.pxd)
- [python/ray/tests/test_actor_advanced.py](python/ray/tests/test_actor_advanced.py)
- [python/ray/tests/test_advanced_9.py](python/ray/tests/test_advanced_9.py)
- [python/ray/tests/test_global_state.py](python/ray/tests/test_global_state.py)
- [python/ray/tests/test_state_api_2.py](python/ray/tests/test_state_api_2.py)
- [python/ray/tests/test_task_events_3.py](python/ray/tests/test_task_events_3.py)
- [src/ray/common/BUILD.bazel](src/ray/common/BUILD.bazel)
- [src/ray/common/task/task_spec.cc](src/ray/common/task/task_spec.cc)
- [src/ray/common/task/task_spec.h](src/ray/common/task/task_spec.h)
- [src/ray/common/task/task_util.h](src/ray/common/task/task_util.h)
- [src/ray/common/tests/BUILD.bazel](src/ray/common/tests/BUILD.bazel)
- [src/ray/core_worker/BUILD.bazel](src/ray/core_worker/BUILD.bazel)
- [src/ray/core_worker/common.h](src/ray/core_worker/common.h)
- [src/ray/core_worker/core_worker.cc](src/ray/core_worker/core_worker.cc)
- [src/ray/core_worker/core_worker.h](src/ray/core_worker/core_worker.h)
- [src/ray/core_worker/core_worker_options.h](src/ray/core_worker/core_worker_options.h)
- [src/ray/core_worker/core_worker_process.cc](src/ray/core_worker/core_worker_process.cc)
- [src/ray/core_worker/core_worker_process.h](src/ray/core_worker/core_worker_process.h)
- [src/ray/core_worker/metrics.h](src/ray/core_worker/metrics.h)
- [src/ray/core_worker/object_recovery_manager.cc](src/ray/core_worker/object_recovery_manager.cc)
- [src/ray/core_worker/object_recovery_manager.h](src/ray/core_worker/object_recovery_manager.h)
- [src/ray/core_worker/task_manager.cc](src/ray/core_worker/task_manager.cc)
- [src/ray/core_worker/task_manager.h](src/ray/core_worker/task_manager.h)
- [src/ray/core_worker/tests/core_worker_test.cc](src/ray/core_worker/tests/core_worker_test.cc)
- [src/ray/core_worker/tests/object_recovery_manager_test.cc](src/ray/core_worker/tests/object_recovery_manager_test.cc)
- [src/ray/core_worker/tests/task_manager_test.cc](src/ray/core_worker/tests/task_manager_test.cc)
- [src/ray/gcs/BUILD.bazel](src/ray/gcs/BUILD.bazel)
- [src/ray/gcs/gcs_server.cc](src/ray/gcs/gcs_server.cc)
- [src/ray/gcs/gcs_server.h](src/ray/gcs/gcs_server.h)
- [src/ray/gcs/gcs_server_io_context_policy.h](src/ray/gcs/gcs_server_io_context_policy.h)
- [src/ray/gcs/gcs_server_main.cc](src/ray/gcs/gcs_server_main.cc)
- [src/ray/gcs/metrics.h](src/ray/gcs/metrics.h)
- [src/ray/gcs/store_client/BUILD.bazel](src/ray/gcs/store_client/BUILD.bazel)
- [src/ray/gcs/store_client/in_memory_store_client.cc](src/ray/gcs/store_client/in_memory_store_client.cc)
- [src/ray/gcs/store_client/in_memory_store_client.h](src/ray/gcs/store_client/in_memory_store_client.h)
- [src/ray/gcs/store_client/observable_store_client.cc](src/ray/gcs/store_client/observable_store_client.cc)
- [src/ray/gcs/store_client/observable_store_client.h](src/ray/gcs/store_client/observable_store_client.h)
- [src/ray/gcs/store_client/redis_store_client.cc](src/ray/gcs/store_client/redis_store_client.cc)
- [src/ray/gcs/store_client/redis_store_client.h](src/ray/gcs/store_client/redis_store_client.h)
- [src/ray/gcs/store_client/store_client.h](src/ray/gcs/store_client/store_client.h)
- [src/ray/gcs/store_client/tests/BUILD.bazel](src/ray/gcs/store_client/tests/BUILD.bazel)
- [src/ray/gcs/store_client/tests/observable_store_client_test.cc](src/ray/gcs/store_client/tests/observable_store_client_test.cc)
- [src/ray/gcs/tests/BUILD.bazel](src/ray/gcs/tests/BUILD.bazel)
- [src/ray/gcs/tests/export_api/gcs_actor_manager_export_event_test.cc](src/ray/gcs/tests/export_api/gcs_actor_manager_export_event_test.cc)
- [src/ray/gcs/tests/gcs_server_rpc_test.cc](src/ray/gcs/tests/gcs_server_rpc_test.cc)
- [src/ray/gcs/tests/redis_gcs_table_storage_test.cc](src/ray/gcs/tests/redis_gcs_table_storage_test.cc)
- [src/ray/gcs_rpc_client/tests/gcs_client_reconnection_test.cc](src/ray/gcs_rpc_client/tests/gcs_client_reconnection_test.cc)
- [src/ray/gcs_rpc_client/tests/global_state_accessor_test.cc](src/ray/gcs_rpc_client/tests/global_state_accessor_test.cc)
- [src/ray/protobuf/common.proto](src/ray/protobuf/common.proto)

</details>



## Purpose and Scope

Ray Core Infrastructure provides the foundational distributed computing layer that underlies all Ray libraries. It handles task execution, object lifecycle management, distributed memory, reference counting, cluster state coordination, and fault tolerance. This infrastructure is implemented primarily in C++ for performance, with language-specific frontends (Python, Java, C++) communicating through protocol buffers, gRPC, and shared memory.

This page provides a high-level architectural overview of the core subsystems. For deep technical details, implementation specifics, and API references, refer to the respective child pages:
- Core worker internals, task submission pipelines (`NormalTaskSubmitter`, `ActorTaskSubmitter`), reference counting, and actor management: see [Core Worker and Task Execution](#2.1).
- Accelerated task graph execution, shared memory optimization, and GPU tensor transport: see [Compiled DAG and Accelerated Execution](#2.2).
- Raylet node manager, Global Control Service (GCS), Plasma object store, and pub/sub infrastructure: see [Raylet, GCS, and Object Store](#2.3).
- Autoscaling architectures (`InstanceManager`, `Reconciler`, `ResourceDemandScheduler`), KubeRay integration, and cloud provider adapters: see [Autoscaler and Cluster Management](#2.4).
- Runtime environment packaging, URI protocols, isolation mechanisms, and dependency propagation: see [Runtime Environment and Dependency Management](#2.5).
- Dashboard head/agent modules, State API, metrics collection, and Job Submission API: see [Observability: Dashboard, Metrics, and State API](#2.6).

Sources: [src/ray/core_worker/core_worker.h:33-56](), [src/ray/core_worker/core_worker.cc:287-372](), [python/ray/_raylet.pyx:157-170]()

---

## Core Infrastructure Overview

The core layer bridges high-level user code with low-level node daemons and distributed storage. The following diagram illustrates how natural language concepts map to concrete C++ code entities within `src/ray/core_worker/`.

**Core Infrastructure Architecture and Code Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserWorker[""Worker Process""]
        TaskSub[""Task Submission Pipeline""]
        ObjMgr[""Object Storage Tier""]
        ClusterCoord[""Cluster Coordination""]
    end

    subgraph "Code Entity Space (src/ray/core_worker/)"
        CoreWorker[""CoreWorker (core_worker.h)""]
        TaskMgr[""TaskManager (task_manager.h)""]
        RefCounter[""ReferenceCounter (reference_counter.h)""]
        NormalSubmit[""NormalTaskSubmitter (normal_task_submitter.h)""]
        ActorSubmit[""ActorTaskSubmitter (actor_task_submitter.h)""]
        MemStore[""CoreWorkerMemoryStore (memory_store.h)""]
        PlasmaProvider[""PlasmaStoreProvider (plasma_store_provider.h)""]
    end

    subgraph "External Daemons"
        Raylet[""Raylet Node Manager (src/ray/raylet/)""]
        GCS[""Global Control Service (src/ray/gcs/)""]
    end

    UserWorker --> CoreWorker
    CoreWorker --> TaskMgr
    CoreWorker --> RefCounter
    TaskMgr --> NormalSubmit
    TaskMgr --> ActorSubmit
    CoreWorker --> MemStore
    CoreWorker --> PlasmaProvider
    
    NormalSubmit --> Raylet
    ActorSubmit --> Raylet
    RefCounter --> GCS
    CoreWorker --> GCS
```
Sources: [src/ray/core_worker/core_worker.h:35-62](), [src/ray/core_worker/core_worker_process.cc:91-125]()

---

## 2.1. Core Worker and Task Execution

The `CoreWorker` class (`src/ray/core_worker/core_worker.h`) coordinates task execution, object retrieval, and actor management within a worker process. When tasks are submitted, they flow through specialized submitters like `NormalTaskSubmitter` and `ActorTaskSubmitter`, which interact with the local `Raylet` for scheduling resources [src/ray/core_worker/core_worker.h:54-55]. 

The `TaskManager` (`src/ray/core_worker/task_manager.h`) tracks in-flight task statuses, handles retry logic with exponential backoff (`GetTaskRetryDelayMs`), and manages generator streams via `ObjectRefStream` [src/ray/core_worker/task_manager.h:61-125]. Distributed reference counting via `ReferenceCounter` ensures objects are safely garbage-collected across nodes [src/ray/core_worker/reference_counter.h].

For complete details, implementation internals, and failure recovery mechanisms, see [Core Worker and Task Execution](#2.1).

Sources: [src/ray/core_worker/core_worker.h:136-183](), [src/ray/core_worker/task_manager.h:61-178](), [src/ray/core_worker/reference_counter.h]()

---

## 2.2. Compiled DAG and Accelerated Execution

Ray provides an experimental Compiled DAG system designed to accelerate static task graph execution by bypassing the traditional scheduling and RPC overheads. This model relies on channel-based communication, shared memory optimizations, and direct GPU-to-GPU tensor transport via NCCL for high-performance machine learning workflows.

Mutable objects and collective operations are managed directly between workers without GCS roundtrips or dynamic task resolution. For details on channel abstractions, buffer management, and graph compilation rules, see [Compiled DAG and Accelerated Execution](#2.2).

Sources: [python/ray/_raylet.pyx:87-93](), [src/ray/core_worker/experimental_mutable_object_manager.h]()

---

## 2.3. Raylet, GCS, and Object Store

Cluster-level orchestration is handled by the Raylet node manager, the Global Control Service (GCS), and the Plasma object store. The Raylet manages the local worker pool, fine-grained resource scheduling, and task leasing. The GCS stores global cluster metadata, actor registry entries, placement groups, and job configurations using pluggable backends (Redis, RocksDB, in-memory) [src/ray/gcs/gcs_server.cc:66-87].

The Plasma object store provides zero-copy shared memory semantics (`/dev/shm`) across workers on the same node, supported by object spilling and background object managers for inter-node transfers. For comprehensive documentation, see [Raylet, GCS, and Object Store](#2.3).

Sources: [src/ray/gcs/gcs_server.cc:81-146](), [src/ray/core_worker/store_provider/plasma_store_provider.h]()

---

## 2.4. Autoscaler and Cluster Management

Ray features an advanced v2 autoscaling architecture coordinated by components such as the `InstanceManager`, `Reconciler`, and `ResourceDemandScheduler`. These components continuously monitor cluster resource utilization and pending task demands, dynamically provisioning or terminating nodes via cloud provider adapters (AWS, GCP, Azure, Spark) and KubeRay operator integrations.

The node lifecycle spans from initial provider provisioning, bootstrap script execution, and raylet registration to graceful termination and cleanup. For architectural details and scaling policies, see [Autoscaler and Cluster Management](#2.4).

Sources: [src/ray/gcs/gcs_autoscaler_state_manager.h]()

---

## 2.5. Runtime Environment and Dependency Management

To ensure reproducible execution across distributed nodes, Ray provides a runtime environment packaging and isolation system managed by the `RuntimeEnvAgent`. It supports working directory propagation, pip/conda/uv dependency specification, container isolation, and experimental sandboxes.

Dependencies are packaged, hashed, distributed via URI protocols, and unpacked dynamically when tasks and actors are scheduled on worker nodes. For configuration specs and isolation mechanics, see [Runtime Environment and Dependency Management](#2.5).

Sources: [src/ray/common/runtime_env_common.h]()

---

## 2.6. Observability: Dashboard, Metrics, and State API

Ray's observability stack provides comprehensive visibility into cluster operations through the Dashboard (head and agent modules), the State API for querying live tasks, actors, objects, and nodes, and metrics collection via OpenTelemetry and Prometheus. 

Event aggregation, structured logging, task event buffers (`TaskEventBuffer`), and the Job Submission API enable robust monitoring and debugging of large-scale distributed workloads. For deep dives into monitoring tools and APIs, see [Observability: Dashboard, Metrics, and State API](#2.6).

Sources: [src/ray/core_worker/task_event_buffer.h](), [python/ray/_private/state.py]()

---

