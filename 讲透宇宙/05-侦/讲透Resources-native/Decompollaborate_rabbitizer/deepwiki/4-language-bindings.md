<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/rabbitizer · page 4 Language Bindings · fetched 2026-11-16 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/usage_c_api.md](docs/usage_c_api.md)
- [rabbitizer/__init__.pyi](rabbitizer/__init__.pyi)
- [rabbitizer/rabbitizer_module.c](rabbitizer/rabbitizer_module.c)
- [rabbitizer/rabbitizer_module.h](rabbitizer/rabbitizer_module.h)
- [setup.py](setup.py)

</details>



This page provides a high-level overview of the language bindings available for the `rabbitizer` MIPS instruction decoding library. While the core engine is implemented in C for performance and an allocation-less footprint, these bindings provide idiomatic interfaces for Python, C++, and Rust developers.

## Overview of Bindings Architecture

The `rabbitizer` project maintains three primary wrappers that expose the core C functionality. These bindings ensure that the performance of the C implementation—specifically its allocation-less philosophy [README.md:16-17]()—is preserved while providing language-specific features like automatic memory management (RAII), exception handling, and type safety.

### Binding Strategy

The following diagram illustrates how the different language layers interface with the core C library and its underlying data structures.

**Language Binding Hierarchy**
```mermaid
graph TD
    subgraph "Language Space"
        PY["Python Extension (C API)"]
        CPP["C++ Namespace (rabbitizer::)"]
        RS["Rust Crate (rabbitizer-rs)"]
    end

    subgraph "Core C Entity Space"
        C_API["RabbitizerInstruction [src/instructions/RabbitizerInstruction.c]"]
        C_TRACKER["RabbitizerRegistersTracker [src/analysis/RabbitizerRegistersTracker.c]"]
        C_CONFIG["RabbitizerConfig_Cfg [src/common/RabbitizerConfig.c]"]
    end

    PY --> C_API
    PY --> C_TRACKER
    PY --> C_CONFIG

    CPP --> C_API
    CPP --> C_TRACKER
    CPP --> C_CONFIG

    RS --> C_API
    RS --> C_TRACKER
    RS --> C_CONFIG
```
Sources: [rabbitizer/rabbitizer_module.c:37-63](), [setup.py:14-15](), [README.md:18-23]()

---

## [Python Bindings](#4.1)

The Python bindings are implemented as a C-extension module, providing the highest performance by directly interfacing with Python's C API. They support modern Python versions (3.4 through 3.14) and utilize `abi3` (Limited API) to provide stable binary wheels across different Python versions [CHANGELOG.md:50-53]().

**Key Components:**
* **`rabbitizer.Instruction`**: Wraps the `RabbitizerInstruction` struct.
* **`rabbitizer.RegistersTracker`**: Provides data-flow analysis and register state tracking.
* **`rabbitizer.config`**: A singleton object for global library configuration.
* **Enums**: Comprehensive exports for `InstrId`, `InstrCategory`, and ABI-specific registers (e.g., `RegGprO32`).

For details, see [Python Bindings](#4.1).

**Python Entity Mapping**
```mermaid
graph LR
    subgraph "Python Entity Space"
        P_Instr["class Instruction"]
        P_Tracker["class RegistersTracker"]
        P_Config["object config"]
    end

    subgraph "C Code Entity Space"
        C_Instr["RabbitizerInstruction [rabbitizer/rabbitizer_module.h:33]"]
        C_Tracker["RabbitizerRegistersTracker [rabbitizer/rabbitizer_module.h:36]"]
        C_Cfg["RabbitizerConfig_Cfg [rabbitizer/rabbitizer_module.c:40]"]
    end

    P_Instr --> C_Instr
    P_Tracker --> C_Tracker
    P_Config --> C_Cfg
```
Sources: [rabbitizer/rabbitizer_module.c:37-63](), [rabbitizer/rabbitizer_module.h:33-37](), [rabbitizer/__init__.pyi:12-38]()

---

## [C++ Bindings](#4.2)

The C++ bindings provide a thin, header-only or statically linked wrapper around the C library. They introduce a class hierarchy that simplifies working with different MIPS variants through inheritance and RAII.

**Key Components:**
* **`rabbitizer::InstructionBase`**: The base class for all instruction types.
* **Architecture Classes**: Specific implementations like `InstructionCpu`, `InstructionRsp`, and `InstructionR5900`.
* **`rabbitizer::RegistersTracker`**: C++ wrapper for the analysis engine.
* **`rabbitizer.hpp`**: The main umbrella header for easy inclusion.

For details, see [C++ Bindings](#4.2).

Sources: [README.md:22](), [CHANGELOG.md:43-45]()

---

## [Rust Bindings](#4.3)

The Rust bindings are distributed as a crate on `crates.io`. They leverage Rust's safety features, such as the `Drop` trait for automatic cleanup and `enum` types for exhaustive instruction categorization.

**Key Components:**
* **`Instruction` Struct**: A safe wrapper that manages the lifecycle of the underlying C instruction.
* **Register Accessors**: ABI-aware methods for retrieving register names and values.
* **`build.rs`**: An automated build script that compiles the core C library and links it to the Rust binary during the Cargo build process.
* **MSRV**: Maintains a Minimum Supported Rust Version of 1.66.1 [CHANGELOG.md:153]().

For details, see [Rust Bindings](#4.3).

Sources: [README.md:102-115](), [CHANGELOG.md:43-45](), [CHANGELOG.md:216-222]()

---

## Comparison Table

| Feature | Python | C++ | Rust |
| :--- | :--- | :--- | :--- |
| **Primary Goal** | Scripting & Tooling | High-performance Integration | Safety & Modern Tooling |
| **Lifecycle** | Reference Counted | RAII / Manual | `Drop` Trait |
| **Distribution** | PyPI (Wheels) | Source | crates.io |
| **Config Access** | `rabbitizer.config` | `rabbitizer::Config` | `rabbitizer::config` |

Sources: [README.md:61-115](), [CHANGELOG.md:41-45]()

---

