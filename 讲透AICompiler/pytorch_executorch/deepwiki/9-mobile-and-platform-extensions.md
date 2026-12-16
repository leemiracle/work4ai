<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 9 Mobile and Platform Extensions · fetched 2026-11-17 -->

# Mobile and Platform Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/android/BUCK](extension/android/BUCK)
- [extension/android/CMakeLists.txt](extension/android/CMakeLists.txt)
- [extension/android/executorch_android/src/androidTest/AndroidManifest.xml](extension/android/executorch_android/src/androidTest/AndroidManifest.xml)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/LlmModuleInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/LlmModuleInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleE2ETest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleE2ETest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/RuntimeInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/RuntimeInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/TestFileUtils.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/TestFileUtils.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/training/TrainingModuleE2ETest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/training/TrainingModuleE2ETest.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/BackendOptionsMap.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/BackendOptionsMap.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/Module.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/Module.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrCallback.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrCallback.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrModule.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrModule.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrTranscribeConfig.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrTranscribeConfig.kt)
- [extension/android/jni/BUCK](extension/android/jni/BUCK)
- [extension/android/jni/build_defs.bzl](extension/android/jni/build_defs.bzl)
- [extension/android/jni/jni_helper.cpp](extension/android/jni/jni_helper.cpp)
- [extension/android/jni/jni_helper.h](extension/android/jni/jni_helper.h)
- [extension/android/jni/jni_layer.cpp](extension/android/jni/jni_layer.cpp)
- [extension/android/jni/jni_layer_asr.cpp](extension/android/jni/jni_layer_asr.cpp)
- [extension/android/jni/jni_layer_llama.cpp](extension/android/jni/jni_layer_llama.cpp)
- [extension/android/jni/jni_layer_training.cpp](extension/android/jni/jni_layer_training.cpp)
- [extension/android/jni/selective_jni.buck.bzl](extension/android/jni/selective_jni.buck.bzl)
- [extension/apple/CMakeLists.txt](extension/apple/CMakeLists.txt)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Module.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Module.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Tensor.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Tensor.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Value.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Value.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch.h](extension/apple/ExecuTorch/Exported/ExecuTorch.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchError.h](extension/apple/ExecuTorch/Exported/ExecuTorchError.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchError.m](extension/apple/ExecuTorch/Exported/ExecuTorchError.m)
- [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h](extension/apple/ExecuTorch/Exported/ExecuTorchModule.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm](extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm)
- [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h](extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.mm](extension/apple/ExecuTorch/Exported/ExecuTorchTensor.mm)
- [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h](extension/apple/ExecuTorch/Exported/ExecuTorchValue.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchValue.mm](extension/apple/ExecuTorch/Exported/ExecuTorchValue.mm)
- [extension/apple/ExecuTorch/Internal/ExecuTorchUtils.h](extension/apple/ExecuTorch/Internal/ExecuTorchUtils.h)
- [extension/apple/ExecuTorch/Internal/ExecuTorchUtils.mm](extension/apple/ExecuTorch/Internal/ExecuTorchUtils.mm)
- [extension/apple/ExecuTorch/__tests__/ModuleTest.swift](extension/apple/ExecuTorch/__tests__/ModuleTest.swift)
- [extension/apple/ExecuTorch/__tests__/ObjC/ModuleTestObjC.m](extension/apple/ExecuTorch/__tests__/ObjC/ModuleTestObjC.m)
- [extension/apple/ExecuTorch/__tests__/TensorTest.swift](extension/apple/ExecuTorch/__tests__/TensorTest.swift)
- [extension/apple/ExecuTorch/__tests__/ValueTest.swift](extension/apple/ExecuTorch/__tests__/ValueTest.swift)
- [runtime/core/span.h](runtime/core/span.h)
- [runtime/core/test/span_test.cpp](runtime/core/test/span_test.cpp)
- [scripts/create_frameworks.sh](scripts/create_frameworks.sh)

</details>



This section provides an overview of the platform-specific extensions provided by ExecuTorch to facilitate deployment on mobile, edge, and embedded devices. These extensions bridge the gap between the core C++ runtime and high-level platform languages like Java/Kotlin for Android and Swift/Objective-C for Apple platforms, while also supporting specialized targets like Zephyr RTOS, microcontrollers, and WebAssembly.

The extensions include idiomatic API wrappers, JNI layers for Android, and specialized runners for Large Language Models (LLMs), Multimodal models, and On-Device Training.

### Platform Architecture Overview

The following diagram illustrates how the platform extensions interface with the core ExecuTorch runtime and hardware backends, bridging natural language concepts to specific C++ and Java code entities.

**Platform Integration Flow**
```mermaid
graph TD
    subgraph "Java/Kotlin Space"
        A["Module.java"] -- "JNI" --> B["jni_layer.cpp"]
        LLM_A["LlmModule.kt"] -- "JNI" --> LLM_B["jni_layer_llama.cpp"]
    end

    subgraph "Swift/ObjC Space"
        C["ExecuTorch+Module.swift"] -- "ObjC++" --> D["ExecuTorchModule.mm"]
        E["ExecuTorch+Tensor.swift"] -- "ObjC++" --> F["ExecuTorchTensor.mm"]
    end

    subgraph "C++ Core Space"
        G["executorch::extension::Module"]
        H["executorch::runtime::Method"]
        I["executorch::extension::llm::IRunner"]
    end

    B --> G
    LLM_B --> I
    D --> G
    F --> G
    G --> H
```
Sources: [extension/android/jni/jni_layer.cpp:48-55](), [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm:14-23](), [extension/android/jni/jni_layer_llama.cpp:84-96]()

---

## Android Extension

The Android extension provides a Java/Kotlin-friendly interface for loading and executing ExecuTorch programs. It utilizes `fbjni` to manage the bridge between the JVM and the C++ runtime.

- **JNI Layer**: The core JNI bridge is implemented in `jni_layer.cpp` [extension/android/jni/jni_layer.cpp:9-11](). It handles the conversion of Java `Tensor` and `EValue` objects into their C++ counterparts via `TensorHybrid` [extension/android/jni/jni_layer.cpp:52-124]() and JNI helpers.
- **Java API**: The `org.pytorch.executorch.Module` class serves as the primary entry point, offering methods for loading models and executing forward passes.
- **LLM Support**: Specialized support for Llama and Multimodal models is provided via `LlmModule.java` and its corresponding JNI implementation `jni_layer_llama.cpp` [extension/android/jni/jni_layer_llama.cpp:84-123](), which interfaces with `llm::IRunner` [extension/android/jni/jni_layer_llama.cpp:91-92]().

For details, see [Android Extension](#9.1).

**Sources**: [extension/android/jni/jni_layer.cpp:52-124](), [extension/android/jni/jni_layer_llama.cpp:84-123]()

---

## Apple iOS/macOS Extension

The Apple extension provides a native Swift and Objective-C experience for iOS and macOS development. It wraps the C++ runtime in Objective-C++ classes exposed to Swift.

- **Swift/ObjC API**: Core classes include `ExecuTorchModule` [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:128-130]() for program management and `ExecuTorchTensor` [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:90-92]() for data handling.
- **Value Handling**: `ExecuTorchValue` encapsulates dynamic types such as tensors, strings, and scalars [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h:40-47](), mapping them to `EValue` [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm:25-44]().
- **Metadata**: `ExecuTorchMethodMetadata` provides introspection into loaded methods, including `inputValueTags`, `outputValueTags`, and `memoryPlannedBufferSizes` [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:51-94]().

For details, see [Apple iOS/macOS Extension](#9.2).

**Sources**: [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:51-130](), [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:90-92](), [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h:40-47](), [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm:25-44]()

---

## On-Device Training (Experimental)

ExecuTorch includes experimental support for on-device training, enabling fine-tuning directly on edge devices.

- **Infrastructure**: The extension supports joint graph capture for forward and backward passes.
- **Optimizers**: Includes C++ implementations of optimizers like SGD for parameter updates.
- **Training Module**: A specialized `TrainingModule` handles gradient outputs and the training loop lifecycle.

For details, see [On-Device Training](#9.3).

---

## Embedded and Web Targets

ExecuTorch is designed to scale down to highly constrained environments and out to the web.

- **Zephyr RTOS**: Integration for microcontrollers using the Zephyr real-time operating system.
- **WebAssembly (WASM)**: A C++ to WASM bridge allows ExecuTorch to run in browser environments using WASM bindings.
- **Microcontrollers**: Support for platforms like the Raspberry Pi Pico2, Arduino, and ARM Corstone FVP.

For details, see [Embedded and Web Targets](#9.4).

---

## Data Type and Error Mapping

The platform extensions maintain strict mapping between high-level platform types and the underlying ExecuTorch C++ core.

**Type and Error Mapping Architecture**
```mermaid
graph LR
    subgraph "Android Code Space"
        AJ["ExecutorchRuntimeException"]
        AT["TensorHybrid"]
    end

    subgraph "Apple Code Space"
        AE["ExecuTorchError"]
        AD["ExecuTorchDataType"]
    end

    subgraph "C++ Core Code Space"
        CE["executorch::runtime::Error"]
        CS["executorch::aten::ScalarType"]
    end

    AJ -- "matches" --> CE
    AE -- "matches" --> CE
    AT -- "maps to" --> CS
    AD -- "matches" --> CS
```
Sources: [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:18-51](), [extension/android/jni/jni_layer.cpp:63-72]()

| Feature | Android | Apple |
| :--- | :--- | :--- |
| **Primary Module** | `org.pytorch.executorch.Module` | `ExecuTorchModule` |
| **Tensor Wrapper** | `org.pytorch.executorch.Tensor` | `ExecuTorchTensor` |
| **LLM Support** | `LlmModule` | `LLAMARunner` |
| **Error Handling** | `ExecutorchRuntimeException` | `ExecuTorchError` |

**Sources**: [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:128-130](), [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:18-51]()

---

