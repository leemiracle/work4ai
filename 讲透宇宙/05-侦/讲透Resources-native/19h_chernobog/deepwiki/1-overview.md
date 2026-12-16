<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · page 1 Overview · fetched 2026-11-16 -->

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

