<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · page 5 MediaPipe Tasks · fetched 2026-11-19 -->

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

