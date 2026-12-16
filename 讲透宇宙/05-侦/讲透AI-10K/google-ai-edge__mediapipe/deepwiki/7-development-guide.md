<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · page 7 Development Guide · fetched 2026-11-19 -->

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

