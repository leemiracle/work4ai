<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/chisel · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [core/src/main/scala/chisel3/Aggregate.scala](core/src/main/scala/chisel3/Aggregate.scala)
- [core/src/main/scala/chisel3/Data.scala](core/src/main/scala/chisel3/Data.scala)
- [core/src/main/scala/chisel3/IO.scala](core/src/main/scala/chisel3/IO.scala)
- [core/src/main/scala/chisel3/Module.scala](core/src/main/scala/chisel3/Module.scala)
- [core/src/main/scala/chisel3/RawModule.scala](core/src/main/scala/chisel3/RawModule.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala)
- [core/src/main/scala/chisel3/experimental/package.scala](core/src/main/scala/chisel3/experimental/package.scala)
- [core/src/main/scala/chisel3/internal/BiConnect.scala](core/src/main/scala/chisel3/internal/BiConnect.scala)
- [core/src/main/scala/chisel3/internal/Binding.scala](core/src/main/scala/chisel3/internal/Binding.scala)
- [core/src/main/scala/chisel3/internal/MonoConnect.scala](core/src/main/scala/chisel3/internal/MonoConnect.scala)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This document provides a high-level introduction to Chisel (Constructing Hardware in a Scala Embedded Language), explaining its purpose, architecture, and compilation flow from user Scala code to synthesizable hardware descriptions.

For detailed information about specific subsystems:
- For installation and setup, see [Installation and Setup](#2.1)
- For language constructs and types, see [Core Language Reference](#3)
- For standard library utilities, see [Standard Library](#4)
- For the compilation pipeline internals, see [Compilation Pipeline](#6)

## What is Chisel?

Chisel is an open-source hardware description language (HDL) embedded in Scala that enables designers to describe digital circuits at the register-transfer level (RTL). Unlike traditional HDLs such as Verilog or VHDL, Chisel leverages the full power of Scala as a host language, allowing designers to create parameterized, reusable hardware generators rather than fixed hardware descriptions.

**Key characteristics:**

| Aspect | Description |
|--------|-------------|
| **Host Language** | Scala (supports both Scala 2.13 and Scala 3) |
| **Output** | SystemVerilog (via FIRRTL and CIRCT) |
| **Target** | ASIC and FPGA implementations |
| **License** | Apache 2.0 (permissively licensed) |
| **Organization** | CHIPS Alliance |

Chisel code is Scala code that executes to *generate* hardware descriptions. This generator methodology enables:
- Parameterizable circuit generators (e.g., FIR filters with configurable coefficients)
- Reusable component libraries (e.g., queues, arbiters from `chisel3.util`)
- Programmatic hardware construction using Scala's language features (loops, conditionals, classes)

**Sources:** [README.md:1-18]()

## Design Philosophy

Chisel addresses limitations of traditional HDLs by treating hardware generation as a software problem. While Verilog and VHDL describe fixed circuits, Chisel programs describe *generators* that produce circuits.

```mermaid
graph LR
    A["Traditional HDL<br/>(Verilog/VHDL)"] -->|"Describes"| B["Fixed Circuit"]
    C["Chisel Scala Code"] -->|"Generates"| D["Parameterized<br/>Hardware Generator"]
    D -->|"Elaboration"| E["Circuit Instance"]
```

**Design principles:**

1. **Generator-First**: Hardware components are functions that produce circuits, not fixed descriptions
2. **Type Safety**: Leverages Scala's type system to catch errors at compile time
3. **Abstraction**: Provides high-level constructs (Bundles, Vecs) while maintaining RTL-level control
4. **Composability**: Modules can be instantiated, connected, and reused like software components
5. **Modern Toolchain**: Integrates with LLVM-based CIRCT for optimization and Verilog generation

**Sources:** [README.md:8-13](), [README.md:152-183]()

## Compilation Flow Overview

Chisel compilation follows a three-phase architecture that transforms Scala source code into synthesizable SystemVerilog:

```mermaid
graph TD
    subgraph "Phase 1: Elaboration"
        A["User Chisel Code<br/>(Scala)"] -->|"execute"| B["Builder"]
        B --> C["Internal IR<br/>(Circuit, DefModule)"]
    end
    
    subgraph "Phase 2: FIRRTL Generation"
        C --> D["Converter"]
        D --> E["FIRRTL IR<br/>(fir.Circuit)"]
        E --> F["Serializer"]
        F --> G["FIRRTL Text<br/>(.fir file)"]
    end
    
    subgraph "Phase 3: CIRCT Compilation"
        G --> H["firtool<br/>(LLVM CIRCT)"]
        H --> I["SystemVerilog<br/>(.sv files)"]
    end
    
    J["FirtoolOptions"] -.-> H
```

**Phase breakdown:**

| Phase | Component | Input | Output | Purpose |
|-------|-----------|-------|--------|---------|
| **1. Elaboration** | `Builder` | Scala code | Chisel IR | Execute Scala to construct hardware graph |
| **2. FIRRTL Gen** | `Converter` | Chisel IR | FIRRTL text | Transform to FIRRTL intermediate representation |
| **3. CIRCT** | `firtool` | FIRRTL text | SystemVerilog | Optimize and generate synthesizable Verilog |

**Key characteristics of each phase:**

**Elaboration**: The Scala code executes within a `Module()` context managed by the `Builder` singleton. During execution:
- `Data` types (UInt, SInt, Bundle, Vec) are instantiated and bound to the module
- Connections (`:=`, `<>`) record relationships in an internal command buffer
- The module hierarchy is constructed dynamically

**FIRRTL Generation**: After elaboration completes:
- The `Converter` walks the Chisel IR and generates equivalent FIRRTL IR nodes
- The `Serializer` emits textual FIRRTL (`.fir` format)
- FIRRTL serves as a stable intermediate representation

**CIRCT Compilation**: The external `firtool` binary (from LLVM CIRCT project):
- Parses FIRRTL and performs optimizations
- Lowers to HW dialect (MLIR-based hardware representation)
- Emits SystemVerilog suitable for synthesis or simulation

**Sources:** [README.md:344-348](), Diagram 1, Diagram 4

## Core Architecture

The Chisel codebase is organized into several interconnected systems. This diagram shows the major components and their relationships:

```mermaid
graph TB
    subgraph "User Interface Layer"
        A["chisel3.Data<br/>(UInt, SInt, Bundle, Vec)"]
        B["chisel3.Module<br/>chisel3.RawModule"]
        C["chisel3.util.*<br/>(Decoupled, Queue, Arbiter)"]
    end
    
    subgraph "Elaboration Engine"
        D["Builder<br/>(Global State)"]
        E["Binding System<br/>(PortBinding, WireBinding)"]
        F["Namespace<br/>(Name uniquification)"]
    end
    
    subgraph "Internal Representation"
        G["chisel3.internal.firrtl.ir<br/>(Circuit, DefModule, Command)"]
    end
    
    subgraph "Backend Interface"
        H["Converter<br/>(Chisel IR → FIRRTL IR)"]
        I["ChiselStage / CIRCTStage<br/>(Driver interface)"]
    end
    
    A --> D
    B --> D
    C --> A
    D --> E
    D --> F
    D --> G
    G --> H
    H --> I
```

**Sources:** Diagram 3, [README.md:340-353]()

## Key Components

### Data Type System

The type system forms the foundation of Chisel's hardware representation. All hardware values inherit from `Data`:

```mermaid
graph TD
    A["Data<br/>(Abstract base)"] --> B["Element<br/>(Leaf types)"]
    A --> C["Aggregate<br/>(Composite types)"]
    
    B --> D["Bits<br/>(Bit vectors)"]
    D --> E["UInt / SInt"]
    D --> F["Bool"]
    D --> G["Clock / Reset"]
    
    C --> H["Bundle<br/>(struct-like)"]
    C --> I["Vec<br/>(array-like)"]
    
    A --> J["Property<br/>(non-HW metadata)"]
```

- **Element types** (`UInt`, `SInt`, `Bool`): Represent leaf hardware values with widths
- **Aggregate types** (`Bundle`, `Vec`): Compose Elements into structures and arrays
- **Property types**: Non-synthesizable metadata for formal verification and annotation

Each `Data` instance has a `Binding` that tracks its location in the hardware graph (port, wire, register, etc.) and a direction (`Input`, `Output`, `Bidirectional`).

**Sources:** [core/src/main/scala/chisel3/Data.scala:336-402](), [core/src/main/scala/chisel3/Aggregate.scala:24-27](), Diagram 3

### Module Hierarchy

Modules are the fundamental organizational unit in Chisel, analogous to Verilog modules:

```mermaid
graph TD
    A["BaseModule<br/>(Abstract base)"] --> B["RawModule<br/>(Manual clock/reset)"]
    A --> C["BlackBox<br/>(External Verilog)"]
    B --> D["Module<br/>(Implicit clock/reset)"]
```

- **`BaseModule`**: Abstract base providing module infrastructure (ports, namespace, hierarchy)
- **`RawModule`**: Requires explicit clock and reset management
- **`Module`**: Automatically provides `clock` and `reset` ports
- **`BlackBox`**: Wrapper for external Verilog modules

Modules are instantiated via `Module(new MyModule)` which:
1. Evaluates the module constructor (elaboration)
2. Registers the module with `Builder`
3. Generates a `DefInstance` or `DefModule` component

**Sources:** [core/src/main/scala/chisel3/Module.scala:220-281](), [core/src/main/scala/chisel3/RawModule.scala:19-68](), Diagram 3

### Builder and Elaboration

The `Builder` object manages global state during hardware elaboration:

```mermaid
graph TD
    A["Builder<br/>(Global singleton)"] --> B["currentModule<br/>(Module context)"]
    A --> C["currentClock<br/>(Implicit clock)"]
    A --> D["currentReset<br/>(Implicit reset)"]
    A --> E["components<br/>(Generated modules)"]
    A --> F["blockStack<br/>(when/layer blocks)"]
    A --> G["ErrorLog<br/>(Diagnostics)"]
```

During elaboration:
1. User calls `Module(new MyModule)` which pushes a new module context
2. Module constructor executes, creating `IO()` ports and internal components
3. Connections (`:=`, `<>`) generate `Command` objects stored in the module's command buffer
4. When constructor completes, `Builder` generates a `Component` (IR representation)

The `Builder` uses thread-local state to support potential future concurrency.

**Sources:** Diagram 3, [core/src/main/scala/chisel3/Module.scala:34-103]()

### Connection Operators

Chisel provides two primary connection operators with different semantics:

| Operator | Name | Semantics | Direction |
|----------|------|-----------|-----------|
| `:=` | Mono-directional | Sink `:=` Source | Left ← Right |
| `<>` | Bulk connect | Bidirectional | Inferred per field |

**Mono-directional connect (`:=`)**:
- Left-hand side is the sink (must be writable)
- Right-hand side is the source (must be readable)
- Implemented by `MonoConnect.connect()`
- Recursively connects aggregate types field-by-field

**Bulk connect (`<>`)**:
- Direction inferred from port directions
- Implemented by `BiConnect.connect()`
- Special handling for `Analog` types (becomes `attach`)
- Allows partial connections (extra fields on one side ignored for Bundles)

Both operators:
- Validate binding contexts (visibility, module hierarchy)
- Check type compatibility (widths, field names)
- May emit single FIRRTL `Connect` or multiple field connections

**Sources:** [core/src/main/scala/chisel3/internal/MonoConnect.scala:42-254](), [core/src/main/scala/chisel3/internal/BiConnect.scala:31-224](), [core/src/main/scala/chisel3/Data.scala:545-587]()

### FIRRTL and CIRCT Integration

After elaboration, Chisel generates FIRRTL (Flexible Intermediate Representation for RTL):

```mermaid
graph LR
    A["Chisel IR<br/>(ir.Circuit, ir.Command)"] -->|"Converter"| B["FIRRTL IR<br/>(fir.Circuit, fir.Statement)"]
    B -->|"Serializer"| C["FIRRTL Text<br/>(.fir file)"]
    C -->|"firtool"| D["SystemVerilog<br/>(.sv files)"]
    E["FirtoolOptions<br/>(optimization flags)"] -.-> D
```

**Converter** ([core/src/main/scala/chisel3/firrtl/Converter.scala]()):
- Walks Chisel IR components
- Generates equivalent FIRRTL IR nodes
- Handles type extraction and expression conversion

**Serializer**:
- Emits textual FIRRTL from IR objects
- Produces `.fir` files in FIRRTL syntax

**CIRCT Integration** (`ChiselStage`, `CIRCTStage`):
- `ChiselStage`: Orchestrates Chisel elaboration and FIRRTL generation
- `CIRCTStage`: Invokes `firtool` with specified options
- `firtool` is an external binary from the LLVM CIRCT project
- Version pinned in `etc/circt.json` for reproducibility

**Sources:** Diagram 4, [README.md:15-16]()

## Standard Library

The `chisel3.util` package provides commonly-used hardware generators:

```mermaid
graph TD
    A["chisel3.util"] --> B["Interfaces<br/>(DecoupledIO, Valid)"]
    A --> C["Arbiters<br/>(Arbiter, RRArbiter)"]
    A --> D["Queues<br/>(Queue)"]
    A --> E["Utilities<br/>(Counter, LFSR, Mux1H)"]
    
    B -->|"uses"| C
    B -->|"uses"| D
```

**Key components:**

- **`DecoupledIO`**: Ready-valid interface for backpressure-capable communication
- **`Queue`**: Parameterizable FIFO with various flow control options
- **`Arbiter` / `RRArbiter`**: Fixed-priority and round-robin arbitration
- **`Counter`**: Up/down counters with optional enable
- **`LFSR`**: Linear-feedback shift register for pseudo-random generation

These utilities demonstrate Chisel's generator methodology—they are parameterizable Scala classes that produce hardware.

**Sources:** [README.md:350-351](), Diagram 6

## Repository Structure

The Chisel repository is organized into multiple subprojects:

```mermaid
graph TD
    A["chisel (root)"] --> B["core<br/>(Main Chisel implementation)"]
    A --> C["firrtl<br/>(Legacy FIRRTL support)"]
    A --> D["macros<br/>(Compiler macros)"]
    A --> E["plugin<br/>(Scalac compiler plugin)"]
    A --> F["src/main<br/>(Util library)"]
    A --> G["svsim<br/>(Simulation framework)"]
    
    B -.->|"depends on"| C
    B -.->|"depends on"| D
    B -.->|"depends on"| G
    F -.->|"depends on"| B
```

**Subproject purposes:**

| Project | Purpose | Key Files |
|---------|---------|-----------|
| **core** | Main Chisel implementation | `Data.scala`, `Module.scala`, `Aggregate.scala` |
| **firrtl** | Legacy Scala FIRRTL compiler support | Mostly deprecated, being absorbed into core |
| **macros** | Scala macros for naming, prefixing | No internal dependencies |
| **plugin** | Scalac compiler plugin for Chisel | No internal dependencies |
| **src/main** | Util library, aggregation | `chisel3.util.*` |
| **svsim** | Simulation framework | Verilator/VCS backend support |

**Build systems:**
- **SBT** (primary): Defined in `build.sbt`
- **Mill** (alternative): Defined in `build.mill`
- Both support cross-compilation for Scala 2.13 and Scala 3

**Sources:** [README.md:354-365](), Diagram 2, [.gitignore:1-28]()

## Getting Started

To use Chisel, you need:

1. **JDK 8 or later**: Java Virtual Machine
2. **SBT or Mill**: Scala build tool
3. **firtool**: CIRCT binary for Verilog generation (version pinned in `etc/circt.json`)
4. **Verilator** (optional): For simulation

**Typical project setup** (SBT):

```scala
// build.sbt
scalaVersion := "2.13.16"
val chiselVersion = "7.2.0"
addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
```

**Basic usage pattern:**

1. Define a `Module` subclass with hardware logic in constructor
2. Use `IO()` to declare ports
3. Instantiate and connect submodules
4. Generate Verilog with `ChiselStage.emitSystemVerilog()`

For detailed installation instructions, see [Installation and Setup](#2.1).

**Sources:** [README.md:217-242](), [SETUP.md:1-141]()

## Testing and Simulation

Chisel provides integrated simulation support through the `svsim` subproject:

```mermaid
graph TD
    A["Test Code<br/>(ScalaTest)"] --> B["ChiselSim API<br/>(simulate, peek, poke)"]
    B --> C["Workspace<br/>(File management)"]
    C --> D["Backend<br/>(Verilator or VCS)"]
    D --> E["Simulation Binary"]
    E -->|"stdin/stdout protocol"| F["simulation-driver.cpp<br/>(C++ harness)"]
    F -->|"DPI-C"| G["SystemVerilog Testbench"]
```

**Simulation flow:**
1. Test code calls `simulate(new MyModule) { dut => ... }`
2. Chisel generates SystemVerilog and C++ driver
3. Backend compiles to simulation binary
4. Test communicates with binary via text protocol
5. Driver translates to DPI-C calls into SV simulation

**Sources:** Diagram 5, [README.md:249-254]()

## Summary

Chisel transforms hardware design by treating it as a software problem:

- **Language**: Scala-embedded DSL for RTL design
- **Methodology**: Generator-first approach enables parameterization and reuse
- **Compilation**: Three-phase architecture (Elaboration → FIRRTL → CIRCT)
- **Type System**: Hierarchical `Data` types with static checking
- **Modules**: Hierarchical design units with automatic port management
- **Backend**: LLVM-based CIRCT toolchain for modern optimization and Verilog generation

The combination of Scala's expressiveness with RTL-level control makes Chisel particularly effective for building parameterizable hardware generators and reusable IP libraries.

**Sources:** [README.md:1-385](), All diagrams

---

