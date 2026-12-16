<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · page 4 Build System and Dependency Management · fetched 2026-11-17 -->

# Build System and Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [BUILD.bazel](BUILD.bazel)
- [MODULE.bazel](MODULE.bazel)
- [Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h](Mojo/include/Mojo/ToolCommon/PassManagerConfigOptions.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/LLVMIRDowngradePass.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/PointerRewriter.h)
- [Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h](Mojo/lib/Compiler/ObjectCompiler/LLVM/Transforms/SetFunctionAttributes.h)
- [Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp](Mojo/lib/Compiler/ObjectCompiler/MCLinker.cpp)
- [Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp](Mojo/lib/Compiler/ObjectCompiler/ObjectCompiler.cpp)
- [Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp](Mojo/lib/ToolCommon/PassManagerConfigOptions.cpp)
- [Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp](Mojo/tools/kgen-llvm-opt/kgen-llvm-opt.cpp)
- [Support/include/Support/Profiling/PluginABI.h](Support/include/Support/Profiling/PluginABI.h)
- [Support/include/Support/Profiling/Ranges.h](Support/include/Support/Profiling/Ranges.h)
- [Support/include/Support/TypeID.h](Support/include/Support/TypeID.h)
- [Support/lib/ProfilerHostGlue.cpp](Support/lib/ProfilerHostGlue.cpp)
- [Support/lib/Profiling/Ranges.cpp](Support/lib/Profiling/Ranges.cpp)
- [Support/lib/Profiling/TimeProfiler.cpp](Support/lib/Profiling/TimeProfiler.cpp)
- [Support/lib/TypeID.cpp](Support/lib/TypeID.cpp)
- [bazel/api.bzl](bazel/api.bzl)
- [bazel/common.MODULE.bazel](bazel/common.MODULE.bazel)
- [bazel/config.bzl](bazel/config.bzl)
- [bazel/internal/BUILD.bazel](bazel/internal/BUILD.bazel)
- [bazel/internal/cc-toolchain/args/modular/BUILD.bazel](bazel/internal/cc-toolchain/args/modular/BUILD.bazel)
- [bazel/internal/cc_transition.bzl](bazel/internal/cc_transition.bzl)
- [bazel/internal/modular_versioned_expand_template.bzl](bazel/internal/modular_versioned_expand_template.bzl)
- [bazel/internal/use_aiperf_transition.bzl](bazel/internal/use_aiperf_transition.bzl)
- [bazel/public-patches/dynolog.BUILD](bazel/public-patches/dynolog.BUILD)
- [bazel/public-patches/jemalloc-no-debug.patch](bazel/public-patches/jemalloc-no-debug.patch)
- [bazel/public-patches/jemalloc-no-private-namespace.patch](bazel/public-patches/jemalloc-no-private-namespace.patch)
- [bazel/public-patches/libkineto.BUILD](bazel/public-patches/libkineto.BUILD)
- [bazel/public-patches/libkineto.bzl](bazel/public-patches/libkineto.bzl)
- [bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch](bazel/public-patches/llvm-hexagon-qfp-pair-refill.patch)
- [bazel/public-patches/llvm.MODULE.bazel](bazel/public-patches/llvm.MODULE.bazel)
- [rust_kv/Cargo.lock](rust_kv/Cargo.lock)
- [rust_kv/kv-tier-connector/BUILD.bazel](rust_kv/kv-tier-connector/BUILD.bazel)
- [rust_kv/kv-tier-connector/Cargo.toml](rust_kv/kv-tier-connector/Cargo.toml)
- [rust_kv/kv-tier-connector/src/connector.rs](rust_kv/kv-tier-connector/src/connector.rs)
- [rust_kv/kv-tier-connector/src/disk_tier.rs](rust_kv/kv-tier-connector/src/disk_tier.rs)

</details>



## Purpose and Scope

This page documents the build system architecture and dependency management infrastructure for the Modular repository. It provides a high-level overview of how Bazel, `uv`, and `pycross` work together to provide a hermetic, multi-platform build environment for Mojo and MAX.

- **Bazel build system**: Module configuration via `MODULE.bazel` [MODULE.bazel:1-6], root and internal configurations [BUILD.bazel:1-10], toolchains, and build orchestration wrappers [bazel/internal/BUILD.bazel:194-211].
- **Python dependency resolution**: `uv`-based resolution with multi-platform support, managed via Bazel rules [bazel/internal/BUILD.bazel:59-65].
- **Mojo toolchain**: Compiler distribution and platform-specific packaging registered in `MODULE.bazel` [MODULE.bazel:44-49] and defined in `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:194-211].
- **Multi-platform support**: Cross-compilation, platform markers, and environment configuration in `BUILD.bazel` [BUILD.bazel:154-176] and `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:167-186].

For deep technical details, see the following child pages:
- [Python Dependency Management](#4.1) — Python dependency resolution using `uv` and `pycross`, GPU-specific package variants, platform markers, Conda/Pixi integration, and multi-accelerator abstraction via Bazel `select()`.
- [Mojo Toolchain Configuration](#4.2) — Mojo compiler distribution, platform-specific wheels, `mblack` formatter, `module_platlib` packages, Pixi environment setup, and GPU toolchain mapping.
- [CI/CD, Bazel Macros, and Workspace Conventions](#4.3) — Repository-level build/test automation and conventions: GitHub Actions workflows, custom Bazel macros/rules (`api.bzl`, `mojo_library.bzl`, `mojodoc`), `cc-toolchain` config, external patches, linting infrastructure, and CODEOWNERS [.github/CODEOWNERS:1-8], [bazel/api.bzl:1-61].

Sources: [MODULE.bazel:1-6](), [MODULE.bazel:44-49](), [BUILD.bazel:1-10](), [BUILD.bazel:154-176](), [bazel/internal/BUILD.bazel:59-65](), [bazel/internal/BUILD.bazel:167-211](), [.github/CODEOWNERS:1-8](), [bazel/api.bzl:1-61]()

---

## Architecture Overview

The build system uses a multi-stage pipeline to bridge standard Python packaging with Bazel's hermetic execution model. It leverages `uv` for resolution [bazel/internal/BUILD.bazel:59-65] and `rules_pycross` [bazel/common.MODULE.bazel:26] to generate Bazel-consumable targets, while registering toolchains via `MODULE.bazel` [MODULE.bazel:44-49] and custom build targets [bazel/internal/BUILD.bazel:194-211].

Title: "BuildSystemDataFlow"
```mermaid
graph TB
subgraph "SourceDefinition"
    A["pyproject.toml"] -- "defines dependencies" --> B["uv_resolver"]
    C["MODULE.bazel"] -- "Bzlmod config" --> D["BazelEngine"]
end

subgraph "ResolutionLayer"
    B -- "resolves platforms" --> E["rules_pycross"]
    F["bazel/internal/BUILD.bazel"] -- "toolchain wiring" --> D
end

subgraph "BazelIntegration"
    E -- "Generated targets" --> D
end

subgraph "ArtifactSources"
    G["bazel/common.MODULE.bazel"] -. "registers common deps" .-> C
    H["bazel/config.bzl"] -. "configures flags" .-> D
end

D -- "outputs" --> I["CompiledArtifacts"]
```
Sources: [MODULE.bazel:1-55](), [bazel/common.MODULE.bazel:1-34](), [bazel/config.bzl:1-37](), [bazel/internal/BUILD.bazel:59-65]()

---

Title: "CodeEntitySpaceBridgeBuild"
```mermaid
graph LR
subgraph "Code Entity Space"
    MB["MODULE.bazel"]
    BZ["bazel/common.MODULE.bazel"]
    BIB["bazel/internal/BUILD.bazel"]
    API["bazel/api.bzl"]
    CFG["bazel/config.bzl"]
end

MB -->|"includes common"| BZ
BIB -->|"defines mojo_toolchain"| MB
API -->|"exports modular_cc_library"| BIB
CFG -->|"defines MODULAR_CONFIGS"| BIB
```
Sources: [MODULE.bazel:1-10](), [bazel/common.MODULE.bazel:1-5](), [bazel/internal/BUILD.bazel:194-211](), [bazel/api.bzl:1-12](), [bazel/config.bzl:25-37]()

---

## Python Dependency Management

Modular uses `uv` for high-performance dependency resolution, integrated into Bazel via `rules_pycross` and single version overrides. Dependencies are resolved across multiple target platforms and mapped to Bazel targets through custom macros like `requirement()` defined in `bazel/api.bzl` [bazel/api.bzl:37,58] and configured in `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:59-65].

For details on GPU-specific package variants, platform markers, Conda/Pixi integration, and multi-accelerator abstraction via Bazel `select()`, see [Python Dependency Management](#4.1).

Sources: [bazel/api.bzl:37-58](), [bazel/internal/BUILD.bazel:59-65]()

---

## Mojo Toolchain Configuration

The Mojo toolchain is distributed and configured via `rules_mojo` and registered in `MODULE.bazel` [MODULE.bazel:44-49]. Platform-specific compilation options are managed via `mojo_copts_toolchain` and `mojo_toolchain` targets defined in `bazel/internal/BUILD.bazel` [bazel/internal/BUILD.bazel:165-211].

For details on the Mojo compiler distribution, platform-specific wheels, `mblack` formatter, `module_platlib` packages, Pixi environment setup, and GPU toolchain mapping, see [Mojo Toolchain Configuration](#4.2).

Sources: [MODULE.bazel:44-49](), [bazel/internal/BUILD.bazel:165-211]()

---

## CI/CD, Bazel Macros, and Workspace Conventions

Repository-level build and test automation rely on shared module definitions (`bazel/common.MODULE.bazel`) [bazel/common.MODULE.bazel:1-34], root workspace rules (`MODULE.bazel`) [MODULE.bazel:1-56], custom Bazel macros (`bazel/api.bzl`) [bazel/api.bzl:1-61], and ownership definitions (`.github/CODEOWNERS`) [.github/CODEOWNERS:1-12]. 

For details on GitHub Actions workflows, `bazelrc` defaults, custom Bazel macros/rules (`api.bzl`, `mojo_library.bzl`, `mojodoc`), linting infrastructure, and CODEOWNERS, see [CI/CD, Bazel Macros, and Workspace Conventions](#4.3).

Sources: [bazel/common.MODULE.bazel:1-34](), [MODULE.bazel:1-55](), [bazel/api.bzl:1-61](), [.github/CODEOWNERS:1-12]()

---

