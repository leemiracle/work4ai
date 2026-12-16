<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 5 Samples and Demo Applications · fetched 2026-11-19 -->

# Samples and Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/README.md](samples/README.md)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/sampleOnnxMNIST/README.md](samples/sampleOnnxMNIST/README.md)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)

</details>



## Purpose and scope

This section maps TensorRT’s samples and demo applications to their roles in the repository: shared C++ infrastructure, `trtexec`, safety-focused examples, Python samples and bindings, and model-specific demos. The root CMake configuration exposes options for building samples, safety samples, and Python bindings; the sample build also organizes shared infrastructure and individual sample targets. For details, see the child pages linked below. [CMakeLists.txt:48-54]()[samples/CMakeLists.txt:18-20]()

Sources: [CMakeLists.txt:48-54](), [samples/CMakeLists.txt:18-20]()

## How the sample areas fit together

The samples connect TensorRT’s build and runtime APIs to runnable examples. In the regular sample build, `samples/common` and `samples/trtexecCommon` are added as shared components, and CMake collects enabled sample folders under the `tensorrt_samples` target. `trtexec` uses common utilities for options, engine management, inference, and reporting. [samples/CMakeLists.txt:18-20]()[samples/CMakeLists.txt:60-73]()[samples/trtexec/trtexec.cpp:53-62]()

**Diagram: Sample categories mapped to repository entities**

```mermaid
flowchart TD
    Samples["Samples and demos"]
    Shared["Shared C++ infrastructure"]
    Exec["Engine build and inference tool"]
    Cpp["C++ examples"]
    Safe["Safety examples"]
    Py["Python samples and bindings"]
    Demo["Model demo applications"]
    Common["samples/common"]
    TrtexecCommon["samples/trtexecCommon"]
    Trtexec["trtexec"]
    MNIST["sampleOnnxMNIST"]
    SafeMNIST["sampleSafeMNIST"]
    PythonDir["samples/python and python"]
    DemoDir["demo"]

    Samples --> Shared
    Samples --> Exec
    Samples --> Cpp
    Samples --> Safe
    Samples --> Py
    Samples --> Demo
    Shared --> Common
    Shared --> TrtexecCommon
    Exec --> Trtexec
    Cpp --> MNIST
    Safe --> SafeMNIST
    Py --> PythonDir
    Demo --> DemoDir
```

Sources: [samples/CMakeLists.txt:60-73](), [samples/CMakeLists.txt:105-108](), [samples/README.md:5-10](), [samples/README.md:32-36](), [samples/trtexec/trtexec.cpp:53-62]()

The build configuration determines which components are available. Regular samples are gated by `TRT_BUILD_SAMPLES`; safety-only mode selects `sampleSafeMNIST`, `sampleSafePluginV3`, and `trtSafeExec`. Other sample targets are conditional on build settings and platform support, including the multi-device and cuDLA examples. [CMakeLists.txt:48-54]()[samples/CMakeLists.txt:29-37]()[samples/CMakeLists.txt:64-103]()

**Diagram: Build options mapped to sample targets**

```mermaid
flowchart LR
    BuildSamples["BUILD_SAMPLES"]
    SafeOnly["TRT_SAFETY_INFERENCE_ONLY"]
    SafeSamples["BUILD_SAFE_SAMPLES"]
    RegularTargets["sampleOnnxMNIST and other regular targets"]
    SafeTargets["sampleSafeMNIST"]
    PluginTarget["sampleSafePluginV3"]
    SafeExecTarget["trtSafeExec"]
    CMake["samples/CMakeLists.txt"]

    BuildSamples --> CMake
    SafeOnly --> CMake
    SafeSamples --> CMake
    CMake --> RegularTargets
    CMake --> SafeTargets
    CMake --> PluginTarget
    CMake --> SafeExecTarget
```

Sources: [CMakeLists.txt:48-60](), [samples/CMakeLists.txt:29-37](), [samples/CMakeLists.txt:64-73](), [samples/CMakeLists.txt:105-108]()

## Child pages

| Section | Topic | Overview |
|---|---|---|
| [Sample Infrastructure](#5.1) | Shared C++ support | Common utilities used across samples and `trtexec`, including logging, buffers, and helper libraries. [samples/common/CMakeLists.txt:18-34]()[samples/trtexec/trtexec.cpp:53-62]() |
| [trtexec and Build-Route Tuning](#5.2) | Engine build and execution | `trtexec` is a reusable implementation for engine-building and inference workflows, separated from `main()`. [samples/trtexec/trtexec.cpp:18-24]() |
| [C++ Samples Catalog](#5.3) | API examples | C++ examples range from ONNX MNIST to dynamic shapes, I/O formats, named dimensions, and platform-specific cuDLA. [samples/README.md:5-21]()[samples/CMakeLists.txt:64-103]() |
| [Safety Samples and Safe Runtime](#5.4) | Safety build path | Safety sample targets are selected by safety build settings; `trtSafeExec` is included in safety-inference-only mode. [CMakeLists.txt:48-60]()[samples/CMakeLists.txt:29-32]() |
| [Python Samples](#5.5) | Python-based examples | The sample catalog includes Python parser, network API, refit, and plugin examples. [samples/README.md:9-10]()[samples/README.md:22-30]() |
| [Python Bindings](#5.6) | Python API implementation and packaging | The top-level build provides a `BUILD_PYTHON` option for TensorRT Python bindings. [CMakeLists.txt:48-54]() |
| [Demo Applications](#5.7) | Model-oriented demos | This page covers the `demo/` applications as a separate category from the reusable samples; see the child page for the DeBERTa and EfficientDet walkthroughs. |

Sources: [samples/common/CMakeLists.txt:18-34](), [samples/trtexec/trtexec.cpp:18-24](), [samples/README.md:5-30](), [samples/CMakeLists.txt:29-32](), [samples/CMakeLists.txt:64-103](), [CMakeLists.txt:48-54]()

### 5.1 Sample Infrastructure

`samples/common` builds the `trt_samples_common` static library from shared headers and sources, including `buffers.h`, `common.h`, `logger.h`, `sampleUtils`, `ErrorRecorder.h`, and safety helpers. The sample build also includes `samples/trtexecCommon`, while `trtexec.cpp` consumes helpers for device selection, engines, inference, options, reporting, tuning, and utilities. For details, see [Sample Infrastructure](#5.1). [samples/common/CMakeLists.txt:18-34]()[samples/CMakeLists.txt:60-62]()[samples/trtexec/trtexec.cpp:53-62]()

Sources: [samples/common/CMakeLists.txt:18-34](), [samples/CMakeLists.txt:60-62](), [samples/trtexec/trtexec.cpp:53-62]()

### 5.2 trtexec and Build-Route Tuning

`trtexec` is both a command-line sample and a reusable implementation: its source describes separating the implementation from `main()` so custom command-line tools can build on its engine-building and inference workflow. The implementation uses shared sample modules such as `sampleEngines`, `sampleInference`, `sampleOptions`, and `sampleReporting`. For details, see [trtexec and Build-Route Tuning](#5.2). [samples/trtexec/trtexec.cpp:18-24]()[samples/trtexec/trtexec.cpp:53-62]()

Sources: [samples/trtexec/trtexec.cpp:18-24](), [samples/trtexec/trtexec.cpp:53-62]()

### 5.3 C++ Samples Catalog

The C++ catalog includes `sampleOnnxMNIST` as a “Hello World” ONNX example and API-focused examples such as `sampleDynamicReshape`, `sampleIOFormats`, `sampleNamedDimensions`, and `sampleProgressMonitor`. The CMake configuration conditionally includes `sampleDistCollective` and `sampleCudla`; cuDLA is limited to supported aarch64 configurations with the required target. For details, see [C++ Samples Catalog](#5.3). [samples/README.md:5-21]()[samples/CMakeLists.txt:64-103]()

Sources: [samples/README.md:5-21](), [samples/CMakeLists.txt:64-103]()

### 5.4 Safety Samples and Safe Runtime

Safety samples have their own build path. `TRT_SAFETY_INFERENCE_ONLY` enables `BUILD_SAFE_SAMPLES` when needed, and the sample CMake configuration selects `sampleSafeMNIST`, `sampleSafePluginV3`, and `trtSafeExec` in safety-inference-only mode. `trtSafeExec.cpp` includes the safe runtime, safe allocator, and safe error-recorder interfaces. For details, see [Safety Samples and Safe Runtime](#5.4). [CMakeLists.txt:48-60]()[samples/CMakeLists.txt:29-32]()[samples/trtSafeExec/trtSafeExec.cpp:18-23]()

Sources: [CMakeLists.txt:48-60](), [samples/CMakeLists.txt:29-32](), [samples/trtSafeExec/trtSafeExec.cpp:18-23]()

### 5.5 Python Samples

Python examples are cataloged alongside the C++ samples. The README identifies `network_api_pytorch_mnist` as a Python “Hello World” sample and lists parser, ONNX inference, engine refit, and Python plugin examples. The Python sample tree complements the C++ API examples with workflows built around Python interfaces. For details, see [Python Samples](#5.5). [samples/README.md:5-10]()[samples/README.md:22-30]()

Sources: [samples/README.md:5-10](), [samples/README.md:22-30]()

### 5.6 Python Bindings

Python bindings are a separate build concern from the Python sample catalog: the root CMake configuration exposes `BUILD_PYTHON`, disabled by default. The bindings child page covers the binding implementation, its build process, and packaging; this parent page does not duplicate those details. For details, see [Python Bindings](#5.6). [CMakeLists.txt:48-54]()

Sources: [CMakeLists.txt:48-54]()

### 5.7 Demo Applications

Demo applications are distinct from the sample targets registered in `samples/CMakeLists.txt`. The child page covers the `demo/DeBERTa` and `demo/EfficientDet` application material; consult it for their model-specific workflows. [samples/CMakeLists.txt:18-20]()

Sources: [samples/CMakeLists.txt:18-20]()

---

