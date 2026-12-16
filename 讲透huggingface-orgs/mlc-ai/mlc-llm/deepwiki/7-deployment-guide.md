<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 7 Deployment Guide · fetched 2026-11-18 -->

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [android/MLCChat/mlc-package-config.json](android/MLCChat/mlc-package-config.json)
- [android/mlc4j/CMakeLists.txt](android/mlc4j/CMakeLists.txt)
- [android/mlc4j/prepare_libs.py](android/mlc4j/prepare_libs.py)
- [android/mlc4j/src/cpp/tvm_runtime.h](android/mlc4j/src/cpp/tvm_runtime.h)
- [docs/community/faq.rst](docs/community/faq.rst)
- [docs/compilation/compile_models.rst](docs/compilation/compile_models.rst)
- [docs/compilation/convert_weights.rst](docs/compilation/convert_weights.rst)
- [docs/deploy/android.rst](docs/deploy/android.rst)
- [docs/deploy/cli.rst](docs/deploy/cli.rst)
- [docs/deploy/ios.rst](docs/deploy/ios.rst)
- [docs/deploy/mlc_chat_config.rst](docs/deploy/mlc_chat_config.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install/gpu.rst](docs/install/gpu.rst)
- [docs/install/mlc_llm.rst](docs/install/mlc_llm.rst)
- [docs/install/tvm.rst](docs/install/tvm.rst)
- [ios/MLCSwift/Package.swift](ios/MLCSwift/Package.swift)
- [ios/MLCSwift/Sources/ObjC/LLMEngine.mm](ios/MLCSwift/Sources/ObjC/LLMEngine.mm)
- [python/mlc_llm/base.py](python/mlc_llm/base.py)
- [python/mlc_llm/cli/package.py](python/mlc_llm/cli/package.py)
- [web/Makefile](web/Makefile)
- [web/emcc/mlc_wasm_runtime.cc](web/emcc/mlc_wasm_runtime.cc)

</details>



This page is the high-level entry point for deploying MLC LLM across its supported runtime targets. It summarizes the deployment modes, the shared artifact model required by all targets, and points to the platform-specific sub-pages.

MLC LLM serves as a machine learning compiler and high-performance deployment engine, enabling native execution of AI models on a variety of hardware [docs/index.rst:9-11]().

---

## Supported Deployment Targets

MLC LLM runs the same compiled model artifacts on a wide range of hardware and environments. The target determines which GPU backend and binary format are used.

| Target | OS | Backend | Output Format |
|---|---|---|---|
| `cuda` | Linux, Windows | NVIDIA CUDA | `.so` |
| `rocm` | Linux, Windows | AMD ROCm | `.so` |
| `vulkan` | Linux, Windows | Vulkan | `.so` / `.dll` |
| `metal` | macOS | Metal | `.so` / `.dylib` |
| `iphone` | iOS / iPadOS | Metal (Apple A-series) | `.tar` / `.a` (static lib) |
| `android` | Android | OpenCL / Vulkan | `.so` / `.a` (static lib) |
| `webgpu` | Browser | WebGPU + WASM | `.wasm` |

Sources: [docs/install/tvm.rst:141-158](), [docs/compilation/compile_models.rst:111-180]()

---

## Required Artifacts

Every deployment target consumes three artifact types produced by the [Compilation System](#4).

**Deployment artifact structure (example: `dist/` directory)**

```
dist/
├── libs/
│   └── RedPajama-INCITE-Chat-3B-v1-q4f16_1-cuda.so   # Model library (kernels)
└── RedPajama-INCITE-Chat-3B-v1-q4f16_1-MLC/
    ├── mlc-chat-config.json                            # Chat/Generation config
    ├── tensor-cache.json                               # Weight shard index
    ├── params_shard_0.bin                              # Quantized weights
    ├── params_shard_1.bin
    ├── tokenizer.json                                  # HuggingFace/SentencePiece
    └── tokenizer_config.json
```

| Artifact | Produced by | Description |
|---|---|---|
| Model library (`.so`/`.a`/`.wasm`) | `mlc_llm compile` | Compiled inference logic and kernels for a specific platform [docs/compilation/compile_models.rst:9-14](). |
| `mlc-chat-config.json` | `mlc_llm gen_config` | Metadata (context window, prefill chunk size) and conversation templates [docs/compilation/compile_models.rst:95-102](). |
| Weight shards (`params_shard_*.bin`) | `mlc_llm convert_weight` | Quantized model weights in MLC-compatible format [docs/compilation/convert_weights.rst:6-9](). |

Sources: [docs/compilation/compile_models.rst:6-14](), [docs/compilation/convert_weights.rst:112-124]()

---

## Deployment Modes Overview

The diagram below maps each deployment mode to its entry point and the underlying engine component it uses.

**Deployment modes and their code-level entry points**

```mermaid
flowchart TD
    [Artifacts] --> ["mlc_llm chat"]
    [Artifacts] --> ["mlc_llm serve"]
    [Artifacts] --> ["mlc_llm package"]

    ["mlc_llm chat"] --> [SyncMLCEngine]
    ["mlc_llm serve"] --> [AsyncMLCEngine]
    ["mlc_llm package"] --> [MobileBuild]

    [SyncMLCEngine] --> [JSONFFIEngine]
    [AsyncMLCEngine] --> [ThreadedEngine]
    
    subgraph "Native Runtimes"
    [JSONFFIEngine] --> [C++_Engine]
    [ThreadedEngine] --> [C++_Engine]
    [MobileBuild] --> [libmlc_llm.a]
    [libmlc_llm.a] --> [JSONFFIEngine]
    end
```

Sources: [docs/deploy/cli.rst:1-23](), [docs/deploy/ios.rst:71-95](), [docs/deploy/android.rst:138-165]()

---

## Compilation-to-Deployment Pipeline

The following diagram shows how platform-specific compilation feeds into each deployment channel.

**From source model to runtime: tools and targets**

```mermaid
flowchart LR
    [HF_Weights] -->|"mlc_llm convert_weight"| [MLC_Weights]
    [HF_Weights] -->|"mlc_llm gen_config"| [Chat_Config]

    [Chat_Config] -->|"mlc_llm compile"| [Model_Lib]
    
    subgraph "Target Packaging"
    [Model_Lib] -->|"Desktop"| [Shared_Object_so]
    [Model_Lib] -->|"mlc_llm package"| [Static_Archive_a]
    [Model_Lib] -->|"Web"| [Wasm_Module]
    end

    [MLC_Weights] --> [Runtime_Deployment]
    [Shared_Object_so] --> [Runtime_Deployment]
    [Static_Archive_a] --> [Runtime_Deployment]
    [Wasm_Module] --> [Runtime_Deployment]
```

> **Note:** For Python API usage, if `model_lib` is not specified, the system triggers JIT compilation via `jit.py` [docs/compilation/compile_models.rst:20-21]().

Sources: [docs/compilation/compile_models.rst:88-121](), [docs/deploy/ios.rst:54-81](), [docs/deploy/android.rst:121-149]()

---

## Sub-page Index

| Sub-page | Scope |
|---|---|
| [Command-Line Tools](#7.1) | Full reference for `convert_weight`, `gen_config`, `compile`, `chat`, `serve`, and `package` [docs/compilation/compile_models.rst:54-57](). |
| [Server Deployment](#7.2) | REST API setup via `mlc_llm serve`, speculative decoding, and OpenAI-compatible client integration [docs/index.rst:38](). |
| [Mobile Deployment](#7.3) | Android (NDK, `mlc4j`) and iOS (`MLCSwift`, `prepare_libs.sh`) build workflows [docs/deploy/ios.rst:1-12](), [docs/deploy/android.rst:1-24](). |
| [Web Deployment](#7.4) | WebGPU/WASM compilation using `emcc` and WebLLM integration [docs/index.rst:37](). |

---

## Platform-Specific Notes

### Desktop / Server (Linux, macOS, Windows)
- **Interactive Chat**: Use `mlc_llm chat` for terminal sessions [docs/deploy/cli.rst:29-35]().
- **REST API**: Use `mlc_llm serve` for OpenAI-compatible endpoints.
- **Multi-GPU**: Enable tensor parallelism via `--overrides "tensor_parallel_shards=N"` [docs/deploy/cli.rst:58-62]().

### iOS and Android
- **Packaging**: Use `mlc_llm package` to bundle models and runtimes into static libraries (`.a`) [docs/deploy/ios.rst:73-79](), [docs/deploy/android.rst:140-146]().
- **Config**: Mobile apps use `mlc-package-config.json` to define the `model_list` and VRAM estimations [docs/deploy/ios.rst:57-64](), [android/MLCChat/mlc-package-config.json:1-51]().
- **Integration**: iOS uses `MLCSwift` and `LLMEngine.mm` [ios/MLCSwift/Sources/ObjC/LLMEngine.mm:1-10](); Android uses `mlc4j` with JNI bindings [android/mlc4j/CMakeLists.txt:49-51]().

### Web Browser
- **WASM**: Models are compiled to WASM modules using `emcc` [web/Makefile:1-10]().
- **Runtime**: Consumed by the `WebLLM` package via WebGPU [docs/index.rst:37]().

Sources: [docs/deploy/cli.rst:58-62](), [docs/deploy/ios.rst:73-79](), [docs/deploy/android.rst:140-146](), [android/MLCChat/mlc-package-config.json:1-51]()

---

