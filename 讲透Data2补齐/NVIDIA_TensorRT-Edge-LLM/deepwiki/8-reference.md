<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · page 8 Reference · fetched 2026-11-22 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This page provides reference materials for the TensorRT-Edge-LLM project, including third-party library dependencies, version history, legal information, and community resources. For architectural documentation and implementation details, see [Architecture](#4). For development workflows and contribution guidelines, see [Development Guide](#6).

---

## Third-Party Dependencies

TensorRT-Edge-LLM integrates several external libraries to provide its functionality. For details, see [Third-Party Libraries](#8.1).

### Core Runtime Dependencies

The following diagram shows the primary external libraries used by the C++ runtime and their integration points:

```mermaid
graph TB
    subgraph "NVIDIA_Dependencies"
        CUDA["cuda_runtime<br/>cudart"]
        TRT["TensorRT<br/>nvinfer_+_nvonnxparser"]
        CUTLASS["nvidia-cutlass-dsl<br/>v4.5.1"]
    end
    
    subgraph "Image_Processing"
        STB_IMAGE["stb_image.h<br/>Image_Loading"]
        STB_RESIZE["stb_image_resize2.h<br/>Image_Resizing"]
    end
    
    subgraph "Configuration_&_Testing"
        JSON["nlohmann/json<br/>JSON_Parser"]
        GTEST["googletest<br/>Unit_Testing_Framework"]
    end
    
    subgraph "C++_Libraries"
        KERNELS["edgellmKernels"]
        CORE["edgellmCore"]
        BUILDER["edgellmBuilder"]
        PLUGIN["NvInfer_edgellm_plugin"]
    end
    
    subgraph "Applications"
        BUILD["llm_build"]
        INFER["llm_inference"]
        TESTS["Unit_Tests"]
    end
    
    CUDA --> KERNELS
    CUDA --> CORE
    TRT --> BUILDER
    TRT --> PLUGIN
    CUTLASS --> KERNELS
    
    STB_IMAGE --> CORE
    STB_RESIZE --> CORE
    JSON --> CORE
    JSON --> BUILDER
    GTEST --> TESTS
    
    KERNELS --> CORE
    KERNELS --> PLUGIN
    CORE --> INFER
    BUILDER --> BUILD
    PLUGIN --> INFER
    TESTS --> CORE
```

**Sources:** [CHANGELOG.md:47-55]()

### CUDA and TensorRT
The foundation of the inference runtime relies on NVIDIA's compute and inference frameworks. The project supports CUDA and TensorRT Plugin V3 for advanced deployment readiness [CHANGELOG.md:47-55](). The `edgellmKernels` library utilizes the `nvidia-cutlass-dsl` for high-performance kernel generation [CHANGELOG.md:53]().

### Image and JSON Libraries
- **stb_image.h / stb_image_resize2.h**: Used for image loading and high-performance resizing in multimodal pipelines. For details, see [stb_image Library](#8.1.1) and [stb_image_resize2 Library](#8.1.2).
- **nlohmann/json**: Modern C++ JSON parser used across `llm_inference` inputs/outputs and configuration files [CHANGELOG.md:1-99]().

**Sources:** [CHANGELOG.md:1-99]()

---

## Version History

The project follows semantic versioning, with major updates introducing new speculative decoding workflows, ONNX-less engine building, and platform expansions. For a full list of changes, see [Version History](#8.2).

### Version Timeline

```mermaid
graph TD
    V090["v0.9.0<br/>Gemma4_E2B/E4B<br/>DFlash_Support"]
    V091["v0.9.1<br/>Paged_KV-Cache<br/>Gemma4_12B/26B/31B"]
    V100["v0.10.0<br/>ONNX-less_Workflow<br/>Qwen3.8_&_Nemotron-3.5"]
    V110["v0.11.0<br/>Native_Jinja_Templates<br/>Muse-Glimmer_&_pi0.5"]
    V111["v0.11.1<br/>Nemotron-3.5-Bolt<br/>trtedge_CLI_&_Windows_Support"]
    
    V090 --> V091
    V091 --> V100
    V100 --> V110
    V110 --> V111
```

**Sources:** [CHANGELOG.md:3-99]()

### Recent Milestones
- **v0.11.1**: Added the unified `trtedge` CLI, Windows x64 source-build support with TensorRT RTX, Nemotron 3.5 Bolt E4B support, and Gemma 4 12B DFlash draft exports [CHANGELOG.md:3-28]().
- **v0.11.0**: Introduced native C++ rendering of provider-owned Jinja templates, Muse-Glimmer FP16 vision-language inference, experimental pi0.5 FP16 policy inference, and XGrammar guided decoding [CHANGELOG.md:29-62]().
- **v0.10.0**: Added an experimental ONNX-less workflow for direct engine building, support for Qwen3.8-27B and Nemotron-3.5, and paged KV-cache reuse for multi-turn requests [CHANGELOG.md:89-99]().

**Sources:** [CHANGELOG.md:3-99]()

---

## Legal and Licensing

TensorRT-Edge-LLM is distributed under open-source licensing terms. For details on copyright notices and the Apache 2.0 license terms, see [Legal and Licensing](#8.3).

**Sources:** [CHANGELOG.md:1-99]()

---

## Security Policy

NVIDIA maintains formal reporting channels for security vulnerabilities. Potential vulnerabilities should be reported through official channels rather than public issue trackers. For details, see [Security Policy](#8.4).

**Sources:** [CHANGELOG.md:1-99]()

---

## Community Guidelines

Participation in the project is governed by standards for respectful and constructive collaboration. For details, see [Community Guidelines](#8.5).

**Sources:** [CHANGELOG.md:1-99]().

---

## Ignored Files and Artifacts

The project maintains configuration files like `.gitignore`, `.dockerignore`, and `.gitattributes` to manage build artifacts, temporary caches, and compiled binaries. For details, see [Ignored Files and Artifacts](#8.6).

**Common Artifacts:**
- `build/`: CMake build directory.
- `*.engine`: Serialized TensorRT engines [CHANGELOG.md:1-99]().
- `__pycache__/`: Python bytecode and packaging caches.

**Sources:** [CHANGELOG.md:1-99]()

---

