<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · page 1 MediaPipe Overview · fetched 2026-11-19 -->

# MediaPipe Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/solutions/autoflip.md](docs/solutions/autoflip.md)
- [docs/solutions/box_tracking.md](docs/solutions/box_tracking.md)
- [docs/solutions/face_detection.md](docs/solutions/face_detection.md)
- [docs/solutions/face_mesh.md](docs/solutions/face_mesh.md)
- [docs/solutions/hair_segmentation.md](docs/solutions/hair_segmentation.md)
- [docs/solutions/hands.md](docs/solutions/hands.md)
- [docs/solutions/holistic.md](docs/solutions/holistic.md)
- [docs/solutions/instant_motion_tracking.md](docs/solutions/instant_motion_tracking.md)
- [docs/solutions/iris.md](docs/solutions/iris.md)
- [docs/solutions/knift.md](docs/solutions/knift.md)
- [docs/solutions/media_sequence.md](docs/solutions/media_sequence.md)
- [docs/solutions/models.md](docs/solutions/models.md)
- [docs/solutions/objectron.md](docs/solutions/objectron.md)
- [docs/solutions/pose.md](docs/solutions/pose.md)
- [docs/solutions/pose_classification.md](docs/solutions/pose_classification.md)
- [docs/solutions/selfie_segmentation.md](docs/solutions/selfie_segmentation.md)
- [docs/solutions/solutions.md](docs/solutions/solutions.md)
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
- [mediapipe/graphs/youtube8m/label_map.txt](mediapipe/graphs/youtube8m/label_map.txt)
- [mediapipe/util/packet_test_util.h](mediapipe/util/packet_test_util.h)

</details>



MediaPipe is a cross-platform framework designed to build customizable multimedia processing pipelines with a focus on machine learning and computer vision. It enables developers to create efficient, scalable applications that process diverse data types such as images, video, audio, and sensor input through a series of connected processing units.

This page provides a high-level technical overview of MediaPipe’s architecture, purpose, and key components. For more detailed information, refer to the linked child pages covering the architecture and core subsystems.

---

## Core Architecture

At its core, MediaPipe is built around a graph-based processing model orchestrated by `CalculatorGraph` [mediapipe/framework/calculator_graph.h:109-141](). The graph consists of nodes represented as `CalculatorNode` instances wrapping `CalculatorBase` implementations [mediapipe/framework/calculator_base.h:45-110]() that are connected to form a directed acyclic graph (DAG). Data flows through the graph as `Packet` objects [mediapipe/framework/packet.h:1-50]() sent along input and output streams. Each calculator processes incoming data packets, applies transformations or machine learning inferences, and outputs results downstream.

Title: MediaPipe Core Architecture and Code Entities
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        CG["CalculatorGraph (mediapipe/framework/calculator_graph.h)"]
        CN["CalculatorNode (mediapipe/framework/calculator_node.h)"]
        CB["CalculatorBase (mediapipe/framework/calculator_base.h)"]
        CC["CalculatorContext (mediapipe/framework/calculator_context.h)"]
        
        CG -->|"manages"| CN
        CN -->|"executes"| CB
        CB -->|"receives"| CC
    end

    subgraph "Natural_Language_Space"
        Pipeline["Multimedia Processing Pipeline"] -->|"evaluated by"| Graph["Graph Orchestrator"]
        Graph --> Node["Calculator Node"]
        Node --> Proc["Data Processing Unit"]
    end
```

Sources:  
[mediapipe/framework/calculator_graph.h:15-141]()  
[mediapipe/framework/calculator_node.h:125-176]()  
[mediapipe/framework/calculator_base.h:45-110]()  

---

## Calculator Graph

The central component for runtime execution is `CalculatorGraph` [mediapipe/framework/calculator_graph.h:109-141](). Its responsibilities include:

- Initializing graphs from protobuf configurations (`CalculatorGraphConfig`).
- Scheduling calculators based on data readiness (`Scheduler` [mediapipe/framework/scheduler.h:1-50]()).
- Managing data flow through input and output streams.
- Coordinating lifecycle events such as graph start, run, and shutdown.
- Handling resources and service management for calculators via `GraphServiceManager` [mediapipe/framework/graph_service_manager.h:1-50]().

The graph configuration defines nodes, streams, and calculator types that compose the graph. Before execution, MediaPipe validates the graph configuration using `ValidatedGraphConfig` [mediapipe/framework/validated_graph_config.h:1-60]().

For a deep dive into graph structure and execution, see [Architecture Overview](#1.1).

Sources:  
[mediapipe/framework/calculator_graph.cc:134-171]()  
[mediapipe/framework/calculator_graph.h:109-141]()  
[mediapipe/framework/validated_graph_config.h:43-60]()  

---

## Calculators

**Calculators** are the modular processing units inside MediaPipe graphs. Each calculator type inherits from the `CalculatorBase` interface [mediapipe/framework/calculator_base.h:45-110]() and implements:

- `GetContract()` to specify the number and types of input/output streams.
- Lifecycle methods: `Open()`, `Process()`, and `Close()` controlling initialization, data processing, and cleanup.
- Access to input/output packet streams alongside graph services via `CalculatorContext` [mediapipe/framework/calculator_context.h:35-100]().

This design enables flexibility and modularity, letting developers create their own calculators to implement custom data processing or ML operations.

Sources:  
[mediapipe/framework/calculator_base.h:45-110]()  
[mediapipe/framework/calculator_context.h:35-100]()  

---

## Packets and Streams

Data in MediaPipe moves as `Packet` objects [mediapipe/framework/packet.h:1-50](), which encapsulate strongly-typed payloads along with `Timestamp` values [mediapipe/framework/timestamp.h:1-30]() for synchronization. Packets travel along named streams managed by `InputStreamManager` [mediapipe/framework/input_stream_manager.h:1-50]() and `OutputStreamManager` [mediapipe/framework/output_stream_manager.h:1-50]().

There are two main categories of data transit:
- **Stream Packets:** Continuous time-stamped data packets flowing through graph edges.
- **Side Packets:** Immutable packets provided once during graph initialization (`PacketSet`), used for configuration or constant metadata.

Title: Packet and Stream Data Structures
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        P["Packet (mediapipe/framework/packet.h)"]
        T["Timestamp (mediapipe/framework/timestamp.h)"]
        ISS["InputStreamShard (mediapipe/framework/input_stream_shard.h)"]
        OSS["OutputStreamShard (mediapipe/framework/output_stream_shard.h)"]

        P -->|"associated with"| T
        ISS -->|"contains"| P
        OSS -->|"emits"| P
    end

    subgraph "Data_Flow"
        Source["Upstream Node"] -->|"OutputStreamShard"| Channel["Graph Stream"]
        Channel -->|"InputStreamShard"| Sink["Downstream Node"]
    end
```

Sources:  
[mediapipe/framework/packet.h:1-50]()  
[mediapipe/framework/timestamp.h:1-30]()  
[mediapipe/framework/input_stream_shard.h:1-50]()  
[mediapipe/framework/output_stream_shard.h:1-50]()  

---

## Data Formats and Multi-Backend Support

MediaPipe includes specialized data structures for efficient multimedia and ML processing. A central data type is the `Tensor` [mediapipe/framework/formats/tensor.h:40-250](), which supports multi-dimensional arrays with multiple element types and flexible memory layouts across CPU and GPU backends.

Key features of the tensor and image frame systems include:
- `Tensor` memory views such as `CpuReadView`, `CpuWriteView`, and GPU texture views (`GpuBufferView`).
- `ImageFrame` for host-side image representation [mediapipe/framework/formats/image_frame.h:1-50]().
- Support for platform-specific hardware buffers like Android's `AHardwareBuffer` [mediapipe/framework/formats/tensor_ahwb.cc:20-100]().

For comprehensive details, see [Key Components and Subsystems](#1.2).

Sources:  
[mediapipe/framework/formats/tensor.h:40-250]()  
[mediapipe/framework/formats/tensor_ahwb.cc:20-100]()  
[mediapipe/framework/formats/image_frame.h:1-50]()  

---

## Cross-Platform Support

MediaPipe is designed for cross-platform deployment with consistent API coverage across major operating systems and environments.

| Platform | Integration Mechanism | Key Technologies and Interfaces                |
|----------|----------------------|------------------------------------------------|
| Android  | JNI Bridge / AAR     | `AHardwareBuffer`, OpenGL ES, Java Task APIs   |
| iOS      | Objective-C++ / CocoaPods | Metal, CoreVideo, MPPTaskRunner           |
| Web      | WebAssembly / NPM    | WebGPU, FilesetResolver, GraphRunner           |
| Python   | pybind11 Bindings    | NumPy Integration, C-Python Bridge             |

The framework version is defined centrally [mediapipe/version.bzl:1-5]().

Sources:  
[mediapipe/framework/port.h:20-80]()  
[mediapipe/version.bzl:1-5]()  

---

## Build System

MediaPipe uses **Bazel** as its build system, enabling hermetic builds and seamless cross-platform compilation.

```mermaid
graph TD
    subgraph "Bazel_Build_System"
        WORKSPACE["WORKSPACE Configuration"] --> Deps["External Dependencies"]
        Bazelrc[".bazelrc Flags"] --> BuildConfigs["Platform Configs"]
        Deps --> Absl["@com_google_absl"]
        Deps --> Proto["@com_google_protobuf"]
        Deps --> TFLite["@org_tensorflow"]
    end
```

Key features of the build system:
- External dependency management for TensorFlow Lite, OpenCV, and XNNPACK.
- Platform-specific compilation flags managed via `.bazelrc`.
- Custom Starlark macros handling protocol buffer compilation (`mediapipe_proto_library`) [mediapipe/framework/BUILD:72-85]().
- Support for packaging Android AARs, iOS frameworks, and web NPM modules.

For detailed build configuration and platform builds, see the [Build System](#6) section.

Sources:  
[mediapipe/framework/BUILD:15-85]()  
[.bazelrc:1-50]()  

---

## Summary and Next Steps

MediaPipe provides a robust, modular, and cross-platform framework tailored for multimedia and machine learning pipelines. Its graph-based model with calculators offers a flexible way to describe data processing workflows.

- For an in-depth explanation of the graph architecture and execution model, see [Architecture Overview](#1.1).  
- To understand core building blocks like calculators, packets, and data formats, see [Key Components and Subsystems](#1.2).

---

**Links to Child Pages:**  
- [Architecture Overview](#1.1)  
- [Key Components and Subsystems](#1.2)  

---

*End of MediaPipe Overview*

---

