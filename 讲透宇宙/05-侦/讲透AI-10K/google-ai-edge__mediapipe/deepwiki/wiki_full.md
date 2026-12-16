# Page: MediaPipe Overview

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

# Page: Architecture Overview

# Architecture Overview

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



This document explains the high-level architecture of MediaPipe, detailing its graph-based processing model, cross-platform design, core framework classes, data flow mechanisms, and execution model.

---

## Purpose and Scope

MediaPipe is a graph-based framework designed for building generalized, production-grade machine learning pipelines and real-time streaming media applications. Its architecture separates the declarative graph structure from execution logic, enabling pipelines to run efficiently across mobile devices (Android, iOS), web browsers (WebAssembly/WebGPU), desktop operating systems, and edge IoT hardware.

Sources:  
[README.md:19-23]()  
[mediapipe/framework/calculator_graph.h:74-84]()

---

## Core Framework Architecture

MediaPipe models processing pipelines as Directed Acyclic Graphs (DAGs). The central orchestrator is `CalculatorGraph`, which manages graph initialization, validation, resource allocation, and node scheduling. Processing units are called calculators (`CalculatorBase`), encapsulated by `CalculatorNode` entities, and communicate by passing data containers called `Packet` objects over streams.

### Graph Architecture Mapping (Natural Language Space to Code Entities)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Graph[""Pipeline Graph Orchestrator""]
        Node[""Processing Node""]
        DataContainer[""Typed Data Container""]
        GraphConfig[""Graph Configuration Schema""]
    end
    
    subgraph "CodeEntitySpace"
        CG[""mediapipe::CalculatorGraph""]
        CN[""mediapipe::CalculatorNode""]
        P[""mediapipe::Packet""]
        VC[""mediapipe::ValidatedGraphConfig""]
    end
    
    Graph --> CG
    Node --> CN
    DataContainer --> P
    GraphConfig --> VC
```
Sources:  
[mediapipe/framework/calculator_graph.h:109-172]()  
[mediapipe/framework/calculator_node.h:136-162]()  
[mediapipe/framework/packet.h:88-121]()  
[mediapipe/framework/validated_graph_config.h:54-145]()

---

## Data Flow and Packet Propagation

Data flows asynchronously through the graph via streams. The basic unit of transfer is the `Packet`, which associates a typed payload with a `Timestamp`. 

Applications inject data into graph input streams via `CalculatorGraph::GraphInputStream`. Inside the graph, streams are managed by `InputStreamManager` and `OutputStreamManager`. Timestamps are critical for synchronization, enabling calculators to align multi-modal data streams (e.g., video frames and audio buffers).

### Data Flow and Pipeline Execution Mapping
```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        InputStream[""Input Stream Interface""]
        Calculator[""Processing Calculator""]
        OutputStream[""Output Stream Poller""]
    end
    
    subgraph "CodeEntitySpace"
        GIS[""mediapipe::CalculatorGraph::GraphInputStream""]
        CB[""mediapipe::CalculatorBase""]
        OSP[""mediapipe::OutputStreamPoller""]
    end
    
    InputStream --> GIS
    Calculator --> CB
    OutputStream --> OSP
```
Sources:  
[mediapipe/framework/calculator_graph.h:112-126]()  
[mediapipe/framework/packet.h:88-111]()  
[mediapipe/framework/output_stream_poller.h:45-60]()

---

## Calculator Framework and Lifecycle

Calculators are the fundamental execution blocks. Every calculator inherits from `CalculatorBase` and participates in a strict four-phase lifecycle controlled by `CalculatorGraph`:

1. **`GetContract`**: Static method defining input/output stream and side packet types and constraints using `CalculatorContract`.
2. **`Open`**: Called once upon graph startup to perform initialization and read side packets.
3. **`Process`**: Called repeatedly when new input packets are available for the node.
4. **`Close`**: Called once at graph termination for cleanup.

### Calculator Lifecycle and Interfaces
```mermaid
classDiagram
    class CalculatorBase {
        +GetContract(CalculatorContract* cc)
        +Open(CalculatorContext* cc)
        +Process(CalculatorContext* cc)
        +Close(CalculatorContext* cc)
    }
    
    class CalculatorContext {
        +Inputs()
        +Outputs()
        +InputSidePackets()
        +OutputSidePackets()
        +SetOffset(TimestampDiff offset)
    }
    
    class CalculatorContract {
        +Inputs()
        +Outputs()
        +InputSidePackets()
        +OutputSidePackets()
    }
    
    CalculatorBase -- CalculatorContext : "uses"
    CalculatorBase -- CalculatorContract : "defines"
```
Sources:  
[mediapipe/framework/calculator_base.cc:36]()  
[mediapipe/framework/calculator_context.h:31-213]()

---

## API Layers and Subgraph Expansion

MediaPipe provides multiple layers to define and construct graphs:
- **Protocol Buffers**: Declarative schemas (`CalculatorGraphConfig`) representing the graph topology.
- **ValidatedGraphConfig**: Parses proto definitions, validates contracts, expands subgraphs, and builds an optimized DAG.
- **API2 (`mediapipe::api2`)**: Modern type-safe C++ builder pattern (`api2::builder::Graph`) for programmatic graph construction.

To promote reuse, MediaPipe supports **subgraphs** (`Subgraph`), which encapsulate sub-networks of calculators and expand inline during graph validation.

### Subgraph Expansion Flow
```mermaid
flowchart TD
    subgraph "Graph Validation & Expansion"
        Proto[""CalculatorGraphConfig""] --> VGC[""mediapipe::ValidatedGraphConfig""]
        VGC --> SE[""mediapipe::tool::Subgraph Expansion""]
        SE --> Expanded[""Flattened Calculator DAG""]
    end
```
Sources:  
[mediapipe/framework/validated_graph_config.h:54-145]()  
[mediapipe/framework/subgraph.h:56-65]()  
[mediapipe/framework/tool/subgraph_expansion.cc:92-127]()

---

# References to Key Code Entities

| Concept | Key Classes / Files |
| :--- | :--- |
| Graph Orchestration | `CalculatorGraph` [`mediapipe/framework/calculator_graph.h:109-172`]() |
| Calculator Base | `CalculatorBase` [`mediapipe/framework/calculator_base.cc:185-201`]() |
| Node Management | `CalculatorNode` [`mediapipe/framework/calculator_node.h:136-176`]() |
| Packet Container | `Packet` [`mediapipe/framework/packet.h:88-121`]() |
| Graph Validation | `ValidatedGraphConfig` [`mediapipe/framework/validated_graph_config.h:54-145`]() |
| Subgraph Interface | `Subgraph` [`mediapipe/framework/subgraph.h:56-65`]() |

Sources: Synthesized from `mediapipe/framework/calculator_graph.cc`, `mediapipe/framework/calculator_graph.h`, `mediapipe/framework/packet.h`, and `mediapipe/framework/validated_graph_config.h`.

---

# Page: Key Components and Subsystems

# Key Components and Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/inference_calculator.proto](mediapipe/calculators/tensor/inference_calculator.proto)
- [mediapipe/calculators/tensor/inference_calculator_litert.cc](mediapipe/calculators/tensor/inference_calculator_litert.cc)
- [mediapipe/calculators/tensor/inference_runner_litert.cc](mediapipe/calculators/tensor/inference_runner_litert.cc)
- [mediapipe/calculators/tensor/inference_runner_litert.h](mediapipe/calculators/tensor/inference_runner_litert.h)
- [mediapipe/framework/formats/BUILD](mediapipe/framework/formats/BUILD)
- [mediapipe/framework/formats/ahwb_gpu_releaser.cc](mediapipe/framework/formats/ahwb_gpu_releaser.cc)
- [mediapipe/framework/formats/ahwb_gpu_releaser.h](mediapipe/framework/formats/ahwb_gpu_releaser.h)
- [mediapipe/framework/formats/hardware_buffer.h](mediapipe/framework/formats/hardware_buffer.h)
- [mediapipe/framework/formats/hardware_buffer_android.cc](mediapipe/framework/formats/hardware_buffer_android.cc)
- [mediapipe/framework/formats/tensor.cc](mediapipe/framework/formats/tensor.cc)
- [mediapipe/framework/formats/tensor.h](mediapipe/framework/formats/tensor.h)
- [mediapipe/framework/formats/tensor_ahwb.cc](mediapipe/framework/formats/tensor_ahwb.cc)
- [mediapipe/framework/formats/tensor_ahwb_gpu_test.cc](mediapipe/framework/formats/tensor_ahwb_gpu_test.cc)
- [mediapipe/framework/formats/tensor_ahwb_test.cc](mediapipe/framework/formats/tensor_ahwb_test.cc)
- [mediapipe/framework/memory_manager.h](mediapipe/framework/memory_manager.h)
- [mediapipe/tasks/cc/audio/core/audio_task_api_factory.h](mediapipe/tasks/cc/audio/core/audio_task_api_factory.h)
- [mediapipe/tasks/cc/audio/core/running_mode.h](mediapipe/tasks/cc/audio/core/running_mode.h)
- [mediapipe/tasks/cc/components/processors/image_preprocessing_graph_test.cc](mediapipe/tasks/cc/components/processors/image_preprocessing_graph_test.cc)
- [mediapipe/tasks/cc/core/BUILD](mediapipe/tasks/cc/core/BUILD)
- [mediapipe/tasks/cc/core/model_asset_bundle_resources.cc](mediapipe/tasks/cc/core/model_asset_bundle_resources.cc)
- [mediapipe/tasks/cc/core/model_asset_bundle_resources.h](mediapipe/tasks/cc/core/model_asset_bundle_resources.h)
- [mediapipe/tasks/cc/core/model_asset_bundle_resources_test.cc](mediapipe/tasks/cc/core/model_asset_bundle_resources_test.cc)
- [mediapipe/tasks/cc/core/model_resources_test.cc](mediapipe/tasks/cc/core/model_resources_test.cc)
- [mediapipe/tasks/cc/core/task_api_factory.h](mediapipe/tasks/cc/core/task_api_factory.h)
- [mediapipe/tasks/cc/core/task_runner.cc](mediapipe/tasks/cc/core/task_runner.cc)
- [mediapipe/tasks/cc/core/task_runner.h](mediapipe/tasks/cc/core/task_runner.h)
- [mediapipe/tasks/cc/core/task_runner_test.cc](mediapipe/tasks/cc/core/task_runner_test.cc)
- [mediapipe/tasks/testdata/core/BUILD](mediapipe/tasks/testdata/core/BUILD)

</details>



This document summarizes the main components and subsystems of MediaPipe, highlighting the calculator framework, data formats for media and tensors, and the task-based APIs that expose machine learning functionalities. It details their implementation, data flow, and interaction to enable efficient cross-platform media processing and ML inference.

---

## Core Framework Components

MediaPipe’s fundamental building block is the `mediapipe::CalculatorGraph` architecture where data flows through interconnected processing nodes called `mediapipe::CalculatorNode`. The graph framework handles initialization, scheduling, and lifecycle of these nodes.

Title: Core Framework and Task Execution Architecture
```mermaid
flowchart TD
    subgraph "Core Framework"
        CG["mediapipe::CalculatorGraph"]
        CN["mediapipe::CalculatorNode"]
        P["mediapipe::Packet"]
        TR["mediapipe::tasks::core::TaskRunner"]
    end
    
    TR -->|"InitializeGraph()"| CG
    CG -->|"AddNode()"| CN
    CN -->|"Produces/Consumes"| P

    subgraph "Inference and Calculators"
        IC["mediapipe::InferenceCalculatorLiteRtImpl"]
        IR["mediapipe::InferenceRunnerLiteRt"]
    end
    
    CN --> IC
    IC --> IR
```
Sources: [mediapipe/tasks/cc/core/task_runner.h:94-105](), [mediapipe/calculators/tensor/inference_calculator_litert.cc:50-72]()

### CalculatorGraph

- `mediapipe::CalculatorGraph` initializes from a protobuf configuration (`CalculatorGraphConfig`), manages node execution ordering, and schedules computations.
- The graph execution ensures ordered processing at given timestamps, organizing concurrency via the underlying scheduler and executor threads.
- `TaskRunner` is a higher-level component wrapping a calculator graph configured for specific ML tasks, providing synchronous and asynchronous execution interfaces [mediapipe/tasks/cc/core/task_runner.h:94-105, 131-185]().

### Calculator Nodes and Inference

- `CalculatorNode` represents an individual processing component with well-defined input and output streams.
- The inference calculators (such as `InferenceCalculatorLiteRtImpl`) run ML models using execution runners like `InferenceRunnerLiteRt`, dispatching inputs through `TensorSpan` and handling multi-backend acceleration [mediapipe/calculators/tensor/inference_calculator_litert.cc:50-72, 125-141]().

### Packet System

- `mediapipe::Packet` encapsulates immutable, timestamped data flowing between calculators.
- Packets carry type-erased payloads, including tensors, images, and protobuf messages.
- Timestamp consistency checks, such as those in `TaskRunner::ValidateAndGetPacketTimestamp`, ensure synchronized processing streams [mediapipe/tasks/cc/core/task_runner.cc:56-75]().

Sources:
- [mediapipe/tasks/cc/core/task_runner.h:94-105, 131-185]()
- [mediapipe/calculators/tensor/inference_calculator_litert.cc:50-72, 125-141]()
- [mediapipe/tasks/cc/core/task_runner.cc:56-75]()

---

## Data Formats

MediaPipe provides rich data formats critical for media processing and ML input/output representation.

### Tensor

- `mediapipe::Tensor` is a multi-dimensional container supporting shared memory across CPU, GPU (OpenGL), Metal, and WebGPU backends [mediapipe/framework/formats/tensor.h:81-105]().

- Key characteristics:
  - **Shape**: `Tensor::Shape` supports dynamic and static multi-dimensional sizes [mediapipe/framework/formats/tensor.h:137-153]().
  - **ElementType**: `Tensor::ElementType` supports types like `kFloat32`, `kFloat16`, `kInt8`, `kBool`, etc [mediapipe/framework/formats/tensor.h:123-133]().
  - **View-based access**: Data is accessed via strongly-typed views (`Tensor::CpuReadView`, `Tensor::OpenGlBufferView`, `Tensor::AHardwareBufferView`) that manage mutex locking and exclusive access [mediapipe/framework/formats/tensor.h:109-120]().
  - **Quantization Parameters**: `Tensor::QuantizationParameters` supports `zero_point` and `scale` for quantized models [mediapipe/framework/formats/tensor.h:156-162]().
  - **Hardware Buffer Integration (Android)**: Uses `AHardwareBuffer` to enable zero-copy GPU-CPU data sharing via `GetAHardwareBufferReadView()` and `GetAHardwareBufferWriteView()` [mediapipe/framework/formats/tensor_ahwb.cc:118-141]().

Title: Tensor Data Layout and View Architecture
```mermaid
flowchart TD
    subgraph "Tensor Subsystem"
        T["mediapipe::Tensor"]
        SH["Tensor::Shape"]
        ET["Tensor::ElementType"]
        QP["Tensor::QuantizationParameters"]
        
        CRV["Tensor::CpuReadView"]
        CWV["Tensor::CpuWriteView"]
        AHW["Tensor::AHardwareBufferView"]
        OGL["Tensor::OpenGlBufferView"]
    end
    
    T --> SH
    T --> ET
    T --> QP
    
    T -->|"GetCpuReadView()"| CRV
    T -->|"GetCpuWriteView()"| CWV
    T -->|"GetAHardwareBufferReadView()"| AHW
    T -->|"GetOpenGlBufferWriteView()"| OGL
```
Sources: [mediapipe/framework/formats/tensor.h:81-162](), [mediapipe/framework/formats/tensor_ahwb.cc:118-141]()

### Image and Other Formats

- **ImageFrame**: CPU image container for bitmap pixel data [mediapipe/framework/formats/BUILD:74-76]().
- **Detection/Classification**: Protobuf message types registered via `mediapipe_register_type` for structured ML outputs such as bounding boxes, landmarks, and classification labels [mediapipe/framework/formats/BUILD:37-71]().

Sources:
- [mediapipe/framework/formats/tensor.h:81-162]()
- [mediapipe/framework/formats/tensor_ahwb.cc:118-141]()
- [mediapipe/framework/formats/BUILD:37-76]()

---

## Task Libraries and TaskRunner Subsystem

The `TaskRunner` API serves as a primary interface for interacting with MediaPipe graphs tailored for high-level ML tasks.

### TaskRunner Modes

- **Synchronous (`Process`)**: Blocks until batch processing completes.
- **Asynchronous (`Send`)**: Queues input packets and delivers outputs asynchronously through callback functions [mediapipe/tasks/cc/core/task_runner.h:61-131]().

### Initialization and Execution

- Configured with `TaskRunnerOptions` including graph configurations and operator resolvers.
- Integrates with logging factories for diagnostics and invocation performance tracing [mediapipe/tasks/cc/core/BUILD:23-27]().

Title: TaskRunner Execution Flow
```mermaid
flowchart LR
    subgraph "mediapipe::tasks::core::TaskRunner"
        TR["TaskRunner"]
        CG["CalculatorGraph"]
        SYNC["Synchronous Process"]
        ASYNC["Asynchronous Send"]
    end
    
    TR -->|"Initialize"| CG
    TR -->|"Process()"| SYNC
    TR -->|"Send()"| ASYNC
```
Sources: [mediapipe/tasks/cc/core/task_runner.h:61-131](), [mediapipe/tasks/cc/core/BUILD:23-27]()

### Task Base Options

- `BaseOptions` configures model asset sources, delegate selection (CPU, GPU, NPU/LiteRT), and performance options [mediapipe/tasks/cc/core/base_options.h:30-45]().

Sources:
- [mediapipe/tasks/cc/core/task_runner.h:61-131]()
- [mediapipe/tasks/cc/core/base_options.h:30-45]()
- [mediapipe/tasks/cc/core/BUILD:23-27]()

---

## Platform Support and Hardware Buffers

MediaPipe leverages platform-specific features to optimize performance, notably on Android via Android Hardware Buffers (`AHardwareBuffer`).

- **HardwareBuffer**: `mediapipe::HardwareBuffer` wraps Android's native `AHardwareBuffer` for zero-copy CPU/GPU buffer sharing [mediapipe/framework/formats/hardware_buffer_android.cc:47-58]().
- **EGL Sync Primitives**: Synchronization via EGL fence file descriptors coordinates GPU completion signaling for shared tensor memory [mediapipe/framework/formats/tensor_ahwb.cc:143-172]().
- **MapAHardwareBufferToGlBuffer**: Maps hardware buffers into OpenGL Shader Storage Buffer Objects (SSBOs) via `glBufferStorageExternalEXT` [mediapipe/framework/formats/tensor_ahwb.cc:64-84]().

Sources:
- [mediapipe/framework/formats/hardware_buffer_android.cc:47-58]()
- [mediapipe/framework/formats/tensor_ahwb.cc:64-84]()
- [mediapipe/framework/formats/tensor_ahwb.cc:143-172]()

---

# Summary

MediaPipe comprises a modular graph-based calculator framework built on packets carrying typed data, including media formats and tensors that efficiently map memory across CPU, GPU, and NPU architectures. The `TaskRunner` subsystem exposes high-level APIs managing graph execution modes for ML inference. Platform-specific subsystems leverage native memory sharing, hardware buffers, and sync primitives for high-performance execution.

---

# Page: Core Framework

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

# Page: Calculator Graph

# Calculator Graph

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
- [mediapipe/framework/calculator_node_test.cc](mediapipe/framework/calculator_node_test.cc)
- [mediapipe/framework/calculator_parallel_execution_test.cc](mediapipe/framework/calculator_parallel_execution_test.cc)
- [mediapipe/framework/calculator_runner.cc](mediapipe/framework/calculator_runner.cc)
- [mediapipe/framework/calculator_runner_test.cc](mediapipe/framework/calculator_runner_test.cc)
- [mediapipe/framework/counter_factory.cc](mediapipe/framework/counter_factory.cc)
- [mediapipe/framework/graph_output_stream.cc](mediapipe/framework/graph_output_stream.cc)
- [mediapipe/framework/graph_runtime_info.proto](mediapipe/framework/graph_runtime_info.proto)
- [mediapipe/framework/input_stream.h](mediapipe/framework/input_stream.h)
- [mediapipe/framework/input_stream_handler.cc](mediapipe/framework/input_stream_handler.cc)
- [mediapipe/framework/input_stream_handler.h](mediapipe/framework/input_stream_handler.h)
- [mediapipe/framework/input_stream_manager.cc](mediapipe/framework/input_stream_manager.cc)
- [mediapipe/framework/input_stream_manager_test.cc](mediapipe/framework/input_stream_manager_test.cc)
- [mediapipe/framework/input_stream_shard.h](mediapipe/framework/input_stream_shard.h)
- [mediapipe/framework/output_stream_handler.cc](mediapipe/framework/output_stream_handler.cc)
- [mediapipe/framework/output_stream_handler.h](mediapipe/framework/output_stream_handler.h)
- [mediapipe/framework/output_stream_manager.cc](mediapipe/framework/output_stream_manager.cc)
- [mediapipe/framework/output_stream_manager.h](mediapipe/framework/output_stream_manager.h)
- [mediapipe/framework/output_stream_manager_test.cc](mediapipe/framework/output_stream_manager_test.cc)
- [mediapipe/framework/packet_generator_graph.cc](mediapipe/framework/packet_generator_graph.cc)
- [mediapipe/framework/packet_test.cc](mediapipe/framework/packet_test.cc)
- [mediapipe/framework/packet_type.h](mediapipe/framework/packet_type.h)
- [mediapipe/framework/scheduler.cc](mediapipe/framework/scheduler.cc)
- [mediapipe/framework/scheduler.h](mediapipe/framework/scheduler.h)
- [mediapipe/framework/stream_handler/immediate_input_stream_handler_test.cc](mediapipe/framework/stream_handler/immediate_input_stream_handler_test.cc)
- [mediapipe/framework/subgraph.cc](mediapipe/framework/subgraph.cc)
- [mediapipe/framework/subgraph_test.cc](mediapipe/framework/subgraph_test.cc)
- [mediapipe/framework/test_calculators.cc](mediapipe/framework/test_calculators.cc)
- [mediapipe/framework/tool/BUILD](mediapipe/framework/tool/BUILD)
- [mediapipe/framework/tool/fill_packet_set.cc](mediapipe/framework/tool/fill_packet_set.cc)
- [mediapipe/framework/tool/graph_runtime_info_utils.cc](mediapipe/framework/tool/graph_runtime_info_utils.cc)
- [mediapipe/framework/tool/packet_generator_wrapper_calculator.cc](mediapipe/framework/tool/packet_generator_wrapper_calculator.cc)
- [mediapipe/framework/tool/packet_generator_wrapper_calculator.h](mediapipe/framework/tool/packet_generator_wrapper_calculator.h)
- [mediapipe/framework/tool/sink.cc](mediapipe/framework/tool/sink.cc)
- [mediapipe/framework/tool/sink.h](mediapipe/framework/tool/sink.h)
- [mediapipe/framework/tool/sink_test.cc](mediapipe/framework/tool/sink_test.cc)
- [mediapipe/framework/tool/subgraph_expansion.cc](mediapipe/framework/tool/subgraph_expansion.cc)
- [mediapipe/framework/tool/subgraph_expansion_test.cc](mediapipe/framework/tool/subgraph_expansion_test.cc)
- [mediapipe/framework/tool/template_parser.cc](mediapipe/framework/tool/template_parser.cc)
- [mediapipe/framework/tool/template_parser.h](mediapipe/framework/tool/template_parser.h)
- [mediapipe/framework/tool/test_util.cc](mediapipe/framework/tool/test_util.cc)
- [mediapipe/framework/tool/test_util.h](mediapipe/framework/tool/test_util.h)
- [mediapipe/framework/tool/test_util_test.cc](mediapipe/framework/tool/test_util_test.cc)
- [mediapipe/framework/tool/type_util.h](mediapipe/framework/tool/type_util.h)
- [mediapipe/framework/validated_graph_config.cc](mediapipe/framework/validated_graph_config.cc)
- [mediapipe/framework/validated_graph_config.h](mediapipe/framework/validated_graph_config.h)
- [mediapipe/framework/validated_graph_config_test.cc](mediapipe/framework/validated_graph_config_test.cc)
- [mediapipe/util/packet_test_util.h](mediapipe/util/packet_test_util.h)

</details>



This page explains the `CalculatorGraph` system, which is the foundation of the MediaPipe framework. A Calculator Graph is a directed acyclic graph (DAG) that connects processing nodes called calculators, allowing data to flow between them in a structured way. The `CalculatorGraph` class manages the lifecycle, execution flow, and data movement between calculator nodes [mediapipe/framework/calculator_graph.h:74-84]().

## Purpose and Core Concepts

The Calculator Graph serves as the primary execution engine within MediaPipe, providing:

1. A configurable processing pipeline through a graph structure.
2. Data flow management between processing nodes.
3. Synchronization and scheduling of calculator execution via `Scheduler` [mediapipe/framework/scheduler.h:45-53]().
4. Error handling and monitoring capabilities.

Sources:  
[mediapipe/framework/calculator_graph.h:74-84](), [mediapipe/framework/scheduler.h:45-53]()

## Architecture Overview

At its core, the Calculator Graph consists of nodes (`CalculatorNode`) connected by streams, with packets of data (`Packet`) flowing between them.

### Diagram: Calculator Graph High-Level Architecture
```mermaid
flowchart TB
subgraph "CalculatorGraph [mediapipe/framework/calculator_graph.h]"
    direction LR
    
    subgraph "InputSidePackets"
        ISP1["Packet 1"]
        ISP2["Packet 2"]
    end
    
    subgraph "GraphInputStreams"
        GI1["GraphInputStream"]
        GI2["GraphInputStream"]
    end
    
    subgraph "CalculatorNodes [mediapipe/framework/calculator_node.h]"
        C1["CalculatorNode 1"]
        C2["CalculatorNode 2"]
        C3["CalculatorNode 3"]
    end
    
    subgraph "GraphOutputStreams"
        GO1["OutputStreamManager"]
        GO2["OutputStreamManager"]
    end
    
    subgraph "OutputSidePackets"
        OSP["OutputSidePacketImpl"]
    end
    
    ISP1 -->|"Side Packet"| C1
    ISP2 -->|"Side Packet"| C2
    
    GI1 -->|"Packets"| C1
    GI2 -->|"Packets"| C2
    
    C1 -->|"Packets"| C2
    C1 -->|"Packets"| C3
    C2 -->|"Packets"| C3
    
    C2 -->|"Packets"| GO1
    C3 -->|"Packets"| GO2
    
    C3 -->|"Side Packet"| OSP
end
```

### Key Components

- **Calculators**: Processing nodes that receive input packets, perform computations, and produce output packets. Defined by `CalculatorBase` [mediapipe/framework/calculator_base.h:185-201]().
- **Streams**: Named channels that carry `Packet` objects between calculators.
- **Packets**: Data containers with a value and a `Timestamp` [mediapipe/framework/timestamp.h:60-70]().
- **Side Packets**: Static data provided to calculators at initialization time or generated by `PacketGenerator` [mediapipe/framework/validated_graph_config.cc:32-34]().
- **Scheduler**: The `Scheduler` class determines which calculators are ready to run and manages the thread pool via an `Executor` [mediapipe/framework/scheduler.h:45-62]().

Sources:  
[mediapipe/framework/calculator_graph.h:74-109](), [mediapipe/framework/calculator_node.h:125-145](), [mediapipe/framework/calculator_base.h:185-201](), [mediapipe/framework/scheduler.h:45-62]()

## CalculatorGraph Initialization and Configuration

The Calculator Graph is configured using a `CalculatorGraphConfig` protocol buffer, which describes all calculators, streams, side packets, and graph-level options [mediapipe/framework/calculator_graph.h:135-163](). Initialization validates and expands this configuration into an executable graph.

### Diagram: Initialization and Validation Flow
```mermaid
flowchart TD
subgraph "InitializationProcess"
    GC["CalculatorGraphConfig [mediapipe/framework/calculator.proto]"]
    VGC["ValidatedGraphConfig [mediapipe/framework/validated_graph_config.h]"]
    CG["CalculatorGraph [mediapipe/framework/calculator_graph.cc]"]
    
    GC -->|"ValidatedGraphConfig::Initialize"| VGC
    VGC -->|"CalculatorGraph::Initialize"| CG
    
    subgraph "InternalInitialization [mediapipe/framework/calculator_graph.cc]"
        IE["AddPredefinedExecutorConfigs"]
        IPG["PacketGeneratorGraph"]
        IS["InputStreamManager"]
        ICN["CalculatorNode"]
        IP["ProfilingContext"]
    end
    
    CG --> IE
    CG --> IPG
    CG --> IS
    CG --> ICN
    CG --> IP
end
```

### Initialization Steps

1. **Graph Validation**: The `ValidatedGraphConfig` class parses the user's `CalculatorGraphConfig`, checks for consistency, ensures all streams and side packets are properly connected and typed, and expands any subgraphs [mediapipe/framework/validated_graph_config.cc:15-50]().
2. **Executor Setup**: Graph executors, which manage thread pools and task scheduling, are configured. If the graph config specifies `num_threads`, a default `ThreadPoolExecutor` is added via `AddPredefinedExecutorConfigs` [mediapipe/framework/validated_graph_config.cc:122-145]().
3. **Subgraph Expansion**: Any subgraphs within the config are expanded using `tool::ExpandSubgraphs`, transforming them into ordinary calculators and streams with unique name prefixes [mediapipe/framework/tool/subgraph_expansion.cc:276-345]().
4. **Node Creation**: For each node in the validated config, a `CalculatorNode` is created and initialized with respective input/output stream managers, side packets, and the calculator instance [mediapipe/framework/calculator_node.cc:136-176]().

Sources:  
[mediapipe/framework/calculator_graph.cc:134-174](), [mediapipe/framework/validated_graph_config.cc:122-145](), [mediapipe/framework/tool/subgraph_expansion.cc:276-345](), [mediapipe/framework/calculator_node.cc:136-176]()

## Graph Execution and Scheduling

The `CalculatorGraph` manages the runtime execution of the graph with a `Scheduler` [mediapipe/framework/calculator_graph.h:54-55]() and supports both synchronous and asynchronous modes.

### Execution Modes

- **Synchronous Execution (`Run()`)**: Blocks until the graph completes processing all input packets [mediapipe/framework/calculator_graph.h:200-210]().
- **Asynchronous Execution (`StartRun()`)**: Starts the graph running in the background. The caller feeds input packets on streams using `AddPacketToInputStream()` and retrieves output asynchronously [mediapipe/framework/calculator_graph.h:212-230]().

### Scheduling Mechanism

The `Scheduler` class coordinates when calculator nodes are dispatched to underlying execution threads:
- It tracks node readiness and manages queue states through `SchedulerQueue` [mediapipe/framework/scheduler.h:36-52]().
- When input packets become available on all required input streams, the node is marked ready and added to the execution queue [mediapipe/framework/scheduler.cc:118-122]().
- The scheduler handles idle states, active source cleanup, and unthrottling via `HandleIdle()` [mediapipe/framework/scheduler.cc:126-185]().

### Diagram: Data Flow and Execution Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant CG as CalculatorGraph [mediapipe/framework/calculator_graph.cc]
    participant GIS as GraphInputStream
    participant Sch as Scheduler [mediapipe/framework/scheduler.cc]
    participant Node as CalculatorNode [mediapipe/framework/calculator_node.cc]
    participant Calc as CalculatorBase [mediapipe/framework/calculator_base.h]
    
    App->>CG: StartRun(side_packets)
    App->>CG: AddPacketToInputStream(stream, packet)
    CG->>GIS: PropagateUpdatesToMirrors
    GIS->>Sch: ScheduleNodeForProcess
    Sch->>Node: Prepare Context
    Node->>Calc: Process(CalculatorContext*)
    Calc->>Node: Output Packets
    Node->>CG: Propagate to downstream streams
    App->>CG: CloseAllInputStreams()
    CG->>Sch: WaitUntilDone()
```

Sources:  
[mediapipe/framework/calculator_graph.h:190-240](), [mediapipe/framework/scheduler.h:45-62](), [mediapipe/framework/scheduler.cc:118-185]()

## Subgraph Expansion

Subgraphs allow modular graph construction. They enable encapsulating reusable patterns as subgraphs, which are later expanded and merged into the main graph during validation.

- Unique prefixes are applied to node and stream names to avoid collisions in the expanded graph [mediapipe/framework/tool/subgraph_expansion.cc:276-345]().
- `Subgraph::GetConfig` provides the subgraph's graph configuration that replaces the subgraph node [mediapipe/framework/subgraph.h:56-70]().

### Diagram: Subgraph Expansion Mechanism
```mermaid
flowchart TD
subgraph "ExpansionLogic [mediapipe/framework/tool/subgraph_expansion.cc]"
    SN["Subgraph Node in CalculatorGraphConfig"]
    SGC["Subgraph::GetConfig Returns CalculatorGraphConfig"]
    PN["tool::PrefixNames Applies Unique Prefixes"]
    TN["tool::TransformNames Renames Streams and Nodes"]
    
    SN --> SGC
    SGC --> PN
    PN --> TN
    TN -->|"Merged into"| MG["Main Graph Config"]
end
```

Sources:  
[mediapipe/framework/tool/subgraph_expansion.cc:276-345](), [mediapipe/framework/subgraph.h:56-70]()

## Throttling and Backpressure

To manage memory and latency, the Calculator Graph uses a throttling mechanism based on the maximum queue size (`max_queue_size`) of input streams [mediapipe/framework/calculator_graph.h:118-126](). If the queues are full:

- `GraphInputStreamAddMode::WAIT_TILL_NOT_FULL`: Blocks and waits until none of the affected streams are full.
- `GraphInputStreamAddMode::ADD_IF_NOT_FULL`: Returns and does not add the packet if any affected input stream is full (useful for dropping frames in real-time pipelines).
- The scheduler automatically triggers `UnthrottleSources()` during idle checks to break deadlocks when queues drain [mediapipe/framework/scheduler.cc:161-172]().

Sources:  
[mediapipe/framework/calculator_graph.h:118-126](), [mediapipe/framework/scheduler.cc:161-172]()

## Monitoring and Profiling

MediaPipe includes profiling capabilities to monitor graph execution performance:

- `ProfilingContext` collects timing and latency statistics per calculator and stream during runtime [mediapipe/framework/calculator_graph.cc:138-140]().
- `GraphRuntimeInfo` records periodic snapshots of graph state for debugging [mediapipe/framework/calculator_graph.cc:69-70]().

Sources:  
[mediapipe/framework/calculator_graph.cc:69-70](), [mediapipe/framework/calculator_graph.cc:138-140]()

## Summary of Key Classes

| Class | Role | Source |
| :--- | :--- | :--- |
| `CalculatorGraph` | Main API for graph lifecycle and execution. | [mediapipe/framework/calculator_graph.h:109-120]() |
| `CalculatorNode` | Wraps an individual calculator and manages execution. | [mediapipe/framework/calculator_node.h:125-145]() |
| `Scheduler` | Orchestrates scheduling of nodes based on readiness. | [mediapipe/framework/scheduler.h:45-62]() |
| `ValidatedGraphConfig` | Validates and canonicalizes a graph configuration. | [mediapipe/framework/validated_graph_config.cc:15-30]() |
| `CalculatorContext` | Provides calculator runtime context and access. | [mediapipe/framework/calculator_context.h:204-213]() |

Sources:  
[mediapipe/framework/calculator_graph.h:109-120](), [mediapipe/framework/calculator_node.h:125-145](), [mediapipe/framework/scheduler.h:45-62](), [mediapipe/framework/validated_graph_config.cc:15-30](), [mediapipe/framework/calculator_context.cc:112]()

---

# Page: Data Formats and Packets

# Data Formats and Packets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/inference_calculator.proto](mediapipe/calculators/tensor/inference_calculator.proto)
- [mediapipe/calculators/tensor/inference_calculator_litert.cc](mediapipe/calculators/tensor/inference_calculator_litert.cc)
- [mediapipe/calculators/tensor/inference_runner_litert.cc](mediapipe/calculators/tensor/inference_runner_litert.cc)
- [mediapipe/calculators/tensor/inference_runner_litert.h](mediapipe/calculators/tensor/inference_runner_litert.h)
- [mediapipe/calculators/util/landmarks_transformation_calculator.cc](mediapipe/calculators/util/landmarks_transformation_calculator.cc)
- [mediapipe/framework/api2/node.h](mediapipe/framework/api2/node.h)
- [mediapipe/framework/api2/packet.h](mediapipe/framework/api2/packet.h)
- [mediapipe/framework/api2/packet_test.cc](mediapipe/framework/api2/packet_test.cc)
- [mediapipe/framework/deps/BUILD](mediapipe/framework/deps/BUILD)
- [mediapipe/framework/deps/file_helpers.cc](mediapipe/framework/deps/file_helpers.cc)
- [mediapipe/framework/deps/file_helpers.h](mediapipe/framework/deps/file_helpers.h)
- [mediapipe/framework/deps/mlock_helpers.cc](mediapipe/framework/deps/mlock_helpers.cc)
- [mediapipe/framework/deps/mlock_helpers.h](mediapipe/framework/deps/mlock_helpers.h)
- [mediapipe/framework/deps/mmapped_file.h](mediapipe/framework/deps/mmapped_file.h)
- [mediapipe/framework/deps/platform_strings.cc](mediapipe/framework/deps/platform_strings.cc)
- [mediapipe/framework/deps/platform_strings.h](mediapipe/framework/deps/platform_strings.h)
- [mediapipe/framework/deps/platform_strings_test.cc](mediapipe/framework/deps/platform_strings_test.cc)
- [mediapipe/framework/deps/registration.h](mediapipe/framework/deps/registration.h)
- [mediapipe/framework/deps/requires.h](mediapipe/framework/deps/requires.h)
- [mediapipe/framework/formats/BUILD](mediapipe/framework/formats/BUILD)
- [mediapipe/framework/formats/ahwb_gpu_releaser.cc](mediapipe/framework/formats/ahwb_gpu_releaser.cc)
- [mediapipe/framework/formats/ahwb_gpu_releaser.h](mediapipe/framework/formats/ahwb_gpu_releaser.h)
- [mediapipe/framework/formats/hardware_buffer.h](mediapipe/framework/formats/hardware_buffer.h)
- [mediapipe/framework/formats/hardware_buffer_android.cc](mediapipe/framework/formats/hardware_buffer_android.cc)
- [mediapipe/framework/formats/tensor.cc](mediapipe/framework/formats/tensor.cc)
- [mediapipe/framework/formats/tensor.h](mediapipe/framework/formats/tensor.h)
- [mediapipe/framework/formats/tensor_ahwb.cc](mediapipe/framework/formats/tensor_ahwb.cc)
- [mediapipe/framework/formats/tensor_ahwb_gpu_test.cc](mediapipe/framework/formats/tensor_ahwb_gpu_test.cc)
- [mediapipe/framework/formats/tensor_ahwb_test.cc](mediapipe/framework/formats/tensor_ahwb_test.cc)
- [mediapipe/framework/memory_manager.h](mediapipe/framework/memory_manager.h)
- [mediapipe/framework/packet.cc](mediapipe/framework/packet.cc)
- [mediapipe/framework/packet.h](mediapipe/framework/packet.h)
- [mediapipe/framework/packet_registration_test.cc](mediapipe/framework/packet_registration_test.cc)
- [mediapipe/framework/port/BUILD](mediapipe/framework/port/BUILD)
- [mediapipe/framework/port/libyuv_port.h](mediapipe/framework/port/libyuv_port.h)
- [mediapipe/framework/port/requires.h](mediapipe/framework/port/requires.h)
- [mediapipe/framework/profiler/BUILD](mediapipe/framework/profiler/BUILD)
- [mediapipe/framework/profiler/profiler_resource_util.cc](mediapipe/framework/profiler/profiler_resource_util.cc)
- [mediapipe/framework/profiler/profiler_resource_util.h](mediapipe/framework/profiler/profiler_resource_util.h)
- [mediapipe/framework/profiler/profiler_resource_util_android.cc](mediapipe/framework/profiler/profiler_resource_util_android.cc)
- [mediapipe/framework/profiler/profiler_resource_util_android_hal.cc](mediapipe/framework/profiler/profiler_resource_util_android_hal.cc)
- [mediapipe/framework/tool/options_field_util.cc](mediapipe/framework/tool/options_field_util.cc)
- [mediapipe/framework/tool/testdata/BUILD](mediapipe/framework/tool/testdata/BUILD)
- [third_party/google_toolbox_for_mac.BUILD](third_party/google_toolbox_for_mac.BUILD)

</details>



This document explains the fundamental data container systems in MediaPipe: **Packets** and **Tensors**. These systems form the foundation for data representation and transfer throughout the framework. For information about how data flows through the MediaPipe framework, see [Calculator Graph](2.1).

## Core Packet System

MediaPipe's packet system provides a generic, type-safe container mechanism for passing data between calculators in a MediaPipe graph.

### Packet Class Hierarchy
```mermaid
classDiagram
    class Packet {
        +IsEmpty() bool
        +Get<T>() const T&
        +Timestamp() Timestamp
        +At(Timestamp) Packet
        -holder_ shared_ptr<HolderBase>
    }
    
    class HolderBase {
        <<interface>>
        +DebugTypeName() string
        +RegisteredTypeName() string
    }
    
    class "Holder<T>" {
        +data() const T&
        -data_ T
    }
    
    class "api2::Packet<T>" {
        +Get() const T&
        +At(Timestamp) Packet<T>
        +IsEmpty() bool
    }
    
    Packet o-- HolderBase : "contains"
    HolderBase <|-- "Holder<T>" : "implements"
    Packet <-- "api2::Packet<T>" : "interoperates"
```
Sources: [mediapipe/framework/packet.h:59-181](), [mediapipe/framework/api2/packet.h:39-130]()

### Packet Class

The `Packet` class is a generic container implemented as a reference-counted pointer to a `HolderBase` [mediapipe/framework/packet.h:77-80](). This design allows for fast, shallow copies when passing data between calculators.

Key features include:
- **Type Safety**: Data is accessed via `Get<T>()`, which performs runtime type checking against the internal holder [mediapipe/framework/packet.h:120-121]().
- **Immutability**: Once created, the data within a packet is typically treated as immutable to allow safe concurrent reads from multiple threads [mediapipe/framework/packet.h:118-119]().
- **Timestamps**: Every packet is associated with a `Timestamp`, essential for synchronization in the `CalculatorGraph` [mediapipe/framework/packet.h:106-111]().

Packeting mechanism supports also sharing and consumption patterns with optional unique ownership transfer functions. Packet creation prefers the `MakePacket<T>(data)` utility for simplicity and consistency.

Sources: [mediapipe/framework/packet.h:74-121](), [mediapipe/framework/timestamp.h:23-35]()

### Typed Packets (API2)

The `api2::Packet<T>` provides a modern, type-safe wrapper around the legacy `Packet`. It allows developers to work with specific types without manual casting and provides a cleaner interface for packet operations [mediapipe/framework/api2/packet.h:39-130]().

| Feature            | Legacy `Packet`             | `api2::Packet<T>`           |
|--------------------|----------------------------|-----------------------------|
| **Type Access**    | `packet.Get<float>()`        | `packet.Get()`              |
| **Empty Check**    | `packet.IsEmpty()`           | `packet.IsEmpty()`          |
| **Conversion**     | N/A                         | `ToOldPacket()`, `FromOldPacket()` |

This typed packet interoperates seamlessly with legacy Packet instances, sharing the same underlying data holder and timestamp [mediapipe/framework/api2/packet.h:132-135]().

Sources: [mediapipe/framework/api2/packet.h:79-94](), [mediapipe/framework/api2/packet.h:132-135]()

---

## Tensor System

The `Tensor` class is a specialized container for multi-dimensional data, supporting seamless sharing across CPU, OpenGL, Metal, and Android Hardware Buffers (AHWB) [mediapipe/framework/formats/tensor.h:81-83]().

### Tensor Class Structure
```mermaid
classDiagram
    class Tensor {
        +ElementType element_type
        +Shape shape
        +GetCpuReadView() CpuView
        +GetCpuWriteView() CpuView
        +GetOpenGlBufferReadView() OpenGlBufferView
        +GetOpenGlBufferWriteView() OpenGlBufferView
        +GetAHardwareBufferReadView() AHardwareBufferView
        +GetAHardwareBufferWriteView() AHardwareBufferView
        -valid_ int
        -mtl_resources_ MtlResources*
        -view_mutex_ absl::Mutex
    }
    
    class View {
        <<interface>>
        -lock_ unique_ptr<absl::MutexLock>
    }
    
    class CpuView {
        +buffer<P>() P*
    }
    
    class OpenGlBufferView {
        +name() GLuint
    }
    
    class AHardwareBufferView {
        +handle() AHardwareBuffer*
        +SetReadingFinishedFunc(func)
        +SetReleaseCallback(func)
    }
    
    Tensor o-- View : "manages"
    View <|-- CpuView
    View <|-- OpenGlBufferView
    View <|-- AHardwareBufferView
```
Sources: [mediapipe/framework/formats/tensor.h:106-179](), [mediapipe/framework/formats/tensor.h:194-205]()

### Element Types and Shapes

Tensors support various data types defined in `Tensor::ElementType`, including:
- `kFloat32`
- `kFloat16`
- `kUInt8`
- `kInt8`
- `kInt32`
- `kInt64`
- `kChar`
- `kBool`

This is declared in an enum within the Tensor class [mediapipe/framework/formats/tensor.h:121-131]().

`Shape` is a struct holding the tensor dimensions and a boolean flag indicating if the shape is dynamic (subject to change, requiring interpreter reallocation) [mediapipe/framework/formats/tensor.h:135-153](). The total number of elements in the tensor is computed via the product of dimensions.

### Tensor Views and Data Access

A **View** is a RAII style scoped object that grants safe access to the tensor data in a particular backend (CPU, GPU, or AHWB). Acquiring a view locks the tensor's internal mutex to prevent concurrent conflicting accesses.

- **CPU Views:**
  - `GetCpuReadView()` returns a read-only view to CPU data.
  - `GetCpuWriteView()` returns a writable view to CPU data.
  - Access to raw buffer pointers is provided with type safety via templates, e.g., `buffer<float>()` [mediapipe/framework/formats/tensor.h:196-214]().

- **GPU Views:**
  - `GetOpenGlBufferReadView()` / `GetOpenGlBufferWriteView()` expose OpenGL SSBO handles for GPU-backed tensor storage [mediapipe/framework/formats/tensor.h:296-304]().
  - If compiled with Metal support, `MtlBufferView` is used similarly [mediapipe/framework/formats/tensor.cc:132-160]().

- **Synchronization:**
  - Internally, the `valid_` flags track which backends have up-to-date data (e.g., `kValidCpu`, `kValidOpenGlBuffer`, `kValidAHardwareBuffer`).
  - Requesting a specific backend view synchronizes data from other backends as needed.

It ensures no data races or inconsistent views occur during asynchronous GPU or AHWB operations [mediapipe/framework/formats/tensor.h:84-103](), [mediapipe/framework/formats/tensor.cc:165-181]().

Sources: [mediapipe/framework/formats/tensor.h:81-103](), [mediapipe/framework/formats/tensor.cc:165-181]()

---

## Multi-Backend Memory Management

MediaPipe supports zero-copy or low-latency data transfers among CPU, GPU, and platform-specialized buffers such as Android Hardware Buffers (AHWB).

### Android Hardware Buffer (AHWB)

On Android (API 26+), `Tensor` can allocate and manage an `AHardwareBuffer` as its memory backing. This enables zero-copy sharing between ML inference systems (e.g., TensorFlow Lite) and rendering APIs, improving efficiency by avoiding extra data copies [mediapipe/framework/formats/tensor_ahwb.cc:118-140]().

### AHWB Data Flow and Synchronization

```mermaid
sequenceDiagram
    participant C as Calculator
    participant T as Tensor
    participant G as GPU/AHWB
    C->>T: GetAHardwareBufferWriteView()
    T->>T: AllocateAHardwareBuffer()
    T-->>C: Return AHardwareBufferView
    C->>G: Write to AHWB via Native API
    C->>T: SetWritingFinishedFD(fd)
    Note over T,G: Tensor tracks usage and synchronization via TensorAhwbUsage and EGL sync objects.
```
Sources: [mediapipe/framework/formats/tensor_ahwb.cc:118-190]()

Tensors manage the lifecycle and synchronization of AHWB usage through a list of `TensorAhwbUsage` objects. This system tracks read/write accesses, coordinates synchronization fences (fence file descriptors on Android), and manages release callbacks to ensure consistency and safe multi-reader scenarios [mediapipe/framework/formats/tensor_ahwb.cc:118-190]().

### Synchronization Mechanisms

- **Mutex Locks:**  
  Each Tensor View holds an `absl::MutexLock` guard locking the tensor’s internal `view_mutex_` to prevent concurrent conflicting access [mediapipe/framework/formats/tensor.h:114-115]().
  
- **Fence File Descriptors (fd):**  
  On Android, asynchronous writes and reads are coordinated using fence FDs to signal completion of GPU or ACE hardware buffer operations without blocking CPU threads [mediapipe/framework/formats/tensor_ahwb.cc:143-166]().
  
- **EGL Sync Objects:**  
  Functions like `eglCreateSyncKHR` and `eglDupNativeFenceFDANDROID` create and duplicate EGL sync primitives linking OpenGL and AHWB lifecycles [mediapipe/framework/formats/tensor_ahwb.cc:143-156]().

These mechanisms ensure efficient zero-copy GPU-to-CPU sharing while maintaining correct synchronization, crucial for concurrent execution in complex MediaPipe graphs.

Sources: [mediapipe/framework/formats/tensor.h:107-117](), [mediapipe/framework/formats/tensor_ahwb.cc:37-58](), [mediapipe/framework/formats/tensor_ahwb.cc:143-160]()

---

## Common Data Formats

While `Packet` can hold arbitrary C++ types, MediaPipe defines standard protobuf-based or native data formats for consistent use across calculators.

| Format           | Proto / Class                    | Purpose                                    |
|------------------|---------------------------------|--------------------------------------------|
| **ImageFrame**   | `ImageFrame`                    | CPU-based image container (color, gray, etc.) [mediapipe/framework/formats/image_frame.h:21-35]() |
| **Matrix**       | `Matrix`                       | Eigen-based matrix data, used for audio and feature processing [mediapipe/framework/formats/matrix.h:27-35]() |
| **Detection**    | `::mediapipe::Detection`       | Bounding boxes, object detection results [mediapipe/framework/formats/BUILD:37-41]() |
| **Classification** | `ClassificationList`           | Classification labels and probabilities [mediapipe/framework/formats/BUILD:56-60]() |
| **TimeSeriesHeader** | `TimeSeriesHeader`              | Metadata for audio/time-series streams [mediapipe/framework/formats/BUILD:95-97]() |

These standardized formats are registered with the framework for serialization, graph description, and validation by `mediapipe_register_type` macro in the BUILD system [mediapipe/framework/formats/BUILD:43-53]().

### Packet Registration

For custom or built-in data types to be usable in packets within the graph, they must be registered with MediaPipe's type system. This enables stable string identifiers for types, supports protobuf serialization, and enforces type correctness during graph validation and execution.

MediaPipe uses the macro `mediapipe_register_type` in BUILD files to register types with their protobuf headers and associated C++ classes [mediapipe/framework/deps/registration.h:172-197](), [mediapipe/framework/formats/BUILD:19-20]().

Sources: [mediapipe/framework/formats/BUILD:231-233](), [mediapipe/framework/formats/BUILD:114-116](), [mediapipe/framework/formats/BUILD:37-41](), [mediapipe/framework/formats/BUILD:95-97](), [mediapipe/framework/deps/registration.h:172-197](), [mediapipe/framework/formats/BUILD:43-53]()

---

# Summary Diagram: Data Format to Code Entities Mapping

```mermaid
graph TD
    NF["Natural Format"] -->|contains| P["Packet"]
    P -->|uses| HolderBase["HolderBase"]
    HolderBase -->|implemented by| HolderT["Holder<T>"]
    P <--> API2Packet["api2::Packet<T>"]

    NF["Natural Format"] -->|includes| TensorFormat["Tensor"]
    TensorFormat -->|has| ElementType["ElementType Enum"]
    TensorFormat -->|has| Shape["Shape Struct"]
    TensorFormat -->|provides| ViewSystem["View System"]
    ViewSystem --> CpuView["CpuView"]
    ViewSystem --> OpenGLView["OpenGlBufferView"]
    ViewSystem --> AHwbView["AHardwareBufferView"]

    AHwbView -->|manages sync| AHWBSync["Android Hardware Buffer Sync"]
    AHWBSync --> EGLSync["EGL Sync objects"]
    AHWBSync --> FenceFD["Fence File Descriptors"]

    P -->|passes| ImageFrame["ImageFrame (CPU Image)"]
    P -->|passes| Matrix["Matrix (Eigen wrapper)"]
    P -->|passes| Detection["Detection proto"]
    P -->|passes| Classification["Classification proto"]
    P -->|passes| TimeSeriesHeader["TimeSeriesHeader proto"]

    style NF fill:#f9f,stroke:#333,stroke-width:1px
    style P fill:#ccf,stroke:#333,stroke-width:1px
    style TensorFormat fill:#cfc,stroke:#333,stroke-width:1px
    style AHwbView fill:#fcf,stroke:#333,stroke-width:1px
    style AHWBSync fill:#ffc,stroke:#333,stroke-width:1px
```
Sources: [mediapipe/framework/packet.h:59-181](), [mediapipe/framework/formats/tensor.h:81-179]()

# Summary Diagram: Packet and Tensor Roles in MediaPipe Data Flow

```mermaid
flowchart LR
    CalculatorA["Calculator A"] -->|outputs| PacketA["Packet<Tensor/ImageFrame/...>"]
    PacketA -->|enqueued into| OutputStream["Output Stream"]
    OutputStream -->|read by| CalculatorB["Calculator B"]
    CalculatorB -->|consumes| PacketB["Packet<Tensor/ImageFrame/...>"]

    PacketA -->|internally holds| HolderBase["HolderBase<T>"]
    HolderBase -->|stores| Data["Native Data (Tensor, ImageFrame, proto)"]

    Tensor <-- Data
    ImageFrame <-- Data
    Detection <-- Data

    Note["Packet abstracts data passing with type-checking and timestamps"]
    PacketA -.-> Note
    PacketB -.-> Note

    Tensor --> CpuView["CPU View"]
    Tensor --> OpenGLView["OpenGL View"]
    Tensor --> AHwbView["AHWB View"]
```
Sources: [mediapipe/framework/packet.h:59-181](), [mediapipe/framework/formats/tensor.h:81-179]()

Sources:  
- Packet system: [mediapipe/framework/packet.h:59-181](), [mediapipe/framework/api2/packet.h:39-130]()  
- Tensor and View: [mediapipe/framework/formats/tensor.h:81-179](), [mediapipe/framework/formats/tensor.cc:130-160]()  
- AHWB and synchronization: [mediapipe/framework/formats/tensor_ahwb.cc:25-190]()  
- Common formats and registration: [mediapipe/framework/formats/BUILD:37-53](), [mediapipe/framework/deps/registration.h:172-197]()

---

# Page: API2 and API3 Frameworks

# API2 and API3 Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/tensor_span.cc](mediapipe/calculators/tensor/tensor_span.cc)
- [mediapipe/calculators/tensor/tensor_span.h](mediapipe/calculators/tensor/tensor_span.h)
- [mediapipe/calculators/util/landmarks_smoothing_calculator.proto](mediapipe/calculators/util/landmarks_smoothing_calculator.proto)
- [mediapipe/framework/api2/BUILD](mediapipe/framework/api2/BUILD)
- [mediapipe/framework/api2/builder.h](mediapipe/framework/api2/builder.h)
- [mediapipe/framework/api2/builder_test.cc](mediapipe/framework/api2/builder_test.cc)
- [mediapipe/framework/api2/port.h](mediapipe/framework/api2/port.h)
- [mediapipe/framework/api2/port_test.cc](mediapipe/framework/api2/port_test.cc)
- [mediapipe/framework/api2/stream/BUILD](mediapipe/framework/api2/stream/BUILD)
- [mediapipe/framework/api2/stream/image_size.h](mediapipe/framework/api2/stream/image_size.h)
- [mediapipe/framework/api2/stream/image_size_test.cc](mediapipe/framework/api2/stream/image_size_test.cc)
- [mediapipe/framework/api2/stream/loopback.h](mediapipe/framework/api2/stream/loopback.h)
- [mediapipe/framework/api2/stream/loopback_test.cc](mediapipe/framework/api2/stream/loopback_test.cc)
- [mediapipe/framework/api2/stream/merge.h](mediapipe/framework/api2/stream/merge.h)
- [mediapipe/framework/api2/stream/merge_test.cc](mediapipe/framework/api2/stream/merge_test.cc)
- [mediapipe/framework/api2/stream/presence.h](mediapipe/framework/api2/stream/presence.h)
- [mediapipe/framework/api2/stream/presence_test.cc](mediapipe/framework/api2/stream/presence_test.cc)
- [mediapipe/framework/api2/stream/segmentation_smoothing.cc](mediapipe/framework/api2/stream/segmentation_smoothing.cc)
- [mediapipe/framework/api2/stream/segmentation_smoothing.h](mediapipe/framework/api2/stream/segmentation_smoothing.h)
- [mediapipe/framework/api2/stream/segmentation_smoothing_test.cc](mediapipe/framework/api2/stream/segmentation_smoothing_test.cc)
- [mediapipe/framework/api2/stream/smoothing.cc](mediapipe/framework/api2/stream/smoothing.cc)
- [mediapipe/framework/api2/stream/smoothing.h](mediapipe/framework/api2/stream/smoothing.h)
- [mediapipe/framework/api2/stream/smoothing_test.cc](mediapipe/framework/api2/stream/smoothing_test.cc)
- [mediapipe/framework/api3/BUILD](mediapipe/framework/api3/BUILD)
- [mediapipe/framework/api3/any.h](mediapipe/framework/api3/any.h)
- [mediapipe/framework/api3/calculator_context.h](mediapipe/framework/api3/calculator_context.h)
- [mediapipe/framework/api3/calculator_context_test.cc](mediapipe/framework/api3/calculator_context_test.cc)
- [mediapipe/framework/api3/calculator_contract.h](mediapipe/framework/api3/calculator_contract.h)
- [mediapipe/framework/api3/contract.h](mediapipe/framework/api3/contract.h)
- [mediapipe/framework/api3/function_runner.h](mediapipe/framework/api3/function_runner.h)
- [mediapipe/framework/api3/function_runner_internal.cc](mediapipe/framework/api3/function_runner_internal.cc)
- [mediapipe/framework/api3/function_runner_internal.h](mediapipe/framework/api3/function_runner_internal.h)
- [mediapipe/framework/api3/function_runner_test.cc](mediapipe/framework/api3/function_runner_test.cc)
- [mediapipe/framework/api3/graph.h](mediapipe/framework/api3/graph.h)
- [mediapipe/framework/api3/internal/BUILD](mediapipe/framework/api3/internal/BUILD)
- [mediapipe/framework/api3/internal/contract_fields.h](mediapipe/framework/api3/internal/contract_fields.h)
- [mediapipe/framework/api3/internal/contract_to_tuple.h](mediapipe/framework/api3/internal/contract_to_tuple.h)
- [mediapipe/framework/api3/internal/contract_to_tuple_test.cc](mediapipe/framework/api3/internal/contract_to_tuple_test.cc)
- [mediapipe/framework/api3/internal/graph_builder.h](mediapipe/framework/api3/internal/graph_builder.h)
- [mediapipe/framework/api3/internal/graph_builder_test.cc](mediapipe/framework/api3/internal/graph_builder_test.cc)
- [mediapipe/framework/api3/internal/port_base.h](mediapipe/framework/api3/internal/port_base.h)
- [mediapipe/framework/api3/internal/specializers.h](mediapipe/framework/api3/internal/specializers.h)
- [mediapipe/framework/api3/one_of_test.cc](mediapipe/framework/api3/one_of_test.cc)
- [mediapipe/framework/api3/packet.h](mediapipe/framework/api3/packet.h)
- [mediapipe/framework/api3/packet_test.cc](mediapipe/framework/api3/packet_test.cc)
- [mediapipe/framework/api3/side_packet.h](mediapipe/framework/api3/side_packet.h)
- [mediapipe/framework/api3/stream.h](mediapipe/framework/api3/stream.h)
- [mediapipe/framework/api3/subgraph.h](mediapipe/framework/api3/subgraph.h)
- [mediapipe/framework/api3/subgraph_context.h](mediapipe/framework/api3/subgraph_context.h)
- [mediapipe/framework/api3/subgraph_test.cc](mediapipe/framework/api3/subgraph_test.cc)
- [mediapipe/framework/api3/testing/BUILD](mediapipe/framework/api3/testing/BUILD)
- [mediapipe/framework/api3/testing/generator.proto](mediapipe/framework/api3/testing/generator.proto)
- [mediapipe/objc/MPPCameraInputSource.h](mediapipe/objc/MPPCameraInputSource.h)

</details>



The API2 and API3 frameworks are MediaPipe's modern C++ interfaces designed to build and manipulate processing graphs in a type-safe and expressive manner. These frameworks provide fluent builder patterns, typed nodes, and calculator interfaces that improve developer productivity and reduce runtime errors compared to the legacy interfaces.

- **API2** focuses on the builder pattern for constructing graphs, strongly typed streams, and typed port declarations [mediapipe/framework/api2/builder.h:25-180]().
- **API3** builds on API2 by introducing strongly typed calculator context access, advanced node definitions, and the `FunctionRunner` that treats graphs as callable functions [mediapipe/framework/api3/function_runner.h:120-181](), [mediapipe/framework/api3/calculator_context.h:43-114]().

---

## Overview

The API2 and API3 frameworks together provide a comprehensive, type-safe system to construct, configure, and run MediaPipe graphs using modern C++ idioms.

### High-Level Class Relationships

```mermaid
classDiagram
    class Graph {
        +AddNode()
        +In()
        +Out()
        +SideIn()
        +SideOut()
        +GetConfig()
    }
    
    class NodeBase {
        +In()
        +Out()
        +SideIn()
        +SideOut()
        +GetOptions()
    }
    
    class PortBase {
        +IsOptional()
        +IsMultiple()
        +Tag()
    }
    
    class "Stream<T>" {
        +SetName()
        +ConnectTo()
    }
    
    class "Packet<T>" {
        +Get()
        +At()
        +IsEmpty()
        +Share()
    }
    
    class FunctionRunner {
        +Run(inputs...)
    }
    
    Graph --> NodeBase : contains
    NodeBase --> PortBase : accesses
    PortBase --> "Stream<T>" : creates
    "Stream<T>" --> "Packet<T>" : carries
    FunctionRunner ..> Graph : wraps
```

- The `Graph` is the container for nodes [mediapipe/framework/api2/builder.h:37-71]().
- `NodeBase` represents individual computation units with typed inputs and outputs [mediapipe/framework/api2/builder.h:38]().
- Ports (inputs, outputs, side inputs/outputs) define data interfaces [mediapipe/framework/api2/port.h:38-68]().
- Streams carry packets of typed data between nodes [mediapipe/framework/api2/builder.h:165-170]().
- Packets encapsulate immutable timestamped data [mediapipe/framework/api3/packet.h:31-45]().
- The `FunctionRunner` allows synchronous, function-like execution of graphs [mediapipe/framework/api3/function_runner.h:120-181]().

Sources: [mediapipe/framework/api2/builder.h:25-180](), [mediapipe/framework/api2/packet.h:31-105](), [mediapipe/framework/api2/port.h:17-69](), [mediapipe/framework/api3/function_runner.h:120-181]().

---

## Core Components

### Packet System (API2 and API3)

Packets are the fundamental containers for data flowing in MediaPipe graphs. API2 and API3 provide strong typing over the legacy untyped `mediapipe::Packet`. Key highlights:

- `api2::Packet<T>` and `api3::Packet<T>` wrap `mediapipe::Packet`, enforcing static-type payload access [mediapipe/framework/api3/packet.h:43-105]().
- Supports move and copy semantics with shallow copy behavior for efficiency [mediapipe/framework/api3/packet.h:33-36]().
- Provides `GetOrDie()` to access the contained payload [mediapipe/framework/api3/packet.h:66]().
- Supports `At()` to associate packets with timestamps [mediapipe/framework/api3/packet.h:68-70]().
- Can be seamlessly converted back and forth with legacy packets using `WrapLegacyPacket` [mediapipe/framework/api3/packet.h:107-119]().

```mermaid
classDiagram
    class PacketBase {
        +timestamp()
        +IsEmpty()
        +Get~T~()
        +Share~T~()
        +ValidateAsType~T~()
    }
    
    class "api2::Packet<T>" {
        +Get()
        +operator*()
        +operator->()
        +At()
    }
    
    class "api2::Packet<OneOf<T...>>" {
        +Has~T~()
        +Visit()
        +At()
    }
    
    PacketBase <|-- "api2::Packet<T>"
    PacketBase <|-- "api2::Packet<OneOf<T...>>"
    
    class mediapipe_Packet["mediapipe::Packet"] {
        +Get~T~()
        +Timestamp()
        +IsEmpty()
    }
    
    mediapipe_Packet <.. PacketBase : FromOldPacket / ToOldPacket
```

- `OneOf<T...>` variants are supported for payloads that can be one of multiple types, with helpers to check which type is active [mediapipe/framework/api3/one_of_test.cc:42-63]().

Sources: [mediapipe/framework/api2/packet.h:31-117](), [mediapipe/framework/api3/packet.h:29-105](), [mediapipe/framework/packet.h:88-294]().

---

### Port and Contract System

Ports define nodes' input and output interfaces with associated types and tags. Contracts group these ports, providing static compile-time checking and concise declaration.

- `PortBase` stores metadata such as the port tag, optionality, and multiplicity [mediapipe/framework/api2/port.h:40-68]().
- Derived classes like `Input<T>`, `Output<T>`, `SideInput<T>`, and `SideOutput<T>` represent different port categories [mediapipe/framework/api2/port.h:72-83]().
- API3 introduces `Contract` structures inside node definitions that describe inputs, outputs, side inputs, and options [mediapipe/framework/api3/calculator_context.h:43-45]().

```mermaid
classDiagram
    class PortBase {
        +IsOptional()
        +IsMultiple()
        +Tag()
    }
    
    class "Input<T>" {
        +Optional
        +Multiple
    }
    
    class "Output<T>" {
        +Optional
        +Multiple
    }
    
    PortBase <|-- "Input<T>"
    PortBase <|-- "Output<T>"
    
    class Node {
        <<interface>>
        +Contract~S~ contract
    }
    
    Node --> "Input<T>" : defines
    Node --> "Output<T>" : defines
```

This system enables type-safe construction and connection of streams during graph builds [mediapipe/framework/api2/builder.h:170-198]().

Sources: [mediapipe/framework/api2/port.h:38-83](), [mediapipe/framework/api3/contract.h:20-45](), [mediapipe/framework/api3/node.h:25-30]().

---

### API3 Calculator Context

API3 provides a strongly typed context class for calculators, exposing typed accessors for inputs, outputs, side packets, and options [mediapipe/framework/api3/calculator_context.h:43-88]().

This context class wraps the generic `mediapipe::CalculatorContext` but overlays the node's contract to provide type-safe accessors [mediapipe/framework/api3/calculator_context.h:44-56]().

```mermaid
flowchart LR
    GenericCC["mediapipe::CalculatorContext"] --> Holder["internal_port::CalculatorContextHolder"]
    Holder --> API3CC["api3::CalculatorContext<NodeT>"]
    API3CC -- "input_name.GetOrDie()" --> Data["Typed Payload"]
```

- Inputs can be queried for presence, payload extraction, and packet access [mediapipe/framework/api3/calculator_context.h:129-158]().
- Side inputs and outputs are similarly accessed with proper type safety [mediapipe/framework/api3/calculator_context.h:43-70]().
- Resources and services can be accessed through this context for external dependencies [mediapipe/framework/api3/calculator_context.h:63-83]().

Sources: [mediapipe/framework/api3/calculator_context.h:43-114]().

---

## Building Graphs

### Fluent Builder Pattern (API2)

API2 provides a fluent builder API to construct graphs by connecting typed streams and side packets [mediapipe/framework/api2/builder.h:170-198]().

Example construction:

```cpp
// Create a graph
api2::builder::Graph graph;

// Define graph inputs
auto input = graph.In("IN").SetName("base");
auto side_in = graph.SideIn("SIDE").SetName("side");

// Add a node and connect streams/side packets
auto& foo = graph.AddNode("Foo");
input >> foo.In("BASE");
side_in >> foo.SideIn("SIDE");

// Define graph output
foo.Out("OUT").SetName("out") >> graph.Out("OUT");

// Retrieve the final CalculatorGraphConfig
CalculatorGraphConfig config = graph.GetConfig();
```

Key points:

- `Graph::In` and `Graph::SideIn` create input streams and side packets for the graph with optional names [mediapipe/framework/api2/builder_test.cc:34-35]().
- Nodes are added by name or type and expose typed input/output port handles [mediapipe/framework/api2/builder_test.cc:37-40]().
- Streams support `operator>>` for connecting to destination ports [mediapipe/framework/api2/builder_test.cc:38-43]().
- Executors and stream handlers can be assigned to nodes for scheduling and buffering control [mediapipe/framework/api2/builder_test.cc:77-177]().

Sources: [mediapipe/framework/api2/builder.h:25-180](), [mediapipe/framework/api2/builder_test.cc:31-67]().

---

### FunctionRunner (API3)

API3 introduces the `FunctionRunner` which treats a MediaPipe graph as a callable C++ function. This enables easier integration and synchronous execution [mediapipe/framework/api3/function_runner.h:120-171]():

```mermaid
flowchart TD
    BuildFn["BuildGraphFn (Lambda)"] --> RunnerBuilder["api3::FunctionRunnerBuilder"]
    RunnerBuilder -- "Create()" --> Runner["api3::FunctionRunner"]
    InputData["Input Packets"] -- "Run()" --> Runner
    Runner -- "Return" --> OutputData["Output Packet(s)"]
```

Usage example:

```cpp
MP_ASSERT_OK_AND_ASSIGN(
    auto runner,
    Runner::For([](GenericGraph& graph, Stream<int> in) -> Stream<int> {
      auto& node = graph.AddNode<MultiplicationNode>();
      node.in.Set(in);
      return node.out.Get();
    }).Create());

// Synchronous execution
MP_ASSERT_OK_AND_ASSIGN(Packet<int> output,
                        runner.Run(MakePacket<int>(20)));
```

Features:

- `Runner::For` accepts a lambda or functor describing graph construction [mediapipe/framework/api3/function_runner.h:120-171]().
- `FunctionRunner::Run` accepts input packets and returns output packets synchronously [mediapipe/framework/api3/function_runner.h:69-88]().
- Supports multiple input and output streams with tuple unpacking [mediapipe/framework/api3/function_runner.h:76-87]().
- Allows setting default executors for nodes [mediapipe/framework/api3/function_runner_test.cc:178]().

Sources: [mediapipe/framework/api3/function_runner.h:120-171](), [mediapipe/framework/api3/function_runner_test.cc:100-200]().

---

## Node and Calculator Implementation

### API2 / API3 Node Interface

Nodes are defined as C++ structs inheriting from `Node<TagName>` and specifying a `Contract` template that declares all ports [mediapipe/framework/api3/function_runner_test.cc:49-56]().

Example of node declaration:

```cpp
struct MultiplicationNode : Node<"Multiplication"> {
  template <typename S>
  struct Contract {
    Input<S, int> in{"IN"};
    Optional<SideInput<S, int>> multiplier{"MULTIPLIER"};
    Output<S, int> out{"OUT"};
  };
};
```

- `S` is the stream type specifier, usually supplied automatically by graph or calculator context [mediapipe/framework/api3/calculator_context.h:43-44]().
- Ports are named and strongly typed [mediapipe/framework/api3/function_runner_test.cc:52-54]().
- Optional ports are declared with `Optional` [mediapipe/framework/api3/function_runner_test.cc:53]().

Sources: [mediapipe/framework/api3/node.h:20-44](), [mediapipe/framework/api3/function_runner_test.cc:49-56]().

---

### Calculator Implementation

A calculator implements the logic for a node by inheriting from `Calculator<NodeT, ImplT>`, receiving a specialized `CalculatorContext` typed by the node definition [mediapipe/framework/api3/calculator_context.h:43-44](), [mediapipe/framework/api3/function_runner_test.cc:58-60]().

Example multiplication calculator:

```cpp
class MultiplicationNodeImpl
    : public Calculator<MultiplicationNode, MultiplicationNodeImpl> {
 public:
  absl::Status Open(CalculatorContext<MultiplicationNode>& cc) final {
    multiplier_ = cc.multiplier ? cc.multiplier.GetOrDie() : 2;
    return absl::OkStatus();
  }

  absl::Status Process(CalculatorContext<MultiplicationNode>& cc) final {
    RET_CHECK(cc.in);
    cc.out.Send(cc.in.GetOrDie() * multiplier_);
    return absl::OkStatus();
  }

 private:
  int multiplier_ = 0;
};
```

- `cc.in` accesses the input stream [mediapipe/framework/api3/calculator_context.h:136-137]().
- `cc.out.Send()` sends the output packet.
- Optional side inputs can be accessed safely [mediapipe/framework/api3/function_runner_test.cc:62]().

Sources: [mediapipe/framework/api3/calculator_context.h:123-159](), [mediapipe/framework/api3/function_runner_test.cc:58-74]().

---

## Advanced Stream Utilities

API2 contains utilities for common stream graph patterns in `mediapipe/framework/api2/stream/`, making graphs easier to write and maintain:

| Utility            | Description                                                     | Source                                   |
|--------------------|-----------------------------------------------------------------|------------------------------------------|
| `Concatenate`       | Merges multiple streams or vectors into a single stream.        | [mediapipe/framework/api2/stream/concatenate.h:8-20]() |
| `Loopback`          | Builds `PreviousLoopbackCalculator` style recursion nodes.      | [mediapipe/framework/api2/stream/loopback.h]() |
| `Smoothing`         | Performs temporal smoothing and filtering of values in streams. | [mediapipe/framework/api2/stream/smoothing.h]() |
| `Merge`             | Combines multiple streams into one stream.                      | [mediapipe/framework/api2/stream/merge.h]() |

These utilities rely on API2 builder and provide typed stream manipulation operations [mediapipe/framework/api2/stream/BUILD:8-21]().

Sources: [mediapipe/framework/api2/stream/loopback.h](), [mediapipe/framework/api2/stream/concatenate.h](), [mediapipe/framework/api2/stream/smoothing.h](), [mediapipe/framework/api2/stream/merge.h]().

---

## Type Casting and Interoperability

The frameworks provide safe casting and legacy bridging:

- **Casting**: Often you want to cast a stream or packet from `AnyType` to a concrete type or between compatible types using `.Cast<Type>()` [mediapipe/framework/api2/builder.h:62-67]().
  - Example: `stream.Cast<float>()` or `packet.As<int>()`.
- **Legacy packet interoperability**:
  - API2 and API3 offer `WrapLegacyPacket()` to convert generic `mediapipe::Packet` objects into typed packets [mediapipe/framework/api3/packet.h:107-119]().
- **Validation**:
  - Typed packets provide type validation routines that return status errors if payload types do not match [mediapipe/framework/api3/packet.h:112-117]().

Such features enable gradual migration and compatibility with existing calculators and graphs.

Sources: [mediapipe/framework/api2/builder.h:62-67](), [mediapipe/framework/api2/packet.h:69-160](), [mediapipe/framework/api3/packet.h:107-119]().

---

# Summary Diagram: API2/API3 Conceptual to Code Entity Correspondence

```mermaid
flowchart LR
    subgraph Natural_Language_Space
        A["Graph: container of processing nodes"]
        B["Node: a computation unit with inputs/outputs"]
        C["Stream<T>: typed data flow between nodes"]
        D["Packet<T>: typed data container"]
        E["FunctionRunner: callable graph runner"]
    end

    subgraph Code_Entity_Space
        A1["mediapipe::api2::builder::Graph"]
        B1["mediapipe::api3::GraphNode<NodeT>"]
        B2["Node<TagName> + Contract<S>"]
        C1["mediapipe::api3::Stream<T> / api2::builder::Stream<T>"]
        D1["mediapipe::api3::Packet<T> / api2::Packet<T>"]
        E1["mediapipe::api3::FunctionRunner<BuildFn>"]
    end

    A --> A1
    B --> B2 --> B1
    C --> C1
    D --> D1
    E --> E1
```

Sources: [mediapipe/framework/api2/builder.h:37](), [mediapipe/framework/api3/graph.h:150-185](), [mediapipe/framework/api3/node.h:20-30](), [mediapipe/framework/api3/stream.h](), [mediapipe/framework/api3/packet.h:43-105](), [mediapipe/framework/api3/function_runner.h:120-181]().

---

# Further Reading

- To explore how API2 builder is implemented and used: see `mediapipe/framework/api2/builder.h` and tests in `builder_test.cc` [mediapipe/framework/api2/builder.h:1-750](), [mediapipe/framework/api2/builder_test.cc:1-206]().
- For detailed API3 graph and calculator context usage: see `mediapipe/framework/api3/graph.h` and `calculator_context.h` [mediapipe/framework/api3/graph.h:40-250](), [mediapipe/framework/api3/calculator_context.h:43-114]().
- For practical synchronous graph execution with API3's `FunctionRunner`: check `function_runner.h` and its tests [mediapipe/framework/api3/function_runner.h:120-181](), [mediapipe/framework/api3/function_runner_test.cc:100-200]().
- To use advanced stream utilities, check the `api2/stream/` directory [mediapipe/framework/api2/stream/BUILD:8-21]().

Sources:
- [mediapipe/framework/api2/builder.h]()
- [mediapipe/framework/api2/builder_test.cc]()
- [mediapipe/framework/api3/function_runner.h]()
- [mediapipe/framework/api3/calculator_context.h]()
- [mediapipe/framework/api3/graph.h]()
- [mediapipe/framework/api3/node.h]()
- [mediapipe/framework/api2/stream/loopback.h]()
- [mediapipe/framework/api2/stream/concatenate.h]()
- [mediapipe/framework/api2/stream/smoothing.h]()

---

# Page: GPU Processing

# GPU Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/bot_config.yml](.github/bot_config.yml)
- [mediapipe/framework/api2/tag.h](mediapipe/framework/api2/tag.h)
- [mediapipe/framework/calculator_contract_test.cc](mediapipe/framework/calculator_contract_test.cc)
- [mediapipe/framework/testdata/proto3_options.proto](mediapipe/framework/testdata/proto3_options.proto)
- [mediapipe/framework/tool/options_map.cc](mediapipe/framework/tool/options_map.cc)
- [mediapipe/framework/tool/options_map.h](mediapipe/framework/tool/options_map.h)
- [mediapipe/framework/tool/options_map_test.cc](mediapipe/framework/tool/options_map_test.cc)
- [mediapipe/gpu/BUILD](mediapipe/gpu/BUILD)
- [mediapipe/gpu/cv_pixel_buffer_pool_wrapper.cc](mediapipe/gpu/cv_pixel_buffer_pool_wrapper.cc)
- [mediapipe/gpu/cv_pixel_buffer_pool_wrapper.h](mediapipe/gpu/cv_pixel_buffer_pool_wrapper.h)
- [mediapipe/gpu/gl_context.cc](mediapipe/gpu/gl_context.cc)
- [mediapipe/gpu/gl_context.h](mediapipe/gpu/gl_context.h)
- [mediapipe/gpu/gl_context_eagl.cc](mediapipe/gpu/gl_context_eagl.cc)
- [mediapipe/gpu/gl_context_egl.cc](mediapipe/gpu/gl_context_egl.cc)
- [mediapipe/gpu/gl_context_nsgl.cc](mediapipe/gpu/gl_context_nsgl.cc)
- [mediapipe/gpu/gl_context_webgl.cc](mediapipe/gpu/gl_context_webgl.cc)
- [mediapipe/gpu/gl_simple_shaders.h](mediapipe/gpu/gl_simple_shaders.h)
- [mediapipe/gpu/gl_texture_buffer.cc](mediapipe/gpu/gl_texture_buffer.cc)
- [mediapipe/gpu/gl_texture_buffer.h](mediapipe/gpu/gl_texture_buffer.h)
- [mediapipe/gpu/gl_texture_buffer_pool.h](mediapipe/gpu/gl_texture_buffer_pool.h)
- [mediapipe/gpu/gl_texture_util.cc](mediapipe/gpu/gl_texture_util.cc)
- [mediapipe/gpu/gl_texture_util.h](mediapipe/gpu/gl_texture_util.h)
- [mediapipe/gpu/gl_texture_view.cc](mediapipe/gpu/gl_texture_view.cc)
- [mediapipe/gpu/gl_texture_view.h](mediapipe/gpu/gl_texture_view.h)
- [mediapipe/gpu/gpu_buffer.cc](mediapipe/gpu/gpu_buffer.cc)
- [mediapipe/gpu/gpu_buffer.h](mediapipe/gpu/gpu_buffer.h)
- [mediapipe/gpu/gpu_buffer_format.cc](mediapipe/gpu/gpu_buffer_format.cc)
- [mediapipe/gpu/gpu_buffer_format.h](mediapipe/gpu/gpu_buffer_format.h)
- [mediapipe/gpu/gpu_buffer_multi_pool.cc](mediapipe/gpu/gpu_buffer_multi_pool.cc)
- [mediapipe/gpu/gpu_buffer_multi_pool.h](mediapipe/gpu/gpu_buffer_multi_pool.h)
- [mediapipe/gpu/gpu_buffer_storage.h](mediapipe/gpu/gpu_buffer_storage.h)
- [mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.cc](mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.cc)
- [mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.h](mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.h)
- [mediapipe/gpu/gpu_buffer_test.cc](mediapipe/gpu/gpu_buffer_test.cc)
- [mediapipe/gpu/gpu_service.cc](mediapipe/gpu/gpu_service.cc)
- [mediapipe/gpu/gpu_shared_data_internal.cc](mediapipe/gpu/gpu_shared_data_internal.cc)
- [mediapipe/gpu/gpu_shared_data_internal.h](mediapipe/gpu/gpu_shared_data_internal.h)
- [mediapipe/gpu/image_frame_view.h](mediapipe/gpu/image_frame_view.h)
- [mediapipe/gpu/multi_pool.h](mediapipe/gpu/multi_pool.h)
- [mediapipe/gpu/reusable_pool.h](mediapipe/gpu/reusable_pool.h)
- [mediapipe/gpu/webgpu/BUILD](mediapipe/gpu/webgpu/BUILD)
- [mediapipe/gpu/webgpu/image_to_tensor_converter_webgpu_texture.cc](mediapipe/gpu/webgpu/image_to_tensor_converter_webgpu_texture.cc)
- [mediapipe/gpu/webgpu/tensor_webgpu_texture_view.cc](mediapipe/gpu/webgpu/tensor_webgpu_texture_view.cc)
- [mediapipe/gpu/webgpu/webgpu_device_registration.cc](mediapipe/gpu/webgpu/webgpu_device_registration.cc)
- [mediapipe/gpu/webgpu/webgpu_device_registration.h](mediapipe/gpu/webgpu/webgpu_device_registration.h)
- [mediapipe/gpu/webgpu/webgpu_service.cc](mediapipe/gpu/webgpu/webgpu_service.cc)
- [mediapipe/gpu/webgpu/webgpu_service.h](mediapipe/gpu/webgpu/webgpu_service.h)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.cc](mediapipe/gpu/webgpu/webgpu_shader_calculator.cc)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.h](mediapipe/gpu/webgpu/webgpu_shader_calculator.h)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.proto](mediapipe/gpu/webgpu/webgpu_shader_calculator.proto)
- [mediapipe/gpu/webgpu/webgpu_texture_buffer.cc](mediapipe/gpu/webgpu/webgpu_texture_buffer.cc)
- [mediapipe/gpu/webgpu/webgpu_texture_buffer.h](mediapipe/gpu/webgpu/webgpu_texture_buffer.h)
- [mediapipe/gpu/webgpu/webgpu_texture_view.h](mediapipe/gpu/webgpu/webgpu_texture_view.h)
- [mediapipe/gpu/webgpu/webgpu_utils.cc](mediapipe/gpu/webgpu/webgpu_utils.cc)
- [mediapipe/gpu/webgpu/webgpu_utils.h](mediapipe/gpu/webgpu/webgpu_utils.h)
- [mediapipe/util/resource_cache.h](mediapipe/util/resource_cache.h)

</details>



This page documents the GPU acceleration system in MediaPipe, covering GPU buffer management, GPU-accelerated tensor processing, OpenGL context lifecycle, and WebGPU support. MediaPipe's GPU system enables high-performance processing while maintaining portability across Android, iOS, desktop, and web environments.

## Architecture Overview

MediaPipe's GPU processing system provides abstractions to efficiently manage GPU resources and memory across platforms, with the following design goals:

1.  **Minimize CPU-GPU transfers**: Keep data on the GPU as much as possible using cross-platform storage.
2.  **Platform-specific optimizations**: Leverage `CVPixelBuffer` on iOS/macOS and `AHardwareBuffer` on Android.
3.  **Memory pressure reduction**: Use buffer reuse and pooling via `GpuBufferMultiPool`.
4.  **WebGPU Support**: Modern GPU acceleration for web environments using the `WebGpuService`.

### GPU System Entity Map

The following diagram maps high-level concepts to the specific C++ classes and services implemented in the codebase.

```mermaid
flowchart TD
    subgraph "MediaPipe GPU System"
        GpuBuffer["GpuBuffer\n(mediapipe::GpuBuffer)"]
        GpuResources["GpuResources\n(mediapipe::GpuResources)"]
        GlContext["GlContext\n(mediapipe::GlContext)"]
        WebGpuService["WebGpuService\n(mediapipe::WebGpuService)"]
        Tensor["Tensor\n(mediapipe::Tensor)"]
        
        subgraph "Storage Backends"
            GlTextureBuffer["GlTextureBuffer\n(mediapipe::GlTextureBuffer)"]
            CvPixelBuffer["CvPixelBufferStorage\n(mediapipe::GpuBufferStorageCvPixelBuffer)"]
            WebGpuTextureBuffer["WebGpuTextureBuffer\n(mediapipe::WebGpuTextureBuffer)"]
        end
        
        subgraph "Memory Management"
            GpuBufferMultiPool["GpuBufferMultiPool\n(mediapipe::GpuBufferMultiPool)"]
            BackendPools["Platform-specific pools\n(GlTextureBufferPool, etc.)"]
        end
    end
    
    GpuBuffer --> GlTextureBuffer
    GpuBuffer --> CvPixelBuffer
    GpuBuffer --> WebGpuTextureBuffer
    
    Tensor --> GlContext
    Tensor --> WebGpuService
    
    GpuResources --> GlContext
    GpuResources --> GpuBufferMultiPool
    
    GpuBufferMultiPool --> BackendPools
    
    Framework["MediaPipe Framework"] --> GpuBuffer
    Framework --> Tensor
    Framework --> GpuResources
```

Sources:  
- [mediapipe/gpu/BUILD:57-71]()  
- [mediapipe/gpu/gpu_shared_data_internal.cc:105-172]()  
- [mediapipe/gpu/gpu_buffer.h:20-80]()

---

## Core Components

### GpuBuffer and Storage

`GpuBuffer` is a handle to image data that can reside on the GPU. It wraps an internal `GpuBufferStorage` implementation, abstracting various platform-specific GPU buffer representations.

- **GlTextureBuffer**: Manages an OpenGL texture (`GLuint`), including texture creation, format handling, and deletion callbacks tied to the GL context that created it.  
  Key implementation: Constructor and `CreateInternal()` handles texture generation and immutable storage support [mediapipe/gpu/gl_texture_buffer.cc:109-173]().  

- **WebGpuTextureBuffer**: Manages `wgpu::Texture` objects on WebGPU platforms, enabling efficient texture views for compute shaders. It provides `WebGpuTextureView` for shader read/write access, and asynchronous management of texture lifecycle [mediapipe/gpu/webgpu/webgpu_texture_buffer.cc:125-136]().

- **CvPixelBufferStorage** (Apple platforms): Leverages `CVPixelBufferRef` to allow zero-copy texture sharing with iOS/macOS frameworks, enhancing performance and memory use [mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.h:25-40]().

Sources:
- [mediapipe/gpu/gl_texture_buffer.cc:109-173]()
- [mediapipe/gpu/webgpu/webgpu_texture_buffer.cc:125-136]()
- [mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.h:25-40]()

### GlContext Management

`GlContext` isolates platform-specific OpenGL context creation and management for EGL (Android/Linux), EAGL (iOS), NSGL (macOS), and WebGL (Emscripten/web).

- It supports creating contexts with or without a dedicated thread (`DedicatedThread`), ensuring GL commands execute on the proper thread, which is a requirement for many OpenGL drivers [mediapipe/gpu/gl_context.cc:97-215]().  
- `DedicatedThread` spawns a pthread to serialize all GL commands submitted through the context, which is vital for thread safety and compliance with underlying GL platform rules [mediapipe/gpu/gl_context.cc:98-170]().  
- Supports `GlSyncPoint` interfaces to manage GPU fence synchronization between contexts and respect CPU-GPU ordering [mediapipe/gpu/gl_context.h:89-113]().

Sources:
- [mediapipe/gpu/gl_context.cc:97-215]()
- [mediapipe/gpu/gl_context.h:89-113]()

### GlContext Lifecycle and Execution

The following diagram illustrates how the `GlContext` manages thread safety and job execution. The dedicated thread approach ensures serialized GL calls on the correct thread; `GlCalculatorHelper` uses `GlContext` to run GPU tasks in calculators.

```mermaid
classDiagram
    class GlContext {
        +PlatformGlContext native_context()
        +Run(GlStatusFunction) absl::Status
        +RunWithoutWaiting(GlVoidFunction)
        +CreateSyncToken() GlSyncToken
    }
    class DedicatedThread {
        -pthread_t gl_thread_id_
        +Run(GlStatusFunction)
        +PutJob(Job)
        +IsCurrentThread() bool
    }
    class GlCalculatorHelper {
        -std::shared_ptr~GlContext~ gl_context_
        +Open(CalculatorContext*) absl::Status
        +RunInGlContext(std::function) absl::Status
        +CreateSourceTexture(GpuBuffer) GlTexture
        +CreateDestinationTexture(int, int, GpuBufferFormat) std::unique_ptr<GpuBuffer>
    }
    
    GlContext *-- DedicatedThread : "owns"
    GlCalculatorHelper o-- GlContext : "uses"
```

Sources:  
- [mediapipe/gpu/gl_context.cc:97-215]()  
- [mediapipe/gpu/gl_calculator_helper.h:59-113]()  

---

## WebGPU Support

MediaPipe integrates WebGPU via the `WebGpuService`, enabling modern GPU acceleration using WebGPU compute shaders. This supports platforms like web browsers via WebAssembly and desktop-native WebGPU.

- **WebGpuService** provides a `wgpu::Device` and manages its lifecycle alongside the `wgpu::Instance`. It also manages cached attachments to avoid redundant resource creation [mediapipe/gpu/webgpu/webgpu_service.cc:30-104]().  
- It supports WebGPU context attachment caching, akin to the GL context attachments pattern, enabling efficient resource reuse [mediapipe/gpu/webgpu/webgpu_service.cc:30-104]().  
- WebGPU pipelines (compute and render) are created asynchronously to avoid blocking the main thread; this is handled with `WebGpuAsyncFuture` templates managing future states and results [mediapipe/gpu/webgpu/webgpu_utils.cc:56-114]().  
- `WebGpuShaderCalculator` supports WGSL shader loading, parameter struct parsing, binding generation, and dispatching compute workloads. It also includes profiling mechanisms on web platforms via JavaScript interop [mediapipe/gpu/webgpu/webgpu_shader_calculator.cc:44-129]().

Sources:
- [mediapipe/gpu/webgpu/webgpu_service.cc:30-104]()
- [mediapipe/gpu/webgpu/webgpu_utils.cc:56-114]()
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.cc:44-129]()

### WebGPU Entity Bridge Diagram

```mermaid
flowchart TD
    subgraph "MediaPipe WebGPU System"
        WebGpuServiceC["WebGpuService\n(mediapipe::WebGpuService)"]
        WebGpuContext["WebGpuContext\n(wgpu::Instance & wgpu::Device)"]
        AsyncFuture["WebGpuAsyncFuture\n(mediapipe::WebGpuAsyncFuture)"]
        ShaderCalculator["WebGpuShaderCalculator\n(mediapipe::api3::WebGpuShaderCalculator)"]
        TextureBuffer["WebGpuTextureBuffer\n(mediapipe::WebGpuTextureBuffer)"]
        TextureView["WebGpuTextureView\n(mediapipe::WebGpuTextureView)"]

        WebGpuServiceC --> WebGpuContext
        ShaderCalculator --> WebGpuServiceC
        ShaderCalculator --> TextureBuffer
        TextureBuffer --> TextureView
        ShaderCalculator --> AsyncFuture
    end
```

Sources:  
- [mediapipe/gpu/webgpu/webgpu_service.cc:30-60]()  
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.cc:40-100]()  
- [mediapipe/gpu/webgpu/webgpu_utils.cc:40-120]()  

---

## Memory Management

### Buffer Pooling

Allocating GPU textures and buffers every frame is costly, so MediaPipe employs a generalized multi-pool system to reuse GPU buffers efficiently.

- `GpuBufferMultiPool` manages pools of buffers keyed by buffer specs (width, height, format) and hands out reusable buffers on demand, reducing allocations and memory fragmentation [mediapipe/gpu/gpu_buffer_multi_pool.h:30-59]().  
- Underneath, each backend is wrapped similarly to provide platform-specific implementations with pooling.  
- When a `GpuBuffer` reference count drops to zero, the buffer is returned to its appropriate pool for later reuse instead of being immediately destroyed [mediapipe/gpu/gpu_buffer_multi_pool.cc:17]().

Sources:
- [mediapipe/gpu/gpu_buffer_multi_pool.h:30-59]()
- [mediapipe/gpu/gpu_buffer_multi_pool.cc:17]()

### Texture Formats

MediaPipe supports a variety of GPU buffer formats mapped to platform-native GL or WebGPU internal formats. The utility function `GlTextureInfoForGpuBufferFormat` translates MediaPipe's `GpuBufferFormat` enums to GL internal format, format, and type triples [mediapipe/gpu/gpu_buffer_format.cc:77-185]().

| MediaPipe Format                 | GL Internal Format      | GL Format          | GL Type           |
|---------------------------------|------------------------|--------------------|-------------------|
| `kRGBA32`                       | `GL_RGBA`              | `GL_RGBA`          | `GL_UNSIGNED_BYTE`|
| `kGrayFloat32`                  | `GL_R32F`              | `GL_RED`           | `GL_FLOAT`        |
| `kRGBAHalf64`                   | `GL_RGBA16F`           | `GL_RGBA`          | `GL_HALF_FLOAT`   |
| `kOneComponent8`                | `GL_LUMINANCE` or `GL_R8` (on macOS) | `GL_LUMINANCE` or `GL_RED` | `GL_UNSIGNED_BYTE` |

These mappings consider OpenGL version and extensions, adapting for legacy and modern GLES2, GLES3, and desktop GL [mediapipe/gpu/gpu_buffer_format.cc:77-185]().

Sources:  
- [mediapipe/gpu/gpu_buffer_format.cc:77-185]()  
- [mediapipe/gpu/gpu_buffer_multi_pool.h:30-59]()  

---

## GPU Processing in Calculators

Calculators interact with the GPU system primarily through `GlCalculatorHelper`.

1.  **Contract Phase**: Calculators call `GlCalculatorHelper::UpdateContract` to signal their need for GPU resources during graph initialization [mediapipe/gpu/gl_calculator_helper.h:73-77]().  
2.  **Initialization**: During the `Open()` phase, `GlCalculatorHelper` is initialized by obtaining a shared `GpuResources` instance that manages the `GlContext` and pools [mediapipe/gpu/gpu_shared_data_internal.cc:109-140]().  
3.  **Execution**: GPU-related code executes via `RunInGlContext`, which queues the GPU operations safely onto the GL thread and waits for completion [mediapipe/gpu/gl_calculator_helper.cc:156-180]().  
4.  **Texture Access**:  
    - `CreateSourceTexture` wraps input `GpuBuffer`s into `GlTexture`s for shader read access.  
    - `CreateDestinationTexture` allocates or reuses a GPU buffer and provides a `GpuBuffer` that can receive rendered output [mediapipe/gpu/gl_calculator_helper.h:129-165]().

Sources:
- [mediapipe/gpu/gl_calculator_helper.h:73-165]()
- [mediapipe/gpu/gpu_shared_data_internal.cc:109-140]()

### GPU Execution Flow in Calculator Helpers Diagram

```mermaid
sequenceDiagram
    participant C as Calculator
    participant H as GlCalculatorHelper
    participant CTX as GlContext
    participant P as GpuBufferMultiPool

    C->>H: RunInGlContext(lambda)
    H->>CTX: Run(lambda)
    CTX->>CTX: MakeCurrent and execute GL calls
    C->>H: CreateDestinationTexture(w, h, format)
    H->>P: GetBuffer(spec)
    P-->>H: GpuBuffer
    H-->>C: GlTexture (wrapped GpuBuffer)
```

Sources:  
- [mediapipe/gpu/gpu_shared_data_internal.cc:79-89]()  
- [mediapipe/gpu/gl_calculator_helper.h:130-165]()  

---

# Summary

MediaPipe's GPU processing system consists of:

- **Cross-platform GPU buffer abstractions and pooling**, minimizing costly allocations and CPU-GPU transfers.  
- **Platform-optimized storage backends**, such as OpenGL textures (`GlTextureBuffer`), `CVPixelBuffer` on Apple, and WebGPU textures for the web.  
- **Robust GL context management** through `GlContext` and optional dedicated GL threads for thread safety and synchronization using `GlSyncPoint`.  
- **WebGPU support** for modern GPU compute shaders on the web, integrated with asynchronous pipeline creation and shader management.  
- **Calculator integration** through `GlCalculatorHelper` simplifying GPU resource acquisition, execution, and texture management in calculator implementations.

This architecture allows MediaPipe to execute GPU-accelerated pipelines efficiently and portably across mobile, desktop, and web platforms.

Sources (overall):  
- [mediapipe/gpu/BUILD:25-63]()  
- [mediapipe/gpu/gl_context.cc:97-215]()  
- [mediapipe/gpu/gpu_buffer_format.cc:77-185]()  
- [mediapipe/gpu/gpu_shared_data_internal.cc:105-172]()  
- [mediapipe/gpu/gpu_buffer_multi_pool.h:30-59]()  
- [mediapipe/gpu/webgpu/webgpu_service.cc:30-104]()  
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.cc:44-129]()  
- [mediapipe/gpu/webgpu/webgpu_utils.cc:56-114]()

---

# Page: ML Inference Systems

# ML Inference Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/BUILD](mediapipe/calculators/tensor/BUILD)
- [mediapipe/calculators/tensor/inference_calculator.cc](mediapipe/calculators/tensor/inference_calculator.cc)
- [mediapipe/calculators/tensor/inference_calculator.h](mediapipe/calculators/tensor/inference_calculator.h)
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc](mediapipe/calculators/tensor/inference_calculator_cpu.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl.cc](mediapipe/calculators/tensor/inference_calculator_gl.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc](mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc)
- [mediapipe/calculators/tensor/inference_calculator_metal.cc](mediapipe/calculators/tensor/inference_calculator_metal.cc)
- [mediapipe/calculators/tensor/inference_calculator_test.cc](mediapipe/calculators/tensor/inference_calculator_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.cc](mediapipe/calculators/tensor/inference_calculator_utils.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.h](mediapipe/calculators/tensor/inference_calculator_utils.h)
- [mediapipe/calculators/tensor/inference_calculator_utils_test.cc](mediapipe/calculators/tensor/inference_calculator_utils_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc](mediapipe/calculators/tensor/inference_calculator_xnnpack.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h)
- [mediapipe/calculators/tensor/inference_runner.h](mediapipe/calculators/tensor/inference_runner.h)
- [mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc](mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tensor/tflite_delegate_ptr.h](mediapipe/calculators/tensor/tflite_delegate_ptr.h)
- [mediapipe/framework/formats/tensor_test.cc](mediapipe/framework/formats/tensor_test.cc)
- [mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc](mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc)

</details>



This document explains the machine learning inference systems within MediaPipe, describing how models are loaded, executed, and optimized across different platforms. It serves as a high-level overview of the underlying inference architecture that powers [MediaPipe Tasks](#5).

The ML inference systems in MediaPipe provide a flexible framework for executing machine learning models across various hardware (CPU, GPU, accelerators) and platforms (Android, iOS, web, desktop). The core focus is on TensorFlow Lite model execution with extensive support for hardware acceleration through delegates and platform-specific optimizations, including specialized support for LLM (Large Language Model) inference.

## Architecture Overview

MediaPipe's inference system is built around a modular, calculator-based architecture that selects the appropriate implementation at runtime based on platform capabilities and user configuration.

### System Components and Code Entities

The following diagram bridges high-level system concepts with their specific C++ class implementations and file locations.

```mermaid
graph TD
    subgraph Framework_Interface
        Selector["InferenceCalculatorSelector"]
        NodeIntf["InferenceCalculator"]
    end
    
    subgraph Platform_Implementations
        CPU["InferenceCalculatorCpuImpl"]
        GL["InferenceCalculatorGlImpl"]
        GLAdv["InferenceCalculatorGlAdvancedImpl"]
        XNN["InferenceCalculatorXnnpackImpl"]
    end
    
    subgraph Execution_Layer
        Runner["InferenceRunner"]
        InterpRunner["InferenceInterpreterDelegateRunner"]
        GPURunner["TFLiteGPURunner"]
    end
    
    NodeIntf --> Selector
    Selector --> CPU
    Selector --> GL
    Selector --> GLAdv
    Selector --> XNN
    
    CPU --> InterpRunner
    XNN --> InterpRunner
    GL --> InterpRunner
    GLAdv --> GPURunner
    
    InterpRunner -- "implements" --> Runner
```

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.h:156-177]()  
- [mediapipe/calculators/tensor/inference_calculator.cc:46-120]()  
- [mediapipe/calculators/tensor/inference_runner.h]()  
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-105]()

## Core Components

### InferenceCalculator

The `InferenceCalculator` acts as a polymorphic subgraph selector that resolves to a specific backend (CPU, GPU with OpenGL, advanced GPU APIs, XNNPACK, Metal) at graph expansion time [mediapipe/calculators/tensor/inference_calculator.cc:46-125](). This design allows flexible adaptation according to the target platform's capabilities and user delegate configurations.

Model loading is done using the `TfLiteModelLoader` utility, supporting loading from disk paths or side packets [mediapipe/calculators/tensor/inference_calculator.cc:135-153](). The `InferenceIoMapper` facilitates mapping between MediaPipe's `Tensor` format and TensorFlow Lite tensors, ensuring correct input/output data transformation.

This structure supports both vectorized tensor inputs/outputs (`TENSORS`) and multiple stream interfaces (`TENSOR`) [mediapipe/calculators/tensor/inference_calculator.h:158-166](). It also integrates with side packets for model and delegate resources [mediapipe/calculators/tensor/inference_calculator.h:171-177]().

For detailed implementation and configuration, see [Inference Calculator](#3.1).

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:46-125]()  
- [mediapipe/calculators/tensor/inference_calculator.h:156-177]()  
- [mediapipe/calculators/tensor/inference_io_mapper.h]()

### TensorFlow Lite Integration

MediaPipe tightly integrates TensorFlow Lite, leveraging its interpreter API and delegate system to enable optimized ML model inference [mediapipe/calculators/tensor/inference_calculator_cpu.cc:38-164]().

Key integration points include:

- **Model Loading:** Efficient and resource-aware loading of TFLite models via `TfLiteModelLoader`, which returns a managed `TfLiteModelPtr` [mediapipe/calculators/tensor/inference_calculator.cc:135-153](). Supports memory-mapped loading when applicable.

- **Delegate Support:** Platform-specific delegates are instantiated automatically based on calculator options or side packets [mediapipe/calculators/tensor/inference_calculator_cpu.cc:102-164](). For CPU inference, the system supports `TfLiteXNNPackDelegate` for CPU acceleration and, on Android, NNAPI delegates [mediapipe/calculators/tensor/inference_calculator_cpu.cc:127-161](). For GPU inference, MediaPipe supports both the regular GPU delegate with OpenGL [mediapipe/calculators/tensor/inference_calculator_gl.cc:48-120]() and an advanced GPU runner that interfaces more directly with TFLite's GPU API [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-105]().

- **Zero-Copy IO Optimization:** To minimize tensor data copying, MediaPipe uses TensorFlow Lite's `SetCustomAllocationForTensor()` to set the interpreter's input tensors to reference existing MediaPipe tensor memory directly, leveraging media memory alignment and lifecycle management [mediapipe/calculators/tensor/inference_calculator_utils.h:66-81]().

- **Interpreter Abstraction:** The `InferenceInterpreterDelegateRunner` class wraps the TensorFlow Lite interpreter along with an optional delegate, handling input/output tensor copying or zero-copy paths and managing feedback tensors for advanced LLM use cases [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]().

For more detailed explanations on TensorFlow Lite delegate mechanics, model loading, and optimizations, see [TensorFlow Lite Integration](#3.2).

Sources:  
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc:38-164]()  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]()  
- [mediapipe/calculators/tensor/inference_calculator_utils.h:34-95]()  
- [mediapipe/util/tflite/tflite_model_loader.cc]()  

### LLM Inference with XNNPACK

MediaPipe includes a specialized inference system for Large Language Models (LLMs) optimized for CPU environments using the XNNPACK delegate [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-124]().

This inference mode supports:

- **Feedback Tensor Management:** To enable autoregressive generation, the system manages feedback tensors that carry state across inference steps. The `InferenceFeedbackManager` and `FeedbackTensorsCalculator` support receiving, updating, and emitting these tensors efficiently [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:146-161]().

- **XNNPACK Backend:** The `InferenceCalculatorXnnpackImpl` implementation creates a runner leveraging the `TfLiteXNNPackDelegate` for efficient CPU execution, including threading optimizations configurable via flags [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:85-124]().

- **Zero-Copy Tensor IO:** Similar to other optimized paths, zero-copy tensor handling reduces memory overhead and latency [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:93-98]().

This subsystem is critical for generative AI tasks and is aligned closely with MediaPipe's GenAI offerings.

For full details on this implementation, see [LLM Inference with XNNPACK](#3.3).

Sources:  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc:40-46]()  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]()  
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-124]()

## Inference Data Flow

The following diagram illustrates the typical data flow for ML inference within MediaPipe, mapping components to specific execution entities.

```mermaid
sequenceDiagram
    participant CalculatorGraph
    participant InferenceCalculator
    participant InferenceRunner
    participant Interpreter
    
    CalculatorGraph->>InferenceCalculator: "Process(CalculatorContext)"
    InferenceCalculator->>InferenceCalculator: "Map Input Tensors"
    InferenceCalculator->>InferenceRunner: "Run(cc, TensorSpan)"
    Note over InferenceRunner,Interpreter: "Zero-copy optimization if applicable"
    InferenceRunner->>Interpreter: "Invoke()"
    Interpreter-->>InferenceRunner: "Inference results"
    InferenceRunner-->>InferenceCalculator: "Output Tensor vector"
    InferenceCalculator->>InferenceCalculator: "Map Output Tensors"
    InferenceCalculator->>CalculatorGraph: "Pass outputs downstream"
```

Sources:  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:144-171]()  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc:138-155]()  
- [mediapipe/calculators/tensor/inference_calculator_gl.cc:74-75]()

## Platform and Acceleration Matrix

At graph expansion time, the `InferenceCalculatorSelector` selects the appropriate inference calculator implementation based on the platform, user options, and delegate configuration [mediapipe/calculators/tensor/inference_calculator.cc:46-125]().

| Backend       | Platform Support   | Delegate / Runner                 | Key Code Entity                                   |
|-------------- |-------------------|---------------------------------|-------------------------------------------------|
| **CPU**       | All               | Default TFLite Interpreter      | `InferenceCalculatorCpuImpl` [mediapipe/calculators/tensor/inference_calculator_cpu.cc:41-43]()   |
| **XNNPACK**   | All               | `TfLiteXNNPackDelegate`         | `InferenceCalculatorXnnpackImpl` [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-39]() |
| **GPU (GL)**  | Android / Linux   | `TfLiteGpuDelegateV2`           | `InferenceCalculatorGlImpl` [mediapipe/calculators/tensor/inference_calculator_gl.cc:48-50]()     |
| **GPU (Adv)** | Android           | `TFLiteGPURunner` (advanced API)| `InferenceCalculatorGlAdvancedImpl` [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-58]() |
| **Metal**     | iOS / macOS       | `TfLiteMetalDelegate`           | `InferenceCalculatorMetal` [mediapipe/calculators/tensor/inference_calculator_metal.cc]() |

This layered approach allows MediaPipe to leverage platform-specific accelerations while maintaining a consistent interface to the upper graph and application layers.

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:57-88]()  
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc:102-164]()  
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-105]()  

---

This overview introduces the ML inference systems in MediaPipe at a conceptual and structural level. For more detailed information on each subcomponent and implementation, please consult the corresponding child pages:

- [Inference Calculator](#3.1) — Detailed design and behavior of the primary inference calculator and polymorphic selector.  
- [TensorFlow Lite Integration](#3.2) — Deep dive into MediaPipe’s integration with the TensorFlow Lite ecosystem and interpreter optimization.  
- [LLM Inference with XNNPACK](#3.3) — Specialized support and implementation details for large language models inference using XNNPACK delegate.

These child pages provide code-level explanations, configuration options, and usage examples for effective ML inference with MediaPipe.

---

# Page: Inference Calculator

# Inference Calculator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/BUILD](mediapipe/calculators/tensor/BUILD)
- [mediapipe/calculators/tensor/inference_calculator.cc](mediapipe/calculators/tensor/inference_calculator.cc)
- [mediapipe/calculators/tensor/inference_calculator.h](mediapipe/calculators/tensor/inference_calculator.h)
- [mediapipe/calculators/tensor/inference_calculator.proto](mediapipe/calculators/tensor/inference_calculator.proto)
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc](mediapipe/calculators/tensor/inference_calculator_cpu.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl.cc](mediapipe/calculators/tensor/inference_calculator_gl.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc](mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc)
- [mediapipe/calculators/tensor/inference_calculator_litert.cc](mediapipe/calculators/tensor/inference_calculator_litert.cc)
- [mediapipe/calculators/tensor/inference_calculator_metal.cc](mediapipe/calculators/tensor/inference_calculator_metal.cc)
- [mediapipe/calculators/tensor/inference_calculator_test.cc](mediapipe/calculators/tensor/inference_calculator_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.cc](mediapipe/calculators/tensor/inference_calculator_utils.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.h](mediapipe/calculators/tensor/inference_calculator_utils.h)
- [mediapipe/calculators/tensor/inference_calculator_utils_test.cc](mediapipe/calculators/tensor/inference_calculator_utils_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc](mediapipe/calculators/tensor/inference_calculator_xnnpack.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h)
- [mediapipe/calculators/tensor/inference_runner.h](mediapipe/calculators/tensor/inference_runner.h)
- [mediapipe/calculators/tensor/inference_runner_litert.cc](mediapipe/calculators/tensor/inference_runner_litert.cc)
- [mediapipe/calculators/tensor/inference_runner_litert.h](mediapipe/calculators/tensor/inference_runner_litert.h)
- [mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc](mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tensor/tflite_delegate_ptr.h](mediapipe/calculators/tensor/tflite_delegate_ptr.h)
- [mediapipe/framework/formats/BUILD](mediapipe/framework/formats/BUILD)
- [mediapipe/framework/formats/ahwb_gpu_releaser.cc](mediapipe/framework/formats/ahwb_gpu_releaser.cc)
- [mediapipe/framework/formats/ahwb_gpu_releaser.h](mediapipe/framework/formats/ahwb_gpu_releaser.h)
- [mediapipe/framework/formats/hardware_buffer.h](mediapipe/framework/formats/hardware_buffer.h)
- [mediapipe/framework/formats/hardware_buffer_android.cc](mediapipe/framework/formats/hardware_buffer_android.cc)
- [mediapipe/framework/formats/tensor.cc](mediapipe/framework/formats/tensor.cc)
- [mediapipe/framework/formats/tensor.h](mediapipe/framework/formats/tensor.h)
- [mediapipe/framework/formats/tensor_ahwb.cc](mediapipe/framework/formats/tensor_ahwb.cc)
- [mediapipe/framework/formats/tensor_ahwb_gpu_test.cc](mediapipe/framework/formats/tensor_ahwb_gpu_test.cc)
- [mediapipe/framework/formats/tensor_ahwb_test.cc](mediapipe/framework/formats/tensor_ahwb_test.cc)
- [mediapipe/framework/formats/tensor_test.cc](mediapipe/framework/formats/tensor_test.cc)
- [mediapipe/framework/memory_manager.h](mediapipe/framework/memory_manager.h)
- [mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc](mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc)

</details>



The purpose and scope of this document is to explain the `InferenceCalculator` subsystem within MediaPipe, covering its architectural design, polymorphic selector mechanism, the `InferenceRunner` interface, the integration of LiteRT (Lite Runtime), and the tensor data flow across CPU, GPU, and accelerator backends.

Sources:  
[mediapipe/calculators/tensor/inference_calculator.h:15-115]()  
[mediapipe/calculators/tensor/inference_calculator.cc:46-125]()  

---

## Core Architecture

The Inference Calculator system is architected around a polymorphic selector pattern that automatically instantiates the appropriate backend implementation based on runtime graph configuration options and platform capabilities. 

This flexible design supports backends such as:
- CPU / XNNPACK / NNAPI
- LiteRT (`InferenceCalculatorLiteRt`)
- GPU via OpenGL (`InferenceCalculatorGl`, `InferenceCalculatorGlAdvanced`)
- Apple Metal GPU delegate (`InferenceCalculatorMetal`)

```mermaid
graph TD
    subgraph "Interface Layer"
        IC["InferenceCalculator<br>(mediapipe::api2::InferenceCalculator)"]
        ICS["InferenceCalculatorSelector<br>(InferenceCalculatorSelectorImpl)"]
    end
    
    subgraph "Implementation Layer"
        ICC["InferenceCalculatorCpuImpl"]
        ICL["InferenceCalculatorLiteRtImpl"]
        ICG["InferenceCalculatorGlImpl"]
        ICGA["InferenceCalculatorGlAdvancedImpl"]
        ICM["InferenceCalculatorMetalImpl"]
        ICX["InferenceCalculatorXnnpackImpl"]
    end
    
    subgraph "Runtime Layer"
        IR["InferenceRunner<br>(Interface)"]
        IDR["InferenceInterpreterDelegateRunner"]
        IRL["InferenceRunnerLiteRt"]
        GIR["GpuInferenceRunner<br>(Internal Helper)"]
    end
    
    ICS -->|"Subgraph Expansion"| IC
    IC --> ICC
    IC --> ICL
    IC --> ICG
    IC --> ICGA
    IC --> ICM
    IC --> ICX
    
    ICC --> IDR
    ICX --> IDR
    ICL --> IRL
    ICG --> GIR
    ICGA --> GIR
    ICM --> GIR
    
    IDR --> IR
    IRL --> IR
    GIR --> IR
```

- `InferenceCalculatorSelectorImpl` acts as the subgraph selector that chooses the specific `InferenceCalculator` implementation node [mediapipe/calculators/tensor/inference_calculator.cc:46-125]().
- Each implementation owns an underlying `InferenceRunner` interface responsible for model execution [mediapipe/calculators/tensor/inference_runner.h]().
- LiteRT-based configurations utilize `InferenceRunnerLiteRt` backed by LiteRT primitives (`litert::CompiledModel`, `litert::TensorBuffer`) [mediapipe/calculators/tensor/inference_runner_litert.cc:1-110]().

Sources:  
[mediapipe/calculators/tensor/inference_calculator.h:15-115]()  
[mediapipe/calculators/tensor/inference_calculator.cc:46-125]()  
[mediapipe/calculators/tensor/inference_runner_litert.cc:33-50]()  

---

## Implementation Selection Logic

The `InferenceCalculatorSelectorImpl` inspects `InferenceCalculatorOptions` to resolve the execution backend:

```mermaid
flowchart TD
    Start["InferenceCalculatorSelectorImpl::GetConfig"]
    CheckLiteRt{"options.delegate().has_litert()?"}
    CheckGPU{"options.delegate().has_gpu()?"}
    MetalCheck{"MEDIAPIPE_METAL_ENABLED?"}
    GlAdvCheck{"use_advanced_gpu_api?"}
    CpuXnn{"options.delegate().has_xnnpack()?"}
    
    Start --> CheckLiteRt
    CheckLiteRt -->|"Yes"| UseLiteRt["Suffix: LiteRt"]
    CheckLiteRt -->|"No"| CheckGPU
    
    CheckGPU -->|"Yes"| MetalCheck
    CheckGPU -->|"No"| CpuXnn
    
    MetalCheck -->|"True"| Metal["Suffix: Metal"]
    MetalCheck -->|"False"| GlAdvCheck
    
    GlAdvCheck -->|"True"| GlAdv["Suffix: GlAdvanced"]
    GlAdvCheck -->|"False"| Gl["Suffix: Gl"]
    
    CpuXnn -->|"True"| Xnn["Suffix: Xnnpack"]
    CpuXnn -->|"False"| Cpu["Suffix: Cpu"]
    
    UseLiteRt --> Reg["Check Registry & Fallback"]
    Metal --> Reg
    GlAdv --> Reg
    Gl --> Reg
    Xnn --> Reg
    Cpu --> Reg
```

Sources:  
[mediapipe/calculators/tensor/inference_calculator.cc:50-125]()  

---

## Delegate Support and Hardware Acceleration

| Delegate Type           | Implementation Class / Suffix | Platform              | Description                                                                                                   |
|------------------------|-------------------------------|-----------------------|---------------------------------------------------------------------------------------------------------------|
| LiteRT                 | `InferenceCalculatorLiteRt`   | Cross-platform        | Uses LiteRT environment (`litert::Environment`, `litert::CompiledModel`) for execution.                       |
| GPU (OpenGL)           | `InferenceCalculatorGl`        | Cross-platform        | Uses `tflite::Interpreter` with the OpenGL delegate. Binds input/output GPU buffers.                          |
| GPU Advanced           | `InferenceCalculatorGlAdvanced`| Cross-platform        | Uses `tflite::gpu::TFLiteGPURunner` interface directly, bypassing interpreter.                                |
| Metal                  | `InferenceCalculatorMetal`     | iOS, macOS            | Uses Metal delegate for Apple GPU acceleration.                                                              |
| XNNPACK                | `InferenceCalculatorXnnpack`   | Cross-platform (CPU)  | CPU optimized delegate for ARM/Intel with vectorized kernels.                                                |
| CPU / NNAPI            | `InferenceCalculatorCpu`       | Any / Android         | Standard CPU interpreter inference with optional NNAPI delegate support.                                     |

Sources:  
[mediapipe/calculators/tensor/inference_calculator.cc:59-95]()  
[mediapipe/calculators/tensor/inference_calculator_gl.cc:48-50]()  
[mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:44-58]()  
[mediapipe/calculators/tensor/inference_calculator_cpu.cc:127-147]()  

---

## Inference Execution Flow and LiteRT Runner

The calculator receives MediaPipe `Tensor` packets, passes them to the chosen `InferenceRunner` implementation, and produces output `Tensor` packets. 

### LiteRT Execution Flow

When LiteRT is selected, `InferenceRunnerLiteRt` coordinates buffer mapping and model invocation using LiteRT buffer types (such as `litert::TensorBufferType::kHostMemory`, `kAhwb`, `kWebGpuTexture`, etc.) [mediapipe/calculators/tensor/inference_runner_litert.cc:90-110]().

```mermaid
sequenceDiagram
    participant Calc as InferenceCalculatorLiteRtImpl
    participant Runner as InferenceRunnerLiteRt
    participant LiteRT as litert::CompiledModel
    
    Calc->>Runner: Run(calculator_context, input_tensors)
    Note over Runner: Map MediaPipe Tensors to litert::TensorBuffer
    Runner->>LiteRT: Run(input_buffers, output_buffers)
    Note over Runner: Read output tensor buffers into MediaPipe Tensors
    Runner-->>Calc: vector<Tensor> (outputs)
```

Sources:  
[mediapipe/calculators/tensor/inference_runner_litert.cc:1-110]()  

---

## Input/Output Interface

The `InferenceCalculator` supports two connection patterns via contract checking (`TensorContractCheck`):

| Mode          | Input Tag      | Output Tag     | Data Type                   | Description                                                   |
|---------------|----------------|----------------|-----------------------------|---------------------------------------------------------------|
| Vector Mode   | `TENSORS`      | `TENSORS`      | `std::vector<Tensor>`       | Single input/output packet carrying all model input/output tensors. |
| Stream Mode   | `TENSOR`       | Multiple `TENSOR` | Individual `Tensor` packets  | Multiple parallel input/output streams, each carrying a single tensor. |

Sources:  
[mediapipe/calculators/tensor/inference_calculator.h:42-48]()  
[mediapipe/calculators/tensor/inference_calculator.cc:127-133]()  

---

## Advanced Features

### Zero-Copy Tensor I/O and Feedback Tensors
- **Zero-Copy I/O:** Bypasses CPU memory copies by directly mapping aligned MediaPipe tensors or hardware buffers (`AHardwareBuffer`, Metal buffers) into TFLite/LiteRT custom allocations [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:112-141]().
- **Feedback Tensors:** Managed via feedback managers (e.g., `InferenceFeedbackManager`) to feed recurrent model outputs at step $T$ into inputs at step $T+1$ [mediapipe/calculators/tensor/inference_runner_litert.cc:52]().

Sources:  
[mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:112-171]()  
[mediapipe/calculators/tensor/inference_runner_litert.cc:52]()  

---

## Model Loading and Initialization

Model loading is handled through `TfLiteModelLoader` utilities, supporting file paths (with memory mapping options) or preloaded model packets as side inputs [mediapipe/calculators/tensor/inference_calculator.cc:135-171]().

```mermaid
graph LR
  Resources["Resources (Model Storage)"] -->|Load model file| TfLiteModelLoader[mediapipe::TfLiteModelLoader]
  TfLiteModelLoader -->|Creates| FlatBufferModel[tflite::FlatBufferModel]
  FlatBufferModel -->|Wrap into| TFLiteModelPacket[api2::Packet<TfLiteModelPtr>]
  TFLiteModelPacket -->|Input to| InferenceCalculationLayer[InferenceCalculator / InferenceRunner]
```

Sources:  
[mediapipe/util/tflite/tflite_model_loader.cc:77]()  
[mediapipe/calculators/tensor/inference_calculator.cc:135-171]()  

---

## Bridging Natural Language to Code Entity Space

```mermaid
flowchart TB
  A["MediaPipe Inference Calculator System"] --> B["InferenceCalculatorSelectorImpl<br>(mediapipe::api2::InferenceCalculatorSelectorImpl)"]
  B --> C["InferenceCalculatorCpuImpl<br>(mediapipe::api2::InferenceCalculatorCpu)"]
  B --> D["InferenceCalculatorLiteRtImpl<br>(mediapipe::api2::InferenceCalculatorLiteRt)"]
  B --> E["GpuInferenceRunner<br>(InferenceCalculatorGlAdvancedImpl::GpuInferenceRunner)"]

  C --> F["InferenceInterpreterDelegateRunner<br>(mediapipe::InferenceInterpreterDelegateRunner)"]
  D --> G["InferenceRunnerLiteRt<br>(mediapipe::InferenceRunnerLiteRt)"]
  E --> H["TFLiteGPURunner<br>(tflite::gpu::TFLiteGPURunner)"]

  F --> I["tflite::Interpreter"]
  G --> J["litert::CompiledModel"]
```

```mermaid
classDiagram
    class InferenceCalculatorSelectorImpl {
      +GetConfig(CalculatorGraphConfig::Node subgraph_node) StatusOr<CalculatorGraphConfig>
    }
    class InferenceCalculator {
      +TensorContractCheck(CalculatorContract* cc) Status
      +GetModelAsPacket(CalculatorContext* cc) StatusOr<Packet<TfLiteModelPtr>>
    }
    class InferenceRunner {
      +Run(CalculatorContext* cc, TensorSpan input_tensors) StatusOr<vector<Tensor>>
      +GetInputOutputTensorNames() InputOutputTensorNames
    }
    class InferenceRunnerLiteRt {
      +Run(CalculatorContext* cc, TensorSpan input_tensors) StatusOr<vector<Tensor>>
    }

    InferenceCalculatorSelectorImpl --> InferenceCalculator : Expands
    InferenceCalculator --> InferenceRunner : Owns
    InferenceRunner <|-- InferenceRunnerLiteRt : Implements
```

Sources for diagrams:  
[mediapipe/calculators/tensor/inference_calculator.cc:46-125]()  
[mediapipe/calculators/tensor/inference_calculator.h:15-115]()  
[mediapipe/calculators/tensor/inference_runner.h]()  
[mediapipe/calculators/tensor/inference_runner_litert.cc:33-50]()

---

# Page: TensorFlow Lite Integration

# TensorFlow Lite Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tools/tracing_and_profiling.md](docs/tools/tracing_and_profiling.md)
- [mediapipe/calculators/tensor/inference_feedback_manager_test.cc](mediapipe/calculators/tensor/inference_feedback_manager_test.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner_test.cc](mediapipe/calculators/tensor/inference_interpreter_delegate_runner_test.cc)
- [mediapipe/calculators/tensor/inference_io_mapper.cc](mediapipe/calculators/tensor/inference_io_mapper.cc)
- [mediapipe/calculators/tensor/inference_io_mapper_test.cc](mediapipe/calculators/tensor/inference_io_mapper_test.cc)
- [mediapipe/calculators/tensorflow/BUILD](mediapipe/calculators/tensorflow/BUILD)
- [mediapipe/calculators/tensorflow/lapped_tensor_buffer_calculator.cc](mediapipe/calculators/tensorflow/lapped_tensor_buffer_calculator.cc)
- [mediapipe/calculators/tensorflow/pack_media_sequence_calculator.cc](mediapipe/calculators/tensorflow/pack_media_sequence_calculator.cc)
- [mediapipe/calculators/tensorflow/pack_media_sequence_calculator.proto](mediapipe/calculators/tensorflow/pack_media_sequence_calculator.proto)
- [mediapipe/calculators/tensorflow/pack_media_sequence_calculator_test.cc](mediapipe/calculators/tensorflow/pack_media_sequence_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensor_squeeze_dimensions_calculator_test.cc](mediapipe/calculators/tensorflow/tensor_squeeze_dimensions_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensor_to_matrix_calculator_test.cc](mediapipe/calculators/tensorflow/tensor_to_matrix_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensor_to_vector_float_calculator.cc](mediapipe/calculators/tensorflow/tensor_to_vector_float_calculator.cc)
- [mediapipe/calculators/tensorflow/tensor_to_vector_float_calculator_test.cc](mediapipe/calculators/tensorflow/tensor_to_vector_float_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensor_to_vector_int_calculator.cc](mediapipe/calculators/tensorflow/tensor_to_vector_int_calculator.cc)
- [mediapipe/calculators/tensorflow/tensor_to_vector_int_calculator_options.proto](mediapipe/calculators/tensorflow/tensor_to_vector_int_calculator_options.proto)
- [mediapipe/calculators/tensorflow/tensor_to_vector_int_calculator_test.cc](mediapipe/calculators/tensorflow/tensor_to_vector_int_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensor_to_vector_string_calculator.cc](mediapipe/calculators/tensorflow/tensor_to_vector_string_calculator.cc)
- [mediapipe/calculators/tensorflow/tensor_to_vector_string_calculator_test.cc](mediapipe/calculators/tensorflow/tensor_to_vector_string_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensorflow_inference_calculator.cc](mediapipe/calculators/tensorflow/tensorflow_inference_calculator.cc)
- [mediapipe/calculators/tensorflow/tensorflow_inference_calculator_test.cc](mediapipe/calculators/tensorflow/tensorflow_inference_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_frozen_graph_calculator.cc](mediapipe/calculators/tensorflow/tensorflow_session_from_frozen_graph_calculator.cc)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_frozen_graph_calculator_test.cc](mediapipe/calculators/tensorflow/tensorflow_session_from_frozen_graph_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_frozen_graph_generator.cc](mediapipe/calculators/tensorflow/tensorflow_session_from_frozen_graph_generator.cc)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_frozen_graph_generator_test.cc](mediapipe/calculators/tensorflow/tensorflow_session_from_frozen_graph_generator_test.cc)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_calculator.cc](mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_calculator.cc)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_calculator.proto](mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_calculator.proto)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_calculator_test.cc](mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_calculator_test.cc)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_generator.cc](mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_generator.cc)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_generator.proto](mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_generator.proto)
- [mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_generator_test.cc](mediapipe/calculators/tensorflow/tensorflow_session_from_saved_model_generator_test.cc)
- [mediapipe/calculators/tensorflow/unpack_media_sequence_calculator.cc](mediapipe/calculators/tensorflow/unpack_media_sequence_calculator.cc)
- [mediapipe/calculators/tensorflow/unpack_media_sequence_calculator.proto](mediapipe/calculators/tensorflow/unpack_media_sequence_calculator.proto)
- [mediapipe/calculators/tensorflow/vector_float_to_tensor_calculator.cc](mediapipe/calculators/tensorflow/vector_float_to_tensor_calculator.cc)
- [mediapipe/calculators/tensorflow/vector_float_to_tensor_calculator_options.proto](mediapipe/calculators/tensorflow/vector_float_to_tensor_calculator_options.proto)
- [mediapipe/calculators/tensorflow/vector_float_to_tensor_calculator_test.cc](mediapipe/calculators/tensorflow/vector_float_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tensorflow/vector_int_to_tensor_calculator.cc](mediapipe/calculators/tensorflow/vector_int_to_tensor_calculator.cc)
- [mediapipe/calculators/tensorflow/vector_int_to_tensor_calculator_options.proto](mediapipe/calculators/tensorflow/vector_int_to_tensor_calculator_options.proto)
- [mediapipe/calculators/tensorflow/vector_int_to_tensor_calculator_test.cc](mediapipe/calculators/tensorflow/vector_int_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tflite/BUILD](mediapipe/calculators/tflite/BUILD)
- [mediapipe/calculators/tflite/ssd_anchors_calculator.cc](mediapipe/calculators/tflite/ssd_anchors_calculator.cc)
- [mediapipe/calculators/tflite/tflite_converter_calculator.cc](mediapipe/calculators/tflite/tflite_converter_calculator.cc)
- [mediapipe/calculators/tflite/tflite_converter_calculator_test.cc](mediapipe/calculators/tflite/tflite_converter_calculator_test.cc)
- [mediapipe/calculators/tflite/tflite_custom_op_resolver_calculator.cc](mediapipe/calculators/tflite/tflite_custom_op_resolver_calculator.cc)
- [mediapipe/calculators/tflite/tflite_inference_calculator.cc](mediapipe/calculators/tflite/tflite_inference_calculator.cc)
- [mediapipe/calculators/tflite/tflite_inference_calculator.proto](mediapipe/calculators/tflite/tflite_inference_calculator.proto)
- [mediapipe/calculators/tflite/tflite_inference_calculator_test.cc](mediapipe/calculators/tflite/tflite_inference_calculator_test.cc)
- [mediapipe/calculators/tflite/tflite_model_calculator.cc](mediapipe/calculators/tflite/tflite_model_calculator.cc)
- [mediapipe/calculators/tflite/tflite_model_calculator_test.cc](mediapipe/calculators/tflite/tflite_model_calculator_test.cc)
- [mediapipe/calculators/tflite/tflite_tensors_to_classification_calculator.cc](mediapipe/calculators/tflite/tflite_tensors_to_classification_calculator.cc)
- [mediapipe/calculators/tflite/tflite_tensors_to_classification_calculator_test.cc](mediapipe/calculators/tflite/tflite_tensors_to_classification_calculator_test.cc)
- [mediapipe/calculators/tflite/tflite_tensors_to_detections_calculator.cc](mediapipe/calculators/tflite/tflite_tensors_to_detections_calculator.cc)
- [mediapipe/calculators/tflite/tflite_tensors_to_floats_calculator.cc](mediapipe/calculators/tflite/tflite_tensors_to_floats_calculator.cc)
- [mediapipe/calculators/tflite/tflite_tensors_to_landmarks_calculator.cc](mediapipe/calculators/tflite/tflite_tensors_to_landmarks_calculator.cc)
- [mediapipe/calculators/tflite/tflite_tensors_to_segmentation_calculator.cc](mediapipe/calculators/tflite/tflite_tensors_to_segmentation_calculator.cc)
- [mediapipe/framework/legacy_calculator_support.h](mediapipe/framework/legacy_calculator_support.h)
- [mediapipe/framework/tool/name_util.cc](mediapipe/framework/tool/name_util.cc)
- [mediapipe/framework/tool/tag_map_test.cc](mediapipe/framework/tool/tag_map_test.cc)
- [mediapipe/util/tflite/BUILD](mediapipe/util/tflite/BUILD)
- [mediapipe/util/tflite/cpu_op_resolver.h](mediapipe/util/tflite/cpu_op_resolver.h)
- [mediapipe/util/tflite/op_resolver.h](mediapipe/util/tflite/op_resolver.h)
- [mediapipe/util/tflite/testdata/test_model.tflite](mediapipe/util/tflite/testdata/test_model.tflite)
- [mediapipe/util/tflite/testdata/test_single_signature_key_model.tflite](mediapipe/util/tflite/testdata/test_single_signature_key_model.tflite)
- [mediapipe/util/tflite/testdata/test_two_signature_keys_model.tflite](mediapipe/util/tflite/testdata/test_two_signature_keys_model.tflite)
- [mediapipe/util/tflite/tflite_gpu_runner.cc](mediapipe/util/tflite/tflite_gpu_runner.cc)
- [mediapipe/util/tflite/tflite_gpu_runner.h](mediapipe/util/tflite/tflite_gpu_runner.h)
- [mediapipe/util/tflite/tflite_model_loader.cc](mediapipe/util/tflite/tflite_model_loader.cc)
- [mediapipe/util/tflite/tflite_model_loader.h](mediapipe/util/tflite/tflite_model_loader.h)
- [mediapipe/util/tflite/tflite_model_loader_test.cc](mediapipe/util/tflite/tflite_model_loader_test.cc)
- [mediapipe/util/tflite/tflite_signature_reader.cc](mediapipe/util/tflite/tflite_signature_reader.cc)
- [mediapipe/util/tflite/tflite_signature_reader.h](mediapipe/util/tflite/tflite_signature_reader.h)
- [mediapipe/util/tflite/tflite_signature_reader_test.cc](mediapipe/util/tflite/tflite_signature_reader_test.cc)

</details>



## Purpose and Scope

This page details how MediaPipe integrates with TensorFlow Lite (TFLite) for machine learning inference across multiple platforms. It covers model loading mechanisms, delegate support for hardware acceleration, tensor conversion calculators, and the legacy TFLite and full TensorFlow calculator stacks.

---

## Architecture Overview

MediaPipe integrates TensorFlow Lite through an adaptable design centered around inference calculators and loaders. The architecture abstracts hardware-specific execution via delegates while maintaining clean boundaries between model assets, tensor conversion, and graph processing.

### TFLite Integration Architecture Diagram

```mermaid
graph TD
    subgraph "MediaPipe Framework"
        IC["InferenceCalculator"]
        ICS["InferenceCalculatorSelector"]
        IR["InferenceRunner Interface"]
        ML["TfLiteModelLoader"]
        
        IC --> ICS
        ICS -- "selects implementation" --> IR
        IR --> ML
    end
    
    subgraph "Model Management Code"
        TMC["TfLiteModelCalculator"]
        Loader["TfLiteModelLoader::LoadFromPath"]
        
        TMC --> Loader
    end
    
    subgraph "TensorFlow Lite Runtime"
        Interp["tflite::Interpreter"]
        Model["tflite::FlatBufferModel"]
        
        Loader --> Model
        Model --> Interp
    end
    
    subgraph "Hardware Delegates"
        CPU["CPU Delegate"]
        GPU["GPU Delegate OpenGL/Metal"]
        NNAPI["NNAPI Delegate Android"]
        XNNP["XNNPACK Delegate"]
        
        Interp --> CPU
        Interp --> GPU
        Interp --> NNAPI
        Interp --> XNNP
    end
```

Sources: [mediapipe/util/tflite/tflite_model_loader.h:41-68](), [mediapipe/calculators/tflite/tflite_model_calculator.cc:67-112]()

### Key Components

| Component | Description | Location |
|---|---|---|
| `TfLiteModelLoader` | Utility class handling model loading from paths, memory mapping, and resource providers. | `mediapipe/util/tflite/tflite_model_loader.h:41-68` |
| `TfLiteModelCalculator` | Calculator loading `tflite::FlatBufferModel` from side packets (blob, span, file descriptor, resource). | `mediapipe/calculators/tflite/tflite_model_calculator.cc:67-112` |
| `TfLiteInferenceCalculator` | Legacy calculator executing inference on CPU/GPU using TFLite interpreter. | `mediapipe/calculators/tflite/tflite_inference_calculator.cc` |
| `PackMediaSequenceCalculator` | Packages media streams into `tf.SequenceExample` protos for sequence models. | `mediapipe/calculators/tensorflow/pack_media_sequence_calculator.cc:118-125` |

Sources: [mediapipe/util/tflite/tflite_model_loader.h:41-68](), [mediapipe/calculators/tflite/tflite_model_calculator.cc:67-112](), [mediapipe/calculators/tensorflow/pack_media_sequence_calculator.cc:118-125]()

---

## Model Loading Implementation

Models are loaded as flatbuffers using `TfLiteModelLoader` or `TfLiteModelCalculator`. 

### `TfLiteModelLoader` Class

The `TfLiteModelLoader` class provides static methods to load models with optional memory mapping (`mmap`) support via `mediapipe::Resources`.

```cpp
class TfLiteModelLoader {
 public:
  static absl::StatusOr<api2::Packet<TfLiteModelPtr>> LoadFromPath(
      const Resources& resources, const std::string& path,
      bool try_mmap = false);

  static absl::StatusOr<TfLiteModelWithResource> LoadFromPathAndGetResource(
      const Resources& resources, const std::string& path,
      std::optional<MMapMode> mmap_mode);
};
```

Sources: [mediapipe/util/tflite/tflite_model_loader.h:41-68]()

When loading a model, `LoadFromPathAndGetResource` verifies and builds the flatbuffer model from a buffer view obtained from `Resource`:

```cpp
absl::StatusOr<TfLiteModelWithResource>
TfLiteModelLoader::LoadFromPathAndGetResource(
    const Resources& resources, const std::string& path,
    std::optional<MMapMode> mmap_mode) {
  std::string model_path = path;
  ABSL_ASSIGN_OR_RETURN(
      std::shared_ptr<Resource> model_resource,
      resources.Get(model_path,
                    Resources::Options{/* read_as_binary= */ true, mmap_mode}));
  absl::string_view model_view = model_resource->ToStringView();
  auto model = FlatBufferModel::VerifyAndBuildFromBuffer(model_view.data(),
                                                         model_view.size());
  RET_CHECK(model) << "Failed to load model from path (resource ID) "
                   << model_path;
  ...
}
```

Sources: [mediapipe/util/tflite/tflite_model_loader.cc:50-76]()

Sources: [mediapipe/util/tflite/tflite_model_loader.h:41-68](), [mediapipe/util/tflite/tflite_model_loader.cc:35-77]()

---

## TFLite Delegates and Hardware Acceleration

MediaPipe configures the TFLite interpreter with execution delegates based on device capabilities and calculator options.

### Supported Delegates

- **XNNPACK Delegate**: Highly optimized CPU execution path supporting multithreading and zero-copy tensor buffers.
- **GPU Delegate**: Leverages OpenGL ES (`TFLITE_GL_INFERENCE`) or Metal (`TFLITE_METAL_INFERENCE`) for GPU-bound execution.
- **NNAPI Delegate**: Android Neural Networks API integration for specialized hardware (NPU/DSP/GPU).
- **Edge TPU**: Custom op resolution and context binding for Google Coral / Edge TPU hardware (`MEDIAPIPE_EDGE_TPU`).

Sources: [mediapipe/calculators/tflite/tflite_inference_calculator.cc:45-76]()

---

## Tensor Conversion and Data Flow

Data flows from media inputs through conversion calculators into tensor formats consumable by TFLite inference nodes.

```mermaid
graph LR
    Input["Raw Input Media/Images"] --> Conv["TfLiteConverterCalculator / ImageToTensorCalculator"]
    Conv --> Tensors["mediapipe::Tensor / TfLiteTensor"]
    Tensors --> Inf["TfLiteInferenceCalculator"]
    Inf --> OutTensors["Output Tensors"]
    OutTensors --> Post["TensorsToDetectionsCalculator / TensorsToSegmentationCalculator"]
    Post --> Final["Structured Output Packets"]
```

Sources: [mediapipe/calculators/tflite/BUILD:36-97]()

Sources: [mediapipe/calculators/tflite/BUILD:36-97]()

---

## Legacy TFLite and TensorFlow Stack

MediaPipe retains a legacy calculator stack for direct TFLite manipulation and full TensorFlow execution graphs.

### Key Legacy Components

| Symbol / Class | Role | Location |
|---|---|---|
| `TfLiteModelCalculator` | Loads `tflite::FlatBufferModel` from side packets (blob, FD, span, resource). | [mediapipe/calculators/tflite/tflite_model_calculator.cc:67-112]() |
| `TfLiteInferenceCalculator` | Executes inference using `tflite::Interpreter` and configured delegates. | [mediapipe/calculators/tflite/tflite_inference_calculator.cc:175-200]() |
| `TensorFlowInferenceCalculator` | Executes full TensorFlow sessions via `tensorflow::Session`. | [mediapipe/calculators/tensorflow/tensorflow_inference_calculator.cc:106-135]() |
| `PackMediaSequenceCalculator` | Sink calculator packaging streams into `tf.SequenceExample`. | [mediapipe/calculators/tensorflow/pack_media_sequence_calculator.cc:118-125]() |
| `UnpackMediaSequenceCalculator` | Source calculator unpacking `tf.SequenceExample` into streams and side packets. | [mediapipe/calculators/tensorflow/unpack_media_sequence_calculator.cc:124-129]() |

Sources: [mediapipe/calculators/tflite/tflite_model_calculator.cc:67-112](), [mediapipe/calculators/tflite/tflite_inference_calculator.cc:175-200](), [mediapipe/calculators/tensorflow/tensorflow_inference_calculator.cc:106-135](), [mediapipe/calculators/tensorflow/pack_media_sequence_calculator.cc:118-125](), [mediapipe/calculators/tensorflow/unpack_media_sequence_calculator.cc:124-129]()

### Code-Entity to System Association Diagram

```mermaid
flowchart TD
    subgraph "Model Loading Entities"
        Loader["mediapipe::TfLiteModelLoader"] --> Res["mediapipe::Resources"]
        TModelCalc["mediapipe::TfLiteModelCalculator"] --> Loader
    end

    subgraph "Inference Execution Entities"
        TInfCalc["mediapipe::TfLiteInferenceCalculator"] --> Interp["tflite::Interpreter"]
        TFInfCalc["mediapipe::TensorFlowInferenceCalculator"] --> Session["tensorflow::Session"]
    end

    subgraph "Sequence Handling Entities"
        PackSeq["mediapipe::PackMediaSequenceCalculator"] --> SeqEx["tensorflow::SequenceExample"]
        UnpackSeq["mediapipe::UnpackMediaSequenceCalculator"] --> SeqEx
    end

    TModelCalc --> TInfCalc
```

Sources: [mediapipe/util/tflite/tflite_model_loader.h:41-68](), [mediapipe/calculators/tflite/tflite_model_calculator.cc:67-112](), [mediapipe/calculators/tensorflow/tensorflow_inference_calculator.cc:106-135](), [mediapipe/calculators/tensorflow/pack_media_sequence_calculator.cc:118-125]()

---

# Page: LLM Inference with XNNPACK

# LLM Inference with XNNPACK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/BUILD](mediapipe/calculators/tensor/BUILD)
- [mediapipe/calculators/tensor/inference_calculator.cc](mediapipe/calculators/tensor/inference_calculator.cc)
- [mediapipe/calculators/tensor/inference_calculator.h](mediapipe/calculators/tensor/inference_calculator.h)
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc](mediapipe/calculators/tensor/inference_calculator_cpu.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl.cc](mediapipe/calculators/tensor/inference_calculator_gl.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc](mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc)
- [mediapipe/calculators/tensor/inference_calculator_metal.cc](mediapipe/calculators/tensor/inference_calculator_metal.cc)
- [mediapipe/calculators/tensor/inference_calculator_test.cc](mediapipe/calculators/tensor/inference_calculator_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.cc](mediapipe/calculators/tensor/inference_calculator_utils.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.h](mediapipe/calculators/tensor/inference_calculator_utils.h)
- [mediapipe/calculators/tensor/inference_calculator_utils_test.cc](mediapipe/calculators/tensor/inference_calculator_utils_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc](mediapipe/calculators/tensor/inference_calculator_xnnpack.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h)
- [mediapipe/calculators/tensor/inference_runner.h](mediapipe/calculators/tensor/inference_runner.h)
- [mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc](mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tensor/tflite_delegate_ptr.h](mediapipe/calculators/tensor/tflite_delegate_ptr.h)
- [mediapipe/framework/formats/tensor_test.cc](mediapipe/framework/formats/tensor_test.cc)
- [mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc](mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc)

</details>



This document provides a detailed technical explanation of the XNNPACK-based Large Language Model (LLM) inference system implemented in MediaPipe. The focus is on the `InferenceCalculatorXnnpack` backend as a CPU-optimized inference path, zero-copy tensor input/output optimizations, and the management of feedback tensors for autoregressive model state.

---

## Overview

MediaPipe integrates the XNNPACK delegate as a performant CPU backend for running TensorFlow Lite models, optimized for LLM inference scenarios that require autoregressive feedback mechanisms and efficient memory handling.

The key design aspects are:
- Running LLM inference via the `InferenceCalculator` selector (`mediapipe::api2::InferenceCalculatorSelectorImpl`) that dispatches to `InferenceCalculatorXnnpack` (`mediapipe::api2::InferenceCalculatorXnnpackImpl`).
- Zero-copy integration between MediaPipe's `Tensor` format and the TensorFlow Lite interpreter using `tflite::CustomAllocation`.
- Management of recurrent state tensors via `FeedbackTensorsCalculator` and `InferenceFeedbackManager`.
- Dynamic multi-threading configuration for XNNPACK via `GetXnnpackNumThreads`.

### Overview Architecture

```mermaid
graph TD
    subgraph "MediaPipe_Inference_Layer"
        IC["InferenceCalculator"]
        ICX["InferenceCalculatorXnnpack"]
        IR["InferenceInterpreterDelegateRunner"]
        FTC["FeedbackTensorsCalculator"]

        IC --> ICX
        ICX --> IR
        FTC --> ICX
    end

    subgraph "TFLite_and_XNNPACK"
        IR --> Interp["tflite::Interpreter"]
        Interp --> XNN["XNNPACK Delegate"]
    end

    subgraph "Data_Management"
        MPT["mediapipe::Tensor"]
        CustomAlloc["tflite::CustomAllocation"]
        MPT <-- "Zero-copy_allocation" --> Interp
        FTC -- "Recurrent_State" --> MPT
    end

    IR -.-> CustomAlloc
```

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:46-119]()  
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:24-40]()  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:112-141]()  
- [mediapipe/calculators/tensor/feedback_tensors_calculator.cc:176]()

---

## The XNNPACK Inference Backend

### `InferenceCalculatorXnnpack` Implementation

`InferenceCalculatorXnnpackImpl` (`mediapipe::api2::InferenceCalculatorXnnpackImpl`) configures the TensorFlow Lite interpreter to use the XNNPACK delegate for CPU inference. XNNPACK provides SIMD-accelerated kernels optimized for CPU architectures.

The calculator overrides contract updates, initialization, processing, and closure methods:
- `UpdateContract`: Validates model paths and tensor contracts [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:56-65]().
- `Open`: Initializes the runner and updates I/O mappings [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:67-71]().
- `Process`: Delegates tensor spans to the runner [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:73-78]().

### Threading Configuration

The number of threads used by the XNNPACK delegate is resolved by `GetXnnpackNumThreads` (`mediapipe::GetXnnpackNumThreads`). It honors user-provided options or falls back to a default value governed by the `--xnnpack_default_num_threads` flag [mediapipe/calculators/tensor/inference_calculator_utils.cc:40-42]().

### Threading Flow

```mermaid
graph LR
    Flag["absl::Flag xnnpack_default_num_threads"] --> GetThreads["GetXnnpackNumThreads"]
    UserOpts["InferenceCalculatorOptions.delegate.xnnpack.num_threads"] --> GetThreads
    GetThreads --> XNNDelegateOpts["TfLiteXNNPackDelegateOptions.num_threads"]
```

Sources:  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc:40-42]()  
- [mediapipe/calculators/tensor/inference_calculator_utils.h:32-45]()  
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-124]()

---

## Zero-Copy Tensor Input/Output

### Motivation and Mechanics

To minimize memory latency during autoregressive inference iterations, MediaPipe uses zero-copy memory sharing between `Tensor` and `tflite::Interpreter` inputs/outputs via `tflite::CustomAllocation`.

XNNPACK and TFLite require memory buffers to be aligned (typically to `tflite::kDefaultTensorAlignment` bytes). MediaPipe allocates tensors matching these constraints [mediapipe/calculators/tensor/inference_calculator_utils.h:60-64]().

### Key Utility Functions

| Function / Utility | Description |
|--------------------|-------------|
| `IsAlignedWithTFLiteDefaultAlignment` | Validates buffer pointer alignment for XNNPACK requirements [mediapipe/calculators/tensor/inference_calculator_utils.h:60-64](). |
| `SetTfLiteCustomAllocation` | Assigns a MediaPipe `Tensor` buffer directly to a TFLite tensor using `interpreter.SetCustomAllocationForTensor()` [mediapipe/calculators/tensor/inference_calculator_utils.h:66-81](). |
| `CreateTensorWithTfLiteTensorSpecs` | Creates a MediaPipe `Tensor` matching a reference TFLite tensor's shape and type [mediapipe/calculators/tensor/inference_calculator_utils.h:86-89](). |
| `CopyCpuInputIntoTfLiteTensor` | Fallback mechanism copying CPU data when zero-copy is disabled [mediapipe/calculators/tensor/inference_calculator_utils.h:47-48](). |

### Zero-Copy Flow

```mermaid
flowchart TD
    MP_Tensor["mediapipe::Tensor"] -->|Pointer_and_size| SetCustomAlloc["SetTfLiteCustomAllocation"]
    SetCustomAlloc --> TFLite_Tensor["TfLiteTensor"]
    TFLite_Interpreter["tflite::Interpreter"] --> TFLite_Tensor
```

Sources:  
- [mediapipe/calculators/tensor/inference_calculator_utils.h:35-94]()  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc:137-173]()  

---

## Feedback Tensor Management for Autoregressive Models

LLMs maintain state across steps via recurrent tensors (such as key-value caches).

### Graph Integration

The `FeedbackTensorsCalculator` (`mediapipe::FeedbackTensorsCalculator`) routes recurrent state tensors across calculator boundaries, feeding model outputs from step $N$ back as inputs for step $N+1$ [mediapipe/calculators/tensor/BUILD:190-204]().

### `InferenceFeedbackManager`

`InferenceFeedbackManager` (`mediapipe::InferenceFeedbackManager`) manages feedback tensor index mapping, verifying state persistence and correct tensor binding within `InferenceInterpreterDelegateRunner` [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]().

### Feedback Data Flow

```mermaid
sequenceDiagram
    participant MPGraph as MediaPipe_Graph
    participant ICXnn as InferenceCalculatorXnnpack
    participant IFM as InferenceFeedbackManager
    participant FTC as FeedbackTensorsCalculator

    Note over MPGraph,FTC: Iteration_N
    ICXnn->>MPGraph: Outputs (Logits_and_State)
    MPGraph->>FTC: Feedback_Tensors
    Note over MPGraph,FTC: Iteration_N_Plus_One
    FTC->>ICXnn: Feedback_Tensors_As_Inputs
    ICXnn->>IFM: Map_Feedback_Inputs
    IFM->>ICXnn: Provide_Buffers
    ICXnn->>ICXnn: Perform_Inference
```

Sources:  
- [mediapipe/calculators/tensor/feedback_tensors_calculator.cc:176]()  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-171]()  

---

## Summary of Key Performance Optimizations

1. **Memory Alignment**: Buffers allocate with 64-byte alignment to satisfy SIMD constraints [mediapipe/calculators/tensor/inference_calculator_utils.h:60-64]().
2. **Custom Allocation**: Eliminates redundant copies via `SetTfLiteCustomAllocation` [mediapipe/calculators/tensor/inference_calculator_utils.h:66-81]().
3. **XNNPACK Delegate**: Leverages CPU-optimized primitives through `TfLiteXNNPackDelegateCreate` [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:119-124]().
4. **State Management**: Zero-overhead feedback loops via `InferenceFeedbackManager` [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]().

Sources:  
- [mediapipe/calculators/tensor/inference_calculator_utils.h:60-81]()
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:100-124]()
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]()

---

## Code Entity Architecture Mapping

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    LLM_Inference["LLM_Inference"] --> MediaPipe["MediaPipe_Framework"]

    MediaPipe --> InferenceCalculatorSelector["InferenceCalculatorSelectorImpl"]
    InferenceCalculatorSelector --> InferenceCalculatorXnnpack["InferenceCalculatorXnnpackImpl"]
    InferenceCalculatorXnnpack --> InterpreterRunner["InferenceInterpreterDelegateRunner"]

    InterpreterRunner --> TfLiteInterpreter["tflite::Interpreter"]
    TfLiteInterpreter --> XNNPACKDelegate["TfLiteXNNPackDelegate"]

    MediaPipe --> TensorFormat["mediapipe::Tensor"]
    TensorFormat --> ZeroCopyMemory["SetTfLiteCustomAllocation"]

    MediaPipe --> FeedbackSystem["FeedbackTensorsCalculator"]
    FeedbackSystem --> InferenceFeedbackManager["InferenceFeedbackManager"]

    InferenceFeedbackManager --> InterpreterRunner
```

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:46-125]()  
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-54]()  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]()  
- [mediapipe/calculators/tensor/feedback_tensors_calculator.cc:176]()  

### Code Entity Relations

```mermaid
graph TD
    ICSelector["mediapipe::api2::InferenceCalculatorSelectorImpl"]
    ICXnnpack["mediapipe::api2::InferenceCalculatorXnnpackImpl"]
    IRDelegateRunner["InferenceInterpreterDelegateRunner"]
    FeedbackCalc["FeedbackTensorsCalculator"]
    IFManager["InferenceFeedbackManager"]

    ICSelector --> ICXnnpack
    ICXnnpack --> IRDelegateRunner
    IRDelegateRunner --> TfLiteInterpreter["tflite::Interpreter"]
    IRDelegateRunner --> XNNPackDelegate["TfLiteXNNPackDelegate"]
    
    ICXnnpack --> FeedbackCalc
    FeedbackCalc --> IFManager
    IFManager --> IRDelegateRunner

    TensorAPI["mediapipe::Tensor"] -.-> IRDelegateRunner
    TensorAPI -.-> FeedbackCalc
```

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:46-125]()  
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc:37-98]()  
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc:113-142]()  

---

## References and Source Files

- `mediapipe/calculators/tensor/inference_calculator.cc` [46-119]()  
- `mediapipe/calculators/tensor/inference_calculator_utils.cc` [40-210]()  
- `mediapipe/calculators/tensor/inference_calculator_utils.h` [32-93]()  
- `mediapipe/calculators/tensor/inference_calculator_xnnpack.cc` [24-60]()  
- `mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc` [112-171]()  
- `mediapipe/calculators/tensor/feedback_tensors_calculator.cc` [192-204]()  
- `mediapipe/calculators/tensor/BUILD` [190-204]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/tasks/ios/BUILD](mediapipe/tasks/ios/BUILD)
- [mediapipe/tasks/ios/audio/core/BUILD](mediapipe/tasks/ios/audio/core/BUILD)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m)
- [mediapipe/tasks/ios/build_ios_framework.sh](mediapipe/tasks/ios/build_ios_framework.sh)
- [mediapipe/tasks/ios/common/BUILD](mediapipe/tasks/ios/common/BUILD)
- [mediapipe/tasks/ios/common/sources/MPPCommon.h](mediapipe/tasks/ios/common/sources/MPPCommon.h)
- [mediapipe/tasks/ios/ios_build_rules.bzl](mediapipe/tasks/ios/ios_build_rules.bzl)
- [mediapipe/tasks/ios/test/audio/core/BUILD](mediapipe/tasks/ios/test/audio/core/BUILD)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m](mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl](mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/BUILD)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/BUILD](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/BUILD)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarkerTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarkerTest.java)
- [third_party/BUILD](third_party/BUILD)

</details>



This document provides an overview of how MediaPipe achieves cross-platform compatibility, allowing the same underlying machine learning capabilities to run efficiently on multiple platforms including Android, iOS, web browsers, and Python environments. This page focuses on the architectural patterns and integration approaches that enable MediaPipe to deliver consistent experiences across platforms.

For detailed information about specific platform integration details, see the dedicated child pages:  
- [Android Integration](#4.1) — Document the Android-specific components and build system for MediaPipe, including the AAR packaging pipeline, JNI bridge, Java task APIs, and the legacy framework Java layer.  
- [iOS Integration](#4.2) — Explain the iOS framework structure and build system for MediaPipe, including the `MPPTaskRunner` base, vision/audio/text task runners, `MPPImage` handling, and CocoaPods packaging.  
- [Web Integration](#4.3) — Detail how MediaPipe works in web environments using WebAssembly and WebGPU, including the GraphRunner, FilesetResolver, SIMD detection, and NPM packaging pipeline.  
- [Python Integration](#4.4) — Document the Python API for MediaPipe tasks, including the pybind11 bindings, C-Python bridge architecture, base options, and the mediapipe Python package structure.  

## Cross-Platform Architecture

MediaPipe is designed with a platform-agnostic C++ core wrapped with platform-specific bindings, which enables the same underlying calculator graphs and ML models to be used across different platforms. This approach follows a "write once, run anywhere" philosophy for the core logic while optimizing the platform integration layer for native performance.

Diagram: MediaPipe Platform Architecture
```mermaid
graph TD
    subgraph "C++ Core Framework [mediapipe/framework]"
        Framework["CalculatorGraph"]
        Calculators["Calculator Ecosystem"]
        GraphExecution["Scheduler/Executor"]
        GPUBackend["GpuResources<br>OpenGL/Metal/WebGPU"]
    end
    
    subgraph "Platform Integration Layer"
        Android["Android<br>mediapipe_jni_binary"]
        iOS["iOS<br>objc_library/MPPTaskRunner"]
        Web["Web<br>WasmModule/GraphRunner"]
        Python["Python<br>pybind11 Bindings"]
    end
    
    subgraph "Native SDKs & Packages"
        JavaAPI["Java/Kotlin Tasks API<br>(.aar)"]
        SwiftAPI["Swift/Obj-C Tasks API<br>(.xcframework)"]
        TypeScriptAPI["TS/JS Tasks API<br>(@mediapipe/tasks-*)"]
        PythonModules["Python mediapipe.tasks<br>(pip)"]
    end
    
    Framework --> Android
    Framework --> iOS
    Framework --> Web
    Framework --> Python
    
    Calculators --> Framework
    GraphExecution --> Framework
    GPUBackend --> Framework
    
    Android --> JavaAPI
    iOS --> SwiftAPI
    Web --> TypeScriptAPI
    Python --> PythonModules
```
Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:102-120](), [mediapipe/tasks/ios/BUILD:135-178](), [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD:21-50]()

### Platform Integration Strategy

MediaPipe uses a consistent approach across platforms to ensure API compatibility and performance:

1. **Core C++ Implementation**: All ML functionality is implemented in C++ for performance and portability.
2. **Platform Bridges**: JNI for Android, Objective-C++ for iOS, WebAssembly (WASM) for web, and pybind11 for Python.
3. **API Harmonization**: Consistent API patterns across platforms promoting similar configuration and usage (e.g., `BaseOptions`, `TaskRunner`, `LlmInference`).
4. **Native Acceleration**: Hardware-specific GPU acceleration with OpenGL ES (Android), Metal (iOS), and WebGPU (Web).
5. **Package Management Integration**: Packaging via AAR archives for Android, XCFrameworks/CocoaPods for iOS, npm packages for web, and PyPI packages for Python.

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:1-100](), [mediapipe/tasks/ios/build_ios_framework.sh:80-147]()

---

## Android Integration

Android integration in MediaPipe is built around JNI (Java Native Interface) to connect Java/Kotlin code with the native C++ implementation. This approach provides native performance while maintaining a familiar Java API for Android developers.

Diagram: Android Build and Package System
```mermaid
flowchart TD
    subgraph "Source Space"
        CC["C++ Graphs/Calculators"]
        Java["Java Task APIs"]
        Proto["*_java_proto_lite"]
    end
    
    subgraph "Build Entity Space"
        JNI_Bin["mediapipe_jni_binary"]
        AAR_Rule["mediapipe_build_aar"]
        Java_Lib["android_library"]
    end
    
    subgraph "Distribution Space"
        AAR["MediaPipe Tasks AAR"]
        SO["libmediapipe_tasks_jni.so"]
        JAR["classes.jar"]
    end
    
    CC --> JNI_Bin
    Java --> Java_Lib
    Proto --> Java_Lib
    
    JNI_Bin --> SO
    Java_Lib --> JAR
    
    SO --> AAR_Rule
    JAR --> AAR_Rule
    AAR_Rule --> AAR
```
Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:21-120](), [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD:32-59]()

- MediaPipe native C++ code (graphs, calculators) compiles into JNI binaries (`mediapipe_jni_binary`) which produce shared libraries (`.so`).  
- Java task APIs and generated protobuf Java classes combine into `android_library` binaries [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD:21-41]().  
- The build system packages native `.so` files and Java classes into AAR archives for distribution via `mediapipe_build_aar` [mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD:115-118]().  

For details, see [Android Integration](#4.1).

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:1-155](), [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD:30-50]()

---

## iOS Integration

MediaPipe's iOS integration leverages Objective-C++ bridging and XCFramework packaging for seamless use in native iOS apps. The core MediaPipe tasks are wrapped in Objective-C++ classes like `MPPTaskRunner`, with support for vision, audio, text, and GenAI tasks.

Diagram: iOS Framework Architecture and Build
```mermaid
graph TD
    subgraph "Objective-C++ Layer [mediapipe/tasks/ios]"
        MPPTaskRunner["MPPTaskRunner"]
        MPPImage["MPPImage"]
        MPPBaseOptions["MPPBaseOptions"]
    end
    
    subgraph "C++ Core"
        TaskRunner["mediapipe::tasks::core::TaskRunner"]
    end
    
    subgraph "Build System"
        XCFRule["mediapipe_static_xcframework"]
        BuildScript["build_ios_framework.sh"]
    end
    
    MPPTaskRunner --> TaskRunner
    XCFRule --> BuildScript
```
Sources: [mediapipe/tasks/ios/BUILD:135-178](), [mediapipe/tasks/ios/build_ios_framework.sh:98-147](), [mediapipe/tasks/ios/ios_build_rules.bzl:133-187]()

- Objective-C++ wrappers provide native APIs for iOS and wrap core C++ task runners [mediapipe/tasks/ios/audio/core/BUILD:128-151]().  
- The build system uses Bazel rules (`mediapipe_static_xcframework`) and a shell script (`build_ios_framework.sh`) for multi-architecture builds [mediapipe/tasks/ios/ios_build_rules.bzl:133-187](), [mediapipe/tasks/ios/build_ios_framework.sh:98-147]().  
- Outputs are XCFrameworks distributed via CocoaPods or manual integration.  

For details, see [iOS Integration](#4.2).

Sources: [mediapipe/tasks/ios/BUILD:135-153](), [mediapipe/tasks/ios/build_ios_framework.sh:98-145](), [mediapipe/tasks/ios/ios_build_rules.bzl:20-187]()

---

## Web Integration

To support browsers, MediaPipe uses WebAssembly (WASM) for the core C++ code and offers high-level TypeScript APIs to interact with these WebAssembly modules. WebGPU support enables accelerated ML computation in modern browsers.

- WASM modules have feature variants for compatibility with differing browser capabilities and hardware configurations.  
- Web integration builds optimized bundles with CommonJS, ES Modules, and IIFE formats for diverse usage.  
- High-level task APIs (such as Vision, Text, and Audio tasks) are exposed via clean TypeScript interfaces.  

For details, see [Web Integration](#4.3).

Sources: [third_party/BUILD:1-70]()

---

## Python Integration

MediaPipe provides Python bindings via `pybind11` to expose C++ calculators, graphs, and tasks into Python idioms. This enables seamless integration in Python environments, including Jupyter notebooks and servers.

- The Python package mirrors the task-based architecture with common configuration options.  
- Task-specific Python classes wrap underlying C++ implementations exposed through `pybind11` bridges.  
- The Python build includes C-Python extension modules that expose calculator graphs and task runners.  

For details, see [Python Integration](#4.4).

Sources: [third_party/BUILD:25-35]()

---

# Summary

MediaPipe delivers cross-platform ML solutions by implementing a robust, portable C++ core combined with specialized platform integration layers. Each platform—Android, iOS, Web, Python—has custom build rules, bindings, and packaging strategies that provide native performance and idiomatic APIs.

Explore the child pages for detailed platform-specific architecture, build instructions, and API overviews:
- [Android Integration](#4.1)  
- [iOS Integration](#4.2)  
- [Web Integration](#4.3)  
- [Python Integration](#4.4)

---

# Page: Android Integration

# Android Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_android_examples.sh](build_android_examples.sh)
- [mediapipe/examples/android/src/java/com/google/mediapipe/apps/basic/MainActivity.java](mediapipe/examples/android/src/java/com/google/mediapipe/apps/basic/MainActivity.java)
- [mediapipe/examples/android/src/java/com/google/mediapipe/apps/basic/res/menu/main_menu.xml](mediapipe/examples/android/src/java/com/google/mediapipe/apps/basic/res/menu/main_menu.xml)
- [mediapipe/examples/android/src/java/com/google/mediapipe/apps/basic/res/values/strings.xml](mediapipe/examples/android/src/java/com/google/mediapipe/apps/basic/res/values/strings.xml)
- [mediapipe/framework/formats/ahwb_view.h](mediapipe/framework/formats/ahwb_view.h)
- [mediapipe/framework/formats/hardware_buffer_test.cc](mediapipe/framework/formats/hardware_buffer_test.cc)
- [mediapipe/framework/port.h](mediapipe/framework/port.h)
- [mediapipe/framework/port/drishti_proto_alias_rules.bzl](mediapipe/framework/port/drishti_proto_alias_rules.bzl)
- [mediapipe/gpu/gl_app_texture_support.cc](mediapipe/gpu/gl_app_texture_support.cc)
- [mediapipe/gpu/gl_app_texture_support.h](mediapipe/gpu/gl_app_texture_support.h)
- [mediapipe/gpu/gl_thread_collector.h](mediapipe/gpu/gl_thread_collector.h)
- [mediapipe/graphs/object_detection_3d/obj_parser/BUILD](mediapipe/graphs/object_detection_3d/obj_parser/BUILD)
- [mediapipe/java/com/google/mediapipe/components/CameraXPreviewHelper.java](mediapipe/java/com/google/mediapipe/components/CameraXPreviewHelper.java)
- [mediapipe/java/com/google/mediapipe/framework/BUILD](mediapipe/java/com/google/mediapipe/framework/BUILD)
- [mediapipe/java/com/google/mediapipe/framework/PacketCreator.java](mediapipe/java/com/google/mediapipe/framework/PacketCreator.java)
- [mediapipe/java/com/google/mediapipe/framework/PacketGetter.java](mediapipe/java/com/google/mediapipe/framework/PacketGetter.java)
- [mediapipe/java/com/google/mediapipe/framework/ResourcesService.java](mediapipe/java/com/google/mediapipe/framework/ResourcesService.java)
- [mediapipe/java/com/google/mediapipe/framework/ResourcesWithMapping.java](mediapipe/java/com/google/mediapipe/framework/ResourcesWithMapping.java)
- [mediapipe/java/com/google/mediapipe/framework/image/ByteBufferExtractor.java](mediapipe/java/com/google/mediapipe/framework/image/ByteBufferExtractor.java)
- [mediapipe/java/com/google/mediapipe/framework/image/MPImage.java](mediapipe/java/com/google/mediapipe/framework/image/MPImage.java)
- [mediapipe/java/com/google/mediapipe/framework/jni/BUILD](mediapipe/java/com/google/mediapipe/framework/jni/BUILD)
- [mediapipe/java/com/google/mediapipe/framework/jni/jni_util.cc](mediapipe/java/com/google/mediapipe/framework/jni/jni_util.cc)
- [mediapipe/java/com/google/mediapipe/framework/jni/jni_util.h](mediapipe/java/com/google/mediapipe/framework/jni/jni_util.h)
- [mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc](mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc)
- [mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.h](mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.h)
- [mediapipe/java/com/google/mediapipe/framework/jni/packet_getter_jni.cc](mediapipe/java/com/google/mediapipe/framework/jni/packet_getter_jni.cc)
- [mediapipe/java/com/google/mediapipe/framework/jni/packet_getter_jni.h](mediapipe/java/com/google/mediapipe/framework/jni/packet_getter_jni.h)
- [mediapipe/java/com/google/mediapipe/framework/jni/register_natives.cc](mediapipe/java/com/google/mediapipe/framework/jni/register_natives.cc)
- [mediapipe/java/com/google/mediapipe/framework/jni/resources_jni.cc](mediapipe/java/com/google/mediapipe/framework/jni/resources_jni.cc)
- [mediapipe/java/com/google/mediapipe/framework/jni/resources_jni.h](mediapipe/java/com/google/mediapipe/framework/jni/resources_jni.h)
- [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl](mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl)
- [mediapipe/java/com/google/mediapipe/solutioncore/BUILD](mediapipe/java/com/google/mediapipe/solutioncore/BUILD)
- [mediapipe/modules/face_geometry/BUILD](mediapipe/modules/face_geometry/BUILD)
- [mediapipe/modules/face_geometry/libs/BUILD](mediapipe/modules/face_geometry/libs/BUILD)
- [mediapipe/modules/hand_landmark/calculators/BUILD](mediapipe/modules/hand_landmark/calculators/BUILD)
- [mediapipe/modules/holistic_landmark/calculators/BUILD](mediapipe/modules/holistic_landmark/calculators/BUILD)
- [mediapipe/modules/objectron/calculators/BUILD](mediapipe/modules/objectron/calculators/BUILD)
- [mediapipe/objc/BUILD](mediapipe/objc/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl](mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/AndroidManifest.xml)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/BUILD](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/BUILD)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarkerTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarkerTest.java)
- [third_party/BUILD](third_party/BUILD)
- [third_party/flatbuffers/build_defs.bzl](third_party/flatbuffers/build_defs.bzl)
- [third_party/halide.BUILD](third_party/halide.BUILD)
- [third_party/halide/BUILD.bazel](third_party/halide/BUILD.bazel)
- [third_party/halide/halide.bzl](third_party/halide/halide.bzl)
- [third_party/opencv_android.BUILD](third_party/opencv_android.BUILD)

</details>



This page documents MediaPipe's Android integration architecture, detailing Android-specific components, the Bazel build system for producing AAR packages, the JNI bridge connecting Java APIs with native C++ implementations, the structure of the Java Task APIs, and the legacy framework Java layer.

## Overview and Scope

MediaPipe on Android enables the deployment of complex machine learning pipelines by combining native C++ performance with Java accessibility. The Android integration subsystem consists of:
- **AAR Packaging Build Rules**: Starlark macros (`mediapipe_aar`, `mediapipe_jni_binary`) that bundle Java classes, resources, assets, and compiled native shared libraries (`.so`) into Android Archives [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:48-64](), [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:102-115]().
- **JNI Bridge Layer**: Native integration code bridging Java `Packet`, `PacketCreator`, and `PacketGetter` with C++ graph primitives [mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc:60-148]().
- **Java Task APIs**: High-level domain-specific APIs (Vision, Text, Audio, GenAI) managing underlying task graphs (e.g., `HolisticLandmarker`) [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java:73-111]().
- **Legacy Framework Java Layer**: Lower-level graph management via `android_framework` and `android_framework_no_mff` targets [mediapipe/java/com/google/mediapipe/framework/BUILD:25-43]().

### Diagram: Android Architecture to Code Entities

```mermaid
flowchart TD
    subgraph Natural Language Space
        App["Android Application"]
        TaskApi["High-Level Task APIs"]
        JniBridge["JNI Native Bridge"]
        BuildSys["AAR Build System"]
    end

    subgraph Code Entity Space
        MainActivity["MainActivity.java"]
        Holistic["com.google.mediapipe.tasks.vision.holisticlandmarker.HolisticLandmarker"]
        PacketCreator["com.google.mediapipe.framework.PacketCreator"]
        JniCc["mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc"]
        LibJni["libmediapipe_tasks_jni.so"]
        MacroAar["mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:mediapipe_aar"]
    end

    App --> MainActivity
    MainActivity --> Holistic
    Holistic --> PacketCreator
    PacketCreator --> JniCc
    JniCc --> LibJni
    BuildSys --> MacroAar
```

Sources:
- [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:48-64]()
- [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:102-115]()
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java:73-111]()
- [mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc:60-148]()

---

## AAR Packaging and Build System

MediaPipe uses custom Bazel macros defined in Starlark to generate Android Archives (`.aar`) containing all native dependencies, shared libraries, and compiled Java bytecode.

### Key Build Macros

- **`mediapipe_aar`**: Defined in `mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl`, this macro builds `_mediapipe_jni`, generates an Android manifest, and compiles an `android_library` containing framework classes, camera helpers, and glutils [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:48-160]().
- **`mediapipe_jni_binary`**: Defined in `mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl`, this constructs the native shared library target (`libmediapipe_tasks_jni.so`) by linking core calculators, inference calculators, and task graphs [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD:32-59]().
- **Task-specific Libraries**: Libraries such as `//mediapipe/tasks/java/com/google/mediapipe/tasks/vision:poselandmarker` or `//mediapipe/tasks/java/com/google/mediapipe/tasks/audio:audioclassifier` package specific task wrappers and their protobuf lite dependencies [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD:135-153](), [mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD:71-92]().

### Diagram: AAR Build Pipeline

```mermaid
flowchart TD
    subgraph Inputs ["Build Inputs"]
        JavaFiles["Java Source Files (*.java)"]
        CppFiles["C++ Calculators & Graphs"]
        Protos["Protocol Buffers (*.proto)"]
    end

    subgraph BazelRules ["Build Rules"]
        MacroAar["mediapipe_aar()"]
        JniBinary["mediapipe_jni_binary()"]
        AndroidLib["android_library()"]
    end

    subgraph Artifacts ["Build Artifacts"]
        SoLib["libmediapipe_tasks_jni.so"]
        Classes["classes.jar"]
        AarOut["Target .aar Archive"]
    end

    JavaFiles --> AndroidLib
    Protos --> AndroidLib
    CppFiles --> JniBinary
    JniBinary --> SoLib
    AndroidLib --> Classes
    SoLib --> AarOut
    Classes --> AarOut
```

Sources:
- [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:48-165]()
- [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:102-150]()
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD:32-59]()

---

## JNI Bridge and Core Framework Interop

The JNI layer establishes communication between Java API wrappers and native C++ execution engines (`CalculatorGraph`).

### Native Methods and Texture Handling

Native functions are registered and invoked across the JNI boundary in files like `mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc`. For instance, `CreateGpuBuffer` wraps OpenGL textures into native `mediapipe::GpuBuffer` packets [mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc:91-148]().

Similarly, scalar packets are created via `CreatePacketScalar`, bridging Java primitive values into native `mediapipe::Packet` objects [mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc:60-66]().

### Diagram: JNI Data Flow and Call Mapping

```mermaid
flowchart TD
    subgraph JavaSpace ["Java Layer"]
        PC["PacketCreator.java"]
        CreateTex["createGpuBuffer()"]
    end

    subgraph JNILayer ["JNI Native Bridge"]
        CppFunc["packet_creator_jni.cc:CreateGpuBuffer()"]
        WrapTex["mediapipe::WrapExternalGlTexture()"]
    end

    subgraph CppSpace ["C++ Framework Space"]
        GpuBuf["mediapipe::GpuBuffer"]
        Graph["mediapipe::CalculatorGraph"]
    end

    PC --> CreateTex
    CreateTex --> CppFunc
    CppFunc --> WrapTex
    WrapTex --> GpuBuf
    GpuBuf --> Graph
```

Sources:
- [mediapipe/java/com/google/mediapipe/framework/jni/packet_creator_jni.cc:60-148]()

---

## Java Task APIs and Framework Layer

MediaPipe Tasks provide high-level, idiomatic Java APIs for domain tasks.

### HolisticLandmarker Example

The `HolisticLandmarker` class (`mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java`) demonstrates the standard structure of a vision task:
- Loads the native library `System.loadLibrary("mediapipe_tasks_jni")` [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java:109-111]().
- Exposes factory methods like `createFromFile(Context context, String modelAssetPath)` [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java:121-125]().
- Maps input streams (`IMAGE:image_in`) and output streams for pose, face, and hand landmarks [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java:76-107]().

### Legacy Framework Java Layer

The legacy framework layer (`mediapipe/java/com/google/mediapipe/framework`) provides lower-level graph control:
- **`android_framework`**: Bundles core runtime components and proguard configurations [mediapipe/java/com/google/mediapipe/framework/BUILD:25-33]().
- **`android_framework_no_mff`**: Exposes core graph utilities without Model Flow Framework dependencies [mediapipe/java/com/google/mediapipe/framework/BUILD:36-43]().
- **`android_core`**: Contains foundational java classes (`CalculatorGraph`, `Packet`, `PacketGetter`) excluding image-specific packages [mediapipe/java/com/google/mediapipe/framework/BUILD:78-112]().

Sources:
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java:73-125]()
- [mediapipe/java/com/google/mediapipe/framework/BUILD:25-112]()

---

## External Dependencies and Native Configurations

Building MediaPipe for Android requires configuring external native libraries via Bazel select statements and WORKSPACE rules.

- **OpenCV**: Configured via select statements in `third_party/BUILD` supporting android CPU targets (`android_arm`, `android_arm64`, `android_x86`, `android_x86_64`) [third_party/BUILD:45-56]().
- **Glog**: Uses `@com_github_glog_glog_no_gflags` for Android builds to avoid gflags dependency conflicts [third_party/BUILD:45-56]().
- **Halide**: Halide runtime link options include `-llog` specifically when building for `@mediapipe//mediapipe:android` [third_party/halide/halide.bzl:74-83]().

Sources:
- [third_party/BUILD:42-69]()
- [third_party/halide/halide.bzl:74-83]()

---

# Page: iOS Integration

# iOS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/framework/tool/ios.bzl](mediapipe/framework/tool/ios.bzl)
- [mediapipe/objc/util.cc](mediapipe/objc/util.cc)
- [mediapipe/objc/util.h](mediapipe/objc/util.h)
- [mediapipe/tasks/ios/BUILD](mediapipe/tasks/ios/BUILD)
- [mediapipe/tasks/ios/audio/core/BUILD](mediapipe/tasks/ios/audio/core/BUILD)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m)
- [mediapipe/tasks/ios/build_ios_framework.sh](mediapipe/tasks/ios/build_ios_framework.sh)
- [mediapipe/tasks/ios/common/BUILD](mediapipe/tasks/ios/common/BUILD)
- [mediapipe/tasks/ios/common/sources/MPPCommon.h](mediapipe/tasks/ios/common/sources/MPPCommon.h)
- [mediapipe/tasks/ios/common/utils/BUILD](mediapipe/tasks/ios/common/utils/BUILD)
- [mediapipe/tasks/ios/common/utils/sources/MPPCommonUtils.h](mediapipe/tasks/ios/common/utils/sources/MPPCommonUtils.h)
- [mediapipe/tasks/ios/common/utils/sources/MPPCommonUtils.mm](mediapipe/tasks/ios/common/utils/sources/MPPCommonUtils.mm)
- [mediapipe/tasks/ios/common/utils/sources/NSString+Helpers.h](mediapipe/tasks/ios/common/utils/sources/NSString+Helpers.h)
- [mediapipe/tasks/ios/common/utils/sources/NSString+Helpers.mm](mediapipe/tasks/ios/common/utils/sources/NSString+Helpers.mm)
- [mediapipe/tasks/ios/components/containers/BUILD](mediapipe/tasks/ios/components/containers/BUILD)
- [mediapipe/tasks/ios/components/containers/sources/MPPConnection.h](mediapipe/tasks/ios/components/containers/sources/MPPConnection.h)
- [mediapipe/tasks/ios/components/containers/sources/MPPConnection.m](mediapipe/tasks/ios/components/containers/sources/MPPConnection.m)
- [mediapipe/tasks/ios/components/containers/sources/MPPRegionOfInterest.h](mediapipe/tasks/ios/components/containers/sources/MPPRegionOfInterest.h)
- [mediapipe/tasks/ios/components/containers/sources/MPPRegionOfInterest.m](mediapipe/tasks/ios/components/containers/sources/MPPRegionOfInterest.m)
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.h](mediapipe/tasks/ios/core/sources/MPPTaskInfo.h)
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.mm](mediapipe/tasks/ios/core/sources/MPPTaskInfo.mm)
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h](mediapipe/tasks/ios/core/sources/MPPTaskRunner.h)
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm](mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm)
- [mediapipe/tasks/ios/ios_build_rules.bzl](mediapipe/tasks/ios/ios_build_rules.bzl)
- [mediapipe/tasks/ios/test/audio/core/BUILD](mediapipe/tasks/ios/test/audio/core/BUILD)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m](mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m)
- [mediapipe/tasks/ios/test/vision/core/MPPImageTests.m](mediapipe/tasks/ios/test/vision/core/MPPImageTests.m)
- [mediapipe/tasks/ios/test/vision/core/utils/MPPImageUtilsTests.mm](mediapipe/tasks/ios/test/vision/core/utils/MPPImageUtilsTests.mm)
- [mediapipe/tasks/ios/vision/core/BUILD](mediapipe/tasks/ios/vision/core/BUILD)
- [mediapipe/tasks/ios/vision/core/sources/MPPMask.h](mediapipe/tasks/ios/vision/core/sources/MPPMask.h)
- [mediapipe/tasks/ios/vision/core/sources/MPPMask.mm](mediapipe/tasks/ios/vision/core/sources/MPPMask.mm)
- [mediapipe/tasks/ios/vision/core/sources/MPPRunningMode.h](mediapipe/tasks/ios/vision/core/sources/MPPRunningMode.h)
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionPacketCreator.h](mediapipe/tasks/ios/vision/core/sources/MPPVisionPacketCreator.h)
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionPacketCreator.mm](mediapipe/tasks/ios/vision/core/sources/MPPVisionPacketCreator.mm)
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.h](mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.h)
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm](mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm)
- [mediapipe/tasks/ios/vision/core/utils/BUILD](mediapipe/tasks/ios/vision/core/utils/BUILD)
- [mediapipe/tasks/ios/vision/core/utils/sources/MPPImage+Utils.h](mediapipe/tasks/ios/vision/core/utils/sources/MPPImage+Utils.h)
- [mediapipe/tasks/ios/vision/core/utils/sources/MPPImage+Utils.mm](mediapipe/tasks/ios/vision/core/utils/sources/MPPImage+Utils.mm)
- [mediapipe/tasks/ios/vision/image_segmenter/BUILD](mediapipe/tasks/ios/vision/image_segmenter/BUILD)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenter.h](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenter.h)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenter.mm](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenter.mm)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterOptions.h](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterOptions.h)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterOptions.m](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterOptions.m)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterResult.h](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterResult.h)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterResult.m](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterResult.m)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD)

</details>



This page documents the MediaPipe iOS integration, covering the framework architecture, the Bazel-based build system, core task runners for vision and audio, and specialized handling for native iOS data types.

## Framework Architecture

MediaPipe Tasks for iOS is organized into a modular set of XCFrameworks. This structure ensures that shared logic (like the C++ `TaskRunner` bridge) is centralized while domain-specific tasks (Vision, Audio, Text, GenAI) remain decoupled.

### Framework Dependency Graph

The following diagram illustrates the relationship between the Objective-C/Swift layers and the underlying C++ core entities.

```mermaid
graph TD
    subgraph "Public_iOS_API_(ObjC/Swift)"
        MPPVision["MediaPipeTasksVision<br/>(MPPImageClassifier, etc.)"]
        MPPText["MediaPipeTasksText<br/>(MPPTextClassifier, etc.)"]
        MPPAudio["MediaPipeTasksAudio<br/>(MPPAudioClassifier, etc.)"]
    end

    subgraph "Core_iOS_Layer_(mediapipe/tasks/ios/core)"
        MPPVisionRunner["MPPVisionTaskRunner"]
        MPPAudioRunner["MPPAudioTaskRunner"]
        MPPTaskRunner["MPPTaskRunner"]
        MPPTaskInfo["MPPTaskInfo"]
    end

    subgraph "C++_Task_Engine_(mediapipe/tasks/cc/core)"
        CPPTaskRunner["mediapipe::tasks::core::TaskRunner"]
        GraphConfig["mediapipe::CalculatorGraphConfig"]
        OpResolver["MediaPipeBuiltinOpResolver"]
    end

    MPPVision --> MPPVisionRunner
    MPPText --> MPPTaskRunner
    MPPAudio --> MPPAudioRunner
    
    MPPVisionRunner --> MPPTaskRunner
    MPPAudioRunner --> MPPTaskRunner
    MPPTaskRunner --> MPPTaskInfo
    MPPTaskRunner -->|"Wraps"| CPPTaskRunner
    MPPTaskRunner -->|"Uses"| OpResolver
    MPPTaskInfo -->|"Generates"| GraphConfig
```

**Explanation:**

- The **Public iOS API** exposes task-specific interfaces such as vision, text, and audio tasks, implemented in Objective-C or Swift.
- The **Core iOS Layer** manages the lifecycle of tasks using specialized runners: `MPPVisionTaskRunner` for vision tasks, `MPPAudioTaskRunner` for audio tasks, and the base `MPPTaskRunner`.
- The **C++ Task Engine** is the underlying core that executes task graphs based on `CalculatorGraphConfig`, and the iOS layers wrap around this engine.

Sources: [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h:30-39](), [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.h:30-31](), [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h:30-40](), [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:80-91]()

### Key Components

- **`MPPTaskRunner`**: Serves as the foundational class that owns and manages the C++ `TaskRunner` instance. It initializes the runner by generating a `CalculatorGraphConfig` from `MPPTaskInfo`. It exposes synchronous and asynchronous methods for processing MediaPipe packets [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:50-115]().

- **`MPPTaskInfo`**: Provides the metadata and builds the graph configuration needed to initialize a task runner. It acts as a translator between iOS `MPPBaseOptions` and the C++ graph config [mediapipe/tasks/ios/core/sources/MPPTaskInfo.h:31-40]().

- **`MPPVisionTaskRunner`**: A subclass of `MPPTaskRunner`, tailored for vision tasks. It controls the running mode (image, video, live stream), manages region of interest (ROI) input handling, and converts iOS image orientations to MediaPipe normalized coordinates. It integrates with `MPPVisionPacketCreator` to build packets for tasks [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:56-118](), [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.h:59-65]().

- **`MPPAudioTaskRunner`**: Specialized runner for audio tasks that interacts with audio recording buffers and manages audio data framing for inference [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h:30-40]().

---

## Build System and Packaging

MediaPipe employs Bazel as its build system for compiling and packaging iOS libraries. The build is organized to produce modular XCFrameworks with careful configuration for compatibility and size optimization.

### Build Rules

- The `mediapipe_static_xcframework` macro is utilized to generate distribution-ready XCFrameworks from the defined targets [mediapipe/tasks/ios/BUILD:20]().

- Objective-C libraries (`objc_library`) are defined for crucial components such as `MPPImage`, `MPPMask`, and task runners. These libraries include strict compiler options enabling C++20 and Objective-C++ mode [mediapipe/tasks/ios/vision/core/BUILD:23-117]().

- OpenCV dependencies are conditionally included based on the target platform and CPU architecture — this supports arm64 device builds and x86_64 or Arm64 simulators [mediapipe/tasks/ios/BUILD:44-93]().

### Build Script

The shell script `build_ios_framework.sh` automates building of iOS frameworks. It supports these configurations:

| Parameter | Description |
| --------- | ----------- |
| `FRAMEWORK_NAME` | The target iOS framework name (e.g., MediaPipeTasksVision, MediaPipeTasksAudio, MediaPipeTasksCommon) [mediapipe/tasks/ios/build_ios_framework.sh:18-21]() |
| `MPP_BUILD_VERSION` | Version string for the framework (default: `0.0.1-dev`) [mediapipe/tasks/ios/build_ios_framework.sh:35]() |
| `ARCHIVE_FRAMEWORK` | Whether to archive the output framework as a zip file (default: true) [mediapipe/tasks/ios/build_ios_framework.sh:37]() |

The script enforces `--apple_generate_dsym=false` to reduce debug symbol bloat, and builds simulator and device variants combined into a fat simulator library for distribution [mediapipe/tasks/ios/build_ios_framework.sh:102-111]().

Sources: [mediapipe/tasks/ios/build_ios_framework.sh:1-145](), [mediapipe/tasks/ios/BUILD:1-150]()

---

## Vision and Audio Data Handling

### Vision: `MPPImage` and Related Utilities

The `MPPImage` class serves as a wrapper to unify Apple's native image types (`UIImage`, `CGImage`, `CVPixelBuffer`) into a MediaPipe-compatible C++ `ImageFrame` abstraction.

```mermaid
graph LR
    subgraph "iOS_Native_Image_Sources"
        UIImage["UIImage"]
        CVPixelBuffer["CVPixelBuffer"]
        CGImage["CGImage"]
    end

    subgraph "MPPImage+Utils_(Conversion_Logic)"
        VImageBuffer["vImage_Buffer"]
        ChannelPermute["vImagePermuteChannels_ARGB8888<br>(BGRA_to_RGBA)"]
        AlphaUnpremultiply["vImageUnpremultiplyData_RGBA8888"]
    end

    subgraph "C++_Entity_Space"
        ImageFrame["mediapipe::ImageFrame"]
        ImageCpp["mediapipe::Image"]
    end

    UIImage --> VImageBuffer
    CVPixelBuffer --> VImageBuffer
    CGImage --> VImageBuffer
    
    VImageBuffer --> AlphaUnpremultiply
    AlphaUnpremultiply --> ChannelPermute
    ChannelPermute --> ImageFrame
    ImageFrame --> ImageCpp
```

This pipeline ensures:

- Conversion from BGRA (common in iOS CVPixelBuffer) to RGBA which MediaPipe requires.
- Unpremultiplying alpha channels so the pixel data is linear and unassociated with alpha.
- Allocating and managing buffer memory carefully.
- Using Accelerate Framework's vImage for performant pixel conversions [mediapipe/tasks/ios/vision/core/utils/sources/MPPImage+Utils.mm:120-160]().

The `MPPMask` class complements this by storing segmentation masks in UInt8 or Float32 buffers, lazily converting between these types when needed to balance precision and memory usage [mediapipe/tasks/ios/vision/core/sources/MPPMask.mm:73-117]().

Sources: [mediapipe/tasks/ios/vision/core/utils/sources/MPPImage+Utils.mm:120-165](), [mediapipe/tasks/ios/vision/core/sources/MPPMask.h:47-70]()

### Audio: `MPPAudioData` and `MPPAudioRecord`

Audio tasks internally manage raw audio buffers and recording sessions:

- `MPPAudioData` acts as a container of audio buffers, supporting both time series and spectrogram-like formats.

- `MPPAudioRecord` encapsulates audio input from the iOS microphone using AVAudioEngine, providing MCU-buffered audio for inference [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h:20-40]().

- Circular buffers (`MPPFloatRingBuffer`) support scenarios requiring smooth streaming or overlapping audio frames [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h:20-35]().

Sources: [mediapipe/tasks/ios/audio/core/BUILD:24-95](), [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h:20-45]()

---

## Task Execution Flow

The iOS task runners manage the input/output data flow based on the task domain and running mode.

### Vision Task Execution (via MPPVisionTaskRunner)

- **Initialization** occurs with `initWithTaskInfo:runningMode:roiAllowed:packetsCallback:imageInputStreamName:normRectInputStreamName:error:` which verifies parameters such as running mode and callbacks. It also stores stream names for images and optional normalized rectangles (ROIs) [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:56-118]().

- **Packet Creation**: Input images (`MPPImage`) and ROIs are converted to MediaPipe C++ `Packet`s using `MPPVisionPacketCreator`. This includes handling orientation transformations into normalized rectangles [mediapipe/tasks/ios/vision/core/sources/MPPVisionPacketCreator.mm:40-86]().

- **Processing**:
  
  - *Synchronous Mode (Image/Video)*: Uses blocking calls such as `processImage:error:` which internally call `MPPTaskRunner`'s `processPacketMap:error:` to synchronously invoke the C++ `TaskRunner`'s `Process()` method [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:200-210](), [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:99-105]().
  
  - *Asynchronous Mode (LiveStream)*: Uses `sendLiveStreamImage:timestampInMilliseconds:error:` which sends packets asynchronously to the C++ `TaskRunner` using its `Send()` method for non-blocking live inference [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:250-265]().

- **Region of Interest (ROI)** processing supports normalized cropping. If ROI is specified, it is converted to `NormalizedRect` and injected into the graph input stream if supported. Tasks that do not support ROI reject calls with non-zero ROI [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:120-180]().

---

# Summary Diagram: iOS Task Runners & Data Flow

```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        VisionTask["Vision Task (MPPVisionTaskRunner)"]
        AudioTask["Audio Task (MPPAudioTaskRunner)"]
        TextTask["Text Task (MPPTaskRunner)"]
    end

    subgraph "iOS_Core_Layer"
        MPPTaskRunnerBase["MPPTaskRunner"]
        VisionRunner["MPPVisionTaskRunner"]
        AudioRunner["MPPAudioTaskRunner"]
        TaskInfo["MPPTaskInfo"]
    end

    subgraph "C++_Task_Layer"
        CPPTaskRunner["mediapipe::tasks::core::TaskRunner (C++)"]
        GraphConfig["mediapipe::CalculatorGraphConfig"]
    end

    VisionTask --> VisionRunner
    AudioTask --> AudioRunner
    TextTask --> MPPTaskRunnerBase

    VisionRunner --> MPPTaskRunnerBase
    AudioRunner --> MPPTaskRunnerBase
    MPPTaskRunnerBase --> TaskInfo
    MPPTaskRunnerBase --> CPPTaskRunner
    TaskInfo --> GraphConfig
    CPPTaskRunner --> GraphConfig
```

---

# CocoaPods Packaging and Framework Distribution

MediaPipe's iOS tasks are packaged into CocoaPods libraries for ease of integration within Xcode projects. The framework packaging:

- Produces zipped XCFramework bundles ensuring multi-architecture support (device and simulator) [mediapipe/tasks/ios/build_ios_framework.sh:147-192]().
  
- For the common task library (`MediaPipeTasksCommon`), pre-built graph libraries are included and force-linked to prevent stripping [mediapipe/tasks/ios/BUILD:94-111]().

- The build scripts and Bazel rule macros provide clear paths to customize and extend builds for new task subdomains or optimized artifact sizes.

---

# Conclusion

The MediaPipe iOS integration is a layered architecture linking native iOS types and frameworks with MediaPipe's C++ task engine via Objective-C++ wrappers and task runners. Its modular design provides clear separation of concerns for vision, audio, text, and GenAI tasks, while its Bazel-powered build system and CocoaPods packaging enable robust and flexible deployment on Apple platforms.

---

### Sources
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h:30-39]()
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:50-115]()
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.h:31-40]()
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:56-118]()
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.h:59-65]()
- [mediapipe/tasks/ios/vision/core/utils/sources/MPPImage+Utils.mm:120-165]()
- [mediapipe/tasks/ios/vision/core/sources/MPPMask.mm:73-117]()
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h:30-40]()
- [mediapipe/tasks/ios/audio/core/BUILD:24-95]()
- [mediapipe/tasks/ios/build_ios_framework.sh:1-145]()
- [mediapipe/tasks/ios/BUILD:44-111]()
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionPacketCreator.mm:40-86]()
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:120-180]()
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:200-210]()
- [mediapipe/tasks/ios/vision/core/sources/MPPVisionTaskRunner.mm:250-265]()

---

# Page: Web Integration

# Web Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/tasks/ios/MediaPipeTasksAudio.podspec.template](mediapipe/tasks/ios/MediaPipeTasksAudio.podspec.template)
- [mediapipe/tasks/ios/MediaPipeTasksCommon.podspec.template](mediapipe/tasks/ios/MediaPipeTasksCommon.podspec.template)
- [mediapipe/tasks/ios/MediaPipeTasksText.podspec.template](mediapipe/tasks/ios/MediaPipeTasksText.podspec.template)
- [mediapipe/tasks/ios/MediaPipeTasksVision.podspec.template](mediapipe/tasks/ios/MediaPipeTasksVision.podspec.template)
- [mediapipe/tasks/web/BUILD](mediapipe/tasks/web/BUILD)
- [mediapipe/tasks/web/audio/BUILD](mediapipe/tasks/web/audio/BUILD)
- [mediapipe/tasks/web/audio/README.md](mediapipe/tasks/web/audio/README.md)
- [mediapipe/tasks/web/audio/audio_classifier/audio_classifier.ts](mediapipe/tasks/web/audio/audio_classifier/audio_classifier.ts)
- [mediapipe/tasks/web/audio/index.ts](mediapipe/tasks/web/audio/index.ts)
- [mediapipe/tasks/web/core/BUILD](mediapipe/tasks/web/core/BUILD)
- [mediapipe/tasks/web/core/fileset_resolver.ts.template](mediapipe/tasks/web/core/fileset_resolver.ts.template)
- [mediapipe/tasks/web/core/task_runner.ts](mediapipe/tasks/web/core/task_runner.ts)
- [mediapipe/tasks/web/core/task_runner_test.ts](mediapipe/tasks/web/core/task_runner_test.ts)
- [mediapipe/tasks/web/genai/BUILD](mediapipe/tasks/web/genai/BUILD)
- [mediapipe/tasks/web/genai/README.md](mediapipe/tasks/web/genai/README.md)
- [mediapipe/tasks/web/package.json](mediapipe/tasks/web/package.json)
- [mediapipe/tasks/web/text/BUILD](mediapipe/tasks/web/text/BUILD)
- [mediapipe/tasks/web/text/README.md](mediapipe/tasks/web/text/README.md)
- [mediapipe/tasks/web/text/index.ts](mediapipe/tasks/web/text/index.ts)
- [mediapipe/tasks/web/text/text_classifier/text_classifier.ts](mediapipe/tasks/web/text/text_classifier/text_classifier.ts)
- [mediapipe/tasks/web/text/text_embedder/text_embedder.ts](mediapipe/tasks/web/text/text_embedder/text_embedder.ts)
- [mediapipe/tasks/web/text/types.ts](mediapipe/tasks/web/text/types.ts)
- [mediapipe/tasks/web/vision/BUILD](mediapipe/tasks/web/vision/BUILD)
- [mediapipe/tasks/web/vision/README.md](mediapipe/tasks/web/vision/README.md)
- [mediapipe/tasks/web/vision/core/BUILD](mediapipe/tasks/web/vision/core/BUILD)
- [mediapipe/tasks/web/vision/core/drawing_utils.test.ts](mediapipe/tasks/web/vision/core/drawing_utils.test.ts)
- [mediapipe/tasks/web/vision/core/drawing_utils.ts](mediapipe/tasks/web/vision/core/drawing_utils.ts)
- [mediapipe/tasks/web/vision/core/drawing_utils_category_mask.ts](mediapipe/tasks/web/vision/core/drawing_utils_category_mask.ts)
- [mediapipe/tasks/web/vision/core/drawing_utils_confidence_mask.ts](mediapipe/tasks/web/vision/core/drawing_utils_confidence_mask.ts)
- [mediapipe/tasks/web/vision/core/image.test.ts](mediapipe/tasks/web/vision/core/image.test.ts)
- [mediapipe/tasks/web/vision/core/image.ts](mediapipe/tasks/web/vision/core/image.ts)
- [mediapipe/tasks/web/vision/core/image_shader_context.ts](mediapipe/tasks/web/vision/core/image_shader_context.ts)
- [mediapipe/tasks/web/vision/core/mask.test.ts](mediapipe/tasks/web/vision/core/mask.test.ts)
- [mediapipe/tasks/web/vision/core/mask.ts](mediapipe/tasks/web/vision/core/mask.ts)
- [mediapipe/tasks/web/vision/core/vision_task_runner.ts](mediapipe/tasks/web/vision/core/vision_task_runner.ts)
- [mediapipe/tasks/web/vision/gesture_recognizer/gesture_recognizer.ts](mediapipe/tasks/web/vision/gesture_recognizer/gesture_recognizer.ts)
- [mediapipe/tasks/web/vision/hand_landmarker/hand_landmarker.ts](mediapipe/tasks/web/vision/hand_landmarker/hand_landmarker.ts)
- [mediapipe/tasks/web/vision/image_classifier/image_classifier.ts](mediapipe/tasks/web/vision/image_classifier/image_classifier.ts)
- [mediapipe/tasks/web/vision/image_embedder/image_embedder.ts](mediapipe/tasks/web/vision/image_embedder/image_embedder.ts)
- [mediapipe/tasks/web/vision/index.ts](mediapipe/tasks/web/vision/index.ts)
- [mediapipe/tasks/web/vision/object_detector/object_detector.ts](mediapipe/tasks/web/vision/object_detector/object_detector.ts)
- [mediapipe/tasks/web/vision/types.ts](mediapipe/tasks/web/vision/types.ts)
- [third_party/wasm_files.bzl](third_party/wasm_files.bzl)

</details>



## Purpose and Scope

This page details how MediaPipe operates in web browsers via WebAssembly (WASM) and WebGPU. It explains the integration architecture bridging JavaScript task wrappers to the C++ core execution engine, focusing on `GraphRunner`, `TaskRunner`, `FilesetResolver`, SIMD feature detection, asset loading, and the Bazel-driven NPM packaging pipeline.

Sources: [`mediapipe/tasks/web/core/task_runner.ts:63-94`(), [`mediapipe/tasks/web/vision/core/vision_task_runner.ts:63-97`(), [`mediapipe/tasks/web/core/fileset_resolver.ts.template`]()].

---

## Architecture Overview

MediaPipe's web integration leverages a layered architecture that translates high-level TypeScript task definitions into lower-level WebAssembly module calls executing CalculatorGraphs.

```mermaid
flowchart TD
    subgraph Natural Language Space
        TaskAPIs["Task APIs (e.g. GestureRecognizer)"]
        TaskRunnerLayer["Task Runner Layer"]
        ExecutionEngine["WebAssembly Execution Engine"]
        HardwareAccel["Hardware Acceleration (WebGPU / SIMD)"]
    end

    subgraph Code Entity Space
        GestureRecognizer["mediapipe/tasks/web/vision/gesture_recognizer/gesture_recognizer.ts"]
        TaskRunner["mediapipe/tasks/web/core/task_runner.ts"]
        VisionTaskRunner["mediapipe/tasks/web/vision/core/vision_task_runner.ts"]
        GraphRunner["mediapipe/web/graph_runner/graph_runner.ts"]
        WasmModule["WasmModule"]
        CalculatorGraph["CalculatorGraph"]
    end

    TaskAPIs --> GestureRecognizer
    TaskRunnerLayer --> TaskRunner
    TaskRunnerLayer --> VisionTaskRunner
    ExecutionEngine --> GraphRunner
    ExecutionEngine --> WasmModule
    ExecutionEngine --> CalculatorGraph

    GestureRecognizer --> VisionTaskRunner
    VisionTaskRunner --> TaskRunner
    TaskRunner --> GraphRunner
    GraphRunner --> WasmModule
    WasmModule --> CalculatorGraph
```

The system comprises:
1. **Task APIs & Runners**: High-level classes like `GestureRecognizer` [`mediapipe/tasks/web/vision/gesture_recognizer/gesture_recognizer.ts:83-122`()] and `VisionTaskRunner` [`mediapipe/tasks/web/vision/core/vision_task_runner.ts:63-97`()] handle image parsing, running mode configuration (image vs video), and coordinate conversions.
2. **GraphRunner**: The core JavaScript-side manager (`GraphRunner`) that communicates with the compiled C++ graph, handles inputs, streams, and rendering contexts [`mediapipe/web/graph_runner/graph_runner.ts:81-168`()].
3. **WebAssembly Bridge**: Emscripten-generated bindings expose the C++ `CalculatorGraph` and asset file systems to the web runtime [`mediapipe/tasks/web/core/task_runner.ts:182-209`()].

Sources: [`mediapipe/tasks/web/vision/gesture_recognizer/gesture_recognizer.ts:83-122`(), [`mediapipe/tasks/web/vision/core/vision_task_runner.ts:63-97`(), [`mediapipe/web/graph_runner/graph_runner.ts:81-168`(), [`mediapipe/tasks/web/core/task_runner.ts:182-209`()].

---

## GraphRunner and TaskRunner

The `GraphRunner` class provides the primary interface between JavaScript code and the WebAssembly environment, while `TaskRunner` and `VisionTaskRunner` encapsulate specific task pipelines.

### Core Implementation

- `GraphRunner` manages the `WasmModule` instance, configures input/output streams, and hooks error listeners [`mediapipe/web/graph_runner/graph_runner.ts:81-125`()].
- `setGraph()` loads binary or text-encoded graph configurations into the WebAssembly runtime [`mediapipe/web/graph_runner/graph_runner.ts:139-165`()].
- `createTaskRunner()` instantiates task runners by resolving appropriate file paths via `FileLocator` and invoking `createMediaPipeLib()` [`mediapipe/tasks/web/core/task_runner.ts:63-94`()].

```mermaid
flowchart TD
    subgraph Natural Language Space
        Initialization["Task Initialization"]
        GraphConfig["Graph Configuration"]
        WasmExecution["WASM Execution Bridge"]
    end

    subgraph Code Entity Space
        createTaskRunner["createTaskRunner() (mediapipe/tasks/web/core/TaskRunner)"]
        createMediaPipeLib["createMediaPipeLib() (mediapipe/web/graph_runner/GraphRunner)"]
        setGraph["setGraph() (mediapipe/web/graph_runner/GraphRunner)"]
        GraphRunner["GraphRunner class"]
    end

    Initialization --> createTaskRunner
    createTaskRunner --> createMediaPipeLib
    GraphConfig --> setGraph
    setGraph --> GraphRunner
    createMediaPipeLib --> WasmExecution
```

Sources: [`mediapipe/web/graph_runner/graph_runner.ts:81-165`(), [`mediapipe/tasks/web/core/task_runner.ts:63-94`()].

---

## FilesetResolver and SIMD Detection

The `FilesetResolver` dynamically selects between SIMD-enabled and non-SIMD WebAssembly binaries depending on browser capabilities.

### SIMD and Asset Resolution

- `FilesetResolver.isSimdSupported()` checks for M91 SIMD instruction set support using a lightweight WASM bytecode test [`mediapipe/tasks/web/core/fileset_resolver.ts.template:29-53`()].
- Helper methods like `forVisionTasks()`, `forTextTasks()`, and `forGenAiTasks()` construct appropriate `WasmFileset` objects containing paths to `.wasm` binaries and loader scripts [`mediapipe/tasks/web/core/fileset_resolver.ts.template:107-188`()].
- The resulting fileset feeds into `createTaskRunner()`, where `FileLocator` maps resource requests to network URLs [`mediapipe/tasks/web/core/task_runner.ts:69-82`()].

Sources: [`mediapipe/tasks/web/core/fileset_resolver.ts.template:29-188`(), [`mediapipe/tasks/web/core/task_runner.ts:69-82`()].

---

## Image and Mask Handling

Web vision pipelines must handle multi-backend memory efficiently, shuttling data between CPU-side `ImageData`, GPU textures (`WebGLTexture`), and accelerated bitmaps (`ImageBitmap`).

### MPImage

- `MPImage` wraps multiple underlying container types (`MPImageContainer`), allowing developers to query or convert formats using `getAsImageData()`, `getAsImageBitmap()`, and `getAsWebGLTexture()` [`mediapipe/tasks/web/vision/core/image.ts:55-151`()].
- Memory management requires explicit invocation of `.close()` to release GPU textures and prevent resource leaks [`mediapipe/tasks/web/vision/core/image.ts:55-85`()].

### MPMask

- `MPMask` provides corresponding abstractions for segmentation masks, supporting confidence maps (`Float32Array`) and category masks (`Uint8Array`) [`mediapipe/tasks/web/vision/core/mask.ts:23-185`()].

Sources: [`mediapipe/tasks/web/vision/core/image.ts:55-151`(), [`mediapipe/tasks/web/vision/core/mask.ts:23-185`()].

---

## NPM Packaging Pipeline

MediaPipe uses Bazel build rules to bundle TypeScript libraries, Rollup bundles, and WASM binaries into standard NPM packages.

### Build Rules

- `ts_library` compiles TypeScript sources into JS declarations and modules [`mediapipe/tasks/web/vision/BUILD:40-45`()].
- `rollup_bundle` generates ESM (`.mjs`), CommonJS (`.cjs`), and IIFE bundles [`mediapipe/tasks/web/vision/BUILD:54-104`()].
- `pkg_npm` bundles compiled artifacts, type definitions, and WASM binaries (SIMD, non-SIMD, and ES module variants) into distribution-ready package structures [`mediapipe/tasks/web/vision/BUILD:132-150`()].

Sources: [`mediapipe/tasks/web/vision/BUILD:40-150`(), [`mediapipe/tasks/web/package.json:1-29`()].

---

# Bibliography of Main Source Files

- [`mediapipe/tasks/web/core/task_runner.ts:63-94`]()
- [`mediapipe/tasks/web/vision/core/vision_task_runner.ts:63-97`]()
- [`mediapipe/web/graph_runner/graph_runner.ts:81-168`]()
- [`mediapipe/tasks/web/core/fileset_resolver.ts.template:29-188`]()
- [`mediapipe/tasks/web/vision/core/image.ts:55-151`]()
- [`mediapipe/tasks/web/vision/core/mask.ts:23-185`]()
- [`mediapipe/tasks/web/vision/BUILD:40-150`]()
- [`mediapipe/tasks/web/package.json:1-29`]()

---

# Page: Python Integration

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/BUILD](docs/BUILD)
- [docs/build_java_api_docs.py](docs/build_java_api_docs.py)
- [docs/build_py_api_docs.py](docs/build_py_api_docs.py)
- [mediapipe/calculators/core/default_side_packet_calculator.cc](mediapipe/calculators/core/default_side_packet_calculator.cc)
- [mediapipe/calculators/core/default_side_packet_calculator_test.cc](mediapipe/calculators/core/default_side_packet_calculator_test.cc)
- [mediapipe/calculators/image/image_properties_calculator.cc](mediapipe/calculators/image/image_properties_calculator.cc)
- [mediapipe/framework/formats/image_format.proto](mediapipe/framework/formats/image_format.proto)
- [mediapipe/framework/formats/image_frame.cc](mediapipe/framework/formats/image_frame.cc)
- [mediapipe/framework/formats/image_frame_opencv.cc](mediapipe/framework/formats/image_frame_opencv.cc)
- [mediapipe/framework/formats/image_frame_opencv_test.cc](mediapipe/framework/formats/image_frame_opencv_test.cc)
- [mediapipe/framework/formats/image_opencv.cc](mediapipe/framework/formats/image_opencv.cc)
- [mediapipe/python/__init__.py](mediapipe/python/__init__.py)
- [mediapipe/python/calculator_graph_test.py](mediapipe/python/calculator_graph_test.py)
- [mediapipe/python/framework_bindings.cc](mediapipe/python/framework_bindings.cc)
- [mediapipe/python/packet_creator.py](mediapipe/python/packet_creator.py)
- [mediapipe/python/packet_getter.py](mediapipe/python/packet_getter.py)
- [mediapipe/python/packet_test.py](mediapipe/python/packet_test.py)
- [mediapipe/python/pybind/BUILD](mediapipe/python/pybind/BUILD)
- [mediapipe/python/pybind/image.cc](mediapipe/python/pybind/image.cc)
- [mediapipe/python/pybind/image_frame.cc](mediapipe/python/pybind/image_frame.cc)
- [mediapipe/python/pybind/model_ckpt_util.cc](mediapipe/python/pybind/model_ckpt_util.cc)
- [mediapipe/python/pybind/model_ckpt_util.h](mediapipe/python/pybind/model_ckpt_util.h)
- [mediapipe/python/pybind/packet.cc](mediapipe/python/pybind/packet.cc)
- [mediapipe/python/pybind/packet_creator.cc](mediapipe/python/pybind/packet_creator.cc)
- [mediapipe/python/pybind/packet_getter.cc](mediapipe/python/pybind/packet_getter.cc)
- [mediapipe/python/pybind/timestamp.cc](mediapipe/python/pybind/timestamp.cc)
- [mediapipe/python/solution_base.py](mediapipe/python/solution_base.py)
- [mediapipe/python/solution_base_test.py](mediapipe/python/solution_base_test.py)
- [mediapipe/python/solutions/drawing_utils.py](mediapipe/python/solutions/drawing_utils.py)
- [mediapipe/python/solutions/drawing_utils_test.py](mediapipe/python/solutions/drawing_utils_test.py)
- [mediapipe/python/solutions/holistic.py](mediapipe/python/solutions/holistic.py)
- [mediapipe/python/solutions/objectron.py](mediapipe/python/solutions/objectron.py)
- [mediapipe/python/solutions/pose.py](mediapipe/python/solutions/pose.py)
- [mediapipe/python/solutions/pose_test.py](mediapipe/python/solutions/pose_test.py)
- [mediapipe/tasks/c/core/base_options.h](mediapipe/tasks/c/core/base_options.h)
- [mediapipe/tasks/c/core/base_options_converter.cc](mediapipe/tasks/c/core/base_options_converter.cc)
- [mediapipe/tasks/c/core/base_options_converter.h](mediapipe/tasks/c/core/base_options_converter.h)
- [mediapipe/tasks/c/core/base_options_converter_test.cc](mediapipe/tasks/c/core/base_options_converter_test.cc)
- [mediapipe/tasks/cc/core/host_environment.cc](mediapipe/tasks/cc/core/host_environment.cc)
- [mediapipe/tasks/cc/core/host_environment.h](mediapipe/tasks/cc/core/host_environment.h)
- [mediapipe/tasks/cc/vision/face_geometry/proto/BUILD](mediapipe/tasks/cc/vision/face_geometry/proto/BUILD)
- [mediapipe/tasks/python/core/base_options.py](mediapipe/tasks/python/core/base_options.py)
- [mediapipe/tasks/python/core/base_options_c.py](mediapipe/tasks/python/core/base_options_c.py)
- [mediapipe/tasks/python/test/core/base_options_test.py](mediapipe/tasks/python/test/core/base_options_test.py)
- [mediapipe/tasks/python/vision/__init__.py](mediapipe/tasks/python/vision/__init__.py)
- [mediapipe/tasks/python/vision/drawing_styles.py](mediapipe/tasks/python/vision/drawing_styles.py)
- [mediapipe/tasks/python/vision/drawing_utils.py](mediapipe/tasks/python/vision/drawing_utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



The purpose of this page is to document the MediaPipe Python API architecture, including pybind11 framework bindings, the ctypes-based C-Python bridge, `BaseOptions` configuration translation, and package distribution via `setup.py`.

---

## 1. Architecture Overview

MediaPipe's Python integration combines native C++ performance with Python usability through a multi-layered design. The bottom layer comprises direct C++ bindings via pybind11 (`_framework_bindings`), a middle C API bridge using `ctypes` managed by a `SerialDispatcher`, and a high-level task/solution API layer exposing Pythonic abstractions.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        CCore["mediapipe::CalculatorGraph"]
        CImage["mediapipe::Image"]
        CBridge["mediapipe/tasks/python/core/mediapipe_c_bindings.py"]
        Dispatcher["mediapipe/tasks/python/core/serial_dispatcher.py"]
        BaseOptsPy["mediapipe.tasks.python.core.base_options.BaseOptions"]
        BaseOptsC["mediapipe::tasks::c::core::MpBaseOptions"]
        Setup["setup.py"]
    end

    Setup --> CCore
    CCore --> CImage
    CBridge --> Dispatcher
    BaseOptsPy --> BaseOptsC
    Dispatcher --> BaseOptsC

    subgraph LogicalSpace ["Architecture Layers"]
        L1["Framework Bindings Layer (_framework_bindings)"]
        L2["C-Python Bridge Layer (ctypes & SerialDispatcher)"]
        L3["Tasks & Solutions API Layer"]
    end

    CCore --> L1
    CBridge --> L2
    BaseOptsPy --> L3
```
*Diagram: Bridging architectural layers to code entities in `setup.py`, `_framework_bindings`, and task bridge modules.*

Sources:  
- [setup.py:1-428]()  
- [mediapipe/python/BUILD:21-63]()  
- [mediapipe/tasks/python/core/base_options.py:59-128]()  

---

## 2. Framework Bindings (pybind11)

The `_framework_bindings` target exposes core C++ classes to Python. This includes graph management (`calculator_graph`), image containers (`image`), and data packet creation/extraction (`packet_creator`).

### Key Pybind11 Modules

| Module / Component | Role | Code Reference |
|-------------------|------|----------------|
| `calculator_graph` | Wraps `mediapipe::CalculatorGraph` for graph initialization and execution. | [mediapipe/python/pybind/BUILD:21-40]() |
| `image` | Exposes `mediapipe::Image`, bridging `ImageFrame` to NumPy arrays (`numpy_view()`). | [mediapipe/python/pybind/image.cc:30-172]() |
| `packet_creator` | Instantiates MediaPipe `Packet` objects from Python primitives and NumPy arrays. | [mediapipe/python/pybind/packet_creator.cc:90-212]() |

### Image Interoperability

The `mediapipe::python::Image` class manages pixel buffers internally via `std::shared_ptr<ImageFrame>` [mediapipe/python/pybind/image.cc:98-99](). When calling `numpy_view()`, if the buffer is contiguous, it generates a NumPy array view on demand; otherwise, it accesses a cached contiguous attribute [mediapipe/python/pybind/image.cc:151-155]().

```mermaid
graph LR
    subgraph CodeSpace ["Code Entity Space"]
        PyArray["py::array_t (NumPy)"]
        CreateIF["mediapipe::python::CreateImageFrame"]
        ImageClass["mediapipe::Image"]
        NumpyView["Image::numpy_view()"]
    end

    PyArray --> CreateIF
    CreateIF --> ImageClass
    ImageClass --> NumpyView
```
*Diagram: Data flow from NumPy arrays to `mediapipe::Image` and back via `numpy_view()`.*

Sources:  
- [mediapipe/python/pybind/BUILD:21-63]()  
- [mediapipe/python/pybind/image.cc:30-172]()  
- [mediapipe/python/pybind/packet_creator.cc:42-83]()  

---

## 3. C-Python Bridge and BaseOptions

To maintain binary stability across platforms, MediaPipe Tasks utilize a C API bridge loaded via `ctypes`. The Python `BaseOptions` dataclass maps user configurations to the underlying `MpBaseOptions` C struct [mediapipe/tasks/python/core/base_options.py:58-111]().

### Conversion Architecture

The conversion pipeline translates Python high-level options into C structures, which are then processed by C++ converters.

```mermaid
graph TD
    subgraph CodeSpace ["Code Entity Space"]
        BO["mediapipe.tasks.python.core.base_options.BaseOptions"]
        CStruct["mediapipe::tasks::python::core::base_options_c.MpBaseOptionsC"]
        CppConv["mediapipe::tasks::c::core::CppConvertToBaseOptions"]
        CppBase["mediapipe::tasks::core::BaseOptions"]
    end

    BO -->|"to_ctypes()"| CStruct
    CStruct -->|"C FFI Boundary"| CppConv
    CppConv -->|"Populates"| CppBase
```
*Diagram: Translation flow from Python `BaseOptions` to C++ `BaseOptions` via `MpBaseOptionsC` and `CppConvertToBaseOptions`.*

Sources:  
- [mediapipe/tasks/python/core/base_options.py:58-111]()  
- [mediapipe/tasks/c/core/base_options.h:52-85]()  
- [mediapipe/tasks/c/core/base_options_converter.cc:81-103]()  

---

## 4. Packaging and Setup

The Python package layout and build process are controlled by `setup.py` and `requirements.txt`. `setup.py` inspects the environment for Bazel, configures compilation flags (such as GPU support via `MP_DISABLE_GPU`), and generates necessary package initialization files [setup.py:34-113]().

### Runtime Dependencies

The package relies on the core dependencies defined in `requirements.txt`:

| Dependency | Purpose |
|------------|---------|
| `absl-py` | Abseil Python logging and flags |
| `numpy` | Array operations and tensor/image buffer handling |
| `opencv-contrib-python` | Image processing utilities |
| `flatbuffers` | TFLite model metadata parsing |
| `certifi` | Root SSL certificates for asset fetching |

Sources:  
- [setup.py:1-194]()  
- [requirements.txt:1-7]()

---

# Page: MediaPipe Tasks

# MediaPipe Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/tasks/cc/audio/core/audio_task_api_factory.h](mediapipe/tasks/cc/audio/core/audio_task_api_factory.h)
- [mediapipe/tasks/cc/audio/core/running_mode.h](mediapipe/tasks/cc/audio/core/running_mode.h)
- [mediapipe/tasks/cc/components/processors/image_preprocessing_graph_test.cc](mediapipe/tasks/cc/components/processors/image_preprocessing_graph_test.cc)
- [mediapipe/tasks/cc/core/BUILD](mediapipe/tasks/cc/core/BUILD)
- [mediapipe/tasks/cc/core/base_options.cc](mediapipe/tasks/cc/core/base_options.cc)
- [mediapipe/tasks/cc/core/base_options.h](mediapipe/tasks/cc/core/base_options.h)
- [mediapipe/tasks/cc/core/base_options_test.cc](mediapipe/tasks/cc/core/base_options_test.cc)
- [mediapipe/tasks/cc/core/model_asset_bundle_resources.cc](mediapipe/tasks/cc/core/model_asset_bundle_resources.cc)
- [mediapipe/tasks/cc/core/model_asset_bundle_resources.h](mediapipe/tasks/cc/core/model_asset_bundle_resources.h)
- [mediapipe/tasks/cc/core/model_asset_bundle_resources_test.cc](mediapipe/tasks/cc/core/model_asset_bundle_resources_test.cc)
- [mediapipe/tasks/cc/core/model_resources_test.cc](mediapipe/tasks/cc/core/model_resources_test.cc)
- [mediapipe/tasks/cc/core/proto/acceleration.proto](mediapipe/tasks/cc/core/proto/acceleration.proto)
- [mediapipe/tasks/cc/core/task_api_factory.h](mediapipe/tasks/cc/core/task_api_factory.h)
- [mediapipe/tasks/cc/core/task_runner.cc](mediapipe/tasks/cc/core/task_runner.cc)
- [mediapipe/tasks/cc/core/task_runner.h](mediapipe/tasks/cc/core/task_runner.h)
- [mediapipe/tasks/cc/core/task_runner_test.cc](mediapipe/tasks/cc/core/task_runner_test.cc)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BaseOptions.java](mediapipe/tasks/java/com/google/mediapipe/tasks/core/BaseOptions.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BaseOptionsUtils.java](mediapipe/tasks/java/com/google/mediapipe/tasks/core/BaseOptionsUtils.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/Delegate.java](mediapipe/tasks/java/com/google/mediapipe/tasks/core/Delegate.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/TaskOptions.java](mediapipe/tasks/java/com/google/mediapipe/tasks/core/TaskOptions.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/core/BaseOptionsTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/core/BaseOptionsTest.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/core/BaseOptionsUtilsTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/core/BaseOptionsUtilsTest.java)
- [mediapipe/tasks/testdata/core/BUILD](mediapipe/tasks/testdata/core/BUILD)

</details>



MediaPipe Tasks is a high-level API library that provides easy-to-use, cross-platform interfaces for running machine learning inference across multiple domains, including vision, audio, text, generative AI, and retrieval tasks. It abstracts much of the complexity in the underlying MediaPipe framework, enabling developers to integrate ML solutions efficiently across Android, iOS, Web, and Python platforms.

This page provides a high-level overview of the MediaPipe Tasks architecture and its major domains of functionality. For implementation details, refer to the domain-specific child pages: [Vision Tasks](#5.1), [GenAI Tasks](#5.2), [Text Tasks](#5.3), [Audio Tasks](#5.4), [Model Maker and Metadata Tools](#5.5), and [Retrieval Tasks and Universal Embedder](#5.6).

For background on the foundational components powering these tasks, see [Core Framework](#2).

---

## Overview

MediaPipe Tasks supplies domain-specific machine learning solutions as simple APIs. These are designed to make it straightforward to incorporate ML capabilities like classification, detection, embedding, and inference without deep expertise in the underlying framework.

Central to the Tasks architecture is the `TaskApiFactory` which instantiates task-specific APIs by validating configuration graphs and creating a shared `TaskRunner` that manages the MediaPipe calculator graph and communication flow [mediapipe/tasks/cc/core/task_api_factory.h:52-81]().

```mermaid
flowchart TD
    subgraph "MediaPipe Tasks Domains"
        Vision["Vision Tasks<br/>(Images & Video)"]
        GenAI["GenAI Tasks<br/>(LLM Inference)"]
        Text["Text Tasks<br/>(Natural Language)"]
        Audio["Audio Tasks<br/>(Sound & Speech)"]
        Retrieval["Retrieval Tasks<br/>(Universal Embedder)"]
    end

    subgraph "Platforms"
        Android["Android (Java/Kotlin)"]
        iOS["iOS (Swift/Objective-C)"]
        Web["Web (JavaScript)"]
        Python["Python"]
    end

    subgraph "Core MediaPipe Framework"
        CalculatorGraph["Calculator Graph System"]
        InferenceEngine["ML Inference Engine"]
    end

    Vision --> Android & iOS & Web & Python
    GenAI --> Android & iOS & Web & Python
    Text --> Android & iOS & Web & Python
    Audio --> Android & iOS & Web & Python
    Retrieval --> Android & iOS & Web & Python

    Android & iOS & Web & Python --> CalculatorGraph
    CalculatorGraph --> InferenceEngine
```

Sources:  
- [mediapipe/tasks/cc/core/task_api_factory.h:52-81]()  
- [mediapipe/tasks/cc/core/task_runner.cc:100-129]()  

---

## Architecture

MediaPipe Tasks adopts a layered design to promote platform portability and modularity. The main components include:

- **BaseOptions**: A C++ struct encapsulating model paths, hardware delegates (CPU, GPU, NPU/EdgeTPU), and configuration [mediapipe/tasks/cc/core/base_options.h:36-154](). It provides conversion to/from protobuf for graph construction.  
- **TaskRunner**: The execution engine built on MediaPipe's CalculatorGraph managing input/output handling and graph lifecycle. It supports both synchronous (`Process()`) and asynchronous (`Send()`) processing modes [mediapipe/tasks/cc/core/task_runner.h:95-133]().  
- **TaskApiFactory**: A C++ template class for creating specific subclasses of `BaseTaskApi`, enforcing configuration correctness and creating the `TaskRunner` [mediapipe/tasks/cc/core/task_api_factory.h:47-81]().  

### Bridge Between Natural Language and Code Entities

```mermaid
classDiagram
    class BaseOptions {
        <<C++ Struct>>
        +model_asset_path: string
        +model_asset_buffer: unique_ptr~string~
        +delegate: Delegate
        +op_resolver: unique_ptr~OpResolver~
    }

    class TaskRunnerOptions {
        <<C++ Struct>>
        +config: CalculatorGraphConfig
        +task_name: string
        +packets_callback: PacketsCallback
    }

    class TaskRunner {
        <<C++ Class>>
        +Create(TaskRunnerOptions)
        +Process(PacketMap)
        +Send(PacketMap)
        +Close()
    }

    class TaskApiFactory {
        <<C++ Template Class>>
        +Create<T, Options>(TaskRunnerOptions)
    }

    BaseOptions ..> TaskRunnerOptions : converted to proto
    TaskRunnerOptions --> TaskRunner : configures
    TaskRunner -- manages --> CalculatorGraph
    TaskApiFactory --> TaskRunner : creates & owns
```

Sources:  
- [mediapipe/tasks/cc/core/base_options.h:36-146]()  
- [mediapipe/tasks/cc/core/task_api_factory.h:47-110]()  
- [mediapipe/tasks/cc/core/task_runner.h:62-144]()  
- [mediapipe/tasks/cc/core/task_runner.cc:100-129]()

---

### Running Modes

MediaPipe Tasks support three main running modes, accommodating different data input patterns:

| Running Mode | Description                                              | Processing Mode |
|--------------|----------------------------------------------------------|-----------------|
| **IMAGE**    | Single image processing; synchronous API                 | Blocking        |
| **VIDEO**    | Sequence of video frames in timestamp order; synchronous | Blocking        |
| **LIVE_STREAM** | Real-time streaming input with callback results; asynchronous | Non-blocking    |

The `TaskRunner` distinguishes these modes based on whether a `packets_callback` is provided in the configuration [mediapipe/tasks/cc/core/task_runner.h:95-132]().

---

## MediaPipe Tasks Domains

### Vision Tasks

The Vision Tasks provide high-level APIs for image and video analysis. Supported functions include classification, detection, segmentation, gesture recognition, and landmark detection for face, hand, and pose. 

For details, see the child page [Vision Tasks](#5.1).

---

### GenAI Tasks

MediaPipe's GenAI capabilities offer Large Language Model (LLM) inference compatible with multiple platforms and backends (iOS, Web, and Android), model conversion, and bundling tools.

For details, see the child page [GenAI Tasks](#5.2).

---

### Text Tasks

Text Tasks encompass natural language processing functionalities such as `TextClassifier`, `TextEmbedder`, `LanguageDetector`, and summarizers/proofreaders across C++, Python, C, Java, and iOS APIs.

For details, see the child page [Text Tasks](#5.3).

---

### Audio Tasks

Audio Tasks focus on sound analysis and include audio classification and embedding across Python, C, Java, and iOS, plus audio calculators for spectrograms and time-series framing.

For details, see the child page [Audio Tasks](#5.4).

---

### Model Maker and Metadata Tools

MediaPipe provides the Model Maker library for fine-tuning models and metadata writer tools for embedding schema-compliant metadata into TensorFlow Lite models.

For details, see the child page [Model Maker and Metadata Tools](#5.5).

---

### Retrieval Tasks and Universal Embedder

The newer retrieval task family includes `UniversalEmbedder` and `SemanticRetriever` across C++, Web, Java, and iOS, incorporating vector store utilities and text chunking.

For details, see the child page [Retrieval Tasks and Universal Embedder](#5.6).

---

## Data Flow and API Usage

The diagram below demonstrates the typical flow of data between application code and the MediaPipe Task API components.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "Task API (e.g. TextClassifier)"
    participant Runner as "core::TaskRunner"
    participant Graph as "CalculatorGraph"

    App->>API: invoke Process(input_data)
    API->>Runner: Convert input to PacketMap, call Process()
    Runner->>Graph: Feed input packets
    Graph->>Graph: Run processing calculators
    Graph-->>Runner: Output packets
    Runner->>API: Return processed PacketMap result
    API->>App: Convert packets to result objects
```

Sources:  
- [mediapipe/tasks/cc/core/task_runner.cc:56-75]()  
- [mediapipe/tasks/cc/core/task_runner.h:112-123]()  

---

## Logging and Instrumentation

MediaPipe Tasks include a logging framework to enable performance monitoring and diagnostics.

- `TasksLogger` records key events such as session start/end and invocation durations [mediapipe/tasks/cc/core/logging/tasks_logger.h]().  
- The `TaskRunner` invokes logging callbacks to measure end-to-end latency during graph execution [mediapipe/tasks/cc/core/task_runner.cc:166-171]().  

---

# Summary and Next Steps

MediaPipe Tasks abstracts the deep complexities of MediaPipe graphs and ML inference into easy-to-use domain-specific APIs. 

For detailed descriptions, sample code, and API references, consult the following child pages:
- [Vision Tasks](#5.1)
- [GenAI Tasks](#5.2)
- [Text Tasks](#5.3)
- [Audio Tasks](#5.4)
- [Model Maker and Metadata Tools](#5.5)
- [Retrieval Tasks and Universal Embedder](#5.6)

---

# References to Key Code Entities

| Concept/Component       | C++ File (Lines)                            | Java File (Lines)                               |
|------------------------|--------------------------------------------|------------------------------------------------|
| `TaskApiFactory`        | mediapipe/tasks/cc/core/task_api_factory.h (16-110) | N/A                                            |
| `TaskRunner`            | mediapipe/tasks/cc/core/task_runner.h (95-144) and task_runner.cc (100-129) | tasks/java/com/google/mediapipe/tasks/core/TaskRunner.java |
| `BaseOptions`           | mediapipe/tasks/cc/core/base_options.h (36-173), base_options.cc (105-127) | tasks/java/com/google/mediapipe/tasks/core/BaseOptions.java (24-119) |

Sources:  
- [mediapipe/tasks/cc/core/task_api_factory.h:16-110]()  
- [mediapipe/tasks/cc/core/task_runner.h:95-144]()  
- [mediapipe/tasks/cc/core/task_runner.cc:100-129]()  
- [mediapipe/tasks/cc/core/base_options.h:36-173]()  
- [mediapipe/tasks/cc/core/base_options.cc:105-127]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BaseOptions.java:24-119]()  

---

# MediaPipe Tasks: Summary Diagram Linking Natural Language Domains to Key Code Components

```mermaid
graph LR
    subgraph "Natural Language Space"
        V[Vision Tasks]
        G[GenAI Tasks]
        T[Text Tasks]
        A[Audio Tasks]
        R[Retrieval Tasks]
    end

    subgraph "Core C++ Entities"
        TO[TaskApiFactory]
        TR[TaskRunner]
        BO[BaseOptions]
    end

    subgraph "Platform APIs"
        JavaBO[BaseOptions.java]
    end

    V --> TO
    G --> TO
    T --> TO
    A --> TO
    R --> TO

    TO --> TR
    BO --> TR

    BO --- JavaBO
```

Sources:
- [mediapipe/tasks/cc/core/task_api_factory.h:52-81]()
- [mediapipe/tasks/cc/core/base_options.h:36-55]()
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BaseOptions.java:23-56]()

---

# Page: Vision Tasks

# Vision Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/python/BUILD](mediapipe/python/BUILD)
- [mediapipe/tasks/c/test/BUILD](mediapipe/tasks/c/test/BUILD)
- [mediapipe/tasks/c/test/test_utils.cc](mediapipe/tasks/c/test/test_utils.cc)
- [mediapipe/tasks/c/test/test_utils.h](mediapipe/tasks/c/test/test_utils.h)
- [mediapipe/tasks/c/vision/image_segmenter/BUILD](mediapipe/tasks/c/vision/image_segmenter/BUILD)
- [mediapipe/tasks/c/vision/image_segmenter/image_segmenter.cc](mediapipe/tasks/c/vision/image_segmenter/image_segmenter.cc)
- [mediapipe/tasks/c/vision/image_segmenter/image_segmenter.h](mediapipe/tasks/c/vision/image_segmenter/image_segmenter.h)
- [mediapipe/tasks/c/vision/image_segmenter/image_segmenter_result.h](mediapipe/tasks/c/vision/image_segmenter/image_segmenter_result.h)
- [mediapipe/tasks/c/vision/image_segmenter/image_segmenter_result_converter.cc](mediapipe/tasks/c/vision/image_segmenter/image_segmenter_result_converter.cc)
- [mediapipe/tasks/c/vision/image_segmenter/image_segmenter_result_converter_test.cc](mediapipe/tasks/c/vision/image_segmenter/image_segmenter_result_converter_test.cc)
- [mediapipe/tasks/c/vision/image_segmenter/image_segmenter_test.cc](mediapipe/tasks/c/vision/image_segmenter/image_segmenter_test.cc)
- [mediapipe/tasks/cc/components/containers/BUILD](mediapipe/tasks/cc/components/containers/BUILD)
- [mediapipe/tasks/cc/components/containers/proto/landmarks_detection_result.proto](mediapipe/tasks/cc/components/containers/proto/landmarks_detection_result.proto)
- [mediapipe/tasks/cc/vision/core/BUILD](mediapipe/tasks/cc/vision/core/BUILD)
- [mediapipe/tasks/cc/vision/core/base_vision_task_api.h](mediapipe/tasks/cc/vision/core/base_vision_task_api.h)
- [mediapipe/tasks/cc/vision/core/image_processing_options.h](mediapipe/tasks/cc/vision/core/image_processing_options.h)
- [mediapipe/tasks/cc/vision/core/vision_task_api_factory.h](mediapipe/tasks/cc/vision/core/vision_task_api_factory.h)
- [mediapipe/tasks/cc/vision/face_detector/proto/BUILD](mediapipe/tasks/cc/vision/face_detector/proto/BUILD)
- [mediapipe/tasks/cc/vision/face_landmarker/BUILD](mediapipe/tasks/cc/vision/face_landmarker/BUILD)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarker.h](mediapipe/tasks/cc/vision/face_landmarker/face_landmarker.h)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_graph.cc](mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_graph.cc)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_graph_test.cc](mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_graph_test.cc)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_result.cc](mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_result.cc)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_result.h](mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_result.h)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_result_test.cc](mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_result_test.cc)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_test.cc](mediapipe/tasks/cc/vision/face_landmarker/face_landmarker_test.cc)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarks_detector_graph.cc](mediapipe/tasks/cc/vision/face_landmarker/face_landmarks_detector_graph.cc)
- [mediapipe/tasks/cc/vision/face_landmarker/face_landmarks_detector_graph_test.cc](mediapipe/tasks/cc/vision/face_landmarker/face_landmarks_detector_graph_test.cc)
- [mediapipe/tasks/cc/vision/face_landmarker/proto/BUILD](mediapipe/tasks/cc/vision/face_landmarker/proto/BUILD)
- [mediapipe/tasks/cc/vision/face_landmarker/proto/face_landmarker_graph_options.proto](mediapipe/tasks/cc/vision/face_landmarker/proto/face_landmarker_graph_options.proto)
- [mediapipe/tasks/cc/vision/face_landmarker/proto/face_landmarks_detector_graph_options.proto](mediapipe/tasks/cc/vision/face_landmarker/proto/face_landmarks_detector_graph_options.proto)
- [mediapipe/tasks/cc/vision/face_landmarker/proto/tensors_to_face_landmarks_graph_options.proto](mediapipe/tasks/cc/vision/face_landmarker/proto/tensors_to_face_landmarks_graph_options.proto)
- [mediapipe/tasks/cc/vision/face_landmarker/tensors_to_face_landmarks_graph.cc](mediapipe/tasks/cc/vision/face_landmarker/tensors_to_face_landmarks_graph.cc)
- [mediapipe/tasks/cc/vision/gesture_recognizer/BUILD](mediapipe/tasks/cc/vision/gesture_recognizer/BUILD)
- [mediapipe/tasks/cc/vision/gesture_recognizer/gesture_recognizer.cc](mediapipe/tasks/cc/vision/gesture_recognizer/gesture_recognizer.cc)
- [mediapipe/tasks/cc/vision/gesture_recognizer/gesture_recognizer.h](mediapipe/tasks/cc/vision/gesture_recognizer/gesture_recognizer.h)
- [mediapipe/tasks/cc/vision/gesture_recognizer/gesture_recognizer_graph.cc](mediapipe/tasks/cc/vision/gesture_recognizer/gesture_recognizer_graph.cc)
- [mediapipe/tasks/cc/vision/gesture_recognizer/hand_gesture_recognizer_graph.cc](mediapipe/tasks/cc/vision/gesture_recognizer/hand_gesture_recognizer_graph.cc)
- [mediapipe/tasks/cc/vision/gesture_recognizer/proto/BUILD](mediapipe/tasks/cc/vision/gesture_recognizer/proto/BUILD)
- [mediapipe/tasks/cc/vision/gesture_recognizer/proto/gesture_classifier_graph_options.proto](mediapipe/tasks/cc/vision/gesture_recognizer/proto/gesture_classifier_graph_options.proto)
- [mediapipe/tasks/cc/vision/gesture_recognizer/proto/gesture_embedder_graph_options.proto](mediapipe/tasks/cc/vision/gesture_recognizer/proto/gesture_embedder_graph_options.proto)
- [mediapipe/tasks/cc/vision/gesture_recognizer/proto/gesture_recognizer_graph_options.proto](mediapipe/tasks/cc/vision/gesture_recognizer/proto/gesture_recognizer_graph_options.proto)
- [mediapipe/tasks/cc/vision/gesture_recognizer/proto/hand_gesture_recognizer_graph_options.proto](mediapipe/tasks/cc/vision/gesture_recognizer/proto/hand_gesture_recognizer_graph_options.proto)
- [mediapipe/tasks/cc/vision/hand_detector/BUILD](mediapipe/tasks/cc/vision/hand_detector/BUILD)
- [mediapipe/tasks/cc/vision/hand_detector/hand_detector_graph.cc](mediapipe/tasks/cc/vision/hand_detector/hand_detector_graph.cc)
- [mediapipe/tasks/cc/vision/hand_detector/proto/BUILD](mediapipe/tasks/cc/vision/hand_detector/proto/BUILD)
- [mediapipe/tasks/cc/vision/hand_detector/proto/hand_detector_graph_options.proto](mediapipe/tasks/cc/vision/hand_detector/proto/hand_detector_graph_options.proto)
- [mediapipe/tasks/cc/vision/hand_landmarker/BUILD](mediapipe/tasks/cc/vision/hand_landmarker/BUILD)
- [mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker.cc](mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker.cc)
- [mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker.h](mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker.h)
- [mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker_graph.cc](mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker_graph.cc)
- [mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker_graph_test.cc](mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker_graph_test.cc)
- [mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker_test.cc](mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarker_test.cc)
- [mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarks_detector_graph.cc](mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarks_detector_graph.cc)
- [mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarks_detector_graph_test.cc](mediapipe/tasks/cc/vision/hand_landmarker/hand_landmarks_detector_graph_test.cc)
- [mediapipe/tasks/cc/vision/hand_landmarker/proto/BUILD](mediapipe/tasks/cc/vision/hand_landmarker/proto/BUILD)
- [mediapipe/tasks/cc/vision/hand_landmarker/proto/hand_landmarker_graph_options.proto](mediapipe/tasks/cc/vision/hand_landmarker/proto/hand_landmarker_graph_options.proto)
- [mediapipe/tasks/cc/vision/hand_landmarker/proto/hand_landmarks_detector_graph_options.proto](mediapipe/tasks/cc/vision/hand_landmarker/proto/hand_landmarks_detector_graph_options.proto)
- [mediapipe/tasks/cc/vision/hand_landmarker/proto/hand_roi_refinement_graph_options.proto](mediapipe/tasks/cc/vision/hand_landmarker/proto/hand_roi_refinement_graph_options.proto)
- [mediapipe/tasks/cc/vision/image_classifier/BUILD](mediapipe/tasks/cc/vision/image_classifier/BUILD)
- [mediapipe/tasks/cc/vision/image_classifier/image_classifier.cc](mediapipe/tasks/cc/vision/image_classifier/image_classifier.cc)
- [mediapipe/tasks/cc/vision/image_classifier/image_classifier.h](mediapipe/tasks/cc/vision/image_classifier/image_classifier.h)
- [mediapipe/tasks/cc/vision/image_classifier/image_classifier_graph.cc](mediapipe/tasks/cc/vision/image_classifier/image_classifier_graph.cc)
- [mediapipe/tasks/cc/vision/image_classifier/image_classifier_test.cc](mediapipe/tasks/cc/vision/image_classifier/image_classifier_test.cc)
- [mediapipe/tasks/cc/vision/image_generator/BUILD](mediapipe/tasks/cc/vision/image_generator/BUILD)
- [mediapipe/tasks/cc/vision/image_generator/conditioned_image_graph.cc](mediapipe/tasks/cc/vision/image_generator/conditioned_image_graph.cc)
- [mediapipe/tasks/cc/vision/image_generator/conditioned_image_graph_test.cc](mediapipe/tasks/cc/vision/image_generator/conditioned_image_graph_test.cc)
- [mediapipe/tasks/cc/vision/image_generator/diffuser/BUILD](mediapipe/tasks/cc/vision/image_generator/diffuser/BUILD)
- [mediapipe/tasks/cc/vision/image_generator/diffuser/diffuser_gpu.h](mediapipe/tasks/cc/vision/image_generator/diffuser/diffuser_gpu.h)
- [mediapipe/tasks/cc/vision/image_generator/diffuser/diffusion_plugins_output_calculator.cc](mediapipe/tasks/cc/vision/image_generator/diffuser/diffusion_plugins_output_calculator.cc)
- [mediapipe/tasks/cc/vision/image_generator/diffuser/stable_diffusion_iterate_calculator.cc](mediapipe/tasks/cc/vision/image_generator/diffuser/stable_diffusion_iterate_calculator.cc)
- [mediapipe/tasks/cc/vision/image_generator/diffuser/stable_diffusion_iterate_calculator.proto](mediapipe/tasks/cc/vision/image_generator/diffuser/stable_diffusion_iterate_calculator.proto)
- [mediapipe/tasks/cc/vision/image_generator/image_generator.cc](mediapipe/tasks/cc/vision/image_generator/image_generator.cc)
- [mediapipe/tasks/cc/vision/image_generator/image_generator.h](mediapipe/tasks/cc/vision/image_generator/image_generator.h)
- [mediapipe/tasks/cc/vision/image_generator/image_generator_graph.cc](mediapipe/tasks/cc/vision/image_generator/image_generator_graph.cc)
- [mediapipe/tasks/cc/vision/image_generator/proto/BUILD](mediapipe/tasks/cc/vision/image_generator/proto/BUILD)
- [mediapipe/tasks/cc/vision/image_generator/proto/image_generator_graph_options.proto](mediapipe/tasks/cc/vision/image_generator/proto/image_generator_graph_options.proto)
- [mediapipe/tasks/cc/vision/image_segmenter/BUILD](mediapipe/tasks/cc/vision/image_segmenter/BUILD)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/BUILD](mediapipe/tasks/cc/vision/image_segmenter/calculators/BUILD)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/segmentation_postprocessor_gl.cc](mediapipe/tasks/cc/vision/image_segmenter/calculators/segmentation_postprocessor_gl.cc)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/segmentation_postprocessor_gl.h](mediapipe/tasks/cc/vision/image_segmenter/calculators/segmentation_postprocessor_gl.h)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/ssbo_to_texture_converter.cc](mediapipe/tasks/cc/vision/image_segmenter/calculators/ssbo_to_texture_converter.cc)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/ssbo_to_texture_converter.h](mediapipe/tasks/cc/vision/image_segmenter/calculators/ssbo_to_texture_converter.h)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.cc](mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.cc)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.h](mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.h)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.proto](mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.proto)
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator_test.cc](mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator_test.cc)
- [mediapipe/tasks/cc/vision/image_segmenter/image_segmenter.cc](mediapipe/tasks/cc/vision/image_segmenter/image_segmenter.cc)
- [mediapipe/tasks/cc/vision/image_segmenter/image_segmenter.h](mediapipe/tasks/cc/vision/image_segmenter/image_segmenter.h)
- [mediapipe/tasks/cc/vision/image_segmenter/image_segmenter_graph.cc](mediapipe/tasks/cc/vision/image_segmenter/image_segmenter_graph.cc)
- [mediapipe/tasks/cc/vision/image_segmenter/image_segmenter_result.h](mediapipe/tasks/cc/vision/image_segmenter/image_segmenter_result.h)
- [mediapipe/tasks/cc/vision/image_segmenter/image_segmenter_test.cc](mediapipe/tasks/cc/vision/image_segmenter/image_segmenter_test.cc)
- [mediapipe/tasks/cc/vision/image_segmenter/proto/BUILD](mediapipe/tasks/cc/vision/image_segmenter/proto/BUILD)
- [mediapipe/tasks/cc/vision/image_segmenter/proto/image_segmenter_graph_options.proto](mediapipe/tasks/cc/vision/image_segmenter/proto/image_segmenter_graph_options.proto)
- [mediapipe/tasks/cc/vision/image_segmenter/proto/segmenter_options.proto](mediapipe/tasks/cc/vision/image_segmenter/proto/segmenter_options.proto)
- [mediapipe/tasks/cc/vision/object_detector/BUILD](mediapipe/tasks/cc/vision/object_detector/BUILD)
- [mediapipe/tasks/cc/vision/object_detector/object_detector.cc](mediapipe/tasks/cc/vision/object_detector/object_detector.cc)
- [mediapipe/tasks/cc/vision/object_detector/object_detector.h](mediapipe/tasks/cc/vision/object_detector/object_detector.h)
- [mediapipe/tasks/cc/vision/object_detector/object_detector_graph.cc](mediapipe/tasks/cc/vision/object_detector/object_detector_graph.cc)
- [mediapipe/tasks/cc/vision/object_detector/object_detector_test.cc](mediapipe/tasks/cc/vision/object_detector/object_detector_test.cc)
- [mediapipe/tasks/cc/vision/object_detector/proto/object_detector_options.proto](mediapipe/tasks/cc/vision/object_detector/proto/object_detector_options.proto)
- [mediapipe/tasks/ios/components/containers/sources/MPPCategory.h](mediapipe/tasks/ios/components/containers/sources/MPPCategory.h)
- [mediapipe/tasks/ios/test/vision/face_landmarker/MPPFaceLandmarkerTests.mm](mediapipe/tasks/ios/test/vision/face_landmarker/MPPFaceLandmarkerTests.mm)
- [mediapipe/tasks/ios/test/vision/image_classifier/MPPImageClassifierTests.m](mediapipe/tasks/ios/test/vision/image_classifier/MPPImageClassifierTests.m)
- [mediapipe/tasks/ios/test/vision/object_detector/MPPObjectDetectorTests.m](mediapipe/tasks/ios/test/vision/object_detector/MPPObjectDetectorTests.m)
- [mediapipe/tasks/ios/vision/face_detector/BUILD](mediapipe/tasks/ios/vision/face_detector/BUILD)
- [mediapipe/tasks/ios/vision/face_detector/sources/MPPFaceDetector.h](mediapipe/tasks/ios/vision/face_detector/sources/MPPFaceDetector.h)
- [mediapipe/tasks/ios/vision/face_detector/sources/MPPFaceDetector.mm](mediapipe/tasks/ios/vision/face_detector/sources/MPPFaceDetector.mm)
- [mediapipe/tasks/ios/vision/face_detector/sources/MPPFaceDetectorOptions.m](mediapipe/tasks/ios/vision/face_detector/sources/MPPFaceDetectorOptions.m)
- [mediapipe/tasks/ios/vision/face_detector/sources/MPPFaceDetectorResult.m](mediapipe/tasks/ios/vision/face_detector/sources/MPPFaceDetectorResult.m)
- [mediapipe/tasks/ios/vision/face_detector/utils/BUILD](mediapipe/tasks/ios/vision/face_detector/utils/BUILD)
- [mediapipe/tasks/ios/vision/face_detector/utils/sources/MPPFaceDetectorOptions+Helpers.h](mediapipe/tasks/ios/vision/face_detector/utils/sources/MPPFaceDetectorOptions+Helpers.h)
- [mediapipe/tasks/ios/vision/face_landmarker/BUILD](mediapipe/tasks/ios/vision/face_landmarker/BUILD)
- [mediapipe/tasks/ios/vision/face_landmarker/sources/MPPFaceLandmarker.h](mediapipe/tasks/ios/vision/face_landmarker/sources/MPPFaceLandmarker.h)
- [mediapipe/tasks/ios/vision/face_landmarker/sources/MPPFaceLandmarker.mm](mediapipe/tasks/ios/vision/face_landmarker/sources/MPPFaceLandmarker.mm)
- [mediapipe/tasks/ios/vision/face_landmarker/sources/MPPFaceLandmarkerOptions.m](mediapipe/tasks/ios/vision/face_landmarker/sources/MPPFaceLandmarkerOptions.m)
- [mediapipe/tasks/ios/vision/face_landmarker/sources/MPPFaceLandmarksConnections.h](mediapipe/tasks/ios/vision/face_landmarker/sources/MPPFaceLandmarksConnections.h)
- [mediapipe/tasks/ios/vision/gesture_recognizer/BUILD](mediapipe/tasks/ios/vision/gesture_recognizer/BUILD)
- [mediapipe/tasks/ios/vision/gesture_recognizer/sources/MPPGestureRecognizer.h](mediapipe/tasks/ios/vision/gesture_recognizer/sources/MPPGestureRecognizer.h)
- [mediapipe/tasks/ios/vision/gesture_recognizer/sources/MPPGestureRecognizer.mm](mediapipe/tasks/ios/vision/gesture_recognizer/sources/MPPGestureRecognizer.mm)
- [mediapipe/tasks/ios/vision/gesture_recognizer/sources/MPPGestureRecognizerResult.h](mediapipe/tasks/ios/vision/gesture_recognizer/sources/MPPGestureRecognizerResult.h)
- [mediapipe/tasks/ios/vision/gesture_recognizer/sources/MPPGestureRecognizerResult.m](mediapipe/tasks/ios/vision/gesture_recognizer/sources/MPPGestureRecognizerResult.m)
- [mediapipe/tasks/ios/vision/image_classifier/BUILD](mediapipe/tasks/ios/vision/image_classifier/BUILD)
- [mediapipe/tasks/ios/vision/image_classifier/sources/MPPImageClassifier.h](mediapipe/tasks/ios/vision/image_classifier/sources/MPPImageClassifier.h)
- [mediapipe/tasks/ios/vision/image_classifier/sources/MPPImageClassifier.mm](mediapipe/tasks/ios/vision/image_classifier/sources/MPPImageClassifier.mm)
- [mediapipe/tasks/ios/vision/image_classifier/sources/MPPImageClassifierOptions.h](mediapipe/tasks/ios/vision/image_classifier/sources/MPPImageClassifierOptions.h)
- [mediapipe/tasks/ios/vision/image_classifier/sources/MPPImageClassifierOptions.m](mediapipe/tasks/ios/vision/image_classifier/sources/MPPImageClassifierOptions.m)
- [mediapipe/tasks/ios/vision/object_detector/BUILD](mediapipe/tasks/ios/vision/object_detector/BUILD)
- [mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetector.h](mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetector.h)
- [mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetector.mm](mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetector.mm)
- [mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetectorOptions.h](mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetectorOptions.h)
- [mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetectorOptions.m](mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetectorOptions.m)
- [mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetectorResult.h](mediapipe/tasks/ios/vision/object_detector/sources/MPPObjectDetectorResult.h)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/audio/audioclassifier/AudioClassifier.java](mediapipe/tasks/java/com/google/mediapipe/tasks/audio/audioclassifier/AudioClassifier.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/logging/TasksStatsDummyLogger.java](mediapipe/tasks/java/com/google/mediapipe/tasks/core/logging/TasksStatsDummyLogger.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/logging/TasksStatsLogger.java](mediapipe/tasks/java/com/google/mediapipe/tasks/core/logging/TasksStatsLogger.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textclassifier/TextClassifier.java](mediapipe/tasks/java/com/google/mediapipe/tasks/text/textclassifier/TextClassifier.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/core/BaseVisionTaskApi.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/core/BaseVisionTaskApi.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/facelandmarker/FaceLandmarker.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/facelandmarker/FaceLandmarker.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/gesturerecognizer/GestureRecognizer.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/gesturerecognizer/GestureRecognizer.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/handlandmarker/HandLandmarker.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/handlandmarker/HandLandmarker.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imageclassifier/ImageClassifier.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imageclassifier/ImageClassifier.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/ImageGenerator.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/ImageGenerator.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/ImageGeneratorResult.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/ImageGeneratorResult.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/ImageSegmenter.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/ImageSegmenter.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/ImageSegmenterResult.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/ImageSegmenterResult.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/interactivesegmenter/InteractiveSegmenter.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/interactivesegmenter/InteractiveSegmenter.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/objectdetector/ObjectDetector.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/objectdetector/ObjectDetector.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/poselandmarker/PoseLandmarker.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/poselandmarker/PoseLandmarker.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/textclassifier/TextClassifierTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/textclassifier/TextClassifierTest.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/facelandmarker/FaceLandmarkerTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/facelandmarker/FaceLandmarkerTest.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/gesturerecognizer/GestureRecognizerTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/gesturerecognizer/GestureRecognizerTest.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/imageclassifier/ImageClassifierTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/imageclassifier/ImageClassifierTest.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/objectdetector/ObjectDetectorTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/objectdetector/ObjectDetectorTest.java)
- [mediapipe/tasks/python/components/containers/BUILD](mediapipe/tasks/python/components/containers/BUILD)
- [mediapipe/tasks/python/test/vision/BUILD](mediapipe/tasks/python/test/vision/BUILD)
- [mediapipe/tasks/python/test/vision/face_landmarker_test.py](mediapipe/tasks/python/test/vision/face_landmarker_test.py)
- [mediapipe/tasks/python/test/vision/hand_landmarker_test.py](mediapipe/tasks/python/test/vision/hand_landmarker_test.py)
- [mediapipe/tasks/python/test/vision/holistic_landmarker_test.py](mediapipe/tasks/python/test/vision/holistic_landmarker_test.py)
- [mediapipe/tasks/python/test/vision/image_classifier_test.py](mediapipe/tasks/python/test/vision/image_classifier_test.py)
- [mediapipe/tasks/python/test/vision/image_segmenter_test.py](mediapipe/tasks/python/test/vision/image_segmenter_test.py)
- [mediapipe/tasks/python/vision/BUILD](mediapipe/tasks/python/vision/BUILD)
- [mediapipe/tasks/python/vision/face_detector.py](mediapipe/tasks/python/vision/face_detector.py)
- [mediapipe/tasks/python/vision/face_landmarker.py](mediapipe/tasks/python/vision/face_landmarker.py)
- [mediapipe/tasks/python/vision/gesture_recognizer.py](mediapipe/tasks/python/vision/gesture_recognizer.py)
- [mediapipe/tasks/python/vision/hand_landmarker.py](mediapipe/tasks/python/vision/hand_landmarker.py)
- [mediapipe/tasks/python/vision/holistic_landmarker.py](mediapipe/tasks/python/vision/holistic_landmarker.py)
- [mediapipe/tasks/python/vision/image_classifier.py](mediapipe/tasks/python/vision/image_classifier.py)
- [mediapipe/tasks/python/vision/image_segmenter.py](mediapipe/tasks/python/vision/image_segmenter.py)
- [mediapipe/tasks/python/vision/object_detector.py](mediapipe/tasks/python/vision/object_detector.py)
- [mediapipe/tasks/testdata/vision/hand_roi_refinement_generated_graph.pbtxt](mediapipe/tasks/testdata/vision/hand_roi_refinement_generated_graph.pbtxt)
- [mediapipe/tasks/web/components/containers/rect.d.ts](mediapipe/tasks/web/components/containers/rect.d.ts)
- [mediapipe/tasks/web/vision/core/image_processing_options.d.ts](mediapipe/tasks/web/vision/core/image_processing_options.d.ts)
- [mediapipe/tasks/web/vision/face_detector/face_detector.ts](mediapipe/tasks/web/vision/face_detector/face_detector.ts)
- [mediapipe/tasks/web/vision/face_landmarker/face_landmarker_options.d.ts](mediapipe/tasks/web/vision/face_landmarker/face_landmarker_options.d.ts)
- [mediapipe/tasks/web/vision/face_landmarker/face_landmarker_result.d.ts](mediapipe/tasks/web/vision/face_landmarker/face_landmarker_result.d.ts)
- [mediapipe/tasks/web/vision/holistic_landmarker/BUILD](mediapipe/tasks/web/vision/holistic_landmarker/BUILD)
- [mediapipe/tasks/web/vision/holistic_landmarker/holistic_landmarker.ts](mediapipe/tasks/web/vision/holistic_landmarker/holistic_landmarker.ts)
- [mediapipe/tasks/web/vision/holistic_landmarker/holistic_landmarker_options.d.ts](mediapipe/tasks/web/vision/holistic_landmarker/holistic_landmarker_options.d.ts)
- [mediapipe/tasks/web/vision/holistic_landmarker/holistic_landmarker_result.ts](mediapipe/tasks/web/vision/holistic_landmarker/holistic_landmarker_result.ts)
- [mediapipe/tasks/web/vision/holistic_landmarker/holistic_landmarker_test.ts](mediapipe/tasks/web/vision/holistic_landmarker/holistic_landmarker_test.ts)
- [mediapipe/tasks/web/vision/image_segmenter/BUILD](mediapipe/tasks/web/vision/image_segmenter/BUILD)
- [mediapipe/tasks/web/vision/image_segmenter/image_segmenter.ts](mediapipe/tasks/web/vision/image_segmenter/image_segmenter.ts)
- [mediapipe/tasks/web/vision/image_segmenter/image_segmenter_result.ts](mediapipe/tasks/web/vision/image_segmenter/image_segmenter_result.ts)
- [mediapipe/tasks/web/vision/image_segmenter/image_segmenter_test.ts](mediapipe/tasks/web/vision/image_segmenter/image_segmenter_test.ts)
- [mediapipe/tasks/web/vision/interactive_segmenter/BUILD](mediapipe/tasks/web/vision/interactive_segmenter/BUILD)
- [mediapipe/tasks/web/vision/interactive_segmenter/interactive_segmenter.ts](mediapipe/tasks/web/vision/interactive_segmenter/interactive_segmenter.ts)
- [mediapipe/tasks/web/vision/interactive_segmenter/interactive_segmenter_test.ts](mediapipe/tasks/web/vision/interactive_segmenter/interactive_segmenter_test.ts)
- [mediapipe/tasks/web/vision/pose_landmarker/BUILD](mediapipe/tasks/web/vision/pose_landmarker/BUILD)
- [mediapipe/tasks/web/vision/pose_landmarker/pose_landmarker.ts](mediapipe/tasks/web/vision/pose_landmarker/pose_landmarker.ts)
- [mediapipe/tasks/web/vision/pose_landmarker/pose_landmarker_result.ts](mediapipe/tasks/web/vision/pose_landmarker/pose_landmarker_result.ts)
- [mediapipe/tasks/web/vision/pose_landmarker/pose_landmarker_test.ts](mediapipe/tasks/web/vision/pose_landmarker/pose_landmarker_test.ts)

</details>



This document provides an in-depth technical overview of the vision-related tasks available in MediaPipe. These high-level APIs enable integration of various computer vision capabilities—such as image classification, object detection, segmentation, gesture recognition, and landmark detection for face, hand, and pose—across multiple programming languages including C++, Python, C, Java, iOS, and Web.

## Overview

MediaPipe Vision Tasks are production-ready machine learning solutions designed for common computer vision problems. They follow a uniform API pattern for ease of use, handling model loading, inference execution, and result parsing internally. Developers benefit from an abstraction over the underlying MediaPipe framework and TensorFlow Lite models, allowing focus on application logic without managing low-level graph details.

### Diagram: Vision Task Class Hierarchy
```mermaid
graph TD
    subgraph "MediaPipe Vision Tasks"
        direction LR
        Classification["Image Classification Tasks"]
        Detection["Detection Tasks"]
        Segmentation["Segmentation Tasks"]
        Landmarks["Landmark Tasks"]
        Embedding["Embedding Tasks"]
        Specialized["Specialized Tasks"]
    end
    
    Classification --> ImageClassifier["ImageClassifier"]
    
    Detection --> ObjectDetector["ObjectDetector"]
    Detection --> FaceDetector["FaceDetector"]
    
    Segmentation --> ImageSegmenter["ImageSegmenter"]
    Segmentation --> InteractiveSegmenter["InteractiveSegmenter"]
    
    Landmarks --> FaceLandmarker["FaceLandmarker"]
    Landmarks --> HandLandmarker["HandLandmarker"]
    Landmarks --> PoseLandmarker["PoseLandmarker"]
    Landmarks --> HolisticLandmarker["HolisticLandmarker"]
    
    Embedding --> ImageEmbedder["ImageEmbedder"]
    
    Specialized --> GestureRecognizer["GestureRecognizer"]
```
Sources:  
- [mediapipe/tasks/python/vision/BUILD:21-174]()  
- [mediapipe/tasks/python/vision/image_classifier.py:67-88]()  
- [mediapipe/tasks/python/vision/object_detector.py:45-64]()  
- [mediapipe/tasks/python/vision/image_segmenter.py:91-108]()

## Implementation Architecture

Vision Tasks encapsulate MediaPipe graph-based ML pipelines. The Python APIs are thin wrappers around a C API, which acts as a bridge calling into the native C++ implementations. This layered architecture enables consistent semantics across languages while allowing performance-critical code to remain in optimized C++.

### Diagram: Vision Task Code Entity Mapping
```mermaid
graph TD
    subgraph "Python Layer"
        PY_Task["ImageClassifier (image_classifier.py)"]
        PY_Opts["ImageClassifierOptions"]
        PY_Result["ClassificationResult"]
    end
    
    subgraph "C-Bridge (ctypes)"
        C_Opts["MpImageClassifierOptionsC"]
        C_Result["ClassificationResultC"]
        C_Func["MpImageClassifierClassifyImage()"]
    end
    
    subgraph "Native C++ Core"
        CPP_Task["ImageClassifierGraph (image_classifier_graph.cc)"]
        CPP_Runner["TaskRunner"]
    end
    
    PY_Task -->|Invokes| C_Func
    PY_Opts -->|from_c_options()| C_Opts
    C_Func -->|Delegates| CPP_Runner
    CPP_Runner -->|Runs| CPP_Task
    C_Result -->|from_ctypes()| PY_Result
```
Sources:  
- [mediapipe/tasks/python/vision/image_classifier.py:53-129]()  
- [mediapipe/tasks/python/vision/image_segmenter.py:64-156]()  
- [mediapipe/tasks/python/vision/gesture_recognizer.py:55-152]()  
- [mediapipe/python/BUILD:90-106]()

### Running Modes

All Vision Tasks support three running modes dictating input processing and output dispatch strategies:

| Running Mode | Invocation Method | Description |
|--------------|-------------------|-------------|
| `IMAGE`      | `process(image)`  | Synchronous inference for single image inputs. |
| `VIDEO`      | `process_for_video(image, timestamp_ms)` | Frame sequence processing with temporal coherence support. |
| `LIVE_STREAM`| `process_async(image, timestamp_ms)` | Asynchronous processing with result callbacks for streaming. |

Sources:  
- [mediapipe/tasks/python/vision/image_classifier.py:133-171]()  
- [mediapipe/tasks/python/vision/object_detector.py:110-153]()  
- [mediapipe/tasks/python/vision/image_segmenter.py:198-233]()

## Available Vision Tasks

### Classification & Detection

#### Image Classifier
Classifies an input image into a set of labeled categories with associated confidence scores. Supports label allowlists, denylists, and confidence thresholds.

- Python Implementation: `ImageClassifier` (`mediapipe/tasks/python/vision/image_classifier.py`)
- C API Symbol: `MpImageClassifier*`
- Sources: [mediapipe/tasks/python/vision/image_classifier.py:67-88]()

#### Object Detector
Detects and localizes multiple objects within an image, returning bounding boxes, categories, and confidences.

- Python Implementation: `ObjectDetector` (`mediapipe/tasks/python/vision/object_detector.py`)
- C API Symbol: `MpObjectDetector*`
- Sources: [mediapipe/tasks/python/vision/object_detector.py:45-64]()

#### Face Detector
Detects faces with bounding boxes, used as a foundation for face landmarking and other face-centric tasks.

- Python Implementation: `FaceDetector` (`mediapipe/tasks/python/vision/face_detector.py`)
- C API Symbol: `MpFaceDetector*`
- Sources: [mediapipe/tasks/python/vision/BUILD:1-30]()

### Segmentation

#### Image Segmenter
Performs semantic segmentation producing confidence masks (per class probabilities per pixel) and/or categorical masks (class index per pixel).

- Python Implementation: `ImageSegmenter` (`mediapipe/tasks/python/vision/image_segmenter.py`)
- Java Implementation: `com.google.mediapipe.tasks.vision.imagesegmenter.ImageSegmenter` (`mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/ImageSegmenter.java`)
- Post-processing: The `TensorsToSegmentationCalculator` (`mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.cc`) converts raw model tensor outputs into `Image` format masks. It supports CPU bilinear interpolation and optional OpenGL post-processing (`segmentation_postprocessor_gl.cc`) on supported platforms for category masks.
- Sources: [mediapipe/tasks/python/vision/image_segmenter.py:38-164](), [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/ImageSegmenter.java:78-100](), [mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.cc:45-62]()

#### Interactive Segmenter
An extension providing mask refinement capabilities via user interactions (e.g., clicks, strokes).

- Python Implementation: `InteractiveSegmenter` / `InteractiveSegmenterLegacy`
- Web Implementation: `InteractiveSegmenter` (`mediapipe/tasks/web/vision/interactive_segmenter/interactive_segmenter.ts`)
- Sources: [mediapipe/tasks/python/vision/BUILD:134-169](), [mediapipe/tasks/web/vision/interactive_segmenter/interactive_segmenter.ts:111-136]()

### Landmark Detection

These tasks estimate structured keypoints for objects such as faces, hands, and full-body poses.

| Task | Primary Features | Python Implementation |
|------|------------------|-----------------------|
| **Face Landmarker** | 478 face landmarks with detailed connections, plus 52 blendshape coefficients (`Blendshapes` enum) for facial expressions. | [mediapipe/tasks/python/vision/face_landmarker.py:48-107]() |
| **Hand Landmarker** | 21 key hand landmarks, handedness classification. | [mediapipe/tasks/python/vision/BUILD:21-42]() |
| **Pose Landmarker** | 33 landmarks for body pose; supports world coordinates and optional segmentation. | [mediapipe/tasks/python/vision/BUILD:21-42]() |
| **Holistic Landmarker** | Combines face, hand, and pose landmarking into a unified pipeline. | [mediapipe/tasks/python/vision/holistic_landmarker.py:40-120]() |

- C API Symbols: `MpFaceLandmarker*`, `MpHandLandmarker*`, `MpPoseLandmarker*`, `MpHolisticLandmarker*`
- Sources: [mediapipe/tasks/python/vision/face_landmarker.py:48-107]()

### Embedding and Gesture Recognition

#### Image Embedder
Generates vector embeddings from images for similarity search or clustering tasks.

- Python Implementation: `ImageEmbedder` (`mediapipe/tasks/python/vision/image_embedder.py`)
- C API Symbol: `MpImageEmbedder*`
- Sources: [mediapipe/tasks/python/vision/BUILD:111-131]()

#### Gesture Recognizer
Recognizes hand gestures from detected hands, supporting multiple hands and custom or canned classification models.

- Python Implementation: `GestureRecognizer` (`mediapipe/tasks/python/vision/gesture_recognizer.py`)
- C API Symbol: `MpGestureRecognizer*`
- Sources: [mediapipe/tasks/python/vision/gesture_recognizer.py:55-102]()

## Data Flow: From Tensors to Structured Results

The Vision Tasks rely on MediaPipe calculator graphs that produce tensor outputs from neural network inference (`InferenceCalculator`). These tensors are then transformed into meaningful user outputs inside specialized calculators (such as `TensorsToSegmentationCalculator`) or through C-bridge layer converters before returning results to the user API.

### Diagram: Tensor-to-Result Code Flow
```mermaid
graph LR
    subgraph "MediaPipe Graph Pipeline"
        Inference["InferenceCalculator"]
        T2S["TensorsToSegmentationCalculator"]
        T2L["TensorsToLandmarksCalculator"]
        T2D["TensorsToDetectionsCalculator"]
    end
    
    subgraph "C/C++ Structs"
        C_Seg["MpImageSegmenterResultC"]
        C_Land["MpLandmarkResultC"]
        C_Det["MpDetectionResultC"]
    end
    
    subgraph "Python API Classes"
        Py_Seg["ImageSegmenterResult"]
        Py_Land["LandmarkResult"]
        Py_Det["DetectionResult"]
    end
    
    Inference -->|Tensors| T2S
    Inference -->|Tensors| T2L
    Inference -->|Tensors| T2D
    
    T2S -->|Raw C Buffer| C_Seg
    T2L -->|Raw C Buffer| C_Land
    T2D -->|Raw C Buffer| C_Det
    
    C_Seg -->|ImageSegmenter.from_ctypes()| Py_Seg
    C_Land -->|from_ctypes()| Py_Land
    C_Det -->|from_ctypes()| Py_Det
```
Sources:  
- [mediapipe/tasks/cc/vision/image_segmenter/calculators/tensors_to_segmentation_calculator.cc:70-130]()  
- [mediapipe/tasks/python/vision/image_segmenter.py:183-198]()

## Cross-Platform API Support

MediaPipe exposes APIs across C++, Python, C, Java (Android), Objective-C/Swift (iOS), and Web (TypeScript/WASM). 

- **Python & C**: Python tasks wrap C-bindings (`mediapipe_c_bindings`, `ctypes`) which communicate with native C++ graph runners.
- **Android (Java)**: `BaseVisionTaskApi` and task-specific classes like `ImageSegmenter` utilize JNI bindings (`mediapipe_tasks_jni`) to run graph tasks on Android devices.
- **iOS**: Objective-C wrappers (`MPPImageClassifier`, `MPPObjectDetector`) provide native iOS task runners.
- **Web**: TypeScript classes (`InteractiveSegmenter`, `TaskRunner`, `CachedGraphRunner`) interface with WebAssembly compiled binaries and WebGPU/WebGL acceleration.

Sources:  
- [mediapipe/tasks/python/vision/image_segmenter.py:38-164]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagesegmenter/ImageSegmenter.java:78-98]()  
- [mediapipe/tasks/web/vision/interactive_segmenter/interactive_segmenter.ts:111-136]()

---

# Page: GenAI Tasks

# GenAI Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/PromptTemplates.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/PromptTemplates.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/jni/proto/llm_options.proto](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/jni/proto/llm_options.proto)
- [mediapipe/tasks/web/core/task_runner_options.d.ts](mediapipe/tasks/web/core/task_runner_options.d.ts)
- [mediapipe/tasks/web/core/task_runner_test_utils.ts](mediapipe/tasks/web/core/task_runner_test_utils.ts)
- [mediapipe/tasks/web/genai/index.ts](mediapipe/tasks/web/genai/index.ts)
- [mediapipe/tasks/web/genai/llm_inference/BUILD](mediapipe/tasks/web/genai/llm_inference/BUILD)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_test.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference_test.ts)
- [mediapipe/tasks/web/genai/llm_inference/model_loading_utils.ts](mediapipe/tasks/web/genai/llm_inference/model_loading_utils.ts)
- [mediapipe/tasks/web/genai/llm_inference/proto/BUILD](mediapipe/tasks/web/genai/llm_inference/proto/BUILD)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_gpu_calculator.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_gpu_calculator.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_inference_graph_options.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_inference_graph_options.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/transformer_params.proto](mediapipe/tasks/web/genai/llm_inference/proto/transformer_params.proto)
- [mediapipe/web/graph_runner/BUILD](mediapipe/web/graph_runner/BUILD)
- [mediapipe/web/graph_runner/graph_runner.ts](mediapipe/web/graph_runner/graph_runner.ts)
- [mediapipe/web/graph_runner/graph_runner_api.d.ts](mediapipe/web/graph_runner/graph_runner_api.d.ts)
- [mediapipe/web/graph_runner/graph_runner_factory_api.d.ts](mediapipe/web/graph_runner/graph_runner_factory_api.d.ts)
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts](mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts)
- [mediapipe/web/graph_runner/graph_runner_streaming_reader.ts](mediapipe/web/graph_runner/graph_runner_streaming_reader.ts)
- [mediapipe/web/graph_runner/listener_types.d.ts](mediapipe/web/graph_runner/listener_types.d.ts)
- [mediapipe/web/graph_runner/platform_utils.test.ts](mediapipe/web/graph_runner/platform_utils.test.ts)
- [mediapipe/web/graph_runner/platform_utils.ts](mediapipe/web/graph_runner/platform_utils.ts)
- [mediapipe/web/graph_runner/run_script_helper.ts.template](mediapipe/web/graph_runner/run_script_helper.ts.template)
- [mediapipe/web/graph_runner/wasm_module.d.ts](mediapipe/web/graph_runner/wasm_module.d.ts)

</details>



This document provides a high-level overview of the GenAI capabilities in MediaPipe, focusing on the Large Language Model (LLM) inference functionality across multiple platforms (Web, iOS, and Android), along with the Python-based tooling for model conversion and bundling used to prepare models for deployment. For details on Vision Tasks, see [Vision Tasks](#5.1).

---

## Overview of GenAI Tasks

MediaPipe GenAI Tasks offer a unified API enabling generative AI applications to run LLM inference efficiently across supported platforms `[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-175]`, `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:21-25]()`. The framework supports:

- **Cross-platform compatibility**: Unified interfaces and consistent model formats across Web, iOS, and Android `[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-185]`, `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:48-96]()`.
- **Stateful inference sessions**: Maintain conversation state for multi-turn dialogue support `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:17-29]()`.
- **Streaming generation**: Asynchronous response generation with support for incremental partial result callbacks `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:140-160]`, `[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:205-211]()`.
- **Multi-modal input support**: Ability to include images and audio as input alongside text `[mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:98-108]`, `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:130-146]()`.
- **Model conversion and bundling tools**: Python utilities to convert external checkpoints into optimized TFLite models bundled with tokenizer and prompt metadata `[mediapipe/tasks/python/genai/converter/llm_converter.py:15-136]`, `[mediapipe/tasks/python/genai/bundler/llm_bundler.py:54-118]()`.

The library primarily targets transformer-based LLMs such as Gemma, Falcon, and StableLM models `[mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto:25-74]()`.

Sources:  
- [mediapipe/tasks/python/genai/converter/llm_converter.py:15-136]()  
- [mediapipe/tasks/python/genai/bundler/llm_bundler.py:54-118]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-175]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:21-96]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:17-146]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:98-108]()  
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto:25-74]()

---

## Architecture

### LLM Inference Architecture

The GenAI LLM inference system uses a layered approach that abstracts platform differences while leveraging native acceleration:

Diagram: LLM Inference Architecture Overview
```mermaid
graph TD
    subgraph "ApplicationLayer"
        WebApp["WebApp"]
        iOSApp["iOSApp"]
        AndroidApp["AndroidApp"]
    end

    subgraph "PlatformAPI"
        WebAPI["LlmInference"]
        iOSAPI["LlmInferenceSwift"]
        AndroidAPI["LlmInferenceJava"]
    end

    subgraph "SessionManagement"
        WebSession["WebSession"]
        iOSSession["iOSSession"]
        AndroidSession["LlmInferenceSession"]
    end

    subgraph "NativeBridge"
        WASM["WASMAndWebGPU"]
        SwiftBridge["SwiftCBridge"]
        JNI["llm_inference_engine_jni"]
    end

    subgraph "CoreInference"
        LlmEngine["LlmInferenceEngine"]
        XNNPACK["XNNPACKBackend"]
        GPUBackend["GPUBackend"]
    end

    WebApp --> WebAPI
    iOSApp --> iOSAPI
    AndroidApp --> AndroidAPI

    WebAPI --> WebSession
    iOSAPI --> iOSSession
    AndroidAPI --> AndroidSession

    WebSession --> WASM
    iOSSession --> SwiftBridge
    AndroidSession --> JNI

    WASM --> LlmEngine
    SwiftBridge --> LlmEngine
    JNI --> LlmEngine

    LlmEngine --> XNNPACK
    LlmEngine --> GPUBackend
```

This modular hierarchy ensures clean platform separation through native API wrappers, persistent session contexts, and unified underlying inference engines.

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:90-95]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:21-144]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:39-166]()

---

### Model Conversion and Bundling

External model checkpoints undergo a conversion and packaging pipeline implemented in Python before deployment.

Diagram: Conversion and Bundling Pipeline
```mermaid
graph LR
    subgraph "ConversionPipeline"
        CKPT["PyTorchCheckpoints"]
        Conv["llm_converter.py"]
        TFL["TFLiteModelFile"]
    end

    subgraph "BundlingPipeline"
        TOK["SentencePieceTokenizer"]
        META["PromptAndSamplingMetadata"]
        Bundler["llm_bundler.py"]
        TASK["TaskModelBundle"]
    end

    CKPT --> Conv
    Conv --> TFL
    TFL --> Bundler
    TOK --> Bundler
    META --> Bundler
    Bundler --> TASK

    TASK --> Platform["RuntimeDeployment"]
```

Key features include import from PyTorch/safetensors `[mediapipe/tasks/python/genai/converter/llm_converter.py:35-74]()`, support for 8-bit and block-wise 4-bit compression `[mediapipe/tasks/python/genai/converter/converter_base.py:23-86]()`, and bundling models with SentencePiece vocabularies and prompt templates into single `.task` files `[mediapipe/tasks/python/genai/bundler/llm_bundler.py:54-96]()`.

Sources:  
- [mediapipe/tasks/python/genai/converter/llm_converter.py:35-74]()  
- [mediapipe/tasks/python/genai/bundler/llm_bundler.py:54-96]()  
- [mediapipe/tasks/python/genai/converter/converter_base.py:23-86]()

---

## Platform-Specific Implementations

### iOS LLM Inference

The iOS implementation exposes a native Objective-C and Swift API `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:1-163]()`. The `LlmInference` class coordinates model loading, while `LlmInferenceSession` manages conversational state.

For comprehensive technical details, see [iOS LLM Inference](#5.2.1).

Sources:  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:1-163]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:1-195]()

---

### Web LLM Inference

The Web implementation combines WebAssembly modules with WebGPU for browser-based inference `[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:90-95]()`, `[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:168-205]()`. The TypeScript `LlmInference` class extends cached graph runners with streaming capabilities (`StreamingReader`) and multi-modal query inputs.

For implementation details, see [Web LLM Inference](#5.2.2).

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:16-200]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:1-200]()

---

### Android LLM Inference

On Android, GenAI inference is delivered via a Java API `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:20-46]()`. It uses `LlmTaskRunner` for JNI communication with `llm_inference_engine_jni` `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:39-166]()`, and `LlmInferenceSession` for stateful chat sessions `[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:29-67]()`.

For full Java API usage, see [Android LLM Inference](#5.2.3).

Sources:  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:20-164]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:30-166]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:1-195]()

---

## Model Tooling

The Python `LlmConverter` and `LlmBundler` utilities handle model transformation, quantization, and packaging into `.task` assets `[mediapipe/tasks/python/genai/converter/llm_converter.py:82-136]`, `[mediapipe/tasks/python/genai/bundler/llm_bundler.py:54-118]()`. These tools ensure models are properly structured with tokenizer assets and configuration parameters prior to runtime loading.

Sources:  
- [mediapipe/tasks/python/genai/converter/llm_converter.py:82-136]()  
- [mediapipe/tasks/python/genai/bundler/llm_bundler.py:54-118]()  
- [mediapipe/tasks/python/genai/converter/converter_base.py:23-86]()

---

## Key Code Entities

Diagram: GenAI Code Entity Mapping
```mermaid
classDiagram
    class LlmConverter {
        +convert_checkpoint()
        +apply_quantization()
    }
    class LlmBundler {
        +bundle_model_and_tokenizer()
        +write_task_file()
    }
    class LlmInference {
        +generateResponse()
        +generateResponseAsync()
        +addQueryChunk()
    }
    class LlmTaskRunner {
        +createSession()
        +addQueryChunk()
    }
    class LlmInferenceSession {
        +generateResponse()
        +cloneSession()
    }
    class LlmGraphRunner {
        +createLlmInferenceEngine()
    }

    LlmBundler ..> LlmConverter : "Consumes TFLite"
    LlmInference --> LlmTaskRunner : "UsesAndroidRunner"
    LlmInferenceSession --> LlmTaskRunner : "ManagesSession"
    LlmInference <.. LlmGraphRunner : "TypeScriptAPI"
```

Sources:  
- [mediapipe/tasks/python/genai/converter/llm_converter.py:82-136]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:20-160]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:16-170]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:20-150]()  
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:20-150]()

---

## Links to Detailed Child Pages

- [iOS LLM Inference](#5.2.1) — Detail the iOS implementation of LLM inference: Objective-C API, session management, and native engine integration.
- [Web LLM Inference](#5.2.2) — Explain the web LLM inference implementation: LlmInference class, StreamingReader, model format detection, WebGPU, and multi-modal support.
- [Android LLM Inference](#5.2.3) — Document the Android LLM inference APIs: LlmInference, LlmInferenceSession, LlmTaskRunner, prompt templates, and LoRA support.

---

# Sources

- mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:16-175  
- mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:20-164  
- mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:1-195  
- mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:20-166  
- mediapipe/tasks/python/genai/converter/llm_converter.py:15-136  
- mediapipe/tasks/python/genai/bundler/llm_bundler.py:54-118  
- mediapipe/tasks/python/genai/converter/converter_base.py:23-86  
- mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:98-108  
- mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto:25-74  
- mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:1-205

---

# Page: iOS LLM Inference

# iOS LLM Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/framework/tool/ios.bzl](mediapipe/framework/tool/ios.bzl)
- [mediapipe/tasks/ios/BUILD](mediapipe/tasks/ios/BUILD)
- [mediapipe/tasks/ios/audio/core/BUILD](mediapipe/tasks/ios/audio/core/BUILD)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m)
- [mediapipe/tasks/ios/build_ios_framework.sh](mediapipe/tasks/ios/build_ios_framework.sh)
- [mediapipe/tasks/ios/common/BUILD](mediapipe/tasks/ios/common/BUILD)
- [mediapipe/tasks/ios/common/sources/MPPCommon.h](mediapipe/tasks/ios/common/sources/MPPCommon.h)
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.h](mediapipe/tasks/ios/core/sources/MPPTaskInfo.h)
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.mm](mediapipe/tasks/ios/core/sources/MPPTaskInfo.mm)
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h](mediapipe/tasks/ios/core/sources/MPPTaskRunner.h)
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm](mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm)
- [mediapipe/tasks/ios/ios_build_rules.bzl](mediapipe/tasks/ios/ios_build_rules.bzl)
- [mediapipe/tasks/ios/test/audio/core/BUILD](mediapipe/tasks/ios/test/audio/core/BUILD)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m](mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m)
- [mediapipe/tasks/ios/vision/core/sources/MPPMask.h](mediapipe/tasks/ios/vision/core/sources/MPPMask.h)
- [mediapipe/tasks/ios/vision/core/sources/MPPMask.mm](mediapipe/tasks/ios/vision/core/sources/MPPMask.mm)
- [mediapipe/tasks/ios/vision/image_segmenter/BUILD](mediapipe/tasks/ios/vision/image_segmenter/BUILD)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenter.h](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenter.h)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenter.mm](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenter.mm)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterOptions.h](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterOptions.h)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterOptions.m](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterOptions.m)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterResult.h](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterResult.h)
- [mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterResult.m](mediapipe/tasks/ios/vision/image_segmenter/sources/MPPImageSegmenterResult.m)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD)

</details>



This document provides comprehensive documentation for the iOS implementation of Large Language Model (LLM) inference in MediaPipe. The system enables running LLMs directly on iOS devices, providing both synchronous and asynchronous text generation capabilities with efficient resource management through the MediaPipe Tasks framework.

For information about the Android LLM inference implementation, see [5.2.3 Android LLM Inference](). For web implementation details, see [5.2.2 Web LLM Inference]().

## Architecture Overview

The iOS LLM Inference system is designed with multiple abstraction layers to provide a clean, idiomatic Objective-C API, while efficiently bridging to the underlying C++ implementation. It leverages a task runner pattern where a high-level `MPPTaskRunner` interacts with a C++ `TaskRunner` that manages the MediaPipe graph and native LLM engine execution.

The iOS LLM inference components are distributed as `xcframework`s packaged via CocoaPods to facilitate convenient integration into iOS applications.

### System Components Bridge

The following diagram illustrates the mapping from user-facing natural language concepts to the iOS code entities involved in the LLM task invocation and execution:

```mermaid
graph TD
    subgraph "Public iOS API (Obj-C/Swift)"
        MPPTaskRunner["MPPTaskRunner"]
        MPPTaskInfo["MPPTaskInfo"]
        MPPTaskOptions["MPPTaskOptions"]
        MPPBaseOptions["MPPBaseOptions"]
    end
    
    subgraph "Core Task Bridge (C++)"
        TaskRunner["mediapipe::tasks::core::TaskRunner"]
        TaskRunnerOptions["mediapipe::tasks::core::TaskRunnerOptions"]
        BuiltinOpResolver["mediapipe::tasks::core::MediaPipeBuiltinOpResolver"]
    end

    subgraph "Native LLM Engine & Delegates"
        LLMEngine["Native LLM Engine"]
        XnnpackBackend["XNNPACK Backend (CPU)"]
        MetalDelegate["Metal Delegate (GPU)"]
    end

    MPPTaskRunner -- "wraps & delegates calls to" --> TaskRunner
    MPPTaskInfo -- "generates Protobuf GraphConfig for" --> TaskRunnerOptions
    MPPBaseOptions -- "configures" --> BuiltinOpResolver
    TaskRunner -- "executes graph & inference with" --> LLMEngine
    LLMEngine -- "CPU acceleration via" --> XnnpackBackend
    LLMEngine -- "GPU acceleration via" --> MetalDelegate
```

Sources:
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h:39-45]()
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:50-54]()
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.h]()
- [mediapipe/tasks/ios/BUILD:40-49]()

## Key Components

### MPPTaskRunner

`MPPTaskRunner` is the central Objective-C class that clients use to initialize, execute, and terminate MediaPipe tasks, including LLM inference, on iOS.

- **Initialization**: The designated initializer, `initWithTaskInfo:packetsCallback:error:`, sets up the underlying C++ `TaskRunner` with the provided `MPPTaskInfo`. During initialization, it also sets the host environment to iOS (`HOST_ENVIRONMENT_IOS`).

- **Synchronous API**: The `processPacketMap:error:` method sends input packets synchronously, blocking until inference is complete and returning a map of output packets.

- **Asynchronous API**: For streaming or continuous data, `sendPacketMap:error:` injects input packets asynchronously, with results asynchronously delivered via a callback configured at initialization.

- **Lifecycle Management**: The `closeWithError:` method terminates the running task graph and cleans up resources.

These functionalities allow iOS applications to use the LLM inference graph either in a request/response manner or in streaming scenarios.

```objc
- (instancetype)initWithTaskInfo:(MPPTaskInfo *)taskInfo
                 packetsCallback:(mediapipe::tasks::core::PacketsCallback)packetsCallback
                           error:(NSError **)error;

- (std::optional<mediapipe::tasks::core::PacketMap>)
    processPacketMap:(const mediapipe::tasks::core::PacketMap &)packetMap
               error:(NSError **)error;

- (BOOL)sendPacketMap:(const mediapipe::tasks::core::PacketMap &)packetMap error:(NSError **)error;

- (BOOL)closeWithError:(NSError **)error;
```

Sources:
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h:39-123]()
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:56-117]()

### MPPTaskInfo and Graph Generation

`MPPTaskInfo` encapsulates the specifics needed to generate a MediaPipe graph configuration for LLM inference:

- **GraphConfig Generation**: The method `generateGraphConfigWithError:` dynamically constructs the `CalculatorGraphConfig` protobuf message from stored options and the `taskGraphName`.

- **Flow Limiting Support**: For LLM tasks, the class supports flow limiting to prevent memory exhaustion caused by unbounded queueing of inference calls. This is implemented via insertion of a `FlowLimiterCalculator` node configured with `max_in_flight=1` and `max_in_queue=1`.

- **Stream Management**: It correctly sets up input and output stream mappings and establishes a back-edge stream named `"FINISHED"` for flow control within the graph.

```objc
- (std::optional<CalculatorGraphConfig>)generateGraphConfigWithError:(NSError **)error;
```

The flow limiting logic ensures inference requests are throttled so that only one inference is pipelined at a time, reducing memory overhead during heavy workload periods.

Sources:
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.h]()
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.mm:31-163]()

## Data Flow and Execution

The overall data flow of the iOS LLM inference process follows this sequence:

```mermaid
sequenceDiagram
    participant App as "iOS Application"
    participant TaskInfo as "MPPTaskInfo"
    participant TaskRunner as "MPPTaskRunner"
    participant CoreRunner as "::mediapipe::tasks::core::TaskRunner"

    App->>TaskInfo: initWithTaskName:taskGraphName:options:...
    App->>TaskRunner: initWithTaskInfo:packetsCallback:error:
    TaskRunner->>TaskInfo: generateGraphConfigWithError()
    TaskInfo-->>TaskRunner: CalculatorGraphConfig (proto)
    TaskRunner->>CoreRunner: TaskRunner::Create with graph config
    CoreRunner-->>TaskRunner: Initialized TaskRunner (with BuiltinOpResolver)
    
    App->>TaskRunner: processPacketMap(inputPackets)
    TaskRunner->>CoreRunner: Process input packets
    CoreRunner-->>TaskRunner: Output packets
    TaskRunner-->>App: Return inference results
```

- The app initializes `MPPTaskInfo` with task graph and options.
- `MPPTaskRunner` is initialized which in turn calls `generateGraphConfigWithError:` to create the protobuf graph config.
- The underlying C++ `TaskRunner` is created and initialized with the graph config, including hardware delegate configuration.
- Input packets are processed either synchronously or asynchronously through the `TaskRunner`.
- Native LLM engine (powered by XNNPACK and Metal delegates) performs the model inference.
- Output packets are delivered back to the iOS app.

Sources:
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:62-91]()
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.mm:77-103]()
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:103-109]()

## Build System and Packaging

### Framework Structure and Targets

MediaPipe provides iOS frameworks (xcframeworks) organized by domain functionalities, facilitating modular integration:

| Framework Name | Contents | Bazel Target |
|---|---|---|
| MediaPipeTasksCommon | Core logic, utilities, shared graphs | `//mediapipe/tasks/ios:MediaPipeTasksCommon_framework` |
| MediaPipeTasksText | Text/NLP tasks including LLM inference | `//mediapipe/tasks/ios:MediaPipeTasksText_framework` |
| MediaPipeTasksGenAI | Generative AI specific and internal libs | `//mediapipe/tasks/ios:MediaPipeTasksGenAI_framework` |

LLM inference API and engine components reside primarily in the TasksText and TasksGenAI frameworks.

### Build Rules and Dependencies

Bazel build rules declare dependencies to standard LiteRT/TFLite C API, XNNPACK delegate (for CPU acceleration), and Metal delegate (for GPU acceleration):

- LiteRT/TFLite Builtin Ops and C API
- XNNPACK delegate: `@litert//tflite/delegates/xnnpack:xnnpack_delegate`
- Metal delegate: `@litert//tflite/delegates/gpu:metal_delegate`

These dependencies ensure native LLM inference utilizes efficient hardware-accelerated backends on iOS devices.

The iOS build uses Objective-C++ with C++20 standard enabled and disables C++ modules for compatibility.

```starlark
objc_library(
    name = "MediaPipeTasksText",
    deps = [
        "@litert//tflite:builtin_ops",
        "@litert//tflite/delegates/xnnpack:xnnpack_delegate",
        "@litert//tflite/delegates/gpu:metal_delegate",
        ...
    ],
    copts = ["-ObjC++", "-std=c++20", "-Xclang=-fno-cxx-modules"],
)
```

### Header Stripping

MediaPipe applies automated symbol and header post-processing steps during packaging to ensure public headers are clean and suitable for distribution in the framework.

Sources:
- [mediapipe/tasks/ios/BUILD:40-49]()
- [mediapipe/tasks/ios/ios_build_rules.bzl:133-187]()
- [mediapipe/tasks/ios/build_ios_framework.sh:100-147]()

## Deployment Requirements

- **Minimum iOS Version**: 12.0 (or higher as specified by target requirements)
- **Supported Architectures**:
  - Devices: `arm64`
  - Simulators: `sim_arm64`, `x86_64`
- **Language and Compiler Flags**: Objective-C++ with C++20, disables C++ modules due to clang compatibility.

These constraints ensure that the MediaPipe LLM inference framework can run efficiently and reliably on current Apple hardware.

Sources:
- [mediapipe/framework/tool/ios.bzl]()
- [mediapipe/tasks/ios/BUILD:52-98]()
- [mediapipe/tasks/ios/build_ios_framework.sh:110-128]()

---

# Summary Diagram: Natural Language to Code Entities (Detailed iOS LLM Inference)

```mermaid
graph TD
    UserInput["User Input (text query)"]
    iOSAPI["MPPTaskRunner (Obj-C)"]
    TaskInfo["MPPTaskInfo\n(config graph & options)"]
    CPPTaskRunner["mediapipe::tasks::core::TaskRunner (C++)"]
    GraphConfig["CalculatorGraphConfig Proto"]
    LLMEngine["Native LLM Engine\n(XNNPACK + Metal)"]
    CPUBackend["XNNPACK Backend"]
    GPUBackend["Metal Delegate"]
    Output["Inference Output Packets"]
    Callback["PacketsCallback (Obj-C)"]

    UserInput -->|"Send Input Packets"| iOSAPI
    iOSAPI -->|"Uses"| CPPTaskRunner
    iOSAPI -->|"Holds"| TaskInfo
    TaskInfo -->|"Generates"| GraphConfig
    CPPTaskRunner -->|"Runs using"| GraphConfig
    CPPTaskRunner -->|"Executes inference on"| LLMEngine
    LLMEngine --> CPUBackend
    LLMEngine --> GPUBackend
    CPPTaskRunner -->|"Returns Output to"| iOSAPI
    iOSAPI -->|"Delivers Output via"| Callback
    Callback -->|"Delivers result to"| UserInput
```

Sources:
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h:39-123]()
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.mm:77-152]()

# Summary Diagram: Source Files and Build Targets Relation in iOS LLM Inference

```mermaid
graph TD
    TaskRunnerH["MPPTaskRunner.h\n(mediapipe/tasks/ios/core/sources)"]
    TaskRunnerMM["MPPTaskRunner.mm\n(mediapipe/tasks/ios/core/sources)"]
    TaskInfoH["MPPTaskInfo.h\n(mediapipe/tasks/ios/core/sources)"]
    TaskInfoMM["MPPTaskInfo.mm\n(mediapipe/tasks/ios/core/sources)"]
    BuildFile["mediapipe/tasks/ios/BUILD"]
    IOSBuildScript["mediapipe/tasks/ios/build_ios_framework.sh"]
    Frameworks["XCFrameworks\n(MediaPipeTasksText, MediaPipeTasksGenAI)"]
    NativeBackends["XNNPACK + Metal Delegates\n(Deps in build file)"]

    TaskRunnerH --> TaskRunnerMM
    TaskInfoH --> TaskInfoMM
    TaskRunnerMM --> BuildFile
    TaskInfoMM --> BuildFile
    BuildFile --> NativeBackends
    BuildFile --> Frameworks
    IOSBuildScript --> Frameworks
```

Sources:
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h]()
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm]()
- [mediapipe/tasks/ios/BUILD:40-49]()
- [mediapipe/tasks/ios/build_ios_framework.sh:100-114]()

---

# Conclusion

The iOS LLM Inference implementation in MediaPipe utilizes an Objective-C API surface that abstracts a robust C++ task runner backend executing MediaPipe graphs specialized for LLM inference. The system efficiently combines CPU and GPU delegates for accelerated model inference and manages graph execution with flow limiting to ensure stable application performance. Built as modular frameworks and distributed through CocoaPods, it enables straightforward integration of state-of-the-art LLM capabilities into iOS applications.

---

# Sources

- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.h:39-123]()
- [mediapipe/tasks/ios/core/sources/MPPTaskRunner.mm:50-117]()
- [mediapipe/tasks/ios/core/sources/MPPTaskInfo.mm:31-163]()
- [mediapipe/tasks/ios/BUILD:40-49]()
- [mediapipe/tasks/ios/build_ios_framework.sh:100-147]()
- [mediapipe/tasks/ios/ios_build_rules.bzl:133-187]()

---

# Page: Web LLM Inference

# Web LLM Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/gpu/webgpu/BUILD](mediapipe/gpu/webgpu/BUILD)
- [mediapipe/gpu/webgpu/image_to_tensor_converter_webgpu_texture.cc](mediapipe/gpu/webgpu/image_to_tensor_converter_webgpu_texture.cc)
- [mediapipe/gpu/webgpu/tensor_webgpu_texture_view.cc](mediapipe/gpu/webgpu/tensor_webgpu_texture_view.cc)
- [mediapipe/gpu/webgpu/webgpu_device_registration.cc](mediapipe/gpu/webgpu/webgpu_device_registration.cc)
- [mediapipe/gpu/webgpu/webgpu_device_registration.h](mediapipe/gpu/webgpu/webgpu_device_registration.h)
- [mediapipe/gpu/webgpu/webgpu_service.cc](mediapipe/gpu/webgpu/webgpu_service.cc)
- [mediapipe/gpu/webgpu/webgpu_service.h](mediapipe/gpu/webgpu/webgpu_service.h)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.cc](mediapipe/gpu/webgpu/webgpu_shader_calculator.cc)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.h](mediapipe/gpu/webgpu/webgpu_shader_calculator.h)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.proto](mediapipe/gpu/webgpu/webgpu_shader_calculator.proto)
- [mediapipe/gpu/webgpu/webgpu_texture_buffer.cc](mediapipe/gpu/webgpu/webgpu_texture_buffer.cc)
- [mediapipe/gpu/webgpu/webgpu_texture_buffer.h](mediapipe/gpu/webgpu/webgpu_texture_buffer.h)
- [mediapipe/gpu/webgpu/webgpu_texture_view.h](mediapipe/gpu/webgpu/webgpu_texture_view.h)
- [mediapipe/gpu/webgpu/webgpu_utils.cc](mediapipe/gpu/webgpu/webgpu_utils.cc)
- [mediapipe/gpu/webgpu/webgpu_utils.h](mediapipe/gpu/webgpu/webgpu_utils.h)
- [mediapipe/tasks/web/core/task_runner_options.d.ts](mediapipe/tasks/web/core/task_runner_options.d.ts)
- [mediapipe/tasks/web/core/task_runner_test_utils.ts](mediapipe/tasks/web/core/task_runner_test_utils.ts)
- [mediapipe/tasks/web/genai/index.ts](mediapipe/tasks/web/genai/index.ts)
- [mediapipe/tasks/web/genai/llm_inference/BUILD](mediapipe/tasks/web/genai/llm_inference/BUILD)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_test.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference_test.ts)
- [mediapipe/tasks/web/genai/llm_inference/model_loading_utils.ts](mediapipe/tasks/web/genai/llm_inference/model_loading_utils.ts)
- [mediapipe/tasks/web/genai/llm_inference/proto/BUILD](mediapipe/tasks/web/genai/llm_inference/proto/BUILD)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_gpu_calculator.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_gpu_calculator.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_inference_graph_options.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_inference_graph_options.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/transformer_params.proto](mediapipe/tasks/web/genai/llm_inference/proto/transformer_params.proto)
- [mediapipe/web/graph_runner/BUILD](mediapipe/web/graph_runner/BUILD)
- [mediapipe/web/graph_runner/graph_runner.ts](mediapipe/web/graph_runner/graph_runner.ts)
- [mediapipe/web/graph_runner/graph_runner_api.d.ts](mediapipe/web/graph_runner/graph_runner_api.d.ts)
- [mediapipe/web/graph_runner/graph_runner_factory_api.d.ts](mediapipe/web/graph_runner/graph_runner_factory_api.d.ts)
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts](mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts)
- [mediapipe/web/graph_runner/graph_runner_streaming_reader.ts](mediapipe/web/graph_runner/graph_runner_streaming_reader.ts)
- [mediapipe/web/graph_runner/listener_types.d.ts](mediapipe/web/graph_runner/listener_types.d.ts)
- [mediapipe/web/graph_runner/platform_utils.test.ts](mediapipe/web/graph_runner/platform_utils.test.ts)
- [mediapipe/web/graph_runner/platform_utils.ts](mediapipe/web/graph_runner/platform_utils.ts)
- [mediapipe/web/graph_runner/run_script_helper.ts.template](mediapipe/web/graph_runner/run_script_helper.ts.template)
- [mediapipe/web/graph_runner/wasm_module.d.ts](mediapipe/web/graph_runner/wasm_module.d.ts)

</details>



## Purpose and Scope

This document details the Web LLM Inference implementation in MediaPipe (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:1-187]()`), enabling Large Language Models (LLMs) to execute directly inside web browsers leveraging WebAssembly (Wasm) and WebGPU. It covers the core `LlmInference` class, `StreamingReader` model loading utility, model format detection, WebGPU resource configuration, and multi-modal support for text, vision, and audio.

---

## Architecture Overview

Web LLM Inference combines the MediaPipe framework with specialized browser execution components:
- **WebAssembly**: Manages cross-platform native bindings (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:118-159]()`).
- **WebGPU**: Accelerates tensor computations via hardware-backed GPU contexts (`[mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:25-39]()`).
- **StreamingReader**: Provides memory-efficient incremental streaming of model weights directly into the WASM heap (`[mediapipe/web/graph_runner/graph_runner_streaming_reader.ts:20-50]()`).
- **Multi-modal Support**: Handles text, images, and audio prompts (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:18-87]()`).

### Bridging Conceptual Blocks to Code Entities

```mermaid
flowchart TD
    subgraph "Application_Layer"
        App["Web Application"]
    end
    
    subgraph "MediaPipe_Tasks_Layer"
        LlmInference["LlmInference Class\n(mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)"]
    end
    
    subgraph "Core_Implementation_Layer"
        LlmGraphRunner["LlmGraphRunner\n(mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)"]
        TaskRunner["TaskRunner\n(tasks/web/core/task_runner.ts)"]
        WebGpuSupport["SupportWebGpu Mixin\n(web/graph_runner/graph_runner_webgpu.ts)"]
        StreamingReader["SupportStreamingReader Mixin\n(web/graph_runner/graph_runner_streaming_reader.ts)"]
        WasmFileReference["SupportWasmFileReference Mixin\n(web/graph_runner/graph_runner_wasm_file_reference.ts)"]
    end
    
    subgraph "Execution_and_Model_Resources_Layer"
        WebGpuDevice["GPUDevice (WebGPU API)"]
        ModelLoader["StreamingReader\n(web/graph_runner/graph_runner_streaming_reader.ts)"]
        Tokenizer["TokenizerCalculator\n(proto/tokenizer_calculator_pb.ts)"]
        InferenceModule["WasmLlmInferenceModule\n(web/graph_runner/graph_runner_llm_inference_lib.ts)"]
        Detokenizer["DetokenizerCalculator\n(proto/detokenizer_calculator_pb.ts)"]
    end

    App -->|"invokes"| LlmInference
    LlmInference -->|extends| TaskRunner
    LlmInference -->|has-a| LlmGraphRunner
    LlmGraphRunner -->|inherits mixins| WebGpuSupport
    WebGpuSupport --> StreamingReader
    StreamingReader --> WasmFileReference
    LlmGraphRunner -->|manages| WebGpuDevice
    LlmGraphRunner -->|loads via| ModelLoader
    LlmInference -->|interfaces| Tokenizer
    InferenceModule -->|generates tokens| Detokenizer
    Detokenizer -->|results| LlmInference
    LlmInference -->|return output| App
```

*This diagram maps high-level conceptual subsystems to specific files and classes within the MediaPipe codebase.*

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:85-95]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:168-169]()  
- [mediapipe/tasks/web/core/task_runner.ts:90-112]()

---

## Class Hierarchy and Data Flow

The architecture composes TypeScript mixins over base graph runners (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:90-95]()`) to modularly extend capability.

```mermaid
classDiagram
    class TaskRunner {
        +createInstance()
        +setOptions()
        +applyOptions()
    }
    
    class CachedGraphRunner {
    }
    
    class SupportWasmFileReference {
        +addWasmFileReferenceToStream()
    }
    
    class SupportStreamingReader {
        +loadFromReader()
    }
    
    class SupportWebGpu {
        +requestWebGpuDevice()
        +initializeForWebGpu()
    }
    
    class SupportLlmInference {
        +createLlmInferenceEngine()
        +generateResponse()
    }
    
    class LlmGraphRunner {
    }
    
    class LlmInference {
        +createFromOptions()
        +createWebGpuDevice()
        +generateResponse()
        +generateResponses()
        +sizeInTokens()
    }

    TaskRunner <|-- LlmInference
    CachedGraphRunner <|-- SupportWasmFileReference
    SupportWasmFileReference <|-- SupportStreamingReader
    SupportStreamingReader <|-- SupportWebGpu
    SupportWebGpu <|-- SupportLlmInference
    SupportLlmInference <|-- LlmGraphRunner
    LlmInference *-- LlmGraphRunner
```

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:85-95]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:168-180]()  
- [mediapipe/tasks/web/core/task_runner.ts:90-112]()

---

## Implementation Details

### LlmInference Class

The `LlmInference` class (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-187]()`) exposes the public API for LLM inference. It manages `LlmInferenceGraphOptions` (`[mediapipe/tasks/web/genai/llm_inference/proto/llm_inference_graph_options.proto:26-57]()`) and `SamplerParameters`.

- **Model Formats**: Detects model structures (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:57-62]()`) for raw `.llm` or converted `.task` files.
- **StreamingReader**: Feeds model binary chunks directly into the WASM runtime memory (`[mediapipe/web/graph_runner/graph_runner_streaming_reader.ts:20-50]()`).
- **WebGPU Buffer Limits**: Recommends `524,550,144` bytes for maximum storage buffer bindings to support models like Gemma 2B or Falcon with int8 quantization (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:116-120]()`).

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-187]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:49-116]()

---

### StreamingReader for Model Loading

Large models are ingested via `ReadableStreamDefaultReader` (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:205-211]()`), writing directly into WASM heap buffers without duplicating the entire payload in JavaScript memory space.

Sources:  
- [mediapipe/web/graph_runner/graph_runner_streaming_reader.ts:20-50]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:200-220]()

---

### Multi-Modal Support

Prompts support mixing text, images, and audio (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:59-66]()`). Each image is budgeted at approximately 260 tokens (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:16]()`). Type guards `instanceOfImage()` and `instanceOfAudio()` validate payload structures at runtime (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:28-46]()`).

```typescript
export type PromptPart = string | Image | Audio;
export type Prompt = PromptPart | PromptPart[];
```

Sources:  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:18-66]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-190]()

---

## API Reference

### LlmInference Methods and Options

| Method / Option | Description |
| --- | --- |
| `createFromOptions(wasmFileset, options)` | Asynchronously initializes the inference task. |
| `generateResponse(prompt, listener)` | Generates a single text response with optional streaming callback tokens. |
| `generateResponses(prompt, numResponses, listener)` | Generates multiple candidate responses in parallel. |
| `sizeInTokens(text)` | Computes token count via the embedded tokenizer (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:122]()`). |
| `createWebGpuDevice()` | Requests a performance-optimized `GPUDevice` instance (`[mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:25-31]()`). |

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-187]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:44-116]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:118-159]()

---

## Summary of Data Flow for LLM Inference on Web

```mermaid
sequenceDiagram
    participant App as "Web Application"
    participant LlmInference as "LlmInference (JS API)"
    participant LlmGraphRunner as "LlmGraphRunner (Graph Runner)"
    participant StreamingReader as "StreamingReader (Model Loader)"
    participant WasmModule as "WasmLlmInferenceModule"
    participant Tokenizer as "Tokenizer Calculator"
    participant Detokenizer as "Detokenizer Calculator"
    participant WebGPU as "GPUDevice (WebGPU API)"

    App->>LlmInference: "createFromOptions(wasmFileset, options)"
    LlmInference->>LlmGraphRunner: "initialize and load model"
    LlmGraphRunner->>StreamingReader: "stream model from network/file"
    StreamingReader->>WasmModule: "write model bytes in WASM heap"
    LlmInference->>LlmInference: "configure sampler and params"

    App->>LlmInference: "generateResponse(prompt)"
    LlmInference->>Tokenizer: "tokenize input text and modalities"
    LlmInference->>WasmModule: "run inference with tokens (uses WebGPU)"
    WasmModule-->>Detokenizer: "generate text tokens"
    Detokenizer-->>LlmInference: "detokenized string output"
    LlmInference-->>App: "return generated text response"
```

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts]()  
- [mediapipe/web/graph_runner/graph_runner_streaming_reader.ts]()

---

# Page: Android LLM Inference

# Android LLM Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/PromptTemplates.java](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/PromptTemplates.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/jni/proto/llm_options.proto](mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/jni/proto/llm_options.proto)

</details>



This page documents the Android implementation of Large Language Model (LLM) inference in MediaPipe. It covers the Java API architecture, session management, native engine integration, and model configuration including LoRA (Low-Rank Adaptation) support.

> [!IMPORTANT]
> The `LlmInference` Java API is deprecated in favor of **LiteRT LM**. For new projects, refer to the [LiteRT LM repository](https://github.com/google-ai-edge/LiteRT-LM). [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:17-20]()

## Overview

The Android LLM inference system provides a high-level Java wrapper around MediaPipe's GenAI C++ engine. It supports synchronous and asynchronous text-to-text processing, multi-modal inputs (including images and audio), and LoRA model adaptation for GPU-based inference.

### System Architecture

The Android Java API consists of three primary layers:

- **Public API Layer:** Contains user-facing classes like `LlmInference` and `LlmInferenceSession` which provide easy-to-use methods for generating model responses.
- **Internal Task Management:** `LlmTaskRunner` handles sessions and JNI calls bridging Java and native code.
- **Native JNI Engine:** `llm_inference_engine_jni` is the native library implementing the actual inference.

**Diagram: Android LLM Java Entity Map**

```mermaid
graph TD
    subgraph "Public_API_Layer"
        LlmInf["LlmInference"]
        LlmSess["LlmInferenceSession"]
    end

    subgraph "Internal_Task_Management"
        LlmTR["LlmTaskRunner"]
        LlmS["LlmTaskRunner.LlmSession"]
        JNI["llm_inference_engine_jni"]
    end

    subgraph "Data_Flow"
        Prompt["InputText_MPImage_Audio"]
        Response["LlmResponseContext"]
    end

    LlmInf -- "owns" --> LlmTR
    LlmSess -- "wraps" --> LlmS
    LlmTR -- "calls" --> JNI
    LlmSess -- "addQueryChunk()" --> LlmTR
    LlmTR -- "nativePredict()" --> Response
    Prompt -- "fed to" --> LlmSess
```

Sources:  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:21-46](),  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:39-42](),  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:29-36]()

## Key Classes and Implementation

### LlmInference

`LlmInference` serves as the main entry point for LLM inference on Android. It manages the lifecycle of the underlying `LlmTaskRunner` and provides convenient methods for stateless, synchronous, and asynchronous text inference.

- **Initialization:** Use `LlmInference.createFromOptions(Context, LlmInferenceOptions)` to create an instance configuring model path, backend, and other options. This method builds protobuf model settings and initializes the internal JNI engine. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:49-96]()
- **Implicit Sessions:** It maintains an atomic reference to an implicit `LlmInferenceSession` used in single-inference calls such as `generateResponse(String)` which creates a new session on each call. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:39-43]()
- **JNI Integration:** Loads the native JNI library `llm_inference_engine_jni` on class loading. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:44-46]()

```java
public static LlmInference createFromOptions(Context context, LlmInferenceOptions options);
public String generateResponse(String inputText);
public ListenableFuture<String> generateResponseAsync(String inputText);
```

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:22-146]()

### LlmInferenceSession

`LlmInferenceSession` encapsulates a persistent conversational session supporting incremental input, context caching, and multi-modal data insertion (text, images, audio).

- **Stateful Session:** Multiple input chunks can be added via `addQueryChunk(String)` before generating a response. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:119-122]()
- **Multi-modal Support:** Supports adding `MPImage` inputs and raw audio bytes for vision or audio modalities if enabled. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:130-146]()
- **LoRA Adaptation:** Allows specifying a LoRA path in session options for model fine-tuning on GPU backends. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:76-80]()
- **Synchronous and Asynchronous Execution:** Methods exist for blocking and non-blocking response generation with support for partial result callbacks. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:158-163]()

```java
public void addQueryChunk(String inputText);
public void addImage(MPImage image);
public void addAudio(byte[] audioData);
public String generateResponse();
public ListenableFuture<String> generateResponseAsync();
```

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:29-163]()

### LlmTaskRunner

`LlmTaskRunner` is an internal class that bridges the Java API and native C++ inference engine via JNI.

- **Engine and Session Management:** Creates the native inference engine and sessions using serialized protobuf settings. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:163-171]()
- **Native Methods:** Defines JNI bindings to create sessions, add query chunks, images, and audio, and to perform synchronous/asynchronous predictions. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:39-146]()
- **Image Conversion:** Converts MediaPipe’s `MPImage` to native bitmap handles for input to the native engine. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:179-182]()
- **Thread Safety:** Uses an atomic lock to serialize access ensuring no concurrent inference calls corrupt state. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:41-41]()

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:39-146]()

## Data Flow and JNI Integration

The typical inference flow from application code down to native inference engine is:

**Diagram: JNI and Native Inference Data Flow**

```mermaid
sequenceDiagram
    participant App as "Android_Application"
    participant JavaAPI as "LlmInferenceSession"
    participant Runner as "LlmTaskRunner"
    participant JNI as "llm_inference_engine_jni"

    App->>JavaAPI: "addQueryChunk('Hello')"
    JavaAPI->>Runner: "addQueryChunk(session, 'Hello')"
    Runner->>JNI: "nativeAddQueryChunk(sessionHandle, 'Hello')"
    
    App->>JavaAPI: "generateResponseAsync()"
    JavaAPI->>Runner: "predictAsync(session)"
    Runner->>JNI: "nativePredictAsync(sessionHandle, callbackHandle)"
    
    Note over JNI: "Engine generates tokens asynchronously"
    
    JNI-->>Runner: "onProgress(responseBytes)"
    Runner->>JavaAPI: "parseResponse(responseBytes)"
    JavaAPI-->>App: "ProgressListener.onProgress(token)"
```

- The API user calls `addQueryChunk()` on the session which forwards to `LlmTaskRunner.nativeAddQueryChunk`.
- When response generation is requested asynchronously, `LlmTaskRunner.nativePredictAsync` is invoked passing a callback handle.
- The native engine streams tokens to the Java listener via JNI callbacks.
- The Java layer parses the protobuf bytes into `LlmResponseContext` objects and notifies application listeners of partial and final results.

Sources:  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:114-122](),  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmTaskRunner.java:174-176](),  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:55-57]()

## Configuration and Backend Support

The Android LLM APIs expose configuration options controlling backend selection, sampling parameters, LoRA model ranks, and multi-modal support.

| Feature                  | Code Entity / Enum                                     | Description                                                                                         |
|--------------------------|-------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| **Backend**              | `LlmInference.Backend` enum                            | `CPU`, `GPU`, or `DEFAULT` backend selection. Controls hardware used for inference.                  |
| **Sampling Parameters**  | `LlmInferenceSessionOptions` fields                    | Parameters like `topK`, `topP`, `temperature`, and `randomSeed` that tune token sampling behavior.   |
| **LoRA Support**         | `LlmModelSettings.supportedLoraRanks`                  | The list of LoRA ranks supported by the model and `LlmSessionConfig.loraPath` to load LoRA at runtime. |
| **Vision & Audio Models** | VisionModelOptions & AudioModelOptions embedded in `LlmInferenceOptions` | Paths for additional vision encoder/adapter and audio model inputs for multi-modal inference. |

LoRA is currently supported only on GPU models and allows injecting adaptation weights at session creation time. These options are constructed via protobuf builders internally.

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:51-60](), [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInferenceSession.java:69-106](), [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/jni/proto/llm_options.proto:23-157]()

## Build System (AAR Packaging)

MediaPipe packages the entire Android LLM inference system as an AAR for easy integration.

- **JNI Library:** The native inference engine is compiled and packaged as `llm_inference_engine_jni` shared library. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD:22-26]()
- **Java Sources and Protos:** The `tasks_genai_aar_library` compiles Java sources and proto-generated Java classes for LLM options and response context. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD:28-53]()
- **AAR Build Macro:** Bazel macro `mediapipe_build_aar_with_jni` combines the JNI library and Java code into a single `.aar` artifact named `tasks_genai`. [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD:55-58]()

Sources:  
[mediapipe/tasks/java/com/google/mediapipe/tasks/genai/BUILD]()

---

# Page: Text Tasks

# Text Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/java/com/google/mediapipe/framework/MediaPipeException.java](mediapipe/java/com/google/mediapipe/framework/MediaPipeException.java)
- [mediapipe/tasks/c/components/containers/BUILD](mediapipe/tasks/c/components/containers/BUILD)
- [mediapipe/tasks/c/components/containers/category.h](mediapipe/tasks/c/components/containers/category.h)
- [mediapipe/tasks/c/components/containers/category_converter.cc](mediapipe/tasks/c/components/containers/category_converter.cc)
- [mediapipe/tasks/c/components/containers/category_converter.h](mediapipe/tasks/c/components/containers/category_converter.h)
- [mediapipe/tasks/c/components/containers/category_converter_test.cc](mediapipe/tasks/c/components/containers/category_converter_test.cc)
- [mediapipe/tasks/c/components/containers/classification_result.h](mediapipe/tasks/c/components/containers/classification_result.h)
- [mediapipe/tasks/c/components/containers/classification_result_converter.cc](mediapipe/tasks/c/components/containers/classification_result_converter.cc)
- [mediapipe/tasks/c/components/containers/classification_result_converter.h](mediapipe/tasks/c/components/containers/classification_result_converter.h)
- [mediapipe/tasks/c/components/containers/classification_result_converter_test.cc](mediapipe/tasks/c/components/containers/classification_result_converter_test.cc)
- [mediapipe/tasks/c/components/processors/BUILD](mediapipe/tasks/c/components/processors/BUILD)
- [mediapipe/tasks/c/components/processors/classifier_options.h](mediapipe/tasks/c/components/processors/classifier_options.h)
- [mediapipe/tasks/c/components/processors/classifier_options_converter.cc](mediapipe/tasks/c/components/processors/classifier_options_converter.cc)
- [mediapipe/tasks/c/components/processors/classifier_options_converter.h](mediapipe/tasks/c/components/processors/classifier_options_converter.h)
- [mediapipe/tasks/c/core/BUILD](mediapipe/tasks/c/core/BUILD)
- [mediapipe/tasks/c/text/text_classifier/BUILD](mediapipe/tasks/c/text/text_classifier/BUILD)
- [mediapipe/tasks/c/text/text_classifier/text_classifier.cc](mediapipe/tasks/c/text/text_classifier/text_classifier.cc)
- [mediapipe/tasks/c/text/text_classifier/text_classifier.h](mediapipe/tasks/c/text/text_classifier/text_classifier.h)
- [mediapipe/tasks/c/text/text_classifier/text_classifier_test.cc](mediapipe/tasks/c/text/text_classifier/text_classifier_test.cc)
- [mediapipe/tasks/cc/text/text_classifier/BUILD](mediapipe/tasks/cc/text/text_classifier/BUILD)
- [mediapipe/tasks/cc/text/text_classifier/text_classifier_test.cc](mediapipe/tasks/cc/text/text_classifier/text_classifier_test.cc)
- [mediapipe/tasks/cc/text/text_embedder/BUILD](mediapipe/tasks/cc/text/text_embedder/BUILD)
- [mediapipe/tasks/cc/text/text_embedder/graph_text_embedder_executor.cc](mediapipe/tasks/cc/text/text_embedder/graph_text_embedder_executor.cc)
- [mediapipe/tasks/cc/text/text_embedder/graph_text_embedder_executor.h](mediapipe/tasks/cc/text/text_embedder/graph_text_embedder_executor.h)
- [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc](mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc)
- [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.h](mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.h)
- [mediapipe/tasks/cc/text/text_embedder/proto/BUILD](mediapipe/tasks/cc/text/text_embedder/proto/BUILD)
- [mediapipe/tasks/cc/text/text_embedder/proto/text_embedder_graph_options.proto](mediapipe/tasks/cc/text/text_embedder/proto/text_embedder_graph_options.proto)
- [mediapipe/tasks/cc/text/text_embedder/text_embedder.cc](mediapipe/tasks/cc/text/text_embedder/text_embedder.cc)
- [mediapipe/tasks/cc/text/text_embedder/text_embedder.h](mediapipe/tasks/cc/text/text_embedder/text_embedder.h)
- [mediapipe/tasks/cc/text/text_embedder/text_embedder_executor.h](mediapipe/tasks/cc/text/text_embedder/text_embedder_executor.h)
- [mediapipe/tasks/cc/text/text_embedder/text_embedder_graph.cc](mediapipe/tasks/cc/text/text_embedder/text_embedder_graph.cc)
- [mediapipe/tasks/cc/text/text_embedder/text_embedder_test.cc](mediapipe/tasks/cc/text/text_embedder/text_embedder_test.cc)
- [mediapipe/tasks/cc/vision/image_embedder/BUILD](mediapipe/tasks/cc/vision/image_embedder/BUILD)
- [mediapipe/tasks/cc/vision/image_embedder/graph_image_embedder_executor.cc](mediapipe/tasks/cc/vision/image_embedder/graph_image_embedder_executor.cc)
- [mediapipe/tasks/cc/vision/image_embedder/graph_image_embedder_executor.h](mediapipe/tasks/cc/vision/image_embedder/graph_image_embedder_executor.h)
- [mediapipe/tasks/cc/vision/image_embedder/image_embedder.cc](mediapipe/tasks/cc/vision/image_embedder/image_embedder.cc)
- [mediapipe/tasks/cc/vision/image_embedder/image_embedder.h](mediapipe/tasks/cc/vision/image_embedder/image_embedder.h)
- [mediapipe/tasks/cc/vision/image_embedder/image_embedder_executor.h](mediapipe/tasks/cc/vision/image_embedder/image_embedder_executor.h)
- [mediapipe/tasks/cc/vision/image_embedder/image_embedder_test.cc](mediapipe/tasks/cc/vision/image_embedder/image_embedder_test.cc)
- [mediapipe/tasks/cc/vision/image_embedder/litert_lm_image_embedder_executor.cc](mediapipe/tasks/cc/vision/image_embedder/litert_lm_image_embedder_executor.cc)
- [mediapipe/tasks/cc/vision/image_embedder/litert_lm_image_embedder_executor.h](mediapipe/tasks/cc/vision/image_embedder/litert_lm_image_embedder_executor.h)
- [mediapipe/tasks/ios/text/text_classifier/BUILD](mediapipe/tasks/ios/text/text_classifier/BUILD)
- [mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifier.h](mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifier.h)
- [mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifier.mm](mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifier.mm)
- [mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifierOptions.h](mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifierOptions.h)
- [mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifierOptions.m](mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifierOptions.m)
- [mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifierResult.h](mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifierResult.h)
- [mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifierResult.m](mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifierResult.m)
- [mediapipe/tasks/ios/text/text_classifier/utils/BUILD](mediapipe/tasks/ios/text/text_classifier/utils/BUILD)
- [mediapipe/tasks/ios/text/text_classifier/utils/sources/MPPTextClassifierOptions+Helpers.h](mediapipe/tasks/ios/text/text_classifier/utils/sources/MPPTextClassifierOptions+Helpers.h)
- [mediapipe/tasks/ios/text/text_classifier/utils/sources/MPPTextClassifierOptions+Helpers.mm](mediapipe/tasks/ios/text/text_classifier/utils/sources/MPPTextClassifierOptions+Helpers.mm)
- [mediapipe/tasks/ios/text/text_classifier/utils/sources/MPPTextClassifierResult+Helpers.h](mediapipe/tasks/ios/text/text_classifier/utils/sources/MPPTextClassifierResult+Helpers.h)
- [mediapipe/tasks/ios/text/text_classifier/utils/sources/MPPTextClassifierResult+Helpers.mm](mediapipe/tasks/ios/text/text_classifier/utils/sources/MPPTextClassifierResult+Helpers.mm)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/text/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/languagedetector/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/text/languagedetector/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/languagedetector/LanguageDetector.java](mediapipe/tasks/java/com/google/mediapipe/tasks/text/languagedetector/LanguageDetector.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/languagedetector/LanguageDetectorResult.java](mediapipe/tasks/java/com/google/mediapipe/tasks/text/languagedetector/LanguageDetectorResult.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/languagedetector/LanguagePrediction.java](mediapipe/tasks/java/com/google/mediapipe/tasks/text/languagedetector/LanguagePrediction.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedder.java](mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedder.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedderExecutor.java](mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedderExecutor.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedderGraphExecutorImpl.java](mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedderGraphExecutorImpl.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedderResult.java](mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedderResult.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imageembedder/ImageEmbedder.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imageembedder/ImageEmbedder.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imageembedder/ImageEmbedderExecutor.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imageembedder/ImageEmbedderExecutor.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imageembedder/ImageEmbedderGraphExecutorImpl.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imageembedder/ImageEmbedderGraphExecutorImpl.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/languagedetector/BUILD](mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/languagedetector/BUILD)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/languagedetector/LanguageDetectorTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/languagedetector/LanguageDetectorTest.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/textembedder/BUILD](mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/textembedder/BUILD)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/textembedder/TextEmbedderTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/text/textembedder/TextEmbedderTest.java)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/imageembedder/ImageEmbedderTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/imageembedder/ImageEmbedderTest.java)
- [mediapipe/tasks/python/core/BUILD](mediapipe/tasks/python/core/BUILD)
- [mediapipe/tasks/python/core/async_result_dispatcher.py](mediapipe/tasks/python/core/async_result_dispatcher.py)
- [mediapipe/tasks/python/core/mediapipe_c_bindings.py](mediapipe/tasks/python/core/mediapipe_c_bindings.py)
- [mediapipe/tasks/python/core/mediapipe_c_utils.py](mediapipe/tasks/python/core/mediapipe_c_utils.py)
- [mediapipe/tasks/python/core/serial_dispatcher.py](mediapipe/tasks/python/core/serial_dispatcher.py)
- [mediapipe/tasks/python/test/core/BUILD](mediapipe/tasks/python/test/core/BUILD)
- [mediapipe/tasks/python/test/core/async_result_dispatcher_test.py](mediapipe/tasks/python/test/core/async_result_dispatcher_test.py)
- [mediapipe/tasks/python/test/core/mediapipe_c_utils_test.py](mediapipe/tasks/python/test/core/mediapipe_c_utils_test.py)
- [mediapipe/tasks/python/test/core/serial_dispatcher_test.py](mediapipe/tasks/python/test/core/serial_dispatcher_test.py)
- [mediapipe/tasks/python/test/text/BUILD](mediapipe/tasks/python/test/text/BUILD)
- [mediapipe/tasks/python/test/text/language_detector_test.py](mediapipe/tasks/python/test/text/language_detector_test.py)
- [mediapipe/tasks/python/test/text/text_classifier_test.py](mediapipe/tasks/python/test/text/text_classifier_test.py)
- [mediapipe/tasks/python/test/text/text_embedder_test.py](mediapipe/tasks/python/test/text/text_embedder_test.py)
- [mediapipe/tasks/python/text/BUILD](mediapipe/tasks/python/text/BUILD)
- [mediapipe/tasks/python/text/language_detector.py](mediapipe/tasks/python/text/language_detector.py)
- [mediapipe/tasks/python/text/text_classifier.py](mediapipe/tasks/python/text/text_classifier.py)
- [mediapipe/tasks/python/text/text_embedder.py](mediapipe/tasks/python/text/text_embedder.py)
- [mediapipe/tasks/python/text/text_proofreader.py](mediapipe/tasks/python/text/text_proofreader.py)
- [mediapipe/tasks/python/text/text_summarizer.py](mediapipe/tasks/python/text/text_summarizer.py)
- [mediapipe/tasks/python/vision/core/BUILD](mediapipe/tasks/python/vision/core/BUILD)
- [mediapipe/tasks/python/vision/core/vision_task_running_mode.py](mediapipe/tasks/python/vision/core/vision_task_running_mode.py)
- [mediapipe/tasks/python/vision/interactive_segmenter.py](mediapipe/tasks/python/vision/interactive_segmenter.py)

</details>



## Purpose and Scope
This page documents the text-related tasks in MediaPipe, detailing the implementation and usage of **TextClassifier**, **TextEmbedder**, **LanguageDetector**, text summarizers, text proofreaders, and LiteRT-LM executors. These tasks provide high-level APIs for natural language processing functionalities across C++, Python, C, Java, and iOS.

---

## 1. Overview

The **Text Tasks** suite enables processing textual input with machine learning models in a cross-platform manner. Each task is designed as a self-contained component adhering to MediaPipe's modular architecture, implemented as calculators and executors in C++ and exposed to multiple language interfaces.

The core tasks include:
- **TextClassifier**: Assigns one or more labels to the input text based on a classification model [mediapipe/tasks/cc/text/text_classifier/text_classifier.h:1-27]().
- **TextEmbedder**: Generates vector embeddings representing semantic features of input texts, supporting both standard graph execution and LiteRT-LM backends [mediapipe/tasks/cc/text/text_embedder/text_embedder.h:1-50](), [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:68-121]().
- **LanguageDetector**: Identifies the language of a given text input [mediapipe/tasks/python/text/language_detector.py:1-50]().
- **TextSummarizer & TextProofreader**: High-level GenAI/text tasks exposing summarization and proofreading capabilities [mediapipe/tasks/python/text/BUILD:75-101]().

Sources:
- [mediapipe/tasks/cc/text/text_classifier/text_classifier.h:1-27]()
- [mediapipe/tasks/cc/text/text_embedder/text_embedder.h:1-50]()
- [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:68-121]()
- [mediapipe/tasks/python/text/language_detector.py:1-50]()
- [mediapipe/tasks/python/text/BUILD:75-101]()

---

## 2. TextClassifier

### 2.1 Purpose and Input/Output
The `TextClassifier` task applies a text classification model to input strings, outputting predictions with category labels and scores.

- **Supported Model Input Tensors:**
  - **kTfLiteInt32**: Typically 3 input tensors (`"ids"`, `"mask"`, and `"segment_ids"`) representing token IDs for BERT-style models, or 1 input tensor for regex models.
  - **kTfLiteString**: Single input tensor containing raw input text.

- **Output Tensors:**
  - Floating-point or boolean arrays representing scores per category.

### 2.2 Key Classes and Functions
- **C++ Core:** `TextClassifier` interface providing creation and classification methods [mediapipe/tasks/cc/text/text_classifier/text_classifier.h:1-27]().
- **Python API:** `TextClassifier` class to load model and classify input text [mediapipe/tasks/python/text/text_classifier.py:125-168]().
- **Java API:** `TextClassifier` and `TextClassifierResult` under `com.google.mediapipe.tasks.text.textclassifier` [mediapipe/tasks/java/com/google/mediapipe/tasks/text/BUILD:21-40]().
- **iOS API:** Objective-C classes `MPPTextClassifier` and configuration via `MPPTextClassifierOptions` [mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifier.h:1-40]().

Sources:
- [mediapipe/tasks/cc/text/text_classifier/text_classifier.h:1-27]()
- [mediapipe/tasks/python/text/text_classifier.py:125-168]()
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/BUILD:21-40]()
- [mediapipe/tasks/ios/text/text_classifier/sources/MPPTextClassifier.h:1-40]()

---

## 3. TextEmbedder & LiteRT-LM Executors

### 3.1 Graph-Based Text Embedder Executor (`GraphTextEmbedderExecutor`)
The traditional text embedder executor constructs a MediaPipe calculator graph (`TextEmbedderGraph`) containing preprocessing, TFLite inference via `InferenceCalculator`, and postprocessing steps like L2 normalization and quantization [mediapipe/tasks/cc/text/text_embedder/text_embedder_graph.cc:1-149]().

### 3.2 LiteRT-LM Text Embedder Executor (`LiteRtLmTextEmbedderExecutor`)
For LLM-backed embedding engines (such as Embedding Gemma or Gecko models), MediaPipe uses `LiteRtLmTextEmbedderExecutor` [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:68-121](). It wraps `@litert_lm` runtime components (`EmbeddingEngine`, `MemoryMappedFile`) to compute embeddings directly without graph scheduling overhead.

```cpp
absl::StatusOr<TextEmbedderResult> LiteRtLmTextEmbedderExecutor::Embed(absl::string_view text) {
  // Records input arrival via TasksLogger and invokes the embedding engine
  ...
  ABSL_ASSIGN_OR_RETURN(auto response, engine_->ComputeEmbedding(contents, options), ...);
  ...
}
```
*[mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:83-121]()*.

Sources:
- [mediapipe/tasks/cc/text/text_embedder/text_embedder_graph.cc:1-149]()
- [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:68-121]()
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/BUILD:42-71]()

---

## 4. LanguageDetector, Summarizer, and Proofreader

- **LanguageDetector**: Identifies language probabilities from text input using underlying classification tasks [mediapipe/tasks/python/text/language_detector.py:1-73]().
- **TextSummarizer**: Summarizes long-form text inputs using GenAI backend bindings (`text_summarizer.py`) [mediapipe/tasks/python/text/BUILD:76-87]().
- **TextProofreader**: Evaluates and corrects grammatical or stylistic errors in text inputs (`text_proofreader.py`) [mediapipe/tasks/python/text/BUILD:89-101]().

Sources:
- [mediapipe/tasks/python/text/language_detector.py:1-73]()
- [mediapipe/tasks/python/text/BUILD:76-101]()

---

## 5. Architecture and Data Flow Diagrams

### 5.1 Natural Language Space to Code Entity Space
Title: "Mapping Text Task Concepts to Code Entities"
```mermaid
graph TD
  NLP_Classifier["Text Classification Task"] --> Code_TC["mediapipe::tasks::text::text_classifier::TextClassifier"]
  NLP_Embedder["Text Embedding Task"] --> Code_TE["mediapipe::tasks::text::text_embedder::TextEmbedder"]
  NLP_LiteRt["LiteRT-LM Embedding Engine"] --> Code_LLE["mediapipe::tasks::text::text_embedder::LiteRtLmTextEmbedderExecutor"]
  NLP_Lang["Language Detection Task"] --> Code_LD["mediapipe::tasks::python::text::LanguageDetector"]

  Code_TC --> Graph_TC["TextClassifierGraph"]
  Code_TE --> Graph_TE["TextEmbedderGraph"]
  Code_TE --> Exec_LLE["litert::lm::EmbeddingEngine"]
```
Sources:
- [mediapipe/tasks/cc/text/text_classifier/text_classifier.h:1-27]()
- [mediapipe/tasks/cc/text/text_embedder/text_embedder.h:1-50]()
- [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:68-121]()
- [mediapipe/tasks/python/text/language_detector.py:1-50]()

### 5.2 TextEmbedder Execution Routing Flow
Title: "TextEmbedder Runtime Routing"
```mermaid
flowchart TD
  UserCall["TextEmbedder.createFromOptions"] --> CheckModel{Is LiteRT-LM Model?}
  CheckModel -- Yes --> LiteRtExec["TextEmbedderLiteRtLmExecutorImpl / LiteRtLmTextEmbedderExecutor"]
  CheckModel -- No --> GraphExec["TextEmbedderGraphExecutorImpl / TextEmbedderGraph"]
  
  LiteRtExec --> Engine["litert::lm::EmbeddingEngine"]
  GraphExec --> Calc["InferenceCalculator"]
```
Sources:
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedder.java:116-120]()
- [mediapipe/tasks/cc/text/text_embedder/text_embedder.cc:1-119]()
- [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:131-172]()

---

## 6. Summary of Key Classes and Functions

| Task | Language | Key Class / Function | Location |
|---|---|---|---|
| **TextClassifier** | C++ | `TextClassifier::Create` | [mediapipe/tasks/cc/text/text_classifier/text_classifier_test.cc:88-92]() |
| **TextEmbedder** | Python | `TextEmbedder.embed` | [mediapipe/tasks/python/text/text_embedder.py:177-210]() |
| **TextEmbedder** | Java | `TextEmbedder.createFromOptions` | [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedder.java:115-120]() |
| **LiteRtLmEmbedder** | C++ | `LiteRtLmTextEmbedderExecutor::Embed` | [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:83-121]() |
| **LanguageDetector**| Python | `LanguageDetector` | [mediapipe/tasks/python/text/language_detector.py:1-50]() |

Sources:
- [mediapipe/tasks/cc/text/text_classifier/text_classifier_test.cc:88-92]()
- [mediapipe/tasks/python/text/text_embedder.py:177-210]()
- [mediapipe/tasks/java/com/google/mediapipe/tasks/text/textembedder/TextEmbedder.java:115-120]()
- [mediapipe/tasks/cc/text/text_embedder/litert_lm_text_embedder_executor.cc:83-121]()
- [mediapipe/tasks/python/text/language_detector.py:1-50]()

---

# Page: Audio Tasks

# Audio Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/audio/BUILD](mediapipe/calculators/audio/BUILD)
- [mediapipe/calculators/audio/audio_decoder_calculator.cc](mediapipe/calculators/audio/audio_decoder_calculator.cc)
- [mediapipe/calculators/audio/audio_decoder_calculator_test.cc](mediapipe/calculators/audio/audio_decoder_calculator_test.cc)
- [mediapipe/calculators/audio/basic_time_series_calculators.cc](mediapipe/calculators/audio/basic_time_series_calculators.cc)
- [mediapipe/calculators/audio/basic_time_series_calculators_test.cc](mediapipe/calculators/audio/basic_time_series_calculators_test.cc)
- [mediapipe/calculators/audio/mfcc_mel_calculators.cc](mediapipe/calculators/audio/mfcc_mel_calculators.cc)
- [mediapipe/calculators/audio/rational_factor_resample_calculator.cc](mediapipe/calculators/audio/rational_factor_resample_calculator.cc)
- [mediapipe/calculators/audio/rational_factor_resample_calculator.h](mediapipe/calculators/audio/rational_factor_resample_calculator.h)
- [mediapipe/calculators/audio/spectrogram_calculator.cc](mediapipe/calculators/audio/spectrogram_calculator.cc)
- [mediapipe/calculators/audio/spectrogram_calculator.proto](mediapipe/calculators/audio/spectrogram_calculator.proto)
- [mediapipe/calculators/audio/spectrogram_calculator_test.cc](mediapipe/calculators/audio/spectrogram_calculator_test.cc)
- [mediapipe/calculators/audio/stabilized_log_calculator_test.cc](mediapipe/calculators/audio/stabilized_log_calculator_test.cc)
- [mediapipe/calculators/audio/time_series_framer_calculator.cc](mediapipe/calculators/audio/time_series_framer_calculator.cc)
- [mediapipe/calculators/audio/time_series_framer_calculator_benchmark.cc](mediapipe/calculators/audio/time_series_framer_calculator_benchmark.cc)
- [mediapipe/calculators/audio/time_series_framer_calculator_test.cc](mediapipe/calculators/audio/time_series_framer_calculator_test.cc)
- [mediapipe/calculators/core/stream_to_side_packet_calculator.cc](mediapipe/calculators/core/stream_to_side_packet_calculator.cc)
- [mediapipe/calculators/tflite/tflite_tensors_to_classification_calculator.proto](mediapipe/calculators/tflite/tflite_tensors_to_classification_calculator.proto)
- [mediapipe/examples/desktop/youtube8m/README.md](mediapipe/examples/desktop/youtube8m/README.md)
- [mediapipe/examples/desktop/youtube8m/generate_input_sequence_example.py](mediapipe/examples/desktop/youtube8m/generate_input_sequence_example.py)
- [mediapipe/tasks/cc/vision/holistic_landmarker/holistic_pose_tracking.cc](mediapipe/tasks/cc/vision/holistic_landmarker/holistic_pose_tracking.cc)
- [mediapipe/tasks/ios/audio/audio_classifier/BUILD](mediapipe/tasks/ios/audio/audio_classifier/BUILD)
- [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.h](mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.h)
- [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm](mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm)
- [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifierOptions.h](mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifierOptions.h)
- [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifierOptions.m](mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifierOptions.m)
- [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifierResult.h](mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifierResult.h)
- [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifierResult.m](mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifierResult.m)
- [mediapipe/tasks/ios/test/audio/audio_classifier/BUILD](mediapipe/tasks/ios/test/audio/audio_classifier/BUILD)
- [mediapipe/tasks/ios/test/audio/audio_classifier/MPPAudioClassifierTests.mm](mediapipe/tasks/ios/test/audio/audio_classifier/MPPAudioClassifierTests.mm)
- [mediapipe/tasks/ios/test/audio/core/utils/BUILD](mediapipe/tasks/ios/test/audio/core/utils/BUILD)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioFile+TestUtils.h](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioFile+TestUtils.h)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioFile+TestUtils.m](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioFile+TestUtils.m)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/MPPAudioData+TestUtils.h](mediapipe/tasks/ios/test/audio/core/utils/sources/MPPAudioData+TestUtils.h)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/MPPAudioData+TestUtils.m](mediapipe/tasks/ios/test/audio/core/utils/sources/MPPAudioData+TestUtils.m)
- [mediapipe/tasks/ios/test/vision/utils/BUILD](mediapipe/tasks/ios/test/vision/utils/BUILD)
- [mediapipe/tasks/ios/test/vision/utils/sources/MPPImage+TestUtils.h](mediapipe/tasks/ios/test/vision/utils/sources/MPPImage+TestUtils.h)
- [mediapipe/tasks/ios/test/vision/utils/sources/MPPImage+TestUtils.mm](mediapipe/tasks/ios/test/vision/utils/sources/MPPImage+TestUtils.mm)
- [mediapipe/tasks/ios/test/vision/utils/sources/MPPMask+TestUtils.h](mediapipe/tasks/ios/test/vision/utils/sources/MPPMask+TestUtils.h)
- [mediapipe/tasks/ios/test/vision/utils/sources/MPPMask+TestUtils.m](mediapipe/tasks/ios/test/vision/utils/sources/MPPMask+TestUtils.m)
- [mediapipe/tasks/ios/test/vision/utils/sources/parse_proto_utils.cc](mediapipe/tasks/ios/test/vision/utils/sources/parse_proto_utils.cc)
- [mediapipe/tasks/ios/test/vision/utils/sources/parse_proto_utils.h](mediapipe/tasks/ios/test/vision/utils/sources/parse_proto_utils.h)
- [mediapipe/tasks/python/audio/BUILD](mediapipe/tasks/python/audio/BUILD)
- [mediapipe/tasks/python/audio/audio_classifier.py](mediapipe/tasks/python/audio/audio_classifier.py)
- [mediapipe/tasks/python/audio/audio_embedder.py](mediapipe/tasks/python/audio/audio_embedder.py)
- [mediapipe/tasks/python/audio/core/BUILD](mediapipe/tasks/python/audio/core/BUILD)
- [mediapipe/tasks/python/audio/core/__init__.py](mediapipe/tasks/python/audio/core/__init__.py)
- [mediapipe/tasks/python/audio/core/audio_task_running_mode.py](mediapipe/tasks/python/audio/core/audio_task_running_mode.py)
- [mediapipe/tasks/python/components/containers/embedding_result_c.py](mediapipe/tasks/python/components/containers/embedding_result_c.py)
- [mediapipe/tasks/python/test/audio/BUILD](mediapipe/tasks/python/test/audio/BUILD)
- [mediapipe/tasks/python/test/audio/audio_classifier_test.py](mediapipe/tasks/python/test/audio/audio_classifier_test.py)
- [mediapipe/tasks/python/test/audio/core/BUILD](mediapipe/tasks/python/test/audio/core/BUILD)
- [mediapipe/tasks/python/test/audio/core/audio_record_test.py](mediapipe/tasks/python/test/audio/core/audio_record_test.py)
- [mediapipe/tasks/python/test/components/containers/embedding_result_test.py](mediapipe/tasks/python/test/components/containers/embedding_result_test.py)
- [third_party/com_google_audio_tools_fixes.diff](third_party/com_google_audio_tools_fixes.diff)

</details>



This section documents the audio-related functionalities within MediaPipe, focusing on the `AudioClassifier` and `AudioEmbedder` tasks and audio signal processing calculators such as the `SpectrogramCalculator` and `TimeSeriesFramerCalculator`. It covers implementations and usage across Python, C, Java, and iOS APIs, detailing implementation patterns, data flow, and key functions/classes.

---

## 1. Overview

MediaPipe provides a comprehensive audio task API layer built upon its graph-based calculator framework. The primary audio tasks include the **AudioClassifier** and **AudioEmbedder**, which perform classification or feature embedding on audio data either in batch mode (audio clips) or streaming mode (continuous audio input such as from a microphone). Underlying these are several core calculators responsible for preparing and preprocessing audio signals into formats suitable for machine learning inference.

Key audio processing calculators defined in the build targets include:

- **SpectrogramCalculator**: Computes spectrogram representations of audio frames using short-time Fourier transforms (STFT), producing frequency-domain features commonly used in audio classification and recognition [mediapipe/calculators/audio/spectrogram_calculator.cc:43-62]().
- **TimeSeriesFramerCalculator**: Frames input audio time series into overlapping chunks suitable for frequency or feature extraction [mediapipe/calculators/audio/BUILD:110-124]().

Sources: [mediapipe/calculators/audio/BUILD:1-195](), [mediapipe/calculators/audio/spectrogram_calculator.cc:43-62]()

---

## 2. AudioClassifier and AudioEmbedder Tasks

The **AudioClassifier** is a cross-platform MediaPipe task that enables audio classification from raw audio data. It wraps TensorFlow Lite models trained for audio classification and manages audio input, preprocessing, inference execution, and result dispatching [mediapipe/tasks/python/audio/audio_classifier.py:166-180](). Similarly, the **AudioEmbedder** computes vector representations for audio clips [mediapipe/tasks/python/audio/BUILD:45-64]().

### 2.1 Python API Implementation & C-Bindings

The `AudioClassifier` Python class is the primary interface for audio classification on Python platforms [mediapipe/tasks/python/audio/audio_classifier.py:166-180]().

- Options are configured via the `AudioClassifierOptions` dataclass, supporting model paths, running modes (`AUDIO_CLIPS` or `AUDIO_STREAM`), localization options, score thresholds, category allow/denylists, and streaming callbacks [mediapipe/tasks/python/audio/audio_classifier.py:126-164]().
- Synchronous inference is performed via clip processing methods, while asynchronous streaming relies on result callbacks [mediapipe/tasks/python/audio/audio_classifier.py:132-154]().
- The underlying Python layer binds to native C functions via `ctypes` (e.g., `MpAudioClassifierCreate`, `MpAudioClassifierClassify`, `MpAudioClassifierClassifyAsync`) using `mediapipe_c_utils` [mediapipe/tasks/python/audio/audio_classifier.py:45-124]().

**Python to C API Data Flow**

```mermaid
flowchart TD
  A["AudioDataInput(_AudioData)"]
  B["AudioClassifierPythonAPI"]
  C["MpAudioClassifierClassifyCAPI"]
  D["TensorFlowLiteInference"]
  E["MpAudioClassifierResultC"]

  A --> B -->|invoke_via_ctypes| C --> D --> E -->|deserialization| B
```
Sources: [mediapipe/tasks/python/audio/audio_classifier.py:45-124](), [mediapipe/tasks/python/audio/audio_classifier.py:126-164]()

### 2.2 iOS API Implementation

The iOS audio classification task is implemented in Objective-C++ with wrappers around core C++ components [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm:1-60]().

- **MPPAudioClassifier**: Main entry point implementing initialization via `initWithOptions:error:` or `initWithModelPath:error:`, setting up input and output stream names for the task graph (`mediapipe.tasks.audio.audio_classifier.AudioClassifierGraph`) [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm:62-127]().
- **MPPAudioTaskRunner**: Abstracts graph execution, supporting synchronous audio clip processing and asynchronous streaming audio block processing [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm:129-150]().
- **MPPAudioData** and **MPPAudioRecord**: Manage buffer loading and hardware microphone input capture [mediapipe/tasks/ios/audio/audio_classifier/BUILD:23-70]().

**iOS Audio Task Class Diagram**

```mermaid
classDiagram
  class MPPAudioTaskRunner {
    +initWithTaskInfo:runningMode:packetsCallback:error:
    +processAudioClip:error:
    +processStreamAudioClip:timestampInMilliseconds:error:
  }
  class MPPAudioData {
    +initWithFormat:sampleCount:
    +loadBuffer:offset:length:error:
    +loadAudioRecord:error:
  }
  class MPPAudioRecord {
    +readAtOffset:withLength:error:
  }
  MPPAudioTaskRunner --> MPPAudioData : "consumes"
  MPPAudioData --> MPPAudioRecord : "loads from"
```
Sources: [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm:62-150](), [mediapipe/tasks/ios/audio/audio_classifier/BUILD:23-70]()

---

## 3. Audio Processing Calculators

Preprocessing of raw audio signals into features suitable for machine learning models is carried out by specialized calculators within MediaPipe graphs.

### 3.1 SpectrogramCalculator

The `SpectrogramCalculator` computes short-time Fourier transform (STFT) spectrograms from input time-series data [mediapipe/calculators/audio/spectrogram_calculator.cc:43-81]().

- Accepts single or multichannel `Matrix` inputs and optional `RESET` packets [mediapipe/calculators/audio/spectrogram_calculator.cc:83-85]().
- Configured via `SpectrogramCalculatorOptions` proto, specifying `frame_duration_seconds`, `frame_overlap_seconds`, `output_type` (SQUARED_MAGNITUDE, LINEAR_MAGNITUDE, DECIBELS, COMPLEX), and `window_type` (HANN, HAMMING, COSINE) [mediapipe/calculators/audio/spectrogram_calculator.proto:21-121]().
- Outputs either individual matrices or vectors of matrices corresponding to multi-channel streams, accompanied by appropriate stream headers [mediapipe/calculators/audio/spectrogram_calculator.cc:103-130]().

**SpectrogramCalculator Data Flow**

```mermaid
flowchart TD
  Input["Matrix(time_domain_audio)"]
  Buffering["SpectrogramCalculatorBufferAndFrame"]
  Windowing["ApplyWindowFunction"]
  FFT["ComputeFastFourierTransform"]
  Magnitude["ComputeOutputType"]
  Output["MatrixOrVectorOfMatrixSpectrogramFrames"]
  
  Input --> Buffering --> Windowing --> FFT --> Magnitude --> Output
```
Sources: [mediapipe/calculators/audio/spectrogram_calculator.cc:81-145](), [mediapipe/calculators/audio/spectrogram_calculator.proto:21-121]()

### 3.2 TimeSeriesFramerCalculator and Time-Series Utilities

The `TimeSeriesFramerCalculator` slices continuous audio sample streams into overlapping frames [mediapipe/calculators/audio/BUILD:110-124]().
- Buffers input audio until target frame durations are reached.
- Coordinates with `SpectrogramCalculator` in test fixtures such as `SpectrogramCalculatorTest` to verify phase continuity, timestamp alignment, and zero-padding behavior [mediapipe/calculators/audio/spectrogram_calculator_test.cc:45-70]().

Sources: [mediapipe/calculators/audio/BUILD:110-124](), [mediapipe/calculators/audio/spectrogram_calculator_test.cc:45-70]()

---

## 4. Cross-Platform Integration and Natural Language Mapping

Audio tasks unify native C++ graph executors with high-level language wrappers across platforms.

**Natural Language Space to Code Entity Space Mapping**

```mermaid
graph LR
  subgraph "Natural Language Concepts"
    Classification["Audio Classification Task"]
    Embedding["Audio Embedding Task"]
    Spectrogram["STFT Spectrogram Generation"]
    Framing["Time Series Slicing"]
    Streaming["Live Audio Stream Capture"]
  end

  subgraph "Code Entity Space"
    CppAudioClassifier["mediapipe::tasks::audio::AudioClassifier"]
    PyAudioClassifier["mediapipe.tasks.python.audio.AudioClassifier"]
    ObjCAudioClassifier["MPPAudioClassifier"]
    JavaAudioClassifier["com.google.mediapipe.tasks.audio.audioclassifier.AudioClassifier"]
    SpecCalc["mediapipe::SpectrogramCalculator"]
    FramerCalc["mediapipe::TimeSeriesFramerCalculator"]
    TaskRunner["MPPAudioTaskRunner"]
  end

  Classification --> CppAudioClassifier
  Classification --> PyAudioClassifier
  Classification --> ObjCAudioClassifier
  Classification --> JavaAudioClassifier
  Spectrogram --> SpecCalc
  Framing --> FramerCalc
  Streaming --> TaskRunner
```
Sources: [mediapipe/tasks/python/audio/audio_classifier.py:126-180](), [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm:62-150](), [mediapipe/calculators/audio/spectrogram_calculator.cc:43-131]()

---

## Summary

The MediaPipe Audio Tasks module delivers robust audio classification and feature extraction capabilities across multiple platforms through:
- The **AudioClassifier** and **AudioEmbedder** tasks implemented in Python, C, Java, and iOS [mediapipe/tasks/python/audio/audio_classifier.py:126-180](), [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm:62-150]()
- Signal preprocessing calculators including **SpectrogramCalculator** and **TimeSeriesFramerCalculator** [mediapipe/calculators/audio/BUILD:1-195](), [mediapipe/calculators/audio/spectrogram_calculator.cc:43-81]()

Sources: [mediapipe/tasks/python/audio/audio_classifier.py:1-180](), [mediapipe/calculators/audio/spectrogram_calculator.cc:1-145](), [mediapipe/tasks/ios/audio/audio_classifier/sources/MPPAudioClassifier.mm:1-150]()

---

# Page: Model Maker and Metadata Tools

# Model Maker and Metadata Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/model_maker/BUILD](mediapipe/model_maker/BUILD)
- [mediapipe/model_maker/MANIFEST.in](mediapipe/model_maker/MANIFEST.in)
- [mediapipe/model_maker/__init__.py](mediapipe/model_maker/__init__.py)
- [mediapipe/model_maker/python/BUILD](mediapipe/model_maker/python/BUILD)
- [mediapipe/model_maker/python/__init__.py](mediapipe/model_maker/python/__init__.py)
- [mediapipe/model_maker/python/core/BUILD](mediapipe/model_maker/python/core/BUILD)
- [mediapipe/model_maker/python/core/__init__.py](mediapipe/model_maker/python/core/__init__.py)
- [mediapipe/model_maker/python/core/data/BUILD](mediapipe/model_maker/python/core/data/BUILD)
- [mediapipe/model_maker/python/core/data/__init__.py](mediapipe/model_maker/python/core/data/__init__.py)
- [mediapipe/model_maker/python/core/data/cache_files.py](mediapipe/model_maker/python/core/data/cache_files.py)
- [mediapipe/model_maker/python/core/data/cache_files_test.py](mediapipe/model_maker/python/core/data/cache_files_test.py)
- [mediapipe/model_maker/python/core/data/classification_dataset.py](mediapipe/model_maker/python/core/data/classification_dataset.py)
- [mediapipe/model_maker/python/core/data/classification_dataset_test.py](mediapipe/model_maker/python/core/data/classification_dataset_test.py)
- [mediapipe/model_maker/python/core/data/data_util_test.py](mediapipe/model_maker/python/core/data/data_util_test.py)
- [mediapipe/model_maker/python/core/data/dataset.py](mediapipe/model_maker/python/core/data/dataset.py)
- [mediapipe/model_maker/python/core/data/dataset_test.py](mediapipe/model_maker/python/core/data/dataset_test.py)
- [mediapipe/model_maker/python/core/hyperparameters.py](mediapipe/model_maker/python/core/hyperparameters.py)
- [mediapipe/model_maker/python/core/tasks/BUILD](mediapipe/model_maker/python/core/tasks/BUILD)
- [mediapipe/model_maker/python/core/tasks/classifier.py](mediapipe/model_maker/python/core/tasks/classifier.py)
- [mediapipe/model_maker/python/core/tasks/classifier_test.py](mediapipe/model_maker/python/core/tasks/classifier_test.py)
- [mediapipe/model_maker/python/core/tasks/custom_model.py](mediapipe/model_maker/python/core/tasks/custom_model.py)
- [mediapipe/model_maker/python/core/tasks/custom_model_test.py](mediapipe/model_maker/python/core/tasks/custom_model_test.py)
- [mediapipe/model_maker/python/core/utils/BUILD](mediapipe/model_maker/python/core/utils/BUILD)
- [mediapipe/model_maker/python/core/utils/loss_functions.py](mediapipe/model_maker/python/core/utils/loss_functions.py)
- [mediapipe/model_maker/python/core/utils/loss_functions_test.py](mediapipe/model_maker/python/core/utils/loss_functions_test.py)
- [mediapipe/model_maker/python/core/utils/metrics.py](mediapipe/model_maker/python/core/utils/metrics.py)
- [mediapipe/model_maker/python/core/utils/metrics_test.py](mediapipe/model_maker/python/core/utils/metrics_test.py)
- [mediapipe/model_maker/python/core/utils/model_util.py](mediapipe/model_maker/python/core/utils/model_util.py)
- [mediapipe/model_maker/python/core/utils/model_util_test.py](mediapipe/model_maker/python/core/utils/model_util_test.py)
- [mediapipe/model_maker/python/core/utils/quantization.py](mediapipe/model_maker/python/core/utils/quantization.py)
- [mediapipe/model_maker/python/core/utils/quantization_test.py](mediapipe/model_maker/python/core/utils/quantization_test.py)
- [mediapipe/model_maker/python/core/utils/test_util.py](mediapipe/model_maker/python/core/utils/test_util.py)
- [mediapipe/model_maker/python/text/__init__.py](mediapipe/model_maker/python/text/__init__.py)
- [mediapipe/model_maker/python/text/core/__init__.py](mediapipe/model_maker/python/text/core/__init__.py)
- [mediapipe/model_maker/python/text/core/bert_model_options.py](mediapipe/model_maker/python/text/core/bert_model_options.py)
- [mediapipe/model_maker/python/text/core/bert_model_spec.py](mediapipe/model_maker/python/text/core/bert_model_spec.py)
- [mediapipe/model_maker/python/text/text_classifier/BUILD](mediapipe/model_maker/python/text/text_classifier/BUILD)
- [mediapipe/model_maker/python/text/text_classifier/__init__.py](mediapipe/model_maker/python/text/text_classifier/__init__.py)
- [mediapipe/model_maker/python/text/text_classifier/dataset.py](mediapipe/model_maker/python/text/text_classifier/dataset.py)
- [mediapipe/model_maker/python/text/text_classifier/dataset_test.py](mediapipe/model_maker/python/text/text_classifier/dataset_test.py)
- [mediapipe/model_maker/python/text/text_classifier/hyperparameters.py](mediapipe/model_maker/python/text/text_classifier/hyperparameters.py)
- [mediapipe/model_maker/python/text/text_classifier/model_options.py](mediapipe/model_maker/python/text/text_classifier/model_options.py)
- [mediapipe/model_maker/python/text/text_classifier/model_spec.py](mediapipe/model_maker/python/text/text_classifier/model_spec.py)
- [mediapipe/model_maker/python/text/text_classifier/model_spec_test.py](mediapipe/model_maker/python/text/text_classifier/model_spec_test.py)
- [mediapipe/model_maker/python/text/text_classifier/preprocessor.py](mediapipe/model_maker/python/text/text_classifier/preprocessor.py)
- [mediapipe/model_maker/python/text/text_classifier/preprocessor_test.py](mediapipe/model_maker/python/text/text_classifier/preprocessor_test.py)
- [mediapipe/model_maker/python/text/text_classifier/text_classifier.py](mediapipe/model_maker/python/text/text_classifier/text_classifier.py)
- [mediapipe/model_maker/python/text/text_classifier/text_classifier_demo.py](mediapipe/model_maker/python/text/text_classifier/text_classifier_demo.py)
- [mediapipe/model_maker/python/text/text_classifier/text_classifier_options.py](mediapipe/model_maker/python/text/text_classifier/text_classifier_options.py)
- [mediapipe/model_maker/python/text/text_classifier/text_classifier_test.py](mediapipe/model_maker/python/text/text_classifier/text_classifier_test.py)
- [mediapipe/model_maker/python/vision/core/BUILD](mediapipe/model_maker/python/vision/core/BUILD)
- [mediapipe/model_maker/python/vision/core/__init__.py](mediapipe/model_maker/python/vision/core/__init__.py)
- [mediapipe/model_maker/python/vision/core/image_preprocessing.py](mediapipe/model_maker/python/vision/core/image_preprocessing.py)
- [mediapipe/model_maker/python/vision/core/image_preprocessing_test.py](mediapipe/model_maker/python/vision/core/image_preprocessing_test.py)
- [mediapipe/model_maker/python/vision/gesture_recognizer/BUILD](mediapipe/model_maker/python/vision/gesture_recognizer/BUILD)
- [mediapipe/model_maker/python/vision/gesture_recognizer/__init__.py](mediapipe/model_maker/python/vision/gesture_recognizer/__init__.py)
- [mediapipe/model_maker/python/vision/gesture_recognizer/gesture_recognizer_demo.py](mediapipe/model_maker/python/vision/gesture_recognizer/gesture_recognizer_demo.py)
- [mediapipe/model_maker/python/vision/image_classifier/BUILD](mediapipe/model_maker/python/vision/image_classifier/BUILD)
- [mediapipe/model_maker/python/vision/image_classifier/__init__.py](mediapipe/model_maker/python/vision/image_classifier/__init__.py)
- [mediapipe/model_maker/python/vision/image_classifier/dataset.py](mediapipe/model_maker/python/vision/image_classifier/dataset.py)
- [mediapipe/model_maker/python/vision/image_classifier/dataset_test.py](mediapipe/model_maker/python/vision/image_classifier/dataset_test.py)
- [mediapipe/model_maker/python/vision/image_classifier/hyperparameters.py](mediapipe/model_maker/python/vision/image_classifier/hyperparameters.py)
- [mediapipe/model_maker/python/vision/image_classifier/image_classifier.py](mediapipe/model_maker/python/vision/image_classifier/image_classifier.py)
- [mediapipe/model_maker/python/vision/image_classifier/image_classifier_demo.py](mediapipe/model_maker/python/vision/image_classifier/image_classifier_demo.py)
- [mediapipe/model_maker/python/vision/image_classifier/image_classifier_options.py](mediapipe/model_maker/python/vision/image_classifier/image_classifier_options.py)
- [mediapipe/model_maker/python/vision/image_classifier/image_classifier_test.py](mediapipe/model_maker/python/vision/image_classifier/image_classifier_test.py)
- [mediapipe/model_maker/python/vision/image_classifier/model_options.py](mediapipe/model_maker/python/vision/image_classifier/model_options.py)
- [mediapipe/model_maker/python/vision/image_classifier/model_spec.py](mediapipe/model_maker/python/vision/image_classifier/model_spec.py)
- [mediapipe/model_maker/python/vision/image_classifier/model_spec_test.py](mediapipe/model_maker/python/vision/image_classifier/model_spec_test.py)
- [mediapipe/model_maker/python/vision/image_classifier/testdata/BUILD](mediapipe/model_maker/python/vision/image_classifier/testdata/BUILD)
- [mediapipe/model_maker/python/vision/image_classifier/testdata/image_classifier_metadata.json](mediapipe/model_maker/python/vision/image_classifier/testdata/image_classifier_metadata.json)
- [mediapipe/model_maker/python/vision/object_detector/BUILD](mediapipe/model_maker/python/vision/object_detector/BUILD)
- [mediapipe/model_maker/python/vision/object_detector/dataset.py](mediapipe/model_maker/python/vision/object_detector/dataset.py)
- [mediapipe/model_maker/python/vision/object_detector/dataset_test.py](mediapipe/model_maker/python/vision/object_detector/dataset_test.py)
- [mediapipe/model_maker/python/vision/object_detector/dataset_util.py](mediapipe/model_maker/python/vision/object_detector/dataset_util.py)
- [mediapipe/model_maker/python/vision/object_detector/dataset_util_test.py](mediapipe/model_maker/python/vision/object_detector/dataset_util_test.py)
- [mediapipe/model_maker/python/vision/object_detector/model_options.py](mediapipe/model_maker/python/vision/object_detector/model_options.py)
- [mediapipe/model_maker/python/vision/object_detector/object_detector_test.py](mediapipe/model_maker/python/vision/object_detector/object_detector_test.py)
- [mediapipe/model_maker/requirements.txt](mediapipe/model_maker/requirements.txt)
- [mediapipe/model_maker/requirements_bazel.txt](mediapipe/model_maker/requirements_bazel.txt)
- [mediapipe/model_maker/requirements_lock.txt](mediapipe/model_maker/requirements_lock.txt)
- [mediapipe/objc/DrishtiAudioUtil.h](mediapipe/objc/DrishtiAudioUtil.h)
- [mediapipe/objc/DrishtiAudioUtil.mm](mediapipe/objc/DrishtiAudioUtil.mm)
- [mediapipe/objc/DrishtiAudioUtilTests.mm](mediapipe/objc/DrishtiAudioUtilTests.mm)
- [mediapipe/tasks/c/metadata/BUILD](mediapipe/tasks/c/metadata/BUILD)
- [mediapipe/tasks/c/metadata/flatbuffer_api.cc](mediapipe/tasks/c/metadata/flatbuffer_api.cc)
- [mediapipe/tasks/c/metadata/flatbuffer_api.h](mediapipe/tasks/c/metadata/flatbuffer_api.h)
- [mediapipe/tasks/metadata/BUILD](mediapipe/tasks/metadata/BUILD)
- [mediapipe/tasks/metadata/bundle_manifest.proto](mediapipe/tasks/metadata/bundle_manifest.proto)
- [mediapipe/tasks/metadata/face_detector_metadata_schema.fbs](mediapipe/tasks/metadata/face_detector_metadata_schema.fbs)
- [mediapipe/tasks/python/metadata/BUILD](mediapipe/tasks/python/metadata/BUILD)
- [mediapipe/tasks/python/metadata/metadata.py](mediapipe/tasks/python/metadata/metadata.py)
- [mediapipe/tasks/python/metadata/metadata_writers/BUILD](mediapipe/tasks/python/metadata/metadata_writers/BUILD)
- [mediapipe/tasks/python/metadata/metadata_writers/image_classifier.py](mediapipe/tasks/python/metadata/metadata_writers/image_classifier.py)
- [mediapipe/tasks/python/metadata/metadata_writers/image_segmenter.py](mediapipe/tasks/python/metadata/metadata_writers/image_segmenter.py)
- [mediapipe/tasks/python/metadata/metadata_writers/metadata_info.py](mediapipe/tasks/python/metadata/metadata_writers/metadata_info.py)
- [mediapipe/tasks/python/metadata/metadata_writers/metadata_writer.py](mediapipe/tasks/python/metadata/metadata_writers/metadata_writer.py)
- [mediapipe/tasks/python/metadata/metadata_writers/object_detector.py](mediapipe/tasks/python/metadata/metadata_writers/object_detector.py)
- [mediapipe/tasks/python/metadata/metadata_writers/writer_utils.py](mediapipe/tasks/python/metadata/metadata_writers/writer_utils.py)
- [mediapipe/tasks/python/test/BUILD](mediapipe/tasks/python/test/BUILD)
- [mediapipe/tasks/python/test/metadata/BUILD](mediapipe/tasks/python/test/metadata/BUILD)
- [mediapipe/tasks/python/test/metadata/metadata_test.py](mediapipe/tasks/python/test/metadata/metadata_test.py)
- [mediapipe/tasks/python/test/metadata/metadata_writers/BUILD](mediapipe/tasks/python/test/metadata/metadata_writers/BUILD)
- [mediapipe/tasks/python/test/metadata/metadata_writers/image_classifier_test.py](mediapipe/tasks/python/test/metadata/metadata_writers/image_classifier_test.py)
- [mediapipe/tasks/python/test/metadata/metadata_writers/metadata_info_test.py](mediapipe/tasks/python/test/metadata/metadata_writers/metadata_info_test.py)
- [mediapipe/tasks/python/test/metadata/metadata_writers/metadata_writer_test.py](mediapipe/tasks/python/test/metadata/metadata_writers/metadata_writer_test.py)
- [mediapipe/tasks/python/test/metadata/metadata_writers/object_detector_test.py](mediapipe/tasks/python/test/metadata/metadata_writers/object_detector_test.py)
- [mediapipe/tasks/python/test/test_utils.py](mediapipe/tasks/python/test/test_utils.py)
- [mediapipe/tasks/testdata/metadata/BUILD](mediapipe/tasks/testdata/metadata/BUILD)
- [mediapipe/tasks/testdata/metadata/coco_ssd_mobilenet_v1_score_calibration.json](mediapipe/tasks/testdata/metadata/coco_ssd_mobilenet_v1_score_calibration.json)
- [mediapipe/tasks/testdata/metadata/efficientdet_lite0_v1.json](mediapipe/tasks/testdata/metadata/efficientdet_lite0_v1.json)
- [mediapipe/tasks/testdata/metadata/ssd_mobilenet_v1_no_metadata.json](mediapipe/tasks/testdata/metadata/ssd_mobilenet_v1_no_metadata.json)
- [mediapipe/tasks/testdata/text/BUILD](mediapipe/tasks/testdata/text/BUILD)
- [mediapipe/tasks/testdata/vision/BUILD](mediapipe/tasks/testdata/vision/BUILD)
- [third_party/external_files.bzl](third_party/external_files.bzl)

</details>



This page documents the MediaPipe Model Maker library and the Metadata Writer tools within the MediaPipe repository. These components provide capabilities for fine-tuning machine learning models on custom datasets and embedding standardized metadata into TensorFlow Lite (TFLite) models to enhance model portability, interpretability, and integration within MediaPipe Tasks.

---

## 1. Overview

MediaPipe Model Maker is a collection of libraries designed to enable developers to easily fine-tune and train TensorFlow models for common tasks such as image classification, gesture recognition, and text classification. It abstracts TensorFlow training workflows with user-friendly APIs, data handling utilities, and default training hyperparameters appropriate for MediaPipe use cases.

Complementing this, the Metadata Writer tools allow embedding standardized and detailed metadata inside TFLite models. This metadata encapsulates model specifications, label information, and other auxiliary data in a format compliant with MediaPipe Tasks expectations to facilitate downstream inference and task integration.

Sources:
- [mediapipe/model_maker/requirements.txt:1-11]()

---

## 2. MediaPipe Model Maker Library

The Model Maker library in MediaPipe provides customizable, high-level TensorFlow model fine-tuning APIs. It contains task-specific modules, each furnishing:

- Dataset loading and preprocessing abstractions.
- Model specification and options for different base models.
- Training and evaluation utilities wrapped in `Classifier` classes.
- Export functions converting trained models to TFLite with embedded metadata.

### 2.1 Core Classifier Base

At the core, the Model Maker defines an abstract `Classifier` base class (`classifier.Classifier`). This class wraps TensorFlow Keras model training and evaluation pipelines while managing label information and training hyperparameters.

Key features include:
- **Initialization**: Sets up the model spec, label names, and dataset shuffle settings. Implements members such as `_model`, `_optimizer`, `_loss_function`, and `_metric_functions` to support training and evaluation [mediapipe/model_maker/python/core/tasks/classifier.py:28-49]().
- **Training Pipeline**: The `_train_model()` method compiles the Keras model, prepares training and validation `tf.data.Dataset` pipelines with optional preprocessors, supports checkpoint loading from a directory, and runs training with TensorBoard and checkpoint callbacks [mediapipe/model_maker/python/core/tasks/classifier.py:51-132]().
- **Evaluation**: The `evaluate()` method evaluates on a passed dataset with batch size and returns loss and accuracy metrics, running the underlying Keras model evaluate method [mediapipe/model_maker/python/core/tasks/classifier.py:134-156]().
- **Exporting Labels**: Exports the list of class labels as a plain text file to a given directory [mediapipe/model_maker/python/core/tasks/classifier.py:158-172]().

This base is extended by task-specific classifiers.

Sources:
- [mediapipe/model_maker/python/core/tasks/classifier.py:28-172]()

### 2.2 Image Classifier

The `ImageClassifier` extends `Classifier` with image-specific logic such as input preprocessing and augmentation setup. It configures loss functions and metrics depending on whether the task is multi-class or multi-label classification. Losses include `CategoricalCrossentropy` and `BinaryCrossentropy`; metrics include accuracy, AUC, and precision/recall at specific thresholds [mediapipe/model_maker/python/vision/image_classifier/image_classifier.py:36-161]().

The class uses a `Preprocessor` instance for image normalization and augmentation to convert images into model-compatible inputs. Training hyperparameters, model specification, and model options are passed in upon creation to customize training and model architecture.

Sources:
- [mediapipe/model_maker/python/vision/image_classifier/image_classifier.py:36-161]()

### 2.3 Text Classifier

The `TextClassifier` offers a similar abstraction for text classification tasks, supporting models like BERT and average word embedding classifiers. It manages tokenization, text preprocessing, and the underlying fine-tuning of text classification models using TensorFlow [mediapipe/model_maker/python/text/text_classifier/text_classifier.py:76-188]().

It provides create methods that accept training and validation datasets, along with a `TextClassifierOptions` object to specify model types, hyperparameters, and supported architectures. The class internally validates options and handles evaluation, training, and exporting similarly to the image classifier.

Sources:
- [mediapipe/model_maker/python/text/text_classifier/text_classifier.py:76-188]()

### 2.4 Data Flow in Model Maker Training

The typical data flow when using Model Maker for training is illustrated below:

Title: Model Maker Training Data Flow
```mermaid
flowchart TD
    A["RawDataset"] --> B["LoadIntoDatasetObjects"]
    B --> C["Preprocessing"]
    C --> D["GenerateTfDatasetPipeline"]
    D --> E["ClassifierTrainModel"]
    E --> F["TensorFlowModelTraining"]
    F --> G["TrainedKerasModel"]
    G --> H["ConvertToTflite"]
    H --> I["EmbedMetadata"]
    I --> J["ExportedTfliteModel"]
```

Sources:
- [mediapipe/model_maker/python/core/tasks/classifier.py:51-132]()
- [mediapipe/model_maker/python/core/utils/model_util.py:123-198]()

---

## 3. Metadata Writer Tools

Metadata Writers in MediaPipe enable embedding rich, standardized metadata inside TFLite models. This metadata describes:

- Model input and output tensor specifications (shape, data type).
- Label files and class names.
- Additional auxiliary files (e.g., tokenizers, vocabularies).
- Task-specific information for downstream MediaPipe Tasks runtime integration.

### 3.1 Metadata Writing Workflow

The metadata writing process involves creating a metadata writer instance, populating it with model information, attaching relevant label or vocabulary files, and then writing the metadata into the TFLite flatbuffer.

Title: Metadata Writing Pipeline
```mermaid
flowchart TD
    A["TfliteModelBuffer"] --> B["CreateMetadataWriter"]
    B --> C["AddModelInfo"]
    C --> D["AttachLabelFiles"]
    D --> E["WriteMetadataToBuffer"]
    E --> F["SaveModelWithMetadata"]
```

Sources:
- [mediapipe/model_maker/python/core/utils/model_util.py:200-214]()

### 3.2 Key Metadata Writer Classes

- **`metadata_writer.MetadataWriter`**: The foundational class that constructs flatbuffer metadata compliant with MediaPipe Tasks format, supporting repeated access to add various metadata sections and associated files [mediapipe/model_maker/python/text/text_classifier/text_classifier.py:40-41]().

- **`image_classifier_writer.ImageClassifierWriter`**: Specialized for image classification models, it adds information like image normalization parameters and label file metadata to the writer [mediapipe/model_maker/python/vision/image_classifier/image_classifier.py:32-33]().

- **`text_classifier_writer.TextClassifierWriter`**: Specializes metadata writing for text classification models, embedding tokenizer information and label files for text-based models [mediapipe/model_maker/python/text/text_classifier/text_classifier.py:40-41]().

Sources:
- [mediapipe/model_maker/python/text/text_classifier/text_classifier.py:40-41]()
- [mediapipe/model_maker/python/vision/image_classifier/image_classifier.py:32-33]()

---

## 4. Integration of Model Maker and Metadata Tools

MediaPipe tightly integrates the Model Maker training pipeline with the Metadata Writer tools so that exporting a trained model automatically embeds compliant MediaPipe metadata.

### 4.1 Association of Key Classes and Functions

Title: Model Maker and Metadata Integration
```mermaid
graph TD
    subgraph Model_Maker_Space["MediaPipe Model Maker Space"]
        A["TextClassifier"] -->|calls| B["_train_model"]
        B --> C["KerasModelTraining"]
        C --> D["export_model"]
        D --> E["convertToTflite"]
        D --> F["TextClassifierWriter"]
        E --> G["TfliteFlatbuffer"]
        F --> G
    end

    subgraph Metadata_Entity_Space["Metadata Writer Entity Space"]
        F --> H["LabelFileInfo"]
        F --> I["MetadataWriterPopulate"]
    end
```

Sources:
- [mediapipe/model_maker/python/text/text_classifier/text_classifier.py:76-188]()
- [mediapipe/model_maker/python/core/utils/model_util.py:160-198]()

### 4.2 Model Conversion and Export Functions

The `model_util` module provides critical functions for converting and exporting models:

- **`convert_to_tflite()`**: Converts a Keras model to a TensorFlow Lite flatbuffer using the TFLiteConverter API. It supports options such as quantization and operation sets [mediapipe/model_maker/python/core/utils/model_util.py:160-198]().

- **`save_tflite()`**: Saves the resulting TFLite flatbuffer bytearray to a file path [mediapipe/model_maker/python/core/utils/model_util.py:200-214]().

Sources:
- [mediapipe/model_maker/python/core/utils/model_util.py:160-214]()

---

## 5. Summary

- **MediaPipe Model Maker** libraries provide high-level TensorFlow APIs to train and fine-tune models for tasks such as image and text classification. They encompass data pipeline abstractions, model specification, training, evaluation, and export functionalities.
- **Metadata Writer Tools** embed standardized metadata inside TFLite models, describing tensors, labels, tokenizers, and task-specific info to ensure compatibility with MediaPipe Tasks runtime.
- **Integration** assumes an end-to-end pipeline where trained models from Model Maker can be converted and exported with embedded metadata automatically, simplifying deployment.

Sources:
- [mediapipe/model_maker/python/core/tasks/classifier.py:28-172]()
- [mediapipe/model_maker/python/vision/image_classifier/image_classifier.py:36-161]()
- [mediapipe/model_maker/python/text/text_classifier/text_classifier.py:76-188]()

---

# Page: Retrieval Tasks and Universal Embedder

# Retrieval Tasks and Universal Embedder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/tasks/cc/components/utils/BUILD](mediapipe/tasks/cc/components/utils/BUILD)
- [mediapipe/tasks/cc/components/utils/gate.h](mediapipe/tasks/cc/components/utils/gate.h)
- [mediapipe/tasks/cc/components/utils/gate_test.cc](mediapipe/tasks/cc/components/utils/gate_test.cc)
- [mediapipe/tasks/cc/components/utils/tga_utils.cc](mediapipe/tasks/cc/components/utils/tga_utils.cc)
- [mediapipe/tasks/cc/components/utils/tga_utils.h](mediapipe/tasks/cc/components/utils/tga_utils.h)
- [mediapipe/tasks/cc/retrieval/universal_embedder/BUILD](mediapipe/tasks/cc/retrieval/universal_embedder/BUILD)
- [mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.cc](mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.cc)
- [mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.h](mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.h)
- [mediapipe/tasks/ios/core/sources/MPPBaseOptions.h](mediapipe/tasks/ios/core/sources/MPPBaseOptions.h)
- [mediapipe/tasks/ios/core/sources/MPPBaseOptions.m](mediapipe/tasks/ios/core/sources/MPPBaseOptions.m)
- [mediapipe/tasks/ios/core/utils/BUILD](mediapipe/tasks/ios/core/utils/BUILD)
- [mediapipe/tasks/ios/core/utils/sources/MPPBaseOptions+Helpers.h](mediapipe/tasks/ios/core/utils/sources/MPPBaseOptions+Helpers.h)
- [mediapipe/tasks/ios/core/utils/sources/MPPBaseOptions+Helpers.mm](mediapipe/tasks/ios/core/utils/sources/MPPBaseOptions+Helpers.mm)
- [mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedder.mm](mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedder.mm)
- [mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedderOptions.h](mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedderOptions.h)
- [mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedderOptions.m](mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedderOptions.m)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/retrieval/universalembedder/UniversalEmbedder.java](mediapipe/tasks/java/com/google/mediapipe/tasks/retrieval/universalembedder/UniversalEmbedder.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/retrieval/universalembedder/UniversalEmbedderOptions.java](mediapipe/tasks/java/com/google/mediapipe/tasks/retrieval/universalembedder/UniversalEmbedderOptions.java)
- [mediapipe/tasks/metadata/image_segmenter_metadata_schema.fbs](mediapipe/tasks/metadata/image_segmenter_metadata_schema.fbs)
- [mediapipe/tasks/web/core/async_mutex.ts](mediapipe/tasks/web/core/async_mutex.ts)
- [mediapipe/tasks/web/core/async_mutex_test.ts](mediapipe/tasks/web/core/async_mutex_test.ts)
- [mediapipe/tasks/web/core/embedding_provider.d.ts](mediapipe/tasks/web/core/embedding_provider.d.ts)
- [mediapipe/tasks/web/retrieval/BUILD](mediapipe/tasks/web/retrieval/BUILD)
- [mediapipe/tasks/web/retrieval/README.md](mediapipe/tasks/web/retrieval/README.md)
- [mediapipe/tasks/web/retrieval/index.ts](mediapipe/tasks/web/retrieval/index.ts)
- [mediapipe/tasks/web/retrieval/logging_utils.ts](mediapipe/tasks/web/retrieval/logging_utils.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/BUILD](mediapipe/tasks/web/retrieval/semantic_retriever/BUILD)
- [mediapipe/tasks/web/retrieval/semantic_retriever/default_text_chunker.ts](mediapipe/tasks/web/retrieval/semantic_retriever/default_text_chunker.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/memory_vector_store.ts](mediapipe/tasks/web/retrieval/semantic_retriever/memory_vector_store.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/retrieval_options.d.ts](mediapipe/tasks/web/retrieval/semantic_retriever/retrieval_options.d.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/retrieval_record.d.ts](mediapipe/tasks/web/retrieval/semantic_retriever/retrieval_record.d.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/semantic_retriever.ts](mediapipe/tasks/web/retrieval/semantic_retriever/semantic_retriever.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/semantic_retriever_components.ts](mediapipe/tasks/web/retrieval/semantic_retriever/semantic_retriever_components.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/semantic_retriever_result.d.ts](mediapipe/tasks/web/retrieval/semantic_retriever/semantic_retriever_result.d.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/text_chunker.d.ts](mediapipe/tasks/web/retrieval/semantic_retriever/text_chunker.d.ts)
- [mediapipe/tasks/web/retrieval/semantic_retriever/vector_store.d.ts](mediapipe/tasks/web/retrieval/semantic_retriever/vector_store.d.ts)
- [mediapipe/tasks/web/retrieval/universal_embedder/BUILD](mediapipe/tasks/web/retrieval/universal_embedder/BUILD)
- [mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder.ts](mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder.ts)
- [mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder_api.cc](mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder_api.cc)
- [mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder_options.d.ts](mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder_options.d.ts)

</details>



The retrieval task family in MediaPipe introduces advanced on-device multimodal embedding extraction and semantic vector search capabilities. Powered by LiteRT-LM (`@litert_lm`), this subsystem unifies text, image, and audio embedding generation into a single shared vector space and provides automated vector similarity search, document indexing, and text chunking across C++, Web, Java (Android), and iOS environments.

---

## 5.6.1 Universal Embedder Architecture

The `UniversalEmbedder` combines the capabilities of legacy single-modality embedders while adding support for video and cross-modal embedding retrieval. It wraps the native LiteRT-LM `EmbeddingEngine` directly [mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.cc:47-49](), managing memory-mapped model assets [`mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.cc:131-135]() and hardware delegation (CPU, GPU, NPU) [`mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.cc:71-81]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Multimodal Space"]
        UserInput["Multimodal Inputs (Text, Image, Audio)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (C++ Core)"]
        UE["UniversalEmbedder<br/>mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.h"]
        EE["EmbeddingEngine<br/>@litert_lm EmbeddingEngineImpl"]
        Opts["UniversalEmbedderOptions<br/>l2_normalize, max_input_length"]
        Res["EmbeddingResult<br/>components/containers/embedding_result.h"]
    end

    UserInput -->|EmbedText / EmbedImage / EmbedAudio| UE
    Opts -->|Configures| UE
    UE -->|Delegates to| EE
    EE -->|Produces vector| Res
```
*Sources: [mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.cc:47-146]()*

Key initialization options in C++ include:
* `l2_normalize`: Normalizes output embedding vectors.
* `max_input_length`: Restricts text encoder sequence length.
* `vision_tokens_per_image`: Controls vision encoder token density.
* `activation_data_type`: Supports `FLOAT32`, `FLOAT16`, `INT16`, and `INT8` quantization configurations [`mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.cc:154-170]()`.

Sources: [mediapipe/tasks/cc/retrieval/universal_embedder/universal_embedder.cc:47-170]()

---

## 5.6.2 Cross-Platform Implementations

The `UniversalEmbedder` exposes idiomatic APIs across all major platforms by bridging native bindings to the core LiteRT-LM engine.

### Web and WebAssembly (TypeScript)
The Web implementation uses Emscripten bindings to communicate with the C++ runtime [`mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder_api.cc:20-24]() and leverages WebGPU acceleration [`mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder.ts:181-200]() via `UniversalEmbedderWasmModule` [`mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder.ts:85-122]()`:

```typescript
import { UniversalEmbedder, FilesetResolver } from "@mediapipe/tasks-retrieval";

const retrieval = await FilesetResolver.forRetrievalTasks("https://cdn.jsdelivr.net/npm/@mediapipe/tasks-retrieval/wasm");
const embedder = await UniversalEmbedder.createFromOptions(retrieval, {
  baseOptions: { modelAssetPath: "model.litertlm" }
});
const textResult = await embedder.embedText("Semantic search query");
```
Sources: [mediapipe/tasks/web/retrieval/README.md:50-68](), [mediapipe/tasks/web/retrieval/universal_embedder/universal_embedder.ts:85-175]()

### Android (Java)
The Java `UniversalEmbedder` manages device caching, backend selection (`Backend.GPU`, `Backend.CPU`, `Backend.NPU`), and integrates with MediaPipe's `MPImage` and `Bitmap` structures [`mediapipe/tasks/java/com/google/mediapipe/tasks/retrieval/universalembedder/UniversalEmbedder.java:20-125]()`:

```java
try (UniversalEmbedder embedder = new UniversalEmbedder(context, options)) {
    EmbeddingResult result = embedder.embedText("Query text");
}
```
Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/retrieval/universalembedder/UniversalEmbedder.java:61-125]()

### iOS (Objective-C / Swift)
The `MPPUniversalEmbedder` wraps the C++ implementation for iOS, handling `CVPixelBufferRef` inputs, TGA image conversion, and delegate mapping [`mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedder.mm:77-151]() via `MPPUniversalEmbedderOptions` [`mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedderOptions.h:34-90]()`:

Sources: [mediapipe/tasks/ios/retrieval/universal_embedder/sources/MPPUniversalEmbedder.mm:77-151]()

---

## 5.6.3 Semantic Retriever and Vector Stores

The `SemanticRetriever` automates vector similarity search and index building on device and in web environments [mediapipe/tasks/web/retrieval/README.md:5-10](). It coordinates vector storage, embedding generation, and document chunking.

```mermaid
graph TD
    subgraph RetrievalSpace ["Semantic Retrieval Space"]
        Doc["Raw Document / Text"]
        TC["DefaultTextChunker<br/>semantic_retriever/default_text_chunker.ts"]
        Prov["EmbeddingProvider<br/>UniversalEmbedder Provider"]
        VS["MemoryVectorStore<br/>semantic_retriever/memory_vector_store.ts"]
        SR["SemanticRetriever<br/>semantic_retriever/semantic_retriever.ts"]
    end

    Doc -->|Chunks text| TC
    TC -->|Extracts embeddings| Prov
    Prov -->|Stores vectors| VS
    SR -->|Queries index| VS
```
*Sources: [mediapipe/tasks/web/retrieval/README.md:16-39]()*

### Key Components
* **`SemanticRetriever`**: Orchestrates vector insertion and similarity search queries [mediapipe/tasks/web/retrieval/README.md:32-37]().
* **`MemoryVectorStore`**: Provides in-memory vector indexing and cosine similarity matching [mediapipe/tasks/web/retrieval/README.md:28]().
* **`DefaultTextChunker`**: Automatically segments long-form text documents into fixed-size or semantic chunks suitable for embedding extraction [mediapipe/tasks/web/retrieval/README.md:30]().

Sources: [mediapipe/tasks/web/retrieval/README.md:1-40]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [Dockerfile](Dockerfile)
- [WORKSPACE](WORKSPACE)
- [docs/getting_started/install.md](docs/getting_started/install.md)
- [mediapipe/examples/desktop/hello_world/BUILD](mediapipe/examples/desktop/hello_world/BUILD)
- [third_party/com_github_glog_glog.diff](third_party/com_github_glog_glog.diff)
- [third_party/com_github_glog_glog_windows_patch.diff](third_party/com_github_glog_glog_windows_patch.diff)
- [third_party/curl.BUILD](third_party/curl.BUILD)
- [third_party/nlohmann.BUILD](third_party/nlohmann.BUILD)
- [third_party/org_tensorflow_combine_cc_tests_link_extra_lib.diff](third_party/org_tensorflow_combine_cc_tests_link_extra_lib.diff)
- [third_party/org_tensorflow_compatibility_fixes.diff](third_party/org_tensorflow_compatibility_fixes.diff)
- [third_party/tensorflow_text_remove_tf_deps.diff](third_party/tensorflow_text_remove_tf_deps.diff)
- [third_party/tensorflow_text_stub_pywrap.diff](third_party/tensorflow_text_stub_pywrap.diff)

</details>



This page documents the MediaPipe build system, which is centered around Bazel. It explains how to configure and use the build system for various platforms (Android, iOS, Linux, macOS, Windows), how to manage external dependencies, and how to customize builds.

For information about the overall framework architecture and components, see [MediaPipe Overview](#1). For detailed guidance on customizing builds for specific platforms, see [Building for Different Platforms](#6.3).

## Build System Architecture

MediaPipe’s build system relies on Bazel with extensive platform-specific configurations and Starlark macros. Core build files include the `WORKSPACE` file that declares external dependencies [WORKSPACE:1-172](), `.bazelrc` for build flag configurations across platforms [.bazelrc:1-135](), `BUILD` files defining individual targets [mediapipe/examples/desktop/hello_world/BUILD:21-32](), and Starlark macro tooling for protobuf and cross-platform compilation.

```mermaid
graph TD
    subgraph "Core_Build_Files"
        WORKSPACE["WORKSPACE<br>(External Dependencies)"]
        BAZELRC[".bazelrc<br>(Build Configurations)"]
        BUILD_FILES["BUILD<br>(Build Targets)"]
        PROTO_TOOL["mediapipe_proto.bzl<br>(Proto Macros)"]
    end
    
    BAZEL["Bazel Build System"]
    
    subgraph "Platform_Builds"
        ANDROID["Android Build (--config=android)"]
        IOS["iOS Build (--config=ios)"]
        LINUX["Linux Build (--config=linux)"]
        MACOS["macOS Build (--config=macos)"]
        WINDOWS["Windows Build (--config=windows)"]
    end
    
    WORKSPACE --> BAZEL
    BAZELRC --> BAZEL
    BUILD_FILES --> BAZEL
    PROTO_TOOL --> BAZEL
    
    BAZEL --> ANDROID
    BAZEL --> IOS
    BAZEL --> LINUX
    BAZEL --> MACOS
    BAZEL --> WINDOWS
```

Sources: [WORKSPACE:1-172](), [.bazelrc:1-135](), [mediapipe/examples/desktop/hello_world/BUILD:21-32]()

## Bazel Configuration Overview

MediaPipe uses Bazel as its primary build automation tool. The key configuration components include:

- **WORKSPACE file:** Declares external dependency repositories with pinned versions and patches, defining libraries such as TensorFlow (`@org_tensorflow`), OpenCV, Abseil, Protobuf (`@com_google_protobuf`), and Glog [WORKSPACE:1-172]().

- **BUILD files:** Positioned throughout the source tree (e.g., [mediapipe/examples/desktop/hello_world/BUILD:21-32]()), these declare targets for libraries, binaries, tests, and proto generation.

- **.bazelrc:** Configures build flags, including platform-specific C++ standards (`-std=c++20`), compiler/linker options, and target architecture settings [.bazelrc:25-47]().

- **Starlark Tooling:** Custom macros automate generating multi-platform protobuf targets (C++, Java, Python, Objective-C) from `.proto` files.

MediaPipe specifies its Bazel version requirement in the `.bazelversion` file [.bazelversion:1](). 

For an exhaustive exploration of Bazel workspace configuration, platform flags, and build macros, see the child page [Bazel Configuration](#6.1).

Sources: [WORKSPACE:1-172](), [.bazelrc:25-47](), [.bazelversion:1](), [mediapipe/examples/desktop/hello_world/BUILD:21-32]()

## External Dependencies Management

External dependencies are retrieved and managed via Bazel’s `http_archive` and similar repository rules declared in the `WORKSPACE` file [WORKSPACE:1-172](). MediaPipe integrates curated external packages and applies patches where necessary using patch files located in `third_party/` [third_party/com_github_glog_glog.diff:1-41](), [third_party/org_tensorflow_compatibility_fixes.diff:1-68]().

```mermaid
graph TD
    WORKSPACE_FILE["WORKSPACE"]
    PATCH_FILES["third_party/*.diff"]
    BUILD_OVERRIDES["third_party/*.BUILD"]

    PROTO_LIB["@com_google_protobuf"]
    ABSL_LIB["@com_google_absl"]
    GLOG_LIB["@com_github_glog_glog"]
    TF_LIB["@org_tensorflow"]

    WORKSPACE_FILE --"loads & pins"--> PROTO_LIB
    WORKSPACE_FILE --"loads & pins"--> ABSL_LIB
    WORKSPACE_FILE --"loads & patches"--> GLOG_LIB
    PATCH_FILES --"apply patches to"--> GLOG_LIB
    PATCH_FILES --"apply patches to"--> TF_LIB
    BUILD_OVERRIDES --"custom build rules for"--> GLOG_LIB
```

Managing dependency patching, hermetic Python environments, WebAssembly libraries, and model assets are detailed in the child page [External Dependencies](#6.2).

Sources: [WORKSPACE:1-172](), [third_party/com_github_glog_glog.diff:1-41](), [third_party/org_tensorflow_compatibility_fixes.diff:1-68]()

## Platform Build Configurations

MediaPipe supports multiple platforms via platform-specific build configurations defined in `.bazelrc` [.bazelrc:1-135](). These profiles set compiler flags, toolchains, CPU architectures, and link options.

| Platform  | Bazel Flag           | Key Settings                                       |
|-----------|---------------------|----------------------------------------------------|
| Linux     | `--config=linux`     | C++20 standard, disables warnings (`-w`), disables AVX512 AMX [.bazelrc:29-32]() |
| Windows   | `--config=windows`   | MSVC C++20, suppress warnings, define `_USE_MATH_DEFINES` [.bazelrc:35-39]() |
| macOS     | `--config=macos`     | C++20, Apple platform type set to macOS, disables AVX512 AMX [.bazelrc:43-46]() |
| Android   | `--config=android`   | Android NDK crosstool, link options for Android system libs [.bazelrc:62-68]() |
| iOS       | `--config=ios`       | Apple platform type iOS, compiler opt `-fno-aligned-allocation` [.bazelrc:83-84]() |

MediaPipe also supports multi-architecture variants, e.g., `android_arm64`, `ios_arm64`, and `darwin_arm64`, configured with specific CPU and platform flags [.bazelrc:77-80, 100-103, 124-127]().

For full `.bazelrc` details and how platform variants are defined, see [Bazel Configuration](#6.1).

Sources: [.bazelrc:25-127]()

## Building for Different Platforms

### Docker-based Build Environment

To ensure consistent builds across Linux systems, MediaPipe provides a Dockerfile based on Ubuntu 22.04 [Dockerfile:15-15](). It installs Bazel, Clang 16, OpenCV libraries, Python 3 packages, and other dependencies required to build MediaPipe from source in a hermetic environment [Dockerfile:24-78]().

### Local Build Examples and Platforms

- **Desktop (Linux/macOS/Windows CPU-only):**  
  Example build command:
  ```bash
  bazel build -c opt --define MEDIAPIPE_DISABLE_GPU=1 mediapipe/examples/desktop/hello_world:hello_world
  ```
- **Android:**  
  Example build command:
  ```bash
  bazel build -c opt --config=android_arm64 mediapipe/examples/android/...
  ```
  These utilize `.bazelrc` platform flags and Android-specific NDK toolchains [.bazelrc:77-80]().

For comprehensive instructions about building and packaging for Android (AAR), iOS frameworks, web (WASM/WebGPU), and Docker usage, see the child page [Building for Different Platforms](#6.3).

Sources: [Dockerfile:15-78](), [.bazelrc:77-80](), [mediapipe/examples/desktop/hello_world/BUILD:21-32]()

---

*This page is a parent overview to detailed subpages on MediaPipe’s build system.*  

Sources:  
[WORKSPACE](), [.bazelrc](), [Dockerfile](), [.bazelversion](), [mediapipe/examples/desktop/hello_world/BUILD](), [third_party/com_github_glog_glog.diff](), [third_party/org_tensorflow_compatibility_fixes.diff]()

---

# Page: Bazel Configuration

# Bazel Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [Dockerfile](Dockerfile)
- [Dockerfile.manylinux2014_aarch64rp4](Dockerfile.manylinux2014_aarch64rp4)
- [Dockerfile.manylinux_2_28_x86_64](Dockerfile.manylinux_2_28_x86_64)
- [WORKSPACE](WORKSPACE)
- [build_manylinux_wheel.sh](build_manylinux_wheel.sh)
- [docs/getting_started/install.md](docs/getting_started/install.md)
- [mediapipe/calculators/internal/BUILD](mediapipe/calculators/internal/BUILD)
- [mediapipe/calculators/video/BUILD](mediapipe/calculators/video/BUILD)
- [mediapipe/examples/desktop/autoflip/calculators/BUILD](mediapipe/examples/desktop/autoflip/calculators/BUILD)
- [mediapipe/examples/desktop/hello_world/BUILD](mediapipe/examples/desktop/hello_world/BUILD)
- [mediapipe/framework/encode_binary_proto.bzl](mediapipe/framework/encode_binary_proto.bzl)
- [mediapipe/framework/formats/motion/BUILD](mediapipe/framework/formats/motion/BUILD)
- [mediapipe/framework/stream_handler/BUILD](mediapipe/framework/stream_handler/BUILD)
- [mediapipe/framework/tool/mediapipe_graph.bzl](mediapipe/framework/tool/mediapipe_graph.bzl)
- [mediapipe/framework/tool/mediapipe_proto.bzl](mediapipe/framework/tool/mediapipe_proto.bzl)
- [mediapipe/framework/transitive_protos.bzl](mediapipe/framework/transitive_protos.bzl)
- [mediapipe/graphs/iris_tracking/calculators/BUILD](mediapipe/graphs/iris_tracking/calculators/BUILD)
- [mediapipe/util/tracking/BUILD](mediapipe/util/tracking/BUILD)
- [mediapipe/version.bzl](mediapipe/version.bzl)
- [third_party/com_github_glog_glog.diff](third_party/com_github_glog_glog.diff)
- [third_party/com_github_glog_glog_windows_patch.diff](third_party/com_github_glog_glog_windows_patch.diff)
- [third_party/curl.BUILD](third_party/curl.BUILD)
- [third_party/nlohmann.BUILD](third_party/nlohmann.BUILD)
- [third_party/org_tensorflow_combine_cc_tests_link_extra_lib.diff](third_party/org_tensorflow_combine_cc_tests_link_extra_lib.diff)
- [third_party/org_tensorflow_compatibility_fixes.diff](third_party/org_tensorflow_compatibility_fixes.diff)
- [third_party/tensorflow_text_remove_tf_deps.diff](third_party/tensorflow_text_remove_tf_deps.diff)
- [third_party/tensorflow_text_stub_pywrap.diff](third_party/tensorflow_text_stub_pywrap.diff)

</details>



## Purpose and Scope

This page details the Bazel workspace and build system configuration used by MediaPipe. It covers:

- The `WORKSPACE` file setup, including external dependency declarations with `http_archive` and local repositories.
- Platform-specific build settings configured in the `.bazelrc` file.
- Starlark macros and rules relevant to MediaPipe, including protobuf generation and encoding facilities.
- The specialized `mediapipe_proto.bzl` tooling to automate protobuf library generation.

For related topics, see the sibling pages on [External Dependencies](#6.2) and [Building for Different Platforms](#6.3).

---

## Overview of Bazel in MediaPipe

MediaPipe uses Bazel as its unified build system to orchestrate builds, manage external dependencies, and handle platform-specific compilation intricacies. Bazel provides fine-grained control over build configurations and allows MediaPipe to support a wide range of platforms seamlessly.

### Bazel Build Flow

```mermaid
flowchart TD
    subgraph BazelSystem["Bazel Build System"]
        Workspace["WORKSPACE File\n(External Dependencies)"]
        BazelRC[".bazelrc File\n(Build Flags & Settings)"]
        BuildFiles["BUILD Files\n(Targets & Rules)"]
    end

    subgraph Platforms["Platform Configurations"]
        Android["Android Configuration"]
        iOS["iOS Configuration"]
        Linux["Linux Configuration"]
        macOS["macOS Configuration"]
        Windows["Windows Configuration"]
    end

    subgraph CoreDeps["Core External Dependencies"]
        TF["TensorFlow"]
        OpenCV["OpenCV"]
        XNNPACK["XNNPACK"]
        Protobuf["Protocol Buffers"]
        ABSL["Abseil Libraries"]
    end

    Workspace --> CoreDeps
    BazelRC --> BuildFiles
    BuildFiles --> Platforms

    CoreDeps --> TF
    CoreDeps --> OpenCV
    CoreDeps --> XNNPACK
    CoreDeps --> Protobuf
    CoreDeps --> ABSL
```

**Explanation:**  
- The `WORKSPACE` file declares third-party dependencies like TensorFlow, OpenCV, Abseil, and Protobuf via `http_archive` rules [WORKSPACE:1-172]().  
- `.bazelrc` configures compile options, CPUs, platform-specific flags, and runtime settings [.bazelrc:14-116]().  
- `BUILD` files define targets corresponding to source code libraries and binaries customized per platform [mediapipe/calculators/video/BUILD:16-22]().

**Sources:** [WORKSPACE:1-172](), [.bazelrc:1-116](), [Dockerfile:1-82](), [mediapipe/calculators/video/BUILD:16-22]()

---

## Workspace Configuration

The `WORKSPACE` file sets up the fundamental environment for MediaPipe's Bazel build:

- Workspace name is set as `"mediapipe"` [WORKSPACE:1]().

- Imports essential Bazel rules including those for Android NDK, GoogleTest, Abseil, and others via `http_archive` [WORKSPACE:11-172]().

- Declares external dependencies with specific versions and checksums for stability:

  - Abseil (`com_google_absl`), Protocol Buffers (`com_google_protobuf`), GoogleTest (`com_google_googletest`), Glog (`com_github_glog_glog`).

- Configures local repository bindings for platform-specific dependencies such as OpenCV for Linux, macOS, and Windows defined in local repository BUILD files [docs/getting_started/install.md:88-109]().

### Workspace External Repository Mapping

```mermaid
flowchart LR
    Workspace["workspace('mediapipe')"]
    Workspace --> ExternalDeps["External Dependencies"]
    Workspace --> BuildTools["Bazel Build Rules & Tools"]

    ExternalDeps --> |"http_archive"| Abseil["com_google_absl"]
    ExternalDeps --> |"http_archive"| Protobuf["com_google_protobuf"]
    ExternalDeps --> |"http_archive"| GoogleTest["com_google_googletest"]
    ExternalDeps --> |"http_archive"| Zlib["zlib"]
    ExternalDeps --> |"http_archive"| Glog["com_github_glog_glog"]

    BuildTools --> BazelSkylib["bazel_skylib"]
    BuildTools --> RulesCC["rules_cc"]
    BuildTools --> RulesJava["rules_java"]
    BuildTools --> RulesApple["build_bazel_rules_apple"]
    BuildTools --> RulesShell["rules_shell"]
```

**Key External Dependencies:**

| Dependency       | Bazel Name             | Role                  | Notes                                   |
|------------------|-----------------------|-----------------------|-----------------------------------------|
| Abseil           | `com_google_absl`      | C++ utility libraries | Updated to 2025-01-14 [WORKSPACE:167-172]()|
| Protocol Buffers | `com_google_protobuf`  | Serialization         | Version 6.31.1 [WORKSPACE:11-13]()       |
| GoogleTest       | `com_google_googletest`| Testing framework     | [WORKSPACE:27-31]()                     |
| Glog             | `com_github_glog_glog` | Logging               | Patched for Android and Windows support [WORKSPACE:51-94]() |
| Rules JVM External | `rules_jvm_external` | Maven dependencies | Version 6.1 [WORKSPACE:97-106]() |

**Sources:** [WORKSPACE:1-172](), [docs/getting_started/install.md:88-109]()

---

## Bazel Build Configuration Settings

The `.bazelrc` file configures global and platform-specific build options within MediaPipe.

### Common Build Settings

- Enables Bazel module support with `--enable_bzlmod` [.bazelrc:3]().

- Enables TensorFlow remote repo execution with `--experimental_repo_remote_exec` [.bazelrc:6]().

- Disables Android toolchain resolution incompatible changes [.bazelrc:10]().

- Limits concurrent jobs to 128 [`--jobs 128`] [.bazelrc:14]().

- Defines `absl=1` macro for GoogleTest compatibility [.bazelrc:15]().

- Sets default Apple platform to macOS [.bazelrc:49]().

- Uses C++20 standard for compilation on multiple platforms including Linux, Android, macOS, and iOS [.bazelrc:25-44]().

- Enables debugging with Xcode by generating dsym files [.bazelrc:55]().

- Compiles Objective-C++ files with C++20 standard [.bazelrc:52]().

### Platform-Specific Build Flags

| Platform  | Key Flags/Settings                                                                                       |
|-----------|---------------------------------------------------------------------------------------------------------|
| Android   | Uses `//external:android/crosstool` as crosstool_top, links with `-landroid -ldl -llog -lm`, disables ARM i8mm in XNN [.bazelrc:59-70]() |
| Linux     | Uses C++20 standard, disables warnings `--copt=-w`, disables `xnn_enable_avx512amx` flag [.bazelrc:28-33]() |
| Windows   | MSVC compile with `/std:c++20`, defines `_USE_MATH_DEFINES` for math constants, disables warnings [.bazelrc:35-40]() |
| macOS     | Uses C++20 standard, disables warnings, disables `xnn_enable_avx512amx`, sets macOS minimum OS version [.bazelrc:43-47,120-127]() |
| iOS       | Sets `apple_platform_type=ios`, disables aligned allocation, configures multiple CPU/architecture flavors [.bazelrc:83-119]() |

### Custom User Configurations

- The bazelrc supports importing additional user-specific files `.configure.bazelrc` and `.user.bazelrc` for override or addition [.bazelrc:132-135]().

**Sources:** [.bazelrc:1-135](), [WORKSPACE:26]()

---

## Bazel Version Requirements

- The minimum required Bazel version is 7.7.0, as specified in `.bazelversion` [.bazelversion:1]().

- MediaPipe versioning information is defined in `mediapipe/version.bzl` [mediapipe/version.bzl:1-5](). The `MEDIAPIPE_FULL_VERSION` variable holds the current version string [mediapipe/version.bzl:5]().

**Sources:** [.bazelversion:1](), [mediapipe/version.bzl:1-5]()

---

## Protobuf and Starlark Build Tooling

MediaPipe integrates custom Starlark macros and rules to automate protobuf target generation and encoding, supporting multiple language targets and ease of sharing protobuf definitions.

### mediapipe_proto.bzl

- Provides the `mediapipe_proto_library_impl` macro to define a protobuf library and associated language bindings simultaneously: C++, Python, Java (lite and normal), Objective-C, JS protobuf, Go, Dart, and an options library [mediapipe/framework/tool/mediapipe_proto.bzl:45-90]().

- Utility functions such as `replace_deps` help rewrite dependencies from one suffix to another (e.g., `_proto` to `_cc_proto`) for consistent naming [mediapipe/framework/tool/mediapipe_proto.bzl:23-43]().

- Generates related targets like `mediapipe_cc_proto_library`, `mediapipe_py_proto_library`, and `mediapipe_options_library` for streamlined protobuf target creation.

### encode_binary_proto.bzl

- Defines the `encode_binary_proto` rule which compiles protobuf text-format files (`.pbtxt`) into binary protobuf files (`.binarypb`) during build time [mediapipe/framework/encode_binary_proto.bzl:23-28]().

- Implements `_encode_binary_proto_impl` which invokes `protoc --encode` to generate binary protobufs from text inputs [mediapipe/framework/encode_binary_proto.bzl:124-168]().

- Includes a function `_canonicalize_proto_path_oss` to resolve proto paths properly, handling external repos and proto imports virtually [mediapipe/framework/encode_binary_proto.bzl:47-94]().

### Protobuf Generation Data Flow

```mermaid
flowchart TD
    ProtoSrc["proto_library (.proto)"]
    MPProtoMacro["mediapipe_proto_library_impl"]
    EncodeRule["encode_binary_proto"]

    MPProtoMacro --> CCProto["cc_proto_library"]
    MPProtoMacro --> PyProto["py_proto_library"]
    MPProtoMacro --> JavaProto["java_proto_library"]
    MPProtoMacro --> OptionsLib["mediapipe_options_library"]

    CCProto --> BinaryBuild["Binary Compilation"]
    EncodeRule --> BinaryPB["binary_proto (.binarypb)"]
```

**Sources:** [mediapipe/framework/tool/mediapipe_proto.bzl:1-181](), [mediapipe/framework/encode_binary_proto.bzl:1-200]()

---

## Docker-Based Building Environment

MediaPipe provides Dockerfiles for setting up consistent Linux build environments.

- The primary `Dockerfile` is based on `ubuntu:22.04` Linux image [Dockerfile:15]().
- It installs build essentials, OpenCV development packages, Python3 and pip, plus other necessary system dependencies like FFmpeg and Node.js [Dockerfile:24-44]().
- It installs Clang 16 as the default C++ compiler [Dockerfile:51-56]().
- It sets up Bazel version 7.7.0 [Dockerfile:70-77]().

- An additional `Dockerfile.manylinux_2_28_x86_64` is provided for building manylinux wheels, based on `quay.io/pypa/manylinux_2_28_x86_64` [Dockerfile.manylinux_2_28_x86_64:25]().
- This manylinux Dockerfile installs Bazel 7.4.1 [Dockerfile.manylinux_2_28_x86_64:35-37](), Clang 18 [Dockerfile.manylinux_2_28_x86_64:41-46](), and OpenCV 4.10 [Dockerfile.manylinux_2_28_x86_64:71-81]().
- It also includes specific build flags and environment variables in `.bazelrc` for the manylinux environment [Dockerfile.manylinux_2_28_x86_64:91-106]().

These environments ensure reproducible builds and simplify building MediaPipe on various Linux distributions and for specific packaging needs.

**Sources:** [Dockerfile:1-82](), [Dockerfile.manylinux_2_28_x86_64:1-122]()

---

## Platform Portability and Profiling

MediaPipe manages platform-specific compilation and feature toggles using Bazel's `config_setting`.

- Profiling is enabled via the define `MEDIAPIPE_PROFILING=1`, selectable via `graph_profiler_enabled` [mediapipe/framework/profiler/BUILD:26-32]().

- OpenCV can be conditionally disabled with the define `MEDIAPIPE_DISABLE_OPENCV=1` detected in `disable_opencv` config [mediapipe/framework/port/BUILD:241-246]().

- Thread pool usage is toggled via defines `USE_MEDIAPIPE_THREADPOOL` [mediapipe/framework/port/BUILD:28-33]().

This modular config approach facilitates cross-platform source compatibility in the BUILD files.

**Sources:** [mediapipe/framework/profiler/BUILD:26-76](), [mediapipe/framework/port/BUILD:28-258]()

---

## Patch Management

To maintain compatibility across platforms, MediaPipe applies patches to third-party dependencies as declared in the `WORKSPACE` file:

- Rules Apple is patched to bypass test runner waits and support multi-architecture splits [WORKSPACE:114-126]().

- Glog includes patches to support Android logging and Windows platform fixes [WORKSPACE:64-94](), [third_party/com_github_glog_glog.diff:1-41]().

- TensorFlow monitoring library is patched for compatibility [third_party/org_tensorflow_compatibility_fixes.diff:1-25]().

- TensorFlow Lite GPU delegate link options are adjusted [third_party/org_tensorflow_compatibility_fixes.diff:44-54]().

- TensorFlow Windows error handling is patched for correct header inclusion [third_party/org_tensorflow_compatibility_fixes.diff:57-70]().

These patches ensure smooth integration of open source dependencies across Android, iOS, Windows, and Linux builds.

**Sources:** [WORKSPACE:64-94](), [WORKSPACE:114-126](), [third_party/com_github_glog_glog.diff:1-41](), [third_party/org_tensorflow_compatibility_fixes.diff:1-70]()

---

# Summary Diagram: MediaPipe Bazel Configuration Mapping

```mermaid
flowchart LR
  subgraph BazelEnv["MediaPipe Bazel Environment"]
    WKS[WORKSPACE File]
    RC[.bazelrc Build Config]
    BF[BUILD Files & Targets]
    ProtoTool[mediapipe_proto.bzl & encode_binary_proto.bzl]

    WKS -->|Declares| ThirdPartyDeps["External Dependencies"]
    WKS -->|Imports| BuildRules["Bazel Rules/Utilities"]
    RC -->|Configures| PlatformFlags["Platform-specific Flags"]
    BF -->|Configures| SourceTargets["Source and Third-Party Targets"]
    ProtoTool -->|Generates| ProtoTargets["Protobuf Language Bindings"]
  end

  ThirdPartyDeps -->|e.g.| Abseil["@com_google_absl"]
  ThirdPartyDeps --> Protobuf["@com_google_protobuf"]
  ThirdPartyDeps --> GoogleTest["@com_google_googletest"]
  ThirdPartyDeps --> Glog["@com_github_glog_glog"]
  BuildRules --> RulesCC["rules_cc"]
  BuildRules --> RulesJava["rules_java"]
  BuildRules --> RulesApple["build_bazel_rules_apple"]

  PlatformFlags --> Android["Android"]
  PlatformFlags --> Linux["Linux"]
  PlatformFlags --> macOS["macOS"]
  PlatformFlags --> Windows["Windows"]
  PlatformFlags --> iOS["iOS"]

  ProtoTargets --> ProtoLibraryTargets["cc_proto_library, py_proto_library, java_proto_library, ..."]

  BF -->|Reference & Build| ProtoLibraryTargets
```

This diagram ties together key configuration elements: the `WORKSPACE` declares dependencies, `.bazelrc` sets build flags per platform, `BUILD` files define targets and dependencies, and specialized Starlark tools (`mediapipe_proto.bzl`) automate protobuf handling.

**Sources:** Aggregated from all cited files above.

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [Dockerfile](Dockerfile)
- [WORKSPACE](WORKSPACE)
- [docs/getting_started/install.md](docs/getting_started/install.md)
- [mediapipe/examples/desktop/hello_world/BUILD](mediapipe/examples/desktop/hello_world/BUILD)
- [mediapipe/tasks/ios/MediaPipeTasksAudio.podspec.template](mediapipe/tasks/ios/MediaPipeTasksAudio.podspec.template)
- [mediapipe/tasks/ios/MediaPipeTasksCommon.podspec.template](mediapipe/tasks/ios/MediaPipeTasksCommon.podspec.template)
- [mediapipe/tasks/ios/MediaPipeTasksText.podspec.template](mediapipe/tasks/ios/MediaPipeTasksText.podspec.template)
- [mediapipe/tasks/ios/MediaPipeTasksVision.podspec.template](mediapipe/tasks/ios/MediaPipeTasksVision.podspec.template)
- [mediapipe/tasks/metadata/BUILD](mediapipe/tasks/metadata/BUILD)
- [mediapipe/tasks/metadata/bundle_manifest.proto](mediapipe/tasks/metadata/bundle_manifest.proto)
- [mediapipe/tasks/metadata/face_detector_metadata_schema.fbs](mediapipe/tasks/metadata/face_detector_metadata_schema.fbs)
- [mediapipe/tasks/python/metadata/metadata_writers/BUILD](mediapipe/tasks/python/metadata/metadata_writers/BUILD)
- [mediapipe/tasks/python/metadata/metadata_writers/image_classifier.py](mediapipe/tasks/python/metadata/metadata_writers/image_classifier.py)
- [mediapipe/tasks/python/metadata/metadata_writers/metadata_info.py](mediapipe/tasks/python/metadata/metadata_writers/metadata_info.py)
- [mediapipe/tasks/python/metadata/metadata_writers/metadata_writer.py](mediapipe/tasks/python/metadata/metadata_writers/metadata_writer.py)
- [mediapipe/tasks/python/metadata/metadata_writers/object_detector.py](mediapipe/tasks/python/metadata/metadata_writers/object_detector.py)
- [mediapipe/tasks/python/metadata/metadata_writers/writer_utils.py](mediapipe/tasks/python/metadata/metadata_writers/writer_utils.py)
- [mediapipe/tasks/python/test/metadata/metadata_writers/BUILD](mediapipe/tasks/python/test/metadata/metadata_writers/BUILD)
- [mediapipe/tasks/python/test/metadata/metadata_writers/image_classifier_test.py](mediapipe/tasks/python/test/metadata/metadata_writers/image_classifier_test.py)
- [mediapipe/tasks/python/test/metadata/metadata_writers/metadata_info_test.py](mediapipe/tasks/python/test/metadata/metadata_writers/metadata_info_test.py)
- [mediapipe/tasks/python/test/metadata/metadata_writers/metadata_writer_test.py](mediapipe/tasks/python/test/metadata/metadata_writers/metadata_writer_test.py)
- [mediapipe/tasks/python/test/metadata/metadata_writers/object_detector_test.py](mediapipe/tasks/python/test/metadata/metadata_writers/object_detector_test.py)
- [mediapipe/tasks/testdata/metadata/BUILD](mediapipe/tasks/testdata/metadata/BUILD)
- [mediapipe/tasks/testdata/metadata/coco_ssd_mobilenet_v1_score_calibration.json](mediapipe/tasks/testdata/metadata/coco_ssd_mobilenet_v1_score_calibration.json)
- [mediapipe/tasks/testdata/metadata/efficientdet_lite0_v1.json](mediapipe/tasks/testdata/metadata/efficientdet_lite0_v1.json)
- [mediapipe/tasks/testdata/metadata/ssd_mobilenet_v1_no_metadata.json](mediapipe/tasks/testdata/metadata/ssd_mobilenet_v1_no_metadata.json)
- [mediapipe/tasks/testdata/text/BUILD](mediapipe/tasks/testdata/text/BUILD)
- [mediapipe/tasks/testdata/vision/BUILD](mediapipe/tasks/testdata/vision/BUILD)
- [mediapipe/tasks/web/BUILD](mediapipe/tasks/web/BUILD)
- [mediapipe/tasks/web/audio/BUILD](mediapipe/tasks/web/audio/BUILD)
- [mediapipe/tasks/web/audio/README.md](mediapipe/tasks/web/audio/README.md)
- [mediapipe/tasks/web/audio/index.ts](mediapipe/tasks/web/audio/index.ts)
- [mediapipe/tasks/web/core/fileset_resolver.ts.template](mediapipe/tasks/web/core/fileset_resolver.ts.template)
- [mediapipe/tasks/web/genai/BUILD](mediapipe/tasks/web/genai/BUILD)
- [mediapipe/tasks/web/genai/README.md](mediapipe/tasks/web/genai/README.md)
- [mediapipe/tasks/web/package.json](mediapipe/tasks/web/package.json)
- [mediapipe/tasks/web/text/BUILD](mediapipe/tasks/web/text/BUILD)
- [mediapipe/tasks/web/text/README.md](mediapipe/tasks/web/text/README.md)
- [mediapipe/tasks/web/text/index.ts](mediapipe/tasks/web/text/index.ts)
- [mediapipe/tasks/web/text/types.ts](mediapipe/tasks/web/text/types.ts)
- [mediapipe/tasks/web/vision/BUILD](mediapipe/tasks/web/vision/BUILD)
- [mediapipe/tasks/web/vision/README.md](mediapipe/tasks/web/vision/README.md)
- [mediapipe/tasks/web/vision/index.ts](mediapipe/tasks/web/vision/index.ts)
- [mediapipe/tasks/web/vision/types.ts](mediapipe/tasks/web/vision/types.ts)
- [third_party/com_github_glog_glog.diff](third_party/com_github_glog_glog.diff)
- [third_party/com_github_glog_glog_windows_patch.diff](third_party/com_github_glog_glog_windows_patch.diff)
- [third_party/curl.BUILD](third_party/curl.BUILD)
- [third_party/external_files.bzl](third_party/external_files.bzl)
- [third_party/nlohmann.BUILD](third_party/nlohmann.BUILD)
- [third_party/org_tensorflow_combine_cc_tests_link_extra_lib.diff](third_party/org_tensorflow_combine_cc_tests_link_extra_lib.diff)
- [third_party/org_tensorflow_compatibility_fixes.diff](third_party/org_tensorflow_compatibility_fixes.diff)
- [third_party/tensorflow_text_remove_tf_deps.diff](third_party/tensorflow_text_remove_tf_deps.diff)
- [third_party/tensorflow_text_stub_pywrap.diff](third_party/tensorflow_text_stub_pywrap.diff)
- [third_party/wasm_files.bzl](third_party/wasm_files.bzl)

</details>





This page documents how MediaPipe manages external dependencies, including fetched files, third-party libraries, and platform-specific components. It explains mechanisms used to declare, fetch, patch, and link these dependencies across different platforms and build environments.

For related information on Bazel configuration and platform builds, see sections [Bazel Configuration](6.1) and [Building for Different Platforms](6.3).

---

## Overview of External Dependencies in MediaPipe

MediaPipe integrates external dependencies through the following major categories:

1.  **External Files** — Downloaded assets like ML models, test images, and other binary resources managed via Bazel's `http_file` rule.
2.  **Third-Party Libraries** — Core C++ libraries such as TensorFlow, OpenCV, glog, protobuf, etc., integrated through Bazel `cc_library` rules and `http_archive` declarations in the `WORKSPACE`.
3.  **Platform-Specific Dependencies** — Native libraries and binaries tailored per platform (e.g., Android, iOS, Web) including packaging formats like Android AAR, iOS frameworks, and WebAssembly (WASM).
4.  **Java/Android Maven Dependencies** — External Java libraries included via Maven coordinates and Bazel `maven_install`.

MediaPipe uses Bazel's extensible build system with carefully managed patches, selects, and macros to ensure hermetic and reproducible builds.

### Dependency Flow Architecture

```mermaid
flowchart TD
    subgraph "Dependency Categories"
        ExternalFiles[/"External Files\n(models, images, binaries)"/]
        ThirdPartyLibs[/"Third-Party Libraries\n(OpenCV, glog, TensorFlow, etc.)"/]
        PlatformDeps[/"Platform-Specific Dependencies\n(Android, iOS, Web native components)"/]
        MavenDeps[/"Maven Java Dependencies\n(AndroidX libraries, Guava, etc.)"/]
    end

    subgraph "Definition and Fetching"
        ExternalFilesBzl["third_party/external_files.bzl"]
        ThirdPartyBuild["third_party/BUILD"]
        WorkspaceFile["WORKSPACE"]
        WasmFilesBzl["third_party/wasm_files.bzl"]
    end

    ExternalFilesBzl --> ExternalFiles
    ThirdPartyBuild --> ThirdPartyLibs
    WorkspaceFile --> ThirdPartyLibs
    WorkspaceFile --> MavenDeps
    WasmFilesBzl --> PlatformDeps

    subgraph "Usage/Integration"
        CoreFramework["Core C++ Frameworks"]
        AndroidApps["Android Applications"]
        iOSApps["iOS Applications"]
        WebTasks["Web Tasks"]
        Tasks["MediaPipe Task Libraries"]
    end

    ExternalFiles --> Tasks
    ExternalFiles --> CoreFramework
    ThirdPartyLibs --> CoreFramework
    ThirdPartyLibs --> AndroidApps
    ThirdPartyLibs --> iOSApps
    PlatformDeps --> AndroidApps
    PlatformDeps --> iOSApps
    PlatformDeps --> WebTasks
    MavenDeps --> AndroidApps
```

Sources:  
[third_party/external_files.bzl:9-11](), [WORKSPACE:1-172](), [third_party/wasm_files.bzl:9-11]().

---

## External Files

MediaPipe manages external files such as TensorFlow Lite models, test images, and other binary data via Bazel's `http_file` rules defined in the centrally maintained `third_party/external_files.bzl`. These files are hosted primarily in Google Cloud Storage and fetched during the build process ensuring integrity via SHA-256 hashes.

### Fetching and Verification Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant ExternalFilesBzl as third_party/external_files.bzl
    participant BazelBuild as Bazel Build System
    participant GCS as Google Cloud Storage

    Dev->>ExternalFilesBzl: Add http_file with name, sha256, URL
    Dev->>BazelBuild: Run build requesting external file
    BazelBuild->>ExternalFilesBzl: Load external file rules
    BazelBuild->>GCS: Download file by URL
    GCS-->>BazelBuild: Serve file bytes
    BazelBuild->>BazelBuild: Verify SHA256 hash
    BazelBuild->>Dev: Make file available under @name//:file
```

### External Files Definition Example

Each external file is declared as an `http_file` with integrity verification:

```python
http_file(
    name = "com_google_mediapipe_model_maker_models_gesture_recognizer_canned_gesture_classifier_tflite",
    sha256 = "ee121d85979de1b86126faabb0a0f4d2e4039c3e33e2cd687db50571001b24d0",
    urls = ["https://storage.googleapis.com/mediapipe-assets/model_maker/models/gesture_recognizer/canned_gesture_classifier.tflite?generation=1782183226378603"],
)
```
[third_party/external_files.bzl:13-16]()

### Usage in BUILD Files

External files are referred to using repository labels, e.g., `@com_google_mediapipe_model_maker_models_gesture_recognizer_gesture_embedder_tflite//:file`. These are included in targets such as `mediapipe_files` for test data or model assets.

Example for vision task test assets:

```python
mediapipe_files(srcs = [
    "burger.jpg",
    "cat.jpg",
    "face_landmarker.task",
])
```
[mediapipe/tasks/testdata/vision/BUILD:25-54]()

Sources:  
[third_party/external_files.bzl:1-122](), [mediapipe/tasks/testdata/vision/BUILD:25-54]().

---

## Third-Party Libraries

MediaPipe integrates core dependencies like TensorFlow, OpenCV, glog, protobuf, and others primarily via Bazel rules declared in `WORKSPACE` and `third_party/BUILD`. These provide cross-platform C++ libraries with platform-specific adaptations.

### Key Third-Party Dependencies

| Library     | Purpose                       | Integration Mechanism                      |
|-------------|-------------------------------|-------------------------------------------|
| **Abseil**  | C++ common utilities          | `http_archive` in `WORKSPACE`             |
| **OpenCV**  | Computer vision routines      | `cmake` and `alias` rules in `third_party/BUILD` |
| **glog**    | Logging framework             | Platform-specific `select` rules in `third_party/BUILD` |
| **Protobuf**| Serialization and messaging  | `http_archive` and protobuf macros        |
| **TensorFlow** | ML inference backend        | `http_archive` declarations in `WORKSPACE` |

### OpenCV Integration Details

OpenCV is integrated through a combination of source builds or prebuilt binaries depending on platform flags. The alias rule controls which variant is used:

```python
alias(
    name = "opencv",
    actual = select({
        ":opencv_source_build": ":opencv_cmake",
        ":opencv_ios_sim_arm64_source_build": "@ios_opencv_source//:opencv",
        "//conditions:default": ":opencv_binary",
    }),
    visibility = ["//visibility:public"],
)
```

The `opencv_cmake` target configures OpenCV with key modules:

```python
OPENCV_MODULES = [
    "calib3d",
    "features2d",
    "highgui",
    "video",
    "videoio",
    "imgcodecs",
    "imgproc",
    "core",
]
```

### Patching External Repositories

MediaPipe applies patches to fix issues in dependencies or tune them for its build environment. For instance, the `glog` library has patches applied for Windows support and to remove gflags dependency:

```python
http_archive(
    name = "com_github_glog_glog_windows",
    patch_args = [
        "-p1",
    ],
    patches = [
        "@//third_party:com_github_glog_glog.diff",
        "@//third_party:com_github_glog_glog_windows_patch.diff",
    ],
    sha256 = "170d08f80210b82d95563f4723a15095eff1aad1863000e8eeb569c96a98fefb",
    strip_prefix = "glog-3a0d4d22c5ae0b9a2216988411cfa6bf860cc372",
    urls = [
        "https://github.com/google/glog/archive/3a0d4d22c5ae0b9a2216988411cfa6bf860cc372.zip",
    ],
)
```
[WORKSPACE:80-94]()

Such patching ensures compatibility and controlled behavior across different platforms.

Sources:  
[WORKSPACE:11-172]().

---

## Platform-Specific Dependencies

MediaPipe manages platform-specific dependencies and toolchains with tailored configurations and deployment formats.

### Android and iOS

- Android dependencies use the NDK (Android Native Development Kit) configured via `.bazelrc` with specific toolchain and link options:

```bazelrc
build:android --cxxopt=-std=c++20
build:android --crosstool_top=//external:android/crosstool
build:android --linkopt=-landroid
build:android --linkopt=-llog
```
[.bazelrc:25-26, 58-66]()

- iOS builds specify Apple platform targets and CPU architectures:

```bazelrc
build:ios --apple_platform_type=ios
build:ios --copt=-fno-aligned-allocation
build:ios_arm64 --cpu=ios_arm64
```
[.bazelrc:83-84, 100-101]()

These settings control native compilation and linking behavior to ensure optimized platform support.

### Web (WASM)

The Web platform uses WebAssembly binaries and JavaScript loaders described in `third_party/wasm_files.bzl`. It declares assets via `http_file` rules:

```python
http_file(
    name = "com_google_mediapipe_tasks_web_vision_wasm_vision_wasm_module_internal_js",
    sha256 = "f38d9239c23e3591dc1fdd4774b3a51cbcda327cb2a895885f0129664471d102",
    urls = ["https://storage.googleapis.com/mediapipe-assets/wasm/tasks/web/vision/wasm/vision_wasm_module_internal.js?generation=1790967785436037"],
)
```
[third_party/wasm_files.bzl:19-23]()

The Web API resolves these assets at runtime using the `FilesetResolver` class, which fetches the appropriate WASM binaries and JS wrappers for vision tasks and others.

Sources:  
[.bazelrc:25-108](), [third_party/wasm_files.bzl:1-128](), [mediapipe/tasks/web/vision/index.ts:39](), [mediapipe/tasks/web/core/fileset_resolver.ts.template:80-81]().

---

## Hermetic Python and WASM/Model Asset Management

### Hermetic Python

MediaPipe provides a controlled Python environment primarily through a curated `Dockerfile` and Bazel-managed Python dependencies. The `Dockerfile` pins Python packages like TensorFlow, protobuf, numpy, and OpenCV to specific versions for consistent hermetic builds:

```dockerfile
RUN pip3 install absl-py "numpy<2" jax[cpu] opencv-contrib-python protobuf==3.20.1
```
[Dockerfile:62]()

This environment prevents dependency drift and version conflicts especially critical for Python calculators and tools.

### WebAssembly and NPM Packaging

WebAssembly binaries and JS loaders are bundled with MediaPipe web tasks and published in NPM packages using `pkg_npm`. The packaging includes JS and WASM files as Bazel outputs, ensuring deployment-ready web bundles:

```python
pkg_npm(
    name = "vision_pkg",
    srcs = ["README.md"],
    package_json = "//mediapipe/tasks/web:package.json",
    substitutions = {
        "__NAME__": "vision",
        "__DESCRIPTION__": "MediaPipe Vision Tasks",
        "__TYPES__": "vision.d.ts",
    },
    deps = [
        "wasm/vision_wasm_internal.js",
        "wasm/vision_wasm_internal.wasm",
        "wasm/vision_wasm_module_internal.js",
        "wasm/vision_wasm_module_internal.wasm",
        "wasm/vision_wasm_nosimd_internal.js",
        "wasm/vision_wasm_nosimd_internal.wasm",
        ":vision_sources",
    ],
)
```
[mediapipe/tasks/web/vision/BUILD:133-150]()

At runtime, the Web API's `FilesetResolver` loads WASM/model assets into the browser environment for execution.

Sources:  
[Dockerfile:62](), [mediapipe/tasks/web/vision/BUILD:133-150](), [mediapipe/tasks/web/core/fileset_resolver.ts.template:80-81]().

---

## Code Entity Mapping

### External Dependency Rule Mapping

This diagram bridges natural language entities (asset types and libraries) to their code-level Bazel rule definitions, facilitating efficient developer navigation.

```mermaid
flowchart LR
    subgraph "Natural Language"
        Asset["Model Asset"]
        Lib["C++ Library"]
        Wasm["WASM Binary"]
        Proto["Proto Definition"]
    end

    subgraph "Code Entity"
        Asset --> ExternalFilesBzl["third_party/external_files.bzl"]
        Lib --> WorkspaceFile["WORKSPACE:http_archive"]
        Lib --> ThirdPartyBuild["third_party/BUILD:cc_library"]
        Wasm --> WasmFilesBzl["third_party/wasm_files.bzl"]
        Proto --> MediapipeProtoBzl["mediapipe/framework/tool/mediapipe_proto.bzl"]
    end

    ExternalFilesBzl --> HttpFile["http_file()"]
    WorkspaceFile --> HttpArchive["http_archive()"]
    ThirdPartyBuild --> Select["select() conditions"]
    WasmFilesBzl --> HttpFile
    MediapipeProtoBzl --> ProtoLibrary["proto_library()"]
```
Sources:  
[third_party/external_files.bzl:9-11](), [WORKSPACE:1-172](), [third_party/wasm_files.bzl:9-11]().

### Web Task Asset Resolution

Illustrates how Web API runtime components resolve WASM binaries and JS wrappers for vision tasks:

```mermaid
flowchart TD
    subgraph "Web API"
        FilesetResolver["FilesetResolver (mediapipe/tasks/web/core/fileset_resolver.ts.template)"]
        VisionTask["FaceDetector / FaceLandmarker (mediapipe/tasks/web/vision/index.ts)"]
    end

    subgraph "WASM Assets"
        V_Wasm["vision_wasm_internal.wasm (third_party/wasm_files.bzl)"]
        V_JS["vision_wasm_internal.js (third_party/wasm_files.bzl)"]
    end

    VisionTask --> FilesetResolver
    FilesetResolver --> V_Wasm
    FilesetResolver --> V_JS
```

Sources:  
[third_party/wasm_files.bzl:13-17](), [third_party/wasm_files.bzl:19-23](), [mediapipe/tasks/web/vision/index.ts:39](), [mediapipe/tasks/web/vision/index.ts:43](), [mediapipe/tasks/web/core/fileset_resolver.ts.template:80-81]().

---

## Summary Table of Key Files

| File Path                              | Role                                                                                |
|--------------------------------------|------------------------------------------------------------------------------------|
| `WORKSPACE`                          | High-level repository definitions, external archives, and toolchain configuration [WORKSPACE:1-172]() |
| `third_party/external_files.bzl`     | Centralized definition of remote model and test asset files via `http_file` rules [third_party/external_files.bzl:1-122]() |
| `third_party/wasm_files.bzl`          | WebAssembly binaries and JS loader external file definitions for web tasks [third_party/wasm_files.bzl:1-128]() |
| `third_party/BUILD`                   | Bazel build rules for third-party C++ libraries like OpenCV, glog, with platform-specific `select()` |
| `.bazelrc`                           | Platform-specific Bazel build flag configurations and toolchain settings [.bazelrc:1-135]() |

Sources:  
[WORKSPACE:1-172](), [third_party/external_files.bzl:1-122](), [third_party/wasm_files.bzl:1-128](), [.bazelrc:1-135]().

---

This detailed overview should assist developers and integrators in understanding how MediaPipe orchestrates its external dependencies, ensuring consistent, hermetic builds and streamlined multi-platform support.

---

# Page: Building for Different Platforms

# Building for Different Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/bot_config.yml](.github/bot_config.yml)
- [MANIFEST.in](MANIFEST.in)
- [mediapipe/calculators/core/default_side_packet_calculator.cc](mediapipe/calculators/core/default_side_packet_calculator.cc)
- [mediapipe/calculators/core/default_side_packet_calculator_test.cc](mediapipe/calculators/core/default_side_packet_calculator_test.cc)
- [mediapipe/calculators/image/image_properties_calculator.cc](mediapipe/calculators/image/image_properties_calculator.cc)
- [mediapipe/framework/api2/tag.h](mediapipe/framework/api2/tag.h)
- [mediapipe/framework/port/drishti_proto_alias_rules.bzl](mediapipe/framework/port/drishti_proto_alias_rules.bzl)
- [mediapipe/gpu/gl_simple_shaders.h](mediapipe/gpu/gl_simple_shaders.h)
- [mediapipe/gpu/gl_texture_buffer.cc](mediapipe/gpu/gl_texture_buffer.cc)
- [mediapipe/gpu/gl_texture_buffer.h](mediapipe/gpu/gl_texture_buffer.h)
- [mediapipe/gpu/gl_texture_util.cc](mediapipe/gpu/gl_texture_util.cc)
- [mediapipe/gpu/gl_texture_util.h](mediapipe/gpu/gl_texture_util.h)
- [mediapipe/gpu/gl_texture_view.cc](mediapipe/gpu/gl_texture_view.cc)
- [mediapipe/gpu/gl_texture_view.h](mediapipe/gpu/gl_texture_view.h)
- [mediapipe/gpu/gpu_buffer.cc](mediapipe/gpu/gpu_buffer.cc)
- [mediapipe/gpu/gpu_buffer.h](mediapipe/gpu/gpu_buffer.h)
- [mediapipe/gpu/gpu_buffer_format.cc](mediapipe/gpu/gpu_buffer_format.cc)
- [mediapipe/gpu/gpu_buffer_format.h](mediapipe/gpu/gpu_buffer_format.h)
- [mediapipe/gpu/gpu_buffer_storage.h](mediapipe/gpu/gpu_buffer_storage.h)
- [mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.cc](mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.cc)
- [mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.h](mediapipe/gpu/gpu_buffer_storage_cv_pixel_buffer.h)
- [mediapipe/gpu/gpu_buffer_test.cc](mediapipe/gpu/gpu_buffer_test.cc)
- [mediapipe/gpu/image_frame_view.h](mediapipe/gpu/image_frame_view.h)
- [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl](mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl)
- [mediapipe/java/com/google/mediapipe/solutioncore/BUILD](mediapipe/java/com/google/mediapipe/solutioncore/BUILD)
- [mediapipe/modules/face_geometry/BUILD](mediapipe/modules/face_geometry/BUILD)
- [mediapipe/modules/face_geometry/libs/BUILD](mediapipe/modules/face_geometry/libs/BUILD)
- [mediapipe/modules/hand_landmark/calculators/BUILD](mediapipe/modules/hand_landmark/calculators/BUILD)
- [mediapipe/modules/holistic_landmark/calculators/BUILD](mediapipe/modules/holistic_landmark/calculators/BUILD)
- [mediapipe/modules/objectron/calculators/BUILD](mediapipe/modules/objectron/calculators/BUILD)
- [mediapipe/objc/BUILD](mediapipe/objc/BUILD)
- [mediapipe/python/__init__.py](mediapipe/python/__init__.py)
- [mediapipe/python/framework_bindings.cc](mediapipe/python/framework_bindings.cc)
- [mediapipe/python/pybind/BUILD](mediapipe/python/pybind/BUILD)
- [mediapipe/python/pybind/model_ckpt_util.cc](mediapipe/python/pybind/model_ckpt_util.cc)
- [mediapipe/python/pybind/model_ckpt_util.h](mediapipe/python/pybind/model_ckpt_util.h)
- [mediapipe/tasks/ios/BUILD](mediapipe/tasks/ios/BUILD)
- [mediapipe/tasks/ios/audio/core/BUILD](mediapipe/tasks/ios/audio/core/BUILD)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m)
- [mediapipe/tasks/ios/build_ios_framework.sh](mediapipe/tasks/ios/build_ios_framework.sh)
- [mediapipe/tasks/ios/common/BUILD](mediapipe/tasks/ios/common/BUILD)
- [mediapipe/tasks/ios/common/sources/MPPCommon.h](mediapipe/tasks/ios/common/sources/MPPCommon.h)
- [mediapipe/tasks/ios/ios_build_rules.bzl](mediapipe/tasks/ios/ios_build_rules.bzl)
- [mediapipe/tasks/ios/test/audio/core/BUILD](mediapipe/tasks/ios/test/audio/core/BUILD)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m](mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD)
- [mediapipe/tasks/python/vision/__init__.py](mediapipe/tasks/python/vision/__init__.py)
- [mediapipe/tasks/python/vision/drawing_styles.py](mediapipe/tasks/python/vision/drawing_styles.py)
- [mediapipe/tasks/python/vision/drawing_utils.py](mediapipe/tasks/python/vision/drawing_utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [third_party/flatbuffers/build_defs.bzl](third_party/flatbuffers/build_defs.bzl)
- [third_party/halide.BUILD](third_party/halide.BUILD)
- [third_party/halide/BUILD.bazel](third_party/halide/BUILD.bazel)
- [third_party/halide/halide.bzl](third_party/halide/halide.bzl)

</details>



This wiki page provides detailed guidance on building MediaPipe for various target platforms including Android, iOS, web, and desktop environments (Linux, macOS, Windows). It covers platform-specific build configurations, key build targets, packaging formats, and scripts provided by MediaPipe to facilitate creating deployable artifacts such as AAR packages for Android, XCFrameworks for iOS, WebAssembly and JavaScript bundles for web, native libraries/binaries for desktops, and Docker-based build environments.

For foundational information about the general installation and setup, see [docs/getting_started/install.md:1-100](). For core build system design, see section 6.1.

---

## Overview of the MediaPipe Build System

MediaPipe uses **Bazel** as its centralized build tool that unifies building across platforms, manages complex dependencies, and enables hermetic and reproducible builds [WORKSPACE:1-36]().

The build outputs vary depending on the platform:

- **Android:** AAR (Android Archive) packages combining Java/Kotlin and JNI native libraries [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:15-50]().
- **iOS:** Apple XCFrameworks facilitating multi-architecture binary packaging [mediapipe/tasks/ios/build_ios_framework.sh:1-145]() and [mediapipe/tasks/ios/BUILD:15-160]().
- **Web:** JavaScript and WebAssembly bundles [mediapipe/tasks/web/vision/BUILD:1-150](), [mediapipe/tasks/web/vision/index.ts:1-53]().
- **Desktop:** Native executables and libraries with platform-specific dependency management and Docker build environment support [Dockerfile:1-82]().

### MediaPipe Build System Architecture

```mermaid
flowchart TD
    subgraph "Build_Configuration"
        workspace["WORKSPACE<br>(External Dependencies Configuration)"]
        bazelrc[".bazelrc<br>(Platform-specific Build Configs)"]
        build_files["BUILD Files<br>(Define Build Targets)"]
    end
    
    subgraph "Build_System"
        bazel["Bazel Build Tool"]
    end
    
    subgraph "Platform_Outputs"
        android["Android: AAR Packages"]
        ios["iOS: XCFrameworks"]
        web["Web: JS/WASM Bundles"]
        desktop["Desktop: Native Binaries/Libraries"]
    end
    
    workspace --> bazel
    bazelrc --> bazel
    build_files --> bazel
    
    bazel --> android
    bazel --> ios
    bazel --> web
    bazel --> desktop
```

Sources: [WORKSPACE:1-36](), [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:1-50](), [mediapipe/tasks/ios/build_ios_framework.sh:1-145](), [mediapipe/tasks/web/vision/BUILD:1-150]()

---

## Building for Android

MediaPipe builds Android packages as AARs containing Java source code combined with JNI native libraries compiled from C++.

### Android Build Architecture

```mermaid
flowchart TD
    subgraph "Android_Build_Process"
        direction LR
        java_src["Java Source Files"]
        cc_libs["C++ Calculators and Native Code"]
        proto_defs["Proto Definitions (Java Lite)"]
        
        android_library["android_library<br>(Compiles Java with proto support)"]
        cc_binary["cc_binary<br>(Builds JNI .so library)"]
        aar_rule["mediapipe_aar<br>(Packages final AAR)"]
        
        java_src --> android_library
        proto_defs --> android_library
        cc_libs --> cc_binary
        
        android_library --> aar_rule
        cc_binary --> aar_rule
        
        aar_rule --> final_aar["MediaPipe AAR Package<br>(Ready for Integration)"]
    end
    
    subgraph "MediaPipe_Android_Task_AARs"
        core_aar["tasks_core.aar"]
        vision_aar["tasks_vision.aar"]
        audio_aar["tasks_audio.aar"]
        text_aar["tasks_text.aar"]
    end
    
    final_aar --> core_aar
    final_aar --> vision_aar
    final_aar --> audio_aar
    final_aar --> text_aar
```

### Key Bazel Build Rules for Android

- `android_library`: Builds Java sources with protobuf Lite generated classes to produce the Java layer of the AAR [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:145-160]().
- `cc_binary`: Builds native JNI libraries (.so) from C++ calculators, also handling JNI bridge code [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:175-180]().
- `mediapipe_aar`: Bazel macro that packages native libraries with Java code into final AARs [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:48-64]().

### Example Android Build Commands

Build core and vision task AARs specifying CPU architectures for fat APKs:

```bash
# Build Core Task AAR
bazel build -c opt --fat_apk_cpu=arm64-v8a,armeabi-v7a \
    //mediapipe/tasks/java/com/google/mediapipe/tasks/core:tasks_core

# Build Vision Task AAR
bazel build -c opt --fat_apk_cpu=arm64-v8a,armeabi-v7a \
    //mediapipe/tasks/java/com/google/mediapipe/tasks/vision:tasks_vision
```

### Notice on JNI Libraries

- JNI binaries for tasks are built with `cc_library_with_tflite` which compiles native libraries that are loaded from the corresponding AAR [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD:21-50]().
- The GenAI LLM inference JNI library is separately loaded for specialized GenAI support [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:44-46]().

### Natural Language to Code Entity Mapping (Android)

```mermaid
graph LR
    "AAR Packaging Rule" -->|implemented_by| mediapipe_aar["mediapipe_aar (mediapipe_aar.bzl)"]
    "JNI Library Rule" -->|implemented_by| _mediapipe_jni["_mediapipe_jni (mediapipe_aar.bzl)"]
    "Vision Task AAR" -->|defined_in| vision_build["//mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD"]
    "Core JNI Library" -->|defined_in| model_resources_cache_jni["//mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni:model_resources_cache_jni"]
```

Sources: [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:48-64](), [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:167-174](), [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD:21-81](), [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD:21-50](), [mediapipe/tasks/java/com/google/mediapipe/tasks/genai/llminference/LlmInference.java:44-46]()

---

## Building for iOS

MediaPipe builds iOS frameworks as Apple XCFrameworks supporting multiple CPU architectures and device types.

### iOS Build Architecture

```mermaid
flowchart TD
    subgraph "iOS_Build_Pipeline"
        direction LR
        objc_src["Objective-C/Swift Sources"]
        cc_libs["C++ Core Calculators and Libraries"]

        xcframework_rule["mediapipe_static_xcframework<br>Creates XCFrameworks"]
        objc_library_rule["objc_library<br>Builds task graph libraries"]
        
        build_script["build_ios_framework.sh<br>Shell Script Wrapping Bazel Build"]

        objc_src --> xcframework_rule
        cc_libs --> objc_library_rule
        cc_libs --> xcframework_rule

        objc_library_rule --> build_script
        xcframework_rule --> build_script
        
        build_script --> final_frameworks["MediaPipe Tasks XCFrameworks"]
    end
    
    subgraph "iOS_Frameworks_Offered"
        common["MediaPipeTasksCommon"]
        vision["MediaPipeTasksVision"]
        audio["MediaPipeTasksAudio"]
        text["MediaPipeTasksText"]
        genai["MediaPipeTasksGenAI"]
    end

    final_frameworks --> common
    final_frameworks --> vision
    final_frameworks --> audio
    final_frameworks --> text
    final_frameworks --> genai
```

### iOS Build Script Usage

To build a specific iOS framework, set the environment variable `FRAMEWORK_NAME` and run the build script [mediapipe/tasks/ios/build_ios_framework.sh:16-26]():

```bash
# Example: Build the Vision tasks framework for iOS
FRAMEWORK_NAME=MediaPipeTasksVision ./mediapipe/tasks/ios/build_ios_framework.sh
```

The script validates platform and inputs before invoking Bazel build commands for multi-architecture configurations such as simulator fat binaries and device ARM64 binaries [mediapipe/tasks/ios/build_ios_framework.sh:100-147](). It then packages and optionally archives the produced XCFrameworks and copies them to a destination directory [mediapipe/tasks/ios/build_ios_framework.sh:149-154]().

### Key iOS Build Components

- `mediapipe_static_xcframework`: A Bazel macro generating XCFramework bundles [mediapipe/tasks/ios/BUILD:20-23]().
- `MediaPipeTaskGraphs`: An `objc_library` that includes the core graph calculators strongly linked to avoid stripping [mediapipe/tasks/ios/BUILD:175-178]().
- Podspec template files like `MediaPipeTasksVision.podspec.template` facilitate CocoaPods packaging [mediapipe/tasks/ios/BUILD:30-31]().
- OpenCV is conditionally built from source for iOS based on `config_setting` rules [mediapipe/tasks/ios/BUILD:51-98]().
- `TENSORFLOW_LITE_C_DEPS` lists TensorFlow Lite C API dependencies for iOS [mediapipe/tasks/ios/BUILD:40-49]().
- `MEDIAPIPE_TASKS_COMMON_DEPS` aggregates dependencies for the common iOS tasks framework [mediapipe/tasks/ios/BUILD:146-172]().
- `MPPAudioTaskRunner` is an Objective-C++ class that manages audio processing tasks on iOS [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm:1-151]().

### Natural Language to Code Entity Mapping (iOS)

```mermaid
graph LR
    "iOS Build Script" -->|invokes| build_ios_framework_sh["mediapipe/tasks/ios/build_ios_framework.sh"]
    "Static XCFramework Macro" -->|implemented_via| static_xcframework["mediapipe_static_xcframework (ios_build_rules.bzl)"]
    "Task Graphs ObjC Library" -->|defined_as| MediaPipeTaskGraphs["MediaPipeTaskGraphs (mediapipe/tasks/ios/BUILD)"]
    "Vision Podspec Template" -->|exported_as| vision_podspec["MediaPipeTasksVision.podspec.template (mediapipe/tasks/ios/BUILD)"]
    "Audio Task Runner" -->|implemented_by| MPPAudioTaskRunner["MPPAudioTaskRunner (mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm)"]
```

Sources: [mediapipe/tasks/ios/build_ios_framework.sh:1-145](), [mediapipe/tasks/ios/BUILD:15-178](), [mediapipe/tasks/ios/BUILD:30-31](), [mediapipe/tasks/ios/BUILD:51-98](), [mediapipe/tasks/ios/BUILD:40-49](), [mediapipe/tasks/ios/BUILD:146-172](), [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm:1-151]()

---

## Building for Web

MediaPipe supports web platforms by producing JavaScript and WebAssembly modules with modular task support.

### Web Build Architecture

The web builds incorporate:

- WebAssembly modules optimized for SIMD and non-SIMD environments.
- JavaScript wrappers and TypeScript bindings.
- Rollup bundling to create multiple module formats (ESM, CommonJS, IIFE).
- An NPM packaging system for easy consumption.

```mermaid
flowchart TD
    subgraph "Web_Build_Process"
        src_files["TypeScript Source Files"]
        wasm_files["WebAssembly Modules (.wasm) and JS Glue Code"]
        proto_defs["Proto-generated JS/TS types"]
        
        ts_library["ts_library<br>(Compiles TS to JS)"]
        rollup_bundle["rollup_bundle<br>(Creates JS bundles)"]
        pkg_npm["pkg_npm<br>(NPM Package Creation)"]
        
        src_files --> ts_library
        wasm_files --> ts_library
        proto_defs --> ts_library
        
        ts_library --> rollup_bundle
        rollup_bundle --> pkg_npm
        
        pkg_npm --> final_pkg["MediaPipe Web NPM Package"]
    end
```

### Web Vision Task Example

The Vision tasks package exports various task classes like `FaceDetector`, `HandLandmarker`, etc. from its `index.ts` entrypoint [mediapipe/tasks/web/vision/index.ts:1-53]() and is packaged in a Bazel `pkg_npm` target [mediapipe/tasks/web/vision/BUILD:1-150]().

Usage involves importing from the generated package and loading associated WASM modules.

Sources: [mediapipe/tasks/web/vision/BUILD:1-150](), [mediapipe/tasks/web/vision/index.ts:1-53]()

---

## Building for Desktop Platforms (Linux, macOS, Windows)

MediaPipe supports native desktop builds producing executables and shared libraries. Desktop builds rely on:

- System dependencies such as OpenCV, FFmpeg.
- Platform-specific tweaks in Bazel and external dependencies.
- GPU acceleration support varies by platform.

Linux and Windows have specific dependency version and compatibility notes, while macOS supports iOS build scripts as well [mediapipe/tasks/ios/build_ios_framework.sh:29-32]().
The `setup.py` script handles Python package building, including checking for Bazel, modifying OpenCV build rules for static linking, and adding `__init__.py` files for package discoverability [setup.py:84-162](). It also defines GPU options for desktop builds [setup.py:43-55]().
The `requirements.txt` file lists Python dependencies for desktop builds [requirements.txt:1-7]().

Sources: [mediapipe/tasks/ios/build_ios_framework.sh:29-32](), [setup.py:84-162](), [setup.py:43-55](), [requirements.txt:1-7]()

---

## Building with Docker

MediaPipe provides a Dockerfile to build inside a controlled container environment, ensuring consistent system dependencies and Bazel toolchain versions.

### Docker Build Components

```mermaid
flowchart TD
    subgraph "Docker_Build_Environment"
        ubuntu["Ubuntu 22.04 Base"]
        build_tools["Build Essentials, Clang 16, Bazel 7.4.1"]
        libraries["OpenCV, FFmpeg, Python3 Packages"]
        source_code["MediaPipe Source Code"]
        bazel_cmd["Bazel Build Commands"]
        artifacts["Build Artifacts"]
    end
    
    ubuntu --> build_tools
    ubuntu --> libraries
    source_code --> bazel_cmd
    build_tools --> bazel_cmd
    libraries --> bazel_cmd
    bazel_cmd --> artifacts
```

The Dockerfile installs:

- GNU build essentials and Clang 16 [Dockerfile:24-57]().
- Bazel version 7.4.1 [Dockerfile:70-77]().
- Python dependencies including numpy, jax, tensorflow [Dockerfile:59-65]().

This environment is ideal for reproducing consistent builds outside native host configurations.

Sources: [Dockerfile:1-82]()

---

## Common Build Options and Configurations

MediaPipe extensively uses protobuf for data exchange and code generation.

- `mediapipe_proto_library_impl` Starlark macro generates platform-specific proto libraries.
- Java Lite protobufs used for Android builds via `def_java_lite_proto`.
- C++ protobufs used for native and iOS builds via `def_cc_proto`.

These protos are defined and integrated in various BUILD and Starlark files [mediapipe/framework/tool/mediapipe_proto.bzl:45-170]().

GPU buffer formats are defined in `gpu_buffer_format.h` and `gpu_buffer_format.cc`, specifying how different pixel formats map to OpenGL texture formats and types [mediapipe/gpu/gpu_buffer_format.h:67-98](), [mediapipe/gpu/gpu_buffer_format.cc:77-185](). The `GlTextureBuffer` class handles the creation and wrapping of OpenGL textures [mediapipe/gpu/gl_texture_buffer.cc:41-53](). On Apple platforms, `MEDIAPIPE_GPU_BUFFER_USE_CV_PIXEL_BUFFER` is defined to enable CVPixelBuffer support [mediapipe/gpu/gpu_buffer_format.h:25-26]().

### Natural Language to Code Entity Mapping (GPU Buffer Formats)

```mermaid
graph LR
    "GPU Buffer Format Enum" -->|defined_in| GpuBufferFormat_enum["GpuBufferFormat (mediapipe/gpu/gpu_buffer_format.h)"]
    "GL Texture Info Struct" -->|defined_in| GlTextureInfo_struct["GlTextureInfo (mediapipe/gpu/gpu_buffer_format.h)"]
    "Format Mapping Function" -->|implemented_by| GlTextureInfoForGpuBufferFormat_func["GlTextureInfoForGpuBufferFormat (mediapipe/gpu/gpu_buffer_format.cc)"]
    "GL Texture Buffer Class" -->|implemented_by| GlTextureBuffer_class["GlTextureBuffer (mediapipe/gpu/gl_texture_buffer.cc)"]
    "CVPixelBuffer Support Macro" -->|defined_in| MEDIAPIPE_GPU_BUFFER_USE_CV_PIXEL_BUFFER_macro["MEDIAPIPE_GPU_BUFFER_USE_CV_PIXEL_BUFFER (mediapipe/gpu/gpu_buffer_format.h)"]
```

Sources: [mediapipe/framework/tool/mediapipe_proto.bzl:45-170](), [mediapipe/gpu/gpu_buffer_format.h:67-98](), [mediapipe/gpu/gpu_buffer_format.h:108-118](), [mediapipe/gpu/gpu_buffer_format.cc:77-185](), [mediapipe/gpu/gl_texture_buffer.cc:41-53](), [mediapipe/gpu/gpu_buffer_format.h:25-26]()

---

# Summary Diagram: Multi-Platform Build Mapping

This diagram illustrates the relationship between MediaPipe platform modules and the Bazel BUILD and script components responsible for producing platform-specific artifacts.

```mermaid
graph LR
    Android(Build Android AARs) --> mediapipe_aar_bzl["mediapipe_aar.bzl"]
    Android --> core_aar_build["//mediapipe/tasks/java/com/google/mediapipe/tasks/core:tasks_core"]
    Android --> vision_aar_build["//mediapipe/tasks/java/com/google/mediapipe/tasks/vision:tasks_vision"]

    iOS(Build iOS XCFrameworks) --> ios_build_script["build_ios_framework.sh"]
    iOS --> ios_build_rule["mediapipe_static_xcframework (ios_build_rules.bzl)"]
    iOS --> ios_objc_lib["MediaPipeTaskGraphs (//mediapipe/tasks/ios/BUILD)"]

    Web(Build JS + WASM bundles) --> ts_library["ts_library (//mediapipe/tasks/web/vision/BUILD)"]
    Web --> rollup_bundle["rollup_bundle (//mediapipe/tasks/web/vision/BUILD)"]
    Web --> wasm_files["WASM module assets (third_party/wasm_files.bzl)"]

    Desktop(Build native binaries) --> docker_build["Dockerfile build environment"]
    Desktop --> workspace_bazel["WORKSPACE dependencies"]
    Desktop --> setup_py["setup.py (Python packaging)"]
```

This knowledge bridges the language and platform layers with specific build artifacts and Bazel entities, aiding maintainers and integrators.

---

# References

Please consult the following key files for detailed implementation and build rule references:

- Android: `mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:1-180`
- Android task library example: `mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD:21-81`
- iOS framework build script: `mediapipe/tasks/ios/build_ios_framework.sh:1-145`
- iOS build rules and targets: `mediapipe/tasks/ios/BUILD:15-178`
- Web build rules and typescript entry: `mediapipe/tasks/web/vision/BUILD:1-151`, `mediapipe/tasks/web/vision/index.ts:1-54`
- Desktop Python packaging: `setup.py:1-194`
- Docker build environment: `Dockerfile:1-83`
- Proto generation macro: `mediapipe/framework/tool/mediapipe_proto.bzl:45-170`

These files contain the technical details on build targets, mechanisms, dependency wiring, and packaging scripts essential for each platform.

Sources: [mediapipe/java/com/google/mediapipe/mediapipe_aar.bzl:1-180](), [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD:21-81](), [mediapipe/tasks/ios/build_ios_framework.sh:1-145](), [mediapipe/tasks/ios/BUILD:15-178](), [mediapipe/tasks/web/vision/BUILD:1-150](), [mediapipe/tasks/web/vision/index.ts:1-53](), [setup.py:1-194](), [Dockerfile:1-82](), [mediapipe/framework/tool/mediapipe_proto.bzl:45-170]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/core/BUILD](mediapipe/calculators/core/BUILD)
- [mediapipe/calculators/core/begin_end_item_loop_calculator_graph_test.cc](mediapipe/calculators/core/begin_end_item_loop_calculator_graph_test.cc)
- [mediapipe/calculators/core/begin_item_loop_calculator.cc](mediapipe/calculators/core/begin_item_loop_calculator.cc)
- [mediapipe/calculators/core/begin_loop_calculator.cc](mediapipe/calculators/core/begin_loop_calculator.cc)
- [mediapipe/calculators/core/begin_loop_calculator.h](mediapipe/calculators/core/begin_loop_calculator.h)
- [mediapipe/calculators/core/clip_vector_size_calculator.cc](mediapipe/calculators/core/clip_vector_size_calculator.cc)
- [mediapipe/calculators/core/end_item_loop_calculator.cc](mediapipe/calculators/core/end_item_loop_calculator.cc)
- [mediapipe/calculators/core/end_loop_calculator.cc](mediapipe/calculators/core/end_loop_calculator.cc)
- [mediapipe/calculators/core/end_loop_calculator.h](mediapipe/calculators/core/end_loop_calculator.h)
- [mediapipe/calculators/core/split_vector_calculator.cc](mediapipe/calculators/core/split_vector_calculator.cc)

</details>



This guide provides practical information for developers working with MediaPipe, focusing on creating custom calculators, building MediaPipe graphs, and integrating machine learning models. It serves as a practical companion to the conceptual documentation in [MediaPipe Overview](#1) and [Core Framework](#2).

This page is a parent to more detailed subpages that cover:

- [Creating Custom Calculators](#7.1) — Explain how to create custom calculators for MediaPipe graphs, including the `CalculatorBase` interface, lifecycle, and modern API2/API3 node patterns.
- [Building MediaPipe Graphs](#7.2) — Guide developers through the process of building and configuring MediaPipe graphs, including subgraph composition and stream utilities.
- [Working with ML Models](#7.3) — Explain how to integrate and use ML models within MediaPipe, including TFLite model loading and tensor conversion.
- [Legacy Solutions and Examples](#7.4) — Document the legacy MediaPipe Solutions and the modules directory providing pre-built graph components.

---

## Creating Custom Calculators

Calculators are the fundamental building blocks in MediaPipe. Each calculator processes input data streams or side packets and produces output data according to its specific logic. They are registered using the `REGISTER_CALCULATOR` macro [mediapipe/calculators/core/end_loop_calculator.cc:37-37]().

They follow a lifecycle composed of several key methods:

```mermaid
graph TD
    subgraph "Lifecycle: CalculatorBase"
        GetContract["GetContract(CalculatorContract*)"]
        Open["Open(CalculatorContext*)"]
        Process["Process(CalculatorContext*)"]
        Close["Close(CalculatorContext*)"]
    end
    
    subgraph "Logic Flow"
        Init["Registration & Contract Validation"]
        Setup["Initialization & Header Setup"]
        Iterate["Continuous Packet Processing"]
        Teardown["Resource Cleanup"]
    end
    
    GetContract --> Init
    Open --> Setup
    Process --> Iterate
    Close --> Teardown
```

MediaPipe offers two primary APIs for implementing calculators:

- **Legacy API**: The `CalculatorBase` class interface [mediapipe/framework/calculator_base.h:50-140]().
- **Node API (API2/API3)**: A modern, type-safe API recommended for new development, built around static port declarations [mediapipe/framework/api2/port.h:1-16]() and simplified syntax [mediapipe/framework/api2/node.h:20-80]().

A minimal example calculator using the Legacy API:

```cpp
class SquareIntCalculator : public CalculatorBase {
 public:
  static absl::Status GetContract(CalculatorContract* cc) {
    cc->Inputs().Index(0).Set<int>();
    cc->Outputs().Index(0).SetSameAs(&cc->Inputs().Index(0));
    return absl::OkStatus();
  }

  absl::Status Process(CalculatorContext* cc) final {
    int value = cc->Inputs().Index(0).Value().Get<int>();
    cc->Outputs().Index(0).Add(new int(value * value), cc->InputTimestamp());
    return absl::OkStatus();
  }
};
```

For details, see [Creating Custom Calculators](#7.1).

**Sources:** [mediapipe/framework/calculator_base.h:50-140](), [mediapipe/framework/api2/node.h:20-80](), [mediapipe/calculators/core/end_loop_calculator.cc:37-37](), [mediapipe/framework/api2/port.h:1-16]().

---

## Building MediaPipe Graphs

MediaPipe graphs connect calculators to form data processing pipelines. Graphs are directed acyclic graphs that pass `Packet` [mediapipe/framework/packet.h:88-102]() objects between calculators.

There are two main approaches to building graphs:

```mermaid
flowchart LR
    subgraph "Natural Language Space (Developer Intent)"
        Define["Define Nodes & Connections"]
        ConfigExec["Set Executors & Handlers"]
    end
    
    subgraph "Code Entity Space"
        Builder["api2::builder::Graph"]
        ConfigProto["CalculatorGraphConfig (Proto)"]
        Runner["CalculatorGraph (Engine)"]
    end
    
    Define --> Builder
    ConfigExec --> Builder
    Builder -->|GetConfig| ConfigProto
    ConfigProto -->|Initialize| Runner
```

### Declarative Approach (Proto Config)

MediaPipe graphs can be defined declaratively using `CalculatorGraphConfig` proto messages that specify nodes, their calculators, and connections [mediapipe/framework/calculator.proto:246-310]().

### Programmatic Approach (Graph Builder API)

Alternatively, one can build graphs programmatically using MediaPipe's Graph Builder API (api2), which provides type-safe, fluent interfaces to construct nodes and connect streams [mediapipe/framework/api2/builder.h:191-210]():

```cpp
mediapipe::api2::builder::Graph graph;
auto base = graph.In("IN").SetName("base");
auto& foo = graph.AddNode("Foo");
base >> foo.In("BASE");
auto config = graph.GetConfig();
```

### Running a Graph

The `CalculatorGraph` class manages graph execution [mediapipe/framework/calculator_graph.h:109-126](). You can initialize it with a config and run it synchronously or asynchronously [mediapipe/framework/calculator_graph.h:85-108]().

```cpp
mediapipe::CalculatorGraph graph;
MP_RETURN_IF_ERROR(graph.Initialize(config));
MP_RETURN_IF_ERROR(graph.Run(extra_side_packets));
```

A common pattern for processing collections of items within a graph is using loop calculators. The `BeginLoopCalculator` [mediapipe/calculators/core/begin_loop_calculator.h:86-86]() and `EndLoopCalculator` [mediapipe/calculators/core/end_loop_calculator.h:36-36]() are used for iterable collections, while `BeginItemLoopCalculator` [mediapipe/calculators/core/begin_item_loop_calculator.cc:87-87]() and `EndItemLoopCalculator` [mediapipe/calculators/core/end_item_loop_calculator.cc:45-45]() handle fixed-size sets of items.

```mermaid
graph TD
    InputIterable["Input: ITERABLE:input_iterable (IterableT)"]
    InputClone["Input: CLONE:extra_input (ExtraT)"]
    BeginLoop["BeginLoopInputTCalculator"]
    InputToOutput["InputToOutputConverter"]
    EndLoop["EndLoopOutputTCalculator"]
    OutputIterable["Output: ITERABLE:output_iterable (OutputIterT)"]

    InputIterable --> BeginLoop
    InputClone --> BeginLoop
    BeginLoop -- "ITEM:input_iterator (InputT)" --> InputToOutput
    BeginLoop -- "CLONE:cloned_extra_input (ExtraT)" --> InputToOutput
    BeginLoop -- "BATCH_END:iterable_ts (Timestamp)" --> EndLoop
    InputToOutput -- "OUTPUT:output_iterator (OutputT)" --> EndLoop
    EndLoop --> OutputIterable
```
Sources: [mediapipe/calculators/core/begin_loop_calculator.h:40-61]()

For details, see [Building MediaPipe Graphs](#7.2).

**Sources:** [mediapipe/framework/calculator_graph.h:74-109](), [mediapipe/framework/api2/builder.h:191-210](), [mediapipe/framework/api2/builder_test.cc:31-67](), [mediapipe/framework/calculator_graph.cc:137-171](), [mediapipe/calculators/core/begin_loop_calculator.h:86-86](), [mediapipe/calculators/core/end_loop_calculator.h:36-36](), [mediapipe/calculators/core/begin_item_loop_calculator.cc:87-87](), [mediapipe/calculators/core/end_item_loop_calculator.cc:45-45]().

---

## Working with ML Models

MediaPipe supports integrating ML models via specialized calculators. It abstracts the ML inference backend, including CPU and GPU acceleration.

### Inference Backends

MediaPipe provides various inference runners, including:
- **CPU**: Standard inference using TFLite.
- **GPU**: Accelerated inference using OpenGL or Metal.
- **XNNPACK**: Optimized CPU inference [mediapipe/framework/calculator_graph.cc:62-67]().

### Building an ML Pipeline

A typical MediaPipe ML pipeline looks like:

```mermaid
flowchart LR
    Input["Input (ImageFrame/Image)"] --> Preprocess["ImageToTensorCalculator"]
    Preprocess --> |"Tensor"| Inference["InferenceCalculator"]
    Inference --> |"Tensor (Output)"| Postprocess["TensorsToDetectionsCalculator"]
    Postprocess --> Output["Output (Detections)"]
```

For details, see [Working with ML Models](#7.3).

**Sources:** [mediapipe/framework/calculator_graph.cc:62-67](), [mediapipe/calculators/tensor/tensor_span.h:25-40]().

---

## Legacy Solutions and Examples

MediaPipe provides legacy Solutions for common computer vision tasks like face mesh and hand tracking. These are often found in the `mediapipe/modules/` directory as pre-built graph components [mediapipe/framework/calculator_graph.h:56-56](). Pre-built desktop examples provide reference implementations for common use cases [mediapipe/framework/calculator_graph.h:102-108]().

For details, see [Legacy Solutions and Examples](#7.4).

---

## Summary Diagram Connecting Concepts to Code Entities

```mermaid
flowchart TB
    subgraph "Development Topics"
      CALCS["Creating Custom Calculators"]
      GRAPHS["Building MediaPipe Graphs"]
      ML["Working with ML Models"]
    end

    subgraph "Code Entities & Files"
      CalcBase["CalculatorBase (calculator_base.h)"]
      NodeAPI["Node API (api2/node.h)"]
      CalcGraph["CalculatorGraph (calculator_graph.h)"]
      GraphBuilder["Graph Builder (api2/builder.h)"]
      Packet["Packet (packet.h)"]
      BeginLoopCalc["BeginLoopCalculator (begin_loop_calculator.h)"]
      EndLoopCalc["EndLoopCalculator (end_loop_calculator.h)"]
      BeginItemLoopCalc["BeginItemLoopCalculator (begin_item_loop_calculator.cc)"]
      EndItemLoopCalc["EndItemLoopCalculator (end_item_loop_calculator.cc)"]

      CALCS --> CalcBase
      CALCS --> NodeAPI
      GRAPHS --> CalcGraph
      GRAPHS --> GraphBuilder
      GRAPHS --> Packet
      GRAPHS --> BeginLoopCalc
      GRAPHS --> EndLoopCalc
      GRAPHS --> BeginItemLoopCalc
      GRAPHS --> EndItemLoopCalc
    end
```

---

## Additional Developer Tips

- **Performance**: Use the MediaPipe profiler to identify bottlenecks in your graph [mediapipe/framework/calculator_graph.h:46-46]().
- **Memory Management**: Packets are reference-counted, making shallow copies fast and efficient [mediapipe/framework/packet.h:77-80]().
- **Type Safety**: Prefer the API2 `builder` and `Node` interfaces to catch type mismatches at compile time [mediapipe/framework/api2/builder.h:185-190]().
- **Subgraphs**: Reuse graph logic by defining subgraphs that can be instantiated as nodes within other graphs [mediapipe/framework/calculator_graph.h:56-56]().

**Sources:**
- `mediapipe/framework/calculator_base.h:50-140`
- `mediapipe/framework/api2/node.h:20-80`
- `mediapipe/framework/api2/builder.h:1-100`
- `mediapipe/framework/calculator_graph.h:74-171`
- `mediapipe/framework/packet.h:74-115`
- `mediapipe/framework/api2/port.h:1-68`
- `mediapipe/calculators/core/begin_loop_calculator.h:86-86`
- `mediapipe/calculators/core/end_loop_calculator.h:36-36`
- `mediapipe/calculators/core/begin_item_loop_calculator.cc:87-87`
- `mediapipe/calculators/core/end_item_loop_calculator.cc:45-45`

---

# Page: Creating Custom Calculators

# Creating Custom Calculators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/core/BUILD](mediapipe/calculators/core/BUILD)
- [mediapipe/calculators/core/begin_end_item_loop_calculator_graph_test.cc](mediapipe/calculators/core/begin_end_item_loop_calculator_graph_test.cc)
- [mediapipe/calculators/core/begin_end_loop_calculator_graph_test.cc](mediapipe/calculators/core/begin_end_loop_calculator_graph_test.cc)
- [mediapipe/calculators/core/begin_item_loop_calculator.cc](mediapipe/calculators/core/begin_item_loop_calculator.cc)
- [mediapipe/calculators/core/begin_loop_calculator.cc](mediapipe/calculators/core/begin_loop_calculator.cc)
- [mediapipe/calculators/core/begin_loop_calculator.h](mediapipe/calculators/core/begin_loop_calculator.h)
- [mediapipe/calculators/core/clip_vector_size_calculator.cc](mediapipe/calculators/core/clip_vector_size_calculator.cc)
- [mediapipe/calculators/core/clip_vector_size_calculator_test.cc](mediapipe/calculators/core/clip_vector_size_calculator_test.cc)
- [mediapipe/calculators/core/concatenate_vector_calculator_test.cc](mediapipe/calculators/core/concatenate_vector_calculator_test.cc)
- [mediapipe/calculators/core/end_item_loop_calculator.cc](mediapipe/calculators/core/end_item_loop_calculator.cc)
- [mediapipe/calculators/core/end_loop_calculator.cc](mediapipe/calculators/core/end_loop_calculator.cc)
- [mediapipe/calculators/core/end_loop_calculator.h](mediapipe/calculators/core/end_loop_calculator.h)
- [mediapipe/calculators/core/gate_calculator.cc](mediapipe/calculators/core/gate_calculator.cc)
- [mediapipe/calculators/core/gate_calculator.proto](mediapipe/calculators/core/gate_calculator.proto)
- [mediapipe/calculators/core/gate_calculator_test.cc](mediapipe/calculators/core/gate_calculator_test.cc)
- [mediapipe/calculators/core/matrix_to_vector_calculator.cc](mediapipe/calculators/core/matrix_to_vector_calculator.cc)
- [mediapipe/calculators/core/merge_calculator.cc](mediapipe/calculators/core/merge_calculator.cc)
- [mediapipe/calculators/core/merge_calculator.h](mediapipe/calculators/core/merge_calculator.h)
- [mediapipe/calculators/core/merge_calculator_test.cc](mediapipe/calculators/core/merge_calculator_test.cc)
- [mediapipe/calculators/core/packet_resampler_calculator.cc](mediapipe/calculators/core/packet_resampler_calculator.cc)
- [mediapipe/calculators/core/packet_resampler_calculator.h](mediapipe/calculators/core/packet_resampler_calculator.h)
- [mediapipe/calculators/core/packet_resampler_calculator.proto](mediapipe/calculators/core/packet_resampler_calculator.proto)
- [mediapipe/calculators/core/packet_resampler_calculator_test.cc](mediapipe/calculators/core/packet_resampler_calculator_test.cc)
- [mediapipe/calculators/core/packet_thinner_calculator_test.cc](mediapipe/calculators/core/packet_thinner_calculator_test.cc)
- [mediapipe/calculators/core/pass_through_calculator.cc](mediapipe/calculators/core/pass_through_calculator.cc)
- [mediapipe/calculators/core/pass_through_calculator.h](mediapipe/calculators/core/pass_through_calculator.h)
- [mediapipe/calculators/core/pass_through_calculator_test.cc](mediapipe/calculators/core/pass_through_calculator_test.cc)
- [mediapipe/calculators/core/split_proto_list_calculator_test.cc](mediapipe/calculators/core/split_proto_list_calculator_test.cc)
- [mediapipe/calculators/core/split_vector_calculator.cc](mediapipe/calculators/core/split_vector_calculator.cc)
- [mediapipe/calculators/core/split_vector_calculator_test.cc](mediapipe/calculators/core/split_vector_calculator_test.cc)
- [mediapipe/calculators/core/stream_to_side_packet_calculator_test.cc](mediapipe/calculators/core/stream_to_side_packet_calculator_test.cc)
- [mediapipe/calculators/tensor/tensor_span.cc](mediapipe/calculators/tensor/tensor_span.cc)
- [mediapipe/calculators/tensor/tensor_span.h](mediapipe/calculators/tensor/tensor_span.h)
- [mediapipe/calculators/util/BUILD](mediapipe/calculators/util/BUILD)
- [mediapipe/calculators/util/inverse_matrix_calculator.h](mediapipe/calculators/util/inverse_matrix_calculator.h)
- [mediapipe/calculators/util/landmark_letterbox_removal_calculator.cc](mediapipe/calculators/util/landmark_letterbox_removal_calculator.cc)
- [mediapipe/calculators/util/landmark_projection_calculator.cc](mediapipe/calculators/util/landmark_projection_calculator.cc)
- [mediapipe/calculators/util/landmark_projection_calculator.h](mediapipe/calculators/util/landmark_projection_calculator.h)
- [mediapipe/calculators/util/landmark_projection_calculator_test.cc](mediapipe/calculators/util/landmark_projection_calculator_test.cc)
- [mediapipe/calculators/util/landmarks_refinement_calculator.cc](mediapipe/calculators/util/landmarks_refinement_calculator.cc)
- [mediapipe/calculators/util/landmarks_refinement_calculator.h](mediapipe/calculators/util/landmarks_refinement_calculator.h)
- [mediapipe/calculators/util/to_image_calculator.cc](mediapipe/calculators/util/to_image_calculator.cc)
- [mediapipe/calculators/util/to_image_calculator.h](mediapipe/calculators/util/to_image_calculator.h)
- [mediapipe/calculators/util/to_image_calculator_test.cc](mediapipe/calculators/util/to_image_calculator_test.cc)
- [mediapipe/calculators/util/visibility_copy_calculator.cc](mediapipe/calculators/util/visibility_copy_calculator.cc)
- [mediapipe/calculators/util/visibility_copy_calculator.h](mediapipe/calculators/util/visibility_copy_calculator.h)
- [mediapipe/calculators/util/world_landmark_projection_calculator.cc](mediapipe/calculators/util/world_landmark_projection_calculator.cc)
- [mediapipe/calculators/util/world_landmark_projection_calculator.h](mediapipe/calculators/util/world_landmark_projection_calculator.h)
- [mediapipe/calculators/util/world_landmark_projection_calculator_test.cc](mediapipe/calculators/util/world_landmark_projection_calculator_test.cc)
- [mediapipe/examples/desktop/autoflip/quality/kinematic_path_solver.proto](mediapipe/examples/desktop/autoflip/quality/kinematic_path_solver.proto)
- [mediapipe/framework/api2/BUILD](mediapipe/framework/api2/BUILD)
- [mediapipe/framework/api2/builder.h](mediapipe/framework/api2/builder.h)
- [mediapipe/framework/api2/builder_test.cc](mediapipe/framework/api2/builder_test.cc)
- [mediapipe/framework/api2/port.h](mediapipe/framework/api2/port.h)
- [mediapipe/framework/api2/port_test.cc](mediapipe/framework/api2/port_test.cc)
- [mediapipe/framework/api3/internal/graph_builder.h](mediapipe/framework/api3/internal/graph_builder.h)
- [mediapipe/framework/api3/internal/graph_builder_test.cc](mediapipe/framework/api3/internal/graph_builder_test.cc)
- [mediapipe/objc/MPPCameraInputSource.h](mediapipe/objc/MPPCameraInputSource.h)

</details>



This guide explains how to create custom calculators in MediaPipe. Calculators are the fundamental processing units in MediaPipe graphs, performing operations on packets of data. Understanding how to create custom calculators allows you to extend MediaPipe with custom functionality tailored to your application's needs.

For information about using existing calculators and connecting them in a graph, see [Building MediaPipe Graphs](#7.2).

---

## What are Calculators?

Calculators are the core processing nodes within a MediaPipe graph. Each calculator:

- Receives input packets via its **input streams**.
- Processes these inputs according to user-defined logic.
- Emits packets via its **output streams**.
- May receive static inputs or configuration via **input side packets**.
- Can produce **output side packets** for static or auxiliary outputs.

The dataflow through a calculator can be visualized as:

```mermaid
flowchart LR
    InputStreams["Input Streams"] --> CalculatorNode["Calculator"]
    InputSidePackets["Input Side Packets"] --> CalculatorNode
    CalculatorNode --> OutputStreams["Output Streams"]
    CalculatorNode --> OutputSidePackets["Output Side Packets"]
```

This diagram shows the bidirectional data flow: input/output streams carry timestamped data packets, while side packets carry static or constant data available throughout the graph lifecycle.

**Sources:** [mediapipe/framework/calculator_base.h:30-80](), [mediapipe/framework/calculator_graph.h:75-110]()

---

## Calculator Lifecycle

Each calculator follows a defined lifecycle orchestrated by the MediaPipe framework involving static, one-time, repeated, and termination phases:

```mermaid
stateDiagram-v2
    [*] --> GetContract
    GetContract --> Open
    Open --> Process
    Process --> Process : repeat for each timestamp
    Process --> Close
    Close --> [*]

    note right of GetContract
        Declare inputs, outputs,
        side packets, and types
    end note

    note right of Open
        Initialize state and resources
        Parse options & configs
    end note

    note right of Process
        Receive input packets,
        perform processing,
        send outputs
    end note

    note right of Close
        Clean up resources,
        finalize states
    end note
```

- **GetContract()**: Static method to define the contract of the calculator (inputs, outputs, side packets, and their types). [mediapipe/framework/calculator_base.h:71-78]()
- **Open()**: Called once before processing starts to allocate resources and parse options. [mediapipe/framework/calculator_base.h:85-88]()
- **Process()**: Called repeatedly, once for each input timestamp, processes inputs and produces outputs. [mediapipe/framework/calculator_base.h:97-101]()
- **Close()**: Called once after all input streams are closed to release resources. [mediapipe/framework/calculator_base.h:105-108]()

**Sources:** [mediapipe/framework/calculator_base.h:45-120](), [mediapipe/framework/calculator_node.cc:45-130]()

---

## The CalculatorBase Interface

To create a traditional custom calculator, extend the `mediapipe::CalculatorBase` abstract class from `calculator_base.h`. At minimum, override the lifecycle methods mentioned above.

Example snippet defining the interface skeleton:

```cpp
class MyCustomCalculator : public mediapipe::CalculatorBase {
 public:
  static absl::Status GetContract(CalculatorContract* cc);
  
  absl::Status Open(CalculatorContext* cc) override;
  absl::Status Process(CalculatorContext* cc) override;
  absl::Status Close(CalculatorContext* cc) override;
};
```

**Sources:** [mediapipe/framework/calculator_base.h:40-130](), [mediapipe/framework/calculator_context.h:30-70]()

---

## Registering Your Calculator

Your class must be registered with the framework so it can be referenced by name in graph configurations. This is typically done using the `REGISTER_CALCULATOR` macro.

```cpp
REGISTER_CALCULATOR(MyCustomCalculator);
```

This macro hooks your calculator class into the internal type registry under the name `"MyCustomCalculator"`.
For example, `PacketResamplerCalculator` is registered in [mediapipe/calculators/core/packet_resampler_calculator.cc:45](), and `ReproducibleResamplerCalculatorForTesting` is registered in [mediapipe/calculators/core/packet_resampler_calculator_test.cc:176]().
Many core calculators like `EndLoopNormalizedRectCalculator` are registered in [mediapipe/calculators/core/end_loop_calculator.cc:37-91](), and `SplitTfLiteTensorVectorCalculator` in [mediapipe/calculators/core/split_vector_calculator.cc:53-103]().

**Sources:** [mediapipe/framework/calculator_base.cc:25-35](), [mediapipe/framework/calculator_graph_test.cc:111-111](), [mediapipe/calculators/core/packet_resampler_calculator.cc:45](), [mediapipe/calculators/core/packet_resampler_calculator_test.cc:176](), [mediapipe/calculators/core/end_loop_calculator.cc:37-91](), [mediapipe/calculators/core/split_vector_calculator.cc:53-103]()

---

## Implementing GetContract

Inside `GetContract()`, specify the number and types of input and output streams and side packets. This method receives a `CalculatorContract*` object, which is used to define the expected types and presence of inputs and outputs.

Example:

```cpp
absl::Status MyCustomCalculator::GetContract(CalculatorContract* cc) {
  cc->Inputs().Tag("INPUT").Set<int>();
  cc->Outputs().Tag("OUTPUT").SetSameAs(&cc->Inputs().Tag("INPUT"));
  return absl::OkStatus();
}
```

Types can be primitive types, protobufs, or MediaPipe-specific data classes (like `ImageFrame`) wrapped in packets.
For instance, `PacketResamplerCalculator::GetContract` [mediapipe/calculators/core/packet_resampler_calculator.cc:60-91]() sets input and output types, including handling optional `VIDEO_HEADER` and `SEED` side packets. `BeginLoopCalculator::GetContract` [mediapipe/calculators/core/begin_loop_calculator.h:90-136]() defines `ITERABLE`, `ITEM`, `BATCH_END`, and `CLONE` streams.

**Sources:** [mediapipe/framework/calculator_graph_test.cc:116-121](), [mediapipe/framework/calculator_base.h:65-100](), [mediapipe/calculators/core/packet_resampler_calculator.cc:60-91](), [mediapipe/calculators/core/begin_loop_calculator.h:90-136]()

---

## Implementing Open, Process, and Close

### Open

Initialize any state or allocate resources. Retrieve options if defined:

```cpp
absl::Status MyCustomCalculator::Open(CalculatorContext* cc) {
  const auto& options = cc->Options<MyCalculatorOptions>();
  // e.g., threshold_ = options.threshold();
  return absl::OkStatus();
}
```
An example of `Open` implementation can be seen in `PacketResamplerCalculator::Open` [mediapipe/calculators/core/packet_resampler_calculator.cc:122-165](), where it retrieves options, initializes member variables like `flush_last_packet_` and `jitter_`, and sets up the sampling strategy.

### Process

Called with each input timestamp. Access input packets via `cc->Inputs()`, produce output packets:

```cpp
absl::Status MyCustomCalculator::Process(CalculatorContext* cc) {
  const auto& input = cc->Inputs().Index(0).Value().Get<int>();
  
  // Perform processing
  int output = input * input;

  cc->Outputs().Index(0).Add(new int(output), cc->InputTimestamp());
  return absl::OkStatus();
}
```
The `BeginLoopCalculator::Process` method [mediapipe/calculators/core/begin_loop_calculator.h:138-152]() iterates through an input iterable, creates individual item packets, and forwards cloned packets, each with an incrementing internal timestamp.

### Close

Finalize and release resources:

```cpp
absl::Status MyCustomCalculator::Close(CalculatorContext* cc) {
  return absl::OkStatus();
}
```

**Sources:** [mediapipe/framework/calculator_base.h:100-160](), [mediapipe/framework/calculator_graph_test.cc:125-129](), [mediapipe/calculators/core/packet_resampler_calculator.cc:122-165](), [mediapipe/calculators/core/begin_loop_calculator.h:138-152]()

---

## Modern API2 / API3 Calculator Patterns

MediaPipe has evolved modern APIs (`api2`, `api3`) for cleaner, type-safe node definitions and easier calculator development.

### API2 Node Interface

Define a **Node Interface** class describing inputs/outputs/side packets as static typed members using `mediapipe::api2::Node`. This approach leverages C++ templates and static constexpr members to provide compile-time type checking and a more declarative way to define a calculator's contract.

```cpp
class MyCalculatorNode : public mediapipe::api2::Node {
 public:
  static constexpr Input<float> kIn{"INPUT"};
  static constexpr Output<float> kOut{"OUTPUT"};
  static constexpr SideInput<float> kConfig{"CONFIG"};

  MEDIAPIPE_NODE_INTERFACE(MyCalculatorNode, kIn, kOut, kConfig);
};
```
An example of an API2 node interface is `AddHeaderCalculator` [mediapipe/calculators/core/add_header_calculator.cc:28-32](), which defines `kIn` and `kOut` ports. Another example is `AlignHandToPoseInWorldCalculator` [mediapipe/calculators/util/align_hand_to_pose_in_world_calculator.h:30-36](), which defines multiple input and output ports for landmarks.

### API2 Node Implementation

Create the class implementing the node’s logic, using strongly typed `Input` and `Output` accessors. `NodeImpl` provides a modern bridge to the underlying framework, simplifying packet access and type handling.

```cpp
class MyCalculatorImpl : public mediapipe::api2::NodeImpl<MyCalculatorNode> {
 public:
  absl::Status Process(CalculatorContext* cc) override {
    float input = kIn(cc).Get();
    float output = input * 2.0f;
    kOut(cc).Send(output);
    return absl::OkStatus();
  }
};
```
The `AddHeaderCalculator` implementation [mediapipe/calculators/core/add_header_calculator.cc:34-46]() demonstrates how to access input packets using `kIn(cc).Get()` and send output packets using `kOut(cc).Send()`. Similarly, `AlignHandToPoseInWorldCalculator` [mediapipe/calculators/util/align_hand_to_pose_in_world_calculator.cc:40-80]() accesses multiple input landmarks and produces output landmarks.

**Sources:** [mediapipe/framework/api2/node.h:89-101](), [mediapipe/framework/api2/port.h:1-16](), [mediapipe/framework/api3/calculator_context.h:43-56](), [mediapipe/calculators/core/add_header_calculator.cc:28-32](), [mediapipe/calculators/core/add_header_calculator.cc:34-46](), [mediapipe/calculators/util/align_hand_to_pose_in_world_calculator.h:30-36](), [mediapipe/calculators/util/align_hand_to_pose_in_world_calculator.cc:40-80]()

---

## Calculator Options Protocol Buffers

Define calculator options in `.proto` files extending the generic `CalculatorOptions` proto. These options allow for configurable behavior without recompiling the calculator.

```proto
syntax = "proto2";
import "mediapipe/framework/calculator_options.proto";

message MyCalculatorOptions {
  extend mediapipe.CalculatorOptions {
    optional MyCalculatorOptions ext = 123456789;
  }
  optional int32 threshold = 1;
}
```
Examples of calculator options can be found in `mediapipe/calculators/core/BUILD`, where various calculators define their options protos, such as `concatenate_vector_calculator_proto` [mediapipe/calculators/core/BUILD:33-40]() and `packet_resampler_calculator_proto` [mediapipe/calculators/core/BUILD:60-67](). Similarly, `mediapipe/calculators/util/BUILD` defines options for utility calculators like `align_hand_to_pose_in_world_calculator_proto` [mediapipe/calculators/util/BUILD:41-47]() and `filter_detections_calculator_proto` [mediapipe/calculators/util/BUILD:87-93]().

Access these options during `Open()` via `cc->Options<T>()`.

**Sources:** [mediapipe/framework/calculator_options.proto:1-30](), [mediapipe/framework/calculator_context.h:204-210](), [mediapipe/calculators/core/BUILD:33-40](), [mediapipe/calculators/core/BUILD:60-67](), [mediapipe/calculators/util/BUILD:41-47](), [mediapipe/calculators/util/BUILD:87-93]()

---

## Common Data Types for Inputs and Outputs

Packets carry types such as primitive types, standard library types, or complex MediaPipe formats like `Image` or `Tensor`. The `Packet` class acts as a type-erased container for these data types, allowing for flexible data flow within the graph.

```mermaid
classDiagram
    class Packet {
        +template<T> Get() : const T&
        +Timestamp timestamp()
        +IsEmpty() : bool
    }

    class DataTypes {
        int
        float
        std::string
        Image
        Tensor
        protobuf messages
    }

    Packet --> DataTypes : contains
```

**Sources:** [mediapipe/framework/api2/packet.h:142-159](), [mediapipe/framework/api3/packet.h:93-103]()

---

## Handling Multiple Input Packets and Synchronization

By default, MediaPipe waits for packets from *all* input streams with the same timestamp before invoking `Process()`. This synchronization behavior can be modified with different **input stream handlers** in the graph config.

Common input stream handlers include:

- **DefaultInputStreamHandler**: Default synchronization waiting for all inputs matching timestamp.
- **ImmediateInputStreamHandler**: Processes packets as soon as they arrive without synchronization. [mediapipe/framework/api2/builder_test.cc:174-175]()
- **FixedSizeInputStreamHandler**: Limits the number of packets in the queue. [mediapipe/framework/api2/builder_test.cc:164-168]()

**Sources:** [mediapipe/framework/stream_handler.proto:1-50](), [mediapipe/framework/api2/builder_test.cc:156-216]()

---

## Special Calculator Patterns

### Source Calculators (No Inputs)

Generate data for the graph starting from nothing (e.g., camera source). These typically increment their own timestamps and are scheduled based on the graph's availability.

### Sink Calculators (No Outputs)

Consume data streams without forwarding further. Examples include the `CallbackCalculator` or various `Sink` utilities.

**Sources:** [mediapipe/framework/calculator_graph_test.cc:191-200](), [mediapipe/framework/calculator_graph.cc:99-110]()

---

## Testing Custom Calculators

Use `CalculatorRunner` to unit test calculators by simulating inputs and verifying outputs. This allows for isolated testing of calculator logic.

```cpp
TEST(MyCustomCalculatorTest, ProcessesCorrectly) {
  CalculatorRunner runner("MyCustomCalculator");
  runner.MutableInputs()->Index(0).packets.push_back(
      MakePacket<int>(10).At(Timestamp(0)));

  MP_ASSERT_OK(runner.Run());

  const auto& outputs = runner.Outputs().Index(0).packets;
  EXPECT_EQ(outputs.size(), 1);
  EXPECT_EQ(outputs[0].Get<int>(), 100);
}
```
Examples of calculator tests include `AddHeaderCalculatorTest` [mediapipe/calculators/core/BUILD:175-188](), `PacketResamplerCalculatorTest` [mediapipe/calculators/core/packet_resampler_calculator_test.cc:180-975](), and `GateCalculatorTest` [mediapipe/calculators/core/gate_calculator_test.cc:29-487](). These tests demonstrate setting up inputs, running the calculator, and asserting on output packets and timestamps.

**Sources:** [mediapipe/framework/calculator_runner.cc:20-50](), [mediapipe/framework/calculator_graph_test.cc:114-131](), [mediapipe/calculators/core/BUILD:175-188](), [mediapipe/calculators/core/packet_resampler_calculator_test.cc:180-975](), [mediapipe/calculators/core/gate_calculator_test.cc:29-487]()

---

## Calculator Best Practices

1.  **Error Handling**: Use `absl::Status` and `RET_CHECK` macros for robust error handling. [mediapipe/framework/calculator_graph_test.cc:143-144]()
2.  **Resource Management**: Allocate resources in `Open()` and clean them up in `Close()` to prevent leaks. [mediapipe/framework/calculator_base.h:80-108]()
3.  **Performance**: Minimize heap allocations and expensive operations inside `Process()` as it is called frequently.
4.  **Thread Safety**: Calculators are generally called in a single-threaded context for a specific node instance by the `Scheduler`. [mediapipe/framework/calculator_graph.cc:139-140]()
5.  **Back Edges**: For cyclic graphs, mark specific inputs as back edges to avoid deadlocks and ensure correct graph execution. [mediapipe/framework/api2/builder.h:124-127]()

**Sources:** [mediapipe/framework/calculator_base.h:80-160](), [mediapipe/framework/api2/builder.h:100-130]()

---

# Diagrams Bridging Natural Language to Code Entities

### 1. Calculator Lifecycle and Core Interface

```mermaid
flowchart LR
    subgraph MediaPipeFramework["mediapipe::framework"]
        CalculatorBase["CalculatorBase (class)"]
        CalculatorContract["CalculatorContract (class)"]
        CalculatorContext["CalculatorContext (class)"]
    end

    GetContract["GetContract(static method)"]
    Open["Open()"]
    Process["Process()"]
    Close["Close()"]

    CalculatorBase --> GetContract
    CalculatorBase --> Open
    CalculatorBase --> Process
    CalculatorBase --> Close

    GetContract --> CalculatorContract
    Open --> CalculatorContext
    Process --> CalculatorContext
    Close --> CalculatorContext
```

### 2. API2 Node Pattern Components

```mermaid
flowchart TB
    subgraph API2Node["mediapipe::api2"]
        NodeIntf["Node (base class)"]
        NodeImpl["NodeImpl (template)"]
        TypedPacket["Packet<T> (typed wrapper)"]
    end

    subgraph API3Node["mediapipe::api3"]
        SpecializedContext["CalculatorContext<NodeT> (specialized)"]
    end

    MyNode["YourCalculatorNode"]
    MyImpl["YourCalculatorImpl"]

    MyNode -- inherits --> NodeIntf
    MyImpl -- inherits --> NodeImpl
    MyImpl -- uses --> SpecializedContext
    MyImpl -- uses --> TypedPacket

    NodeImpl -- provides interface for --> MyImpl
```

---

**Sources:**
- [mediapipe/framework/calculator_base.h:1-201]()
- [mediapipe/framework/calculator_context.h:1-213]()
- [mediapipe/framework/api2/node.h:1-132]()
- [mediapipe/framework/api2/port.h:1-226]()
- [mediapipe/framework/api2/packet.h:1-174]()
- [mediapipe/framework/api3/calculator_context.h:1-160]()
- [mediapipe/framework/calculator_graph.cc:1-183]()
- [mediapipe/framework/api2/builder.h:1-206]()
- [mediapipe/framework/api2/builder_test.cc:1-216]()
- [mediapipe/framework/calculator_graph_test.cc:1-189]()
- [mediapipe/framework/calculator.proto:1-174]()

---

# Page: Building MediaPipe Graphs

# Building MediaPipe Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting_started/troubleshooting.md](docs/getting_started/troubleshooting.md)
- [mediapipe/calculators/tensorflow/unpack_media_sequence_calculator_test.cc](mediapipe/calculators/tensorflow/unpack_media_sequence_calculator_test.cc)
- [mediapipe/calculators/util/landmarks_smoothing_calculator.proto](mediapipe/calculators/util/landmarks_smoothing_calculator.proto)
- [mediapipe/framework/api2/stream/BUILD](mediapipe/framework/api2/stream/BUILD)
- [mediapipe/framework/api2/stream/image_size.h](mediapipe/framework/api2/stream/image_size.h)
- [mediapipe/framework/api2/stream/image_size_test.cc](mediapipe/framework/api2/stream/image_size_test.cc)
- [mediapipe/framework/api2/stream/loopback.h](mediapipe/framework/api2/stream/loopback.h)
- [mediapipe/framework/api2/stream/loopback_test.cc](mediapipe/framework/api2/stream/loopback_test.cc)
- [mediapipe/framework/api2/stream/merge.h](mediapipe/framework/api2/stream/merge.h)
- [mediapipe/framework/api2/stream/merge_test.cc](mediapipe/framework/api2/stream/merge_test.cc)
- [mediapipe/framework/api2/stream/presence.h](mediapipe/framework/api2/stream/presence.h)
- [mediapipe/framework/api2/stream/presence_test.cc](mediapipe/framework/api2/stream/presence_test.cc)
- [mediapipe/framework/api2/stream/segmentation_smoothing.cc](mediapipe/framework/api2/stream/segmentation_smoothing.cc)
- [mediapipe/framework/api2/stream/segmentation_smoothing.h](mediapipe/framework/api2/stream/segmentation_smoothing.h)
- [mediapipe/framework/api2/stream/segmentation_smoothing_test.cc](mediapipe/framework/api2/stream/segmentation_smoothing_test.cc)
- [mediapipe/framework/api2/stream/smoothing.cc](mediapipe/framework/api2/stream/smoothing.cc)
- [mediapipe/framework/api2/stream/smoothing.h](mediapipe/framework/api2/stream/smoothing.h)
- [mediapipe/framework/api2/stream/smoothing_test.cc](mediapipe/framework/api2/stream/smoothing_test.cc)
- [mediapipe/framework/calculator_context_test.cc](mediapipe/framework/calculator_context_test.cc)
- [mediapipe/framework/debug/BUILD](mediapipe/framework/debug/BUILD)
- [mediapipe/framework/debug/logging.cc](mediapipe/framework/debug/logging.cc)
- [mediapipe/framework/debug/logging.h](mediapipe/framework/debug/logging.h)
- [mediapipe/framework/debug/logging_test.cc](mediapipe/framework/debug/logging_test.cc)
- [mediapipe/framework/debug/testdata/sergey.png](mediapipe/framework/debug/testdata/sergey.png)
- [mediapipe/framework/packet_type.h](mediapipe/framework/packet_type.h)
- [mediapipe/framework/port/proto_ns.h](mediapipe/framework/port/proto_ns.h)
- [mediapipe/framework/profiler/graph_profiler.cc](mediapipe/framework/profiler/graph_profiler.cc)
- [mediapipe/framework/profiler/graph_profiler.h](mediapipe/framework/profiler/graph_profiler.h)
- [mediapipe/framework/profiler/graph_profiler_stub.h](mediapipe/framework/profiler/graph_profiler_stub.h)
- [mediapipe/framework/profiler/graph_profiler_test.cc](mediapipe/framework/profiler/graph_profiler_test.cc)
- [mediapipe/framework/profiler/graph_tracer.cc](mediapipe/framework/profiler/graph_tracer.cc)
- [mediapipe/framework/profiler/graph_tracer.h](mediapipe/framework/profiler/graph_tracer.h)
- [mediapipe/framework/profiler/graph_tracer_test.cc](mediapipe/framework/profiler/graph_tracer_test.cc)
- [mediapipe/framework/profiler/sharded_map_test.cc](mediapipe/framework/profiler/sharded_map_test.cc)
- [mediapipe/framework/tool/BUILD](mediapipe/framework/tool/BUILD)
- [mediapipe/framework/tool/fill_packet_set.cc](mediapipe/framework/tool/fill_packet_set.cc)
- [mediapipe/framework/tool/options_lib_template.cc](mediapipe/framework/tool/options_lib_template.cc)
- [mediapipe/framework/tool/options_registry.cc](mediapipe/framework/tool/options_registry.cc)
- [mediapipe/framework/tool/options_registry.h](mediapipe/framework/tool/options_registry.h)
- [mediapipe/framework/tool/packet_generator_wrapper_calculator.cc](mediapipe/framework/tool/packet_generator_wrapper_calculator.cc)
- [mediapipe/framework/tool/packet_generator_wrapper_calculator.h](mediapipe/framework/tool/packet_generator_wrapper_calculator.h)
- [mediapipe/framework/tool/simulation_clock.cc](mediapipe/framework/tool/simulation_clock.cc)
- [mediapipe/framework/tool/sink.cc](mediapipe/framework/tool/sink.cc)
- [mediapipe/framework/tool/sink.h](mediapipe/framework/tool/sink.h)
- [mediapipe/framework/tool/sink_test.cc](mediapipe/framework/tool/sink_test.cc)
- [mediapipe/framework/tool/template_parser.cc](mediapipe/framework/tool/template_parser.cc)
- [mediapipe/framework/tool/template_parser.h](mediapipe/framework/tool/template_parser.h)
- [mediapipe/framework/tool/test_util.cc](mediapipe/framework/tool/test_util.cc)
- [mediapipe/framework/tool/test_util.h](mediapipe/framework/tool/test_util.h)
- [mediapipe/framework/tool/test_util_test.cc](mediapipe/framework/tool/test_util_test.cc)
- [mediapipe/framework/tool/type_util.h](mediapipe/framework/tool/type_util.h)
- [mediapipe/java/com/google/mediapipe/components/MicrophoneHelper.java](mediapipe/java/com/google/mediapipe/components/MicrophoneHelper.java)
- [mediapipe/util/android/asset_manager_util.cc](mediapipe/util/android/asset_manager_util.cc)

</details>





This document explains the detailed process of building and configuring MediaPipe graphs, fundamental for defining media processing pipelines. It covers defining graphs in proto configs, programmatic graph construction with API2 builder, advanced features such as subgraphs, stream utilities, switch containers, and profiling facilities.

For creating custom calculators within graphs, refer to [Creating Custom Calculators](7.1), and for integrating ML models, see [Working with ML Models](7.3).

---

## What are MediaPipe Graphs?

MediaPipe graphs are directed acyclic graphs (DAGs) representing pipelines of data processing. Each node is a **calculator** — a processing unit with typed input/output streams and optional side packets. Edges are **streams** carrying timestamped, immutable **packets** between calculators [mediapipe/framework/calculator_graph.h:15-16]().

Graphs can be defined declaratively as protobuf configurations (`CalculatorGraphConfig`) or constructed programmatically via the API2 builder for strong typing and composability.

### MediaPipe Graph Structural Overview

```mermaid
graph LR
  subgraph MediaPipeGraph["MediaPipe Graph Structure"]
    InputStream[/"Input Stream"/] --> CalculatorA["Calculator A"]
    SidePacket[/"Side Packet"/] -.-> CalculatorA
    CalculatorA --> CalculatorB["Calculator B"]
    CalculatorB --> CalculatorC["Calculator C"]
    CalculatorC --> OutputStream[/"Output Stream"/]
  end
```

Sources:
- [mediapipe/framework/calculator_graph.h:109-110]()
- [mediapipe/framework/calculator_graph.cc:134-171]()

---

## Core Graph Components

### Calculators (Graph Nodes)

Calculators implement the core processing logic. Each calculator has:

- **Input Streams:** Receive timestamped packets.
- **Output Streams:** Produce packets for downstream calculators.
- **Input Side Packets:** Configuration/state provided at graph start.
- **Output Side Packets:** One-time outputs or configs.
- **Lifecycle Methods:** `GetContract()`, `Open()`, `Process()`, `Close()` [mediapipe/framework/calculator_base.h:185-201]().

They adhere to a contract specifying stream tags, types, and synchronization semantics [mediapipe/framework/validated_graph_config.cc:167-175]().

```mermaid
classDiagram
    class CalculatorNode {
      +Streams: Inputs, Outputs, SidePackets
      +GetContract()
      +Open()
      +Process()
      +Close()
    }
    
    class InputStreamManager {
      +Initialize()
      +SetHeader()
      +AddPacket()
    }
    
    class OutputStreamManager {
      +Initialize()
      +PropagateHeader()
      +AddPacket()
    }
    
    CalculatorNode "1" --o "n" InputStreamManager : manages inputs
    CalculatorNode "1" --o "n" OutputStreamManager : manages outputs
```

Sources:
- [mediapipe/framework/calculator_node.h:1-100]()
- [mediapipe/framework/calculator_base.h:185-201]()
- [mediapipe/framework/validated_graph_config.cc:167-175]()

---

### Packets: Data Units in Streams

Packets hold a single typed immutable data element with an associated timestamp.

Key properties:
- Typed access to contained object (`Get<T>()`).
- Immutability after creation.
- Timestamp synchronization for graph scheduling and temporal alignment [mediapipe/framework/calculator_graph.cc:112-125]().

```mermaid
classDiagram
    class Packet {
      +Timestamp timestamp
      +IsEmpty()
      +Get<T>()
    }
    
    class Timestamp {
      +Value()
      +IsSpecialValue()
    }
    
    Packet *-- Timestamp : "has"
```

Sources:
- [mediapipe/framework/packet.h:1-100]()
- [mediapipe/framework/timestamp.h:1-100]()

---

## Defining Graphs via Protocol Buffers

Graphs are most commonly defined declaratively using the `CalculatorGraphConfig` proto [mediapipe/framework/calculator_graph.h:146-150]().

### Streams Use Tag and Index Naming

Each stream connection uses tags and indices to associate multiple streams uniquely [mediapipe/framework/validated_graph_config.cc:180-185](). The framework validates these connections using a `ValidatedGraphConfig` which ensures all streams are connected to valid ports [mediapipe/framework/validated_graph_config.cc:16-25]().

```proto
node {
  calculator: "ConstantSidePacketCalculator"
  output_side_packet: "PACKET:0:int_packet"
  output_side_packet: "PACKET:1:bool_packet"
}
```

Sources:
- [mediapipe/framework/calculator.proto:72-85]()
- [mediapipe/framework/validated_graph_config.cc:167-185]()

---

### Calculator Options

Calculator behavior can be configured with options set in the graph proto [mediapipe/framework/calculator_options.proto:41](). MediaPipe uses an `OptionsRegistry` to manage the various protobuf extensions available for calculator configurations [mediapipe/framework/tool/options_registry.h:25-30]().

```proto
node {
  calculator: "ConstantSidePacketCalculator"
  options: {
    [mediapipe.ConstantSidePacketCalculatorOptions.ext]: {
      packet { int_value: 2 }
    }
  }
}
```

Sources:
- [mediapipe/framework/tool/options_registry.h:25-30]()
- [mediapipe/framework/calculator_options.proto:41]()

---

## Building Graphs Programmatically with API2 Builder

The API2 builder provides a C++ interface for type-safe and modular graph construction. It allows developers to define streams and connect nodes using a functional syntax.

### API2 Builder Architecture Overview

```mermaid
flowchart LR
  Graph["api2::builder::Graph"]
    --> AddNode["AddNode(std::string calculator_name)"]
    --> In["In(stream_tag)"]
    --> Out["Out(stream_tag)"]

  AddNode --> NodeObj["NodeBase / Node<T>"]
  NodeObj --> NodeIn["In(stream_tag)"]
  NodeObj --> NodeOut["Out(stream_tag)"]

  In --> Stream["Stream<T>"]
  NodeOut --> Stream
  Stream --> Connect[">> operator"]
  Connect --> Destination["NodeIn / GraphOut"]

  style Graph fill:none
  style NodeObj fill:none
  style Stream fill:none
  style Destination fill:none
```

Sources:
- [mediapipe/framework/api2/stream/BUILD:1-200]()
- [mediapipe/framework/api2/stream/loopback.h:55]()

---

## Running MediaPipe Graphs

The primary API is `CalculatorGraph` [mediapipe/framework/calculator_graph.h:109-110]().

```cpp
CalculatorGraphConfig config;
// ... populate config ...
CalculatorGraph graph;
MP_RETURN_IF_ERROR(graph.Initialize(config));

// Start graph execution
MP_RETURN_IF_ERROR(graph.StartRun({}));

// Add packets to an input stream
MP_RETURN_IF_ERROR(graph.AddPacketToInputStream("input_stream", 
    MakePacket<int>(42).At(Timestamp(0))));

// Close and wait
MP_RETURN_IF_ERROR(graph.CloseAllInputStreams());
MP_RETURN_IF_ERROR(graph.WaitUntilDone());
```

Sources:
- [mediapipe/framework/calculator_graph.h:85-108]()
- [mediapipe/framework/calculator_graph.cc:173-177]()

---

## Advanced Graph Features

### Subgraphs: Composable Graphs

Subgraphs enable reuse by encapsulating a graph as a node in another graph [mediapipe/framework/subgraph.h:56](). During initialization, MediaPipe performs **subgraph expansion**, where subgraph nodes are replaced by their constituent calculators, and stream names are prefixed to avoid collisions [mediapipe/framework/tool/subgraph_expansion.cc:135-146]().

Key utilities for subgraphs include:
- `TransformNames`: Recursively updates node and stream names within a config [mediapipe/framework/tool/subgraph_expansion.cc:91-127]().
- `FindCorrespondingStreams`: Maps subgraph ports to internal streams [mediapipe/framework/tool/subgraph_expansion.cc:148-173]().

Sources:
- [mediapipe/framework/tool/subgraph_expansion.cc:1-150]()
- [mediapipe/framework/tool/subgraph_expansion_test.cc:70-97]()
- [mediapipe/framework/subgraph.h:30-60]()

### Stream Utilities and Sinks

MediaPipe provides utilities to bridge graph streams with external code:
- **AddVectorSink:** Collects packets from a stream into a `std::vector<Packet>` [mediapipe/framework/tool/sink_test.cc:61-64]().
- **AddMultiStreamCallback:** Registers a callback that fires when packets are available on multiple streams at the same timestamp [mediapipe/framework/tool/sink_test.cc:113-130]().
- **PreviousLoopback:** Enables feedback loops by providing the packet from the previous timestamp [mediapipe/framework/api2/stream/loopback.h:55]().

Sources:
- [mediapipe/framework/tool/sink_test.cc:61-130]()
- [mediapipe/framework/api2/stream/loopback.h:55]()

---

## Profiling and Debugging

The `GraphProfiler` collects performance metrics including runtime histograms and stream latencies [mediapipe/framework/profiler/graph_profiler.cc:144-155]().

### Profiler Configuration
The profiler is configured via `ProfilerConfig` in the graph config [mediapipe/framework/profiler/graph_profiler.cc:165-172](). It can track:
- **Process Runtime:** Time spent in `Process()` for each calculator [mediapipe/framework/profiler/graph_profiler.cc:179-180]().
- **Latency:** Input and output latency histograms per stream [mediapipe/framework/profiler/graph_profiler.cc:181-185]().
- **Tracer:** Detailed trace logs for packet flow events [mediapipe/framework/profiler/graph_profiler.cc:170-172]().

```mermaid
sequenceDiagram
  participant GraphProfiler
  participant ValidatedGraphConfig
  participant CalculatorProfile

  GraphProfiler->>ValidatedGraphConfig: Initialize(validated_graph_config)
  GraphProfiler->>CalculatorProfile: InitializeTimeHistogram()
  GraphProfiler->>GraphProfiler: Collect and aggregate stats
```

Sources:
- [mediapipe/framework/profiler/graph_profiler.cc:159-195]()
- [mediapipe/framework/profiler/graph_profiler.h:1-50]()

### Debugging and Troubleshooting

MediaPipe provides several tools and practices for debugging graphs:

- **Logging:** The `mediapipe/framework/debug/logging.h` utility provides functions like `LogTensor` and `LogImageFrame` to print detailed information about tensors and image frames to the console. This can be particularly useful for inspecting intermediate data within a graph. `LogTensor` can display tensor data with ASCII art representations [mediapipe/framework/debug/logging_test.cc:138-205](), and `LogImageFrame` can render images directly in true-color terminals [mediapipe/framework/debug/logging.cc:183-211]().

- **Error Messages:** MediaPipe's error messages often provide specific guidance. For example, "No registered calculator found" typically means a calculator's library target was not linked, and suggests adding `alwayslink = True` to its BUILD target [docs/getting_started/troubleshooting.md:164-182]().

- **Test Utilities:** The `mediapipe/framework/tool/test_util.h` provides functions like `CompareAndSaveImageOutput` and `CompareImageFrames` for comparing image outputs against golden files or dynamically generated expected outputs, which is crucial for verifying calculator correctness [mediapipe/framework/tool/test_util.h:59-97]().

Sources:
- [mediapipe/framework/debug/logging.h:1-50]()
- [mediapipe/framework/debug/logging.cc:183-211]()
- [mediapipe/framework/debug/logging_test.cc:138-205]()
- [docs/getting_started/troubleshooting.md:164-182]()
- [mediapipe/framework/tool/test_util.h:59-97]()
- [mediapipe/framework/tool/test_util.cc:56-158]()

---

# Appendix: Code Entity Space

### Core Graph Classes

```mermaid
graph LR
  CalculatorGraph["CalculatorGraph (mediapipe/framework/calculator_graph.h)"]
  CalculatorGraphConfig["CalculatorGraphConfig (mediapipe/framework/calculator.proto)"]
  ValidatedGraphConfig["ValidatedGraphConfig (mediapipe/framework/validated_graph_config.h)"]
  CalculatorBase["CalculatorBase (mediapipe/framework/calculator_base.h)"]
  Subgraph["Subgraph (mediapipe/framework/subgraph.h)"]
  GraphProfiler["GraphProfiler (mediapipe/framework/profiler/graph_profiler.h)"]

  CalculatorGraphConfig --> CalculatorGraph
  CalculatorGraph --> ValidatedGraphConfig
  CalculatorGraph --> GraphProfiler
  CalculatorBase --o CalculatorGraph
  Subgraph --o CalculatorGraph
```

Sources:
- [mediapipe/framework/calculator_graph.h:109-141]()
- [mediapipe/framework/validated_graph_config.h:15-50]()
- [mediapipe/framework/calculator_base.h:185-201]()

### Stream Utilities

```mermaid
graph TD
  DemuxTimed["DemuxTimedCalculator (mediapipe/framework/calculator_graph_test.cc)"]
  ConstantSide["ConstantSidePacketCalculator (mediapipe/calculators/core/constant_side_packet_calculator.cc)"]
  PreviousLoopback["PreviousLoopbackCalculator (mediapipe/framework/api2/stream/loopback.h)"]
  AddVectorSink["AddVectorSink (mediapipe/framework/tool/sink.h)"]
  AddMultiStreamCallback["AddMultiStreamCallback (mediapipe/framework/tool/sink.h)"]
  
  DemuxTimed --> ControlFlow["Control Flow"]
  ConstantSide --> SidePackets["Side Packet Generation"]
  PreviousLoopback --> Feedback["Feedback Loops"]
  AddVectorSink --> DataCollection["Collect Stream Data"]
  AddMultiStreamCallback --> EventHandling["Handle Multi-Stream Events"]
```

Sources:
- [mediapipe/framework/calculator_graph_test.cc:140-189]()
- [mediapipe/calculators/core/constant_side_packet_calculator.cc:60-108]()
- [mediapipe/framework/api2/stream/loopback.h:55]()
- [mediapipe/framework/tool/sink.h:1-50]()
- [mediapipe/framework/tool/sink_test.cc:61-130]()

---

# Page: Working with ML Models

# Working with ML Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/image/image_clone_calculator.cc](mediapipe/calculators/image/image_clone_calculator.cc)
- [mediapipe/calculators/image/image_clone_calculator.proto](mediapipe/calculators/image/image_clone_calculator.proto)
- [mediapipe/calculators/image/segmentation_smoothing_calculator.cc](mediapipe/calculators/image/segmentation_smoothing_calculator.cc)
- [mediapipe/calculators/image/warp_affine_calculator.cc](mediapipe/calculators/image/warp_affine_calculator.cc)
- [mediapipe/calculators/tensor/image_to_tensor_calculator.cc](mediapipe/calculators/tensor/image_to_tensor_calculator.cc)
- [mediapipe/calculators/tensor/image_to_tensor_calculator.h](mediapipe/calculators/tensor/image_to_tensor_calculator.h)
- [mediapipe/calculators/tensor/image_to_tensor_calculator.proto](mediapipe/calculators/tensor/image_to_tensor_calculator.proto)
- [mediapipe/calculators/tensor/image_to_tensor_calculator_test.cc](mediapipe/calculators/tensor/image_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tensor/image_to_tensor_converter_gl_buffer.cc](mediapipe/calculators/tensor/image_to_tensor_converter_gl_buffer.cc)
- [mediapipe/calculators/tensor/image_to_tensor_converter_gl_texture.cc](mediapipe/calculators/tensor/image_to_tensor_converter_gl_texture.cc)
- [mediapipe/calculators/tensor/image_to_tensor_converter_metal.cc](mediapipe/calculators/tensor/image_to_tensor_converter_metal.cc)
- [mediapipe/calculators/tensor/image_to_tensor_converter_opencv.cc](mediapipe/calculators/tensor/image_to_tensor_converter_opencv.cc)
- [mediapipe/calculators/tensor/image_to_tensor_converter_opencv.h](mediapipe/calculators/tensor/image_to_tensor_converter_opencv.h)
- [mediapipe/calculators/tensor/image_to_tensor_utils.cc](mediapipe/calculators/tensor/image_to_tensor_utils.cc)
- [mediapipe/calculators/tensor/image_to_tensor_utils.h](mediapipe/calculators/tensor/image_to_tensor_utils.h)
- [mediapipe/calculators/tensor/image_to_tensor_utils_test.cc](mediapipe/calculators/tensor/image_to_tensor_utils_test.cc)
- [mediapipe/calculators/tensor/tensor_converter_calculator.cc](mediapipe/calculators/tensor/tensor_converter_calculator.cc)
- [mediapipe/calculators/tensor/tensor_converter_calculator.proto](mediapipe/calculators/tensor/tensor_converter_calculator.proto)
- [mediapipe/calculators/tensor/tensor_converter_calculator_test.cc](mediapipe/calculators/tensor/tensor_converter_calculator_test.cc)
- [mediapipe/calculators/tensor/tensor_converter_cpu.cc](mediapipe/calculators/tensor/tensor_converter_cpu.cc)
- [mediapipe/calculators/tensor/tensor_converter_cpu.h](mediapipe/calculators/tensor/tensor_converter_cpu.h)
- [mediapipe/calculators/tensor/tensor_converter_cpu_test.cc](mediapipe/calculators/tensor/tensor_converter_cpu_test.cc)
- [mediapipe/calculators/tensor/tensor_converter_gl30.cc](mediapipe/calculators/tensor/tensor_converter_gl30.cc)
- [mediapipe/calculators/tensor/tensor_converter_gl30.h](mediapipe/calculators/tensor/tensor_converter_gl30.h)
- [mediapipe/calculators/tensor/tensor_converter_gl31.cc](mediapipe/calculators/tensor/tensor_converter_gl31.cc)
- [mediapipe/calculators/tensor/tensor_converter_gl31.h](mediapipe/calculators/tensor/tensor_converter_gl31.h)
- [mediapipe/calculators/tensor/tensor_converter_gl_test.cc](mediapipe/calculators/tensor/tensor_converter_gl_test.cc)
- [mediapipe/calculators/tensor/tensor_converter_gpu.h](mediapipe/calculators/tensor/tensor_converter_gpu.h)
- [mediapipe/calculators/tensor/tensors_to_detections_calculator.cc](mediapipe/calculators/tensor/tensors_to_detections_calculator.cc)
- [mediapipe/calculators/tensor/tensors_to_detections_calculator.proto](mediapipe/calculators/tensor/tensors_to_detections_calculator.proto)
- [mediapipe/calculators/tensor/tensors_to_segmentation_calculator.cc](mediapipe/calculators/tensor/tensors_to_segmentation_calculator.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_calculator.h](mediapipe/calculators/tensor/tensors_to_segmentation_calculator.h)
- [mediapipe/calculators/tensor/tensors_to_segmentation_calculator_test.cc](mediapipe/calculators/tensor/tensors_to_segmentation_calculator_test.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_calculator_test_utils.cc](mediapipe/calculators/tensor/tensors_to_segmentation_calculator_test_utils.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_calculator_test_utils.h](mediapipe/calculators/tensor/tensors_to_segmentation_calculator_test_utils.h)
- [mediapipe/calculators/tensor/tensors_to_segmentation_calculator_test_utils_test.cc](mediapipe/calculators/tensor/tensors_to_segmentation_calculator_test_utils_test.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter.h](mediapipe/calculators/tensor/tensors_to_segmentation_converter.h)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_buffer.cc](mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_buffer.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_buffer.h](mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_buffer.h)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_texture.cc](mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_texture.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_texture.h](mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_texture.h)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_metal.cc](mediapipe/calculators/tensor/tensors_to_segmentation_converter_metal.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_metal.h](mediapipe/calculators/tensor/tensors_to_segmentation_converter_metal.h)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_opencv.cc](mediapipe/calculators/tensor/tensors_to_segmentation_converter_opencv.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_opencv.h](mediapipe/calculators/tensor/tensors_to_segmentation_converter_opencv.h)
- [mediapipe/calculators/tensor/tensors_to_segmentation_utils.cc](mediapipe/calculators/tensor/tensors_to_segmentation_utils.cc)
- [mediapipe/calculators/tensor/tensors_to_segmentation_utils.h](mediapipe/calculators/tensor/tensors_to_segmentation_utils.h)
- [mediapipe/calculators/tensor/tensors_to_segmentation_utils_test.cc](mediapipe/calculators/tensor/tensors_to_segmentation_utils_test.cc)
- [mediapipe/calculators/tensor/testdata/image_to_tensor/crop_empty.png](mediapipe/calculators/tensor/testdata/image_to_tensor/crop_empty.png)
- [mediapipe/calculators/tensor/testdata/image_to_tensor/crop_rect1.png](mediapipe/calculators/tensor/testdata/image_to_tensor/crop_rect1.png)
- [mediapipe/calculators/tensor/testdata/image_to_tensor/crop_rect2.png](mediapipe/calculators/tensor/testdata/image_to_tensor/crop_rect2.png)
- [mediapipe/calculators/tensor/testdata/image_to_tensor/crop_rect3.png](mediapipe/calculators/tensor/testdata/image_to_tensor/crop_rect3.png)
- [mediapipe/calculators/util/non_max_suppression_calculator.cc](mediapipe/calculators/util/non_max_suppression_calculator.cc)
- [mediapipe/calculators/util/non_max_suppression_calculator.proto](mediapipe/calculators/util/non_max_suppression_calculator.proto)
- [mediapipe/calculators/util/rect_projection_calculator.cc](mediapipe/calculators/util/rect_projection_calculator.cc)
- [mediapipe/gpu/gl_calculator_helper.cc](mediapipe/gpu/gl_calculator_helper.cc)
- [mediapipe/gpu/gl_calculator_helper.h](mediapipe/gpu/gl_calculator_helper.h)
- [mediapipe/gpu/gl_scaler_calculator.cc](mediapipe/gpu/gl_scaler_calculator.cc)
- [mediapipe/gpu/gl_scaler_calculator.proto](mediapipe/gpu/gl_scaler_calculator.proto)
- [mediapipe/gpu/shader_util.cc](mediapipe/gpu/shader_util.cc)
- [mediapipe/gpu/shader_util.h](mediapipe/gpu/shader_util.h)
- [mediapipe/python/pybind/calculator_graph.cc](mediapipe/python/pybind/calculator_graph.cc)
- [mediapipe/tasks/cc/components/calculators/BUILD](mediapipe/tasks/cc/components/calculators/BUILD)
- [mediapipe/tasks/cc/components/calculators/classification_aggregation_calculator.cc](mediapipe/tasks/cc/components/calculators/classification_aggregation_calculator.cc)
- [mediapipe/tasks/cc/components/calculators/classification_aggregation_calculator.proto](mediapipe/tasks/cc/components/calculators/classification_aggregation_calculator.proto)
- [mediapipe/tasks/cc/components/calculators/classification_aggregation_calculator_test.cc](mediapipe/tasks/cc/components/calculators/classification_aggregation_calculator_test.cc)
- [mediapipe/tasks/cc/components/calculators/embedding_aggregation_calculator.cc](mediapipe/tasks/cc/components/calculators/embedding_aggregation_calculator.cc)
- [mediapipe/tasks/cc/components/calculators/embedding_aggregation_calculator_test.cc](mediapipe/tasks/cc/components/calculators/embedding_aggregation_calculator_test.cc)
- [mediapipe/tasks/cc/components/containers/proto/BUILD](mediapipe/tasks/cc/components/containers/proto/BUILD)
- [mediapipe/tasks/cc/components/containers/proto/classifications.proto](mediapipe/tasks/cc/components/containers/proto/classifications.proto)
- [mediapipe/tasks/cc/components/processors/BUILD](mediapipe/tasks/cc/components/processors/BUILD)
- [mediapipe/tasks/cc/components/processors/classification_postprocessing_graph.cc](mediapipe/tasks/cc/components/processors/classification_postprocessing_graph.cc)
- [mediapipe/tasks/cc/components/processors/classification_postprocessing_graph.h](mediapipe/tasks/cc/components/processors/classification_postprocessing_graph.h)
- [mediapipe/tasks/cc/components/processors/classification_postprocessing_graph_test.cc](mediapipe/tasks/cc/components/processors/classification_postprocessing_graph_test.cc)
- [mediapipe/tasks/cc/components/processors/detection_postprocessing_graph.cc](mediapipe/tasks/cc/components/processors/detection_postprocessing_graph.cc)
- [mediapipe/tasks/cc/components/processors/detection_postprocessing_graph.h](mediapipe/tasks/cc/components/processors/detection_postprocessing_graph.h)
- [mediapipe/tasks/cc/components/processors/detection_postprocessing_graph_test.cc](mediapipe/tasks/cc/components/processors/detection_postprocessing_graph_test.cc)
- [mediapipe/tasks/cc/components/processors/embedding_postprocessing_graph.cc](mediapipe/tasks/cc/components/processors/embedding_postprocessing_graph.cc)
- [mediapipe/tasks/cc/components/processors/embedding_postprocessing_graph.h](mediapipe/tasks/cc/components/processors/embedding_postprocessing_graph.h)
- [mediapipe/tasks/cc/components/processors/embedding_postprocessing_graph_test.cc](mediapipe/tasks/cc/components/processors/embedding_postprocessing_graph_test.cc)
- [mediapipe/tasks/cc/components/processors/proto/BUILD](mediapipe/tasks/cc/components/processors/proto/BUILD)
- [mediapipe/tasks/cc/components/processors/proto/classification_postprocessing_graph_options.proto](mediapipe/tasks/cc/components/processors/proto/classification_postprocessing_graph_options.proto)
- [mediapipe/tasks/cc/components/processors/proto/detection_postprocessing_graph_options.proto](mediapipe/tasks/cc/components/processors/proto/detection_postprocessing_graph_options.proto)
- [mediapipe/tasks/cc/components/processors/proto/detector_options.proto](mediapipe/tasks/cc/components/processors/proto/detector_options.proto)
- [mediapipe/tasks/cc/components/processors/proto/embedding_postprocessing_graph_options.proto](mediapipe/tasks/cc/components/processors/proto/embedding_postprocessing_graph_options.proto)
- [mediapipe/tasks/cc/components/processors/proto/text_model_type.proto](mediapipe/tasks/cc/components/processors/proto/text_model_type.proto)
- [mediapipe/tasks/cc/components/processors/proto/text_preprocessing_graph_options.proto](mediapipe/tasks/cc/components/processors/proto/text_preprocessing_graph_options.proto)
- [mediapipe/tasks/cc/components/processors/text_preprocessing_graph.cc](mediapipe/tasks/cc/components/processors/text_preprocessing_graph.cc)
- [mediapipe/tasks/cc/core/proto/BUILD](mediapipe/tasks/cc/core/proto/BUILD)
- [mediapipe/tasks/cc/text/utils/BUILD](mediapipe/tasks/cc/text/utils/BUILD)
- [mediapipe/tasks/cc/text/utils/text_model_utils.cc](mediapipe/tasks/cc/text/utils/text_model_utils.cc)
- [mediapipe/tasks/cc/text/utils/text_model_utils.h](mediapipe/tasks/cc/text/utils/text_model_utils.h)
- [mediapipe/tasks/cc/text/utils/text_model_utils_test.cc](mediapipe/tasks/cc/text/utils/text_model_utils_test.cc)
- [mediapipe/tasks/cc/vision/hand_detector/utils.cc](mediapipe/tasks/cc/vision/hand_detector/utils.cc)
- [mediapipe/tasks/cc/vision/hand_detector/utils.h](mediapipe/tasks/cc/vision/hand_detector/utils.h)
- [mediapipe/tasks/cc/vision/hand_detector/utils_test.cc](mediapipe/tasks/cc/vision/hand_detector/utils_test.cc)
- [mediapipe/tasks/cc/vision/image_embedder/image_embedder_graph.cc](mediapipe/tasks/cc/vision/image_embedder/image_embedder_graph.cc)
- [mediapipe/util/image_test_utils.cc](mediapipe/util/image_test_utils.cc)
- [mediapipe/util/image_test_utils.h](mediapipe/util/image_test_utils.h)

</details>



This document explains how to integrate, load, and run ML models within the MediaPipe framework. It covers model loading, inference configuration and acceleration, image-to-tensor preprocessing, tensor conversion, and feedback tensor support.

For more on building custom processing graphs, see [Building MediaPipe Graphs](#7.2).

---

## Model Integration Architecture

MediaPipe predominantly leverages TensorFlow Lite (TFLite) for running inference. The core abstraction for inference execution is the `InferenceCalculator`. Several variants exist to support CPU, GPU, and specialized delegates like XNNPACK or Metal.

The `InferenceCalculatorSelector` chooses among these variants based on options and platform capabilities.

### Architecture Overview

```mermaid
graph TD
    ModelSource["Model Source (File or Side Packet)"] --> InferenceCalculator["InferenceCalculator"]
    InferenceCalculator --> Selector["InferenceCalculatorSelectorImpl (inference_calculator.cc)"]

    Selector --> CPU["InferenceCalculatorCpu"]
    Selector --> GPU["InferenceCalculatorGl"]
    Selector --> GPUAdv["InferenceCalculatorGlAdvanced"]
    Selector --> Metal["InferenceCalculatorMetal"]
    Selector --> XNNPACK["InferenceCalculatorXnnpack"]

    CPU --> CPURunner["InferenceInterpreterDelegateRunner"]
    GPU --> GlRunner["GpuInferenceRunner (inference_calculator_gl.cc)"]
    GPUAdv --> GlAdvRunner["TFLiteGPURunner (tflite_gpu_runner.cc)"]
    Metal --> MetalRunner["MetalInferenceRunner"]
    XNNPACK --> XNNPACKRunner["InferenceInterpreterDelegateRunner"]

    CPURunner --> TFLiteInterpreter["TFLite Interpreter"]
    GlRunner --> GLDelegate["OpenGL Delegate"]
    GlAdvRunner --> GLDelegateAdv["TFLiteGPURunner"]
    MetalRunner --> MetalDelegate["Metal Delegate"]
    XNNPACKRunner --> XNNDelegate["XNNPACK Delegate"]

    TFLiteInterpreter --> Inference["Inference Execution"]
    GLDelegate --> Inference
    GLDelegateAdv --> Inference
    MetalDelegate --> Inference
    XNNDelegate --> Inference

    InputTensors["Input Tensors"] --> Inference
    Inference --> OutputTensors["Output Tensors"]
```

**Description:**  
- The `InferenceCalculatorSelectorImpl` determines which specific `InferenceCalculator` variant to instantiate by inspecting `InferenceCalculatorOptions` [mediapipe/calculators/tensor/inference_calculator.cc:46-119]().  
- Each variant uses a runner that ties to a backend (CPU interpreter, GPU delegates, etc.). For example, `InferenceCalculatorGlAdvancedImpl` uses `tflite::gpu::TFLiteGPURunner` [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:89-90]().  
- Inputs and outputs flow between user streams and the TFLite inference backend.

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.h:15-30](), [mediapipe/calculators/tensor/inference_calculator.cc:46-119](), [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:56-105]()

---

## Loading ML Models

Models can be loaded from disk via a path or injected as side packets containing a loaded shared pointer (`TfLiteModelPtr`). The `TfLiteModelLoader` utility is used internally for loading [mediapipe/util/tflite/tflite_model_loader.h:72]().

### Model Loading Process

```mermaid
sequenceDiagram
    participant CG as CalculatorGraph
    participant IC as InferenceCalculator
    participant ML as TfLiteModelLoader
    participant TI as TFLite Interpreter
    participant D as Delegate
    
    CG->>IC: Provide input tensors
    alt Model path specified
        IC->>ML: LoadFromPath(path, try_mmap)
    else Model side packet
        IC->>ML: Use SideInModel Side Packet
    end
    ML->>IC: TfLiteModelPtr
    
    IC->>TI: Create Interpreter with model
    alt Delegate specified
        IC->>D: Create and apply delegate
        D->>TI: Attach delegate
    end
    
    IC->>TI: Set input tensors
    IC->>TI: Run inference
    TI->>IC: Output tensors
    IC->>CG: Send output tensors
```

### Usage Example: Loading from File Path

In the graph config:

```protobuf
node {
  calculator: "InferenceCalculator"
  input_stream: "TENSORS:tensor_in"
  output_stream: "TENSORS:tensor_out"
  options: {
    [mediapipe.InferenceCalculatorOptions.ext] {
      model_path: "path/to/model.tflite"
      try_mmap_model: true  # Optional: Memory-map model for faster load
    }
  }
}
```

### Usage Example: Model as Side Packet

```protobuf
node {
  calculator: "InferenceCalculator"
  input_stream: "TENSORS:tensor_in"
  output_stream: "TENSORS:tensor_out"
  input_side_packet: "MODEL:model"
}
```

**Note:** The `MODEL` side packet must contain a `TfLiteModelPtr`. The `InferenceCalculator` provides `GetModelAsPacket` to abstract this logic [mediapipe/calculators/tensor/inference_calculator.cc:129-147]().

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:129-166](),  
- [mediapipe/util/tflite/tflite_model_loader.h:72]()

---

## Inference Configuration

### Available Inference Calculators and Platforms

| Implementation | Description | Platforms |
|----------------|-------------|-----------|
| `InferenceCalculatorCpu` | CPU inference (TFLite interpreter) | All platforms |
| `InferenceCalculatorGl` | OpenGL GPU acceleration | Desktop, Android |
| `InferenceCalculatorGlAdvanced` | Advanced GPU API (bypassing interpreter) | Desktop, Android |
| `InferenceCalculatorMetal` | Metal GPU delegate | iOS, macOS |
| `InferenceCalculatorXnnpack` | XNNPACK delegate optimized | All platforms |

### Op Resolver Support

The operator resolver defines which ops the interpreter can execute:

- Specify an op resolver side packet via `OP_RESOLVER` or `CUSTOM_OP_RESOLVER` [mediapipe/calculators/tensor/inference_calculator.cc:168-181]().  
- If none provided, MediaPipe defaults to `tflite::ops::builtin::BuiltinOpResolverWithoutDefaultDelegates` [mediapipe/calculators/tensor/inference_calculator.cc:175-178]().

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:168-181](),  
- [mediapipe/util/tflite/cpu_op_resolver.h:38]()

---

## Acceleration with Delegates

Delegates allow assigning parts of inference workload to specialized hardware.

### Delegate Types Supported

| Delegate | Description | Platforms |
|----------------|---------------------------------|-------------------------|
| GPU Delegate | OpenGL/CL (via `InferenceCalculatorGl`) | Desktop, Android |
| Metal Delegate | iOS/macOS (via `InferenceCalculatorMetal`) | Apple Platforms |
| XNNPACK Delegate | Optimized CPU inference [mediapipe/calculators/tensor/inference_calculator_utils.h:43-45]() | All |
| NNAPI Delegate | Android Neural Networks API | Android |

### Delegate Selection Logic

The `InferenceCalculatorSelectorImpl` favors GPU delegates if available and requested in the options [mediapipe/calculators/tensor/inference_calculator.cc:59-78](). If `use_advanced_gpu_api` is true, it prefers `GlAdvanced` [mediapipe/calculators/tensor/inference_calculator.cc:68-77]().

### Delegate Architecture Diagram

```mermaid
graph TD
    Model["TFLite Model"] --> InterpreterBuilder["TFLite InterpreterBuilder"]
    OpResolver["Op Resolver (GetOpResolverAsPacket)"] --> InterpreterBuilder
    
    Delegates["Delegates"] --> InterpreterBuilder
    
    Delegates --> GPUDel["GpuInferenceRunner (GL/Metal)"]
    Delegates --> XNNDel["XNNPACK Delegate (GetXnnpackNumThreads)"]
    
    InterpreterBuilder --> Interpreter["TFLite Interpreter"]
    Interpreter --> AllocateTensors["Allocate Tensors"]
    AllocateTensors --> ReadyForInference["Ready for Inference"]
```

Sources:  
- [mediapipe/calculators/tensor/inference_calculator.cc:46-119](),  
- [mediapipe/calculators/tensor/inference_calculator_gl.cc:159-163](),  
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc:173-188](),  
- [mediapipe/calculators/tensor/inference_calculator_utils.h:43-45]()

---

## Image to Tensor Preprocessing

The `ImageToTensorCalculator` converts `Image` or `ImageFrame` inputs into TFLite tensors.

### ImageToTensorNodeImpl Logic

The `ImageToTensorNodeImpl` class [mediapipe/calculators/tensor/image_to_tensor_calculator.cc:78-80]() is responsible for this conversion.
Input image streams accepted:  
- CPU: `IMAGE` [mediapipe/calculators/tensor/image_to_tensor_calculator.cc:148-159]()  
- GPU: `IMAGE_GPU` [mediapipe/calculators/tensor/image_to_tensor_calculator.cc:161-164]()

The calculator handles:
1.  **ROI Extraction**: Based on `norm_rect` [mediapipe/calculators/tensor/image_to_tensor_calculator.cc:167-168]().
2.  **Padding**: Maintains aspect ratio if requested [mediapipe/calculators/tensor/image_to_tensor_calculator.cc:170-172]().
3.  **Backend Selection**: Uses OpenCV for CPU or platform-specific GPU converters (Metal, GL Buffer, GL Texture) [mediapipe/calculators/tensor/image_to_tensor_calculator.cc:47-72]().

```mermaid
graph TD
    InputImage["Input Image (ImageFrame or GpuBuffer)"] --> ImageToTensorCalculator["ImageToTensorCalculator"]
    NormalizedRect["NormalizedRect (Optional)"] --> ImageToTensorCalculator

    ImageToTensorCalculator -- "Extract ROI, Apply Padding" --> PreprocessedImage["Preprocessed Image Data"]

    subgraph Converters
        direction LR
        OpenCVConverter["ImageToTensorConverterOpenCv (CPU)"]
        MetalConverter["ImageToTensorConverterMetal (GPU/Metal)"]
        GlBufferConverter["ImageToTensorConverterGlBuffer (GPU/OpenGL ES 3.1+)"]
        GlTextureConverter["ImageToTensorConverterGlTexture (GPU/OpenGL ES 3.0)"]
    end

    PreprocessedImage --> OpenCVConverter
    PreprocessedImage --> MetalConverter
    PreprocessedImage --> GlBufferConverter
    PreprocessedImage --> GlTextureConverter

    OpenCVConverter --> OutputTensor["Output Tensor (CPU)"]
    MetalConverter --> OutputTensor
    GlBufferConverter --> OutputTensor
    GlTextureConverter --> OutputTensor
```
**Description:**
The `ImageToTensorCalculator` receives an input image and an optional `NormalizedRect`. It uses the `GetRoi` function [mediapipe/calculators/tensor/image_to_tensor_calculator.cc:167]() to determine the region of interest. Based on the platform and available GPU capabilities, it dispatches the image data to an appropriate converter (e.g., `ImageToTensorConverterOpenCv` for CPU [mediapipe/calculators/tensor/image_to_tensor_converter_opencv.cc](), `ImageToTensorConverterMetal` for Metal [mediapipe/calculators/tensor/image_to_tensor_converter_metal.cc](), `ImageToTensorConverterGlBuffer` for OpenGL ES 3.1+ [mediapipe/calculators/tensor/image_to_tensor_converter_gl_buffer.cc](), or `ImageToTensorConverterGlTexture` for OpenGL ES 3.0 [mediapipe/calculators/tensor/image_to_tensor_converter_gl_texture.cc]()). The chosen converter then transforms the image data into a `Tensor`.

Sources:  
- [mediapipe/calculators/tensor/image_to_tensor_calculator.cc:78-177]()
- [mediapipe/calculators/tensor/image_to_tensor_converter_opencv.cc]()
- [mediapipe/calculators/tensor/image_to_tensor_converter_metal.cc]()
- [mediapipe/calculators/tensor/image_to_tensor_converter_gl_buffer.cc]()
- [mediapipe/calculators/tensor/image_to_tensor_converter_gl_texture.cc]()

---

## Tensor Conversion and Postprocessing Calculators

MediaPipe provides several calculators for converting and postprocessing tensors, often used after inference.

### `TensorConverterCalculator`

The `TensorConverterCalculator` handles the normalization and conversion of `ImageFrame`, `GpuBuffer`, or `Matrix` into a `Tensor` [mediapipe/calculators/tensor/tensor_converter_calculator.cc:103-137](). It supports both CPU and GPU inputs and outputs.

```mermaid
graph TD
    InputData["Input (ImageFrame, GpuBuffer, or Matrix)"] --> TensorConverterCalculator["TensorConverterCalculator"]

    subgraph Converters
        direction LR
        CpuConverter["TensorConverterCpu"]
        GpuConverter["TensorConverterGpu (GL/Metal)"]
    end

    TensorConverterCalculator -- "Normalize, Convert" --> CpuConverter
    TensorConverterCalculator -- "Normalize, Convert" --> GpuConverter

    CpuConverter --> OutputTensor["Output Tensor (CPU)"]
    GpuConverter --> OutputTensor
```
**Description:**
The `TensorConverterCalculator` [mediapipe/calculators/tensor/tensor_converter_calculator.cc:141]() takes various input types and converts them into a `Tensor`. It uses either a CPU-based converter (`TensorConverterCpu`) or a GPU-based converter (`TensorConverterGpu`) depending on the input type and available hardware. The conversion involves normalization and potentially other transformations specified in the calculator options.

Sources:  
- [mediapipe/calculators/tensor/tensor_converter_calculator.cc:103-141]()
- [mediapipe/calculators/tensor/tensor_converter_cpu.h]()
- [mediapipe/calculators/tensor/tensor_converter_gpu.h]()
- [mediapipe/calculators/tensor/tensor_converter_gl30.h]()
- [mediapipe/calculators/tensor/tensor_converter_gl31.h]()
- [mediapipe/calculators/tensor/tensor_converter_metal.h]()

### `TensorsToDetectionsCalculator`

This calculator converts output `Tensor`s from object detection models into MediaPipe `Detection` protos [mediapipe/calculators/tensor/tensors_to_detections_calculator.cc:143-144](). It supports decoding bounding boxes and scores, and can use anchors if provided.

Sources:
- [mediapipe/calculators/tensor/tensors_to_detections_calculator.cc:143-144]()
- [mediapipe/calculators/tensor/tensors_to_detections_calculator.proto]()

### `TensorsToSegmentationCalculator`

The `TensorsToSegmentationCalculator` converts output `Tensor`s into segmentation masks (`Image` or `GpuBuffer`) [mediapipe/calculators/tensor/tensors_to_segmentation_calculator.cc:64-66](). It supports both CPU (OpenCV) and GPU (OpenGL/Metal) backends for the conversion.

Sources:
- [mediapipe/calculators/tensor/tensors_to_segmentation_calculator.cc:64-66]()
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter.h]()
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_opencv.h]()
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_gl_buffer.cc]()
- [mediapipe/calculators/tensor/tensors_to_segmentation_converter_metal.cc]()

### Key Functions for Tensor Data Transfer

- `CopyCpuInputIntoTfLiteTensor`: Copies data from `mediapipe::Tensor` to `TfLiteTensor` [mediapipe/calculators/tensor/inference_calculator_utils.cc:138-155]().  
- `CopyTfLiteTensorIntoCpuOutput`: Copies output from `TfLiteTensor` back to MediaPipe [mediapipe/calculators/tensor/inference_calculator_utils.cc:179-181]().  
- `SetTfLiteCustomAllocation`: Enables zero-copy by setting the input tensor's data directly to a provided buffer [mediapipe/calculators/tensor/inference_calculator_utils.h:68-81]().

**Important:** Zero-copy requires buffers aligned to `tflite::kDefaultTensorAlignment` [mediapipe/calculators/tensor/inference_calculator_utils.h:61-64]().

Sources:  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc:138-181](),  
- [mediapipe/calculators/tensor/inference_calculator_utils.h:60-81]()

---

## Task Component Processors

MediaPipe Tasks utilize specialized graphs for preprocessing and postprocessing that encapsulate common ML model workflows. These are defined in `mediapipe/tasks/cc/components/processors/`.

### `ImagePreprocessingGraph`

This graph prepares image inputs for ML models. It typically involves resizing, cropping, normalization, and conversion to `Tensor` format. The `ImageToTensorCalculator` is a key component within this graph [mediapipe/tasks/cc/components/processors/image_preprocessing_graph.cc:118]().

Sources:
- [mediapipe/tasks/cc/components/processors/image_preprocessing_graph.h]()
- [mediapipe/tasks/cc/components/processors/image_preprocessing_graph.cc:118]()
- [mediapipe/tasks/cc/components/processors/proto/image_preprocessing_graph_options.proto]()

### `ClassificationPostprocessingGraph`

This graph processes raw output tensors from classification models to produce `ClassificationResult` protos. It includes steps like dequantization, score aggregation, score calibration, and label mapping.

Sources:
- [mediapipe/tasks/cc/components/processors/classification_postprocessing_graph.h]()
- [mediapipe/tasks/cc/components/processors/classification_postprocessing_graph.cc:15-16]()
- [mediapipe/tasks/cc/components/processors/proto/classification_postprocessing_graph_options.proto]()

### `EmbeddingPostprocessingGraph`

This graph handles the postprocessing of tensors from embedding models, converting them into `EmbeddingResult` protos. It may include dequantization and other transformations.

Sources:
- [mediapipe/tasks/cc/components/processors/embedding_postprocessing_graph.h]()
- [mediapipe/tasks/cc/components/processors/embedding_postprocessing_graph.cc:15-16]()
- [mediapipe/tasks/cc/components/processors/proto/embedding_postprocessing_graph_options.proto]()

### `DetectionPostprocessingGraph`

This graph processes raw output tensors from object detection models, applying non-max suppression and converting them into `DetectionResult` protos. It often uses `TensorsToDetectionsCalculator`.

Sources:
- [mediapipe/tasks/cc/components/processors/detection_postprocessing_graph.h]()
- [mediapipe/tasks/cc/components/processors/detection_postprocessing_graph.cc:15-16]()
- [mediapipe/tasks/cc/components/processors/proto/detection_postprocessing_graph_options.proto]()

### `TextPreprocessingGraph`

This graph is used for preparing text inputs for text-based ML models, often involving tokenization and conversion to input IDs and attention masks. It leverages calculators like `BertPreprocessorCalculator` and `RegexPreprocessorCalculator` [mediapipe/tasks/cc/components/processors/text_preprocessing_graph.cc:118-119]().

Sources:
- [mediapipe/tasks/cc/components/processors/text_preprocessing_graph.h]()
- [mediapipe/tasks/cc/components/processors/text_preprocessing_graph.cc:118-119]()
- [mediapipe/tasks/cc/components/processors/proto/text_preprocessing_graph_options.proto]()

---

## Feedback Tensors

MediaPipe supports recurrent models through feedback tensors. The `FeedbackTensorsCalculator` manages the persistence of tensors across graph iterations [mediapipe/calculators/tensor/feedback_tensors_calculator.cc:176]().

### Feedback Mechanism

1.  **Initial State**: The calculator provides an initial tensor if none exists.
2.  **Looping**: At each timestamp, it outputs the tensor from the *previous* timestamp.
3.  **Updating**: It consumes the updated tensor from the current inference and stores it for the next timestamp.

Sources:
- [mediapipe/calculators/tensor/feedback_tensors_calculator.cc:176](),
- [mediapipe/calculators/tensor/inference_feedback_manager.h:27-40]()

---

# Page: Legacy Solutions and Examples

# Legacy Solutions and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BUILD](docs/BUILD)
- [docs/build_java_api_docs.py](docs/build_java_api_docs.py)
- [docs/build_py_api_docs.py](docs/build_py_api_docs.py)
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
- [mediapipe/calculators/image/BUILD](mediapipe/calculators/image/BUILD)
- [mediapipe/calculators/image/affine_transformation.h](mediapipe/calculators/image/affine_transformation.h)
- [mediapipe/calculators/image/affine_transformation_runner_gl.cc](mediapipe/calculators/image/affine_transformation_runner_gl.cc)
- [mediapipe/calculators/image/affine_transformation_runner_gl.h](mediapipe/calculators/image/affine_transformation_runner_gl.h)
- [mediapipe/calculators/image/affine_transformation_runner_opencv.cc](mediapipe/calculators/image/affine_transformation_runner_opencv.cc)
- [mediapipe/calculators/image/affine_transformation_runner_opencv.h](mediapipe/calculators/image/affine_transformation_runner_opencv.h)
- [mediapipe/calculators/image/bilateral_filter_calculator.cc](mediapipe/calculators/image/bilateral_filter_calculator.cc)
- [mediapipe/calculators/image/feature_detector_calculator.cc](mediapipe/calculators/image/feature_detector_calculator.cc)
- [mediapipe/calculators/image/image_transformation_calculator.cc](mediapipe/calculators/image/image_transformation_calculator.cc)
- [mediapipe/calculators/image/image_transformation_calculator.proto](mediapipe/calculators/image/image_transformation_calculator.proto)
- [mediapipe/calculators/image/image_transformation_calculator_test.cc](mediapipe/calculators/image/image_transformation_calculator_test.cc)
- [mediapipe/calculators/image/opencv_encoded_image_to_image_frame_calculator.cc](mediapipe/calculators/image/opencv_encoded_image_to_image_frame_calculator.cc)
- [mediapipe/calculators/image/opencv_encoded_image_to_image_frame_calculator_test.cc](mediapipe/calculators/image/opencv_encoded_image_to_image_frame_calculator_test.cc)
- [mediapipe/calculators/image/opencv_image_encoder_calculator.cc](mediapipe/calculators/image/opencv_image_encoder_calculator.cc)
- [mediapipe/calculators/image/opencv_put_text_calculator.cc](mediapipe/calculators/image/opencv_put_text_calculator.cc)
- [mediapipe/calculators/image/recolor_calculator.cc](mediapipe/calculators/image/recolor_calculator.cc)
- [mediapipe/calculators/image/rotation_mode.proto](mediapipe/calculators/image/rotation_mode.proto)
- [mediapipe/calculators/image/scale_image_calculator.cc](mediapipe/calculators/image/scale_image_calculator.cc)
- [mediapipe/calculators/image/scale_image_calculator_test.cc](mediapipe/calculators/image/scale_image_calculator_test.cc)
- [mediapipe/calculators/image/set_alpha_calculator.cc](mediapipe/calculators/image/set_alpha_calculator.cc)
- [mediapipe/calculators/image/testdata/binary_mask.png](mediapipe/calculators/image/testdata/binary_mask.png)
- [mediapipe/calculators/image/warp_affine_calculator.proto](mediapipe/calculators/image/warp_affine_calculator.proto)
- [mediapipe/calculators/image/warp_affine_calculator_test.cc](mediapipe/calculators/image/warp_affine_calculator_test.cc)
- [mediapipe/calculators/tensor/testdata/image_to_tensor/medium_sub_rect_with_rotation_border_zero_interp_cubic.png](mediapipe/calculators/tensor/testdata/image_to_tensor/medium_sub_rect_with_rotation_border_zero_interp_cubic.png)
- [mediapipe/calculators/util/annotation_overlay_calculator.cc](mediapipe/calculators/util/annotation_overlay_calculator.cc)
- [mediapipe/examples/desktop/autoflip/quality/visual_scorer.cc](mediapipe/examples/desktop/autoflip/quality/visual_scorer.cc)
- [mediapipe/gpu/gpu_origin.proto](mediapipe/gpu/gpu_origin.proto)
- [mediapipe/graphs/youtube8m/label_map.txt](mediapipe/graphs/youtube8m/label_map.txt)
- [mediapipe/python/calculator_graph_test.py](mediapipe/python/calculator_graph_test.py)
- [mediapipe/python/packet_creator.py](mediapipe/python/packet_creator.py)
- [mediapipe/python/packet_getter.py](mediapipe/python/packet_getter.py)
- [mediapipe/python/packet_test.py](mediapipe/python/packet_test.py)
- [mediapipe/python/solution_base.py](mediapipe/python/solution_base.py)
- [mediapipe/python/solution_base_test.py](mediapipe/python/solution_base_test.py)
- [mediapipe/python/solutions/drawing_utils.py](mediapipe/python/solutions/drawing_utils.py)
- [mediapipe/python/solutions/drawing_utils_test.py](mediapipe/python/solutions/drawing_utils_test.py)
- [mediapipe/python/solutions/holistic.py](mediapipe/python/solutions/holistic.py)
- [mediapipe/python/solutions/objectron.py](mediapipe/python/solutions/objectron.py)
- [mediapipe/python/solutions/pose.py](mediapipe/python/solutions/pose.py)
- [mediapipe/python/solutions/pose_test.py](mediapipe/python/solutions/pose_test.py)
- [mediapipe/tasks/cc/vision/face_geometry/proto/BUILD](mediapipe/tasks/cc/vision/face_geometry/proto/BUILD)
- [mediapipe/util/BUILD](mediapipe/util/BUILD)
- [mediapipe/util/audio_decoder.h](mediapipe/util/audio_decoder.h)
- [mediapipe/util/cpu_util.cc](mediapipe/util/cpu_util.cc)
- [mediapipe/util/image_frame_util.cc](mediapipe/util/image_frame_util.cc)
- [mediapipe/util/image_frame_util.h](mediapipe/util/image_frame_util.h)
- [mediapipe/util/image_frame_util_test.cc](mediapipe/util/image_frame_util_test.cc)
- [mediapipe/util/label_map_util.cc](mediapipe/util/label_map_util.cc)
- [mediapipe/util/label_map_util.h](mediapipe/util/label_map_util.h)
- [mediapipe/util/label_map_util_test.cc](mediapipe/util/label_map_util_test.cc)
- [mediapipe/util/sync_wait.cc](mediapipe/util/sync_wait.cc)
- [mediapipe/util/sync_wait.h](mediapipe/util/sync_wait.h)
- [mediapipe/util/sync_wait_test.cc](mediapipe/util/sync_wait_test.cc)
- [mediapipe/util/time_series_test_util.h](mediapipe/util/time_series_test_util.h)
- [mediapipe/util/time_series_util.h](mediapipe/util/time_series_util.h)

</details>



This section documents the legacy MediaPipe Solutions available in the repository, including face mesh, hand tracking, pose, and other established applications. It also covers the desktop examples demonstrating MediaPipe's capabilities on desktop platforms, and the modules directory which provides pre-built graph components used by these legacy solutions. The legacy solutions use MediaPipe's graph-based processing framework, built with calculators, packets, and graphs, mainly implemented in C++ and supported by pre-trained ML models.

---

## 1. Legacy MediaPipe Solutions Overview

MediaPipe Legacy Solutions represent the original set of on-device ML pipelines for various computer vision tasks. These solutions feature a collection of calculators forming graphs that process images or videos, perform ML inference, and produce high-level outputs like landmarks, segmentation masks, or bounding boxes.

Although support for these legacy solutions ended as of March 1, 2023, they remain available and operational for reference and extended usage [README.md:69-76](). Most legacy solutions employ a two-stage ML inference approach:

- **Detector**: First locates a region of interest (ROI), e.g., a hand or pose region [docs/solutions/pose.md:58-62]().
- **Tracker/Landmark Model**: Applies a more detailed model on the cropped ROI to extract fine-grained landmarks [docs/solutions/pose.md:61-63]().

### Notable Legacy Solutions

- **Face Detection:** Detects faces in images/videos with bounding boxes [docs/solutions/face_detection.md:11-15]().
- **Face Mesh:** Provides 468 3D face landmarks for augmented reality and tracking [README.md:144-146]().
- **Hand Tracking:** Detects and tracks hands with 21 landmarks per hand [README.md:139-140]().
- **Pose:** Tracks 33 body pose landmarks in 3D using the BlazePose research [docs/solutions/pose.md:41-46]().
- **Objectron:** Performs real-time 3D object detection and pose estimation [docs/solutions/objectron.md:9-15]().
- **Iris Tracking:** Performs high-fidelity iris landmark detection and depth estimation [docs/solutions/iris.md:11-15]().
- **Selfie Segmentation:** Pixel-wise classification for background regions [docs/solutions/selfie_segmentation.md:11-15]().
- **Autoflip:** An intelligent video reframing pipeline [mediapipe/examples/desktop/autoflip/README.md:1-10]().

Sources:
- [README.md:69-78]()
- [docs/solutions/pose.md:32-68]()
- [docs/solutions/objectron.md:9-15]()
- [mediapipe/examples/desktop/autoflip/README.md:1-10]()

---

## 2. Implementation Architecture of Legacy Solutions

### Graph-Based Processing Model

Each solution is expressed as a MediaPipe **calculator graph**. The pipeline is implemented as a `.pbtxt` configuration that uses specific subgraphs and modules [docs/solutions/pose.md:69-76]().

- **Detectors** run periodically or on-demand to locate ROIs. For video use cases, the detector is invoked only as needed (e.g., first frame or when tracking is lost) [docs/solutions/pose.md:63-66]().
- **Trackers** derive the ROI from the previous frame's landmarks to maintain temporal consistency [docs/solutions/pose.md:66-67]().

### Data Flow Example (Detection + Landmark Tracking)

1. **Video Input** → Preprocessed (e.g., resizing, normalization).
2. **Detector Subgraph** (e.g., `pose_detection_gpu.pbtxt`) → Detected ROIs [docs/solutions/pose.md:79-82]().
3. **Landmark Subgraph** (e.g., `pose_landmark_gpu.pbtxt`) → ROI-cropped landmarks [docs/solutions/pose.md:72-74]().
4. **Renderer Subgraph** (e.g., `pose_renderer_gpu.pbtxt`) → Visual output [docs/solutions/pose.md:75-76]().

### Implementation Entity Bridge

The following diagram maps high-level solution concepts to their primary code locations.

```mermaid
graph TD
  subgraph "Natural Language Space"
    Pose["Pose Tracking"]
    Hands["Hand Tracking"]
    Face["Face Mesh"]
    AutoFlip["AutoFlip Video Reframing"]
  end

  subgraph "Code Entity Space"
    PoseGraph["mediapipe/graphs/pose_tracking/pose_tracking_gpu.pbtxt"]
    PoseMod["mediapipe/modules/pose_landmark/pose_landmark_gpu.pbtxt"]
    HandMod["mediapipe/modules/hand_landmark/hand_landmark_gpu.pbtxt"]
    FaceMod["mediapipe/modules/face_mesh/face_mesh_gpu.pbtxt"]
    AFGraph["mediapipe/examples/desktop/autoflip/autoflip_graph.pbtxt"]
    Inference["InferenceCalculator"]
  end

  Pose -- "Defined in" --> PoseGraph
  PoseGraph -- "Uses Module" --> PoseMod
  Hands -- "Uses Module" --> HandMod
  Face -- "Uses Module" --> FaceMod
  AutoFlip -- "Configured in" --> AFGraph
  PoseMod -- "Runs ML via" --> Inference
```

Sources:
- [docs/solutions/pose.md:69-82]()
- [mediapipe/python/solution_base.py:16-22]()
- [mediapipe/examples/desktop/autoflip/autoflip_graph.pbtxt:1-10]()

---

## 3. Desktop Examples

Legacy solutions provide standalone desktop example applications built with Bazel. These examples demonstrate running full MediaPipe graphs on desktop platforms using `cc_binary` targets.

### Example Desktop Applications

| Name | Description | Graph File |
| :--- | :--- | :--- |
| **AutoFlip** | Intelligent video reframing | `autoflip_graph.pbtxt` [mediapipe/examples/desktop/autoflip/autoflip_graph.pbtxt:1-5]() |
| **Media Sequence** | Multimedia SequenceExample processing | `media_sequence.cc` [mediapipe/util/sequence/media_sequence.cc:1-15]() |

### Desktop Execution Flow

The desktop examples typically initialize a `CalculatorGraph`, load a text proto config, and feed packets into the graph.

```mermaid
graph LR
  Main["main() Entry Point"]
  Graph["mediapipe::CalculatorGraph"]
  Load["ValidatedGraphConfig::Initialize()"]
  Start["StartRun()"]
  AddPacket["AddPacketToInputStream()"]

  Main --> Load
  Load --> Graph
  Graph --> Start
  Start --> AddPacket
```

Sources:
- [mediapipe/python/solution_base.py:54-58]()
- [mediapipe/util/sequence/media_sequence.cc:89-123]()

---

## 4. Key Components in Legacy Solutions

### MediaSequence Utility
MediaSequence provides tools for transforming multimedia annotations into `tensorflow::SequenceExample` format for machine learning [mediapipe/util/sequence/README.md:11-15](). It handles:
- **Metadata Reconciliation**: Sets image format, height, width, and frame rate based on encoded image data [mediapipe/util/sequence/media_sequence.cc:127-149]().
- **Timestamp Alignment**: Finds the nearest frame index for temporal segments using `NearestIndex` [mediapipe/util/sequence/media_sequence.cc:59-74]().

### SolutionBase (Python)
The `SolutionBase` class [mediapipe/python/solution_base.py:16-22]() provides the common logic for high-level Python APIs. It handles:
- **Graph Initialization**: Validates graph configs via `validated_graph_config` [mediapipe/python/solution_base.py:58]().
- **Packet Mapping**: Maps Python types to MediaPipe packet types like `PROTO`, `IMAGE`, and `AUDIO` [mediapipe/python/solution_base.py:91-106]().
- **Options Modification**: Allows dynamic modification of calculator options such as `ConstantSidePacketCalculatorOptions` and `LandmarksSmoothingCalculatorOptions` [mediapipe/python/solution_base.py:62-80]().

### Drawing Utilities
The Python `drawing_utils` module provides helper functions to visualize landmarks and detections using OpenCV [mediapipe/python/solutions/drawing_utils.py:14-20]().
- `draw_detection`: Renders bounding boxes and keypoints [mediapipe/python/solutions/drawing_utils.py:68-72]().
- `draw_landmarks`: Renders landmark points and their connections (e.g., hand skeleton) [mediapipe/python/solutions/drawing_utils.py:119-130]().

Sources:
- [mediapipe/util/sequence/media_sequence.cc:26-165]()
- [mediapipe/python/solution_base.py:16-106]()
- [mediapipe/python/solutions/drawing_utils.py:68-150]()

---

## 5. Image and Video Utility Calculators

The `mediapipe/calculators/image/` and `mediapipe/util/` directories contain various utility calculators and libraries for image and video processing, often used in legacy solutions.

### Image Transformation Calculators

These calculators perform common image manipulations:

- **`ImageTransformationCalculator`**: Scales, rotates, and flips images. It supports both CPU (`ImageFrame`) and GPU (`GpuBuffer`) inputs/outputs [mediapipe/calculators/image/image_transformation_calculator.cc:108-141]().
    - **Options**: Configurable via `ImageTransformationCalculatorOptions` [mediapipe/calculators/image/image_transformation_calculator.proto:1-10]() for output dimensions, rotation, and flipping.
    - **Rotation**: Handles rotations in multiples of 90 degrees using `RotationMode_Mode` [mediapipe/calculators/image/image_transformation_calculator.cc:63-89]().
    - **Scaling**: Supports `STRETCH`, `FIT`, and `FILL_AND_CROP` modes via `ScaleMode_Mode` [mediapipe/calculators/image/image_transformation_calculator.cc:91-104]() and can output `LETTERBOX_PADDING` for `FIT` mode [mediapipe/calculators/image/image_transformation_calculator.cc:143-152]().
    - **GPU Implementation**: Uses `GlTextureWarpAffineRunner` for affine transformations on GPU textures [mediapipe/calculators/image/affine_transformation_runner_gl.cc:63-67]().

- **`ScaleImageCalculator`**: Scales an `ImageFrame` or `YUVImage` according to specified options. It can preserve aspect ratio and convert between image formats (e.g., SRGB, YCBCR420P) [mediapipe/calculators/image/scale_image_calculator.cc:105-146]().
    - **Options**: Configured via `ScaleImageCalculatorOptions` [mediapipe/calculators/image/scale_image_calculator.proto:1-10]() for `target_width`, `target_height`, `preserve_aspect_ratio`, `output_format`, and `algorithm` (interpolation method) [mediapipe/calculators/image/scale_image_calculator.cc:117-123]().
    - **Interpolation**: Uses OpenCV interpolation algorithms (e.g., `cv::INTER_CUBIC`, `cv::INTER_LINEAR`) [mediapipe/calculators/image/scale_image_calculator.cc:55-79]().
    - **Cropping**: Supports cropping of `ImageFrame`s [mediapipe/calculators/image/scale_image_calculator.cc:84-100]().
    - **Video Header**: Can update `VideoHeader` information based on scaling [mediapipe/calculators/image/scale_image_calculator.cc:127-132]().

- **`SetAlphaCalculator`**: Sets the alpha channel of an image. It supports both CPU and GPU processing [mediapipe/calculators/image/set_alpha_calculator.cc:151-174]().

- **`ColorConvertCalculator`**: Converts image color formats (e.g., RGB to RGBA) [mediapipe/calculators/image/color_convert_calculator.cc:90-105]().

- **`OpenCvImageEncoderCalculator`**: Encodes `ImageFrame`s into various image formats (e.g., JPEG, PNG) using OpenCV [mediapipe/calculators/image/opencv_image_encoder_calculator.cc:119]().

- **`OpenCvEncodedImageToImageFrameCalculator`**: Decodes encoded images into `ImageFrame`s [mediapipe/calculators/image/opencv_encoded_image_to_image_frame_calculator.cc:109]().

- **`OpenCvPutTextCalculator`**: Draws text onto an `ImageFrame` using OpenCV [mediapipe/calculators/image/opencv_put_text_calculator.cc:59]().

### Image Frame Utilities (`mediapipe/util/image_frame_util.h`)

The `image_frame_util` library provides helper functions for `ImageFrame` manipulation:

- **`RescaleImageFrame`**: Rescales an `ImageFrame` using OpenCV, specifically for SRGB format [mediapipe/util/image_frame_util.cc:38-52]().
- **`RescaleSrgbImage`**: Rescales an SRGB image by converting to 16-bit linear RGB, resizing, and converting back to SRGB [mediapipe/util/image_frame_util.cc:54-73]().
- **`ImageFrameToYUVImage`**: Converts an `ImageFrame` (SRGBA or SRGB) to a `YUVImage` (I420 format) using `libyuv` [mediapipe/util/image_frame_util.cc:75-125]().
- **`ImageFrameToYUVNV12Image`**: Converts an `ImageFrame` to a `YUVImage` in NV12 format [mediapipe/util/image_frame_util.cc:128-151]().

### Annotation Overlay Calculator

- **`AnnotationOverlayCalculator`**: Renders `RenderData` protos onto an image. It supports both CPU (`ImageFrame`, `Image`) and GPU (`GpuBuffer`) inputs and outputs [mediapipe/calculators/util/annotation_overlay_calculator.cc:70-87]().
    - **Input**: Can take multiple `RenderData` streams, including `std::vector<RenderData>` [mediapipe/calculators/util/annotation_overlay_calculator.cc:78-83]().
    - **Output**: Produces a rendered `ImageFrame`, `GpuBuffer`, or `Image` [mediapipe/calculators/util/annotation_overlay_calculator.cc:85-87]().
    - **GPU Rendering**: Uses OpenGL shaders for GPU-accelerated rendering [mediapipe/calculators/util/annotation_overlay_calculator.cc:158-161]().

### Utility Calculator Diagram

The following diagram illustrates the relationships between some key image utility calculators and their dependencies.

```mermaid
graph TD
    A[ImageFrame] --> B{ScaleImageCalculator};
    A --> C{ImageTransformationCalculator};
    A --> D{ColorConvertCalculator};
    A --> E{OpenCvImageEncoderCalculator};
    F[Encoded Image] --> G{OpenCvEncodedImageToImageFrameCalculator};
    A --> H{OpenCvPutTextCalculator};
    A --> I{SetAlphaCalculator};
    A --> J{AnnotationOverlayCalculator};

    B -- "Scales/Crops" --> A_out[ImageFrame/YUVImage];
    C -- "Scales/Rotates/Flips" --> A_out;
    D -- "Converts Format" --> A_out;
    E -- "Encodes" --> F;
    G -- "Decodes" --> A;
    H -- "Draws Text" --> A_out;
    I -- "Sets Alpha" --> A_out;
    J -- "Renders Annotations" --> A_out;

    subgraph "mediapipe/util"
        K[image_frame_util.h]
    end

    subgraph "mediapipe/calculators/image"
        B; C; D; E; G; H; I;
    end

    subgraph "mediapipe/calculators/util"
        J;
    end

    K -- "Used by" --> B;
    K -- "Used by" --> D;
    K -- "Used by" --> I;
    C -- "Uses" --> L[rotation_mode.proto];
    C -- "Uses" --> M[scale_mode.proto];
    B -- "Uses" --> N[scale_image_calculator.proto];
    I -- "Uses" --> O[set_alpha_calculator.proto];
    J -- "Uses" --> P[annotation_overlay_calculator.proto];
    E -- "Uses" --> Q[opencv_image_encoder_calculator.proto];
    G -- "Uses" --> R[opencv_encoded_image_to_image_frame_calculator.proto];
```

Sources:
- [mediapipe/calculators/image/BUILD:90-196]()
- [mediapipe/calculators/image/scale_image_calculator.cc:105-146]()
- [mediapipe/calculators/image/scale_image_calculator.proto:1-10]()
- [mediapipe/calculators/image/scale_image_calculator.cc:55-79]()
- [mediapipe/calculators/image/scale_image_calculator.cc:84-100]()
- [mediapipe/calculators/image/scale_image_calculator.cc:127-132]()
- [mediapipe/calculators/image/image_transformation_calculator.cc:108-141]()
- [mediapipe/calculators/image/image_transformation_calculator.proto:1-10]()
- [mediapipe/calculators/image/image_transformation_calculator.cc:63-89]()
- [mediapipe/calculators/image/image_transformation_calculator.cc:91-104]()
- [mediapipe/calculators/image/image_transformation_calculator.cc:143-152]()
- [mediapipe/calculators/image/affine_transformation_runner_gl.cc:63-67]()
- [mediapipe/calculators/image/set_alpha_calculator.cc:151-174]()
- [mediapipe/calculators/image/color_convert_calculator.cc:90-105]()
- [mediapipe/calculators/image/opencv_image_encoder_calculator.cc:119]()
- [mediapipe/calculators/image/opencv_encoded_image_to_image_frame_calculator.cc:109]()
- [mediapipe/calculators/image/opencv_put_text_calculator.cc:59]()
- [mediapipe/util/image_frame_util.h:1-15]()
- [mediapipe/util/image_frame_util.cc:38-52]()
- [mediapipe/util/image_frame_util.cc:54-73]()
- [mediapipe/util/image_frame_util.cc:75-125]()
- [mediapipe/util/image_frame_util.cc:128-151]()
- [mediapipe/calculators/util/annotation_overlay_calculator.cc:70-87]()
- [mediapipe/calculators/util/annotation_overlay_calculator.cc:78-83]()
- [mediapipe/calculators/util/annotation_overlay_calculator.cc:85-87]()
- [mediapipe/calculators/util/annotation_overlay_calculator.cc:158-161]()

---

## 6. Modules Directory: Pre-built Components

The `mediapipe/modules/` directory contains reusable subgraphs that encapsulate specific ML tasks.

- **Objectron Modules**: Includes calculators like `Lift2DFrameAnnotationTo3DCalculator` for 3D pose estimation [mediapipe/python/solution_base.py:49-50]().
- **Pose Modules**: Contains the `pose_detection` and `pose_landmark` modules [docs/solutions/pose.md:72-82]().

### Module Reuse Pattern
Legacy solutions typically follow a pattern where a top-level graph (e.g., `pose_tracking_gpu.pbtxt`) imports a module (e.g., `pose_landmark_gpu.pbtxt`), which in turn might import a detection module (e.g., `pose_detection_gpu.pbtxt`) [docs/solutions/pose.md:69-82]().

Sources:
- [mediapipe/python/solution_base.py:49-50]()
- [docs/solutions/pose.md:69-82]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/BUILD](mediapipe/calculators/tensor/BUILD)
- [mediapipe/calculators/tensor/inference_calculator.cc](mediapipe/calculators/tensor/inference_calculator.cc)
- [mediapipe/calculators/tensor/inference_calculator.h](mediapipe/calculators/tensor/inference_calculator.h)
- [mediapipe/calculators/tensor/inference_calculator.proto](mediapipe/calculators/tensor/inference_calculator.proto)
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc](mediapipe/calculators/tensor/inference_calculator_cpu.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl.cc](mediapipe/calculators/tensor/inference_calculator_gl.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc](mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc)
- [mediapipe/calculators/tensor/inference_calculator_litert.cc](mediapipe/calculators/tensor/inference_calculator_litert.cc)
- [mediapipe/calculators/tensor/inference_calculator_metal.cc](mediapipe/calculators/tensor/inference_calculator_metal.cc)
- [mediapipe/calculators/tensor/inference_calculator_test.cc](mediapipe/calculators/tensor/inference_calculator_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.cc](mediapipe/calculators/tensor/inference_calculator_utils.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.h](mediapipe/calculators/tensor/inference_calculator_utils.h)
- [mediapipe/calculators/tensor/inference_calculator_utils_test.cc](mediapipe/calculators/tensor/inference_calculator_utils_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc](mediapipe/calculators/tensor/inference_calculator_xnnpack.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h)
- [mediapipe/calculators/tensor/inference_runner.h](mediapipe/calculators/tensor/inference_runner.h)
- [mediapipe/calculators/tensor/inference_runner_litert.cc](mediapipe/calculators/tensor/inference_runner_litert.cc)
- [mediapipe/calculators/tensor/inference_runner_litert.h](mediapipe/calculators/tensor/inference_runner_litert.h)
- [mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc](mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tensor/tflite_delegate_ptr.h](mediapipe/calculators/tensor/tflite_delegate_ptr.h)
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
- [mediapipe/framework/formats/BUILD](mediapipe/framework/formats/BUILD)
- [mediapipe/framework/formats/ahwb_gpu_releaser.cc](mediapipe/framework/formats/ahwb_gpu_releaser.cc)
- [mediapipe/framework/formats/ahwb_gpu_releaser.h](mediapipe/framework/formats/ahwb_gpu_releaser.h)
- [mediapipe/framework/formats/hardware_buffer.h](mediapipe/framework/formats/hardware_buffer.h)
- [mediapipe/framework/formats/hardware_buffer_android.cc](mediapipe/framework/formats/hardware_buffer_android.cc)
- [mediapipe/framework/formats/tensor.cc](mediapipe/framework/formats/tensor.cc)
- [mediapipe/framework/formats/tensor.h](mediapipe/framework/formats/tensor.h)
- [mediapipe/framework/formats/tensor_ahwb.cc](mediapipe/framework/formats/tensor_ahwb.cc)
- [mediapipe/framework/formats/tensor_ahwb_gpu_test.cc](mediapipe/framework/formats/tensor_ahwb_gpu_test.cc)
- [mediapipe/framework/formats/tensor_ahwb_test.cc](mediapipe/framework/formats/tensor_ahwb_test.cc)
- [mediapipe/framework/formats/tensor_test.cc](mediapipe/framework/formats/tensor_test.cc)
- [mediapipe/framework/memory_manager.h](mediapipe/framework/memory_manager.h)
- [mediapipe/framework/subgraph_test.cc](mediapipe/framework/subgraph_test.cc)
- [mediapipe/framework/tool/subgraph_expansion.cc](mediapipe/framework/tool/subgraph_expansion.cc)
- [mediapipe/framework/tool/subgraph_expansion_test.cc](mediapipe/framework/tool/subgraph_expansion_test.cc)
- [mediapipe/framework/validated_graph_config.cc](mediapipe/framework/validated_graph_config.cc)
- [mediapipe/framework/validated_graph_config.h](mediapipe/framework/validated_graph_config.h)
- [mediapipe/framework/validated_graph_config_test.cc](mediapipe/framework/validated_graph_config_test.cc)
- [mediapipe/gpu/BUILD](mediapipe/gpu/BUILD)
- [mediapipe/gpu/gl_context.cc](mediapipe/gpu/gl_context.cc)
- [mediapipe/gpu/gl_context.h](mediapipe/gpu/gl_context.h)
- [mediapipe/gpu/gl_context_eagl.cc](mediapipe/gpu/gl_context_eagl.cc)
- [mediapipe/gpu/gl_context_egl.cc](mediapipe/gpu/gl_context_egl.cc)
- [mediapipe/gpu/gl_context_nsgl.cc](mediapipe/gpu/gl_context_nsgl.cc)
- [mediapipe/gpu/gl_context_webgl.cc](mediapipe/gpu/gl_context_webgl.cc)
- [mediapipe/gpu/gpu_service.cc](mediapipe/gpu/gpu_service.cc)
- [mediapipe/gpu/gpu_shared_data_internal.cc](mediapipe/gpu/gpu_shared_data_internal.cc)
- [mediapipe/gpu/gpu_shared_data_internal.h](mediapipe/gpu/gpu_shared_data_internal.h)
- [mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc](mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc)
- [mediapipe/util/packet_test_util.h](mediapipe/util/packet_test_util.h)

</details>



This glossary provides definitions and details for key terms, jargon, abbreviations, and domain concepts specific to the MediaPipe codebase. It is intended to help onboarding engineers quickly understand important components of the system, their roles, interactions, and code locations for further exploration.

---

## Calculator

**Definition:**  
A Calculator is the fundamental processing unit in a MediaPipe graph. It performs a specific computation or transformation on the data packets it receives on its input streams and emits results on output streams.

**Details:**  
- Implements the `CalculatorBase` interface defined in [mediapipe/framework/calculator_base.h:187-201]().  
- Has a lifecycle with key methods: `GetContract()`, `Open()`, `Process()`, and `Close()`.  
- Registered to the framework for dynamic creation via registration macros defined in [mediapipe/framework/deps/registration.h]().  
- Can be composed into subgraphs for modularity and code reuse [mediapipe/framework/calculator.proto:72-85]().

**Key Files:**  
- [mediapipe/framework/calculator_base.h:187-201]() (CalculatorBase interface)  
- [mediapipe/framework/calculator_base.cc:36]() (base behavior)  
- [mediapipe/framework/calculator_graph.cc:99-110]() (scheduling logic for calculators)  
- Examples: [mediapipe/calculators/tensor/inference_calculator.cc]() (primary ML inference calculator)

**Sources:**  
[mediapipe/framework/calculator_base.h:187-201](), [mediapipe/framework/calculator_base.cc:36](), [mediapipe/framework/calculator.proto:72-85]()

---

## CalculatorGraph

**Definition:**  
The `CalculatorGraph` is the graph execution engine responsible for orchestrating the flow of data packets through calculators.

**Details:**  
- Loads and initializes a graph from a `CalculatorGraphConfig` protobuf [mediapipe/framework/calculator_graph.cc:173-177]().  
- Manages graph execution lifecycle, scheduling calculators, managing timestamps, and stream boundaries [mediapipe/framework/calculator_graph.cc:99-132]().  
- Handles asynchronous execution with a scheduler and thread pool executors [mediapipe/framework/calculator_graph.cc:62-66]().  
- Supports service management within the graph, including adopting services from parent graphs [mediapipe/framework/calculator_graph.cc:137-171]().

**Key Classes and Functions:**  
- `CalculatorGraph` class in [mediapipe/framework/calculator_graph.h]() and [mediapipe/framework/calculator_graph.cc:134-182]().  
- `ScheduleAllOpenableNodes()` schedules calculators ready for initialization [mediapipe/framework/calculator_graph.cc:99-110]().  
- Uses `Scheduler` class internally to manage node execution order [mediapipe/framework/calculator_graph.cc:62-62]().

**Sources:**  
[mediapipe/framework/calculator_graph.cc:62-182](), [mediapipe/framework/calculator_graph.h]()

---

## Packet

**Definition:**  
A Packet is the opaque container that holds a unit of data flowing through the edges of a MediaPipe graph between calculators.

**Details:**  
- Typed container that encapsulates data types with timestamping for synchronization [mediapipe/framework/packet.h]().  
- API2 provides a modern, type-safe `Packet` interface [mediapipe/framework/api2/packet.h]().  
- Packets are immutable after creation and passed by value/reference.  
- Manages resource lifetime via reference counting.

**Key Files:**  
- [mediapipe/framework/packet.h]() (core packet class)  
- [mediapipe/framework/api2/packet.h]() (modern API2 packet interface)

**Sources:**  
[mediapipe/framework/packet.h](), [mediapipe/framework/api2/packet.h]()

---

## Tensor

**Definition:**  
`Tensor` is a multi-dimensional data container used typically to represent numerical data for ML models.

**Details:**  
- Supports multiple backend storage types: CPU memory, OpenGL buffer, Metal buffer, WebGPU buffer, and Android Hardware Buffer (AHWB) [mediapipe/framework/formats/tensor.h:82-105]().  
- Provides synchronized view abstractions: CPU read/write, GPU buffer views [mediapipe/framework/formats/tensor.h:195-205]().  
- Supports quantized types with `zero_point` and `scale` for TFLite models [mediapipe/framework/formats/tensor.h:155-161]().  
- Implemented to be thread-safe with locking for view acquisition/release [mediapipe/framework/formats/tensor.h:108-118]().

**Key Classes:**  
- `mediapipe::Tensor` class in [mediapipe/framework/formats/tensor.h:107-180]() and [mediapipe/framework/formats/tensor.cc:15-50]().  
- `Tensor::ElementType` represents types like `kFloat32`, `kInt32`, `kUInt8` [mediapipe/framework/formats/tensor.h:122-132]().  
- `Tensor::Shape` represents dimensions [mediapipe/framework/formats/tensor.h:136-152]().  

**Diagram: Tensor View Acquisition and Backend Flow**  
```mermaid
flowchart TB
    subgraph "Tensor"
        TensorObj["Tensor Instance"]
    end

    subgraph "Backend Storage"
        CPU["CPU Memory (Aligned Malloc)"]
        OpenGL["OpenGL SSBO / Texture"]
        Metal["Metal MTLBuffer"]
        WebGPU["WebGPU Buffer"]
        AHWB["Android Hardware Buffer (AHWB)"]
    end

    subgraph "Tensor Views"
        CpuView["CpuView (Read/Write)"]
        MtlView["MtlBufferView (Metal)"]
        GLView["OpenGlTexture2dView"]
        WebGPUView["WebGPU Buffer View"]
        AhwbView["AHardwareBufferView"]
    end

    TensorObj -->|"GetCpuReadView()"| CpuView
    TensorObj -->|"GetOpenGlTexture2dReadView()"| GLView
    TensorObj -->|"GetMtlBufferReadView()"| MtlView
    TensorObj -->|"GetWebGpuBufferView()"| WebGPUView
    TensorObj -->|"GetAHardwareBufferReadView()"| AhwbView

    CpuView --> CPU
    GLView --> OpenGL
    MtlView --> Metal
    WebGPUView --> WebGPU
    AhwbView --> AHWB
```

**Sources:**  
[mediapipe/framework/formats/tensor.h:107-205](), [mediapipe/framework/formats/tensor.cc:15-180](), [mediapipe/framework/formats/tensor_ahwb.cc:118-141]()

---

## InferenceCalculator

**Definition:**  
A calculator responsible for running ML model inference using engines like TensorFlow Lite or XNNPACK.

**Details:**  
- Wraps model loading, inference execution, and output retrieval [mediapipe/calculators/tensor/inference_calculator.cc]().  
- Supports multiple backend runners (CPU, GPU, XNNPACK, LiteRT) through polymorphic selection [mediapipe/calculators/tensor/inference_calculator_cpu.cc](), [mediapipe/calculators/tensor/inference_calculator_gl.cc](), [mediapipe/calculators/tensor/inference_runner_litert.cc]().  
- Integrates with `MemoryManager` for efficient tensor I/O [mediapipe/calculators/tensor/inference_calculator.h]().

**Key Files:**  
- [mediapipe/calculators/tensor/inference_calculator.cc]() (base implementation)  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc]() (common inference helpers)  
- [mediapipe/calculators/tensor/inference_calculator_gl.cc]() (OpenGL GPU backend)
- [mediapipe/calculators/tensor/inference_runner_litert.cc]() (LiteRT backend)

**Sources:**  
[mediapipe/calculators/tensor/inference_calculator.cc](), [mediapipe/calculators/tensor/inference_calculator_gl.cc](), [mediapipe/calculators/tensor/inference_calculator_utils.cc](), [mediapipe/calculators/tensor/inference_runner_litert.cc]()

---

## Android Hardware Buffer (AHWB)

**Definition:**  
A specialized buffer mechanism on Android used to share GPU memory buffers efficiently across different hardware APIs.

**Details:**  
- Supported in `Tensor` via `AHardwareBufferView` [mediapipe/framework/formats/tensor_ahwb.cc:118-141]().  
- Uses EGL extensions like `eglGetNativeClientBufferANDROID` and `glBufferStorageExternalEXT` for GPU mapping [mediapipe/framework/formats/tensor_ahwb.cc:29-58]().  
- Implements synchronization using native fence FDs (`UniqueFd`) [mediapipe/framework/formats/tensor_ahwb.cc:143-166]().

**Key Files:**  
- [mediapipe/framework/formats/tensor_ahwb.cc]() (AHWB support logic)  
- [mediapipe/framework/formats/hardware_buffer.h]() (abstraction for AHardwareBuffer)  
- [mediapipe/framework/formats/ahwb_gpu_releaser.h]() (lifecycle management for AHWB GPU resources)

**Sources:**  
[mediapipe/framework/formats/tensor_ahwb.cc:29-166](), [mediapipe/framework/formats/hardware_buffer.h](), [mediapipe/framework/formats/ahwb_gpu_releaser.h]()

---

## API2 Builder

**Definition:**  
A modern, type-safe C++ DSL for constructing MediaPipe graphs.

**Details:**  
- Uses a `Graph` builder object to define nodes and connections [mediapipe/framework/api2/builder.h:37-38]().  
- Provides `Source` and `Destination` abstractions for type-safe stream linking [mediapipe/framework/api2/builder.h:171-207]().  
- Supports `MultiPort` for handling repeated input/output streams [mediapipe/framework/api2/builder.h:50-71]().

**Key Files:**  
- [mediapipe/framework/api2/builder.h]() (core builder DSL)  
- [mediapipe/framework/api2/node.h]() (API2 node definitions)

**Sources:**  
[mediapipe/framework/api2/builder.h:37-207]()

---

## LlmInference (Web)

**Definition:**  
A high-level task runner for Large Language Model (LLM) inference in web environments using WebAssembly and WebGPU.

**Details:**  
- Orchestrates the generation of text responses from prompts [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-193]().  
- Manages WebGPU resources and buffers for GPU-accelerated inference [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:116-120]().  
- Supports streaming responses via `StreamingReader` [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:39-41]().  
- Integrates with `LoraModel` for Low-Rank Adaptation [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:125-132]().

**Key Files:**  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts]() (Web LLM API)  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts]() (Underlying LLM logic)

**Sources:**  
[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-193](), [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:125-132]()

---

## LiteRT

**Definition:**
LiteRT is a lightweight runtime for machine learning models, used as an inference backend in MediaPipe.

**Details:**
- Provides an alternative to the standard TensorFlow Lite interpreter for model execution [mediapipe/calculators/tensor/inference_runner_litert.cc:1-2]().
- Supports various delegates and buffer types, including WebGPU, AHWB, HostMemory, MetalBuffer, and GlBuffer [mediapipe/calculators/tensor/inference_runner_litert.cc:93-110]().
- Configurable with options for CPU, GPU, and NPU (Qualcomm HTP) performance modes [mediapipe/calculators/tensor/inference_runner_litert.cc:124-158]().
- Manages tensor buffer requirements and data transfer between MediaPipe `Tensor` objects and LiteRT's internal buffers [mediapipe/calculators/tensor/inference_runner_litert.cc:33-48]().

**Key Files:**
- [mediapipe/calculators/tensor/inference_runner_litert.h]() (LiteRT runner interface)
- [mediapipe/calculators/tensor/inference_runner_litert.cc]() (LiteRT runner implementation)
- [mediapipe/calculators/tensor/inference_calculator.proto:179-200]() (LiteRT delegate options in `InferenceCalculatorOptions`)

**Sources:**
[mediapipe/calculators/tensor/inference_runner_litert.cc:1-158](), [mediapipe/calculators/tensor/inference_calculator.proto:179-200]()

---

## GL Context

**Definition:**
An OpenGL ES rendering context, which manages all OpenGL state and resources for a specific thread.

**Details:**
- Encapsulated by the `mediapipe::GlContext` class [mediapipe/gpu/gl_context.h]().
- Provides a dedicated thread for OpenGL operations to ensure thread safety and proper context management [mediapipe/gpu/gl_context.cc:98-110]().
- Supports various GL backends (EGL, EAGL, WebGL, NSGL) depending on the platform [mediapipe/gpu/BUILD:201-214]().
- Manages GL extensions and versioning [mediapipe/gpu/gl_context.cc:217-219]().
- Essential for GPU-accelerated calculators and `Tensor` operations that involve OpenGL textures or buffers.

**Key Files:**
- [mediapipe/gpu/gl_context.h]() (GlContext class definition)
- [mediapipe/gpu/gl_context.cc]() (GlContext implementation, thread management)
- [mediapipe/gpu/gl_context_egl.cc]() (EGL-specific context creation)
- [mediapipe/gpu/gl_context_webgl.cc]() (WebGL-specific context creation)

**Sources:**
[mediapipe/gpu/gl_context.h](), [mediapipe/gpu/gl_context.cc:98-219](), [mediapipe/gpu/BUILD:201-214]()

---

## Terminology Mapping: Natural Language to Code Entities

The following diagram maps common system concepts to their primary implementation entities in the codebase.

```mermaid
graph TD
  NL_Graph["MediaPipe Graph"]
  NL_Calculator["Calculator"]
  NL_Tensor["Tensor"]
  NL_Packet["Packet"]
  NL_Inference["ML Inference"]
  NL_GPU["GPU Support"]
  NL_Builder["Graph Builder"]
  NL_LLM["LLM Inference (Web)"]
  NL_LiteRT["LiteRT Runtime"]
  NL_GLContext["OpenGL Context"]

  CE_Graph["mediapipe::CalculatorGraph\n(mediapipe/framework/calculator_graph.cc)"]
  CE_CalculatorBase["CalculatorBase\n(mediapipe/framework/calculator_base.h)"]
  CE_Tensor["mediapipe::Tensor\n(mediapipe/framework/formats/tensor.h)"]
  CE_Packet["mediapipe::Packet\n(mediapipe/framework/packet.h)"]
  CE_InferenceCalc["InferenceCalculator\n(mediapipe/calculators/tensor/inference_calculator.cc)"]
  CE_GPUService["GpuResources\n(mediapipe/gpu/gpu_service.cc)"]
  CE_Builder["api2::builder::Graph\n(mediapipe/framework/api2/builder.h)"]
  CE_LLM["LlmInference\n(mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)"]
  CE_LiteRTRunner["InferenceRunnerLiteRt\n(mediapipe/calculators/tensor/inference_runner_litert.cc)"]
  CE_GLContext["mediapipe::GlContext\n(mediapipe/gpu/gl_context.cc)"]

  NL_Graph --> CE_Graph
  NL_Calculator --> CE_CalculatorBase
  NL_Tensor --> CE_Tensor
  NL_Packet --> CE_Packet
  NL_Inference --> CE_InferenceCalc
  NL_GPU --> CE_GPUService
  NL_Builder --> CE_Builder
  NL_LLM --> CE_LLM
  NL_LiteRT --> CE_LiteRTRunner
  NL_GLContext --> CE_GLContext
```

---

## Summary Table of Common Terms

| Term | Description | Key Code Location |
| :--- | :--- | :--- |
| **Calculator** | The atomic unit of computation in a graph. | [mediapipe/framework/calculator_base.h]() |
| **CalculatorGraph** | The engine that runs and manages the pipeline. | [mediapipe/framework/calculator_graph.h]() |
| **Packet** | The container for data flowing between nodes. | [mediapipe/framework/packet.h]() |
| **Tensor** | Multi-dimensional numerical data container. | [mediapipe/framework/formats/tensor.h]() |
| **InferenceCalculator** | Calculator for running TFLite/XNNPACK/LiteRT models. | [mediapipe/calculators/tensor/inference_calculator.cc]() |
| **AHWB** | Android Hardware Buffer for cross-API GPU sharing. | [mediapipe/framework/formats/tensor_ahwb.cc]() |
| **API2 Builder** | Type-safe C++ DSL for graph construction. | [mediapipe/framework/api2/builder.h]() |
| **GpuResources** | Shared GPU state (GL context, etc.) for a graph. | [mediapipe/gpu/gpu_service.h]() |
| **LlmInference** | High-level API for running LLMs on the web. | [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts]() |
| **LiteRT** | Lightweight ML model inference runtime. | [mediapipe/calculators/tensor/inference_runner_litert.cc]() |
| **GL Context** | Manages OpenGL ES state and resources. | [mediapipe/gpu/gl_context.h]() |

---

## Data Flow Overview: Natural Concepts to Core Code

```mermaid
sequenceDiagram
    participant User as Developer (API2 Builder)
    participant Graph as CalculatorGraph
    participant Calc as Calculator Node
    participant Tensor as Tensor (Data)
    participant AHWB as AHWB (Android GPU)
    participant GLContext as GlContext (GPU)
    participant LiteRT as LiteRT Runner

    User->>Graph: Build graph via api2::builder::Graph
    Graph->>Calc: Initialize via CalculatorBase::Open()
    Calc->>Tensor: Request CpuReadView() or OpenGlTexture2dReadView()
    Note over Tensor, AHWB: If on Android, AHWB might back the Tensor
    Tensor->>AHWB: GetAHardwareBufferReadView()
    AHWB-->>Tensor: Returns AHardwareBuffer* + Fence FD
    Tensor->>GLContext: If OpenGL view, ensures context is active
    GLContext-->>Tensor: Confirms GL context is ready
    Tensor-->>Calc: Provides raw data pointer or GL ID
    Calc->>LiteRT: If inference, pass Tensors to LiteRT for execution
    LiteRT-->>Calc: Returns inference results
    Calc->>Graph: Output results as Packets
```

**Sources:**  
[mediapipe/framework/api2/builder.h:37-71](), [mediapipe/framework/calculator_graph.cc:134-182](), [mediapipe/framework/calculator_base.h:187-201](), [mediapipe/framework/formats/tensor.h:195-205](), [mediapipe/framework/formats/tensor_ahwb.cc:118-141](), [mediapipe/gpu/gl_context.h](), [mediapipe/calculators/tensor/inference_runner_litert.cc]()