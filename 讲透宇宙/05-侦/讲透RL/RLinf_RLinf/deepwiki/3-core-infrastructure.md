<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 3 Core Infrastructure · fetched 2026-11-13 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/resources/faq.rst](docs/source-en/rst_source/resources/faq.rst)
- [docs/source-zh/rst_source/resources/faq.rst](docs/source-zh/rst_source/resources/faq.rst)
- [rlinf/scheduler/collective/multi_channel_pg.py](rlinf/scheduler/collective/multi_channel_pg.py)
- [tests/unit_tests/test_comm.py](tests/unit_tests/test_comm.py)

</details>



This page documents the distributed infrastructure layer (`rlinf/scheduler/`) that underlies all training and execution in RLinf. The infrastructure provides the foundational primitives for cluster management, remote process orchestration, and high-performance communication across heterogeneous hardware.

Both embodied RL workflows (see [Embodied RL](#6)) and agentic/reasoning workflows (see [Agentic and Reasoning RL](#7)) utilize these primitives to achieve backend-agnostic distributed execution.

---

## Overview

RLinf's core infrastructure enables distributed execution across heterogeneous hardware (GPU clusters, simulators, real robots) via a layered architecture:

| Layer | Responsibility | Key Classes/Files |
|---|---|---|
| **Cluster Discovery** | Ray initialization, node enumeration, hardware detection | `Cluster`, `ClusterEnvVar`, `load_user_extension_module` [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/scheduler/cluster/utils.py:77-78]() |
| **Worker Abstraction** | Remote process lifecycle, `RANK`/`WORLD_SIZE` setup, failure handling | `Worker`, `WorkerGroup`, `WorkerMeta` [rlinf/scheduler/worker/worker.py:111-112](), [rlinf/scheduler/worker/worker_group.py:40-41]() |
| **Communication** | Async queues (`Channel`), P2P tensors (`CollectiveGroup`), NCCL backends | `Channel`, `ChannelWorker`, `CollectiveGroup`, `AsyncWork` [rlinf/scheduler/channel/channel.py:45-45](), [rlinf/scheduler/channel/channel_worker.py:29-29](), [rlinf/scheduler/collective/collective_group.py:122-122]() |
| **Hardware Abstraction** | Accelerator detection, environment variable management | `AcceleratorUtil`, `AcceleratorType`, `HardwareInfo` [rlinf/scheduler/worker/worker.py:39-39]() |

All public infrastructure APIs are exposed through `rlinf.scheduler` [rlinf/scheduler/__init__.py:1-93](). Global management services such as worker lookups are coordinated via `WorkerAddress` and `WorkerInfo` [rlinf/scheduler/manager/worker_manager.py:22-181]().

Sources: [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/scheduler/cluster/utils.py:77-78](), [rlinf/scheduler/worker/worker.py:39-39](), [rlinf/scheduler/worker/worker.py:111-112](), [rlinf/scheduler/worker/worker_group.py:40-41](), [rlinf/scheduler/channel/channel.py:45-45](), [rlinf/scheduler/channel/channel_worker.py:29-29](), [rlinf/scheduler/collective/collective_group.py:122-122](), [rlinf/scheduler/__init__.py:1-93](), [rlinf/scheduler/manager/worker_manager.py:22-181]()

### Code Organization Map

The following diagram maps conceptual subsystems to their implementation files and primary classes, bridging natural language concepts to codebase entities.

**Diagram: rlinf/scheduler Package Structure and Key Classes**

```mermaid
graph TB
    subgraph "rlinf/scheduler/ (Package Root)"
        INIT["__init__.py"]
    end

    subgraph "cluster/ (Node Discovery)"
        ClusterPy["cluster.py"]
        UtilsPy["utils.py"]
    end

    subgraph "worker/ (Process Abstraction)"
        WorkerPy["worker.py"]
        WGP["worker_group.py"]
        RoutingPy["routing.py"]
    end

    subgraph "manager/ (Global Coordination)"
        WorkerMgrPy["worker_manager.py"]
    end

    subgraph "channel/ (FIFO Queues)"
        ChannelPy["channel.py"]
        ChannelWorkerPy["channel_worker.py"]
    end

    subgraph "collective/ (Tensor P2P)"
        CollGroupPy["collective_group.py"]
        AsyncWorkPy["async_work.py"]
    end

    INIT -->|"exports"| ClusterPy
    INIT -->|"exports"| WorkerPy
    INIT -->|"exports"| ChannelPy
    INIT -->|"exports"| CollGroupPy
    INIT -->|"exports"| WorkerMgrPy
    
    ClusterPy -->|"uses"| UtilsPy
    WorkerPy -->|"uses"| WGP
    WorkerPy -->|"uses"| RoutingPy
    ChannelPy -->|"uses"| ChannelWorkerPy
    CollGroupPy -->|"uses"| AsyncWorkPy
```

Sources: [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/scheduler/cluster/utils.py:77-78](), [rlinf/scheduler/worker/worker.py:52-62](), [rlinf/scheduler/worker/worker.py:111-112](), [rlinf/scheduler/worker/worker_group.py:40-41](), [rlinf/scheduler/worker/routing.py:41-42](), [rlinf/scheduler/manager/worker_manager.py:22-181](), [rlinf/scheduler/channel/channel.py:45-45](), [rlinf/scheduler/channel/channel_worker.py:29-29](), [rlinf/scheduler/collective/collective_group.py:122-122](), [rlinf/scheduler/collective/async_work.py:28-29](), [rlinf/scheduler/collective/async_work.py:61-61]()

---

## 3.1 Distributed Scheduler

The `Cluster` class manages Ray initialization, node enumeration, and hardware detection across the cluster. It acts as the central resource manager that provisions nodes and assigns placement strategies for remote actors [rlinf/scheduler/cluster/cluster.py:118-121](). It also defines environment variables via `ClusterEnvVar` [rlinf/scheduler/cluster/cluster.py:51-108]() that influence worker behavior and cluster configuration.

For details, see [Distributed Scheduler](#3.1).

Sources: [rlinf/scheduler/cluster/cluster.py:51-108](), [rlinf/scheduler/cluster/cluster.py:118-121]()

---

## 3.2 Worker Groups and Lifecycle

The `Worker` base class [rlinf/scheduler/worker/worker.py:111-112]() and `WorkerGroup` container [rlinf/scheduler/worker/worker_group.py:40-41]() abstract remote Ray actors into manageable collective process groups. `WorkerMeta` wraps worker methods to capture `SystemExit` exceptions and log tracebacks, ensuring robust distributed execution [rlinf/scheduler/worker/worker.py:52-62]().

For details, see [Worker Groups and Lifecycle](#3.2).

Sources: [rlinf/scheduler/worker/worker.py:52-62](), [rlinf/scheduler/worker/worker.py:111-112](), [rlinf/scheduler/worker/worker_group.py:40-41]()

---

## 3.3 Communication Primitives

RLinf provides `Channel` for asynchronous FIFO queue-based messaging [rlinf/scheduler/channel/channel.py:45-45]() and `CollectiveGroup` for high-performance tensor communication [rlinf/scheduler/collective/collective_group.py:122-122](). Both subsystems utilize `AsyncFuncWork` [rlinf/scheduler/collective/async_work.py:61-61]() and `CollectiveWorkQueue` [rlinf/scheduler/collective/collective_group.py:122-122]() to unify blocking and non-blocking execution modes. `Channel` supports key-based routing and weighted batch processing [rlinf/scheduler/channel/channel.py:60-63]().

**Diagram: Communication Primitives and Async Execution Flow**

```mermaid
graph TB
    subgraph "Queue Communication"
        ChannelObj["Channel<br/>rlinf/scheduler/channel/channel.py"] --> LocalChan["LocalChannel<br/>rlinf/scheduler/channel/channel_worker.py"]
        LocalChan --> PeekQ["PeekQueue<br/>rlinf/scheduler/channel/channel_worker.py"]
    end

    subgraph "Tensor P2P Communication"
        CollGroup["CollectiveGroup<br/>rlinf/scheduler/collective/collective_group.py"] --> WorkQ["CollectiveWorkQueue<br/>rlinf/scheduler/collective/collective_group.py"]
        WorkQ --> AsyncFuncWork["AsyncFuncWork<br/>rlinf/scheduler/collective/async_work.py"]
    end

    ChannelObj -.->|"interoperates"| AsyncFuncWork
    CollGroup -.->|"uses"| AsyncFuncWork
```

Sources: [rlinf/scheduler/channel/channel.py:45-45](), [rlinf/scheduler/channel/channel.py:60-63](), [rlinf/scheduler/channel/channel_worker.py:29-29](), [rlinf/scheduler/channel/channel_worker.py:80-80](), [rlinf/scheduler/collective/collective_group.py:122-122](), [rlinf/scheduler/collective/async_work.py:28-29](), [rlinf/scheduler/collective/async_work.py:61-61]()

For details, see [Communication Primitives](#3.3).

---

## 3.4 Hardware Abstraction Layer

The Hardware Abstraction Layer (HAL) provides `AcceleratorUtil` and `HardwareInfo` to inspect and configure accelerators (NVIDIA, AMD, Ascend, MUSA, Intel, Kunlun, MetaX) and environment variables uniformly across nodes [rlinf/scheduler/worker/worker.py:39-39](). It also manages `CollectiveGroupOptions` for fine-grained control over accelerator communication, such as `accel_cluster_size` and `is_high_priority_stream` [rlinf/scheduler/collective/collective_group.py:86-121]().

For details, see [Hardware Abstraction Layer](#3.4).

Sources: [rlinf/scheduler/worker/worker.py:39-39](), [rlinf/scheduler/collective/collective_group.py:86-121]()

---

## 3.5 Data Structures and I/O

Core structures such as `TensorData` [rlinf/scheduler/collective/collective_group.py:50-84]() and nested dataclass serialization helpers like `pack_dataclass_tensors` and `unpack_dataclass_tensors` [rlinf/scheduler/cluster/utils.py:32-33]() optimize tensor packing, offloading, and observation compression for efficient distributed exchange. `TensorPlaceholder` [rlinf/scheduler/cluster/utils.py:32-33]() is used to mark positions of tensors removed from transport skeletons.

For details, see [Data Structures and I/O](#3.5).

Sources: [rlinf/scheduler/collective/collective_group.py:50-84](), [rlinf/scheduler/cluster/utils.py:32-33]()

---

