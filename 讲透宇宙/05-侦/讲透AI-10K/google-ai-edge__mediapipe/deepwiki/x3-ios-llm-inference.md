<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · extra page iOS LLM Inference · fetched 2026-11-19 -->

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

