<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 3 Core API · fetched 2026-11-17 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeBase.h](include/NvInferRuntimeBase.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)
- [include/NvInferVersion.h](include/NvInferVersion.h)

</details>



## Purpose and scope

This page orients readers to TensorRT’s public C++ API headers under `include/`: the `nvinfer1` namespace, API version macros, the public-API-over-implementation pattern, and the distinction between build-time and runtime entry points. The detailed network, builder, and inference APIs are covered in the child pages below. [include/NvInfer.h:18-48]()

- For network construction types, see [Network Definition](#3.1).
- For building and optimization, see [Builder and Optimization](#3.2).
- For engine runtime and inference, see [Runtime and Inference](#3.3).

Sources: [include/NvInfer.h:18-48]()

## Public header map

`NvInfer.h` is the top-level API header for TensorRT; it includes `NvInferRuntime.h` and `NvInferLegacyDims.h`. `NvInferRuntime.h` is the top-level header for the extended runtime API and includes the implementation bridge and shared runtime API headers. The resulting relationship is that the build-time-facing header also exposes runtime declarations, while runtime-only consumers can include the runtime entry point directly. [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:18-32]()

**Diagram: From API entry points to header entities**

```mermaid
flowchart LR
  Application["Application API use"] --> NvInfer["NvInfer.h"]
  Application --> RuntimeUse["Runtime-only API use"]
  RuntimeUse --> NvInferRuntime["NvInferRuntime.h"]
  NvInfer --> NvInferRuntime
  NvInfer --> LegacyDims["NvInferLegacyDims.h"]
  NvInferRuntime --> NvInferImpl["NvInferImpl.h"]
  NvInferRuntime --> RuntimeCommon["NvInferRuntimeCommon.h"]
  NvInferRuntime --> PluginBase["NvInferPluginBase.h"]
```

Sources: [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:18-32]()

| Header | Role |
|---|---|
| `NvInfer.h` | Top-level TensorRT API header; includes the runtime header and legacy dimensions header. [include/NvInfer.h:18-22]() |
| `NvInferRuntime.h` | Top-level header for the extended runtime API. [include/NvInferRuntime.h:21-32]() |
| `NvInferVersion.h` | Defines TensorRT version macros, including major, minor, patch, build, and release type. [include/NvInferVersion.h:18-43]() |
| `NvInferImpl.h` | Declares implementation-side interfaces used behind the public API classes. [include/NvInferImpl.h:225-240]() |

Sources: [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-32](), [include/NvInferVersion.h:18-43](), [include/NvInferImpl.h:225-240]()

## `nvinfer1` namespace

The public TensorRT API uses the `nvinfer1` namespace, described in `NvInfer.h` as the TensorRT API version 1 namespace. The header defines public API entities such as `LayerType`; `NvInferRuntime.h` declares runtime-related interfaces in the same namespace. [include/NvInfer.h:42-48](), [include/NvInfer.h:50-57](), [include/NvInferRuntime.h:33-39]()

**Diagram: API concepts mapped to code entities**

```mermaid
flowchart LR
  NetworkDefinition["Network definition"] --> Namespace["nvinfer1"]
  Namespace --> ITensor["ITensor"]
  Namespace --> ILayer["ILayer"]
  Namespace --> INetworkDefinition["INetworkDefinition"]
  Namespace --> LayerType["LayerType"]
  RuntimeInference["Runtime inference"] --> Namespace
  Namespace --> IRuntime["IRuntime"]
  Namespace --> ICudaEngine["ICudaEngine"]
  Namespace --> IExecutionContext["IExecutionContext"]
```

Sources: [include/NvInfer.h:42-57](), [include/NvInferImpl.h:56-105](), [include/NvInferImpl.h:129-150]()

The implementation header also uses versioned sub-namespaces for selected interfaces: for example, `IStreamReader` is declared under `nvinfer1::v_1_0` and exposed through an outer `nvinfer1` alias. This is part of the header’s interface organization; applications should use the public API types rather than treat implementation-side declarations as a separate application API. [include/NvInferImpl.h:116-127]()

Sources: [include/NvInferImpl.h:116-127]()

## Version macros

`NvInferVersion.h` defines the enterprise version components and maps them to the public `NV_TENSORRT_MAJOR`, `NV_TENSORRT_MINOR`, `NV_TENSORRT_PATCH`, and `NV_TENSORRT_BUILD` macros. It also defines release-type constants and `NV_TENSORRT_RELEASE_TYPE`. [include/NvInferVersion.h:18-43]()

For this source snapshot, those macros identify version 11.4.0, build 106, with the release type set to general availability. [include/NvInferVersion.h:26-43]()

Sources: [include/NvInferVersion.h:18-43]()

## Build-time and runtime API entry points

The headers provide distinct entry points for code that builds networks and code that consumes engines at runtime. `NvInfer.h` includes `NvInferRuntime.h`, while `NvInferRuntime.h` is itself identified as the top-level header for the extended runtime library. The runtime header forward-declares `IExecutionContext`, `ICudaEngine`, and other runtime-facing interfaces. [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-39]()

**Diagram: TensorRT API phases and named interfaces**

```mermaid
flowchart LR
  Build["Build and network definition"] --> NvInfer["NvInfer.h"]
  NvInfer --> IBuilder["IBuilder"]
  NvInfer --> IBuilderConfig["IBuilderConfig"]
  NvInfer --> INetworkDefinition["INetworkDefinition"]
  NvInfer --> ITensor["ITensor"]
  Build --> EngineArtifact["Serialized engine"]
  EngineArtifact --> Runtime["Runtime inference"] --> NvInferRuntime["NvInferRuntime.h"]
  NvInferRuntime --> IRuntime["IRuntime"]
  IRuntime --> ICudaEngine["ICudaEngine"]
  ICudaEngine --> IExecutionContext["IExecutionContext"]
```

Sources: [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-39](), [include/NvInferImpl.h:56-105](), [include/NvInferImpl.h:129-150]()

This separation supports choosing the runtime entry point when an application needs runtime APIs without using the network-building entry point. For details on building networks and configuring optimization, see [Builder and Optimization](#3.2); for engine loading and inference, see [Runtime and Inference](#3.3). [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-32]()

Sources: [include/NvInfer.h:18-22](), [include/NvInferRuntime.h:21-32]()

## Public API over implementation

`NvInferImpl.h` describes its `apiv` declarations as methods that cross the shared-library boundary and explicitly says they must not be called directly by applications; they are called through the API classes. It declares implementation-side types such as `VRoot` and `VHostMemory`, while public headers declare the corresponding API interfaces. [include/NvInferImpl.h:225-246]()

**Diagram: Public interfaces over implementation-side entities**

```mermaid
flowchart LR
  App["Application"] --> PublicAPI["Public TensorRT API"]
  PublicAPI --> IHostMemory["IHostMemory"]
  PublicAPI --> IRuntime["IRuntime"]
  PublicAPI --> ICudaEngine["ICudaEngine"]
  PublicAPI --> IExecutionContext["IExecutionContext"]
  IHostMemory --> ImplBoundary["nvinfer1::apiv"]
  IRuntime --> ImplBoundary
  ICudaEngine --> ImplBoundary
  IExecutionContext --> ImplBoundary
  ImplBoundary --> VRoot["VRoot"]
  ImplBoundary --> VHostMemory["VHostMemory"]
```

Sources: [include/NvInferImpl.h:225-246](), [include/NvInferRuntime.h:42-59](), [include/NvInferRuntime.h:149-169]()

`NvInferRuntime.h` includes `NvInferImpl.h` as part of the runtime header surface, but application-facing use is through the public API classes. The implementation bridge is an architectural boundary, not an alternate API entry point. [include/NvInferRuntime.h:21-32](), [include/NvInferImpl.h:225-230]()

Sources: [include/NvInferRuntime.h:21-32](), [include/NvInferImpl.h:225-230]()

## Child pages

- [Network Definition](#3.1) — `ITensor`, `ILayer`, `INetworkDefinition`, tensor and dimension types, and dynamic dimensions.
- [Builder and Optimization](#3.2) — `IBuilder`, `IBuilderConfig`, optimization profiles, precision configuration, and ONNX parser interfaces.
- [Runtime and Inference](#3.3) — `IRuntime`, `ICudaEngine`, `IExecutionContext`, engine serialization, and inference execution.

Sources: [include/NvInfer.h:172-176](), [include/NvInferImpl.h:56-105](), [include/NvInferImpl.h:129-150]()

---

