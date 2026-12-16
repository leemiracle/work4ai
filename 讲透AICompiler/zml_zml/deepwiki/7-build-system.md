<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 7 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.vscode/settings.json](.vscode/settings.json)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)

</details>



ZML uses Bazel as its unified build system to orchestrate the compilation of a multi-language codebase (Zig, C++, Python), handle complex external dependencies, manage platform-specific runtime packages, and enable cross-platform deployment. This page serves as a high-level guide to how ZML's build system is structured and functions, linking to focused child pages for detailed topics such as Bazel configuration, runtime packages, cross-compilation, and CI tooling.

---

## Overview

The build system coordinates the transformation from source code and dependencies into deployable ZML binaries and libraries capable of running on a variety of hardware backends (CPU, CUDA, ROCm, TPU, Neuron, OneAPI) across multiple platforms (Linux x86_64/ARM64, macOS x86_64/ARM64). It uses Bazel’s module system for reproducible, version-pinned dependency management and leverages Bazel extensions for enhanced support for Zig compilation, Python integration, and more.

```mermaid
flowchart TB
    subgraph "Configuration Layer"
        MODULE["MODULE.bazel<br/>Module & dependencies"]
        BAZELRC[".bazelrc<br/>Build configurations"]
        LOCK["MODULE.bazel.lock<br/>Version pins"]
    end
    
    subgraph "Toolchain Layer"
        ZIG_RULES["@rules_zig<br/>Zig compile/test rules"]
        CC_RULES["@rules_cc<br/>C++ compile/link rules"]
        PY_RULES["@rules_python<br/>pip & python tooling"]
        LLVM_TOOL["@llvm<br/>Bootstrapped LLVM toolchain"]
    end
    
    subgraph "Source Compilation"
        ZML_LIB["//zml:zml<br/>Zig core libraries"]
        PJRT_LIB["//pjrt:pjrt<br/>PJRT runtime libraries"]
        STDX_LIB["//stdx:stdx<br/>Zig standard extensions"]
    end
    
    subgraph "Runtime Extensions"
        CPU_EXT["cpu_pjrt_plugin<br/>CPU PJRT plugins"]
        CUDA_EXT["cuda_packages<br/>NVIDIA redistributables"]
        ROCM_EXT["rocm_packages<br/>AMD runtime libs"]
        NEURON_EXT["pip_neuron<br/>AWS Neuron deps"]
    end
    
    subgraph "Application Targets"
        MNIST["//examples/mnist<br/>zig_binary example"]
        LLM["//examples/llm<br/>zig_binary example"]
        SMI["//bin/zml-smi<br/>system management tool"]
    end
    
    MODULE --> ZIG_RULES
    MODULE --> CC_RULES
    MODULE --> PY_RULES
    MODULE --> LLVM_TOOL
    
    BAZELRC --> ZIG_RULES
    BAZELRC --> CC_RULES
    
    ZIG_RULES --> ZML_LIB
    ZIG_RULES --> PJRT_LIB
    ZIG_RULES --> STDX_LIB
    
    ZML_LIB --> MNIST
    ZML_LIB --> LLM
    STDX_LIB --> SMI
    
    CPU_EXT --> PJRT_LIB
    CUDA_EXT --> PJRT_LIB
    ROCM_EXT --> PJRT_LIB
    NEURON_EXT --> PJRT_LIB
```
*Diagram: ZML Build System Component Architecture*

Sources: [MODULE.bazel:1-120](), [.bazelrc:1-146](), [BUILD.bazel:27-39](), [platforms/BUILD.bazel:4-20]()

---

## Module System and Dependency Management

ZML’s dependencies and tooling are centrally declared in the `MODULE.bazel` file to ensure strict version control and reproducible builds.

### Key Features of `MODULE.bazel`

- Declares `module(name = "zml")` and enumerates external dependencies via `bazel_dep()`.
- Applies selective patches to upstream dependencies for bugfixes or feature backports.
- Integrates core rulesets such as `rules_zig` (Zig build rules), `rules_python` (Python packaging), and `rules_cc` (C++ compilation).
- Configures LLVM as a bootstrapped toolchain to enable MLIR support and advanced compilation flows.
- Registers all toolchains and execution platforms, often limiting Zig toolchains to local execution for performance reasons.
- Sets up Python pip extensions for managing runtime Python dependencies (e.g. AWS Neuron, HuggingFace hub).

```mermaid
flowchart TD
    subgraph "MODULE.bazel"
        MODULE_DEF["module(name='zml')"]
        BAZEL_DEPS["bazel_dep() declarations"]
        SINGLE_OVERRIDES["single_version_override() patches"]
        EXTENSIONS["use_extension() usage"]
        TOOLCHAIN_REG["register_toolchains()"]
        USE_REPO["use_repo()"]
    end
    
    MODULE_DEF --> BAZEL_DEPS
    BAZEL_DEPS --> SINGLE_OVERRIDES
    BAZEL_DEPS --> EXTENSIONS
    EXTENSIONS --> USE_REPO
    EXTENSIONS --> TOOLCHAIN_REG
    
    subgraph "Key Bazel Dependencies"
        PROTO["protobuf v35.0"]
        RULES_ZIG["rules_zig v0.15.1"]
        RULES_PY["rules_python v1.9.0"]
        RULES_CC["rules_cc v0.2.19"]
        ABSEIL["abseil-cpp v20260526.0"]
        LLVM["llvm v0.8.9"]
        GRPC["grpc v1.80.0"]
    end
    
    BAZEL_DEPS --> PROTO
    BAZEL_DEPS --> RULES_ZIG
    BAZEL_DEPS --> RULES_PY
    BAZEL_DEPS --> RULES_CC
    BAZEL_DEPS --> ABSEIL
    BAZEL_DEPS --> LLVM
    BAZEL_DEPS --> GRPC
```
*Diagram: Dependency Declaration and Module Setup*

This modular approach allows layered build extensions, reproducible third-party source versions, and integrated multi-language toolchains.

For complete details, see the child page [Bazel Configuration](#7.1).

Sources: [MODULE.bazel:1-75](), [MODULE.bazel.lock:1-58]()

---

## Compilation and Toolchain Integration

The build compiles Zig, C++, and Python code through specially registered toolchains and language rules within Bazel:

- **Zig Compilation**: Uses `rules_zig` with a pinned version 0.16.0, configured for local execution only to avoid remote build overhead.
- **C++ Compilation**: Via `rules_cc` with C++17 support enabled and LLVM as the default compiler.
- **Python Management**: `rules_python` manages pip dependencies for runtime packages and model tools.
- **LLVM Bootstrapping**: Integral to supporting MLIR and PJRT layers, registered as a bootstrapped toolchain.

Key compilation flags and toolchain features are included in `.bazelrc` to enforce consistent build modes and local execution constraints.

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        SOURCE_ZIG["Zig sources (//zml:zml)"]
        SOURCE_CC["C++ sources (profiling, PJRT)"]
        COMPILE_ZIG["Zig build via rules_zig"]
        COMPILE_CC["C++ build via rules_cc"]
        LINKING["Link via C linker (use_cc_common_link)"]
        FINAL_BIN["Executable / Shared Libraries"]
    end
    
    SOURCE_ZIG --> COMPILE_ZIG
    SOURCE_CC --> COMPILE_CC
    
    COMPILE_ZIG --> LINKING
    COMPILE_CC --> LINKING
    
    LINKING --> FINAL_BIN
```
*Diagram: Multi-stage Cross-language Compilation and Linking*

Recommended `.bazelrc` profiles include:

| Config      | Description                                  |
|-------------|----------------------------------------------|
| default     | Debug builds for development iterations     |
| debug       | Optimized backend, debug Zig frontend (safe)|
| release     | Full optimization and stripping for release |
| native      | Architecture-optimized native CPU builds     |
| remote      | Remote execution and caching enabled         |

For full `.bazelrc` options and tuning, see [Bazel Configuration](#7.1).

Sources: [.bazelrc:1-146](), [MODULE.bazel:90-135]()

---

## Runtime Packages and Hardware Backend Support

To support multiple hardware accelerators, ZML's build system manages binaries and dependencies through Bazel runtime packages and sandboxing:

| Hardware Backend | Package Mechanism                     | Key Components                         |
|------------------|-------------------------------------|--------------------------------------|
| CPU              | `cpu_pjrt_plugin` extension          | Prebuilt CPU PJRT shared libraries    |
| CUDA (NVIDIA)    | `cuda_packages` extension             | NVML, NVTX, cuDNN, NCCL, PJRT plugins |
| ROCm (AMD)       | `rocm_packages` extension             | AMD GPU drivers, rocBLAS, hipBLASLt   |
| Neuron (AWS)     | `pip_neuron` Python pip packages      | AWS Neuron runtime Python dependencies|

Bazel sandbox environments are constructed per runtime to isolate dependencies and enable clean runtime loading.

Deployment of these packages varies by platform and can handle deb packages, tarballs, or Python wheels.

For comprehensive details, see the child page [Runtime Packages](#7.2).

Sources: [MODULE.bazel:180-196](), [platforms/BUILD.bazel:4-20]()

---

## Cross-Compilation and Deployment

ZML's build system supports cross-platform compilation and deployment workflows using Bazel’s platform flags and packaging rules:

- Supports building for Linux/macOS, x86_64 and ARM64 architectures.
- Cross-compile flags --platforms and --cpu allow selecting target.
- Creates TAR or OCI (Docker) archives bundling models, runtimes, and dependencies.
- Facilitates containerization of inference deployments.
- Supports artifact transfer and remote server deployment automation.

Details on how to invoke these builds, manage target platforms, and deploy ZML models and applications are provided in the child page [Cross-Compilation and Deployment](#7.3).

Sources: [.bazelrc:117-134](), [MODULE.bazel:120-140]()

---

## Continuous Integration and Development Tooling

Integrated into the build system are development and CI tools for code quality, profiling, and debugging:

- **GitHub Actions CI**: Configured for multi-platform runs with build and test steps.
- **Zig Language Server (ZLS)**: Integrated with auto-generated targets providing IDE features for Zig code.
- **Profiling Tools**: Includes trace converters (`xspace_to_perfetto`), and native profilers (`nsys` for CUDA, `rocprofv3` for ROCm).
- **Buildifier**: Automatic Bazel file formatting configured in `.vscode/settings.json`.
- **Debug Helpers**: Integrated tracing and logging facilities across builds.

Explore the development workflow and tooling details at [CI and Development Tools](#7.4).

Sources: [BUILD.bazel:27-39](), [.bazelrc:137-146](), [.vscode/settings.json:1-32]()

---

# Summary

ZML’s Bazel-based build system forms a robust backbone enabling:

- Multi-language (Zig, C++, Python) compilation with tightly controlled versions.
- Platform and hardware abstraction through conditional runtime packaging.
- Flexible cross-compilation and deployment strategies.
- Rich developer tooling through integrated CI and profiling support.

For in-depth instructions, configuration files breakdown, and operational details, consult the linked child pages:

- [Bazel Configuration](#7.1)
- [Runtime Packages](#7.2)
- [Cross-Compilation and Deployment](#7.3)
- [CI and Development Tools](#7.4)

---

*Sources:*  
[MODULE.bazel:1-120](), [MODULE.bazel.lock:1-58](), [.bazelrc:1-146](), [BUILD.bazel:27-39](), [platforms/BUILD.bazel:4-20](), [.vscode/settings.json:1-32]()

---

