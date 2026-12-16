<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · page 2 Core Framework · fetched 2026-11-19 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/framework/BUILD](mediapipe/framework/BUILD)
- [mediapipe/framework/calculator_base_test.cc](mediapipe/framework/calculator_base_test.cc)
- [mediapipe/framework/calculator_context_manager.cc](mediapipe/framework/calculator_context_manager.cc)
- [mediapipe/framework/calculator_contract.cc](mediapipe/framework/calculator_contract.cc)
- [mediapipe/framework/calculator_graph.cc](mediapipe/framework/calculator_graph.cc)
- [mediapipe/framework/calculator_graph.h](mediapipe/framework/calculator_graph.h)
- [mediapipe/framework/calculator_graph_bounds_test.cc](mediapipe/framework/calculator_graph_bounds_test.cc)
- [mediapipe/framework/calculator_graph_error_callback_test.cc](mediapipe/framework/calculator_graph_error_callback_test.cc)
- [mediapipe/framework/calculator_graph_event_loop_test.cc](mediapipe/framework/calculator_graph_event_loop_test.cc)
- [mediapipe/framework/calculator_graph_side_packet_test.cc](mediapipe/framework/calculator_graph_side_packet_test.cc)
- [mediapipe/framework/calculator_graph_test.cc](mediapipe/framework/calculator_graph_test.cc)
- [mediapipe/framework/calculator_node.cc](mediapipe/framework/calculator_node.cc)
- [mediapipe/framework/calculator_node.h](mediapipe/framework/calculator_node.h)
- [mediapipe/framework/calculator_parallel_execution_test.cc](mediapipe/framework/calculator_parallel_execution_test.cc)
- [mediapipe/framework/calculator_runner.cc](mediapipe/framework/calculator_runner.cc)
- [mediapipe/framework/calculator_runner_test.cc](mediapipe/framework/calculator_runner_test.cc)
- [mediapipe/framework/counter_factory.cc](mediapipe/framework/counter_factory.cc)
- [mediapipe/framework/subgraph_test.cc](mediapipe/framework/subgraph_test.cc)
- [mediapipe/framework/tool/subgraph_expansion.cc](mediapipe/framework/tool/subgraph_expansion.cc)
- [mediapipe/framework/tool/subgraph_expansion_test.cc](mediapipe/framework/tool/subgraph_expansion_test.cc)
- [mediapipe/framework/validated_graph_config.cc](mediapipe/framework/validated_graph_config.cc)
- [mediapipe/framework/validated_graph_config.h](mediapipe/framework/validated_graph_config.h)
- [mediapipe/framework/validated_graph_config_test.cc](mediapipe/framework/validated_graph_config_test.cc)
- [mediapipe/util/packet_test_util.h](mediapipe/util/packet_test_util.h)

</details>



The MediaPipe Core Framework provides the foundation for building and executing multimedia and machine learning pipelines using a graph-based architecture. This framework governs how data flows, how computation nodes (called calculators) are initialized and scheduled, how data is encapsulated and typed, and how GPU resources are integrated to accelerate processing. This page offers a high-level overview of the key parts of this framework and links to detailed child pages covering each subtopic.

For information about higher-level MediaPipe Task APIs built on this framework, see [MediaPipe Tasks](#5). For platform-specific integration details, see [Platform Support](#4).

---

## Framework Architecture Overview

MediaPipe’s core is centered around a directed acyclic graph (DAG) of calculators. Each node (`CalculatorNode`) processes input packets and generates output packets, with strict type and timestamp semantics governed by `CalculatorContract`. The framework manages this entire graph lifecycle from configuration parsing, validation via `ValidatedGraphConfig`, execution through `CalculatorGraph`, and shutdown.

The following diagram bridges conceptual graph architecture to specific C++ code entities and files:

```mermaid
graph TD
  subgraph "Graph Execution"
    CG["CalculatorGraph (mediapipe/framework/calculator_graph.h)"]
    VGC["ValidatedGraphConfig (mediapipe/framework/validated_graph_config.h)"]
    SCH["Scheduler (mediapipe/framework/scheduler.h)"]
    EXE["Executor (mediapipe/framework/executor.h)"]
  end

  subgraph "Data Transport"
    PKT["Packet (mediapipe/framework/packet.h)"]
    ISM["InputStreamManager (mediapipe/framework/input_stream_manager.h)"]
    OSM["OutputStreamManager (mediapipe/framework/output_stream_manager.h)"]
    PT["PacketType (mediapipe/framework/packet_type.h)"]
  end

  subgraph "Node Execution"
    CALC["CalculatorBase (mediapipe/framework/calculator_base.h)"]
    CNode["CalculatorNode (mediapipe/framework/calculator_node.h)"]
    CContext["CalculatorContext (mediapipe/framework/calculator_context.h)"]
    CContract["CalculatorContract (mediapipe/framework/calculator_contract.h)"]
  end

  CG --> VGC
  CG --> SCH
  CG --> EXE

  SCH --> CNode
  CNode --> CALC
  CNode --> CContext

  ISM --> PKT
  OSM --> PKT
  
  CALC --> CContract
  CContract --> PT
```

- `CalculatorGraph`: Manages overall graph initialization, input/output streams, and execution.
- `Scheduler`: Schedules runnable nodes using underlying executors.
- `Packet`: Carries typed data and timestamps between nodes.
- `CalculatorBase` / `CalculatorNode`: Implements the node algorithm interface and lifecycle.
- `ValidatedGraphConfig`: Validates and canonicalizes `CalculatorGraphConfig` protobufs.

Sources:  
[mediapipe/framework/calculator_graph.h:109-140](), [mediapipe/framework/calculator_base.h:185-187](), [mediapipe/framework/calculator_node.h:125-165](), [mediapipe/framework/packet.h:88-152]()

---

## Core Components

### Calculator Graph

The `CalculatorGraph` class is the primary interface for running a MediaPipe graph. It parses and validates `CalculatorGraphConfig` protos, initializes nodes, manages streams, and dispatches work via `Scheduler` and `Executor` instances. 

For implementation details on graph initialization, scheduling algorithms, subgraph expansion, and throttling, see [Calculator Graph](#2.1).

Sources:  
[mediapipe/framework/calculator_graph.h:109-177](), [mediapipe/framework/validated_graph_config.h:25-55]()

---

### Data Formats and Packets

`Packet` is the fundamental type-erased container used to pass data between calculators alongside a `Timestamp`. To support high-throughput ML pipelines, the framework integrates specialized structures like `Tensor` and `ImageFrame` with multi-backend memory management supporting zero-copy operations across CPU and GPU.

For details on packet lifecycles, memory models, and formats, see [Data Formats and Packets](#2.2).

Sources:  
[mediapipe/framework/packet.h:88-455](), [mediapipe/framework/formats/tensor.h:80-180]()

---

### API2 and API3 Frameworks

MediaPipe provides modern type-safe C++ APIs (`api2` and `api3`) to simplify graph construction and calculator definitions. The `api2::builder` API provides fluent, compile-time type-checked stream connections using typed ports (`Input<T>`, `Output<T>`), avoiding raw proto manipulation errors.

For details on the builder pattern, node definitions, and stream utilities, see [API2 and API3 Frameworks](#2.3).

Sources:  
[mediapipe/framework/api2/builder.h:20-150](), [mediapipe/framework/api2/node.h:18-72]()

---

### GPU Processing

GPU acceleration is managed through `GpuResources` and `GlContext`, allowing calculators to share OpenGL/Metal contexts and textures securely across graph nodes. This subsystem handles buffer pools, context lifecycles, and WebGPU backends to maximize cross-platform hardware acceleration.

For details on GPU resources, texture handling, and context management, see [GPU Processing](#2.4).

Sources:  
[mediapipe/framework/calculator_graph.cc:140-165](), [mediapipe/framework/formats/tensor.cc:180-200]()

---

## Execution Lifecycle

The runtime graph execution coordinates data flow between calculators via the scheduler and worker executors. The following diagram maps the execution control flow to corresponding methods and classes in the codebase:

```mermaid
sequenceDiagram
    participant Graph as "CalculatorGraph (calculator_graph.cc)"
    participant Scheduler as "Scheduler (scheduler.cc)"
    participant Node as "CalculatorNode (calculator_node.cc)"
    participant Executor as "Executor (executor.h)"

    Graph->>Scheduler: ScheduleAllOpenableNodes()
    Scheduler->>Node: ReadyForOpen() ?
    Scheduler->>Node: OpenNode()
    
    loop Per Timestamp Processing
        Scheduler->>Executor: AddTask(Node::Process)
        Executor->>Node: ProcessNode(CalculatorContext)
        Node->>Node: Process(CalculatorContext*)
        Node-->>Scheduler: Notify output ready
    end
    
    Node->>Scheduler: CleanupAfterRun()
```

- `CalculatorGraph` sets up node execution flows and starts the `Scheduler`.
- `Scheduler` queues tasks onto `Executor` implementations (e.g., `ThreadPoolExecutor`).
- `CalculatorNode` manages individual `CalculatorBase::Process()` invocations via `CalculatorContext`.

Sources:  
[mediapipe/framework/calculator_graph.cc:99-110](), [mediapipe/framework/calculator_node.cc:102-147](), [mediapipe/framework/scheduler.h:30-60]()

---

## Service Framework

MediaPipe provides a dependency injection mechanism called `GraphServiceManager` to pass shared singleton resources to calculators without cluttering graph streams:

- `GraphServiceManager`: Manages lifecycle and registration of `GraphService` objects.
- Common services include `kGpuService` (providing `GpuResources`) and `kResourcesService` (providing external asset loader access).

Sources:  
[mediapipe/framework/calculator_graph.cc:140-170](), [mediapipe/framework/graph_service_manager.h:15-30](), [mediapipe/framework/resources_service.h:10-20]()

---

## Child Pages

- [Calculator Graph](#2.1) — Graph initialization, scheduling, subgraph expansion, and throttling.
- [Data Formats and Packets](#2.2) — Packet system, `Tensor`, `ImageFrame`, and multi-backend memory management.
- [API2 and API3 Frameworks](#2.3) — Type-safe builder interfaces, node definitions, and stream utilities.
- [GPU Processing](#2.4) — GPU resources, texture handling, OpenGL contexts, and WebGPU support.

---

# References

- mediapipe/framework/calculator_graph.h:109-177  
- mediapipe/framework/calculator_graph.cc:77-171  
- mediapipe/framework/calculator_base.h:185-187  
- mediapipe/framework/calculator_node.h:125-165  
- mediapipe/framework/packet.h:88-152  
- mediapipe/framework/api2/builder.h:20-150  
- mediapipe/framework/api2/node.h:18-72  
- mediapipe/framework/calculator_graph.cc:140-165  
- mediapipe/framework/scheduler.cc:40-100  
- mediapipe/framework/graph_service_manager.h:15-30

---

