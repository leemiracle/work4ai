# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bake.toml](.bake.toml)
- [AGENTS.md](AGENTS.md)
- [CMakeLists.txt](CMakeLists.txt)
- [RAX_HYBRID.md](RAX_HYBRID.md)
- [README.md](README.md)
- [docs/VMP_MBA_SHIFT_AUDIT.json.gz](docs/VMP_MBA_SHIFT_AUDIT.json.gz)
- [docs/VMP_MBA_SHIFT_AUDIT.md](docs/VMP_MBA_SHIFT_AUDIT.md)
- [docs/VMP_MBA_SHIFT_SDK_AUDIT.json](docs/VMP_MBA_SHIFT_SDK_AUDIT.json)
- [docs/VMP_MBA_SHIFT_SDK_ROWS.csv](docs/VMP_MBA_SHIFT_SDK_ROWS.csv)
- [docs/VMP_OWNERLESS_DATAFLOW.md](docs/VMP_OWNERLESS_DATAFLOW.md)
- [docs/VMP_OWNERLESS_DATAFLOW_EVIDENCE.json](docs/VMP_OWNERLESS_DATAFLOW_EVIDENCE.json)
- [docs/VMP_REVIEW.md](docs/VMP_REVIEW.md)
- [src/deobf/deobf_main.cpp](src/deobf/deobf_main.cpp)
- [src/deobf/deobf_main.h](src/deobf/deobf_main.h)
- [src/plugin/component_registry.cpp](src/plugin/component_registry.cpp)
- [src/plugin/deobf_plugin.cpp](src/plugin/deobf_plugin.cpp)
- [tests/mba_semantic_miss.py](tests/mba_semantic_miss.py)
- [tests/mba_semantic_miss_tests.py](tests/mba_semantic_miss_tests.py)
- [tests/mba_shift_sdk_oracle.cpp](tests/mba_shift_sdk_oracle.cpp)
- [tests/verify_mba_shift_sdk.py](tests/verify_mba_shift_sdk.py)

</details>



Chernobog is an IDA Pro/Hex-Rays plugin designed to deobfuscate binaries protected by techniques such as Hikari and VMP. It achieves this by employing a combination of native analysis, microcode rules, symbolic execution with Z3, and hybrid emulation. The plugin aims to restore the original control flow, decrypt strings, simplify instruction substitutions, and generally make obfuscated code more readable and analyzable within the IDA Pro environment.

The plugin integrates deeply with IDA Pro and Hex-Rays, extending their capabilities to handle complex obfuscation patterns. It operates by analyzing the binary at various levels, from native instruction sequences to Hex-Rays microcode (MBA) and C-tree representations.

For detailed information on specific aspects of Chernobog, please refer to the following child pages:
- [Getting Started and Build System](#1.1)
- [Plugin Lifecycle and Configuration](#1.2)
- [IDC/Python Scripting API](#1.3)

## Core Capabilities

Chernobog focuses on reversing several common obfuscation techniques, particularly those found in Hikari and VMP. These include control flow flattening (CFF), bogus control flow (BCF), indirect branches and calls, and encrypted data. The plugin leverages advanced analysis methods to identify and neutralize these obfuscations, aiming to present a decompiler output that closely resembles the original, unobfuscated code.

The plugin's capabilities are continuously evolving, with significant updates in recent versions. For instance, Chernobog 6.3 introduced per-flag x86 abstract interpretation, improved get-PC recovery, persistent native proof ownership, and use-time string evidence, among other features [README.md:16-32](). Chernobog 6, a major release, brought in the `rax` hybrid engine for bounded emulation, native pre-lift analysis, and recurrent-switch CFF recovery [README.md:34-41]().

### Control Flow Deobfuscation

Chernobog excels at recovering the original control flow from heavily obfuscated binaries. It can detect and reverse Control Flow Flattening (CFF) by using Z3 symbolic execution to solve dispatcher state machines. This includes handling single-level and hierarchical dispatchers, mixed switch and cascading-conditional dispatchers, and state-variable aliasing [README.md:48-57](). The plugin also identifies and removes bogus control flow (BCF) by evaluating opaque predicates and eliminating dead code [README.md:62]().

Indirect branches and calls, often used to obscure control flow, are resolved by analyzing their target expressions. This involves tracking register copies, extensions, and arithmetic offsets to determine the exact jump or call target [README.md:64-65]().

### Data Deobfuscation

The plugin also addresses data obfuscation techniques, such as encrypted strings and constants. It can decrypt strings and constants in place, making them visible in the decompiled output. The `rax` hybrid engine plays a crucial role here by materializing runtime strings and projecting evidence into the IDA database [README.md:35]().

### Microcode Simplification

At the microcode level, Chernobog applies rule-based simplifications to reduce complex instruction substitutions back to their original, simpler forms. This process is often verified using Z3 to ensure the correctness of the transformations [README.md:26]().

## Architecture Overview

Chernobog's architecture is modular, comprising several key components that interact to perform deobfuscation. The plugin integrates with IDA Pro's `optinsn_t` and `optblock_t` interfaces to hook into the microcode optimization pipeline [src/deobf/deobf_main.h:8-15, src/deobf/deobf_main.h:48-55]().

The core components include:
- **Native IDA Analysis Engine**: This component performs proof-driven augmentation of IDA's database, including x86 abstract interpretation, instruction classification, and recovery of PC-relative addressing schemes.
- **Microcode Deobfuscation (MBA)**: This module applies rule-based simplifications to Hex-Rays microcode, leveraging an AST and pattern infrastructure, a rule registry, and Z3 for rule verification.
- **Control-Flow and Ctree Handlers**: These handlers focus on recovering control flow at the CFG level and performing C-tree level transformations, such as control flow flattening recovery, indirect call/branch resolution, and constant folding.
- **Hybrid Emulation and Evidence**: This component utilizes the `rax` emulator to collect runtime evidence, including string decryption and temporal state modeling.
- **Testing and Corpora**: A comprehensive testing framework with native fixtures, protected sample corpora, and an evidence ledger ensures the correctness and effectiveness of the deobfuscation techniques.

### Plugin Lifecycle

The plugin's lifecycle is managed by the `chernobog_plugmod_t` class, which inherits from IDA's `plugmod_t` and provides an interface for IDC scripting [src/plugin/deobf_plugin.cpp:94](). This class handles activation, deactivation, and manages the various analysis engines and sessions [src/plugin/deobf_plugin.cpp:132-138](). It also includes mechanisms for activation retries and clearing processing state [src/plugin/deobf_plugin.cpp:133-135]().

For details, see [Plugin Lifecycle and Configuration](#1.2).

### Build System

Chernobog uses CMake for its build system, integrating with `ida-cmake` to target specific IDA SDK versions [CMakeLists.txt:29-31](). It also bundles external dependencies like the Z3 Theorem Prover and the `rax` exploratory emulator. Z3 is built from source as a static library [CMakeLists.txt:54-84](), and `rax` is included as a vendored submodule, with its revision pinned for consistency [CMakeLists.txt:110-150](). The build system supports various platforms and configurations, including Docker for Windows workflows.

For details, see [Getting Started and Build System](#1.1).

### IDC/Python Scripting API

Chernobog exposes a scripting API through IDC functions and Python helper modules, allowing users to interact with the plugin's functionality programmatically. This includes functions to configure automatic deobfuscation, request function deobfuscation, and clear tracking caches [src/deobf/deobf_main.h:71-89](). The `chernobog_plugmod_t` class implements the `chernobog::idc::Host` interface, providing access to the plugin's internal state and capabilities from IDC scripts [src/plugin/deobf_plugin.cpp:94, src/plugin/deobf_plugin.cpp:143-164]().

For details, see [IDC/Python Scripting API](#1.3).

## Chernobog System Diagram

```mermaid
graph TD
    A[IDA Pro / Hex-Rays] --> B(Chernobog Plugin)

    subgraph Chernobog Components
        B --> C[Plugin Lifecycle & Configuration]
        B --> D[Native IDA Analysis Engine]
        B --> E[Microcode Deobfuscation (MBA)]
        B --> F[Control-Flow & Ctree Handlers]
        B --> G[Hybrid Emulation & Evidence]
        B --> H[IDC/Python Scripting API]
    end

    subgraph External Dependencies
        G --> I[rax Emulator]
        E --> J[Z3 Theorem Prover]
    end

    C -- "Manages activation, hooks" --> A
    D -- "Augments IDB, x86 analysis" --> A
    E -- "Simplifies microcode" --> A
    F -- "Transforms CFG/Ctree" --> A
    G -- "Collects runtime data" --> A
    H -- "Exposes API" --> A

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#ccf,stroke:#333,stroke-width:1px
    style H fill:#ccf,stroke:#333,stroke-width:1px
    style I fill:#ffc,stroke:#333,stroke-width:1px
    style J fill:#ffc,stroke:#333,stroke-width:1px
```
Sources: [README.md:1-15](), [src/plugin/deobf_plugin.cpp:94](), [CMakeLists.txt:54-84](), [CMakeLists.txt:110-150]()

## Chernobog Plugin `chernobog_plugmod_t`

```mermaid
graph TD
    A[IDA Pro `plugmod_t`] --> B(chernobog_plugmod_t)
    C[chernobog::idc::Host] --> B

    subgraph Plugin State
        B -- "database_id" --> D[ssize_t]
        B -- "hexrays_initialized" --> E[bool]
        B -- "components_initialized" --> F[bool]
        B -- "activation_timer" --> G[qtimer_t]
        B -- "activation_attempts" --> H[int]
        B -- "ida_analysis" --> I[NativeAnalysisEngine]
        B -- "early_hexrays" --> J[EarlyHexRaysAnalysis]
        B -- "hybrid_session" --> K[hybrid::Session]
        B -- "rax_pipeline_target" --> L[ea_t]
        B -- "rax_completed_functions" --> M[std::set<ea_t>]
        B -- "ctree_const_folded" --> N[std::set<ea_t>]
        B -- "ctree_switch_folded" --> O[std::set<ea_t>]
        B -- "ctree_indirect_call_processed" --> P[std::set<ea_t>]
        B -- "ctree_string_decrypt_processed" --> Q[std::map<ea_t, const cfunc_t *>]
    end

    subgraph Plugin Methods
        B -- "activate()" --> R[bool]
        B -- "deactivate()" --> S[void]
        B -- "run(size_t arg)" --> T[bool]
        B -- "database_context() const" --> U[int64_t]
        B -- "ensure_activated()" --> V[bool]
        B -- "hexrays_ready() const" --> W[bool]
        B -- "components_ready() const" --> X[bool]
        B -- "clear_state()" --> Y[void]
        B -- "auto_mode()" --> Z[bool]
        B -- "set_auto_mode(bool enabled)" --> AA[void]
        B -- "rax_session()" --> BB[hybrid::Session*]
        B -- "native_analysis_engine()" --> CC[NativeAnalysisEngine*]
        B -- "early_hexrays_analysis()" --> DD[EarlyHexRaysAnalysis*]
        B -- "run_hikari_cfg(hikari_cfg_stats_t*)" --> EE[bool]
        B -- "run_native_opaque(native_opaque_stats_t*)" --> FF[bool]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#ccf,stroke:#333,stroke-width:1px
    style H fill:#ccf,stroke:#333,stroke-width:1px
    style I fill:#ccf,stroke:#333,stroke-width:1px
    style J fill:#ccf,stroke:#333,stroke-width:1px
    style K fill:#ccf,stroke:#333,stroke-width:1px
    style L fill:#ccf,stroke:#333,stroke-width:1px
    style M fill:#ccf,stroke:#333,stroke-width:1px
    style N fill:#ccf,stroke:#333,stroke-width:1px
    style O fill:#ccf,stroke:#333,stroke-width:1px
    style P fill:#ccf,stroke:#333,stroke-width:1px
    style Q fill:#ccf,stroke:#333,stroke-width:1px
    style R fill:#ccf,stroke:#333,stroke-width:1px
    style S fill:#ccf,stroke:#333,stroke-width:1px
    style T fill:#ccf,stroke:#333,stroke-width:1px
    style U fill:#ccf,stroke:#333,stroke-width:1px
    style V fill:#ccf,stroke:#333,stroke-width:1px
    style W fill:#ccf,stroke:#333,stroke-width:1px
    style X fill:#ccf,stroke:#333,stroke-width:1px
    style Y fill:#ccf,stroke:#333,stroke-width:1px
    style Z fill:#ccf,stroke:#333,stroke-width:1px
    style AA fill:#ccf,stroke:#333,stroke-width:1px
    style BB fill:#ccf,stroke:#333,stroke-width:1px
    style CC fill:#ccf,stroke:#333,stroke-width:1px
    style DD fill:#ccf,stroke:#333,stroke-width:1px
    style EE fill:#ccf,stroke:#333,stroke-width:1px
    style FF fill:#ccf,stroke:#333,stroke-width:1px
```
Sources: [src/plugin/deobf_plugin.cpp:94-164]()

---

# Page: Getting Started and Build System

# Getting Started and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CMakePresets.json](CMakePresets.json)
- [Makefile](Makefile)
- [cmake/ShimCompilerArguments.cmake](cmake/ShimCompilerArguments.cmake)
- [cmake/toolchains/windows-clang-msvc.cmake](cmake/toolchains/windows-clang-msvc.cmake)
- [ida-cmake/.gitignore](ida-cmake/.gitignore)
- [ida-cmake/LICENSE](ida-cmake/LICENSE)
- [ida-cmake/README.md](ida-cmake/README.md)
- [ida-cmake/bootstrap.cmake](ida-cmake/bootstrap.cmake)
- [ida-cmake/cmake/compiler.cmake](ida-cmake/cmake/compiler.cmake)
- [ida-cmake/cmake/platform.cmake](ida-cmake/cmake/platform.cmake)
- [ida-cmake/cmake/targets.cmake](ida-cmake/cmake/targets.cmake)
- [ida-cmake/cmake/utilities.cmake](ida-cmake/cmake/utilities.cmake)
- [ida-cmake/idasdkConfig.cmake](ida-cmake/idasdkConfig.cmake)
- [ida-cmake/idasdkConfigVersion.cmake](ida-cmake/idasdkConfigVersion.cmake)
- [src/deobf/handlers/block_merge.cpp](src/deobf/handlers/block_merge.cpp)
- [tests/BLOCK_MERGE_BENCHMARK.md](tests/BLOCK_MERGE_BENCHMARK.md)
- [tests/RUNTIME_UTF8.md](tests/RUNTIME_UTF8.md)
- [tests/block_merge_ida_stub.hpp](tests/block_merge_ida_stub.hpp)
- [tests/block_merge_reference.cpp](tests/block_merge_reference.cpp)
- [tests/block_merge_tests.cpp](tests/block_merge_tests.cpp)
- [tests/catalog_hexdsp.h](tests/catalog_hexdsp.h)
- [tests/ida_rax_smoke.py](tests/ida_rax_smoke.py)
- [tests/run_block_merge_tests.py](tests/run_block_merge_tests.py)
- [tests/run_static_analysis_tests.py](tests/run_static_analysis_tests.py)
- [tests/test_shim_compiler_arguments.py](tests/test_shim_compiler_arguments.py)
- [tests/verify_windows_pe.py](tests/verify_windows_pe.py)

</details>



This page details the build system for Chernobog, an IDA Pro/Hex-Rays plugin. It covers the CMake-based build process, including the use of `ida-cmake`, CMake presets, the `Makefile` for common tasks, toolchain configurations, a Docker-based Windows build workflow, the vendored `rax` submodule, and the continuous integration (CI) workflow.

## Build System Overview

Chernobog uses CMake for its build system, leveraging a customized version of `ida-cmake` [ida-cmake/README.md:44-47]() to simplify IDA SDK integration. The build process is configured via `CMakeLists.txt` and `CMakePresets.json`, allowing for consistent builds across different platforms and environments. A `Makefile` provides convenient shortcuts for common build and installation tasks.

### CMake and `ida-cmake`

The core of the build system is CMake. The project includes `ida-cmake`, a set of CMake modules designed to streamline the development of IDA Pro plugins, loaders, and processor modules [ida-cmake/README.md:1-3]().

The `ida-cmake` system provides:
*   **Platform and OS detection**: `ida-cmake/cmake/platform.cmake` detects the target operating system (Windows, macOS, Linux) and architecture (x64, ARM64) [ida-cmake/cmake/platform.cmake:4-106](). It also identifies the compiler being used (MSVC, Clang, GCC) [ida-cmake/cmake/platform.cmake:19-29,37-42,94-101]().
*   **Compiler configuration**: `ida-cmake/cmake/compiler.cmake` handles compiler-specific settings and warning configurations.
*   **Target creation functions**: `ida-cmake/cmake/targets.cmake` offers functions like `ida_add_plugin` to define IDA plugin targets [ida-cmake/README.md:28-31]().
*   **IDA SDK integration**: It automatically sets up include directories, compile definitions (e.g., `__EA64__` for 64-bit addressing), and links against the necessary IDA SDK libraries (e.g., `libida.dylib`, `libidalib.dylib`) [ida-cmake/idasdkConfig.cmake:106-113,147-153]().

The `IDASDK` environment variable is crucial, pointing to the IDA SDK directory [ida-cmake/idasdkConfig.cmake:5-11](). Optionally, `IDABIN` can be set to the IDA installation's binary directory, defaulting to `$IDASDK/bin` [ida-cmake/idasdkConfig.cmake:13-19]().

#### IDA SDK Version Compatibility

The CI workflow explicitly manages IDA SDK versions. For Unix builds, a specific stable reference (`6929db6868a524496eb66e76e4ec6c9d720a0594`) is used [.github/workflows/build.yml:14](). For Windows, a slightly older compatible reference (`f45fa5149caac89a954d1d82cd9d76b3899ee6a6`) is used to ensure compatibility with IDA 9.4 build 260713 and other pre-patch installations [.github/workflows/build.yml:17-18](). This is because later SDK patches might introduce ABI changes (e.g., `find_reg_value_info` redirecting to `reg_finder94_find_reg_value_info`) that are not present in older IDA installations [.github/workflows/build.yml:17-18]().

### CMake Presets

`CMakePresets.json` defines a set of common build configurations, simplifying the process of setting up and building the project. These presets are used by the `Makefile` and the CI workflow. Examples include `native-release`, `macos-arm64-release`, `linux-clang-release`, and `windows-clang-release` [Makefile:7-11]().

### Makefile

The `Makefile` provides a high-level interface for common build operations.

**Key targets:**
*   `all`: Builds the project using the `native-release` preset [Makefile:29-30]().
*   `all-platforms`: Builds for all supported platforms (macOS ARM64, macOS x86_64, Linux Clang, Windows Clang) [Makefile:31-32]().
*   `configure`: Configures the build directory using the `native-release` preset [Makefile:34-35]().
*   `build`: Builds the project using the `native-release` preset, leveraging parallel compilation [Makefile:37-38]().
*   `clean`: Removes build and output directories [Makefile:108-109]().
*   `install`: Builds the plugin and copies it to `~/.idapro/plugins/` [Makefile:111-114](). On macOS, it also attempts to codesign the plugin [Makefile:124-125]().

**Platform-specific targets:**
The `Makefile` includes specific targets for configuring and building on different platforms, such as `configure-macos-arm64`, `build-macos-arm64`, `configure-linux-clang`, and `build-windows-clang` [Makefile:40-106](). These targets handle platform-specific requirements, including Docker for cross-compilation to Linux from macOS [Makefile:74-86]() and `XWIN_ROOT` for Windows cross-compilation [Makefile:96-97]().

#### Makefile Build Flow
```mermaid
graph TD
    A[Start] --> B{Host OS?};
    B -- Darwin --> C[ALL_PLATFORM_TARGETS = macos-arm64, macos-x86_64, linux-clang, windows-clang];
    B -- Linux --> D[ALL_PLATFORM_TARGETS = linux-clang, windows-clang];
    B -- Other --> E[ALL_PLATFORM_TARGETS = windows-clang];

    C --> F(all-platforms);
    D --> F;
    E --> F;

    F --> G{Build macos-arm64};
    G --> H{Build macos-x86_64};
    G --> I{Build linux-clang};
    H --> I;
    I --> J{Build windows-clang};

    subgraph macOS ARM64 Build
        G --> G1[configure-macos-arm64];
        G1 --> G2[cmake --preset macos-arm64-release];
        G2 --> G3[build-macos-arm64];
        G3 --> G4[cmake --build --preset macos-arm64-release];
        G4 --> G5[Copy .dylib to artifacts];
    end

    subgraph macOS x86_64 Build
        H --> H1[configure-macos-x86_64];
        H1 --> H2[cmake --preset macos-x86_64-release];
        H2 --> H3[build-macos-x86_64];
        H3 --> H4[cmake --build --preset macos-x86_64-release];
        H4 --> H5[Copy .dylib to artifacts];
    end

    subgraph Linux Clang Build
        I --> I1{Host OS is Linux?};
        I1 -- Yes --> I2[cmake --preset linux-clang-release];
        I2 --> I3[cmake --build --preset linux-clang-release];
        I1 -- No (e.g., macOS) --> I4[docker run ...];
        I4 --> I5[Install dependencies in Docker];
        I5 --> I6[rustup target add x86_64-unknown-linux-gnu];
        I6 --> I7[cmake --preset linux-clang-release in Docker];
        I7 --> I8[cmake --build --preset linux-clang-release in Docker];
        I3 --> I9[Copy .so to artifacts];
        I8 --> I9;
    end

    subgraph Windows Clang Build
        J --> J1[configure-windows-clang];
        J1 --> J2[cmake --preset windows-clang-release -DXWIN_ROOT];
        J2 --> J3[build-windows-clang];
        J3 --> J4[cmake --build --preset windows-clang-release];
        J4 --> J5[Copy .dll to artifacts];
    end
```
Sources: [Makefile:19-25](), [Makefile:31-32](), [Makefile:40-51](), [Makefile:53-64](), [Makefile:66-93](), [Makefile:95-106]()

### Toolchains

Chernobog supports building with various toolchains:
*   **MSVC (Windows)**: Used for native Windows builds.
*   **Clang (macOS, Linux, Windows)**: Preferred compiler for cross-platform consistency. The `windows-clang-msvc.cmake` toolchain file is used for Windows builds with Clang, targeting MSVC runtime libraries [cmake/toolchains/windows-clang-msvc.cmake]().
*   **GCC (Linux)**: Supported, though Clang is often preferred.

The `ida-cmake/cmake/platform.cmake` module detects the compiler and sets appropriate variables like `IDA_COMPILER` [ida-cmake/cmake/platform.cmake:19-29,37-42,94-101]().

### Docker Windows Workflow

While the `Makefile` includes a Docker-based workflow for Linux cross-compilation [Makefile:74-86](), the CI workflow for Windows builds directly uses `windows-latest` and `windows-11-arm` runners [.github/workflows/build.yml:89-102](). This implies that native Windows environments are used for Windows builds in CI, rather than a Docker container.

For cross-compiling to Windows from a non-Windows host, the `XWIN_ROOT` environment variable must be set, pointing to the root of the `xwin` toolchain installation [Makefile:96-97](). This allows the `windows-clang-release` preset to configure the build correctly.

### Vendored `rax` Submodule

The project includes `rax` as a Git submodule, located at `vendor/rax` [.gitmodules:1-3](). `rax` is a Hex-Rays project for a fast, compact, and robust radix tree implementation. The CI workflow verifies the presence of `vendor/rax/Cargo.toml` as a required build input, ensuring the submodule is correctly initialized [.github/workflows/build.yml:44]().

The `rax` library is integrated into the build, and its C API headers are included in the build process for components like `static_analysis.cpp` [tests/run_static_analysis_tests.py:75]().

### CI Workflow

The continuous integration (CI) workflow is defined in `.github/workflows/build.yml`. It triggers on pushes to `master`/`main` branches, tags, pull requests, and manual dispatches [.github/workflows/build.yml:3-9]().

**Workflow Steps:**
1.  **`validate-source` job**:
    *   Checks out the repository, including submodules [.github/workflows/build.yml:31-33]().
    *   Verifies the presence of critical build inputs like `CMakeLists.txt`, `CMakePresets.json`, toolchain files, and `vendor/rax/Cargo.toml` [.github/workflows/build.yml:35-51]().
2.  **`build` job**:
    *   Runs on a matrix of operating systems and architectures (macOS x86_64, macOS ARM64, Linux x86_64, Linux ARM64, Windows x86_64, Windows ARM64) [.github/workflows/build.yml:55-102]().
    *   Checks out the repository with submodules [.github/workflows/build.yml:108-111]().
    *   Installs the required Rust toolchain and target for `rax` [.github/workflows/build.yml:113-118]().
    *   Checks out the IDA SDK from `HexRaysSA/ida-sdk` at a specific commit reference, ensuring consistent SDK versions across builds [.github/workflows/build.yml:120-137]().
    *   Installs system dependencies (e.g., `build-essential`, `cmake`, `ccache` on Linux/macOS) [.github/workflows/build.yml:139-150]().
    *   Restores and saves build tree and `ccache` artifacts to speed up subsequent builds [.github/workflows/build.yml:155-173]().
    *   Sets environment variables like `IDASDK` and `CCACHE_DIR` [.github/workflows/build.yml:175-189]().
    *   Configures and builds the project using CMake presets, similar to the `Makefile` targets [build.yml:200-201]().
    *   Runs CTest for unit and integration tests [build.yml:203-204]().
    *   Uploads build artifacts (plugins) [build.yml:206-210]().

#### CI Build Matrix
```mermaid
graph TD
    subgraph "CI Workflow (.github/workflows/build.yml)"
        A[on: push, pull_request, workflow_dispatch] --> B(validate-source job);
        B --> C(build job);

        subgraph "validate-source"
            B1[Checkout repository (recursive submodules)] --> B2[Verify required build inputs];
            B2 -- Checks: CMakeLists.txt, CMakePresets.json, toolchains, vendor/rax/Cargo.toml --> B3[Success];
        end

        subgraph "build job (Matrix Strategy)"
            C1[Matrix: OS, Name, CMake Arch, Rust Target, IDA SDK Ref] --> C2{Checkout repository};
            C2 --> C3{Install Rust target};
            C3 --> C4{Checkout IDA SDK};
            C4 --> C5{Install dependencies (Linux/macOS)};
            C5 --> C6{Restore build tree cache};
            C6 --> C7{Restore ccache};
            C7 --> C8{Set environment variables};
            C8 --> C9[Configure and Build (cmake --preset)];
            C9 --> C10[Run CTest];
            C10 --> C11[Upload artifacts];
            C11 --> C12{Save build tree cache};
            C12 --> C13{Save ccache};
        end

        subgraph "Matrix Configurations"
            M1[macos-x86_64: os=macos-15-intel, cmake_arch=x86_64, rust_target=x86_64-apple-darwin, ida_sdk_ref=stable];
            M2[macos-arm64: os=macos-latest, cmake_arch=arm64, rust_target=aarch64-apple-darwin, ida_sdk_ref=stable];
            M3[linux-x86_64: os=ubuntu-latest, rust_target=x86_64-unknown-linux-gnu, ida_sdk_ref=stable];
            M4[linux-arm64: os=ubuntu-24.04-arm, rust_target=aarch64-unknown-linux-gnu, ida_sdk_ref=stable];
            M5[windows-x86_64: os=windows-latest, cmake_arch=x64, rust_target=x86_64-pc-windows-msvc, ida_sdk_ref=windows_compat];
            M6[windows-arm64: os=windows-11-arm, cmake_arch=ARM64, rust_target=aarch64-pc-windows-msvc, ida_sdk_ref=windows_compat];
        end

        C1 --> M1;
        C1 --> M2;
        C1 --> M3;
        C1 --> M4;
        C1 --> M5;
        C1 --> M6;
    end
```
Sources: [.github/workflows/build.yml:1-189]()

### Testing Workflow

The project includes various test scripts to ensure correctness and performance:
*   `tests/run_static_analysis_tests.py`: Compiles the production static analysis adapter against a counted IDA interface shim. This tests traversal behavior without requiring a full IDA installation or `rax`/Z3 linking [tests/run_static_analysis_tests.py:1-7]().
*   `tests/run_block_merge_tests.py`: Compiles and verifies the `block_merge_handler_t::detect_split_blocks` logic against a minimal counted interface shim and a frozen old algorithm for differential testing. This ensures algorithmic equivalence and performance improvements without relying on Hex-Rays [tests/run_block_merge_tests.py:1-7](). The `block_merge_handler_t::detect_split_blocks` function identifies sequences of small blocks with single `goto` successors, which are candidates for merging [src/deobf/handlers/block_merge.cpp:29-34,123-137]().
*   `tests/verify_windows_pe.py`: Verifies the architecture and ABI-sensitive imports of a Windows plugin PE file. It checks the PE header, machine type, and imported/exported symbols [tests/verify_windows_pe.py:1-12](). This is crucial for ensuring that Windows plugins are built correctly for the target IDA environment.
*   `tests/run_ida_smoke.py`: Used for integration tests with a real IDA Pro instance, as seen in the runtime UTF-8 recovery documentation [tests/RUNTIME_UTF8.md:73-79]().

Sources: [tests/run_static_analysis_tests.py:1-7](), [tests/run_block_merge_tests.py:1-7](), [src/deobf/handlers/block_merge.cpp:29-34,123-137](), [tests/verify_windows_pe.py:1-12](), [tests/RUNTIME_UTF8.md:73-79]()

---

# Page: Plugin Lifecycle and Configuration

# Plugin Lifecycle and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [RAX_HYBRID.md](RAX_HYBRID.md)
- [README.md](README.md)
- [python/chernobog_temporal_strings.py](python/chernobog_temporal_strings.py)
- [src/deobf/deobf_main.cpp](src/deobf/deobf_main.cpp)
- [src/deobf/deobf_main.h](src/deobf/deobf_main.h)
- [src/hybrid/emu_driver.cpp](src/hybrid/emu_driver.cpp)
- [src/hybrid/emu_driver.hpp](src/hybrid/emu_driver.hpp)
- [src/plugin/component_registry.cpp](src/plugin/component_registry.cpp)
- [src/plugin/deobf_plugin.cpp](src/plugin/deobf_plugin.cpp)
- [src/plugin/idc_api.cpp](src/plugin/idc_api.cpp)
- [src/vm/ida_native_trace.cpp](src/vm/ida_native_trace.cpp)
- [src/vm/ida_native_trace.hpp](src/vm/ida_native_trace.hpp)
- [tests/hybrid_tests.cpp](tests/hybrid_tests.cpp)
- [tests/ida_region_strings_probe.py](tests/ida_region_strings_probe.py)
- [tests/ida_region_temporal_probe.py](tests/ida_region_temporal_probe.py)
- [tests/run_vmp_region_temporal.py](tests/run_vmp_region_temporal.py)

</details>



This page details the lifecycle and configuration of the Chernobog plugin within IDA Pro. It covers the `chernobog_plugmod_t` class, how Chernobog integrates with Hex-Rays hooks, its component registry, configuration options via environment variables, and the activation retry mechanism.

## The `chernobog_plugmod_t` Plugin Module

The core of the Chernobog plugin is the `chernobog_plugmod_t` class, which inherits from IDA's `plugmod_t` and `chernobog::idc::Host` [src/plugin/deobf_plugin.cpp:93-93](). This class manages the plugin's state and interactions with IDA Pro and Hex-Rays. It is designed to support multiple IDA databases, maintaining isolated state for each.

Key responsibilities of `chernobog_plugmod_t` include:
*   **Database Context Management**: It stores a `database_id` to associate its state with a specific IDA database [src/plugin/deobf_plugin.cpp:95-95]().
*   **Hex-Rays Integration**: It tracks whether Hex-Rays is initialized (`hexrays_initialized`) and manages the first Hex-Rays callback (`first_hexrays_callback`) [src/plugin/deobf_plugin.cpp:96-98]().
*   **Component Initialization**: It ensures that internal components are initialized (`components_initialized`) [src/plugin/deobf_plugin.cpp:97-97]().
*   **Hook Management**: It tracks the installation of UI and IDB hooks (`ui_hooked`, `idb_hooked`) and IDC functions (`idc_installed`) [src/plugin/deobf_plugin.cpp:98-100]().
*   **Deobfuscation State**: It maintains state related to various deobfuscation passes, such as `hikari_cfg_attempted`, `native_opaque_attempted`, and statistics from their last runs [src/plugin/deobf_plugin.cpp:102-106]().
*   **RAX Pipeline Management**: It tracks the target function for the RAX pipeline (`rax_pipeline_target`) and a set of functions for which RAX exploration has been completed (`rax_completed_functions`) [src/plugin/deobf_plugin.cpp:113-115]().
*   **Activation Retries**: It manages an activation timer (`activation_timer`) and counts activation attempts (`activation_attempts`) [src/plugin/deobf_plugin.cpp:115-117]().
*   **Analysis Engines**: It holds unique pointers to `NativeAnalysisEngine` and `EarlyHexRaysAnalysis` [src/plugin/deobf_plugin.cpp:117-118]().
*   **Hybrid Session**: It manages a `chernobog::hybrid::Session` for hybrid emulation [src/plugin/deobf_plugin.cpp:119-119]().
*   **Processing State**: It tracks functions that have undergone specific ctree transformations (e.g., `ctree_const_folded`, `ctree_switch_folded`, `ctree_indirect_call_processed`, `ctree_string_decrypt_processed`) [src/plugin/deobf_plugin.cpp:121-129]().
*   **IDC Host Interface**: It implements the `chernobog::idc::Host` interface, allowing IDC scripts to interact with the plugin's state and trigger deobfuscation actions [src/plugin/deobf_plugin.cpp:143-164]().

### Plugin Activation and Deactivation

The `activate()` method is responsible for initializing the plugin's components and hooks. If Hex-Rays is not yet initialized, it schedules a retry using `schedule_activation_retry()` [src/plugin/deobf_plugin.cpp:134-134](). The `activation_retry_callback` is a static IDA API callback that attempts to activate the plugin again [src/plugin/deobf_plugin.cpp:136-136](). This mechanism ensures that Chernobog can activate even if Hex-Rays is not immediately available when the plugin loads.

The `deactivate()` method cleans up resources and unhooks from IDA [src/plugin/deobf_plugin.cpp:137-137](). The `clear_processing_state()` method resets the internal tracking of processed functions and transformations [src/plugin/deobf_plugin.cpp:138-138]().

```mermaid
graph TD
    A[IDA Plugin Load] --> B{chernobog_plugmod_t::activate()};
    B -- "Hex-Rays not ready" --> C[schedule_activation_retry()];
    C -- "Timer fires" --> D[activation_retry_callback()];
    D -- "Attempts < MAX_ATTEMPTS" --> B;
    D -- "Attempts >= MAX_ATTEMPTS or Hex-Rays ready" --> E{Hex-Rays Initialized?};
    E -- "Yes" --> F[Initialize Components & Hooks];
    E -- "No" --> G[Plugin Fails to Activate];
    F --> H[Plugin Active];
    H -- "IDA Database Close / Plugin Unload" --> I[chernobog_plugmod_t::deactivate()];
    I --> J[Cleanup Resources];
```
**Plugin Activation Flow**
Sources: [src/plugin/deobf_plugin.cpp:93-164]()

## Hex-Rays Hooks and Microcode Optimization

Chernobog integrates deeply with Hex-Rays through its microcode optimization callbacks. The `chernobog_t` class, inheriting from `optinsn_t`, provides an instruction-level optimizer [src/deobf/deobf_main.h:8-11](). The `chernobog_optblock_t` class, inheriting from `optblock_t`, provides a block-level optimizer for control flow graph modifications [src/deobf/deobf_main.h:48-51](). These optimizers are called at various maturity levels during Hex-Rays' decompilation process.

The `chernobog_optblock_t::func()` method is invoked for each microblock during optimization [src/deobf/deobf_main.cpp:179-180](). This is where Chernobog applies its deobfuscation passes. Before applying any optimizer mutation, the plugin checks if the function requires deobfuscation using `chernobog_function_requires_deobfuscation()` [src/deobf/deobf_main.cpp:130-133](). This function ensures that a one-shot RAX prerequisite is run for the current function.

The `compatible_merr_loop()` function handles compatibility issues with `MERR_LOOP` values across different Hex-Rays SDK versions, ensuring the plugin functions correctly regardless of the specific IDA Pro build [src/plugin/deobf_plugin.cpp:50-73]().

```mermaid
graph TD
    A[Hex-Rays Decompilation Starts] --> B[Microcode Generation];
    B --> C{chernobog_optblock_t::func(mblock_t *blk)};
    C -- "Check if function requires deobfuscation" --> D{chernobog_function_requires_deobfuscation(func_ea)};
    D -- "Yes" --> E[Run RAX prerequisite (hybrid_ensure_current_function_explored)];
    E --> F[Apply Deobfuscation Passes (e.g., deflatten, remove_bogus_cf)];
    F --> G[Update Microcode];
    G --> C;
    C -- "No more blocks / function deobfuscated" --> H[Hex-Rays Continues Optimization];
    H --> I[Ctree Generation];
```
**Hex-Rays Microcode Optimization Flow**
Sources: [src/deobf/deobf_main.cpp:179-180](), [src/deobf/deobf_main.cpp:130-133](), [src/deobf/deobf_main.cpp:31-41](), [src/deobf/deobf_main.h:48-51]()

## Component Registry

Chernobog uses a component registry to manage its various deobfuscation handlers and analysis modules. The `component_registry.h` and `component_registry.cpp` files define this system. Components are typically included in `src/plugin/deobf_plugin.cpp` to trigger their registration [src/plugin/deobf_plugin.cpp:12-27]().

The `chernobog_plugmod_t` class tracks whether components are initialized via the `components_initialized` flag [src/plugin/deobf_plugin.cpp:97-97](). The `deobf_init()` and `deobf_done()` functions are responsible for initializing and de-initializing these components [src/deobf/deobf_main.h:63-66]().

## Configuration Options and Environment Variables

Chernobog's behavior can be influenced by configuration options, which can be set via environment variables or through the IDC scripting API.

### Environment Variables

Several environment variables control Chernobog's behavior:
*   `CHERNOBOG_AUTO`: Enables or disables automatic deobfuscation. This can also be controlled by the presence of a `~/.chernobog_auto` file [src/plugin/deobf_plugin.cpp:167-169]().
*   `CHERNOBOG_RESET`: If set to `1`, clears all tracking caches on database load [src/deobf/deobf_main.cpp:143-143]().
*   `CHERNOBOG_HIKARI_CFG`: Enables cross-function Hikari CFG recovery [README.md:68-68]().
*   `CHERNOBOG_DEBUG`: Enables debug logging to `/tmp/chernobog_debug.log` [src/plugin/deobf_plugin.cpp:79-79]().

### IDC Scripting API

The IDC scripting API provides functions to query and modify Chernobog's configuration and trigger deobfuscation actions. The `chernobog::idc::Host` interface, implemented by `chernobog_plugmod_t`, provides methods like `auto_mode()`, `set_auto_mode()`, and `transformations_disabled()` [src/plugin/deobf_plugin.cpp:149-151]().

The `idc_api.cpp` file defines the `chernobog_*` IDC functions. These functions allow users to:
*   **Control Automatic Deobfuscation**: `chernobog_configure_automatic_deobfuscation()` [src/deobf/deobf_main.h:71-72]()
*   **Request Function Deobfuscation**: `chernobog_request_function_deobfuscation()` [src/deobf/deobf_main.h:74-75]()
*   **Check Deobfuscation Status**: `chernobog_function_deobfuscation_enabled()` [src/deobf/deobf_main.h:77-78]()
*   **Clear Tracking Caches**: `chernobog_clear_function_tracking()` [src/deobf/deobf_main.h:81-82]() and `chernobog_clear_all_tracking()` [src/deobf/deobf_main.h:88-89]()
*   **Run Specific Passes**: `run_hikari_cfg()` and `run_native_opaque()` [src/plugin/deobf_plugin.cpp:162-163]()

The `arg_option_value()` function in `idc_api.cpp` handles the conversion of IDC argument values to strings for configuration options, supporting both numeric and hexadecimal representations [src/plugin/idc_api.cpp:146-166]().

## Activation Retries

Chernobog implements an activation retry mechanism to ensure it can properly initialize even if Hex-Rays is not fully ready when the plugin first loads. This is crucial because Hex-Rays might load asynchronously or after other IDA components.

When `chernobog_plugmod_t::activate()` is called and `hexrays_initialized` is false, the plugin schedules a retry using `qtimer_create()` and `qtimer_set()` [src/plugin/deobf_plugin.cpp:115-115](). The `activation_retry_callback()` function is then invoked by IDA's timer mechanism. This callback attempts to activate the plugin again and increments `activation_attempts` [src/plugin/deobf_plugin.cpp:116-116](). If activation fails after a certain number of attempts, the plugin will stop retrying.

This retry mechanism ensures that Chernobog can gracefully handle the dynamic loading environment of IDA Pro and Hex-Rays, providing a more robust user experience.

Sources: [src/plugin/deobf_plugin.cpp:115-117](), [src/plugin/deobf_plugin.cpp:134-136]()

---

# Page: IDC/Python Scripting API

# IDC/Python Scripting API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM_ORCHESTRATION.md](LLM_ORCHESTRATION.md)
- [docs/VMP_CONDITION_DIAGNOSTICS.md](docs/VMP_CONDITION_DIAGNOSTICS.md)
- [docs/VMP_CONDITION_DIAGNOSTICS_EVIDENCE.json](docs/VMP_CONDITION_DIAGNOSTICS_EVIDENCE.json)
- [idc/chernobog_report.idc](idc/chernobog_report.idc)
- [python/chernobog_evidence.py](python/chernobog_evidence.py)
- [python/chernobog_temporal_strings.py](python/chernobog_temporal_strings.py)
- [src/deobf/deobf_utils.cpp](src/deobf/deobf_utils.cpp)
- [src/hybrid/emu_driver.cpp](src/hybrid/emu_driver.cpp)
- [src/hybrid/emu_driver.hpp](src/hybrid/emu_driver.hpp)
- [src/hybrid/session.hpp](src/hybrid/session.hpp)
- [src/ida_analysis/native_engine.hpp](src/ida_analysis/native_engine.hpp)
- [src/plugin/idc_api.cpp](src/plugin/idc_api.cpp)
- [src/vm/ida_native_trace.cpp](src/vm/ida_native_trace.cpp)
- [src/vm/ida_native_trace.hpp](src/vm/ida_native_trace.hpp)
- [tests/hybrid_tests.cpp](tests/hybrid_tests.cpp)
- [tests/ida_condition_diagnostics_gui_probe.py](tests/ida_condition_diagnostics_gui_probe.py)
- [tests/ida_condition_diagnostics_probe.py](tests/ida_condition_diagnostics_probe.py)
- [tests/ida_region_strings_probe.py](tests/ida_region_strings_probe.py)
- [tests/ida_region_temporal_probe.py](tests/ida_region_temporal_probe.py)
- [tests/run_vmp_region_temporal.py](tests/run_vmp_region_temporal.py)

</details>



This page details the IDC functions exposed by the Chernobog plugin, the Python helper modules that interact with these functions, and the `chernobog_report.idc` script for generating reports. These APIs allow users to programmatically interact with Chernobog's analysis capabilities within IDA Pro.

## Chernobog IDC Functions

The Chernobog plugin exposes a set of IDC functions, prefixed with `chernobog_`, to allow scripting access to its core functionalities. These functions are designed to be process-wide and resolve to the `Host` bound to IDA's current database context [src/plugin/idc_api.cpp:65-69](). They fail gracefully by returning specific error values (0/-1 for numeric, `BADADDR` for address-valued, and "" for string-valued) rather than raising IDC exceptions, enabling scripts to handle failures programmatically [src/plugin/idc_api.cpp:9-10](). All functions run on the calling thread and interact directly with Hex-Rays, the IDB, and the per-database `rax` session [src/plugin/idc_api.cpp:7-8]().

The `current_host()` function retrieves the `Host` associated with the active IDA database [src/plugin/idc_api.cpp:74-81](). The `ready_host()` function further ensures that the Hex-Rays lifecycle for the host is installed, retrying activation if necessary [src/plugin/idc_api.cpp:85-92]().

### IDC Value Helpers

Several helper functions are provided to manipulate `idc_value_t` objects, facilitating data exchange between IDC scripts and the C++ plugin:
- `make_object(idc_value_t *r)`: Initializes an `idc_value_t` as an object [src/plugin/idc_api.cpp:98]().
- `set_num(idc_value_t *obj, const char *key, sval_t value)`: Sets a numeric attribute on an IDC object [src/plugin/idc_api.cpp:100-104]().
- `set_u64(idc_value_t *obj, const char *key, uint64_t value)`: Sets a 64-bit unsigned integer attribute, ensuring proper round-tripping and hexadecimal printing in IDC [src/plugin/idc_api.cpp:106-111]().
- `set_size(idc_value_t *obj, const char *key, size_t value)`: Sets a size_t attribute [src/plugin/idc_api.cpp:113]().
- `set_bool(idc_value_t *obj, const char *key, bool value)`: Sets a boolean attribute [src/plugin/idc_api.cpp:115]().
- `set_str(idc_value_t *obj, const char *key, const char *value)`: Sets a string attribute [src/plugin/idc_api.cpp:117-121]().

### Argument Helpers

Functions for parsing arguments from IDC calls:
- `arg_ea(const idc_value_t &value)`: Extracts an `ea_t` (effective address) from an IDC value [src/plugin/idc_api.cpp:126]().
- `arg_string(const idc_value_t &value)`: Safely extracts a `qstring` from an IDC value, handling type conversions [src/plugin/idc_api.cpp:129-139]().
- `arg_option_value(const idc_value_t &value, bool hexadecimal)`: Converts an IDC value to a `qstring` for option settings, formatting numbers appropriately (e.g., hexadecimal for addresses) [src/plugin/idc_api.cpp:142-166]().
- `resolve_function(const idc_value_t &value)`: Resolves an address within a function to its entry point [src/plugin/idc_api.cpp:169-176]().

### Obfuscation Flags

The `CHERNOBOG_IDC_OBF_FLAGS` macro defines a list of obfuscation flags that can be queried or set via IDC functions [src/plugin/idc_api.cpp:181-186](). These flags correspond to different types of obfuscation techniques that Chernobog can detect and deobfuscate.

### IDC Function Table

The `idc_api.cpp` file defines a table of `idc_export_t` structures, each mapping an IDC function name to its corresponding C++ implementation [src/plugin/idc_api.cpp:188-2287](). This table is registered with IDA Pro to make the functions available in IDC scripts.

#### IDC Function to C++ Mapping
```mermaid
graph TD
    subgraph IDC Script
        IDC_CALL["chernobog_function_name(arg1, arg2)"]
    end

    subgraph Chernobog Plugin (C++)
        IDC_CALL --> IDC_API_ENTRY["idc_export_t entry (e.g., chernobog_get_version)"]
        IDC_API_ENTRY --> ARG_PARSING["Argument Parsing (arg_ea, arg_string, etc.)"]
        ARG_PARSING --> HOST_RESOLUTION["Host Resolution (current_host(), ready_host())"]
        HOST_RESOLUTION --> CORE_LOGIC["Core Chernobog Logic (e.g., Host::get_version())"]
        CORE_LOGIC --> RESULT_FORMATTING["Result Formatting (make_object, set_num, etc.)"]
        RESULT_FORMATTING --> IDC_RETURN["Return idc_value_t"]
    end

    style IDC_CALL fill:#ace,stroke:#333,stroke-width:2px
    style IDC_API_ENTRY fill:#bce,stroke:#333,stroke-width:2px
    style ARG_PARSING fill:#cde,stroke:#333,stroke-width:2px
    style HOST_RESOLUTION fill:#def,stroke:#333,stroke-width:2px
    style CORE_LOGIC fill:#efg,stroke:#333,stroke-width:2px
    style RESULT_FORMATTING fill:#fgh,stroke:#333,stroke-width:2px
    style IDC_RETURN fill:#ghi,stroke:#333,stroke-width:2px
```
**IDC Function Call Flow**

Sources:
- [src/plugin/idc_api.cpp:1-2287]()

## Python Helper Modules

Chernobog provides Python helper modules to simplify interaction with its IDC API and to offer higher-level abstractions for common tasks. These modules are located in the `python/` directory.

### `chernobog_evidence.py`

This module provides functions for interacting with Chernobog's evidence viewing capabilities. It acts as a bridge between Python and the C++ plugin's IDC functions, primarily for inspecting bounded immutable snapshots of emulation results. It does not execute the analyzed program, change the database, or promote observations to proofs [python/chernobog_evidence.py:1-5]().

Key functions include:
- `api(name, ea)`: A generic function to call IDC functions that return JSON strings, parsing the result into a Python dictionary [python/chernobog_evidence.py:25-30]().
- `shadow_use_api(root, seed, shadow_file, request)`: Calls `chernobog_vm_trace_candidate_shadow_use` to query ephemeral shadow call-use data [python/chernobog_evidence.py:33-46]().
- `temporal_vm_api(root, seed, request, bindings)`: Calls `chernobog_vm_trace_temporal_check` for explicit native temporal VM capture [python/chernobog_evidence.py:49-60]().
- `suggested_temporal_bindings()`: Provides a list of common library function names (e.g., `malloc`, `memset`) and their addresses in the current IDB, formatted for temporal VM tracing bindings [python/chernobog_evidence.py:63-93]().
- `temporal_candidate_source_rows(snapshot)`: Extracts instruction spans from native VM candidates and observations within a snapshot [python/chernobog_evidence.py:96-114]().
- `matching_temporal_sources(snapshot, source_rows=None)`: Checks if candidate source bytes in the IDB match those in a snapshot without re-running captures [python/chernobog_evidence.py:117-126]().
- `shadow_file_digest(path)`: Computes the SHA256 digest of a shadow file, ensuring it's within a bounded size [python/chernobog_evidence.py:129-134]().
- `matching_events(snapshot, site=None, run=None, allocation=None, interval=None)`: Filters events from a snapshot based on various criteria like site, run ID, allocation, and sequence interval [python/chernobog_evidence.py:137-151]().
- `current_snapshot(snapshot, state)`: Checks if a given snapshot is current and fresh based on database, generation, and revision information [python/chernobog_evidence.py:154-163]().
- `current_native_publications(snapshot, state)`: Compares native publications between a snapshot and current state for exact record equality [python/chernobog_evidence.py:166-180]().
- `matching_condition_sources(snapshot)`: Identifies source instructions for conditions within a snapshot, verifying their bytes against the IDB [python/chernobog_evidence.py:183-193]().

### `chernobog_temporal_strings.py`

This module focuses on explicit native-region string inspection under caller-selected ABI models. It provides a `show` function that executes four bounded captures and a GUI form (`TemporalStringForm`) for interactive inspection of temporal string data [python/chernobog_temporal_strings.py:1-5]().

Key functions and classes:
- `api(name, *arguments)`: A generic API caller similar to `chernobog_evidence.py`, specifically for native string APIs [python/chernobog_temporal_strings.py:15-23]().
- `current(snapshot, state)`: Checks the freshness and currency of a temporal string snapshot based on ticket, lease, and database IDs [python/chernobog_temporal_strings.py:26-36]().
- `select_rows(snapshot, observation, capture=None)`: Filters witnesses and fragments related to a specific observation and capture from a snapshot [python/chernobog_temporal_strings.py:39-47]().
- `TemporalStringForm`: A `ida_kernwin.PluginForm` subclass that displays temporal string observations, witnesses, and fragments in a Qt-based GUI. It includes tables for observations, witnesses, and fragments, a detail pane, and a "Go to selected use" button [python/chernobog_temporal_strings.py:59-105](). The form also implements a `poll` method to periodically check for updates to the underlying snapshot [python/chernobog_temporal_strings.py:108-110]().

#### Temporal String Inspection GUI Flow
```mermaid
graph TD
    A[User opens TemporalStringForm] --> B{Initial Snapshot Loaded};
    B --> C[Populate Observations Table];
    C --> D{User selects Observation};
    D --> E[Populate Witnesses Table based on selected Observation];
    E --> F{User selects Witness};
    F --> G[Populate Fragments Table based on selected Witness];
    G --> H[Update Detail Pane with Fragment Info];
    H --> I[User clicks "Go to selected use"];
    I --> J[IDA navigates to instruction address];
    B --> K[QTimer polls for snapshot updates];
    K --> L{Snapshot changed?};
    L -- Yes --> B;
    L -- No --> K;
```
**Temporal String Inspection GUI Flow**

Sources:
- [python/chernobog_evidence.py:1-193]()
- [python/chernobog_temporal_strings.py:1-280]()

## `idc/chernobog_report.idc` Script

The `idc/chernobog_report.idc` script is an IDC script designed to generate a report of Chernobog's analysis results. It leverages the `chernobog_*` IDC functions to query various statistics and findings from the plugin.

The script typically performs the following actions:
1. **Initialization**: Sets up necessary variables and potentially configures Chernobog options.
2. **Querying Analysis Statistics**: Calls functions like `chernobog_get_analysis_stats()` to retrieve metrics about the native analysis engine, such as the number of redundant prefixes, `get_pc` gadgets, and indirect targets [src/ida_analysis/native_engine.hpp:40-68]().
3. **Inspecting Proofs and Conditions**: Uses functions like `chernobog_inspect_native_proofs()` and `chernobog_inspect_native_conditions()` to get detailed information about established proofs and observed conditions [src/ida_analysis/native_engine.hpp:18-38]().
4. **Deobfuscation Diagnostics**: Queries diagnostics related to microcode deobfuscation, including rule application counts and semantic audit failures.
5. **Emulation Evidence**: Retrieves information about emulation runs, including execution traces, data accesses, and state points.
6. **Output Generation**: Formats the collected data into a human-readable report, often printed to IDA's output window or saved to a file.

This script serves as an example of how to programmatically interact with Chernobog's analysis results and can be customized for specific reporting needs.

Sources:
- [idc/chernobog_report.idc]()
- [src/ida_analysis/native_engine.hpp:18-68]()

---

# Page: Native IDA Analysis Engine

# Native IDA Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_CONDITION_DIAGNOSTICS.md](docs/VMP_CONDITION_DIAGNOSTICS.md)
- [docs/VMP_CONDITION_DIAGNOSTICS_EVIDENCE.json](docs/VMP_CONDITION_DIAGNOSTICS_EVIDENCE.json)
- [python/chernobog_evidence.py](python/chernobog_evidence.py)
- [src/ida_analysis/get_pc_ida.cpp](src/ida_analysis/get_pc_ida.cpp)
- [src/ida_analysis/native_classifier.cpp](src/ida_analysis/native_classifier.cpp)
- [src/ida_analysis/native_classifier.hpp](src/ida_analysis/native_classifier.hpp)
- [src/ida_analysis/native_engine.cpp](src/ida_analysis/native_engine.cpp)
- [src/ida_analysis/native_engine.hpp](src/ida_analysis/native_engine.hpp)
- [src/ida_analysis/x86_analysis.hpp](src/ida_analysis/x86_analysis.hpp)
- [tests/core_tests.cpp](tests/core_tests.cpp)
- [tests/ida_condition_diagnostics_gui_probe.py](tests/ida_condition_diagnostics_gui_probe.py)
- [tests/ida_condition_diagnostics_probe.py](tests/ida_condition_diagnostics_probe.py)
- [tests/ida_get_pc32_smoke.py](tests/ida_get_pc32_smoke.py)
- [tests/ida_native_evidence_probe.py](tests/ida_native_evidence_probe.py)
- [tests/ida_native_proof_lifecycle_smoke.py](tests/ida_native_proof_lifecycle_smoke.py)
- [tests/ida_stack_transfer_smoke.py](tests/ida_stack_transfer_smoke.py)
- [tests/verify_get_pc32_baseline.py](tests/verify_get_pc32_baseline.py)

</details>



The `src/ida_analysis` module provides a native analysis engine for IDA Pro, designed to augment IDA's database with proof-driven insights. This engine performs bounded dataflow analysis and instruction classification to identify and resolve complex control flow patterns, particularly those introduced by obfuscators like Hikari and VMP. It focuses on generating "proofs" that represent verified facts about the binary, which can then be used to update IDA's database, improving its understanding of the code.

This page provides a high-level overview of the components within `src/ida_analysis`. Detailed explanations of each sub-topic are available in their respective child pages.

## Architecture and Core Concepts

The native analysis engine operates by performing abstract interpretation of x86 instructions to derive facts about the program state, such as register values, flag states, and stack contents. These facts are then used to classify instructions and resolve control flow. The core idea is to generate "proofs" that are persistent and can be used to update IDA's database. These proofs are carefully managed to ensure consistency and allow for invalidation when underlying IDB items change.

The engine is implemented in C++ for performance and integrates directly with the IDA SDK. It also provides Python scripting APIs for inspection and interaction [python/chernobog_evidence.py]().

### Native Analysis Engine Structure

```mermaid
graph TD
    A["NativeAnalysisEngine (src/ida_analysis/native_engine.hpp)"] --> B("x86 Abstract Interpretation (src/ida_analysis/x86_analysis.hpp)")
    A --> C("Instruction Classifiers (src/ida_analysis/native_classifier.hpp)")
    A --> D("Proof Lifecycle & DB Updates (src/ida_analysis/proof_receipt.hpp)")
    A --> E("Ownerless Region Analysis (src/ida_analysis/x86_analysis.hpp)")
    A --> F("Early Hex-Rays & SDK Compatibility (src/ida_analysis/ida_sdk_compat.hpp)")

    B --> B1("Flags, Conditions, Partial Results")
    B --> B2("String/REP Instruction Memory Model")
    C --> C1("Get-PC Recovery (src/ida_analysis/get_pc_ida.hpp)")
```
Sources: [src/ida_analysis/native_engine.hpp](), [src/ida_analysis/x86_analysis.hpp](), [src/ida_analysis/native_classifier.hpp](), [src/ida_analysis/proof_receipt.hpp](), [src/ida_analysis/get_pc_ida.hpp](), [src/ida_analysis/ida_sdk_compat.hpp]()

## x86 Abstract Interpretation

The `x86_abstract` component [src/common/x86_abstract.h]() provides the foundational abstract interpretation framework for x86 instructions. This includes defining flag and word lattices, transfer functions for various instructions, and handling complex operations like multiply and sign-extension. The analysis is bounded, meaning it operates within a defined scope (e.g., `depth` parameter in `analyze_x86_flags_before` [src/ida_analysis/x86_analysis.hpp:55]()) to ensure termination and manage computational resources. It can analyze various aspects of the program state before a given instruction, such as flags, conditions, register values, and stack contents.

For details, see [x86 Abstract Interpretation](#2.1).

Sources: [src/ida_analysis/x86_analysis.hpp:3-91](), [src/common/x86_abstract.h]()

## Instruction Classifiers and Get-PC Recovery

The `native_classifier` [src/ida_analysis/native_classifier.hpp]() and `get_pc_ida` [src/ida_analysis/get_pc_ida.hpp]() components are responsible for identifying specific instruction patterns and recovering program counter (PC) values, especially in scenarios involving stack transfers. This includes classifying various instruction kinds like `push_immediate`, `ret imm16`, and `push_register` [src/ida_analysis/native_classifier.hpp:40-54](). The `classify_push_get_pc` function [src/ida_analysis/native_classifier.cpp:98-149]() identifies sequences that materialize a PC value on the stack, while `classify_get_pc_gadget` [src/ida_analysis/native_classifier.hpp:141-143]() identifies gadgets that recover the PC. These classifiers are crucial for understanding indirect control flow and deobfuscating techniques that manipulate the stack to hide true execution paths.

For details, see [Instruction Classifiers and Get-PC Recovery](#2.2).

Sources: [src/ida_analysis/native_classifier.hpp:16-196](), [src/ida_analysis/native_classifier.cpp:98-149](), [src/ida_analysis/get_pc_ida.hpp]()

## Proof Lifecycle and Database Updates

The native analysis engine generates `NativeProof` objects, which represent verified facts about the binary. These proofs are managed through a lifecycle that includes their creation, persistence in IDA's netnodes (a key-value store within the IDB), and invalidation. The `proof_receipt` module [src/ida_analysis/proof_receipt.hpp]() handles the encoding and decoding of these proofs for storage. When underlying IDB items (like instruction bytes or function boundaries) change, proofs within the affected "invalidation scopes" are automatically invalidated to maintain consistency. The engine also manages metadata updates and owner caches to optimize analysis. The `test_native_proof_receipts` function [tests/core_tests.cpp:35-138]() demonstrates the encoding, decoding, and validation of these receipts.

For details, see [Proof Lifecycle and Database Updates](#2.3).

Sources: [src/ida_analysis/native_engine.cpp:11](), [src/ida_analysis/proof_receipt.hpp](), [tests/core_tests.cpp:35-138]()

## Ownerless Region Analysis

The engine can perform bounded analysis on "ownerless" code regions – areas of the binary that IDA has not yet attributed to a function or basic block. The `analyze_x86_region` function [src/ida_analysis/x86_analysis.hpp:128-129]() inspects these regions, providing facts about their control flow and potential instruction decoding. This is particularly useful for discovering hidden code or understanding obfuscated sections that IDA's default analysis might miss. The analysis is bounded by `node_limit` and `round_limit` to prevent excessive computation [src/ida_analysis/x86_analysis.hpp:128-129]().

For details, see [Ownerless Region Analysis](#2.4).

Sources: [src/ida_analysis/x86_analysis.hpp:111-129]()

## Early Hex-Rays and SDK Compatibility

The `early_hexrays.cpp` and `ida_sdk_compat.hpp` modules provide compatibility layers and microcode repair functionalities, especially for older versions of the Hex-Rays Decompiler SDK. This ensures that the native analysis engine can interact seamlessly with Hex-Rays, leveraging its microcode representation for further deobfuscation. The `evidence_apply` mechanism allows the application of native proofs to the microcode, enhancing the decompiler's output.

For details, see [Early Hex-Rays and SDK Compatibility](#2.5).

Sources: [src/ida_analysis/ida_sdk_compat.hpp]()

---

# Page: x86 Abstract Interpretation

# x86 Abstract Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_IMPLEMENTATION.md](docs/VMP_IMPLEMENTATION.md)
- [docs/VMP_OWNED_CFG_SLICES.md](docs/VMP_OWNED_CFG_SLICES.md)
- [docs/VMP_OWNED_CFG_SLICES_EVIDENCE.json](docs/VMP_OWNED_CFG_SLICES_EVIDENCE.json)
- [docs/VMP_ROTATE_FLAGS.md](docs/VMP_ROTATE_FLAGS.md)
- [docs/VMP_ROTATE_FLAGS_EVIDENCE.json](docs/VMP_ROTATE_FLAGS_EVIDENCE.json)
- [src/common/bounded_dataflow.h](src/common/bounded_dataflow.h)
- [src/common/x86_abstract.h](src/common/x86_abstract.h)
- [src/ida_analysis/x86_analysis.cpp](src/ida_analysis/x86_analysis.cpp)
- [tests/ida_cfg_slices_probe.py](tests/ida_cfg_slices_probe.py)
- [tests/ida_dataflow_probe.py](tests/ida_dataflow_probe.py)
- [tests/ida_ownerless_dataflow_probe.py](tests/ida_ownerless_dataflow_probe.py)
- [tests/ida_rotate_probe.py](tests/ida_rotate_probe.py)
- [tests/run_native_dataflow.py](tests/run_native_dataflow.py)
- [tests/run_ownerless_dataflow.py](tests/run_ownerless_dataflow.py)
- [tests/run_rotate.py](tests/run_rotate.py)
- [tests/score_native_edge_benchmark.py](tests/score_native_edge_benchmark.py)
- [tests/vmp_corpus/rotate.Dockerfile](tests/vmp_corpus/rotate.Dockerfile)
- [tests/vmp_native/cfg_slices.S](tests/vmp_native/cfg_slices.S)
- [tests/vmp_native/cfg_slices_main.c](tests/vmp_native/cfg_slices_main.c)
- [tests/vmp_native/dataflow.S](tests/vmp_native/dataflow.S)
- [tests/vmp_native/dataflow_main.c](tests/vmp_native/dataflow_main.c)
- [tests/vmp_native/rotate.cpp](tests/vmp_native/rotate.cpp)
- [tests/vmp_native/rotate_asm.c](tests/vmp_native/rotate_asm.c)
- [tests/x86_abstract_tests.cpp](tests/x86_abstract_tests.cpp)

</details>



This page provides a high-level overview of the x86 abstract interpretation engine within Chernobog. This engine is crucial for analyzing x86 and x64 binaries by abstracting the concrete state of registers and flags into a lattice, enabling bounded dataflow analysis. It defines the core data structures for representing abstract values, such as flags and words, and the transfer functions that model the effects of x86 instructions on these abstract states. The system also handles complex operations like multiplication and sign-extension, and employs bounded dataflow to manage computational complexity.

The abstract interpretation framework is fundamental to Chernobog's ability to reason about program behavior without full emulation, especially for deobfuscation tasks. It allows the plugin to determine properties of values and flags at various program points, which is then used to inform further analysis and transformations.

For detailed information on specific aspects, refer to the child pages:
- [String/REP Instruction Memory Model](#2.1.1)
- [Flags, Conditions and Partial Results](#2.1.2)

Sources:
- [src/common/x86_abstract.h]()
- [src/common/bounded_dataflow.h]()
- [src/ida_analysis/x86_analysis.cpp]()
- [tests/x86_abstract_tests.cpp]()

## Abstract State Representation: Flags and Words

The x86 abstract interpretation engine uses two primary data structures to represent the abstract state: `Flags` and `Word`. These structures capture the knowledge about the CPU's flags and general-purpose registers, respectively.

### Flags Lattice

The `Flags` structure [src/common/x86_abstract.h:23-50]() represents the state of the x86 status flags (Carry, Parity, Auxiliary, Zero, Sign, Overflow). Each flag can be in one of three states: known-true, known-false, or unknown. This is achieved using two `uint8_t` members: `known` and `value`. A bit set in `known` indicates that the corresponding flag's value is known, and the actual value is stored in the `value` member. If a bit is not set in `known`, the flag's value is unknown.

The `join` operation for `Flags` [src/common/x86_abstract.h:28-32]() combines two abstract flag states. If a flag has different known values in the two states, it becomes unknown in the joined state. If it has the same known value, it retains that value. If one state knows a flag and the other doesn't, the joined state will only know it if the known value is consistent with the unknown state (which is always true for a single bit). The `forget` method [src/common/x86_abstract.h:34-37]() can explicitly mark flags as unknown, and `set` [src/common/x86_abstract.h:38-43]() and `get` [src/common/x86_abstract.h:44-49]() provide ways to manipulate and query flag states.

### Word Lattice

The `Word` structure [src/common/x86_abstract.h:159-214]() represents the abstract value of a register or memory location. Similar to `Flags`, it uses `uint64_t` members `known` and `value` to track which bits of a 64-bit word are known and their corresponding values. This allows for partial knowledge about a word, where some bits might be known constants while others are unknown.

The `join` operation for `Word` [src/common/x86_abstract.h:164-168]() combines two abstract word states. For each bit, if both states know the bit and they agree on its value, the joined state retains that knowledge. If they disagree, or if one state doesn't know the bit, the bit becomes unknown in the joined state. The `read` [src/common/x86_abstract.h:170-178]() and `write` [src/common/x86_abstract.h:180-200]() methods allow for reading and writing specific bit slices (e.g., 8-bit, 16-bit, 32-bit, 64-bit) with optional zero-extension for 32-bit writes on x64. `write_partial` [src/common/x86_abstract.h:202-214]() allows writing a partial word from another `Word` instance.

### Diagram: Abstract State Lattice

```mermaid
graph TD
    subgraph "Abstract State Lattice"
        A[("Top (Unknown)")] --> B(Flags: {CF:?, PF:?, ...})
        A --> C(Word: {bits:?, ...})

        B --> B1(Flags: {CF:0, PF:1, ...})
        B --> B2(Flags: {CF:1, PF:0, ...})

        C --> C1(Word: {0x1234????, ...})
        C --> C2(Word: {0x12345678, ...})

        B1 -- "join()" --> B_join(Flags: {CF:?, PF:?, ...})
        C1 -- "join()" --> C_join(Word: {0x1234????, ...})

        B_join -- "forget(CF)" --> B_forget(Flags: {CF:?, PF:?, ...})
        C_join -- "write(8, 0, 0xAB)" --> C_write(Word: {0x123456AB, ...})
    end
```
Sources:
- [src/common/x86_abstract.h:23-50]()
- [src/common/x86_abstract.h:159-214]()

## Conditions and Transfer Functions

The abstract interpretation engine models the effects of x86 instructions on the abstract state. This involves defining `Condition` enums and transfer functions.

### Conditions

The `Condition` enum [src/common/x86_abstract.h:53-70]() enumerates the 16 architectural condition codes used by conditional jump, set-byte, and conditional move instructions (e.g., `overflow`, `equal`, `less`). The `evaluate_complete` function [src/common/x86_abstract.h:73-114]() determines the concrete boolean outcome of a condition given a concrete `uint8_t` flags value. The `evaluate` function [src/common/x86_abstract.h:116-131]() extends this to abstract `Flags` states, returning `std::nullopt` if the condition's outcome is unknown, or a `bool` if it's definitively true or false.

The `x86_condition` function [src/ida_analysis/x86_analysis.cpp:62-147]() maps IDA's internal instruction types (like `NN_jo`, `NN_seto`, `NN_cmovo`) to the Chernobog `x86_abstract::Condition` enum and specifies its usage context (branch, set_byte, conditional_move). This mapping is crucial for correctly interpreting conditional instructions.

For more details on flags and conditions, see [Flags, Conditions and Partial Results](#2.1.2).

### Transfer Functions for Words

The `x86_abstract.h` header defines several inline functions that act as transfer functions for `Word` values, modeling common x86 operations:
- `and_constant` [src/common/x86_abstract.h:218-232](): Applies a bitwise AND with a constant to a `Word`.
- `or_constant` [src/common/x86_abstract.h:236-238](): Applies a bitwise OR with a constant.
- `xor_constant` [src/common/x86_abstract.h:242-256](): Applies a bitwise XOR with a constant.
- `add_constant` [src/common/x86_abstract.h:260-274](): Adds a constant to a `Word`.
- `sub_constant` [src/common/x86_abstract.h:278-292](): Subtracts a constant from a `Word`.
- `negate` [src/common/x86_abstract.h:296-309](): Negates a `Word`.
- `multiply_constant` [src/common/x86_abstract.h:313-327](): Multiplies a `Word` by a constant.
- `sign_extend` [src/common/x86_abstract.h:331-345](): Sign-extends a `Word` from a smaller bit width.
- `zero_extend` [src/common/x86_abstract.h:349-363](): Zero-extends a `Word` from a smaller bit width.
- `shift_left` [src/common/x86_abstract.h:367-381](): Performs a logical left shift.
- `shift_right` [src/common/x86_abstract.h:385-399](): Performs a logical right shift.
- `arithmetic_shift_right` [src/common/x86_abstract.h:403-417](): Performs an arithmetic right shift.
- `rotate_left` [src/common/x86_abstract.h:421-435](): Performs a left rotate.
- `rotate_right` [src/common/x86_abstract.h:439-453](): Performs a right rotate.

These functions operate on the `known` and `value` bits of the `Word` to maintain as much precision as possible while handling unknown bits conservatively. For example, if an operation involves an unknown bit, the result for that bit (and potentially others) might become unknown.

### Diagram: x86 Abstract Interpretation Core Components

```mermaid
graph TD
    subgraph "x86 Abstract Interpretation"
        A[("x86 Instruction")] --> B{Transfer Function}
        B --> C(Abstract State: Flags)
        B --> D(Abstract State: Word)

        C -- "evaluate(Condition)" --> E{Boolean Outcome}
        D -- "read(bits, offset)" --> F(Partial Word Value)
        D -- "write(bits, offset, value)" --> D

        subgraph "Transfer Functions (Examples)"
            TF1[and_constant]
            TF2[add_constant]
            TF3[sign_extend]
            TF4[shift_left]
        end

        B --> TF1
        B --> TF2
        B --> TF3
        B --> TF4
    end
```
Sources:
- [src/common/x86_abstract.h:53-70]()
- [src/common/x86_abstract.h:73-114]()
- [src/common/x86_abstract.h:116-131]()
- [src/common/x86_abstract.h:218-453]()
- [src/ida_analysis/x86_analysis.cpp:62-147]()

## Bounded Dataflow Analysis

The abstract interpretation engine utilizes a bounded dataflow analysis framework, defined in `bounded_dataflow.h`, to propagate abstract states through the control flow graph. This framework is designed to handle loops and complex control flow while ensuring termination and managing computational complexity.

The core component is `BoundedAlternatives` [src/common/bounded_dataflow.h:73-136](), a class that maintains a bounded set of possible abstract states. When the number of alternative states exceeds a predefined `Limit` (defaulting to 8), the alternatives are "widened" by joining them into a single, less precise state. This prevents the analysis from exploring an infinite number of paths or states, ensuring termination.

The `bounded_graph_inputs` function [src/common/bounded_dataflow.h:140-180]() performs the iterative dataflow analysis over a given control flow graph. It propagates abstract states (`State` template parameter, which would be a composite of `Flags` and `Word` in this context) through the graph, applying `Transfer` functions at each node. The analysis continues for a `round_limit` or until convergence.

The `FlowNode` [src/common/bounded_dataflow.h:14-18]() and `BackwardFlowSlice` [src/common/bounded_dataflow.h:20-25]() structures are used to represent the control flow graph and extract bounded slices for analysis. `backward_flow_slice` [src/common/bounded_dataflow.h:30-69]() extracts a subgraph of predecessors up to a `node_limit`, which is crucial for localized analysis.

This bounded approach is essential for practical application in a decompiler plugin, as it balances precision with performance.

Sources:
- [src/common/bounded_dataflow.h:14-18]()
- [src/common/bounded_dataflow.h:20-25]()
- [src/common/bounded_dataflow.h:30-69]()
- [src/common/bounded_dataflow.h:73-136]()
- [src/common/bounded_dataflow.h:140-180]()

## String and REP Instruction Memory Model

The abstract interpretation extends to modeling the behavior of x86 string and `REP` prefixed instructions (e.g., `rep movs`, `rep lods`, `rep scas`, `rep cmps`). These instructions involve iterating over memory, and their effects on memory and flags can be complex.

The `x86_string_memory.h` header (not fully shown but referenced in [src/ida_analysis/x86_analysis.cpp:4](), [tests/x86_abstract_tests.cpp:3]()) defines the abstract memory model for these operations. It accounts for the direction flag (`DF`), the repeat count (`RCX`/`ECX`), and the effects on source (`RSI`/`ESI`) and destination (`RDI`/`EDI`) pointers. The analysis aims to determine the post-conditions of these instructions, including the final values of registers and flags, and the contents of memory regions.

This is particularly challenging because the number of repetitions can be dynamic, and the memory accesses can be complex. The abstract interpretation provides a bounded model to reason about these effects, often by identifying cases where the repeat count is known or bounded, or where the memory accesses are disjoint or overlapping in a predictable way.

For a detailed discussion of the string and REP instruction memory model, refer to [String/REP Instruction Memory Model](#2.1.1).

Sources:
- [src/ida_analysis/x86_analysis.cpp:4]()
- [tests/x86_abstract_tests.cpp:3]()

---

# Page: String/REP Instruction Memory Model

# String/REP Instruction Memory Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_DIRECTION_FLAG_MEMORY.md](docs/VMP_DIRECTION_FLAG_MEMORY.md)
- [docs/VMP_DIRECTION_FLAG_MEMORY_EVIDENCE.json](docs/VMP_DIRECTION_FLAG_MEMORY_EVIDENCE.json)
- [docs/VMP_LODS_LOCAL_LOADS.md](docs/VMP_LODS_LOCAL_LOADS.md)
- [docs/VMP_LODS_LOCAL_LOADS_EVIDENCE.json](docs/VMP_LODS_LOCAL_LOADS_EVIDENCE.json)
- [docs/VMP_MOVS_FLAGS.md](docs/VMP_MOVS_FLAGS.md)
- [docs/VMP_MOVS_LOCAL_MEMORY.md](docs/VMP_MOVS_LOCAL_MEMORY.md)
- [docs/VMP_MOVS_LOCAL_MEMORY_EVIDENCE.json](docs/VMP_MOVS_LOCAL_MEMORY_EVIDENCE.json)
- [docs/VMP_REPEAT_INDEX_POSTCONDITIONS.md](docs/VMP_REPEAT_INDEX_POSTCONDITIONS.md)
- [docs/VMP_REPEAT_INDEX_POSTCONDITIONS_EVIDENCE.json](docs/VMP_REPEAT_INDEX_POSTCONDITIONS_EVIDENCE.json)
- [docs/VMP_REP_COMPARE_BOUNDED.md](docs/VMP_REP_COMPARE_BOUNDED.md)
- [docs/VMP_REP_COMPARE_BOUNDED_CAPTURE.json.gz](docs/VMP_REP_COMPARE_BOUNDED_CAPTURE.json.gz)
- [docs/VMP_REP_COMPARE_BOUNDED_EVIDENCE.json](docs/VMP_REP_COMPARE_BOUNDED_EVIDENCE.json)
- [docs/VMP_REP_LODS_BOUNDED.md](docs/VMP_REP_LODS_BOUNDED.md)
- [docs/VMP_REP_LODS_BOUNDED_EVIDENCE.json](docs/VMP_REP_LODS_BOUNDED_EVIDENCE.json)
- [docs/VMP_REP_MOVS_COUNT.md](docs/VMP_REP_MOVS_COUNT.md)
- [docs/VMP_STACK_TOP_STORES.md](docs/VMP_STACK_TOP_STORES.md)
- [docs/VMP_STRING_IO_FLAGS.md](docs/VMP_STRING_IO_FLAGS.md)
- [docs/VMP_STRING_REPEAT_COUNT.md](docs/VMP_STRING_REPEAT_COUNT.md)
- [docs/VMP_STRING_REPEAT_COUNT_EVIDENCE.json](docs/VMP_STRING_REPEAT_COUNT_EVIDENCE.json)
- [src/common/x86_string_memory.h](src/common/x86_string_memory.h)
- [tests/ida_direction_probe.py](tests/ida_direction_probe.py)
- [tests/ida_rep_compare_bounded_probe.py](tests/ida_rep_compare_bounded_probe.py)
- [tests/ida_rep_lods_bounded_probe.py](tests/ida_rep_lods_bounded_probe.py)
- [tests/ida_repeat_indices_probe.py](tests/ida_repeat_indices_probe.py)
- [tests/vmp_native/direction.S](tests/vmp_native/direction.S)
- [tests/vmp_native/direction_main.c](tests/vmp_native/direction_main.c)
- [tests/vmp_native/rep_lods_bounded.S](tests/vmp_native/rep_lods_bounded.S)
- [tests/vmp_native/rep_lods_bounded_main.c](tests/vmp_native/rep_lods_bounded_main.c)
- [tests/vmp_native/repeat_indices.S](tests/vmp_native/repeat_indices.S)
- [tests/vmp_native/repeat_indices_main.c](tests/vmp_native/repeat_indices_main.c)

</details>



This page details the implementation of bounded modeling for x86 string and `REP` instructions (`MOVS`, `LODS`, `SCAS`, `CMPS`) within the Chernobog static analysis framework. It covers how the direction flag is handled and the postconditions for repeat indices. The core logic resides in `x86_string_memory.h` [src/common/x86_string_memory.h:1-160]().

## Purpose and Scope

The primary purpose of this module is to accurately model the memory effects and register postconditions of x86 string manipulation instructions, especially when prefixed with `REP`. These instructions (`REP MOVS`, `REP LODS`, `REP SCAS`, `REP CMPS`) involve iterating over memory regions, and their behavior is influenced by the count register (`RCX`/`ECX`) and the direction flag (`DF`). The analysis is bounded to a finite number of repetitions to ensure tractability while still providing meaningful insights into the instruction's effects. This bounded modeling allows Chernobog to prove facts about memory accesses, register values, and control flow that would otherwise remain unresolved.

## Repeat Counts and Direction Flag Modeling

The `RepeatCounts` struct [src/common/x86_string_memory.h:11-15]() is used to represent a finite set of possible repeat counts. The `repeat_counts` function [src/common/x86_string_memory.h:17-31]() takes a `Word` (abstract representation of a register value) and the address size, then enumerates all possible concrete repeat counts up to a maximum of 8. This bound is a pragmatic choice to limit the combinatorial explosion of possible execution paths while still covering common small loop counts.

The direction flag (`DF`) determines whether string operations increment or decrement the source and destination pointers. When the `DF` is unknown, the analysis considers both forward (`CLD`) and backward (`STD`) execution paths. The `repeat_index` function [src/common/x86_string_memory.h:38-64]() calculates the common bits of the final index register (e.g., `RSI`, `RDI`) across all compatible repeat counts and `DF` values.

### RepeatCounts Structure and Derivation

The `RepeatCounts` structure stores an array of `unsigned` values and a `size` indicating how many valid counts are present.
The `repeat_counts` function determines these values:
1. It masks the `count.known` and `count.value` with the `address_bits` to ensure relevance to the current architecture.
2. It calculates `largest`, the maximum possible count given the known bits.
3. If `largest` exceeds 8, it returns `std::nullopt`, indicating that the count is too large to be finitely concretized within the chosen bound.
4. Otherwise, it iterates from 0 to `largest`, adding any `i` that is consistent with the `count.known` and `count.value` to the `result.values` array.

```mermaid
graph TD
    A[Word count, unsigned address_bits] --> B{address_bits != 32/64?};
    B -- Yes --> C[Return std::nullopt];
    B -- No --> D[mask = mask(address_bits)];
    D --> E[known = count.known & mask];
    E --> F[fixed = count.value & known];
    F --> G[largest = fixed | (mask & ~known)];
    G --> H{largest > 8?};
    H -- Yes --> C;
    H -- No --> I[Initialize RepeatCounts result];
    I --> J{For i from 0 to largest};
    J --> K{Is (i & known) == fixed?};
    K -- Yes --> L[Add i to result.values, increment result.size];
    K -- No --> J;
    L --> J;
    J -- End --> M[Return result];
```
**Figure 1: `repeat_counts` Data Flow**
Sources: [src/common/x86_string_memory.h:11-31]()

## StringRepeat Structure and Memory Modeling

The `StringRepeat` struct [src/common/x86_string_memory.h:66-74]() encapsulates the parameters for a string instruction:
- `address_bits`: The address size (e.g., 32 or 64).
- `element_bytes`: The size of each element being moved/compared (1, 2, 4, or 8 bytes).
- `move`: A boolean indicating if it's a `MOVS` instruction (reads from source before writing to destination).
- `destination`, `source`, `accumulator`: Optional concrete addresses or values for `RDI`, `RSI`, and `RAX`/`EAX` respectively.
- `reverse`: An optional boolean indicating the direction flag state (`true` for `STD`, `false` for `CLD`). `std::nullopt` means the `DF` is unknown.

The `repeat_string_memory` template function [src/common/x86_string_memory.h:81-159]() is the core of the memory modeling. It simulates the execution of a `REP` string instruction for all compatible repeat counts and direction flag values. It takes a `StringMemory` (a `std::map<uint64_t, uint8_t>`) representing the current memory state, the `Word` count, and the `StringRepeat` parameters. It also accepts `Readable` and `Writable` function objects to validate memory accesses.

For each combination of repeat count and direction:
1. It initializes a `state` memory map from the input `memory`.
2. It iterates `c` times (where `c` is the current repeat count).
3. In each iteration, it calculates the `destination` address based on the initial `destination`, `offset`, and `element_bytes`.
4. It validates the `destination` for writability using the `writable` callback. If validation fails, the entire domain is rejected.
5. If it's a `MOVS` instruction and a `source` is provided, it attempts to load `element_bytes` from the `source` address. This load uses the current `state` memory map, reflecting the "reads before writes" behavior of `MOVS`.
6. The loaded value (or `accumulator` for `LODS`/`STOS`) is then written to the `destination` in the `state` memory map. Unknown payloads erase the destination footprint.
7. After all iterations for a given count and direction, the resulting `state` is joined with a `common` memory map. The `common` map retains only those memory locations and values that are identical across all simulated paths.

```mermaid
graph TD
    A[StringMemory& memory, Word count, StringRepeat repeat] --> B{repeat_counts(count, address_bits) is null?};
    B -- Yes --> C[Return false];
    B -- No --> D{bytes invalid or memory.size() > 128?};
    D -- Yes --> C;
    D -- No --> E{count is 0?};
    E -- Yes --> F[Return true];
    E -- No --> G{destination invalid?};
    G -- Yes --> C;
    G -- No --> H[Initialize StringMemory common, first = true];
    H --> I{For each c in counts};
    I --> J{For each reverse in {0, 1}};
    J --> K{If repeat.reverse is set and doesn't match reverse, continue};
    K --> L[state = memory];
    L --> M{For i from 0 to c-1};
    M --> N[Calculate destination address];
    N --> O{writable(destination, bytes) fails?};
    O -- Yes --> C;
    O -- No --> P[Determine value to write (from source for MOVS, accumulator otherwise)];
    P --> Q[Write value to state memory];
    Q --> M;
    M -- End --> R{If first};
    R -- Yes --> S[common = state, first = false];
    R -- No --> T[Join state into common (intersecting identical entries)];
    S --> J;
    T --> J;
    J -- End --> U[memory = common];
    U --> V[Return true];
```
**Figure 2: `repeat_string_memory` Data Flow**
Sources: [src/common/x86_string_memory.h:81-159]()

### Bounded Analysis and Limitations

The analysis is bounded by several factors:
- **Repeat Count:** The `repeat_counts` function limits the maximum concrete repeat count to 8 [src/common/x86_string_memory.h:25](). This is a heuristic to manage complexity.
- **Memory Map Size:** The `StringMemory` map is limited to 128 entries [src/common/x86_string_memory.h:87](). If it exceeds this, the oldest entry is erased. This prevents unbounded growth of the memory model.
- **First-Use Comparisons:** For `REP` comparison instructions (`SCAS`, `CMPS`), the analysis replays up to 128 first-use comparisons [docs/VMP_REP_COMPARE_BOUNDED.md:12]().
- **Address Wraparound:** The transfer does not model address wraparound [docs/VMP_REP_COMPARE_BOUNDED.md:87](). Addresses crossing arithmetic bounds cause abstention.

These bounds are crucial for ensuring the tractability of the static analysis. While they might lead to abstention for complex or very long string operations, they allow for precise modeling of common, smaller-scale uses.

## Postconditions and Evidence

The goal of this modeling is to establish postconditions for registers and memory after `REP` string instructions. This includes:
- **Repeat Index Postconditions:** The `repeat_index` function [src/common/x86_string_memory.h:38-64]() determines the common bits of the final index register (e.g., `RSI`, `RDI`) across all possible execution paths. This is critical for understanding where the pointers end up after the operation.
- **Count Register (`RCX`/`ECX`) Postconditions:** For `REP MOVS` and `REP LODS` with natural address size, the count register is set to zero on normal completion [docs/VMP_REP_MOVS_COUNT.md:8](), [docs/VMP_REP_LODS_BOUNDED.md:17](). This is a significant fact that can prove targets even when the incoming count is unknown.
- **Memory State:** The `repeat_string_memory` function updates the `StringMemory` to reflect the common state of memory after the operation.
- **Flags:** For `MOVS` and `LODS`, status flags are generally preserved [docs/VMP_STRING_IO_FLAGS.md:17](), [docs/VMP_MOVS_FLAGS.md:13](). For `SCAS` and `CMPS`, flags are updated based on the final comparison [docs/VMP_REP_COMPARE_BOUNDED.md:9]().

### Example: `REP LODS` Bounded Analysis

The `VMP_REP_LODS_BOUNDED.md` document describes the bounded analysis for `REP LODS`.
- It enumerates every compatible count from zero through eight and both compatible direction-flag values for natural-address-size long-mode `REP LODS` [docs/VMP_REP_LODS_BOUNDED.md:10]().
- It verifies every accessed address for readability and against arithmetic wraparound [docs/VMP_REP_LODS_BOUNDED.md:13]().
- The final loaded element's value comes only from bytes written in the bounded local replay [docs/VMP_REP_LODS_BOUNDED.md:14]().
- The resulting accumulator words are joined across all count and direction alternatives [docs/VMP_REP_LODS_BOUNDED.md:15]().
- The `RCX` register is set to zero on normal completion, and `RSI` values are joined [docs/VMP_REP_LODS_BOUNDED.md:17]().

The `tests/vmp_native/rep_lods_bounded.S` [tests/vmp_native/rep_lods_bounded.S:1-151]() assembly fixture and `tests/ida_rep_lods_bounded_probe.py` [tests/ida_rep_lods_bounded_probe.py:1-204]() probe are used to verify this behavior. For instance, `_rep_lods_two_forward` [tests/vmp_native/rep_lods_bounded.S:4-14]() and `_rep_lods_three_reverse` [tests/vmp_native/rep_lods_bounded.S:18-30]() test forward and reverse byte reads, respectively. `_rep_lods_unknown_df` [tests/vmp_native/rep_lods_bounded.S:34-45]() tests scenarios where the direction flag is initially unknown.

```mermaid
graph TD
    A[REP LODS Instruction] --> B{Determine Repeat Count (RCX/ECX)};
    B --> C{Determine Direction Flag (DF)};
    C --> D{Enumerate (Count, DF) pairs <= 8 iterations};
    D --> E[Simulate each (Count, DF) path];
    E --> F[For each iteration:];
    F --> G[Calculate Source Address (RSI/ESI)];
    G --> H{Is Source Address readable and within bounds?};
    H -- No --> I[Path abstains];
    H -- Yes --> J[Load Element from Memory];
    J --> K[Update Accumulator (RAX/EAX)];
    K --> L[Update Source Address (RSI/ESI)];
    F --> F;
    E --> M[Collect final Accumulator and RSI values for path];
    M --> N[Join Accumulator values across all paths];
    N --> O[Join RSI values across all paths];
    O --> P[Set RCX/ECX to zero];
    P --> Q[Output: Final Accumulator, RSI, RCX, and unchanged Flags];
```
**Figure 3: `REP LODS` Bounded Analysis Flow**
Sources: [docs/VMP_REP_LODS_BOUNDED.md:10-18](), [src/common/x86_string_memory.h:38-64](), [src/common/x86_string_memory.h:81-159]()

## Key Functions and Classes

- `chernobog::x86_abstract::RepeatCounts` [src/common/x86_string_memory.h:11-15](): A struct to hold a finite set of possible repeat counts.
- `chernobog::x86_abstract::repeat_counts(const Word &count, unsigned address_bits)` [src/common/x86_string_memory.h:17-31](): Calculates the possible concrete repeat counts given an abstract `Word` and address size, bounded to a maximum of 8.
- `chernobog::x86_abstract::StringMemory` [src/common/x86_string_memory.h:33](): A `std::map<uint64_t, uint8_t>` representing the memory state.
- `chernobog::x86_abstract::repeat_index(const Word &count, std::optional<uint64_t> index, unsigned address_bits, unsigned element_bytes, std::optional<bool> reverse)` [src/common/x86_string_memory.h:38-64](): Determines the common bits of the final index register after a `REP` string operation, considering all compatible counts and direction flag values.
- `chernobog::x86_abstract::StringRepeat` [src/common/x86_string_memory.h:66-74](): A struct to configure the parameters for a `REP` string instruction simulation.
- `chernobog::x86_abstract::repeat_string_memory(StringMemory &memory, const Word &count, const StringRepeat &repeat, Readable readable, Writable writable)` [src/common/x86_string_memory.h:81-159](): The main template function that simulates `REP` string operations, updating the memory state and joining results across different execution paths.

Sources: [src/common/x86_string_memory.h:1-160]()

---

# Page: Flags, Conditions and Partial Results

# 2.1.2. Flags, Conditions and Partial Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_ACCUMULATOR_EXTENSIONS.md](docs/VMP_ACCUMULATOR_EXTENSIONS.md)
- [docs/VMP_ACCUMULATOR_EXTENSIONS_EVIDENCE.json](docs/VMP_ACCUMULATOR_EXTENSIONS_EVIDENCE.json)
- [docs/VMP_CONDITION_LIFECYCLE.md](docs/VMP_CONDITION_LIFECYCLE.md)
- [docs/VMP_CONDITION_LIFECYCLE_EVIDENCE.json](docs/VMP_CONDITION_LIFECYCLE_EVIDENCE.json)
- [docs/VMP_MULTIPLY_FLAGS.md](docs/VMP_MULTIPLY_FLAGS.md)
- [docs/VMP_MULTIPLY_FLAGS_EVIDENCE.json](docs/VMP_MULTIPLY_FLAGS_EVIDENCE.json)
- [docs/VMP_PARTIAL_LOGIC.md](docs/VMP_PARTIAL_LOGIC.md)
- [docs/VMP_PARTIAL_LOGIC_CAPTURE.json.gz](docs/VMP_PARTIAL_LOGIC_CAPTURE.json.gz)
- [docs/VMP_PARTIAL_STATUS.md](docs/VMP_PARTIAL_STATUS.md)
- [docs/VMP_PARTIAL_STATUS_CAPTURE.json.gz](docs/VMP_PARTIAL_STATUS_CAPTURE.json.gz)
- [docs/VMP_RELATIONAL_CONDITIONS.md](docs/VMP_RELATIONAL_CONDITIONS.md)
- [docs/VMP_RELATIONAL_CONDITIONS_EVIDENCE.json](docs/VMP_RELATIONAL_CONDITIONS_EVIDENCE.json)
- [docs/VMP_UNDEFINED_ENCODING.md](docs/VMP_UNDEFINED_ENCODING.md)
- [docs/VMP_UNDEFINED_ENCODING_CAPTURE.json.gz](docs/VMP_UNDEFINED_ENCODING_CAPTURE.json.gz)
- [docs/VMP_UNDEFINED_ENCODING_EVIDENCE.json](docs/VMP_UNDEFINED_ENCODING_EVIDENCE.json)
- [docs/VMP_UNDEFINED_RESULTS.md](docs/VMP_UNDEFINED_RESULTS.md)
- [docs/VMP_UNDEFINED_RESULTS_CAPTURE.json.gz](docs/VMP_UNDEFINED_RESULTS_CAPTURE.json.gz)
- [docs/VMP_UNDEFINED_RESULTS_EVIDENCE.json](docs/VMP_UNDEFINED_RESULTS_EVIDENCE.json)
- [src/vm/native_undefined.hpp](src/vm/native_undefined.hpp)
- [tests/ida_branch_feasibility_probe.py](tests/ida_branch_feasibility_probe.py)
- [tests/ida_condition_lifecycle_probe.py](tests/ida_condition_lifecycle_probe.py)
- [tests/ida_multiply_probe.py](tests/ida_multiply_probe.py)
- [tests/ida_partial_logic_probe.py](tests/ida_partial_logic_probe.py)
- [tests/ida_partial_status_probe.py](tests/ida_partial_status_probe.py)
- [tests/ida_relational_conditions_probe.py](tests/ida_relational_conditions_probe.py)
- [tests/ida_sign_extension_probe.py](tests/ida_sign_extension_probe.py)
- [tests/native_undefined_encoding_replay.cpp](tests/native_undefined_encoding_replay.cpp)
- [tests/run_branch_feasibility.py](tests/run_branch_feasibility.py)
- [tests/run_condition_lifecycle.py](tests/run_condition_lifecycle.py)
- [tests/run_multiply.py](tests/run_multiply.py)
- [tests/run_relational_conditions.py](tests/run_relational_conditions.py)
- [tests/run_sign_extension.py](tests/run_sign_extension.py)
- [tests/verify_native_undefined_encoding.py](tests/verify_native_undefined_encoding.py)
- [tests/verify_partial_logic_archive.py](tests/verify_partial_logic_archive.py)
- [tests/verify_partial_status_archive.py](tests/verify_partial_status_archive.py)
- [tests/vmp_native/multiply.cpp](tests/vmp_native/multiply.cpp)
- [tests/vmp_native/multiply_asm.c](tests/vmp_native/multiply_asm.c)
- [tests/vmp_native/partial_logic.S](tests/vmp_native/partial_logic.S)
- [tests/vmp_native/partial_logic_main.c](tests/vmp_native/partial_logic_main.c)
- [tests/vmp_native/partial_status.S](tests/vmp_native/partial_status.S)
- [tests/vmp_native/partial_status_main.c](tests/vmp_native/partial_status_main.c)
- [tests/vmp_native/sign_extension.c](tests/vmp_native/sign_extension.c)
- [tests/vmp_native/sign_extension_asm.c](tests/vmp_native/sign_extension_asm.c)

</details>



This page details how Chernobog handles CPU flags, evaluates relational conditions, determines branch feasibility, and encodes partial or undefined results during x86 abstract interpretation. It covers the implementation of per-flag facts, the mechanisms for deriving relational conditions, and how the system manages the propagation of uncertainty.

## Per-Flag Facts and Relational Conditions

Chernobog's x86 abstract interpretation engine tracks the state of individual CPU flags (like ZF, SF, PF, CF, OF, AF) to enable precise analysis of conditional operations. This is crucial for understanding control flow and data dependencies in obfuscated binaries. The system derives these flag states from the results of arithmetic and logical operations, even when only partial information about the operands is available.

For example, the `docs/VMP_PARTIAL_STATUS.md` document describes how the system determines the state of ZF (Zero Flag), SF (Sign Flag), and PF (Parity Flag) from partially known logical results.
- ZF is considered false if any known bit in the result is non-zero. It's true if all bits are known zero. Otherwise, it remains unknown [docs/VMP_PARTIAL_STATUS.md:10-11]().
- SF equals the sign bit if that bit is known [docs/VMP_PARTIAL_STATUS.md:12]().
- PF equals the even parity of the low byte if all eight low bits are known [docs/VMP_PARTIAL_STATUS.md:13]().

These rules are applied after register transfers for instructions like `AND`, `OR`, and `XOR` [docs/VMP_PARTIAL_STATUS.md:15](). The `TEST reg, immediate` instruction applies the immediate mask to a copy of the source, while `TEST reg, reg` reads the slice without writing it [docs/VMP_PARTIAL_STATUS.md:16-17](). CF and OF are cleared, and AF remains unknown [docs/VMP_PARTIAL_STATUS.md:18-19]().

The `tests/vmp_native/partial_status.S` assembly code provides native fixtures for testing these partial status flag derivations. For instance, `ps_or_nonzero` [tests/vmp_native/partial_status.S:25-28]() and `ps_or_sign` [tests/vmp_native/partial_status.S:30-33]() demonstrate how `OR` operations can fix the nonzero and sign flags, respectively.

The `tests/ida_relational_conditions_probe.py` script is used to verify the universal condition facts and their revocation. It defines various test cases for relational conditions, such as `be_true`, `a_false`, `l_true`, etc., across different instruction families like `branch`, `set`, `move`, and `memory` [tests/ida_relational_conditions_probe.py:38-40](). The `verify` function in this script checks if the scalar condition is admitted, if the literal predicate oracle is correct, and if the universal basis is correctly identified [tests/ida_relational_conditions_probe.py:144-176]().

### Relational Condition Verification Flow

The verification process for relational conditions involves several steps:

1.  **Symbol Resolution**: The `symbol` function [tests/ida_relational_conditions_probe.py:63-68]() resolves the address of fixture symbols in the IDA database.
2.  **API Call**: The `api` function [tests/ida_relational_conditions_probe.py:71-74]() calls Chernobog's IDC API functions (e.g., `chernobog_native_evidence` or `chernobog_native_region_facts`) to retrieve analysis results.
3.  **Function Restoration**: The `restore_owner` function [tests/ida_relational_conditions_probe.py:83-101]() ensures that the IDA database correctly identifies function boundaries and decodes instructions, especially for cases where auto-analysis might misclassify invalid instructions as data.
4.  **Inspection**: The `inspect_owner` function [tests/ida_relational_conditions_probe.py:104-125]() identifies the relevant conditional instruction (e.g., `setcc`, `cmovcc`, or conditional jump) within the function.
5.  **Verification Logic**: The `verify` function [tests/ida_relational_conditions_probe.py:144-201]() then checks various properties of the analysis results, such as:
    *   **Scalar condition admission**: Whether the condition is recognized and processed.
    *   **Literal predicate oracle**: Whether the derived truth value (true/false) matches the expected outcome.
    *   **Universal basis**: Whether the condition's basis is correctly identified as "universal-alternatives" and not widened.
    *   **Flag knowledge**: Whether no common decisive bits are fabricated for the flags involved.
    *   **Dependency coverage**: For owned code, whether the original graph dependencies are covered.
    *   **Branch publication**: For branch instructions, whether the exact target is published.
    *   **Byte assignment**: For `setcc` instructions, whether the correct byte value and width are assigned.

```mermaid
graph TD
    A[Start] --> B{Resolve Fixture Symbol};
    B --> C{Call Chernobog IDC API};
    C --> D{Restore Function Ownership in IDA};
    D --> E{Inspect Conditional Instruction};
    E --> F{Verify Scalar Condition Admission};
    F --> G{Verify Literal Predicate Oracle};
    G --> H{Verify Universal Basis};
    H --> I{Verify Flag Knowledge};
    I --> J{Verify Dependency Coverage (Owned)};
    J --> K{Verify Branch Publication (Branches)};
    K --> L{Verify Byte Assignment (SETcc)};
    L --> M[End Verification];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
**Relational Condition Verification Flow**
Sources: [tests/ida_relational_conditions_probe.py:63-68](), [tests/ida_relational_conditions_probe.py:71-74](), [tests/ida_relational_conditions_probe.py:83-101](), [tests/ida_relational_conditions_probe.py:104-125](), [tests/ida_relational_conditions_probe.py:144-201]()

## Branch Feasibility

Branch feasibility analysis determines which paths in a conditional branch are possible given the current abstract state. Chernobog uses this to prune infeasible paths, simplifying the control flow graph and focusing analysis on relevant code.

The `tests/ida_branch_feasibility_probe.py` script compares universal branch filtering with independent literal destinations. It defines various conditional branch cases, such as `bf_o_true`, `bf_no_false`, `bf_memory_true`, and `bf_stack_false` [tests/ida_branch_feasibility_probe.py:26-53]().

The `verify` function in this script checks:
*   **One current transfer**: Ensures that exactly one transfer is identified for the branch [tests/ida_branch_feasibility_probe.py:123-126]().
*   **Scalar admission**: Checks if the scalar condition is admitted [tests/ida_branch_feasibility_probe.py:135]().
*   **Independent destination**: Verifies that the target address matches the expected literal destination [tests/ida_branch_feasibility_probe.py:137-139]().
*   **Containing set**: Confirms that the target cover values include the expected labels [tests/ida_branch_feasibility_probe.py:150-153]().
*   **Complete normal-completion scope**: Asserts that the target cover is complete, has no unknown inputs, and its scope description is accurate [tests/ida_branch_feasibility_probe.py:154-159]().
*   **Current supporting bytes**: Checks if the supporting bytes for the target cover are correctly identified and match the actual instruction bytes [tests/ida_branch_feasibility_probe.py:160-168]().
*   **Balanced transfer pair**: For unique transfers, verifies that the stack delta is zero [tests/ida_branch_feasibility_probe.py:171]().
*   **Original code retention**: For owned code, ensures that all original code is retained as dependencies [tests/ida_branch_feasibility_probe.py:172-175]().
*   **Exact source basis**: Identifies the basis of the target (e.g., "stack-definition", "memory-definition", "register-definition") [tests/ida_branch_feasibility_probe.py:176-180]().

The `mutations` function [tests/ida_branch_feasibility_probe.py:190-214]() demonstrates how patching an instruction (e.g., changing `AND` to `LOCK TEST`) immediately revokes old proofs and triggers recomputation of new ones, highlighting the dynamic nature of the analysis.

## Partial Status and Logic

Chernobog's abstract interpretation can handle situations where only partial information about data is available. This is particularly important for obfuscated code where values might be partially known or derived from complex operations.

The `docs/VMP_PARTIAL_LOGIC.md` document describes how the system handles status flags from partially known logical results. It highlights that the system can derive ZF, SF, and PF even when the entire result slice is not exact [docs/VMP_PARTIAL_LOGIC.md:3-4]().

The `tests/vmp_native/partial_logic.S` assembly code provides native fixtures for testing partial logic. For example, `pl_or_chain` and `pl_xor_chain` demonstrate how chained logical operations can still yield known flag states.

The `tests/ida_partial_status_probe.py` script inspects live partial-result status facts in fresh x86 IDA databases. It defines `POSITIVE` cases where partial status proofs are expected (e.g., `ps_or_nonzero`, `ps_and_sign`) and `NEGATIVE` cases where they are not (e.g., `ps_or_unknown`, `ps_test_unknown`) [tests/ida_partial_status_probe.py:19-29](). The `inspect` function [tests/ida_partial_status_probe.py:40-43]() calls `chernobog_native_evidence` to retrieve the analysis results. The script then verifies that the expected number of `setcc-value` proofs with `native-proof` truth and `fresh` status are found [tests/ida_partial_status_probe.py:73-82]().

```mermaid
graph TD
    A[Instruction Execution] --> B{Partial Result Generated};
    B --> C{Evaluate ZF};
    B --> D{Evaluate SF};
    B --> E{Evaluate PF};
    C{ZF} --> C1{Known Non-Zero Bits?};
    C1 -- Yes --> C2[ZF = False];
    C1 -- No --> C3{All Bits Known Zero?};
    C3 -- Yes --> C4[ZF = True];
    C3 -- No --> C5[ZF = Unknown];
    D{SF} --> D1{Sign Bit Known?};
    D1 -- Yes --> D2[SF = Sign Bit];
    D1 -- No --> D3[SF = Unknown];
    E{PF} --> E1{All Low 8 Bits Known?};
    E1 -- Yes --> E2[PF = Even Parity];
    E1 -- No --> E3[PF = Unknown];
    C2 --> F[Propagate Flag State];
    C4 --> F;
    C5 --> F;
    D2 --> F;
    D3 --> F;
    E2 --> F;
    E3 --> F;
```
**Partial Flag Derivation Flow**
Sources: [docs/VMP_PARTIAL_STATUS.md:10-13]()

## Undefined Results Encoding

Chernobog explicitly handles undefined results to prevent incorrect conclusions from propagating through the analysis. This is crucial for maintaining the soundness of the abstract interpretation.

The `src/vm/native_undefined.hpp` header defines structures and functions for managing undefined effects and slices.
*   `NativeUndefinedEffect` [src/vm/native_undefined.hpp:36-46]() describes the effects of an instruction, including which registers and flags are read, written, replaced, or become undefined.
*   `NativeUndefinedStep` [src/vm/native_undefined.hpp:47-50]() combines an `NativeUndefinedEffect` with the state of unknown registers and flags.
*   `NativeUndefinedSlice` [src/vm/native_undefined.hpp:51-55]() represents a sequence of `NativeUndefinedStep`s.

The `certify_native_undefined_slice` function [src/vm/native_undefined.hpp:67-137]() is a core component for certifying slices of instructions where undefined values are tracked. It takes an entry point, a destination register, and a `decode` function (which provides `NativeUndefinedEffect` for each instruction) to build a `NativeUndefinedSlice`. This function ensures that:
*   The first instruction is a specific `BSWAP16` encoding [src/vm/native_undefined.hpp:62-63]().
*   The `decode` function completely describes every subsequent effect and rejects control choices, traps, and unrepresented state [src/vm/native_undefined.hpp:63-64]().
*   Undefined GPR values only influence private register/flag intermediates and never an address, memory write, control decision, or surviving output [src/vm/native_undefined.hpp:34-35]().

The `native_undefined_encoding_supported` function [src/vm/native_undefined.hpp:13-31]() checks if a given instruction encoding is supported for undefined effect inventory. It filters out complex or unsupported opcodes and prefixes to ensure the analysis remains bounded and sound.

The `docs/VMP_UNDEFINED_RESULTS.md` document further elaborates on the encoding of undefined results. It states that the system tracks the propagation of undefined values through registers and flags. For example, if a register involved in an operation is undefined, the result of that operation might also become undefined, or certain flags might become unknown.

```mermaid
graph TD
    A[Instruction Bytes] --> B{native_undefined_encoding_supported};
    B -- Supported --> C{decode(pc) -> NativeUndefinedEffect};
    C --> D{certify_native_undefined_slice};
    D -- Valid Slice --> E[NativeUndefinedSlice];
    D -- Invalid Slice --> F[Empty Slice / Error];

    subgraph NativeUndefinedEffect
        G[address]
        H[next]
        I[bytes]
        J[reads]
        K[writes]
        L[replaces]
        M[undefined_registers]
        N[nondeterministic_registers]
        O[addresses]
        P[observable]
        Q[flag_reads]
        R[flag_writes]
        S[flag_constants]
        T[flag_undefined]
        U[conditional]
        V[may_preserve_flags]
    end

    C --> G; C --> H; C --> I; C --> J; C --> K; C --> L; C --> M; C --> N; C --> O; C --> P; C --> Q; C --> R; C --> S; C --> T; C --> U; C --> V;
```
**Undefined Results Encoding Flow**
Sources: [src/vm/native_undefined.hpp:13-31](), [src/vm/native_undefined.hpp:36-46](), [src/vm/native_undefined.hpp:67-137]()

---

# Page: Instruction Classifiers and Get-PC Recovery

# Instruction Classifiers and Get-PC Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_BRANCH_FEASIBILITY.md](docs/VMP_BRANCH_FEASIBILITY.md)
- [docs/VMP_BRANCH_FEASIBILITY_EVIDENCE.json](docs/VMP_BRANCH_FEASIBILITY_EVIDENCE.json)
- [docs/VMP_GET_PC.md](docs/VMP_GET_PC.md)
- [docs/VMP_GET_PC32_BLOCK_END.md](docs/VMP_GET_PC32_BLOCK_END.md)
- [docs/VMP_GET_PC32_EXECUTION.md](docs/VMP_GET_PC32_EXECUTION.md)
- [docs/VMP_GET_PC32_REJECTIONS.md](docs/VMP_GET_PC32_REJECTIONS.md)
- [docs/VMP_PUSH_IMMEDIATE_PROOFS.md](docs/VMP_PUSH_IMMEDIATE_PROOFS.md)
- [docs/VMP_PUSH_IMMEDIATE_PROOFS_EVIDENCE.json](docs/VMP_PUSH_IMMEDIATE_PROOFS_EVIDENCE.json)
- [docs/VMP_RET_IMM16_STACK_TRANSFER.md](docs/VMP_RET_IMM16_STACK_TRANSFER.md)
- [docs/VMP_RET_IMM16_X64_RUNTIME_EVIDENCE.json](docs/VMP_RET_IMM16_X64_RUNTIME_EVIDENCE.json)
- [docs/VMP_TARGET_COVERS.md](docs/VMP_TARGET_COVERS.md)
- [docs/VMP_TARGET_COVERS_EVIDENCE.json](docs/VMP_TARGET_COVERS_EVIDENCE.json)
- [src/ida_analysis/get_pc_ida.cpp](src/ida_analysis/get_pc_ida.cpp)
- [src/ida_analysis/native_classifier.cpp](src/ida_analysis/native_classifier.cpp)
- [src/ida_analysis/native_classifier.hpp](src/ida_analysis/native_classifier.hpp)
- [src/ida_analysis/native_engine.cpp](src/ida_analysis/native_engine.cpp)
- [src/ida_analysis/x86_analysis.hpp](src/ida_analysis/x86_analysis.hpp)
- [tests/VMP_NATIVE.md](tests/VMP_NATIVE.md)
- [tests/core_tests.cpp](tests/core_tests.cpp)
- [tests/ida_get_pc32_smoke.py](tests/ida_get_pc32_smoke.py)
- [tests/ida_native_evidence_probe.py](tests/ida_native_evidence_probe.py)
- [tests/ida_native_proof_lifecycle_smoke.py](tests/ida_native_proof_lifecycle_smoke.py)
- [tests/ida_push_immediate32_probe.py](tests/ida_push_immediate32_probe.py)
- [tests/ida_ret_adjust_runtime_probe.py](tests/ida_ret_adjust_runtime_probe.py)
- [tests/ida_stack_transfer_smoke.py](tests/ida_stack_transfer_smoke.py)
- [tests/ida_target_cover_probe.py](tests/ida_target_cover_probe.py)
- [tests/run_target_cover.py](tests/run_target_cover.py)
- [tests/verify_get_pc32_baseline.py](tests/verify_get_pc32_baseline.py)
- [tests/verify_get_pc32_rejections.py](tests/verify_get_pc32_rejections.py)
- [tests/vmp_native/cover_controls.c](tests/vmp_native/cover_controls.c)
- [tests/vmp_native/cover_main.c](tests/vmp_native/cover_main.c)
- [tests/vmp_native/get_pc32_exec.S](tests/vmp_native/get_pc32_exec.S)
- [tests/vmp_native/get_pc32_rejections.S](tests/vmp_native/get_pc32_rejections.S)
- [tests/vmp_native/ret_adjust_runtime.S](tests/vmp_native/ret_adjust_runtime.S)

</details>



This page details the instruction classification mechanisms within Chernobog, focusing on how it identifies and analyzes specific instruction patterns related to program counter (PC) recovery and stack transfers. This includes the `native_classifier` module, `get_pc_ida` functions, and the handling of `PUSH`/`RET` stack transfers, `RET imm16` instructions, `PUSH` immediates, and target covers.

## Instruction Classification (`native_classifier`)

The `native_classifier` module provides IDA-independent instruction classification logic, allowing for semantic analysis of instruction sequences outside of IDA's direct influence. This independence facilitates testing and ensures consistent behavior across different IDA versions. The core classification is performed by the `classify_push_get_pc` and `classify_push_return` functions, which identify specific instruction patterns.

The `instruction_t` struct [src/ida_analysis/native_classifier.hpp:58-70]() represents a decoded instruction with various attributes like its address, size, kind (`instruction_kind_t`), destination and source registers (`register_slice_t`), immediate value, and target address. The `instruction_kind_t` enum [src/ida_analysis/native_classifier.hpp:33-54]() categorizes instructions into types such as `direct_call`, `indirect_jump`, `return_instruction`, `push_immediate`, and `adjust_stack_pointer_immediate`.

The `register_slice_t` struct [src/ida_analysis/native_classifier.hpp:21-30]() describes a portion of a register, including its ID, bit offset, and bit width. This is crucial for precisely tracking register modifications.

### `classify_push_get_pc`

This function identifies sequences of instructions that effectively implement a "get-PC" operation by pushing the return address onto the stack. It supports both 32-bit and 64-bit architectures.

For 32-bit mode, it looks for a single `PUSH immediate` instruction where the immediate value is the address of the instruction immediately following the `PUSH` [src/ida_analysis/native_classifier.cpp:124-127]().
For 64-bit mode, it expects a three-instruction sequence: `PUSH register`, `LEA register, [rip + offset]`, and `XCHG [rsp], register` [src/ida_analysis/native_classifier.cpp:131-141](). This sequence pushes a register, loads the PC-relative address into that register, and then exchanges the stack top (which contains the pushed register value) with the PC-relative address.

The `classify_push_get_pc` function [src/ida_analysis/native_classifier.hpp:134-135]() returns an `std::optional<push_get_pc_t>`, which includes the start and end addresses of the sequence, the materialized address value, stack delta, and a list of modeled stack accesses.

```mermaid
graph TD
    A[Input: Instruction Sequence] --> B{Mode: 32-bit or 64-bit?};
    B -- 32-bit --> C{Sequence Length == 1?};
    C -- Yes --> D{Instruction Kind: PUSH immediate?};
    D -- Yes --> E{Immediate == Next Instruction Address?};
    E -- Yes --> F[Output: push_get_pc_t (32-bit)];
    E -- No --> G[Output: std::nullopt];
    D -- No --> G;
    C -- No --> G;

    B -- 64-bit --> H{Sequence Length == 3?};
    H -- Yes --> I{1st: PUSH register?};
    I -- Yes --> J{2nd: LEA register, [rip + offset]?};
    J -- Yes --> K{3rd: XCHG [rsp], register?};
    K -- Yes --> L{Registers match?};
    L -- Yes --> M[Output: push_get_pc_t (64-bit)];
    L -- No --> G;
    K -- No --> G;
    J -- No --> G;
    I -- No --> G;
    H -- No --> G;
```
**Diagram 1: `classify_push_get_pc` Logic Flow**
Sources: [src/ida_analysis/native_classifier.hpp:134-135](), [src/ida_analysis/native_classifier.cpp:98-149]()

### `classify_push_return` (PUSH/RET Stack Transfers)

This function analyzes `PUSH` followed by `RET` instructions to identify stack-mediated control transfers. It determines the net stack delta and the target address.

The `classify_push_return` function [src/ida_analysis/native_classifier.hpp:185-188]() takes a `push` instruction, a `ret` instruction, the execution mode (32 or 64 bits), and a `target_proof_t` as input. It returns an `std::optional<stack_transfer_t>`.

Key checks include:
*   Matching execution modes for `PUSH` and `RET` [src/ida_analysis/native_classifier.cpp:152]().
*   The `RET` instruction must be a near return and not have an immediate adjustment greater than `UINT16_MAX` [src/ida_analysis/native_classifier.cpp:154]().
*   The `PUSH` instruction must immediately precede the `RET` [src/ida_analysis/native_classifier.cpp:156]().
*   The `PUSH` instruction must be one of `push_immediate`, `push_register`, or `push_memory` [src/ida_analysis/native_classifier.cpp:159-161]().
*   For `PUSH register`, the source register must be valid and match the execution mode width [src/ida_analysis/native_classifier.cpp:163-165]().
*   The `target_proof_t` must be consistent with the `PUSH` instruction's kind and value [src/ida_analysis/native_classifier.cpp:166-171]().

The `stack_transfer_t` struct [src/ida_analysis/native_classifier.hpp:171-180]() encapsulates the details of the transfer, including the addresses of the `PUSH` and `RET` instructions, the width of the stack word, the net stack delta, and information about the stack write.

Sources: [src/ida_analysis/native_classifier.hpp:171-180](), [src/ida_analysis/native_classifier.hpp:185-188](), [src/ida_analysis/native_classifier.cpp:151-171]()

## Get-PC Recovery (`get_pc_ida`)

The `get_pc_ida` module [src/ida_analysis/native_engine.cpp:12]() integrates the `native_classifier` with IDA Pro's analysis capabilities to identify and annotate "get-PC" gadgets. These gadgets are common obfuscation techniques where the program counter is obtained through a sequence of instructions, often involving stack manipulation.

The `translate_instruction` function [src/ida_analysis/get_pc_ida.cpp:170-194]() converts an IDA `insn_t` into the `classifier::instruction_t` format, extracting relevant information like instruction kind, address, size, and stack width. It also identifies if an instruction preserves flags.

The `classify_get_pc_gadget` function [src/ida_analysis/native_classifier.hpp:139-142]() is responsible for identifying a get-PC gadget given a `CALL` instruction and a sequence of subsequent instructions. It returns a `get_pc_candidate_t` [src/ida_analysis/native_classifier.hpp:100-117]() which contains details about the identified gadget, including the `CALL` address, the gadget's start address, the pushed return address, the return instruction, the PC register, and the stack delta.

### `RET imm16` Handling

The `decode_x86_near_return_adjustment` function [src/ida_analysis/x86_analysis.hpp:38-39]() specifically decodes the `imm16` value for near `RET` instructions (opcode `C2 iw`). This adjustment value indicates how many bytes to pop from the stack after the return address.

Chernobog's analysis of `RET imm16` instructions is detailed in `docs/VMP_RET_IMM16_STACK_TRANSFER.md` [docs/VMP_RET_IMM16_STACK_TRANSFER.md:1-8](). It admits a `PUSH operand; RET imm16` pair as a bounded stack-transfer fact. While a non-zero adjustment produces an inspectable target proof, the plugin does not publish a jump reference for that pair. The net stack delta is `+u` bytes, where `u` is the `imm16` adjustment, and the retained write offset is `-w` bytes, where `w` is the pushed word width [docs/VMP_RET_IMM16_STACK_TRANSFER.md:18-22]().

The `ida_stack_transfer_smoke.py` test [tests/ida_stack_transfer_smoke.py:27]() includes a case for `vt_adjust` which specifically tests the `RET imm16` behavior. It verifies that the adjusted `RET` has no plugin jump, but its comment reflects the exact target, stack delta, and retained stack write [tests/ida_stack_transfer_smoke.py:100-106]().

### `PUSH` Immediates

The `decode_x86_push_immediate` function [src/ida_analysis/x86_analysis.hpp:33-34]() is responsible for decoding `PUSH imm8` or `PUSH imm32` instructions. It ensures that the IDA operand matches the loaded bytes and returns the sign-extended machine-word value.

The `decode_push_immediate_bytes` function [src/ida_analysis/native_classifier.hpp:191-194]() in `native_classifier` performs a similar byte-level decoding and cross-checking for `PUSH imm8/imm32` instructions, ensuring agreement with the decoder's low immediate bits before sign extension.

The `docs/VMP_GET_PC.md` document mentions that "Long-mode immediate PUSH values are sign-extended" [docs/VMP_GET_PC.md:49](), highlighting the importance of correct immediate handling.

## Target Covers

A "target cover" represents the set of all possible destinations for a control transfer instruction. The `X86TargetCover` struct [src/ida_analysis/x86_analysis.hpp:99-105]() stores whether the cover is available, complete, widened, the number of unknown inputs, the actual target values, and supporting addresses.

The `analyze_x86_push_targets_before` function [src/ida_analysis/x86_analysis.hpp:106]() computes a complete cover for `PUSH` instruction targets. This cover contains the destination of every represented normal completion but does not assert reachability or authorize unconditional edges.

The `append_x86_target_cover` function [src/ida_analysis/x86_analysis.hpp:107]() appends the target cover information to a map, likely for logging or reporting purposes.

```mermaid
graph TD
    A[IDA Instruction Decoding] --> B{insn_t};
    B --> C[x86_analysis::decode_x86_push_immediate];
    B --> D[x86_analysis::decode_x86_near_return_adjustment];
    B --> E[get_pc_ida::translate_instruction];

    E --> F[classifier::instruction_t];
    F --> G[classifier::classify_push_get_pc];
    F --> H[classifier::classify_push_return];

    G --> I[push_get_pc_t];
    H --> J[stack_transfer_t];

    I --> K[IDA Database Updates];
    J --> K;

    B --> L[x86_analysis::analyze_x86_push_targets_before];
    L --> M[X86TargetCover];
    M --> N[Reporting/Logging];
```
**Diagram 2: Instruction Classification and PC Recovery Data Flow**
Sources: [src/ida_analysis/x86_analysis.hpp:33-34](), [src/ida_analysis/x86_analysis.hpp:38-39](), [src/ida_analysis/x86_analysis.hpp:99-105](), [src/ida_analysis/x86_analysis.hpp:106](), [src/ida_analysis/x86_analysis.hpp:107](), [src/ida_analysis/native_classifier.hpp:33-54](), [src/ida_analysis/native_classifier.hpp:58-70](), [src/ida_analysis/native_classifier.hpp:100-117](), [src/ida_analysis/native_classifier.hpp:134-135](), [src/ida_analysis/native_classifier.hpp:171-180](), [src/ida_analysis/native_classifier.hpp:185-188](), [src/ida_analysis/native_classifier.hpp:191-194](), [src/ida_analysis/get_pc_ida.cpp:170-194]()

Sources:
*   [docs/VMP_GET_PC.md:49]()
*   [docs/VMP_RET_IMM16_STACK_TRANSFER.md:1-8]()
*   [docs/VMP_RET_IMM16_STACK_TRANSFER.md:18-22]()
*   [src/ida_analysis/get_pc_ida.cpp:12]()
*   [src/ida_analysis/get_pc_ida.cpp:170-194]()
*   [src/ida_analysis/native_classifier.cpp:124-127]()
*   [src/ida_analysis/native_classifier.cpp:131-141]()
*   [src/ida_analysis/native_classifier.cpp:152]()
*   [src/ida_analysis/native_classifier.cpp:154]()
*   [src/ida_analysis/native_classifier.cpp:156]()
*   [src/ida_analysis/native_classifier.cpp:159-161]()
*   [src/ida_analysis/native_classifier.cpp:163-165]()
*   [src/ida_analysis/native_classifier.cpp:166-171]()
*   [src/ida_analysis/native_classifier.hpp:21-30]()
*   [src/ida_analysis/native_classifier.hpp:33-54]()
*   [src/ida_analysis/native_classifier.hpp:58-70]()
*   [src/ida_analysis/native_classifier.hpp:100-117]()
*   [src/ida_analysis/native_classifier.hpp:134-135]()
*   [src/ida_analysis/native_classifier.hpp:139-142]()
*   [src/ida_analysis/native_classifier.hpp:171-180]()
*   [src/ida_analysis/native_classifier.hpp:185-188]()
*   [src/ida_analysis/native_classifier.hpp:191-194]()
*   [src/ida_analysis/x86_analysis.hpp:33-34]()
*   [src/ida_analysis/x86_analysis.hpp:38-39]()
*   [src/ida_analysis/x86_analysis.hpp:99-105]()
*   [src/ida_analysis/x86_analysis.hpp:106]()
*   [src/ida_analysis/x86_analysis.hpp:107]()
*   [tests/ida_stack_transfer_smoke.py:27]()
*   [tests/ida_stack_transfer_smoke.py:100-106]()

---

# Page: Proof Lifecycle and Database Updates

# Proof Lifecycle and Database Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_GET_PC_LEASES.md](docs/VMP_GET_PC_LEASES.md)
- [docs/VMP_GET_PC_LEASES_EVIDENCE.json](docs/VMP_GET_PC_LEASES_EVIDENCE.json)
- [docs/VMP_GET_PC_NORETURN.md](docs/VMP_GET_PC_NORETURN.md)
- [docs/VMP_GET_PC_NORETURN_EVIDENCE.json](docs/VMP_GET_PC_NORETURN_EVIDENCE.json)
- [docs/VMP_GET_PC_REGIONS.md](docs/VMP_GET_PC_REGIONS.md)
- [docs/VMP_GET_PC_REGIONS_EVIDENCE.json](docs/VMP_GET_PC_REGIONS_EVIDENCE.json)
- [docs/VMP_MICROCODE.md](docs/VMP_MICROCODE.md)
- [docs/VMP_MOROK_RUNTIME_TRACE_EVIDENCE.json](docs/VMP_MOROK_RUNTIME_TRACE_EVIDENCE.json)
- [docs/VMP_NATIVE_CANDIDATE_TRACE.md](docs/VMP_NATIVE_CANDIDATE_TRACE.md)
- [docs/VMP_NATIVE_CANDIDATE_TRACE_EVIDENCE.json](docs/VMP_NATIVE_CANDIDATE_TRACE_EVIDENCE.json)
- [docs/VMP_NATIVE_METADATA_UPDATES.md](docs/VMP_NATIVE_METADATA_UPDATES.md)
- [docs/VMP_NATIVE_METADATA_UPDATES_EVIDENCE.json](docs/VMP_NATIVE_METADATA_UPDATES_EVIDENCE.json)
- [docs/VMP_OVERSIZED_OWNER_CACHE.md](docs/VMP_OVERSIZED_OWNER_CACHE.md)
- [docs/VMP_OVERSIZED_OWNER_CACHE_EVIDENCE.json](docs/VMP_OVERSIZED_OWNER_CACHE_EVIDENCE.json)
- [src/ida_analysis/proof_receipt.hpp](src/ida_analysis/proof_receipt.hpp)
- [tests/ida_get_pc_microcode_probe.py](tests/ida_get_pc_microcode_probe.py)
- [tests/ida_get_pc_noreturn_probe.py](tests/ida_get_pc_noreturn_probe.py)
- [tests/ida_get_pc_region_probe.py](tests/ida_get_pc_region_probe.py)
- [tests/ida_native_candidate_trace_probe.py](tests/ida_native_candidate_trace_probe.py)
- [tests/ida_native_metadata_probe.py](tests/ida_native_metadata_probe.py)
- [tests/ida_oversized_owner_cache_probe.py](tests/ida_oversized_owner_cache_probe.py)
- [tests/ida_pushret_latency_probe.py](tests/ida_pushret_latency_probe.py)
- [tests/morok_qemu_runtime_trace.py](tests/morok_qemu_runtime_trace.py)
- [tests/verify_morok_qemu_runtime_trace.py](tests/verify_morok_qemu_runtime_trace.py)
- [tests/verify_native_candidate_trace.py](tests/verify_native_candidate_trace.py)
- [tests/vmp_native/oversized_owner_cache.c](tests/vmp_native/oversized_owner_cache.c)

</details>



This page details the lifecycle of native proofs within Chernobog, focusing on how they are generated, persisted, and updated in response to changes in the IDA Pro database. It covers the different kinds of `NativeProof` objects, their associated receipts, persistence mechanisms using IDA netnodes, invalidation scopes, metadata updates, and the role of owner caches in optimizing analysis.

## NativeProof Kinds and Receipts

Chernobog's native analysis engine generates various kinds of "proofs" to augment IDA's understanding of the binary. These proofs are essentially derived facts about the code, such as control flow decisions, stack frame information, or function properties. To persist these proofs and manage their lifecycle, Chernobog uses a concept of "receipts."

A `Receipt` is a serialized representation of a proof, designed to be stored in IDA's database. It captures the essential information about a proof, including its source and site nodes, control flow edges, comments, and optional details about donor functions or noreturn properties.

The `proof_receipt.hpp` file defines the structure of these receipts:
- `Edge`: Represents a control flow edge with a `target_node`, `type`, and `user` flag [src/ida_analysis/proof_receipt.hpp:15-19]().
- `DonorFunction`: Describes a function that has been "donated" or merged into another, including its `owner_node`, `start_node`, `entry_end_node`, `length`, `flags`, `word_bytes`, and `StackPoint`s [src/ida_analysis/proof_receipt.hpp:21-35]().
- `Receipt`: The main structure encapsulating a proof, containing `source_node`, `site_node`, a vector of `edges`, a `comment`, and optional `noreturn_function_node` or `donor_function` [src/ida_analysis/proof_receipt.hpp:37-45]().

Receipts have a bounded size to ensure efficient storage and retrieval. For example, `maximum_edges` is 8, `maximum_comment` is 512 bytes, and `maximum_donor_stack_points` is 32 [src/ida_analysis/proof_receipt.hpp:47-50](). The `encode` and `decode` functions handle the serialization and deserialization of `Receipt` objects into a byte vector [src/ida_analysis/proof_receipt.hpp:79-126, src/ida_analysis/proof_receipt.hpp:128-190]().

There are different versions of receipts to accommodate evolving proof types:
- Version one: Basic proofs.
- Version two: Includes `noreturn_function_node` for functions identified as non-returning [src/ida_analysis/proof_receipt.hpp:85-87, src/ida_analysis/proof_receipt.hpp:133-134](). This is used for correcting `FUNC_NORET` flags in IDA [docs/VMP_GET_PC_NORETURN.md:10-17]().
- Version three: Extends with `donor_function` for automatic ownership of get-PC gadgets [src/ida_analysis/proof_receipt.hpp:85-87, src/ida_analysis/proof_receipt.hpp:133-134](). This allows Chernobog to merge small, automatically recognized functions (like get-PC gadgets) into their callers, improving pseudocode quality [docs/VMP_GET_PC_REGIONS.md:7-10]().

### Diagram: Proof Receipt Structure

```mermaid
classDiagram
    class Receipt {
        +uint64_t source_node
        +uint64_t site_node
        +std::vector~Edge~ edges
        +std::string comment
        +std::optional~uint64_t~ noreturn_function_node
        +std::optional~DonorFunction~ donor_function
    }
    class Edge {
        +uint64_t target_node
        +uint8_t type
        +bool user
    }
    class DonorFunction {
        +uint64_t owner_node
        +uint64_t start_node
        +uint64_t entry_end_node
        +uint32_t length
        +uint32_t flags
        +uint8_t word_bytes
        +std::vector~StackPoint~ stack_points
    }
    class StackPoint {
        +uint16_t offset
        +int16_t sp
    }

    Receipt "1" *-- "0..8" Edge : contains
    Receipt "1" *-- "0..1" DonorFunction : optionally contains
    DonorFunction "1" *-- "0..32" StackPoint : contains
```
Sources:
- [src/ida_analysis/proof_receipt.hpp:15-45]()

## Netnode Persistence

Proofs are persisted in the IDA database using netnodes. A netnode is a generic storage mechanism in IDA that allows plugins to store arbitrary data associated with addresses or other IDA objects. Chernobog uses specific netnode names to store proof receipts.

For example, ownership receipts are stored under the netnode name `"$ chernobog.native_proof_ownership.v1"` [tests/ida_get_pc_region_probe.py:63](). Rejection information for donor functions is stored under `"$ chernobog.native_donor_rejections.v1"` [tests/ida_get_pc_region_probe.py:66]().

The `node_value` function in the test probes demonstrates how these values are retrieved from netnodes:
```python
def node_value(name, ea):
    node = ida_netnode.netnode(name, 0, False)
    return node.supval(ida_nalt.ea2node(ea))
```
[tests/ida_get_pc_region_probe.py:58-61]()

This mechanism ensures that proofs and their associated metadata survive IDA database saves and reloads, allowing Chernobog to restore its analysis state across sessions.

Sources:
- [tests/ida_get_pc_region_probe.py:58-66]()

## Invalidation Scopes and Metadata Updates

Chernobog's native analysis engine is designed to react to changes in the IDA database and invalidate proofs that are no longer valid. This ensures that the analysis remains consistent with the current state of the IDB.

The plugin registers callbacks with IDA to be notified of various events that might affect the validity of proofs. These events include:
- **Function topology changes**: When functions are created, deleted, or their boundaries change, proofs related to those functions or their affected regions might become stale.
- **Code/data item changes**: Modifying bytes or changing item types (e.g., from data to code) can invalidate proofs that relied on the previous interpretation.
- **Segment changes**: Alterations to segments can impact address ranges and thus proofs.
- **Undo/redo operations**: These can revert the database to a previous state, requiring proof revalidation.
- **Engine reset events**: A full reset of the analysis engine clears all proofs.

The `ida_native_metadata_probe.py` test script demonstrates how Chernobog handles metadata updates and invalidation:
- **Function flag updates**: Changing function flags (e.g., `FUNC_LIB`, `FUNC_SP_READY`) triggers a revalidation process. If the change doesn't affect the underlying proof logic, the existing proof metadata is reused, and the publication remains valid [tests/ida_native_metadata_probe.py:100-116]().
- **Code item creation/deletion**: Creating a new code item within a function's range invalidates existing value proofs for that function. The old publication is revoked, and new facts are established after re-analysis [tests/ida_native_metadata_probe.py:155-167]().
- **Unrelated updates**: Changes to functions unrelated to a specific proof lead to that proof being skipped during revalidation, demonstrating scoped invalidation [tests/ida_native_metadata_probe.py:127-135]().

The `chernobog_native_stats()` IDC function provides statistics on these events, such as `function_updates_scoped`, `proof_revalidation_calls`, `proof_revalidation_skipped`, `proof_metadata_reuses`, and `item_topology_invalidations` [tests/ida_native_metadata_probe.py:18-28, tests/ida_native_metadata_probe.py:51-57](). These statistics are crucial for understanding the efficiency and responsiveness of the invalidation mechanism.

### Diagram: Proof Invalidation Flow

```mermaid
graph TD
    IDA_Event[IDA Database Event] --> |Function Topology Change| Invalidate_Proofs[Invalidate Relevant Proofs]
    IDA_Event --> |Code/Data Item Change| Invalidate_Proofs
    IDA_Event --> |Segment Change| Invalidate_Proofs
    IDA_Event --> |Undo/Redo| Invalidate_Proofs
    IDA_Event --> |Engine Reset| Clear_Cache[Clear All Proofs/Cache]

    Invalidate_Proofs --> Revalidation_Check[Proof Revalidation Check]
    Revalidation_Check --> |Proof Still Valid| Reuse_Metadata[Reuse Proof Metadata]
    Revalidation_Check --> |Proof Invalidated| Revoke_Publication[Revoke Proof Publication]
    Revoke_Publication --> Reanalyze[Re-analyze Affected Region]
    Reanalyze --> Publish_New_Proof[Publish New Proof]

    SubGraph Statistics
        Invalidate_Proofs --> item_topology_invalidations["item_topology_invalidations"]
        Revalidation_Check --> proof_revalidation_checks["proof_revalidation_checks"]
        Revalidation_Check --> proof_revalidation_skipped["proof_revalidation_skipped"]
        Reuse_Metadata --> proof_metadata_reuses["proof_metadata_reuses"]
        Publish_New_Proof --> function_updates_scoped["function_updates_scoped"]
        Publish_New_Proof --> function_updates_global["function_updates_global"]
    End
```
Sources:
- [tests/ida_native_metadata_probe.py:18-28]()
- [tests/ida_native_metadata_probe.py:100-167]()
- [docs/VMP_GET_PC_REGIONS.md:27-35]()
- [docs/VMP_GET_PC_NORETURN.md:17-20]()

## Owner Caches

To optimize performance, especially in large IDBs with many functions, Chernobog employs owner caches. These caches store negative results for functions that exceed certain analysis limits, preventing repeated expensive computations.

A notable example is the "oversized owned-function inventory cache" [docs/VMP_OVERSIZED_OWNER_CACHE.md:1](). This cache is designed to handle functions that have more than 4,096 code heads. If a function exceeds this limit, `flow_before` (likely a dataflow analysis component) will remember only a negative result, meaning it abstains from publishing positive dataflow facts, edges, or condition proofs for that function [docs/VMP_OVERSIZED_OWNER_CACHE.md:10-18]().

The cache is scoped to the current IDB and has a limited capacity (e.g., at most 64 owners) [docs/VMP_OVERSIZED_OWNER_CACHE.md:11-12](). It is invalidated by various IDA events, including code/data item changes, function topology changes, segment changes, database close, undo operations, and engine resets [docs/VMP_OVERSIZED_OWNER_CACHE.md:13-15]().

The `ida_oversized_owner_cache_probe.py` test script demonstrates the behavior of this cache:
- When a function exceeds 4,096 heads, the analysis decision becomes "unknown" [tests/ida_oversized_owner_cache_probe.py:69-70]().
- Repeated queries for an oversized owner return the same "unknown" result, indicating a cache hit [tests/ida_oversized_owner_cache_probe.py:71]().
- Modifying an item within an oversized function to bring its head count exactly to 4,096 invalidates the negative cache entry, allowing a "false" decision to be made [tests/ida_oversized_owner_cache_probe.py:76-82]().
- Removing and re-adding a tail to a function also triggers cache invalidation and re-evaluation [tests/ida_oversized_owner_cache_probe.py:83-92, tests/ida_oversized_owner_cache_probe.py:100-110]().

This caching mechanism significantly reduces analysis time for large functions, as evidenced by the `VMP_OVERSIZED_OWNER_CACHE_EVIDENCE.json` which shows a 51.6594% reduction in elapsed time for a protected i386 run [docs/VMP_OVERSIZED_OWNER_CACHE_EVIDENCE.json:49]().

### Diagram: Oversized Owner Cache Logic

```mermaid
flowchart TD
    A[Function Analysis Request for F] --> B{Is F in Oversized Cache?}
    B -- Yes --> C[Return "Unknown" (Abstain)]
    B -- No --> D{Count Heads in F}
    D -- Heads > 4096 --> E[Add F to Oversized Cache]
    E --> C
    D -- Heads <= 4096 --> F[Perform Full Analysis for F]
    F --> G[Publish Proofs for F]

    IDA_Event[IDA Database Event] --> H[Invalidate Cache Entries]
    H --> B
```
Sources:
- [docs/VMP_OVERSIZED_OWNER_CACHE.md:10-18]()
- [docs/VMP_OVERSIZED_OWNER_CACHE.md:13-15]()
- [tests/ida_oversized_owner_cache_probe.py:69-110]()
- [docs/VMP_OVERSIZED_OWNER_CACHE_EVIDENCE.json:49]()

---

# Page: Ownerless Region Analysis

# Ownerless Region Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_BSWAP16_ABSTRACT.md](docs/VMP_BSWAP16_ABSTRACT.md)
- [docs/VMP_BSWAP16_ABSTRACT_EVIDENCE.json](docs/VMP_BSWAP16_ABSTRACT_EVIDENCE.json)
- [docs/VMP_NATIVE_EDGE_BENCHMARK_V2.md](docs/VMP_NATIVE_EDGE_BENCHMARK_V2.md)
- [docs/VMP_NATIVE_EDGE_BENCHMARK_V2_EVIDENCE.json](docs/VMP_NATIVE_EDGE_BENCHMARK_V2_EVIDENCE.json)
- [docs/VMP_NATIVE_EXTENSION_QUOTA.md](docs/VMP_NATIVE_EXTENSION_QUOTA.md)
- [docs/VMP_NATIVE_EXTENSION_QUOTA_CAPTURE.json.gz](docs/VMP_NATIVE_EXTENSION_QUOTA_CAPTURE.json.gz)
- [docs/VMP_NATIVE_EXTENSION_QUOTA_EVIDENCE.json](docs/VMP_NATIVE_EXTENSION_QUOTA_EVIDENCE.json)
- [docs/VMP_OWNERLESS_128.md](docs/VMP_OWNERLESS_128.md)
- [docs/VMP_OWNERLESS_128_EVIDENCE.json](docs/VMP_OWNERLESS_128_EVIDENCE.json)
- [docs/VMP_PROTECTED_OWNERLESS_97.md](docs/VMP_PROTECTED_OWNERLESS_97.md)
- [docs/VMP_PROTECTED_OWNERLESS_97_CAPTURE.json.gz](docs/VMP_PROTECTED_OWNERLESS_97_CAPTURE.json.gz)
- [docs/VMP_PROTECTED_OWNERLESS_97_EVIDENCE.json](docs/VMP_PROTECTED_OWNERLESS_97_EVIDENCE.json)
- [src/vm/native_region.cpp](src/vm/native_region.cpp)
- [src/vm/native_region.hpp](src/vm/native_region.hpp)
- [tests/ida_native_extension_quota_probe.py](tests/ida_native_extension_quota_probe.py)
- [tests/ida_ownerless_corpus_probe.py](tests/ida_ownerless_corpus_probe.py)
- [tests/ida_protected_region_inspect.py](tests/ida_protected_region_inspect.py)
- [tests/package_native_extension_evidence.py](tests/package_native_extension_evidence.py)
- [tests/run_ownerless_corpus.py](tests/run_ownerless_corpus.py)
- [tests/score_native_edge_benchmark_v2.py](tests/score_native_edge_benchmark_v2.py)
- [tests/verify_native_extension_quota.py](tests/verify_native_extension_quota.py)
- [tests/verify_protected_ownerless_97.py](tests/verify_protected_ownerless_97.py)
- [tests/verify_protected_ownerless_97_archive.py](tests/verify_protected_ownerless_97_archive.py)
- [tests/vmp_native/edge_oracle_v2.json](tests/vmp_native/edge_oracle_v2.json)
- [tests/vmp_native/native_extension_quota.c](tests/vmp_native/native_extension_quota.c)
- [tests/vmp_native/ownerless_dataflow.S](tests/vmp_native/ownerless_dataflow.S)
- [tests/vmp_native/ownerless_dataflow.c](tests/vmp_native/ownerless_dataflow.c)
- [tests/vmp_native/ownerless_edge_main.c](tests/vmp_native/ownerless_edge_main.c)

</details>



The purpose of Ownerless Region Analysis is to perform bounded analysis of unattributed code regions within a binary. This analysis provides an API for extracting facts about these regions, and it is used to build ownerless corpora and analyze Control Flow Graph (CFG) slices. This is crucial for understanding and deobfuscating code that IDA Pro has not automatically identified as belonging to a function.

Sources:
- [docs/VMP_OWNERLESS_128.md:1-5]()

## Native Region Planning and Extension

The core of ownerless region analysis is the `NativeRegion` class and its associated functions, `plan_native_region` and `extend_native_region` [src/vm/native_region.hpp:27-83](). A `NativeRegion` represents an immutable, allowlisted set of instructions for bounded native execution, distinct from IDA's function ownership. It does not imply VM handler identity or complete program reachability [src/vm/native_region.hpp:10-13]().

The `plan_native_region` function initiates the analysis of an ownerless region [src/vm/native_region.hpp:65-67](). It takes a `ProgramImage`, a RAX API for decoding, an entry address, and a maximum number of heads to analyze. This function decodes syntactic alternatives from the entry point, including direct callees and continuations, but it does not enumerate indirect destinations [src/vm/native_region.hpp:60-62](). It stops before traps, external/mixed-mode/unloaded/non-executable spans, or overlapping instruction interpretations [src/vm/native_region.hpp:62-64]().

The `extend_native_region` function allows adding an explicitly observed indirect or return destination to an existing `NativeRegion` [src/vm/native_region.hpp:75-83](). This is used to validate native byte admission for a new target, but it does not imply target uniqueness, logical VM ownership, or semantic equivalence. Existing joined heads are re-decoded and checked but do not consume new-head quota [src/vm/native_region.hpp:77-81]().

### NativeRegion Structure

The `NativeRegion` class stores the following key information:
*   `entry_`: The starting address of the region [src/vm/native_region.hpp:54]().
*   `arch_`: The architecture of the region (e.g., X86_64, X86_32) [src/vm/native_region.hpp:55]().
*   `truncated_`: A boolean indicating if the analysis was truncated due to reaching a limit [src/vm/native_region.hpp:56]().
*   `heads_`: A vector of `NativeHead` objects, representing the decoded instructions within the region [src/vm/native_region.hpp:57]().
*   `frontiers_`: A vector of `NativeFrontier` objects, indicating points where the analysis stopped and the reason for stopping [src/vm/native_region.hpp:58]().
*   `identity_`: A hash representing the identity of the region, derived from its image hash, generation, entry, and the addresses and bytes of its heads [src/vm/native_region.cpp:11-33]().

A `NativeHead` contains the address, bytes, and flow type (e.g., branch, call, fallthrough) of a decoded instruction [src/vm/native_region.hpp:15-19](). A `NativeFrontier` records the address where the analysis stopped and the reason for stopping [src/vm/native_region.hpp:20-24]().

### NativeRegionBuilder

The `NativeRegionBuilder` class is an internal helper for constructing `NativeRegion` objects [src/vm/native_region.cpp:50-55](). Its `plan` method implements the core logic for traversing and decoding instructions within the specified bounds [src/vm/native_region.cpp:57-170]().

The `plan` method performs several checks:
*   **Architecture and Decoder Validation**: Ensures the architecture is supported (x86/x64) and a decoder is available [src/vm/native_region.cpp:69-81]().
*   **Head Limit**: Enforces a maximum number of heads (default 4096, hard limit 16384) [src/vm/native_region.cpp:82-88]().
*   **Image Hash**: Computes or reuses the program image content hash [src/vm/native_region.cpp:89]().
*   **Traversal**: Uses a `std::deque` for pending addresses and a `std::set` for scheduled addresses to manage the traversal [src/vm/native_region.cpp:90-92]().
*   **Segment Checks**: Verifies that addresses are within executable segments and not external or mixed-mode [src/vm/native_region.cpp:113-116]().
*   **Decoding**: Decodes instructions using the provided `NativeDecoder` or RAX API [src/vm/native_region.cpp:131-133]().
*   **Flow Analysis**: Based on the decoded instruction's flow type (`RAX_FLOW_BRANCH`, `RAX_FLOW_COND_BRANCH`, `RAX_FLOW_CALL`, `RAX_FLOW_FALLTHROUGH`, `RAX_FLOW_INDIRECT_JUMP`, `RAX_FLOW_RETURN`), it schedules successor addresses or records frontiers [src/vm/native_region.cpp:157-170]().

```mermaid
classDiagram
    class NativeRegion {
        +uint64_t entry_
        +hybrid::HybridArch arch_
        +bool truncated_
        +std::vector<NativeHead> heads_
        +std::vector<NativeFrontier> frontiers_
        +uint64_t identity_
        +uint64_t image_hash_
        +uint64_t generation_
        +bool available()
        +uint64_t entry()
        +uint64_t identity()
        +uint64_t image_hash()
        +uint64_t generation()
        +unsigned address_bits()
        +bool truncated()
        +const std::vector<NativeHead>& heads()
        +const std::vector<NativeFrontier>& frontiers()
        +const NativeHead* at(uint64_t)
        +bool matches(const hybrid::ProgramImage&)
    }

    class NativeHead {
        +uint64_t address
        +std::vector<uint8_t> bytes
        +int32_t flow
    }

    class NativeFrontier {
        +uint64_t site
        +std::string reason
    }

    class NativeRegionBuilder {
        +static NativeRegion plan(const hybrid::ProgramImage&, const hybrid::RaxApi*, uint64_t, size_t, const NativeDecoder&, const NativeRegion* = nullptr)
    }

    class NativeExtension {
        +NativeRegion region
        +bool admitted
        +size_t added_heads
        +std::string reason
    }

    NativeRegion "1" *-- "N" NativeHead : "contains"
    NativeRegion "1" *-- "N" NativeFrontier : "contains"
    NativeRegionBuilder ..> NativeRegion : "builds"
    NativeExtension ..> NativeRegion : "extends"
    NativeRegion ..> hybrid::ProgramImage : "uses"
    NativeRegion ..> hybrid::RaxApi : "uses"
    NativeRegion ..> NativeDecoder : "uses"

    function plan_native_region(image, rax_api, entry, max_heads, decoder)
    function extend_native_region(region, image, rax_api, source, target, max_heads, decoder)

    plan_native_region --|> NativeRegionBuilder : "calls plan"
    extend_native_region --|> NativeRegionBuilder : "calls plan"
```
Title: Native Region Analysis Classes and Functions
Sources:
- [src/vm/native_region.hpp:10-83]()
- [src/vm/native_region.cpp:11-170]()

## Ownerless Corpus and CFG Slices

The ownerless region analysis is used to build corpora of unattributed code and analyze CFG slices. This is particularly important for understanding obfuscated binaries where IDA Pro's automatic function recognition might fail.

The `tests/vmp_native/ownerless_dataflow.S` file contains assembly fixtures designed to test the ownerless region analysis [tests/vmp_native/ownerless_dataflow.S:1-179](). These fixtures include various control flow constructs like diamonds, calls, and flag manipulations, with explicit direct jumps and non-executed bytes to separate arms and joins [tests/vmp_native/ownerless_dataflow.S:34-59](). The purpose of these fixtures is to provide independent direct-CFG scenarios where IDA ownership is intentionally removed by the probe [tests/vmp_native/ownerless_dataflow.S:1]().

The `tests/vmp_native/ownerless_dataflow.c` file provides a C program that calls these assembly functions and asserts their expected behavior [tests/vmp_native/ownerless_dataflow.c:1-61](). This serves as an oracle to verify the correctness of the native execution and flag states.

### IDA Pro Integration and Inspection

The `tests/ida_protected_region_inspect.py` script is an IDA Pro Python script used to inspect an exact protected ownerless native region without modifying the IDB [tests/ida_protected_region_inspect.py:1](). It uses the `chernobog_native_region_facts` IDC function to retrieve facts about the region [tests/ida_protected_region_inspect.py:110]().

The script performs the following actions:
*   **Inventory**: It captures a bounded inventory of IDA's database state (bytes, items, ownership, references, annotations) before and after the inspection to ensure the IDB remains read-only [tests/ida_protected_region_inspect.py:21-79]().
*   **IDC API Call**: It calls `chernobog_native_analysis()` and then `chernobog_native_region_facts(root)` to get the analysis results [tests/ida_protected_region_inspect.py:103-110]().
*   **Validation**: It checks various aspects of the returned `NativeRegion` data, including:
    *   Schema and root address [tests/ida_protected_region_inspect.py:114]().
    *   Bounded unpublished scope and limits (nodes, rounds, incoming references) [tests/ida_protected_region_inspect.py:115-126]().
    *   Uniqueness and ownerless status of nodes [tests/ida_protected_region_inspect.py:127-131]().
    *   Specific conditions for "undecoded", "truncated", "expanded97", and "75-node completion" scenarios, verifying the `available`, `converged`, `truncated`, `reason`, `nodes`, `edges`, and `records` fields [tests/ida_protected_region_inspect.py:132-195]().

The `docs/VMP_OWNERLESS_128.md` and `docs/VMP_PROTECTED_OWNERLESS_97.md` documents detail specific test cases and their outcomes, including node limits, convergence, truncation, and the number of proved conditions [docs/VMP_OWNERLESS_128.md:1-33](), [docs/VMP_PROTECTED_OWNERLESS_97.md:1-25](). These documents also include assumption registers and falsification probes to ensure the robustness of the analysis [docs/VMP_OWNERLESS_128.md:62-71](), [docs/VMP_PROTECTED_OWNERLESS_97.md:68-75]().

### Independent Verification

The `tests/verify_protected_ownerless_97.py` script provides an independent verification of the ownerless region analysis using Capstone to decode instructions directly from the binary file [tests/verify_protected_ownerless_97.py:1-164](). This script ensures that the IDA-based analysis aligns with an external, file-backed decoding. It decodes the graph, identifies edges and frontiers, and compares them against the results from the IDA plugin [tests/verify_protected_ownerless_97.py:26-70]().

```mermaid
graph TD
    A[Binary File] --> B{tests/vmp_native/ownerless_dataflow.S};
    B --> C[tests/vmp_native/ownerless_dataflow.c];
    C --> D[Oracle Checks];

    E[IDA Pro] --> F[chernobog_native_analysis()];
    F --> G[chernobog_native_region_facts(root_ea)];
    G --> H[NativeRegion Object];
    H --> I[tests/ida_protected_region_inspect.py];
    I --> J{Inspection Report (JSON)};

    A --> K[tests/verify_protected_ownerless_97.py];
    K --> L[Capstone Disassembler];
    L --> M[Independent Graph Decoding];
    M --> N{Independent Verification Report (JSON)};

    J --> O[docs/VMP_OWNERLESS_128.md];
    J --> P[docs/VMP_PROTECTED_OWNERLESS_97.md];
    N --> P;
    O --> Q[Assumption Register];
    P --> Q;
```
Title: Ownerless Region Analysis Data Flow
Sources:
- [tests/vmp_native/ownerless_dataflow.S:1-179]()
- [tests/vmp_native/ownerless_dataflow.c:1-61]()
- [tests/ida_protected_region_inspect.py:1-195]()
- [tests/verify_protected_ownerless_97.py:1-164]()
- [docs/VMP_OWNERLESS_128.md:1-71]()
- [docs/VMP_PROTECTED_OWNERLESS_97.md:1-75]()

Sources:
- [docs/VMP_OWNERLESS_128.md:1-71]()
- [docs/VMP_PROTECTED_OWNERLESS_97.md:1-75]()
- [src/vm/native_region.cpp:11-170]()
- [src/vm/native_region.hpp:10-83]()
- [tests/ida_protected_region_inspect.py:1-195]()
- [tests/vmp_native/ownerless_dataflow.c:1-61]()
- [tests/vmp_native/ownerless_dataflow.S:1-179]()
- [tests/verify_protected_ownerless_97.py:1-164]()

---

# Page: Early Hex-Rays and SDK Compatibility

# Early Hex-Rays and SDK Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/string_recovery.h](src/common/string_recovery.h)
- [src/hybrid/call_summary_policy.cpp](src/hybrid/call_summary_policy.cpp)
- [src/ida_analysis/early_hexrays.cpp](src/ida_analysis/early_hexrays.cpp)
- [src/ida_analysis/evidence_apply.cpp](src/ida_analysis/evidence_apply.cpp)
- [src/ida_analysis/ida_sdk_compat.hpp](src/ida_analysis/ida_sdk_compat.hpp)
- [tests/BOUNDED_LIBC_MODELS.md](tests/BOUNDED_LIBC_MODELS.md)
- [tests/EVIDENCE_BENCHMARK.md](tests/EVIDENCE_BENCHMARK.md)
- [tests/ida_early_constants_smoke.py](tests/ida_early_constants_smoke.py)
- [tests/ida_early_hexrays_acprotect_smoke.py](tests/ida_early_hexrays_acprotect_smoke.py)
- [tests/ida_early_hexrays_smoke.py](tests/ida_early_hexrays_smoke.py)
- [tests/ida_native_negative_smoke.py](tests/ida_native_negative_smoke.py)

</details>



This page details the mechanisms within Chernobog for improving Hex-Rays decompilation, particularly focusing on early-stage microcode repair and compatibility with various IDA SDK versions. It covers how Chernobog addresses common obfuscation techniques that hinder IDA's native analysis and Hex-Rays' microcode generation, ensuring a more accurate and stable decompilation output. Key components include `early_hexrays.cpp` for microcode repair, `ida_sdk_compat` for SDK version handling, `hexrays_compat` for Hex-Rays specific adjustments, and `evidence_apply` for integrating analysis results back into the IDA database.

## Microcode Repair in `early_hexrays.cpp`

The `early_hexrays.cpp` module is central to Chernobog's efforts to improve Hex-Rays decompilation by performing early-stage microcode repair. This is crucial for handling obfuscated binaries where IDA's default analysis might struggle, leading to incorrect control flow graphs (CFGs) and poor decompilation.

One of the primary functions of this module is to identify and repair "get-PC" gadgets, which are common obfuscation techniques used to determine the current program counter. These gadgets often involve a `call` instruction followed by a `pop` or similar stack manipulation to retrieve the return address, which is then used as a base for further calculations. IDA's decompiler might misinterpret these sequences, leading to incorrect control flow.

The `resolve_gadget_return_summary` function [src/ida_analysis/early_hexrays.cpp:91-146]() is responsible for detecting and summarizing these get-PC gadgets. It scans backward from a `return` instruction to find a preceding `call` instruction that matches the pattern of a get-PC gadget. If a candidate is found, it determines the effective continuation address after the gadget. This information is then used to correct the control flow within the Hex-Rays microcode.

The `repair_flowchart` template function [src/ida_analysis/early_hexrays.cpp:205-206]() is a core component for modifying the control flow graph. It takes a `Flowchart` object (either `qflow_chart_t` or `hexrays_t::flowchart_t`) and a `bitset_t` representing reachable blocks. It uses the `EarlyHexRaysConfig` to guide its repair process, which can involve adding or removing edges to correct the CFG based on the identified get-PC gadgets.

### Get-PC Gadget Detection and Repair

The process of detecting and repairing get-PC gadgets involves several steps:

1.  **`is_x86_database()`**: Checks if the current IDA database is for an x86 architecture [src/ida_analysis/early_hexrays.cpp:35-35](). This is important because get-PC gadgets are architecture-specific.
2.  **`is_return_instruction()`**: Identifies if an instruction is a `retn` or `retf` [src/ida_analysis/early_hexrays.cpp:37-40]().
3.  **`executable_code()`**: Verifies if a given address points to executable code within a segment [src/ida_analysis/early_hexrays.cpp:42-50]().
4.  **`is_marked_get_pc_call()`**: Checks if a `call` instruction is marked as part of a get-PC gadget by looking for specific cross-references (fl_JN) [src/ida_analysis/early_hexrays.cpp:71-86]().
5.  **`resolve_gadget_return_summary()`**: This function is the core of the detection. It iterates backward from a `return_ea` (return instruction address) for a specified `scan_depth`. For each instruction, it checks for incoming `XREF_FLOW` references. If a `call` instruction is found that targets the current instruction and is within the same function, it attempts to classify it as a get-PC call using `classify_ida_get_pc_call`. If a valid candidate is found, its `resumed_at` address (the effective continuation) is returned.
6.  **`resolve_gadget_return()`**: A wrapper around `resolve_gadget_return_summary` that directly returns the effective continuation address [src/ida_analysis/early_hexrays.cpp:148-152]().

Once a get-PC gadget is identified, the `repair_flowchart` function can use this information to modify the CFG. For instance, it might remove the original `call` target and add a new edge to the `resumed_at` address, effectively "deobfuscating" the control flow for Hex-Rays.

```mermaid
graph TD
    A[Start Microcode Repair] --> B{Is x86 Database?};
    B -- Yes --> C[Iterate through functions];
    C --> D[Find return instructions];
    D --> E{Call resolve_gadget_return_summary};
    E -- Candidate Found --> F[Get effective continuation address];
    E -- No Candidate --> G[Continue to next return];
    F --> H[Modify Flowchart (e.g., add edge to continuation)];
    H --> I[Propagate Reachability];
    I --> J[Apply Flowchart Repairs];
    J --> K[End Microcode Repair];
    B -- No --> K;
```

**Diagram: Get-PC Gadget Detection and Repair Flow**

Sources:
* [src/ida_analysis/early_hexrays.cpp:35-35]()
* [src/ida_analysis/early_hexrays.cpp:37-40]()
* [src/ida_analysis/early_hexrays.cpp:42-50]()
* [src/ida_analysis/early_hexrays.cpp:71-86]()
* [src/ida_analysis/early_hexrays.cpp:91-146]()
* [src/ida_analysis/early_hexrays.cpp:148-152]()
* [src/ida_analysis/early_hexrays.cpp:205-206]()

## IDA SDK Compatibility (`ida_sdk_compat.hpp`)

The `ida_sdk_compat.hpp` header [src/ida_analysis/ida_sdk_compat.hpp]() provides compatibility layers for different versions of the IDA SDK. This is crucial for maintaining a single codebase that can compile and run correctly across various IDA Pro versions, especially given the changes in SDK APIs over time.

The primary compatibility functions are:

*   **`effective_address_size_compat()`**: Returns the effective address size in bytes, abstracting away differences in how `inf_get_app_bitness()` might be handled across SDK versions [src/ida_analysis/ida_sdk_compat.hpp:12-12]().
*   **`reg_value_address_compat()`**: Extracts an address from a `reg_value_info_t` structure. This function handles the differences between IDA 9.4's `get_addr()` method and older SDK versions that required manual truncation based on the database's bitness [src/ida_analysis/ida_sdk_compat.hpp:17-34]().
*   **`find_register_value_info_compat()`**: Locates the value of a register at a specific address. For IDA 9.4 and later, it uses `find_regname_value_info` for named registers. For older SDKs, it falls back to `str2reg` to convert the name to a register ID before calling `find_reg_value_info` [src/ida_analysis/ida_sdk_compat.hpp:39-56]().

This compatibility layer ensures that Chernobog's analysis components can reliably interact with IDA's internal state regardless of the specific SDK version used during compilation.

```mermaid
graph TD
    A[Code Request Register Value] --> B{IDA_SDK_VERSION >= 940?};
    B -- Yes --> C[Call find_regname_value_info];
    B -- No --> D[Convert register_name to processor_register using str2reg];
    D --> E[Call find_reg_value_info];
    C --> F[Return reg_value_info_t];
    E --> F;
```

**Diagram: `find_register_value_info_compat` Logic**

Sources:
* [src/ida_analysis/ida_sdk_compat.hpp]()
* [src/ida_analysis/ida_sdk_compat.hpp:12-12]()
* [src/ida_analysis/ida_sdk_compat.hpp:17-34]()
* [src/ida_analysis/ida_sdk_compat.hpp:39-56]()

## Applying Evidence to IDA (`evidence_apply.cpp`)

The `evidence_apply.cpp` module [src/ida_analysis/evidence_apply.cpp]() is responsible for taking the analysis results (referred to as "evidence") generated by Chernobog's hybrid analysis engine and applying them back to the IDA database. This process enhances IDA's understanding of the binary, leading to improved disassembly, control flow, and ultimately, better decompilation.

Key functionalities include:

*   **`target_is_executable()`**: Checks if a given address is within an executable segment and is mapped [src/ida_analysis/evidence_apply.cpp:51-56]().
*   **`nonexecutable_data()`**: Determines if an address points to data in a non-executable segment [src/ida_analysis/evidence_apply.cpp:58-62]().
*   **`cref_exists()` / `dref_exists()`**: Utility functions to check for the existence of code or data cross-references between two addresses [src/ida_analysis/evidence_apply.cpp:64-73](), [src/ida_analysis/evidence_apply.cpp:75-84]().
*   **`append_analysis_comment()`**: Adds comments to an address, prefixed with `[chernobog][rax-analysis]` [src/ida_analysis/evidence_apply.cpp:87-98](). This helps in tracking the origin of analysis results.
*   **`ensure_code_target()`**: Ensures that a target address is marked as code. If it's currently unknown and `config.make_code` is enabled, it attempts to create an instruction and potentially a function [src/ida_analysis/evidence_apply.cpp:122-141]().
*   **`add_code_reference()`**: Adds code references (calls or jumps) between instructions. It ensures the target is executable code and avoids adding duplicate references [src/ida_analysis/evidence_apply.cpp:143-159]().
*   **`range_is_undefined_data()`**: Checks if a given range of addresses consists of undefined data within a non-executable segment, optionally allowing dummy names [src/ida_analysis/evidence_apply.cpp:161-178]().
*   **`create_scalar()` / `create_pointer_offset()`**: Functions to define data items (bytes, words, dwords, qwords, owords) and apply offset types [src/ida_analysis/evidence_apply.cpp:181-197](), [src/ida_analysis/evidence_apply.cpp:200-208]().
*   **`exact_ascii_string_length()`**: Determines the length of a null-terminated ASCII string, ensuring it's within a non-executable segment and doesn't contain protected metadata [src/ida_analysis/evidence_apply.cpp:211-230]().

The `evidence_apply` module uses these functions to integrate various types of evidence, such as identified code references, data definitions, and comments, into the IDA database. This process is critical for improving the quality of IDA's static analysis, especially in the presence of obfuscation.

For example, the `tests/ida_early_hexrays_smoke.py` [tests/ida_early_hexrays_smoke.py]() and `tests/ida_early_hexrays_acprotect_smoke.py` [tests/ida_early_hexrays_acprotect_smoke.py]() scripts demonstrate how Chernobog's analysis, including the application of evidence, leads to correct CFG recovery and successful decompilation of obfuscated code. These tests verify that markers are placed, correct cross-references are created, and the resulting pseudocode is stable and meaningful.

Sources:
* [src/ida_analysis/evidence_apply.cpp]()
* [src/ida_analysis/evidence_apply.cpp:51-56]()
* [src/ida_analysis/evidence_apply.cpp:58-62]()
* [src/ida_analysis/evidence_apply.cpp:64-73]()
* [src/ida_analysis/evidence_apply.cpp:75-84]()
* [src/ida_analysis/evidence_apply.cpp:87-98]()
* [src/ida_analysis/evidence_apply.cpp:122-141]()
* [src/ida_analysis/evidence_apply.cpp:143-159]()
* [src/ida_analysis/evidence_apply.cpp:161-178]()
* [src/ida_analysis/evidence_apply.cpp:181-197]()
* [src/ida_analysis/evidence_apply.cpp:200-208]()
* [src/ida_analysis/evidence_apply.cpp:211-230]()
* [tests/ida_early_hexrays_smoke.py]()
* [tests/ida_early_hexrays_acprotect_smoke.py]()

## Hex-Rays Compatibility (`hexrays_compat`)

While not a distinct file, `hexrays_compat` refers to the overall strategy and specific code patterns within `early_hexrays.cpp` and other modules that ensure Chernobog's analysis results are compatible with and enhance the Hex-Rays decompiler. This includes:

*   **Microcode Repair**: As discussed, `early_hexrays.cpp` directly modifies the control flow graph that Hex-Rays uses, correcting issues introduced by obfuscation. This ensures that Hex-Rays receives a more accurate representation of the program's logic.
*   **Cross-Reference Management**: The `evidence_apply.cpp` module adds code and data cross-references (`add_code_reference` [src/ida_analysis/evidence_apply.cpp:143-159]()) that guide Hex-Rays in understanding control flow and data dependencies. Correct cross-references are fundamental for Hex-Rays to build a coherent C-tree.
*   **Function and Code Area Definition**: By ensuring that code areas are correctly defined as functions (`auto_make_proc` [src/ida_analysis/evidence_apply.cpp:136-136]()) and instructions (`create_insn` [src/ida_analysis/evidence_apply.cpp:133-133]()), Chernobog helps Hex-Rays identify and decompile complete code blocks.
*   **Comment and Metadata**: Adding descriptive comments (`append_analysis_comment` [src/ida_analysis/evidence_apply.cpp:87-98]()) and other metadata can provide context to the user and sometimes influence Hex-Rays' output, especially for complex or unusual code patterns.

The smoke tests, such as `tests/ida_early_hexrays_smoke.py` [tests/ida_early_hexrays_smoke.py]() and `tests/ida_early_hexrays_acprotect_smoke.py` [tests/ida_early_hexrays_acprotect_smoke.py](), explicitly verify that after Chernobog's analysis, Hex-Rays can successfully decompile functions that were previously problematic, and that the resulting pseudocode is stable and accurate. This demonstrates the effectiveness of the `hexrays_compat` strategies.

Sources:
* [src/ida_analysis/evidence_apply.cpp:87-98]()
* [src/ida_analysis/evidence_apply.cpp:133-133]()
* [src/ida_analysis/evidence_apply.cpp:136-136]()
* [src/ida_analysis/evidence_apply.cpp:143-159]()
* [tests/ida_early_hexrays_smoke.py]()
* [tests/ida_early_hexrays_acprotect_smoke.py]()

---

# Page: Microcode Deobfuscation (MBA)

# Microcode Deobfuscation (MBA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_MBA_FAILURE_WITNESSES.md](docs/VMP_MBA_FAILURE_WITNESSES.md)
- [docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json](docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json)
- [src/deobf/analysis/arch_utils.cpp](src/deobf/analysis/arch_utils.cpp)
- [src/deobf/analysis/arch_utils.h](src/deobf/analysis/arch_utils.h)
- [src/deobf/analysis/ast.h](src/deobf/analysis/ast.h)
- [src/deobf/deobf_types.h](src/deobf/deobf_types.h)
- [src/deobf/handlers/ctree_indirect_call.cpp](src/deobf/handlers/ctree_indirect_call.cpp)
- [src/deobf/handlers/identity_call.cpp](src/deobf/handlers/identity_call.cpp)
- [src/deobf/handlers/mba_simplify.cpp](src/deobf/handlers/mba_simplify.cpp)
- [src/deobf/rules/rule_registry.cpp](src/deobf/rules/rule_registry.cpp)
- [src/deobf/rules/rule_registry.h](src/deobf/rules/rule_registry.h)
- [tests/verify_mba_failure_capture.py](tests/verify_mba_failure_capture.py)

</details>



This page provides a high-level overview of Chernobog's microcode deobfuscation (MBA) capabilities, focusing on rule-based simplification, the underlying Abstract Syntax Tree (AST) and pattern matching infrastructure, and the mechanisms for rule verification and diagnostics. Chernobog leverages Hex-Rays microcode to identify and simplify obfuscated expressions, particularly those involving Mixed Boolean-Arithmetic (MBA) transformations.

The deobfuscation process is driven by a set of predefined rules that match common obfuscation patterns in the microcode and replace them with simpler, semantically equivalent expressions. This page serves as a parent to more detailed discussions on specific components of this system.

## AST and Pattern Infrastructure

Chernobog employs an Abstract Syntax Tree (AST) representation for microcode expressions, enabling robust pattern matching and simplification. The `src/deobf/analysis/ast.h` and `src/deobf/analysis/ast_builder.h` files define the core structures for building and manipulating these ASTs.

The AST system represents microcode instructions as a tree, where `AstNode` objects represent operations (e.g., `m_add`, `m_xor`) and `AstLeaf` objects represent variables, registers, or constants. A crucial aspect is the `MopKey` identity, which allows for efficient comparison and hashing of microcode operands. Patterns are stored and matched using a `PatternStorage` mechanism, which optimizes the lookup of applicable rules. The system also supports "chain simplify" operations, where multiple rules can be applied sequentially to progressively simplify complex expressions. Utility functions in `mop_utils` assist in microcode operand manipulation, and construction bounds are in place to manage the complexity of AST generation.

For details, see [AST and Pattern Infrastructure](#3.1).

Sources:
- [src/deobf/analysis/ast.h:9-18]()
- [src/deobf/analysis/ast.h:44-45]()
- [src/deobf/analysis/ast.h:70-78]()
- [src/deobf/analysis/ast.h:98-117]()
- [src/deobf/rules/rule_registry.h:16-17]()

## Rule Registry and Rule Families

The `RuleRegistry` (defined in `src/deobf/rules/rule_registry.h`) is the central component for managing all MBA simplification rules. It acts as a singleton, ensuring a single, globally accessible instance for rule registration and lookup. Rules are categorized into families, such as `rules_add`, `rules_sub`, `rules_and`, `rules_or`, `rules_xor`, `rules_misc`, and `rules_predicate`, each targeting specific types of arithmetic or logical obfuscations.

Rules are registered automatically at static initialization using the `REGISTER_MBA_RULE` macro [src/deobf/rules/rule_registry.h:154-162](). Before matching, the registry must be initialized to build an efficient pattern index. The `mba_simplify` handler [src/deobf/handlers/mba_simplify.cpp:1-23]() is responsible for applying these rules to microcode. The `vm_mba` admission flag [src/deobf/deobf_types.h:59]() allows for opt-in VM-family MBA handlers, indicating specialized rules for virtual machine-based obfuscation.

The `RuleRegistry` also tracks statistics, including the number of registered, verified, and rejected rules, as well as the total and successful matches. This provides valuable insights into the effectiveness of the deobfuscation process.

### Rule Registry Initialization and Matching Flow

The following diagram illustrates the high-level flow of rule registration, initialization, and matching within the `RuleRegistry`.

```mermaid
graph TD
    A[Rule Definition] --> B{REGISTER_MBA_RULE Macro};
    B --> C[RuleRegistry::register_rule()];
    C --> D[std::vector<std::unique_ptr<PatternMatchingRule>> rules_];
    D --> E[RuleRegistry::initialize()];
    E --> F{RuleVerifier::verify()};
    F -- Verified --> G[PatternStorage::add_pattern_for_rule()];
    F -- Rejected --> H[rejected_rule_count_++];
    G --> I[RuleRegistry::find_match()];
    I --> J[minsn_to_ast()];
    J --> K[PatternStorage::get_matching_rules()];
    K --> L{MatchBindings};
    L -- Match Found --> M[RuleRegistry::MatchResult];
    M --> N[mba_simplify_handler_t::apply()];

    subgraph Rule Registration
        A -- "PatternMatchingRule" --> B;
        B -- "std::unique_ptr<PatternMatchingRule>" --> C;
        C -- "Adds rule to internal list" --> D;
    end

    subgraph Initialization
        E -- "Called once at plugin init" --> F;
        F -- "Semantic verification" --> G;
        G -- "Adds pattern to optimized storage" --> I;
    end

    subgraph Matching
        I -- "Input: minsn_t" --> J;
        J -- "Converts microcode to AST" --> K;
        K -- "Retrieves candidate rules" --> L;
        L -- "Attempts to bind operands" --> M;
        M -- "Returns best match" --> N;
    end
```
Sources:
- [src/deobf/rules/rule_registry.h:34-41]()
- [src/deobf/rules/rule_registry.h:50]()
- [src/deobf/rules/rule_registry.h:52-53]()
- [src/deobf/rules/rule_registry.h:154-162]()
- [src/deobf/rules/rule_registry.cpp:56-62]()
- [src/deobf/rules/rule_registry.cpp:106-126]()
- [src/deobf/handlers/mba_simplify.cpp:1-23]()
- [src/deobf/deobf_types.h:59]()

For details, see [Rule Registry and Rule Families](#3.2).

## Z3 Rule Verification

To ensure the correctness and semantic equivalence of simplification rules, Chernobog integrates with the Z3 SMT solver. The `RuleVerifier` class [src/deobf/rules/rule_verifier.h]() is responsible for symbolically executing both the original pattern and its proposed replacement using Z3. This process involves `verify_instance` and `verify_constant` checks, which confirm that the replacement yields the same results as the pattern across a range of inputs and bit widths.

The `z3_solver` acts as the symbolic executor, translating microcode ASTs into Z3 expressions and checking for equivalence. This rigorous verification process is critical for maintaining the integrity of the deobfuscation. A `catalog hexdsp harness` is used to test and validate the rules, ensuring that only semantically sound transformations are applied. Rules that fail verification are rejected and logged, preventing incorrect simplifications.

### Rule Verification Process

```mermaid
graph TD
    A[PatternMatchingRule] --> B{RuleVerifier::verify(pattern, replacement)};
    B --> C[Translate AST to Z3 Expressions];
    C --> D[z3_solver::check_equivalence()];
    D -- Equivalent --> E[RuleVerificationResult::Verified];
    D -- Not Equivalent --> F[RuleVerificationResult::Disproved];
    F --> G[rejected_rule_count_++];
    E --> H[verified_rule_count_++];
    H --> I[PatternStorage::add_pattern_for_rule()];

    subgraph Rule Verification
        B -- "Input: Pattern AST, Replacement AST" --> C;
        C -- "Uses z3_solver" --> D;
        D -- "Asserts (pattern == replacement)" --> E;
        D -- "Asserts (pattern != replacement)" --> F;
        F -- "Logs rejection details" --> G;
        E -- "Rule is admitted" --> H;
        H -- "Adds to pattern storage" --> I;
    end
```
Sources:
- [src/deobf/rules/rule_registry.cpp:114]()
- [src/deobf/rules/rule_registry.cpp:124]()
- [src/deobf/rules/rule_registry.cpp:131]()
- [src/deobf/rules/rule_registry.h:103-105]()
- [src/deobf/rules/rule_verifier.h]() (Implicit, as it's the core of verification)
- [src/deobf/handlers/mba_simplify.cpp:9]()

For details, see [Z3 Rule Verification](#3.3).

## MBA Diagnostics and Semantic Audits

Chernobog includes a comprehensive diagnostic system for MBA deobfuscation, managed by `mba_diagnostics`. This system tracks various metrics, including `counters` for different outcomes, `rejection reasons` for failed matches, and a `semantic-miss framework` to understand why rules might not apply or simplify as expected.

The diagnostics capture detailed information about each match attempt, including the `outcome` (e.g., `NoIndexedPattern`, `StructuralMismatch`, `ConstantConstraint`) and specific `rejection_detail` [src/deobf/rules/rule_registry.h:74-80](). This data is crucial for identifying areas where rules are insufficient or where new obfuscation patterns emerge. The system also performs `shift/nested-read audits` and records `failure witnesses` to provide concrete examples of problematic microcode. This allows developers to analyze and improve the rule set, ensuring high-quality deobfuscation. The `docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json` and `docs/VMP_MBA_FAILURE_WITNESSES.md` files provide detailed evidence and documentation of these diagnostic capabilities.

Sources:
- [src/deobf/rules/rule_registry.h:74-80]()
- [src/deobf/rules/rule_registry.cpp:200-201]()
- [src/deobf/handlers/mba_simplify.cpp:31-45]()
- [docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json]()
- [docs/VMP_MBA_FAILURE_WITNESSES.md]()

For details, see [MBA Diagnostics and Semantic Audits](#3.4).

---

# Page: AST and Pattern Infrastructure

# AST and Pattern Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_AST_CONSTRUCTION_BOUNDS.md](docs/VMP_AST_CONSTRUCTION_BOUNDS.md)
- [docs/VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json](docs/VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json)
- [docs/VMP_AST_VALUE_IDENTITY.md](docs/VMP_AST_VALUE_IDENTITY.md)
- [docs/VMP_AST_VALUE_IDENTITY_EVIDENCE.json](docs/VMP_AST_VALUE_IDENTITY_EVIDENCE.json)
- [src/common/compat.h](src/common/compat.h)
- [src/common/simd.h](src/common/simd.h)
- [src/deobf/analysis/ast.cpp](src/deobf/analysis/ast.cpp)
- [src/deobf/analysis/ast_builder.cpp](src/deobf/analysis/ast_builder.cpp)
- [src/deobf/analysis/ast_builder.h](src/deobf/analysis/ast_builder.h)
- [src/deobf/analysis/chain_simplify.cpp](src/deobf/analysis/chain_simplify.cpp)
- [src/deobf/analysis/chain_simplify.h](src/deobf/analysis/chain_simplify.h)
- [src/deobf/analysis/mop_utils.h](src/deobf/analysis/mop_utils.h)
- [src/deobf/analysis/pattern_storage.cpp](src/deobf/analysis/pattern_storage.cpp)
- [src/deobf/analysis/pattern_storage.h](src/deobf/analysis/pattern_storage.h)

</details>



This page details the Abstract Syntax Tree (AST) and pattern matching infrastructure within Chernobog, focusing on `ast.h`, `ast_builder.h`/`ast_builder.cpp`, `mop_utils.h`, `pattern_storage.h`/`pattern_storage.cpp`, and `chain_simplify.h`/`chain_simplify.cpp`. This infrastructure is crucial for representing IDA's microcode (MBA) in a structured, analyzable format, enabling rule-based deobfuscation and simplification. It covers the conversion of microcode operands (`mop_t`) and instructions (`minsn_t`) into an AST, the identity and hashing of these AST nodes using `MopKey`, the storage of patterns, and utilities for simplifying operand chains. A key aspect is the bounded construction and comparison of ASTs to prevent exponential explosion and handle cyclic or excessively large microcode structures.

## AST Representation and Building

The core of the AST infrastructure is the conversion of IDA's microcode into a more abstract, tree-like representation. This allows for easier pattern matching and manipulation. The `chernobog::ast` namespace defines the AST types and conversion logic.

### Supported MBA Opcodes

Not all microcode operations are converted to AST. A static set `MBA_OPCODES` in `ast.cpp` defines the microcode operations that can be represented as AST nodes. These typically include arithmetic, logical, and bitwise operations, as well as some flag-setting operations.
[src/deobf/analysis/ast.cpp:14-18]()

```cpp
static const std::set<mcode_t> MBA_OPCODES = {
    m_add,  m_sub,   m_mul,  m_udiv,  m_sdiv, m_umod,  m_smod,  m_and,   m_or,
    m_xor,  m_shl,   m_shr,  m_sar,   m_bnot, m_neg,   m_lnot,  m_low,   m_high,
    m_xds,  m_xdu,   m_sets, m_seto,  m_setp, m_setnz, m_setz,  m_setae, m_setb,
    m_seta, m_setbe, m_setg, m_setge, m_setl, m_setle, m_cfadd, m_ofadd};

bool is_mba_opcode(mcode_t op) { return MBA_OPCODES.count(op) > 0; }
```
[src/deobf/analysis/ast.cpp:14-21]()

### AST Construction Bounds

Building ASTs from complex microcode can be resource-intensive. To mitigate this, Chernobog implements strict bounds on AST construction and comparison. These bounds are defined by `ast_depth_limit`, `ast_visit_limit`, `ast_text_limit`, and `ast_total_text_limit`.
[src/deobf/analysis/ast_builder.h:40-43]()

The `StructureAudit` class [src/deobf/analysis/ast_builder.cpp:12-163]() is responsible for enforcing these limits during AST construction. It tracks:
*   **Depth:** Maximum recursion depth to prevent stack overflows and handle deeply nested microcode.
*   **Visits:** Total number of instruction/operand visits to prevent exponential explosion.
*   **Text Bytes:** Limits on the size of string payloads (e.g., helper names, string literals).
*   **Cycles:** Detects and rejects cyclic operand structures.

If any of these limits are exceeded, the AST construction is rejected, and an `AstBuildReport` [src/deobf/analysis/ast_builder.h:34-38]() is generated with the corresponding `AstBuildStatus` [src/deobf/analysis/ast_builder.h:22-32](). This ensures that only well-formed and bounded ASTs are processed.

#### AST Construction Flow
```mermaid
graph TD
    A[minsn_to_ast(minsn_t* ins)] --> B{Validate AST Structure?};
    B -- "Yes (validate_ast_structure)" --> C[StructureAudit::instruction(ins, 0)];
    C -- "Audit OK" --> D[MopKey::from_mop for each operand];
    C -- "Audit Failed (e.g., Cycle, DepthLimit)" --> E[Return nullptr / Incomplete MopKey];
    D --> F[AstBuilderContext::get(MopKey)];
    F -- "Found in cache" --> G[Return cached AstPtr];
    F -- "Not in cache" --> H[Create new AstNode/AstLeaf];
    H --> I[Recursively convert child operands];
    I --> J[AstBuilderContext::add(MopKey, AstPtr)];
    J --> G;
    G --> K[Return AstPtr];

    subgraph "AST Construction Bounds"
        C -- "Depth > ast_depth_limit" --> E;
        C -- "Visits > ast_visit_limit" --> E;
        C -- "Text Bytes > ast_text_limit / ast_total_text_limit" --> E;
        C -- "Cycle Detected" --> E;
        C -- "Malformed/Unsupported Operand" --> E;
    end
```
**Diagram: AST Construction Flow with Bounding**
Sources: [src/deobf/analysis/ast_builder.cpp:12-163](), [src/deobf/analysis/ast_builder.h:40-43](), [src/deobf/analysis/ast_builder.h:22-32](), [src/deobf/analysis/ast_builder.h:34-38]()

## MopKey Identity and Deduplication

`MopKey` [src/deobf/analysis/ast_builder.h:55-114]() is a crucial component for efficiently identifying and deduplicating microcode operands (`mop_t`) within the AST. It serves as a cache key for `AstBuilderContext`.

### MopKey Structure

A `MopKey` encapsulates the essential identifying characteristics of a `mop_t` operand:
*   `hash`: A pre-computed hash for fast comparison.
*   `value1`, `value2`: Primary and secondary identifiers, type-dependent (e.g., register ID, number value, global address, stack offset).
*   `frame`: Identity of the parent `mba_t` for stack/local variables.
*   `size`: Full SDK size of the operand.
*   `type`: The `mopt_t` enum value.
*   `valnum`: Value number, indicating semantic equivalence.
*   `properties`: Operand properties (`oprops`).
*   `complete`: A flag indicating if the key was constructed without hitting any bounding limits or malformed payloads. Incomplete keys are never cached.

The `MopKey::from_mop` static method [src/deobf/analysis/ast_builder.h:67]() is responsible for creating a `MopKey` from a `mop_t`, performing the necessary structural audit.

### Strict Operand Comparison

The `mops_equal_strict_internal` function [src/deobf/analysis/ast.cpp:120-173]() provides a strict, recursive comparison of `mop_t` operands. This comparison includes nested operand metadata, value numbers, properties, and frame ownership. It also incorporates bounded recursion to reject cyclic or excessively large comparisons, similar to the AST construction bounds. This strict comparison is vital for ensuring that two `mop_t` instances are truly identical in their relevant properties.

### AstBuilderContext

The `AstBuilderContext` class [src/deobf/analysis/ast_builder.h:121-154]() uses `MopKey` to implement deduplication. It stores a mapping from `MopKey` to `AstPtr` using an `std::unordered_map`. This allows for `O(1)` average-case lookup, preventing the creation of redundant AST nodes when the same microcode operand appears multiple times. This is a significant optimization to avoid exponential explosion in AST size.

```mermaid
classDiagram
    class mop_t {
        +mopt_t t
        +int size
        +uint16 valnum
        +uint8 oprops
        +union { ... } payload
    }

    class MopKey {
        +uint64_t hash
        +uint64_t value1
        +uint64_t value2
        +uint64_t frame
        +int32_t size
        +uint16_t type
        +uint16_t valnum
        +uint8_t properties
        +bool complete
        +static MopKey from_mop(const mop_t& mop, AstBuildReport* report)
        +operator==(const MopKey& other)
        +operator<(const MopKey& other)
    }

    class AstBuildReport {
        +AstBuildStatus status
        +size_t visits
        +size_t instructions
        +size_t text_bytes
        +size_t maximum_depth
    }

    class StructureAudit {
        -AstBuildReport& report_
        -std::set<const void*> active_
        +instruction(const minsn_t* ins, size_t depth)
        +operand(const mop_t& mop, size_t depth)
    }

    class AstBuilderContext {
        -std::unordered_map~MopKey, AstPtr, MopKey::Hash~ mop_to_ast_
        +has(const MopKey& key)
        +get(const MopKey& key)
        +add(const MopKey& key, AstPtr ast)
    }

    mop_t "1" -- "1" MopKey : "converted to"
    MopKey "1" -- "1" AstBuildReport : "reports status during creation"
    StructureAudit "1" -- "1" AstBuildReport : "updates"
    StructureAudit "1" -- "N" mop_t : "audits"
    AstBuilderContext "1" -- "N" MopKey : "uses as key"
    AstBuilderContext "1" -- "N" AstPtr : "stores value"
```
**Diagram: MopKey and AST Building Components**
Sources: [src/deobf/analysis/ast_builder.h:55-114](), [src/deobf/analysis/ast_builder.h:34-38](), [src/deobf/analysis/ast_builder.cpp:12-163](), [src/deobf/analysis/ast_builder.h:121-154](), [src/deobf/analysis/ast.cpp:120-173]()

## Pattern Storage

The `PatternStorage` class [src/deobf/analysis/pattern_storage.h:53-80]() is designed for efficient lookup of pattern matching rules. It stores `AstPtr` patterns associated with `PatternMatchingRule` objects.

### Storage Mechanism

Patterns are indexed by their root opcode. This allows for quick retrieval of relevant rules based on the top-level operation of a candidate AST.
*   `patterns_by_opcode_`: An `std::unordered_map` where the key is an integer representing the `mcode_t` of the root AST node (or -1 for leaf patterns), and the value is a `std::vector` of `RulePatternInfo`.
*   `RulePatternInfo`: A simple struct holding a pointer to the `PatternMatchingRule` and the `AstPtr` of its pattern.
[src/deobf/analysis/pattern_storage.h:41-46](), [src/deobf/analysis/pattern_storage.h:74-75]()

### Operations

*   `add_pattern_for_rule(AstPtr pattern, PatternMatchingRule *rule)`: Adds a pattern to the storage. It determines the root opcode and stores the pattern in the corresponding vector. This is an `O(1)` amortized operation.
[src/deobf/analysis/pattern_storage.cpp:23-41]()
*   `get_matching_rules(AstPtr candidate)`: Retrieves all `RulePatternInfo` entries whose patterns have the same root opcode as the `candidate` AST. This is an `O(1)` lookup.
[src/deobf/analysis/pattern_storage.cpp:43-66]()

```mermaid
classDiagram
    class AstNode {
        +mcode_t opcode
        +AstPtr left
        +AstPtr right
        +AstPtr dest
        +bool is_node()
    }

    class AstLeaf {
        +mop_t mop
        +bool is_leaf()
    }

    class PatternMatchingRule {
        // ... rule definition ...
    }

    class RulePatternInfo {
        +PatternMatchingRule* rule
        +AstPtr pattern
    }

    class PatternStorage {
        -std::unordered_map~int, std::vector~RulePatternInfo~~ patterns_by_opcode_
        -static const std::vector~RulePatternInfo~ empty_patterns_
        -size_t total_patterns_
        +add_pattern_for_rule(AstPtr pattern, PatternMatchingRule* rule)
        +get_matching_rules(AstPtr candidate)
    }

    AstNode <|-- AstPtr
    AstLeaf <|-- AstPtr
    RulePatternInfo "1" -- "1" PatternMatchingRule : "associated with"
    RulePatternInfo "1" -- "1" AstPtr : "holds"
    PatternStorage "1" -- "N" RulePatternInfo : "stores"
    PatternStorage "1" -- "N" AstPtr : "indexes by root opcode of"
```
**Diagram: Pattern Storage Structure**
Sources: [src/deobf/analysis/pattern_storage.h:53-80](), [src/deobf/analysis/pattern_storage.h:41-46](), [src/deobf/analysis/pattern_storage.h:74-75](), [src/deobf/analysis/pattern_storage.cpp:23-41](), [src/deobf/analysis/pattern_storage.cpp:43-66]()

## Chain Simplification

The `ChainSimplifier` class [src/deobf/analysis/chain_simplify.cpp:10-189]() provides utilities for simplifying chains of microcode operations, particularly for associative and commutative operations like `m_add`, `m_xor`, `m_and`, and `m_or`.

### Core Functionality

*   **`flatten_chain`**: This function takes a microcode instruction (`minsn_t`) and an `mcode_t` (e.g., `m_xor`) and flattens a chain of operations with the same opcode into a linear list of operands and constants. For example, `(A XOR B) XOR C` becomes `[A, B, C]`. It handles special cases like `~x` in an XOR chain, treating it as `x ^ (-1)`.
[src/deobf/analysis/chain_simplify.cpp:180-189]()
*   **`remove_identity_pairs`**: After flattening, this function identifies and removes identity pairs within the operand list. For example, `A XOR A` simplifies to `0`. This is optimized with prefetching and in-place removal.
[src/deobf/analysis/chain_simplify.cpp:196-230]()
*   **Identity and Absorbing Elements**: `get_identity_element` [src/deobf/analysis/chain_simplify.cpp:97-112]() and `has_absorbing_element` [src/deobf/analysis/chain_simplify.cpp:114-132]() provide the identity (e.g., 0 for ADD/XOR, all-ones for AND) and absorbing (e.g., 0 for AND, all-ones for OR) elements for various operations.

### Operand Utilities (`mop_utils.h`)

The `chernobog::mop` namespace in `mop_utils.h` [src/deobf/analysis/mop_utils.h:1-244]() provides optimized utilities for `mop_t` operands, which are heavily used by `ChainSimplifier` and other parts of the AST infrastructure.

*   **`equal_ignore_size`**: A fast, recursive equality check for `mop_t` operands that ignores size differences, useful for pattern matching where operand width might vary.
[src/deobf/analysis/mop_utils.h:28-87]()
*   **`hash`**: A fast hash computation for `mop_t` operands, used for hash tables and deduplication. It combines hashes of the operand type and its specific payload.
[src/deobf/analysis/mop_utils.h:93-169]()
*   **`is_const`, `get_const_value`**: Utilities to check if an operand is a constant and retrieve its value.
[src/deobf/analysis/mop_utils.h:173-186]()
*   **`is_bnot_of`, `is_neg_of`**: Functions to identify if an operand is the bitwise or arithmetic negation of another.
[src/deobf/analysis/mop_utils.h:191-210]()

These utilities are optimized with `SIMD_FORCE_INLINE` and branch hints (`SIMD_LIKELY`/`SIMD_UNLIKELY`) for performance.
[src/common/simd.h:62-69]()

```mermaid
graph TD
    A[minsn_t input] --> B{Is opcode associative/commutative?};
    B -- "Yes (e.g., m_xor)" --> C[ChainSimplifier::flatten_chain];
    C --> D[std::vector<chain_operand_t> operands];
    C --> E[std::vector<uint64_t> constants];
    D --> F[ChainSimplifier::remove_identity_pairs];
    E --> F;
    F --> G[Simplified operands/constants];
    B -- "No" --> H[No chain simplification];

    subgraph "Mop Utilities"
        I[mop_t a, mop_t b] --> J[mop::equal_ignore_size(a, b)];
        K[mop_t m] --> L[mop::hash(m)];
        M[mop_t m] --> N[mop::is_const(m)];
        O[mop_t a, mop_t b] --> P[mop::is_bnot_of(a, b)];
    end

    J -- "Used by" --> C;
    J -- "Used by" --> F;
    L -- "Used by" --> MopKey;
```
**Diagram: Chain Simplification and Mop Utilities**
Sources: [src/deobf/analysis/chain_simplify.cpp:10-189](), [src/deobf/analysis/chain_simplify.cpp:196-230](), [src/deobf/analysis/chain_simplify.cpp:97-112](), [src/deobf/analysis/chain_simplify.cpp:114-132](), [src/deobf/analysis/mop_utils.h:1-244](), [src/deobf/analysis/mop_utils.h:28-87](), [src/deobf/analysis/mop_utils.h:93-169](), [src/deobf/analysis/mop_utils.h:173-186](), [src/deobf/analysis/mop_utils.h:191-210]()

## Construction Bounds Evidence

The implementation of AST construction bounds is rigorously tested and documented. The `VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json` [docs/VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json:1-280]() and `VMP_AST_CONSTRUCTION_BOUNDS.md` [docs/VMP_AST_CONSTRUCTION_BOUNDS.md:1-191]() files provide detailed evidence and rationale for these bounds.

Key aspects include:
*   **Explicit Limits**: `maximum_depth` (64), `maximum_charged_visits` (1024), `maximum_checked_string_payload_bytes` (4095), and `maximum_total_checked_string_bytes_including_terminators` (65536).
[docs/VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json:11-15]()
*   **Cycle Detection**: The `StructureAudit` actively detects cycles in operand payloads and rejects them. This prevents infinite recursion.
[docs/VMP_AST_CONSTRUCTION_BOUNDS.md:16-17]()
*   **Incomplete Keys**: `MopKey` instances that result from a failed audit (e.g., due to exceeding bounds or cycles) are marked as `complete = false` and are never cached or used for deduplication.
[src/deobf/analysis/ast_builder.h:65]()
*   **Counterfactual Testing**: Specific tests demonstrate that without these bounds, cyclic microcode structures would lead to crashes (e.g., signal 11), while with the bounds, they are gracefully rejected.
[docs/VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json:43-75]()

Similarly, `VMP_AST_VALUE_IDENTITY_EVIDENCE.json` [docs/VMP_AST_VALUE_IDENTITY_EVIDENCE.json:1-330]() and `VMP_AST_VALUE_IDENTITY.md` [docs/VMP_AST_VALUE_IDENTITY.md:1-194]() detail the evolution and verification of `MopKey`'s identity contract, including the expansion of `MopKey` to 64 bytes to include `valnum`, `oprops`, and frame ownership for more precise identity.
[docs/VMP_AST_VALUE_IDENTITY_EVIDENCE.json:28-30]()

Sources: [docs/VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json:1-280](), [docs/VMP_AST_CONSTRUCTION_BOUNDS.md:1-191](), [docs/VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json:11-15](), [docs/VMP_AST_CONSTRUCTION_BOUNDS.md:16-17](), [src/deobf/analysis/ast_builder.h:65](), [docs/VMP_AST_CONSTRUCTION_BOUNDS_EVIDENCE.json:43-75](), [docs/VMP_AST_VALUE_IDENTITY_EVIDENCE.json:1-330](), [docs/VMP_AST_VALUE_IDENTITY.md:1-194](), [docs/VMP_AST_VALUE_IDENTITY_EVIDENCE.json:28-30]()

---

# Page: Rule Registry and Rule Families

# Rule Registry and Rule Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_MBA_FAILURE_WITNESSES.md](docs/VMP_MBA_FAILURE_WITNESSES.md)
- [docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json](docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json)
- [src/common/z3_utils.h](src/common/z3_utils.h)
- [src/deobf/analysis/ast.h](src/deobf/analysis/ast.h)
- [src/deobf/handlers/mba_simplify.cpp](src/deobf/handlers/mba_simplify.cpp)
- [src/deobf/handlers/mba_simplify.h](src/deobf/handlers/mba_simplify.h)
- [src/deobf/handlers/select_chain.cpp](src/deobf/handlers/select_chain.cpp)
- [src/deobf/handlers/select_chain.h](src/deobf/handlers/select_chain.h)
- [src/deobf/handlers/vm_mba.cpp](src/deobf/handlers/vm_mba.cpp)
- [src/deobf/handlers/vm_mba.h](src/deobf/handlers/vm_mba.h)
- [src/deobf/rules/pattern_rule.h](src/deobf/rules/pattern_rule.h)
- [src/deobf/rules/rule_registry.cpp](src/deobf/rules/rule_registry.cpp)
- [src/deobf/rules/rule_registry.h](src/deobf/rules/rule_registry.h)
- [src/deobf/rules/rules_add.cpp](src/deobf/rules/rules_add.cpp)
- [src/deobf/rules/rules_add.h](src/deobf/rules/rules_add.h)
- [src/deobf/rules/rules_and.h](src/deobf/rules/rules_and.h)
- [src/deobf/rules/rules_misc.h](src/deobf/rules/rules_misc.h)
- [src/deobf/rules/rules_or.h](src/deobf/rules/rules_or.h)
- [src/deobf/rules/rules_sub.cpp](src/deobf/rules/rules_sub.cpp)
- [src/deobf/rules/rules_sub.h](src/deobf/rules/rules_sub.h)
- [src/deobf/rules/rules_xor.h](src/deobf/rules/rules_xor.h)
- [tests/verify_mba_failure_capture.py](tests/verify_mba_failure_capture.py)
- [tests/z3_tests.cpp](tests/z3_tests.cpp)

</details>



This page details the implementation of the Microcode-Based Analysis (MBA) rule registry and the organization of rule families within Chernobog. The core components are `RuleRegistry` (defined in [src/deobf/rules/rule_registry.h]()), which manages all simplification rules, and `PatternMatchingRule` (defined in [src/deobf/rules/pattern_rule.h]()), the base class for individual rules. These rules are applied by the `mba_simplify_handler_t` ([src/deobf/handlers/mba_simplify.h]()) to simplify microcode, and their admission is governed by a verification process, including Z3-based semantic checks.

## Rule Registry (`RuleRegistry`)

The `RuleRegistry` is a singleton class responsible for managing all MBA simplification rules. It provides mechanisms for rule registration, initialization, matching, and statistics tracking.

### Singleton Implementation

The `RuleRegistry` is implemented as a heap-allocated singleton that intentionally leaks on exit [src/deobf/rules/rule_registry.cpp:38-51](). This design choice is crucial because `mop_t` members within the AST nodes (used by rules) call IDA functions in their destructors. If the `RuleRegistry` were statically destroyed, IDA's library might already be unloaded, leading to crashes. By leaking the singleton, its destructor is never called, avoiding this issue.

### Registration and Initialization

Rules are registered using the `REGISTER_MBA_RULE` macro [src/deobf/rules/rule_registry.h:154-162](). This macro ensures that each rule is automatically registered with the `RuleRegistry` instance during static initialization.

The `initialize()` method [src/deobf/rules/rule_registry.cpp:65-81]() builds the internal `PatternStorage` [src/deobf/rules/rule_registry.h:132]() and performs semantic verification of each registered rule using a `RuleVerifier` [src/deobf/rules/rule_registry.cpp:106-133](). Rules that fail verification are rejected and logged. The `rebuild_storage_locked()` method [src/deobf/rules/rule_registry.cpp:90-136]() handles the actual reconstruction of the pattern storage and re-verification.

```mermaid
graph TD
    A[RuleRegistry::instance()] --> B{REGISTER_MBA_RULE(RuleClass)};
    B --> C[RuleRegistry::register_rule(unique_ptr<PatternMatchingRule>)];
    C --> D[rules_ vector];
    D --> E[RuleRegistry::initialize()];
    E --> F[rebuild_storage_locked()];
    F --> G[PatternStorage(1)];
    F --> H[RuleVerifier::verify(pattern, replacement)];
    H -- "Verified" --> I[storage_.add_pattern_for_rule()];
    H -- "Rejected" --> J[rejected_rule_count_++];
    I --> K[certified_patterns_];
    F --> L[initialized_ = true];
```
**Diagram 3.2.1 - Rule Registration and Initialization Flow**
Sources: [src/deobf/rules/rule_registry.cpp:38-136](), [src/deobf/rules/rule_registry.h:154-162]()

### Matching

The `find_match()` method [src/deobf/rules/rule_registry.cpp:165-200]() is the primary interface for finding applicable rules for a given microcode instruction (`minsn_t`). It first converts the `minsn_t` into an Abstract Syntax Tree (AST) using `minsn_to_ast()` [src/deobf/rules/rule_registry.cpp:178](). Then, it queries the `PatternStorage` to get a list of potentially matching rules based on the AST's structure.

The matching process is optimized to avoid heap allocations per attempt by using stack-allocated `MatchBindings` [src/deobf/rules/rule_registry.cpp:195-196](). Each potential match is then evaluated, and if a rule's pattern structurally matches the candidate AST, its `check_candidate()` and `check_constants()` methods are invoked for further validation.

### Statistics and Diagnostics

The `RuleRegistry` tracks various statistics, including `total_matches_`, `successful_matches_`, `verified_rule_count_`, and `rejected_rule_count_` [src/deobf/rules/rule_registry.h:142-145](). These statistics provide insights into the effectiveness and performance of the rule set. The `MatchResult` structure [src/deobf/rules/rule_registry.h:68-83]() captures detailed information about each match attempt, including the outcome, rejection details, and the rule that was rejected. This information is used by `mba_diagnostics` [src/deobf/analysis/mba_diagnostics.hpp]() for logging and analysis.

The `docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json` and `docs/VMP_MBA_FAILURE_WITNESSES.md` documents provide detailed insights into the failure witnesses and diagnostic capabilities of the rule matching system. They describe how `MatchFailure` outputs are used to record the reason for a failed match, including the kind of failure, the pattern and candidate paths, and numeric details [docs/VMP_MBA_FAILURE_WITNESSES.md:12-43]().

```mermaid
graph TD
    A[minsn_t instruction] --> B[minsn_to_ast(instruction)];
    B --> C[AstPtr candidate];
    C --> D[RuleRegistry::find_match(candidate)];
    D --> E[storage_.get_matching_rules(candidate)];
    E -- "List of rules" --> F{For each rule in list};
    F --> G[PatternMatchingRule::get_pattern()];
    G --> H[MatchBindings];
    H --> I{Pattern matches candidate?};
    I -- "Yes" --> J{Rule::check_candidate(candidate)?};
    J -- "Yes" --> K{Rule::check_constants(bindings)?};
    K -- "Yes" --> L[MatchResult (successful)];
    K -- "No" --> M[MatchResult (constant_rejection)];
    J -- "No" --> N[MatchResult (candidate_rejection)];
    I -- "No" --> O[MatchResult (structural_mismatch)];
    D -- "No indexed pattern" --> P[MatchResult (no_indexed_pattern)];
    L --> Q[RuleRegistry::successful_matches_++];
    Q --> R[Return MatchResult];
    M --> R; N --> R; O --> R; P --> R;
```
**Diagram 3.2.2 - Rule Matching Process**
Sources: [src/deobf/rules/rule_registry.cpp:165-200](), [src/deobf/rules/rule_registry.h:68-83]()

## Pattern Matching Rule (`PatternMatchingRule`)

The `PatternMatchingRule` class [src/deobf/rules/pattern_rule.h:38-94]() is the abstract base class for all MBA simplification rules. Each concrete rule must implement `name()`, `get_pattern()`, and `get_replacement()`.

### Rule Definition

- `name()`: Returns a unique name for the rule [src/deobf/rules/pattern_rule.h:48]().
- `get_pattern()`: Returns an `AstPtr` representing the obfuscated microcode pattern to be matched [src/deobf/rules/pattern_rule.h:51]().
- `get_replacement()`: Returns an `AstPtr` representing the simplified microcode pattern that will replace the matched obfuscated pattern [src/deobf/rules/pattern_rule.h:54]().

Rules can also optionally override `check_candidate()` [src/deobf/rules/pattern_rule.h:61]() for additional validation after a structural match, and `check_constants()` [src/deobf/rules/pattern_rule.h:65]() to enforce constraints on named constants within the pattern.

Helper functions like `x_0()`, `c_1()`, `add()`, `sub()`, etc., are provided to simplify the construction of AST patterns [src/deobf/rules/pattern_rule.h:125-149]().

### Applying Replacements

The `apply_replacement()` method [src/deobf/rules/pattern_rule.h:74-77]() takes the `MatchBindings` (captured operands from the matched pattern) and constructs a new `minsn_t` based on the rule's replacement AST. This new instruction then replaces the original obfuscated instruction in the microcode block.

## Rule Families

Chernobog organizes its MBA simplification rules into various families, each addressing specific types of obfuscation or mathematical identities. These families are typically implemented in separate header/source files and included by `mba_simplify.cpp` to ensure registration.

### Arithmetic Rules

- **Addition Rules (`rules_add.h`, `rules_add.cpp`)**: Contains rules for simplifying additions, including identities like `x + 0 = x` and more complex patterns involving bitwise operations.
- **Subtraction Rules (`rules_sub.h`, `rules_sub.cpp`)**: Implements various subtraction identities, such as Hacker's Delight rules (`x + ~y + 1 = x - y`) and negation-based simplifications (`x + (-y) = x - y`).
- **Multiplication Rules**: While not explicitly listed as a separate family in the provided headers, multiplication patterns would follow a similar structure.

### Bitwise Rules

- **AND Rules (`rules_and.h`)**: Simplifies bitwise AND operations.
- **OR Rules (`rules_or.h`)**: Simplifies bitwise OR operations.
- **XOR Rules (`rules_xor.h`)**: Simplifies bitwise XOR operations, often used in obfuscation.

### Miscellaneous and Predicate Rules

- **Miscellaneous Rules (`rules_misc.h`)**: Catches various other simplification patterns that don't fit neatly into arithmetic or bitwise categories.
- **Predicate Rules (`rules_predicate.h`)**: Focuses on simplifying conditional expressions and predicates.

The `mba_simplify_handler_t` includes all these rule headers [src/deobf/handlers/mba_simplify.cpp:13-19]() to ensure that all rules are registered with the `RuleRegistry` during initialization.

## MBA Simplification Handler (`mba_simplify_handler_t`)

The `mba_simplify_handler_t` [src/deobf/handlers/mba_simplify.h]() is a microcode handler responsible for applying the registered MBA simplification rules. It iterates through microcode instructions and attempts to find and apply simplification rules.

The `mba_simplify_handler_t` uses the `RuleRegistry::find_match()` method to identify applicable rules. If a match is found and verified, the rule's `apply_replacement()` method is called to transform the microcode. This process is central to the deobfuscation pipeline.

## VM MBA Admission (`vm_mba_handler_t`)

The `vm_mba_handler_t` [src/deobf/handlers/vm_mba.h]() is another microcode handler that plays a role in the deobfuscation process, particularly in the context of virtual machine (VM) obfuscation. While `mba_simplify_handler_t` focuses on general microcode simplification, `vm_mba_handler_t` likely deals with patterns specific to VM-protected code.

It maintains various caches and data structures, such as `candidates_`, `summaries_`, `carrier_hits_`, and `pair_no_compact_cache_` [src/deobf/handlers/vm_mba.cpp:44-46](), to track and optimize the analysis of VM-specific microcode patterns. The `carrier_pool()` function [src/deobf/handlers/vm_mba.cpp:69-101]() suggests that it might use specific "carrier" values or patterns to identify and simplify VM-related constructs.

The `vm_mba_handler_t` also includes extensive debugging capabilities, logging microcode transformations to a file if `CHERNOBOG_VM_DEBUG` is enabled [src/deobf/handlers/vm_mba.cpp:18-41](). This is crucial for understanding and refining VM-specific deobfuscation rules.

## Z3 Rule Verification

Before a rule is admitted into the `PatternStorage` for active matching, it undergoes semantic verification using Z3. The `RuleVerifier` class [src/deobf/rules/rule_verifier.h]() (not fully shown but referenced in [src/deobf/rules/rule_registry.cpp:102]()) is responsible for this. It uses a `z3_solver` [src/deobf/analysis/z3_solver.h]() to symbolically execute both the pattern and its proposed replacement. If the Z3 solver can prove that the pattern and replacement are semantically equivalent across various bit widths and input values, the rule is certified and added to the registry. Otherwise, it is rejected. This ensures that only mathematically sound simplification rules are applied, preventing incorrect transformations.

The `CHERNOBOG_CATALOG_TEST` macro [src/deobf/rules/rule_registry.cpp:99-105]() enables a specific testing mode where the `RuleVerifier` is given a fixed timeout, indicating that the CI environment certifies catalog semantics rather than relying on runtime deadlines.

Sources:
- [src/deobf/rules/rule_registry.cpp:38-200]()
- [src/deobf/rules/rule_registry.h:1-170]()
- [src/deobf/rules/pattern_rule.h:1-168]()
- [src/deobf/handlers/mba_simplify.cpp:1-22]()
- [src/deobf/handlers/mba_simplify.h]()
- [src/deobf/handlers/vm_mba.cpp:1-67]()
- [src/deobf/handlers/vm_mba.h]()
- [src/deobf/rules/rules_add.h]()
- [src/deobf/rules/rules_sub.h:1-221]()
- [src/deobf/rules/rules_and.h]()
- [src/deobf/rules/rules_or.h]()
- [src/deobf/rules/rules_xor.h]()
- [src/deobf/rules/rules_misc.h]()
- [src/deobf/rules/rules_predicate.h]()
- [src/deobf/analysis/ast.h:1-218]()
- [docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json:1-175]()
- [docs/VMP_MBA_FAILURE_WITNESSES.md:1-122]()
- [tests/verify_mba_failure_capture.py:1-160]()

---

# Page: Z3 Rule Verification

# Z3 Rule Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_TYPED_PREDICATES.md](docs/VMP_TYPED_PREDICATES.md)
- [docs/VMP_TYPED_PREDICATES_CORPUS.md](docs/VMP_TYPED_PREDICATES_CORPUS.md)
- [docs/VMP_TYPED_PREDICATES_CORPUS_CAPTURE.json.gz](docs/VMP_TYPED_PREDICATES_CORPUS_CAPTURE.json.gz)
- [docs/VMP_TYPED_PREDICATES_CORPUS_EVIDENCE.json](docs/VMP_TYPED_PREDICATES_CORPUS_EVIDENCE.json)
- [docs/VMP_TYPED_PREDICATES_EVIDENCE.json](docs/VMP_TYPED_PREDICATES_EVIDENCE.json)
- [src/deobf/analysis/z3_solver.cpp](src/deobf/analysis/z3_solver.cpp)
- [src/deobf/analysis/z3_solver.h](src/deobf/analysis/z3_solver.h)
- [src/deobf/rules/rule_verifier.cpp](src/deobf/rules/rule_verifier.cpp)
- [src/deobf/rules/rule_verifier.h](src/deobf/rules/rule_verifier.h)
- [src/deobf/rules/rules_predicate.cpp](src/deobf/rules/rules_predicate.cpp)
- [src/deobf/rules/rules_predicate.h](src/deobf/rules/rules_predicate.h)
- [tests/CATALOG_HARNESS.md](tests/CATALOG_HARNESS.md)
- [tests/SYMBOLIC_EXECUTOR.md](tests/SYMBOLIC_EXECUTOR.md)
- [tests/catalog_tests.cpp](tests/catalog_tests.cpp)
- [tests/ida_predicate_shapes_probe.py](tests/ida_predicate_shapes_probe.py)
- [tests/mba_match_replay_tests.py](tests/mba_match_replay_tests.py)
- [tests/symbolic_executor_hexdsp.h](tests/symbolic_executor_hexdsp.h)
- [tests/symbolic_executor_tests.cpp](tests/symbolic_executor_tests.cpp)
- [tests/verify_predicate_shapes.py](tests/verify_predicate_shapes.py)

</details>



This page details the `RuleVerifier` class, its methods `verify_instance` and `verify_constant`, the underlying Z3 symbolic executor, and the `catalog_hexdsp` harness used for testing. The primary purpose of these components is to semantically verify microcode optimization rules using Z3, ensuring that proposed transformations maintain equivalence. This verification is crucial for the correctness of deobfuscation passes, especially for predicate constant folding.

Sources:
* [src/deobf/rules/rule_verifier.h:1-106]()
* [src/deobf/rules/rule_verifier.cpp:1-642]()
* [src/deobf/analysis/z3_solver.h:1-437]()
* [src/deobf/analysis/z3_solver.cpp:1-2237]()
* [tests/catalog_tests.cpp:1-1748]()
* [tests/CATALOG_HARNESS.md:1-215]()
* [tests/symbolic_executor_tests.cpp:1-195]()
* [tests/SYMBOLIC_EXECUTOR.md:1-112]()
* [docs/VMP_TYPED_PREDICATES.md:1-152]()

## RuleVerifier

The `RuleVerifier` class [src/deobf/rules/rule_verifier.h:66-103]() is responsible for proving the bitvector equivalence of microcode patterns and their proposed replacements. It uses the Z3 SMT solver to perform these proofs, operating on various operand widths (8, 16, 32, and 64 bits).

The verifier is initialized with a timeout and an optional resource limit for Z3 [src/deobf/rules/rule_verifier.h:71](). This prevents Z3 from running indefinitely on complex or unprovable expressions.

### Rule Verification Status

The outcome of a verification attempt is encapsulated in a `RuleVerificationResult` struct [src/deobf/rules/rule_verifier.h:26-33](), which includes a `RuleVerificationStatus` enum [src/deobf/rules/rule_verifier.h:18-24]() and a detailed message. Only rules that achieve `RuleVerificationStatus::VERIFIED` are admitted into the runtime registry. Other statuses, such as `DISPROVED`, `UNSUPPORTED`, or `UNKNOWN`, lead to the rejection of the rule.

```mermaid
enumDiagram
  direction LR
  RuleVerificationStatus : VERIFIED
  RuleVerificationStatus : DISPROVED
  RuleVerificationStatus : UNSUPPORTED
  RuleVerificationStatus : UNKNOWN
```

The `RuleVerificationResult` also tracks the `bit_width` of the expression being verified and a `detail` string for diagnostic purposes [src/deobf/rules/rule_verifier.h:28-31]().

### `verify_instance`

The `verify_instance` method [src/deobf/rules/rule_verifier.h:75-81]() is used to verify the semantic equivalence of an `original` microcode instruction and a `replacement` instruction at a specific program point. This method operates on instantiated, typed value trees. It does not infer reaching definitions or equality across memory writes. Explicit memory loads (`m_ldx`) are treated as independent inputs, meaning their occurrence count, binary branches, selector/address, width, and source effective address (EA) must be preserved [src/deobf/rules/rule_verifier.h:77-80]().

The `verify_instance_impl` function [src/deobf/rules/rule_verifier.cpp:89-151]() handles the translation of microcode instructions into Z3 expressions. It supports various microcode operations like `m_mov`, `m_add`, `m_sub`, bitwise operations, and comparisons. It also handles nested instructions (`mop_d`) and constants (`mop_n`) [src/deobf/rules/rule_verifier.cpp:64-68]().

Unsupported operand types, widths, or instruction properties (e.g., floating-point operations, undefined values, memory barriers, assertions) will cause the verification to be rejected [src/deobf/rules/rule_verifier.cpp:56-57]().

### `verify_constant`

The `verify_constant` method [src/deobf/rules/rule_verifier.h:84-87]() is used to verify a proposed constant value for an instruction. It checks if replacing the `original` instruction with a constant `value` maintains semantic equivalence. This method builds a borrowed value tree without copying payloads, making it efficient for synchronous queries [docs/VMP_TYPED_PREDICATES.md:37-39](). The caller retains the original destination, width, and instruction properties.

Sources:
* [src/deobf/rules/rule_verifier.h:1-106]()
* [src/deobf/rules/rule_verifier.cpp:1-642]()
* [docs/VMP_TYPED_PREDICATES.md:37-39]()

## Z3 Symbolic Executor

The `RuleVerifier` relies on a Z3-based symbolic executor for its verification tasks. This executor, defined in `src/deobf/analysis/z3_solver.h` and `src/deobf/analysis/z3_solver.cpp`, provides comprehensive symbolic execution and constraint solving capabilities.

### `z3_context_t`

The `z3_context_t` class [src/deobf/analysis/z3_solver.h:62-79]() manages the lifetime of the Z3 context and solver. It allows setting a timeout for Z3 operations to prevent indefinite analysis [src/deobf/analysis/z3_solver.h:75](). A global context `g_context` is maintained and can be reset or have its timeout configured [src/deobf/analysis/z3_solver.cpp:19-47]().

### `symbolic_var_t`

The `symbolic_var_t` class [src/deobf/analysis/z3_solver.h:85-124]() represents microcode variables symbolically. It categorizes variables into types such as `VAR_REGISTER`, `VAR_STACK`, `VAR_GLOBAL`, `VAR_LOCAL`, `VAR_TEMP`, and `VAR_MEMORY` [src/deobf/analysis/z3_solver.h:89-96](). Each symbolic variable has a kind, an ID (e.g., register number, stack offset, global address), and a size in bytes.

### `mcode_translator_t`

The `mcode_translator_t` class [src/deobf/analysis/z3_solver.h:132-186]() is responsible for converting IDA Hex-Rays microcode instructions and operands into Z3 bitvector expressions. It employs lazy symbol creation and efficient caching to memoize translations and solutions [src/deobf/analysis/z3_solver.h:19-21]().

Key functionalities include:
*   `mop_to_var`: Converts a `mop_t` (microcode operand) into a `symbolic_var_t` [src/deobf/analysis/z3_solver.cpp:79-107]().
*   `make_symbolic`: Creates a fresh symbolic variable or retrieves an existing one from the cache. It handles overlapping register views by reusing parts of existing symbolic values [src/deobf/analysis/z3_solver.cpp:132-164]().
*   `set_known_value`: Associates a `symbolic_var_t` or `mop_t` with a concrete `uint64_t` value [src/deobf/analysis/z3_solver.cpp:200-211]().
*   `set_symbolic_value`: Binds a symbolic variable to a Z3 expression, allowing the executor to propagate values across instructions [src/deobf/analysis/z3_solver.h:154-155]().
*   `invalidate_all_values`: Removes current register and memory bindings from both the executor and translator caches, retaining path assumptions and the monotonically increasing symbolic-name counter [tests/SYMBOLIC_EXECUTOR.md:6-9]().
*   `invalidate_memory_values`: Specifically invalidates only memory-related symbolic values [src/deobf/analysis/z3_solver.h:165]().

### Symbolic Execution Flow

The symbolic executor allows for:
*   **Path Constraint Solving**: `check_feasibility_with` checks persistent path assumptions with a temporary Boolean condition without retaining the condition [tests/SYMBOLIC_EXECUTOR.md:10-12]().
*   **Constant Evaluation**: `eval_result_t` [src/deobf/analysis/z3_solver.h:47-57]() indicates if an expression evaluates to a constant and provides its value and bit width.
*   **Sound Analysis**: The design aims for sound analysis, meaning it never produces incorrect results, though it may be incomplete [src/deobf/analysis/z3_solver.h:20]().

```mermaid
graph TD
    A[Microcode Instruction/Operand] --> B{mcode_translator_t::translate_insn/operand};
    B --> C{symbolic_var_t};
    C --> D{mcode_translator_t::make_symbolic};
    D --> E[Z3 Bitvector Expression];
    E --> F{z3_context_t::solver};
    F --> G{RuleVerifier::verify_instance/verify_constant};
    G --> H[RuleVerificationResult];
    H -- VERIFIED --> I[Rule Admitted];
    H -- DISPROVED/UNSUPPORTED/UNKNOWN --> J[Rule Rejected];

    subgraph Z3 Symbolic Executor
        C
        D
        E
        F
    end
```
Title: Z3 Symbolic Execution Data Flow

Sources:
* [src/deobf/analysis/z3_solver.h:1-437]()
* [src/deobf/analysis/z3_solver.cpp:1-2237]()
* [tests/SYMBOLIC_EXECUTOR.md:6-12]()

## `catalog_hexdsp` Harness

The `catalog_hexdsp` harness is a critical component for testing the `RuleVerifier` and other microcode-related functionalities in a standalone environment, decoupled from a full IDA Pro instance. It is implemented in `tests/catalog_tests.cpp` and `tests/CATALOG_HARNESS.md`.

The `chernobog_catalog_hexdsp` function [tests/catalog_tests.cpp:33-99]() acts as a mock implementation of IDA's Hex-Rays SDK functions. It is designed to intercept calls that would normally go to the IDA SDK, allowing for controlled testing of microcode operations.

### Functionality

The harness specifically handles a limited set of SDK operations:
*   `hx_minsn_t_init`: Initializes a `minsn_t` (microcode instruction) to a `m_nop` (no operation) with zeroed operands [tests/catalog_tests.cpp:35-49]().
*   `hx_mop_t_copy` / `hx_mop_t_assign`: Copies or assigns allocation-free SDK operands (`mop_z`, `mop_r`, `mop_v`). It explicitly aborts if complex or allocation-requiring operands are encountered, as these tests do not emulate full SDK behavior [tests/catalog_tests.cpp:53-78]().
*   `hx_mop_t_erase`: Erases an allocation-free operand by zeroing it out and increments a counter `empty_operand_erases` [tests/catalog_tests.cpp:82-98]().

Any other SDK operation or an attempt to use complex operands will cause the test to `std::abort()`, ensuring that the tests only rely on the explicitly mocked behavior [tests/catalog_tests.cpp:81-86](). This strictness helps identify unexpected dependencies on the full IDA SDK.

### Testing Context

The `catalog_hexdsp` harness is used in `chernobog_catalog_tests` to verify the `RuleRegistry` and `RuleVerifier` without needing a running IDA instance. This includes:
*   Verifying the production catalog of rules [tests/CATALOG_HARNESS.md:61]().
*   Testing the rejection of deliberately invalid rules, ensuring the cleanup process works correctly [tests/CATALOG_HARNESS.md:62]().
*   Checking the behavior of the `RuleVerifier` with various microcode patterns and replacements.

The harness ensures that the `RuleVerifier` can operate correctly on microcode structures, even when the full Hex-Rays environment is not available. This is crucial for continuous integration and unit testing of the deobfuscation rules.

```mermaid
graph TD
    A[RuleVerifier] --> B{Calls IDA SDK functions};
    B --> C{Force-included catalog_hexdsp.h};
    C --> D[chernobog_catalog_hexdsp function];

    D -- hx_minsn_t_init --> D1[Initialize minsn_t to m_nop];
    D -- hx_mop_t_copy/assign --> D2[Copy/Assign simple mop_t];
    D -- hx_mop_t_erase --> D3[Zero mop_t, increment empty_operand_erases];
    D -- Other SDK calls --> D4[std::abort() - Unsupported operation];

    D1 & D2 & D3 & D4 --> E[Test Assertion];
```
Title: catalog_hexdsp Harness Interaction

Sources:
* [tests/catalog_tests.cpp:33-99]()
* [tests/CATALOG_HARNESS.md:1-215]()

---

# Page: MBA Diagnostics and Semantic Audits

# 3.4 MBA Diagnostics and Semantic Audits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_INTEGER_FLAGS.md](docs/VMP_INTEGER_FLAGS.md)
- [docs/VMP_INTEGER_FLAGS_CAPTURE.json.gz](docs/VMP_INTEGER_FLAGS_CAPTURE.json.gz)
- [docs/VMP_INTEGER_FLAGS_EVIDENCE.json](docs/VMP_INTEGER_FLAGS_EVIDENCE.json)
- [docs/VMP_MBA_COMPLETE_CAPTURE.md](docs/VMP_MBA_COMPLETE_CAPTURE.md)
- [docs/VMP_MBA_COMPLETE_CAPTURE.tar.gz](docs/VMP_MBA_COMPLETE_CAPTURE.tar.gz)
- [docs/VMP_MBA_LOAD_EFFECTS.md](docs/VMP_MBA_LOAD_EFFECTS.md)
- [docs/VMP_MBA_LOAD_EFFECTS_EVIDENCE.json](docs/VMP_MBA_LOAD_EFFECTS_EVIDENCE.json)
- [docs/VMP_MBA_NESTED_READ_AUDIT.json.gz](docs/VMP_MBA_NESTED_READ_AUDIT.json.gz)
- [docs/VMP_MBA_NESTED_READ_AUDIT.md](docs/VMP_MBA_NESTED_READ_AUDIT.md)
- [docs/VMP_MBA_SEMANTIC_MISSES.md](docs/VMP_MBA_SEMANTIC_MISSES.md)
- [docs/VMP_MBA_SEMANTIC_MISSES_EVIDENCE.json](docs/VMP_MBA_SEMANTIC_MISSES_EVIDENCE.json)
- [docs/VMP_MBA_SHIFT_AUDIT.json.gz](docs/VMP_MBA_SHIFT_AUDIT.json.gz)
- [docs/VMP_MBA_SHIFT_AUDIT.md](docs/VMP_MBA_SHIFT_AUDIT.md)
- [docs/VMP_MBA_SHIFT_SDK_AUDIT.json](docs/VMP_MBA_SHIFT_SDK_AUDIT.json)
- [docs/VMP_MBA_SHIFT_SDK_ROWS.csv](docs/VMP_MBA_SHIFT_SDK_ROWS.csv)
- [docs/VMP_NESTED_MBA_AUDIT.json.gz](docs/VMP_NESTED_MBA_AUDIT.json.gz)
- [docs/VMP_NESTED_MBA_AUDIT.md](docs/VMP_NESTED_MBA_AUDIT.md)
- [docs/VMP_PROTECTED_MBA_DIAGNOSTICS.md](docs/VMP_PROTECTED_MBA_DIAGNOSTICS.md)
- [docs/VMP_PROTECTED_MBA_DIAGNOSTICS_EVIDENCE.json](docs/VMP_PROTECTED_MBA_DIAGNOSTICS_EVIDENCE.json)
- [docs/VMP_REVIEW.md](docs/VMP_REVIEW.md)
- [src/deobf/analysis/match_capture.cpp](src/deobf/analysis/match_capture.cpp)
- [src/deobf/analysis/match_capture.h](src/deobf/analysis/match_capture.h)
- [src/deobf/analysis/mba_diagnostics.cpp](src/deobf/analysis/mba_diagnostics.cpp)
- [src/deobf/analysis/mba_diagnostics.hpp](src/deobf/analysis/mba_diagnostics.hpp)
- [tests/ida_protected_mba_probe.py](tests/ida_protected_mba_probe.py)
- [tests/mba_diagnostics_tests.cpp](tests/mba_diagnostics_tests.cpp)
- [tests/mba_match_replay.py](tests/mba_match_replay.py)
- [tests/mba_matching_diagnostics.py](tests/mba_matching_diagnostics.py)
- [tests/mba_semantic_miss.py](tests/mba_semantic_miss.py)
- [tests/mba_semantic_miss_tests.py](tests/mba_semantic_miss_tests.py)
- [tests/mba_shift_sdk_oracle.cpp](tests/mba_shift_sdk_oracle.cpp)
- [tests/run_protected_mba_corpus.py](tests/run_protected_mba_corpus.py)
- [tests/verify_flag_corpus.py](tests/verify_flag_corpus.py)
- [tests/verify_mba_load_capture.py](tests/verify_mba_load_capture.py)
- [tests/verify_mba_semantic_miss.py](tests/verify_mba_semantic_miss.py)
- [tests/verify_mba_shift_sdk.py](tests/verify_mba_shift_sdk.py)
- [tests/verify_protected_mba_capture.py](tests/verify_protected_mba_capture.py)

</details>



This section details the implementation and internal workings of the Microcode-Based Analysis (MBA) diagnostics and semantic audit framework in Chernobog. Its purpose is to instrument and assess the MBA microcode matcher attempts during deobfuscation, capture diagnostic counters, record detailed rejection reasons, audit semantic misses like shifts and nested memory reads, and manage failure witnesses that aid in further analysis or debugging.

The diagnostics framework operates alongside the MBA routine simplification and matching passes to provide insight into rule application outcomes, rejection causes, and the semantic boundaries of the matcher capabilities.

---

## 3.4.1 Overview

MBA diagnostics capture detailed statistics and explanations for why certain microcode matching attempts succeed or fail. These diagnostics include:

- **Counters:** Aggregated tallies of all match attempts, subdivided by outcome classes.
- **Rejection Reasons:** Canonical, bounded textual explanations for why a candidate match was rejected.
- **Semantic-miss Framework:** Infrastructure to identify and analyze systematic failure modes such as operand width mismatches, structural mismatches, or unsupported microcode shapes.
- **Shift and Nested-Read Audits:** Specialized audits focusing on microcode involving shift operations or nested memory reads that have historically been challenging to verify or reason about.
- **Failure Witnesses:** Captured microcode "snapshots" or input states that serve as witnesses to failures or non-equivalence in matching verification.

These components enable detailed offline and online analysis for improving the MBA deobfuscation process, providing feedback for rule refinement and aiding in quantifying coverage gaps.

---

## 3.4.2 Outcome Counters and Rejection Reasons

The diagnostic system uses a fixed set of well-defined outcomes enumerating the various terminal states of a catalog attempt:

```cpp
enum class Outcome
{
    NoAst,
    NoIndexedPattern,
    StructuralMismatch,
    CandidateConstraint,
    ConstantConstraint,
    ReplacementUnavailable,
    InstanceDisproved,
    InstanceUnsupported,
    InstanceUnknown,
    CatalogApplied,
    Count,
};
```

- These outcomes cover the full pipeline from no applicable microcode AST (`NoAst`), failure to find a matching pattern (`NoIndexedPattern`), structural mismatches in pattern matching, failed candidate or constant constraints, to successful catalog rule applications.
- An internal atomic counters infrastructure aggregates all events by outcome type.
- A bounded-size sample of unique events is retained with detailed reason strings and captured input snapshots for audit.

The rejection reasons are carefully bounded for size and complexity to fit diagnostic quotas, e.g. failure reason strings are capped at 256 bytes, and numeric bindings related to constant failures are limited to 4 elements.

The function `record()` in `mba_diagnostics.cpp` manages thread-safe accounting of these events and samples, ensuring all counts increment along with retention of representative samples:

```cpp
void record(Outcome outcome, Site site, uint64_t indexed_patterns, uint64_t structural_matches,
            uint64_t candidate_rejections, uint64_t constant_rejections,
            std::string_view detail = {}, std::string_view rule = {}, const CapturedInput *input = nullptr);
```

- `Site` captures context about the microcode location: entry address, source block, instruction maturity, opcode, and width.
- Optional captured inputs (`CapturedInput`) include AST payloads that enable replay and semantic validation.

Snapshots of the counters and samples can be atomically retrieved by:

```cpp
Snapshot snapshot(bool include_inputs = false);
```

which returns a consistent diagnostic summary.

The diagnostic namespace enforces quotas, sample deduplication, and validates string identifiers for bindings to ensure diagnostic overhead is bounded in live usage.

Sources:  
- `src/deobf/analysis/mba_diagnostics.hpp:15-113`  
- `src/deobf/analysis/mba_diagnostics.cpp:8-186`  
- `tests/mba_diagnostics_tests.cpp:1-143`  

---

## 3.4.3 Semantic-Miss Framework

Semantic misses are systematic classification of candidate match failures where the matcher fails due to semantic discrepancies or unsupported microcode structures rather than random or transient reasons.

Key features of the semantic-miss framework:

- **Typed Input Contracts:** It expects normal-completion scalar microcode ASTs with unconstrained snapshot bytes; no assumptions on memory aliasing or reaching definitions beyond the captured microcode node.
- **Primitive Classification:** The system identifies primitive operation categories (binary, unary, shift, etc.), width mismatches, and operand properties that cause failures.
- **Predicate and Comparison Handling:** Special handling exists for flags and predicate instructions, requiring result width constraints.
- **Rejection Reason Parsing:** The framework understands canonical rejection reason grammars, parsing both numeric constraints and structural mismatch reasons.
- **Semantic Controls:** A comprehensive battery of controlled test cases exercises the semantics to verify rejection logic correctness and soundness.

The primitive matcher and semantic miss analysis reside mainly in the Python test harness `mba_semantic_miss.py` and `mba_semantic_miss_tests.py`, which perform detailed SMT checks using Z3:

- The class `Primitive` models a microcode root node with operand invariants, checking widths, operand kinds, and structural constraints.
- Functions like `primitive_reductions()` and `constraint_reduction()` perform SMT solver queries to verify semantic equivalence or identify counterexamples.
- The test code validates proof witnesses and attempts malformed or perturbed inputs to confirm consistency and robustness.

These components are deeply integrated with the rule registry and verifier subsystems to track and audit candidate rejections concretely.

Sources:  
- `tests/mba_semantic_miss.py:1-147`  
- `tests/mba_semantic_miss_tests.py:1-165`  
- `tests/verify_mba_semantic_miss.py:1-170`  

---

## 3.4.4 Shift and Nested-Read Audits

Shift operations and nested memory reads have historically been challenging for microcode matcher verification due to their complex operand width and dependency interactions.

- Detailed audits analyze common failure modes with 1-byte and 2-byte shifts, verifying boundaries of shift counts and interaction with operands.
- Nested-read audits track explicit memory load instructions within a microcode expression subtree to determine independent memory dependencies and alias risks.
- Special care is taken to preserve read scopes and ensure semantic independence in nested occurrences, which affects proof replay and witness availability.
- The audit infrastructure contributes to specialized capture and validation that flags these operations for specific test coverage and rule improvement.

These audits were derived from in-depth review of the protected matrix and confirmed against the supplied VMP sample corpus. The documentation and audit results are captured separately in several audit markdown files (`docs/VMP_MBA_SHIFT_AUDIT.md` and `docs/VMP_MBA_NESTED_READ_AUDIT.md`).

Sources:  
- `tests/mba_semantic_miss_tests.py:120-161`  
- `docs/VMP_MBA_SHIFT_AUDIT.md` (reference only, not shown)  
- `docs/VMP_NESTED_MBA_AUDIT.md` (reference only, not shown)  

---

## 3.4.5 Failure Witness Capture

To aid debugging and further validation, failure witnesses are captured and retained in diagnostic samples:

- Microcode ASTs, including runtime operand values and symbolic representations, are stored as payloads with rich metadata.
- Witnesses include explicit loads and snapshots of operand values and versions, preserving operand identity and byte overlap information.
- Deduplication ensures that repeatedly failing cases increment counters rather than consuming unbounded space.
- Input samples include status flags showing completeness or malformed states and controls around input size to prevent excessive memory use.

The failure witness mechanism directly supports:

- Offline audit tools verifying semantic correctness using SMT proof replay and symbolic execution.
- Statistical analysis of rejection reason prevalence.
- Offline replays for rule verification or refinement.

This traceability is implemented using thread-safe data structures and APIs in the native module and exposed in the IDC/Python scripting API for external consumption.

Sources:  
- `src/deobf/analysis/mba_diagnostics.cpp:89-138`  
- `tests/ida_protected_mba_probe.py:1-180`  

---

## 3.4.6 Data Flow and Key Classes/Functions

### Runtime Recording Flow

```mermaid
flowchart LR
    IDA["IDA Microcode Input"]
    MBA_RULES["MBA Rule Registry"]
    MATCH_ATTEMPT["Match Attempt"]
    DIAGNOSTICS["MBA Diagnostics"]
    DIAGNOSTICS_COUNTERS["Counters & Samples"]
    INPUT_CAPTURE["Captured Input Snapshots"]
    AUDIT_TOOLS["Offline Audit & Verification Tools"]

    IDA --> MATCH_ATTEMPT
    MATCH_ATTEMPT --> MBA_RULES
    MBA_RULES --> MATCH_ATTEMPT
    MATCH_ATTEMPT --> DIAGNOSTICS
    DIAGNOSTICS --> DIAGNOSTICS_COUNTERS
    DIAGNOSTICS_COUNTERS --> INPUT_CAPTURE
    INPUT_CAPTURE --> AUDIT_TOOLS
```

- Match attempts consume microcode and query the rule registry.
- Diagnostic system records outcome, reason, and optionally captures input.
- Debug and audit tools replay these traces for semantic checks.

---

### Diagnostic Record Function Simplified Call Diagram

```mermaid
graph TD
    classDef default fill:#fff,stroke:#333,stroke-width:1px;

    record["mba_diagnostics::record()"] --> lock["Acquire mutex lock"]
    lock --> check_outcome["Validate outcome enum"]
    check_outcome --> insert_sample["Insert or increment samples"]
    insert_sample --> capture_input["Record input snapshots (optional)"]
    capture_input --> update_counters["Update counters"]
    update_counters --> unlock["Release mutex lock"]
```

- The `record` function in `mba_diagnostics.cpp` manages concurrency and sample quotas.

---

### Semantic Miss Library Class Structure and Data Model

```mermaid
classDiagram
    class Primitive {
        +__init__(root, model, root_iprops=None, read_scope=None)
        +integer(inputs)
        +symbolic(boundary)
        -width: int
        -op: str
        -leaves: dict
        -cells: dict
        -loads: list
        -widths: dict
    }

    class NestedPrimitive {
        +cells: list
        +__init__(expression, model, root_iprops)
    }

    class SemanticMissEngine {
        +primitive_reductions(expression, model, timeout_ms, resource_limit, root_iprops)
        +constraint_reduction(sample, model, timeout_ms, resource_limit)
    }
```

- The `Primitive` class models microcode roots with operands preserving width and versioning.
- `NestedPrimitive` extends to capture nested memory dependencies explicitly.
- The engine exposes functions performing the SMT-driven semantic equivalence checks or counterexample discovery.

---

## 3.4.7 Bridging Natural Language and Code Entities

### Diagram: Diagnostic Site and Outcome Structure to Code Entities

```mermaid
graph TB
    NL_Site["Natural Language: Microcode Site Context"]
    NL_Outcome["Natural Language: Match Outcome"]

    SiteClass["chernobog::mba_diagnostics::Site (entry, source, maturity, block, opcode, width_bytes)"]
    OutcomeEnum["chernobog::mba_diagnostics::Outcome (NoAst, ... , CatalogApplied)"]
    RecordFunc["record() function"]
    SnapshotObj["Snapshot structure"]
    ResetFunc["reset() function"]

    NL_Site --> SiteClass
    NL_Outcome --> OutcomeEnum
    SiteClass --> RecordFunc
    OutcomeEnum --> RecordFunc
    RecordFunc --> SnapshotObj
    SnapshotObj --> ResetFunc
```

- The `Site` struct corresponds precisely to the microcode position in the matching pipeline.
- Outcomes correspond to the enumerated final states of matching.
- The `record()` function updates internal counters and snapshot buffers.
- Snapshots aggregate data consumable via `snapshot()` API and reset via `reset()`.

Sources:  
- `src/deobf/analysis/mba_diagnostics.hpp:71-101`  
- `src/deobf/analysis/mba_diagnostics.cpp:89-179`  

---

### Diagram: Semantic Miss Framework Mapping

```mermaid
graph LR
    NaturalLanguage["Semantic Miss Concepts"]
    PrimitiveClass["Primitive class (root AST node)"]
    NestedPrimitiveClass["NestedPrimitive class (nested read tracking)"]
    ReductionFuncs["primitive_reductions(), constraint_reduction()"]
    Z3Engine["Z3 SMT Solver"]

    NaturalLanguage --> PrimitiveClass
    NaturalLanguage --> NestedPrimitiveClass
    PrimitiveClass --> ReductionFuncs
    NestedPrimitiveClass --> ReductionFuncs
    ReductionFuncs --> Z3Engine
```

- Semantic miss concepts like operand width mismatches or constant constraint failures are encoded by the `Primitive` and nested memory reads by `NestedPrimitive`.
- The semantic verification functions invoke Z3 solver queries to decide equivalences or find witnesses to failure.

Sources:  
- `tests/mba_semantic_miss.py:58-147`  
- `tests/mba_semantic_miss_tests.py:24-165`  
- `tests/verify_mba_semantic_miss.py:1-170`  

---

## Summary

The MBA Diagnostics and Semantic Audits subsystem of Chernobog provides rich, bounded diagnostics about microcode matching attempts. It records detailed failure reasons and captures microcode states enabling semantic verification and audit tooling. The design ensures thread-safe and quota-respecting accounting, deep integration with symbolic verification via Z3, and special support for complex cases like shift semantics and nested memory loads. This framework is crucial for exposing coverage, correctness, and performance insights in the MBA rule-based deobfuscation and simplifies understanding the matching lifecycle in native protected binaries.

---

# References and Sources

- `src/deobf/analysis/mba_diagnostics.hpp:1-114`  
- `src/deobf/analysis/mba_diagnostics.cpp:1-186`  
- `tests/mba_semantic_miss.py:1-147`  
- `tests/mba_semantic_miss_tests.py:1-165`  
- `tests/ida_protected_mba_probe.py:1-180`  
- `tests/mba_matching_diagnostics.py:1-171`  
- `tests/mba_match_replay.py:1-173`  
- `tests/verify_mba_semantic_miss.py:1-170`  
- `tests/mba_diagnostics_tests.cpp:1-143`

---

# Page: Control-Flow and Ctree Handlers

# Control-Flow and Ctree Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobf/analysis/arch_utils.cpp](src/deobf/analysis/arch_utils.cpp)
- [src/deobf/analysis/arch_utils.h](src/deobf/analysis/arch_utils.h)
- [src/deobf/analysis/opaque_eval.cpp](src/deobf/analysis/opaque_eval.cpp)
- [src/deobf/analysis/opaque_eval.h](src/deobf/analysis/opaque_eval.h)
- [src/deobf/analysis/pattern_match.cpp](src/deobf/analysis/pattern_match.cpp)
- [src/deobf/analysis/pattern_match.h](src/deobf/analysis/pattern_match.h)
- [src/deobf/deobf_types.h](src/deobf/deobf_types.h)
- [src/deobf/handlers/ctree_indirect_call.cpp](src/deobf/handlers/ctree_indirect_call.cpp)
- [src/deobf/handlers/ctree_switch_fold.cpp](src/deobf/handlers/ctree_switch_fold.cpp)
- [src/deobf/handlers/ctree_switch_fold.h](src/deobf/handlers/ctree_switch_fold.h)
- [src/deobf/handlers/deflatten.cpp](src/deobf/handlers/deflatten.cpp)
- [src/deobf/handlers/deflatten.h](src/deobf/handlers/deflatten.h)
- [src/deobf/handlers/hikari_wrapper.cpp](src/deobf/handlers/hikari_wrapper.cpp)
- [src/deobf/handlers/identity_call.cpp](src/deobf/handlers/identity_call.cpp)
- [src/deobf/handlers/identity_call.h](src/deobf/handlers/identity_call.h)
- [src/deobf/handlers/recurrent_switch.h](src/deobf/handlers/recurrent_switch.h)

</details>



This page provides a high-level overview of the control-flow and ctree-level deobfuscation handlers located in `src/deobf/handlers/` [src/deobf/handlers/:1-1](). These handlers are responsible for recovering obfuscated control flow, resolving indirect branches and calls, and performing ctree-level transformations such as constant folding and string decryption. They operate on either IDA's microcode (MBA) or Hex-Rays' ctree representation to simplify and deobfuscate the binary.

The handlers often employ a multi-phase approach, performing initial analysis at an early microcode maturity level and applying transformations at a later, more stable maturity. This ensures that complex analyses, such as control flow flattening recovery, can gather sufficient information before modifying the control flow graph.

## Control Flow Flattening Recovery

Control Flow Flattening (CFF) is a common obfuscation technique that transforms a function's control flow into a state machine, typically implemented with a dispatcher loop and a switch statement. The `deflatten_handler_t` [src/deobf/handlers/deflatten.h:80]() is designed to detect and recover the original control flow from such flattened structures.

The recovery process involves:
1.  **Detection**: Identifying dispatcher blocks and the state variable that controls the flow [src/deobf/handlers/deflatten.cpp:53-60](). This often involves recognizing "Hikari state constants" [src/deobf/handlers/deflatten.cpp:69-139]() which are distinctive constant patterns used by obfuscators.
2.  **Symbolic Execution**: Using Z3-based symbolic execution to determine state transitions within the dispatcher and case blocks [src/deobf/handlers/deflatten.h:11-28]().
3.  **CFG Reconstruction**: Mapping the recovered state transitions back to the original control flow graph.
4.  **Microcode Modification**: Modifying the microcode to bypass the dispatcher, replacing indirect jumps with direct branches to the correct target blocks.

This handler uses a two-phase approach: `analyze_and_store` [src/deobf/handlers/deflatten.h:90]() at an early maturity (e.g., `MMAT_PREOPTIMIZED`) to gather transition information, and `apply_deferred` [src/deobf/handlers/deflatten.h:93]() at a later, more stable maturity (e.g., `MMAT_LOCOPT`) to apply the structural changes.

For details, see [Control Flow Flattening Recovery](#4.1).

Sources:
- `src/deobf/handlers/deflatten.cpp`
- `src/deobf/handlers/deflatten.h`
- `src/deobf/analysis/pattern_match.cpp`
- `src/deobf/analysis/pattern_match.h`

## Indirect Calls, Branches and Pointers

Obfuscators frequently use indirect calls, branches, and pointers to hide true control flow and data references. This category of handlers focuses on resolving these indirections.

### Identity Calls and Trampolines

The `identity_call_handler_t` [src/deobf/handlers/identity_call.h:43]() addresses a specific obfuscation pattern where a function calls an "identity function" (a function that simply returns its first argument) with a global pointer as an argument. The return value of the identity function is then used for an indirect call or jump.

The handler performs the following steps:
1.  **Identity Function Detection**: Identifies functions that act as identity functions (e.g., `mov rax, rdi; ret` on x86-64 or `ret` on ARM64) [src/deobf/handlers/identity_call.cpp:102-134]().
2.  **Pattern Matching**: Detects calls to these identity functions where the argument is a global pointer [src/deobf/handlers/identity_call.cpp:149-151]().
3.  **Pointer Resolution**: Resolves the global pointer, potentially following chains of pointers or trampolines, to find the ultimate target address [src/deobf/handlers/identity_call.h:70-75]().
4.  **Deferred Application**: Stores the resolved targets and applies the deobfuscation at a later stage to ensure microcode stability [src/deobf/handlers/identity_call.cpp:168-180]().

### Ctree Indirect Call Resolution

The `ctree_indirect_call_handler_t` [src/deobf/handlers/ctree_indirect_call.cpp:160]() operates at the ctree level to resolve indirect calls that follow a specific pattern, often seen in Hikari. This pattern typically involves a call to an expression like `(func_type*)(table[idx] - offset)` [src/deobf/handlers/ctree_indirect_call.cpp:30-35](). The handler identifies these patterns and attempts to resolve the target function by calculating the effective address from the table, index, and offset.

For details, see [Indirect Calls, Branches and Pointers](#4.2).

Sources:
- `src/deobf/handlers/identity_call.cpp`
- `src/deobf/handlers/identity_call.h`
- `src/deobf/handlers/ctree_indirect_call.cpp`
- `src/deobf/analysis/arch_utils.cpp`

## Constant Folding and Global Constants

This set of handlers focuses on simplifying expressions by evaluating constants and resolving references to global constant data.

### Opaque Predicate Evaluation

The `opaque_eval_t` [src/deobf/analysis/opaque_eval.h:26]() class is crucial for evaluating conditions that are designed to be opaque (always true or always false) but appear complex due to obfuscation. It uses a two-tier approach:
1.  **Fast Constant Propagation**: For simple expressions, it directly evaluates operands to determine if a condition is constant [src/deobf/analysis/opaque_eval.cpp:55-199]().
2.  **Z3 Symbolic Evaluation**: For more complex expressions involving global constants or intricate logic, it leverages the Z3 SMT solver to symbolically evaluate the condition and determine its constant nature [src/deobf/analysis/opaque_eval.h:48-57](). This is particularly useful for conditions that depend on "global constants" [src/deobf/analysis/opaque_eval.h:10-12]() whose values are known at analysis time.

### Ctree Switch Folding

The `ctree_switch_fold_handler_t` [src/deobf/handlers/ctree_switch_fold.h:10]() aims to simplify `switch` statements in the ctree where the switch expression can be resolved to a constant value. If the switch expression is constant, the handler can replace the entire `switch` statement with the body of the corresponding case [src/deobf/handlers/ctree_switch_fold.cpp:174-175](). This eliminates dead code and simplifies the control flow.

For details, see [Constant Folding and Global Constants](#4.3).

Sources:
- `src/deobf/analysis/opaque_eval.cpp`
- `src/deobf/analysis/opaque_eval.h`
- `src/deobf/handlers/ctree_switch_fold.cpp`
- `src/deobf/handlers/ctree_switch_fold.h`

## String Decryption and Annotation

Obfuscators often encrypt strings to prevent static analysis. This handler is responsible for identifying encrypted strings, decrypting them, and annotating the decompiled output.

The `ctree_string_decrypt` handler (not fully shown in provided files, but implied by the child page title) would typically:
1.  **Pattern Recognition**: Identify common string encryption patterns in the ctree, such as calls to decryption routines (e.g., `CCCrypt` or custom algorithms).
2.  **Decryption**: Execute or simulate the decryption logic to recover the plaintext string.
3.  **Annotation**: Replace the encrypted string expression in the ctree with the decrypted string, or add comments to the decompilation. This includes handling various string forms like `CFString` and reconstructing `char-store` operations.
4.  **Runtime Use-String Annotations**: Potentially integrate with runtime analysis to confirm or discover string usage.

For details, see [String Decryption and Annotation](#4.4).

Sources:
- `src/deobf/deobf_types.h` (for `OBF_STRING_ENC` and `decrypted_strings`)

## Handler Interaction Diagram

```mermaid
graph TD
    A[Microcode Deobfuscation Engine] --> B{MBA Handlers};
    A --> C{Ctree Handlers};

    subgraph MBA Handlers
        B1[deflatten_handler_t]
        B2[identity_call_handler_t]
        B3[opaque_eval_t]
    end

    subgraph Ctree Handlers
        C1[ctree_indirect_call_handler_t]
        C2[ctree_switch_fold_handler_t]
        C3[ctree_string_decrypt_handler_t]
    end

    B1 -- "Detects Flattening (pattern_match::detect_flatten_pattern)" --> B1_1[pattern_match.cpp]
    B1 -- "Evaluates Opaque Predicates (opaque_eval_t::check_opaque_predicate)" --> B3
    B1 -- "Uses Z3 Solver" --> Z[z3_solver.h]

    B2 -- "Detects Identity Functions (arch::analyze_identity_function)" --> B2_1[arch_utils.cpp]
    B2 -- "Resolves Pointer Chains (identity_call_handler_t::resolve_trampoline_chain)" --> B2_2[ida_memory.h]

    B3 -- "Evaluates Microcode Operands (opaque_eval_t::eval_mop)" --> B3_1[mop_t]
    B3 -- "Uses Z3 Solver" --> Z

    C1 -- "Finds Indirect Call Patterns (indirect_call_finder_t)" --> C1_1[cexpr_t]
    C1 -- "Resolves Global Pointers (ida_memory.h)" --> B2_2

    C2 -- "Evaluates Switch Expression (try_eval_switch_expr)" --> C2_1[cexpr_t]
    C2 -- "Finds Case Values (find_case_value)" --> C2_2[ccases_t]

    C3 -- "Detects String Encryption Patterns" --> C3_1[cexpr_t]
    C3 -- "Performs Decryption" --> C3_2[Decryption Logic]
    C3 -- "Annotates Ctree" --> C3_3[cfunc_t]

    B1 --> D[deobf_ctx_t]
    B2 --> D
    C1 --> D
    C2 --> D
    C3 --> D

    style B1 fill:#ace,stroke:#ace,stroke-width:2px
    style B2 fill:#ace,stroke:#ace,stroke-width:2px
    style B3 fill:#ace,stroke:#ace,stroke-width:2px
    style C1 fill:#eac,stroke:#eac,stroke-width:2px
    style C2 fill:#eac,stroke:#eac,stroke-width:2px
    style C3 fill:#eac,stroke:#eac,stroke-width:2px
    style D fill:#f9f,stroke:#f9f,stroke-width:2px
    style Z fill:#cfc,stroke:#cfc,stroke-width:2px
    style B1_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style B2_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style B2_2 fill:#cfc,stroke:#cfc,stroke-width:2px
    style B3_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C1_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C2_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C2_2 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C3_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C3_2 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C3_3 fill:#cfc,stroke:#cfc,stroke-width:2px
```
**Diagram 1: Control-Flow and Ctree Handler Interactions**

Sources:
- `src/deobf/handlers/deflatten.cpp`
- `src/deobf/handlers/deflatten.h`
- `src/deobf/handlers/identity_call.cpp`
- `src/deobf/handlers/identity_call.h`
- `src/deobf/handlers/ctree_indirect_call.cpp`
- `src/deobf/handlers/ctree_switch_fold.cpp`
- `src/deobf/analysis/opaque_eval.cpp`
- `src/deobf/analysis/opaque_eval.h`
- `src/deobf/analysis/pattern_match.cpp`
- `src/deobf/analysis/arch_utils.cpp`
- `src/deobf/deobf_types.h`

## Deobfuscation Context (`deobf_ctx_t`)

The `deobf_ctx_t` [src/deobf/deobf_types.h:66]() structure serves as the central context for all deobfuscation handlers. It maintains the state of the current analysis, including the microcode array (`mba`), the cfunction (`cfunc`), and various statistics and detected obfuscation types.

```mermaid
classDiagram
    class deobf_ctx_t {
        +mbl_array_t* mba
        +cfunc_t* cfunc
        +ea_t func_ea
        +uint32_t detected_obf
        +map~ea_t, string~ decrypted_strings
        +set~ea_t~ ambiguous_decrypted_strings
        +map~ea_t, uint64_t~ decrypted_consts
        +int blocks_merged
        +int branches_simplified
        +int strings_decrypted
        +int consts_decrypted
        +int expressions_simplified
        +int indirect_resolved
        +int mba_simplified
        +int chains_simplified
        +int opaque_jumps_resolved
        +int z3_consts_recovered
        +int peephole_opts
    }

    class mbl_array_t
    class cfunc_t
    class ea_t
    class string
    class uint64_t

    deobf_ctx_t -- mbl_array_t : "has"
    deobf_ctx_t -- cfunc_t : "has"
    deobf_ctx_t -- ea_t : "has"
    deobf_ctx_t -- string : "stores"
    deobf_ctx_t -- uint64_t : "stores"
```
**Diagram 2: `deobf_ctx_t` Structure**

The `detected_obf` [src/deobf/deobf_types.h:73]() field is a bitmap that tracks the types of obfuscation detected, such as `OBF_FLATTENED`, `OBF_INDIRECT_CALL`, `OBF_OPAQUE_JUMP`, and `OBF_STRING_ENC` [src/deobf/deobf_types.h:37-61](). This allows handlers to coordinate and apply specific deobfuscation strategies based on the identified obfuscation techniques.

Sources:
- `src/deobf/deobf_types.h`

---

# Page: Control Flow Flattening Recovery

# Control Flow Flattening Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/deobf/analysis/opaque_eval.cpp](src/deobf/analysis/opaque_eval.cpp)
- [src/deobf/analysis/opaque_eval.h](src/deobf/analysis/opaque_eval.h)
- [src/deobf/analysis/pattern_match.cpp](src/deobf/analysis/pattern_match.cpp)
- [src/deobf/analysis/pattern_match.h](src/deobf/analysis/pattern_match.h)
- [src/deobf/handlers/block_merge.cpp](src/deobf/handlers/block_merge.cpp)
- [src/deobf/handlers/ctree_switch_fold.cpp](src/deobf/handlers/ctree_switch_fold.cpp)
- [src/deobf/handlers/ctree_switch_fold.h](src/deobf/handlers/ctree_switch_fold.h)
- [src/deobf/handlers/deflatten.cpp](src/deobf/handlers/deflatten.cpp)
- [src/deobf/handlers/deflatten.h](src/deobf/handlers/deflatten.h)
- [src/deobf/handlers/hikari_wrapper.cpp](src/deobf/handlers/hikari_wrapper.cpp)
- [src/deobf/handlers/identity_call.h](src/deobf/handlers/identity_call.h)
- [src/deobf/handlers/recurrent_switch.cpp](src/deobf/handlers/recurrent_switch.cpp)
- [src/deobf/handlers/recurrent_switch.h](src/deobf/handlers/recurrent_switch.h)
- [tests/RECURRENT_GUARDS.md](tests/RECURRENT_GUARDS.md)
- [tests/RECURRENT_SWITCH.md](tests/RECURRENT_SWITCH.md)
- [tests/block_merge_ida_stub.hpp](tests/block_merge_ida_stub.hpp)
- [tests/block_merge_reference.cpp](tests/block_merge_reference.cpp)
- [tests/block_merge_tests.cpp](tests/block_merge_tests.cpp)
- [tests/ida_cff_dispatcher_probe.py](tests/ida_cff_dispatcher_probe.py)
- [tests/ida_cff_plugin_probe.py](tests/ida_cff_plugin_probe.py)
- [tests/ida_cff_transition_probe.py](tests/ida_cff_transition_probe.py)
- [tests/ida_decompile_probe.py](tests/ida_decompile_probe.py)
- [tests/ida_interr_scan.py](tests/ida_interr_scan.py)
- [tests/ida_recurrent_guard_smoke.py](tests/ida_recurrent_guard_smoke.py)
- [tests/recurrent_guard/fixture.S](tests/recurrent_guard/fixture.S)
- [tests/recurrent_guard/fixture.c](tests/recurrent_guard/fixture.c)
- [tests/verify_recurrent_guard_pair.py](tests/verify_recurrent_guard_pair.py)

</details>



Control Flow Flattening Recovery is a two-phase deobfuscation pass designed to reconstruct the original control flow graph (CFG) from flattened structures commonly introduced by obfuscators like Hikari. This process involves detecting dispatcher blocks, evaluating opaque predicates, analyzing recurrent switches, and merging basic blocks to simplify the CFG.

## Purpose and Scope

The primary goal of this pass is to reverse control flow flattening, which transforms a program's natural CFG into a state-machine-like structure, typically involving a central dispatcher block and numerous case blocks. This obfuscation technique makes static analysis difficult by obscuring the true execution paths. Chernobog's approach uses symbolic execution with Z3 to identify state transitions and reconstruct the original CFG, making the decompiled code more readable and amenable to further analysis.

The recovery process is implemented in two phases to ensure safe CFG modification:
1.  **Phase 1 (MMAT_PREOPTIMIZED):** Analyzes the microcode at an early maturity level to identify patterns and store potential CFG modifications. This phase avoids modifying the CFG when it might still be unstable.
2.  **Phase 2 (MMAT_LOCOPT):** Applies the stored CFG modifications at a later, more stable maturity level, ensuring that changes are made to a consistent microcode representation.

This handler supports various flattening patterns, including single-level, hierarchical/nested flattening, mixed dispatcher patterns (switch vs. cascading conditionals), state variable aliasing, rotation, and conditional transitions within flattened code [src/deobf/handlers/deflatten.h:8-27]().

## Flattening Detection

The detection of control flow flattening patterns is crucial for initiating the recovery process. The `deflatten_handler_t::detect` function [src/deobf/handlers/deflatten.cpp:53-60]() is responsible for this. It leverages `pattern_match::detect_flatten_pattern` [src/deobf/handlers/deflatten.cpp:59]() to identify characteristic structures in the microcode.

A key aspect of detection is identifying "state constants" which are unique values used by obfuscators to represent different states in the flattened control flow. The `deflatten_handler_t::is_state_constant` function [src/deobf/handlers/deflatten.cpp:69-139]() checks if a given 64-bit value matches known Hikari patterns or exhibits properties of a suspicious 32-bit constant. These properties include being in a specific numerical range (e.g., `0x10000000` to `0xFFFFFFFF`), having non-zero high and low 16-bit parts, and possessing moderate bit density (6-26 bits set) to filter out common addresses or small offsets.

The `pattern_match::detect_flatten_pattern` function [src/deobf/analysis/pattern_match.cpp:34]() identifies dispatcher blocks by looking for conditional jumps (`jcc`) that compare a variable against these state constants [src/deobf/analysis/pattern_match.cpp:121-162](). It also identifies the most common comparison variable, which is likely the state variable controlling the dispatcher [src/deobf/analysis/pattern_match.cpp:188-205]().

### Flattening Pattern Kinds

The `flatten_pattern_kind_t` enum [src/deobf/analysis/pattern_match.h:9-15]() categorizes the detected flattening patterns:
*   `unknown`: No specific pattern identified.
*   `constant_state`: Flattening based on constant state values.
*   `indexed_jump_table`: Flattening using an indexed jump table.
*   `recurrent_switch`: Flattening involving a recurrent switch structure.

The `flatten_info_t` structure [src/deobf/analysis/pattern_match.h:17-32]() stores detailed information about the detected pattern, including the dispatcher block, switch block, loop entry/end blocks, case count, and the identified state variable.

```mermaid
graph TD
    A[Start Detection] --> B{Call detect_flatten_pattern};
    B --> C{Iterate Microblocks};
    C --> D{Scan Instructions for State Constants};
    D --> E{Scan Instructions for Conditional Jumps (jcc)};
    E --> F{Identify Comparison Operands};
    F --> G{Check if Operand is State Constant};
    G -- Yes --> H{Record State Comparison};
    G -- No --> C;
    H --> C;
    C -- All blocks processed --> I{Analyze Recorded Comparisons};
    I --> J{Find Most Frequent Comparison Variable (State Variable)};
    J --> K{Identify Dispatcher Block};
    K --> L{Populate flatten_info_t};
    L --> M[End Detection];
```

Title: Flattening Detection Flow
Sources:
- [src/deobf/handlers/deflatten.cpp:53-60]()
- [src/deobf/handlers/deflatten.cpp:69-139]()
- [src/deobf/analysis/pattern_match.cpp:34]()
- [src/deobf/analysis/pattern_match.cpp:121-162]()
- [src/deobf/analysis/pattern_match.cpp:188-205]()
- [src/deobf/analysis/pattern_match.h:9-15]()
- [src/deobf/analysis/pattern_match.h:17-32]()

## Recurrent Switch Analysis

Recurrent switches are a common form of control flow flattening where a central switch statement dispatches control to various "case" blocks, which then update a state variable and jump back to the dispatcher. The `recurrent_switch` namespace [src/deobf/handlers/recurrent_switch.cpp:19]() contains the logic for analyzing and deobfuscating these structures.

The analysis involves:
*   **Symbolic Execution:** Using Z3 to symbolically execute paths through the microcode to determine state transitions. The `z3_solver` is used for this purpose [src/deobf/handlers/recurrent_switch.cpp:3]().
*   **Path Exploration:** The system explores execution paths within the dispatcher and case blocks, subject to limits like `k_max_path_blocks`, `k_max_paths_per_case`, and `k_max_total_paths` [src/deobf/handlers/recurrent_switch.cpp:24-27]().
*   **State Variable Tracking:** Identifying and tracking the state variable that controls the switch. The `storage_key_t` and `same_storage` functions [src/deobf/handlers/recurrent_switch.cpp:58-176]() are used to identify and compare storage locations (registers, stack variables, global variables) that might hold the state.
*   **Opaque Predicate Evaluation:** Evaluating conditions that might be opaque predicates to determine their constant truth value. This is handled by `opaque_eval_t::evaluate_condition` [src/deobf/analysis/opaque_eval.cpp:55-202]().

The `recurrent_switch` analysis aims to map input states to output states and target blocks, effectively reversing the flattening. The `case_path_t` structure [src/deobf/handlers/recurrent_switch.cpp:86-92]() stores information about an explored path, including the state, blocks visited, and resolved target.

```mermaid
graph TD
    A[Start Recurrent Switch Analysis] --> B{Identify Dispatcher Block};
    B --> C{Identify State Variable};
    C --> D{Symbolically Execute Paths from Dispatcher};
    D --> E{Track State Variable Updates};
    E --> F{Evaluate Opaque Predicates};
    F --> G{Determine Next State and Target Block};
    G --> H{Map (Current State, Condition) -> (Next State, Target Block)};
    H --> I{Reconstruct CFG Edges};
    I --> J[End Recurrent Switch Analysis];
```

Title: Recurrent Switch Analysis Flow
Sources:
- [src/deobf/handlers/recurrent_switch.cpp:19]()
- [src/deobf/handlers/recurrent_switch.cpp:3]()
- [src/deobf/handlers/recurrent_switch.cpp:24-27]()
- [src/deobf/handlers/recurrent_switch.cpp:58-176]()
- [src/deobf/handlers/recurrent_switch.cpp:86-92]()
- [src/deobf/analysis/opaque_eval.cpp:55-202]()

## Opaque Predicate Evaluation

Opaque predicates are conditions that always evaluate to a constant true or false value, but their complexity makes this non-obvious to static analysis. Chernobog uses Z3 to symbolically evaluate these conditions. The `opaque_eval_t` class [src/deobf/analysis/opaque_eval.cpp:9]() is responsible for this.

The `opaque_eval_t::evaluate_condition` function [src/deobf/analysis/opaque_eval.cpp:55-202]() attempts to determine the truth value of a given microinstruction (`minsn_t`) representing a condition. It handles various conditional jump opcodes (`m_jcnd`, `m_jnz`, `m_jz`, etc.) and `setX` instructions (`m_setnz`, `m_setz`, etc.). It evaluates the operands of these conditions using `eval_mop` and `eval_insn` to derive a concrete boolean result.

The system also incorporates a hybrid emulation component to veto universal branch claims if concrete execution reveals a counterexample. The `rax_vetoes_universal_branch_claim` function [src/deobf/analysis/opaque_eval.cpp:15-43]() checks if the `HybridBranchCheck` from the `chernobog::hybrid` namespace indicates a veto, providing a robust mechanism against incorrect predicate evaluation.

```mermaid
graph TD
    A[Start Opaque Predicate Evaluation] --> B{Input: minsn_t condition};
    B --> C{Check for Conditional Jump Opcodes};
    C -- Yes --> D{Evaluate Left and Right Operands};
    D --> E{Perform Comparison based on Opcode};
    E --> F[Return Boolean Result];
    C -- No --> G{Check for SetX Opcodes};
    G -- Yes --> D;
    G -- No --> H{Attempt General Expression Evaluation};
    H -- Success --> F;
    H -- Failure --> I[Return Unknown];
    F --> J{Check for Rax Veto};
    J -- Veto --> I;
    J -- No Veto --> K[End Evaluation with Result];
```

Title: Opaque Predicate Evaluation Flow
Sources:
- [src/deobf/analysis/opaque_eval.cpp:9]()
- [src/deobf/analysis/opaque_eval.cpp:15-43]()
- [src/deobf/analysis/opaque_eval.cpp:55-202]()

## Block Merging

After control flow flattening is reversed, the resulting microcode may contain many small, redundant basic blocks, often consisting of a single `goto` instruction. The `block_merge_handler_t` [src/deobf/handlers/block_merge.cpp:6]() is responsible for merging these blocks to simplify the CFG.

The `detect_split_blocks` function [src/deobf/handlers/block_merge.cpp:6-77]() identifies sequences of small blocks (up to 2 instructions) that end with an unconditional `goto` to a single successor. It also checks for conditions that would make merging unsafe, such as inconsistent stack pointer state (`mba->has_bad_sp()` or `mba->bad_call_sp_detected()`) [src/deobf/handlers/block_merge.cpp:11-12](). A chain of at least four such blocks is considered evidence of block splitting [src/deobf/handlers/block_merge.cpp:45]().

The `run` function [src/deobf/handlers/block_merge.cpp:82-98]() performs the actual merging by calling `mba->merge_blocks()`. This function modifies the microcode array by combining adjacent blocks where possible, reducing the total number of blocks and simplifying the CFG.

```mermaid
graph TD
    A[Start Block Merging] --> B{Call detect_split_blocks};
    B --> C{Iterate Microblocks};
    C --> D{Check Block Size <= 2 Instructions};
    D -- Yes --> E{Check for Single Unconditional Goto Successor};
    E -- Yes --> F{Mark as Candidate Block};
    E -- No --> C;
    F --> C;
    C -- All blocks processed --> G{Identify Chains of Candidate Blocks};
    G -- Chain Length >= 4 --> H{Call mba->merge_blocks()};
    H --> I[End Block Merging];
    G -- Chain Length < 4 --> I;
```

Title: Block Merging Flow
Sources:
- [src/deobf/handlers/block_merge.cpp:6]()
- [src/deobf/handlers/block_merge.cpp:6-77]()
- [src/deobf/handlers/block_merge.cpp:11-12]()
- [src/deobf/handlers/block_merge.cpp:45]()
- [src/deobf/handlers/block_merge.cpp:82-98]()

## Two-Phase Deflattening Pass

The deflattening process is implemented as a two-phase pass to ensure stability and correctness during CFG modifications. This is crucial because microcode representations can change between different maturity levels in Hex-Rays.

### Phase 1: Analysis and Storage (`MMAT_PREOPTIMIZED`)

The `deflatten_handler_t::analyze_and_store` function [src/deobf/handlers/deflatten.h:91]() performs the initial analysis. At an early maturity level (e.g., `MMAT_PREOPTIMIZED`), the handler detects flattening patterns, analyzes dispatcher blocks, evaluates opaque predicates, and determines state transitions. Instead of immediately modifying the CFG, it stores the identified transitions and potential CFG edges in a deferred cache (`s_deferred_analysis`) [src/deobf/handlers/deflatten.h:97-98]().

The `deferred_analysis_t` structure [src/deobf/handlers/deflatten.h:68-78]() holds the results, including:
*   `func_ea`: The entry address of the function.
*   `edges`: A vector of `deferred_edge_t` objects, representing block-level edges.
*   `state_transitions`: A vector of `state_transition_t` objects, representing state-level transitions. These are stable across maturities as they use state values, not block indices [src/deobf/handlers/deflatten.h:34-43]().
*   `dispatcher_blocks`: A set of block indices identified as dispatchers.
*   `analysis_maturity`: The maturity level at which the analysis was performed.
*   `analysis_complete`: A flag indicating if the analysis was successful.

The `deferred_edge_t` structure [src/deobf/handlers/deflatten.h:50-62]() stores information about a potential CFG edge, using addresses instead of block indices, as indices can change between maturities.

### Phase 2: Application (`MMAT_LOCOPT`)

The `deflatten_handler_t::apply_deferred` function [src/deobf/handlers/deflatten.h:94]() is invoked at a later, more stable maturity level (e.g., `MMAT_LOCOPT`). In this phase, the handler retrieves the stored analysis results from the `s_deferred_analysis` cache. It then applies the identified CFG modifications, such as redirecting branches and removing dispatcher logic, to reconstruct the original control flow.

This two-phase approach ensures that the complex CFG modifications are applied only when the microcode structure is stable, minimizing the risk of inconsistencies or errors caused by concurrent transformations.

```mermaid
graph TD
    A[Start Deflattening Pass] --> B{Check for Pending Analysis (has_pending_analysis)};
    B -- No Pending --> C[Phase 1: Analyze and Store (MMAT_PREOPTIMIZED)];
    C --> D{Detect Flattening Pattern};
    D --> E{Analyze Dispatcher Blocks};
    E --> F{Evaluate Opaque Predicates};
    F --> G{Determine State Transitions};
    G --> H{Store deferred_analysis_t in s_deferred_analysis};
    H --> I[End Phase 1];

    B -- Pending --> J[Phase 2: Apply Deferred (MMAT_LOCOPT)];
    J --> K{Retrieve deferred_analysis_t from s_deferred_analysis};
    K --> L{Apply Stored CFG Modifications};
    L --> M{Merge Blocks (block_merge_handler_t)};
    M --> N[End Phase 2];
```

Title: Two-Phase Deflattening Pass
Sources:
- [src/deobf/handlers/deflatten.h:91]()
- [src/deobf/handlers/deflatten.h:97-98]()
- [src/deobf/handlers/deflatten.h:68-78]()
- [src/deobf/handlers/deflatten.h:34-43]()
- [src/deobf/handlers/deflatten.h:50-62]()
- [src/deobf/handlers/deflatten.h:94]()

## Ctree Switch Folding

While the primary deflattening occurs at the microcode level, a related optimization, `ctree_switch_fold_handler_t`, operates on the Ctree representation. This handler simplifies `switch` statements where the selector expression can be evaluated to a constant.

The `ctree_switch_fold_handler_t::run` function [src/deobf/handlers/ctree_switch_fold.cpp:187-191]() uses a `switch_fold_visitor_t` [src/deobf/handlers/ctree_switch_fold.cpp:73]() to traverse the Ctree. The visitor attempts to evaluate the `switch` expression to a constant value using `try_eval_switch_expr` [src/deobf/handlers/ctree_switch_fold.cpp:23-49](). If successful, it finds the matching `case` [src/deobf/handlers/ctree_switch_fold.cpp:135]() and replaces the entire `switch` statement with the body of that single `case` [src/deobf/handlers/ctree_switch_fold.cpp:175](). This effectively removes dead code paths and simplifies the decompiled output.

A `remove_trailing_break` helper function [src/deobf/handlers/ctree_switch_fold.cpp:51-67]() is used to clean up the replacement block by removing any trailing `break` statements, ensuring correct C-like semantics.

```mermaid
graph TD
    A[Start Ctree Switch Folding] --> B{Iterate Ctree Instructions};
    B --> C{Is Instruction a Switch Statement?};
    C -- No --> B;
    C -- Yes --> D{Try to Evaluate Switch Expression to Constant};
    D -- Success (const_val) --> E{Find Matching Case in cswitch_t};
    E -- Case Found --> F{Deep-copy Case Body};
    F --> G{Remove Trailing Break from Case Body};
    G --> H{Replace Switch Statement with Case Body};
    H --> I[Increment Changes, Continue Iteration];
    E -- No Case / Fallthrough --> J[Reject, Continue Iteration];
    D -- Failure --> J;
    B -- All Instructions Processed --> K[End Ctree Switch Folding];
```

Title: Ctree Switch Folding Flow
Sources:
- [src/deobf/handlers/ctree_switch_fold.cpp:187-191]()
- [src/deobf/handlers/ctree_switch_fold.cpp:73]()
- [src/deobf/handlers/ctree_switch_fold.cpp:23-49]()
- [src/deobf/handlers/ctree_switch_fold.cpp:135]()
- [src/deobf/handlers/ctree_switch_fold.cpp:175]()
- [src/deobf/handlers/ctree_switch_fold.cpp:51-67]()

---

# Page: Indirect Calls, Branches and Pointers

# Indirect Calls, Branches and Pointers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_DIRECT_JUMP_FLOW.md](docs/VMP_DIRECT_JUMP_FLOW.md)
- [docs/VMP_DIRECT_JUMP_FLOW_EVIDENCE.json](docs/VMP_DIRECT_JUMP_FLOW_EVIDENCE.json)
- [src/deobf/analysis/arch_utils.cpp](src/deobf/analysis/arch_utils.cpp)
- [src/deobf/analysis/arch_utils.h](src/deobf/analysis/arch_utils.h)
- [src/deobf/analysis/stack_tracker.cpp](src/deobf/analysis/stack_tracker.cpp)
- [src/deobf/analysis/stack_tracker.h](src/deobf/analysis/stack_tracker.h)
- [src/deobf/deobf_types.h](src/deobf/deobf_types.h)
- [src/deobf/handlers/ctree_indirect_call.cpp](src/deobf/handlers/ctree_indirect_call.cpp)
- [src/deobf/handlers/ctree_indirect_call.h](src/deobf/handlers/ctree_indirect_call.h)
- [src/deobf/handlers/identity_call.cpp](src/deobf/handlers/identity_call.cpp)
- [src/deobf/handlers/indirect_branch.cpp](src/deobf/handlers/indirect_branch.cpp)
- [src/deobf/handlers/indirect_call.cpp](src/deobf/handlers/indirect_call.cpp)
- [src/deobf/handlers/indirect_call.h](src/deobf/handlers/indirect_call.h)
- [tests/ida_direct_jump_decode_probe.py](tests/ida_direct_jump_decode_probe.py)
- [tests/ida_protected_snippet_probe.py](tests/ida_protected_snippet_probe.py)
- [tests/run_protected_snippet_corpus.py](tests/run_protected_snippet_corpus.py)
- [tests/verify_protected_snippets.py](tests/verify_protected_snippets.py)

</details>



This page details Chernobog's mechanisms for handling indirect control flow and pointer obfuscations. This includes the detection and resolution of indirect calls and branches, identification of identity functions and trampolines, stack tracking for operand resolution, pointer resolution, and optimizations for direct jumps. The goal is to simplify the control flow graph and improve decompiler output by resolving dynamic targets to static ones where possible.

## Indirect Call Resolution

Chernobog employs two primary handlers for resolving indirect calls: `indirect_call_handler_t` [src/deobf/handlers/indirect_call.cpp]() operating on microcode (MBA) and `ctree_indirect_call_handler_t` [src/deobf/handlers/ctree_indirect_call.cpp]() operating on the Ctree.

### Microcode-level Indirect Call Resolution

The `indirect_call_handler_t` [src/deobf/handlers/indirect_call.cpp:48-554]() focuses on identifying and resolving indirect calls at the microcode level. It detects `m_icall` instructions or `m_call` instructions with computed targets (e.g., `mop_r` for register or `mop_d` for a computed value).

The `detect` method [src/deobf/handlers/indirect_call.cpp:48-89]() iterates through microblocks and instructions, looking for these patterns. If an `m_icall` or a `m_call` with a computed target is found, it signals detection.

The `run` method [src/deobf/handlers/indirect_call.cpp:94-142]() then calls `find_indirect_calls` [src/deobf/handlers/indirect_call.cpp:149-207]() to gather all such instances. For each detected indirect call, it attempts to resolve the target. If resolution is successful and the microcode maturity is `MMAT_CALLS` or higher, it replaces the indirect call with a direct one using `replace_indirect_call` [src/deobf/handlers/indirect_call.cpp:123-130](). Otherwise, it annotates the call site.

The `analyze_indirect_call` function [src/deobf/handlers/indirect_call.cpp:194-199]() is crucial for determining the actual target. It analyzes the operand of the indirect call, which might involve reading from a table or performing arithmetic operations. This analysis can involve evaluating expressions using `evaluate_mop_target` and `evaluate_mop_target_with_z3` to determine the concrete address.

#### Indirect Call Resolution Data Flow

The following diagram illustrates the data flow for microcode-level indirect call resolution.

```mermaid
graph TD
    A[MBA Input] --> B{Loop through microblocks};
    B --> C{Loop through instructions};
    C --> D{Is instruction m_icall or m_call with computed target?};
    D -- Yes --> E[Create indirect_call_t object];
    E --> F{Call analyze_indirect_call};
    F -- Attempts to resolve target --> G{Evaluate operand (mop_r, mop_d)};
    G -- Uses Z3 if needed --> H[Resolved Target Address];
    H --> I{Is target resolved and maturity >= MMAT_CALLS?};
    I -- Yes --> J[Call replace_indirect_call];
    J -- Replaces m_icall/m_call with m_call to resolved target --> K[Update MBA];
    I -- No --> L[Annotate call site];
    K --> M[Total Changes];
    L --> M;
    M --> N[MBA Output];
```
Sources:
- [src/deobf/handlers/indirect_call.cpp:48-554]()
- [src/deobf/deobf_types.h:68-70]()

### Ctree-level Indirect Call Resolution

The `ctree_indirect_call_handler_t` [src/deobf/handlers/ctree_indirect_call.cpp:142-372]() operates on the Hex-Rays Ctree, looking for specific patterns of indirect calls that are often generated by obfuscators like Hikari.

The `indirect_call_finder_t` visitor [src/deobf/handlers/ctree_indirect_call.cpp:22-137]() traverses the Ctree to find `cot_call` expressions where the callee is a computed address. A common pattern it looks for is `call((func_type*)(table[idx] - offset))`, which translates to `cast(sub(idx(ptr, idx), const))` in the Ctree.

The `detect` method [src/deobf/handlers/ctree_indirect_call.cpp:142-155]() uses this visitor to identify such patterns. If any are found, it indicates that the handler should run.

The `run` method [src/deobf/handlers/ctree_indirect_call.cpp:160-372]() then attempts to resolve these patterns. It extracts the `table_addr`, `index`, and `offset` from the Ctree expression. It then reads the pointer from the `table_addr` at the calculated `index`, subtracts the `offset`, and attempts to resolve this final address to a function. If successful, it replaces the complex Ctree expression with a direct call to the resolved function.

#### Ctree Indirect Call Resolution Data Flow

```mermaid
graph TD
    A[Ctree Input] --> B[indirect_call_finder_t visitor];
    B --> C{Visit cexpr_t nodes};
    C -- cot_call --> D{Examine callee expression};
    D -- Unwrap cot_cast --> E{Is callee cot_sub?};
    E -- Yes --> F{Check right operand for cot_num (offset)};
    F -- Yes --> G{Unwrap cot_cast from left operand};
    G --> H{Is left operand cot_idx?};
    H -- Yes --> I{Extract base (table_addr) and index (idx_expr)};
    I --> J{Resolve table_addr, index, offset};
    J -- If resolved --> K[Add cexpr_t to found_patterns];
    K --> L[Replace ctree expression with direct call];
    L --> M[Ctree Output];
```
Sources:
- [src/deobf/handlers/ctree_indirect_call.cpp:22-137]()
- [src/deobf/handlers/ctree_indirect_call.cpp:142-372]()

## Identity Calls and Trampolines

The `identity_call_handler_t` [src/deobf/handlers/identity_call.cpp:10-824]() is responsible for identifying and simplifying "identity functions" and trampolines. An identity function is a function that simply returns its first argument, often used by obfuscators to introduce indirection. Trampolines are small code snippets that jump to another location, typically used for indirect calls or to bypass control flow checks.

The handler maintains caches for identified identity functions (`s_identity_funcs`) and non-identity functions (`s_non_identity_funcs`) to avoid redundant analysis [src/deobf/handlers/identity_call.cpp:10-35](). It also has a `s_trampoline_cache` and `s_deferred_analysis` for storing analysis results.

The `detect` method [src/deobf/handlers/identity_call.cpp:40-97]() looks for patterns where a call to an identity function is immediately followed by an indirect jump (`m_ijmp`) or indirect call (`m_icall`). This suggests that the identity function is being used to pass a target address to the subsequent indirect control flow instruction.

The `is_identity_function` method [src/deobf/handlers/identity_call.cpp:101-121]() checks if a given function is an identity function by calling `analyze_identity_func` [src/deobf/handlers/identity_call.cpp:130-134](). This analysis is architecture-dependent and uses `arch::analyze_identity_function` [src/deobf/analysis/arch_utils.cpp:236-372]() to check for patterns like `mov rax, rdi; ret` on x86-64 or simply `ret` on ARM64 (where `x0` is both the first argument and return register).

The `run` method [src/deobf/handlers/identity_call.cpp:141-191]() performs the analysis in two phases. Phase 1 (`run`) analyzes and retains provenance for diagnostics, storing `deferred_identity_call_t` objects in `s_deferred_analysis`. Phase 2 (not fully shown in provided code, but implied by `Phase 2` comment [src/deobf/handlers/identity_call.cpp:193-197]()) would then consume these deferred results to perform structural rewrites, replacing the identity call and subsequent indirect jump/call with a direct call to the final target.

### Identity Call and Trampoline Data Flow

```mermaid
graph TD
    A[MBA Input] --> B{Loop through microblocks};
    B --> C{Loop through instructions};
    C --> D{Is instruction a call?};
    D -- Yes --> E[Get call target];
    E --> F{Is target an identity function?};
    F -- Yes --> G{Is next instruction m_ijmp or m_icall?};
    G -- Yes --> H[Found identity call pattern];
    H --> I[Analyze identity call (find final target)];
    I --> J[Store deferred_identity_call_t in s_deferred_analysis];
    J --> K[MBA Output (Phase 1: Analysis)];
    K --> L[Later MBA Maturity];
    L --> M[Retrieve deferred_identity_call_t];
    M --> N[Replace identity call + indirect jump/call with direct call];
    N --> O[MBA Output (Phase 2: Mutation)];
```
Sources:
- [src/deobf/handlers/identity_call.cpp:10-824]()
- [src/deobf/analysis/arch_utils.cpp:236-372]()

## Indirect Branch Resolution

The `indirect_branch_handler_t` [src/deobf/handlers/indirect_branch.cpp:1-393]() focuses on resolving indirect branches (`m_ijmp`, `m_branch`) to direct targets. This is crucial for simplifying the control flow graph, especially in the presence of obfuscation techniques like jump tables or computed branches.

The handler attempts to evaluate the target operand of an indirect branch. This evaluation can involve:
*   **Constants**: Direct numeric values (`mop_n`).
*   **Addresses**: Global addresses (`mop_v`, `mop_a`).
*   **Computed values**: Results of other instructions (`mop_d`), which might involve arithmetic operations (`m_add`, `m_sub`) or data movement (`m_mov`, `m_xdu`, `m_xds`, `m_low`).
*   **Relocated code pointers**: Reading values from data segments that point to executable code [src/deobf/handlers/indirect_branch.cpp:107-134]().

The `evaluate_target_operand` [src/deobf/handlers/indirect_branch.cpp:173-198]() and `evaluate_target_instruction` [src/deobf/handlers/indirect_branch.cpp:139-171]() functions recursively evaluate micro-operands and micro-instructions to determine the concrete target address. This process has a `MAX_TARGET_EVAL_DEPTH` [src/deobf/handlers/indirect_branch.cpp:23]() to prevent infinite recursion.

For ARM64, there's a specific `patch_arm64_indirect_tail` function [src/deobf/handlers/indirect_branch.cpp:51-105]() that can patch indirect `br` instructions to direct `b` instructions if `CHERNOBOG_PATCH_BRANCHES` is enabled. This involves encoding the direct branch instruction and using `patch_dword` to modify the database.

The handler also considers "aggressive writable pointer mode" (`CHERNOBOG_WRITABLE_CONST`) [src/deobf/handlers/indirect_branch.cpp:25-35]() which allows resolving pointers from writable data segments, potentially useful for certain obfuscation schemes.

### Indirect Branch Resolution Data Flow

```mermaid
graph TD
    A[MBA Input] --> B{Loop through microblocks};
    B --> C{Loop through instructions};
    C --> D{Is instruction m_ijmp or m_branch?};
    D -- Yes --> E[Get target operand];
    E --> F{Call evaluate_target_operand};
    F -- mop_n --> G[Return constant value];
    F -- mop_v/mop_a --> H[Return global address or relocated code pointer];
    F -- mop_d --> I{Call evaluate_target_instruction};
    I -- m_mov/m_xdu/m_xds/m_low --> J[Evaluate source operand];
    I -- m_add/m_sub --> K[Evaluate left and right operands, perform arithmetic];
    J --> F;
    K --> F;
    G,H,J,K --> L{Resolved Target Address?};
    L -- Yes --> M[Replace indirect branch with direct branch];
    L -- No --> N[Annotate branch site];
    M --> O[MBA Output];
    N --> O;
```
Sources:
- [src/deobf/handlers/indirect_branch.cpp:1-393]()

## Stack Tracker

The `stack_tracker_t` class (defined in `src/deobf/analysis/stack_tracker.h` and implemented in `src/deobf/analysis/stack_tracker.cpp`) is a utility for analyzing stack usage and values. While not a direct handler for indirect calls/branches, it plays a crucial supporting role in resolving computed addresses that involve stack-relative operands.

When an indirect call or branch target is computed using values on the stack (e.g., `[rsp+offset]`), the `stack_tracker_t` can be used to determine the value at that stack location. This is particularly important for resolving arguments passed on the stack or return addresses.

The stack tracker typically performs a dataflow analysis to determine the possible values or ranges of values stored at specific stack offsets. This information can then be fed into the `evaluate_target_operand` functions to resolve indirect targets.

Sources:
- `src/deobf/analysis/stack_tracker.h`
- `src/deobf/analysis/stack_tracker.cpp`

## Pointer Resolution (`ptr_resolve`)

Pointer resolution is a general concept that applies across various handlers, including `indirect_call_handler_t` and `indirect_branch_handler_t`. It involves determining the concrete value pointed to by a memory operand or a register that holds an address.

This often involves:
1.  **Reading from memory**: If an operand refers to a memory location (e.g., `[rip+offset]`, `[rbp-offset]`, `[table+index*size]`), the system attempts to read the value at that address from the IDA database.
2.  **Relocations**: Checking for IDA's fixup information (`get_fixup`) to see if a memory location contains a relocated address. This is handled by `relocated_code_pointer` [src/deobf/handlers/indirect_branch.cpp:107-134]().
3.  **Symbolic execution/Z3**: For more complex computations, especially those involving arithmetic or bitwise operations on addresses, the Z3 solver can be employed to symbolically evaluate the expression and find a concrete value. This is seen in `evaluate_mop_target_with_z3` (not fully shown but referenced in `indirect_call.cpp`).
4.  **Global constants**: Identifying global data that holds pointers to code.

The `OBF_PTR_INDIRECT` flag [src/deobf/deobf_types.h:53]() indicates the detection of indirect pointer references, suggesting that the system is aware of and actively tries to resolve such patterns.

## Jump Optimizer

The "jump optimizer" refers to the process of replacing indirect or complex jump instructions with direct ones once their targets are resolved. This is a direct outcome of the `indirect_branch_handler_t` and `indirect_call_handler_t` successfully determining a concrete target address.

For example, if an `m_ijmp` (indirect jump) instruction's target operand is resolved to a specific `ea_t`, the handler can replace this `m_ijmp` with a direct `m_jmp` to that `ea_t`. This simplifies the microcode, making it easier for Hex-Rays to decompile and for human analysis.

The `patch_arm64_indirect_tail` function [src/deobf/handlers/indirect_branch.cpp:51-105]() is a concrete example of such an optimization, where an ARM64 indirect branch (`br`) is patched to a direct branch (`b`) in the IDA database. This modification is authorized using `chernobog::hybrid::hybrid_authorize_deobfuscation_patch` to ensure it's tracked.

## Direct Jump Flow

The "direct jump flow" refers to Chernobog's capability to reanalyze and decode instruction bytes at the target of a direct jump, especially when the target is in an executable data segment. This is detailed in `docs/VMP_DIRECT_JUMP_FLOW.md` [docs/VMP_DIRECT_JUMP_FLOW.md:1-115]().

When IDA's default analysis might fail to decode code in a data segment, Chernobog intervenes. It schedules ordinary processor reanalysis (`auto_make_code`, `plan_ea`) for direct jump targets that meet specific criteria:
*   The jump is a near `JMP` with a non-user reference.
*   Source and target segments have matching non-16-bit modes.
*   The target segment is an executable data segment.
*   The target bytes are loaded and not already defined as data or tail.
*   No interior user labels exist within the prospective instruction.

This process ensures that code at the target of a direct jump, even if initially undecoded or in a data segment, is properly recognized and analyzed by IDA. The `tests/ida_direct_jump_decode_probe.py` [tests/ida_direct_jump_decode_probe.py:1-299]() script is used to test and verify this behavior, checking admission criteria and the state of decoded items before and after Chernobog's analysis.

The `direct_jump_heads_reanalyzed` statistic [docs/VMP_DIRECT_JUMP_FLOW.md:32]() tracks the number of scheduling requests made by this pass.

### Direct Jump Flow Data Flow

```mermaid
graph TD
    A[IDA Database] --> B{Direct JMP instruction detected};
    B --> C{Target address in executable data segment?};
    C -- Yes --> D{Check admission criteria:};
    D -- "Is target undecoded?" --> E{Is target not defined data/tail?};
    D -- "No interior user labels?" --> F{Matching segment modes?};
    E -- Yes --> G{Schedule auto_make_code for fallthrough};
    F -- Yes --> H{Schedule plan_ea for target head};
    G,H --> I[IDA's ordinary analysis queue];
    I --> J[IDA decodes and analyzes target code];
    J --> K[Improved CFG and decompiler output];
    C -- No --> L[IDA's default analysis];
```
Sources:
- [docs/VMP_DIRECT_JUMP_FLOW.md:1-115]()
- [tests/ida_direct_jump_decode_probe.py:1-299]()
- [tests/ida_protected_snippet_probe.py:1-168]()
- [tests/run_protected_snippet_corpus.py:1-222]()
- [tests/verify_protected_snippets.py:1-150]()
- [docs/VMP_DIRECT_JUMP_FLOW_EVIDENCE.json:1-2170]()

---

# Page: Constant Folding and Global Constants

# Constant Folding and Global Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/arm64_predicate.h](src/common/arm64_predicate.h)
- [src/deobf/analysis/opaque_eval.cpp](src/deobf/analysis/opaque_eval.cpp)
- [src/deobf/analysis/opaque_eval.h](src/deobf/analysis/opaque_eval.h)
- [src/deobf/analysis/pattern_match.cpp](src/deobf/analysis/pattern_match.cpp)
- [src/deobf/analysis/pattern_match.h](src/deobf/analysis/pattern_match.h)
- [src/deobf/handlers/ctree_const_fold.cpp](src/deobf/handlers/ctree_const_fold.cpp)
- [src/deobf/handlers/ctree_switch_fold.cpp](src/deobf/handlers/ctree_switch_fold.cpp)
- [src/deobf/handlers/ctree_switch_fold.h](src/deobf/handlers/ctree_switch_fold.h)
- [src/deobf/handlers/deflatten.cpp](src/deobf/handlers/deflatten.cpp)
- [src/deobf/handlers/deflatten.h](src/deobf/handlers/deflatten.h)
- [src/deobf/handlers/global_const.cpp](src/deobf/handlers/global_const.cpp)
- [src/deobf/handlers/global_const.h](src/deobf/handlers/global_const.h)
- [src/deobf/handlers/hikari_wrapper.cpp](src/deobf/handlers/hikari_wrapper.cpp)
- [src/deobf/handlers/identity_call.h](src/deobf/handlers/identity_call.h)
- [src/deobf/handlers/jump_optimizer.cpp](src/deobf/handlers/jump_optimizer.cpp)
- [src/deobf/handlers/jump_optimizer.h](src/deobf/handlers/jump_optimizer.h)
- [src/deobf/handlers/native_opaque.cpp](src/deobf/handlers/native_opaque.cpp)
- [src/deobf/handlers/ptr_resolve.cpp](src/deobf/handlers/ptr_resolve.cpp)
- [src/deobf/handlers/ptr_resolve.h](src/deobf/handlers/ptr_resolve.h)
- [src/deobf/handlers/recurrent_switch.h](src/deobf/handlers/recurrent_switch.h)

</details>



This page details the mechanisms within Chernobog for simplifying microcode and ctree representations by resolving constant values. This includes constant folding in ctrees, inlining global constants, evaluating opaque predicates, and optimizing switch statements. These techniques aim to reduce obfuscation and improve the readability of decompiled code.

## Ctree Constant Folding (`ctree_const_fold`)

The `ctree_const_fold` handler focuses on simplifying the Hex-Rays Ctree representation by identifying and removing dead assignments to local variables. This process helps clean up the decompiled output by eliminating unnecessary computations or variable assignments that do not affect the final program state.

The core logic resides in `src/deobf/handlers/ctree_const_fold.cpp` [src/deobf/handlers/ctree_const_fold.cpp:1-404](). It uses a `ctree_visitor_t` to analyze local variable usage.

### Implementation Details

1.  **`lvar_usage_visitor_t`**: This visitor [src/deobf/handlers/ctree_const_fold.cpp:18-45]() traverses the ctree to collect usage statistics for each local variable. For each local variable (`cot_var` expression), it tracks:
    *   `reads`: Number of times the variable is read.
    *   `writes`: Number of times the variable is written to.
    *   `address_taken`: Whether the address of the variable is taken (e.g., `&var`).
    Sources: [src/deobf/handlers/ctree_const_fold.cpp:18-45]()

2.  **`is_discardable_rhs`**: This helper function [src/deobf/handlers/ctree_const_fold.cpp:47-102]() determines if the right-hand side (RHS) of an assignment can be safely discarded if the assignment itself is removed. It checks for side effects, volatile types, and certain expression types (e.g., `cot_num`, `cot_var`, simple arithmetic operations). Expressions with side effects (like function calls or memory writes) are not discardable.
    Sources: [src/deobf/handlers/ctree_const_fold.cpp:47-102]()

3.  **`is_safe_dead_assignment_destination`**: This function [src/deobf/handlers/ctree_const_fold.cpp:104-111]() checks if a local variable is a safe candidate for having its assignments removed. It ensures the variable's address is not taken, it's not an argument, result, fake, overlapped, or shared variable, and it's a scalar non-volatile type.
    Sources: [src/deobf/handlers/ctree_const_fold.cpp:104-111]()

4.  **`removable_assignment_collector_t`**: This visitor [src/deobf/handlers/ctree_const_fold.cpp:148-190]() identifies assignments that can potentially be removed. It collects assignments where:
    *   The destination is a local variable.
    *   The destination variable is deemed "safe" by `is_safe_dead_assignment_destination`.
    *   The RHS is "discardable" by `is_discardable_rhs`.
    *   It also tracks the source variables used in the RHS of these assignments.
    Sources: [src/deobf/handlers/ctree_const_fold.cpp:148-190]()

5.  **`remove_transitively_dead_local_assignments`**: This is the main function [src/deobf/handlers/ctree_const_fold.cpp:215-222]() that orchestrates the removal. It first collects all local variable usages, then identifies removable assignments. It then iteratively removes assignments where the destination variable has no reads or only reads from other removable assignments.

### Data Flow

```mermaid
graph TD
    A[cfunc_t function body] --> B{lvar_usage_visitor_t};
    B --> C{lvar_usage_t for each lvar};
    A --> D{removable_assignment_collector_t};
    D -- "Collects potential assignments" --> E[removable_assignment_t list];
    E -- "Checks is_safe_dead_assignment_destination" --> C;
    E -- "Checks is_discardable_rhs" --> F[cexpr_t RHS];
    E -- "Tracks internal_reads" --> G[rhs_lvar_collector_t];
    G --> C;
    E --> H{Iterative removal of dead assignments};
    H --> I[Modified cfunc_t body];
    I --> J[empty_statement_visitor_t to clean up];
    J --> K[Final cfunc_t];
```
Sources: [src/deobf/handlers/ctree_const_fold.cpp:18-45](), [src/deobf/handlers/ctree_const_fold.cpp:47-102](), [src/deobf/handlers/ctree_const_fold.cpp:104-111](), [src/deobf/handlers/ctree_const_fold.cpp:148-190](), [src/deobf/handlers/ctree_const_fold.cpp:215-222]()

## Global Constants (`global_const`)

The `global_const` handler identifies and inlines constant values loaded from global memory locations into immediate operands in microcode. This is particularly useful for deobfuscating code where constants are stored in data sections to obscure their true values.

The implementation is in `src/deobf/handlers/global_const.cpp` [src/deobf/handlers/global_const.cpp:1-906]().

### Key Functions and Concepts

*   **`global_const_handler_t::detect`**: This function [src/deobf/handlers/global_const.cpp:113-135]() scans the microcode array (`mbl_array_t`) for instructions that load from global constant locations. If any such instruction is found, it indicates that the handler should run.
    Sources: [src/deobf/handlers/global_const.cpp:113-135]()

*   **`global_const_handler_t::run`**: The main deobfuscation pass [src/deobf/handlers/global_const.cpp:140-177](). It first calls `find_global_consts` to identify all inlinable global constants. Then, for each identified constant, it iterates through the microcode blocks and replaces the load instruction with an immediate operand using `replace_with_constant`.
    Sources: [src/deobf/handlers/global_const.cpp:140-177]()

*   **`global_const_handler_t::find_global_consts`**: This private helper function [src/deobf/handlers/global_const.h:52]() (not fully shown in provided code, but declared) is responsible for finding all `global_const_t` instances within the microcode. It likely uses `is_global_const_load` internally.
    Sources: [src/deobf/handlers/global_const.h:52]()

*   **`global_const_handler_t::is_global_const_load`**: Checks if a given microinstruction loads a value from a global address that is considered a constant. This involves checking if the address is in a read-only data section (`is_const_data`) or an explicitly admitted writable data section (`is_write_free_writable_data`). It also performs heuristics to avoid inlining values that look like pointers (`looks_like_pointer`).
    Sources: [src/deobf/handlers/global_const.h:55]()

*   **`global_const_handler_t::read_global_value`**: Reads the actual value from the global address.
    Sources: [src/deobf/handlers/global_const.h:73]()

*   **`global_const_handler_t::replace_with_constant`**: Modifies the microinstruction to replace the memory load operand with a direct immediate constant.
    Sources: [src/deobf/handlers/global_const.h:76]()

*   **`global_const_handler_t::remove_write_only_stores`**: This function [src/deobf/handlers/global_const.cpp:182-220]() removes stores to "closed-world write-only scalar sinks." These are global memory locations that are written to but never read, indicating dead stores that can be eliminated. This is controlled by the `CHERNOBOG_DEAD_GLOBAL_STORES` environment variable.
    Sources: [src/deobf/handlers/global_const.cpp:182-220]()

*   **`xref_instruction_access`**: A utility function [src/deobf/handlers/global_const.cpp:69-106]() used to classify the access type (read/write) of an instruction to a specific address, particularly important for ARM64 to distinguish between address calculation (ADRP/LDR) and memory modification (STR).
    Sources: [src/deobf/handlers/global_const.cpp:69-106]()

### Data Flow

```mermaid
graph TD
    A[mbl_array_t MBA] --> B{global_const_handler_t::detect};
    B -- "True" --> C[global_const_handler_t::run];
    C --> D{find_global_consts};
    D -- "List of global_const_t" --> E{For each global_const_t};
    E --> F{Iterate MBA blocks and instructions};
    F -- "If ins == gc.insn" --> G{replace_with_constant};
    G --> H[Modified minsn_t (load replaced by immediate)];
    C --> I{remove_write_only_stores};
    I -- "If CHERNOBOG_DEAD_GLOBAL_STORES enabled" --> J[Identify and NOP dead stores];
    J --> K[Final mbl_array_t];
```
Sources: [src/deobf/handlers/global_const.cpp:113-135](), [src/deobf/handlers/global_const.cpp:140-177](), [src/deobf/handlers/global_const.h:52](), [src/deobf/handlers/global_const.h:55](), [src/deobf/handlers/global_const.h:73](), [src/deobf/handlers/global_const.h:76](), [src/deobf/handlers/global_const.cpp:182-220]()

## Native Opaque Predicates (`native_opaque`) and ARM64 Predicates

The `native_opaque` handler focuses on resolving opaque predicates, which are conditions that always evaluate to true or false but are designed to confuse static analysis. This handler uses symbolic execution (via Z3) and concrete execution (via RAX) to determine the constant truth value of these predicates.

The `opaque_eval_t` class [src/deobf/analysis/opaque_eval.cpp:1-747]() is central to this process.

### Key Functions and Concepts

*   **`opaque_eval_t::evaluate_condition`**: This function [src/deobf/analysis/opaque_eval.cpp:55-202]() attempts to evaluate a microinstruction representing a conditional jump or `setX` instruction to a constant boolean result (true/false). It handles various microcode opcodes (`m_jcnd`, `m_jnz`, `m_jz`, etc.) and performs symbolic evaluation of its operands.
    Sources: [src/deobf/analysis/opaque_eval.cpp:55-202]()

*   **`opaque_eval_t::evaluate_expr`**: A more general function [src/deobf/analysis/opaque_eval.cpp:207-215]() to evaluate any microinstruction expression to a constant `uint64_t` value.
    Sources: [src/deobf/analysis/opaque_eval.cpp:207-215]()

*   **`rax_vetoes_universal_branch_claim`**: This function [src/deobf/analysis/opaque_eval.cpp:15-43]() integrates with the RAX emulation engine to check if concrete execution results contradict a symbolic claim about a branch's outcome. If RAX finds a counterexample where the branch behaves differently than predicted, the symbolic claim is vetoed. This provides a robust check against incorrect symbolic evaluations.
    Sources: [src/deobf/analysis/opaque_eval.cpp:15-43]()

*   **ARM64 Predicate Evaluation**: The `native_opaque.cpp` [src/deobf/handlers/native_opaque.cpp:1-697]() file contains specific logic for ARM64. The `block_evaluator_t` struct [src/deobf/handlers/native_opaque.cpp:55-68]() simulates register and stack state changes across basic blocks. It includes methods like `register_value`, `value`, `write_register`, `write_frame_register`, and `memory_address` to track the state of registers and memory. This allows for precise evaluation of ARM64 instructions and their impact on conditional flags (NZCV) and memory.
    Sources: [src/deobf/handlers/native_opaque.cpp:1-697](), [src/deobf/handlers/native_opaque.cpp:55-68]()

### Data Flow for Opaque Predicate Evaluation

```mermaid
graph TD
    A[minsn_t condition] --> B{opaque_eval_t::evaluate_condition};
    B -- "Evaluates operands" --> C[eval_mop];
    C -- "Constant values" --> D{Compare values based on opcode};
    D --> E[Boolean result (true/false)];
    E --> F{rax_vetoes_universal_branch_claim};
    F -- "No veto" --> G[Final proven result];
    F -- "Veto" --> H[Evaluation fails, predicate remains opaque];
```
Sources: [src/deobf/analysis/opaque_eval.cpp:55-202](), [src/deobf/analysis/opaque_eval.cpp:15-43]()

## Switch Folding (`ctree_switch_fold`)

The `ctree_switch_fold` handler simplifies `switch` statements in the Ctree when the switch expression can be resolved to a constant value. This allows the decompiler to replace the entire `switch` block with the code from the single matching `case`.

The implementation is in `src/deobf/handlers/ctree_switch_fold.cpp` [src/deobf/handlers/ctree_switch_fold.cpp:1-212]().

### Implementation Details

1.  **`try_eval_switch_expr`**: This helper function [src/deobf/handlers/ctree_switch_fold.cpp:23-49]() attempts to evaluate a `cexpr_t` (the switch expression) to a constant `uint64_t`. It handles direct numeric constants (`cot_num`) and casts of numeric constants (`cot_cast` of `cot_num`). It also has special logic to recognize `(cast)&object` patterns as constant addresses.
    Sources: [src/deobf/handlers/ctree_switch_fold.cpp:23-49]()

2.  **`find_case_value`**: Given a `ccases_t` (list of switch cases) and a constant value, this function [src/deobf/handlers/ctree_switch_fold.cpp:6-18]() finds the index of the case that matches the value. It also handles the default case.
    Sources: [src/deobf/handlers/ctree_switch_fold.cpp:6-18]()

3.  **`switch_fold_visitor_t`**: This `ctree_visitor_t` [src/deobf/handlers/ctree_switch_fold.cpp:73-181]() is the core of the folding logic.
    *   It visits `cit_switch` instructions.
    *   For each switch, it tries to evaluate the switch expression to a constant using `try_eval_switch_expr`.
    *   If successful, it finds the matching case using `find_case_value`.
    *   It then checks for fall-through semantics: if the matching case is not the last one and does not end with an unconditional `break`, it rejects folding to preserve correctness.
    *   If all conditions are met, the `switch` instruction is replaced by a deep copy of the matching case's body.
    Sources: [src/deobf/handlers/ctree_switch_fold.cpp:73-181]()

### Data Flow

```mermaid
graph TD
    A[cfunc_t body] --> B{switch_fold_visitor_t};
    B -- "Visits cit_switch" --> C[cinsn_t switch_instruction];
    C --> D{try_eval_switch_expr(switch_expr)};
    D -- "Constant value (e.g., 0x123)" --> E{find_case_value(cases, constant_value)};
    E -- "Matching case index" --> F{Check for fall-through (remove_trailing_break)};
    F -- "Safe to fold" --> G[Replace switch_instruction with case body];
    F -- "Unsafe (fall-through)" --> H[Reject folding];
    G --> I[Modified cfunc_t body];
```
Sources: [src/deobf/handlers/ctree_switch_fold.cpp:73-181](), [src/deobf/handlers/ctree_switch_fold.cpp:23-49](), [src/deobf/handlers/ctree_switch_fold.cpp:6-18]()

## Control Flow Flattening Recovery (`deflatten`)

While `deflatten` is a broader topic (covered in 4.1 Control Flow Flattening Recovery), it heavily relies on constant evaluation and state constant identification, which are relevant to this page.

### State Constant Identification

The `deflatten_handler_t::is_state_constant` function [src/deobf/handlers/deflatten.cpp:69-139]() plays a crucial role in identifying "magic" constants used by obfuscators like Hikari to manage state in flattened control flow. These constants are often 32-bit values with specific patterns (e.g., `0xAAAAxxxx`, `0xBEEFxxxx`) or high entropy. This function is also mirrored in `pattern_match::is_hikari_state_const` [src/deobf/analysis/pattern_match.cpp:16-80]().

### Dispatcher Analysis

The `deflatten_handler_t::analyze_dispatcher_block` function [src/deobf/handlers/deflatten.cpp:194-207]() (partially shown) uses these state constants to analyze dispatcher blocks, which are central to flattened control flow. It identifies comparisons against these constants to understand the state machine transitions.

### Data Flow for State Constant Detection

```mermaid
graph TD
    A[uint64_t val] --> B{is_state_constant};
    B -- "Check 32-bit range" --> C{val >= 0x10000000 && val <= 0xFFFFFFFF};
    C -- "True" --> D{Extract high 16 bits (high)};
    D -- "Check classic Hikari patterns (switch high)" --> E{0xAAAA, 0xABCD, etc.};
    E -- "Match" --> F[Return true];
    E -- "No match" --> G{Check entropy (low 16 bits, bit count)};
    G -- "High entropy & bit count in range" --> F;
    G -- "Low entropy or out of range" --> H[Return false];
    C -- "False" --> H;
```
Sources: [src/deobf/handlers/deflatten.cpp:69-139](), [src/deobf/analysis/pattern_match.cpp:16-80]()

---

# Page: String Decryption and Annotation

# String Decryption and Annotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_INDIRECT_USE_STRINGS.md](docs/VMP_INDIRECT_USE_STRINGS.md)
- [docs/VMP_INDIRECT_USE_STRINGS_ARM64.md](docs/VMP_INDIRECT_USE_STRINGS_ARM64.md)
- [docs/VMP_INDIRECT_USE_STRINGS_ARM64_EVIDENCE.json](docs/VMP_INDIRECT_USE_STRINGS_ARM64_EVIDENCE.json)
- [docs/VMP_INDIRECT_USE_STRINGS_EVIDENCE.json](docs/VMP_INDIRECT_USE_STRINGS_EVIDENCE.json)
- [src/common/aarch64_address_origin.h](src/common/aarch64_address_origin.h)
- [src/common/hexrays_compat.h](src/common/hexrays_compat.h)
- [src/deobf/handlers/ctree_string_decrypt.cpp](src/deobf/handlers/ctree_string_decrypt.cpp)
- [src/deobf/handlers/ctree_string_decrypt.h](src/deobf/handlers/ctree_string_decrypt.h)
- [tests/EARLY_INDEXED_READ.md](tests/EARLY_INDEXED_READ.md)
- [tests/EARLY_WRITABLE_READ.md](tests/EARLY_WRITABLE_READ.md)
- [tests/NUMERIC_CFSTRING_DISPLAY.md](tests/NUMERIC_CFSTRING_DISPLAY.md)
- [tests/aarch64_address_origin.s](tests/aarch64_address_origin.s)
- [tests/ida_indirect_temporal_string_probe.py](tests/ida_indirect_temporal_string_probe.py)
- [tests/vmp_native/indirect_temporal_strings.c](tests/vmp_native/indirect_temporal_strings.c)

</details>



This page details the string decryption and annotation capabilities within Chernobog, focusing on how the `ctree_string_decrypt` handler identifies and resolves obfuscated strings in decompiled code. It covers patterns like `strcpy`/`memcpy` reveals, character-by-character string reconstruction, and cryptographic decryption using `CCCrypt`. The page also explains how runtime string annotations, particularly for `CFString` objects, are integrated into the decompiled output.

## Ctree String Decryption Handler

The `ctree_string_decrypt_handler_t` class [src/deobf/handlers/ctree_string_decrypt.h:36-36]() is responsible for analyzing the Hex-Rays ctree to detect and resolve various string obfuscation patterns. This handler operates at a higher level of abstraction than microcode, making it suitable for patterns that are more easily identified in the decompiled C-like representation.

The main entry point for this handler is `ctree_string_decrypt_handler_t::run` [src/deobf/handlers/ctree_string_decrypt.h:40-40](), which takes a `cfunc_t` (decompiled function) and a `deobf_ctx_t` (deobfuscation context) as input. It also provides a `detect` method [src/deobf/handlers/ctree_string_decrypt.h:51-51]() to quickly check if a function is likely to contain string obfuscation.

### Detected String Patterns

The handler identifies several common string obfuscation patterns:

1.  **`strcpy`/`memcpy` Reveals**: When a string literal is copied into a buffer using functions like `strcpy` or `memcpy`, the handler associates the destination variable with the plaintext value.
2.  **Character-by-Character Construction**: Strings built by individual character assignments (e.g., `buffer[0] = 'h'; buffer[1] = 'e';`) are reconstructed. This includes both character literals and numeric assignments (e.g., `buffer[0] = 104;`).
3.  **AES/Crypto Parameter Detection**: The handler can extract static parameters (key, IV, input data address, length) from calls to cryptographic functions like `CCCrypt` and attempt to decrypt the static ciphertext.

The `string_call_visitor_t` [src/deobf/handlers/ctree_string_decrypt.cpp:179-179]() is a `ctree_visitor_t` that traverses the ctree to find calls to string manipulation functions and cryptographic routines.

### Output and Annotation

The primary outputs of this handler are:
*   Annotations in the decompiled code with decrypted strings.
*   Population of `ctx->decrypted_strings` for use by other handlers.
*   Annotation of ctree references with recovered plaintext.

The `annotate_reveal` [src/deobf/handlers/ctree_string_decrypt.h:109-109](), `annotate_char_string` [src/deobf/handlers/ctree_string_decrypt.h:110-110](), and `annotate_crypto_call` [src/deobf/handlers/ctree_string_decrypt.h:111-111]() methods are used to add comments to the decompiled output, making the decrypted strings visible to the user. The `replace_encrypted_strings` method [src/deobf/handlers/ctree_string_decrypt.h:114-116]() can replace encrypted strings in the ctree with their known plaintexts.

#### String Decryption and Annotation Workflow

```mermaid
graph TD
    A[Start: ctree_string_decrypt_handler_t::run] --> B{Decompiled Function cfunc_t};
    B --> C[string_call_visitor_t];
    C --> D{Visit ctree expressions};

    subgraph "Pattern Detection"
        D -- "cot_call expression" --> E{Normalize call name};
        E -- "strcpy/memcpy" --> F[string_reveal_t];
        E -- "CCCrypt" --> G[crypto_call_t];
        D -- "char assignments" --> H[char_string_t];
    end

    F --> I[Collect string_reveal_t];
    G --> J[Collect crypto_call_t];
    H --> K[Collect char_string_t];

    J -- "HAS_COMMONCRYPTO enabled" --> L[aes_decrypt];
    L -- "Successful decryption" --> M[qstring plaintext];
    J -- "Decryption failed or disabled" --> N[No plaintext];

    I --> O[Annotate reveals];
    K --> P[Annotate char strings];
    M --> Q[Annotate crypto calls];

    O --> R[Add comments to cfunc_t];
    P --> R;
    Q --> R;

    R --> S[Update ctx->decrypted_strings];
    S --> T[replace_encrypted_strings];
    T --> U[Modify ctree with plaintexts];
    U --> V[End];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style V fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram 1: String Decryption and Annotation Workflow**

Sources:
* [src/deobf/handlers/ctree_string_decrypt.h:36-117]()
* [src/deobf/handlers/ctree_string_decrypt.cpp:179-188]()

### AES Decryption Support

The handler includes platform-specific support for AES decryption. On macOS, it leverages `CommonCrypto` [src/deobf/handlers/ctree_string_decrypt.cpp:13-16]() for AES-CBC/ECB decryption. The `aes_decrypt` function [src/deobf/handlers/ctree_string_decrypt.cpp:40-91]() performs the actual decryption, taking ciphertext, key, IV, padding, and mode as input.

The `try_aes_decrypt_at_address` function [src/deobf/handlers/ctree_string_decrypt.cpp:97-137]() attempts to read encrypted data from a specified address in the binary, decrypt it, and then validate if the result is a printable C string. This validation ensures that only meaningful strings are reported, filtering out arbitrary binary data that might coincidentally decrypt.

```mermaid
graph TD
    A[try_aes_decrypt_at_address] --> B{Read ciphertext from data_addr};
    B -- "Success" --> C[Call aes_decrypt];
    B -- "Failure" --> F[Return false];

    C --> D{Validate key/IV sizes};
    D -- "Invalid" --> F;
    D -- "Valid" --> E[CCCrypt call];

    E -- "kCCDecrypt, kCCAlgorithmAES" --> G{Check CCCrypt status};
    G -- "kCCSuccess" --> H[Resize plaintext to decrypted_size];
    G -- "Failure" --> F;

    H --> I{Validate plaintext as printable C string};
    I -- "Valid (str_len >= 3)" --> J[Populate out_plaintext];
    I -- "Invalid" --> F;

    J --> K[Return true];
```
**Diagram 2: AES Decryption Process**

Sources:
* [src/deobf/handlers/ctree_string_decrypt.cpp:13-16]()
* [src/deobf/handlers/ctree_string_decrypt.cpp:40-91]()
* [src/deobf/handlers/ctree_string_decrypt.cpp:97-137]()

## Runtime Use-String Annotations

Beyond static string decryption, Chernobog also provides mechanisms for annotating decompiled code with strings recovered during runtime emulation. This is particularly useful for dynamically generated or obfuscated strings that cannot be resolved statically.

The `ctree_string_decrypt_handler_t::annotate_runtime_use_strings` method [src/deobf/handlers/ctree_string_decrypt.h:48-49]() is responsible for adding bounded, transient per-use text to the `cfunc_t`'s pseudocode view. These annotations are not permanent modifications to the ctree or saved comments; they are revalidated on each print of the pseudocode.

### CFString Numeric Forms

For `CFString` objects, the `annotate_runtime_cfstring_addresses` method [src/deobf/handlers/ctree_string_decrypt.h:45-46]() adds annotations based on the exact `CFString` address observed at runtime. This allows for displaying the final emulator bytes, even if the object's value changes after the initial assignment.

The `tests/ida_indirect_temporal_string_probe.py` [tests/ida_indirect_temporal_string_probe.py:1-192]() and related documentation (`docs/VMP_INDIRECT_USE_STRINGS.md` [docs/VMP_INDIRECT_USE_STRINGS.md:1-76](), `docs/VMP_INDIRECT_USE_STRINGS_ARM64.md` [docs/VMP_INDIRECT_USE_STRINGS_ARM64.md:1-69]()) detail the process of recovering and annotating "temporal strings" at indirect call sites. These are strings whose values are determined at runtime and passed as arguments to functions.

The `chernobog_rax_use_string_count` and `chernobog_rax_use_string` IDC functions [tests/ida_indirect_temporal_string_probe.py:62-65]() are used by the Python probe to retrieve information about these runtime-observed strings, including their value, call site, callee, and argument index.

### Indirect Call Annotation Logic

The annotation for indirect calls is transient and depends on several conditions:
*   The ctree call's effective address (EA) must match the executed native call site [docs/VMP_INDIRECT_USE_STRINGS.md:23-25]().
*   The instruction at the call site must decode as an indirect call (e.g., `callq *%rax` on x86-64 or `BLR` on ARM64) [docs/VMP_INDIRECT_USE_STRINGS.md:12-13](), [docs/VMP_INDIRECT_USE_STRINGS_ARM64.md:19-20]().
*   The callee address observed during execution must match the modeled target [docs/VMP_INDIRECT_USE_STRINGS.md:26-28]().
*   The annotations are removed if the underlying binary bytes (e.g., key or dispatch pointer) are modified, and restored upon exact byte restoration [docs/VMP_INDIRECT_USE_STRINGS.md:30-32]().

This ensures that the displayed annotations accurately reflect the runtime behavior and are invalidated if the program's state changes.

```mermaid
graph TD
    A[Decompilation: cfunc_t] --> B[ctree_string_decrypt_handler_t::annotate_runtime_use_strings];
    B --> C[Iterate ctree expressions];

    C -- "cot_call expression" --> D{Get call site EA};
    D --> E{Query chernobog_rax_use_string_count/chernobog_rax_use_string};

    E --> F{Retrieve runtime string candidates};
    F --> G{Filter candidates: modeled-argument, matching site/callee/arg/model_kind};

    G -- "Matching candidate" --> H{Decode native instruction at call site};
    H -- "Indirect call (e.g., o_reg, o_mem)" --> I{Generate annotation text};
    H -- "Not indirect call" --> J[Skip annotation];

    I --> K[Add transient comment to pseudocode];
    K --> L[Displayed in IDA pseudocode view];

    subgraph "Invalidation Triggers"
        M[Binary byte modification (key/dispatch)] --> N[Refresh cfunc_t];
        N --> B;
        N --> O[Annotations removed];
    end

    subgraph "Restoration Triggers"
        P[Exact byte restoration] --> Q[Refresh cfunc_t];
        Q --> B;
        Q --> R[Annotations restored];
    end
```
**Diagram 3: Runtime Use-String Annotation Flow**

Sources:
* [src/deobf/handlers/ctree_string_decrypt.h:45-49]()
* [tests/ida_indirect_temporal_string_probe.py:62-65]()
* [docs/VMP_INDIRECT_USE_STRINGS.md:12-32]()
* [docs/VMP_INDIRECT_USE_STRINGS_ARM64.md:19-23]()

Sources:
* [src/deobf/handlers/ctree_string_decrypt.cpp:1-2878]()
* [src/deobf/handlers/ctree_string_decrypt.h:1-117]()
* [tests/ida_indirect_temporal_string_probe.py:1-192]()
* [docs/VMP_INDIRECT_USE_STRINGS.md:1-76]()
* [docs/VMP_INDIRECT_USE_STRINGS_ARM64.md:1-69]()
* [tests/vmp_native/indirect_temporal_strings.c:1-40]()
* [docs/VMP_INDIRECT_USE_STRINGS_EVIDENCE.json:1-53]()
* [docs/VMP_INDIRECT_USE_STRINGS_ARM64_EVIDENCE.json:1-43]()
* [tests/NUMERIC_CFSTRING_DISPLAY.md]()
* [tests/EARLY_WRITABLE_READ.md:122-130]()

---

# Page: Hybrid Emulation and Evidence

# Hybrid Emulation and Evidence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/chernobog_temporal_strings.py](python/chernobog_temporal_strings.py)
- [src/hybrid/emu_driver.cpp](src/hybrid/emu_driver.cpp)
- [src/hybrid/emu_driver.hpp](src/hybrid/emu_driver.hpp)
- [src/hybrid/evidence.cpp](src/hybrid/evidence.cpp)
- [src/hybrid/evidence.hpp](src/hybrid/evidence.hpp)
- [src/hybrid/session.cpp](src/hybrid/session.cpp)
- [src/hybrid/z3_bridge.cpp](src/hybrid/z3_bridge.cpp)
- [src/hybrid/z3_bridge.hpp](src/hybrid/z3_bridge.hpp)
- [src/plugin/idc_api.cpp](src/plugin/idc_api.cpp)
- [src/vm/ida_native_trace.cpp](src/vm/ida_native_trace.cpp)
- [src/vm/ida_native_trace.hpp](src/vm/ida_native_trace.hpp)
- [tests/hybrid_tests.cpp](tests/hybrid_tests.cpp)
- [tests/ida_region_strings_probe.py](tests/ida_region_strings_probe.py)
- [tests/ida_region_temporal_probe.py](tests/ida_region_temporal_probe.py)
- [tests/run_vmp_region_temporal.py](tests/run_vmp_region_temporal.py)

</details>



This page provides a high-level overview of Chernobog's hybrid emulation capabilities, focusing on the `src/hybrid` and `src/vm` modules. These modules are responsible for executing code using the `rax` emulation framework, collecting runtime evidence, and presenting this evidence for analysis. The hybrid approach combines static analysis with dynamic emulation to overcome limitations of purely static methods, especially in the presence of obfuscation.

The core idea is to use `rax` to execute portions of the target binary, observe its behavior (control flow, data accesses, register states), and then use these observations as "evidence" to inform and refine IDA's static analysis. This evidence is then modeled and presented in various views, including for string recovery and VM region analysis.

## Emulation Driver and Program Model

The `EmuDriver` [src/hybrid/emu_driver.hpp:28-28]() is the central component for orchestrating `rax`-based emulation. It takes a `ProgramImage` [src/hybrid/program_model.hpp:19-19]() (a representation of the binary's memory layout and functions) and an `EmuInput` [src/hybrid/emu_driver.hpp:18-18]() (initial register states and memory objects) to execute a function. The `EmuDriver` [src/hybrid/emu_driver.hpp:28-28]() is designed to be pure `rax`, meaning it does not directly interact with IDA's database, allowing it to run off the main thread.

The `ProgramImage` [src/hybrid/program_model.hpp:19-19]() captures the essential characteristics of the binary, including its architecture, endianness, memory segments (`SegImage`), and function ranges (`FuncRange`). The `abi_policy` [src/hybrid/abi_policy.hpp:18-18]() module defines how function arguments are passed and return values are handled for different architectures, which is crucial for setting up the initial emulation state and interpreting results. Call summaries (`EmuCallSummary`) [src/hybrid/emu_driver.hpp:61-61]() are used to model the behavior of external or library functions, allowing the emulator to skip their execution while still accounting for their effects.

The emulation process is bounded by static analysis budgets, such as maximum instruction counts and timeouts, to prevent infinite loops or excessively long runs. The `EmuDriver` [src/hybrid/emu_driver.hpp:28-28]() records various events during execution, including control flow transfers (`ExecEdge`), data accesses (`DataAcc`), and register state changes (`StatePoint`), which form the raw evidence.

For details, see [Emulation Driver and Program Model](#5.1).

Sources:
- [src/hybrid/emu_driver.cpp:1-16]()
- [src/hybrid/emu_driver.hpp:28-28]()
- [src/hybrid/program_model.hpp:19-19]()
- [src/hybrid/abi_policy.hpp:18-18]()
- [src/hybrid/emu_driver.hpp:61-61]()

## Evidence Model and Views

The `TargetEvidence` [src/hybrid/evidence.hpp:225-225]() structure is the primary container for all observations gathered during emulation and static analysis. It includes information about control flow, data accesses, register states, and other runtime behaviors. Each piece of evidence is associated with `EvidenceProvenance` [src/hybrid/evidence.hpp:34-46](), detailing its producer (e.g., `IDA_STATIC`, `RAX_CONCRETE`) and proof character (e.g., `STATIC_FACT`, `CONCRETE_WITNESS`).

The `Session` [src/hybrid/session.cpp:184-184]() class manages the lifecycle of emulation runs for a specific function within IDA. It coordinates the execution of `EmuDriver` [src/hybrid/emu_driver.hpp:28-28()] instances, accumulates their results, and publishes the `TargetEvidence` [src/hybrid/evidence.hpp:225-225]() to a global registry (`z3_bridge.cpp` [src/hybrid/z3_bridge.cpp:38-59]()). This registry allows other parts of the plugin to access and query the collected evidence.

The `project_evidence_view` provides a structured way to inspect and present this evidence, often serialized into JSON for external tools or the Python evidence viewer. This viewer allows users to visualize the collected data, identify patterns, and understand the runtime behavior of obfuscated code.

For details, see [Evidence Model and Views](#5.2).

Sources:
- [src/hybrid/evidence.hpp:225-225]()
- [src/hybrid/evidence.hpp:34-46]()
- [src/hybrid/session.cpp:184-184]()
- [src/hybrid/z3_bridge.cpp:38-59]()

### Evidence Collection and Processing Flow

The following diagram illustrates the high-level flow of evidence collection and processing:

```mermaid
graph TD
    A["IDA Pro (User Interaction)"] --> B{{"chernobog_idc_api"}};
    B --> C["Host (IDA Database Context)"];
    C --> D["Session (Manages Emulation)"];
    D --> E["ProgramImage (Binary Representation)"];
    D --> F["EmuInput (Initial State)"];
    D --> G["EmulationWorkerPool"];
    G --> H["EmuDriver (rax Emulation)"];
    H --> I["ExecEdge (Control Flow)"];
    H --> J["DataAcc (Memory Accesses)"];
    H --> K["StatePoint (Register States)"];
    H --> L["EmuOutcome (Run Summary)"];
    I,J,K,L --> M["TargetEvidence (Accumulated Observations)"];
    M --> N["z3_bridge (Evidence Registry)"];
    N --> O["project_evidence_view (JSON Serialization)"];
    O --> P["Python Evidence Viewer"];
    D --> Q["StaticAnalysisResult"];
    Q --> M;
```
**Diagram 5.1: Evidence Collection and Processing Flow**

Sources:
- [src/plugin/idc_api.cpp:1-12]()
- [src/plugin/idc_api.cpp:65-73]()
- [src/hybrid/session.cpp:184-184]()
- [src/hybrid/emu_driver.hpp:28-28]()
- [src/hybrid/program_model.hpp:19-19]()
- [src/hybrid/emu_driver.hpp:18-18]()
- [src/hybrid/emu_driver.hpp:32-48]()
- [src/hybrid/emu_driver.hpp:97-107]()
- [src/hybrid/emu_driver.hpp:119-134]()
- [src/hybrid/emu_driver.hpp:183-215]()
- [src/hybrid/evidence.hpp:225-225]()
- [src/hybrid/z3_bridge.cpp:38-59]()

## Runtime String Recovery

The `native_read_strings` functionality focuses on identifying and recovering strings that are dynamically generated or decrypted at runtime. This is a common obfuscation technique where strings are not present in their cleartext form in the static binary. The emulation process captures memory writes (`MemoryBytes`) [src/hybrid/emu_driver.hpp:139-146]() and data accesses (`DataAcc`) [src/hybrid/emu_driver.hpp:97-107]() that can reveal these strings.

The system distinguishes between "consensus runtime strings" and "temporal strings." Consensus strings are those that appear consistently across multiple emulation runs, suggesting a stable, intended value. Temporal strings, on the other hand, are transient values observed at specific points in time during a single run. The `python/chernobog_temporal_strings.py` script and related IDC functions like `chernobog_vm_temporal_strings` [src/vm/ida_native_trace.hpp:33-33]() and `chernobog_vm_temporal_prefix_strings` [src/vm/ida_native_trace.hpp:35-35]() provide tools for inspecting these strings, even when they are interleaved or permuted in memory. The `string_recovery::recover_runtime_utf8_prefix` [src/hybrid/session.cpp:143-143]() function is used to extract printable string previews from raw byte sequences.

For details, see [Runtime String Recovery](#5.3).

Sources:
- [src/hybrid/emu_driver.hpp:139-146]()
- [src/hybrid/emu_driver.hpp:97-107]()
- [src/vm/ida_native_trace.hpp:33-33]()
- [src/vm/ida_native_trace.hpp:35-35]()
- [src/hybrid/session.cpp:143-143]()
- [tests/ida_region_strings_probe.py:1-174]()
- [tests/run_vmp_region_temporal.py:1-158]()

## VM Region Modeling and Temporal State

The `src/vm` module is dedicated to modeling virtual machine (VM) regions within the target binary. This involves understanding the semantics of these regions, capturing native observations during emulation, and tracking temporal state. The `native_region` [src/vm/native_region.hpp:1-1]() and `native_observations` [src/vm/native_observations.hpp:1-1]() components are key here.

The `ida_regions.hpp` [src/vm/ida_regions.hpp:1-1]() and `ida_native_trace.hpp` [src/vm/ida_native_trace.hpp:1-1]() files define the interface for interacting with IDA's representation of these regions and for tracing native execution within them. This includes functions like `trace_native_region` [src/vm/ida_native_trace.hpp:8-8]() and `trace_native_candidate_region` [src/vm/ida_native_trace.hpp:9-9](). The system also provides mechanisms for handling undefined behavior (`native_undefined.hpp` [src/vm/native_undefined.hpp:1-1]()) and managing native extension quotas. The temporal state refers to how the VM's internal state evolves over time, which is crucial for understanding complex obfuscation schemes. The VM GUI bindings allow for visual inspection of these regions and their temporal state within IDA.

For details, see [VM Region Modeling and Temporal State](#5.4).

Sources:
- [src/vm/native_region.hpp:1-1]()
- [src/vm/native_observations.hpp:1-1]()
- [src/vm/ida_regions.hpp:1-1]()
- [src/vm/ida_native_trace.hpp:1-1]()
- [src/vm/ida_native_trace.hpp:8-8]()
- [src/vm/ida_native_trace.hpp:9-9]()
- [src/vm/native_undefined.hpp:1-1]()

## Native Runtime Shadowing and Checkpoints

Native runtime shadowing involves creating a "shadow" trace of the program's execution, capturing every instruction, memory access, and register state change. This detailed trace can then be used for various analyses, including identifying self-modifying code (`self_modifying_ranges`) [src/hybrid/evidence.hpp:158-158]() and understanding complex control flow.

Checkpoints are critical for efficient analysis. Branch checkpoints allow the emulator to save and restore state at conditional branches, enabling exploration of different execution paths without re-emulating from the beginning. Owned-call checkpoints are similar, focusing on saving state before and after calls to functions whose behavior is either known or can be summarized. The system can also leverage external oracles like `lldb` or `qemu` to provide ground truth for specific execution scenarios, enhancing the accuracy and completeness of the shadow traces. Functions like `trace_native_candidate_shadow` [src/vm/ida_native_trace.hpp:12-12]() and `trace_native_candidate_shadow_checkpoint` [src/vm/ida_native_trace.hpp:20-20]() are used to manage these shadow traces and checkpoints.

For details, see [Native Runtime Shadowing and Checkpoints](#5.5).

Sources:
- [src/hybrid/evidence.hpp:158-158]()
- [src/vm/ida_native_trace.hpp:12-12]()
- [src/vm/ida_native_trace.hpp:20-20]()

---

# Page: Emulation Driver and Program Model

# Emulation Driver and Program Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_NATIVE_BRANCH_CHECKPOINT.md](docs/VMP_NATIVE_BRANCH_CHECKPOINT.md)
- [docs/VMP_NATIVE_BRANCH_CHECKPOINT_EVIDENCE.json](docs/VMP_NATIVE_BRANCH_CHECKPOINT_EVIDENCE.json)
- [python/chernobog_temporal_strings.py](python/chernobog_temporal_strings.py)
- [src/hybrid/abi_policy.cpp](src/hybrid/abi_policy.cpp)
- [src/hybrid/call_summary.cpp](src/hybrid/call_summary.cpp)
- [src/hybrid/emu_driver.cpp](src/hybrid/emu_driver.cpp)
- [src/hybrid/emu_driver.hpp](src/hybrid/emu_driver.hpp)
- [src/hybrid/emu_input.hpp](src/hybrid/emu_input.hpp)
- [src/hybrid/program_model.cpp](src/hybrid/program_model.cpp)
- [src/hybrid/program_model.hpp](src/hybrid/program_model.hpp)
- [src/hybrid/program_model_core.cpp](src/hybrid/program_model_core.cpp)
- [src/hybrid/smir_analysis.cpp](src/hybrid/smir_analysis.cpp)
- [src/hybrid/static_analysis.cpp](src/hybrid/static_analysis.cpp)
- [src/plugin/idc_api.cpp](src/plugin/idc_api.cpp)
- [src/vm/ida_native_trace.cpp](src/vm/ida_native_trace.cpp)
- [src/vm/ida_native_trace.hpp](src/vm/ida_native_trace.hpp)
- [tests/PROGRAM_MODEL_BENCHMARK.md](tests/PROGRAM_MODEL_BENCHMARK.md)
- [tests/STATIC_ANALYSIS_BUDGET.md](tests/STATIC_ANALYSIS_BUDGET.md)
- [tests/hybrid_tests.cpp](tests/hybrid_tests.cpp)
- [tests/ida_native_branch_replay_probe.py](tests/ida_native_branch_replay_probe.py)
- [tests/ida_region_strings_probe.py](tests/ida_region_strings_probe.py)
- [tests/ida_region_temporal_probe.py](tests/ida_region_temporal_probe.py)
- [tests/ida_static_budget_probe.py](tests/ida_static_budget_probe.py)
- [tests/morok_qemu_packed_branch.py](tests/morok_qemu_packed_branch.py)
- [tests/morok_qemu_packed_long_path.py](tests/morok_qemu_packed_long_path.py)
- [tests/program_model_tests.cpp](tests/program_model_tests.cpp)
- [tests/run_vmp_region_temporal.py](tests/run_vmp_region_temporal.py)
- [tests/static_analysis/budget_fixture.c](tests/static_analysis/budget_fixture.c)
- [tests/static_analysis_ida_stub.hpp](tests/static_analysis_ida_stub.hpp)
- [tests/static_analysis_tests.cpp](tests/static_analysis_tests.cpp)

</details>



This page details the emulation driver (`EmuDriver`), the program model (`ProgramImage`), and related components that facilitate hybrid analysis within Chernobog. The `EmuDriver` leverages the `rax` emulation framework to execute portions of the analyzed binary, collecting dynamic evidence such as control-flow transfers, data accesses, and register states. The `ProgramImage` provides an IDA-independent, plain-data snapshot of the target binary's memory layout and function information, enabling the emulation to run without direct interaction with the IDA database. This page also covers `emu_input` for specifying initial emulation states, `abi_policy` for handling calling conventions, `call_summary` for modeling external functions, and static analysis budgets for controlling emulation depth.

## Program Model (`ProgramImage`)

The `ProgramImage` [src/hybrid/program_model.hpp:155-194]() is a crucial data structure that encapsulates the necessary information about the target binary for emulation, independent of IDA Pro. This allows the emulation engine to operate in a separate, IDA-free environment, improving performance and isolation.

A `ProgramImage` contains:
*   `arch`: The architecture of the binary (e.g., `X86_64`, `ARM64`) [src/hybrid/program_model.hpp:25-36]().
*   `big_endian`: A boolean indicating endianness [src/hybrid/program_model.hpp:157]().
*   `lo`, `hi`: The minimum and maximum addresses covered by the image's segments [src/hybrid/program_model.hpp:158-159]().
*   `segs`: A vector of `SegImage` objects, representing the memory segments of the binary [src/hybrid/program_model.hpp:162](). These are sorted by start address and do not overlap [src/hybrid/program_model.hpp:161]().
*   `entries`: A vector of `FuncRange` objects, detailing the functions to be emulated [src/hybrid/program_model.hpp:163]().
*   `content_hash`: A rebase-stable hash of the segment topology, permissions, initialized-byte state, and bytes [src/hybrid/program_model.hpp:167-168](). This is used to invalidate cached emulation results when the code or relevant global data changes.
*   `generation`: A monotonic snapshot generation counter [src/hybrid/program_model.hpp:172]().

The `SegImage` structure [src/hybrid/program_model.hpp:77-86]() describes a single memory segment, including its start and end addresses, permissions (`perm`), bitness, kind (`NORMAL` or `EXTERNAL`), raw bytes, and a mask indicating which bytes are initialized.

The `FuncRange` structure [src/hybrid/program_model.hpp:132-149]() represents a function, including its entry point (`start`), end address (`end`), a list of `FuncChunk` objects (for non-contiguous functions), entry mode (`HybridEntryMode`), and a `HybridFunctionProfile` [src/hybrid/program_model.hpp:100-111]() that describes its calling convention and name. Each `FuncRange` also has a `byte_hash` [src/hybrid/program_model.hpp:142]() for content-based identity and a `generation` [src/hybrid/program_model.hpp:147]() to track changes.

The `program_model_core.cpp` [src/hybrid/program_model_core.cpp]() file provides IDA-free utilities for querying and hashing `ProgramImage` objects, ensuring that the emulation logic can use the same model implementation as the plugin without linking IDA SDK headers.

### Program Model Data Flow

The `ProgramImage` is constructed on the IDA main thread by reading the IDA database. This process extracts information about segments, functions, and their contents, converting IDA-specific types into the generic `ProgramImage` structures. Once constructed, the `ProgramImage` is passed to the `EmuDriver` for emulation.

```mermaid
graph TD
    A[IDA Database] --> B{Program Model Construction};
    B --> C[ProgramImage];
    C --> D[EmuDriver];
    D --> E[rax Emulation Engine];
    E --> F[Emulation Events (ExecEdge, DataAcc, StatePoint)];

    subgraph "IDA Main Thread"
        A
        B
    end

    subgraph "Emulation Thread (IDA-free)"
        C
        D
        E
        F
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Program Model Data Flow**

Sources:
*   [src/hybrid/program_model.hpp:25-36]()
*   [src/hybrid/program_model.hpp:77-86]()
*   [src/hybrid/program_model.hpp:100-111]()
*   [src/hybrid/program_model.hpp:132-149]()
*   [src/hybrid/program_model.hpp:155-194]()
*   [src/hybrid/program_model_core.cpp]()

## Emulation Driver (`EmuDriver`)

The `EmuDriver` [src/hybrid/emu_driver.hpp:10-26]() is the core component responsible for orchestrating the emulation process using the `rax` engine. It takes a `ProgramImage` and an `EmuInput` to simulate the execution of a function or code region, collecting various `EmuEvents` [src/hybrid/emu_driver.hpp:160-180]() as evidence.

Key aspects of the `EmuDriver` implementation [src/hybrid/emu_driver.cpp:1-16]() include:
*   **Image Mirroring**: The analyzed image is mirrored into guest memory once.
*   **Isolated Runs**: Each emulation run starts from a clean state. `rax` context snapshots are used to capture the initial image, stack, and registers, which are then restored before each run to prevent contamination from previous runs.
*   **Stack Setup**: A plausible scratch stack is set up for each function, with a sentinel return address at the top.
*   **Hooks**: Various hooks are installed to record emulation events:
    *   **Code Hook**: Records selected-function Program Counters (PCs) and control transfer targets (indirect calls/jumps, jump-table targets). It stops emulation if an unmodeled out-of-function target is executed.
    *   **Memory Hook**: Records data reads and writes, generating computed data references.
    *   **Invalid Hook**: Absorbs faults, ensuring that bad execution paths terminate cleanly without crashing the emulator.
*   **Budgeting**: Emulation runs are bounded by an instruction count and a wall-clock timeout to prevent infinite loops or excessive execution time.

The `EmuDriver::emulate_from` method is the primary entry point for starting an emulation run. It takes a `ProgramImage`, a starting address, an `EmuInput`, and a `HybridConfig` [tests/hybrid_tests.cpp:166-174]() to configure the emulation.

### Emulation Events

The `EmuDriver` collects several types of events during emulation, stored in an `EmuEvents` structure [src/hybrid/emu_driver.hpp:160-180]():
*   `ExecEdge`: Represents a taken control transfer (e.g., call, jump, return) [src/hybrid/emu_driver.hpp:32-48]().
*   `ExecPoint`: Records bounded, ordered execution observations, including PC and sequence number [src/hybrid/emu_driver.hpp:50-59]().
*   `DataAcc`: Describes a data memory access (read or write), including the source instruction, address, value, size, and scope [src/hybrid/emu_driver.hpp:96-107]().
*   `StatePoint`: Captures register states immediately after a non-fallthrough transfer, useful for call arguments and dispatcher states [src/hybrid/emu_driver.hpp:116-134]().
*   `MemoryBytes`: Stores the final bytes for a range written during the run, enabling reconstruction of runtime strings or decrypted buffers [src/hybrid/emu_driver.hpp:138-146]().
*   `ConsumedImageRange`: Records immutable-image bytes consumed as data, including those read by bounded call summaries [src/hybrid/emu_driver.hpp:152-158]().
*   `AllocationLifetime`: Tracks memory allocations and deallocations.
*   `UseSnapshot`: Captures snapshots of memory regions at specific points.
*   `exec_pcs`: A set of distinct instruction addresses executed during the run, used for opaque-predicate and dead-branch analysis [src/hybrid/emu_driver.hpp:173-175]().

These events are then processed to generate `EmuOutcome` [src/hybrid/emu_driver.hpp:183-215](), which summarizes the emulation run for higher-level analyses.

```mermaid
graph TD
    A[ProgramImage] --> B[EmuDriver::emulate_from];
    C[EmuInput] --> B;
    D[HybridConfig] --> B;
    B --> E[rax Emulation Engine];
    E -- "Code Hook" --> F[ExecEdge];
    E -- "Memory Hook" --> G[DataAcc];
    E -- "State Capture" --> H[StatePoint];
    E -- "Final Memory" --> I[MemoryBytes];
    E -- "Image Reads" --> J[ConsumedImageRange];
    E -- "Allocations" --> K[AllocationLifetime];
    E -- "Use Snapshots" --> L[UseSnapshot];
    E -- "Executed PCs" --> M[exec_pcs];
    F & G & H & I & J & K & L & M --> N[EmuEvents];
    N --> O[EmuOutcome];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: EmuDriver and Event Collection**

Sources:
*   [src/hybrid/emu_driver.cpp:1-16]()
*   [src/hybrid/emu_driver.hpp:10-26]()
*   [src/hybrid/emu_driver.hpp:32-48]()
*   [src/hybrid/emu_driver.hpp:50-59]()
*   [src/hybrid/emu_driver.hpp:96-107]()
*   [src/hybrid/emu_driver.hpp:116-134]()
*   [src/hybrid/emu_driver.hpp:138-146]()
*   [src/hybrid/emu_driver.hpp:152-158]()
*   [src/hybrid/emu_driver.hpp:160-180]()
*   [src/hybrid/emu_driver.hpp:183-215]()
*   [tests/hybrid_tests.cpp:166-174]()

## Emulation Input (`EmuInput`)

The `EmuInput` structure [src/hybrid/emu_input.hpp:16-68]() defines the explicit entry state for a single emulation run. This input allows precise control over the initial conditions of the emulation, which is crucial for testing specific code paths or providing context from static analysis.

Key fields in `EmuInput` include:
*   `native_entry`: An optional `NativeEntryState` [src/hybrid/emu_input.hpp:21-32]() that captures caller-observed x86-64 instruction-entry state, including observed stack pointer, general-purpose registers (GPRs), RFLAGS, and stack contents.
*   `native_objects`: A vector of `NativeObject` [src/hybrid/emu_input.hpp:36-41]() structures, representing explicit scratch objects for native regions. These are not used for ordinary function execution, as they don't imply pointer inference or allocator models.
*   `seed`: A seed value for deterministic behavior [src/hybrid/emu_input.hpp:53]().
*   `run_id`: An identifier for the specific emulation run [src/hybrid/emu_input.hpp:54]().
*   `positional_argument_offset`: Specifies the physical ABI position for `args[0]`. This is particularly relevant for Objective-C solver replays [src/hybrid/emu_input.hpp:58-61]().
*   `args`: A vector of `uint64_t` values representing positional arguments [src/hybrid/emu_input.hpp:62]().
*   `arg_overrides`: A vector of `ArgOverride` [src/hybrid/emu_input.hpp:44-47]() structures to explicitly override specific arguments.
*   `register_overrides`: A vector of `RegisterOverride` [src/hybrid/emu_input.hpp:49-52]() structures to override specific registers, useful for custom calling conventions.
*   `stack_args`: A vector of `uint64_t` values for stack-based arguments [src/hybrid/emu_input.hpp:63]().
*   `stack_arg_offset`: A compatibility field for older requests, indicating the offset for stack arguments [src/hybrid/emu_input.hpp:66-68]().

The `parse_input` function [src/vm/ida_native_trace.cpp:123-198]() is responsible for parsing a JSON string into an `EmuInput` object, handling argument and object definitions.

Sources:
*   [src/hybrid/emu_input.hpp:16-68]()
*   [src/hybrid/emu_input.hpp:21-32]()
*   [src/hybrid/emu_input.hpp:36-41]()
*   [src/hybrid/emu_input.hpp:44-47]()
*   [src/hybrid/emu_input.hpp:49-52]()
*   [src/hybrid/emu_input.hpp:53]()
*   [src/hybrid/emu_input.hpp:54]()
*   [src/hybrid/emu_input.hpp:58-61]()
*   [src/hybrid/emu_input.hpp:62]()
*   [src/hybrid/emu_input.hpp:63]()
*   [src/hybrid/emu_input.hpp:66-68]()
*   [src/vm/ida_native_trace.cpp:123-198]()

## ABI Policy (`abi_policy`)

The `abi_policy` component [tests/hybrid_tests.cpp:1]() defines how function arguments are passed and return values are handled according to different Application Binary Interfaces (ABIs). This is crucial for correctly setting up the initial state for emulation and interpreting the results.

The `abi_policy` is used by the `EmuDriver` to:
*   Determine which registers are used for arguments.
*   Calculate the stack layout for arguments.
*   Identify the return value register.

This policy ensures that the emulation accurately reflects the calling conventions of the target architecture and compiler.

Sources:
*   [tests/hybrid_tests.cpp:1]()

## Call Summaries (`call_summary_policy`)

Call summaries [src/hybrid/emu_driver.hpp:61-89]() provide a mechanism to model the behavior of external or library functions without actually emulating their full execution. This is particularly useful for functions like `memcpy`, `memset`, `strlen`, or memory allocation routines, which have well-defined side effects but might be too complex or time-consuming to emulate fully.

The `EmuDriver` uses a list of `EmuCallSummary` objects [src/hybrid/emu_driver.hpp:86-90]() to identify and apply predefined behaviors when a call to a summarized function is encountered. This allows the emulation to proceed efficiently while still accounting for the effects of these common functions.

Examples of summarized functions include:
*   `MEMCPY`, `MEMMOVE`, `MEMSET`
*   `STRCPY`, `STRNCPY`, `STRLEN`, `STRCMP`, `STRNLEN`
*   `ALLOCATE`, `CALLOCATE`, `DEALLOCATE`
*   `TERMINATE`
*   `RETURN_ARG0`, `RETURN_ZERO`
*   `STORE_POINTER_ARG1`
*   `ALLOCATE_OBJECT`
*   `RANDOM_U32`, `RANDOM_UNIFORM`
*   `MEMCHR`

Sources:
*   [src/hybrid/emu_driver.hpp:61-89]()
*   [src/hybrid/emu_driver.hpp:86-90]()

## Static Analysis Budgets

Static analysis budgets are used to control the resources consumed by various analysis passes, including emulation. These budgets prevent analyses from running indefinitely or consuming excessive memory, ensuring that the plugin remains responsive and efficient.

For emulation, budgets typically include:
*   `max_insns`: The maximum number of instructions to emulate in a single run [tests/hybrid_tests.cpp:169]().
*   `timeout_ms`: A wall-clock timeout in milliseconds for each emulation run [tests/hybrid_tests.cpp:170]().

These budgets are part of the `HybridConfig` [tests/hybrid_tests.cpp:166-174]() and are passed to the `EmuDriver` to enforce limits on emulation depth and duration. If a budget is exceeded, the emulation run is terminated, and the `EmuOutcome` will indicate the reason for the stop.

Sources:
*   [tests/hybrid_tests.cpp:166-174]()
*   [tests/hybrid_tests.cpp:169]()
*   [tests/hybrid_tests.cpp:170]()

---

# Page: Evidence Model and Views

# 5.2. Evidence Model and Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_COMPLETED_READ_PREFIX.md](docs/VMP_COMPLETED_READ_PREFIX.md)
- [docs/VMP_COMPLETED_READ_PREFIX_EVIDENCE.json](docs/VMP_COMPLETED_READ_PREFIX_EVIDENCE.json)
- [docs/VMP_CONDITION_DIAGNOSTICS.md](docs/VMP_CONDITION_DIAGNOSTICS.md)
- [docs/VMP_CONDITION_DIAGNOSTICS_EVIDENCE.json](docs/VMP_CONDITION_DIAGNOSTICS_EVIDENCE.json)
- [docs/VMP_DISJOINT_READ_STRINGS.md](docs/VMP_DISJOINT_READ_STRINGS.md)
- [docs/VMP_DISJOINT_READ_STRINGS_EVIDENCE.json](docs/VMP_DISJOINT_READ_STRINGS_EVIDENCE.json)
- [docs/VMP_SINGLE_READ_CORROBORATION.md](docs/VMP_SINGLE_READ_CORROBORATION.md)
- [docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json](docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json)
- [python/chernobog_evidence.py](python/chernobog_evidence.py)
- [src/hybrid/evidence.cpp](src/hybrid/evidence.cpp)
- [src/hybrid/evidence.hpp](src/hybrid/evidence.hpp)
- [src/hybrid/evidence_view.hpp](src/hybrid/evidence_view.hpp)
- [src/hybrid/native_read_strings.cpp](src/hybrid/native_read_strings.cpp)
- [src/hybrid/session.cpp](src/hybrid/session.cpp)
- [src/hybrid/z3_bridge.cpp](src/hybrid/z3_bridge.cpp)
- [src/hybrid/z3_bridge.hpp](src/hybrid/z3_bridge.hpp)
- [src/ida_analysis/native_engine.hpp](src/ida_analysis/native_engine.hpp)
- [tests/evidence_tests.cpp](tests/evidence_tests.cpp)
- [tests/ida_condition_diagnostics_gui_probe.py](tests/ida_condition_diagnostics_gui_probe.py)
- [tests/ida_condition_diagnostics_probe.py](tests/ida_condition_diagnostics_probe.py)
- [tests/ida_disjoint_string_probe.py](tests/ida_disjoint_string_probe.py)
- [tests/vmp_native/native_disjoint_strings.c](tests/vmp_native/native_disjoint_strings.c)

</details>



This page details the `TargetEvidence` model, its associated views, and how it's used to represent and interact with emulation results within Chernobog. It covers the `TargetEvidence` structure, the `Session` management for emulation, the `z3_bridge` for integrating Z3 models, the `project_evidence_view` for UI presentation, JSON serialization, and the Python evidence viewer.

## TargetEvidence

The `TargetEvidence` structure [src/hybrid/evidence.hpp:224-227]() is the core data model for storing observations gathered during hybrid analysis. It encapsulates all information related to a specific function's emulation and static analysis.

```mermaid
graph TD
    subgraph "TargetEvidence [src/hybrid/evidence.hpp]"
        TE[TargetEvidence] --> EP[EvidenceProvenance]
        TE --> HA[HybridArch]
        TE --> SA[StaticAnalysisResult]
        TE --> EE[EmulationEvents]
        TE --> MC[ModelContract]
        TE --> FCI[FunctionChunkIdentity]
        TE --> CRI[ContextRangeIdentity]
        TE --> ES[EvidenceSummary]
        TE --> EM[HybridEntryMode]
    end

    EP[EvidenceProvenance] --> EP_PRODUCER[EvidenceProducer]
    EP --> EP_PROOF[ProofCharacter]
    EP --> EP_FUNC_START[function_start]
    EP --> EP_FUNC_HASH[function_hash]
    EP --> EP_IMAGE_HASH[image_hash]
    EP --> EP_GENERATION[generation]
    EP --> EP_FOCUS[focus_address]
    EP --> EP_TICKET[ticket]
    EP --> EP_RUN_ID[run_id]
    EP --> EP_SEED[seed]

    SA[StaticAnalysisResult] --> SA_INSTR[instructions]
    EE[EmulationEvents] --> EE_EDGES[edges]
    EE --> EE_ALLOC[allocations]
    EE --> EE_USES[uses]
    MC[ModelContract] --> MC_CALLS[EmuCallSummary]
    FCI[FunctionChunkIdentity] --> FCI_START[start]
    FCI --> FCI_BYTES[bytes]
    FCI --> FCI_MASK[loaded_mask]
    CRI[ContextRangeIdentity] --> CRI_START[start]
    CRI --> CRI_BYTES[bytes]
    CRI --> CRI_MASK[loaded_mask]
    ES[EvidenceSummary] --> ES_STATS[various counters]
```
**Diagram: TargetEvidence Structure**
Sources: [src/hybrid/evidence.hpp:18-227]()

Key components of `TargetEvidence` include:
*   `EvidenceProvenance` [src/hybrid/evidence.hpp:35-46](): Describes the origin and character of the evidence (e.g., `RAX_CONCRETE`, `CONCRETE_WITNESS`).
*   `StaticAnalysisResult`: Contains static instruction decoding and analysis results.
*   `EmulationEvents`: Stores dynamic events observed during emulation, such as execution edges, memory allocations, and data uses.
*   `FunctionChunkIdentity` [src/hybrid/evidence.hpp:208-212](): Represents the byte identity of function chunks, used for freshness checks.
*   `ContextRangeIdentity` [src/hybrid/evidence.hpp:216-221](): Captures the byte identity of memory ranges consumed during emulation, ensuring context-sensitive freshness.
*   `EvidenceSummary` [src/hybrid/evidence.hpp:123-176](): Provides various statistics about the emulation run.

The `hybrid_build_target_evidence` function [src/hybrid/evidence.cpp:61]() is responsible for constructing a `TargetEvidence` object from a `ProgramImage`, `FuncRange`, focus address, static analysis, and emulation results. It captures the byte identity of the function and its context to ensure that the evidence remains valid against potential database modifications. The `capture_identity` template function [src/hybrid/evidence.cpp:104-172]() is used to record the bytes and loaded mask for given memory ranges.

Sources: [src/hybrid/evidence.hpp:18-227](), [src/hybrid/evidence.cpp:61](), [src/hybrid/evidence.cpp:104-172]()

## Sessions

The `Session` class [src/hybrid/session.cpp:184]() manages the lifecycle of hybrid analysis for a specific function. It orchestrates the emulation process, collects results, and publishes `TargetEvidence`.

```mermaid
graph TD
    S[Session] --> S_IMPL[Session::Impl]
    S_IMPL --> HC[HybridConfig]
    S_IMPL --> IMG[ProgramImage]
    S_IMPL --> FR[FuncRange]
    S_IMPL --> SA[StaticAnalysisResult]
    S_IMPL --> CI[ConcreteInput]
    S_IMPL --> MCS[EmuCallSummary]
    S_IMPL --> EJR[EmulationJobResult]
    S_IMPL --> EWP[EmulationWorkerPool]
    S_IMPL --> TE[TargetEvidence]

    S_IMPL -- "timer_callback" --> S_IMPL
    S_IMPL -- "poll" --> S_IMPL
    S_IMPL -- "reset_worker" --> S_IMPL
    S_IMPL -- "start_timer" --> S_IMPL

    S_IMPL -- "action_target_address" --> IDA_API[IDA API]
    S_IMPL -- "printable_preview" --> SR[string_recovery]

    subgraph "IDA API"
        IDA_API[IDA API]
    end
    subgraph "string_recovery"
        SR[string_recovery]
    end
```
**Diagram: Session Class and its Dependencies**
Sources: [src/hybrid/session.cpp:184](), [src/hybrid/session.cpp:185-208]()

Key aspects of `Session` management:
*   **Initialization**: A `Session` is created for a specific function and configured with `HybridConfig` [src/hybrid/session.cpp:189]().
*   **Emulation**: It uses an `EmulationWorkerPool` [src/hybrid/session.cpp:198]() to run emulation jobs.
*   **Result Accumulation**: Emulation results (`EmulationJobResult`) are accumulated over time [src/hybrid/session.cpp:197]().
*   **Evidence Publication**: Once emulation is complete, a `TargetEvidence` object is built and published using `hybrid_publish_evidence` [src/hybrid/z3_bridge.hpp:29]().
*   **Freshness**: The session tracks the `generation` [src/hybrid/session.cpp:190]() of the function and image hashes to determine if the evidence is `fresh` [src/hybrid/z3_bridge.hpp:34]().
*   **Polling**: A timer-based polling mechanism (`timer_callback` [src/hybrid/session.cpp:210]()) is used to check for completed emulation jobs.

The `sessions_mutex` and `sessions` map [src/hybrid/session.cpp:40-50]() manage active sessions, keyed by database ID.

Sources: [src/hybrid/session.cpp:40-50](), [src/hybrid/session.cpp:184](), [src/hybrid/session.cpp:185-208](), [src/hybrid/session.cpp:210](), [src/hybrid/z3_bridge.hpp:29](), [src/hybrid/z3_bridge.hpp:34]()

## z3_bridge

The `z3_bridge` [src/hybrid/z3_bridge.hpp:1-138]() module provides an interface between the `TargetEvidence` collected by the hybrid analysis engine and Z3-based verification. It allows Z3 to query for concrete execution traces and predicate inputs.

```mermaid
graph TD
    Z3B[z3_bridge] --> TE[TargetEvidence]
    Z3B --> HFC[HybridFunctionProfile]
    Z3B --> FCI[FunctionChunkIdentity]
    Z3B --> IRC[IdentityComparison]
    Z3B --> Z3CR[Z3ConcreteRegisterInput]
    Z3B --> Z3CP[Z3ConcretePredicateInput]
    Z3B --> HOTC[HybridObservedTargetCandidate]
    Z3B --> Z3MR[Z3ModelReplayRequest]
    Z3B --> HBE[HybridBranchCheck]

    Z3B -- "registry_evidence" --> REG[Registry]
    Z3B -- "current_entry_mode" --> IDA_API[IDA API]
    Z3B -- "byte_identity_matches" --> IDA_API
    Z3B -- "current_function_shape_matches" --> IDA_API
    Z3B -- "hybrid_compare_identity_bytes" --> TE

    subgraph "Registry [src/hybrid/z3_bridge.cpp:37-45]"
        REG[Registry]
        REG --> REG_MUTEX[mutex]
        REG --> REG_EVIDENCE[evidence]
        REG --> REG_INSPECTION[inspection_revisions]
        REG --> REG_PROJECTIONS[deobfuscation_projections]
        REG --> REG_REPLAYS[replays]
    end

    subgraph "IDA API"
        IDA_API[IDA API]
    end
```
**Diagram: z3_bridge Components and Interactions**
Sources: [src/hybrid/z3_bridge.hpp:1-138](), [src/hybrid/z3_bridge.cpp:37-45]()

Key functionalities:
*   **Evidence Publication and Clearing**: `hybrid_publish_evidence` [src/hybrid/z3_bridge.hpp:29]() and `hybrid_clear_evidence` [src/hybrid/z3_bridge.hpp:30]() manage the `TargetEvidence` stored in a global `Registry` [src/hybrid/z3_bridge.cpp:37-45]().
*   **Freshness Checks**: `hybrid_current_evidence_is_fresh` [src/hybrid/z3_bridge.hpp:34]() and `hybrid_evidence_snapshot_is_fresh` [src/hybrid/z3_bridge.hpp:38]() verify if the stored evidence is still valid against the current IDA database state. This involves comparing function bytes and other metadata using `byte_identity_matches` [src/hybrid/z3_bridge.cpp:101-152]() and `current_function_shape_matches` [src/hybrid/z3_bridge.cpp:154-192]().
*   **Branch Claim Checking**: `hybrid_check_current_branch_claim` [src/hybrid/z3_bridge.hpp:82]() allows Z3 to verify conditional branch outcomes against concrete emulation runs. It returns a `HybridBranchCheck` [src/hybrid/z3_bridge.hpp:16-25]() verdict.
*   **Z3 Input Collection**: `hybrid_collect_current_z3_inputs` [src/hybrid/z3_bridge.hpp:104]() extracts concrete register states before a branch instruction, which can be used as inputs for Z3 models.
*   **Indirect Target Candidates**: `hybrid_current_indirect_target_candidates` [src/hybrid/z3_bridge.hpp:118]() provides observed targets for indirect calls/jumps.
*   **Z3 Model Replay**: `hybrid_queue_z3_model_replay` [src/hybrid/z3_bridge.hpp:135]() and `hybrid_take_z3_model_replays` [src/hybrid/z3_bridge.hpp:136]() allow queuing and retrieving `Z3ModelReplayRequest` [src/hybrid/z3_bridge.hpp:126-132]() objects, enabling Z3 to request specific emulation runs.
*   **Deobfuscation Projection**: Functions like `hybrid_begin_deobfuscation_projection` [src/hybrid/z3_bridge.hpp:49]() and `hybrid_seal_deobfuscation_projection` [src/hybrid/z3_bridge.hpp:54]() manage a temporary projection of the evidence for deobfuscation passes, allowing for controlled modifications and re-verification.

Sources: [src/hybrid/z3_bridge.hpp:1-138](), [src/hybrid/z3_bridge.hpp:16-25](), [src/hybrid/z3_bridge.hpp:29](), [src/hybrid/z3_bridge.hpp:30](), [src/hybrid/z3_bridge.hpp:34](), [src/hybrid/z3_bridge.hpp:38](), [src/hybrid/z3_bridge.hpp:49](), [src/hybrid/z3_bridge.hpp:54](), [src/hybrid/z3_bridge.hpp:82](), [src/hybrid/z3_bridge.hpp:104](), [src/hybrid/z3_bridge.hpp:118](), [src/hybrid/z3_bridge.hpp:126-132](), [src/hybrid/z3_bridge.hpp:135](), [src/hybrid/z3_bridge.hpp:136](), [src/hybrid/z3_bridge.cpp:37-45](), [src/hybrid/z3_bridge.cpp:101-152](), [src/hybrid/z3_bridge.cpp:154-192]()

## project_evidence_view

The `project_evidence_view` function [src/hybrid/evidence_view.hpp:42]() transforms a `TargetEvidence` object into a `EvidenceView` [src/hybrid/evidence_view.hpp:13-21]() structure, which is a bounded, read-only projection suitable for display in the IDA Pro UI or for JSON serialization. This view intentionally does not perform database access or proof promotion.

```mermaid
graph TD
    TE[TargetEvidence] -- "project_evidence_view" --> EV[EvidenceView]

    EV --> EV_EDGES[edges]
    EV --> EV_EVENTS[events]
    EV --> EV_LIFETIMES[lifetimes]
    EV --> EV_RUNS[runs]
    EV --> EV_CLAIMS[claims]
    EV --> EV_READ_STREAMS[read_streams]
    EV --> EV_MODEL_BINDINGS[model_bindings]
    EV --> EV_OMITTED[omitted]

    TE --> TE_SA[static_analysis]
    TE --> TE_EVENTS[events]
    TE --> TE_MC[model_contract]

    TE_SA --> SA_INSTR[instructions]
    TE_EVENTS --> EE_EDGES[edges]
    TE_EVENTS --> EE_ALLOC[allocations]
    TE_EVENTS --> EE_USES[uses]
    TE_MC --> MC_BINDINGS[EmuCallSummary]
```
**Diagram: EvidenceView Projection**
Sources: [src/hybrid/evidence_view.hpp:13-21](), [src/hybrid/evidence_view.hpp:42]()

The `EvidenceView` contains vectors of `EvidenceViewRow` (which are `std::map<std::string, std::string>`) for various categories of observations:
*   `edges`: Execution transfers (encoded and observed).
*   `events`: General emulation events (transfers, allocations, uses).
*   `lifetimes`: Memory allocation and deallocation events.
*   `runs`: Summary of emulation runs.
*   `claims`: Branch claim checks.
*   `read_streams`: Information about string reads.
*   `model_bindings`: Details of modeled external calls.
*   `omitted`: Counts of events that exceeded display limits.

The projection applies limits (e.g., `edge_limit`, `event_limit`) to prevent overwhelming the UI with too much data [src/hybrid/evidence_view.hpp:15-18](). Helper functions like `view_hex` [src/hybrid/evidence_view.hpp:23]() and `view_bytes` [src/hybrid/evidence_view.hpp:30]() format data for display.

Sources: [src/hybrid/evidence_view.hpp:13-21](), [src/hybrid/evidence_view.hpp:15-18](), [src/hybrid/evidence_view.hpp:23](), [src/hybrid/evidence_view.hpp:30](), [src/hybrid/evidence_view.hpp:42]()

## JSON Serialization

The `TargetEvidence` and `EvidenceView` objects are designed to be easily serializable to JSON. This is crucial for communication with the Python scripting API and for generating evidence documents. The `inspection_json.hpp` header [src/hybrid/evidence_view.hpp:3]() provides utilities for this.

The Python `chernobog_evidence.py` module [python/chernobog_evidence.py:1-2313]() uses `json.loads` to parse the JSON output from IDC functions that return evidence data. For example, `api` [python/chernobog_evidence.py:25-30]() and `temporal_vm_api` [python/chernobog_evidence.py:48-60]() directly parse JSON strings returned by IDC.

```mermaid
graph TD
    TE[TargetEvidence] -- "C++ Serialization" --> JSON_TE[JSON (TargetEvidence)]
    EV[EvidenceView] -- "C++ Serialization" --> JSON_EV[JSON (EvidenceView)]

    JSON_TE -- "IDC API Call" --> PYTHON_API[python/chernobog_evidence.py::api]
    JSON_EV -- "IDC API Call" --> PYTHON_API

    PYTHON_API -- "json.loads" --> PYTHON_DICT[Python Dictionary]
```
**Diagram: JSON Serialization Flow**
Sources: [src/hybrid/evidence_view.hpp:3](), [python/chernobog_evidence.py:25-30](), [python/chernobog_evidence.py:48-60]()

## Python Evidence Viewer

The `python/chernobog_evidence.py` module [python/chernobog_evidence.py:1-2313]() provides a Python API for interacting with the evidence model from within IDA Pro. It acts as a companion to the C++ plugin, allowing users to inspect linked instruction-flow, event/lifetime, and claim information.

```mermaid
graph TD
    IDA_UI[IDA Pro UI] -- "User Action" --> PYTHON_ACTIONS[chernobog:evidence_view, etc.]
    PYTHON_ACTIONS --> PYTHON_API_CALLS[python/chernobog_evidence.py::api, etc.]

    PYTHON_API_CALLS -- "eval_idc_expr" --> IDC_FUNCTIONS[chernobog_evidence_view, etc.]
    IDC_FUNCTIONS -- "C++ Plugin" --> TE[TargetEvidence]
    IDC_FUNCTIONS -- "C++ Plugin" --> EV[EvidenceView]

    TE -- "C++ Serialization" --> JSON_DATA[JSON Data]
    EV -- "C++ Serialization" --> JSON_DATA

    JSON_DATA -- "json.loads" --> PYTHON_DICT[Python Dictionary]
    PYTHON_DICT -- "Processing" --> IDA_UI_DISPLAY[IDA Pro UI Display]
```
**Diagram: Python Evidence Viewer Interaction**
Sources: [python/chernobog_evidence.py:1-2313](), [python/chernobog_evidence.py:25-30]()

Key functions and concepts in the Python module:
*   `api(name, ea)` [python/chernobog_evidence.py:25-30](): A generic function to call IDC API functions and parse their JSON output.
*   `shadow_use_api(...)` [python/chernobog_evidence.py:33-46](): Used for explicit ephemeral queries related to shadow call-use.
*   `temporal_vm_api(...)` [python/chernobog_evidence.py:48-60](): For explicit native captures and temporal VM traces.
*   `suggested_temporal_bindings()` [python/chernobog_evidence.py:63-93](): Offers import names for common functions (e.g., `malloc`, `memcpy`) to be used as model bindings.
*   `temporal_candidate_source_rows(snapshot)` [python/chernobog_evidence.py:96-114](): Extracts instruction sites from native VM candidates and observations for freshness checks.
*   `matching_temporal_sources(snapshot, source_rows=None)` [python/chernobog_evidence.py:117-126](): Checks if candidate source bytes match the current database state without refreshing captured runtime claims.
*   `matching_events(...)` [python/chernobog_evidence.py:137-151](): Filters events from a snapshot based on site, run, allocation, or time interval.
*   `current_snapshot(snapshot, state)` [python/chernobog_evidence.py:154-161](): Determines if a given snapshot is current and fresh.
*   `current_native_publications(snapshot, state)` [python/chernobog_evidence.py:164-179](): Compares native publications for exact record matching.
*   `matching_condition_sources(snapshot)` [python/chernobog_evidence.py:182-193](): Identifies source locations for conditional branches.

The Python module leverages IDA's `ida_expr` module to execute IDC functions (e.g., `chernobog_evidence_view`) and retrieve JSON-formatted results. This allows for dynamic inspection and analysis of the collected evidence.

Sources: [python/chernobog_evidence.py:1-2313](), [python/chernobog_evidence.py:25-30](), [python/chernobog_evidence.py:33-46](), [python/chernobog_evidence.py:48-60](), [python/chernobog_evidence.py:63-93](), [python/chernobog_evidence.py:96-114](), [python/chernobog_evidence.py:117-126](), [python/chernobog_evidence.py:137-151](), [python/chernobog_evidence.py:154-161](), [python/chernobog_evidence.py:164-179](), [python/chernobog_evidence.py:182-193]()

---

# Page: Runtime String Recovery

# Runtime String Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_BOUNDED_STRING_MEMORY.md](docs/VMP_BOUNDED_STRING_MEMORY.md)
- [docs/VMP_BOUNDED_STRING_MEMORY_EVIDENCE.json](docs/VMP_BOUNDED_STRING_MEMORY_EVIDENCE.json)
- [docs/VMP_COMPLETED_READ_PREFIX.md](docs/VMP_COMPLETED_READ_PREFIX.md)
- [docs/VMP_COMPLETED_READ_PREFIX_EVIDENCE.json](docs/VMP_COMPLETED_READ_PREFIX_EVIDENCE.json)
- [docs/VMP_DISJOINT_READ_STRINGS.md](docs/VMP_DISJOINT_READ_STRINGS.md)
- [docs/VMP_DISJOINT_READ_STRINGS_EVIDENCE.json](docs/VMP_DISJOINT_READ_STRINGS_EVIDENCE.json)
- [docs/VMP_HEAP_WRITE_STREAMS.md](docs/VMP_HEAP_WRITE_STREAMS.md)
- [docs/VMP_HEAP_WRITE_STREAMS_EVIDENCE.json](docs/VMP_HEAP_WRITE_STREAMS_EVIDENCE.json)
- [docs/VMP_INTERLEAVED_READS.md](docs/VMP_INTERLEAVED_READS.md)
- [docs/VMP_INTERLEAVED_READS_EVIDENCE.json](docs/VMP_INTERLEAVED_READS_EVIDENCE.json)
- [docs/VMP_PERMUTED_READ_STREAMS.md](docs/VMP_PERMUTED_READ_STREAMS.md)
- [docs/VMP_PERMUTED_READ_STREAMS_EVIDENCE.json](docs/VMP_PERMUTED_READ_STREAMS_EVIDENCE.json)
- [docs/VMP_SAME_OBJECT_WRITE_STREAMS.md](docs/VMP_SAME_OBJECT_WRITE_STREAMS.md)
- [docs/VMP_SAME_OBJECT_WRITE_STREAMS_EVIDENCE.json](docs/VMP_SAME_OBJECT_WRITE_STREAMS_EVIDENCE.json)
- [docs/VMP_SINGLE_READ_CORROBORATION.md](docs/VMP_SINGLE_READ_CORROBORATION.md)
- [docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json](docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json)
- [docs/VMP_USE_SNAPSHOTS.md](docs/VMP_USE_SNAPSHOTS.md)
- [docs/VMP_USE_SNAPSHOTS_EVIDENCE.json](docs/VMP_USE_SNAPSHOTS_EVIDENCE.json)
- [docs/VMP_VARIABLE_READ_ORDER_EVIDENCE.json](docs/VMP_VARIABLE_READ_ORDER_EVIDENCE.json)
- [src/hybrid/evidence_view.hpp](src/hybrid/evidence_view.hpp)
- [src/hybrid/native_read_strings.cpp](src/hybrid/native_read_strings.cpp)
- [tests/evidence_tests.cpp](tests/evidence_tests.cpp)
- [tests/ida_disjoint_string_probe.py](tests/ida_disjoint_string_probe.py)
- [tests/ida_heap_write_strings_probe.py](tests/ida_heap_write_strings_probe.py)
- [tests/ida_native_read_strings_probe.py](tests/ida_native_read_strings_probe.py)
- [tests/ida_permuted_read_stream_probe.py](tests/ida_permuted_read_stream_probe.py)
- [tests/ida_permuted_variable_probe.py](tests/ida_permuted_variable_probe.py)
- [tests/ida_same_object_write_stream_probe.py](tests/ida_same_object_write_stream_probe.py)
- [tests/run_native_use_snapshots.py](tests/run_native_use_snapshots.py)
- [tests/score_native_edge_benchmark_v3.py](tests/score_native_edge_benchmark_v3.py)
- [tests/vmp_native/native_disjoint_strings.c](tests/vmp_native/native_disjoint_strings.c)
- [tests/vmp_native/native_interleaved_strings.c](tests/vmp_native/native_interleaved_strings.c)
- [tests/vmp_native/native_permuted_strings.c](tests/vmp_native/native_permuted_strings.c)
- [tests/vmp_native/native_permuted_variable.c](tests/vmp_native/native_permuted_variable.c)
- [tests/vmp_native/native_snapshot_strings.c](tests/vmp_native/native_snapshot_strings.c)

</details>



This page details the mechanisms for recovering strings at runtime within the Chernobog framework. It covers how `native_read_strings` [src/hybrid/native_read_strings.cpp]() identifies and reconstructs strings from observed memory accesses during emulation. The focus is on consensus runtime/use strings, temporal strings, and handling complex memory access patterns such as interleaved, permuted, and heap write streams, as well as disjoint reads.

## Overview of String Recovery

Chernobog's string recovery aims to identify and reconstruct meaningful string data that is accessed during the emulation of a target binary. This is crucial for deobfuscating binaries that might encrypt or dynamically construct strings at runtime. The process relies on `UseSnapshot` objects, which capture details about memory accesses during emulation [src/hybrid/native_read_strings.cpp:19-20](). These snapshots are then analyzed to identify sequences of reads that form coherent strings.

The core logic resides in `src/hybrid/native_read_strings.cpp` and is exposed to the IDA Pro plugin through IDC functions like `chernobog_rax_use_string_count` and `chernobog_rax_use_string` [tests/ida_disjoint_string_probe.py:78-81](). The results are presented in the `EvidenceView` [src/hybrid/evidence_view.hpp:13-21]() which can be serialized to JSON for inspection [tests/ida_disjoint_string_probe.py:113]().

### Key Concepts

*   **`UseSnapshot`**: A record of a memory access during emulation, including address, size, value, and context [src/hybrid/native_read_strings.cpp:19-20]().
*   **Temporal Strings**: Strings reconstructed from a sequence of `UseSnapshot`s, ordered by their execution sequence.
*   **Consensus Strings**: Strings that are consistently observed across multiple emulation runs, indicating a stable and reliable value.
*   **Disjoint Reads**: Reads that access different parts of a memory region, potentially forming multiple strings within a single allocation [docs/VMP_DISJOINT_READ_STRINGS.md:8-16]().
*   **Interleaved/Permuted Reads**: Reads that access bytes of a string out of sequential address order [docs/VMP_PERMUTED_READ_STREAMS.md:3-5](), or interleaved with reads from other data [docs/VMP_INTERLEAVED_READS.md:8-9]().
*   **Heap Write Streams**: Handling of writes to heap memory, which can act as barriers or modify string data [docs/VMP_HEAP_WRITE_STREAMS.md:7-11]().

Sources:
* [src/hybrid/native_read_strings.cpp:19-20]()
* [src/hybrid/native_read_strings.cpp]()
* [src/hybrid/evidence_view.hpp:13-21]()
* [tests/ida_disjoint_string_probe.py:78-81]()
* [tests/ida_disjoint_string_probe.py:113]()
* [docs/VMP_DISJOINT_READ_STRINGS.md:8-16]()
* [docs/VMP_PERMUTED_READ_STREAMS.md:3-5]()
* [docs/VMP_INTERLEAVED_READS.md:8-9]()
* [docs/VMP_HEAP_WRITE_STREAMS.md:7-11]()

## Data Flow and Processing

The string recovery process begins with the collection of `UseSnapshot`s during emulation. These snapshots are then fed into the `native_read_strings` logic.

### String Recovery Data Flow
```mermaid
graph TD
    A[Emulation] --> B{Collect UseSnapshots};
    B --> C[Filter Valid Objects];
    C --> D[Filter Valid Reads/Arguments];
    D --> E{Group Snapshots into Streams};
    E --> F{Handle Intervening Writes/Barriers};
    F --> G{Reconstruct String Value};
    G --> H{Validate String Properties};
    H --> I{Consensus Across Runs};
    I --> J[Publish Recovered Strings];

    subgraph "Key Functions/Structures"
        C -- "valid_object()" --> D;
        D -- "valid_read(), valid_argument()" --> E;
        E -- "uninterrupted()" --> F;
        G -- "Stream::value" --> H;
        I -- "Key (semantic_key, Shape)" --> J;
    end

    subgraph "Data Structures"
        UseSnapshot;
        Records;
        Stream;
        PermutedGroup;
    end
```
Sources:
* [src/hybrid/native_read_strings.cpp:49-134]()
* [src/hybrid/native_read_strings.cpp:136-169]()
* [src/hybrid/native_read_strings.cpp:17-31]()

### `UseSnapshot` Validation

Before processing, each `UseSnapshot` undergoes validation to ensure it represents a meaningful memory access.

*   **`valid_object`**: Checks if the `UseSnapshot` refers to a valid, live object within the emulated program's memory model. This includes verifying the `DataScope` (HEAP, STACK, IMAGE), allocation ID, generation, and address bounds [src/hybrid/native_read_strings.cpp:49-73]().
*   **`valid_read`**: Validates that the snapshot corresponds to an executed memory read, checking against `RAX_MEM_READ` events and ensuring byte consistency [src/hybrid/native_read_strings.cpp:75-97]().
*   **`valid_argument`**: Checks if the snapshot is a modeled argument to a known function (e.g., `strlen`, `memcpy`) and verifies its context and call site [src/hybrid/native_read_strings.cpp:99-134]().

Sources:
* [src/hybrid/native_read_strings.cpp:49-73]()
* [src/hybrid/native_read_strings.cpp:75-97]()
* [src/hybrid/native_read_strings.cpp:99-134]()

### Stream Formation and Interruption

Valid `UseSnapshot`s are grouped into `Stream` objects [src/hybrid/native_read_strings.cpp:17-22](). A `Stream` represents a potential string being formed by a sequence of reads.

*   **`uninterrupted`**: This function is critical for determining the continuity of a stream. It checks for intervening barriers (e.g., global barriers, allocation/release events) or writes that might invalidate the stream [src/hybrid/native_read_strings.cpp:136-169](). For heap allocations, writes to disjoint memory regions within the same allocation might be admissible, but overlapping writes will interrupt the stream [docs/VMP_HEAP_WRITE_STREAMS.md:20-22]().

Sources:
* [src/hybrid/native_read_strings.cpp:17-22]()
* [src/hybrid/native_read_strings.cpp:136-169]()
* [docs/VMP_HEAP_WRITE_STREAMS.md:20-22]()

### Handling Complex Read Patterns

Chernobog is designed to handle various complex read patterns:

*   **Interleaved Reads**: The system can retain independent pending streams even when reads from different buffers are interleaved [docs/VMP_INTERLEAVED_READS.md:13-14]().
*   **Permuted Reads**: When bytes of a string are read out of address order, the system reconstructs the string by sorting the captured bytes by address for UTF-8 validation [docs/VMP_PERMUTED_READ_STREAMS.md:3-5]().
*   **Disjoint Reads**: Multiple independent strings can be recovered from a single heap allocation if they are spatially separated by unobserved bytes and each component is NUL-terminated [docs/VMP_DISJOINT_READ_STRINGS.md:8-16]().

### Consensus and Publication

After streams are formed and validated for individual emulation runs, they are compared across multiple runs to establish consensus. Only strings that exhibit consistent semantic keys, spatial read shapes, and values across all scheduled runs are published [docs/VMP_INTERLEAVED_READS.md:38-39]().

The `EvidenceView` [src/hybrid/evidence_view.hpp:13-21]() provides a structured way to inspect the recovered strings, including details like `first_sequence`, `last_sequence`, `read_count`, and `observations` [tests/ida_disjoint_string_probe.py:87-94]().

Sources:
* [docs/VMP_INTERLEAVED_READS.md:38-39]()
* [src/hybrid/evidence_view.hpp:13-21]()
* [tests/ida_disjoint_string_probe.py:87-94]()

## Code Entities and Their Roles

This section maps the high-level concepts to specific code entities within the Chernobog codebase.

### String Recovery Code Entities
```mermaid
classDiagram
    direction BT
    class UseSnapshot {
        +DataScope scope
        +uint64_t address
        +std::vector<uint8_t> bytes
        +uint64_t sequence
        +UseProducer producer
        +uint64_t allocation_id
        +uint64_t generation
        +uint64_t context
        +uint64_t site
        +uint64_t callee
        +int argument
        +uint8_t model_kind
        +UseCaptureStatus status
        +uint64_t observed_size
        +uint64_t occurrence
        +semantic_key()
    }
    class Records {
        +std::vector<const UseSnapshot*> uses
        +std::vector<const ExecEdge*> transfers
        +bool ambiguous_transfers
        +std::map<uint64_t, const DataAcc*> data
        +std::map<uint64_t, const AllocationLifetime*> objects
        +std::set<uint64_t> barriers
        +std::map<uint64_t, const DataAcc*> attributed_writes
        +size_t snapshot_bytes
    }
    class Stream {
        +UseSnapshot use
        +std::vector<UseSnapshot> parts
        +std::string value
    }
    class PermutedGroup {
        +Stream stream
        +std::map<uint64_t, uint8_t> bytes
        +bool invalid
    }
    class TargetEvidence {
        +events
        +model_contract
        +static_analysis
        +function_identity
        +context_identity
    }
    class EvidenceView {
        +std::vector<EvidenceViewRow> read_streams
        +std::vector<EvidenceViewRow> model_bindings
        +std::map<std::string, size_t> omitted
    }

    UseSnapshot "1" -- "0..*" Records : collected by
    Records "1" -- "0..*" Stream : processed into
    Stream "1" -- "1" PermutedGroup : can be
    TargetEvidence "1" -- "0..*" UseSnapshot : contains
    TargetEvidence "1" -- "1" EvidenceView : projected into

    function valid_object(use, records, context)
    function valid_read(use, records, context)
    function valid_argument(use, records, context, bindings)
    function uninterrupted(stream, sequence, records)
    function hybrid_build_target_evidence(image, function, entry, bindings, inputs, emulation)
    function project_evidence_view(source)

    valid_object -- UseSnapshot
    valid_object -- Records
    valid_read -- UseSnapshot
    valid_read -- Records
    valid_argument -- UseSnapshot
    valid_argument -- Records
    uninterrupted -- Stream
    uninterrupted -- Records
    hybrid_build_target_evidence -- TargetEvidence
    project_evidence_view -- EvidenceView
```
Sources:
* [src/hybrid/native_read_strings.cpp:17-47]()
* [src/hybrid/native_read_strings.cpp:49-73]()
* [src/hybrid/native_read_strings.cpp:75-97]()
* [src/hybrid/native_read_strings.cpp:99-134]()
* [src/hybrid/native_read_strings.cpp:136-169]()
* [src/hybrid/evidence.hpp]()
* [src/hybrid/evidence_view.hpp:13-21]()
* [tests/evidence_tests.cpp:60-61]()
* [src/hybrid/evidence_view.hpp:42]()

### Key Functions and Classes

*   **`UseSnapshot`**: Defined in `src/hybrid/evidence.hpp`, this struct captures the details of a memory access during emulation. It includes the address, size, actual bytes read, sequence number, and context information.
*   **`Records`**: An internal struct in `src/hybrid/native_read_strings.cpp` [src/hybrid/native_read_strings.cpp:37-47]() that aggregates various events from an emulation run, such as `UseSnapshot`s, `ExecEdge`s (execution transfers), `DataAcc` (data accesses), and `AllocationLifetime`s. It serves as the central repository for temporal data during string recovery.
*   **`Stream`**: An internal struct in `src/hybrid/native_read_strings.cpp` [src/hybrid/native_read_strings.cpp:17-22]() representing a candidate string. It holds the initial `UseSnapshot`, a vector of subsequent `UseSnapshot`s forming the string, and the reconstructed `value`.
*   **`PermutedGroup`**: An internal struct in `src/hybrid/native_read_strings.cpp` [src/hybrid/native_read_strings.cpp:23-27]() used specifically for handling permuted reads, storing bytes by address to reconstruct the string in correct order.
*   **`valid_object`**: A helper function [src/hybrid/native_read_strings.cpp:49-73]() that checks if a `UseSnapshot` refers to a valid and live memory object.
*   **`valid_read`**: A helper function [src/hybrid/native_read_strings.cpp:75-97]() that verifies if a `UseSnapshot` is a valid executed read and matches a corresponding `DataAcc` event.
*   **`valid_argument`**: A helper function [src/hybrid/native_read_strings.cpp:99-134]() that validates `UseSnapshot`s that are arguments to modeled functions (e.g., `strlen`, `memcpy`).
*   **`uninterrupted`**: A crucial function [src/hybrid/native_read_strings.cpp:136-169]() that determines if a `Stream` remains valid by checking for intervening writes or global barriers.
*   **`hybrid_build_target_evidence`**: This function, called in `tests/evidence_tests.cpp` [tests/evidence_tests.cpp:60-61](), is responsible for orchestrating the evidence collection and string recovery process, ultimately populating a `TargetEvidence` object.
*   **`project_evidence_view`**: Defined in `src/hybrid/evidence_view.hpp` [src/hybrid/evidence_view.hpp:42](), this function transforms the raw `TargetEvidence` into a human-readable `EvidenceView` for display and analysis, including the `read_streams` [src/hybrid/evidence_view.hpp:18]() field for recovered strings.

Sources:
* [src/hybrid/native_read_strings.cpp:17-22]()
* [src/hybrid/native_read_strings.cpp:23-27]()
* [src/hybrid/native_read_strings.cpp:37-47]()
* [src/hybrid/native_read_strings.cpp:49-73]()
* [src/hybrid/native_read_strings.cpp:75-97]()
* [src/hybrid/native_read_strings.cpp:99-134]()
* [src/hybrid/native_read_strings.cpp:136-169]()
* [src/hybrid/evidence.hpp]()
* [src/hybrid/evidence_view.hpp:18]()
* [src/hybrid/evidence_view.hpp:42]()
* [tests/evidence_tests.cpp:60-61]()

---

# Page: VM Region Modeling and Temporal State

# VM Region Modeling and Temporal State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_NATIVE_EXTENSION_QUOTA.md](docs/VMP_NATIVE_EXTENSION_QUOTA.md)
- [docs/VMP_NATIVE_EXTENSION_QUOTA_CAPTURE.json.gz](docs/VMP_NATIVE_EXTENSION_QUOTA_CAPTURE.json.gz)
- [docs/VMP_NATIVE_EXTENSION_QUOTA_EVIDENCE.json](docs/VMP_NATIVE_EXTENSION_QUOTA_EVIDENCE.json)
- [docs/VMP_OBSERVED_SCAFFOLD.md](docs/VMP_OBSERVED_SCAFFOLD.md)
- [docs/VMP_OBSERVED_SCAFFOLD_EVIDENCE.json](docs/VMP_OBSERVED_SCAFFOLD_EVIDENCE.json)
- [docs/VMP_TEMPORAL_STATE.md](docs/VMP_TEMPORAL_STATE.md)
- [docs/VMP_TEMPORAL_STATE_CAPTURE.json.gz](docs/VMP_TEMPORAL_STATE_CAPTURE.json.gz)
- [docs/VMP_TEMPORAL_STATE_EVIDENCE.json](docs/VMP_TEMPORAL_STATE_EVIDENCE.json)
- [docs/VMP_TEMPORAL_VM_GUI.md](docs/VMP_TEMPORAL_VM_GUI.md)
- [docs/VMP_TEMPORAL_VM_GUI_CAPTURE.json.gz](docs/VMP_TEMPORAL_VM_GUI_CAPTURE.json.gz)
- [docs/VMP_TEMPORAL_VM_GUI_EVIDENCE.json](docs/VMP_TEMPORAL_VM_GUI_EVIDENCE.json)
- [docs/VMP_VM_EMPTY_BINDINGS.md](docs/VMP_VM_EMPTY_BINDINGS.md)
- [docs/VMP_VM_EMPTY_BINDINGS_CAPTURE.json.gz](docs/VMP_VM_EMPTY_BINDINGS_CAPTURE.json.gz)
- [docs/VMP_VM_EMPTY_BINDINGS_EVIDENCE.json](docs/VMP_VM_EMPTY_BINDINGS_EVIDENCE.json)
- [src/vm/ida_regions.cpp](src/vm/ida_regions.cpp)
- [src/vm/ida_regions.hpp](src/vm/ida_regions.hpp)
- [src/vm/native_observations.cpp](src/vm/native_observations.cpp)
- [src/vm/native_region.cpp](src/vm/native_region.cpp)
- [src/vm/native_region.hpp](src/vm/native_region.hpp)
- [src/vm/region.cpp](src/vm/region.cpp)
- [src/vm/region.hpp](src/vm/region.hpp)
- [src/vm/semantics.cpp](src/vm/semantics.cpp)
- [src/vm/semantics.hpp](src/vm/semantics.hpp)
- [tests/ida_native_extension_quota_probe.py](tests/ida_native_extension_quota_probe.py)
- [tests/ida_vm_empty_bindings_probe.py](tests/ida_vm_empty_bindings_probe.py)
- [tests/ida_vm_observed_scaffold_probe.py](tests/ida_vm_observed_scaffold_probe.py)
- [tests/ida_vm_temporal_gui_abstain_probe.py](tests/ida_vm_temporal_gui_abstain_probe.py)
- [tests/ida_vm_temporal_gui_probe.py](tests/ida_vm_temporal_gui_probe.py)
- [tests/ida_vm_temporal_state_probe.py](tests/ida_vm_temporal_state_probe.py)
- [tests/package_native_extension_evidence.py](tests/package_native_extension_evidence.py)
- [tests/verify_native_extension_quota.py](tests/verify_native_extension_quota.py)
- [tests/verify_vm_empty_bindings.py](tests/verify_vm_empty_bindings.py)
- [tests/verify_vm_temporal_gui.py](tests/verify_vm_temporal_gui.py)
- [tests/verify_vm_temporal_gui_archive.py](tests/verify_vm_temporal_gui_archive.py)
- [tests/vm_native_observation_tests.cpp](tests/vm_native_observation_tests.cpp)
- [tests/vm_region_tests.cpp](tests/vm_region_tests.cpp)
- [tests/vm_semantics_tests.cpp](tests/vm_semantics_tests.cpp)
- [tests/vmp_native/native_extension_quota.c](tests/vmp_native/native_extension_quota.c)

</details>



This page details the modeling of VM regions within Chernobog, focusing on how native observations are captured and processed, the representation of temporal state, and the integration with the IDA Pro GUI. It covers the core data structures, algorithms for region planning and extension, semantic analysis, and the quotas imposed on native extensions.

## VM Region Modeling

Chernobog defines a `NativeRegion` [src/vm/native_region.hpp:27-59]() as an immutable allowlist for bounded native execution. This region is distinct from IDA's function ownership and from a proven VM/handler identity. It represents a contiguous or discontiguous set of native instructions that are considered part of a VM handler's execution path.

The `NativeRegion` is built by `plan_native_region` [src/vm/native_region.hpp:65-67]() which decodes syntactic alternatives from a given entry point. It includes direct callees and possible continuations but does not enumerate indirect destinations. The planning process stops before traps, external/mixed-mode/unloaded/nonexecutable spans, or overlapping instruction interpretations. A default limit of 4096 heads and a hard limit of 16384 heads are enforced, and no IDA database access is performed during this initial planning.

Key components of a `NativeRegion` include:
*   `entry_`: The starting address of the region [src/vm/native_region.hpp:54]().
*   `heads_`: A vector of `NativeHead` [src/vm/native_region.hpp:57]() objects, each representing a decoded instruction within the region.
*   `frontiers_`: A vector of `NativeFrontier` [src/vm/native_region.hpp:58]() objects, indicating addresses where traversal stopped and the reason.
*   `identity()`: A hash value representing the unique content of the region [src/vm/native_region.cpp:11-33]().

### Native Region Planning

The `NativeRegionBuilder::plan` function [src/vm/native_region.cpp:53-170]() is responsible for constructing a `NativeRegion`. It takes a `hybrid::ProgramImage`, an optional `hybrid::RaxApi` for decoding, an entry address, a maximum number of heads, and a `NativeDecoder` function.

The planning process involves:
1.  **Initialization**: Sets up the `NativeRegion` with the entry address, architecture, and image generation [src/vm/native_region.cpp:63-66]().
2.  **Validation**: Checks for unsupported architectures, big-endian images, or invalid entry points [src/vm/native_region.cpp:68-73]().
3.  **Head Limit**: Enforces the `maximum_heads` limit, truncating the region if necessary [src/vm/native_region.cpp:82-87]().
4.  **Image Hashing**: Computes or reuses the `image_hash_` to ensure the region is consistent with the program image [src/vm/native_region.cpp:89]().
5.  **Traversal**: Uses a deque `pending` and a set `scheduled` to perform a breadth-first traversal of reachable instructions starting from the `entry` [src/vm/native_region.cpp:90-91]().
6.  **Instruction Decoding**: For each address, it attempts to decode the instruction using either the provided `NativeDecoder` or the `RaxApi` [src/vm/native_region.cpp:132-134]().
7.  **Validation of Decoded Instructions**: Checks for valid instruction size, flow, and ensures it doesn't overlap with already processed spans [src/vm/native_region.cpp:135-154]().
8.  **Scheduling Successors**: Based on the instruction's flow (e.g., `RAX_FLOW_BRANCH`, `RAX_FLOW_FALLTHROUGH`), it schedules successor addresses for further processing [src/vm/native_region.cpp:157-167](). Indirect targets are noted as `indirect_targets_not_enumerated` [src/vm/native_region.cpp:169]().

#### Native Region Planning Diagram

```mermaid
graph TD
    A[plan_native_region] --> B{Initialize NativeRegion};
    B --> C{Validate Request Parameters};
    C -- Invalid --> D[Return Truncated Region];
    C -- Valid --> E{Compute/Reuse Image Hash};
    E --> F{Initialize Pending Queue with Entry};
    F --> G{Loop while Pending Queue not Empty};
    G --> H{Dequeue Address};
    H --> I{Check Segment Properties};
    I -- Invalid --> J[Add Frontier: Nonexecutable/External/Mode Boundary];
    I -- Valid --> K{Check Loaded View};
    K -- Invalid --> L[Add Frontier: Unloaded Code];
    K -- Valid --> M{Decode Instruction};
    M -- Invalid --> N[Add Frontier: Invalid Decode/Unsupported Control/Overlapping];
    M -- Valid --> O{Add NativeHead to Region};
    O --> P{Schedule Successors based on Flow};
    P -- Indirect Target --> Q[Add Frontier: Indirect Targets Not Enumerated];
    P -- Direct/Fallthrough --> F;
    G -- Empty --> R{Compute Region Identity};
    R --> S[Return NativeRegion];
```
Sources: [src/vm/native_region.hpp:65-67](), [src/vm/native_region.cpp:53-170]()

### Native Extension Quotas

The `extend_native_region` function [src/vm/native_region.hpp:78-83]() allows adding one explicitly observed indirect/return destination to a copied `NativeRegion`. This is crucial for modeling VM handlers where control flow might jump to an address not directly discoverable through static analysis. The extension process validates native byte admission but does not imply target uniqueness, logical VM ownership, or semantic equivalence. Existing joined heads are re-decoded and checked but do not consume new-head quota.

The `NativeExtension` struct [src/vm/native_region.hpp:68-73]() captures the result of an extension attempt, indicating whether it was `admitted`, how many `added_heads` were included, and a `reason` for admission or rejection.

Quotas are enforced to prevent unbounded growth of the region, with `maximum_heads` limiting the total number of instructions. This is particularly important for performance and to avoid analyzing excessively large or complex VM handlers.

Sources: [src/vm/native_region.hpp:68-73](), [src/vm/native_region.hpp:78-83](), [docs/VMP_NATIVE_EXTENSION_QUOTA.md]()

## Semantics and Native Observations

The `chernobog::vm::semantics` namespace [src/vm/semantics.hpp:8-50]() provides tools for analyzing the behavior of VM instructions. This includes summarizing the effects of a `Candidate` instruction sequence and comparing two such summaries for equivalence.

### Candidate Instruction Sequences

A `Candidate` [src/vm/region.hpp:80-101]() represents a single-entry local path of instructions, bounded by `instruction_limit` (256 instructions). It describes a potential VM instruction or handler, including its start and end addresses, register roles (VIP, value, key, dispatch base, virtual stack), and observed control flow. Discontiguous links require explicit `direct_jump` or `jump_above` instructions.

The `recognize` function [src/vm/region.hpp:108-109]() attempts to identify a `Candidate` from a sequence of `Instruction` objects. This involves pattern matching for common VM instruction structures like read stages, key mixing, and dispatch mechanisms.

#### Candidate Recognition Flow

```mermaid
graph TD
    A[recognize(code, mode)] --> B{Validate Code Size and Mode};
    B -- Invalid --> C[Return Empty Optional];
    B -- Valid --> D{Call read_stage};
    D -- No Read Stage --> C;
    D -- Read Stage Found --> E{Initialize Candidate 'c'};
    E --> F{Populate Candidate with Read Stage Info};
    F --> G{Check for Payload Store};
    G -- Payload Store Found --> H{Populate Candidate with Payload Info};
    H --> I{Check for Stack Check};
    I -- Stack Check Found --> J{Populate Candidate with Stack Check Info};
    J --> K{Check for Dispatch Mechanism};
    K -- Dispatch Found --> L{Populate Candidate with Dispatch Info};
    L --> M[Return Candidate 'c'];
    G -- No Payload Store --> I;
    I -- No Stack Check --> K;
```
Sources: [src/vm/region.hpp:80-101](), [src/vm/region.hpp:108-109](), [src/vm/region.cpp:135-164]()

### Semantic Summarization

The `summarize` function [src/vm/semantics.hpp:34-35]() takes a `z3::context` and a `Candidate` and returns a `Summary` object. This summary uses Z3 expressions to model the effects of the instruction sequence on registers, memory, and flags.

A `Summary` [src/vm/semantics.hpp:21-31]() includes:
*   `Candidate`: The instruction sequence being summarized.
*   `roles`: A list of register roles (e.g., "vip", "value", "key") [src/vm/semantics.cpp:19-39]().
*   `registers`: Z3 expressions representing the final state of registers.
*   `memory`: A Z3 array representing the final state of memory.
*   `next_pc`: The Z3 expression for the next program counter.
*   `domain`: A Z3 boolean expression representing the conditions under which this summary is valid (e.g., for conditional branches).
*   `accesses`: A list of `Access` objects [src/vm/semantics.hpp:15-20]() detailing memory reads and writes.
*   `flags`: Z3 expressions for the final state of CPU flags (CF, PF, AF, ZF, SF, OF).
*   `defined`: A boolean array indicating which flags are defined.

The `Evaluator` class [src/vm/semantics.cpp:41-133]() performs the symbolic execution to build the `Summary`. It processes each `Instruction` in the `Candidate`'s `support` vector, updating the symbolic state of registers, memory, and flags.

Sources: [src/vm/semantics.hpp:21-31](), [src/vm/semantics.hpp:34-35](), [src/vm/semantics.cpp:19-39](), [src/vm/semantics.cpp:41-133]()

### Semantic Comparison

The `compare` function [src/vm/semantics.hpp:48-49]() compares two `Summary` objects using Z3. It returns a `Comparison` result, indicating `equivalent`, `different`, `unknown`, or `incompatible`. This is used to determine if two different instruction sequences have the same semantic effect, which is crucial for deobfuscation.

Sources: [src/vm/semantics.hpp:48-49]()

### Native Observations

`NativeObservationView` [src/vm/native_observations.hpp:23]() is a structure that projects observed native execution events onto the `NativeRegion` and `Candidate` models. It takes `hybrid::EmuEvents` (execution traces) and `hybrid::EmuOutcome` (emulation results) to provide a detailed view of how a VM handler behaved during a specific execution.

The `project_native_observations` function [src/vm/native_observations.hpp:23]() validates the consistency of the observed events with the `NativeRegion` and `Candidate` definitions. It checks for:
*   Exact native capture and region identity.
*   Complete native instruction-entry or temporal event prefix.
*   Input budget limits for execution, data, states, and edges.
*   Consistency of run IDs and seeds across events.
*   Correct execution order and instruction spans.
*   Correct data access order and attribution to instructions.

It then populates the `NativeObservationView` with detailed information, including register roles, observed values, and memory accesses.

Sources: [src/vm/native_observations.hpp:23](), [src/vm/native_observations.cpp:87-154]()

## Temporal State and VM GUI Bindings

Chernobog provides a GUI for inspecting temporal VM visits, accessible via the "Chernobog temporal VM capture" action in IDA Pro. This GUI allows users to visualize the execution of VM handlers over time, including captured entry, transfer, exit, and memory evidence.

The GUI displays:
*   **Syntax Candidates**: Rows representing potential VM instruction sequences identified by `recognize` [docs/VMP_TEMPORAL_VM_GUI.md:19]().
*   **Visit Rows**: Actual recorded transfers incident to candidate role sites [docs/VMP_TEMPORAL_VM_GUI.md:20]().
*   **Ordered Memory Table**: Filters memory accesses based on the selected visit or syntax candidate [docs/VMP_TEMPORAL_VM_GUI.md:21]().
*   **Detail Pane**: Shows local results, observed targets, reasons, query counts, and raw candidate records [docs/VMP_TEMPORAL_VM_GUI.md:22]().

The GUI uses the `inspect_observed_vm_candidates` function [src/vm/ida_regions.hpp:26-28]() to generate the data for display. This function takes a `NativeRegion`, `hybrid::EmuEvents`, `hybrid::EmuOutcome`, and the address mode to produce a string representation of the observed VM candidates.

### GUI Interaction and Quotas

The GUI imposes display quotas: at most 128 syntax rows, 128 visit rows, 256 relevant transfer rows, and 256 memory rows [docs/VMP_TEMPORAL_VM_GUI.md:63-64](). It reports producer omissions and display omissions separately.

A key feature is the "Jump to matching bytes" action, which is enabled only when the selected address's current IDB bytes match the captured planned bytes [docs/VMP_TEMPORAL_VM_GUI.md:27-28](). This acts as a source navigation guard, ensuring that the displayed information corresponds to the current state of the IDA database.

The temporal VM capture process involves:
1.  **User Input**: Explicit nonnegative seed, bounded native input JSON, and named ABI binding JSON [docs/VMP_TEMPORAL_VM_GUI.md:5-7]().
2.  **Recapture**: Reruns the query without re-executing the analyzed program, checking candidate instruction bytes [docs/VMP_TEMPORAL_VM_GUI.md:11-12]().
3.  **API Interaction**: The underlying VM trace API accepts an empty binding array if no mapped ABI name is present [docs/VMP_TEMPORAL_VM_GUI.md:13-14]().

### Temporal State Diagram

```mermaid
graph TD
    A[IDA Pro GUI: "Chernobog temporal VM capture"] --> B{User Provides Seed, Input JSON, ABI Bindings};
    B --> C[Python Companion Invokes IDC API];
    C --> D[VM Trace API (inspect_observed_vm_candidates)];
    D --> E{Generate NativeRegion (plan_native_region)};
    E --> F{Perform Hybrid Emulation (EmuDriver)};
    F --> G{Collect EmuEvents and EmuOutcome};
    G --> H{Project Native Observations (project_native_observations)};
    H --> I{Filter and Validate Observations};
    I --> J[Populate NativeObservationView];
    J --> K[Render GUI: Syntax Candidates, Visits, Memory Table, Detail Pane];
    K -- User Selects Visit/Candidate --> L{Filter Memory Table/Update Detail Pane};
    K -- User Clicks "Jump to matching bytes" --> M{Check Current IDB Bytes vs. Captured Bytes};
    M -- Match --> N[Navigate to Address in IDA];
    M -- No Match --> O[Disable Navigation];
    B -- Recapture --> C;
```
Sources: [docs/VMP_TEMPORAL_VM_GUI.md:1-93](), [src/vm/ida_regions.hpp:26-28](), [src/vm/native_observations.hpp:23]()

---

# Page: Native Runtime Shadowing and Checkpoints

# Native Runtime Shadowing and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_HELLO_CALL_USE.md](docs/VMP_HELLO_CALL_USE.md)
- [docs/VMP_HELLO_CALL_USE_EVIDENCE.json](docs/VMP_HELLO_CALL_USE_EVIDENCE.json)
- [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md](docs/VMP_HELLO_POSTCALL_CHECKPOINT.md)
- [docs/VMP_HELLO_POSTCALL_CHECKPOINT_EVIDENCE.json](docs/VMP_HELLO_POSTCALL_CHECKPOINT_EVIDENCE.json)
- [docs/VMP_HELLO_RUNTIME_SHADOW.md](docs/VMP_HELLO_RUNTIME_SHADOW.md)
- [docs/VMP_HELLO_RUNTIME_SHADOW_EVIDENCE.json](docs/VMP_HELLO_RUNTIME_SHADOW_EVIDENCE.json)
- [docs/VMP_NATIVE_OWNED_CALL_CHECKPOINT.md](docs/VMP_NATIVE_OWNED_CALL_CHECKPOINT.md)
- [docs/VMP_NATIVE_OWNED_CALL_CHECKPOINT_EVIDENCE.json](docs/VMP_NATIVE_OWNED_CALL_CHECKPOINT_EVIDENCE.json)
- [docs/VMP_NATIVE_RUNTIME_SHADOW.md](docs/VMP_NATIVE_RUNTIME_SHADOW.md)
- [docs/VMP_NATIVE_RUNTIME_SHADOW_EVIDENCE.json](docs/VMP_NATIVE_RUNTIME_SHADOW_EVIDENCE.json)
- [docs/VMP_NATIVE_SECOND_INPUT.md](docs/VMP_NATIVE_SECOND_INPUT.md)
- [docs/VMP_NATIVE_SECOND_INPUT_EVIDENCE.json](docs/VMP_NATIVE_SECOND_INPUT_EVIDENCE.json)
- [tests/ida_native_owned_call_probe.py](tests/ida_native_owned_call_probe.py)
- [tests/ida_native_shadow_trace_probe.py](tests/ida_native_shadow_trace_probe.py)
- [tests/ida_vmp_hello_postcall_checkpoint_probe.py](tests/ida_vmp_hello_postcall_checkpoint_probe.py)
- [tests/ida_vmp_hello_postcall_interpose_probe.py](tests/ida_vmp_hello_postcall_interpose_probe.py)
- [tests/ida_vmp_hello_postcall_observed_probe.py](tests/ida_vmp_hello_postcall_observed_probe.py)
- [tests/ida_vmp_hello_shadow_probe.py](tests/ida_vmp_hello_shadow_probe.py)
- [tests/ida_vmp_hello_use_prior_probe.py](tests/ida_vmp_hello_use_prior_probe.py)
- [tests/ida_vmp_hello_use_probe.py](tests/ida_vmp_hello_use_probe.py)
- [tests/lldb_vmp_hello_postcall.py](tests/lldb_vmp_hello_postcall.py)
- [tests/lldb_vmp_hello_snapshot.py](tests/lldb_vmp_hello_snapshot.py)
- [tests/morok_qemu_owned_call_checkpoint.py](tests/morok_qemu_owned_call_checkpoint.py)
- [tests/morok_qemu_packed_prefix.py](tests/morok_qemu_packed_prefix.py)
- [tests/run_vmp_hello_postcall_interpose.py](tests/run_vmp_hello_postcall_interpose.py)
- [tests/run_vmp_hello_runtime.py](tests/run_vmp_hello_runtime.py)
- [tests/verify_native_owned_call_checkpoint.py](tests/verify_native_owned_call_checkpoint.py)
- [tests/verify_native_shadow_second_input.py](tests/verify_native_shadow_second_input.py)
- [tests/verify_vmp_hello_runtime_shadow.py](tests/verify_vmp_hello_runtime_shadow.py)
- [tests/verify_vmp_hello_use.py](tests/verify_vmp_hello_use.py)

</details>



This page details Chernobog's capabilities for native runtime shadowing and checkpointing. It covers how the system captures and replays execution states from external debuggers (LLDB, QEMU/GDB) to augment IDA's analysis. This includes native trace shadows, branch checkpoints, and owned-call checkpoints, explaining their implementation, data flow, and key components.

## Native Trace Shadows

Native trace shadowing involves capturing a segment of a program's execution from an external debugger and replaying it within IDA Pro. This allows Chernobog to analyze the runtime behavior of protected binaries, especially in regions where static analysis is insufficient.

The `chernobog_vm_trace_candidate_shadow` IDC function is central to this process. It accepts a root address, a seed, and a path to a local file containing the runtime shadow bytes [docs/VMP_NATIVE_RUNTIME_SHADOW.md:16-17](). This function overlays an ephemeral image snapshot starting at the selected root [docs/VMP_NATIVE_RUNTIME_SHADOW.md:17-18](). The shadow can be up to 65,536 bytes long [docs/VMP_NATIVE_RUNTIME_SHADOW.md:16-17]().

The process involves:
1.  **Runtime Capture**: An external debugger (like QEMU/GDB or LLDB) executes the target binary and records a sequence of instruction entries, register states, and memory windows. For example, `tests/morok_qemu_packed_prefix.py` captures instruction-entry PC/16-byte windows from QEMU/GDB [docs/VMP_NATIVE_RUNTIME_SHADOW.md:46-47](). Similarly, `tests/run_vmp_hello_runtime.py` uses LLDB to capture runtime windows [docs/VMP_HELLO_RUNTIME_SHADOW.md:61-66]().
2.  **Shadow File Generation**: The captured runtime data, typically a memory dump of a specific region, is saved to a file. For instance, `packed-first.bin` and `packed-second.bin` are generated from Morok runs [docs/VMP_NATIVE_RUNTIME_SHADOW.md:74-75]().
3.  **IDA Replay**: The `chernobog_vm_trace_candidate_shadow` function is invoked within IDA, providing the root address and the path to the shadow file. The plugin then plans and executes instructions based on this provided runtime snapshot [docs/VMP_NATIVE_RUNTIME_SHADOW.md:22-23]().
4.  **Analysis and Reporting**: Chernobog analyzes the replayed trace, recording planned heads, frontiers, state records, and data-access records [docs/VMP_NATIVE_RUNTIME_SHADOW.md:31-33](). It reports on changed and newly loaded byte counts, segment counts, and FNV-1a fingerprints [docs/VMP_NATIVE_RUNTIME_SHADOW.md:23-26]().

A key aspect is that this process does not create IDA functions or ordinary function evidence, nor does it prove runtime provenance or VM identity by itself [docs/VMP_NATIVE_RUNTIME_SHADOW.md:26-28](). The runtime link is supplied by independently hashed GDB dumps [docs/VMP_NATIVE_RUNTIME_SHADOW.md:28-29]().

### Data Flow for Native Trace Shadowing

```mermaid
graph TD
    A[Protected Binary] --> B{External Debugger: QEMU/GDB or LLDB};
    B -- "Execute & Capture" --> C[Runtime Memory/Register States];
    C -- "Save to File" --> D[Shadow File (e.g., .bin)];
    D -- "Path & Root EA" --> E[IDA Pro Plugin (chernobog_vm_trace_candidate_shadow)];
    E -- "Replay & Analyze" --> F[IDA Analysis Database];
    F -- "Generate" --> G[Shadow Trace Report (JSON)];
    G --> H[Verifier Scripts (e.g., verify_native_shadow_trace.py)];

    subgraph External Capture
        B
        C
        D
    end

    subgraph IDA Analysis
        E
        F
        G
    end

    subgraph Verification
        H
    end
```
Sources: [docs/VMP_NATIVE_RUNTIME_SHADOW.md:16-29](), [docs/VMP_HELLO_RUNTIME_SHADOW.md:24-31](), [tests/morok_qemu_packed_prefix.py](), [tests/run_vmp_hello_runtime.py]()

## Checkpoints

Checkpoints provide a mechanism to inject a specific execution state (registers, stack, memory) into Chernobog's emulation engine, allowing analysis to proceed from a known point. This is particularly useful for analyzing post-call states or specific branches.

### Branch Checkpoints

Branch checkpoints allow the analysis to start from a specific instruction, with a predefined register and stack state. This is demonstrated in the Morok keygen example, where two different inputs lead to different execution paths, but the initial prefix remains invariant [docs/VMP_NATIVE_SECOND_INPUT.md:29-32](). The `tests/verify_native_shadow_second_input.py` script verifies these different input paths against protected QEMU and IDA observations [tests/verify_native_shadow_second_input.py:1-2]().

The process involves:
1.  **Multiple Input Runs**: The protected binary is executed with different inputs (e.g., `valid_v14_1` and `valid_v14_0` for Morok keygen) [docs/VMP_NATIVE_SECOND_INPUT_EVIDENCE.json:8-9]().
2.  **Runtime Observation**: QEMU/GDB captures the execution states for each input up to a certain instruction boundary [docs/VMP_NATIVE_SECOND_INPUT.md:12-13]().
3.  **IDA Replay and Comparison**: IDA replays each process's entry registers, writable data, and stack bytes against the observed unpacked code [docs/VMP_NATIVE_SECOND_INPUT.md:13-15](). The `verify_run` function in `tests/verify_native_shadow_defined_flags.py` (imported by `tests/verify_native_shadow_second_input.py`) performs the detailed comparison of GPRs, defined flag bits, and boundary window bytes [tests/verify_native_shadow_second_input.py:88-90]().

This approach helps confirm that a specific prefix of the protected code is input-invariant within the recorded windows, even if later behavior diverges [docs/VMP_NATIVE_SECOND_INPUT.md:30-32]().

### Owned-Call Checkpoints

Owned-call checkpoints focus on analyzing the state after a call returns, particularly when the call target is external or obfuscated. This is exemplified by the `printf` call in the VMP hello world sample.

The `chernobog_vm_trace_candidate_shadow_checkpoint` IDC function is used for this purpose [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:11-12](). It accepts an `observed_pc`, a `seed`, and an `entry_json` string containing the checkpoint data.

The `entry_json` includes:
*   `shadow_file`: Path to a file containing the bounded shadow bytes starting at the root [tests/ida_vmp_hello_postcall_checkpoint_probe.py:120-121]().
*   `observed_sp`: The observed stack pointer [tests/ida_vmp_hello_postcall_checkpoint_probe.py:122]().
*   `gprs`: A list of 16 GPR values [tests/ida_vmp_hello_postcall_checkpoint_probe.py:123]().
*   `rflags`: The RFLAGS value [tests/ida_vmp_hello_postcall_checkpoint_probe.py:124]().
*   `stack_above`: Hex-encoded stack window bytes [tests/ida_vmp_hello_postcall_checkpoint_probe.py:125]().
*   `stack_relative_gprs`: Indices of GPRs whose values are relative to the stack pointer [tests/ida_vmp_hello_postcall_checkpoint_probe.py:126]().
*   `stack_relative_words`: Offsets within the stack window that contain stack-relative words [tests/ida_vmp_hello_postcall_checkpoint_probe.py:127]().
*   `max_insns`: An explicit instruction budget for the replay, typically between 1 and 64 [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:15-16]().

There are two main ways to generate these checkpoints:

1.  **Synthetic Checkpoints**: A state is manually constructed based on prior observations. For example, in `tests/ida_vmp_hello_postcall_checkpoint_probe.py`, a synthetic state at `0x100001452` is derived from an earlier `_main` capture, setting `RSP`, `RBP`, and `RAX` to test values [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:20-25]().
2.  **Process-Derived Checkpoints (Interposed)**: An instrumented process (e.g., using `DYLD_INSERT_LIBRARIES` on macOS) captures the state immediately before returning from a call. `tests/run_vmp_hello_postcall_interpose.py` uses a wrapper library (`libvmp_hello_postcall_capture.dylib`) to intercept `printf` and save the register/stack state [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:40-50](). This captured state is then used to seed the IDA replay via `tests/ida_vmp_hello_postcall_interpose_probe.py`.

The checkpoint replay in IDA then executes a bounded number of instructions from this state, verifying register and flag effects against architectural expectations [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:25-31](). It explicitly labels the provenance as unverified and does not publish function evidence or VM identity claims [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:17-19]().

### Data Flow for Checkpoints

```mermaid
graph TD
    A[Protected Binary] --> B{External Oracle: LLDB/QEMU/GDB};
    B -- "Capture Runtime State" --> C[Raw Runtime Data (Registers, Stack, Memory)];

    subgraph Synthetic Checkpoint Generation
        C -- "Manual Construction" --> D[Synthetic Checkpoint JSON];
    end

    subgraph Interposed Checkpoint Generation
        A -- "Instrumented Execution (e.g., DYLD_INSERT_LIBRARIES)" --> E[Interposer Library];
        E -- "Capture State" --> F[Interposed Checkpoint Binary Record];
        F -- "Parse" --> G[Interposed Checkpoint JSON];
    end

    D --> H[IDA Pro Plugin (chernobog_vm_trace_candidate_shadow_checkpoint)];
    G --> H;
    H -- "Replay & Analyze" --> I[IDA Analysis Database];
    I -- "Generate" --> J[Checkpoint Report (JSON)];
    J --> K[Verifier Scripts (e.g., verify_vmp_hello_postcall_checkpoint.py)];

    subgraph External Capture
        B
        C
    end

    subgraph IDA Analysis
        H
        I
        J
    end

    subgraph Verification
        K
    end
```
Sources: [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:11-19](), [tests/ida_vmp_hello_postcall_checkpoint_probe.py:119-127](), [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:20-25](), [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:40-50](), [tests/run_vmp_hello_postcall_interpose.py]()

## Key Functions and Classes

*   `chernobog_vm_trace_candidate_shadow(root_ea, seed, local_file_path)`: IDC function to initiate a native trace shadow replay from a provided memory snapshot [docs/VMP_NATIVE_RUNTIME_SHADOW.md:16-17]().
*   `chernobog_vm_trace_candidate_shadow_checkpoint(observed_pc, seed, entry_json)`: IDC function to initiate a checkpoint replay from a detailed JSON-encoded state [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:11-12]().
*   `tests/morok_qemu_packed_prefix.py`: Python script that uses QEMU/GDB to capture instruction-entry PC/byte windows for Morok binaries.
*   `tests/run_vmp_hello_runtime.py`: Python script that uses LLDB to capture runtime memory windows for VMP hello world.
*   `tests/lldb_vmp_hello_postcall.py`: Python script that uses LLDB to capture post-call register and stack states [tests/lldb_vmp_hello_postcall.py:1-2]().
*   `tests/run_vmp_hello_postcall_interpose.py`: Python script that runs a protected binary with a `DYLD_INSERT_LIBRARIES` interposer to capture post-call states [tests/run_vmp_hello_postcall_interpose.py:1-2]().
*   `tests/ida_vmp_hello_postcall_checkpoint_probe.py`: IDA Python probe that exercises `chernobog_vm_trace_candidate_shadow_checkpoint` with a synthetic state [tests/ida_vmp_hello_postcall_checkpoint_probe.py:1-2]().
*   `tests/ida_vmp_hello_postcall_interpose_probe.py`: IDA Python probe that replays an instrumented-process captured state [tests/ida_vmp_hello_postcall_interpose_probe.py:1-2]().
*   `tests/verify_native_shadow_second_input.py`: Python script to verify two Morok input paths against protected QEMU and IDA observations [tests/verify_native_shadow_second_input.py:1-2]().

Sources: [docs/VMP_NATIVE_RUNTIME_SHADOW.md:16-17](), [docs/VMP_HELLO_POSTCALL_CHECKPOINT.md:11-12](), [tests/morok_qemu_packed_prefix.py](), [tests/run_vmp_hello_runtime.py](), [tests/lldb_vmp_hello_postcall.py:1-2](), [tests/run_vmp_hello_postcall_interpose.py:1-2](), [tests/ida_vmp_hello_postcall_checkpoint_probe.py:1-2](), [tests/ida_vmp_hello_postcall_interpose_probe.py:1-2](), [tests/verify_native_shadow_second_input.py:1-2]()

---

# Page: Testing, Corpora and Evidence Ledger

# Testing, Corpora and Evidence Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_IMPLEMENTATION.md](docs/VMP_IMPLEMENTATION.md)
- [src/common/x86_abstract.h](src/common/x86_abstract.h)
- [src/ida_analysis/x86_analysis.cpp](src/ida_analysis/x86_analysis.cpp)
- [tests/IDA_RUN_REPORT.md](tests/IDA_RUN_REPORT.md)
- [tests/ida_dataflow_probe.py](tests/ida_dataflow_probe.py)
- [tests/ida_native_ownership_smoke.py](tests/ida_native_ownership_smoke.py)
- [tests/ida_ownerless_dataflow_probe.py](tests/ida_ownerless_dataflow_probe.py)
- [tests/ida_stack_ownership_smoke.py](tests/ida_stack_ownership_smoke.py)
- [tests/run_ida_smoke.py](tests/run_ida_smoke.py)
- [tests/run_native_dataflow.py](tests/run_native_dataflow.py)
- [tests/run_ownerless_dataflow.py](tests/run_ownerless_dataflow.py)
- [tests/score_native_edge_benchmark.py](tests/score_native_edge_benchmark.py)
- [tests/test_run_ida_smoke.py](tests/test_run_ida_smoke.py)
- [tests/vmp_native/dataflow.S](tests/vmp_native/dataflow.S)
- [tests/vmp_native/dataflow_main.c](tests/vmp_native/dataflow_main.c)
- [tests/x86_abstract_tests.cpp](tests/x86_abstract_tests.cpp)

</details>



This section provides an overview of the testing methodology, the use of sample corpora, and the evidence ledger within the Chernobog project. It outlines how the correctness and robustness of the analysis and deobfuscation techniques are verified, and how findings are documented. The goal is to bridge the gap between theoretical analysis and practical implementation, ensuring that every claim made about the system's capabilities is backed by verifiable evidence.

This page serves as a parent for more detailed discussions on specific aspects of testing and evidence. For in-depth information, please refer to the linked child pages.

## Native Fixtures and IDA Probes

The Chernobog project employs a rigorous testing framework that includes native assembly fixtures and IDA Probes. Native fixtures, such as those found in `tests/vmp_native/` [tests/vmp_native/dataflow.S:1-382](), are hand-crafted assembly code snippets designed to test specific behaviors and edge cases of the x86 abstract interpretation and native analysis engine. These fixtures are compiled and executed independently to establish ground truth.

IDA Probes, implemented as Python scripts following patterns like `ida_*_probe.py` [tests/ida_ownerless_dataflow_probe.py:1-199](), interact with IDA Pro to extract and verify the analysis results produced by the Chernobog plugin. These probes use `run_*/verify_*` harnesses [tests/run_native_dataflow.py:1-164]() to automate the execution of IDA Pro with the plugin, load the compiled fixtures, and then query the plugin's internal state and generated proofs. This allows for systematic validation of the plugin's behavior against the known ground truth established by the native fixtures. Smoke tests, often part of these harnesses, provide quick sanity checks for basic functionality.

For details, see [Native Fixtures and IDA Probes](#6.1).

Sources:
- [tests/vmp_native/dataflow.S:1-382]()
- [tests/ida_ownerless_dataflow_probe.py:1-199]()
- [tests/run_native_dataflow.py:1-164]()
- [tests/run_ida_smoke.py:1-197]()

## Protected Sample Corpora

A crucial aspect of validating Chernobog's deobfuscation capabilities is the use of protected sample corpora. These corpora consist of binaries protected by various obfuscators, including VMP, Hikari, and Morok. The samples are carefully selected to cover a range of obfuscation techniques and architectural variations (e.g., x64 Mach-O, x86 ELF).

The project includes supplied VMP/Hikari/Morok samples, alongside deterministically generated variants, to ensure a broad and reproducible testing base. For instance, `VMP_PAIRED_CORPUS.md` and `VMP_ELF32_CORPUS.md` document the generation and characteristics of these paired corpora [docs/VMP_IMPLEMENTATION.md:15](). Keygen behavior and syscall censuses are often collected from these samples to understand their runtime characteristics, which can then be compared against the plugin's static analysis results. Corpus runners automate the processing of these samples, collecting data and generating reports on the plugin's performance.

For details, see [Protected Sample Corpora](#6.2).

Sources:
- [docs/VMP_IMPLEMENTATION.md:15]()

## Evidence Documents and Implementation Ledger

The `docs/` directory houses the evidence documents and the implementation ledger, which are central to the project's verification methodology. `docs/VMP_*.md` files, such as `VMP_IMPLEMENTATION.md` [docs/VMP_IMPLEMENTATION.md:1-18](), detail the implementation status of various features and link them directly to specific requirements from `VMP_REVIEW.md`.

Accompanying these markdown documents are `*_EVIDENCE.json` files, which store structured, machine-readable evidence collected during testing. These JSON files often contain "capture archives" – snapshots of IDA's state and the plugin's output at critical points during analysis. The `VMP_IMPLEMENTATION` ledger tracks the progress of implementing features outlined in `VMP_REVIEW.md`, highlighting `VMP_REVIEW` gaps where further work or verification is needed. This systematic approach ensures that every claim about the plugin's functionality is traceable and verifiable.

For details, see [Evidence Documents and Implementation Ledger](#6.3).

Sources:
- [docs/VMP_IMPLEMENTATION.md:1-18]()

### Testing Workflow Diagram

```mermaid
graph TD
    A[Native Assembly Fixtures] --> B{Compile & Execute};
    B -- "Ground Truth" --> C[Native Runtime Oracle];
    C --> D[IDA Probes (Python Scripts)];
    D -- "Query Plugin" --> E[Chernobog IDA Plugin];
    E -- "Analysis Results" --> D;
    D -- "Verification" --> F[Test Reports & Evidence JSON];
    F --> G[VMP_IMPLEMENTATION Ledger];
    G --> H[VMP_REVIEW Gaps];

    subgraph "Code Entity Space"
        A -- "tests/vmp_native/dataflow.S" --> B;
        D -- "tests/ida_dataflow_probe.py" --> E;
        D -- "tests/ida_ownerless_dataflow_probe.py" --> E;
        F -- "docs/*_EVIDENCE.json" --> G;
        G -- "docs/VMP_IMPLEMENTATION.md" --> H;
    end

    subgraph "Natural Language Space"
        A_NL[Hand-crafted assembly for specific behaviors]
        C_NL[Independent execution to establish ground truth]
        D_NL[Automated scripts to interact with IDA Pro]
        E_NL[Chernobog plugin's analysis engine]
        F_NL[Structured documentation of test outcomes]
        G_NL[Tracking implementation progress against requirements]
        H_NL[Identified areas needing further work]
    end

    A_NL --> A;
    C_NL --> C;
    D_NL --> D;
    E_NL --> E;
    F_NL --> F;
    G_NL --> G;
    H_NL --> H;
```
Title: Testing Workflow Overview
Sources:
- [tests/vmp_native/dataflow.S]()
- [tests/ida_dataflow_probe.py]()
- [tests/ida_ownerless_dataflow_probe.py]()
- [docs/VMP_IMPLEMENTATION.md]()

### Dataflow Testing Components

```mermaid
graph TD
    A[tests/vmp_native/dataflow.S] --> B(tests/vmp_native/dataflow_main.c);
    B --> C{Native Binary};
    C -- "Execution Output (JSON)" --> D[run_native_dataflow.py];
    D -- "IDA Pro Execution" --> E[IDA Pro + Chernobog Plugin];
    E -- "IDC API Calls" --> F[ida_dataflow_probe.py];
    F -- "Collected Evidence (JSON)" --> D;
    D -- "Report Generation" --> G[Test Report];

    subgraph "Native Fixture Generation"
        A; B; C;
    end

    subgraph "IDA Probe & Verification"
        D; E; F; G;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px

    linkStyle 0 stroke-width:2px,fill:none,stroke:black;
    linkStyle 1 stroke-width:2px,fill:none,stroke:black;
    linkStyle 2 stroke-width:2px,fill:none,stroke:black;
    linkStyle 3 stroke-width:2px,fill:none,stroke:black;
    linkStyle 4 stroke-width:2px,fill:none,stroke:black;
    linkStyle 5 stroke-width:2px,fill:none,stroke:black;
    linkStyle 6 stroke-width:2px,fill:none,stroke:black;
```
Title: Dataflow Testing Component Interaction
Sources:
- [tests/vmp_native/dataflow.S]()
- [tests/vmp_native/dataflow_main.c]()
- [tests/run_native_dataflow.py]()
- [tests/ida_dataflow_probe.py]()

---

# Page: Native Fixtures and IDA Probes

# Native Fixtures and IDA Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_CORRELATED_JOINS.md](docs/VMP_CORRELATED_JOINS.md)
- [docs/VMP_CORRELATED_JOINS_EVIDENCE.json](docs/VMP_CORRELATED_JOINS_EVIDENCE.json)
- [docs/VMP_REGISTER_LOGIC.md](docs/VMP_REGISTER_LOGIC.md)
- [docs/VMP_REGISTER_LOGIC_CAPTURE.json.gz](docs/VMP_REGISTER_LOGIC_CAPTURE.json.gz)
- [src/hybrid/hybrid_config.hpp](src/hybrid/hybrid_config.hpp)
- [tests/IDA_RUN_REPORT.md](tests/IDA_RUN_REPORT.md)
- [tests/ida_early_writable_read_smoke.py](tests/ida_early_writable_read_smoke.py)
- [tests/ida_get_pc32_rejections.py](tests/ida_get_pc32_rejections.py)
- [tests/ida_join_probe.py](tests/ida_join_probe.py)
- [tests/ida_native_ownership_smoke.py](tests/ida_native_ownership_smoke.py)
- [tests/ida_numeric_cfstring_smoke.py](tests/ida_numeric_cfstring_smoke.py)
- [tests/ida_rax_deobf_smoke.py](tests/ida_rax_deobf_smoke.py)
- [tests/ida_rax_gui_lifecycle_smoke.py](tests/ida_rax_gui_lifecycle_smoke.py)
- [tests/ida_register_logic_probe.py](tests/ida_register_logic_probe.py)
- [tests/ida_stack_ownership_smoke.py](tests/ida_stack_ownership_smoke.py)
- [tests/run_ida_smoke.py](tests/run_ida_smoke.py)
- [tests/run_join.py](tests/run_join.py)
- [tests/test_run_ida_smoke.py](tests/test_run_ida_smoke.py)
- [tests/verify_register_logic_archive.py](tests/verify_register_logic_archive.py)
- [tests/vmp_native/join_asm.c](tests/vmp_native/join_asm.c)
- [tests/vmp_native/join_main.c](tests/vmp_native/join_main.c)
- [tests/vmp_native/register_logic.S](tests/vmp_native/register_logic.S)
- [tests/vmp_native/register_logic_main.c](tests/vmp_native/register_logic_main.c)

</details>



This page details the testing infrastructure for Chernobog's native analysis engine, focusing on the `tests/vmp_native` assembly fixtures, the `ida_*_probe.py` pattern for IDA Pro interaction, and the `run_*/verify_*` harnesses that orchestrate these tests. It also covers the smoke tests used for basic functionality verification.

## Native Assembly Fixtures (`tests/vmp_native`)

The `tests/vmp_native` directory contains hand-crafted assembly code designed to test specific aspects of Chernobog's native analysis. These fixtures are compiled into executables for both 32-bit and 64-bit x86 architectures, allowing for direct observation of their behavior in a native environment and comparison with IDA Pro's analysis.

A prominent example is the `register_logic.S` fixture [tests/vmp_native/register_logic.S](). This assembly file contains a series of functions (`rl_and_zero`, `rl_or_nonzero`, `rl_xor_sign`, etc.) that perform various logical operations on registers. These functions are designed to test Chernobog's ability to correctly track partial register facts and flag conditions across these operations.

The `register_logic_main.c` file [tests/vmp_native/register_logic_main.c]() serves as the C driver for the `register_logic.S` assembly. It iterates through various input values and calls the assembly functions, asserting their return values. This provides a native, ground-truth verification of the assembly's behavior.

Another example is `join_asm.c` [tests/vmp_native/join_asm.c](), which uses inline assembly to create functions like `jc_register`, `jc_memory`, `jc_stack`, and `jc_dynamic`. These functions are designed to test Chernobog's ability to resolve correlated joins across different data storage mechanisms (registers, memory, stack) and dynamic control flow.

Sources:
* [tests/vmp_native/register_logic.S:1-145]()
* [tests/vmp_native/register_logic_main.c:1-46]()
* [tests/vmp_native/join_asm.c:1-211]()

## IDA Probes (`ida_*_probe.py`)

The `ida_*_probe.py` scripts are Python scripts designed to be executed within IDA Pro. They interact with the IDA database and Chernobog's plugin to extract analysis results and verify them against expected outcomes. These probes are crucial for testing the plugin's integration with IDA and its ability to correctly analyze binaries.

### `ida_register_logic_probe.py`

This probe [tests/ida_register_logic_probe.py]() is used to verify the `register_logic.S` fixture. It loads the compiled fixture into IDA, waits for auto-analysis to complete, and then uses the `chernobog_native_evidence` IDC function to query the native proofs generated by Chernobog for each function in the fixture.

The `inspect` function [tests/ida_register_logic_probe.py:43-46]() calls `chernobog_native_evidence(ea)` to retrieve JSON-formatted evidence for a given effective address (`ea`). This evidence includes details about the native proofs, such as their kind, truth source, freshness, value, and width.

The `main` function [tests/ida_register_logic_probe.py:61-94]() iterates through the functions defined in `register_logic.S` (categorized as `NEW`, `STABLE`, and `UNKNOWN` based on their expected proof status). For each function, it:
1. Gets its address using `address(name)` [tests/ida_register_logic_probe.py:69]().
2. Inventories the function's items (bytes and comments) before and after inspection to ensure no unintended modifications [tests/ida_register_logic_probe.py:70-74]().
3. Calls `inspect(ea)` to get the Chernobog evidence [tests/ida_register_logic_probe.py:71]().
4. Asserts that the expected number of "setcc-value" native proofs are present and that their values and widths are correct [tests/ida_register_logic_probe.py:76-85]().

This probe demonstrates a pattern of:
* Loading the Chernobog plugin [tests/ida_register_logic_probe.py:65]().
* Waiting for IDA's auto-analysis to complete [tests/ida_register_logic_probe.py:66]().
* Using `ida_name.get_name_ea` to find function entry points [tests/ida_register_logic_probe.py:36]().
* Calling Chernobog's IDC functions (e.g., `chernobog_native_evidence`) to retrieve analysis results [tests/ida_register_logic_probe.py:45]().
* Asserting specific properties of the retrieved evidence.

### `ida_get_pc32_rejections.py`

This probe [tests/ida_get_pc32_rejections.py]() inspects an ELF32 transfer fixture to verify how Chernobog handles `get_pc` recovery rejections. It checks for the presence and content of comments added by Chernobog's analysis, which indicate unresolved targets or specific analysis summaries.

Key functions include:
* `address(name)`: Resolves a symbol name to an effective address [tests/ida_get_pc32_rejections.py:19-22]().
* `nth(name, count)`: Finds the address of the Nth instruction after a given symbol [tests/ida_get_pc32_rejections.py:31]().
* `code_targets(ea)`: Retrieves code targets from cross-references [tests/ida_get_pc32_rejections.py:34-42]().
* `user_jump_targets(ea)`: Retrieves user-defined jump targets [tests/ida_get_pc32_rejections.py:45-53]().
* `writes_to(ea)`: Finds write cross-references to an address [tests/ida_get_pc32_rejections.py:56-64]().

The probe then performs various checks, such as:
* Verifying the database is 32-bit [tests/ida_get_pc32_rejections.py:79]().
* Checking distinct target addresses and writable segments [tests/ida_get_pc32_rejections.py:80-87]().
* Inspecting comments at specific instruction sites to confirm or deny Chernobog's analysis annotations, especially regarding "unresolved target" or "adjusted RET edge withheld" [tests/ida_get_pc32_rejections.py:92-139]().

This probe highlights the use of IDA's API for:
* Database information (`ida_ida.inf_is_32bit_exactly`) [tests/ida_get_pc32_rejections.py:79]().
* Name resolution (`ida_name.get_name_ea`) [tests/ida_get_pc32_rejections.py:20]().
* Instruction decoding (`ida_ua.decode_insn`) [tests/ida_get_pc32_rejections.py:29]().
* Cross-reference analysis (`ida_xref.xrefblk_t`) [tests/ida_get_pc32_rejections.py:35, 46, 58]().
* Comment retrieval (`ida_bytes.get_cmt`) [tests/ida_get_pc32_rejections.py:94, 109, 114]().

Sources:
* [tests/ida_register_logic_probe.py:1-94]()
* [tests/ida_get_pc32_rejections.py:1-152]()

## Run and Verify Harnesses (`run_*/verify_*`)

The `run_*/verify_*` scripts provide the automation layer for executing the IDA probes and verifying their outputs. They manage the IDA Pro environment, capture logs, and compare results against expected baselines or archived data.

### `run_ida_smoke.py`

This script [tests/run_ida_smoke.py]() is a general-purpose harness for running an IDAPython smoke probe in an isolated and reproducible IDA process. It sets up a clean environment, copies necessary files, and executes IDA with the specified probe.

Key features:
* **Isolation**: Creates a disposable directory for each run, ensuring a clean IDA environment. It controls `IDAUSR` and other environment variables [tests/run_ida_smoke.py:38-48, 188-197]().
* **Artifact Attribution**: Records SHA-256 hashes of the input binary, Chernobog plugin, executed script, and IDA executable before and after the run [tests/run_ida_smoke.py:55-69, 80-81, 187](). This ensures that the exact versions of all components are known for reproducibility.
* **Configuration Control**: Inherited `CHERNOBOG_*` environment variables are removed, and explicit `--set` assignments are applied, preventing silent changes to the plugin's behavior [tests/run_ida_smoke.py:167-174, 209-210]().
* **Log Verification**: Expects a specific regular expression (defaulting to a Chernobog PASS marker) in the IDA log output [tests/run_ida_smoke.py:35-36, 130-137]().
* **Error Handling**: Classifies various failure modes, including process return codes, missing log markers, and internal IDA errors [tests/run_ida_smoke.py:36-37, 145-147, 240-241, 245-246]().

The `main` function [tests/run_ida_smoke.py:165-360]() orchestrates the entire process:
1. Parses command-line arguments [tests/run_ida_smoke.py:166]().
2. Validates tool paths (IDA, plugin, license) [tests/run_ida_smoke.py:175-180]().
3. Prepares the run directory, copying `ida.reg` and `ida-config.json` from a template [tests/run_ida_smoke.py:188-197]().
4. Constructs the IDA command line, including the `-S` argument for the probe script and `-L` for the log file [tests/run_ida_smoke.py:211-220]().
5. Executes IDA using `subprocess.run` [tests/run_ida_smoke.py:221]().
6. Collects and reports various metrics and statuses in a `run.json` file [tests/run_ida_smoke.py:250-359]().

### `verify_register_logic_archive.py`

This script [tests/verify_register_logic_archive.py]() verifies archived reports for the `register_logic` tests. It takes a gzipped JSON archive as input, decompresses it, and performs a series of assertions against its content.

The `verify` function [tests/verify_register_logic_archive.py:32-87]() checks:
* **Schema Version**: Ensures the archive conforms to the expected schema [tests/verify_register_logic_archive.py:33]().
* **Image IDs and Hashes**: Verifies SHA-256 hashes of source files, IDA, and plugin binaries [tests/verify_register_logic_archive.py:34-38, 48-50, 75-76]().
* **Native Output**: Checks the stdout from the native `register_logic_main.c` execution [tests/verify_register_logic_archive.py:42]().
* **IDA Probe Results**: Iterates through "prior" and "current" IDA runs, verifying that the `run_ida_smoke.py` harness reported success (`passed`, `errors`, `artifacts_unchanged`, `expected_log_found`, `internal_error_found`) [tests/verify_register_logic_archive.py:51-54]().
* **Proof Counts**: Asserts the number of "setcc-value" native proofs found by the IDA probe for each `rl_*` function, distinguishing between `NEW`, `STABLE`, and `UNKNOWN` categories [tests/verify_register_logic_archive.py:55-65]().
* **Regression Status**: Checks the status of regression tests included in the archive [tests/verify_register_logic_archive.py:73-76]().

This verification script is crucial for ensuring that changes to Chernobog's analysis do not introduce regressions and that the analysis results remain consistent over time.

Sources:
* [tests/run_ida_smoke.py:1-360]()
* [tests/verify_register_logic_archive.py:1-100]()
* [docs/IDA_RUN_REPORT.md:1-112]()

### Diagram: `run_ida_smoke.py` Data Flow

```mermaid
graph TD
    subgraph "Host Environment"
        A[User/CI] --> B(run_ida_smoke.py)
        B -- "--input binary" --> C[Input Binary]
        B -- "--script ida_probe.py" --> D[IDA Probe Script]
        B -- "--plugin chernobog.dll/so" --> E[Chernobog Plugin]
        B -- "--ida idat.exe/idat64" --> F[IDA Executable]
        B -- "--ida-user-template ~/.idapro" --> G[IDA User Template (ida.reg, ida-config.json)]
        B -- "--output-dir /tmp/run_dir" --> H[Output Directory (Optional)]
        B -- "--set CHERNOBOG_OPT=VAL" --> I[Environment Overrides]
    end

    subgraph "run_ida_smoke.py Execution"
        B --> J{Prepare Run Directory}
        J -- "Creates if not exists" --> K[Disposable Run Directory]
        K -- "Copies ida.reg, ida-config.json" --> L[IDAUSR Directory (inside Run Dir)]
        K -- "Copies plugin" --> M[Plugins Directory (inside IDAUSR)]
        K -- "Copies probe" --> N[Probe Directory (inside Run Dir)]
        K -- "Copies input binary" --> O[Input Binary Copy (inside Run Dir)]
        J -- "Calculates SHA256" --> P[Initial Hashes (Input, Plugin, Script, IDA)]
        J -- "Sets up environment variables" --> Q[Controlled Environment]
    end

    subgraph "IDA Pro Execution (subprocess)"
        Q --> R(IDA Executable)
        R -- "-S N/ida_probe.py" --> N
        R -- "-L K/ida.log" --> S[IDA Log File (inside Run Dir)]
        R -- "Loads M/chernobog.dll" --> M
        R -- "Analyzes O/binary" --> O
        R -- "Calls chernobog_native_evidence" --> T[Chernobog Plugin Analysis]
        T -- "Generates JSON evidence" --> U[IDA Probe Output (e.g., register_logic.json)]
        R -- "Prints log messages" --> S
    end

    subgraph "run_ida_smoke.py Post-processing"
        R -- "Returns exit code" --> V{Process Results}
        V -- "Reads S/ida.log" --> W[Log Content]
        V -- "Checks for expected pattern" --> X{Log Pattern Match?}
        V -- "Checks for internal errors" --> Y{Internal Error?}
        V -- "Calculates SHA256 after" --> Z[Final Hashes (IDA, Plugin, Input)]
        V -- "Compares hashes" --> AA{Artifacts Unchanged?}
        V -- "Collects metrics" --> BB[Elapsed Time, Return Codes]
        V -- "Generates JSON report" --> CC[run.json (inside Run Dir)]
    end

    CC --> B
    B -- "Returns runner exit code" --> A
```
Sources:
* [tests/run_ida_smoke.py:1-360]()
* [docs/IDA_RUN_REPORT.md:1-112]()

### Diagram: `verify_register_logic_archive.py` Data Flow

```mermaid
graph TD
    subgraph "Verification Process"
        A[User/CI] --> B(verify_register_logic_archive.py)
        B -- "--archive VMP_REGISTER_LOGIC_CAPTURE.json.gz" --> C[Archived Report (GZipped JSON)]
        B -- "--root /path/to/chernobog" --> D[Chernobog Root Directory]
    end

    subgraph "Archive Processing"
        B --> E{Decompress Archive}
        E -- "Decompressed JSON" --> F[Capture Data (JSON)]
        F -- "schema" --> G[Schema Version Check]
        F -- "linux32_image_id" --> H[Linux32 Image ID Check]
        F -- "sources" --> I[Source File Hashes]
        F -- "architectures" --> J[Architecture-Specific Data (x86_64, i386)]
        F -- "status_regressions" --> K[Regression Data]
        F -- "protected_97" --> L[Protected Sample Data]
    end

    subgraph "Data Verification"
        I -- "name, expected_hash" --> M{Verify Source File Hashes}
        M -- "Reads D/name" --> N[Actual Source File Content]
        N -- "Calculates SHA256" --> O[Actual Source Hash]
        M -- "Compares O to expected_hash" --> P{Hash Match?}

        J -- "pair (native_stdout, binary_sha256, prior, current)" --> Q{Verify Architecture Pair}
        Q -- "native_stdout" --> R[Native Output Check]
        Q -- "binary_sha256" --> S[Binary Hash Check]
        Q -- "prior.run, current.run" --> T[Run Report Checks (input_sha256, script_sha256, ida_sha256, return_codes, log_found, internal_error)]
        Q -- "prior.probe, current.probe" --> U[Probe Report Checks (passed, errors)]
        U -- "captures[name].records" --> V{Proof Count and Content Check}
        V -- "kind='setcc-value', truth='native-proof', fresh='true'" --> W[Filtered Proofs]
        W -- "len(W) == expected_count" --> X{Proof Count Match?}
        W -- "value='0x1', width_bits='8'" --> Y{Proof Content Match?}

        K --> Z{Verify Regression Data}
        L --> AA{Verify Protected Sample Data}
    end

    P -- "All pass" --> B
    X -- "All pass" --> B
    Y -- "All pass" --> B
    R -- "All pass" --> B
    S -- "All pass" --> B
    T -- "All pass" --> B
    U -- "All pass" --> B
    Z -- "All pass" --> B
    AA -- "All pass" --> B
    B -- "Prints success/failure" --> A
```
Sources:
* [tests/verify_register_logic_archive.py:1-100]()
* [docs/VMP_REGISTER_LOGIC.md:74-79]()

## Smoke Tests

Chernobog employs several smoke tests to quickly verify basic functionality and plugin integration with IDA. These are typically simple IDA Python probes executed by the `run_ida_smoke.py` harness.

*   **`ida_rax_deobf_smoke.py`**: This probe [tests/ida_rax_deobf_smoke.py]() tests the automatic RAX-before-deobfuscation integration. It loads a specific function (the Aldaz Frida-check fixture), decompiles it, and verifies that expected runtime literals are present in the pseudocode. It also checks that a second decompilation does not alter materialized data bytes, indicating that byte-patching MBA passes are not re-run unnecessarily [tests/ida_rax_deobf_smoke.py:68-76]().
*   **`ida_rax_gui_lifecycle_smoke.py`**: This probe tests the lifecycle of the RAX GUI components.
*   **`ida_stack_ownership_smoke.py`**: Verifies correct stack ownership analysis.
*   **`ida_native_ownership_smoke.py`**: Checks native ownership analysis.
*   **`ida_numeric_cfstring_smoke.py`**: Tests the handling of numeric CFStrings.
*   **`ida_early_writable_read_smoke.py`**: Verifies early writable read analysis.

These smoke tests ensure that core functionalities of the Chernobog plugin are working as expected within the IDA Pro environment.

Sources:
* [tests/ida_rax_deobf_smoke.py:1-87]()

---

# Page: Protected Sample Corpora

# Protected Sample Corpora

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PROTECTED_SAMPLE_CORPUS.md](docs/PROTECTED_SAMPLE_CORPUS.md)
- [docs/VMP_DIRECTION_FLAGS.md](docs/VMP_DIRECTION_FLAGS.md)
- [docs/VMP_DIRECTION_FLAGS_EVIDENCE.json](docs/VMP_DIRECTION_FLAGS_EVIDENCE.json)
- [docs/VMP_HELLO_FIXTURE.md](docs/VMP_HELLO_FIXTURE.md)
- [docs/VMP_HIKARI_ENTRY_CONTROL.md](docs/VMP_HIKARI_ENTRY_CONTROL.md)
- [docs/VMP_HIKARI_ENTRY_CONTROL_EVIDENCE.json](docs/VMP_HIKARI_ENTRY_CONTROL_EVIDENCE.json)
- [docs/VMP_MOROK_ENTRY_CONTROL.md](docs/VMP_MOROK_ENTRY_CONTROL.md)
- [docs/VMP_MOROK_ENTRY_CONTROL_EVIDENCE.json](docs/VMP_MOROK_ENTRY_CONTROL_EVIDENCE.json)
- [docs/VMP_MOROK_KEYGEN_PAIRED_CONTROL.md](docs/VMP_MOROK_KEYGEN_PAIRED_CONTROL.md)
- [docs/VMP_MOROK_KEYGEN_PAIRED_CONTROL_EVIDENCE.json](docs/VMP_MOROK_KEYGEN_PAIRED_CONTROL_EVIDENCE.json)
- [docs/VMP_MOROK_PAIRED_CONTROL.md](docs/VMP_MOROK_PAIRED_CONTROL.md)
- [docs/VMP_MOROK_PAIRED_CONTROL_EVIDENCE.json](docs/VMP_MOROK_PAIRED_CONTROL_EVIDENCE.json)
- [docs/VMP_MOROK_RUNTIME_TRACE.md](docs/VMP_MOROK_RUNTIME_TRACE.md)
- [docs/VMP_MOROK_UNPACKED_ENTRY.md](docs/VMP_MOROK_UNPACKED_ENTRY.md)
- [docs/VMP_MOROK_UNPACKED_ENTRY_EVIDENCE.json](docs/VMP_MOROK_UNPACKED_ENTRY_EVIDENCE.json)
- [docs/VMP_PROCESS_TERMINATION.md](docs/VMP_PROCESS_TERMINATION.md)
- [docs/VMP_PROCESS_TERMINATION_EVIDENCE.json](docs/VMP_PROCESS_TERMINATION_EVIDENCE.json)
- [docs/VMP_PROTECTED_STRINGS.md](docs/VMP_PROTECTED_STRINGS.md)
- [docs/VMP_PROTECTED_STRINGS_EVIDENCE.json](docs/VMP_PROTECTED_STRINGS_EVIDENCE.json)
- [docs/VMP_REVIEW_EVIDENCE.json](docs/VMP_REVIEW_EVIDENCE.json)
- [docs/VMP_SUPPLIED_HELLO_EVIDENCE.json](docs/VMP_SUPPLIED_HELLO_EVIDENCE.json)
- [docs/VMP_SUPPLIED_HELLO_IDA_EVIDENCE.json](docs/VMP_SUPPLIED_HELLO_IDA_EVIDENCE.json)
- [docs/VMP_SUPPLIED_MOROK_AUDIT.md](docs/VMP_SUPPLIED_MOROK_AUDIT.md)
- [docs/VMP_SUPPLIED_MOROK_AUDIT_EVIDENCE.json](docs/VMP_SUPPLIED_MOROK_AUDIT_EVIDENCE.json)
- [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md](docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md)
- [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR_CAPTURE.json](docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR_CAPTURE.json)
- [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR_EVIDENCE.json](docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR_EVIDENCE.json)
- [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md](docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md)
- [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS_EVIDENCE.json](docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS_EVIDENCE.json)
- [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS_NOCHAIN_CAPTURE.json.gz](docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS_NOCHAIN_CAPTURE.json.gz)
- [docs/VMP_SUPPLIED_MOROK_SYSCALL_CAPTURE.json.gz](docs/VMP_SUPPLIED_MOROK_SYSCALL_CAPTURE.json.gz)
- [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md](docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md)
- [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS_EVIDENCE.json](docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS_EVIDENCE.json)
- [docs/VMP_SUPPLIED_SAMPLES.md](docs/VMP_SUPPLIED_SAMPLES.md)
- [tests/ida_protected_strings_probe.py](tests/ida_protected_strings_probe.py)
- [tests/morok_qemu_packed_entry.py](tests/morok_qemu_packed_entry.py)
- [tests/run_morok_keygen_control.py](tests/run_morok_keygen_control.py)
- [tests/run_morok_packed_execution_census.py](tests/run_morok_packed_execution_census.py)
- [tests/run_morok_paired_control.py](tests/run_morok_paired_control.py)
- [tests/run_morok_syscall_census.py](tests/run_morok_syscall_census.py)
- [tests/run_supplied_hello_pair.py](tests/run_supplied_hello_pair.py)
- [tests/run_supplied_morok_keygen_pair.py](tests/run_supplied_morok_keygen_pair.py)
- [tests/run_vmp_corpus.py](tests/run_vmp_corpus.py)
- [tests/run_vmp_strings.py](tests/run_vmp_strings.py)
- [tests/verify_morok_packed_entry.py](tests/verify_morok_packed_entry.py)
- [tests/verify_morok_packed_execution_census.py](tests/verify_morok_packed_execution_census.py)
- [tests/verify_morok_syscall_census.py](tests/verify_morok_syscall_census.py)
- [tests/vmp_corpus/morok_fixed_time.c](tests/vmp_corpus/morok_fixed_time.c)
- [tests/vmp_corpus_tests.py](tests/vmp_corpus_tests.py)

</details>



This page details the protected sample binaries used for testing and analysis within the Chernobog project. It covers the supplied VMP, Hikari, and Morok samples, their identifying characteristics, and the methodologies used to analyze their behavior, including keygen functionality and syscall censuses.

## Supplied Protected Sample Identities

The Chernobog project utilizes a corpus of user-supplied protected binaries. These samples are identified by their file format, byte size, and SHA-256 hash. The protector labels (VMP, Hikari, Morok) are based on user attribution, as the exact protector builds, settings, and seeds are often unknown.

The following table lists the core samples in the corpus:

| Repository-relative file | Format | Bytes | SHA-256 |
|---|---|---:|---|
| `samples/foo_x86_orig` | Mach-O x86-64 executable | 12,456 | `443b0a464d7de68c5a26a3e31a92e694356ccd1eef3127d522309ac672ecc7c7` |
| `samples/foo_x86_vmp` | Mach-O x86-64 executable | 2,618,368 | `c61935fe4f8a66a6d36e8c0027341a55b816833005dc0006dc0fdbdb342938a5` |
| `samples/boo-linux-x86_64-static` | stripped static ELF x86-64 | 1,049,528 | `730f6adfba4cb7179320c96a3a5b24856059f1c4ba24bad25b969d74e4054a27` |
| `samples/int_woma_keygen-linux-x86_64-static` | stripped static ELF x86-64 | 1,250,120 | `7d1971b1db221174caac0a5922a7452e1bebe214ca2355ab36c889a635699fd9` |
| `samples/hikari-console-max-stable.uu` | Mach-O arm64 executable | 1,536,488 | `20824d7dfdc0d8353bb31e9ab1b8aed24ca506da3ef7e2df40f89a9c24598faa` |

The `.uu` suffix on the Hikari sample is misleading; its file header indicates it is a Mach-O arm64 executable and should be loaded directly [docs/PROTECTED_SAMPLE_CORPUS.md:17-19]().

The Morok samples (`boo-linux-x86_64-static` and `int_woma_keygen-linux-x86_64-static`) are byte-identical to binaries found in a sibling `morok` checkout. Candidate original sources for these are `boo.c` and `programs/int_woma_keygen.c` [docs/PROTECTED_SAMPLE_CORPUS.md:21-26](). The Morok release audit for the keygen sample (SHA-256 `50ada89cf93c8167b384a835277ccf8ab2d9be636e27968be59ff16ef6fba149`) records 52/52 sealed manifests with native packing required [docs/PROTECTED_SAMPLE_CORPUS.md:32-34]().

Sources:
- [docs/PROTECTED_SAMPLE_CORPUS.md:9-15]()
- [docs/PROTECTED_SAMPLE_CORPUS.md:17-19]()
- [docs/PROTECTED_SAMPLE_CORPUS.md:21-26]()
- [docs/PROTECTED_SAMPLE_CORPUS.md:32-34]()

### Keygen Behavior Analysis

The `int_woma_keygen-linux-x86_64-static` sample's behavior is extensively analyzed. A comparison is made between the supplied keygen ELF and a clean build of its candidate Morok source (`programs/int_woma_keygen.c`) [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md:3-11](). This comparison uses five stdin cases and verifies exit status, stdout, and stderr byte-for-byte [docs/PROTECTED_SAMPLE_CORPUS.md:47-50](). The `tests/run_supplied_morok_keygen_pair.py` script orchestrates this comparison [tests/run_supplied_morok_keygen_pair.py]().

To ensure consistent time-dependent output, both binaries are run sequentially within a single Linux/amd64 container, and the system time (`date +%s`) is checked before and after execution to confirm it remains identical [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md:15-19]().

The `VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR_CAPTURE.json` file retains exact inputs, epochs, statuses, byte counts, stream hashes, and equality results [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md:36-38]().

Sources:
- [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md:3-11]()
- [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md:15-19]()
- [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md:36-38]()
- [docs/PROTECTED_SAMPLE_CORPUS.md:47-50]()
- [tests/run_supplied_morok_keygen_pair.py]()

### Syscall Censuses

To understand the runtime behavior of the Morok keygen, syscall censuses are performed using QEMU's `-strace` option. This determines if the processes fork and if any logged process modifies the page protection of the packed section [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:3-6]().

The supplied keygen's packed section is identified as `[0x4c0000, 0x500000)` (262,144 bytes), while a distinct fixed-seed control sample has a packed section at `[0x430000, 0x440000)` (65,536 bytes) [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:10-11](). The `tests/run_morok_syscall_census.py` script executes these analyses [tests/run_morok_syscall_census.py]().

The `inventory` function in `run_morok_syscall_census.py` [tests/run_morok_syscall_census.py:41-86]() parses the QEMU `-strace` output to identify:
- `fork` and `vfork` calls [tests/run_morok_syscall_census.py:42-45]()
- Root and child PIDs [tests/run_morok_syscall_census.py:46-51]()
- `clone` calls [tests/run_morok_syscall_census.py:52-52]()
- `mprotect` calls and their intersection with the packed section [tests/run_morok_syscall_census.py:57-69]()

The `verify_morok_syscall_census.py` script [tests/verify_morok_syscall_census.py]() is used to independently check the archived syscall and process-tree traces. It verifies the integrity of the captured data against expected hashes and inventories [tests/verify_morok_syscall_census.py:90-137]().

The syscall census for the supplied keygen shows 4 forks and 1 `clone` call per run, with 14 `mprotect` calls, but **zero** `mprotect` calls intersecting the packed section [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:24-28](). In contrast, the fixed-seed positive control logs two `mprotect` calls that transition its packed section to read/write and then read/execute [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:31-33](). This indicates that the supplied keygen's packed section is not activated during these specific test runs.

#### Syscall Census Data Flow

The following diagram illustrates the data flow for the Morok keygen syscall census:

```mermaid
graph TD
    A[tests/run_morok_syscall_census.py] --> B{Docker Container (QEMU)}
    B -- "Executes samples/int_woma_keygen-linux-x86_64-static" --> C[QEMU -strace Output (stderr)]
    B -- "Executes fixed-seed control" --> C
    C -- "Parsed by inventory() in run_morok_syscall_census.py" --> D[Syscall Inventory (JSON)]
    D -- "Stored in output-dir" --> E[VMP_SUPPLIED_MOROK_SYSCALL_CAPTURE.json.gz]
    E -- "Unpacked by unpack() in verify_morok_syscall_census.py" --> F[Raw Syscall Logs & Report]
    F -- "Verified by verify_files() in verify_morok_syscall_census.py" --> G[Verification Report (JSON)]

    subgraph "QEMU Guest Execution"
        B
        C
    end

    subgraph "Host-side Processing"
        A
        D
        E
        F
        G
    end
```
Sources:
- [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:3-6]()
- [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:10-11]()
- [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:24-28]()
- [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:31-33]()
- [tests/run_morok_syscall_census.py]()
- [tests/run_morok_syscall_census.py:41-86]()
- [tests/verify_morok_syscall_census.py]()
- [tests/verify_morok_syscall_census.py:90-137]()

### Packed Section Execution Census

Complementing the syscall census, a packed section execution census is performed using QEMU's `exec,nochain` logging to observe block starts within the packed section [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md:3-6](). The `tests/run_morok_packed_execution_census.py` script [tests/run_morok_packed_execution_census.py]() is responsible for capturing these traces.

The `trace_counts` function in `tests/verify_morok_packed_execution_census.py` [tests/verify_morok_packed_execution_census.py:24-44]() parses the QEMU trace logs to:
- Count executed blocks.
- Identify the first executed program counter (PC).
- Determine if any executed blocks fall within the defined packed section.

The `verify_morok_packed_execution_census.py` script [tests/verify_morok_packed_execution_census.py]() verifies the integrity and content of these execution traces.

The results show that for the five supplied keygen inputs, **no block start** is logged within its packed section [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md:45-48](). The fixed-seed positive control, however, logs 9,638 block starts within its distinct packed section [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md:43-44](). This reinforces the conclusion that the supplied keygen's packed section is not executed under these test conditions.

#### Packed Section Execution Census Data Flow

```mermaid
graph TD
    A[tests/run_morok_packed_execution_census.py] --> B{Docker Container (QEMU)}
    B -- "Executes samples/int_woma_keygen-linux-x86_64-static" --> C[QEMU exec,nochain Log (stdout/stderr)]
    B -- "Executes fixed-seed control" --> C
    C -- "Parsed by trace_counts() in verify_morok_packed_execution_census.py" --> D[Execution Block Counts & PCs]
    D -- "Stored in output-dir" --> E[VMP_SUPPLIED_MOROK_PACKED_CENSUS_NOCHAIN_CAPTURE.json.gz]
    E -- "Unpacked by unpack() in verify_morok_packed_execution_census.py" --> F[Raw Trace Logs & Report]
    F -- "Verified by verify_files() in verify_morok_packed_execution_census.py" --> G[Verification Report (JSON)]

    subgraph "QEMU Guest Execution"
        B
        C
    end

    subgraph "Host-side Processing"
        A
        D
        E
        F
        G
    end
```
Sources:
- [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md:3-6]()
- [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md:43-44]()
- [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md:45-48]()
- [tests/run_morok_packed_execution_census.py]()
- [tests/verify_morok_packed_execution_census.py]()
- [tests/verify_morok_packed_execution_census.py:24-44]()

## Corpus Runners

The Chernobog project includes several Python scripts in the `tests/` directory designed to run and analyze these protected samples. These runners are crucial for generating the evidence documents and verifying behavioral consistency.

- `tests/run_supplied_hello_pair.py`: Compares the behavior of the original and VMP-protected `foo_x86` binaries. It checks hashes, runs multiple trials, and compares exit status, stdout, and stderr [docs/VMP_SUPPLIED_SAMPLES.md:27-31](). It also measures elapsed time and peak resident memory [docs/VMP_SUPPLIED_SAMPLES.md:36-41]().
- `tests/run_morok_keygen_control.py`: Used to build and run the clean Morok keygen source for behavioral comparison [tests/run_morok_keygen_control.py]().
- `tests/run_supplied_morok_keygen_pair.py`: Executes the paired comparison between the supplied Morok keygen and its clean build, handling time-dependent inputs [tests/run_supplied_morok_keygen_pair.py]().
- `tests/run_morok_packed_execution_census.py`: Captures QEMU `exec,nochain` traces for the Morok keygen samples to determine packed section execution [tests/run_morok_packed_execution_census.py]().
- `tests/run_morok_syscall_census.py`: Captures QEMU `-strace` logs for the Morok keygen samples to analyze syscall behavior, including forks and `mprotect` calls [tests/run_morok_syscall_census.py]().
- `tests/ida_vmp_corpus_probe.py`: An IDA Pro probe script used to inspect specific addresses and collect data within IDA for the protected samples [docs/VMP_SUPPLIED_SAMPLES.md:85-87]().

These runners often operate within isolated Docker containers to ensure reproducible execution environments and resource limits [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md:47-50](), [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md:66-70](), [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:72-75]().

Sources:
- [docs/VMP_SUPPLIED_SAMPLES.md:27-31]()
- [docs/VMP_SUPPLIED_SAMPLES.md:36-41]()
- [docs/VMP_SUPPLIED_SAMPLES.md:85-87]()
- [docs/VMP_SUPPLIED_MOROK_KEYGEN_BEHAVIOR.md:47-50]()
- [docs/VMP_SUPPLIED_MOROK_PACKED_CENSUS.md:66-70]()
- [docs/VMP_SUPPLIED_MOROK_SYSCALL_CENSUS.md:72-75]()
- [tests/run_morok_keygen_control.py]()
- [tests/run_morok_packed_execution_census.py]()
- [tests/run_morok_syscall_census.py]()
- [tests/run_supplied_morok_keygen_pair.py]()
- [tests/run_supplied_hello_pair.py]()

---

# Page: Evidence Documents and Implementation Ledger

# Evidence Documents and Implementation Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bake.toml](.bake.toml)
- [AGENTS.md](AGENTS.md)
- [docs/VMP_IMPLEMENTATION.md](docs/VMP_IMPLEMENTATION.md)
- [docs/VMP_MBA_SHIFT_AUDIT.json.gz](docs/VMP_MBA_SHIFT_AUDIT.json.gz)
- [docs/VMP_MBA_SHIFT_AUDIT.md](docs/VMP_MBA_SHIFT_AUDIT.md)
- [docs/VMP_MBA_SHIFT_SDK_AUDIT.json](docs/VMP_MBA_SHIFT_SDK_AUDIT.json)
- [docs/VMP_MBA_SHIFT_SDK_ROWS.csv](docs/VMP_MBA_SHIFT_SDK_ROWS.csv)
- [docs/VMP_OWNERLESS_DATAFLOW.md](docs/VMP_OWNERLESS_DATAFLOW.md)
- [docs/VMP_OWNERLESS_DATAFLOW_EVIDENCE.json](docs/VMP_OWNERLESS_DATAFLOW_EVIDENCE.json)
- [docs/VMP_REVIEW.md](docs/VMP_REVIEW.md)
- [src/common/x86_abstract.h](src/common/x86_abstract.h)
- [src/ida_analysis/x86_analysis.cpp](src/ida_analysis/x86_analysis.cpp)
- [tests/ida_dataflow_probe.py](tests/ida_dataflow_probe.py)
- [tests/ida_ownerless_dataflow_probe.py](tests/ida_ownerless_dataflow_probe.py)
- [tests/mba_semantic_miss.py](tests/mba_semantic_miss.py)
- [tests/mba_semantic_miss_tests.py](tests/mba_semantic_miss_tests.py)
- [tests/mba_shift_sdk_oracle.cpp](tests/mba_shift_sdk_oracle.cpp)
- [tests/run_native_dataflow.py](tests/run_native_dataflow.py)
- [tests/run_ownerless_dataflow.py](tests/run_ownerless_dataflow.py)
- [tests/score_native_edge_benchmark.py](tests/score_native_edge_benchmark.py)
- [tests/verify_mba_shift_sdk.py](tests/verify_mba_shift_sdk.py)
- [tests/vmp_native/dataflow.S](tests/vmp_native/dataflow.S)
- [tests/vmp_native/dataflow_main.c](tests/vmp_native/dataflow_main.c)
- [tests/x86_abstract_tests.cpp](tests/x86_abstract_tests.cpp)

</details>



This page details the conventions for evidence documents (`docs/VMP_*.md` and `*_EVIDENCE.json`), capture archives, and the `VMP_IMPLEMENTATION` ledger. It also discusses how these artifacts are used to track the completion of features outlined in `VMP_REVIEW.md` and identify remaining gaps. The evidence documents serve as a crucial link between the high-level requirements and the concrete implementation and verification steps within the Chernobog codebase.

## VMP Implementation Ledger (`docs/VMP_IMPLEMENTATION.md`)

The `docs/VMP_IMPLEMENTATION.md` file serves as a living ledger, tracking the progress of implementing the requirements specified in `VMP_REVIEW.md`. Each row in the ledger corresponds to a requirement from `VMP_REVIEW.md` and provides details on its implementation, the evidence collected, and its current status.

The ledger is structured as a Markdown table with three columns: "Requirement", "Implementation / evidence", and "Status" [docs/VMP_IMPLEMENTATION.md:12-13]().

*   **Requirement**: A concise description of the feature or fix being tracked, directly referencing `VMP_REVIEW.md`.
*   **Implementation / evidence**: Detailed notes on how the requirement was implemented, including specific code changes, test files, and the names of evidence documents (`VMP_*.md` and `*_EVIDENCE.json`) that verify its completion.
*   **Status**: Indicates the current state of the requirement, typically "Implemented" or "In progress". An unchecked item is considered incomplete, even if narrow tests pass [docs/VMP_IMPLEMENTATION.md:5-6]().

For example, requirement `0a` "Correct Boolean, select-mask, SETcc, and x64-width mapping errors" is marked "Implemented" with evidence pointing to `ATHENA_MAPPING.md` and `x86_abstract_tests.cpp` [docs/VMP_IMPLEMENTATION.md:14](). Requirement `1b` "Exact register and memory target recovery; unknown candidates preserved" is "In progress" with numerous citations to specific evidence documents like `NATIVE_PROOF_OWNERSHIP.md`, `VMP_NATIVE_DATAFLOW.md`, and `VMP_WRITABLE_MEMORY_TRANSFERS.md` [docs/VMP_IMPLEMENTATION.md:17]().

The ledger also establishes a baseline commit (`c4440677e39f296e18bbd6f82eab50b878cebead`) against which all work is measured [docs/VMP_IMPLEMENTATION.md:8]().

### Implementation Ledger Structure

```mermaid
graph TD
    A[VMP_IMPLEMENTATION.md] --> B{Requirement 0a: Correct Boolean, select-mask, SETcc, x64-width errors}
    A --> C{Requirement 0b: Independent paired corpus}
    A --> D{Requirement 1a: Portable stack-transfer classification}
    A --> E{Requirement 1b: Exact register and memory target recovery}
    A --> F{Requirement 1c: Push-based get-PC forms}

    B --> B1[Implementation: Corrected ATHENA_MAPPING.md]
    B --> B2[Evidence: x86_abstract_tests.cpp]
    B --> B3[Status: Implemented]

    C --> C1[Implementation: Nine variants per architecture, reserved seeds, 33,600 primary behavior records]
    C --> C2[Evidence: VMP_PAIRED_CORPUS.md, VMP_ELF32_CORPUS.md, VMP_SUPPLIED_SAMPLES.md, VMP_MOROK_ENTRY_CONTROL.md, VMP_HIKARI_ENTRY_CONTROL.md, VMP_SUPPLIED_MOROK_AUDIT.md, VMP_MOROK_PAIRED_CONTROL.md, VMP_MOROK_KEYGEN_PAIRED_CONTROL.md, VMP_MOROK_KEYGEN_IDA_BOUNDARY.md, VMP_NATIVE_CANDIDATE_REGION.md, VMP_NATIVE_RUNTIME_SHADOW.md]
    C --> C3[Status: In progress]

    D --> D1[Implementation: classify_push_return, 32/64-bit core controls]
    D --> D2[Evidence: VMP_GET_PC32_EXECUTION.md, VMP_GET_PC32_REJECTIONS.md, VMP_STACK_WORD_TRANSFERS.md, VMP_STACK_TOP_STORES.md, VMP_RET_IMM16_STACK_TRANSFER.md, VMP_GET_PC32_BLOCK_END.md]
    D --> D3[Status: In progress]

    E --> E1[Implementation: Bounded local replay, immutable-memory dependencies, persisted ownership receipts]
    E --> E2[Evidence: NATIVE_PROOF_OWNERSHIP.md, VMP_NATIVE_DATAFLOW.md, VMP_STACK_WORD_TRANSFERS.md, VMP_WRITABLE_MEMORY_TRANSFERS.md, VMP_PARTIAL_WRITABLE_MEMORY.md, VMP_WRITABLE_EXCHANGE.md, VMP_WRITABLE_LOADS.md, VMP_WRITABLE_EXTENDED_LOADS.md, VMP_STRING_IO_FLAGS.md, VMP_STRING_REPEAT_COUNT.md, VMP_REP_MOVS_LOCAL_MEMORY.md, VMP_REP_COMPARE_LOCAL.md, VMP_GET_PC32_REJECTIONS.md, VMP_OWNERLESS_128.md]
    E --> E3[Status: In progress]

    F --> F1[Implementation: Source-emitted forms, stack replay, return-address provenance/effects]
    F --> F2[Evidence: VMP_GET_PC.md, VMP_GET_PC32_BLOCK_END.md, VMP_MICROCODE.md, VMP_GET_PC_NORETURN.md, VMP_GET_PC_REGIONS.md, VMP_GET_PC_LEASES.md]
    F --> F3[Status: In progress]
```
Title: VMP Implementation Ledger Overview
Sources: [docs/VMP_IMPLEMENTATION.md:1-18]()

## Evidence Documents (`docs/VMP_*.md` and `*_EVIDENCE.json`)

Evidence documents are critical for verifying the correctness and completeness of Chernobog's analysis. These documents come in two primary forms: Markdown files (`docs/VMP_*.md`) and JSON files (`*_EVIDENCE.json`).

### Markdown Evidence Documents (`docs/VMP_*.md`)

These Markdown files provide human-readable descriptions of specific tests, analyses, or observations. They often include:

*   **Context**: The problem being addressed or the feature being tested.
*   **Methodology**: How the test was conducted, including any specific IDA Pro settings, plugin configurations, or external tools used.
*   **Observations**: Detailed descriptions of the results, often including snippets of IDA's output, pseudocode, or other relevant data.
*   **Conclusions**: How the observations confirm or refute the expected behavior, and what implications they have for the codebase.

Examples include:
*   `VMP_REVIEW.md`: The initial specification of improvements, outlining assumptions and implementation priorities [docs/VMP_REVIEW.md:1-86]().
*   `VMP_PAIRED_CORPUS.md`: Details about the generated paired corpus for testing [docs/VMP_IMPLEMENTATION.md:15]().
*   `VMP_GET_PC32_EXECUTION.md`: Evidence for `get-PC` recovery in 32-bit ELF binaries [docs/VMP_IMPLEMENTATION.md:16]().
*   `VMP_NATIVE_DATAFLOW.md`: Documentation of bounded owned-function joins and loop fixed points for register targets [docs/VMP_IMPLEMENTATION.md:17]().

### JSON Evidence Documents (`*_EVIDENCE.json`)

These JSON files store structured, machine-readable evidence generated by automated tests and probes. They typically contain:

*   **Test Metadata**: Information about the test run, such as the architecture, plugin version, and environment variables.
*   **Input Parameters**: The specific inputs or configurations used for the analysis.
*   **Raw Output**: The direct output from IDA Pro or the Chernobog plugin, often in a serialized format.
*   **Assertions and Checks**: The results of automated checks performed on the raw output, indicating success or failure.
*   **Captures**: Detailed snapshots of IDA's state or plugin-specific data structures at various points during the analysis.

These JSON files are often generated by Python scripts that interact with IDA Pro. For example, `tests/ida_dataflow_probe.py` generates JSON snapshots of evidence for owned-function dataflow [tests/ida_dataflow_probe.py:1-51](). Similarly, `tests/ida_ownerless_dataflow_probe.py` generates JSON captures for ownerless region analysis [tests/ida_ownerless_dataflow_probe.py:1-165]().

The `run_native_dataflow.py` script orchestrates the execution of native dataflow fixtures and then uses `ida_dataflow_probe.py` to inspect the production facts, storing the results in JSON format [tests/run_native_dataflow.py:1-164]().

```mermaid
graph TD
    subgraph "Evidence Generation Workflow"
        A[Python Test Script (e.g., run_native_dataflow.py)] --> B{Build Native Fixture (e.g., dataflow.S)}
        B --> C[Execute Native Fixture (e.g., dataflow_main.c)]
        C --> D[IDA Pro with Chernobog Plugin]
        D --> E[Python Probe Script (e.g., ida_dataflow_probe.py)]
        E --> F[Generate JSON Evidence (e.g., VMP_NATIVE_DATAFLOW_EVIDENCE.json)]
        F --> G[Update VMP_IMPLEMENTATION.md]
    end

    subgraph "Evidence Consumption"
        G --> H[Human Review]
        F --> I[Automated Verification]
    end
```
Title: Evidence Generation and Consumption Workflow
Sources:
- [tests/run_native_dataflow.py:1-164]()
- [tests/ida_dataflow_probe.py:1-51]()
- [tests/vmp_native/dataflow.S:1-382]()
- [tests/vmp_native/dataflow_main.c:1-114]()
- [docs/VMP_IMPLEMENTATION.md:1-18]()

## Capture Archives

Capture archives are collections of these evidence documents, often compressed (e.g., `.json.gz`), that provide a complete record of a test run or analysis session. They are crucial for:

*   **Reproducibility**: Ensuring that analysis results can be independently verified.
*   **Regression Testing**: Detecting unintended changes in behavior across different versions of the plugin or IDA Pro.
*   **Debugging**: Providing detailed context for understanding why a particular analysis succeeded or failed.

For example, `VMP_MBA_SHIFT_SDK_AUDIT.json.gz` is a capture archive related to the MBA shift audit [docs/VMP_MBA_SHIFT_SDK_AUDIT.json](). These archives are typically generated by the `run_vmp_corpus.py` script or similar test harnesses.

## `VMP_REVIEW` Gaps

The `VMP_IMPLEMENTATION.md` ledger explicitly highlights "In progress" items, which represent gaps in the full implementation of the `VMP_REVIEW.md` specification. These gaps indicate areas where further development, testing, and evidence collection are required.

For instance, many items under "Exact register and memory target recovery" [docs/VMP_IMPLEMENTATION.md:17]() are marked "In progress", indicating that while some aspects are covered, "Incomplete bytes, aliases and conflicting paths remain unresolved. ... Dynamic heap identity, other writable-memory operations, larger graphs, complete topology and legacy/plugin-absent metadata attribution remain." This level of detail helps prioritize future work.

The `VMP_REVIEW.md` document itself outlines "Assumption register" and "Implementation order" sections, which serve as a roadmap for addressing these gaps [docs/VMP_REVIEW.md:43-66](). The "Acceptance evidence" column in `VMP_REVIEW.md` specifies what constitutes a complete implementation for each change [docs/VMP_REVIEW.md:57]().

## Key Code Entities and Data Flow

The evidence documents and the implementation ledger are deeply intertwined with several key components of the Chernobog codebase.

### `x86_abstract` Namespace

The `chernobog::x86_abstract` namespace [src/common/x86_abstract.h:8-9]() defines the core abstract interpretation logic for x86 flags and words. This includes:

*   `Flag` enum: Represents individual x86 flags (CF, PF, AF, ZF, SF, OF) [src/common/x86_abstract.h:13-21]().
*   `Flags` struct: Stores the known and value bits for a set of flags, supporting `join`, `forget`, and `set` operations [src/common/x86_abstract.h:23-50]().
*   `Condition` enum: Defines the 16 architectural condition codes (e.g., `overflow`, `equal`, `below`) [src/common/x86_abstract.h:53-70]().
*   `evaluate_complete` and `evaluate` functions: Logic for evaluating conditions based on flag states [src/common/x86_abstract.h:73-131]().
*   `Word` struct: Represents a known and value bitmask for a data word, supporting `join`, `read`, and `write` operations [src/common/x86_abstract.h:159-214]().
*   `and_constant`, `or_constant`, `xor_constant`: Functions for applying bitwise operations with constants to `Word` objects [src/common/x86_abstract.h:217-238]().

These abstract interpretation components are fundamental to the "per-flag x86 analysis" mentioned in `VMP_REVIEW.md` [docs/VMP_REVIEW.md:8](), and their correctness is verified by tests like `x86_abstract_tests.cpp` [tests/x86_abstract_tests.cpp:1-173]().

### `x86_analysis.cpp`

This file contains IDA-specific analysis routines that leverage the `x86_abstract` components.

*   `decode_x86_push_immediate`: Decodes immediate values pushed onto the stack, used for `get-PC` recovery [src/ida_analysis/x86_analysis.cpp:32-42]().
*   `decode_x86_near_return_adjustment`: Decodes the stack adjustment for `RET imm16` instructions [src/ida_analysis/x86_analysis.cpp:44-60]().
*   `x86_condition`: Maps IDA's instruction types (e.g., `NN_jo`, `NN_setb`) to the abstract `Condition` enum [src/ida_analysis/x86_analysis.cpp:62-147](). This is crucial for translating IDA's instruction representation into the abstract interpretation domain.

These functions are directly related to the "Portable stack-transfer classification" and "Push-based get-PC forms" requirements in `VMP_IMPLEMENTATION.md` [docs/VMP_IMPLEMENTATION.md:16-18]().

### Python Probe Scripts

Scripts like `tests/ida_dataflow_probe.py` and `tests/ida_ownerless_dataflow_probe.py` are instrumental in generating the JSON evidence.

*   `inspect(ea)`: In `ida_dataflow_probe.py`, this function calls the Chernobog IDC API (`chernobog_native_evidence`) to retrieve evidence for a given address and then enriches it with user-defined cross-references [tests/ida_dataflow_probe.py:39-51]().
*   `inventory()`: In `ida_ownerless_dataflow_probe.py`, this function creates a SHA256 digest of the entire IDA database's bytes, heads, references, and comments. This is used to verify that read-only operations do not alter the IDB [tests/ida_ownerless_dataflow_probe.py:53-110]().
*   `inspect(name, root)`: In `ida_ownerless_dataflow_probe.py`, this function calls `chernobog_native_region_facts` to analyze an ownerless region, captures the IDB inventory before and after, and asserts that no changes occurred [tests/ida_ownerless_dataflow_probe.py:113-165]().

These scripts bridge the gap between the Chernobog plugin's internal state and external, verifiable evidence.

### Data Flow for Evidence Collection

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        IDA[IDA Pro Application]
        ChernobogPlugin[Chernobog Plugin]
        IDCDriver[IDC API (chernobog_native_evidence, chernobog_native_region_facts)]
    end

    subgraph "Test Harness"
        PythonRunner[Python Test Runner (e.g., run_native_dataflow.py)]
        ProbeScript[Python Probe Script (e.g., ida_dataflow_probe.py)]
        NativeFixture[Native Assembly Fixture (e.g., dataflow.S)]
        NativeExecutable[Compiled Native Executable]
    end

    subgraph "Evidence Storage"
        MarkdownDocs[docs/VMP_*.md]
        JSONEvidence[*_EVIDENCE.json]
        ImplementationLedger[docs/VMP_IMPLEMENTATION.md]
    end

    PythonRunner --> NativeFixture
    PythonRunner --> NativeExecutable
    PythonRunner --> IDA
    PythonRunner --> ProbeScript

    NativeExecutable -- "Execution Output" --> ProbeScript
    ProbeScript -- "Calls" --> IDCDriver
    IDCDriver -- "Queries Plugin State" --> ChernobogPlugin
    ChernobogPlugin -- "Performs Analysis" --> IDA
    ChernobogPlugin -- "Generates Proofs/Facts" --> IDCDriver

    ProbeScript -- "Serializes Results" --> JSONEvidence
    ProbeScript -- "Updates Status" --> ImplementationLedger
    HumanReview[Human Review] -- "Documents Findings" --> MarkdownDocs
    MarkdownDocs -- "References" --> JSONEvidence
    MarkdownDocs -- "Updates Status" --> ImplementationLedger
    ImplementationLedger -- "Tracks Progress" --> HumanReview
```
Title: Evidence Data Flow
Sources:
- [tests/run_native_dataflow.py:1-164]()
- [tests/ida_dataflow_probe.py:39-51]()
- [tests/ida_ownerless_dataflow_probe.py:53-165]()
- [docs/VMP_IMPLEMENTATION.md:1-18]()
- [docs/VMP_REVIEW.md:1-86]()

This comprehensive system of ledgers, evidence documents, and automated probes ensures that the development of Chernobog is transparent, verifiable, and systematically tracks progress against its stated goals.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [RAX_HYBRID.md](RAX_HYBRID.md)
- [README.md](README.md)
- [docs/VMP_COMPLETED_READ_PREFIX.md](docs/VMP_COMPLETED_READ_PREFIX.md)
- [docs/VMP_COMPLETED_READ_PREFIX_EVIDENCE.json](docs/VMP_COMPLETED_READ_PREFIX_EVIDENCE.json)
- [docs/VMP_DISJOINT_READ_STRINGS.md](docs/VMP_DISJOINT_READ_STRINGS.md)
- [docs/VMP_DISJOINT_READ_STRINGS_EVIDENCE.json](docs/VMP_DISJOINT_READ_STRINGS_EVIDENCE.json)
- [docs/VMP_IMPLEMENTATION.md](docs/VMP_IMPLEMENTATION.md)
- [docs/VMP_SINGLE_READ_CORROBORATION.md](docs/VMP_SINGLE_READ_CORROBORATION.md)
- [docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json](docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json)
- [docs/VMP_TYPED_PREDICATES_EVIDENCE.json](docs/VMP_TYPED_PREDICATES_EVIDENCE.json)
- [src/common/x86_abstract.h](src/common/x86_abstract.h)
- [src/deobf/deobf_main.cpp](src/deobf/deobf_main.cpp)
- [src/deobf/deobf_main.h](src/deobf/deobf_main.h)
- [src/deobf/rules/rule_verifier.cpp](src/deobf/rules/rule_verifier.cpp)
- [src/deobf/rules/rule_verifier.h](src/deobf/rules/rule_verifier.h)
- [src/deobf/rules/rules_predicate.cpp](src/deobf/rules/rules_predicate.cpp)
- [src/deobf/rules/rules_predicate.h](src/deobf/rules/rules_predicate.h)
- [src/hybrid/evidence_view.hpp](src/hybrid/evidence_view.hpp)
- [src/hybrid/native_read_strings.cpp](src/hybrid/native_read_strings.cpp)
- [src/ida_analysis/get_pc_ida.cpp](src/ida_analysis/get_pc_ida.cpp)
- [src/ida_analysis/native_classifier.cpp](src/ida_analysis/native_classifier.cpp)
- [src/ida_analysis/native_classifier.hpp](src/ida_analysis/native_classifier.hpp)
- [src/ida_analysis/native_engine.cpp](src/ida_analysis/native_engine.cpp)
- [src/ida_analysis/x86_analysis.cpp](src/ida_analysis/x86_analysis.cpp)
- [src/ida_analysis/x86_analysis.hpp](src/ida_analysis/x86_analysis.hpp)
- [src/plugin/component_registry.cpp](src/plugin/component_registry.cpp)
- [src/plugin/deobf_plugin.cpp](src/plugin/deobf_plugin.cpp)
- [tests/CATALOG_HARNESS.md](tests/CATALOG_HARNESS.md)
- [tests/catalog_tests.cpp](tests/catalog_tests.cpp)
- [tests/core_tests.cpp](tests/core_tests.cpp)
- [tests/evidence_tests.cpp](tests/evidence_tests.cpp)
- [tests/ida_dataflow_probe.py](tests/ida_dataflow_probe.py)
- [tests/ida_disjoint_string_probe.py](tests/ida_disjoint_string_probe.py)
- [tests/ida_get_pc32_smoke.py](tests/ida_get_pc32_smoke.py)
- [tests/ida_native_evidence_probe.py](tests/ida_native_evidence_probe.py)
- [tests/ida_native_proof_lifecycle_smoke.py](tests/ida_native_proof_lifecycle_smoke.py)
- [tests/ida_ownerless_dataflow_probe.py](tests/ida_ownerless_dataflow_probe.py)
- [tests/ida_predicate_shapes_probe.py](tests/ida_predicate_shapes_probe.py)
- [tests/ida_stack_transfer_smoke.py](tests/ida_stack_transfer_smoke.py)
- [tests/run_native_dataflow.py](tests/run_native_dataflow.py)
- [tests/run_ownerless_dataflow.py](tests/run_ownerless_dataflow.py)
- [tests/score_native_edge_benchmark.py](tests/score_native_edge_benchmark.py)
- [tests/verify_get_pc32_baseline.py](tests/verify_get_pc32_baseline.py)
- [tests/verify_predicate_shapes.py](tests/verify_predicate_shapes.py)
- [tests/vmp_native/dataflow.S](tests/vmp_native/dataflow.S)
- [tests/vmp_native/dataflow_main.c](tests/vmp_native/dataflow_main.c)
- [tests/vmp_native/native_disjoint_strings.c](tests/vmp_native/native_disjoint_strings.c)
- [tests/x86_abstract_tests.cpp](tests/x86_abstract_tests.cpp)

</details>



This page provides definitions for key terms used within the Chernobog codebase, focusing on their technical implementation, data flow, and relevant code entities.

## VMP
VMP refers to VMProtect, a commercial software protection system. Chernobog is designed to deobfuscate binaries protected by VMProtect. The `VMP_IMPLEMENTATION.md` document details the project's objective to implement and verify solutions for various VMProtect obfuscation techniques [docs/VMP_IMPLEMENTATION.md:1-6]().

Sources:
* [docs/VMP_IMPLEMENTATION.md:1-6]()

## Hikari
Hikari refers to the Hikari LLVM obfuscation framework. Chernobog is specifically designed to defeat Hikari obfuscation techniques, including control flow flattening, bogus control flow, and indirect branches/calls [README.md:8-10](). The `hikari_cfg.h` and `hikari_cfg.cpp` files are involved in recovering Hikari's control flow graph [src/deobf/handlers/hikari_cfg.h](), [src/deobf/handlers/hikari_cfg.cpp]().

Sources:
* [README.md:8-10]()
* [src/deobf/handlers/hikari_cfg.h]()
* [src/deobf/handlers/hikari_cfg.cpp]()

## Morok
Morok is another obfuscation technique that Chernobog aims to address. The codebase includes specific controls and audits for Morok-protected samples, such as `VMP_MOROK_ENTRY_CONTROL.md` and `VMP_MOROK_AUDIT.md` [docs/VMP_IMPLEMENTATION.md:15]().

Sources:
* [docs/VMP_IMPLEMENTATION.md:15]()

## MBA
MBA stands for Microcode-Based Analysis. In Chernobog, MBA refers to the rule-based simplification and deobfuscation of IDA's microcode (Intermediate Representation). This involves using patterns and rules to transform obfuscated microcode into a more readable form [README.md:26-27](). The `deobf_main.cpp` and `deobf_main.h` files are central to the microcode deobfuscation process [src/deobf/deobf_main.cpp](), [src/deobf/deobf_main.h]().

Sources:
* [README.md:26-27]()
* [src/deobf/deobf_main.cpp]()
* [src/deobf/deobf_main.h]()

## Microcode Maturity
Microcode maturity refers to the state or quality of the microcode representation within IDA Pro. Chernobog aims to improve microcode maturity by applying deobfuscation passes, making the microcode more amenable to analysis. The `MMAT_CALLS` constant is mentioned in the context of argument cleanup, indicating a level of microcode maturity where certain transformations are applied [README.md:67]().

Sources:
* [README.md:67]()

## Native Proof
A native proof is a verified conclusion about the behavior of native code, derived from Chernobog's analysis engine. These proofs are persisted in the IDA database and carry receipts with their instruction and memory dependencies. They are revoked if the underlying code or topology changes [README.md:23-24](). The `proof_receipt.hpp` file defines the structure for these receipts [src/ida_analysis/proof_receipt.hpp]().

Sources:
* [README.md:23-24]()
* [src/ida_analysis/proof_receipt.hpp]()

## Proof Receipt
A proof receipt is metadata associated with a native proof, detailing its origin, dependencies, and scope. These receipts are used to manage the lifecycle of proofs, ensuring their validity and enabling their invalidation when the underlying code changes. They are crucial for maintaining the integrity of Chernobog's analysis results [README.md:23-24]().

Sources:
* [README.md:23-24]()

## Ownerless Region
An ownerless region refers to a section of code in the IDA database that is not attributed to any function. Chernobog's analysis engine can perform bounded analysis on these regions to discover facts and potential code structures. The `analyze_x86_region` function in `x86_analysis.hpp` is used for inspecting ownerless regions [src/ida_analysis/x86_analysis.hpp:128-129](). The `ida_ownerless_dataflow_probe.py` script specifically tests the analysis of ownerless regions [tests/ida_ownerless_dataflow_probe.py:1]().

Sources:
* [src/ida_analysis/x86_analysis.hpp:128-129]()
* [tests/ida_ownerless_dataflow_probe.py:1]()

## Get-PC Gadget
A get-PC gadget is a code sequence that determines the current program counter (PC) value. Chernobog includes functionality to classify and recover these gadgets, particularly 32-bit PUSH-continuation and x64 PUSH/LEA/XCHG forms, with exact stack effects [README.md:20-21](). The `get_pc_ida.cpp` and `get_pc_ida.hpp` files implement this recovery [src/ida_analysis/get_pc_ida.cpp](), [src/ida_analysis/get_pc_ida.hpp]().

Sources:
* [README.md:20-21]()
* [src/ida_analysis/get_pc_ida.cpp]()
* [src/ida_analysis/get_pc_ida.hpp]()

## Stack Transfer
A stack transfer refers to operations that manipulate the stack pointer and return address, often used in obfuscation or for custom control flow. Chernobog classifies portable stack transfers, including those with specific widths, stack effects, and dependencies [docs/VMP_IMPLEMENTATION.md:16](). The `classify_push_return` function is involved in this classification [docs/VMP_IMPLEMENTATION.md:16]().

Sources:
* [docs/VMP_IMPLEMENTATION.md:16]()

## Opaque Predicate
An opaque predicate is a conditional expression whose truth value is known to the obfuscator but difficult for an analyzer to determine statically. Chernobog identifies and removes opaque predicates, including arithmetic identity predicates, to simplify control flow [README.md:62](). The `native_opaque.h` and `native_opaque.cpp` files are related to handling native opaque predicates [src/deobf/handlers/native_opaque.h](), [src/deobf/handlers/native_opaque.cpp]().

Sources:
* [README.md:62]()
* [src/deobf/handlers/native_opaque.h]()
* [src/deobf/handlers/native_opaque.cpp]()

## Deflattening
Deflattening is the process of reversing control flow flattening (CFF), an obfuscation technique that transforms a program's control flow into a dispatcher-based structure. Chernobog's deflattening pass uses Z3 symbolic execution to restore the original control flow graph [README.md:49-50](). This involves detecting recurrent switches and evaluating opaque predicates [README.md:54-55]().

Sources:
* [README.md:49-50]()
* [README.md:54-55]()

## rax
`rax` is an exploratory emulator, implemented as a pinned Rust static library, integrated into Chernobog. It is used for hybrid emulation, materializing runtime strings, and projecting various types of evidence (decoder, branch, memory, Z3 cross-check) into the IDA database [README.md:34-35](). The `CMakeLists.txt` file shows how `rax` is included as a vendored submodule [CMakeLists.txt:99-150]().

Sources:
* [README.md:34-35]()
* [CMakeLists.txt:99-150]()

## EmuDriver
The `EmuDriver` is a component within Chernobog responsible for driving the emulation process. It manages emulation inputs, the program model, ABI policies, and call summaries, facilitating the collection of runtime evidence [src/hybrid/emu_driver.hpp]().

Sources:
* [src/hybrid/emu_driver.hpp]()

## TargetEvidence
`TargetEvidence` represents the collected evidence for a specific target (e.g., a function or instruction). This evidence can include runtime observations, Z3 solver results, and other analysis facts. It is used to inform deobfuscation and is often serialized to JSON for storage and visualization [src/hybrid/evidence_view.hpp]().

Sources:
* [src/hybrid/evidence_view.hpp]()

## Use Snapshot
A use snapshot refers to a capture of the state of the IDA database and Chernobog's analysis results at a specific point in time. This is often used for testing and debugging, allowing for the comparison of analysis outcomes before and after certain transformations or modifications. The `inspect` function in `ida_dataflow_probe.py` creates such a snapshot [tests/ida_dataflow_probe.py:39-51]().

Sources:
* [tests/ida_dataflow_probe.py:39-51]()

## Temporal String
A temporal string is a string value recovered during runtime emulation that is associated with a specific point in time or execution path. Chernobog's `rax` engine captures these strings, even across heap allocation lifetimes and address reuse, and uses them to reconstruct string data [README.md:25](). The `native_read_strings.cpp` file is involved in this process [src/hybrid/native_read_strings.cpp]().

Sources:
* [README.md:25]()
* [src/hybrid/native_read_strings.cpp]()

## Consensus String
A consensus string is a string value that has been consistently recovered across multiple emulation runs or analysis paths. Chernobog aims to reach a consensus by semantic origin rather than heap address, providing more reliable string recovery [README.md:25](). This is part of the runtime string recovery process [README.md:28]().

Sources:
* [README.md:25]()
* [README.md:28]()

## Rule Verifier
The `RuleVerifier` is a component responsible for verifying the correctness of microcode transformation rules using a symbolic execution engine like Z3. It ensures that a rule's transformation preserves the semantic equivalence of the microcode. The `rule_verifier.cpp` and `rule_verifier.h` files define this component [src/deobf/rules/rule_verifier.cpp](), [src/deobf/rules/rule_verifier.h]().

Sources:
* [src/deobf/rules/rule_verifier.cpp]()
* [src/deobf/rules/rule_verifier.h]()

## MopKey
`MopKey` refers to a key used to identify microcode operands (`mop_t`) for pattern matching and rule application. It plays a role in the AST and pattern infrastructure, allowing for the efficient storage and retrieval of patterns based on microcode operand characteristics [src/deobf/ast.h]().

Sources:
* [src/deobf/ast.h]()

## Bounded Dataflow
Bounded dataflow is an analysis technique that limits the scope of dataflow analysis to a certain depth or number of nodes. This is used in Chernobog's native analysis engine to manage computational complexity, especially when dealing with large or complex code regions. The `bounded_dataflow.h` file defines the core logic for this [src/common/bounded_dataflow.h](). The `analyze_x86_flags_before` function, for example, takes a `depth` parameter to control the bound [src/ida_analysis/x86_analysis.hpp:55]().

Sources:
* [src/common/bounded_dataflow.h]()
* [src/ida_analysis/x86_analysis.hpp:55]()

## Evidence JSON
Evidence JSON refers to the JSON serialization format used to store and exchange analysis evidence collected by Chernobog. This format allows for structured representation of runtime events, native proofs, and other analysis results, making them inspectable and replayable. Examples include `VMP_TYPED_PREDICATES_EVIDENCE.json` and `VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json` [docs/VMP_TYPED_PREDICATES_EVIDENCE.json](), [docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json]().

Sources:
* [docs/VMP_TYPED_PREDICATES_EVIDENCE.json]()
* [docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json]()

## Capture Archive
A capture archive is a collection of data and evidence generated during an analysis run, typically for testing or documentation purposes. These archives often include IDA database snapshots, evidence JSON files, and other relevant outputs. The `docs/` directory contains examples of such archives, like those referenced in `VMP_IMPLEMENTATION.md` [docs/VMP_IMPLEMENTATION.md:15]().

Sources:
* [docs/VMP_IMPLEMENTATION.md:15]()

## Code Entity to Concept Mapping

The following diagram illustrates the relationship between some of the natural language concepts defined above and their corresponding code entities within the Chernobog codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        VMPConcept["VMP (VMProtect)"]
        HikariConcept["Hikari (LLVM Obfuscation)"]
        MorokConcept["Morok (Obfuscation)"]
        MBAConcept["MBA (Microcode-Based Analysis)"]
        NativeProofConcept["Native Proof"]
        ProofReceiptConcept["Proof Receipt"]
        OwnerlessRegionConcept["Ownerless Region"]
        GetPCCGadgetConcept["Get-PC Gadget"]
        StackTransferConcept["Stack Transfer"]
        OpaquePredicateConcept["Opaque Predicate"]
        DeflatteningConcept["Deflattening"]
        RaxConcept["rax (Emulator)"]
        EmuDriverConcept["EmuDriver"]
        TargetEvidenceConcept["TargetEvidence"]
        BoundedDataflowConcept["Bounded Dataflow"]
        RuleVerifierConcept["Rule Verifier"]
        MopKeyConcept["MopKey"]
    end

    subgraph "Code Entities"
        VMPImplDoc["docs/VMP_IMPLEMENTATION.md"]
        HikariCFG["src/deobf/handlers/hikari_cfg.h"]
        MorokImplDoc["docs/VMP_MOROK_ENTRY_CONTROL.md"]
        DeobfMain["src/deobf/deobf_main.h"]
        ProofReceiptHpp["src/ida_analysis/proof_receipt.hpp"]
        X86AnalysisHpp["src/ida_analysis/x86_analysis.hpp::analyze_x86_region"]
        GetPCIdaCpp["src/ida_analysis/get_pc_ida.cpp"]
        NativeClassifierHpp["src/ida_analysis/native_classifier.hpp::classify_push_return"]
        NativeOpaque["src/deobf/handlers/native_opaque.h"]
        PatternMatch["src/deobf/analysis/pattern_match.h"]
        CmakeRax["CMakeLists.txt::vendor/rax"]
        EmuDriverHpp["src/hybrid/emu_driver.hpp"]
        EvidenceViewHpp["src/hybrid/evidence_view.hpp"]
        BoundedDataflowH["src/common/bounded_dataflow.h"]
        RuleVerifierH["src/deobf/rules/rule_verifier.h"]
        AstH["src/deobf/ast.h::MopKey"]
    end

    VMPConcept --> VMPImplDoc
    HikariConcept --> HikariCFG
    MorokConcept --> MorokImplDoc
    MBAConcept --> DeobfMain
    NativeProofConcept --> ProofReceiptHpp
    ProofReceiptConcept --> ProofReceiptHpp
    OwnerlessRegionConcept --> X86AnalysisHpp
    GetPCCGadgetConcept --> GetPCIdaCpp
    StackTransferConcept --> NativeClassifierHpp
    OpaquePredicateConcept --> NativeOpaque
    DeflatteningConcept --> PatternMatch
    RaxConcept --> CmakeRax
    EmuDriverConcept --> EmuDriverHpp
    TargetEvidenceConcept --> EvidenceViewHpp
    BoundedDataflowConcept --> BoundedDataflowH
    RuleVerifierConcept --> RuleVerifierH
    MopKeyConcept --> AstH
```

Sources:
* [docs/VMP_IMPLEMENTATION.md]()
* [src/deobf/handlers/hikari_cfg.h]()
* [docs/VMP_MOROK_ENTRY_CONTROL.md]()
* [src/deobf/deobf_main.h]()
* [src/ida_analysis/proof_receipt.hpp]()
* [src/ida_analysis/x86_analysis.hpp:128-129]()
* [src/ida_analysis/get_pc_ida.cpp]()
* [src/ida_analysis/native_classifier.hpp]()
* [src/deobf/handlers/native_opaque.h]()
* [src/deobf/analysis/pattern_match.h]()
* [CMakeLists.txt:99-150]()
* [src/hybrid/emu_driver.hpp]()
* [src/hybrid/evidence_view.hpp]()
* [src/common/bounded_dataflow.h]()
* [src/deobf/rules/rule_verifier.h]()
* [src/deobf/ast.h]()

## Data Flow for Native Analysis Engine

The following diagram illustrates the high-level data flow within Chernobog's native analysis engine, particularly how it processes instructions and generates facts.

```mermaid
graph TD
    IDA_DB["IDA Database (IDB)"] -->|Instruction Bytes, Metadata| NativeAnalysisEngine["NativeAnalysisEngine (src/ida_analysis/native_engine.hpp)"]
    NativeAnalysisEngine -->|Decodes Instruction| X86Analysis["x86_analysis.cpp"]
    X86Analysis -->|Abstract Interpretation| X86Abstract["x86_abstract.h"]
    X86Abstract -->|Bounded Dataflow| BoundedDataflow["bounded_dataflow.h"]
    BoundedDataflow -->|Generates Facts (Flags, Registers, Memory)| NativeProof["Native Proof"]
    NativeProof -->|Persisted with Receipt| ProofReceipt["Proof Receipt (src/ida_analysis/proof_receipt.hpp)"]
    NativeAnalysisEngine -->|Classifies Stack Transfers| NativeClassifier["native_classifier.hpp"]
    NativeAnalysisEngine -->|Recovers Get-PC Gadgets| GetPCIda["get_pc_ida.hpp"]
    NativeAnalysisEngine -->|Analyzes Ownerless Regions| X86AnalysisRegion["x86_analysis.hpp::analyze_x86_region"]
    NativeProof -->|Updates IDB (Edges, Comments)| IDA_DB
    X86AnalysisRegion -->|Generates Region Facts| EvidenceJSON["Evidence JSON"]
    EvidenceJSON -->|Stored in Capture Archive| CaptureArchive["Capture Archive"]

    style IDA_DB fill:#f9f,stroke:#333,stroke-width:2px
    style NativeAnalysisEngine fill:#bbf,stroke:#333,stroke-width:2px
    style X86Analysis fill:#ccf,stroke:#333,stroke-width:1px
    style X86Abstract fill:#ddf,stroke:#333,stroke-width:1px
    style BoundedDataflow fill:#eef,stroke:#333,stroke-width:1px
    style NativeProof fill:#afa,stroke:#333,stroke-width:2px
    style ProofReceipt fill:#afa,stroke:#333,stroke-width:1px
    style NativeClassifier fill:#ccf,stroke:#333,stroke-width:1px
    style GetPCIda fill:#ccf,stroke:#333,stroke-width:1px
    style X86AnalysisRegion fill:#ccf,stroke:#333,stroke-width:1px
    style EvidenceJSON fill:#ffc,stroke:#333,stroke-width:1px
    style CaptureArchive fill:#ffc,stroke:#333,stroke-width:1px
```

Sources:
* [src/ida_analysis/native_engine.hpp]()
* [src/ida_analysis/x86_analysis.cpp]()
* [src/common/x86_abstract.h]()
* [src/common/bounded_dataflow.h]()
* [src/ida_analysis/proof_receipt.hpp]()
* [src/ida_analysis/native_classifier.hpp]()
* [src/ida_analysis/get_pc_ida.hpp]()
* [src/ida_analysis/x86_analysis.hpp:128-129]()