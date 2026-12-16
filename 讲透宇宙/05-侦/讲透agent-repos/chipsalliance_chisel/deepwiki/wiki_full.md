# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [README.md](README.md)
- [SETUP.md](SETUP.md)

</details>



This page introduces Chisel (Constructing Hardware in a Scala Embedded Language) and guides new users through the essential concepts needed to create digital circuits. Chisel is an open-source hardware construction language that embeds hardware description primitives within Scala, enabling designers to write parameterizable circuit generators that produce synthesizable Verilog for ASIC and FPGA targets.

For detailed installation instructions, see [Installation and Setup](#2.1). For a walkthrough of creating your first circuit, see [Your First Chisel Circuit](#2.2). For information about Chisel's internal compilation architecture, see [Compilation Pipeline](#6).

## Overview

Chisel code is written in Scala and elaborated by the `Builder` system to construct an internal representation of hardware. This representation is converted to FIRRTL (Flexible Intermediate Representation for RTL), which is then compiled by CIRCT (Circuit IR Compilers and Tools) using the `firtool` binary to produce SystemVerilog.

**Chisel Compilation Flow**

```mermaid
graph TB
    UserScala["User Scala Code<br/>(extends Module)"]
    Builder["chisel3.internal.Builder<br/>Elaboration engine"]
    ChiselIR["chisel3.firrtl.Circuit<br/>Internal IR"]
    Converter["Converter.convert<br/>FIRRTL emission"]
    FirrtlText["FIRRTL text (.fir)"]
    Firtool["firtool binary<br/>(from CIRCT)"]
    SystemVerilog["SystemVerilog (.sv)"]
    
    UserScala --> Builder
    Builder --> ChiselIR
    ChiselIR --> Converter
    Converter --> FirrtlText
    FirrtlText --> Firtool
    Firtool --> SystemVerilog
```

Sources: [README.md:8-16](), [README.md:342-348]()

## Prerequisites and Installation

To use Chisel, you need:

| Requirement | Purpose | Recommended Version |
|-------------|---------|---------------------|
| Java JDK | Runs Scala and build tools | 8 or newer |
| SBT or Mill | Build system for Scala projects | Latest stable |
| firtool | CIRCT compiler for FIRRTL→Verilog | Version specified in etc/circt.json |
| Verilator | SystemVerilog simulation | 5.0+ |

The `chisel-plugin` compiler plugin must be added to your Scala compiler, and the `chisel` library must be included as a dependency. The recommended starting point is the [chisel-template](https://github.com/chipsalliance/chisel-template) repository, which provides a pre-configured SBT project.

For detailed installation instructions for different operating systems (Ubuntu, Arch Linux, macOS, Windows), see [Installation and Setup](#2.1).

Sources: [README.md:219-232](), [SETUP.md:1-141]()

### Learning Resources

- **Chisel Bootcamp**: Interactive browser-based tutorial requiring no installation: https://mybinder.org/v2/gh/freechipsproject/chisel-bootcamp/master
- **Digital Design with Chisel**: Textbook by Martin Schoeberl (available in multiple languages)
- **Chisel Template**: Starting repository with example code: https://github.com/chipsalliance/chisel-template

Sources: [README.md:206-222]()

## Key Concepts

### Module Hierarchy

The `Module` class is the base type for hardware components in Chisel. Three primary module types exist:

**Module Type Hierarchy**

```mermaid
graph TD
    BaseModule["chisel3.BaseModule<br/>(abstract base)"]
    RawModule["chisel3.RawModule<br/>No implicit clock/reset"]
    Module["chisel3.Module<br/>Implicit clock and reset"]
    BlackBox["chisel3.BlackBox<br/>External Verilog wrapper"]
    
    BaseModule --> RawModule
    BaseModule --> BlackBox
    RawModule --> Module
```

The `Module` class provides implicit `clock: Clock` and `reset: Reset` signals. Every module must define an `io` field containing ports, typically as an `IO(new Bundle { ... })` construct.

Sources: [README.md:56-70]()

### Data Types

Chisel's type system represents hardware signals and structures:

| Type Class | Purpose | Key Types | Declaration Example |
|------------|---------|-----------|---------------------|
| `Bits` | Bit vectors | `UInt`, `SInt`, `Bool` | `val x = UInt(8.W)` |
| `Aggregate` | Composite types | `Bundle`, `Vec` | `val v = Vec(4, UInt(8.W))` |
| `Element` | Leaf types | All non-aggregate types | - |

**Data Type Hierarchy with Code Entities**

```mermaid
graph TB
    Data["chisel3.Data<br/>(trait, root type)"]
    Element["chisel3.Element"]
    Aggregate["chisel3.Aggregate"]
    Bits["chisel3.Bits"]
    UInt["chisel3.UInt"]
    SInt["chisel3.SInt"]
    Bool["chisel3.Bool"]
    Bundle["chisel3.Bundle"]
    Vec["chisel3.Vec[T]"]
    
    Data --> Element
    Data --> Aggregate
    Element --> Bits
    Bits --> UInt
    Bits --> SInt
    UInt --> Bool
    Aggregate --> Bundle
    Aggregate --> Vec
```

Width specifications use the `.W` syntax: `UInt(8.W)` creates an 8-bit unsigned integer. Literals use the `.U`, `.S`, and `.B` suffixes: `42.U`, `-5.S`, `true.B`.

Sources: [README.md:276-279]()

### Connection Operators

Chisel provides two connection operators:

- **`:=` (MonoConnect)**: Directional assignment from right to left, e.g., `wire := value`
- **`<>` (BiConnect)**: Bidirectional bulk connection for matching Bundle fields

Sources: [README.md:136-149]()

## Quick Start Example

The canonical "Blinky" LED example demonstrates core Chisel constructs. The circuit uses `RegInit` to create a register with an initial value, `Counter` from `chisel3.util` to track cycles, and `when` for conditional logic:

```scala
import chisel3._
import chisel3.util.Counter
import circt.stage.ChiselStage

class Blinky(freq: Int, startOn: Boolean = false) extends Module {
  val io = IO(new Bundle {
    val led0 = Output(Bool())
  })
  val led = RegInit(startOn.B)
  val (_, counterWrap) = Counter(true.B, freq / 2)
  when(counterWrap) {
    led := ~led
  }
  io.led0 := led
}
```

Verilog generation uses `ChiselStage.emitSystemVerilog`:

```scala
object Main extends App {
  println(
    ChiselStage.emitSystemVerilog(
      new Blinky(1000),
      firtoolOpts = Array("-disable-all-randomization", "-strip-debug-info")
    )
  )
}
```

For a detailed walkthrough of creating your first circuit, including explanations of `Module`, `IO`, `Bundle`, registers, and control flow, see [Your First Chisel Circuit](#2.2).

Sources: [README.md:54-81]()

## Development Workflow

### Project Setup

Chisel projects require a `build.sbt` file specifying the Scala version, Chisel library dependency, and compiler plugin:

```scala
scalaVersion := "2.13.16"
val chiselVersion = "7.2.0"
addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
```

The repository includes both SBT ([build.sbt]()) and Mill ([build.sc]()) build configurations. For Mill, run `./mill chisel[].compile` to compile, and `./mill chisel[].test` to run tests.

Sources: [README.md:224-232](), [README.md:297-315]()

### Generating SystemVerilog

The `circt.stage.ChiselStage` object provides methods to emit SystemVerilog:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `emitSystemVerilog(gen: => RawModule)` | `String` | Returns SystemVerilog as a string |
| `emitSystemVerilog(gen: => RawModule, args: Array[String])` | `String` | With firtool command-line options |
| `emitSystemVerilogFile(gen: => RawModule, ...)` | `String` | Writes to file, returns filename |

The `firtoolOpts` parameter accepts firtool command-line arguments as an array of strings, e.g., `Array("-disable-all-randomization", "-strip-debug-info")`.

Sources: [README.md:74-79](), [README.md:184-195]()

### Testing and Simulation

The `svsim` subproject provides simulation infrastructure. Test files use `ScalaTest` and may extend `ChiselSpec`. The simulation backends include Verilator and VCS. To run tests locally:

```bash
./mill chisel[].test
```

This requires `verilator`, `yosys`, `espresso`, `slang`, and `filecheck` on the system PATH.

Sources: [README.md:304-315](), [.github/workflows/test.yml:62-92]()

## Next Steps

Now that you have a basic understanding of Chisel, you can:

1. Create more complex designs by combining modules
2. Explore parameterized hardware using Scala's type system
3. Use more advanced features like:
   - ChiselEnum for creating state machines
   - Memory constructs (SyncReadMem, Mem)
   - Blackboxes for interfacing with external Verilog

For more detailed information, refer to:
- [Core Language Reference](#3) for detailed explanations of Chisel features
- [Advanced Features](#4) for complex designs using Chisel
- [Simulation and Testing](#6) for verifying your designs

Sources: [README.md:259-270]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/chisel-example.scala](.github/scripts/chisel-example.scala)
- [.github/scripts/generate-scala-cli-example.sh](.github/scripts/generate-scala-cli-example.sh)
- [.github/workflows/ci-circt-nightly.yml](.github/workflows/ci-circt-nightly.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala](benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala)
- [build.mill](build.mill)
- [docs/package.mill](docs/package.mill)
- [docs/src/cookbooks/testing.md](docs/src/cookbooks/testing.md)
- [docs/src/installation.md](docs/src/installation.md)
- [lit/package.mill](lit/package.mill)
- [mill](mill)
- [plugin/package.mill](plugin/package.mill)
- [release.mill](release.mill)
- [src/main/scala/chisel3/testing/scalatest/HasConfigMap.scala](src/main/scala/chisel3/testing/scalatest/HasConfigMap.scala)

</details>



This page describes how to install and configure the dependencies required to use Chisel for hardware design. It covers installing the JDK, build tools, CIRCT toolchain, and optional simulation backends. 

For information about building and testing Chisel itself from source, see [Compiling and Testing Chisel](#8.1). For project structure and repository organization, see [Repository Structure](#8.4).

## Overview of Dependencies

Chisel is a Scala library that requires several components to function:

```mermaid
graph TB
    User["User Hardware Design"]
    ChiselLib["chisel library<br/>(org.chipsalliance::chisel)"]
    Plugin["chisel-plugin<br/>(Scalac compiler plugin)"]
    JDK["Java Development Kit<br/>(JDK 8+)"]
    BuildTool["Build Tool<br/>(SBT, Mill, or Scala CLI)"]
    Firtool["firtool<br/>(CIRCT binary)"]
    Sim["Simulator (Optional)<br/>(Verilator, VCS)"]
    
    User --> ChiselLib
    User --> Plugin
    ChiselLib --> JDK
    Plugin --> JDK
    BuildTool --> JDK
    ChiselLib --> Firtool
    User --> BuildTool
    User -.Optional.-> Sim
    
    style JDK fill:#f9f9f9
    style BuildTool fill:#f9f9f9
    style Firtool fill:#f9f9f9
```

**Diagram: Chisel Dependency Tree**

The minimal installation requires only a JDK and build tool, as modern Chisel automatically manages the `firtool` binary. Simulators are only needed for running testbenches.

Sources: [README.md:217-243](), [docs/src/installation.md:40-270]()

## Quick Start with Scala CLI

The fastest way to get started is using Scala CLI, which bundles all dependencies:

1. **Install Scala CLI** following instructions at https://scala-cli.virtuslab.org/install

2. **Download the example**:
   ```bash
   curl -O -L https://github.com/chipsalliance/chisel/releases/latest/download/chisel-example.scala
   ```

3. **Run the example**:
   ```bash
   scala-cli chisel-example.scala
   ```

The example file [.github/scripts/chisel-example.scala:1-37]() demonstrates the minimal project configuration:

```scala
//> using scala 2.13.18
//> using dep org.chipsalliance::chisel:@VERSION@
//> using plugin org.chipsalliance:::chisel-plugin:@VERSION@
```

Scala CLI automatically downloads the JDK, Scala compiler, Chisel library, and compiler plugin. It does not require any pre-installed dependencies.

Sources: [docs/src/installation.md:10-38](), [.github/scripts/chisel-example.scala:1-37]()

## Java Development Kit (JDK)

### Version Requirements

Chisel requires Java 8 or newer, but Java 17+ LTS is recommended. The minimum Scala version depends on the JDK version used:

| Chisel Version | Maximum Scala | Maximum Java |
|----------------|---------------|--------------|
| 3.5.6          | 2.13.10       | 17           |
| 3.6.1          | 2.13.14       | 22           |
| 5.x            | 2.13.14       | 22           |
| 6.x            | 2.13.16       | 23           |
| 7.x            | 2.13.18       | 26           |

**Table: Chisel/Scala/Java Compatibility Matrix**

Sources: [docs/src/installation.md:108-124]()

### Installation

**Ubuntu/Debian:**
```bash
apt install -y wget gpg apt-transport-https
wget -qO - https://packages.adoptium.net/artifactory/api/gpg/key/public | gpg --dearmor | tee /etc/apt/trusted.gpg.d/adoptium.gpg > /dev/null
echo "deb https://packages.adoptium.net/artifactory/deb $(awk -F= '/^VERSION_CODENAME/{print$2}' /etc/os-release) main" | tee /etc/apt/sources.list.d/adoptium.list
apt update
apt install temurin-17-jdk
```

**macOS (Homebrew):**
```bash
brew install temurin@17
```

**Windows (Scoop):**
```bash
scoop install temurin17-jdk
```

Sources: [docs/src/installation.md:62-107](), [SETUP.md:16-19]()

## Build Tools

Chisel projects require a build tool to manage dependencies and compilation. Chisel itself uses Mill ([build.mill:1-331]()) but supports both Mill and SBT.

### Mill (Recommended)

Mill uses simpler syntax and has better command-line ergonomics. The Chisel repository includes a bootstrap script `./mill` that automatically downloads the correct Mill version based on [build.mill:1]():

```scala
//| mill-version: 1.0.6-jvm
```

**Installation:**
```bash
# Linux/macOS
curl -L https://raw.githubusercontent.com/lefou/millw/0.4.11/millw > mill && chmod +x mill
sudo mv mill /usr/local/bin/

# Windows (Scoop)
scoop install mill
```

Sources: [docs/src/installation.md:131-161](), [build.mill:1-8]()

### SBT (Traditional)

SBT is the traditional Scala build tool with extensive documentation.

**Installation:**
```bash
# Ubuntu/Debian (manual)
curl -s -L https://github.com/sbt/sbt/releases/download/v1.9.7/sbt-1.9.7.tgz | tar xvz
sudo mv sbt/bin/sbt /usr/local/bin/

# macOS (Homebrew)
brew install sbt

# Windows (Scoop)
scoop install sbt
```

Sources: [docs/src/installation.md:162-212]()

## CIRCT Toolchain (firtool)

### Automatic Management

Starting with Chisel 6.0, the version of `firtool` is automatically managed through the `firtool-resolver` library ([build.mill:87]()):

```scala
val firtoolResolver = mvn"org.chipsalliance::firtool-resolver:2.0.1"
```

The required version is specified in [etc/circt.json]() and exposed via `chisel3.BuildInfo.firtoolVersion`. The build system reads this during compilation ([build.mill:29-36]()):

```scala
val circtJson = BuildCtx.watchValue(
  os.read(BuildCtx.workspaceRoot / "etc" / "circt.json")
)

val firtoolVersion = {
  val j = _root_.upickle.default.read[Map[String, String]](circtJson)
  j("version").stripPrefix("firtool-")
}
```

```mermaid
graph LR
    EtcCirct["etc/circt.json"]
    BuildMill["build.mill"]
    FirtoolResolver["firtool-resolver library"]
    Download["Downloaded firtool binary"]
    Env["CHISEL_FIRTOOL_PATH"]
    
    EtcCirct -->|"read at build time"| BuildMill
    BuildMill -->|"version string"| FirtoolResolver
    FirtoolResolver -->|"downloads if needed"| Download
    Env -.->|"overrides"| Download
    
    style Download fill:#f9f9f9
```

**Diagram: Firtool Version Management Flow**

Sources: [build.mill:29-36](), [docs/src/installation.md:213-222]()

### Manual Installation

To override the automatic version, set the `CHISEL_FIRTOOL_PATH` environment variable to point to the directory containing your `firtool` binary. The CI workflow demonstrates this pattern ([.github/workflows/test.yml:79-83]()):

```yaml
- name: Set CHISEL_FIRTOOL_PATH
  run: |
    dir=$(dirname $(which firtool))
    echo "CHISEL_FIRTOOL_PATH=$dir" >> "$GITHUB_ENV"
```

The build system can also download CIRCT from GitHub releases ([build.mill:253-289]()):

```scala
def circt(version: String, os: String, platform: String) =
  s"https://github.com/llvm/circt/releases/download/firtool-${version}/circt-full-shared-${os}-${platform}.tar.gz"

def installDir: T[os.Path] = Task(persistent = true) {
  Task.ctx().env.get("CIRCT_INSTALL_PATH") match {
    case Some(dir) => os.Path(dir)
    case None =>
      // Download and extract
      val url = circt(v.firtoolVersion, ...)
      download(url, os.rel / "circt.tar.gz")
      os.proc("tar", "xvf", tarPath, "--strip-components=1").call(Task.dest)
      Task.dest
  }
}
```

Sources: [build.mill:243-293](), [.github/workflows/test.yml:71-90]()

## Verification Simulators (Optional)

Simulators are only required for running Chisel testbenches. The most common option is Verilator.

### Verilator

Verilator transpiles Verilog to C++ and compiles it to a binary. The CI uses the Tabby OSS Cad Suite which includes Verilator ([.github/workflows/test.yml:51-52]()):

```yaml
- name: Install Tabby OSS Cad Suite
  uses: ./.github/workflows/setup-oss-cad-suite
```

**Manual Installation:**

```bash
# Ubuntu/Debian
apt install -y verilator

# macOS
brew install verilator

# From source (recommended for latest version)
git clone https://github.com/verilator/verilator
cd verilator
git checkout v5.004
autoconf
./configure
make
sudo make install
```

Sources: [docs/src/installation.md:229-269](), [SETUP.md:39-66]()

### Other Tools

The test infrastructure also requires additional tools for comprehensive testing ([.github/workflows/test.yml:53-65]()):

- **Espresso**: Logic minimization tool
- **Slang**: SystemVerilog parser/linter  
- **FileCheck**: Pattern matching for test output verification

```bash
# Ubuntu/Debian
sudo apt install llvm-19-tools
echo "/usr/lib/llvm-19/bin" >> $GITHUB_PATH
```

Sources: [.github/workflows/test.yml:46-65](), [SETUP.md:69-87]()

## Project Setup Patterns

### Using chisel-template

The recommended approach is to start from the official template ([README.md:221-222]()):

```bash
git clone https://github.com/chipsalliance/chisel-template
cd chisel-template
```

This provides pre-configured build files and example circuits.

### Manual SBT Configuration

For manual setup, both the library and compiler plugin must be specified ([README.md:224-232]()):

```scala
// build.sbt
scalaVersion := "2.13.16"
val chiselVersion = "7.2.0"
addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
```

The `CrossVersion.full` qualifier is required because the plugin is cross-compiled for every minor Scala version ([plugin/package.mill:24-25]()):

```scala
// The plugin is compiled for every minor Scala version
override def crossFullScalaVersion = true
```

Sources: [README.md:217-243](), [plugin/package.mill:19-58]()

### Manual Mill Configuration

Mill projects use `build.mill` with a similar pattern. The Chisel repository demonstrates this structure ([build.mill:296-328]()):

```scala
trait Chisel extends CrossSbtModule with HasScala2MacroAnno with HasScalaPlugin {
  def svsimModule = svsim.cross(crossScalaVersion)
  def coreModule = core.cross(crossScalaVersion)
  
  override def moduleDeps = super.moduleDeps ++ Seq(coreModule, svsimModule)
}
```

Sources: [build.mill:296-328]()

## Dependency Resolution Flow

```mermaid
graph TB
    BuildFile["build.sbt or build.mill"]
    Maven["Maven Central"]
    PluginJar["chisel-plugin JAR"]
    ChiselJar["chisel JAR<br/>(unipublish aggregate)"]
    CoreJar["chisel-core"]
    SvsimJar["chisel-svsim"]
    MacrosJar["chisel-macros"]
    FirrtlJar["chisel-firrtl"]
    
    BuildFile -->|"fetch dependencies"| Maven
    Maven --> PluginJar
    Maven --> ChiselJar
    
    ChiselJar -->|"aggregates"| CoreJar
    ChiselJar -->|"aggregates"| SvsimJar
    ChiselJar -->|"aggregates"| MacrosJar
    ChiselJar -->|"aggregates"| FirrtlJar
    
    PluginJar -->|"-Xplugin"| Compiler["Scala Compiler"]
    ChiselJar -->|"classpath"| Compiler
    
    style Maven fill:#f9f9f9
    style Compiler fill:#f9f9f9
```

**Diagram: Dependency Resolution and Artifact Structure**

The `unipublish` module ([release.mill:37-185]()) aggregates multiple sub-projects into a single `chisel` artifact:

```scala
trait Unipublish extends ScalaModule with ChiselPublishModule {
  override def artifactName = "chisel"
  
  def components = Seq(firrtl.cross, svsim.cross, macros.cross, core.cross, chisel)
    .map(_(v.defaultCrossVersion))
}
```

This simplifies user dependencies while maintaining separate compilation units internally.

Sources: [release.mill:37-110](), [build.mill:82-84]()

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `CHISEL_FIRTOOL_PATH` | Override firtool binary location | `/usr/local/bin` |
| `CIRCT_INSTALL_PATH` | Override CIRCT installation directory | `/opt/circt` |
| `JAVA_HOME` | Specify JDK location | `/usr/lib/jvm/java-17` |

**Table: Chisel Environment Variables**

Sources: [.github/workflows/test.yml:79-84](), [build.mill:271-289]()

## Verification

To verify your installation, create a minimal test ([.github/scripts/chisel-example.scala:8-36]()):

```scala
import chisel3._
import _root_.circt.stage.ChiselStage

class Foo extends Module {
  val io = IO(new Bundle {
    val in = Input(UInt(8.W))
    val out = Output(UInt(8.W))
  })
  io.out := io.in
}

object Main extends App {
  println(ChiselStage.emitSystemVerilog(new Foo))
}
```

Successful execution should emit SystemVerilog to stdout. If using the managed firtool, Chisel will automatically download it on first use.

Sources: [.github/scripts/chisel-example.scala:8-36](), [README.md:54-81]()

---

# Page: Your First Chisel Circuit

# Your First Chisel Circuit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala-2/chisel3/BitsIntf.scala](core/src/main/scala-2/chisel3/BitsIntf.scala)
- [core/src/main/scala-3/chisel3/BitsIntf.scala](core/src/main/scala-3/chisel3/BitsIntf.scala)
- [core/src/main/scala/chisel3/Aggregate.scala](core/src/main/scala/chisel3/Aggregate.scala)
- [core/src/main/scala/chisel3/Bits.scala](core/src/main/scala/chisel3/Bits.scala)
- [core/src/main/scala/chisel3/Data.scala](core/src/main/scala/chisel3/Data.scala)
- [core/src/main/scala/chisel3/IO.scala](core/src/main/scala/chisel3/IO.scala)
- [core/src/main/scala/chisel3/Module.scala](core/src/main/scala/chisel3/Module.scala)
- [core/src/main/scala/chisel3/RawModule.scala](core/src/main/scala/chisel3/RawModule.scala)
- [core/src/main/scala/chisel3/Width.scala](core/src/main/scala/chisel3/Width.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala)
- [core/src/main/scala/chisel3/experimental/package.scala](core/src/main/scala/chisel3/experimental/package.scala)
- [core/src/main/scala/chisel3/internal/BiConnect.scala](core/src/main/scala/chisel3/internal/BiConnect.scala)
- [core/src/main/scala/chisel3/internal/Binding.scala](core/src/main/scala/chisel3/internal/Binding.scala)
- [core/src/main/scala/chisel3/internal/MonoConnect.scala](core/src/main/scala/chisel3/internal/MonoConnect.scala)
- [core/src/main/scala/chisel3/internal/firrtl/package.scala](core/src/main/scala/chisel3/internal/firrtl/package.scala)
- [src/test/scala-2/chiselTests/BoolSpec.scala](src/test/scala-2/chiselTests/BoolSpec.scala)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This page guides you through creating and testing your first Chisel circuit. You'll learn the basic structure of a Chisel module, how to define inputs and outputs, implement simple logic, and test your design. For information about installing Chisel, see [Installation and Setup](2.1).

## Basic Structure of a Chisel Module

A Chisel module is the basic building block for hardware designs, similar to modules in Verilog or entities in VHDL. Every digital circuit you create in Chisel will be contained within a module.

```mermaid
graph TD
    A["Chisel Module Structure"] --> B["import chisel3._"]
    A --> C["class MyModule extends Module { ... }"]
    C --> D["val io = IO(new Bundle { ... })"]
    C --> E["// Internal logic"]
    D --> F["Input ports"]
    D --> G["Output ports"]
```

Sources: [docs/src/cookbooks/cookbook.md:19-37](). [src/main/scala/chisel3/util/Counter.scala:30-95]().

### Required Components

1. **Imports**: Every Chisel file begins with the necessary imports, most importantly `import chisel3._`

2. **Module Definition**: A class that extends the `Module` base class

3. **IO Bundle**: Defines the inputs and outputs of your module

4. **Internal Logic**: The actual circuit implementation

## Creating a Simple Counter Module

Let's create a simple counter as our first circuit. A counter is a sequential circuit that increments its value on each clock cycle when enabled.

```mermaid
graph LR
    A["enable (Input)"] --> C["Counter"]
    B["clock (implicit)"] --> C
    C --> D["value (Output)"]
    C --> E["wrap (Output)"]
    
    subgraph "Counter Internal"
        F["Register"] --> G["Increment Logic"] --> F
        G --> H["Wrap Detection"]
    end
```

### Module Definition and IO

To create a counter, we first define a module that extends Chisel's `Module` class and declare its inputs and outputs through an IO bundle.

The basic structure would look like this:

```
import chisel3._
import chisel3.util.Counter

class MyCounter(maxValue: Int) extends Module {
  val io = IO(new Bundle {
    val enable = Input(Bool())
    val value = Output(UInt(log2Ceil(maxValue).W))
    val wrap = Output(Bool())
  })
  
  // Counter implementation will go here
}
```

Sources: [src/main/scala/chisel3/util/Counter.scala:1-30](), [docs/src/explanations/ports.md:1-26]().

### Implementing the Counter Logic

In our counter implementation, we'll use Chisel's built-in `Counter` utility. The counter needs a register to store its current value and logic to increment it when enabled.

Chisel provides a convenient `Counter` utility that creates an up-counter which increments each time its condition is true:

```
val (value, wrap) = Counter(io.enable, maxValue)
io.value := value
io.wrap := wrap
```

Sources: [src/main/scala/chisel3/util/Counter.scala:115-120]().

### Understanding the Counter Utility

The `Counter` utility returns a tuple with two values:
- `value`: The current count value (UInt type)
- `wrap`: A Boolean that is true when the counter reaches its maximum and will wrap around on the next enabled cycle

The `Counter` class internally manages:
- Creating a register to store the current count
- Logic to increment the count when enabled
- Detection of the maximum value to set the wrap signal

Sources: [src/main/scala/chisel3/util/Counter.scala:60-94]().

## Connecting Modules Together

One of Chisel's strengths is the ability to connect modules together to create more complex designs. Let's create a module that uses two counters in sequence.

```mermaid
graph LR
    A["Input"] --> B["Counter1"]
    B --> C["Counter2"]
    B --"value1"--> D["Output"]
    C --"value2"--> D
    
    subgraph "ChainedCounters Module"
        B
        C
        E["IO Bundle"]
    end
```

To connect modules, we:
1. Instantiate the module using `Module(new ModuleName(...))`
2. Connect the inputs and outputs using `:=` or `<>`

```
val counter1 = Module(new MyCounter(4))
val counter2 = Module(new MyCounter(8))
counter1.io.enable := io.enable
counter2.io.enable := counter1.io.wrap
io.value1 := counter1.io.value
io.value2 := counter2.io.value
```

Sources: [docs/src/explanations/interfaces-and-connections.md:71-103]().

## Data Types in Chisel

Chisel provides several hardware data types:

| Type | Description | Width |
|------|-------------|-------|
| `UInt` | Unsigned integer | Must specify (e.g., `UInt(8.W)`) |
| `SInt` | Signed integer | Must specify (e.g., `SInt(8.W)`) |
| `Bool` | Boolean value | 1-bit |
| `Bundle` | Group of named signals | Depends on contents |
| `Vec` | Array of similar typed elements | Depends on element type and count |

Sources: [docs/src/explanations/bundles-and-vecs.md:1-29]().

## Creating Registers

Registers are essential for creating sequential circuits. For our counter, the register is created implicitly by the `Counter` utility, but you can also create registers explicitly.

Registers in Chisel are created using:
- `Reg(type)`: Creates a register without initialization
- `RegInit(value)`: Creates a register with an initial value

```
val myRegister = Reg(UInt(8.W))
val myInitializedRegister = RegInit(0.U(8.W))
```

Sources: [docs/src/explanations/sequential-circuits.md:1-34]().

## Testing Your Chisel Circuit

Testing is an important part of hardware design. Chisel provides capabilities for testing through simulation.

Testing typically involves:
1. Creating a tester that applies inputs and checks outputs
2. Running the tester with your module

For the counter, a simple test would:
- Assert that the counter's initial value is 0
- Enable the counter and check that it increments
- Verify the wrap signal is correct

```mermaid
graph TD
    A["Chisel Test Flow"] --> B["Define Module"]
    A --> C["Define Test"]
    C --> D["Apply Inputs"]
    C --> E["Check Outputs"]
    B --> F["Simulation"]
    C --> F
    F --> G["Pass/Fail Results"]
```

## Best Practices for Naming

Proper naming makes your code more readable and maintainable:

1. Use `lowerCamelCase` for variable and method names (e.g., `myCounter`, `enableSignal`)
2. Use `UpperCamelCase` for class names (e.g., `MyCounter`, `ALUModule`)
3. Avoid using underscores in names, as they have special meaning in generated Verilog

Sources: [docs/src/explanations/naming.md:17-30](), [docs/src/cookbooks/naming.md:14-25]().

## Useful Tips for Beginners

1. **Bit width matters**: Always specify the width of your data types to avoid unexpected truncation
2. **Use meaningful names**: Clear naming helps with debugging and maintenance
3. **Start simple**: Begin with basic modules before creating complex designs
4. **Check generated Verilog**: Look at the generated Verilog to understand what hardware your Chisel code creates
5. **Use built-in utilities**: Chisel provides many utilities (like `Counter`) that simplify common tasks

## Next Steps

Now that you've created your first Chisel circuit, you can explore more complex designs:
- Learn about [Data Types](3.1) in greater depth
- Understand [Modules and IO](3.2) for creating larger designs
- Explore [Memories](3.4) for data storage
- Learn about [Decoupled Interfaces](4.1) for handshaking between modules

Sources: [docs/src/explanations/interfaces-and-connections.md:160-170]().

---

# Page: Core Language Reference

# Core Language Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This document provides a comprehensive reference for the core language features of Chisel, the Constructing Hardware in a Scala Embedded Language. It covers the fundamental building blocks, data types, and language constructs that form the basis of any Chisel hardware design. For specific implementation details about compilation to FIRRTL or backend code generation, see [Compilation Pipeline](#5).

## Overview of Chisel Core Language

Chisel is a hardware description language embedded in Scala that enables hardware designers to leverage modern programming language features while maintaining detailed control over the generated hardware. The core language consists of:

1. **Data Types** - Hardware types for representing values in circuits
2. **Modules** - Container abstraction for hardware components
3. **Connection Operators** - Methods for connecting hardware components
4. **Hardware Primitives** - Basic building blocks for creating hardware
5. **Control Structures** - Constructs for conditional and sequential logic

## Data Type Hierarchy

All hardware values in Chisel are represented as subtypes of the `Data` class, forming a type hierarchy that enables composition and hardware generation.

```mermaid
classDiagram
    class Data {
        <<abstract>>
        +chiselTypeOf() Data
        +:=(that: Data) Unit
        +<>(that: Data) Unit
        +cloneType() Data
    }
    
    class Element {
        <<abstract>>
        +width: Width
    }
    
    class Aggregate {
        <<abstract>>
        +getElements() Seq[Data]
    }
    
    class Bits {
        <<abstract>>
        +width: Width
    }
    
    class UInt {
        +apply(width: Width) UInt
    }
    
    class SInt {
        +apply(width: Width) SInt
    }
    
    class Bool {
        +apply() Bool
    }
    
    class Bundle {
        +elements: ListMap[String, Data]
    }
    
    class Vec {
        +apply(idx: UInt) T
    }
    
    class Clock {
    }
    
    class Reset {
    }
    
    class Analog {
    }
    
    class EnumType {
    }
    
    Data <|-- Element
    Data <|-- Aggregate
    Element <|-- Bits
    Element <|-- Clock
    Element <|-- Reset
    Element <|-- Analog
    Bits <|-- UInt
    Bits <|-- SInt
    Bits <|-- EnumType
    UInt <|-- Bool
    Aggregate <|-- Bundle
    Aggregate <|-- Vec
```

Sources: [core/src/main/scala/chisel3/Data.scala:327-856](). [core/src/main/scala/chisel3/Aggregate.scala:27-164](). [core/src/main/scala/chisel3/Bits.scala:15-218]().

### Element Types

Element types represent atomic (non-decomposable) data in hardware:

| Type | Description | Example Declaration | Width |
|------|-------------|---------------------|-------|
| `UInt` | Unsigned integer | `UInt(8.W)` | Explicit or inferred |
| `SInt` | Signed integer | `SInt(8.W)` | Explicit or inferred |
| `Bool` | Boolean (1-bit) | `Bool()` | Fixed at 1 |
| `Clock` | Clock signal | `Clock()` | Fixed at 1 |
| `Reset` | Reset signal | `Reset()` | Fixed at 1 |
| `AsyncReset` | Asynchronous reset | `AsyncReset()` | Fixed at 1 |
| `Analog` | Analog/inout signal | `Analog(8.W)` | Explicit only |
| `EnumType` | State enumeration | Custom defined | Implementation-specific |

Sources: [core/src/main/scala/chisel3/Bits.scala:230-407](). [core/src/main/scala/chisel3/Clock.scala:10-40](). [core/src/main/scala/chisel3/experimental/Analog.scala:26-87](). [core/src/main/scala/chisel3/ChiselEnum.scala:14-203]().

### Aggregate Types

Aggregate types combine multiple elements into structured data:

| Type | Description | Purpose |
|------|-------------|---------|
| `Bundle` | Record structure with named fields | Organizing related signals (like structs) |
| `Vec` | Indexable collection of same-type elements | Creating arrays of signals |

Sources: [core/src/main/scala/chisel3/Aggregate.scala:165-644]().

#### Creating and Using Bundles

Bundles are defined by extending the `Bundle` class and declaring fields:

```scala
class MyBundle extends Bundle {
  val field1 = UInt(8.W)
  val field2 = Bool()
  val field3 = Vec(4, SInt(16.W))
}
```

#### Creating and Using Vecs

Vecs can be created in several ways:

```scala
// Fixed size with same element type
val myVec = Vec(5, UInt(8.W))

// From a sequence of elements
val initVec = VecInit(Seq(1.U, 2.U, 3.U, 4.U))

// Using a generator function
val genVec = Vec(5, i => (i*2).U)
```

## Width Specification

Chisel tracks bit widths through the `Width` class hierarchy:

```mermaid
classDiagram
    class Width {
        <<abstract>>
        +min(that: Width) Width
        +max(that: Width) Width
        ++(that: Width) Width
        +known Boolean
        +get Int
    }
    
    class KnownWidth {
        +value: Int
    }
    
    class UnknownWidth {
    }
    
    Width <|-- KnownWidth
    Width <|-- UnknownWidth
```

Sources: [core/src/main/scala/chisel3/Width.scala:5-72]().

Width can be specified in two ways:
1. **Explicit width**: `UInt(8.W)` - creates an 8-bit unsigned integer
2. **Inferred width**: `Wire(UInt())` - width determined by connected signals

Width inference follows these rules:
- Literals have minimum required width (e.g., `5.U` has width 3)
- For operations, the output width follows standard digital design rules
  - Addition/subtraction: max(width1, width2) + 1
  - Multiplication: width1 + width2
  - Comparison: always 1 (Boolean)

## Module System

Modules are the fundamental building blocks for hardware design in Chisel, encapsulating hardware components with well-defined interfaces.

```mermaid
classDiagram
    class BaseModule {
        <<abstract>>
        +name: String
        +IO(port: Data) Data
    }
    
    class RawModule {
        +IO(port: Data) Data
    }
    
    class Module {
        +clock: Clock
        +reset: Reset
    }
    
    class BlackBox {
        +io: Record
        +params: Map[String, Param]
    }
    
    BaseModule <|-- RawModule
    RawModule <|-- Module
    RawModule <|-- BlackBox
```

Sources: [core/src/main/scala/chisel3/Module.scala:214-275](). [core/src/main/scala/chisel3/RawModule.scala:23-299](). [core/src/main/scala/chisel3/BlackBox.scala:130-175]().

### Module Types

| Type | Description | Clock/Reset | Use Case |
|------|-------------|-------------|----------|
| `Module` | Standard module with implicit clock and reset | Implicit | Most digital designs |
| `RawModule` | Module without implicit clock and reset | Explicit | Custom clock domains |
| `BlackBox` | Interface to external Verilog modules | None | Integrating external IP |

### Module Definition and Instantiation

Modules are defined by extending the appropriate base class:

```scala
class Counter(width: Int) extends Module {
  val io = IO(new Bundle {
    val enable = Input(Bool())
    val value = Output(UInt(width.W))
  })
  
  val count = RegInit(0.U(width.W))
  when (io.enable) {
    count := count + 1.U
  }
  io.value := count
}
```

Modules are instantiated using the `Module` constructor:

```scala
val counter = Module(new Counter(8))
```

## Connection Semantics

Chisel provides operators for connecting hardware components:

```mermaid
flowchart LR
    Source["Source"] -->|":="| Sink["Sink"]
    Left["Left"] <-->|"<>"| Right["Right"]
    
    subgraph mono["Mono-Connection (:=)"]
        direction LR
        src["Source drives"] --> snk["Sink"]
    end
    
    subgraph bulk["Bulk-Connection (<>)"]
        direction LR
        lft["Bidirectional"] <--> rgt["matching fields"]
    end
```

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:41-749](). [core/src/main/scala/chisel3/internal/BiConnect.scala:42-479]().

### Connection Operators

| Operator | Description | Direction | Purpose |
|----------|-------------|-----------|---------|
| `:=` | Mono-directional connection | One-way (source → sink) | Explicit signal assignment |
| `<>` | Bi-directional connection | Two-way (fields connect based on direction) | Interface connection |

The `:=` operator connects a source to a sink, driving the sink with the source's value:

```scala
// Simple assignment
wire := 10.U
// Connect from register to output
io.output := register
```

The `<>` operator connects corresponding fields in aggregates based on their directions:

```scala
// Connect module interfaces
consumer.io <> producer.io
```

### Connection Rules

1. **Directionality** - Connections must respect signal directions
   - Output/wire can drive an input (`output := input` is invalid)
   - Internal signals can be connected in either direction

2. **Width Compatibility** - Connected signals must have compatible widths
   - Same width: Always compatible
   - Different widths: Follows width adjustment rules (truncation/extension)

3. **Type Compatibility** - Connected signals must have compatible types
   - Same type: Always compatible
   - Different types: Some automatic conversions available (e.g., Bool to UInt)
   
4. **Analog Signals** - Special handling with `attach` primitive
   - Cannot use `:=` or `<>` with Analog signals
   - Must use `attach(sig1, sig2, ...)` for inout connections

## Hardware Primitives

Chisel provides several hardware primitives for building digital circuits:

| Primitive | Description | Example |
|-----------|-------------|---------|
| `Wire` | Combinational node | `val w = Wire(UInt(8.W))` |
| `Reg` | Sequential register | `val r = Reg(UInt(8.W))` |
| `RegInit` | Register with initial value | `val r = RegInit(0.U(8.W))` |
| `Mux` | Multiplexer | `Mux(sel, tval, fval)` |
| `DontCare` | Signal left unconnected | `wire := DontCare` |

### Registers and Memory

Registers are sequential elements that hold state:

```scala
// Standard register
val reg = Reg(UInt(8.W))
// Register with next value
val regNext = RegNext(io.in)
// Register with reset value
val regInit = RegInit(0.U(8.W))
```

Memory elements are created with `Mem` and `SyncReadMem`:

```scala
// Memory with 1024 8-bit entries
val mem = Mem(1024, UInt(8.W))
// Synchronous read memory
val syncMem = SyncReadMem(1024, UInt(8.W))
```

## Control Structures

Chisel provides control structures for creating conditional hardware:

| Structure | Description | Hardware Generation |
|-----------|-------------|---------------------|
| `when`/`elsewhen`/`otherwise` | Conditional logic | Multiplexers and priority selects |
| `switch`/`is`/`default` | Switch statement | Multiplexers based on value match |
| `for` loop | Generate repeated hardware | Replicates hardware for each iteration |

Example of conditional logic:

```scala
when (condition1) {
  // Hardware generated when condition1 is true
  out := a
} .elsewhen (condition2) {
  // Hardware generated when condition2 is true and condition1 is false
  out := b
} .otherwise {
  // Hardware generated when both conditions are false
  out := c
}
```

## Operations on Data Types

Chisel provides a rich set of operations for manipulating data:

### Arithmetic Operations

| Operation | Description | Example | Supported Types |
|-----------|-------------|---------|----------------|
| `+` | Addition | `a + b` | UInt, SInt |
| `-` | Subtraction | `a - b` | UInt, SInt |
| `*` | Multiplication | `a * b` | UInt, SInt |
| `/` | Division | `a / b` | UInt, SInt |
| `%` | Modulo | `a % b` | UInt, SInt |

### Bitwise Operations

| Operation | Description | Example | Supported Types |
|-----------|-------------|---------|----------------|
| `&` | Bitwise AND | `a & b` | UInt, SInt |
| `\|` | Bitwise OR | `a \| b` | UInt, SInt |
| `^` | Bitwise XOR | `a ^ b` | UInt, SInt |
| `~` | Bitwise NOT | `~a` | UInt, SInt |
| `<<` | Shift left | `a << 2` | UInt, SInt |
| `>>` | Shift right | `a >> 2` | UInt, SInt |

### Comparison Operations

| Operation | Description | Example | Result |
|-----------|-------------|---------|--------|
| `===` | Equality | `a === b` | Bool |
| `=/=` | Inequality | `a =/= b` | Bool |
| `<` | Less than | `a < b` | Bool |
| `>` | Greater than | `a > b` | Bool |
| `<=` | Less than or equal | `a <= b` | Bool |
| `>=` | Greater than or equal | `a >= b` | Bool |

### Bit Manipulation

| Operation | Description | Example |
|-----------|-------------|---------|
| `a(n)` | Extract bit n | `val bit = a(3)` |
| `a(hi, lo)` | Extract bit range | `val bits = a(7, 3)` |
| `a ## b` | Concatenate | `val combined = a ## b` |
| `Fill(n, x)` | Replicate x n times | `val filled = Fill(4, 1.U)` // 4'b1111 |

Sources: [core/src/main/scala/chisel3/Bits.scala:231-407]().

## Special Types and Features

### Clocks and Resets

Chisel provides special handling for clock and reset signals:

```scala
// Standard clock and reset (implicit in Module)
val clock: Clock = this.clock
val reset: Reset = this.reset

// Using a different clock domain
withClock(altClock) {
  val reg = RegInit(0.U)
}

// Using a different reset
withReset(altReset) {
  val reg = RegInit(0.U)
}
```

Sources: [core/src/main/scala/chisel3/Clock.scala:10-40](). [core/src/main/scala/chisel3/Module.scala:103-134]().

### Enumerations

Chisel provides a powerful enumeration system for state machines:

```scala
object State extends ChiselEnum {
  val Idle, Active, Done = Value
}

// Usage
val state = RegInit(State.Idle)
```

Sources: [core/src/main/scala/chisel3/ChiselEnum.scala:14-203]().

### Hierarchy and Instantiation

Module hierarchy is created through instantiation:

```mermaid
flowchart TD
    Parent["Parent Module"] --> Child1["Child Module 1"]
    Parent --> Child2["Child Module 2"]
    Child1 --> GrandChild["Grandchild Module"]
```

Chisel also provides advanced hierarchy features through the Hierarchy API:

```scala
// Definition of reusable module
val definition = Definition(new MyModule(...))

// Instance of the definition
val instance = Instance(definition)
```

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:22-183](). [core/src/main/scala/chisel3/experimental/hierarchy/core/Hierarchy.scala:17-94]().

## Hardware Debugging Features

Chisel provides several features for debugging hardware:

| Feature | Description | Example |
|---------|-------------|---------|
| `printf` | Print during simulation | `printf("Value: %d", reg)` |
| `assert` | Runtime assertion | `assert(counter =/= 0.U)` |
| `Trace` | Trace signals | `Trace.traceName(signal)` |

Sources: [core/src/main/scala/chisel3/experimental/Trace.scala:22-61]().

---

# Page: Data Types

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala-2/chisel3/BitsIntf.scala](core/src/main/scala-2/chisel3/BitsIntf.scala)
- [core/src/main/scala-3/chisel3/BitsIntf.scala](core/src/main/scala-3/chisel3/BitsIntf.scala)
- [core/src/main/scala/chisel3/Aggregate.scala](core/src/main/scala/chisel3/Aggregate.scala)
- [core/src/main/scala/chisel3/Bits.scala](core/src/main/scala/chisel3/Bits.scala)
- [core/src/main/scala/chisel3/Data.scala](core/src/main/scala/chisel3/Data.scala)
- [core/src/main/scala/chisel3/IO.scala](core/src/main/scala/chisel3/IO.scala)
- [core/src/main/scala/chisel3/Module.scala](core/src/main/scala/chisel3/Module.scala)
- [core/src/main/scala/chisel3/RawModule.scala](core/src/main/scala/chisel3/RawModule.scala)
- [core/src/main/scala/chisel3/Width.scala](core/src/main/scala/chisel3/Width.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala)
- [core/src/main/scala/chisel3/experimental/package.scala](core/src/main/scala/chisel3/experimental/package.scala)
- [core/src/main/scala/chisel3/internal/BiConnect.scala](core/src/main/scala/chisel3/internal/BiConnect.scala)
- [core/src/main/scala/chisel3/internal/Binding.scala](core/src/main/scala/chisel3/internal/Binding.scala)
- [core/src/main/scala/chisel3/internal/MonoConnect.scala](core/src/main/scala/chisel3/internal/MonoConnect.scala)
- [core/src/main/scala/chisel3/internal/firrtl/package.scala](core/src/main/scala/chisel3/internal/firrtl/package.scala)
- [src/test/scala-2/chiselTests/BoolSpec.scala](src/test/scala-2/chiselTests/BoolSpec.scala)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This document provides a comprehensive overview of the data types system in Chisel, which forms the foundation for hardware description and manipulation. It covers the type hierarchy, fundamental atomic types, composite types, and how to work with them in your Chisel designs.

For information about connections between these types, see [Connections and Operations](#3.3). For how to use these types in module interfaces, see [Modules and IO](#3.2).

## Type Hierarchy

Chisel's type system is built around the abstract `Data` class, which serves as the root type for all hardware-representable values.

```mermaid
classDiagram
    class Data {
        <<abstract>>
        +width: Width
        +cloneType(): Data
        +litOption(): Option[BigInt]
    }
    
    class Element {
        <<abstract>>
    }
    
    class Aggregate {
        <<abstract>>
        +getElements(): Seq[Data]
    }
    
    class Property {
        <<abstract>>
    }
    
    class Bits {
        <<abstract>>
    }
    
    class UInt {
        +apply(width: Width): UInt
    }
    
    class SInt {
        +apply(width: Width): SInt
    }
    
    class Bool {
        +apply(): Bool
    }
    
    class Clock {
        +apply(): Clock
    }
    
    class Reset {
        <<abstract>>
    }
    
    class AsyncReset {
    }
    
    class EnumType {
        +factory: ChiselEnum
    }
    
    class Analog {
    }
    
    class Vec {
        +apply(idx: UInt): T
        +length: Int
    }
    
    class Record {
        +elements: Map[String, Data]
    }
    
    class Bundle {
    }
    
    Data <|-- Element
    Data <|-- Aggregate
    Data <|-- Property
    
    Element <|-- Bits
    Element <|-- Clock
    Element <|-- Reset
    Element <|-- EnumType
    Element <|-- Analog
    
    Bits <|-- UInt
    Bits <|-- SInt
    UInt <|-- Bool
    Reset <|-- AsyncReset
    
    Aggregate <|-- Vec
    Aggregate <|-- Record
    Record <|-- Bundle
```

Sources: [core/src/main/scala/chisel3/Data.scala:335-453](core/src/main/scala/chisel3/Data.scala:335-453), [core/src/main/scala/chisel3/Aggregate.scala:27-91](core/src/main/scala/chisel3/Aggregate.scala:27-91)

The data types are organized into three main categories:

1. **Element Types**: Atomic values that cannot be decomposed (UInt, SInt, Bool, Clock, Reset, EnumType, Analog)
2. **Aggregate Types**: Composite types that contain multiple elements (Vec, Bundle/Record)
3. **Property Types**: Specialized metadata types (not typically used directly)

## Element Types

Element types represent atomic values in hardware design. Each serves a specific purpose in modeling hardware behavior.

### Bits Types (UInt, SInt, Bool)

The `Bits` abstract class is the base for all bit-vector types in Chisel.

#### UInt (Unsigned Integer)

`UInt` represents unsigned integers with parameterizable bit width.

```mermaid
graph TD
    subgraph "UInt Creation"
        literal["Literal: 42.U or 0xff.U(8.W)"]
        constructor["Constructor: UInt(8.W)"]
        wire["Wire: Wire(UInt(8.W))"]
    end
    
    subgraph "UInt Operations"
        arithmetic["Arithmetic: +, -, *, /, %"]
        bitwise["Bitwise: &, |, ^, ~, <<, >>"]
        comparison["Comparison: ===, =/=, <, >, <=, >="]
        extract["Extraction: uint(5,2), uint(3)"]
    end
```

Sources: [core/src/main/scala/chisel3/Bits.scala:230-410](core/src/main/scala/chisel3/Bits.scala:230-410)

**Examples:**
```scala
val a = UInt(8.W)        // 8-bit UInt
val b = 42.U             // UInt literal with value 42
val c = 0xff.U(16.W)     // 16-bit UInt literal with value 255
val msb = a(7)           // Extract bit 7 (MSB of an 8-bit UInt)
val middle = a(5, 2)     // Extract bits 5 down to 2
```

#### SInt (Signed Integer)

`SInt` represents signed integers using two's complement representation with parameterizable bit width.

Sources: [core/src/main/scala/chisel3/Bits.scala:422-602](core/src/main/scala/chisel3/Bits.scala:422-602)

**Examples:**
```scala
val a = SInt(8.W)        // 8-bit SInt
val b = -42.S            // SInt literal with value -42
val c = 127.S(16.W)      // 16-bit SInt literal with value 127
val abs = a.abs          // Absolute value
```

#### Bool

`Bool` is a 1-bit value representing true/false conditions. It extends `UInt` but with specialized logical operations.

Sources: [core/src/main/scala/chisel3/Bits.scala:231](core/src/main/scala/chisel3/Bits.scala:231)

**Examples:**
```scala
val a = Bool()           // Bool wire
val b = true.B           // Bool literal (true)
val c = false.B          // Bool literal (false)
val d = a && b           // Logical AND
val e = a || b           // Logical OR
val f = !a               // Logical NOT
```

### Control Signal Types

#### Clock

`Clock` represents a clock signal for synchronous logic.

Sources: [core/src/main/scala/chisel3/Clock.scala:11-40](core/src/main/scala/chisel3/Clock.scala:11-40)

**Examples:**
```scala
val clock = Clock()
val clockAsBool = clock.asBool  // Convert to Bool if needed
```

#### Reset

`Reset` represents a reset signal. Chisel supports both synchronous (Bool) and asynchronous (AsyncReset) reset types.

Sources: [core/src/main/scala/chisel3/RawModule.scala:302-309](core/src/main/scala/chisel3/RawModule.scala:302-309)

**Examples:**
```scala
val reset = Reset()            // Abstract reset type
val asyncReset = AsyncReset()  // Explicitly asynchronous reset
```

### Specialized Types

#### EnumType

`EnumType` represents enumeration values for state machines and other encoded types.

Sources: [core/src/main/scala/chisel3/ChiselEnum.scala:14-203](core/src/main/scala/chisel3/ChiselEnum.scala:14-203)

**Examples:**
```scala
// Define enum type
object State extends ChiselEnum {
  val idle, busy, done = Value
}

// Use enum
val state = Wire(State())
state := State.idle
```

#### Analog

`Analog` represents bidirectional signals, primarily used for interfacing with external analog components or blackboxes.

Sources: [core/src/main/scala/chisel3/experimental/Analog.scala:26-78](core/src/main/scala/chisel3/experimental/Analog.scala:26-78)

**Examples:**
```scala
val analog = Analog(32.W)
attach(analog, externalPin)  // Connect analog signals using attach
```

## Aggregate Types

Aggregate types combine multiple `Data` elements into composite structures.

### Vec

`Vec` represents an indexable array of elements, all of the same type.

```mermaid
graph TD
    subgraph "Vec Creation Methods"
        vec["Vec(n, gen)"]
        vecinit["VecInit(elem1, elem2, ...)"]
        tabulate["Vec.tabulate(n)(f)"]
        fill["Vec.fill(n)(gen)"]
    end
    
    subgraph "Vec Operations"
        staticAccess["Static Access: vec(3)"]
        dynamicAccess["Dynamic Access: vec(idx)"]
        update["Update Element: vec(idx) := value"]
        bulk["Bulk Operations: map, fold, reduce"]
    end
```

Sources: [core/src/main/scala/chisel3/Aggregate.scala:219-481](core/src/main/scala/chisel3/Aggregate.scala:219-481)

**Examples:**
```scala
// Creation
val vec1 = Vec(4, UInt(8.W))         // Vec of 4 UInt(8.W) elements
val vec2 = VecInit(1.U, 2.U, 3.U)    // Vec from literal values
val vec3 = Vec.fill(5)(Bool())       // Vec of 5 Bool elements
val vec4 = Vec.tabulate(4)(i => i.U) // Vec with calculated elements

// Access
val elem = vec1(2)                   // Static access
val dynamic = vec1(addr)             // Dynamic access with UInt addr
```

### Record and Bundle

`Record` is a heterogeneous collection of named elements, and `Bundle` is a user-friendly subclass of `Record`.

Sources: [core/src/main/scala/chisel3/Aggregate.scala:28](core/src/main/scala/chisel3/Aggregate.scala:28)

**Bundle Example:**
```scala
class MyBundle extends Bundle {
  val field1 = UInt(8.W)
  val field2 = Bool()
  val field3 = Vec(4, SInt(16.W))
}

val bundle = Wire(new MyBundle)
bundle.field1 := 42.U
```

## Data Type Properties and Utilities

### Width

All hardware types in Chisel have a bit width, specified using the `Width` class.

```mermaid
graph LR
    subgraph "Width Types"
        known["KnownWidth(n)"]
        unknown["UnknownWidth"]
    end
    
    subgraph "Width Operations"
        add["+ (add widths)"]
        max["max (maximum width)"]
        min["min (minimum width)"]
    end
```

Sources: [core/src/main/scala/chisel3/Width.scala:5-72](core/src/main/scala/chisel3/Width.scala:5-72)

**Examples:**
```scala
val knownWidth = 8.W                // Width of 8 bits
val unknownWidth = Width()          // Unknown width (to be inferred)
val combinedWidth = a.width + b.width  // Add widths
```

### Direction

Directions indicate signal flow at module boundaries:

Sources: [core/src/main/scala/chisel3/Data.scala:21-67](core/src/main/scala/chisel3/Data.scala:21-67)

**Examples:**
```scala
val input = Input(UInt(8.W))       // Input port
val output = Output(UInt(8.W))     // Output port
val flipped = Flipped(new MyBundle)  // Reverses directions of bundle fields
```

### Literal Values

Literal values have known constant values at compile time:

Sources: [core/src/main/scala/chisel3/Bits.scala:236-244](core/src/main/scala/chisel3/Bits.scala:236-244)

**Examples:**
```scala
val uintLit = 42.U                  // UInt literal
val boolLit = true.B                // Bool literal
val sintLit = -10.S                 // SInt literal

val value = uintLit.litValue        // Extracts the BigInt value
val isLiteral = x.isLit             // Checks if x is a literal
```

## Special Values

### DontCare

`DontCare` is a special value that indicates a signal is intentionally left unconnected:

Sources: [core/src/main/scala/chisel3/Data.scala:496](core/src/main/scala/chisel3/Data.scala:496)

**Example:**
```scala
val wire = Wire(UInt(8.W))
wire := DontCare  // Explicitly mark as don't care
```

## Type Conversion

Chisel provides methods to convert between compatible types:

Sources: [core/src/main/scala/chisel3/Bits.scala:383-398](core/src/main/scala/chisel3/Bits.scala:383-398)

**Examples:**
```scala
val uint = 42.U
val sint = uint.asSInt       // Convert UInt to SInt
val bool = uint(0).asBool    // Convert lowest bit to Bool
val asUInt = clock.asUInt    // Convert Clock to UInt
```

## Table of Common Data Type Operations

| Operation | UInt | SInt | Bool | Clock | Vec | Bundle |
|-----------|------|------|------|-------|-----|--------|
| Creation  | `UInt(8.W)`, `42.U` | `SInt(8.W)`, `-5.S` | `Bool()`, `true.B` | `Clock()` | `Vec(4, UInt(8.W))` | `new MyBundle` |
| Arithmetic | `+`, `-`, `*`, `/`, `%` | `+`, `-`, `*`, `/`, `%` | `&&`, `\|\|`, `!` | - | Per element | Per field |
| Comparison | `===`, `=/=`, `<`, `>` | `===`, `=/=`, `<`, `>` | `===`, `=/=` | - | Per element | Per field |
| Bit Ops | `&`, `\|`, `^`, `~`, `<<`, `>>` | `&`, `\|`, `^`, `~`, `<<`, `>>` | - | - | - | - | 
| Access | `bits(hi,lo)`, `bit(i)` | `bits(hi,lo)`, `bit(i)` | - | - | `vec(idx)` | `bundle.field` |
| Convert | `asUInt`, `asSInt` | `asUInt`, `asSInt` | `asUInt` | `asBool` | - | - |

Sources: [core/src/main/scala/chisel3/Bits.scala:165-177](core/src/main/scala/chisel3/Bits.scala:165-177), [core/src/main/scala/chisel3/Data.scala:799-816](core/src/main/scala/chisel3/Data.scala:799-816)

## Connections Between Data Types

In Chisel, data types are connected using two primary operators:

```mermaid
graph LR
    MonoConnect[":= (MonoConnect)"] --> |"Right → Left"| direction1["Unidirectional"]
    BiConnect["<> (BiConnect)"] --> |"Bidirectional"| direction2["Field Matching"]
```

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:41-137](core/src/main/scala/chisel3/internal/MonoConnect.scala:41-137), [core/src/main/scala/chisel3/internal/BiConnect.scala:41-184](core/src/main/scala/chisel3/internal/BiConnect.scala:41-184)

1. **Mono-directional (`:=`)**: Connects the right operand to the left operand, with data flowing from right to left.
2. **Bi-directional (`<>`)**: Connects aggregate types by matching their fields according to name and direction.

For more details on connections, see [Connections and Operations](#3.3).

---

# Page: Aggregate Types

# Aggregate Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Purpose and Scope

This page documents Chisel's **aggregate types**: structured data containers that group multiple hardware signals together. The two primary aggregate types are **Bundle** (struct-like with named fields) and **Vec** (array-like with indexed elements). These types extend the base `Aggregate` trait and enable hierarchical hardware organization.

For information about individual hardware types (UInt, SInt, Bool, etc.), see [Data Types](#3.1). For module-level IO definitions, see [Modules and IO](#3.3). For connection semantics, see [Connections and Operations](#3.4).

---

## Aggregate Type Hierarchy

The aggregate type system in Chisel follows a strict hierarchy rooted in the `Data` class. All aggregate types are sealed, meaning the set of aggregate types is fixed at compile time.

```mermaid
graph TB
    Data["Data<br/>(abstract base)"]
    Element["Element<br/>(leaf types)"]
    Aggregate["Aggregate<br/>(sealed trait)"]
    Record["Record<br/>(struct-like)"]
    Vec["Vec[T]<br/>(array-like)"]
    Bundle["Bundle<br/>(concrete Record)"]
    
    Data --> Element
    Data --> Aggregate
    Aggregate --> Record
    Aggregate --> Vec
    Record --> Bundle
    
    style Aggregate fill:#f9f9f9
    style Record fill:#f9f9f9
    style Vec fill:#f9f9f9
```

**Key Characteristics:**
- `Aggregate` is a **sealed trait**, restricting implementers to `Record` and `Vec`
- `Record` represents named field collections (struct-like)
- `Vec[T]` represents homogeneous indexed collections (array-like)
- Both `Record` and `Vec` can recursively contain other aggregates or elements

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:24-27](), [core/src/main/scala/chisel3/Data.scala:336]()

---

## The Aggregate Trait

The `Aggregate` trait provides common functionality for all composite data types. It defines how aggregates serialize to bits, handle literals, and flatten to elements.

### Core Operations

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getElements` | `Seq[Data]` | Returns immediate children in order |
| `elementsIterator` | `Iterator[Data]` | Lazy iterator over immediate children |
| `litOption` | `Option[BigInt]` | Aggregate literal value if all children are literals |
| `asUInt` | `UInt` | Flattens aggregate to bit vector |

### Width Calculation

Aggregate width is the sum of all child element widths, computed lazily:

```scala
private[chisel3] def width: Width = 
  elementsIterator.map(_.width).foldLeft(0.W)(_ + _)
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:81-92]()

### Literal Handling

Aggregates support literal values when all children are literals. The `litOption` method accumulates child values by shifting and adding:

```scala
def checkingLitOption(checkForDontCares: Boolean): Option[BigInt] = {
  // Shift accumulator by child width and add masked child value
  def shiftAdd(elt: Data, accumulator: Option[BigInt]): Option[BigInt] = {
    (accumulator, elt.litOption) match {
      case (Some(acc), Some(eltLit)) =>
        val width = elt.width.get
        val masked = ((BigInt(1) << width) - 1) & eltLit
        Some((acc << width) + masked)
      case _ => None
    }
  }
  this.getElements.foldRight(Option(BigInt(0)))(shiftAdd)
}
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:29-58]()

---

## Bundle and Record Types

### Overview

`Bundle` and `Record` are Chisel's struct-like types that group named fields. The distinction:
- **Record**: Abstract trait defining the interface
- **Bundle**: Concrete class users extend to define custom bundles

```mermaid
graph LR
    User["User Definition"]
    Bundle["Bundle<br/>(extends Record)"]
    Fields["Named Fields<br/>(val foo, val bar)"]
    Elements["Element Types<br/>(UInt, SInt, etc.)"]
    NestedAgg["Nested Aggregates<br/>(Vec, Bundle)"]
    
    User --> Bundle
    Bundle --> Fields
    Fields --> Elements
    Fields --> NestedAgg
    
    style Bundle fill:#f9f9f9
```

**Sources:** [src/test/scala/chiselTests/BundleSpec.scala:14-27]()

### Defining Custom Bundles

Users define bundles by extending the `Bundle` class and declaring `val` fields:

```scala
class BundleFooBar extends Bundle {
  val foo = UInt(16.W)
  val bar = UInt(16.W)
}
```

**Field Ordering:** Fields are stored internally in the order they are declared, which affects serialization via `asUInt`.

**Aliasing Prohibition:** Bundle fields cannot alias the same hardware object:

```scala
class AliasedBundle extends Bundle {
  val a = UInt(8.W)
  val b = a  // ERROR: contains aliased fields
}
```

**Sources:** [src/test/scala/chiselTests/BundleSpec.scala:14-21](), [src/test/scala/chiselTests/BundleSpec.scala:126-142]()

### Field Access

Bundle fields are accessed using standard Scala member access syntax:

```scala
val bundle = Wire(new BundleFooBar)
bundle.foo := 0x1234.U  // Direct field assignment
val fooValue = bundle.foo  // Direct field read
```

The `Record._elements` field stores the mapping from field names to `Data`:

```scala
private[chisel3] def _elements: SeqMap[String, Data]
```

**Sources:** [core/src/main/scala/chisel3/Data.scala:270-282]()

### Bundle Literals

Bundles support literal construction via the `BundleLiterals` API:

```scala
import chisel3.experimental.BundleLiterals._

val lit = (new BundleFooBar).Lit(
  _.foo -> 0x1234.U,
  _.bar -> 0x5678.U
)
```

The `Lit` method:
1. Clones the bundle type
2. Maps field selectors to literal values
3. Creates a `BundleLitBinding` with field-to-literal mappings
4. Returns the bound literal bundle

**Sources:** [chisel3/experimental/package.scala:135-142](), [core/src/main/scala/chisel3/internal/Binding.scala:245]()

### Direction Handling in Bundles

Bundle fields can have individual directions specified via `Input`, `Output`, or `Flipped`:

```scala
class MyBundle extends Bundle {
  val in = Input(UInt(8.W))   // Input direction
  val out = Output(UInt(8.W)) // Output direction
  val flipped = Flipped(out)  // Flips direction of 'out'
}
```

**Direction Resolution:**
- `SpecifiedDirection` (user-specified): `Input`, `Output`, `Flip`, `Unspecified`
- `ActualDirection` (resolved): `Input`, `Output`, `Bidirectional`, `Unspecified`, `Empty`
- Direction inheritance: Child directions can be overridden by parent `Input`/`Output`

The `SpecifiedDirection.fromParent` method resolves effective direction:

```scala
def fromParent(
  parentDirection: SpecifiedDirection, 
  thisDirection: SpecifiedDirection
): SpecifiedDirection = (parentDirection, thisDirection) match {
  case (Output, _) => Output  // Force output
  case (Input, _) => Input    // Force input
  case (Unspecified, thisDirection) => thisDirection
  case (Flip, thisDirection) => flip(thisDirection)
}
```

**Sources:** [core/src/main/scala/chisel3/Data.scala:58-67](), [core/src/main/scala/chisel3/Data.scala:86-192]()

---

## Vec Type

### Overview

`Vec[T <: Data]` is Chisel's homogeneous array type. All elements must have the same Chisel type `T`, and the length is fixed at elaboration time.

```mermaid
graph TB
    VecDef["Vec[T]<br/>(length: Int, gen: => T)"]
    SampleElement["sample_element: T<br/>(type template)"]
    Self["self: Seq[T]<br/>(actual elements)"]
    StaticAccess["apply(idx: Int): T<br/>(static indexing)"]
    DynamicAccess["apply(p: UInt): T<br/>(dynamic indexing)"]
    
    VecDef --> SampleElement
    VecDef --> Self
    VecDef --> StaticAccess
    VecDef --> DynamicAccess
    
    style VecDef fill:#f9f9f9
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:219-222]()

### Creating Vecs

**Factory Method:**
```scala
object Vec {
  def apply[T <: Data](n: Int, gen: T): Vec[T]
}
```

**VecInit for Hardware Vecs:**
```scala
object VecInit {
  // From sequence of hardware values
  def apply[T <: Data](elts: Seq[T]): Vec[T]
  
  // From varargs
  def apply[T <: Data](elt0: T, elts: T*): Vec[T]
  
  // Tabulate: generate elements via function
  def tabulate[T <: Data](n: Int)(gen: (Int) => T): Vec[T]
  
  // Fill: replicate a generator n times
  def fill[T <: Data](n: Int)(gen: => T): Vec[T]
}
```

**Type Checking:** `VecInit` requires all elements to be hardware and uses `cloneSupertype` to ensure type consistency:

```scala
val vec = Wire(Vec(elts.length, cloneSupertype(elts, "Vec")))
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:166-176](), [core/src/main/scala/chisel3/Aggregate.scala:649-763]()

### Static Indexing

Static indexing uses Scala integer literals and resolves at elaboration time:

```scala
val vec = VecInit(0.U, 1.U, 2.U)
val elem = vec(1)  // Returns second element (1.U)
```

Implementation: Direct access to `self` sequence:

```scala
def apply(idx: Int): T = self(idx)
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:428]()

### Dynamic Indexing

Dynamic indexing uses a `UInt` index and creates a hardware multiplexer:

```scala
val vec = VecInit(0.U, 1.U, 2.U, 3.U)
val index = Wire(UInt(2.W))
val elem = vec(index)  // Hardware mux
```

**Index Truncation:** The index is automatically truncated to fit the Vec size:

```scala
private[chisel3] def truncateIndex(idx: UInt, n: BigInt): UInt = {
  val w = (n - 1).bitLength
  if (n <= 1) WireInit(0.U)
  else if (idx.width.known && idx.width.get <= w) idx
  else if (idx.width.known) idx(w - 1, 0)
  else (idx | 0.U(w.W))(w - 1, 0)
}
```

**Binding:** Dynamic indexing creates a `DynamicIndexBinding` that tracks the source Vec:

```scala
port.bind(DynamicIndexBinding(this), reconstructedResolvedDirection)
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:361-424](), [core/src/main/scala/chisel3/Aggregate.scala:177-190]()

### Vec Literals

Vecs support literal construction via the `VecLiterals` API:

```scala
import chisel3.experimental.VecLiterals._

// Explicit index specification
val lit1 = Vec(3, UInt(8.W)).Lit(
  0 -> 10.U,
  1 -> 20.U,
  2 -> 30.U
)

// Direct element specification
val lit2 = Vec.Lit(10.U, 20.U, 30.U)
```

**Validation:** The `_makeLit` method validates:
- No duplicate indices
- All indices within bounds [0, length)
- Element types match Vec sample_element
- Element widths are compatible

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:496-644](), [chisel3/experimental/package.scala:146-171]()

### Vec Collection Operations

`VecLike[T]` trait provides functional programming operations:

| Operation | Description |
|-----------|-------------|
| `reduceTree(op)` | Tree reduction with binary operator |
| `forall(p)` | Hardware AND of predicate over all elements |
| `exists(p)` | Hardware OR of predicate over all elements |
| `contains(x)` | Check if any element equals `x` |

**Example Tree Reduction:**
```scala
val vec = VecInit(1.U, 2.U, 3.U, 4.U)
val sum = vec.reduceTree(_ +& _)  // Tree-structured addition
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:768-782](), [core/src/main/scala/chisel3/Aggregate.scala:449-480]()

---

## Connecting Aggregates

Aggregates support both mono-directional (`:=`) and bi-directional (`<>`) connection operators. The connection semantics differ for each type.

### Connection Operator Semantics

```mermaid
graph TB
    MonoConnect["MonoConnect (:=)<br/>Sink driven by Source"]
    BiConnect["BiConnect (<>)<br/>Bidirectional"]
    
    RecurseFields["Recurse on<br/>matching fields"]
    RecurseElements["Recurse on<br/>indexed elements"]
    
    FirrtlConnect["FIRRTL connect<br/>(if types match)"]
    ElementWise["Element-wise<br/>connections"]
    
    MonoConnect --> RecurseFields
    MonoConnect --> RecurseElements
    BiConnect --> RecurseFields
    BiConnect --> RecurseElements
    
    RecurseFields --> FirrtlConnect
    RecurseFields --> ElementWise
    RecurseElements --> FirrtlConnect
    RecurseElements --> ElementWise
    
    style MonoConnect fill:#f9f9f9
    style BiConnect fill:#f9f9f9
```

**Sources:** [core/src/main/scala/chisel3/internal/MonoConnect.scala:115-254](), [core/src/main/scala/chisel3/internal/BiConnect.scala:89-224]()

### Mono-Directional Connection for Bundles

MonoConnect (`:=`) recursively connects matching fields:

```scala
sink.field1 := source.field1
sink.field2 := source.field2
```

**Field Matching Rules:**
- Sink fields must have corresponding source fields
- Source can have extra fields (ignored)
- Field types must be compatible

**Optimization:** If structural types match exactly, emits single FIRRTL `connect`:

```scala
if (canFirrtlConnectData(sink, source, sourceInfo, context_mod)) {
  pushCommand(Connect(sourceInfo, sink.lref, source.ref))
} else {
  // Recurse on fields
  for ((field, sink_sub) <- sink._elements) {
    source._elements.get(field) match {
      case Some(source_sub) => connect(sink_sub, source_sub, context_mod)
      case None => throw MissingFieldException(field)
    }
  }
}
```

**Sources:** [core/src/main/scala/chisel3/internal/MonoConnect.scala:196-224]()

### Bi-Directional Connection for Bundles

BiConnect (`<>`) handles fields with mixed directions:

```scala
class DecoupledIO extends Bundle {
  val valid = Output(Bool())
  val ready = Input(Bool())
  val bits = Output(UInt(32.W))
}

val a = Wire(new DecoupledIO)
val b = Wire(Flipped(new DecoupledIO))
a <> b  // Connects outputs to inputs bidirectionally
```

**Connection Flipping:** BiConnect may flip connection direction based on field directions and module context:

```scala
val flipConnection = 
  !MonoConnect.canBeSink(left_r, context_mod) || 
  !MonoConnect.canBeSource(right_r, context_mod)
val (newLeft, newRight) = if (flipConnection) (right_r, left_r) else (left_r, right_r)
```

**Sources:** [core/src/main/scala/chisel3/internal/BiConnect.scala:176-199]()

### Vec Connection

Vec connections require exact length match:

```scala
val vecA = Vec(4, UInt(8.W))
val vecB = Vec(4, UInt(8.W))
vecA := vecB  // Element-wise: vecA(0) := vecB(0), vecA(1) := vecB(1), ...
```

**Seq Connection:** Vecs can connect to Scala sequences:

```scala
val vec = VecInit(0.U, 0.U, 0.U)
val seq = Seq(1.U, 2.U, 3.U)
vec := seq  // Element-wise assignment
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:289-345](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:160-194]()

### Type Equivalence Checking

The `typeEquivalent` method checks aggregate compatibility:

```scala
private[chisel3] final def typeEquivalent(
  that: Data,
  strictProbeInfo: Boolean = true
): Boolean
```

**Checking Algorithm:**
1. For `Record`: Field names and types must match
2. For `Vec`: Lengths must match, sample_element types must match
3. For `Element`: Classes and widths must match (if `strictWidths = true`)

**Structural vs. Nominal:**
- `strictTypes = false`: Structural equivalence (same fields/layout)
- `strictTypes = true`: Nominal equivalence (same Scala classes)

**Sources:** [core/src/main/scala/chisel3/Data.scala:594-666]()

---

## Advanced Topics

### Hardware Tuples

Chisel provides `HWTuple2` through `HWTuple10` as `Bundle` subclasses that mirror Scala tuples:

```scala
final class HWTuple2[+A <: Data, +B <: Data](val _1: A, val _2: B) extends Bundle
final class HWTuple3[+A <: Data, +B <: Data, +C <: Data](val _1: A, val _2: B, val _3: C) extends Bundle
// ... up to HWTuple10
```

These are used with DataView to provide tuple-like syntax for hardware signals.

**Sources:** [chisel3/experimental/package.scala:181-450]()

### Aggregate View Binding

`AggregateViewBinding` enables views of aggregates with field-level mapping:

```scala
case class AggregateViewBinding(
  childMap: Map[Data, Data],
  writabilityMap: Option[Map[Data, ViewWriteability]]
)
```

**Capabilities:**
- Map aggregate fields to different targets
- Track writability per field
- Support read-only views

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:194-234]()

### Binding Types for Aggregates

Aggregates can have various binding types tracking their hardware context:

| Binding | Description |
|---------|-------------|
| `PortBinding` | Module port |
| `WireBinding` | Internal wire |
| `RegBinding` | Register |
| `ChildBinding` | Field of parent aggregate |
| `SampleElementBinding` | Vec's type template |
| `VecLitBinding` | Vec literal |
| `BundleLitBinding` | Bundle literal |
| `AggregateViewBinding` | View of aggregate |

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:48-250]()

### IgnoreSeqInBundle Trait

The `IgnoreSeqInBundle` trait allows Bundles to contain Scala `Seq` fields for non-hardware purposes:

```scala
class BundleWithSeq extends Bundle with IgnoreSeqInBundle {
  val data = UInt(8.W)
  val metadata = Seq("info1", "info2")  // OK with IgnoreSeqInBundle
}
```

By default, `Seq` fields in Bundles cause errors to prevent confusion between hardware Vecs and Scala sequences.

**Sources:** [src/test/scala/chiselTests/BundleSpec.scala:33-35](), [src/test/scala/chiselTests/BundleSpec.scala:84-107]()

---

# Page: Modules and IO

# Modules and IO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [etc/circt.json](etc/circt.json)
- [lit/tests/Converter/Circuit.sc](lit/tests/Converter/Circuit.sc)
- [lit/tests/Converter/Debug.sc](lit/tests/Converter/Debug.sc)
- [lit/tests/Converter/Module.sc](lit/tests/Converter/Module.sc)
- [lit/tests/Property/Good.sc](lit/tests/Property/Good.sc)
- [lit/tests/SmokeTest.sc](lit/tests/SmokeTest.sc)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This document covers the core Chisel abstractions for creating digital hardware modules and their input/output interfaces. Modules are the basic building blocks in Chisel used to create hardware designs, while IO defines how these modules communicate with each other and the outside world.

## Module Hierarchy

Chisel provides several module classes with different levels of functionality. Understanding their hierarchy is essential for using the appropriate module type for your design.

```mermaid
classDiagram
    class BaseModule {
        +name: String
        +IO(port: Data): Data
        +generateComponent(): Component
    }
    class RawModule {
        +addCommand(c: Command): Unit
        -withRegion(block) 
    }
    class Module {
        +clock: Clock
        +reset: Reset
        #implicitClock: Clock
        #implicitReset: Reset
    }
    class BlackBox {
        +params: Map[String, Param]
    }
    BaseModule <|-- RawModule
    RawModule <|-- Module
    BaseModule <|-- BlackBox
```

Sources: [core/src/main/scala/chisel3/Module.scala](core/src/main/scala/chisel3/Module.scala), [core/src/main/scala/chisel3/RawModule.scala](core/src/main/scala/chisel3/RawModule.scala), [core/src/main/scala/chisel3/BlackBox.scala](core/src/main/scala/chisel3/BlackBox.scala)

### BaseModule

`BaseModule` is the abstract base class for all module types in Chisel. It provides common functionality including:

- Module naming
- Component generation
- IO port management
- Parent-child module relationships

`BaseModule` is rarely used directly; instead, you'll typically use one of its subclasses.

### RawModule

`RawModule` extends `BaseModule` and provides hardware construction functionality without any implicit signals. Key features include:

- No implicit clock or reset signals
- Full control over all IO ports
- Support for multiple IO declarations
- Explicit management of clock and reset signals if needed

`RawModule` is useful for designs where you want precise control over all signals, including clocks and resets.

### Module

`Module` extends `RawModule` and adds implicit clock and reset signals:

```scala
final val clock: Clock = IO(Input(Clock()))(this._sourceInfo).suggestName("clock")
final val reset: Reset = IO(Input(mkReset))(this._sourceInfo).suggestName("reset")
```

This is the most commonly used module type, as most hardware designs require clock and reset signals.

### BlackBox

`BlackBox` extends `BaseModule` directly and represents external Verilog modules. It allows Chisel designs to instantiate and connect to pre-existing Verilog components.

Sources: [core/src/main/scala/chisel3/Module.scala:213-274](core/src/main/scala/chisel3/Module.scala:213-274), [core/src/main/scala/chisel3/RawModule.scala:23-110](core/src/main/scala/chisel3/RawModule.scala:23-110), [core/src/main/scala/chisel3/BlackBox.scala:130-175](core/src/main/scala/chisel3/BlackBox.scala:130-175)

## IO in Chisel

IO ports are the interface between modules and the outside world. The IO system in Chisel provides tools for defining these interfaces with clear directionality.

### IO Declaration

IO ports are declared using the `IO()` method:

```scala
val io = IO(new Bundle {
  val in = Input(UInt(8.W))
  val out = Output(UInt(8.W))
})
```

Each IO declaration typically uses a `Bundle` to group related signals. The `IO()` method wraps the bundle and designates it as a port of the module.

### Port Directions

Chisel provides three main direction specifiers:

```mermaid
graph TD
    subgraph "Direction Specifiers"
        Input["Input(...)"]
        Output["Output(...)"]
        Flipped["Flipped(...)"]
    end
    
    subgraph "Direction Flow"
        ModuleA["Module A"] -- "Output Port" --> ModuleB["Module B"]
        ModuleB -- "Input Port" --> ModuleC["Module C"]
    end
```

1. **Input** - Signals flowing into the module
2. **Output** - Signals flowing out of the module
3. **Flipped** - Reverses the direction of all elements in a bundle

Direction propagation follows specific rules:

- `Flipped(Flipped(x))` is equivalent to `x`
- When nested in bundles, directions accumulate from the outside in
- A `Flipped` bundle inside a `Flipped` bundle will have all its directions reversed twice, returning to their original directions

Sources: [core/src/main/scala/chisel3/Data.scala:310-325](core/src/main/scala/chisel3/Data.scala:310-325), [core/src/main/scala/chisel3/Data.scala:21-193](core/src/main/scala/chisel3/Data.scala:21-193)

### Bundles and Vecs in IO

Bundles and Vectors are commonly used for structured IO:

1. **Bundle** - A group of signals with named fields
2. **Vec** - An indexed collection of signals of the same type

For more complex interfaces, you can create reusable custom bundles by extending the `Bundle` class:

```scala
class MyInterface extends Bundle {
  val address = Input(UInt(32.W))
  val data = Input(UInt(64.W))
  val valid = Input(Bool())
  val ready = Output(Bool())
}

class MyModule extends Module {
  val io = IO(new MyInterface)
  // module implementation
}
```

Sources: [core/src/main/scala/chisel3/Aggregate.scala:27-164](core/src/main/scala/chisel3/Aggregate.scala:27-164), [docs/src/explanations/bundles-and-vecs.md](docs/src/explanations/bundles-and-vecs.md)

## Module Instantiation

Proper module instantiation is critical for creating hierarchical designs in Chisel.

### The Module() Function

When instantiating a module, you must wrap the constructor with the `Module()` function:

```scala
val mySubmodule = Module(new MySubmodule(params))
```

This wrapper performs several important functions:

1. Evaluates the module constructor
2. Sets up the parent-child relationship between modules
3. Creates the appropriate FIRRTL instance declaration
4. Initializes the module in its parent context

Failing to use the `Module()` wrapper will result in an error, as it's required for Chisel to properly build the hardware hierarchy.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Module as "Module()"
    participant Builder as "Builder"
    participant Base as "BaseModule"
    
    User->>Module: Module(new MyModule)
    Module->>Builder: readyForModuleConstr = true
    Module->>Base: constructor execution
    Base->>Builder: currentModule = this
    Base->>Builder: pushBlock(body)
    Base->>Builder: components += component
    Module->>Module: moduleBuilt()
    Module-->>User: return module instance
```

Sources: [core/src/main/scala/chisel3/Module.scala:33-59](core/src/main/scala/chisel3/Module.scala:33-59), [core/src/main/scala/chisel3/Module.scala:62-100](core/src/main/scala/chisel3/Module.scala:62-100)

## Connecting Modules

Once modules are instantiated, they need to be connected together through their IO ports.

### Connection Operators

Chisel provides two main connection operators:

1. **:=** - The mono-directional operator (reads right, drives left)
2. **<>** - The bi-directional operator (for connecting bundles with matching fields)

```scala
// Mono-directional connection
moduleB.io.in := moduleA.io.out

// Bi-directional connection (connecting matching bundle fields)
moduleB.io <> moduleA.io
```

The `:=` operator creates connections where data flows from right to left. The `<>` operator connects matching fields in bundles based on their names and directions.

### Connection Binding and Visibility

When ports are connected:

1. A binding is created linking the port to the hardware graph
2. Direction information is resolved
3. Visibility checks ensure modules only connect to ports they can see

Ports must be visible to the module making the connection. A module can connect to:
- Its own ports
- Ports of its submodules (child modules)
- Ports of modules that instantiated it (parent modules)

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:42-111](core/src/main/scala/chisel3/internal/MonoConnect.scala:42-111), [core/src/main/scala/chisel3/internal/BiConnect.scala:30-67](core/src/main/scala/chisel3/internal/BiConnect.scala:30-67), [docs/src/explanations/connection-operators.md](docs/src/explanations/connection-operators.md)

## Advanced Module Features

### Parameterized Modules

Modules can be parameterized using Scala's type system and value parameters:

```scala
class ParameterizedModule[T <: Data](gen: T, depth: Int) extends Module {
  val io = IO(new Bundle {
    val in = Input(gen)
    val out = Output(gen)
  })
  // Implementation using the parameters
}

// Instantiation with specific parameters
val paramModule = Module(new ParameterizedModule(UInt(8.W), 16))
```

This allows for reusable module designs that can be customized for different applications.

### Module Variants

Chisel provides several module variants for special purposes:

- **RequireAsyncReset** - Enforces that the reset type is asynchronous
- **RequireSyncReset** - Enforces that the reset type is synchronous
- **ImplicitClock/ImplicitReset traits** - Allow customization of clock and reset behavior

Sources: [core/src/main/scala/chisel3/RawModule.scala:302-309](core/src/main/scala/chisel3/RawModule.scala:302-309), [core/src/main/scala/chisel3/Module.scala:194-211](core/src/main/scala/chisel3/Module.scala:194-211)

### Multiple IO Declarations

While traditionally modules have a single `io` bundle, Chisel allows multiple IO declarations:

```scala
class ModuleWithMultipleIOs extends RawModule {
  val in = IO(Input(UInt(8.W)))
  val out1 = IO(Output(UInt(8.W)))
  val out2 = IO(Output(UInt(16.W)))
  
  // Implementation
}
```

This can be useful for organizing complex interfaces or when extending existing modules.

### Module Cloning and Hierarchy Instances

Chisel supports more advanced module instantiation techniques through the experimental hierarchy package, which allows for module definitions to be reused in different contexts:

```scala
import chisel3.experimental.hierarchy._

class ModuleA extends Module {
  val io = IO(new Bundle { /* ports */ })
}

// Create a definition
val defA = Definition(new ModuleA)

// Create multiple instances from the same definition
val inst1 = Instance(defA)
val inst2 = Instance(defA)
```

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:22-183](core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:22-183)

## Conclusion

Modules and IO form the foundation of hardware design in Chisel. Understanding how to properly define module interfaces, instantiate modules, and connect them together is crucial for creating complex digital systems.

Key takeaways:
- Use `Module` for standard hardware modules with implicit clock and reset
- Use `RawModule` when you need more control over clocks and resets
- Always wrap module constructors with `Module()`
- Use `IO()` to declare ports with clear direction specifications
- Connect modules using `:=` for simple connections and `<>` for bulk connections
- Leverage parameterization for reusable module designs

For more information on specific topics:
- For Bundle and Vec details, see [Bundles and Vecs](3.1)
- For connection operators, see [Connections and Operations](3.3)
- For BlackBox modules, see [BlackBox](core/src/main/scala/chisel3/BlackBox.scala)

---

# Page: Connections and Operations

# Connections and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala-2/chisel3/BitsIntf.scala](core/src/main/scala-2/chisel3/BitsIntf.scala)
- [core/src/main/scala-3/chisel3/BitsIntf.scala](core/src/main/scala-3/chisel3/BitsIntf.scala)
- [core/src/main/scala/chisel3/Aggregate.scala](core/src/main/scala/chisel3/Aggregate.scala)
- [core/src/main/scala/chisel3/Bits.scala](core/src/main/scala/chisel3/Bits.scala)
- [core/src/main/scala/chisel3/Data.scala](core/src/main/scala/chisel3/Data.scala)
- [core/src/main/scala/chisel3/IO.scala](core/src/main/scala/chisel3/IO.scala)
- [core/src/main/scala/chisel3/Module.scala](core/src/main/scala/chisel3/Module.scala)
- [core/src/main/scala/chisel3/RawModule.scala](core/src/main/scala/chisel3/RawModule.scala)
- [core/src/main/scala/chisel3/Width.scala](core/src/main/scala/chisel3/Width.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala)
- [core/src/main/scala/chisel3/experimental/package.scala](core/src/main/scala/chisel3/experimental/package.scala)
- [core/src/main/scala/chisel3/internal/BiConnect.scala](core/src/main/scala/chisel3/internal/BiConnect.scala)
- [core/src/main/scala/chisel3/internal/Binding.scala](core/src/main/scala/chisel3/internal/Binding.scala)
- [core/src/main/scala/chisel3/internal/MonoConnect.scala](core/src/main/scala/chisel3/internal/MonoConnect.scala)
- [core/src/main/scala/chisel3/internal/firrtl/package.scala](core/src/main/scala/chisel3/internal/firrtl/package.scala)
- [src/test/scala-2/chiselTests/BoolSpec.scala](src/test/scala-2/chiselTests/BoolSpec.scala)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This page documents the connection operators (`:=` and `<>`) used to wire hardware components together, and the arithmetic, bitwise, and manipulation operations available on `Data` types. For information about the data types themselves, see [Data Types](#3.1) and [Aggregate Types](#3.2). For information about declaring hardware components like wires and registers, see [Registers and Wires](#3.5).

## Purpose and Scope

This page covers:
- **Connection operators**: `:=` (mono-directional) and `<>` (bi-directional bulk connect)
- **Arithmetic operations**: Addition, subtraction, multiplication, division on `UInt` and `SInt`
- **Bitwise operations**: AND, OR, XOR, NOT, shifts, rotations
- **Comparison operations**: Equality, inequality, greater than, less than
- **Bit extraction and manipulation**: Dynamic and static indexing, slicing, concatenation

## Connection Operators Overview

Chisel provides two primary connection operators for wiring hardware components together. These operators are defined in [core/src/main/scala/chisel3/Data.scala:810-842]() and implemented by the `MonoConnect` and `BiConnect` algorithms.

| Operator | Direction | Implementation | Semantics |
|----------|-----------|----------------|-----------|
| `:=` | Mono-directional | `MonoConnect` | All sub-elements of LHS driven by RHS |
| `<>` | Bi-directional | `BiConnect` | Elements connected based on directionality |

```mermaid
graph LR
    subgraph "Connection Operators"
        Data["Data<br/>(base class)"]
        MonoOp[":= operator<br/>Data.scala:821"]
        BulkOp["<> operator<br/>Data.scala:838"]
    end
    
    subgraph "Implementation"
        MonoConnect["MonoConnect.connect<br/>MonoConnect.scala:115"]
        BiConnect["BiConnect.connect<br/>BiConnect.scala:89"]
    end
    
    subgraph "FIRRTL Emission"
        FirrtlConnect["Connect<br/>(FIRRTL statement)"]
        FirrtlDefInvalid["DefInvalid<br/>(FIRRTL statement)"]
    end
    
    Data --> MonoOp
    Data --> BulkOp
    MonoOp --> MonoConnect
    BulkOp --> BiConnect
    MonoConnect --> FirrtlConnect
    MonoConnect --> FirrtlDefInvalid
    BiConnect --> FirrtlConnect
    BiConnect --> FirrtlDefInvalid
```

Sources: [core/src/main/scala/chisel3/Data.scala:810-842](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:42-254](), [core/src/main/scala/chisel3/internal/BiConnect.scala:31-253]()

## The `:=` Operator (MonoConnect)

The `:=` operator performs **mono-directional connection**, meaning all sub-elements of the sink (LHS) are driven by the source (RHS). This is the primary connection operator for most use cases.

### Basic Usage

```scala
// LHS (sink) := RHS (source)
wire := reg
output := input
bundle1.field := bundle2.field
```

### MonoConnect Algorithm

The `MonoConnect.connect` function recursively connects elements:

```mermaid
graph TB
    Start["MonoConnect.connect<br/>sourceInfo, sink, source, context"]
    
    CheckProbe{"Contains<br/>Probe?"}
    HandleProbe["probeDefine"]
    
    CheckElement{"Both<br/>Element?"}
    ElemConnect["elemConnect<br/>Issue FIRRTL Connect"]
    
    CheckVec{"Both<br/>Vec?"}
    VecRecurse["Recurse for each<br/>Vec element"]
    
    CheckRecord{"Both<br/>Record?"}
    RecordRecurse["Recurse for each<br/>Record field"]
    
    CheckDontCare{"Source is<br/>DontCare?"}
    DefInvalid["Issue FIRRTL<br/>DefInvalid"]
    
    Error["Throw<br/>MonoConnectException"]
    
    Start --> CheckProbe
    CheckProbe -->|Yes| HandleProbe
    CheckProbe -->|No| CheckElement
    CheckElement -->|Yes| ElemConnect
    CheckElement -->|No| CheckVec
    CheckVec -->|Yes| VecRecurse
    CheckVec -->|No| CheckRecord
    CheckRecord -->|Yes| RecordRecurse
    CheckRecord -->|No| CheckDontCare
    CheckDontCare -->|Yes| DefInvalid
    CheckDontCare -->|No| Error
```

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:115-254]()

### Connection Validity Rules

The `MonoConnect` algorithm enforces several validity rules checked by `dataConnectContextCheck`:

| Rule | Condition | Description |
|------|-----------|-------------|
| **Visibility** | Both operands visible from context | Checked by `isVisibleFromModule` |
| **Block Scope** | Both operands in current block scope | Checked by `checkBlockVisibility` |
| **Sink Writability** | Sink must be writable | Cannot be `ReadOnlyBinding` |
| **Source Readability** | Source must be readable | Cannot be write-only |
| **Direction Compatibility** | Directionality must allow connection | Based on port directions |

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:261-352](), [core/src/main/scala/chisel3/Data.scala:686-714]()

### Connection Context Rules

The valid connection contexts depend on the locations of the sink and source:

```mermaid
graph TB
    subgraph "Valid Connection Contexts"
        Case1["Same Module<br/>sink_mod == source_mod == context"]
        Case2["Sink in context<br/>Source in child"]
        Case3["Source in context<br/>Sink in child"]
        Case4["Both in children<br/>of context"]
    end
    
    Rule1["sink not input port"]
    Rule2["sink input || bidirectional<br/>source output port"]
    Rule3["sink input || bidirectional<br/>child port"]
    Rule4["sink input || bidirectional<br/>source output"]
    
    Case1 --> Rule1
    Case2 --> Rule2
    Case3 --> Rule3
    Case4 --> Rule4
```

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:296-347]()

## The `<>` Operator (BiConnect)

The `<>` operator performs **bi-directional bulk connection**. It examines the directionality of sub-elements and connects them appropriately. This operator has complex semantics and may be deprecated in the future.

### BiConnect vs MonoConnect

| Aspect | `:=` (MonoConnect) | `<>` (BiConnect) |
|--------|-------------------|------------------|
| Direction | Unidirectional (LHS driven) | Bidirectional (based on port directions) |
| Field Requirements | LHS fields must exist in RHS | Both must have matching fields |
| Analog Support | Not allowed | Supported via `attach` |
| Complexity | Simpler, recommended | Complex, may be deprecated |

Sources: [core/src/main/scala/chisel3/Data.scala:827-842](), [core/src/main/scala/chisel3/internal/BiConnect.scala:73-253]()

### BiConnect Element Connection

For element-level connections, `BiConnect` determines the direction based on binding context:

```mermaid
graph TB
    Start["elemConnect<br/>left, right, context"]
    
    CheckAnalog{"Analog<br/>type?"}
    Attach["attach.impl<br/>Physical connection"]
    
    CheckBinding{"Check<br/>Bindings"}
    
    BothDriver["Error:<br/>BothDriversException"]
    NeitherDriver["Error:<br/>NeitherDriverException"]
    
    LeftDriver["left := right"]
    RightDriver["right := left"]
    
    Start --> CheckAnalog
    CheckAnalog -->|Yes| Attach
    CheckAnalog -->|No| CheckBinding
    
    CheckBinding -->|Both drivers| BothDriver
    CheckBinding -->|Neither driver| NeitherDriver
    CheckBinding -->|Left driver| RightDriver
    CheckBinding -->|Right driver| LeftDriver
```

Sources: [core/src/main/scala/chisel3/internal/BiConnect.scala:256-373]()

### Aggregate Connection Optimization

Both `MonoConnect` and `BiConnect` can emit bulk FIRRTL connections when types match exactly:

```scala
// If structural types match, emits single FIRRTL connect
bundle1 <> bundle2  // connect bundle1, bundle2

// Otherwise, field-by-field recursion
bundle1.a := bundle2.a
bundle1.b := bundle2.b
```

This optimization is checked by `canFirrtlConnectData`:

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:398-450](), [core/src/main/scala/chisel3/internal/BiConnect.scala:136-151]()

## DontCare Connections

`DontCare` is a special value that can be connected to any sink to indicate the value doesn't matter. It generates a FIRRTL `DefInvalid` statement:

```scala
wire := DontCare  // wire is invalid
```

**Important**: `DontCare` cannot be used as a sink (LHS):

```scala
DontCare := wire  // Error: DontCareCantBeSink
```

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:69-70](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:236-244]()

## Arithmetic Operations

Arithmetic operations are defined on `UInt` and `SInt` types and create new hardware nodes via the `Num` trait.

### UInt Arithmetic Operations

```mermaid
graph LR
    subgraph "UInt Operations"
        UIntClass["UInt<br/>Bits.scala:239"]
        
        Add["+<br/>_impl_+"]
        Sub["-<br/>_impl_-"]
        Mul["*<br/>_impl_*"]
        Div["/<br/>_impl_/"]
        Mod["%<br/>_impl_%"]
        
        AddWrap["+%<br/>Wrapping add"]
        SubWrap["-%<br/>Wrapping sub"]
        AddExpand["+&<br/>Expanding add"]
        SubExpand["-&<br/>Expanding sub"]
    end
    
    subgraph "Width Calculation"
        AddWidth["width + 1<br/>then tail(1)"]
        SubWidth["signed width + 1<br/>then tail(1)"]
        MulWidth["this.width +<br/>that.width"]
        DivWidth["this.width"]
    end
    
    UIntClass --> Add
    UIntClass --> Sub
    UIntClass --> Mul
    UIntClass --> Div
    UIntClass --> Mod
    Add --> AddWrap
    Sub --> SubWrap
    Add --> AddExpand
    Sub --> SubExpand
    
    Add -.width.-> AddWidth
    Sub -.width.-> SubWidth
    Mul -.width.-> MulWidth
    Div -.width.-> DivWidth
```

Sources: [core/src/main/scala/chisel3/Bits.scala:256-282]()

### Width Calculation Table

| Operation | Width Formula | Notes |
|-----------|---------------|-------|
| `a + b` | `max(width(a), width(b)) + 1`, then drop MSB | Wrapping add `+%` |
| `a +& b` | `max(width(a), width(b)) + 1` | Expanding add, no overflow |
| `a - b` | `max(width(a), width(b)) + 1`, then drop MSB | Wrapping sub `-%` |
| `a -& b` | `max(width(a), width(b)) + 1` | Expanding sub via signed |
| `a * b` | `width(a) + width(b)` | Full precision |
| `a / b` | `width(a)` | Truncating division |
| `a % b` | `min(width(a), width(b))` | Modulo/remainder |

Sources: [core/src/main/scala/chisel3/Bits.scala:260-282]()

### SInt Arithmetic Operations

`SInt` arithmetic operations are similar but handle sign extension:

```scala
class SInt extends Bits with Num[SInt] {
  def +(that: SInt): SInt = this +% that
  def -(that: SInt): SInt = this -% that
  def *(that: SInt): SInt = binop(SInt(width + that.width), TimesOp, that)
  // ...
}
```

Sources: [core/src/main/scala/chisel3/Bits.scala:447-460]()

## Bitwise Operations

Bitwise operations work on `Bits` types (`UInt`, `SInt`, `Bool`):

### Binary Bitwise Operations

```mermaid
graph LR
    subgraph "Bitwise Binary Ops"
        And["& (AND)<br/>BitAndOp"]
        Or["| (OR)<br/>BitOrOp"]
        Xor["^ (XOR)<br/>BitXorOp"]
    end
    
    subgraph "Width Rules"
        MaxWidth["max(width(a),<br/>width(b))"]
    end
    
    subgraph "Implementation"
        Binop["binop()<br/>Bits.scala:161"]
        PushOp["pushOp()<br/>Builder"]
        DefPrim["DefPrim<br/>FIRRTL IR"]
    end
    
    And --> Binop
    Or --> Binop
    Xor --> Binop
    Binop --> PushOp
    PushOp --> DefPrim
    
    And -.width.-> MaxWidth
    Or -.width.-> MaxWidth
    Xor -.width.-> MaxWidth
```

Sources: [core/src/main/scala/chisel3/Bits.scala:285-295]()

### Reduction Operations

Reduction operations collapse all bits to a single `Bool`:

| Operation | Description | Result |
|-----------|-------------|--------|
| `x.orR` | OR reduction | `true.B` if any bit is 1 |
| `x.andR` | AND reduction | `true.B` if all bits are 1 |
| `x.xorR` | XOR reduction | Parity bit |

Sources: [core/src/main/scala/chisel3/Bits.scala:297-301]()

### Unary and Shift Operations

```scala
// Bitwise NOT
~x  // Inverts all bits, width unchanged

// Static shifts
x << n  // Left shift by n, width increases by n
x >> n  // Right shift by n, width decreases by n (unsigned)

// Dynamic shifts
x << y  // Left shift by UInt y, width increases dynamically
x >> y  // Right shift by UInt y, width unchanged

// Rotations
x.rotateLeft(n)   // Rotate left by n positions
x.rotateRight(n)  // Rotate right by n positions
```

Sources: [core/src/main/scala/chisel3/Bits.scala:294-383]()

## Comparison Operations

Comparison operations return `Bool` results:

### Equality and Inequality

```mermaid
graph LR
    subgraph "Comparison Operators"
        Eq["=== (equal)<br/>EqualOp"]
        Neq["=/= (not equal)<br/>NotEqualOp"]
        Lt["< (less than)<br/>LessOp"]
        Gt["> (greater than)<br/>GreaterOp"]
        Lte["<= (less or equal)<br/>LessEqOp"]
        Gte[">= (greater or equal)<br/>GreaterEqOp"]
    end
    
    subgraph "Implementation"
        CompOp["compop()<br/>Bits.scala:167"]
        BoolResult["Bool()<br/>1-bit result"]
    end
    
    Eq --> CompOp
    Neq --> CompOp
    Lt --> CompOp
    Gt --> CompOp
    Lte --> CompOp
    Gte --> CompOp
    
    CompOp --> BoolResult
```

Sources: [core/src/main/scala/chisel3/Bits.scala:303-317]()

### Type-Specific Comparison

| Type | Comparison Semantics |
|------|---------------------|
| `UInt` | Unsigned comparison |
| `SInt` | Signed comparison (two's complement) |
| `Bool` | Logical comparison (0 = false, 1 = true) |

Sources: [core/src/main/scala/chisel3/Bits.scala:303-318]()

## Bit Extraction and Manipulation

### Static Bit Extraction

Static extraction uses constant indices known at elaboration time:

```scala
val x = "b10101".U

// Single bit extraction
x(0)      // Least significant bit: Bool
x(2)      // Bit at index 2: Bool

// Range extraction
x(3, 1)   // Bits 3 down to 1: UInt(3.W)
x(4, 4)   // Single bit as UInt(1.W)

// head/tail operations
x.head(3) // 3 most significant bits
x.tail(2) // Drop 2 MSBs
```

Sources: [core/src/main/scala-2/chisel3/BitsIntf.scala:54-147](), [core/src/main/scala/chisel3/Bits.scala:40-149]()

### Dynamic Bit Extraction

Dynamic extraction uses a `UInt` index computed at runtime:

```scala
val x = Wire(UInt(8.W))
val idx = Wire(UInt(3.W))

// Dynamic single bit extraction
x(idx)  // Returns Bool, hardware mux tree generated
```

Implementation creates a shift-and-extract operation:

```scala
val theBits = this >> x  // Shift right by dynamic amount
theBits(0)               // Extract bit 0
```

Sources: [core/src/main/scala/chisel3/Bits.scala:87-106]()

### Concatenation

The `##` operator concatenates two `Bits` values:

```scala
val a = "b1010".U(4.W)
val b = "b0011".U(4.W)
val c = a ## b  // "b10100011".U(8.W)
```

Width calculation: `width(a ## b) = width(a) + width(b)`

Sources: [core/src/main/scala/chisel3/Bits.scala:214-217]()

## Type Conversion Operations

### Between Integer Types

```mermaid
graph TB
    subgraph "Type Conversions"
        UInt["UInt"]
        SInt["SInt"]
        Bool["Bool"]
        
        UToS["asSInt<br/>AsSIntOp"]
        SToU["asUInt<br/>implicit"]
        UToB["asBool<br/>width must be 1"]
        
        ZExt["zext<br/>Zero extend"]
    end
    
    UInt -->|"asSInt"| UToS
    UToS --> SInt
    
    SInt -->|"asUInt"| SToU
    SToU --> UInt
    
    UInt -->|"asBool"| UToB
    UToB --> Bool
    
    UInt -->|"zext"| ZExt
    ZExt --> SInt
```

Sources: [core/src/main/scala/chisel3/Bits.scala:389-418]()

### Conversions Table

| From | To | Operation | Notes |
|------|----|-----------| ------|
| `UInt` | `SInt` | `x.asSInt` | Reinterpret bits as signed |
| `UInt` | `SInt` | `x.zext` | Zero-extend (adds 0 MSB) |
| `SInt` | `UInt` | `x.asUInt` | Reinterpret bits as unsigned |
| `UInt` | `Bool` | `x.asBool` | Requires width = 1 |
| Any | `UInt` | `x.asUInt` | Serialize to bits |

Sources: [core/src/main/scala/chisel3/Bits.scala:389-418]()

### Generic Type Conversion

The `asTypeOf` method converts any `Data` to another `Data` type:

```scala
val uint = 42.U(8.W)
val sint = uint.asTypeOf(SInt(8.W))  // Reinterpret as SInt

class MyBundle extends Bundle {
  val a = UInt(4.W)
  val b = UInt(4.W)
}
val bits = "b10100101".U(8.W)
val bundle = bits.asTypeOf(new MyBundle)  // Unpack bits into bundle
```

The conversion uses `_fromUInt` internally to deserialize bits:

Sources: [core/src/main/scala/chisel3/Data.scala:867-871](), [core/src/main/scala/chisel3/Aggregate.scala:141-163]()

## View System and Connection

The View system (DataView) allows reinterpreting `Data` without creating new hardware. Views affect connection behavior:

```mermaid
graph TB
    subgraph "Connection with Views"
        Connect["connect(sink, source)"]
        CheckView{"Is View?"}
        Reify["reify()<br/>Get target"]
        CheckWrite{"Is<br/>Writable?"}
        Normal["Normal connection"]
        Materialize["Materialize Wire"]
        Error["Report Error"]
    end
    
    Connect --> CheckView
    CheckView -->|No| Normal
    CheckView -->|Yes| Reify
    Reify --> CheckWrite
    CheckWrite -->|Yes| Normal
    CheckWrite -->|Read-only| Materialize
    CheckWrite -->|Error| Error
```

Views can be:
- **Default**: Fully writable, connections pass through
- **ReadOnly**: Cannot be connected as sink
- **ReadOnlyDeprecated**: Warning issued but connection proceeds

Sources: [core/src/main/scala/chisel3/internal/binding/Binding.scala:131-172](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:104-108]()

## Common Connection Patterns

### Module IO Connection

```scala
class MyModule extends Module {
  val io = IO(new Bundle {
    val in = Input(UInt(8.W))
    val out = Output(UInt(8.W))
  })
  
  val wire = Wire(UInt(8.W))
  wire := io.in        // MonoConnect: wire driven by input
  io.out := wire       // MonoConnect: output driven by wire
}
```

### Bulk Bundle Connection

```scala
class BundleA extends Bundle {
  val x = Input(UInt(8.W))
  val y = Output(UInt(8.W))
}

val bundleA = IO(new BundleA)
val bundleB = IO(Flipped(new BundleA))

bundleA <> bundleB  // BiConnect based on directions
```

### Vec Connection

```scala
val vec1 = Wire(Vec(4, UInt(8.W)))
val vec2 = Wire(Vec(4, UInt(8.W)))

// Element-wise connection
vec1 := vec2

// Individual element connection  
vec1(0) := vec2(0)
vec1(1) := vec2(1)
// ...
```

Sources: [core/src/main/scala/chisel3/Aggregate.scala:289-359]()

---

# Page: Registers and Wires

# Registers and Wires

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page explains how to declare hardware state and combinational signals in Chisel using registers and wires. Registers (`Reg`, `RegInit`, `RegNext`) represent stateful hardware elements that hold values across clock cycles. Wires (`Wire`, `WireInit`, `WireDefault`) represent combinational logic signals that compute values without internal state.

For information about connecting registers and wires, see [Connections and Operations](#3.4). For information about aggregate types that can be used with registers and wires, see [Aggregate Types](#3.2).

## Overview

Registers and wires are the fundamental building blocks for declaring hardware signals in Chisel. They differ in their hardware semantics and how they interact with the module's clock and reset signals.

| Construct | Type | Stateful | Requires Clock | Requires Reset | Use Case |
|-----------|------|----------|----------------|----------------|----------|
| `Reg` | Register | Yes | Yes | No | Uninitialized state |
| `RegInit` | Register | Yes | Yes | Yes | State with reset value |
| `RegNext` | Register | Yes | Yes | Optional | Pipeline delay |
| `Wire` | Wire | No | No | No | Combinational signal |
| `WireInit` | Wire | No | No | No | Combinational with initial value |
| `WireDefault` | Wire | No | No | No | Combinational with fallback value |

## Registers

Registers represent hardware state that persists across clock cycles. All registers require an implicit `Clock` and are bound to their enclosing `RawModule` with a `RegBinding`.

### Basic Register Declaration

```scala
val myReg = Reg(UInt(8.W))
```

Creates an uninitialized register. The register will update to its input on every clock edge but has no defined reset behavior. In simulation, the initial value is typically randomized or undefined.

### RegInit - Register with Reset Value

```scala
val counterReg = RegInit(0.U(8.W))
```

Creates a register that resets to the specified value when the module's implicit reset is asserted. This is the most commonly used register form as it provides predictable behavior on reset. Requires both an implicit `Clock` and `Reset` in scope (automatically provided in `Module`, must be explicitly provided in `RawModule`).

### RegNext - Pipelined Register

```scala
val delayed = RegNext(inputSignal)
val delayedWithReset = RegNext(inputSignal, 0.U)
```

Creates a register that captures the current value of the provided signal on each clock cycle. This is equivalent to:
```scala
val delayed = Reg(chiselTypeOf(inputSignal))
delayed := inputSignal
```

The two-argument form adds a reset value, making it equivalent to `RegInit` with an immediate connection.

### Clock and Reset Dependencies

```mermaid
graph TD
    Module["Module<br/>(has implicit clock/reset)"]
    RawModule["RawModule<br/>(no implicit clock/reset)"]
    
    RegInit["RegInit(0.U)"]
    Reg["Reg(UInt(8.W))"]
    RegNext["RegNext(signal, 0.U)"]
    
    Clock["implicit clock: Clock"]
    Reset["implicit reset: Reset"]
    
    Module --> Clock
    Module --> Reset
    
    Clock --> Reg
    Clock --> RegInit
    Clock --> RegNext
    
    Reset --> RegInit
    Reset --> RegNext
    
    RawModule -.->|"must provide via<br/>withClock/withReset"| Clock
    RawModule -.->|"must provide via<br/>withReset"| Reset
    
    RegInit --> RegBinding["RegBinding(enclosure, parentBlock)"]
    Reg --> RegBinding
    RegNext --> RegBinding
```

**Sources:** [core/src/main/scala/chisel3/Module.scala:227-281](), [core/src/main/scala/chisel3/internal/Binding.scala:91]()

### Register Binding and Lifecycle

When a register is created during module elaboration, it receives a `RegBinding` that tracks its location within the module hierarchy:

```mermaid
graph LR
    subgraph "Elaboration"
        Create["Reg/RegInit/RegNext<br/>constructor called"]
        Bind["bind(RegBinding)"]
        AddToIds["module.addId(reg)"]
    end
    
    subgraph "Module Close"
        NameId["nameId(reg)"]
        ForceName["forceName('REG', namespace)"]
    end
    
    subgraph "FIRRTL Generation"
        EmitReg["DefRegister(name, tpe, clock, reset, init)"]
    end
    
    Create --> Bind
    Bind --> AddToIds
    AddToIds --> NameId
    NameId --> ForceName
    ForceName --> EmitReg
```

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:91](), [core/src/main/scala/chisel3/RawModule.scala:111-154](), [core/src/main/scala/chisel3/Data.scala:508]()

The `RegBinding` structure contains:
- `enclosure: RawModule` - the module that owns this register
- `parentBlock: Option[Block]` - the block scope where the register was created (used for layer blocks)

Registers are tracked in the module's `_ids` collection and are named during the module close phase with a default prefix of "REG".

## Wires

Wires represent combinational logic signals. Unlike registers, wires do not hold state and their values are computed combinationally from their inputs. Wires do not require clock or reset signals.

### Basic Wire Declaration

```scala
val myWire = Wire(UInt(8.W))
```

Creates a wire with the specified type. The wire must be connected to a value using `:=` before it can be read. If never connected, the wire is invalid and will produce a FIRRTL `DefInvalid` for the signal.

### WireInit - Wire with Initial Connection

```scala
val result = WireInit(a + b)
```

Creates a wire and immediately connects it to the specified value. This is equivalent to:
```scala
val result = Wire(chiselTypeOf(a + b))
result := a + b
```

`WireInit` is commonly used when you want to create a named intermediate signal for readability or when the wire's value needs to be overridden in conditional logic.

### WireDefault - Wire with Default Value

```scala
val control = WireDefault(0.U(8.W))
```

Creates a wire with a default value that can be conditionally overridden. If no connection is made to the wire, it retains its default value. This is particularly useful in control logic where most values should be zero but specific cases override them:

```scala
val opcode = WireDefault(0.U(4.W))
when(decode === "b1000".U) {
  opcode := 1.U
}
when(decode === "b0100".U) {
  opcode := 2.U
}
// opcode defaults to 0.U if neither condition is true
```

### Wire Binding and Lifecycle

```mermaid
graph LR
    subgraph "Elaboration"
        CreateWire["Wire/WireInit/WireDefault<br/>constructor called"]
        BindWire["bind(WireBinding)"]
        AddToIdsWire["module.addId(wire)"]
        Connect["(optional) := connection"]
    end
    
    subgraph "Module Close"
        NameIdWire["nameId(wire)"]
        ForceNameWire["forceName('_WIRE', namespace)"]
    end
    
    subgraph "FIRRTL Generation"
        EmitWire["DefWire(name, tpe)"]
        EmitConnect["Connect(wire, value)"]
        EmitInvalid["DefInvalid(wire)"]
    end
    
    CreateWire --> BindWire
    BindWire --> AddToIdsWire
    AddToIdsWire --> Connect
    Connect --> NameIdWire
    NameIdWire --> ForceNameWire
    ForceNameWire --> EmitWire
    EmitWire --> EmitConnect
    EmitWire -.->|"if never connected"| EmitInvalid
```

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:92](), [core/src/main/scala/chisel3/RawModule.scala:111-154](), [core/src/main/scala/chisel3/Data.scala:509]()

Like registers, wires receive a `WireBinding` when created:
- `enclosure: RawModule` - the module that owns this wire
- `parentBlock: Option[Block]` - the block scope where the wire was created

Wires are named with a default prefix of "_WIRE" during module close. The underscore prefix indicates these are typically internal implementation details rather than user-visible signals.

## Binding System Integration

Both registers and wires integrate into Chisel's binding system as `ConstrainedBinding` types, meaning they are constrained to be read/written only within appropriate module contexts.

### Binding Type Hierarchy

```mermaid
graph TB
    Binding["Binding<br/>(location: Option[BaseModule])"]
    TopBinding["TopBinding"]
    ConstrainedBinding["ConstrainedBinding<br/>(enclosure: BaseModule)"]
    BlockBinding["BlockBinding<br/>(parentBlock: Option[Block])"]
    
    RegBinding["RegBinding<br/>(enclosure, parentBlock)"]
    WireBinding["WireBinding<br/>(enclosure, parentBlock)"]
    
    OpBinding["OpBinding<br/>(enclosure, parentBlock)"]
    PortBinding["PortBinding<br/>(enclosure)"]
    
    Binding --> TopBinding
    TopBinding --> ConstrainedBinding
    ConstrainedBinding --> BlockBinding
    
    BlockBinding --> RegBinding
    BlockBinding --> WireBinding
    BlockBinding --> OpBinding
    
    ConstrainedBinding --> PortBinding
    
    style RegBinding fill:#f9f9f9
    style WireBinding fill:#f9f9f9
```

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:48-92]()

### Binding Properties

| Property | RegBinding | WireBinding | Purpose |
|----------|-----------|-------------|---------|
| `enclosure` | `RawModule` | `RawModule` | Module that owns the signal |
| `parentBlock` | `Option[Block]` | `Option[Block]` | Block scope for layer support |
| `location` | `Some(enclosure)` | `Some(enclosure)` | Where signal can be accessed |
| Readable from | Enclosure and descendants | Enclosure and descendants | Visibility rules |
| Writable from | Enclosure only | Enclosure only | Connection rules |

The binding system enforces hardware semantics by tracking where each `Data` was created and ensuring connections only occur in valid contexts. For example, `MonoConnect.connect` checks bindings to verify a sink is writable and a source is readable before emitting connection commands.

**Sources:** [core/src/main/scala/chisel3/internal/MonoConnect.scala:261-352]()

## Hardware Generation

During FIRRTL generation, registers and wires are converted to FIRRTL statements based on their bindings.

### Register FIRRTL Emission

```mermaid
graph TD
    RegData["Data with RegBinding"]
    
    CheckType["Extract Type<br/>(UInt, SInt, Clock, etc.)"]
    ExtractClock["Get implicit Clock"]
    ExtractReset["Get implicit Reset<br/>(if RegInit)"]
    ExtractInit["Get init value<br/>(if RegInit)"]
    
    EmitDef["DefRegister(info, name, tpe,<br/>clock, reset, init)"]
    
    RegData --> CheckType
    RegData --> ExtractClock
    RegData --> ExtractReset
    RegData --> ExtractInit
    
    CheckType --> EmitDef
    ExtractClock --> EmitDef
    ExtractReset --> EmitDef
    ExtractInit --> EmitDef
```

**Sources:** [core/src/main/scala/chisel3/RawModule.scala:144-147]()

A `Reg(UInt(8.W))` generates FIRRTL:
```
reg myReg : UInt<8>, clock
```

A `RegInit(0.U(8.W))` generates:
```
reg myReg : UInt<8>, clock with : (reset => (reset, UInt<8>(0)))
```

### Wire FIRRTL Emission

```mermaid
graph TD
    WireData["Data with WireBinding"]
    
    CheckTypeW["Extract Type<br/>(UInt, SInt, Bundle, etc.)"]
    CheckConn["Check for connections"]
    
    EmitDefW["DefWire(info, name, tpe)"]
    EmitConnect["Connect(info, wire.lref, source.ref)"]
    EmitInvalidW["DefInvalid(info, wire.lref)"]
    
    WireData --> CheckTypeW
    WireData --> CheckConn
    
    CheckTypeW --> EmitDefW
    CheckConn -->|"has connection"| EmitConnect
    CheckConn -->|"no connection"| EmitInvalidW
    
    EmitDefW --> EmitConnect
    EmitDefW --> EmitInvalidW
```

**Sources:** [core/src/main/scala/chisel3/RawModule.scala:146-147](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:408-415]()

A `Wire(UInt(8.W))` connected with `wire := value` generates:
```
wire myWire : UInt<8>
connect myWire, value
```

An unconnected wire generates:
```
wire myWire : UInt<8>
myWire is invalid
```

### Naming in the Module Namespace

Both registers and wires are named during the module close phase. The `nameId` function processes each `HasId` based on its binding:

```mermaid
graph LR
    HasId["Data in module._ids"]
    
    CheckBinding["Check binding type"]
    
    RegCase["RegBinding"]
    WireCase["WireBinding"]
    OpCase["OpBinding"]
    PortCase["PortBinding"]
    
    NameReg["forceName('REG', namespace)"]
    NameWire["forceName('_WIRE', namespace)"]
    NameOp["forceName('_T', namespace)"]
    NamePort["forceName('PORT', namespace)"]
    
    HasId --> CheckBinding
    CheckBinding --> RegCase
    CheckBinding --> WireCase
    CheckBinding --> OpCase
    CheckBinding --> PortCase
    
    RegCase --> NameReg
    WireCase --> NameWire
    OpCase --> NameOp
    PortCase --> NamePort
```

**Sources:** [core/src/main/scala/chisel3/RawModule.scala:111-154](), [core/src/main/scala/chisel3/Data.scala:144-147]()

The `forceName` method checks if the signal has a seed name (e.g., from `.suggestName()` or variable name inference). If not, it assigns a default name with the specified prefix. The namespace ensures all names are unique within the module by appending suffixes like "_1", "_2", etc. when conflicts occur.

## Aggregate Type Support

Both registers and wires support aggregate types like `Bundle` and `Vec`. The binding applies to the root aggregate, with child elements receiving `ChildBinding` that points to their parent.

```mermaid
graph TD
    RegVec["Reg(Vec(4, UInt(8.W)))"]
    
    RootVec["Vec[UInt] with RegBinding"]
    Child0["vec(0): UInt with ChildBinding(vec)"]
    Child1["vec(1): UInt with ChildBinding(vec)"]
    Child2["vec(2): UInt with ChildBinding(vec)"]
    Child3["vec(3): UInt with ChildBinding(vec)"]
    
    RegVec --> RootVec
    RootVec --> Child0
    RootVec --> Child1
    RootVec --> Child2
    RootVec --> Child3
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:245-260](), [core/src/main/scala/chisel3/internal/Binding.scala:107-109]()

When a register or wire has an aggregate type:
1. The root aggregate receives the `RegBinding` or `WireBinding`
2. All child elements receive `ChildBinding(parent)` during the bind phase
3. The `location` of child elements is derived from their parent's binding
4. Connections can be made to the root (bulk connect) or to individual children

This hierarchical binding structure enables type-safe access to aggregate fields while maintaining a single source of truth for the signal's location in the module hierarchy.

**Sources:** [core/src/main/scala/chisel3/Data.scala:445-452](), [core/src/main/scala/chisel3/internal/Binding.scala:107-109]()

---

# Page: Memories

# Memories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [etc/circt.json](etc/circt.json)
- [lit/tests/Converter/Circuit.sc](lit/tests/Converter/Circuit.sc)
- [lit/tests/Converter/Debug.sc](lit/tests/Converter/Debug.sc)
- [lit/tests/Converter/Module.sc](lit/tests/Converter/Module.sc)
- [lit/tests/Property/Good.sc](lit/tests/Property/Good.sc)
- [lit/tests/SmokeTest.sc](lit/tests/SmokeTest.sc)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This document covers memory primitives in Chisel, which are used to create on-chip memory elements like RAMs, ROMs, and register files. Chisel provides two primary memory types: `Mem` (asynchronous read) and `SyncReadMem` (synchronous read), along with utilities for memory initialization and higher-level abstractions like `SRAM`.

## Memory Types

### Memory Hierarchy

```mermaid
classDiagram
  class MemBase~T~ {
    <<abstract>>
    +t: T
    +length: BigInt
    +apply(idx: BigInt): T
    +apply(idx: UInt): T
    +read(idx: UInt): T
    +write(idx: UInt, data: T): Unit
  }
  
  class Mem~T~ {
    +Combinational read
    +Synchronous write
  }
  
  class SyncReadMem~T~ {
    +Synchronous read
    +Synchronous write
    +readUnderWrite: ReadUnderWrite
    +read(idx: UInt, en: Bool): T
    +readWrite(...): T
  }
  
  MemBase <|-- Mem
  MemBase <|-- SyncReadMem
```

Sources: [core/src/main/scala/chisel3/Mem.scala:40-189](), [core/src/main/scala/chisel3/Mem.scala:200-207](), [core/src/main/scala/chisel3/Mem.scala:260-390]()

Chisel provides two primary memory abstractions:

#### Mem

`Mem` implements a combinational/asynchronous-read, sequential/synchronous-write memory. Key characteristics:
- Read operations are combinational (requests return data in the same cycle)
- Write operations take effect on the rising clock edge after the request
- Read-after-write hazards are not an issue (new value can be read in the same cycle)

```scala
val memory = Mem(1024, UInt(32.W))  // 1024 elements, each 32 bits wide
```

Sources: [core/src/main/scala/chisel3/Mem.scala:191-207]()

#### SyncReadMem

`SyncReadMem` implements a sequential/synchronous-read, sequential/synchronous-write memory. Key characteristics:
- Both reads and writes take effect on the rising clock edge after the request
- Read-after-write behavior when reading and writing to the same address in the same cycle can be specified

```scala
// Basic declaration
val memory = SyncReadMem(1024, UInt(32.W))

// With read-under-write behavior specified
import chisel3.SyncReadMem._
val memory = SyncReadMem(1024, UInt(32.W), ReadFirst)  // Old value is read
```

The `ReadUnderWrite` parameter can be one of:
- `Undefined` (default) - Behavior is undefined in hardware (may save resources)
- `ReadFirst` (also called `Old`) - Returns the old value (read happens before write)
- `WriteFirst` (also called `New`) - Returns the new value being written

Sources: [core/src/main/scala/chisel3/Mem.scala:209-265]()

### Memory Operations Timing

```mermaid
sequenceDiagram
    participant "Clock" as C
    participant "Mem" as M
    participant "SyncReadMem" as S
    
    Note over M,S: Memory Read Timing
    C->>+C: Cycle N
    activate M
    Note over M: Read request<br/>addr = k
    M-->>M: Return data[k]<br/>(same cycle)
    deactivate M
    
    activate S
    Note over S: Read request<br/>addr = j
    S-->>S: Register request
    deactivate S
    C->>-C: 
    
    C->>+C: Cycle N+1
    activate S
    S-->>S: Return data[j]
    deactivate S
    C->>-C: 
    
    Note over M,S: Memory Write Timing
    C->>+C: Cycle N
    activate M
    Note over M: Write request<br/>addr = k, data = x
    M-->>M: Register request
    deactivate M
    
    activate S
    Note over S: Write request<br/>addr = j, data = y
    S-->>S: Register request
    deactivate S
    C->>-C: 
    
    C->>+C: Cycle N+1
    activate M
    M-->>M: data[k] = x
    deactivate M
    
    activate S
    S-->>S: data[j] = y
    deactivate S
    C->>-C: 
```

Sources: [core/src/main/scala/chisel3/Mem.scala:64-118](), [core/src/main/scala/chisel3/Mem.scala:269-292]()

## Memory Operations

### Reading from Memory

For `Mem`, reads are combinational:

```scala
// Read using apply method
val readData = memory(addr)

// Read using explicit read method
val readData = memory.read(addr)

// Read with explicit clock
val readData = memory.read(addr, clock)
```

For `SyncReadMem`, reads are synchronous:

```scala
// Basic read (returns data next cycle)
val readData = memory.read(addr)

// Conditional read with enable signal
val readData = memory.read(addr, enable)

// Explicit clock specification
val readData = memory.read(addr, enable, clock)
```

Sources: [core/src/main/scala/chisel3/Mem.scala:74-84](), [core/src/main/scala/chisel3/Mem.scala:269-292]()

### Writing to Memory

For both memory types, writes are synchronous:

```scala
// Basic write
memory.write(addr, writeData)

// Write with explicit clock
memory.write(addr, writeData, clock)
```

Sources: [core/src/main/scala/chisel3/Mem.scala:100-104]()

### Masked Writes for Vector Elements

When the memory's element type is a `Vec`, you can perform masked writes to selectively update elements:

```scala
val memory = Mem(1024, Vec(4, UInt(8.W)))
val mask = Seq(true.B, false.B, true.B, false.B)
memory.write(addr, writeData, mask)
```

This will only update elements where the corresponding mask bit is `true`.

Sources: [core/src/main/scala/chisel3/Mem.scala:120-140](), [core/src/main/scala/chisel3/Mem.scala:18-19]()

### Combined Read/Write Ports

`SyncReadMem` provides a `readWrite` method to create a port that can perform either a read or write operation:

```scala
// Basic read/write port
val readData = memory.readWrite(addr, writeData, enable, isWrite)

// With explicit clock
val readData = memory.readWrite(addr, writeData, enable, isWrite, clock)

// With write mask for Vec types
val readData = memory.readWrite(addr, writeData, mask, enable, isWrite)
```

When `enable` is true:
- If `isWrite` is true, a write is performed
- If `isWrite` is false, a read is performed and data is returned on the next cycle

Sources: [core/src/main/scala/chisel3/Mem.scala:296-389]()

## Memory Initialization

Chisel provides utilities to initialize memories from files during simulation:

### Memory Initialization Utilities

```mermaid
flowchart TD
    subgraph "Memory Initialization Utilities"
        loadFile["loadMemoryFromFile"]
        loadFileInline["loadMemoryFromFileInline"]
        
        loadFile --> |"Annotates memory\nfor file loading"| LoadMemoryAnnotation["LoadMemoryAnnotation"]
        loadFileInline --> |"Annotates memory\nfor inline loading"| MemoryFileInlineAnnotation["MemoryFileInlineAnnotation"]
    end
    
    subgraph "Memory Types"
        Mem["Mem[T]"]
        SyncReadMem["SyncReadMem[T]"]
    end
    
    Mem -.-> loadFile
    Mem -.-> loadFileInline
    SyncReadMem -.-> loadFile
    SyncReadMem -.-> loadFileInline
    
    subgraph "File Formats"
        Hex["Hex (.hex)"]
        Binary["Binary (.bin)"]
    end
    
    loadFile --> Hex
    loadFile --> Binary
    loadFileInline --> Hex
    loadFileInline --> Binary
```

Sources: [src/main/scala/chisel3/util/experimental/LoadMemoryTransform.scala:69-92](), [src/main/scala/chisel3/util/experimental/LoadMemoryTransform.scala:153-167]()

### Loading From Files

The `loadMemoryFromFile` utility annotates a memory for initialization from a file:

```scala
import chisel3.util.experimental.loadMemoryFromFile
import firrtl.annotations.MemoryLoadFileType

// Load from hex file (default)
loadMemoryFromFile(memory, "mem_init.hex")

// Load from binary file
loadMemoryFromFile(memory, "mem_init.bin", MemoryLoadFileType.Binary)
```

The file format should be text with each line representing one memory element:

```
0  // Element at address 0
7  // Element at address 1
d  // Element at address 2
15 // Element at address 3
```

Sources: [src/main/scala/chisel3/util/experimental/LoadMemoryTransform.scala:11-92]()

### Inline Memory Loading

`loadMemoryFromFileInline` annotates a memory to include the file content directly in the generated Verilog:

```scala
import chisel3.util.experimental.loadMemoryFromFileInline

loadMemoryFromFileInline(memory, "mem_init.hex")
```

This includes Verilog directives like `$readmemh` or `$readmemb` directly in the module.

Sources: [src/main/scala/chisel3/util/experimental/LoadMemoryTransform.scala:94-167]()

## SRAM Abstraction

The `SRAM` utility provides a higher-level memory interface with explicit read, write, and read-write ports:

```mermaid
classDiagram
    class SRAMInterface~T~ {
        +memSize: BigInt
        +dataType: T
        +numReadPorts: Int
        +numWritePorts: Int
        +numReadwritePorts: Int
        +masked: Boolean
        +readPorts: Vec[MemoryReadPort[T]]
        +writePorts: Vec[MemoryWritePort[T]]
        +readwritePorts: Vec[MemoryReadWritePort[T]]
    }
    
    class MemoryReadPort~T~ {
        +address: UInt
        +enable: Bool
        +data: T
    }
    
    class MemoryWritePort~T~ {
        +address: UInt
        +enable: Bool
        +data: T
        +mask: Option[Vec[Bool]]
    }
    
    class MemoryReadWritePort~T~ {
        +address: UInt
        +enable: Bool
        +isWrite: Bool
        +readData: T
        +writeData: T
        +mask: Option[Vec[Bool]]
    }
    
    SRAMInterface --> "0..*" MemoryReadPort: readPorts
    SRAMInterface --> "0..*" MemoryWritePort: writePorts
    SRAMInterface --> "0..*" MemoryReadWritePort: readwritePorts
```

Sources: [src/main/scala-2/chisel3/util/SRAM.scala:28-170]()

### Creating an SRAM

The `SRAM` utility creates a multi-port memory with the specified number of ports:

```scala
import chisel3.util.SRAM

// Create an SRAM with 2 read ports, 1 write port, and no read-write ports
val sramInterface = SRAM(
  size = 1024,
  tpe = UInt(32.W),
  numReadPorts = 2,
  numWritePorts = 1,
  numReadwritePorts = 0
)

// Create a masked SRAM for Vec elements
val maskedSram = SRAM.masked(
  size = 1024,
  tpe = Vec(4, UInt(8.W)),
  numReadPorts = 1,
  numWritePorts = 1,
  numReadwritePorts = 0
)
```

Sources: [src/main/scala-2/chisel3/util/SRAM.scala:318-544]()

### Using SRAM Ports

Access the SRAM through its port bundles:

```scala
// Read ports
val readAddr = Wire(UInt())
val readEnable = Wire(Bool())
sramInterface.readPorts(0).address := readAddr
sramInterface.readPorts(0).enable := readEnable
val readData = sramInterface.readPorts(0).data

// Write ports
val writeAddr = Wire(UInt())
val writeData = Wire(chiselTypeOf(sramInterface.dataType))
val writeEnable = Wire(Bool())
sramInterface.writePorts(0).address := writeAddr
sramInterface.writePorts(0).data := writeData
sramInterface.writePorts(0).enable := writeEnable

// For masked writes (if applicable)
val writeMask = Wire(Vec(4, Bool()))
sramInterface.writePorts(0).mask.get := writeMask
```

Sources: [src/main/scala-2/chisel3/util/SRAM.scala:171-178]()

### SRAM with Memory Initialization

You can also initialize an SRAM from a file:

```scala
import chisel3.util.{SRAM, HexMemoryFile}

// Create an SRAM initialized from a hex file
val sramInterface = SRAM(
  size = 1024,
  tpe = UInt(32.W),
  numReadPorts = 1,
  numWritePorts = 1,
  numReadwritePorts = 0,
  memoryFile = HexMemoryFile("init.hex")
)
```

Sources: [src/main/scala-2/chisel3/util/SRAM.scala:373-394](), [src/main/scala-2/chisel3/util/SRAM.scala:184-203]()

## Best Practices

### Choosing Between Memory Types

- Use `Mem` when you need combinational (same-cycle) reads
- Use `SyncReadMem` when targeting FPGA/ASIC block RAMs, which typically have synchronous reads
- `SyncReadMem` often maps more efficiently to hardware memory resources

### Read-After-Write Considerations

- For `Mem`, read-after-write isn't an issue (reads are combinational, so updated values are available immediately)
- For `SyncReadMem`, specify the read-under-write behavior explicitly when reading and writing to the same address in the same cycle
- Consider using separate addresses for simultaneous reads and writes when possible

### Memory Initialization

- Use `loadMemoryFromFile` when the memory file should be loaded externally
- Use `loadMemoryFromFileInline` when the memory file content should be included directly in the generated Verilog
- For testbenches, consider using the SRAM utilities with memory initialization

---

# Page: Control Flow

# Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Purpose and Scope

This page documents Chisel's control flow constructs for expressing conditional hardware logic. It covers the `when`/`elsewhen`/`otherwise` constructs for conditional multiplexing and the `switch`/`is` constructs for case-based selection. These constructs translate to multiplexer networks and conditional assignment logic in the generated hardware.

For connection operators that determine how signals are wired together, see [Connections and Operations](#3.4). For sequential logic constructs like registers, see [Registers and Wires](#3.5).

## Control Flow Overview

Chisel provides two primary mechanisms for expressing conditional logic:

1. **Conditional blocks** (`when`/`elsewhen`/`otherwise`) - General-purpose conditional logic
2. **Case statements** (`switch`/`is`) - Pattern matching for cleaner multi-way branching

Unlike software control flow which determines execution paths, hardware control flow determines which values are selected and assigned through multiplexer networks. All branches are evaluated concurrently in hardware; the condition merely selects which result propagates.

### Hardware Semantics

```mermaid
graph TB
    subgraph "Software vs Hardware Semantics"
        SW["Software: if-else<br/>Sequential execution<br/>One path taken"]
        HW["Hardware: when-otherwise<br/>Parallel evaluation<br/>Mux selects result"]
    end
    
    subgraph "Generated Hardware"
        Cond["Condition Signal<br/>(Bool)"]
        TruePath["True Branch Logic<br/>(combinational)"]
        FalsePath["False Branch Logic<br/>(combinational)"]
        Mux["Multiplexer<br/>(selects output)"]
        
        Cond -->|"sel"| Mux
        TruePath -->|"when true"| Mux
        FalsePath -->|"when false"| Mux
    end
    
    style Cond fill:#fff
    style TruePath fill:#fff
    style FalsePath fill:#fff
    style Mux fill:#fff
```

**Diagram: Control Flow Hardware Semantics**

Sources: [core/src/main/scala/chisel3/Module.scala:77-79]()

## Conditional Logic: when/elsewhen/otherwise

### Basic when Blocks

The `when` construct creates a conditional scope where assignments are active only when the condition is true. Syntactically, it resembles a software if-statement but generates hardware multiplexers.

**Typical Structure:**
```scala
when(condition) {
  // Assignments active when condition is true
  signal := trueValue
}.elsewhen(otherCondition) {
  // Assignments active when first is false and this is true
  signal := altValue
}.otherwise {
  // Assignments active when all conditions are false
  signal := defaultValue
}
```

### Block Depth Tracking

The Builder maintains a `whenDepth` counter to track nested conditional scopes. This ensures proper scoping and prevents malformed control flow structures.

```mermaid
graph LR
    Module["RawModule Construction"]
    CheckDepth["Check whenDepth == 0"]
    Error["Throw Internal Error"]
    Success["Module Closed"]
    
    Module --> CheckDepth
    CheckDepth -->|"depth != 0"| Error
    CheckDepth -->|"depth == 0"| Success
    
    style Module fill:#fff
    style CheckDepth fill:#fff
    style Error fill:#fff
    style Success fill:#fff
```

**Diagram: When Depth Validation During Module Close**

Sources: [core/src/main/scala/chisel3/Module.scala:77-79]()

### Block System and Visibility

Control flow constructs create `Block` objects that track the hierarchical context of hardware generation. Each block maintains its own command list and enforces visibility rules for signals.

**Block Hierarchy:**

```mermaid
graph TB
    ModuleBody["Module._body: Block<br/>(root block)"]
    WhenBlock["when() block<br/>(nested)"]
    ElsewhenBlock["elsewhen() block<br/>(nested)"]
    OtherwiseBlock["otherwise block<br/>(nested)"]
    
    ModuleBody --> WhenBlock
    ModuleBody --> ElsewhenBlock
    ModuleBody --> OtherwiseBlock
    
    WhenBlock -.-> Commands1["Commands:<br/>Connect, DefWire, etc."]
    ElsewhenBlock -.-> Commands2["Commands:<br/>Connect, DefWire, etc."]
    
    style ModuleBody fill:#fff
    style WhenBlock fill:#fff
    style ElsewhenBlock fill:#fff
    style OtherwiseBlock fill:#fff
```

**Diagram: Block Hierarchy Structure**

Sources: [core/src/main/scala/chisel3/RawModule.scala:463-464](), [core/src/main/scala/chisel3/RawModule.scala:70-76]()

### Visibility and Scope Rules

Signals declared within a `when` block have limited visibility. The `checkBlockVisibility` function enforces that signals are only referenced within their declaring block or parent blocks.

**Visibility Check Logic:**

| Signal Location | Current Block | Visible? | Error Behavior |
|----------------|---------------|----------|----------------|
| Module body | Module body | Yes | - |
| Module body | Nested when | Yes | - |
| when block | Same when | Yes | - |
| when block | Sibling when | No | "escaped scope" error |
| when block | Parent module | No | "escaped scope" error |

```mermaid
graph TB
    CheckVis["checkBlockVisibility(data)"]
    GetBinding["data.topBinding"]
    BlockBinding["BlockBinding?"]
    CheckStack["Builder.blockStack<br/>contains parentBlock?"]
    Visible["Return None<br/>(visible)"]
    NotVisible["Return Some(blockInfo)<br/>(not visible)"]
    
    CheckVis --> GetBinding
    GetBinding --> BlockBinding
    BlockBinding -->|"Yes"| CheckStack
    BlockBinding -->|"No"| Visible
    CheckStack -->|"Yes"| Visible
    CheckStack -->|"No"| NotVisible
    
    style CheckVis fill:#fff
    style GetBinding fill:#fff
    style BlockBinding fill:#fff
    style CheckStack fill:#fff
    style Visible fill:#fff
    style NotVisible fill:#fff
```

**Diagram: Block Visibility Check Flow**

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:90-102]()

### Block Bindings

Data elements created within conditional blocks receive `BlockBinding` to track their context. This binding includes a reference to the parent block for visibility enforcement.

**Block Binding Types:**

```mermaid
classDiagram
    class TopBinding {
        <<trait>>
        +location: Option[BaseModule]
    }
    
    class BlockBinding {
        <<trait>>
        +parentBlock: Option[Block]
    }
    
    class OpBinding {
        +enclosure: RawModule
        +parentBlock: Option[Block]
    }
    
    class RegBinding {
        +enclosure: RawModule
        +parentBlock: Option[Block]
    }
    
    class WireBinding {
        +enclosure: RawModule
        +parentBlock: Option[Block]
    }
    
    TopBinding <|-- BlockBinding
    BlockBinding <|-- OpBinding
    BlockBinding <|-- RegBinding
    BlockBinding <|-- WireBinding
    
    style TopBinding fill:#fff
    style BlockBinding fill:#fff
    style OpBinding fill:#fff
    style RegBinding fill:#fff
    style WireBinding fill:#fff
```

**Diagram: Block Binding Hierarchy**

Sources: [core/src/main/scala/chisel3/internal/Binding.scala:70-92]()

## Case Statements: switch/is

### Switch Construct

The `switch` statement provides pattern-matching semantics for hardware generation. It is particularly useful when selecting between multiple enumerated values or literal patterns.

**Typical Structure:**
```scala
switch(selector) {
  is(pattern1) {
    // Assignments when selector matches pattern1
  }
  is(pattern2) {
    // Assignments when selector matches pattern2
  }
  // Implicit default case if no patterns match
}
```

### Hardware Translation

A `switch`/`is` construct translates to a priority-encoded multiplexer network where each case generates an equality comparison and corresponding data path.

```mermaid
graph TB
    Selector["selector: UInt"]
    
    subgraph "Case Comparisons"
        Cmp1["selector === pattern1"]
        Cmp2["selector === pattern2"]
        Cmp3["selector === pattern3"]
    end
    
    subgraph "Data Paths"
        Path1["is(pattern1) logic<br/>(combinational)"]
        Path2["is(pattern2) logic<br/>(combinational)"]
        Path3["is(pattern3) logic<br/>(combinational)"]
        Default["default logic<br/>(if specified)"]
    end
    
    subgraph "Priority Mux"
        PrioMux["Priority-encoded<br/>Multiplexer Network"]
    end
    
    Selector --> Cmp1
    Selector --> Cmp2
    Selector --> Cmp3
    
    Cmp1 --> PrioMux
    Cmp2 --> PrioMux
    Cmp3 --> PrioMux
    
    Path1 --> PrioMux
    Path2 --> PrioMux
    Path3 --> PrioMux
    Default --> PrioMux
    
    style Selector fill:#fff
    style Cmp1 fill:#fff
    style Cmp2 fill:#fff
    style Cmp3 fill:#fff
    style PrioMux fill:#fff
```

**Diagram: Switch Statement Hardware Mapping**

## Connection Semantics in Control Flow

### Conditional Assignments

Within conditional blocks, the `:=` (mono-directional connect) operator creates conditional assignments. The generated hardware uses multiplexers to select between the last assigned value and the new value based on the condition.

**Assignment Precedence:**
1. Last write wins: Multiple assignments to the same signal result in the last assignment taking effect
2. Conditional overrides: Assignments in `otherwise` are overridden by assignments in `when` when the condition is true
3. Default values: Signals not assigned in all branches retain their previous value

### MonoConnect and Control Flow

The `MonoConnect` module performs element-level connection with visibility checks that account for block scoping.

```mermaid
graph TB
    Connect["MonoConnect.connect()"]
    CheckVis1["checkBlockVisibility(sink)"]
    CheckVis2["checkBlockVisibility(source)"]
    Error1["Builder.error()<br/>(escaped scope)"]
    Error2["Builder.error()<br/>(escaped scope)"]
    ContextCheck["dataConnectContextCheck()"]
    IssueConnect["issueConnect()<br/>(pushCommand)"]
    
    Connect --> CheckVis1
    Connect --> CheckVis2
    CheckVis1 -->|"Some(blockInfo)"| Error1
    CheckVis2 -->|"Some(blockInfo)"| Error2
    CheckVis1 -->|"None"| ContextCheck
    CheckVis2 -->|"None"| ContextCheck
    ContextCheck --> IssueConnect
    
    style Connect fill:#fff
    style CheckVis1 fill:#fff
    style CheckVis2 fill:#fff
    style ContextCheck fill:#fff
    style IssueConnect fill:#fff
```

**Diagram: Connection with Block Visibility Checks**

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:115-254](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:286-294]()

## Command Generation

### Block Command Lists

Each `Block` maintains a list of FIRRTL commands generated within that conditional scope. Commands include connections, wire declarations, and register updates.

```mermaid
graph LR
    subgraph "RawModule"
        AddCmd["addCommand(c: Command)"]
        CheckClosed["require(!_closed)"]
        CheckBlock["require(currentBlock.isDefined)"]
        GetBlock["Builder.currentBlock.get"]
        AddToBlock["block.addCommand(c)"]
    end
    
    AddCmd --> CheckClosed
    CheckClosed --> CheckBlock
    CheckBlock --> GetBlock
    GetBlock --> AddToBlock
    
    style AddCmd fill:#fff
    style CheckClosed fill:#fff
    style CheckBlock fill:#fff
    style GetBlock fill:#fff
    style AddToBlock fill:#fff
```

**Diagram: Command Addition to Current Block**

Sources: [core/src/main/scala/chisel3/RawModule.scala:78-82]()

### Command Types in Control Flow

Commands generated within control flow blocks include:

| Command Type | Purpose | Generated By |
|-------------|---------|--------------|
| `Connect` | Wire assignment | `:=` operator in when block |
| `DefInvalid` | Invalid/DontCare assignment | DontCare assignment in when |
| `DefWire` | Wire declaration | `Wire()` in when block |
| `DefReg` | Register declaration | `Reg()` in when block |
| `ProbeDefine` | Probe assignment | Probe connections in when |

Sources: [core/src/main/scala/chisel3/RawModule.scala:78-86]()

## Interaction with Module Construction

### Module Close and When Depth

During module construction, the Builder tracks the nesting depth of `when` blocks. When a module is closed, this depth must be zero, indicating all conditional blocks were properly closed.

**Module Close Validation:**

```mermaid
sequenceDiagram
    participant User
    participant Module
    participant Builder
    
    User->>Module: Constructor executes
    User->>Builder: when(cond) { ... }
    Builder->>Builder: whenDepth++
    Note over Builder: Conditional logic executes
    Builder->>Builder: whenDepth--
    
    Module->>Builder: generateComponent()
    Builder->>Builder: Check whenDepth == 0?
    
    alt whenDepth != 0
        Builder-->>Module: throwException<br/>"when() scope depth != 0"
    else whenDepth == 0
        Builder-->>Module: Continue close
    end
```

**Diagram: When Depth Validation Sequence**

Sources: [core/src/main/scala/chisel3/Module.scala:77-79]()

### withRegion for Advanced Block Management

The `withRegion` method allows advanced users to temporarily switch the current block context. This is used internally for cross-module connections and complex hierarchical constructs.

```scala
// Simplified conceptual usage
private[chisel3] def withRegion[A](newRegion: Block)(thunk: => A): A = {
  Builder.pushBlock(newRegion)
  val result = thunk
  require(Builder.currentBlock == Some(newRegion))
  Builder.popBlock()
  result
}
```

Sources: [core/src/main/scala/chisel3/RawModule.scala:70-76]()

## Best Practices

### Complete Assignment Coverage

**Recommendation:** Ensure all branches of conditional logic assign to the same set of signals, or use `otherwise` to provide default values. Incomplete assignments can lead to unintended latches or undefined behavior.

**Example Pattern:**
```scala
// Good: All branches assign to result
when(cond1) {
  result := value1
}.elsewhen(cond2) {
  result := value2
}.otherwise {
  result := defaultValue
}
```

### Avoid Deep Nesting

**Recommendation:** Deeply nested `when` blocks create complex priority logic and make code harder to reason about. Consider using `switch`/`is` for multi-way branches or flatten logic where possible.

### Signal Visibility

**Recommendation:** Be aware of block scope when declaring wires or registers within conditional blocks. Signals declared in a `when` block cannot be accessed outside that block.

**Problematic Pattern:**
```scala
when(enable) {
  val temp = Wire(UInt(8.W))  // Scoped to when block
  temp := input
}
// Cannot access temp here - visibility error
```

**Correct Pattern:**
```scala
val temp = Wire(UInt(8.W))  // Declared in module scope
when(enable) {
  temp := input
}.otherwise {
  temp := 0.U
}
// Can access temp here
```

### Priority Encoding Awareness

**Recommendation:** Remember that `switch`/`is` creates priority-encoded logic where earlier cases take precedence. For one-hot or mutually exclusive conditions, this may be suboptimal. Consider using `Mux` or `MuxCase` for explicit multiplexer structures.

## Summary Table: Control Flow Constructs

| Construct | Purpose | Hardware Translation | Typical Use Case |
|-----------|---------|---------------------|------------------|
| `when` | Single condition | 2:1 multiplexer | Enable logic, state updates |
| `elsewhen` | Chained conditions | Priority mux chain | Multi-condition selection |
| `otherwise` | Default case | Default path in mux | Fallback values |
| `switch`/`is` | Pattern matching | Priority-encoded mux | Enumeration handling, FSM |
| Block scope | Visibility control | Command list segregation | Hierarchy enforcement |

Sources: [core/src/main/scala/chisel3/Module.scala:77-79](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:90-102](), [core/src/main/scala/chisel3/internal/Binding.scala:70-92](), [core/src/main/scala/chisel3/RawModule.scala:70-82]()

---

# Page: Printing and Verification

# Printing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [etc/circt.json](etc/circt.json)
- [lit/tests/Converter/Circuit.sc](lit/tests/Converter/Circuit.sc)
- [lit/tests/Converter/Debug.sc](lit/tests/Converter/Debug.sc)
- [lit/tests/Converter/Module.sc](lit/tests/Converter/Module.sc)
- [lit/tests/Property/Good.sc](lit/tests/Property/Good.sc)
- [lit/tests/SmokeTest.sc](lit/tests/SmokeTest.sc)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This page covers Chisel's features for debugging and validating hardware designs: printing capabilities for outputting information during simulation and verification statements for checking design properties. Together, these features provide a powerful toolkit for ensuring correctness in hardware designs.

## Printing

### Overview

Chisel provides mechanisms to output debug information during simulation. This is especially useful for tracing signal values, understanding the state of your design, and debugging complex behavior.

```mermaid
classDiagram
    class Printable {
        <<abstract>>
        +unpack(): (String, Seq[Data])
        ++(that: Printable): Printables
    }
    
    Printable <|-- PString
    Printable <|-- FirrtlFormat
    Printable <|-- Name
    Printable <|-- FullName
    Printable <|-- Percent
    Printable <|-- SpecialFirrtlSubstitution
    
    class PString {
        +str: String
    }
    
    class FirrtlFormat {
        <<abstract>>
        +bits: Bits
        +specifier: Char
    }
    
    FirrtlFormat <|-- Decimal
    FirrtlFormat <|-- Hexadecimal
    FirrtlFormat <|-- Binary
    FirrtlFormat <|-- Character
    
    class Name {
        +data: Data
    }
    
    class FullName {
        +data: Data
    }
    
    class Percent {
        <<object>>
    }
    
    SpecialFirrtlSubstitution <|-- "HierarchicalModuleName"
    SpecialFirrtlSubstitution <|-- "SimulationTime"
```

Sources: [core/src/main/scala/chisel3/Printable.scala:45-404]()

### Printing Methods

The primary function for printing in Chisel is `printf`, which comes in two styles:

1. **Scala-style** with string interpolators: 
   ```scala
   printf(p"Value = $myUInt")
   ```

2. **C-style** with format strings and arguments:
   ```scala
   printf("Value = %d", myUInt)
   ```

Both styles are compiled down to Verilog's `$display` or similar constructs in the generated hardware.

Sources: [docs/src/explanations/printing.md:9-13]()

### String Interpolators

Chisel provides two main string interpolators for creating printable content:

* `p"..."`: A simple interpolator that supports basic string interpolation
* `cf"..."`: A more powerful interpolator that supports C-style format specifiers

```scala
val myUInt = 32.U
printf(p"myUInt = $myUInt")          // Displays: myUInt = 32
printf(cf"myUInt in hex = $myUInt%x") // Displays: myUInt in hex = 20
```

The `cf` interpolator is particularly powerful as it allows you to control the format of the displayed values.

Sources: [docs/src/explanations/printing.md:17-32](), [core/src/main/scala/chisel3/package.scala:168-330]()

### Format Specifiers

Chisel supports the following format specifiers:

| Format Specifier | Meaning |
|-----------------|---------|
| `%d` | Decimal number |
| `%x` | Hexadecimal number |
| `%b` | Binary number |
| `%c` | 8-bit ASCII character |
| `%n` | Name of signal |
| `%N` | Full name of signal (including hierarchy) |
| `%%` | Literal percent sign |
| `%m` | Hierarchical module name |
| `%T` | Simulation time |

Additionally, width modifiers for `%d`, `%x`, and `%b` are supported:

* A non-negative field width will override the default sizing
* Specifying `0` will display with minimum width (no padding)
* Examples: `%0d`, `%4x`, `%10b`

Sources: [docs/src/explanations/printing.md:67-103]()

### Special Values

There are special values you can include in your printable strings:

```scala
// Print the hierarchical module name
printf(cf"Module path: $HierarchicalModuleName")
// Same as above
printf(cf"Module path: %m")

// Print the current simulation time
printf(cf"Time: $SimulationTime")
// Same as above
printf(cf"Time: %T")

// Print a literal percent sign
printf(cf"This is 100$Percent complete")
// Same as above
printf(cf"This is 100%% complete")
```

Sources: [docs/src/explanations/printing.md:64-79]()

### Printing Aggregate Data Types

Chisel provides default pretty-printing for Vec and Bundle types:

```scala
val myVec = VecInit(5.U, 10.U, 13.U)
printf(cf"myVec = $myVec")
// Displays: myVec = Vec(5, 10, 13)

val myBundle = Wire(new Bundle {
  val foo = UInt()
  val bar = UInt()
})
myBundle.foo := 3.U
myBundle.bar := 11.U
printf(cf"myBundle = $myBundle")
// Displays: myBundle = Bundle(foo -> 3, bar -> 11)
```

Sources: [docs/src/explanations/printing.md:107-121]()

### Custom Printing

You can define custom printing for user-defined Bundles by overriding the `toPrintable` method:

```scala
class Message extends Bundle {
  val valid = Bool()
  val addr = UInt(32.W)
  val data = UInt(64.W)
  
  override def toPrintable: Printable = {
    val char = Mux(valid, 'v'.U, '-'.U)
    cf"Message:\n" +
    cf"  valid  : $char%c\n" +
    cf"  addr   : $addr%x\n" +
    cf"  data   : $data%x\n"
  }
}

val myMessage = Wire(new Message)
// ... initialize fields ...
printf(cf"$myMessage")
```

Sources: [docs/src/explanations/printing.md:125-160]()

### Logging with SimLog

For writing to files or organizing multiple log streams, Chisel provides the `SimLog` API:

```scala
class MyModule extends Module {
  // Write to a specific file
  val log = SimLog.file("logfile.log")
  val in = IO(Input(UInt(8.W)))
  log.printf(cf"in = $in%d\n")
  
  // Or use standard error (same as regular printf)
  val errLog = SimLog.StdErr
  errLog.printf(cf"Error: value $in out of range\n")
}
```

SimLog helps you create reusable modules that can work with any log destination.

Sources: [docs/src/explanations/printing.md:201-250]()

## Verification

### Overview

Chisel provides three main verification statements to ensure design correctness:

1. **assert**: Runtime checks during simulation
2. **assume**: Assumptions for formal verification
3. **cover**: Coverage points for formal verification

These statements help catch bugs early and ensure design specifications are met.

```mermaid
flowchart TD
    User["User Code"] --> |calls| Assert["assert"]
    User --> |calls| Assume["assume"]
    User --> |calls| Cover["cover"]
    
    Assert --> |macro expands to| AssertImpl["_applyWithSourceLinePrintable"]
    Assume --> |macro expands to| AssumeImpl["_applyWithSourceLinePrintable"]
    Cover --> |macro expands to| CoverImpl["_applyWithSourceLine"]
    
    AssertImpl --> |creates| FormatMsg["Format failure message"]
    AssertImpl --> |adds to| VerificationLayer["Verification Layer"]
    
    AssumeImpl --> |creates| FormatMsg
    AssumeImpl --> |adds to| VerificationLayer
    
    CoverImpl --> |adds to| VerificationLayer
    
    VerificationLayer --> |part of| FinalCircuit["Final Circuit"]
```

Sources: [core/src/main/scala-2/chisel3/VerificationStatementMacros.scala:19-210]()

### Assert

The `assert` statement checks a condition during simulation and generates an error if the condition is false:

```scala
val a = 3.U
val b = 3.U
assert(a === b) // Passes
assert(a === 4.U) // Fails with "Assertion failed"
assert(a === 4.U, "a should equal 4") // Fails with custom message
```

When an assertion fails, it prints the source file and line number where the failure occurred, along with any custom message provided. Assertions are only checked when the reset signal is inactive.

Sources: [core/src/main/scala-2/chisel3/VerificationStatementMacros.scala:45-112]()

### Assume

The `assume` statement is similar to assert but is used primarily for formal verification:

```scala
val a = IO(Input(UInt(8.W)))
assume(a < 10.U) // Assume a is less than 10 for formal verification
```

In simulation, an assume behaves like an assert, but in formal verification tools, it constrains the input space by assuming the condition is always true.

Sources: [core/src/main/scala-2/chisel3/VerificationStatementMacros.scala:114-171]()

### Cover

The `cover` statement creates coverage points for formal verification:

```scala
val a = IO(Input(UInt(8.W)))
cover(a === 3.U) // Create coverage point for when a equals 3
```

Coverage points allow formal verification tools to verify that certain states or conditions can be reached.

Sources: [core/src/main/scala-2/chisel3/VerificationStatementMacros.scala:173-209]()

### Verification Layers

All verification statements (assert, assume, cover) are placed in the `Verification` layer by default. This layering system allows verification code to be selectively included or excluded from the generated hardware.

```scala
// Will be included in the Verification layer
assert(condition)

// Use layer block to explicitly place verification in a layer
import chisel3.layer.block
block(layers.Verification.Assert) {
  assert(condition)
}
```

Sources: [src/test/scala-2/chiselTests/Printf.scala:46-48](), [core/src/main/scala-2/chisel3/VerificationStatementMacros.scala:105-110]()

### Labeling Verification Constructs

You can store references to verification constructs to label them in the generated Verilog:

```scala
class MyModule extends Module {
  val in = IO(Input(UInt(8.W)))
  val cov = cover(in === 3.U)
  val assm = assume(in =/= 2.U)
  val asst = assert(in < 10.U)
}
```

This produces labeled verification statements in the output:

```verilog
cover__cov: cover(in == 8'h3);
assume__assm: assume(in != 8'h2);
```

Sources: [src/test/scala-2/chiselTests/VerificationSpec.scala:39-59]()

## Integration with FIRRTL and Simulators

Both printing and verification statements are ultimately converted to FIRRTL and then to Verilog during the compilation process:

```mermaid
flowchart LR
    ChiselPrintf["printf/assert/assume/cover"] --> |converted to| FIRRTLCommands["FIRRTL Commands"]
    FIRRTLCommands --> |translated to| VerilogStatements["Verilog Statements"]
    VerilogStatements --> |executed by| Simulator["Simulator"]
    
    subgraph "Chisel"
        ChiselPrintf
    end
    
    subgraph "FIRRTL"
        FIRRTLCommands
    end
    
    subgraph "Verilog Output"
        VerilogStatements
    end
    
    subgraph "Simulation"
        Simulator
    end
```

Sources: [core/src/main/scala/chisel3/internal/firrtl/Serializer.scala:227-283]()

## Summary

Chisel's printing and verification features provide essential tools for debugging and validating hardware designs:

1. **Printing** enables visibility into your design during simulation, with powerful formatting options and custom printing capabilities
2. **Verification** statements let you ensure design correctness through assertions during simulation and constraints for formal verification

Together, these features form a comprehensive approach to hardware design validation, from early development stages through formal verification.

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/util/Arbiter.scala](src/main/scala/chisel3/util/Arbiter.scala)
- [src/main/scala/chisel3/util/Decoupled.scala](src/main/scala/chisel3/util/Decoupled.scala)
- [src/main/scala/chisel3/util/Valid.scala](src/main/scala/chisel3/util/Valid.scala)

</details>



The Chisel Standard Library (`chisel3.util` package) provides reusable hardware components, communication interfaces, and utility functions that extend the core language with common design patterns. These components abstract frequent hardware idioms such as ready-valid handshaking, arbitration, queuing, and arithmetic utilities, enabling designers to compose complex systems from well-tested building blocks.

This page provides an overview of the standard library's organization and core abstractions. For detailed documentation on specific components, see:
- [Decoupled Interfaces](#4.1) for ready-valid communication protocols
- [Arbiters](#4.2) for multiplexing and priority selection
- [Queues and FIFOs](#4.3) for buffering and flow control
- [Counters and Utilities](#4.4) for common hardware primitives

Advanced features such as cross-module wiring and debug observability are covered in [Advanced Features](#5).

## Package Organization

The standard library is organized into several functional categories within the `chisel3.util` package:

| Category | Components | Purpose |
|----------|-----------|---------|
| **Communication Interfaces** | `Valid`, `DecoupledIO`, `IrrevocableIO`, `ReadyValidIO` | Producer-consumer communication protocols |
| **Arbitration** | `Arbiter`, `RRArbiter`, `LockingArbiter`, `LockingRRArbiter` | Multiplexing multiple producers to single consumer |
| **Queues** | `Queue` | FIFO buffering with backpressure |
| **Generators** | `Counter`, `LFSR`, `SRAM` | Stateful hardware primitives |
| **Multiplexing** | `Mux1H`, `PriorityMux`, `MuxCase`, `MuxLookup` | Selection and routing |
| **Arithmetic** | `PopCount`, `log2Ceil`, `log2Floor`, `log2Up`, `isPow2` | Bit manipulation and width computation |
| **Pattern Matching** | `BitPat`, `switch`, `is` | Decoder and case statement utilities |
| **Reflection** | `DataMirror`, `BoringUtils` | Design introspection and cross-module wiring |

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82](), [src/main/scala/chisel3/util/Valid.scala:1-99](), [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

## Communication Interface Hierarchy

The standard library defines a family of communication interfaces with progressively stronger semantics:

```mermaid
graph TB
    subgraph "Communication Protocols"
        Valid["Valid[T]<br/>src/main/scala/chisel3/util/Valid.scala"]
        ReadyValid["ReadyValidIO[T]<br/>Base trait"]
        Decoupled["DecoupledIO[T]<br/>src/main/scala/chisel3/util/Decoupled.scala"]
        Irrevocable["IrrevocableIO[T]<br/>No retraction"]
    end
    
    subgraph "Bundle Fields"
        ValidBits["valid: Bool<br/>bits: T"]
        ReadyValidBits["ready: Bool<br/>valid: Bool<br/>bits: T"]
    end
    
    subgraph "Factory Methods"
        ValidApply["Valid.apply[T](gen: T)"]
        DecoupledApply["Decoupled.apply[T](gen: T)"]
        EnqIO["EnqIO.apply[T](gen: T)"]
        DeqIO["DeqIO.apply[T](gen: T)"]
    end
    
    subgraph "Semantics"
        NoBackpressure["Producer-driven<br/>No consumer backpressure"]
        Backpressure["Consumer backpressure<br/>Data valid until consumed"]
        NoRetract["Valid cannot be retracted<br/>Once asserted, must complete"]
    end
    
    Valid --> ValidBits
    ReadyValid --> ReadyValidBits
    Decoupled --> ReadyValid
    Irrevocable --> Decoupled
    
    ValidApply --> Valid
    DecoupledApply --> Decoupled
    EnqIO --> Decoupled
    DeqIO --> Decoupled
    
    Valid --> NoBackpressure
    Decoupled --> Backpressure
    Irrevocable --> NoRetract
```

Sources: [src/main/scala/chisel3/util/Valid.scala:24-57](), [src/main/scala/chisel3/util/Decoupled.scala:19-67]()

### Valid Interface

`Valid[T]` is the simplest communication interface, consisting of a `valid` bit and a `bits` field containing payload data. The producer asserts `valid` when data is available, but there is no mechanism for the consumer to apply backpressure.

**Key Methods:**
- `fire: Bool` - returns `valid`, indicating data is present
- `map[B](f: T => B): Valid[B]` - transforms the payload type

**Example Structure:**
```
class Valid[T] extends Bundle {
  val valid = Output(Bool())
  val bits = Output(gen)
}
```

Sources: [src/main/scala/chisel3/util/Valid.scala:24-57]()

### DecoupledIO Interface

`DecoupledIO[T]` extends `ReadyValidIO[T]` with ready-valid handshaking semantics. It adds a `ready` signal from consumer to producer, enabling backpressure. The transaction completes when both `valid` and `ready` are asserted simultaneously.

**Key Methods:**
- `fire: Bool` - returns `ready && valid`, indicating transaction completion
- `map[B](f: T => B): DecoupledIO[B]` - transforms the payload while preserving handshaking

**Factory Aliases:**
- `EnqIO.apply[T](gen: T)` - producer side (outputs valid/bits, inputs ready)
- `DeqIO.apply[T](gen: T)` - consumer side (flipped, outputs ready, inputs valid/bits)

Sources: [src/main/scala/chisel3/util/Decoupled.scala:19-81]()

### IrrevocableIO Interface

`IrrevocableIO[T]` imposes the additional constraint that once `valid` is asserted, it must remain asserted with the same `bits` value until `ready` is asserted. This guarantees forward progress and prevents producer-side retraction.

**Conversion:**
The `Decoupled.apply(irr: IrrevocableIO[T])` method safely downcasts an `IrrevocableIO` to `DecoupledIO` on the producer side, dropping the irrevocability guarantee but maintaining functional correctness.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:56-66]()

## Arbitration Architecture

Arbiters multiplex multiple `DecoupledIO` producers onto a single `DecoupledIO` consumer, implementing various priority and fairness policies:

```mermaid
graph TB
    subgraph "Arbiter Types"
        Arbiter["Arbiter[T]<br/>Fixed priority"]
        RRArbiter["RRArbiter[T]<br/>Round-robin"]
        LockingArbiter["LockingArbiter[T]<br/>Multi-cycle grants"]
        LockingRRArbiter["LockingRRArbiter[T]<br/>Multi-cycle RR"]
    end
    
    subgraph "ArbiterIO Bundle"
        ArbiterIn["io.in: Vec[n, Flipped(Decoupled[T])]"]
        ArbiterOut["io.out: Decoupled[T]"]
        ArbiterChosen["io.chosen: UInt<br/>Selected input index"]
    end
    
    subgraph "Control Logic"
        ArbiterCtrl["ArbiterCtrl.apply(request: Seq[Bool])<br/>Priority chain generator"]
        GrantLogic["Grant signals:<br/>in[i].ready := grant[i] && out.ready"]
        ChoiceLogic["Choice logic:<br/>Selects io.out.bits and io.chosen"]
    end
    
    subgraph "Locking Extensions"
        LockCounter["lockCount: Counter(count)<br/>Tracks remaining locked cycles"]
        LockIdx["lockIdx: Reg[UInt]<br/>Locked input index"]
        LockCondition["wantsLock: Option[T => Bool]<br/>Conditional locking"]
    end
    
    Arbiter --> ArbiterIO
    RRArbiter --> ArbiterIO
    LockingArbiter --> ArbiterIO
    LockingRRArbiter --> ArbiterIO
    
    ArbiterIO --> ArbiterIn
    ArbiterIO --> ArbiterOut
    ArbiterIO --> ArbiterChosen
    
    Arbiter --> ArbiterCtrl
    RRArbiter --> ArbiterCtrl
    
    ArbiterCtrl --> GrantLogic
    GrantLogic --> ChoiceLogic
    
    LockingArbiter --> LockCounter
    LockingArbiter --> LockIdx
    LockingArbiter --> LockCondition
    LockingRRArbiter --> LockCounter
    LockingRRArbiter --> LockIdx
```

Sources: [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

### ArbiterIO Bundle

All arbiter modules use the `ArbiterIO[T]` bundle interface, which provides:

| Port | Direction | Width | Description |
|------|-----------|-------|-------------|
| `io.in` | `Vec[n, Flipped(Decoupled[T])]` | n producers | Input requests from producers |
| `io.out` | `Decoupled[T]` | 1 consumer | Arbitrated output to consumer |
| `io.chosen` | `Output(UInt)` | `log2Ceil(n)` | Index of selected producer |

The `io.chosen` signal indicates which input was granted access, valid when `io.out.fire` is true.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:17-37]()

### Arbiter (Fixed Priority)

`Arbiter[T](gen: T, n: Int)` grants access to the lowest-indexed requesting producer. Higher-indexed producers are only granted if all lower-indexed producers have `valid` deasserted.

**Implementation Details:**
- Uses `ArbiterCtrl.apply(request: Seq[Bool])` to generate grant signals
- Priority chain: `grant[0] = request[0]`, `grant[i] = request[i] && !request[0] && ... && !request[i-1]`
- Selection logic iterates from `n-1` downto `0`, overwriting with lower indices when valid

Sources: [src/main/scala/chisel3/util/Arbiter.scala:41-47](), [src/main/scala/chisel3/util/Arbiter.scala:149-171]()

### RRArbiter (Round-Robin)

`RRArbiter[T](gen: T, n: Int, initLastGrant: Boolean)` extends `LockingRRArbiter` with `count=1` to implement fair round-robin arbitration. It maintains a `lastGrant` register to track the previous winner and prioritizes producers in circular order.

**Implementation Details:**
- `lastGrant` register stores the last granted input index
- `grantMask`: boolean array indicating which inputs are "after" `lastGrant` in circular order
- `validMask`: ANDs each input's `valid` with its `grantMask` position
- Prioritizes masked requests first, falls back to unmasked requests if none

Sources: [src/main/scala/chisel3/util/Arbiter.scala:78-103](), [src/main/scala/chisel3/util/Arbiter.scala:127-134]()

### LockingArbiter and LockingRRArbiter

These variants extend basic arbiters with multi-cycle locking. When a transaction begins, the arbiter locks to that producer for `count` cycles, preventing other producers from interrupting.

**Parameters:**
- `count: Int` - number of consecutive cycles to lock a grant
- `needsLock: Option[T => Bool]` - optional function to conditionally enable locking based on payload

**Locking Mechanism:**
- `lockCount: Counter(count)` tracks remaining locked cycles
- `lockIdx: Reg[UInt]` stores the locked input index
- When `io.out.fire && wantsLock`, sets `lockIdx := io.chosen` and increments `lockCount`
- While `locked`, forces `io.chosen := lockIdx` and gates all other inputs' `ready` signals

Sources: [src/main/scala/chisel3/util/Arbiter.scala:49-76](), [src/main/scala/chisel3/util/Arbiter.scala:105-112]()

## Type Transformation and Mapping

Both `Valid` and `DecoupledIO` provide `map` methods for transforming payload types while preserving interface semantics:

```mermaid
graph LR
    subgraph "map Method Pattern"
        Input["Original Interface<br/>Valid[A] or Decoupled[A]"]
        Transform["User Function<br/>f: A => B"]
        Output["Transformed Interface<br/>Valid[B] or Decoupled[B]"]
        Wire["Wire(...)<br/>Creates new interface"]
        Connect["Connections<br/>valid/ready preserved"]
    end
    
    Input --> Transform
    Transform --> Wire
    Wire --> Output
    Wire --> Connect
    
    subgraph "Valid.map Implementation"
        ValidMap1["_map_bits = f(bits)"]
        ValidMap2["_map = Wire(Valid(chiselTypeOf(_map_bits)))"]
        ValidMap3["_map.bits := _map_bits"]
        ValidMap4["_map.valid := valid"]
        ValidMap5["_map.readOnly"]
    end
    
    subgraph "DecoupledIO.map Implementation"
        DecMap1["_map_bits = f(bits)"]
        DecMap2["_map = Wire(Decoupled(chiselTypeOf(_map_bits)))"]
        DecMap3["_map.bits := _map_bits"]
        DecMap4["_map.valid := valid"]
        DecMap5["ready := _map.ready"]
    end
```

**Valid.map:**
```
def map[B <: Data](f: T => B): Valid[B] = {
  val _map_bits = f(bits)
  val _map = Wire(Valid(chiselTypeOf(_map_bits)))
  _map.bits := _map_bits
  _map.valid := valid
  _map.readOnly
}
```

**DecoupledIO.map:**
```
def map[B <: Data](f: T => B): DecoupledIO[B] = {
  val _map_bits = f(bits)
  val _map = Wire(Decoupled(chiselTypeOf(_map_bits)))
  _map.bits := _map_bits
  _map.valid := valid
  ready := _map.ready
  _map
}
```

The key difference is that `DecoupledIO.map` propagates `ready` backpressure from the mapped interface to the original, while `Valid.map` has no backpressure path.

Sources: [src/main/scala/chisel3/util/Valid.scala:46-56](), [src/main/scala/chisel3/util/Decoupled.scala:26-33]()

## Naming Conventions

The standard library follows consistent naming patterns to generate readable Verilog identifiers:

**Module Naming:**
Arbiter modules override `desiredName` to include type and width information:
- `Arbiter[UInt(8.W), 4]` → `"Arbiter4_UInt8"`
- `RRArbiter[Bool, 2]` → `"RRArbiter2_Bool"`

**Bundle Naming:**
`Valid` overrides `typeName` to embed the payload type:
- `Valid(UInt(4.W))` → `"Valid_UInt4"`

This ensures generated Verilog module and type names are descriptive and avoid collisions.

Sources: [src/main/scala/chisel3/util/Valid.scala:44](), [src/main/scala/chisel3/util/Arbiter.scala:133](), [src/main/scala/chisel3/util/Arbiter.scala:154]()

## Usage Patterns

### Producer-Consumer Communication

```
// Producer with backpressure
val producer = Wire(Decoupled(UInt(8.W)))
producer.valid := someCondition
producer.bits := someData
val canSend = producer.ready

// Consumer with backpressure
val consumer = Wire(Flipped(Decoupled(UInt(8.W))))
consumer.ready := canReceive
val hasData = consumer.valid
val receivedData = consumer.bits
val transactionOccurred = consumer.fire
```

### Multiplexing with Arbiters

```
val arb = Module(new RRArbiter(UInt(8.W), 3))
arb.io.in(0) <> producer0
arb.io.in(1) <> producer1
arb.io.in(2) <> producer2
consumer <> arb.io.out

// Monitor which producer won
val winner = arb.io.chosen
```

### Fire-and-Forget Communication

```
// Producer without backpressure
val valid_out = Wire(Valid(UInt(8.W)))
valid_out.valid := dataReady
valid_out.bits := data
// No ready signal to check
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82](), [src/main/scala/chisel3/util/Arbiter.scala:120-126](), [src/main/scala/chisel3/util/Valid.scala:24-57]()

## Relationship to Core Language

The standard library builds upon core Chisel primitives:

| Standard Library Component | Core Language Dependencies |
|---------------------------|----------------------------|
| `Valid`, `DecoupledIO` | `Bundle`, `Bool`, `Output`, `Input` |
| `Arbiter`, `RRArbiter` | `Module`, `IO`, `Wire`, `Reg`, `Counter` |
| `ArbiterCtrl` | `Bool` sequence operations, `scanLeft` |
| `EnqIO`, `DeqIO` | `Flipped` |
| Payload transformation (`map`) | `Wire`, `chiselTypeOf`, `:=` operator |

All standard library components generate hardware during elaboration and convert to FIRRTL IR through the same pipeline as user-defined modules. They impose no special compilation requirements beyond the core language.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82](), [src/main/scala/chisel3/util/Valid.scala:1-99](), [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

---

# Page: Decoupled Interfaces

# Decoupled Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/util/Arbiter.scala](src/main/scala/chisel3/util/Arbiter.scala)
- [src/main/scala/chisel3/util/Decoupled.scala](src/main/scala/chisel3/util/Decoupled.scala)
- [src/main/scala/chisel3/util/Valid.scala](src/main/scala/chisel3/util/Valid.scala)

</details>



## Purpose and Scope

This document describes Chisel's ready-valid interfaces for data transfer with backpressure control. These interfaces are provided by the `chisel3.util` package and include:

- **`DecoupledIO[T]`**: Standard ready-valid handshaking with no guarantees on signal stability
- **`IrrevocableIO[T]`**: Ready-valid with stronger guarantees (valid cannot deassert once asserted)
- **`Valid[T]`**: One-way valid signaling without backpressure

These interfaces are fundamental building blocks for managing data flow in digital designs. For the base data types used in these interfaces, see page 3.1 (Data Types). For arbiters that multiplex multiple decoupled streams, see page 4.2 (Arbiters).

## Ready-Valid Handshaking Overview

Ready-valid handshaking is a standard protocol for controlling data flow between digital components. It uses two control signals:

- `valid`: Asserted by the producer to indicate valid data is available
- `ready`: Asserted by the consumer to indicate it can accept data

A data transfer occurs when both `valid` and `ready` are asserted in the same clock cycle.

```mermaid
sequenceDiagram
    participant Producer
    participant Consumer
    
    note over Producer, Consumer: No Transfer
    Producer->>Consumer: valid = 0, data = X
    Consumer->>Producer: ready = 1
    
    note over Producer, Consumer: No Transfer
    Producer->>Consumer: valid = 1, data = A
    Consumer->>Producer: ready = 0
    
    note over Producer, Consumer: Transfer Occurs
    Producer->>Consumer: valid = 1, data = A
    Consumer->>Producer: ready = 1
    
    note over Producer, Consumer: No Transfer
    Producer->>Consumer: valid = 0, data = X
    Consumer->>Producer: ready = 0
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:12-16]()

## DecoupledIO Interface

### Class Hierarchy

The `DecoupledIO[T]` class extends `ReadyValidIO[T]`, which provides the core ready-valid handshaking protocol:

Title: DecoupledIO Class Hierarchy
```mermaid
classDiagram
    class ReadyValidIO~T~ {
        +valid: Bool
        +ready: Bool
        +bits: T
        +fire: Bool
    }
    
    class DecoupledIO~T~ {
        +map(f: T => B): DecoupledIO[B]
    }
    
    class IrrevocableIO~T~ {
        <<stronger guarantees>>
    }
    
    ReadyValidIO~T~ <|-- DecoupledIO~T~
    ReadyValidIO~T~ <|-- IrrevocableIO~T~
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:19]()

### Signal Semantics

A `DecoupledIO[T]` interface contains three signals:

| Signal | Direction | Type | Description |
|--------|-----------|------|-------------|
| `valid` | Output | `Bool` | Producer asserts when `bits` contains valid data |
| `ready` | Input | `Bool` | Consumer asserts when it can accept data this cycle |
| `bits` | Output | `T` | The data payload of parameterized type `T` |

The `fire` method returns `valid && ready`, indicating a successful data transfer occurred.

**No requirements are placed on the signaling of ready or valid** - either can be asserted or deasserted at any time. This flexibility allows various producer/consumer implementations but requires careful design to avoid deadlocks.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:12-17]()

### Transformation Method

The `map` method transforms the data payload while preserving handshaking signals:

```scala
// Example: Transform UInt to Bool
val uintDecoupled: DecoupledIO[UInt] = Decoupled(UInt(8.W))
val boolDecoupled: DecoupledIO[Bool] = uintDecoupled.map(x => x === 0.U)
```

Implementation details: The `map` function creates a new `DecoupledIO`, connects the valid signal, and wires ready back to the original interface.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:26-33]()

## Creating Decoupled Interfaces

### Factory Methods

The `Decoupled` companion object provides factory methods defined in [src/main/scala/chisel3/util/Decoupled.scala:37-67]():

Title: Decoupled Factory Methods
```mermaid
flowchart TD
    A["Decoupled.apply[T](gen: T)"]
    B["new DecoupledIO(gen)"]
    C["Decoupled.apply()"]
    D["DecoupledIO with EmptyBundle"]
    E["Decoupled.empty"]
    F["Decoupled.apply(irr: IrrevocableIO[T])"]
    G["DecoupledIO (downconverted)"]
    
    A --> B
    C --> D
    E --> D
    F --> G
```

**Basic Usage:**
```scala
// Create DecoupledIO for a data type
val myData = Decoupled(UInt(8.W))

// Create DecoupledIO with no payload
val noPayload = Decoupled()
// or
val noPayload2 = Decoupled.empty
```

**Downconversion from IrrevocableIO:** The `Decoupled.apply(irr: IrrevocableIO[T])` method converts an `IrrevocableIO` output to `DecoupledIO`, dropping irrevocability guarantees. This is only safe for producer (output) directions and will error if used on consumer (input) directions.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:37-67]()

### Producer and Consumer Helpers

The `EnqIO` and `DeqIO` objects provide semantic aliases for creating producer and consumer interfaces:

Title: EnqIO and DeqIO Factory Objects
```mermaid
flowchart LR
    EnqIO["EnqIO.apply[T](gen: T)"]
    DeqIO["DeqIO.apply[T](gen: T)"]
    Dec["Decoupled(gen)"]
    Flip["Flipped(Decoupled(gen))"]
    
    EnqIO --> Dec
    DeqIO --> Flip
```

| Object | Direction | Drives | Inputs | Use Case |
|--------|-----------|--------|--------|----------|
| `EnqIO[T](gen)` | Producer | `valid`, `bits` | `ready` | Module outputs data |
| `DeqIO[T](gen)` | Consumer | `ready` | `valid`, `bits` | Module inputs data |

**Example:**
```scala
class Producer extends Module {
  val io = IO(new Bundle {
    val out = EnqIO(UInt(8.W))  // This module produces data
  })
  // ... implementation
}

class Consumer extends Module {
  val io = IO(new Bundle {
    val in = DeqIO(UInt(8.W))   // This module consumes data
  })
  // ... implementation
}
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:72-81]()

## IrrevocableIO Interface

`IrrevocableIO[T]` is a subclass of `ReadyValidIO[T]` that adds a critical guarantee: **once `valid` is asserted, it cannot be deasserted until the transfer completes** (i.e., until `ready` is also asserted). Additionally, `bits` must remain stable while `valid` is asserted.

This stronger contract makes IrrevocableIO interfaces more restrictive but provides guarantees that simplify consumer logic. Consumers can safely sample `bits` on any cycle where `valid` is high, knowing the data will remain stable.

### Downconversion to DecoupledIO

An `IrrevocableIO` can be safely downconverted to `DecoupledIO` using `Decoupled.apply(irr: IrrevocableIO[T])`. This is only safe on the **producer (output) side**, as the consumer cannot know whether the producer will honor the irrevocability contract. The conversion performs a direction check to prevent misuse.

Title: IrrevocableIO to DecoupledIO Downconversion
```mermaid
flowchart LR
    IrrOut["IrrevocableIO (Output)"]
    DecOut["DecoupledIO (Output)"]
    Check["Direction Check"]
    Error["Error if Input"]
    
    IrrOut --> Check
    Check -->|"Output Direction"| DecOut
    Check -->|"Input Direction"| Error
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:52-67]()

## Valid Interface (No Backpressure)

The `Valid[T]` interface provides one-way signaling without backpressure. It contains only `valid` and `bits` signals - no `ready` signal for the consumer to assert.

Title: Valid Class Structure
```mermaid
classDiagram
    class Valid~T~ {
        +valid: Output[Bool]
        +bits: Output[T]
        +fire: Bool
        +map(f: T => B): Valid[B]
    }
```

### Signal Semantics

| Signal | Direction | Type | Description |
|--------|-----------|------|-------------|
| `valid` | Output | `Bool` | Asserted when `bits` contains valid data |
| `bits` | Output | `T` | The data payload |

The `fire` method simply returns `valid`, indicating data is being transmitted (though not necessarily received).

### Comparison of Interface Types

| Interface | Backpressure | Signal Count | Guarantees | Use Case |
|-----------|--------------|--------------|------------|----------|
| `Valid[T]` | No | 2 (`valid`, `bits`) | None | Broadcast, status signals, no flow control needed |
| `DecoupledIO[T]` | Yes | 3 (`valid`, `ready`, `bits`) | None | General-purpose with backpressure |
| `IrrevocableIO[T]` | Yes | 3 (`valid`, `ready`, `bits`) | Valid stable once asserted | Simplified consumer logic |

### Valid Factory and Transformation

The `Valid` companion object provides a factory method and the `map` transformation:

```scala
// Create Valid interface
val statusValid = Valid(UInt(8.W))

// Transform with map
val boolValid = statusValid.map(x => x > 5.U)
```

The `map` method creates a new `Valid` interface with transformed bits and marks it read-only.

Sources: [src/main/scala/chisel3/util/Valid.scala:24-57](), [src/main/scala/chisel3/util/Valid.scala:90-98]()

## Integration with Arbiters

Decoupled interfaces are commonly used with arbiters for multiplexing multiple data streams. The `ArbiterIO[T]` bundle accepts multiple `DecoupledIO[T]` inputs and produces a single `DecoupledIO[T]` output.

Title: ArbiterIO Interface Structure
```mermaid
graph LR
    In0["io.in(0): DecoupledIO[T]"]
    In1["io.in(1): DecoupledIO[T]"]
    InN["io.in(n-1): DecoupledIO[T]"]
    Arb["ArbiterIO[T]"]
    Out["io.out: DecoupledIO[T]"]
    Chosen["io.chosen: UInt"]
    
    In0 --> Arb
    In1 --> Arb
    InN --> Arb
    Arb --> Out
    Arb --> Chosen
```

The `ArbiterIO` bundle contains:
- `in`: A `Vec` of `n` flipped (input) `DecoupledIO[T]` interfaces
- `out`: An output `DecoupledIO[T]` interface
- `chosen`: A `UInt` indicating which input was selected

Chisel provides two arbiter implementations:
- **`Arbiter[T]`**: Fixed priority (lower indices have priority)
- **`RRArbiter[T]`**: Round-robin (fair access over time)

For detailed documentation on arbiters, see page 4.2 (Arbiters).

Sources: [src/main/scala/chisel3/util/Arbiter.scala:17-37](), [src/main/scala/chisel3/util/Arbiter.scala:149-171]()

## Usage Patterns

### Interface Creation and Connection

```scala
// Create standalone DecoupledIO
val dataChannel = Decoupled(UInt(8.W))

// Create producer interface in module IO
class ProducerModule extends Module {
  val io = IO(new Bundle {
    val out = EnqIO(UInt(8.W))
  })
}

// Create consumer interface in module IO
class ConsumerModule extends Module {
  val io = IO(new Bundle {
    val in = DeqIO(UInt(8.W))
  })
}

// Connect producer to consumer
val producer = Module(new ProducerModule)
val consumer = Module(new ConsumerModule)
consumer.io.in <> producer.io.out
```

### Monitoring Transfers

The `fire` method (inherited from `ReadyValidIO`) indicates when a transfer occurs:

```scala
val myDecoupled = Decoupled(UInt(8.W))
when(myDecoupled.fire) {
  // Transfer occurred this cycle
  printf("Transferred data: %d\n", myDecoupled.bits)
}
```

### Data Transformation

Both `DecoupledIO` and `Valid` support the `map` method for transforming payloads:

```scala
// Transform DecoupledIO payload
val uintData = Decoupled(UInt(8.W))
val isZero = uintData.map(x => x === 0.U)

// Transform Valid payload
val statusValid = Valid(UInt(4.W))
val statusHigh = statusValid.map(x => x > 7.U)
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:26-33](), [src/main/scala/chisel3/util/Valid.scala:50-56]()

## Best Practices

1. **Producer-Consumer Clarity**: Use `EnqIO` and `DeqIO` to clearly indicate the role of a module in data transfer.

2. **Ready-Valid Rules**: There are no specific requirements on the signaling of ready or valid, but common patterns are:
   - Consumer can assert `ready` before `valid` is asserted
   - Producer should not deassert `valid` until the transfer occurs (`ready` is asserted)
   - Data must be stable while `valid` is asserted

3. **Flow Control**: Use decoupled interfaces when the consumer may not be able to accept data every cycle.

4. **Simplicity**: For simpler cases where the consumer always accepts data, consider using the `Valid` interface instead.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:12-17](), [src/main/scala/chisel3/util/Valid.scala:12-16]()

## Implementation Details

The `DecoupledIO` class extends `ReadyValidIO` and adds a `map` method for transforming the data type. The `Decoupled` object provides factory methods for creating decoupled interfaces, including conversion from `IrrevocableIO`.

For consumers and producers, `EnqIO` and `DeqIO` are simple wrappers around `Decoupled` and `Flipped(Decoupled())` respectively.

Sources: [src/main/scala/chisel3/util/Decoupled.scala:19-81]()

---

# Page: Arbiters

# Arbiters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/util/Arbiter.scala](src/main/scala/chisel3/util/Arbiter.scala)
- [src/main/scala/chisel3/util/Decoupled.scala](src/main/scala/chisel3/util/Decoupled.scala)
- [src/main/scala/chisel3/util/Valid.scala](src/main/scala/chisel3/util/Valid.scala)

</details>



## Purpose and Scope

This page documents the arbiter modules in `chisel3.util`, which multiplex multiple DecoupledIO producer streams into a single DecoupledIO consumer stream. Arbiters handle the conflict resolution when multiple producers are ready to send data simultaneously.

For information about the DecoupledIO interface that arbiters operate on, see [Decoupled Interfaces](#4.1). For FIFO queuing with backpressure, see [Queues and FIFOs](#4.3).

---

## Overview

An arbiter selects at most one producer from N potential producers and forwards its data to a single consumer. All arbiters in Chisel share a common interface (`ArbiterIO`) but differ in their selection policies:

| Arbiter Type | Selection Policy | Multi-Cycle Grants | Use Case |
|--------------|------------------|-------------------|----------|
| `Arbiter` | Fixed priority (lower index wins) | No | Simple priority hierarchies |
| `RRArbiter` | Round-robin (fair rotation) | No | Fair resource sharing |
| `LockingArbiter` | Fixed priority with locking | Yes | Bus protocols requiring atomic transactions |
| `LockingRRArbiter` | Round-robin with locking | Yes | Fair atomic transactions |

Sources: [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

---

## Arbiter Structure

### High-Level Data Flow

```mermaid
graph LR
    Producer0["Producer 0<br/>(DecoupledIO)"]
    Producer1["Producer 1<br/>(DecoupledIO)"]
    ProducerN["Producer N-1<br/>(DecoupledIO)"]
    
    Arbiter["Arbiter Module<br/>(selection logic)"]
    
    Consumer["Consumer<br/>(DecoupledIO)"]
    
    Producer0 -->|"in(0)"| Arbiter
    Producer1 -->|"in(1)"| Arbiter
    ProducerN -->|"in(n-1)"| Arbiter
    
    Arbiter -->|"out"| Consumer
    Arbiter -->|"chosen"| ChosenSignal["chosen: UInt<br/>(selected index)"]
```

**Arbiter Data Flow**: N producers connect to the arbiter's input vector, and the arbiter selects one to forward to the consumer output. The `chosen` signal indicates which producer was selected.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:17-37]()

---

## ArbiterIO Interface

The `ArbiterIO` bundle defines the common interface for all arbiter types.

### Interface Definition

```mermaid
classDiagram
    class ArbiterIO {
        +Vec~DecoupledIO~ in
        +DecoupledIO out
        +UInt chosen
        +T gen (private)
        +Int n
    }
    
    class DecoupledIO {
        +T bits
        +Bool valid
        +Bool ready
    }
    
    ArbiterIO "n" --> "in" DecoupledIO : Flipped
    ArbiterIO "1" --> "out" DecoupledIO
```

**ArbiterIO Structure**: The interface contains a vector of flipped (input) DecoupledIO ports, a single output DecoupledIO port, and a chosen index.

### Field Descriptions

| Field | Type | Direction | Description |
|-------|------|-----------|-------------|
| `in` | `Vec(n, DecoupledIO(gen))` | Flipped (Input) | N producer inputs, each with ready-valid handshake |
| `out` | `DecoupledIO(gen)` | Output | Single consumer output with ready-valid handshake |
| `chosen` | `UInt(log2Ceil(n).W)` | Output | Index of the selected input (0 to n-1) |

The `chosen` signal is valid whenever `out.valid` is asserted, indicating which producer was granted access.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:17-37]()

---

## Fixed Priority Arbiter

### Arbiter Class

The `Arbiter` class implements a fixed priority arbitration scheme where lower-indexed producers have higher priority.

```mermaid
graph TD
    subgraph "Arbiter Selection Logic"
        CheckN["Check in(n-1).valid"]
        CheckN1["Check in(n-2).valid"]
        Check1["Check in(1).valid"]
        Check0["Check in(0).valid"]
        
        DefaultChoice["chosen = (n-1)"]
        
        DefaultChoice --> CheckN
        CheckN -->|"false"| CheckN1
        CheckN -->|"true"| GrantN["Grant n-1"]
        CheckN1 -->|"false"| Check1
        CheckN1 -->|"true"| GrantN1["Grant n-2"]
        Check1 -->|"false"| Check0
        Check1 -->|"true"| Grant1["Grant 1"]
        Check0 -->|"false"| Default["Default: n-1"]
        Check0 -->|"true"| Grant0["Grant 0<br/>(highest priority)"]
    end
```

**Priority Resolution**: The arbiter iterates from highest index to lowest. The last valid producer encountered wins, giving priority to lower indices.

### Implementation Details

The `Arbiter` selection logic is implemented by iterating backwards from index `n-2` to `0`, updating `io.chosen` and `io.out.bits` whenever a valid input is found [src/main/scala/chisel3/util/Arbiter.scala:158-165](). This means:

- Input 0 has the highest priority (checked last, overrides all others)
- Input n-1 has the lowest priority (default choice)
- If multiple inputs are valid, the lowest-indexed one is selected

The ready signal generation uses `ArbiterCtrl`, which computes grant signals ensuring only one producer receives ready at a time [src/main/scala/chisel3/util/Arbiter.scala:167-170]().

### ArbiterCtrl Logic

The `ArbiterCtrl` object implements the grant control logic:

```mermaid
graph LR
    Request0["request(0)"]
    Request1["request(1)"]
    Request2["request(2)"]
    
    Grant0["grant(0) = true"]
    Grant1["grant(1) = !request(0)"]
    Grant2["grant(2) = !(request(0) || request(1))"]
    
    Request0 --> Grant0
    Request0 --> Grant1
    Request1 --> Grant1
    Request0 --> Grant2
    Request1 --> Grant2
```

**Grant Generation**: Each grant signal is the AND of "all higher priority requests are false". This ensures mutual exclusion.

The implementation uses `scanLeft` to compute the accumulated OR of previous requests, then inverts them [src/main/scala/chisel3/util/Arbiter.scala:42-46]().

### Usage Example

From the inline documentation [src/main/scala/chisel3/util/Arbiter.scala:142-147]():

```scala
val arb = Module(new Arbiter(UInt(), 2))
arb.io.in(0) <> producer0.io.out
arb.io.in(1) <> producer1.io.out
consumer.io.in <> arb.io.out
```

If both `producer0` and `producer1` have valid data, `producer0` will always be selected due to fixed priority.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:41-47](), [src/main/scala/chisel3/util/Arbiter.scala:149-171]()

---

## Round-Robin Arbiter

### RRArbiter Class

The `RRArbiter` class implements fair, round-robin arbitration where each producer gets an equal opportunity to be selected.

```mermaid
stateDiagram-v2
    state "LastGrant = 0" as S0
    state "LastGrant = 1" as S1
    state "LastGrant = 2" as S2
    state "LastGrant = n-1" as Sn
    
    [*] --> S0
    S0 --> S1 : in(1) granted
    S0 --> S2 : in(2) granted
    S0 --> Sn : in(n-1) granted
    S0 --> S0 : in(0) granted
    
    S1 --> S2 : in(2) granted
    S1 --> S0 : in(0) granted
    S1 --> S1 : in(1) granted
    
    S2 --> S0 : in(0) granted
    S2 --> S1 : in(1) granted
    
    Sn --> S0 : in(0) granted
```

**Round-Robin State Machine**: The `lastGrant` register tracks the most recently granted producer. The next grant prioritizes producers with index > lastGrant.

### Selection Algorithm

The RRArbiter uses a dual-phase approach:

1. **First Phase**: Check all producers with `index > lastGrant` (higher priority)
2. **Second Phase**: If no grant in first phase, check all producers starting from 0

This is implemented using `grantMask` and `validMask` [src/main/scala/chisel3/util/Arbiter.scala:90-96]():

| Mask | Purpose | Computation |
|------|---------|-------------|
| `grantMask` | Identifies producers after lastGrant | `i.asUInt > lastGrant` |
| `validMask` | Filters valid producers in first phase | `in(i).valid && grantMask(i)` |

The grant control logic concatenates both phases: `validMask(0..n-1) ++ in.valid(0..n-1)`, then applies `ArbiterCtrl` to get mutual exclusion [src/main/scala/chisel3/util/Arbiter.scala:94-96]().

### LastGrant Register

The `lastGrant` register updates on every successful handshake (`io.out.fire`) to remember which producer was just served [src/main/scala/chisel3/util/Arbiter.scala:85-89]().

The `initLastGrant` parameter controls initialization:
- `false` (default): `lastGrant` is uninitialized until first grant
- `true`: `lastGrant` initializes to 0, ensuring predictable first grant

### Usage Example

From the inline documentation [src/main/scala/chisel3/util/Arbiter.scala:120-125]():

```scala
val arb = Module(new RRArbiter(UInt(), 2))
arb.io.in(0) <> producer0.io.out
arb.io.in(1) <> producer1.io.out
consumer.io.in <> arb.io.out
```

The arbiter alternates between producers, giving each fair access even if both are continuously valid.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:78-103](), [src/main/scala/chisel3/util/Arbiter.scala:127-134]()

---

## Locking Arbiters

### Multi-Cycle Grant Semantics

Locking arbiters extend basic arbiters by allowing a producer to hold the grant for multiple cycles. This is useful for atomic transactions that cannot be interrupted.

```mermaid
sequenceDiagram
    participant P0 as "Producer 0"
    participant Arb as "LockingArbiter<br/>(count=3)"
    participant C as "Consumer"
    
    Note over Arb: lockCount = 0<br/>locked = false
    
    P0->>Arb: valid=1, bits=A
    Arb->>C: valid=1, bits=A, chosen=0
    C->>Arb: ready=1
    Note over Arb: Lock acquired<br/>lockCount = 1
    
    P0->>Arb: valid=1, bits=B
    Arb->>C: valid=1, bits=B, chosen=0
    C->>Arb: ready=1
    Note over Arb: lockCount = 2
    
    P0->>Arb: valid=1, bits=C
    Arb->>C: valid=1, bits=C, chosen=0
    C->>Arb: ready=1
    Note over Arb: lockCount = 0<br/>Lock released
```

**Locking Behavior**: When a producer is granted and `wantsLock` is true, the arbiter locks to that producer for `count` cycles of successful handshakes.

### LockingArbiterLike Base Class

The `LockingArbiterLike` abstract class implements the locking mechanism [src/main/scala/chisel3/util/Arbiter.scala:49-76](). Key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `lockCount` | `Counter(count)` | Tracks remaining locked cycles |
| `lockIdx` | `Reg(UInt)` | Stores the index of locked producer |
| `locked` | `Bool` | True when `lockCount.value =/= 0.U` |
| `wantsLock` | `Bool` | Determined by `needsLock` function or defaults to `true.B` |

### Lock Acquisition and Release

Lock acquisition occurs when [src/main/scala/chisel3/util/Arbiter.scala:64-67]():
1. `io.out.fire` (valid && ready handshake succeeds)
2. `wantsLock` is true for the current data

The arbiter then:
- Stores `io.chosen` in `lockIdx`
- Increments `lockCount`

While locked [src/main/scala/chisel3/util/Arbiter.scala:69-71]():
- `io.chosen` is forced to `lockIdx`
- Only `io.in(lockIdx).ready` can be true
- Other producers' `ready` signals are masked to false

### Conditional Locking

The `needsLock` parameter allows selective locking based on data content [src/main/scala/chisel3/util/Arbiter.scala:62]():

```scala
val wantsLock = needsLock.map(_(io.out.bits)).getOrElse(true.B)
```

If `needsLock = None`, all transactions acquire the lock. If `needsLock = Some(f)`, only transactions where `f(io.out.bits)` returns true acquire the lock.

### LockingArbiter Class

`LockingArbiter` combines locking with fixed priority [src/main/scala/chisel3/util/Arbiter.scala:105-112](). The grant logic uses `ArbiterCtrl` for priority resolution, identical to the basic `Arbiter`.

### LockingRRArbiter Class

`LockingRRArbiter` combines locking with round-robin fairness [src/main/scala/chisel3/util/Arbiter.scala:78-103](). It maintains a `lastGrant` register and uses `grantMask` / `validMask` for round-robin selection, identical to `RRArbiter`.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:49-112]()

---

## Class Hierarchy

```mermaid
classDiagram
    class Module {
        <<chisel3>>
    }
    
    class LockingArbiterLike {
        <<abstract>>
        +grant: Seq[Bool]*
        +choice: UInt*
        +io: ArbiterIO
        #lockCount: Counter
        #lockIdx: Reg
        #locked: Bool
    }
    
    class LockingArbiter {
        +grant: Seq[Bool]
        +choice: UInt
    }
    
    class LockingRRArbiter {
        +grant: Seq[Bool]
        +choice: UInt
        +lastGrant: Reg
        +grantMask: Seq[Bool]
        +validMask: Seq[Bool]
    }
    
    class RRArbiter {
    }
    
    class Arbiter {
        +io: ArbiterIO
    }
    
    Module <|-- LockingArbiterLike
    Module <|-- Arbiter
    LockingArbiterLike <|-- LockingArbiter
    LockingArbiterLike <|-- LockingRRArbiter
    LockingRRArbiter <|-- RRArbiter
    
    note for LockingArbiterLike "Abstract base for arbiters\nwith multi-cycle grants"
    note for RRArbiter "Round-robin arbiter\n(count=1 special case)"
```

**Arbiter Class Hierarchy**: The inheritance structure shows that `RRArbiter` is actually a specialized `LockingRRArbiter` with `count=1`, while `Arbiter` is independent.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:49-171]()

---

## Comparison Table

### Feature Comparison

| Feature | Arbiter | RRArbiter | LockingArbiter | LockingRRArbiter |
|---------|---------|-----------|----------------|------------------|
| **Selection** | Fixed priority | Round-robin | Fixed priority | Round-robin |
| **Fairness** | No (lower index favored) | Yes | No | Yes |
| **Multi-cycle grants** | No | No | Yes | Yes |
| **State** | None | `lastGrant` register | `lockCount`, `lockIdx` | `lockCount`, `lockIdx`, `lastGrant` |
| **Conditional locking** | N/A | N/A | Via `needsLock` | Via `needsLock` |
| **Initialization control** | No | Via `initLastGrant` | No | Via `initLastGrant` |

### When to Use Each Type

| Scenario | Recommended Arbiter |
|----------|---------------------|
| Simple priority hierarchy (e.g., high-priority interrupt, low-priority polling) | `Arbiter` |
| Fair resource sharing between equal peers | `RRArbiter` |
| Bus protocol with burst transactions (AXI, TileLink) | `LockingArbiter` or `LockingRRArbiter` |
| Need to prevent interruption of multi-cycle operations | `LockingArbiter` or `LockingRRArbiter` |
| Fair access with atomic transactions | `LockingRRArbiter` |

Sources: [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

---

## Implementation Notes

### Naming Convention

Both `Arbiter` and `RRArbiter` override `desiredName` to include the data type and input count [src/main/scala/chisel3/util/Arbiter.scala:133](), [src/main/scala/chisel3/util/Arbiter.scala:154]():

```scala
override def desiredName = s"Arbiter${n}_${gen.typeName}"
override def desiredName = s"RRArbiter${n}_${gen.typeName}"
```

This produces readable Verilog module names like `Arbiter4_UInt8` or `RRArbiter2_MyBundle`.

### Output Valid Signal

The `Arbiter` class has a specific implementation for `io.out.valid` [src/main/scala/chisel3/util/Arbiter.scala:170]():

```scala
io.out.valid := !grant.last || io.in.last.valid
```

This handles the edge case where no producer is requesting (all `grant` signals are false). In this case, `grant.last` is true (from `ArbiterCtrl`), so `out.valid` depends on `in.last.valid`.

### Count Parameter Semantics

For locking arbiters, the `count` parameter specifies how many successful handshakes (`io.out.fire`) must occur before the lock releases. A `count` of 1 means single-cycle arbitration (no locking effect), which is why `RRArbiter` uses `count=1` [src/main/scala/chisel3/util/Arbiter.scala:128]().

Sources: [src/main/scala/chisel3/util/Arbiter.scala:58-76](), [src/main/scala/chisel3/util/Arbiter.scala:133](), [src/main/scala/chisel3/util/Arbiter.scala:154](), [src/main/scala/chisel3/util/Arbiter.scala:170]()

---

# Page: Queues and FIFOs

# Queues and FIFOs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/util/Arbiter.scala](src/main/scala/chisel3/util/Arbiter.scala)
- [src/main/scala/chisel3/util/Counter.scala](src/main/scala/chisel3/util/Counter.scala)
- [src/main/scala/chisel3/util/Decoupled.scala](src/main/scala/chisel3/util/Decoupled.scala)
- [src/main/scala/chisel3/util/Valid.scala](src/main/scala/chisel3/util/Valid.scala)

</details>



## Purpose and Scope

This page documents the `Queue` module in Chisel's standard library (`chisel3.util`), which provides FIFO (First-In, First-Out) buffer implementations for hardware designs. Queues use the `DecoupledIO` interface for backpressure-capable communication between producer and consumer modules.

For information about the `DecoupledIO` ready-valid interface that Queues use, see [Decoupled Interfaces](#4.1). For information about arbitrating between multiple Queue outputs, see [Arbiters](#4.2).

---

## Overview

A Queue is a hardware buffer that stores data elements in FIFO order, providing elastic buffering between components with potentially different processing rates. Queues are essential for:

- **Rate matching**: Absorbing bursts of data when producer and consumer operate at different average rates
- **Timing closure**: Breaking combinational paths by inserting pipeline registers
- **Interface decoupling**: Allowing independent operation of producer and consumer logic

Queues in Chisel use `DecoupledIO` interfaces on both enqueue (input) and dequeue (output) sides, providing backpressure control through ready-valid handshaking.

**Key Characteristics:**
- **Enqueue side**: Consumer of `DecoupledIO` (drives `ready`, receives `valid` and `bits`)
- **Dequeue side**: Producer of `DecoupledIO` (drives `valid` and `bits`, receives `ready`)
- **Depth**: Configurable number of entries
- **Flow control**: Multiple implementation variants with different latency/throughput tradeoffs

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82]()

---

## Queue Module Structure

### Basic Interface

A Queue module has the following structure:

```
Module: Queue
  IO Bundle:
    enq: Flipped(DecoupledIO[T])  // Input interface
    deq: DecoupledIO[T]            // Output interface
    count: UInt                    // Optional: current occupancy
```

The enqueue interface accepts data from a producer (when `enq.valid && enq.ready`), and the dequeue interface sends data to a consumer (when `deq.valid && deq.ready`).

### Queue Instantiation Pattern

```scala
// Typical usage pattern
val myQueue = Module(new Queue(UInt(8.W), entries = 4))

// Connect producer
producer.io.out <> myQueue.io.enq

// Connect consumer
myQueue.io.deq <> consumer.io.in
```

### DecoupledIO Interface Relationship

The Queue module uses `DecoupledIO` on both sides, which provides the ready-valid handshaking protocol:

**DecoupledIO Structure (from [src/main/scala/chisel3/util/Decoupled.scala:19-34]()):**
- `valid: Bool` - Producer indicates data is available
- `ready: Bool` - Consumer indicates ability to accept data
- `bits: T` - The actual data payload
- `fire: Bool` - Transaction occurs when `valid && ready`

**Enqueue Side Naming:**
The enqueue side uses `EnqIO` which is a type alias for `DecoupledIO[T]` ([src/main/scala/chisel3/util/Decoupled.scala:72-74]()). It is flipped so the Queue drives `ready` and receives `valid`/`bits`.

**Dequeue Side Naming:**
The dequeue side uses `DeqIO` which is a flipped `DecoupledIO[T]` ([src/main/scala/chisel3/util/Decoupled.scala:79-81]()), making the Queue drive `valid`/`bits` and receive `ready`.

```mermaid
graph LR
    subgraph Producer["Producer Module"]
        P["producer.io.out<br/>(DecoupledIO)"]
    end
    
    subgraph Queue["Queue Module"]
        ENQ["io.enq<br/>(Flipped DecoupledIO)"]
        MEM["Internal<br/>Memory<br/>(Mem or SyncReadMem)"]
        DEQ["io.deq<br/>(DecoupledIO)"]
        ENQ --> MEM
        MEM --> DEQ
    end
    
    subgraph Consumer["Consumer Module"]
        C["consumer.io.in<br/>(Flipped DecoupledIO)"]
    end
    
    P -->|"valid,bits →<br/>← ready"| ENQ
    DEQ -->|"valid,bits →<br/>← ready"| C
```

**Diagram: Queue Module Interface**

Sources: [src/main/scala/chisel3/util/Decoupled.scala:19-81]()

---

## Queue Parameters

Queues are parameterized by several options that control behavior and performance:

| Parameter | Type | Description |
|-----------|------|-------------|
| `gen` | `T <: Data` | Data type of queue entries |
| `entries` | `Int` | Queue depth (number of entries) |
| `pipe` | `Boolean` | Enable pipe behavior (combinational enq→deq path when empty) |
| `flow` | `Boolean` | Enable flow behavior (combinational deq.ready→enq.ready path) |
| `useSyncReadMem` | `Boolean` | Use `SyncReadMem` instead of `Mem` (1-cycle read latency) |
| `hasFlush` | `Boolean` | Add flush input to clear queue contents |

### Queue Variants

Three common Queue configurations:

1. **Standard Queue** (`pipe=false, flow=false`):
   - Registered output, no bypass paths
   - 1 cycle latency when empty
   - Maximum throughput: 1 transaction per cycle

2. **Pipe Queue** (`pipe=true`):
   - Combinational path from enqueue to dequeue when empty
   - 0 cycle latency when empty
   - Enables back-to-back transactions without bubbles

3. **Flow Queue** (`flow=true`):
   - Combinational path from dequeue ready to enqueue ready
   - Allows data to "flow through" when queue is not full
   - Better throughput in some pipelined scenarios

---

## Internal Architecture

### Memory and State Management

A Queue internally uses:

1. **Memory Storage**: Either `Mem` (combinational read) or `SyncReadMem` (registered read)
2. **Read/Write Pointers**: Track next enqueue and dequeue positions
3. **Occupancy Counter**: Tracks number of valid entries using `Counter`

The `Counter` class from [src/main/scala/chisel3/util/Counter.scala:30-100]() provides the counting logic:
- `value`: Current counter value
- `inc()`: Increments counter and returns wrap signal
- Configurable range and step size

```mermaid
graph TB
    subgraph "Queue Internal State"
        ENQ_PTR["enq_ptr<br/>(Counter)"]
        DEQ_PTR["deq_ptr<br/>(Counter)"]
        MAYBE_FULL["maybe_full<br/>(Reg[Bool])"]
    end
    
    subgraph "Memory Array"
        MEM["ram<br/>(Mem[T] or SyncReadMem[T])<br/>Depth = entries"]
    end
    
    subgraph "Control Logic"
        ENQLOGIC["Enqueue Logic<br/>when(io.enq.fire) {<br/>  ram(enq_ptr) := io.enq.bits<br/>  enq_ptr.inc()<br/>}"]
        DEQLOGIC["Dequeue Logic<br/>when(io.deq.fire) {<br/>  deq_ptr.inc()<br/>}"]
        EMPTY["empty := !maybe_full &&<br/>  (enq_ptr === deq_ptr)"]
        FULL["full := maybe_full &&<br/>  (enq_ptr === deq_ptr)"]
    end
    
    ENQ_PTR --> ENQLOGIC
    DEQ_PTR --> DEQLOGIC
    ENQLOGIC --> MEM
    MEM --> DEQLOGIC
    MAYBE_FULL --> EMPTY
    MAYBE_FULL --> FULL
    ENQLOGIC --> MAYBE_FULL
    DEQLOGIC --> MAYBE_FULL
```

**Diagram: Queue Internal Architecture**

### Pointer Arithmetic

The enqueue and dequeue pointers wrap around using modulo arithmetic (implemented by `Counter` wrapping):
- When `enq_ptr === (entries-1)` and enqueue fires, wrap to 0
- When `deq_ptr === (entries-1)` and dequeue fires, wrap to 0
- Full condition: pointers equal and `maybe_full` flag set
- Empty condition: pointers equal and `maybe_full` flag clear

Sources: [src/main/scala/chisel3/util/Counter.scala:30-142]()

---

## Flow Control Behavior

### Ready-Valid Handshaking

The Queue enforces standard `DecoupledIO` handshaking rules:

**Enqueue Side:**
- `io.enq.ready` asserted when queue is not full
- Data written to memory when `io.enq.fire` (i.e., `io.enq.valid && io.enq.ready`)

**Dequeue Side:**
- `io.deq.valid` asserted when queue is not empty
- Data read from memory when `io.deq.fire` (i.e., `io.deq.valid && io.deq.ready`)

### Pipe vs Flow Behavior

**Standard Queue** (no pipe, no flow):
```
Cycle:  0    1    2    3    4
Enq:    A    B    -    C    D
Deq:    -    -    A    B    C
        └────┴────latency when empty
```

**Pipe Queue** (`pipe=true`):
```
Cycle:  0    1    2    3    4
Enq:    A    B    -    C    D
Deq:    A    B    -    C    D
        └─ 0-cycle latency when empty
```

**Flow Queue** (`flow=true`):
```
Allows dequeue.ready to propagate to enqueue.ready
combinationally, enabling higher throughput in
pipelined scenarios
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82]()

---

## Usage Examples

### Basic FIFO Buffer

```scala
// Create 8-entry FIFO for 32-bit data
val fifo = Module(new Queue(UInt(32.W), entries = 8))

// Connect producer
producer.io.output <> fifo.io.enq

// Connect consumer  
fifo.io.deq <> consumer.io.input

// Monitor occupancy
val currentCount = fifo.io.count
```

### Rate Matching

Queues absorb temporary mismatches between producer and consumer rates:

```scala
// Fast producer, slow consumer
// Queue absorbs bursts
val rateBuffer = Module(new Queue(dataType, entries = 16))

// Producer may have valid data every cycle
fastProducer.io.out <> rateBuffer.io.enq

// Consumer only accepts data every 4 cycles
slowConsumer.io.in <> rateBuffer.io.deq
```

### Pipeline Stage Insertion

Using pipe queues to break critical paths:

```scala
// Insert pipeline stage with 0-cycle latency when empty
val pipeStage = Module(new Queue(dataType, 
  entries = 1, 
  pipe = true))

stage1.io.out <> pipeStage.io.enq
pipeStage.io.deq <> stage2.io.in
```

---

## Integration with Other Components

### Queue with Arbiters

Queues are commonly used after arbiters to buffer arbitrated streams:

```mermaid
graph LR
    subgraph Producers["Multiple Producers"]
        P1["Producer 0<br/>DecoupledIO"]
        P2["Producer 1<br/>DecoupledIO"]
        P3["Producer 2<br/>DecoupledIO"]
    end
    
    ARB["Arbiter<br/>(RRArbiter or<br/>fixed priority)"]
    
    Q["Queue<br/>(buffering)"]
    
    CONS["Consumer<br/>Flipped<br/>DecoupledIO"]
    
    P1 --> ARB
    P2 --> ARB
    P3 --> ARB
    ARB -->|"io.out"| Q
    Q -->|"io.deq"| CONS
```

**Diagram: Queue with Arbiter Pattern**

```scala
// Arbiter selects from multiple inputs
val arb = Module(new RRArbiter(UInt(8.W), n = 3))
arb.io.in <> producers // Vec of DecoupledIO

// Queue buffers arbitrated output
val outQueue = Module(new Queue(UInt(8.W), entries = 4))
outQueue.io.enq <> arb.io.out
consumer.io.in <> outQueue.io.deq
```

The arbiter ([src/main/scala/chisel3/util/Arbiter.scala:149-171]()) selects among multiple `DecoupledIO` inputs using `ArbiterCtrl` grant logic, producing a single `DecoupledIO` output that feeds the Queue's enqueue interface.

Sources: [src/main/scala/chisel3/util/Arbiter.scala:1-172](), [src/main/scala/chisel3/util/Decoupled.scala:1-82]()

### Chaining Queues

Multiple queues can be chained for deeper buffering:

```scala
val queue1 = Module(new Queue(dataType, entries = 4))
val queue2 = Module(new Queue(dataType, entries = 4))

// 8 entries total
producer.io.out <> queue1.io.enq
queue1.io.deq <> queue2.io.enq
queue2.io.deq <> consumer.io.in
```

---

## Occupancy Monitoring

The `count` output provides current occupancy:

```scala
val myQueue = Module(new Queue(UInt(8.W), entries = 16))

// Monitor fill level
val currentOccupancy = myQueue.io.count

// Generate flow control signals
val almostFull = currentOccupancy >= 14.U
val almostEmpty = currentOccupancy <= 2.U

// Use for system-level backpressure
when(almostFull) {
  // Throttle producers
}
```

---

## Advanced Topics

### Memory Type Selection

**Mem vs SyncReadMem:**

- `Mem`: Combinational read (0-cycle latency)
  - Used by default in standard Queue
  - Read data available same cycle as address
  - May impact timing closure

- `SyncReadMem`: Registered read (1-cycle latency)
  - Used when `useSyncReadMem = true`
  - Read data available next cycle after address
  - Better for timing, higher area efficiency
  - Commonly maps to SRAM blocks in ASICs

For more on memory types, see [Memories](#3.6).

### Flush Capability

When `hasFlush = true`, the Queue includes a `flush` input that immediately clears all entries:

```scala
val flushableQueue = Module(new Queue(
  dataType, 
  entries = 8,
  hasFlush = true
))

// Clear queue on error condition
flushableQueue.io.flush := errorDetected
```

Flush resets both read and write pointers and clears the `maybe_full` flag, making the queue appear empty on the next cycle.

---

## Common Patterns and Best Practices

### Sizing Queue Depth

Queue depth should be chosen based on:

1. **Burst size**: Worst-case number of back-to-back transactions
2. **Latency**: Round-trip time for backpressure to take effect
3. **Performance**: Deeper queues hide more latency but use more area

**Example calculation:**
```
Required depth ≥ (producer_rate × backpressure_latency) + burst_size
```

### DecoupledIO Composition

Queues can be composed with `DecoupledIO.map()` for data transformations:

```scala
// Transform data while buffering
val transformedQueue = Module(new Queue(OutputType, entries = 4))
producer.io.out
  .map(input => computeFunction(input))  // DecoupledIO.map
  .connect(transformedQueue.io.enq)
```

The `map` method ([src/main/scala/chisel3/util/Decoupled.scala:26-33]()) applies a function to the `bits` field while preserving ready-valid handshaking.

### Resource-Efficient Small Queues

For single-entry queues (`entries = 1`), consider whether a simple register with valid flag might suffice:

```scala
// Queue with entries=1
val singleQueue = Module(new Queue(dataType, entries = 1))

// Alternative: Manual register
val validReg = RegInit(false.B)
val dataReg = Reg(dataType)

io.enq.ready := !validReg
when(io.enq.fire) {
  dataReg := io.enq.bits
  validReg := true.B
}

io.deq.valid := validReg
io.deq.bits := dataReg
when(io.deq.fire) {
  validReg := false.B
}
```

Sources: [src/main/scala/chisel3/util/Decoupled.scala:19-82]()

---

## Summary

The `Queue` module provides FIFO buffering with `DecoupledIO` interfaces, essential for:
- Rate matching between components
- Elastic pipeline buffering  
- Timing closure through register insertion
- Decoupling producer and consumer logic

**Key Configuration Options:**
- `entries`: Queue depth
- `pipe`: Combinational bypass when empty
- `flow`: Combinational ready propagation
- `useSyncReadMem`: Memory type selection

**Integration Points:**
- Uses `DecoupledIO` interface ([Decoupled Interfaces](#4.1))
- Works with `Arbiter` components ([Arbiters](#4.2))
- Internally uses `Counter` for pointer management ([Counters and Utilities](#4.4))

Sources: [src/main/scala/chisel3/util/Decoupled.scala:1-82](), [src/main/scala/chisel3/util/Counter.scala:1-143](), [src/main/scala/chisel3/util/Arbiter.scala:1-172]()

---

# Page: Counters and Utilities

# Counters and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/util/Counter.scala](src/main/scala/chisel3/util/Counter.scala)

</details>



## Purpose and Scope

This page documents utility functions and generators in the `chisel3.util` package that provide common hardware operations. These include counters for state machines and iteration, mathematical functions for width calculations, multiplexing utilities for complex selection logic, and bit manipulation functions.

For higher-level communication interfaces using these utilities, see [Decoupled Interfaces](#4.1). For complex generators like Queues and Arbiters, see [Queues and FIFOs](#4.3) and [Arbiters](#4.2).

---

## Counter

The `Counter` class provides inline hardware counter generation without creating separate module instances. Counters are fundamental building blocks for state machines, loop iteration, and periodic events in hardware designs.

### Counter Architecture

```mermaid
graph TB
    Counter["Counter class<br/>(chisel3.util.Counter)"]
    Range["range: Range<br/>(Scala Range object)"]
    RegValue["value: UInt<br/>(current count register)"]
    IncMethod["inc(): Bool<br/>(increment and return wrap)"]
    ResetMethod["reset(): Unit<br/>(reset to initial)"]
    
    ApplyN["Counter.apply(n: Int)"]
    ApplyCond["Counter.apply(cond: Bool, n: Int)"]
    ApplyRange["Counter.apply(r: Range, enable, reset)"]
    
    Counter --> Range
    Counter --> RegValue
    Counter --> IncMethod
    Counter --> ResetMethod
    
    ApplyN --> Counter
    ApplyCond --> Counter
    ApplyRange --> Counter
    
    IncMethod --> |"returns"| WrapBool["wrap: Bool<br/>(at max value)"]
    RegValue --> |"updates next cycle"| NextValue["value + step"]
```

**Diagram: Counter class structure mapping code entities to hardware behavior**

Sources: [src/main/scala/chisel3/util/Counter.scala:1-143]()

### Counter Class Structure

The `Counter` class ([src/main/scala/chisel3/util/Counter.scala:30]()) is constructed from a Scala `Range` object, enabling flexible count sequences:

| Constructor | Description | Range | Example |
|------------|-------------|-------|---------|
| `new Counter(n: Int)` | Count from 0 to n-1 | `0 until n` | `Counter(8)` counts 0→7 |
| `new Counter(r: Range)` | Count through arbitrary range | Custom | `Counter(0 until 10 by 2)` counts 0,2,4,6,8 |

The internal structure consists of:

- **`value: UInt`** ([src/main/scala/chisel3/util/Counter.scala:61]()): Register holding the current count (or `WireInit` for single-element ranges)
- **`range: Range`** ([src/main/scala/chisel3/util/Counter.scala:64]()): The underlying Scala range defining the count sequence  
- **`n: Int`** ([src/main/scala/chisel3/util/Counter.scala:42]()): Number of counts before reset (only valid for 0-based, step-1 ranges)

The counter width is automatically calculated at [src/main/scala/chisel3/util/Counter.scala:35]():
```
width = max(log2Up(r.last + 1), log2Up(r.head + 1))
```

Sources: [src/main/scala/chisel3/util/Counter.scala:30-65]()

### Counter Operations

```mermaid
graph TB
    subgraph "inc() Method Logic"
        Start["inc() called"]
        CheckLen{"range.length > 1?"}
        ReturnTrue["return true.B<br/>(single element)"]
        
        CheckWrap["wrap = (value === r.last)"]
        CheckStep{"r.step > 0?"}
        AddStep["value := value + delta"]
        SubStep["value := value - delta"]
        
        CheckOpt{"r.head == 0 &&<br/>isPow2(r.last + delta)?"}
        SkipWrap["Skip explicit wrap<br/>(natural overflow)"]
        ExplicitWrap["when(wrap) { value := r.head }"]
        
        ReturnWrap["return wrap"]
    end
    
    Start --> CheckLen
    CheckLen --> |"false"| ReturnTrue
    CheckLen --> |"true"| CheckWrap
    CheckWrap --> CheckStep
    CheckStep --> |"true"| AddStep
    CheckStep --> |"false"| SubStep
    AddStep --> CheckOpt
    SubStep --> CheckOpt
    CheckOpt --> |"true"| SkipWrap
    CheckOpt --> |"false"| ExplicitWrap
    SkipWrap --> ReturnWrap
    ExplicitWrap --> ReturnWrap
```

**Diagram: Counter increment logic flow with power-of-two optimization**

Sources: [src/main/scala/chisel3/util/Counter.scala:71-94]()

#### `inc(): Bool`

The `inc()` method ([src/main/scala/chisel3/util/Counter.scala:71]()) increments the counter and returns a wrap signal:

1. **Wrap Detection**: Compares `value === r.last.U` to detect when maximum is reached ([src/main/scala/chisel3/util/Counter.scala:73]())
2. **Increment/Decrement**: Adds or subtracts `delta` based on `r.step` sign ([src/main/scala/chisel3/util/Counter.scala:75-81]())
3. **Wrap Logic Optimization**: Resets `value := r.head.U` when wrapping, but optimizes this away when the counter naturally overflows (zero-start, power-of-two end) ([src/main/scala/chisel3/util/Counter.scala:86-88]())

The optimization at [src/main/scala/chisel3/util/Counter.scala:86]() avoids unnecessary multiplexers for common cases. For example, a counter from 0 to 15 naturally wraps to 0 at 16 due to 4-bit overflow, so no explicit wrap mux is needed.

Sources: [src/main/scala/chisel3/util/Counter.scala:71-94]()

#### `reset(): Unit`

The `reset()` method ([src/main/scala/chisel3/util/Counter.scala:97]()) forces the counter back to its initial value (`r.head`). This is useful for synchronous reset conditions independent of the global reset signal.

Sources: [src/main/scala/chisel3/util/Counter.scala:97-99]()

### Counter Factory Methods

```mermaid
graph TB
    subgraph "Counter Object Factory Methods"
        V1["Counter.apply(n: Int)<br/>returns Counter"]
        V2["Counter.apply(cond: Bool, n: Int)<br/>returns (UInt, Bool)"]
        V3["Counter.apply(r: Range, enable: Bool, reset: Bool)<br/>returns (UInt, Bool)"]
    end
    
    subgraph "V2 Implementation"
        V2Create["c = new Counter(n)"]
        V2Wrap["wrap = WireInit(false.B)"]
        V2When["when(cond) { wrap := c.inc() }"]
        V2Return["return (c.value, wrap)"]
    end
    
    subgraph "V3 Implementation"
        V3Create["c = new Counter(r)"]
        V3Wrap["wrap = WireInit(false.B)"]
        V3Reset["when(reset) { c.reset() }"]
        V3Enable[".elsewhen(enable) { wrap := c.inc() }"]
        V3Return["return (c.value, wrap)"]
    end
    
    V1 --> |"manual control"| ManualUse["User calls inc() manually"]
    V2 --> V2Create
    V2Create --> V2Wrap
    V2Wrap --> V2When
    V2When --> V2Return
    
    V3 --> V3Create
    V3Create --> V3Wrap
    V3Wrap --> V3Reset
    V3Reset --> V3Enable
    V3Enable --> V3Return
```

**Diagram: Counter factory method implementations and control flow**

Sources: [src/main/scala/chisel3/util/Counter.scala:102-142]()

The `Counter` companion object provides three factory methods:

#### `Counter.apply(n: Int): Counter`

Returns a raw `Counter` object ([src/main/scala/chisel3/util/Counter.scala:106]()). The user must manually call `inc()` and handle the wrap signal. This provides maximum flexibility for custom control logic.

**Usage:**
```scala
val c = Counter(8)
when(someCondition) {
  val willWrap = c.inc()
  when(willWrap) {
    // Handle wrap event
  }
}
```

#### `Counter.apply(cond: Bool, n: Int): (UInt, Bool)`

Returns `(value, wrap)` tuple with automatic increment gating ([src/main/scala/chisel3/util/Counter.scala:115]()). The counter increments only when `cond` is true. The `wrap` signal indicates both that the counter reached maximum AND `cond` is true this cycle.

Implementation at [src/main/scala/chisel3/util/Counter.scala:116-119]():
```scala
val c = new Counter(n)
val wrap = WireInit(false.B)
when(cond) { wrap := c.inc() }
(c.value, wrap)
```

**Usage example from documentation** ([src/main/scala/chisel3/util/Counter.scala:16-20]()):
```scala
val countOn = true.B
val (counterValue, counterWrap) = Counter(countOn, 4)
when (counterValue === 3.U) {
  // Execute on count 3
}
```

#### `Counter.apply(r: Range, enable: Bool = true.B, reset: Bool = false.B): (UInt, Bool)`

The most flexible variant ([src/main/scala/chisel3/util/Counter.scala:130]()), supporting:
- Arbitrary Scala ranges (custom start, end, step)
- `enable` signal for gated incrementing  
- `reset` signal for synchronous reset (higher priority than `enable`)

Implementation at [src/main/scala/chisel3/util/Counter.scala:131-140]():
```scala
val c = new Counter(r)
val wrap = WireInit(false.B)

when(reset) {
  c.reset()
}.elsewhen(enable) {
  wrap := c.inc()
}

(c.value, wrap)
```

**Usage example from documentation** ([src/main/scala/chisel3/util/Counter.scala:23-27]()):
```scala
val (counterValue, counterWrap) = Counter(0 until 10 by 2)
// Counts: 0, 2, 4, 6, 8, then wraps to 0
```

Sources: [src/main/scala/chisel3/util/Counter.scala:102-142]()

---

## Mathematical Utilities

The `chisel3.util` package provides mathematical helper functions commonly needed in hardware design:

### Width Calculation Functions

| Function | Description | Usage |
|----------|-------------|-------|
| `log2Ceil(x: Int)` | Ceiling of log₂(x) | Minimum bits to represent x distinct values |
| `log2Floor(x: Int)` | Floor of log₂(x) | Position of most significant bit |
| `log2Up(x: Int)` | Alias for `log2Ceil` | Common in width calculations |
| `isPow2(x: Int)` | Check if power of two | Optimization decisions (used in Counter) |

These functions are used throughout Chisel for determining signal widths. For example, Counter uses `log2Up` for width calculation ([src/main/scala/chisel3/util/Counter.scala:35]()), and `isPow2` for wrap optimization ([src/main/scala/chisel3/util/Counter.scala:86]()).

**Common patterns:**
- Index width for N-element Vec: `log2Ceil(N).W`
- Address width for memory: `log2Ceil(depth).W`
- Counter width: `max(log2Up(r.last + 1), log2Up(r.head + 1))`

Sources: [src/main/scala/chisel3/util/Counter.scala:35](), [src/main/scala/chisel3/util/Counter.scala:86]()

---

## Multiplexer Utilities

Chisel provides specialized multiplexer constructs beyond the basic `Mux`:

```mermaid
graph TB
    subgraph "Mux Hierarchy"
        BasicMux["Mux(sel, a, b)<br/>binary 2:1 mux"]
        Mux1H["Mux1H(Seq(sel -> data))<br/>one-hot selection"]
        PriorityMux["PriorityMux(Seq(sel -> data))<br/>priority selection"]
    end
    
    subgraph "Mux1H Behavior"
        OneHot["sel must be one-hot"]
        BitwiseOr["Result = bitwise OR of selected inputs"]
    end
    
    subgraph "PriorityMux Behavior"
        FirstHigh["Selects first sel that is high"]
        PriorityEncode["Equivalent to cascaded when/elsewhen"]
    end
    
    BasicMux -.-> |"specialized for<br/>one-hot control"| Mux1H
    BasicMux -.-> |"specialized for<br/>priority control"| PriorityMux
    
    Mux1H --> OneHot
    Mux1H --> BitwiseOr
    
    PriorityMux --> FirstHigh
    PriorityMux --> PriorityEncode
```

**Diagram: Multiplexer utility variants and their selection semantics**

### Mux1H (One-Hot Mux)

`Mux1H` performs multiplexing based on one-hot selection signals. This is more efficient than binary-encoded selection when the control signals naturally arrive in one-hot form (e.g., from an arbiter or decoder).

**Signature:**
```scala
Mux1H(sel: Seq[(Bool, T)]): T
Mux1H(sel: Iterable[(Bool, T)]): T
```

**Behavior:**
- When one selection bit is high, the corresponding input is selected
- If multiple bits are high, the result is the bitwise OR of selected inputs
- More efficient than binary mux when selection is already one-hot

**Usage:**
```scala
val result = Mux1H(Seq(
  sel0 -> dataIn0,
  sel1 -> dataIn1,
  sel2 -> dataIn2
))
```

### PriorityMux

`PriorityMux` selects the first input whose corresponding selection bit is high, implementing priority encoding.

**Signature:**
```scala
PriorityMux(sel: Seq[(Bool, T)]): T
PriorityMux(sel: Iterable[(Bool, T)]): T
```

**Behavior:**
- Selects the first (highest priority) input where sel is true
- Equivalent to cascaded when/elsewhen but generates more efficient hardware
- Earlier entries in the sequence have higher priority

**Usage:**
```scala
val result = PriorityMux(Seq(
  highPrioritySel -> dataIn0,  // Checked first
  mediumPrioritySel -> dataIn1,
  lowPrioritySel -> dataIn2     // Checked last
))
```

---

## Bit Manipulation Utilities

### PopCount

`PopCount` counts the number of set bits in a `Bits` value, implemented using efficient tree-reduction rather than iterative addition.

**Signature:**
```scala
PopCount(in: Bits): UInt
```

**Usage:**
```scala
val numOnes = PopCount(myBits)
val numZeros = PopCount(~myBits)
```

**Applications:**
- Counting active requests in arbiters
- Calculating Hamming weight for error detection
- Priority encoder input validation

### LFSR (Linear Feedback Shift Register)

The `LFSR` object generates pseudo-random sequences for testing and simulation using minimal hardware resources (a shift register and XOR gates).

**Signature:**
```scala
LFSR(width: Int, increment: Bool = true.B): UInt
```

**Behavior:**
- Generates deterministic pseudo-random sequence
- Sequence repeats after (2^n - 1) cycles for an n-bit LFSR
- Increment occurs when `increment` signal is high

**Usage:**
```scala
val random16 = LFSR(16)                    // Free-running
val gatedRandom = LFSR(16, increment = enable)  // Gated
```

**Applications:**
- Random stimulus generation for testing DecoupledIO interfaces
- Pseudo-random delay insertion
- Lightweight random number generation for simulation

### BitPat

`BitPat` enables pattern matching on hardware bit vectors with don't-care positions, useful for instruction decoders and control logic.

**Signature:**
```scala
BitPat(value: String): BitPat
BitPat(value: UInt, mask: UInt): BitPat
```

**Behavior:**
- Supports `?` for don't-care bits in string representation
- Matches when all non-don't-care bits equal the pattern
- More concise than manual masking and comparison

**Usage:**
```scala
val pattern = BitPat("b1010_????_1111")
when(instruction === pattern) {
  // Matches any value with bits [11:8] = 1010 and bits [3:0] = 1111
  // Bits [7:4] are don't-care
}
```

---

## Utility Integration Architecture

```mermaid
graph TB
    subgraph "Counter Utilities"
        Counter["Counter"]
        CounterApply["Counter.apply variants"]
    end
    
    subgraph "Math Functions"
        Log2["log2Ceil/Floor/Up<br/>(width calculation)"]
        IsPow2["isPow2<br/>(optimization checks)"]
    end
    
    subgraph "Mux Functions"
        Mux1H["Mux1H<br/>(one-hot select)"]
        PriorityMux["PriorityMux<br/>(priority select)"]
    end
    
    subgraph "Bit Manipulation"
        PopCount["PopCount<br/>(count set bits)"]
        LFSR["LFSR<br/>(random generation)"]
        BitPat["BitPat<br/>(pattern matching)"]
    end
    
    subgraph "Used By Higher-Level Components"
        Queue["Queue<br/>(page 4.3)"]
        Arbiter["Arbiter<br/>(page 4.2)"]
        DecoupledIO["DecoupledIO<br/>(page 4.1)"]
    end
    
    Counter --> |"width calculation"| Log2
    Counter --> |"wrap optimization"| IsPow2
    
    Counter --> Queue
    Mux1H --> Arbiter
    PriorityMux --> Arbiter
    PopCount --> Arbiter
    LFSR --> DecoupledIO
```

**Diagram: Integration of utility functions with higher-level standard library components**

Sources: [src/main/scala/chisel3/util/Counter.scala:35](), [src/main/scala/chisel3/util/Counter.scala:86]()

---

## Design Patterns

### Counter as State Machine Controller

Counters frequently serve as state machine controllers:

```scala
val state = Counter(4)  // 4-state FSM
switch(state.value) {
  is(0.U) { /* state 0 logic */ }
  is(1.U) { /* state 1 logic */ }
  is(2.U) { /* state 2 logic */ }
  is(3.U) { 
    /* state 3 logic */
    when(transitionCondition) {
      state.inc()  // Advance to next state
    }
  }
}
```

### Timeout Detection

Counters implement timeout logic with automatic wrap detection:

```scala
val (timerValue, timeout) = Counter(enable = io.busy, n = 1000)
when(timeout) {
  // Timeout occurred after 1000 cycles of busy
  io.timeoutError := true.B
}

when(io.done) {
  timerValue := 0.U  // Manual reset on completion
}
```

### Multi-Cycle Operation Tracking

Track multi-cycle operation progress:

```scala
val (cycleCount, complete) = Counter(
  enable = io.operationActive,
  n = operationLatency
)

io.percentComplete := (cycleCount * 100.U) / operationLatency.U
io.done := complete
```

### Width Calculation for Aggregates

Mathematical utilities determine aggregate sizes:

```scala
val numElements = 17
val indexWidth = log2Ceil(numElements)  // = 5 bits (can address 0-16)
val addressBus = UInt(indexWidth.W)

// For memories
val memDepth = 256
val addrWidth = log2Ceil(memDepth)  // = 8 bits
```

### One-Hot Selection from Arbiter

Use `Mux1H` with arbiter grants (which are one-hot):

```scala
val arbiter = Module(new Arbiter(UInt(32.W), n = 4))
val selectedData = Mux1H(arbiter.io.chosen, dataInputs)
```

---

## Integration with Standard Library

These utilities integrate with higher-level standard library components:

| Component | Uses | Purpose |
|-----------|------|---------|
| **Queue** (see [4.3](#4.3)) | Counter | Read/write pointer management |
| **Arbiter** (see [4.2](#4.2)) | Mux1H, PriorityMux | Grant signal multiplexing |
| **Arbiter** (see [4.2](#4.2)) | PopCount | Request counting |
| **Vec** (see [3.2](#3.2)) | log2Ceil | Index width calculation |
| **DecoupledIO** (see [4.1](#4.1)) | LFSR | Random stimulus for testing |
| Decoder modules | BitPat | Instruction pattern matching |

Sources: [src/main/scala/chisel3/util/Counter.scala:1-143]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page documents advanced Chisel features for complex hardware designs, including debug observability, cross-module wiring, non-hardware metadata, hierarchical design patterns, and conditional hardware inclusion.

For core language features including basic data types, modules, and connections, see [Core Language Reference](#3). For standard library components like DecoupledIO, see [Standard Library](#4).

## Probes and Debug

The probe system provides non-invasive observation and forcing of internal signals without affecting the design's logical structure. Probes enable debugging and verification flows while maintaining design modularity.

### Probe Types

**Probe Type System**

```mermaid
graph TB
    subgraph "Probe Type Hierarchy"
        Data["Data[T]"]
        Probe["Probe[T]<br/>(read-only)"]
        RWProbe["RWProbe[T]<br/>(read-write)"]
        
        Data -->|"probe(_)"| Probe
        Data -->|"rwprobe(_)"| RWProbe
    end
    
    subgraph "Probe Operations"
        Probe -->|"read(_)"| ReadValue["Read Value"]
        RWProbe -->|"read(_)"| ReadValue
        RWProbe -->|"define(_, _)"| ForceValue["Force Value"]
    end
```

Chisel provides two probe types:
- `Probe[T]`: Read-only probe for observation
- `RWProbe[T]`: Read-write probe for observation and forcing

Each probe is optionally associated with a `Layer`, which controls when the probe logic is included in the design. The probe type modifier is stored in `Data._probeInfoVar` and accessed via the `probeInfo` option.

Sources: [core/src/main/scala/chisel3/Data.scala:374-376]()

### Probe Creation and Usage

**Creating Probes**

Probes wrap existing `Data` to provide a reference without modifying the original signal's connectivity:

```mermaid
graph LR
    InternalWire["Wire(UInt)"] -->|"probe(_)"| ReadProbe["Probe[UInt]"]
    InternalReg["Reg(UInt)"] -->|"rwprobe(_)"| WriteProbe["RWProbe[UInt]"]
    
    ReadProbe -->|"read(_)"| Observer["Debug Logic"]
    WriteProbe -->|"define(_, value)"| Forcer["Force Value"]
```

Probes enable cross-module observation without adding ports to module boundaries. The probe connections are established using `ProbeDefine` and `ProbeRead` operations in the internal IR.

**Probe Information Storage**

The probe modifier information is maintained in the `Data.ProbeInfo` case class, which contains:
- `writable`: Boolean indicating if the probe is read-write
- `color`: Optional `Layer` association for conditional inclusion

Sources: [core/src/main/scala/chisel3/Data.scala:374-481]()

### Probe Connection Semantics

**Connection Types for Probes**

```mermaid
graph TB
    subgraph "Probe Connection Cases"
        Case1["probe := probe<br/>ProbeDefine"]
        Case2["probe := data<br/>ProbeDefine + ProbeExpr"]
        Case3["data := probe<br/>Connect + ProbeRead"]
        Case4["rwprobe := data<br/>ProbeDefine + RWProbeExpr"]
    end
```

Probe connections are handled specially in the connection operators:
- Two probes connect via `ProbeDefine` 
- Probe to non-probe requires `ProbeExpr` or `RWProbeExpr` wrapping
- Non-probe to probe requires `ProbeRead` to extract the value
- Probes cannot participate in bi-directional connections (`<>`)

The connection logic distinguishes probes from regular `Data` using `DataMirror.hasProbeTypeModifier()`.

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:123-131](), [core/src/main/scala/chisel3/RawModule.scala:196-225]()

## Cross-Module References

Cross-module references enable signal connections across module boundaries without explicit port declarations, primarily through the `BoringUtils` API and secret port mechanism.

### BoringUtils

**Cross-Module Connection Pattern**

```mermaid
graph TB
    subgraph "Module Hierarchy"
        ParentMod["Parent Module"]
        ChildA["Child Module A"]
        ChildB["Child Module B"]
        
        ParentMod --> ChildA
        ParentMod --> ChildB
        
        SignalA["signal in A"] -.->|"BoringUtils.bore"| SignalB["signal in B"]
    end
```

`BoringUtils` provides these key functions:
- `bore`: Create a connection from a source signal to a sink across module boundaries
- `tap`: Read a signal from elsewhere in the hierarchy
- `drive`: Write to a signal from elsewhere in the hierarchy

These operations generate `SecretPortBinding` connections that bypass normal port visibility rules.

Sources: [core/src/main/scala/chisel3/internal/Binding.scala:79]()

### Secret Port Mechanism

**Secret Port Connection Flow**

```mermaid
graph LR
    Source["Source Data"] -->|"secretConnection"| SecretPort["SecretPortBinding"]
    SecretPort -->|"Connect/ProbeDefine"| Sink["Sink Data"]
    
    SecretPort -.->|"skips visibility"| ModuleBoundary["Module Boundary"]
```

The secret port mechanism enables cross-module wiring by:
1. Creating `SecretPortBinding` on the drilled signals
2. Bypassing normal visibility checks in connection validation
3. Generating appropriate connection commands (`Connect`, `ProbeDefine`, `PropAssign`)

The connection logic is handled in `RawModule.secretConnection()`, which determines the correct command type based on whether the signals are probes, properties, or regular data.

**Visibility Override**

Secret ports are specifically excluded from visibility checks:
```
case Some(pb: SecretPortBinding) => true // Ignore secret to not require visibility
```

This allows connections that would normally be rejected by the visibility system.

Sources: [core/src/main/scala/chisel3/RawModule.scala:196-225](), [core/src/main/scala/chisel3/Data.scala:698-699]()

### DataMirror Reflection API

The `DataMirror` object provides reflection capabilities for querying and manipulating hardware structures, which is used internally by BoringUtils:

**DataMirror Capabilities**

```mermaid
graph TB
    DataMirror["DataMirror API"]
    
    DataMirror --> QueryDir["specifiedDirectionOf()"]
    DataMirror --> QueryType["hasProbeTypeModifier()"]
    DataMirror --> Traverse["collectMembers()"]
    DataMirror --> CheckAlign["checkAlignmentTypeEquivalence()"]
```

Key functions include:
- Querying direction and type information
- Traversing aggregate structures
- Checking type compatibility for connections

Sources: [core/src/main/scala/chisel3/Data.scala:15-16](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:14]()

## Properties and Object Model

Properties provide a mechanism for embedding non-hardware metadata and configuration information in Chisel designs.

### Property Types

**Property Type System**

```mermaid
classDiagram
    class Property["Property[T]"] {
        <<abstract>>
        +getPropertyType: PropertyType
    }
    
    class Class {
        +ports: Seq[Property]
        +commands: Seq[Command]
    }
    
    class DynamicObject {
        +getReference: Property[ClassType]
        +setSourceClassRef(): Unit
    }
    
    class StaticObject {
        +getInstanceModule: BaseModule
        +getReference: Property[ClassType]
    }
    
    Property <|-- ClassProperty["Property[ClassType]"]
    Class --> ClassProperty
    DynamicObject --> ClassProperty
    StaticObject --> ClassProperty
```

Properties differ from regular `Data` in several ways:
- Not synthesized to hardware signals
- Used for parameterization, metadata, and configuration
- Have their own type system (`PropertyType`)
- Can only be ports of `Class` modules, not regular `Module`s

Sources: [core/src/main/scala/chisel3/Data.scala:14](), [core/src/main/scala/chisel3/properties mentioned in multiple files]()

### Class and Object Model

**Class Definition and Instantiation**

```mermaid
graph TB
    ClassDef["Class Definition"]
    DefObject1["DefObject (DynamicObject)"]
    DefObject2["DefObject (DynamicObject)"]
    
    ClassDef -->|"instantiate"| DefObject1
    ClassDef -->|"instantiate"| DefObject2
    
    DefObject1 -->|"getReference"| PropRef1["Property[ClassType]"]
    DefObject2 -->|"getReference"| PropRef2["Property[ClassType]"]
```

The class/object model includes:
- `Class`: A module containing only `Property` ports and operations
- `DynamicObject`: Runtime-instantiated objects of a class
- `StaticObject`: Compile-time references to class instances
- `DefObject`: FIRRTL command for object instantiation

**Object Lifecycle**

Objects go through specific naming and reference setup:
1. `DynamicObject` created and added to module's `_ids`
2. During naming phase, `forceName()` is called on the object
3. Object's `Property[ClassType]` reference is updated with the object's ref
4. Source class reference is updated to point to the instantiated object

Sources: [core/src/main/scala/chisel3/RawModule.scala:121-134]()

### Property Connections

**Property Assignment**

```mermaid
graph LR
    PropSource["Property[T] source"] -->|"PropAssign"| PropSink["Property[T] sink"]
    
    OpaqueRec["Opaque Record<br/>(Property wrapper)"] -->|"extract Property"| PropSource
```

Properties use `PropAssign` commands instead of regular `Connect`:
- Property-to-property connections use `PropAssign` IR command
- Properties can be wrapped in opaque `Record` types
- Connection semantics ensure both sides have matching `PropertyType`

The connection logic distinguishes properties using `getPropertyType` and handles them specially in both `MonoConnect` and secret connections.

Sources: [core/src/main/scala/chisel3/internal/MonoConnect.scala:156-157](), [core/src/main/scala/chisel3/RawModule.scala:211]()

## Hierarchical Design

Hierarchical design in Chisel enables creation of reusable hardware modules with the `Definition`/`Instance` pattern and `@instantiable`/`@public` annotations.

### Definition and Instance Pattern

**Definition/Instance Hierarchy**

```mermaid
graph TB
    subgraph "Definition Pattern"
        Proto["Proto[MyModule]<br/>(original)"]
        Def["Definition[MyModule]"]
        
        Proto --> Def
        
        Def -->|"Instance.apply"| Inst1["Instance[MyModule]<br/>(Clone)"]
        Def -->|"Instance.apply"| Inst2["Instance[MyModule]<br/>(Clone)"]
        Def -->|"Instance.apply"| Inst3["Instance[MyModule]<br/>(Clone)"]
    end
    
    subgraph "Instance Content"
        Inst1 --> ModClone1["ModuleClone[MyModule]"]
        ModClone1 --> Ports1["Cloned Ports"]
    end
```

The hierarchical design system uses:
- `Proto[T]`: Wrapper around the original module instance
- `Definition[T]`: Reusable template created from a proto
- `Instance[T]`: Instantiation of a definition, containing a clone
- `Underlying[T]`: Union type that can be either `Proto` or `Clone`

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:22-74]()

### Instantiable and Public Annotations

**Access Control in Hierarchical Design**

```mermaid
graph LR
    InstClass["@instantiable<br/>class MyModule"] -->|"generates"| DefAPI["Definition[MyModule]"]
    
    DefAPI -->|"Instance(def)"| InstObj["Instance[MyModule]"]
    
    PublicVal["@public val counter"] -->|"accessible via"| InstObj
    PrivateVal["private val internal"] -.->|"not accessible"| InstObj
```

The `@instantiable` and `@public` annotations work together:
- `@instantiable`: Marks a class as suitable for the Definition/Instance pattern
- `@public`: Exposes specific fields for access from instances
- Macro-generated `_lookup` method handles member access
- `Lookupable` typeclass provides the lookup mechanism

**Instance Member Access**

Member lookup follows this pattern:
1. User calls `instance.memberName` 
2. Macro generates call to `instance._lookup(_.memberName)`
3. `Lookupable` typeclass resolves the member in the instance's context
4. Returns the correctly recontextualized value

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:46-67]()

### Module Cloning

**ClonePorts Record Structure**

```mermaid
classDiagram
    class ClonePorts {
        <<Record>>
        +elements: ListMap[String, Data]
        +apply(field: String): Data
    }
    
    class ModuleClone {
        +_portsRecord: ClonePorts
        +_madeFromDefinition: Boolean
    }
    
    ClonePorts --> ModuleClone : "_portsRecord"
    
    class BaseModule {
        +getChiselPorts(): Seq[(String, Data)]
    }
    
    BaseModule -->|"cloneIORecord"| ClonePorts
```

The cloning process:
1. `BaseModule.cloneIORecord()` creates a fake parent `ModuleClone`
2. Ports are extracted using `getChiselPorts()` 
3. A `ClonePorts` record is created containing cloned port data
4. Direction information is fixed up using `Module.assignCompatDir()`
5. For `Module` subclasses, implicit clock/reset are connected

Sources: [core/src/main/scala/chisel3/Module.scala:356-391]()

### Lookupable Typeclass

**Lookupable Type Resolution**

```mermaid
graph TB
    UserCode["user: Instance[A]<br/>val x = inst.field"]
    
    UserCode --> Macro["@public macro"]
    Macro -->|"generates"| LookupCall["inst._lookup(_.field)"]
    
    LookupCall --> TypeClass["Lookupable[B]<br/>typeclass instance"]
    
    TypeClass --> DataLookup["Lookupable[Data]"]
    TypeClass --> ModuleLookup["Lookupable[BaseModule]"]
    TypeClass --> InstLookup["Lookupable[Instance]"]
    
    DataLookup -->|"instanceLookup"| RecontextData["Recontextualized<br/>Data in instance"]
```

The `Lookupable` typeclass provides:
- `type C`: The return type of the lookup
- `instanceLookup`: Lookup member in an instance context
- `definitionLookup`: Lookup member in a definition context

Different implementations handle:
- `Data`: Returns recontextualized data with proper binding
- `BaseModule`: Returns the cloned module
- `Instance[T]`: Returns a new instance with updated underlying

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Lookupable.scala mentioned in Instance.scala:63]()

### Imported Definitions

**External Definition Import**

```mermaid
graph TB
    ExtDef["External Definition<br/>(another compilation)"]
    
    ExtDef -.->|"ImportDefinition<br/>annotation"| DefRegistry["Builder.importedDefinitionMap"]
    
    DefRegistry -->|"Instance.apply(def)"| ExtModule["ImportedDefinitionExtModule"]
    
    ExtModule -->|"generates"| BlackBox["DefBlackBox<br/>(FIRRTL)"]
```

Imported definitions allow referencing modules from other compilations:
1. External definition annotated with `ImportDefinition`
2. Definition name stored in `Builder.importedDefinitionMap`
3. `Instance.apply()` checks if definition exists
4. If not, creates `ImportedDefinitionExtModule` wrapper
5. Wrapper generates `DefBlackBox` with external module reference

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:127-199]()

## Layer System

The layer system provides conditional inclusion of hardware components, typically for debug, verification, or optional features.

### Layer Concepts

**Layer Hierarchy and Enablement**

```mermaid
graph TB
    subgraph "Layer Definition"
        Layer1["Layer: Debug"]
        Layer2["Layer: Verification"]
        Layer3["Layer: Debug.Verbose"]
        
        Layer1 --> Layer3
    end
    
    subgraph "Hardware Design"
        BaseHW["Base Hardware"]
        
        LayerBlock1["layer(Debug) { ... }"]
        LayerBlock2["layer(Verification) { ... }"]
        LayerBlock3["layer(Debug.Verbose) { ... }"]
        
        BaseHW --> LayerBlock1
        BaseHW --> LayerBlock2
        LayerBlock1 --> LayerBlock3
    end
    
    subgraph "Compilation Control"
        EnabledLayers["Builder.enabledLayers"]
        EnabledLayers -->|"controls inclusion"| LayerBlock1
        EnabledLayers -->|"controls inclusion"| LayerBlock2
        EnabledLayers -->|"controls inclusion"| LayerBlock3
    end
```

Layers provide:
- Conditional hardware inclusion based on compile-time settings
- Hierarchical organization (layers can have sub-layers)
- Isolation of verification/debug logic from production logic
- Association with probes for conditional observability

Sources: [core/src/main/scala/chisel3/Module.scala:15](), [core/src/main/scala/chisel3/RawModule.scala:189]()

### Layer Integration with Probes

**Probe-Layer Association**

```mermaid
graph LR
    Signal["Hardware Signal"] -->|"probe(_, layer)"| ColoredProbe["Probe with Layer"]
    
    ColoredProbe -->|"included when"| LayerEnabled["Layer Enabled"]
    ColoredProbe -.->|"omitted when"| LayerDisabled["Layer Disabled"]
```

Probes can be associated with layers through the `ProbeInfo.color` field:
- When a layer is enabled, probes colored with that layer are included
- When a layer is disabled, associated probes are omitted
- This enables conditional debug observability

The probe's layer information is stored in `Data.ProbeInfo`:
```
case class ProbeInfo(writable: Boolean, color: Option[Layer])
```

Sources: [core/src/main/scala/chisel3/Data.scala:374-481]()

### Layer Block Context

**Block Context for Layers**

```mermaid
graph TB
    Module["RawModule"] --> Body["_body: Block"]
    
    Body -->|"pushBlock"| LayerBlock["Layer Block"]
    
    LayerBlock -->|"addCommand"| LayerCmd1["Command 1"]
    LayerBlock -->|"addCommand"| LayerCmd2["Command 2"]
    
    LayerBlock -->|"popBlock"| Body
```

Layer blocks are represented as `Block` regions:
- Each layer block is a separate `Block` in the IR
- Commands within a layer are added to the layer's block
- The `Builder.currentBlock` tracks the active block context
- Module components track enabled layers in `DefModule.layers`

The `withRegion` method manages block context for layer execution:
```
private[chisel3] def withRegion[A](newRegion: Block)(thunk: => A): A
```

Sources: [core/src/main/scala/chisel3/RawModule.scala:70-76](), [core/src/main/scala/chisel3/RawModule.scala:189]()

### Layer Registration and Usage

Layers must be registered with the builder:
- Modules track their enabled layers in `Builder.enabledLayers`
- When instantiating from a definition, layers are added via `layer.addLayer`
- Layer information flows through to FIRRTL `DefModule` components

The layer system integrates with the broader module hierarchy to enable selective hardware inclusion based on compilation options.

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:195-196]()


## Summary

Chisel's advanced features provide powerful abstractions for complex hardware design:

1. **Decoupled Interfaces**: Manage data transfer with flow control
2. **Layer System**: Conditionally include hardware for different purposes
3. **DataView System**: Create different views of hardware data types
4. **Hierarchical Hardware**: Create reusable, parameterizable designs
5. **Cross-Module References**: Connect signals across module boundaries

These features enable the construction of complex, modular, and reusable hardware designs while maintaining clarity and abstraction.

---

# Page: Probes and Debug

# Probes and Debug

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala-2/chisel3/probe/Probe.scala](core/src/main/scala-2/chisel3/probe/Probe.scala)
- [core/src/main/scala-3/chisel3/probe/Probe.scala](core/src/main/scala-3/chisel3/probe/Probe.scala)
- [core/src/main/scala/chisel3/probe/ProbeBase.scala](core/src/main/scala/chisel3/probe/ProbeBase.scala)
- [core/src/main/scala/chisel3/reflect/DataMirror.scala](core/src/main/scala/chisel3/reflect/DataMirror.scala)
- [etc/circt.json](etc/circt.json)
- [lit/tests/Converter/Circuit.sc](lit/tests/Converter/Circuit.sc)
- [lit/tests/Converter/Debug.sc](lit/tests/Converter/Debug.sc)
- [lit/tests/Converter/Module.sc](lit/tests/Converter/Module.sc)
- [lit/tests/Property/Good.sc](lit/tests/Property/Good.sc)
- [lit/tests/SmokeTest.sc](lit/tests/SmokeTest.sc)
- [src/main/scala/chisel3/util/experimental/BoringUtils.scala](src/main/scala/chisel3/util/experimental/BoringUtils.scala)
- [src/test/scala-2/chiselTests/Assert.scala](src/test/scala-2/chiselTests/Assert.scala)
- [src/test/scala-2/chiselTests/BoringUtilsSpec.scala](src/test/scala-2/chiselTests/BoringUtilsSpec.scala)
- [src/test/scala-2/chiselTests/ProbeSpec.scala](src/test/scala-2/chiselTests/ProbeSpec.scala)

</details>



This page documents Chisel's **probe** and **writable probe** (RWProbe) types, which enable non-invasive observation and debugging of internal hardware signals. Probes allow designers to export references to internal signals for monitoring, forcing values during verification, and implementing debug infrastructure without modifying the primary data path. For cross-module wiring using probes, see also [Cross-Module References](#5.2). For organizing debug logic with layers, see [Layer System](#5.5).

---

## Overview

Probes provide a mechanism to observe or manipulate internal signals in a design without creating standard hardware connections. Unlike regular ports and wires, probes:

- **Do not affect synthesis** - Probes are typically removed or converted to debug infrastructure
- **Support read-only observation** (`Probe`) or read-write access (`RWProbe`)
- **Can be colored with layers** - Enabling conditional compilation of debug features
- **Work across module boundaries** - Without adding ports to intermediate modules

Common use cases include:
- Exporting internal state for waveform viewing
- Forcing register values during testbench execution
- Implementing scan chains and design-for-test features
- Creating debug hierarchies separate from functional hierarchy

**Sources:** [core/src/main/scala/chisel3/probe/ProbeBase.scala:1-60](), [src/test/scala-2/chiselTests/ProbeSpec.scala:1-50]()

---

## Probe Type Hierarchy

```mermaid
graph TB
    Data["Data<br/>(Base Chisel type)"]
    ProbeData["Data with ProbeInfo<br/>(probeInfo: Option[ProbeInfo])"]
    ROProbe["Probe&lt;T&gt;<br/>Read-only probe"]
    RWProbe["RWProbe&lt;T&gt;<br/>Read-write probe"]
    ProbeValue["ProbeValue(x)<br/>Create read probe expression"]
    RWProbeValue["RWProbeValue(x)<br/>Create write probe expression"]
    
    Data --> ProbeData
    ProbeData --> ROProbe
    ProbeData --> RWProbe
    ROProbe --> ProbeValue
    RWProbe --> RWProbeValue
    
    ProbeInfo["ProbeInfo case class<br/>writable: Boolean<br/>color: Option[Layer]"]
    ProbeData -.-> ProbeInfo
    
    style ProbeData fill:#f9f9f9
    style ProbeInfo fill:#f9f9f9
```

**Probe type structure showing the relationship between Chisel Data types, probe modifiers, and probe expressions**

**Sources:** [core/src/main/scala/chisel3/probe/ProbeBase.scala:1-60](), [core/src/main/scala-3/chisel3/probe/Probe.scala:1-33]()

---

## Creating Probe Types

### Probe Object

The `Probe` object creates read-only probe types. The underlying data can be observed but not modified.

| Method | Return Type | Description |
|--------|-------------|-------------|
| `Probe[T <: Data](source: => T)` | `T` | Create read-only probe of type T |
| `Probe[T <: Data](source: => T, color: Layer)` | `T` | Create layer-colored read-only probe |

```scala
// Example from ProbeSpec.scala
val p = IO(Output(Probe(UInt(8.W))))
val w = Wire(UInt(8.W))
define(p, ProbeValue(w))
```

**Sources:** [core/src/main/scala-3/chisel3/probe/Probe.scala:8-19](), [src/test/scala-2/chiselTests/ProbeSpec.scala:21-33]()

### RWProbe Object

The `RWProbe` object creates read-write probe types, allowing both observation and forcing of values.

| Method | Return Type | Description |
|--------|-------------|-------------|
| `RWProbe[T <: Data](source: => T)` | `T` | Create read-write probe of type T |
| `RWProbe[T <: Data](source: => T, color: Layer)` | `T` | Create layer-colored read-write probe |

```scala
// Example from ProbeSpec.scala
val a = IO(Output(RWProbe(Bool())))
val w = WireInit(Bool(), false.B)
define(a, RWProbeValue(w))
```

**Sources:** [core/src/main/scala-3/chisel3/probe/Probe.scala:21-32](), [src/test/scala-2/chiselTests/ProbeSpec.scala:22-32]()

---

## Probe Operations

```mermaid
graph LR
    subgraph "Probe Creation"
        Wire["Wire/Reg<br/>val w = Wire(UInt(8.W))"]
        ProbeExpr["Probe Expression<br/>ProbeValue(w) or<br/>RWProbeValue(w)"]
        ProbePort["Probe Port<br/>val p = IO(Output(Probe(UInt(8.W))))"]
    end
    
    subgraph "Probe Definition"
        Define["define(p, ProbeValue(w))<br/>Connect probe port to signal"]
    end
    
    subgraph "Probe Consumption"
        Read["read(p)<br/>Read probe value as Data"]
        Force["force(clock, cond, p, value)<br/>Override probe target"]
        Release["release(clock, cond, p)<br/>Restore original value"]
    end
    
    Wire --> ProbeExpr
    ProbeExpr --> Define
    ProbePort --> Define
    Define --> Read
    Define --> Force
    Force --> Release
    
    style Define fill:#f9f9f9
    style Read fill:#f9f9f9
    style Force fill:#f9f9f9
```

**Probe lifecycle showing creation, definition, and consumption operations**

### define()

Connects a probe port to a probe expression. This is the probe equivalent of the `:=` operator.

```scala
// From ProbeSpec.scala:35-78
class UTurn extends RawModule {
  val io = IO(new Bundle {
    val in = Input(Bool())
    val out = Output(RWProbe(Bool()))
  })
  define(io.out, RWProbeValue(io.in))
}
```

**Sources:** [src/test/scala-2/chiselTests/ProbeSpec.scala:35-78](), [lit/tests/Converter/Debug.sc:40-58]()

### read()

Reads the value from a probe, producing a standard Chisel `Data` value.

```scala
// From ProbeSpec.scala
val u1 = Module(new UTurn())
val u2 = Module(new UTurn())
u2.io.in := read(u1.io.out)  // Read probe value
io.y := read(u2.io.out)
```

**Sources:** [src/test/scala-2/chiselTests/ProbeSpec.scala:52-62]()

### force(), forceInitial(), release(), releaseInitial()

These operations manipulate RWProbe targets during simulation:

| Operation | Description | When Applied |
|-----------|-------------|--------------|
| `forceInitial(probe, value)` | Force value at start of simulation | Initial block |
| `force(probe, value)` | Force value when condition true | During simulation |
| `releaseInitial(probe)` | Release initial force | Initial block |
| `release(probe)` | Release force when condition true | During simulation |

```scala
// From ProbeSpec.scala:639-709
val r = Reg(UInt(16.W))
define(b.refs.reg, RWProbeValue(r))

// Force register to specific value
forceInitial(b.refs.reg, cycle)

when(cycle >= 13.U) {
  force(b.refs.reg, cycle)
}

when(cycle === 11.U) {
  release(b.refs.reg)  // Restore original behavior
}
```

**Sources:** [src/test/scala-2/chiselTests/ProbeSpec.scala:639-709](), [lit/tests/Converter/Debug.sc:60-75]()

---

## BoringUtils Integration

`BoringUtils` provides high-level APIs that automatically create probe ports for cross-module access. See [Cross-Module References](#5.2) for detailed documentation.

```mermaid
graph TB
    subgraph "BoringUtils Probe APIs"
        Tap["tap(source)<br/>Create read-only probe access"]
        RWTap["rwTap(source)<br/>Create read-write probe access"]
        TapRead["tapAndRead(source)<br/>Create probe and read immediately"]
    end
    
    subgraph "Internal Implementation"
        Bore["boreOrTap()<br/>Core drilling logic"]
        SecretPort["createSecretIO()<br/>Hidden probe ports"]
        ProbeType["Probe/RWProbe types"]
    end
    
    subgraph "Result"
        ProbePort["Probe port chain<br/>through hierarchy"]
        Access["Access to child signal<br/>from parent module"]
    end
    
    Tap --> Bore
    RWTap --> Bore
    TapRead --> Bore
    Bore --> SecretPort
    Bore --> ProbeType
    SecretPort --> ProbePort
    ProbeType --> ProbePort
    ProbePort --> Access
    
    style Bore fill:#f9f9f9
    style ProbePort fill:#f9f9f9
```

**BoringUtils probe APIs and their relationship to probe types**

### tap()

Creates read-only probe access to a signal, returning a `Probe[T]` type.

```scala
// From BoringUtils.scala:384-393
def tap[A <: Data](source: A)(implicit si: SourceInfo): A = {
  val tapIntermediate = skipPrefix {
    boreOrTap(source, createProbe = Some(ProbeInfo(writable = false, color = None)))
  }
  if (tapIntermediate.probeInfo.nonEmpty) {
    tapIntermediate
  } else {
    probe.ProbeValue(tapIntermediate)
  }
}
```

**Sources:** [src/main/scala/chisel3/util/experimental/BoringUtils.scala:384-393]()

### rwTap()

Creates read-write probe access to a signal, returning an `RWProbe[T]` type. Supports only downward access (parent to child).

```scala
// From BoringUtils.scala:401-408
def rwTap[A <: Data](source: A)(implicit si: SourceInfo): A = {
  val tapIntermediate = skipPrefix {
    boreOrTap(source, createProbe = Some(ProbeInfo(writable = true, color = None)))
  }
  if (tapIntermediate.probeInfo.nonEmpty) {
    tapIntermediate
  } else {
    probe.RWProbeValue(tapIntermediate)
  }
}
```

**Sources:** [src/main/scala/chisel3/util/experimental/BoringUtils.scala:401-408]()

### tapAndRead()

Creates probe access and immediately reads the value, returning a standard `Data` type rather than a probe.

```scala
// From BoringUtils.scala:416-425
def tapAndRead[A <: Data](source: A)(implicit si: SourceInfo): A = {
  val tapIntermediate = skipPrefix {
    boreOrTap(source, createProbe = Some(ProbeInfo(writable = false, color = None)))
  }
  if (tapIntermediate.probeInfo.nonEmpty) {
    probe.read(tapIntermediate)
  } else {
    tapIntermediate
  }
}
```

**Sources:** [src/main/scala/chisel3/util/experimental/BoringUtils.scala:416-425](), [src/test/scala-2/chiselTests/BoringUtilsSpec.scala:205-235]()

---

## Layer-Colored Probes

Probes can be associated with layers to enable conditional compilation of debug features. When a layer is disabled, its associated probes are removed from the design.

```mermaid
graph TB
    subgraph "Layer Definition"
        LayerA["object LayerA extends Layer(Extract())"]
        LayerB["object LayerB extends Layer(Extract())"]
    end
    
    subgraph "Layer-Colored Probes"
        ProbeA["Probe(UInt(8.W), LayerA)<br/>Conditional on LayerA"]
        ProbeB["RWProbe(Bool(), LayerB)<br/>Conditional on LayerB"]
    end
    
    subgraph "Compilation"
        Enabled["layer.enable(LayerA)<br/>Include probe in output"]
        Disabled["Layer not enabled<br/>Remove probe from output"]
    end
    
    LayerA --> ProbeA
    LayerB --> ProbeB
    ProbeA --> Enabled
    ProbeA --> Disabled
    ProbeB --> Enabled
    ProbeB --> Disabled
    
    style Enabled fill:#f9f9f9
    style Disabled fill:#f9f9f9
```

**Layer coloring enables conditional compilation of debug infrastructure**

```scala
// From ProbeSpec.scala:725-743
object LayerA extends Layer(LayerConfig.Extract()) {
  object LayerB extends Layer(LayerConfig.Extract())
}

class Foo extends RawModule {
  val a = IO(Output(Probe(UInt(1.W), LayerA)))
  val b = IO(Output(Probe(UInt(2.W), LayerA.LayerB)))
}
// Emits: output a : Probe<UInt<1>, LayerA>
//        output b : Probe<UInt<2>, LayerA.LayerB>
```

The `ProbeInfo` case class stores layer information:

```scala
case class ProbeInfo(writable: Boolean, color: Option[layer.Layer])
```

**Sources:** [src/test/scala-2/chiselTests/ProbeSpec.scala:725-763](), [core/src/main/scala/chisel3/probe/ProbeBase.scala:35-48]()

---

## Type System Constraints

Probes have special rules enforced by the Chisel type system:

| Constraint | Rationale |
|------------|-----------|
| Cannot probe a probe | `Probe(Probe(T))` is invalid - prevents layering |
| Cannot probe aggregates containing probes | `Probe(Bundle { val p = Probe(...) })` is invalid |
| Cannot make registers of probes | `Reg(Probe(T))` is invalid - probes don't hold state |
| Cannot make memories of probes | `SyncReadMem(1024, Probe(T))` is invalid |
| Cannot create RWProbe of Const type | `RWProbe(Const(T))` is invalid - const cannot be forced |
| Probes excluded from bulk connect | `<>` operator skips probe fields |

```scala
// From ProbeSpec.scala validation tests

// INVALID: Cannot probe a probe
val invalid1 = IO(Output(RWProbe(Probe(Bool()))))
// Error: "Cannot probe a probe."

// INVALID: Cannot probe aggregate containing probe
val invalid2 = IO(Output(Probe(new Bundle {
  val a = Probe(Bool())
})))
// Error: "Cannot create a probe of an aggregate containing a probe."

// INVALID: Cannot make register of probe
val invalid3 = Reg(RWProbe(Bool()))
// Error: "Cannot make a register of a Chisel type with a probe modifier."

// VALID: Wire of probe
val valid1 = Wire(Probe(Bool()))

// VALID: WireInit of probe
val valid2 = WireInit(RWProbe(Bool()), RWProbeValue(someSignal))
```

**Sources:** [src/test/scala-2/chiselTests/ProbeSpec.scala:394-472](), [core/src/main/scala/chisel3/probe/ProbeBase.scala:25-31]()

---

## Bulk Connect Behavior

Probes are automatically excluded from bulk connection operators (`<>`, `:<>=`) to prevent accidental connections. Use `.excludeProbes` for explicit control:

```scala
// From ProbeSpec.scala:157-190
class FooBundle extends Bundle {
  val bar = Probe(Bool())
  val baz = UInt(4.W)
  val qux = Flipped(Probe(UInt(4.W)))
  val fizz = Flipped(Bool())
}

val io = Wire(new Bundle {
  val in = Flipped(new FooBundle())
  val a = new FooBundle()
})

// Exclude specific fields
io.a.exclude(_.bar, _.qux) :<>= io.in.exclude(_.bar, _.qux)
// Connects: baz, fizz only

// Exclude all probes
io.a.excludeProbes :>= io.in.excludeProbes
// Connects: baz, fizz only (same result)
```

For probe-to-probe connections, use the `:=` or `:<>=` operators with probe types:

```scala
// Probe connections require :<>= when directions match
io.out :<>= child.io.out  // Connects both data and probes
// Emits: define io.out.bar = child.io.out.bar
//        connect io.out.baz, child.io.out.baz
```

**Sources:** [src/test/scala-2/chiselTests/ProbeSpec.scala:157-233]()

---

## DataMirror Utilities

The `DataMirror` object provides reflection APIs for working with probes:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `hasProbeTypeModifier(x: Data)` | `Boolean` | Check if Data has probe modifier |
| `getLayerColor(x: Data)` | `Option[Layer]` | Get layer color of probe |

```scala
// From DataMirror.scala:67-79
def hasProbeTypeModifier(x: Data): Boolean = x.probeInfo.nonEmpty

def getLayerColor(x: Data): Option[layer.Layer] = 
  x.probeInfo.collect { case Data.ProbeInfo(_, Some(color)) => color }

// Usage
val p = Wire(Probe(UInt(8.W), MyLayer))
assert(DataMirror.hasProbeTypeModifier(p))  // true
assert(DataMirror.getLayerColor(p) == Some(MyLayer))
```

**Sources:** [core/src/main/scala/chisel3/reflect/DataMirror.scala:67-79]()

---

## FIRRTL Emission

Probes compile to FIRRTL probe types and operations:

```mermaid
graph LR
    subgraph "Chisel"
        ChProbe["Probe(UInt(8.W))"]
        ChRWProbe["RWProbe(Bool())"]
        ChDefine["define(p, ProbeValue(w))"]
        ChRead["read(p)"]
        ChForce["force(p, value)"]
    end
    
    subgraph "FIRRTL"
        FirProbe["Probe&lt;UInt&lt;8&gt;&gt;"]
        FirRWProbe["RWProbe&lt;UInt&lt;1&gt;&gt;"]
        FirDefine["define p = probe(w)"]
        FirRead["read(p)"]
        FirForce["force(clock, cond, p, value)"]
    end
    
    ChProbe --> FirProbe
    ChRWProbe --> FirRWProbe
    ChDefine --> FirDefine
    ChRead --> FirRead
    ChForce --> FirForce
    
    style FirProbe fill:#f9f9f9
    style FirDefine fill:#f9f9f9
```

**Mapping from Chisel probe operations to FIRRTL syntax**

### Example FIRRTL Output

```firrtl
// From Debug.sc lit test
public module Probe :
  input clock : Clock
  input reset : UInt<1>
  input x : UInt<1>
  output y : UInt<1>
  
  module UTurn :
    input in : RWProbe<UInt<1>>
    output out : RWProbe<UInt<1>>
    define out = in
  
  inst u1 of UTurn
  inst u2 of UTurn
  
  define u1.in = rwprobe(x)
  define u2.in = u1.out
  connect y, read(u2.out)
  
  force_initial(u1.out, UInt<1>(0h0))
  release_initial(u1.out)
  
  when x :
    force(clock, _T, u2.out, UInt<1>(0h0))
  
  when y :
    release(clock, _T_1, u2.out)
```

### FIRRTL Type Syntax

| Chisel Type | FIRRTL Type |
|-------------|-------------|
| `Probe(UInt(8.W))` | `Probe<UInt<8>>` |
| `RWProbe(Bool())` | `RWProbe<UInt<1>>` |
| `Probe(UInt(8.W), LayerA)` | `Probe<UInt<8>, LayerA>` |
| `Probe(new Bundle{...})` | `Probe<{field : Type, ...}>` |

**Sources:** [lit/tests/Converter/Debug.sc:34-78](), [src/test/scala-2/chiselTests/ProbeSpec.scala:18-78]()

---

## Implementation Details

The probe system implementation spans several key components:

```mermaid
graph TB
    subgraph "User API"
        ProbeObj["probe.Probe object<br/>probe.RWProbe object"]
        ProbeOps["define(), read()<br/>force(), release()"]
        BoringAPI["BoringUtils.tap()<br/>BoringUtils.rwTap()"]
    end
    
    subgraph "Core Implementation"
        ProbeBase["ProbeBase trait<br/>apply() implementation"]
        ProbeInfo["Data.ProbeInfo<br/>case class"]
        SetMod["setProbeModifier()<br/>Adds probe metadata"]
    end
    
    subgraph "Type System"
        DataClass["Data class<br/>probeInfo field"]
        TypeCheck["requireNoProbeTypeModifier()<br/>containsProbe()"]
        Validation["Connection validation<br/>Binding checks"]
    end
    
    subgraph "IR Generation"
        Converter["Converter.convert()<br/>Chisel IR -> FIRRTL IR"]
        DefProbe["DefineProbe command<br/>in Chisel IR"]
        FirProbe["fir.Probe type<br/>fir.Expression nodes"]
    end
    
    ProbeObj --> ProbeBase
    BoringAPI --> ProbeBase
    ProbeBase --> ProbeInfo
    ProbeBase --> SetMod
    SetMod --> DataClass
    DataClass --> TypeCheck
    TypeCheck --> Validation
    ProbeOps --> DefProbe
    DefProbe --> Converter
    Converter --> FirProbe
    
    style ProbeBase fill:#f9f9f9
    style DataClass fill:#f9f9f9
    style Converter fill:#f9f9f9
```

**Internal architecture of the probe system**

### Key Classes and Files

| Component | File | Description |
|-----------|------|-------------|
| `Probe` object | [core/src/main/scala-3/chisel3/probe/Probe.scala:8-19]() | User-facing API for read-only probes |
| `RWProbe` object | [core/src/main/scala-3/chisel3/probe/Probe.scala:21-32]() | User-facing API for read-write probes |
| `ProbeBase` trait | [core/src/main/scala/chisel3/probe/ProbeBase.scala:13-59]() | Shared implementation logic |
| `Data.ProbeInfo` | Referenced in [core/src/main/scala/chisel3/probe/ProbeBase.scala:6]() | Metadata storage |
| `BoringUtils` | [src/main/scala/chisel3/util/experimental/BoringUtils.scala:1-427]() | Cross-module probe utilities |
| `DataMirror` | [core/src/main/scala/chisel3/reflect/DataMirror.scala:67-79]() | Reflection APIs |

**Sources:** [core/src/main/scala/chisel3/probe/ProbeBase.scala:1-60](), [src/main/scala/chisel3/util/experimental/BoringUtils.scala:212-408]()

---

# Page: Cross-Module References

# Cross-Module References with BoringUtils

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala-2/chisel3/probe/Probe.scala](core/src/main/scala-2/chisel3/probe/Probe.scala)
- [core/src/main/scala-3/chisel3/probe/Probe.scala](core/src/main/scala-3/chisel3/probe/Probe.scala)
- [core/src/main/scala/chisel3/probe/ProbeBase.scala](core/src/main/scala/chisel3/probe/ProbeBase.scala)
- [core/src/main/scala/chisel3/reflect/DataMirror.scala](core/src/main/scala/chisel3/reflect/DataMirror.scala)
- [src/main/scala/chisel3/util/experimental/BoringUtils.scala](src/main/scala/chisel3/util/experimental/BoringUtils.scala)
- [src/test/scala-2/chiselTests/Assert.scala](src/test/scala-2/chiselTests/Assert.scala)
- [src/test/scala-2/chiselTests/BoringUtilsSpec.scala](src/test/scala-2/chiselTests/BoringUtilsSpec.scala)
- [src/test/scala-2/chiselTests/ProbeSpec.scala](src/test/scala-2/chiselTests/ProbeSpec.scala)

</details>



## Purpose and Scope

This document explains how to use `BoringUtils` to create connections between signals in different modules without explicitly wiring them through the module hierarchy. This feature is particularly useful for debug signals, test signals, or global signals that would otherwise require threading through many layers of module interfaces.

For information about other methods of connecting signals between modules, see [Connections and Operations](#3.3).

## Introduction to Cross-Module References

In hardware design, signals are typically connected through explicit port connections in a hierarchical manner. However, this can lead to "port explosion" when signals need to traverse multiple module boundaries, resulting in cluttered interfaces that obscure the core functionality.

`BoringUtils` solves this problem by allowing signals to "bore" through the module hierarchy, creating connections without modifying the module interfaces.

```mermaid
graph TD
    subgraph "Traditional Approach"
        A1["Module A"] -->|"explicit port connection"| B1["Module B"]
        B1 -->|"explicit port connection"| C1["Module C"]
    end
    
    subgraph "BoringUtils Approach"
        A2["Module A"] -.-|"boring connection"| C2["Module C"]
        B2["Module B"]
    end
```

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:22-112]()

## API Overview

BoringUtils provides several methods for creating cross-module references:

| Method | Description | Direction | Note |
|--------|-------------|-----------|------|
| `bore` | Access a source signal in another module | Downward or upward | Primary method for simple connections |
| `drive` | Drive a sink signal in another module | Downward or upward | Cannot be used with probes |
| `tap` | Create a read-only probe to a signal | Downward or upward | Returns a probe type |
| `rwTap` | Create a read-write probe to a signal | Downward only | Returns a probe type |
| `tapAndRead` | Create a read-only probe and read its value | Downward or upward | Returns a non-probe type |

There are also deprecated methods:
- `addSource` - Mark a signal as a source with a unique ID
- `addSink` - Mark a signal as a sink that connects to a source with a matching ID
- `bore` (old version) - Connect a source to one or more sinks

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:113-420]()

## Connection Approaches

### Hierarchical Boring

Hierarchical boring creates connections between signals that share a common ancestor module. The module containing both the source and sink handles creating the connections.

```mermaid
graph TD
    subgraph "Top Module"
        Top["Top"]
        Source["Source Module"] 
        Sink["Sink Module"]
        
        Top -->|"instantiates"| Source
        Top -->|"instantiates"| Sink
        
        Source -->|"contains"| SourceSignal["source.x"]
        Sink -->|"contains"| SinkSignal["sink.y"]
        
        SourceSignal -.-|"BoringUtils.bore"| SinkSignal
    end
```

Example usage:
```scala
class Top extends Module {
  val source = Module(new SourceModule)
  val sink = Module(new SinkModule)
  BoringUtils.bore(source.x, Seq(sink.y))  // Deprecated form
  // or with new API:
  // In sink module: val y = BoringUtils.bore(source.x)
}
```

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:49-73]()

### Non-Hierarchical Boring

Non-hierarchical boring connects signals across modules without requiring a common parent to explicitly connect them. This is done by assigning a unique ID to the source and sink signals.

```mermaid
graph TD
    subgraph "Top Module"
        TopNH["Top"]
        SourceNH["Source Module"] 
        SinkNH["Sink Module"]
        
        TopNH -->|"instantiates"| SourceNH
        TopNH -->|"instantiates"| SinkNH
        
        SourceNH -->|"contains"| SourceSignalNH["source.x"]
        SinkNH -->|"contains"| SinkSignalNH["sink.y"]
        
        SourceSignalNH -.-|"matches by ID"| SinkSignalNH
        
        SourceSignalNH -->|"addSource(\"uniqueId\")"| ID["uniqueId"]
        ID -->|"addSink(\"uniqueId\")"| SinkSignalNH
    end
```

Example usage (deprecated):
```scala
// In source module
BoringUtils.addSource(x, "uniqueId")

// In sink module
BoringUtils.addSink(y, "uniqueId")
```

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:75-102]()

## How BoringUtils Works

Under the hood, `BoringUtils` uses a combination of Chisel's module hierarchy traversal and FIRRTL annotations to implement cross-module connections.

### Module Hierarchy Traversal

When using the modern API (`bore`, `tap`, etc.), BoringUtils traverses the module hierarchy to find the least common ancestor (LCA) of the source and destination modules. It then creates "secret" ports in each module along the path to make the connection.

```mermaid
flowchart TD
    subgraph "Module Hierarchy"
        ModuleA["Module A"] -->|"parent"| ModuleTop["Top Module (LCA)"]
        ModuleB["Module B"] -->|"parent"| ModuleTop
        ModuleC["Module C"] -->|"parent"| ModuleB
        
        SignalX["Signal X"] -->|"in"| ModuleA
        SignalY["Signal Y"] -->|"in"| ModuleC
        
        ModuleTop -->|"1. Find LCA"| LCA["Identify LCA"]
        LCA -->|"2. Create path up"| PathUp["Create path from X to LCA"]
        LCA -->|"3. Create path down"| PathDown["Create path from LCA to Y"]
        PathUp -->|"4. Connect"| Connection["Make connection at LCA"]
        PathDown -->|"4. Connect"| Connection
    end
```

The internal `boreOrTap` method handles this traversal and port creation through the `drill` helper function.

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:211-350](), [core/src/main/scala/chisel3/reflect/DataMirror.scala:552-557]()

### FIRRTL Annotations

For the deprecated non-hierarchical approach, BoringUtils emits FIRRTL annotations (`SourceAnnotation` and `SinkAnnotation`) that are processed by FIRRTL's Wiring Transform to create the actual connections.

```mermaid
flowchart LR
    subgraph "Annotation-Based Boring"
        AddSource["BoringUtils.addSource"] -->|"creates"| SA["SourceAnnotation"]
        AddSink["BoringUtils.addSink"] -->|"creates"| SinkA["SinkAnnotation"]
        
        SA -->|"processed by"| WT["FIRRTL Wiring Transform"]
        SinkA -->|"processed by"| WT
        
        WT -->|"generates"| WC["Wiring Connections"]
    end
```

These annotations specify the source and sink components that should be connected, along with a unique identifier to match them.

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:124-185]()

## Best Practices and Considerations

### When to Use BoringUtils

BoringUtils is most appropriate for:

1. Debug and test signals that don't belong in the functional interface
2. Connecting deeply nested modules without cluttering intermediate interfaces
3. Global signals like clock enables or reset that need wide distribution

### Potential Pitfalls

1. **Type Compatibility**: Ensure source and sink signals have compatible types
2. **Visibility**: Signals must be visible (hardware and not destroyed by optimizations)
3. **Module Closure**: Cannot bore into fully closed modules
4. **Uniqueness**: When using non-hierarchical boring, ensure unique IDs are used to avoid conflicts

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:103-112](), [src/main/scala/chisel3/util/experimental/BoringUtils.scala:174-176]()

## Examples

### Example 1: Connecting a Constant to a Module

```scala
// A module with a constant value
class Constant extends Module {
  val io = IO(new Bundle{})
  val x = Wire(UInt(6.W))
  x := 42.U
}

// A module that needs the constant
class Expect extends Module {
  val io = IO(new Bundle{})
  val y = Wire(UInt(6.W))
  y := 0.U
  // This assertion will fail without boring
  assert(y === 42.U, "y should be 42")
}

// Top module that connects them
class Top extends Module {
  val io = IO(new Bundle{})
  val constant = Module(new Constant)
  val expect = Module(new Expect)
  
  // Using modern API
  expect.y := BoringUtils.bore(constant.x)
  
  // Or with deprecated API
  // BoringUtils.bore(constant.x, Seq(expect.y))
}
```

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:26-62]()

### Example 2: Using Probes for Debug

```scala
class DebugModule extends Module {
  val io = IO(new Bundle{
    val out = Output(UInt(8.W))
  })
  
  val counter = RegInit(0.U(8.W))
  counter := counter + 1.U
  io.out := counter
}

class Top extends Module {
  val io = IO(new Bundle{})
  val debugMod = Module(new DebugModule)
  
  // Create a read-only probe to the counter
  val counterProbe = BoringUtils.tap(debugMod.counter)
  
  // Use the probe for debug logic
  when(counterProbe === 10.U) {
    printf("Counter reached 10!\n")
  }
}
```

Sources: [src/main/scala/chisel3/util/experimental/BoringUtils.scala:377-386]()

## Conclusion

BoringUtils provides a convenient way to create cross-module connections without explicitly modifying module interfaces. While the non-hierarchical approach using `addSource`/`addSink` is now deprecated, the modern API with `bore`, `tap`, and other methods offers a more robust solution that handles the creation of necessary ports automatically.

When used appropriately, these utilities can significantly reduce interface complexity and make designs more maintainable, especially when dealing with global signals or debug functionality.

---

# Page: Properties and Object Model

# Properties and Object Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala/chisel3/SimLog.scala](core/src/main/scala/chisel3/SimLog.scala)
- [core/src/main/scala/chisel3/internal/firrtl/Converter.scala](core/src/main/scala/chisel3/internal/firrtl/Converter.scala)
- [core/src/main/scala/chisel3/internal/firrtl/IR.scala](core/src/main/scala/chisel3/internal/firrtl/IR.scala)
- [core/src/main/scala/chisel3/internal/firrtl/Serializer.scala](core/src/main/scala/chisel3/internal/firrtl/Serializer.scala)
- [core/src/main/scala/chisel3/properties/Class.scala](core/src/main/scala/chisel3/properties/Class.scala)
- [core/src/main/scala/chisel3/properties/Object.scala](core/src/main/scala/chisel3/properties/Object.scala)
- [core/src/main/scala/chisel3/properties/Property.scala](core/src/main/scala/chisel3/properties/Property.scala)
- [docs/src/explanations/properties.md](docs/src/explanations/properties.md)
- [etc/circt.json](etc/circt.json)
- [firrtl/src/main/scala/firrtl/ir/IR.scala](firrtl/src/main/scala/firrtl/ir/IR.scala)
- [firrtl/src/main/scala/firrtl/ir/Serializer.scala](firrtl/src/main/scala/firrtl/ir/Serializer.scala)
- [firrtl/src/test/scala/firrtlTests/ExtModuleTests.scala](firrtl/src/test/scala/firrtlTests/ExtModuleTests.scala)
- [firrtl/src/test/scala/firrtlTests/SerializerSpec.scala](firrtl/src/test/scala/firrtlTests/SerializerSpec.scala)
- [lit/tests/Converter/Circuit.sc](lit/tests/Converter/Circuit.sc)
- [lit/tests/Converter/Debug.sc](lit/tests/Converter/Debug.sc)
- [lit/tests/Converter/Module.sc](lit/tests/Converter/Module.sc)
- [lit/tests/Property/Good.sc](lit/tests/Property/Good.sc)
- [lit/tests/SmokeTest.sc](lit/tests/SmokeTest.sc)
- [src/test/scala-2/chiselTests/SimLogSpec.scala](src/test/scala-2/chiselTests/SimLogSpec.scala)

</details>



## Purpose and Scope

This document explains the **Property** system in Chisel, which enables embedding non-hardware metadata in designs. Properties represent information about the design that is not hardware but can flow through the hierarchy as ports. This includes the **Property** type system, **Class** containers, and **Object** instantiation mechanisms.

For general usage examples and patterns with Properties, see the documentation at [docs/src/explanations/properties.md:1-390](). For cross-module wiring and reflection capabilities, see [Cross-Module References](#5.2). For debug observability features, see [Probes and Debug](#5.1).

---

## Property Type System

### PropertyType Typeclass

The `PropertyType[T]` typeclass defines valid types that can be used as Properties. Each typeclass instance provides:

- **Type parameter**: The corresponding property type
- **Underlying representation**: Internal storage format
- **FIRRTL conversion**: Translation to FIRRTL IR

```scala
sealed trait PropertyType[T] {
  type Type
  type Underlying
  def getPropertyType(): fir.PropertyType
  def convert(value: Underlying, ctx: ir.Component, info: SourceInfo): fir.Expression
  def convertUnderlying(value: T, info: SourceInfo): Underlying
}
```

**Sources:** [core/src/main/scala/chisel3/properties/Property.scala:17-45]()

### Supported Property Types

The following table lists all built-in Property types with their FIRRTL representations:

| Chisel Type | FIRRTL Type | Description |
|-------------|-------------|-------------|
| `Property[Int]` | `Integer` | Integer values |
| `Property[Long]` | `Integer` | Long integer values |
| `Property[BigInt]` | `Integer` | Arbitrary precision integers |
| `Property[Double]` | `Double` | Floating-point values |
| `Property[String]` | `String` | String literals |
| `Property[Boolean]` | `Bool` | Boolean values |
| `Property[Path]` | `Path` | References to hardware elements |
| `Property[Seq[A]]` | `List<A>` | Sequences of properties |
| `Property[ClassType]` | `Inst<ClassName>` | References to Class instances |

**Sources:** [core/src/main/scala/chisel3/properties/Property.scala:108-205]()

### Property[T] Base Class

The `Property[T]` sealed trait is the base type for all properties. Key characteristics:

- Extends `Element` but represents non-hardware
- Has no width (`UnknownWidth`)
- Cannot be used in aggregate Data types
- Cannot be connected to Data types
- Supports property-to-property connections via `:=`

```mermaid
graph TB
    Element["Element<br/>(base hardware type)"]
    Property["Property[T]<br/>(sealed trait)"]
    PropertyImpl["Property[Int]<br/>Property[String]<br/>Property[ClassType]<br/>etc."]
    
    Element --> Property
    Property --> PropertyImpl
    
    PropertyType["PropertyType[T]<br/>(typeclass)"]
    SimplePropertyType["SimplePropertyType[T]<br/>(Type = Underlying = T)"]
    RecursivePropertyType["RecursivePropertyType[T]<br/>(for nested properties)"]
    ClassTypePropertyType["ClassTypePropertyType[T]<br/>(for class references)"]
    
    PropertyType --> SimplePropertyType
    PropertyType --> RecursivePropertyType
    PropertyType --> ClassTypePropertyType
    
    Property -.-> PropertyType
```

**Property Type Hierarchy**

**Sources:** [core/src/main/scala/chisel3/properties/Property.scala:207-343]()

---

## Property Operations

### Arithmetic Operations

Properties with integral types (`Property[Int]`, `Property[Long]`, `Property[BigInt]`) support arithmetic expressions:

| Operation | Method | FIRRTL Primitive | Description |
|-----------|--------|------------------|-------------|
| Addition | `+` | `integer_add` | Integer addition |
| Multiplication | `*` | `integer_mul` | Integer multiplication |
| Shift Right | `>>` | `integer_shr` | Logical right shift |
| Shift Left | `<<` | `integer_shl` | Logical left shift |

These operations create `PropExpr` nodes in the IR, which are represented as property expressions in FIRRTL:

```mermaid
graph LR
    Prop1["Property[Int]<br/>lhs"]
    Prop2["Property[Int]<br/>rhs"]
    BinOp["PropertyExpressionHelpers.binOp"]
    Wire["Wire(Property[Int])<br/>(temporary)"]
    PropExpr["PropExpr<br/>(IR node)"]
    PropAssign["PropAssign<br/>(IR command)"]
    
    Prop1 --> BinOp
    Prop2 --> BinOp
    BinOp --> Wire
    BinOp --> PropExpr
    PropExpr --> PropAssign
    Wire --> PropAssign
```

**Property Arithmetic Expression Creation**

**Sources:** [core/src/main/scala/chisel3/properties/Property.scala:303-443]()

### Sequence Operations

Properties with sequence types (`Property[Seq[A]]`) support concatenation:

| Operation | Method | FIRRTL Primitive | Description |
|-----------|--------|------------------|-------------|
| Concatenation | `++` | `list_concat` | List concatenation |

**Sources:** [core/src/main/scala/chisel3/properties/Property.scala:446-456]()

---

## Class and Object Model

### Class Definition

`Class` is a module-like container for properties, analogous to how `Module` is for hardware. Key features:

- Extends `BaseModule` but cannot contain hardware
- Ports must be `Property` types
- Can instantiate other Classes as Objects
- Body contains `PropAssign` and `DefObject` commands only

```scala
class Class extends BaseModule {
  // Port naming happens in generateComponent()
  private[chisel3] override def generateComponent(): Option[Component]
  
  // Restricted command types
  private[chisel3] def addCommand(c: PropAssign): Unit
  private[chisel3] def addCommand(c: DefObject): Unit
}
```

**Sources:** [core/src/main/scala/chisel3/properties/Class.scala:24-103]()

### ClassType

`ClassType` represents a type reference to a Class, used in `Property[ClassType]` declarations:

```mermaid
graph TB
    ClassDef["Class Definition<br/>(user-defined class)"]
    ClassType["ClassType(name: String)<br/>(type reference)"]
    PropertyClassType["Property[ClassType]<br/>(port/field type)"]
    
    ClassDef -->|"name"| ClassType
    ClassType -->|"Type member"| PropertyClassType
    
    TypeTag["ClassType.Type<br/>(sealed trait tag)"]
    ClassType -.->|"defines"| TypeTag
    
    Provider["ClassTypeProvider[T]<br/>(implicit evidence)"]
    PropertyClassType -.-> Provider
```

**ClassType Type System**

**Sources:** [core/src/main/scala/chisel3/properties/Class.scala:106-137]()

### DynamicObject

`DynamicObject` represents a runtime instantiation of a Class. It is "dynamic" because field access is not type-checked at compile time:

```scala
class DynamicObject private[chisel3] (val className: ClassType) extends HasId {
  // Get Property[ClassType] reference
  def getReference: Property[ClassType]
  
  // Unsafe field access - caller must ensure correctness
  def getField[T](name: String)(implicit tpe: PropertyType[T]): Property[tpe.Type]
}
```

Creation patterns:

1. **Direct instantiation:** `Class.unsafeGetDynamicObject(className)`
2. **From Class definition:** `DynamicObject(new MyClass { ... })`

**Sources:** [core/src/main/scala/chisel3/properties/Object.scala:14-96]()

### StaticObject

`StaticObject` represents a type-safe instantiation of a Class via the Definition/Instance API:

```scala
private[chisel3] class StaticObject(baseModule: BaseModule) extends HasId {
  def getReference: Property[ClassType]
  def getInstanceModule: BaseModule
}
```

Used with implicit conversions on `Instance[Class]`:

```scala
val definition = Definition(new MyClass)
val instance = Instance(definition)
val ref: Property[ClassType] = instance.getPropertyReference
```

**Sources:** [core/src/main/scala/chisel3/properties/Object.scala:98-117](), [core/src/main/scala/chisel3/properties/Class.scala:239-273]()

---

## Internal Representation

### IR Nodes

The internal FIRRTL IR uses several key nodes for properties:

```mermaid
graph TB
    subgraph "Literal Values"
        PropertyLit["PropertyLit[T, U]<br/>propertyType: PropertyTypeclass<br/>lit: U"]
    end
    
    subgraph "Expressions"
        PropExpr["PropExpr<br/>tpe: PropertyType<br/>op: PropPrimOp<br/>args: List[Arg]"]
        Node["Node(id: HasId)<br/>(reference to Property)"]
    end
    
    subgraph "Commands"
        PropAssign["PropAssign<br/>loc: Node<br/>exp: Arg"]
        DefObject["DefObject<br/>id: HasId<br/>className: String"]
    end
    
    subgraph "Components"
        DefClass["DefClass<br/>id: Class<br/>name: String<br/>ports: Seq[Port]<br/>block: Block"]
    end
    
    PropertyLit --> PropAssign
    PropExpr --> PropAssign
    Node --> PropAssign
    DefObject --> DefClass
    PropAssign --> DefClass
```

**Property IR Structure**

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/IR.scala:186-215](), [core/src/main/scala/chisel3/internal/firrtl/IR.scala:349-350](), [core/src/main/scala/chisel3/internal/firrtl/IR.scala:462](), [core/src/main/scala/chisel3/internal/firrtl/IR.scala:622]()

### FIRRTL Conversion

The conversion from Chisel IR to FIRRTL IR follows this flow:

```mermaid
graph LR
    subgraph "Chisel Space"
        PropValue["Property[T] value<br/>(user code)"]
        PropLit["PropertyLit[T, U]<br/>(Chisel IR)"]
        PropExprIR["PropExpr<br/>(Chisel IR)"]
    end
    
    subgraph "Converter"
        Conv["Converter.convert"]
        TypeConv["PropertyType.convert"]
    end
    
    subgraph "FIRRTL Space"
        FIRExpr["fir.Expression<br/>(IntegerPropertyLiteral,<br/>StringPropertyLiteral,<br/>etc.)"]
        FIRPropExpr["fir.PropExpr<br/>(with PropPrimOp)"]
        FIRStmt["fir.PropAssign<br/>(statement)"]
    end
    
    PropValue -->|"bind"| PropLit
    PropValue -->|"arithmetic"| PropExprIR
    
    PropLit --> Conv
    PropExprIR --> Conv
    Conv --> TypeConv
    TypeConv --> FIRExpr
    Conv --> FIRPropExpr
    
    FIRExpr --> FIRStmt
    FIRPropExpr --> FIRStmt
```

**Property Conversion Pipeline**

Key conversion methods:

- **`PropertyType.convert`**: Converts underlying value to `fir.Expression`
- **`Converter.convert(PropertyLit)`**: Delegates to `PropertyType.convert`
- **`Converter.convert(PropExpr)`**: Creates `fir.PropExpr` with args
- **`Converter.convertCommand(PropAssign)`**: Creates `fir.PropAssign`

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:82-128](), [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:179-182]()

### FIRRTL Serialization

Properties serialize to FIRRTL text format with distinct syntax:

| Chisel IR | FIRRTL Text | Example |
|-----------|-------------|---------|
| `PropertyLit(IntType, 42)` | `Integer(42)` | `propassign port, Integer(42)` |
| `PropertyLit(StringType, "foo")` | `String("foo")` | `propassign port, String("foo")` |
| `PropExpr(IntegerAddOp, [a, b])` | `integer_add(a, b)` | `propassign result, integer_add(x, y)` |
| `DefObject(obj, "ClassName")` | `object obj of ClassName` | `object myObj of MyClass` |
| `DefClass(cls, ports, block)` | `class ClassName : ...` | `class MyClass : ...` |

**Sources:** [firrtl/src/main/scala/firrtl/ir/IR.scala:258-286](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:113-121](), [core/src/main/scala/chisel3/internal/firrtl/Serializer.scala:149-151]()

---

## Code Entity Reference Table

| Entity | File | Purpose |
|--------|------|---------|
| `PropertyType[T]` | [Property.scala:23-45]() | Typeclass for valid property types |
| `Property[T]` | [Property.scala:207-343]() | Base sealed trait for all properties |
| `PropertyLit[T, U]` | [IR.scala:186-203]() | IR literal property value |
| `PropExpr` | [IR.scala:205-215]() | IR property expression |
| `PropAssign` | [IR.scala:462]() | IR property assignment command |
| `Class` | [Class.scala:24-103]() | Module-like property container |
| `ClassType` | [Class.scala:107-132]() | Type reference to a Class |
| `DefClass` | [IR.scala:622]() | IR Class component definition |
| `DynamicObject` | [Object.scala:33-96]() | Unsafe Class instantiation |
| `StaticObject` | [Object.scala:98-117]() | Type-safe Class instantiation |
| `DefObject` | [IR.scala:349]() | IR Object instantiation command |

**Sources:** [core/src/main/scala/chisel3/properties/Property.scala:1-456](), [core/src/main/scala/chisel3/properties/Class.scala:1-274](), [core/src/main/scala/chisel3/properties/Object.scala:1-118](), [core/src/main/scala/chisel3/internal/firrtl/IR.scala:1-638]()

---

# Page: Hierarchical Design

# Hierarchical Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala/chisel3/Aggregate.scala](core/src/main/scala/chisel3/Aggregate.scala)
- [core/src/main/scala/chisel3/Data.scala](core/src/main/scala/chisel3/Data.scala)
- [core/src/main/scala/chisel3/IO.scala](core/src/main/scala/chisel3/IO.scala)
- [core/src/main/scala/chisel3/Module.scala](core/src/main/scala/chisel3/Module.scala)
- [core/src/main/scala/chisel3/RawModule.scala](core/src/main/scala/chisel3/RawModule.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala)
- [core/src/main/scala/chisel3/experimental/package.scala](core/src/main/scala/chisel3/experimental/package.scala)
- [core/src/main/scala/chisel3/internal/BiConnect.scala](core/src/main/scala/chisel3/internal/BiConnect.scala)
- [core/src/main/scala/chisel3/internal/Binding.scala](core/src/main/scala/chisel3/internal/Binding.scala)
- [core/src/main/scala/chisel3/internal/Builder.scala](core/src/main/scala/chisel3/internal/Builder.scala)
- [core/src/main/scala/chisel3/internal/Error.scala](core/src/main/scala/chisel3/internal/Error.scala)
- [core/src/main/scala/chisel3/internal/MonoConnect.scala](core/src/main/scala/chisel3/internal/MonoConnect.scala)
- [src/main/scala/chisel3/stage/ChiselAnnotations.scala](src/main/scala/chisel3/stage/ChiselAnnotations.scala)
- [src/main/scala/chisel3/stage/ChiselOptions.scala](src/main/scala/chisel3/stage/ChiselOptions.scala)
- [src/main/scala/chisel3/stage/package.scala](src/main/scala/chisel3/stage/package.scala)
- [src/main/scala/chisel3/stage/phases/Elaborate.scala](src/main/scala/chisel3/stage/phases/Elaborate.scala)
- [src/main/scala/circt/stage/Shell.scala](src/main/scala/circt/stage/Shell.scala)
- [src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala](src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



This page documents Chisel's mechanisms for organizing hardware designs hierarchically, including the Definition/Instance system for reusable module definitions, module parent-child relationships, and patterns for hierarchical hardware reuse. For information about cross-module wiring utilities, see [Cross-Module References](#5.2). For information about Views, see page 5.4 (this page briefly mentions them in context).

## Module Hierarchy Fundamentals

### Module Parent-Child Relationships

Every Chisel module exists within a hierarchy tracked by the `Builder` context. When a module is instantiated, it automatically becomes a child of the currently elaborating module.

```mermaid
graph TB
    subgraph "Builder Context"
        Builder["Builder.currentModule<br/>Option[BaseModule]"]
    end
    
    subgraph "Module Hierarchy"
        Parent["Parent Module<br/>_parent = None"]
        Child1["Child Module 1<br/>_parent = Some(Parent)"]
        Child2["Child Module 2<br/>_parent = Some(Parent)"]
        GrandChild["GrandChild Module<br/>_parent = Some(Child1)"]
    end
    
    Builder -->|"tracks current"| Parent
    Parent -->|"contains"| Child1
    Parent -->|"contains"| Child2
    Child1 -->|"contains"| GrandChild
    
    Child1 -.->|"references"| Parent
    Child2 -.->|"references"| Parent
    GrandChild -.->|"references"| Child1
```

**Sources:** [core/src/main/scala/chisel3/internal/Builder.scala:116-122](), [core/src/main/scala/chisel3/internal/Builder.scala:696-702](), [core/src/main/scala/chisel3/internal/Builder.scala:710-712]()

The parent-child relationship is established through several mechanisms:

| Component | Location | Purpose |
|-----------|----------|---------|
| `HasId._parent` | [core/src/main/scala/chisel3/internal/Builder.scala:118-122]() | Stores the parent module reference for each hardware object |
| `Builder.currentModule` | [core/src/main/scala/chisel3/internal/Builder.scala:696-702]() | Tracks which module is currently being elaborated |
| `Builder.retrieveParent` | [core/src/main/scala/chisel3/internal/Builder.scala:710-712]() | Retrieves the parent of a module in a given context |

### BaseModule Hierarchy

All modules inherit from the `BaseModule` abstract class, which provides the foundation for hierarchical organization.

```mermaid
classDiagram
    class BaseModule {
        +_parent: Option[BaseModule]
        +_component: Option[Component]
        +definitionIdentifier: String
        +toTarget: ModuleTarget
        +toAbsoluteTarget: IsModule
        +_ids: ArrayBuffer[HasId]
    }
    
    class RawModule {
        +hasBody: Boolean
        +_body: Block
        +addCommand(c: Command)
        +getCommands: Seq[Command]
    }
    
    class Module {
        +clock: Clock
        +reset: Reset
        +implicitClock: Clock
        +implicitReset: Reset
    }
    
    class ExtModule {
        +params: Map[String, Param]
    }
    
    class BlackBox {
        +_io: Option[Record]
    }
    
    BaseModule <|-- RawModule
    RawModule <|-- Module
    BaseModule <|-- ExtModule
    ExtModule <|-- BlackBox
```

**Sources:** [core/src/main/scala/chisel3/experimental/package.scala:418-527](), [core/src/main/scala/chisel3/RawModule.scala:23-231](), [core/src/main/scala/chisel3/Module.scala:227-281]()

## Definition/Instance System

The Definition/Instance system provides a more explicit and powerful way to define reusable hardware modules compared to traditional `Module()` instantiation. This system is essential for hierarchical design patterns and separate compilation.

### Overview

```mermaid
graph LR
    Proto["Proto[A]<br/>(Original Module)"]
    Def["Definition[A]<br/>(Reusable Template)"]
    Inst1["Instance[A]<br/>(Clone 1)"]
    Inst2["Instance[A]<br/>(Clone 2)"]
    Inst3["Instance[A]<br/>(Clone 3)"]
    
    Proto -->|"Definition.apply"| Def
    Def -->|"Instance.apply"| Inst1
    Def -->|"Instance.apply"| Inst2
    Def -->|"Instance.apply"| Inst3
    
    Inst1 -.->|"references"| Def
    Inst2 -.->|"references"| Def
    Inst3 -.->|"references"| Def
```

**Sources:** [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:16-138](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:16-203]()

### Definition Class

A `Definition[A]` represents a reusable template for hardware modules marked with the `@instantiable` annotation.

**Key Characteristics:**
- Created via `Definition.apply()` which elaborates the module in a special context
- Stores the prototype (`proto`) module
- Can be instantiated multiple times without re-elaborating
- Enables separate compilation when paired with `ImportDefinitionAnnotation`

**Creation:**
```scala
// From Definition.scala:103-135
def apply[T <: BaseModule with IsInstantiable](
  proto: => T
)(implicit sourceInfo: SourceInfo): Definition[T]
```

The creation process:
1. Creates a `DynamicContext` with `inDefinition = true` [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:108-127]()
2. Elaborates the module using `Builder.build()` [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:128]()
3. Adds generated components and annotations to the current Builder [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:129-132]()
4. Returns the Definition wrapping the elaborated module [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:134]()

**Sources:** [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:24-65](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:103-135]()

### Instance Class

An `Instance[A]` represents a unique instantiation of a `Definition`.

**Key Characteristics:**
- Created via `Instance.apply(definition: Definition[T])`
- Each instance is a separate hardware module in the hierarchy
- Can access ports and internal signals through the `_lookup` method
- Maintains hierarchy information through `getInnerDataContext` and `getClonedParent`

**Instantiation Process:**
```mermaid
sequenceDiagram
    participant User
    participant Instance_apply
    participant Builder
    participant Module_do_pseudo_apply
    participant Clone
    
    User->>Instance_apply: Instance.apply(definition)
    Instance_apply->>Builder: Check if definition exists
    alt Definition not found
        Instance_apply->>Builder: Create ImportedDefinitionExtModule
    end
    Instance_apply->>Module_do_pseudo_apply: Create clone
    Module_do_pseudo_apply->>Clone: Instantiate ModuleClone/InstantiableClone
    Clone-->>Instance_apply: Return cloned instance
    Instance_apply-->>User: Return Instance[T]
```

**Sources:** [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:22-203](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:163-191]()

### Underlying Representation

Both `Definition` and `Instance` wrap an `Underlying[A]` type which can be either:

| Type | Description | Usage |
|------|-------------|-------|
| `Proto[A]` | The original prototype module | Used in Definition to store the elaborated template |
| `Clone[A]` | A cloned instance | Used in Instance to represent each instantiation |

```mermaid
graph TB
    Underlying["Underlying[A]<br/>(sealed trait)"]
    Proto["Proto[A]<br/>(case class)"]
    Clone["Clone[A]<br/>(case class)"]
    
    Underlying --> Proto
    Underlying --> Clone
    
    Proto -->|"contains"| ProtoModule["Original Module"]
    Clone -->|"contains"| CloneModule["ModuleClone or<br/>InstantiableClone"]
```

**Sources:** [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:24](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:22-44]()

### Import Definitions for Separate Compilation

The `ImportDefinitionAnnotation` enables separate compilation by importing module definitions from other compilation units.

**Workflow:**

```mermaid
graph TB
    subgraph "Compilation Unit 1"
        Def1["Definition[MyModule]"]
        Proto1["MyModule (proto)"]
        Def1 -.->|"wraps"| Proto1
    end
    
    subgraph "Compilation Unit 2"
        Import["ImportDefinitionAnnotation"]
        Inst1["Instance[MyModule]"]
        ExtMod["ImportedDefinitionExtModule"]
        
        Import -->|"provides"| ExtMod
        Inst1 -->|"references"| ExtMod
    end
    
    Def1 -.->|"exported to"| Import
```

**Key Components:**
- `ImportDefinitionAnnotation[T]` stores the definition and optional name override [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:143-147]()
- `ImportedDefinitionExtModule` emits as an ExtModule in FIRRTL [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:127-156]()
- `Builder.importedDefinitionMap` tracks name mappings [core/src/main/scala/chisel3/internal/Builder.scala:484-490]()

**Sources:** [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:143-147](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:127-156](), [core/src/main/scala/chisel3/internal/Builder.scala:482-510]()

## Hierarchy Navigation and Targeting

### Accessing Members with Lookupable

The Definition/Instance system uses the `Lookupable` typeclass to enable type-safe access to module members. This is primarily used internally by the `@public` macro.

**Mechanism:**
1. User marks fields with `@public` annotation
2. Macro generates `_lookup` calls [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:42-49]()
3. `Lookupable[B]` typeclass performs the actual lookup
4. Returns the corresponding member from the instance

**Sources:** [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:42-49](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:60-67]()

### Module Targeting

Modules and instances can be converted to FIRRTL targets for annotation purposes.

```mermaid
graph TB
    subgraph "Target Types"
        ModTarget["ModuleTarget<br/>(Circuit, Module)"]
        InstTarget["InstanceTarget<br/>(Circuit, Module, Instance)"]
        RefTarget["ReferenceTarget<br/>(Circuit, Module, Instance, Ref)"]
    end
    
    subgraph "Methods"
        toTarget["toTarget()<br/>Relative to parent"]
        toAbsTarget["toAbsoluteTarget()<br/>From circuit root"]
        toRelTarget["toRelativeTarget(root)<br/>From specified root"]
    end
    
    Module -->|"calls"| toTarget
    Module -->|"calls"| toAbsTarget
    Module -->|"calls"| toRelTarget
    
    toTarget --> ModTarget
    toAbsTarget --> InstTarget
    toRelTarget --> InstTarget
```

**Key Methods:**

| Method | Location | Purpose |
|--------|----------|---------|
| `toTarget` | [core/src/main/scala/chisel3/Data.scala:363-377]() | Returns target relative to parent module |
| `toAbsoluteTarget` | [core/src/main/scala/chisel3/Data.scala:379-387]() | Returns hierarchical path from circuit root |
| `toRelativeTarget` | [core/src/main/scala/chisel3/Data.scala:399-408]() | Returns path relative to specified root |

**Sources:** [core/src/main/scala/chisel3/Data.scala:349-429](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:69-94](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:78-118]()

### Parent Context Retrieval

Accessing the correct parent context is crucial for hierarchical operations, especially with views and clones.

**Context Methods:**

```mermaid
graph TB
    HasId["HasId"]
    Data["Data extends HasId"]
    Instance["Instance[A]"]
    
    HasId -->|"provides"| parent["_parent: Option[BaseModule]"]
    HasId -->|"provides"| reifyParent["reifyParent: BaseModule"]
    
    Data -->|"uses"| ViewParent["ViewParent (special marker)"]
    
    Instance -->|"provides"| getInnerCtx["getInnerDataContext()"]
    Instance -->|"provides"| getClonedParent["getClonedParent()"]
    
    parent -.->|"may be"| ViewParent
    reifyParent -.->|"resolves"| ViewParent
```

**Key Components:**
- `_parent` field stores the immediate parent [core/src/main/scala/chisel3/internal/Builder.scala:118-122]()
- `reifyParent` resolves view parents [core/src/main/scala/chisel3/internal/Builder.scala:309]()
- `getInnerDataContext` returns the module context for Data inside an Instance [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:30-36]()
- `getClonedParent` returns the parent of a cloned instance [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:39-44]()

**Sources:** [core/src/main/scala/chisel3/internal/Builder.scala:118-122](), [core/src/main/scala/chisel3/internal/Builder.scala:309](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:29-44]()

## Module Cloning and Reuse Patterns

### ModuleClone and InstantiableClone

The cloning infrastructure supports creating multiple instances without re-elaboration.

```mermaid
graph TB
    subgraph "Clone Types"
        ModuleClone["ModuleClone[T]<br/>(for BaseModule)"]
        InstClone["InstantiableClone[T]<br/>(for non-Module @instantiable)"]
        DefinitionClone["DefinitionClone[T]<br/>(special internal clone)"]
    end
    
    subgraph "Properties"
        Proto2["References prototype"]
        Context["Maintains hierarchy context"]
        Ports["Provides port access"]
    end
    
    ModuleClone --> Proto2
    ModuleClone --> Context
    ModuleClone --> Ports
    
    InstClone --> Proto2
    InstClone --> Context
    
    DefinitionClone --> Proto2
    DefinitionClone --> Context
```

**Clone Behavior:**
- Clones maintain a reference to the prototype module
- Each clone has its own `_parent` in the hierarchy
- Ports and internal signals are accessible through lookup mechanisms
- Clones share the same elaborated body but have separate instances in FIRRTL

**Sources:** [core/src/main/scala/chisel3/internal/Builder.scala:118-122](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:22-44](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:52-60]()

### CloneModuleAsRecord Pattern

For compatibility with older code, Chisel provides `CloneModuleAsRecord` which creates a Record containing all ports of a module.

**Usage Pattern:**
1. Creates a fake parent module (`ModuleClone`)
2. Generates a `ClonePorts` Record with all ports
3. Binds ports to the fake parent
4. Returns the Record for connection

**Components:**
- `BaseModule.cloneIORecord` performs the cloning [core/src/main/scala/chisel3/Module.scala:356-391]()
- `ClonePorts` is a special Record type [core/src/main/scala/chisel3/Module.scala:350-354]()
- Module ports are set up with correct directions [core/src/main/scala/chisel3/Module.scala:386-389]()

**Sources:** [core/src/main/scala/chisel3/Module.scala:350-391](), [core/src/main/scala/chisel3/experimental/package.scala:27-50]()

## Hierarchical Design Best Practices

### When to Use Definition/Instance

**Use Definition/Instance when:**
- You need to instantiate the same module multiple times with significant reuse
- You require separate compilation of module definitions
- You want explicit control over module instantiation timing
- You need to pass module definitions across compilation boundaries

**Use traditional Module() when:**
- Creating single-instance modules
- Building simple hierarchies
- Prototyping and experimentation

### Hierarchy Organization

```mermaid
graph TB
    Top["Top Module"]
    
    subgraph "Subsystem A"
        DefA["Definition[SubA]"]
        InstA1["Instance A1"]
        InstA2["Instance A2"]
    end
    
    subgraph "Subsystem B"
        DefB["Definition[SubB]"]
        InstB1["Instance B1"]
    end
    
    Top -->|"creates"| DefA
    Top -->|"creates"| DefB
    Top -->|"instantiates"| InstA1
    Top -->|"instantiates"| InstA2
    Top -->|"instantiates"| InstB1
    
    InstA1 -.->|"references"| DefA
    InstA2 -.->|"references"| DefA
    InstB1 -.->|"references"| DefB
```

**Recommended Patterns:**
1. **Define once, instantiate many**: Create `Definition` objects in parent modules, instantiate as needed
2. **Hierarchy depth**: Keep module hierarchy reasonably shallow (3-5 levels) for maintainability
3. **Use `@public` annotation**: Mark fields that need to be accessed from instances
4. **Naming conventions**: Use clear, hierarchical names that reflect the module structure

**Sources:** [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:68-138](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:77-203]()

### Hierarchical Connections

Connections in hierarchical designs must respect module boundaries and visibility rules checked by `MonoConnect.dataConnectContextCheck`.

**Valid Connection Patterns:**

| Source Location | Sink Location | Valid? | Notes |
|----------------|---------------|--------|-------|
| Current module | Current module | ✓ | Standard internal connection |
| Child module output | Current module | ✓ | Reading from child |
| Current module | Child module input | ✓ | Driving child input |
| Child 1 output | Child 2 input | ✓ | Through parent module |
| Child module | Parent of parent | ✗ | Violates hierarchy |

**Sources:** [core/src/main/scala/chisel3/internal/MonoConnect.scala:261-352](), [core/src/main/scala/chisel3/internal/BiConnect.scala:89-278]()

## Views in Hierarchical Context

Views provide alternative perspectives on hardware data within the hierarchy. A view is a `Data` that maps to one or more targets through a bidirectional mapping.

**Key Concepts:**
- Views maintain the hierarchy context through `ViewParent` marker
- `reifyTarget` and `reifySingleTarget` resolve views to underlying targets
- Views can participate in connections if they map to writable targets

**Hierarchy Interaction:**
- Views store `ViewParent` as their `_parent` [core/src/main/scala/chisel3/internal/Builder.scala:309]()
- `reifyParent` resolves to the actual parent module
- Connection checking considers view writability through `ViewWriteability`

For detailed information about Views, refer to the DataView documentation.

**Sources:** [core/src/main/scala/chisel3/internal/Builder.scala:303-310](), [core/src/main/scala/chisel3/Data.scala:303-309](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:104-107]()

---

# Page: Layer System

# Layer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [etc/circt.json](etc/circt.json)
- [lit/tests/Converter/Circuit.sc](lit/tests/Converter/Circuit.sc)
- [lit/tests/Converter/Debug.sc](lit/tests/Converter/Debug.sc)
- [lit/tests/Converter/Module.sc](lit/tests/Converter/Module.sc)
- [lit/tests/Property/Good.sc](lit/tests/Property/Good.sc)
- [lit/tests/SmokeTest.sc](lit/tests/SmokeTest.sc)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



The Layer system in Chisel provides a mechanism for organizing optional debug and verification logic within hardware designs. Layers allow designers to annotate signals and modules with hierarchical categories (such as debug, verification, or other custom groupings) that can be selectively enabled or disabled during elaboration and compilation.

For information about Probes themselves, see [Probes and Debug](#5.1). For cross-module references, see [Cross-Module References](#5.2).

## Purpose and Scope

Layers serve two primary purposes:
1. **Organization**: Group related debug/verification logic into named hierarchical categories
2. **Conditional Inclusion**: Enable/disable entire categories of logic based on compilation targets (e.g., include verification logic in simulation but exclude from synthesis)

Layers are primarily used in conjunction with `Probe` and `RWProbe` types to annotate observability signals, allowing tools to filter or process these signals based on their layer membership.

## Layer Association with Data Types

### ProbeInfo Structure

Layers are stored within the `ProbeInfo` structure that annotates `Data` objects. When a `Probe` or `RWProbe` is created, it can optionally be associated with a layer.

```mermaid
graph TB
    Data["Data (base type)"]
    ProbeInfo["ProbeInfo"]
    Layer["Layer reference"]
    Writeable["writeable: Boolean"]
    
    Data -->|"probeInfo: Option[ProbeInfo]"| ProbeInfo
    ProbeInfo -->|"color: Option[Layer]"| Layer
    ProbeInfo -->|contains| Writeable
    
    Layer -->|"fullName: String"| LayerName["Layer full hierarchical name"]
```

**Sources**: [core/src/main/scala/chisel3/Data.scala:374-481]()

The `ProbeInfo` structure contains:
- `writable`: Boolean indicating if this is a `Probe` (read-only) or `RWProbe` (read-write)
- `color`: Optional reference to a `Layer` object specifying the layer category

When a `Data` object with probe type modifier is converted to a string representation, the layer information is included in the format `Probe[LayerName]<DataType>` or `RWProbe[LayerName]<DataType>`.

**Sources**: [core/src/main/scala/chisel3/Data.scala:474-481]()

### Layer Annotation Example

```scala
// Conceptual usage (exact API may vary)
val debugSignal = IO(Output(Probe(UInt(8.W), layer = DebugLayer)))
val rwDebugPort = IO(Input(RWProbe(Bool(), layer = VerificationLayer)))
```

## Module Layer Context

### Enabled Layers in Modules

Each module tracks which layers are enabled within its context. This is stored in the `Builder` state and passed to the FIRRTL component during elaboration.

```mermaid
graph LR
    Module["RawModule/Module"]
    Builder["Builder.enabledLayers"]
    Component["DefModule component"]
    
    Module -->|"tracks during elaboration"| Builder
    Builder -->|"toSeq"| EnabledList["Seq[Layer]"]
    EnabledList -->|"passed to"| Component
    Component -->|"firrtl generation"| FIRRTL["FIRRTL IR with layer info"]
```

**Sources**: [core/src/main/scala/chisel3/Module.scala:189](), [core/src/main/scala/chisel3/RawModule.scala:189]()

During module generation, the current set of enabled layers is captured and stored in the `DefModule` component:

| Component Property | Type | Description |
|-------------------|------|-------------|
| `name` | String | Module name |
| `_isPublic` | Boolean | Module visibility |
| `enabledLayers` | Seq[Layer] | Currently enabled layers |
| `firrtlPorts` | Seq[Port] | Module ports |
| `_body` | Block | Module body |

**Sources**: [core/src/main/scala/chisel3/Module.scala:189](), [core/src/main/scala/chisel3/RawModule.scala:189]()

### Layer Registration

When instantiating a `Definition` that contains layers not yet known to the current elaboration context, those layers are automatically registered with the `Builder`:

```mermaid
graph TB
    Instance["Instance.apply"]
    Definition["Definition[T]"]
    Proto["definition.proto"]
    Layers["proto.layers"]
    AddLayer["layer.addLayer"]
    Builder["Builder (global state)"]
    
    Instance -->|"receives"| Definition
    Definition -->|"access"| Proto
    Proto -->|"foreach"| Layers
    Layers -->|"call"| AddLayer
    AddLayer -->|"registers with"| Builder
```

**Sources**: [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:194-197]()

This ensures that all layers referenced by instantiated modules are known to the compilation system, even when using the Definition/Instance API for hierarchical design reuse.

## Layer Hierarchy and Naming

Layers form a hierarchical namespace, where each layer has a `fullName` property representing its complete path in the hierarchy (e.g., `"Debug.SignalTrace"` or `"Verification.Assertions"`).

```mermaid
graph TD
    Root["Layer Namespace Root"]
    Debug["Debug"]
    Verify["Verification"]
    
    Debug1["Debug.SignalTrace"]
    Debug2["Debug.Waveforms"]
    Verify1["Verification.Assertions"]
    Verify2["Verification.Coverage"]
    
    Root --> Debug
    Root --> Verify
    Debug --> Debug1
    Debug --> Debug2
    Verify --> Verify1
    Verify --> Verify2
```

The hierarchical structure allows:
- **Scoped Enablement**: Enabling a parent layer can enable all child layers
- **Organized Namespacing**: Prevents naming conflicts for common layer purposes
- **Selective Filtering**: Tools can filter at various hierarchy levels

**Sources**: [core/src/main/scala/chisel3/Data.scala:479]()

## Integration with Binding System

Layers do not directly affect the binding system, but probed signals with layer annotations follow the same binding rules as regular `Probe` types. The layer information is metadata that travels with the `ProbeInfo` but does not change the fundamental binding or visibility rules.

| Binding Type | Layer Impact |
|--------------|--------------|
| `PortBinding` | Probe port can have layer annotation |
| `OpBinding` | Probe operation result can have layer annotation |
| `WireBinding` | Probe wire can have layer annotation |
| `ViewBinding` | View of probe preserves layer information |

**Sources**: [core/src/main/scala/chisel3/internal/Binding.scala:76-92]()

## FIRRTL Emission

When a module with layers is converted to FIRRTL, the enabled layers are included in the module definition. Similarly, when probe types with layers are emitted, their layer annotations are preserved in the FIRRTL representation.

```mermaid
graph LR
    ChiselModule["Chisel Module"]
    DefModule["DefModule component"]
    FIRRTLModule["FIRRTL Module"]
    
    ChiselModule -->|"generateComponent"| DefModule
    DefModule -->|"contains enabledLayers"| LayerSeq["Seq[Layer]"]
    LayerSeq -->|"serialized to"| FIRRTLModule
    FIRRTLModule -->|"layer annotations"| CIRCT["CIRCT processing"]
```

The FIRRTL serializer processes layer information and emits appropriate annotations or constructs that downstream tools (like firtool) can use to:
- Filter out layer-specific logic based on compilation flags
- Generate separate debug/verification collateral
- Optimize away disabled layers

**Sources**: [core/src/main/scala/chisel3/RawModule.scala:156-194]()

## Use Cases

### Debug Instrumentation

Layers are particularly useful for adding debug instrumentation that should only be present in simulation builds:

```scala
object DebugLayer extends Layer
object VerificationLayer extends Layer

class MyModule extends Module {
  val io = IO(new Bundle {
    val in = Input(UInt(8.W))
    val out = Output(UInt(8.W))
  })
  
  // Main logic
  io.out := io.in + 1.U
  
  // Debug probe - only included if DebugLayer is enabled
  val debugProbe = IO(Output(Probe(UInt(8.W), layer = DebugLayer)))
  define(debugProbe, ProbeValue(io.out))
}
```

### Verification Hooks

Layers can organize verification-specific logic:

```scala
// Verification layer for formal properties
object FormalLayer extends Layer

class VerifiedModule extends Module {
  // ... main design ...
  
  // Formal verification probe
  val formalCheck = IO(Output(Probe(Bool(), layer = FormalLayer)))
  define(formalCheck, ProbeValue(invariantProperty))
}
```

**Sources**: [core/src/main/scala/chisel3/Data.scala:474-481]()

## Summary

The Layer system provides:

| Feature | Description |
|---------|-------------|
| **Hierarchical Organization** | Named categories for grouping related logic |
| **Optional Inclusion** | Enable/disable categories at elaboration |
| **Probe Integration** | Associate observability signals with layers |
| **Module Context** | Track enabled layers per module |
| **FIRRTL Preservation** | Layer information flows through compilation |

Layers are a metadata mechanism that helps organize and conditionally include debug, verification, and other optional logic in Chisel designs without cluttering the main design description.

**Sources**: [core/src/main/scala/chisel3/Data.scala:374-481](), [core/src/main/scala/chisel3/Module.scala:15,189](), [core/src/main/scala/chisel3/RawModule.scala:189](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala:194-197]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala)
- [core/src/main/scala/chisel3/internal/Builder.scala](core/src/main/scala/chisel3/internal/Builder.scala)
- [core/src/main/scala/chisel3/internal/Error.scala](core/src/main/scala/chisel3/internal/Error.scala)
- [src/main/scala/chisel3/stage/ChiselAnnotations.scala](src/main/scala/chisel3/stage/ChiselAnnotations.scala)
- [src/main/scala/chisel3/stage/ChiselOptions.scala](src/main/scala/chisel3/stage/ChiselOptions.scala)
- [src/main/scala/chisel3/stage/package.scala](src/main/scala/chisel3/stage/package.scala)
- [src/main/scala/chisel3/stage/phases/Elaborate.scala](src/main/scala/chisel3/stage/phases/Elaborate.scala)
- [src/main/scala/circt/stage/Shell.scala](src/main/scala/circt/stage/Shell.scala)
- [src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala](src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala)

</details>



The Chisel Compilation Pipeline is responsible for transforming user-written Chisel hardware descriptions into target hardware description languages like Verilog or SystemVerilog. This document explains the internal compilation flow that occurs when a Chisel design is elaborated and compiled. For information about simulating Chisel designs, see [Simulation Framework](#6.1).

## Overall Compilation Flow

```mermaid
flowchart TD
    UserChisel["User Chisel Code"] --> Elaboration["Elaboration Phase"]
    Elaboration --> ChiselIR["Chisel IR"]
    ChiselIR --> Converter["Chisel to FIRRTL Converter"]
    Converter --> FIRRTLIR["FIRRTL IR"]
    FIRRTLIR --> ChiselStage["ChiselStage"]
    
    subgraph "CIRCT Pipeline"
        ChiselStage --> CIRCT["CIRCT Phase"]
        CIRCT --> |invokes| Firtool["firtool"]
        Firtool --> |runs| FIRRTLPasses["FIRRTL Passes"]
        FIRRTLPasses --> HWMLIR["HW Dialect (MLIR)"]
        HWMLIR --> Lowering["Verilog/SV Lowering"]
    end
    
    Lowering --> |generates| OutputFiles["Output Files"]
    OutputFiles --> VerilogFile["Verilog (.v)"]
    OutputFiles --> SystemVerilogFile["SystemVerilog (.sv)"]
    OutputFiles --> MLIRFile["MLIR Files (.mlir)"]
    OutputFiles --> Btor2File["Btor2 (.btor2)"]
```

Sources:
- [core/src/main/scala/chisel3/internal/firrtl/Converter.scala]()
- [src/main/scala/circt/stage/phases/CIRCT.scala]()
- [src/main/scala/circt/stage/ChiselStage.scala]()

The compilation pipeline consists of several key stages:

1. **Elaboration**: The user's Chisel code is executed to build an internal representation of the design
2. **Chisel IR**: An intermediate representation specific to Chisel is created during elaboration
3. **FIRRTL IR Conversion**: Chisel IR is converted to FIRRTL (Flexible Intermediate Representation for RTL)
4. **CIRCT Compilation**: The FIRRTL is passed to CIRCT (Circuit IR Compilers and Tools), which performs lowering transformations
5. **Output Generation**: Final Verilog, SystemVerilog, or other target formats are generated

## Elaboration and Chisel IR

During elaboration, user Chisel code is executed to construct an internal representation of the hardware design. This phase builds the Chisel IR which consists of modules, connections, and operations.

```mermaid
graph TD
    subgraph "Builder System"
        Builder["Builder"] --> |manages| GlobalState["GlobalState"]
        Builder --> |constructs| Circuit["Circuit"]
        Builder --> |manages| Namespaces["Namespaces"]
        GlobalState --> |tracks| CurrentModule["Current Module"]
        GlobalState --> |tracks| CurrentClock["Current Clock"]
        GlobalState --> |tracks| CurrentReset["Current Reset"]
    end
    
    subgraph "Chisel IR Structure"
        Circuit --> |contains| Components["Components"]
        Components --> Modules["Modules/DefModules"]
        Components --> BlackBoxes["BlackBoxes"]
        Modules --> |contain| Ports["Ports"]
        Modules --> |contain| Block["Block"]
        Block --> |contains| Commands["Commands"]
        Commands --> DefPrim["DefPrim"]
        Commands --> Connect["Connect"]
        Commands --> When["When"]
        Commands --> DefReg["DefReg"]
        Commands --> DefWire["DefWire"]
        Commands --> DefMemory["DefMemory"]
    end
```

The key classes involved in this phase are:

| Component | Role | Location |
|-----------|------|----------|
| `Builder` | Manages global state during elaboration | chisel3.internal |
| `Circuit` | Top-level container for the hardware design | chisel3.internal.firrtl.ir |
| `Component` | Base class for modules and black boxes | chisel3.internal.firrtl.ir |
| `DefModule` | Represents a Chisel module | chisel3.internal.firrtl.ir |
| `DefBlackBox` | Represents external black-boxed modules | chisel3.internal.firrtl.ir |
| `Block` | Container for commands | chisel3.internal.firrtl.ir |
| `Command` | Base class for module operations | chisel3.internal.firrtl.ir |

During elaboration, every hardware component (module, wire, register, etc.) is tracked by the Builder system and becomes part of the Chisel IR.

Sources:
- [core/src/main/scala/chisel3/internal/firrtl/IR.scala:419-587]()
- [core/src/main/scala/chisel3/internal/Binding.scala]()

## Chisel IR to FIRRTL IR Conversion

After elaboration, the Chisel IR is converted to FIRRTL IR to prepare for backend compilation. This process is handled by the `Converter` object, which contains methods to map each Chisel IR component to its FIRRTL IR equivalent.

```mermaid
graph TD
    subgraph "Chisel IR"
        ChiselCircuit["Circuit"]
        ChiselDefModule["DefModule"]
        ChiselPort["Port"]
        ChiselCommand["Command"]
        ChiselArg["Arg"]
        ChiselNode["Node"]
    end
    
    subgraph "Converter Methods"
        ConvertCircuit["convert(circuit)"]
        ConvertComponent["convert(component)"]
        ConvertPort["convert(port)"]
        ConvertCommand["convertCommand(cmd)"]
        ConvertArg["convert(arg)"]
        ExtractType["extractType(data)"]
    end
    
    subgraph "FIRRTL IR"
        FIRRTLCircuit["fir.Circuit"]
        FIRRTLModule["fir.Module"]
        FIRRTLPort["fir.Port"]
        FIRRTLStatement["fir.Statement"]
        FIRRTLExpression["fir.Expression"]
        FIRRTLType["fir.Type"]
    end
    
    ChiselCircuit --> ConvertCircuit --> FIRRTLCircuit
    ChiselDefModule --> ConvertComponent --> FIRRTLModule
    ChiselPort --> ConvertPort --> FIRRTLPort
    ChiselCommand --> ConvertCommand --> FIRRTLStatement
    ChiselArg --> ConvertArg --> FIRRTLExpression
    ChiselNode --> ExtractType --> FIRRTLType
```

The main conversion points are:

| Chisel IR | Converter Method | FIRRTL IR |
|-----------|------------------|-----------|
| `Circuit` | `convert(circuit)` | `fir.Circuit` |
| `Component` | `convert(component)` | `fir.DefModule` |
| `Port` | `convert(port)` | `fir.Port` |
| `Command` | `convertCommand(cmd)` | `fir.Statement` |
| `Arg` | `convert(arg)` | `fir.Expression` |
| `Data` | `extractType(data)` | `fir.Type` |

The conversion process handles special cases like:
- Type extraction and width calculation
- Property types and operations
- Black box parameters
- Memory ports
- Intrinsic expressions and statements

Sources:
- [core/src/main/scala/chisel3/internal/firrtl/Converter.scala]()
- [firrtl/src/main/scala/firrtl/ir/IR.scala]()

## CIRCT Integration

Once the FIRRTL IR is generated, it needs to be compiled to the target hardware description language. Chisel uses CIRCT (Circuit IR Compilers and Tools), which is built on MLIR (Multi-Level Intermediate Representation), to perform this compilation.

```mermaid
flowchart TD
    FIRRTLIR["FIRRTL IR"] --> |serialized to text| SerializedFIRRTL["Serialized FIRRTL"]
    SerializedFIRRTL --> CIRCTPhase["CIRCT Phase"]
    
    subgraph "CIRCT Configuration"
        FirtoolBinary["FirtoolBinaryPath"]
        CIRCTTarget["CIRCTTarget"]
        PreserveAggregate["PreserveAggregate"]
        SplitVerilog["SplitVerilog"]
        FirtoolOptions["FirtoolOptions"]
    end
    
    FirtoolBinary --> |configures| CIRCTPhase
    CIRCTTarget --> |configures| CIRCTPhase
    PreserveAggregate --> |configures| CIRCTPhase
    SplitVerilog --> |configures| CIRCTPhase
    FirtoolOptions --> |configures| CIRCTPhase
    
    CIRCTPhase --> |invokes| Firtool["firtool"]
    Firtool --> |processes| OutputFiles["Output Files"]
```

The `CIRCT` phase in `circt.stage.phases` manages:
1. Serialization of FIRRTL IR to text format
2. Configuration of firtool with appropriate options
3. Execution of firtool to generate output files
4. Processing and returning the results

The following targets are supported via the `CIRCTTarget` annotation:

| Target | Description | Output Format |
|--------|-------------|---------------|
| `CHIRRTL` | High-level FIRRTL (specification form) | Raw FIRRTL text |
| `FIRRTL` | FIRRTL dialect in MLIR | MLIR with FIRRTL dialect (.fir.mlir) |
| `HW` | Hardware dialect in MLIR | MLIR with HW dialect (.hw.mlir) |
| `Verilog` | Standard Verilog | Verilog code (.v) |
| `SystemVerilog` | SystemVerilog | SystemVerilog code (.sv) |
| `Btor2` | Format for formal verification | Btor2 file (.btor2) |

Key configuration options include:

| Annotation | Description |
|------------|-------------|
| `CIRCTTargetAnnotation` | Specifies output format |
| `PreserveAggregate` | Controls how aggregate types are handled (none, 1d-vec, vec, all) |
| `SplitVerilog` | Whether to generate one file per module |
| `FirtoolOption` | Additional options to pass to firtool |
| `FirtoolBinaryPath` | Path to firtool executable |

Sources:
- [src/main/scala/circt/stage/phases/CIRCT.scala:123-324]()
- [src/main/scala/circt/stage/Annotations.scala]()
- [src/main/scala/circt/stage/CIRCTOptions.scala]()

## ChiselStage API

`ChiselStage` provides a user-friendly API for compiling Chisel designs to various output formats. It manages the entire compilation pipeline, from elaboration to output generation.

```mermaid
graph TD
    ChiselStage["ChiselStage"] --> |extends| Stage["Stage"]
    ChiselStage --> |runs| PM["PhaseManager"]
    PM --> |executes| Phases["Phases"]
    
    Phases --> Elaborate["Elaborate"]
    Phases --> Convert["Convert"]
    Phases --> CIRCT["CIRCT"]
    
    ChiselStage$ ["ChiselStage$"] --> |provides| EmitMethods["Emit Methods"]
    EmitMethods --> EmitCHIRRTL["emitCHIRRTL()"]
    EmitMethods --> EmitFIRRTL["emitFIRRTLDialect()"]
    EmitMethods --> EmitHW["emitHWDialect()"]
    EmitMethods --> EmitVerilog["emitVerilog()"]
    EmitMethods --> EmitSystemVerilog["emitSystemVerilog()"]
    EmitMethods --> EmitBtor2["emitBtor2()"]
```

The `ChiselStage` object provides methods for different compilation targets:

```scala
// Elaboration only
val circuit = ChiselStage.elaborate(new MyModule)

// Compile to CHIRRTL
val chirrtl = ChiselStage.emitCHIRRTL(new MyModule)

// Compile to SystemVerilog
val sv = ChiselStage.emitSystemVerilog(new MyModule)

// Compile to SystemVerilog files (one per module)
ChiselStage.emitSystemVerilogFile(new MyModule)
```

These methods provide a convenient way to access the compilation pipeline without dealing with the underlying implementation details.

Sources:
- [src/main/scala/circt/stage/ChiselStage.scala:52-253]()

## FIRRTL Serialization

Before FIRRTL IR can be processed by CIRCT, it must be serialized to text format. This is handled by the `Serializer` class in the FIRRTL package.

```mermaid
graph TD
    FIRRTLCircuit["fir.Circuit"] --> |serialized by| Serializer["Serializer"]
    Serializer --> FIRRTLText["Serialized FIRRTL Text"]
    
    Serializer --> SerializeMethods["Serialization Methods"]
    SerializeMethods --> SerializeCircuit["serialize(circuit)"]
    SerializeMethods --> SerializeModule["serialize(module)"]
    SerializeMethods --> SerializeStatement["serialize(statement)"]
    SerializeMethods --> SerializeExpression["serialize(expression)"]
    SerializeMethods --> SerializeType["serialize(type)"]
```

The serializer handles:
- FIRRTL version header
- Circuit definition
- Module definitions with ports
- Statement serialization with proper indentation
- Expression serialization
- Type serialization
- Annotations serialization

The serialized FIRRTL text is then passed to firtool for processing.

Sources:
- [firrtl/src/main/scala/firrtl/ir/Serializer.scala:14-646]()

## Property System Integration

The Chisel compilation pipeline also handles properties, which represent non-hardware information in the design. Properties are processed similarly to hardware types but follow a separate conversion path.

```mermaid
graph TD
    Property["Property[T]"] --> |extends| Element["Element"]
    Property --> |has| PropertyType["PropertyType[T]"]
    PropertyType --> |provides| GetPropertyType["getPropertyType()"]
    PropertyType --> |provides| Convert["convert()"]
    
    Property --> |converted by| Converter["Converter"]
    Converter --> |produces| PropExpr["PropExpr"]
    PropExpr --> |serialized to| FIRRTLPropExpr["fir.PropExpr"]
```

Properties support various types:
- Basic types (`Int`, `Long`, `BigInt`, `Double`, `String`, `Boolean`)
- Sequence types (`Seq[T]` where `T` is a property type)
- Class types (for object-oriented property modeling)
- Path types (for references to hardware elements)

The property system allows designers to associate metadata and design intent with hardware components.

Sources:
- [core/src/main/scala/chisel3/properties/Property.scala]()
- [docs/src/explanations/properties.md]()
- [core/src/main/scala/chisel3/properties/Class.scala]()
- [core/src/main/scala/chisel3/properties/Object.scala]()

## Usage Examples

The compilation pipeline can be accessed through the `ChiselStage` API:

```scala
// Import necessary packages
import chisel3._
import circt.stage.ChiselStage

// Define a module
class MyCounter(width: Int) extends Module {
  val io = IO(new Bundle {
    val out = Output(UInt(width.W))
  })
  val count = RegInit(0.U(width.W))
  count := count + 1.U
  io.out := count
}

// Compile to SystemVerilog
val svCode = ChiselStage.emitSystemVerilog(new MyCounter(8))
println(svCode)

// Compile to files (one per module)
ChiselStage.emitSystemVerilogFile(new MyCounter(8))

// Compile with custom firtool options
val svWithOptions = ChiselStage.emitSystemVerilog(
  new MyCounter(8),
  Array.empty[String],
  Array("--lower-memories")
)
```

The compilation pipeline handles the entire process from elaboration to output generation, allowing users to focus on hardware design rather than compilation details.

Sources:
- [src/main/scala/circt/stage/ChiselStage.scala:194-227]()

---

# Page: Elaboration Process

# Elaboration Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala)
- [core/src/main/scala/chisel3/internal/Builder.scala](core/src/main/scala/chisel3/internal/Builder.scala)
- [core/src/main/scala/chisel3/internal/Error.scala](core/src/main/scala/chisel3/internal/Error.scala)
- [src/main/scala/chisel3/stage/ChiselAnnotations.scala](src/main/scala/chisel3/stage/ChiselAnnotations.scala)
- [src/main/scala/chisel3/stage/ChiselOptions.scala](src/main/scala/chisel3/stage/ChiselOptions.scala)
- [src/main/scala/chisel3/stage/package.scala](src/main/scala/chisel3/stage/package.scala)
- [src/main/scala/chisel3/stage/phases/Elaborate.scala](src/main/scala/chisel3/stage/phases/Elaborate.scala)
- [src/main/scala/circt/stage/Shell.scala](src/main/scala/circt/stage/Shell.scala)
- [src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala](src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala)

</details>



## Purpose and Scope

This document describes Chisel's elaboration process, which is the execution phase where user-written Scala code constructs an internal hardware graph representation. During elaboration, Chisel modules are instantiated, signals are created, connections are made, and the hardware structure is recorded into an intermediate representation (IR). This page focuses specifically on the elaboration engine itself—the `Builder` object, context management, naming, and error handling.

For information about the FIRRTL IR produced by elaboration, see [FIRRTL Generation](#6.3). For details about modules and their construction, see [Modules and IO](#3.3). For the overall compilation flow from user code to hardware, see [Overview](#1).

## Elaboration Overview

Elaboration is the process of executing user Chisel code to build a hardware circuit. When a user calls a generator function (e.g., `Module(new MyModule)`), the Chisel elaboration system tracks all hardware constructs created during execution and records them in an internal representation.

**Elaboration Flow**

```mermaid
graph TD
    UserGen["User Generator Function<br/>() => RawModule"]
    ChiselGen["ChiselGeneratorAnnotation"]
    ElabPhase["Elaborate Phase<br/>phases.Elaborate"]
    BuilderBuild["Builder.build()"]
    DynCtx["DynamicContext<br/>Per-elaboration state"]
    ModuleExec["Module Construction<br/>Execute user code"]
    RecordOps["Record Hardware Operations<br/>Wire, Reg, Connect, etc."]
    Circuit["ir.Circuit<br/>Internal IR"]
    ChiselCirc["ChiselCircuitAnnotation"]
    
    UserGen --> ChiselGen
    ChiselGen --> ElabPhase
    ElabPhase --> BuilderBuild
    BuilderBuild --> DynCtx
    DynCtx --> ModuleExec
    ModuleExec --> RecordOps
    RecordOps --> Circuit
    Circuit --> ChiselCirc
```

Sources: [src/main/scala/chisel3/stage/phases/Elaborate.scala:38-84](), [core/src/main/scala/chisel3/internal/Builder.scala:562-1148]()

The entry point is typically the `Elaborate` phase, which:
1. Extracts configuration from annotations into a `ChiselOptions` view
2. Creates a `DynamicContext` with elaboration configuration
3. Calls `Builder.build(Module(gen()), context)` to run elaboration
4. Returns a `ChiselCircuitAnnotation` containing the elaborated circuit

Sources: [src/main/scala/chisel3/stage/phases/Elaborate.scala:38-84]()

## Core Elaboration Components

### Builder Object

The `Builder` object is the global elaboration manager that provides access to all elaboration state. It uses a `DynamicVariable[Option[DynamicContext]]` to maintain thread-local, stack-based elaboration context.

**Builder Responsibilities:**
- **Context management**: Maintains the current `DynamicContext` via `dynamicContextVar`
- **Module tracking**: Provides access to `currentModule`, the module currently being elaborated
- **Namespace management**: Exposes `globalNamespace` and `globalIdentifierNamespace` for unique naming
- **Component collection**: Accumulates all `Component` instances in `components`
- **Command recording**: `pushCommand()` and `pushOp()` add hardware operations to the current module
- **Prefix stack**: Manages naming prefixes via `pushPrefix()` and `popPrefix()`
- **Context stacks**: Manages `whenStack`, `blockStack`, `layerStack` for control flow

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:562-1148]()

**Builder State Access Pattern**

```mermaid
graph TB
    subgraph "Thread-Local State"
        ChiselCtx["ChiselContext<br/>Thread-specific"]
        IdGen["IdGen<br/>Unique ID generator"]
        PrefixStack["prefixStack: Prefix<br/>Naming prefixes"]
        ViewNS["viewNamespace"]
    end
    
    subgraph "Dynamic Context (Stack-Based)"
        DynVar["dynamicContextVar<br/>DynamicVariable"]
        DynCtx["DynamicContext<br/>Current elaboration"]
        GlobalNS["globalNamespace"]
        Components["components: ArrayBuffer"]
        Annotations["annotations: ArrayBuffer"]
        Errors["errors: ErrorLog"]
        CurMod["currentModule: Option"]
    end
    
    subgraph "Builder Object API"
        BuilderAPI["Builder.currentModule<br/>Builder.components<br/>Builder.pushCommand()"]
    end
    
    ChiselCtx --> IdGen
    ChiselCtx --> PrefixStack
    ChiselCtx --> ViewNS
    
    DynVar --> DynCtx
    DynCtx --> GlobalNS
    DynCtx --> Components
    DynCtx --> Annotations
    DynCtx --> Errors
    DynCtx --> CurMod
    
    BuilderAPI --> DynVar
    BuilderAPI --> ChiselCtx
```

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:448-589]()

### DynamicContext

`DynamicContext` holds all mutable state for a single elaboration run. It is created at the start of elaboration and contains:

| Field | Type | Purpose |
|-------|------|---------|
| `annotationSeq` | `AnnotationSeq` | Input annotations (configuration, options) |
| `throwOnFirstError` | `Boolean` | Whether to immediately throw on first error |
| `useLegacyWidth` | `Boolean` | Legacy width behavior flag |
| `includeUtilMetadata` | `Boolean` | Include metadata for utilities like SRAM |
| `useSRAMBlackbox` | `Boolean` | Use blackbox implementation for SRAM |
| `warningFilters` | `Seq[WarningFilter]` | Filters for warning suppression/promotion |
| `sourceRoots` | `Seq[File]` | Root directories for source file lookup |
| `defaultNamespace` | `Option[Namespace]` | Initial namespace for name uniquification |
| `loggerOptions` | `LoggerOptions` | Logging configuration |
| `definitions` | `ArrayBuffer[Definition[_]]` | Definitions created during elaboration |
| `contextCache` | `BuilderContextCache` | Cache for builder contexts |
| `layerMap` | `Map[layer.Layer, layer.Layer]` | Layer remapping |
| `inlineTestIncluder` | `InlineTestIncluder` | Configuration for inline test inclusion |
| `suppressSourceInfo` | `Boolean` | Whether to suppress source info in output |

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:465-559]()

Additional mutable state within `DynamicContext`:

| Field | Type | Purpose |
|-------|------|---------|
| `components` | `ArrayBuffer[Component]` | All hardware components (modules, blackboxes) |
| `annotations` | `ArrayBuffer[() => Seq[Annotation]]` | Annotation generators |
| `layers` | `LinkedHashSet[layer.Layer]` | All layers referenced |
| `options` | `LinkedHashSet[choice.Case]` | All option cases referenced |
| `domains` | `LinkedHashSet[domain.Domain]` | All domains referenced |
| `currentModule` | `Option[BaseModule]` | Currently elaborating module |
| `unnamedViews` | `ArrayBuffer[Data]` | Views requiring renaming |
| `whenStack` | `List[WhenContext]` | Stack of when/elsewhen contexts |
| `blockStack` | `List[Block]` | Stack of blocks (when, layer) |
| `currentClock` | `Option[Delayed[Clock]]` | Current implicit clock |
| `currentReset` | `Option[Delayed[Reset]]` | Current implicit reset |
| `enabledLayers` | `LinkedHashSet[layer.Layer]` | Currently enabled layers |
| `layerStack` | `List[layer.Layer]` | Stack of layer contexts |
| `errors` | `ErrorLog` | Error and warning accumulator |
| `namingStack` | `NamingStack` | Naming context stack |
| `inDefinition` | `Boolean` | Whether elaborating a Definition |

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:531-559]()

### ChiselContext

`ChiselContext` is thread-local state that persists across multiple elaborations in the same thread. It is maintained separately from `DynamicContext` because it should not be reset between elaborations.

| Field | Type | Purpose |
|-------|------|---------|
| `idGen` | `IdGen` | Generates unique IDs across all elaborations |
| `prefixStack` | `Prefix` | Current naming prefix stack |
| `viewNamespace` | `Namespace` | Namespace for view renaming |
| `modulePrefixStack` | `List[(String, Boolean)]` | Module-level prefixes |

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:448-462](), [core/src/main/scala/chisel3/internal/Builder.scala:584-592]()

## Naming System

During elaboration, all hardware elements must receive unique names. Chisel's naming system has three main components: `Namespace`, `IdGen`, and `HasId`.

**Naming System Architecture**

```mermaid
graph TB
    subgraph "HasId Trait"
        HasIdTrait["HasId<br/>Base trait for nameable objects"]
        SuggestName["suggestName()<br/>User-provided name hint"]
        AutoSeed["autoSeed()<br/>Compiler-provided seed"]
        ForceName["forceName()<br/>Assign unique name"]
        SeedOpt["seedOpt: Option[String]<br/>Name seed"]
        NamingPrefix["naming_prefix: Prefix<br/>Prefix stack"]
        IdField["_id: Long<br/>Unique ID"]
        RefField["_ref: Option[Arg]<br/>FIRRTL reference"]
    end
    
    subgraph "Namespace Class"
        NamespaceClass["Namespace<br/>Name uniquification"]
        NamesMap["names: HashMap[String, Long]<br/>Compressed name tracking"]
        NameMethod["name()<br/>Get unique name"]
        ContainsMethod["contains()<br/>Check if name exists"]
        RenameMethod["rename()<br/>Add suffix for uniqueness"]
    end
    
    subgraph "IdGen Class"
        IdGenClass["IdGen<br/>Unique ID generator"]
        Counter["counter: Long<br/>Monotonic counter"]
        NextMethod["next(): Long<br/>Get next ID"]
    end
    
    SuggestName --> SeedOpt
    AutoSeed --> SeedOpt
    SeedOpt --> ForceName
    NamingPrefix --> ForceName
    ForceName --> NameMethod
    NameMethod --> RefField
    
    IdGenClass --> Counter
    NextMethod --> IdField
```

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:31-98](), [core/src/main/scala/chisel3/internal/Builder.scala:107-114](), [core/src/main/scala/chisel3/internal/Builder.scala:116-347]()

### Namespace

The `Namespace` class ensures name uniqueness by tracking used names and adding numeric suffixes when conflicts occur. It uses a compressed storage scheme: instead of storing every generated name (e.g., `foo_1`, `foo_2`, `foo_3`), it only stores the base name `foo` with a counter value `4`, indicating the next available index.

**Namespace Operations:**
- **`name(elem: String)`**: Returns a unique name for `elem`, adding `_N` suffix if needed
- **`contains(elem: String)`**: Checks if a name is already in use
- **`rename(n: String, index: Long)`**: Internal method to generate `n_index` format names

The algorithm handles collisions carefully. If you request name `foo_2` but the namespace already has `foo` with counter `1`, it recognizes the conflict and returns `foo_2_1`.

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:31-98]()

### IdGen

`IdGen` is a simple monotonic counter that assigns a unique `Long` ID to every hardware object. Each object created during elaboration calls `Builder.idGen.next` to get its ID.

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:107-114]()

### HasId Trait

`HasId` is mixed into all hardware objects (Data, MemBase, BaseModule) and provides:

1. **Unique identification**: Each object gets a unique `_id` from `IdGen`
2. **Name seeding**: 
   - **`suggestName(seed: String)`**: User provides explicit name (highest priority)
   - **`autoSeed(seed: String)`**: Compiler plugin provides name from val binding (lower priority)
3. **Parent tracking**: `_parent` field links object to containing module
4. **Reference assignment**: `_ref` field stores FIRRTL reference after name resolution
5. **Naming prefix**: Captures `Builder.getPrefix` at creation time for hierarchical naming

**Naming Precedence:**
1. `suggestName()` - User-provided, takes precedence, cannot be overridden
2. `autoSeed()` - Compiler-provided, can be overridden by `suggestName()`
3. Default seed passed to `forceName()` - Used if no seed provided

**Name Computation:**
```scala
// From HasId._computeName
def _computeName(defaultSeed: Option[String]): Option[String] = {
  seedOpt
    .orElse(defaultSeed)
    .map(name => buildName(name, naming_prefix.reverse))
}
```

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:116-347]()

## Elaboration Execution Flow

**Step-by-Step Elaboration Process**

```mermaid
graph TD
    Start["Elaborate Phase Invoked"]
    CreateCtx["Create DynamicContext<br/>with configuration"]
    SetDynVar["Builder.dynamicContextVar.withValue(ctx)"]
    ModuleWrap["Module.apply(gen())"]
    PrepModule["Set readyForModuleConstr = true"]
    ConstructModule["Invoke gen() constructor"]
    SetCurMod["Builder.currentModule = module"]
    UserCode["Execute user module body"]
    RecordComponent["Add module to components"]
    RecordCommands["Commands added via pushCommand()"]
    PopModule["Clear currentModule"]
    BuildCircuit["Builder.build returns Circuit"]
    Checkpoint["ErrorLog.checkpoint()"]
    Return["Return ChiselCircuitAnnotation"]
    
    Start --> CreateCtx
    CreateCtx --> SetDynVar
    SetDynVar --> ModuleWrap
    ModuleWrap --> PrepModule
    PrepModule --> ConstructModule
    ConstructModule --> SetCurMod
    SetCurMod --> UserCode
    UserCode --> RecordComponent
    UserCode --> RecordCommands
    RecordCommands --> PopModule
    PopModule --> BuildCircuit
    BuildCircuit --> Checkpoint
    Checkpoint --> Return
```

Sources: [src/main/scala/chisel3/stage/phases/Elaborate.scala:38-84](), [core/src/main/scala/chisel3/internal/Builder.scala:1042-1148]()

### 1. Context Creation

The `Elaborate` phase creates a `DynamicContext` with configuration from annotations:

```scala
val context = new DynamicContext(
  annotations,                        // Input annotations
  chiselOptions.throwOnFirstError,    // Error handling mode
  chiselOptions.useLegacyWidth,       // Width behavior
  chiselOptions.includeUtilMetadata,  // Metadata inclusion
  chiselOptions.useSRAMBlackbox,      // SRAM implementation
  chiselOptions.warningFilters,       // Warning configuration
  chiselOptions.sourceRoots,          // Source file roots
  None,                               // No default namespace
  loggerOptions,                      // Logger configuration
  ArrayBuffer[Definition[_]](),       // Definitions accumulator
  BuilderContextCache.empty,          // Context cache
  chiselOptions.layerMap,             // Layer remapping
  chiselOptions.inlineTestIncluder,   // Test inclusion rules
  chiselOptions.suppressSourceInfo    // Source info suppression
)
```

Sources: [src/main/scala/chisel3/stage/phases/Elaborate.scala:43-59]()

### 2. Builder.build() Invocation

`Builder.build()` is the core elaboration method. It:
1. Sets the `dynamicContextVar` to make the context active
2. Calls `Module(gen())` which invokes the user's generator function
3. Collects all components, annotations, and IR
4. Returns a tuple of `(ElaboratedCircuit, Module)`

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:1042-1148]()

### 3. Module Construction

When `Module.apply(proto)` is called:
1. Sets `readyForModuleConstr = true` to signal module construction is allowed
2. Invokes the module's constructor, which executes user code
3. During construction:
   - Sets `Builder.currentModule = this`
   - User code creates wires, registers, submodules, connections
   - Each hardware operation calls `Builder.pushCommand()` to record it
4. After construction:
   - Module is added to `Builder.components`
   - Ports are named via `forceName()`
   - `currentModule` is cleared

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:868-876]()

### 4. Command Recording

Every hardware operation (Wire, Reg, Connect, etc.) calls `Builder.pushCommand()` or `Builder.pushOp()`:

```scala
// From Builder.scala
def pushCommand[T <: Command](c: T): T = {
  forcedUserModule.addCommand(c)
  c
}

def pushOp[T <: Data](cmd: DefPrim[T]): T = {
  cmd.id.bind(OpBinding(forcedUserModule, currentBlock))
  pushCommand(cmd).id
}
```

Commands are added to the current module's command buffer, creating the sequential ordering of operations.

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:868-876]()

## Context Stack Management

During elaboration, Chisel maintains several stacks to track nested contexts:

**Context Stacks**

```mermaid
graph TB
    subgraph "whenStack"
        WhenCtx1["WhenContext<br/>when(cond)"]
        WhenCtx2["WhenContext<br/>elsewhen(cond2)"]
        WhenCtx3["WhenContext<br/>otherwise"]
    end
    
    subgraph "blockStack"
        Block1["Block<br/>WhenBlock"]
        Block2["Block<br/>LayerBlock"]
    end
    
    subgraph "layerStack"
        Layer1["layer.Layer.root"]
        Layer2["MyLayer"]
        Layer3["MyLayer.Nested"]
    end
    
    subgraph "prefixStack"
        Prefix1["myModule"]
        Prefix2["subBlock"]
        Prefix3["signal"]
    end
    
    WhenCtx1 --> WhenCtx2
    WhenCtx2 --> WhenCtx3
    Block1 --> Block2
    Layer1 --> Layer2
    Layer2 --> Layer3
    Prefix1 --> Prefix2
    Prefix2 --> Prefix3
```

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:544-552]()

### whenStack

Tracks nested `when`, `elsewhen`, and `otherwise` blocks. Each entry is a `WhenContext` that records the condition and determines where commands should be placed.

- **Push**: When entering a `when` block via `Builder.pushWhen()`
- **Pop**: When exiting via `Builder.popWhen()`
- **Access**: `Builder.whenStack` returns current stack

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:544](), [core/src/main/scala/chisel3/internal/Builder.scala:749-764]()

### blockStack

Tracks all block contexts including `when` blocks and layer blocks. Used to determine where commands are added.

- **Push**: `Builder.pushBlock()` when entering any block
- **Pop**: `Builder.popBlock()` when exiting
- **Current**: `Builder.currentBlock` returns top of stack

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:545](), [core/src/main/scala/chisel3/internal/Builder.scala:766-785]()

### layerStack

Tracks layer nesting for debug and verification hierarchy. Always starts with `layer.Layer.root` as the base.

- **Push**: When entering a layer block
- **Pop**: When exiting
- **Access**: `Builder.layerStack`

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:552](), [core/src/main/scala/chisel3/internal/Builder.scala:839-842]()

### prefixStack

Tracks naming prefixes for hierarchical signal naming. When creating hardware within a scope, the prefix stack is captured and used to build qualified names.

- **Push**: `Builder.pushPrefix(name)` adds a prefix level
- **Pop**: `Builder.popPrefix()` removes top prefix
- **Access**: `Builder.getPrefix` returns current prefix list

Sources: [core/src/main/scala/chisel3/internal/Builder.scala:453](), [core/src/main/scala/chisel3/internal/Builder.scala:618-694]()

## Error Handling

Elaboration errors and warnings are managed by the `ErrorLog` class, which accumulates all issues and reports them at the end of elaboration.

**Error Handling Flow**

```mermaid
graph TD
    HWOp["Hardware Operation<br/>Wire, Reg, Connect"]
    Error["Error Detected<br/>Builder.error()"]
    LogErr["ErrorLog.error()"]
    ThrowCheck{"throwOnFirstError?"}
    ImmThrow["Throw immediately"]
    Accumulate["Accumulate in errors buffer"]
    Continue["Continue elaboration"]
    BuildDone["Builder.build completes"]
    Checkpoint["ErrorLog.checkpoint()"]
    HasErrors{"Has fatal errors?"}
    ThrowAll["Throw Errors exception"]
    Success["Return ElaboratedCircuit"]
    
    HWOp --> Error
    Error --> LogErr
    LogErr --> ThrowCheck
    ThrowCheck -->|Yes| ImmThrow
    ThrowCheck -->|No| Accumulate
    Accumulate --> Continue
    Continue --> BuildDone
    BuildDone --> Checkpoint
    Checkpoint --> HasErrors
    HasErrors -->|Yes| ThrowAll
    HasErrors -->|No| Success
```

Sources: [core/src/main/scala/chisel3/internal/Error.scala:279-418]()

### ErrorLog Class

The `ErrorLog` class tracks errors, warnings, and deprecations during elaboration:

| Field | Type | Purpose |
|-------|------|---------|
| `warningFilters` | `Seq[WarningFilter]` | Filters to suppress/promote warnings |
| `sourceRoots` | `Seq[File]` | Root directories for source lookup |
| `throwOnFirstError` | `Boolean` | Whether to throw immediately |
| `errors` | `LinkedHashSet[ErrorEntry]` | Accumulated errors/warnings |
| `deprecations` | `LinkedHashMap[(String, String), Int]` | Deprecation messages with counts |

**Error Recording:**
- **`error(msg: String, si: SourceInfo)`**: Records a fatal error
- **`warning(warning: Warning)`**: Records a warning (subject to filtering)
- **`deprecated(msg: String, location: Option[String])`**: Records deprecation

**Checkpoint:**
At the end of elaboration, `ErrorLog.checkpoint(logger)` is called to:
1. Print all deprecations with counts
2. Print all errors and warnings
3. Throw `Errors` exception if any fatal errors occurred
4. Clear warnings if no fatal errors (they've been reported)

Sources: [core/src/main/scala/chisel3/internal/Error.scala:279-418]()

### Warning Filters

Warning filters allow fine-grained control over warnings. Each filter specifies:
- **Source pattern**: Glob pattern matching source file (optional)
- **Warning ID**: Specific warning ID to match (optional)
- **Action**: `Suppress`, `Warn`, or `Error`

Filters are applied in order, with the first matching filter determining the action. If no filter matches, the default action is `Warn`.

Sources: [core/src/main/scala/chisel3/internal/Error.scala:120-237]()

## Definitions vs. Full Elaboration

Chisel supports two elaboration modes: full elaboration (for top-level circuits) and Definition elaboration (for reusable components).

**Full Elaboration:**
- `inDefinition = false` in `DynamicContext`
- Uses shared `globalNamespace` from outer context (if any) or creates new one
- All components added to shared `Builder.components`
- Result is a complete circuit ready for FIRRTL conversion

**Definition Elaboration:**
- `inDefinition = true` in `DynamicContext`
- Creates fresh `DynamicContext` with fresh namespace
- Components accumulated separately
- Result is a `Definition[T]` that can be instantiated multiple times
- After elaboration, components are merged into the parent context

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:97-135](), [core/src/main/scala/chisel3/internal/Builder.scala:557-558]()

**Definition Elaboration Process**

```mermaid
graph TD
    DefApply["Definition.apply(proto)"]
    CaptureCtx["Capture parent context"]
    NewCtx["Create new DynamicContext<br/>inDefinition = true"]
    FreshNS["Fresh globalNamespace"]
    BuildModule["Builder.build(Module(proto))"]
    ElabModule["Elaborate module"]
    AccumComp["Accumulate components locally"]
    MergeBack["Merge components/annotations<br/>to parent context"]
    ReturnDef["Return Definition[T]"]
    
    DefApply --> CaptureCtx
    CaptureCtx --> NewCtx
    NewCtx --> FreshNS
    FreshNS --> BuildModule
    BuildModule --> ElabModule
    ElabModule --> AccumComp
    AccumComp --> MergeBack
    MergeBack --> ReturnDef
```

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:97-135]()

When creating a `Definition`:
1. Captures parent `DynamicContext` via `Builder.captureContext()`
2. Creates new `DynamicContext` with `inDefinition = true`
3. Passes parent's `globalNamespace` as starting point to ensure names don't conflict
4. Calls `Builder.build(Module(proto), dynamicContext)`
5. After elaboration, merges components and annotations back to parent:
   ```scala
   Builder.components ++= ir._circuit.components
   Builder.annotations ++= ir._circuit.annotations
   Builder.layers ++= dynamicContext.layers
   Builder.options ++= dynamicContext.options
   ```

Sources: [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:108-134]()

## Configuration Options

Elaboration behavior is controlled by various options passed through `DynamicContext`:

| Option | Type | Purpose | Default |
|--------|------|---------|---------|
| `throwOnFirstError` | Boolean | Stop elaboration on first error | false |
| `useLegacyWidth` | Boolean | Use pre-7.0 width inference bugs | false |
| `includeUtilMetadata` | Boolean | Include metadata for chisel3.util components | false |
| `useSRAMBlackbox` | Boolean | Use blackbox for SRAM instead of concrete impl | false |
| `warningFilters` | Seq[WarningFilter] | Control warning behavior | empty |
| `sourceRoots` | Seq[File] | Directories for source file lookup in errors | empty |
| `layerMap` | Map[Layer, Layer] | Remap layers from one to another | empty |
| `suppressSourceInfo` | Boolean | Omit source info from FIRRTL output | false |

Sources: [src/main/scala/chisel3/stage/ChiselOptions.scala:11-58](), [core/src/main/scala/chisel3/internal/Builder.scala:465-480]()

These options are typically set via command-line arguments or annotations:
- `--throw-on-first-error` → `ThrowOnFirstErrorAnnotation`
- `--use-legacy-width` → `UseLegacyWidthBehavior`
- `--warn-conf <filter>` → `WarningConfigurationAnnotation`
- `--source-root <dir>` → `SourceRootAnnotation`
- `--remap-layer <old>,<new>` → `RemapLayer`
- `--no-source-info` → `SuppressSourceInfoAnnotation`

Sources: [src/main/scala/chisel3/stage/ChiselAnnotations.scala:34-637]()

---

# Page: Binding System

# Binding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala/chisel3/Aggregate.scala](core/src/main/scala/chisel3/Aggregate.scala)
- [core/src/main/scala/chisel3/Data.scala](core/src/main/scala/chisel3/Data.scala)
- [core/src/main/scala/chisel3/IO.scala](core/src/main/scala/chisel3/IO.scala)
- [core/src/main/scala/chisel3/Module.scala](core/src/main/scala/chisel3/Module.scala)
- [core/src/main/scala/chisel3/RawModule.scala](core/src/main/scala/chisel3/RawModule.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Instance.scala)
- [core/src/main/scala/chisel3/experimental/package.scala](core/src/main/scala/chisel3/experimental/package.scala)
- [core/src/main/scala/chisel3/internal/BiConnect.scala](core/src/main/scala/chisel3/internal/BiConnect.scala)
- [core/src/main/scala/chisel3/internal/Binding.scala](core/src/main/scala/chisel3/internal/Binding.scala)
- [core/src/main/scala/chisel3/internal/Builder.scala](core/src/main/scala/chisel3/internal/Builder.scala)
- [core/src/main/scala/chisel3/internal/Error.scala](core/src/main/scala/chisel3/internal/Error.scala)
- [core/src/main/scala/chisel3/internal/MonoConnect.scala](core/src/main/scala/chisel3/internal/MonoConnect.scala)
- [src/main/scala/chisel3/stage/ChiselAnnotations.scala](src/main/scala/chisel3/stage/ChiselAnnotations.scala)
- [src/main/scala/chisel3/stage/ChiselOptions.scala](src/main/scala/chisel3/stage/ChiselOptions.scala)
- [src/main/scala/chisel3/stage/package.scala](src/main/scala/chisel3/stage/package.scala)
- [src/main/scala/chisel3/stage/phases/Elaborate.scala](src/main/scala/chisel3/stage/phases/Elaborate.scala)
- [src/main/scala/circt/stage/Shell.scala](src/main/scala/circt/stage/Shell.scala)
- [src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala](src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala)
- [src/test/scala/chiselTests/BundleSpec.scala](src/test/scala/chiselTests/BundleSpec.scala)

</details>



## Purpose and Scope

The binding system tracks the location and properties of `Data` nodes within the hardware graph during elaboration. Each `Data` instance receives a `Binding` that encodes:

1. **Location**: which `BaseModule` contains this `Data`
2. **Type**: the hardware construct this represents (port, wire, register, operation result, literal, etc.)
3. **Constraints**: whether the `Data` can be read, written, or both, and from which contexts

This information enables Chisel to validate connections, enforce visibility rules, and generate correct FIRRTL. The binding system is distinct from the type system—while types describe what kind of hardware a `Data` represents (UInt, Bundle, etc.), bindings describe where and how that hardware exists in the design hierarchy.

For information about the elaboration process that creates these bindings, see [Elaboration Process](#6.1). For how bindings enable connection validation, see [Connections and Operations](#3.4).

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:1-300](), [core/src/main/scala/chisel3/Data.scala:420-450]()

## Binding Hierarchy

```mermaid
classDiagram
    class Binding {
        <<trait>>
        +location: Option[BaseModule]
    }
    
    class TopBinding {
        <<trait>>
    }
    
    class UnconstrainedBinding {
        <<trait>>
        +location: Option[BaseModule] = None
    }
    
    class ConstrainedBinding {
        <<trait>>
        +enclosure: BaseModule
        +location: Option[BaseModule] = Some(enclosure)
    }
    
    class ReadOnlyBinding {
        <<trait>>
    }
    
    class BlockBinding {
        <<trait>>
        +parentBlock: Option[Block]
    }
    
    class PortBinding {
        +enclosure: BaseModule
    }
    
    class WireBinding {
        +enclosure: RawModule
        +parentBlock: Option[Block]
    }
    
    class RegBinding {
        +enclosure: RawModule
        +parentBlock: Option[Block]
    }
    
    class OpBinding {
        +enclosure: RawModule
        +parentBlock: Option[Block]
    }
    
    class ElementLitBinding {
        +litArg: LitArg
    }
    
    class ChildBinding {
        +parent: Data
    }
    
    class DynamicIndexBinding {
        +vec: Vec[_]
    }
    
    class ViewBinding {
        +target: Data
        +writable: ViewWriteability
    }
    
    Binding <|-- TopBinding
    Binding <|-- ChildBinding
    Binding <|-- DynamicIndexBinding
    Binding <|-- ViewBinding
    
    TopBinding <|-- UnconstrainedBinding
    TopBinding <|-- ConstrainedBinding
    TopBinding <|-- ReadOnlyBinding
    TopBinding <|-- BlockBinding
    
    UnconstrainedBinding <|.. ElementLitBinding
    UnconstrainedBinding <|.. DontCareBinding
    
    ConstrainedBinding <|.. PortBinding
    ConstrainedBinding <|.. WireBinding
    ConstrainedBinding <|.. RegBinding
    ConstrainedBinding <|.. OpBinding
    
    ReadOnlyBinding <|.. ElementLitBinding
    ReadOnlyBinding <|.. OpBinding
    
    BlockBinding <|.. WireBinding
    BlockBinding <|.. RegBinding
    BlockBinding <|.. OpBinding
```

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:12-88]()

## Core Binding Types

### TopBinding Types

`TopBinding` represents the actual hardware location and properties of a `Data`. All `Data` instances eventually resolve to a `TopBinding` through their binding chain.

| Binding Class | Constrained | Read-Only | Location | Purpose |
|---------------|-------------|-----------|----------|---------|
| `PortBinding` | Yes | No | `enclosure: BaseModule` | Module I/O port |
| `WireBinding` | Yes | No | `enclosure: RawModule` | Wire declaration |
| `RegBinding` | Yes | No | `enclosure: RawModule` | Register |
| `OpBinding` | Yes | Yes | `enclosure: RawModule` | Result of hardware operation |
| `MemoryPortBinding` | Yes | No | `enclosure: RawModule` | Memory port access |
| `ElementLitBinding` | No | Yes | None | Literal value |
| `DontCareBinding` | No | No | None | DontCare assignment |

**Constrained** bindings can only be accessed from specific module contexts. **Unconstrained** bindings (literals, DontCare) can be read from anywhere.

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:54-88]()

### Indirect Binding Types

Some bindings are not `TopBinding` themselves but reference other `Data` that have `TopBinding`:

#### ChildBinding

`ChildBinding` marks fields within aggregate types (Bundle, Vec). When a Bundle or Vec is bound, its fields receive `ChildBinding(parent)`. Connection validation and location queries recursively resolve through the parent chain to find the `TopBinding`.

```scala
case class ChildBinding(parent: Data) extends Binding {
  def location: Option[BaseModule] = parent.topBindingOpt.flatMap(_.location)
}
```

**Example:** If `io` is a Bundle with `PortBinding`, then `io.field` has `ChildBinding(io)`. Calling `io.field.topBindingOpt` returns `Some(PortBinding(...))`.

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:121-125](), [core/src/main/scala/chisel3/Data.scala:445-450]()

#### DynamicIndexBinding

`DynamicIndexBinding` marks the result of dynamic indexing into a Vec (e.g., `vec(idx)` where `idx` is hardware). The binding references the source Vec, and visibility/connection rules defer to the Vec's binding.

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:133-137](), [core/src/main/scala/chisel3/Aggregate.scala:361-424]()

#### ViewBinding

`ViewBinding` supports DataView, marking `Data` that is a view of other `Data`. The binding stores the target and a `ViewWriteability` that determines if the view can be written. View resolution is complex and deferred to the DataView system.

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:139-158]()

## The Binding Process

```mermaid
graph TD
    A["User calls IO(new Bundle...)"] --> B["Builder.currentModule points to current Module"]
    B --> C["Data.bind(PortBinding(currentModule))"]
    C --> D["Store binding in Data._bindingVar"]
    D --> E["Set direction based on specifiedDirection and parent context"]
    E --> F["For aggregates: recursively bind children"]
    F --> G["Children get ChildBinding(parent)"]
    G --> H["Module._ids += this Data"]
    H --> I["Data now has location and can be connected"]
```

**Sources:** [core/src/main/scala/chisel3/Data.scala:428-433](), [core/src/main/scala/chisel3/Data.scala:459-469](), [core/src/main/scala/chisel3/Aggregate.scala:245-260]()

### Binding Assignment During Elaboration

Bindings are assigned when hardware constructs are created:

| Construct | Creation Point | Binding Assignment |
|-----------|----------------|-------------------|
| Module I/O | `IO(...)` call | `bindIoInPlace` → `PortBinding(module)` |
| Wire | `Wire(...)` call | `Builder.pushOp` or explicit bind → `WireBinding(module, block)` |
| Register | `Reg(...)` call | Explicit bind → `RegBinding(module, block)` |
| Operation result | Arithmetic, logic ops | `Builder.pushOp` → `OpBinding(module, block)` |
| Literal | `.U`, `.S`, `.B` | Immediate → `ElementLitBinding(litArg)` |
| Memory port | `mem(...)` | Explicit bind → `MemoryPortBinding(module, block)` |

**Sources:** [core/src/main/scala/chisel3/IO.scala:25-64](), [core/src/main/scala/chisel3/internal/Builder.scala:868-876](), [core/src/main/scala/chisel3/Module.scala:618-647]()

### Aggregate Binding Recursion

When an aggregate (Bundle or Vec) is bound, the binding recursively propagates to children:

1. **Aggregate receives TopBinding**: e.g., `PortBinding(module)`
2. **Children receive ChildBinding**: Each field/element gets `ChildBinding(aggregate)`
3. **Direction resolution**: Aggregate computes its `ActualDirection` from children's directions
4. **Nested aggregates**: Process repeats recursively for bundles-of-bundles, vecs-of-bundles, etc.

**Example Vec binding from code:**

```scala
private[chisel3] def bind(target: Binding, parentDirection: SpecifiedDirection): Unit = {
  this.maybeAddToParentIds(target)
  binding = target
  
  val resolvedDirection = SpecifiedDirection.fromParent(parentDirection, specifiedDirection)
  sample_element.bind(SampleElementBinding(this), resolvedDirection)
  val childBinding = ChildBinding(this)
  for (child <- elementsIterator) {
    child.bind(childBinding, resolvedDirection)
  }
  
  direction = ActualDirection.fromChildren(Set(sample_element.direction), resolvedDirection)
    .getOrElse(ActualDirection.Empty)
}
```

**Sources:** [core/src/main/scala/chisel3/Aggregate.scala:245-260]()

## Connection Validation with Bindings

The binding system enables MonoConnect and BiConnect to validate that connections are legal based on module hierarchy and directionality.

```mermaid
graph TD
    A["sink := source"] --> B["MonoConnect.connect(...)"]
    B --> C["Extract topBinding from sink and source"]
    C --> D["Get location from bindings"]
    D --> E{"Binding types and locations compatible?"}
    E -->|Yes| F["Check ActualDirection compatibility"]
    E -->|No| G["Throw UnwritableSinkException or UnreadableSourceException"]
    F --> H{"Direction allows connection?"}
    H -->|Yes| I["Emit Connect command"]
    H -->|No| G
```

**Sources:** [core/src/main/scala/chisel3/internal/MonoConnect.scala:115-254]()

### Connection Rules Based on Binding

The `dataConnectContextCheck` function uses bindings to determine if a connection is valid:

**Rule 1: Same module connections**
- If `sink_mod == source_mod == context_mod`, connection allowed unless sink is an Input port

**Rule 2: Sink in context, source in child**
- Sink must not be Input (or must be Bidirectional)
- Source must be Output port

**Rule 3: Source in context, sink in child**
- Sink must be Input port (or Bidirectional)

**Rule 4: Both in children of context**
- Both must be ports
- Sink must be Input (or Bidirectional)

These rules prevent:
- Writing to module inputs from within the module
- Reading undriven signals
- Cross-module connections that violate hierarchy

**Sources:** [core/src/main/scala/chisel3/internal/MonoConnect.scala:261-352]()

### BindingDirection

A helper type `BindingDirection` simplifies direction checking for elements:

```scala
sealed abstract class BindingDirection
object BindingDirection {
  case object Internal extends BindingDirection  // Wire, Reg, Op
  case object Output extends BindingDirection    // Output port
  case object Input extends BindingDirection     // Input port
  
  def from(binding: TopBinding, direction: ActualDirection): BindingDirection
}
```

This distinguishes "Input port" from "internal wire" even though both might have `ActualDirection.Input`.

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:14-45]()

## Special Cases and Advanced Bindings

### Block Visibility

`BlockBinding` tracks which `Block` contains a `Data`. This enforces scoping rules—`Data` created within a `when` block cannot escape that block:

```scala
def checkBlockVisibility(x: Data): Option[SourceInfo] = {
  def visible(b: Block) = Builder.blockStack.contains(b)
  x.topBinding match {
    case bb: BlockBinding => bb.parentBlock.collect { 
      case b: Block if !visible(b) => b.sourceInfo 
    }
    case _ => None
  }
}
```

If `checkBlockVisibility` returns `Some(sourceInfo)`, the `Data` has escaped its block and connection is illegal.

**Sources:** [core/src/main/scala/chisel3/internal/MonoConnect.scala:84-102](), [core/src/main/scala/chisel3/internal/Binding.scala:70-72]()

### SecretPortBinding

`SecretPortBinding` is used by BoringUtils to drill ports through module boundaries without normal visibility restrictions. These ports are created after module elaboration and bypass normal connection validation:

```scala
case class SecretPortBinding(enclosure: BaseModule) extends ConstrainedBinding
```

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:79](), [core/src/main/scala/chisel3/RawModule.scala:196-225]()

### CrossModuleBinding

`CrossModuleBinding` marks Data used in cross-module references, typically through reflection APIs or hierarchical access patterns. These have special handling in instance naming:

```scala
case class CrossModuleBinding() extends TopBinding {
  def location = None
}
```

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:95-97]()

### Memory Type Bindings

Memories use specialized bindings that don't fully participate in the normal `TopBinding` system:

- `MemTypeBinding[T]`: Marks the type information for a memory
- `FirrtlMemTypeBinding`: Legacy FIRRTL memory types

These return `None` from `topBindingOpt` because memories are not directly connectable—only their ports are.

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:112-119](), [core/src/main/scala/chisel3/Data.scala:445-450]()

## Binding Storage and Access

### Storage in Data

Each `Data` instance stores its binding in a nullable field for memory efficiency:

```scala
private var _bindingVar: Binding = null
private def _binding: Option[Binding] = Option(_bindingVar)
protected[chisel3] def binding: Option[Binding] = _binding

protected def binding_=(target: Binding): Unit = {
  if (_binding.isDefined) {
    throw RebindingException(s"Attempted reassignment of binding to $this")
  }
  _bindingVar = target
}
```

Attempting to rebind throws an exception—bindings are immutable once set.

**Sources:** [core/src/main/scala/chisel3/Data.scala:424-433]()

### TopBinding Resolution

`topBindingOpt` recursively traverses the binding chain to find the root `TopBinding`:

```scala
private[chisel3] def topBindingOpt: Option[TopBinding] = _binding.flatMap {
  case ChildBinding(parent) => parent.topBindingOpt
  case bindingVal: TopBinding => Some(bindingVal)
  case SampleElementBinding(parent) => parent.topBindingOpt
  case (_: MemTypeBinding[_] | _: FirrtlMemTypeBinding) => None
}
```

This allows aggregate fields to report their true binding despite having `ChildBinding` locally.

**Sources:** [core/src/main/scala/chisel3/Data.scala:445-450]()

### Has Binding Check

The `isSynthesizable` method checks if Data represents actual hardware (has a binding that's not just a sample element):

```scala
private[chisel3] final def isSynthesizable: Boolean = _binding.map {
  case ChildBinding(parent) => parent.isSynthesizable
  case _: TopBinding => true
  case (_: SampleElementBinding[_] | _: MemTypeBinding[_] | _: FirrtlMemTypeBinding) => false
}.getOrElse(false)
```

This distinguishes hardware from type templates.

**Sources:** [core/src/main/scala/chisel3/Data.scala:439-443]()

## Summary

The binding system provides the foundation for Chisel's connection validation and FIRRTL emission by tracking:

1. **Location**: Each `Data` knows which `BaseModule` contains it
2. **Type**: Ports, wires, registers, operations, and literals have distinct bindings
3. **Constraints**: Read-only bindings prevent writes; constrained bindings enforce visibility
4. **Hierarchy**: Aggregates use `ChildBinding` to delegate to their container's binding

During elaboration, as `IO`, `Wire`, `Reg`, and other constructs are created, the appropriate binding is assigned. Later, when connections are made with `:=` or `<>`, MonoConnect and BiConnect use these bindings to validate the connection is legal based on module hierarchy, port directions, and visibility rules.

**Sources:** [core/src/main/scala/chisel3/internal/Binding.scala:1-300](), [core/src/main/scala/chisel3/Data.scala:420-550](), [core/src/main/scala/chisel3/internal/MonoConnect.scala:42-352]()

---

# Page: FIRRTL Generation

# FIRRTL Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/scala/chisel3/SimLog.scala](core/src/main/scala/chisel3/SimLog.scala)
- [core/src/main/scala/chisel3/internal/firrtl/Converter.scala](core/src/main/scala/chisel3/internal/firrtl/Converter.scala)
- [core/src/main/scala/chisel3/internal/firrtl/IR.scala](core/src/main/scala/chisel3/internal/firrtl/IR.scala)
- [core/src/main/scala/chisel3/internal/firrtl/Serializer.scala](core/src/main/scala/chisel3/internal/firrtl/Serializer.scala)
- [core/src/main/scala/chisel3/properties/Class.scala](core/src/main/scala/chisel3/properties/Class.scala)
- [core/src/main/scala/chisel3/properties/Object.scala](core/src/main/scala/chisel3/properties/Object.scala)
- [core/src/main/scala/chisel3/properties/Property.scala](core/src/main/scala/chisel3/properties/Property.scala)
- [docs/src/explanations/properties.md](docs/src/explanations/properties.md)
- [firrtl/src/main/scala/firrtl/ir/IR.scala](firrtl/src/main/scala/firrtl/ir/IR.scala)
- [firrtl/src/main/scala/firrtl/ir/Serializer.scala](firrtl/src/main/scala/firrtl/ir/Serializer.scala)
- [firrtl/src/test/scala/firrtlTests/ExtModuleTests.scala](firrtl/src/test/scala/firrtlTests/ExtModuleTests.scala)
- [firrtl/src/test/scala/firrtlTests/SerializerSpec.scala](firrtl/src/test/scala/firrtlTests/SerializerSpec.scala)
- [src/test/scala-2/chiselTests/SimLogSpec.scala](src/test/scala-2/chiselTests/SimLogSpec.scala)

</details>



This page documents how Chisel generates FIRRTL (Flexible Intermediate Representation for RTL) from elaborated designs. It covers the three-phase transformation process: Chisel's internal IR representation, conversion to standard FIRRTL IR, and serialization to textual FIRRTL format.

For information about the elaboration process that precedes FIRRTL generation, see [Elaboration Process](#6.1). For information about how the generated FIRRTL is processed by CIRCT, see [CIRCT Integration](#6.4).

## Overview

FIRRTL generation occurs in three distinct phases after elaboration completes:

```mermaid
graph LR
    subgraph "Phase 1: Internal IR"
        ChiselIR["Chisel IR<br/>ir.Circuit<br/>ir.Component<br/>ir.Command"]
    end
    
    subgraph "Phase 2: Conversion"
        Converter["Converter.convert<br/>Type extraction<br/>Expression conversion"]
    end
    
    subgraph "Phase 3: Serialization"
        FIRRTLIR["FIRRTL IR<br/>fir.Circuit<br/>fir.DefModule<br/>fir.Statement"]
        Serializer["Serializer.serialize<br/>Text generation"]
        FIRRTLText["FIRRTL Text<br/>.fir file"]
    end
    
    ChiselIR --> Converter
    Converter --> FIRRTLIR
    FIRRTLIR --> Serializer
    Serializer --> FIRRTLText
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/IR.scala:1-637](), [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:1-559](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:1-715]()

## Chisel Internal IR Structure

The Chisel internal IR is built during elaboration and represents the complete hardware design in an intermediate form optimized for Chisel-specific operations before conversion to standard FIRRTL.

### IR Hierarchy

```mermaid
graph TB
    Circuit["ir.Circuit<br/>Top-level container"]
    Component["ir.Component<br/>Module-like units"]
    DefModule["ir.DefModule"]
    DefBlackBox["ir.DefBlackBox"]
    DefClass["ir.DefClass"]
    DefIntrinsicModule["ir.DefIntrinsicModule"]
    
    Block["ir.Block<br/>Command container"]
    Command["ir.Command<br/>Base for operations"]
    
    Definition["ir.Definition<br/>Declarations"]
    Connect["ir.Connect"]
    When["ir.When"]
    
    DefWire["ir.DefWire"]
    DefReg["ir.DefReg"]
    DefRegInit["ir.DefRegInit"]
    DefMemory["ir.DefMemory"]
    DefInstance["ir.DefInstance"]
    DefPrim["ir.DefPrim"]
    
    Circuit --> Component
    Component --> DefModule
    Component --> DefBlackBox
    Component --> DefClass
    Component --> DefIntrinsicModule
    
    DefModule --> Block
    Block --> Command
    
    Command --> Definition
    Command --> Connect
    Command --> When
    
    Definition --> DefWire
    Definition --> DefReg
    Definition --> DefRegInit
    Definition --> DefMemory
    Definition --> DefInstance
    Definition --> DefPrim
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/IR.scala:552-636](), [core/src/main/scala/chisel3/internal/firrtl/IR.scala:293-546]()

### Key IR Types

| Type | Purpose | Key Fields |
|------|---------|------------|
| `ir.Circuit` | Top-level design container | `name`, `components`, `annotations`, `layers` |
| `ir.DefModule` | Hardware module | `id`, `name`, `ports`, `block` |
| `ir.DefClass` | Property class | `id`, `name`, `ports`, `block` |
| `ir.Block` | Sequence of commands | `_commands`, `_secretCommands` |
| `ir.Port` | Module port | `id`, `dir`, `associations`, `sourceInfo` |

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/IR.scala:624-636](), [core/src/main/scala/chisel3/internal/firrtl/IR.scala:561-622]()

### Args and References

The IR uses `Arg` types to represent references to hardware elements:

```mermaid
graph TB
    Arg["ir.Arg<br/>Base reference type"]
    
    Node["ir.Node<br/>HasId reference"]
    Ref["ir.Ref<br/>Named reference"]
    ModuleIO["ir.ModuleIO<br/>Port reference"]
    
    Slot["ir.Slot<br/>Bundle field"]
    Index["ir.Index<br/>Vec element"]
    LitIndex["ir.LitIndex<br/>Static Vec index"]
    
    ULit["ir.ULit<br/>UInt literal"]
    SLit["ir.SLit<br/>SInt literal"]
    PropertyLit["ir.PropertyLit<br/>Property literal"]
    
    ProbeExpr["ir.ProbeExpr"]
    RWProbeExpr["ir.RWProbeExpr"]
    ProbeRead["ir.ProbeRead"]
    
    PrimExpr["ir.PrimExpr<br/>Primitive operation"]
    PropExpr["ir.PropExpr<br/>Property operation"]
    
    Arg --> Node
    Arg --> Ref
    Arg --> ModuleIO
    Arg --> Slot
    Arg --> Index
    Arg --> LitIndex
    Arg --> ULit
    Arg --> SLit
    Arg --> PropertyLit
    Arg --> ProbeExpr
    Arg --> RWProbeExpr
    Arg --> ProbeRead
    Arg --> PrimExpr
    Arg --> PropExpr
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/IR.scala:73-292]()

## Converter: Chisel IR to FIRRTL IR

The `Converter` object transforms Chisel's internal IR into standard FIRRTL IR. This is the core translation layer that maps Chisel-specific constructs to their FIRRTL equivalents.

### Conversion Flow

```mermaid
graph TB
    convertCircuit["Converter.convert(circuit)"]
    convertComponent["convert(component)"]
    convertBlock["convert(block)"]
    convertCommand["convertCommand(cmd)"]
    convertArg["convert(arg)"]
    extractType["extractType(data)"]
    
    convertCircuit --> convertComponent
    convertComponent --> convertBlock
    convertBlock --> convertCommand
    convertCommand --> convertArg
    convertCommand --> extractType
    
    subgraph "Type Extraction"
        extractType --> checkProbe["Check probe/const"]
        checkProbe --> handleAggregate["Handle Vec/Bundle"]
        handleAggregate --> firType["fir.Type"]
    end
    
    subgraph "Expression Conversion"
        convertArg --> handleLiterals["ULit/SLit/PropertyLit"]
        handleLiterals --> handleRefs["Node/Ref/ModuleIO"]
        handleRefs --> handleAccess["Slot/Index"]
        handleAccess --> handleProbes["ProbeExpr/ProbeRead"]
        handleProbes --> firExpr["fir.Expression"]
    end
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:526-558](), [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:82-128](), [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:349-410]()

### Command to Statement Mapping

The converter maps Chisel commands to FIRRTL statements:

| Chisel Command | FIRRTL Statement | Conversion Details |
|----------------|------------------|-------------------|
| `DefWire` | `fir.DefWire` | Extracts type from Data |
| `DefReg` | `fir.DefRegister` | Includes clock argument |
| `DefRegInit` | `fir.DefRegisterWithReset` | Includes clock, reset, init |
| `Connect` | `fir.Connect` | Converts location and expression |
| `PropAssign` | `fir.PropAssign` | Property assignment |
| `When` | `fir.Conditionally` | Converts predicate and branches |
| `DefInstance` | `fir.DefInstance` | References module name |
| `DefMemory` | `firrtl.CDefMemory` | Converts to combinational memory |
| `DefSeqMemory` | `firrtl.CDefMemory` | Converts to sequential memory |
| `FirrtlMemory` | `fir.DefMemory` | Full memory specification |

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:131-292]()

### Type Extraction

Type extraction handles the conversion of Chisel `Data` types to FIRRTL types, accounting for special cases:

```scala
// Key aspects from Converter.scala:349-410
def extractType(
  baseType: Data,
  clearDir: Boolean,
  info: SourceInfo,
  checkProbe: Boolean,
  checkConst: Boolean,
  typeAliases: Seq[String]
): fir.Type
```

Special handling includes:
- **Probe types**: Wrapped in `fir.ProbeType` or `fir.RWProbeType`
- **Const types**: Wrapped in `fir.ConstType`
- **Aggregate types**: Recursively convert Vec and Bundle fields
- **Type aliases**: Direct emission of `fir.AliasType` for annotated types
- **Direction clearing**: Removes directions for nested fields when parent has explicit direction

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:349-410]()

### Expression Conversion

Expression conversion handles the translation of Chisel Args to FIRRTL Expressions:

```mermaid
graph LR
    subgraph "Literals"
        ULit["ir.ULit"] --> UIntLiteral["fir.UIntLiteral"]
        SLit["ir.SLit"] --> SIntLiteral["fir.SIntLiteral"]
        PropertyLit["ir.PropertyLit"] --> PropLit["Property-specific<br/>fir.Expression"]
    end
    
    subgraph "References"
        Node["ir.Node"] --> Reference["fir.Reference"]
        ModuleIO["ir.ModuleIO"] --> ModIORef["fir.Reference or<br/>fir.SubField"]
    end
    
    subgraph "Access"
        Slot["ir.Slot"] --> SubField["fir.SubField"]
        LitIndex["ir.LitIndex"] --> SubIndex["fir.SubIndex"]
        Index["ir.Index"] --> SubAccess["fir.SubIndex or<br/>fir.SubAccess"]
    end
    
    subgraph "Probes"
        ProbeExpr["ir.ProbeExpr"] --> ProbeExpFir["fir.ProbeExpr"]
        RWProbeExpr["ir.RWProbeExpr"] --> RWProbeExpFir["fir.RWProbeExpr"]
        ProbeRead["ir.ProbeRead"] --> ProbeReadFir["fir.ProbeRead"]
    end
    
    subgraph "Operations"
        PrimExpr["ir.PrimExpr"] --> DoPrim["fir.DoPrim or<br/>fir.Mux"]
        PropExpr["ir.PropExpr"] --> PropExpFir["fir.PropExpr"]
    end
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:82-128]()

### Property Type Conversion

Properties require special handling during conversion:

```mermaid
graph TB
    PropertyLit["ir.PropertyLit[T, U]"]
    PropertyType["PropertyType typeclass"]
    convert["tpe.convert(lit, ctx, info)"]
    
    IntProp["Int → fir.IntegerPropertyLiteral"]
    LongProp["Long → fir.IntegerPropertyLiteral"]
    BigIntProp["BigInt → fir.IntegerPropertyLiteral"]
    DoubleProp["Double → fir.DoublePropertyLiteral"]
    StringProp["String → fir.StringPropertyLiteral"]
    BoolProp["Boolean → fir.BooleanPropertyLiteral"]
    PathProp["Path → fir.PathPropertyLiteral"]
    SeqProp["Seq[A] → fir.SequencePropertyValue"]
    
    PropertyLit --> PropertyType
    PropertyType --> convert
    convert --> IntProp
    convert --> LongProp
    convert --> BigIntProp
    convert --> DoubleProp
    convert --> StringProp
    convert --> BoolProp
    convert --> PathProp
    convert --> SeqProp
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:115](), [core/src/main/scala/chisel3/properties/Property.scala:17-205]()

## Serializer: FIRRTL IR to Text

The serializer transforms FIRRTL IR into textual FIRRTL format that can be consumed by firtool and other FIRRTL tools.

### Serialization Architecture

There are two serializer implementations:

| Serializer | Location | Purpose |
|------------|----------|---------|
| Legacy Serializer | `firrtl/src/main/scala/firrtl/ir/Serializer.scala` | Deprecated FIRRTL compiler serializer |
| Chisel Serializer | `core/src/main/scala/chisel3/internal/firrtl/Serializer.scala` | Active Chisel FIRRTL serializer |

Both implement lazy serialization for large circuits using Scala iterators.

**Sources:** [firrtl/src/main/scala/firrtl/ir/Serializer.scala:1-715](), [core/src/main/scala/chisel3/internal/firrtl/Serializer.scala:1-688]()

### Lazy Serialization Strategy

To handle large circuits that may exceed JVM string limits (2 GiB), the serializer uses lazy evaluation:

```mermaid
graph LR
    Circuit["fir.Circuit"]
    lazily["Serializer.lazily()"]
    Iterator["Iterator[String]"]
    buffer["Buffer chunks"]
    emit["Emit when full"]
    
    Circuit --> lazily
    lazily --> Iterator
    Iterator --> buffer
    buffer --> emit
    
    subgraph "Chunk Generation"
        emit --> StmtsSerializer["StmtsSerializer"]
        StmtsSerializer --> FlatStmtsIterator["FlatStmtsIterator"]
        FlatStmtsIterator --> bufferSize["bufferSize = 2048"]
    end
```

**Sources:** [firrtl/src/main/scala/firrtl/ir/Serializer.scala:58-75](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:203-259]()

### Statement Serialization

The serializer handles special cases for control flow structures:

```mermaid
graph TB
    Statement["fir.Statement"]
    
    Simple["Simple Statements<br/>DefWire, Connect, etc."]
    Conditionally["fir.Conditionally<br/>(when blocks)"]
    LayerBlock["fir.LayerBlock"]
    Block["fir.Block"]
    
    Statement --> Simple
    Statement --> Conditionally
    Statement --> LayerBlock
    Statement --> Block
    
    Conditionally --> WhenBegin["WhenBegin<br/>pseudo-statement"]
    WhenBegin --> ifBody["Serialize if body<br/>(indent++)"]
    ifBody --> AltBegin["AltBegin<br/>pseudo-statement"]
    AltBegin --> elseBody["Serialize else body<br/>(indent++)"]
    elseBody --> WhenEnd["WhenEnd<br/>pseudo-statement<br/>(indent--)"]
    
    LayerBlock --> LayerBegin["LayerBlockBegin"]
    LayerBegin --> layerBody["Serialize body<br/>(indent++)"]
    layerBody --> LayerEnd["LayerBlockEnd<br/>(indent--)"]
    
    Block --> flatten["Flatten to iterator"]
```

**Sources:** [firrtl/src/main/scala/firrtl/ir/Serializer.scala:154-199](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:261-271]()

### Name Legalization

FIRRTL has naming restrictions that require certain names to be escaped:

```scala
// From Serializer.scala
private def legalize(name: String): String = name match {
  // If the name starts with a digit, escape with backticks
  case _ if name.head.isDigit => s"`$name`"
  case _ => name
}
```

This ensures that names beginning with digits are properly escaped in the output.

**Sources:** [firrtl/src/main/scala/firrtl/ir/Serializer.scala:88-95](), [core/src/main/scala/chisel3/internal/firrtl/Serializer.scala:39-43]()

## Concrete Examples

### Wire Declaration

```
Chisel IR:           DefWire(sourceInfo, id: Data)
                              ↓
FIRRTL IR:           fir.DefWire(info, name, tpe)
                              ↓
FIRRTL Text:         wire myWire : UInt<8>
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:136](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:298]()

### Register with Reset

```
Chisel IR:           DefRegInit(sourceInfo, id, clock, reset, init)
                              ↓
FIRRTL IR:           fir.DefRegisterWithReset(info, name, tpe, 
                                               clock, reset, init)
                              ↓
FIRRTL Text:         regreset myReg : UInt<8>, clock, reset, init
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:144-152](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:301-304]()

### Conditional Logic

```
Chisel IR:           When(sourceInfo, pred, ifRegion, elseRegion)
                              ↓
FIRRTL IR:           fir.Conditionally(info, pred, conseq, alt)
                              ↓
FIRRTL Text:         when pred :
                       <body>
                     else :
                       <alt>
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:275-281](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:180-186]()

### Memory Declaration

```
Chisel IR:           FirrtlMemory(sourceInfo, id, t, size, 
                                  readPortNames, writePortNames, 
                                  readwritePortNames)
                              ↓
FIRRTL IR:           fir.DefMemory(info, name, dataType, depth,
                                   writeLatency, readLatency,
                                   readers, writers, readwriters)
                              ↓
FIRRTL Text:         mem myMem :
                       data-type => UInt<8>
                       depth => 256
                       read-latency => 1
                       write-latency => 1
                       reader => r
                       writer => w
                       read-under-write => undefined
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:157-168](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:316-336]()

### Probe Types

```
Chisel IR:           ProbeExpr(probe: Arg)
                              ↓
FIRRTL IR:           fir.ProbeExpr(expr)
                              ↓
FIRRTL Text:         probe(signal)

Chisel IR:           ProbeDefine(sourceInfo, sink, probeExpr)
                              ↓
FIRRTL IR:           fir.ProbeDefine(info, sink, probeExpr)
                              ↓
FIRRTL Text:         define sink = probe(source)
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:116-122](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:358-359]()

### Property Expressions

```
Chisel IR:           PropExpr(info, tpe, IntegerAddOp, args)
                              ↓
FIRRTL IR:           fir.PropExpr(info, tpe, op, args)
                              ↓
FIRRTL Text:         integer_add(arg1, arg2)
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:122-123](), [firrtl/src/main/scala/firrtl/ir/IR.scala:310-318]()

## Circuit-Level Processing

The top-level circuit conversion handles global concerns:

```mermaid
graph TB
    Circuit["ir.Circuit"]
    
    components["components: Seq[Component]"]
    annotations["annotations: Seq[() => Seq[Annotation]]"]
    typeAliases["typeAliases: Seq[DefTypeAlias]"]
    layers["layers: Seq[Layer]"]
    options["options: Seq[DefOption]"]
    
    Circuit --> components
    Circuit --> annotations
    Circuit --> typeAliases
    Circuit --> layers
    Circuit --> options
    
    components --> convertComponents["Convert each component"]
    typeAliases --> emitAliases["Emit type aliases"]
    layers --> convertLayers["Convert layer hierarchy"]
    options --> convertOptions["Convert option groups"]
    annotations --> lazifyAnnotations["Lazily evaluate annotations"]
    
    convertComponents --> firCircuit["fir.Circuit"]
    emitAliases --> firCircuit
    convertLayers --> firCircuit
    convertOptions --> firCircuit
    lazifyAnnotations --> firCircuit
    
    firCircuit --> serialize["Serialize to text"]
    serialize --> versionHeader["FIRRTL version 6.0.0"]
    serialize --> circuitDecl["circuit <name> :"]
    serialize --> optionsText["option declarations"]
    serialize --> aliasesText["type alias declarations"]
    serialize --> layersText["layer declarations"]
    serialize --> modulesText["module definitions"]
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/IR.scala:624-636](), [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:526-558](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:631-678]()

## Error Handling

The converter includes defensive checks and error reporting:

| Check | Purpose | Example Error |
|-------|---------|---------------|
| Ref availability | Ensures all references can be resolved | "Could not get ref for 'id'" |
| Module context | Validates cloned IO usage | "Trying to convert a cloned IO inside the same module" |
| Property scope | Verifies Property operands are visible | "operand is not visible from current module" |

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:32-48](), [core/src/main/scala/chisel3/internal/firrtl/Serializer.scala:73-82]()

## Special Constructs

### Layer Blocks

Layer blocks organize optional debug and verification logic:

```
Chisel IR:           LayerBlock(sourceInfo, layer, region)
                              ↓
FIRRTL IR:           fir.LayerBlock(info, layer, body)
                              ↓
FIRRTL Text:         layerblock LayerName :
                       <body>
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:282-283](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:502]()

### Intrinsics

Intrinsics provide extensibility for custom operations:

```
Chisel IR:           DefIntrinsicExpr(info, intrinsic, id, args, params)
                              ↓
FIRRTL IR:           fir.DefNode(info, name, 
                                 fir.IntrinsicExpr(intrinsic, args, params, tpe))
                              ↓
FIRRTL Text:         node foo = intrinsic(myIntrinsic<param = 5> : UInt<1>, arg)
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:266-274](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:272-286]()

### Classes and Objects

Property classes and objects require special handling:

```
Chisel IR:           DefClass(id, name, ports, block)
                              ↓
FIRRTL IR:           fir.DefClass(info, name, ports, body)
                              ↓
FIRRTL Text:         class ClassName :
                       output field : Integer
                       <body>

Chisel IR:           DefObject(sourceInfo, id, className)
                              ↓
FIRRTL IR:           fir.DefObject(info, name, cls)
                              ↓
FIRRTL Text:         object objName of ClassName
```

**Sources:** [core/src/main/scala/chisel3/internal/firrtl/Converter.scala:490-496](), [firrtl/src/main/scala/firrtl/ir/Serializer.scala:577-586]()

---

# Page: CIRCT Integration

# CIRCT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/circt.json](etc/circt.json)
- [lit/tests/Converter/Circuit.sc](lit/tests/Converter/Circuit.sc)
- [lit/tests/Converter/Debug.sc](lit/tests/Converter/Debug.sc)
- [lit/tests/Converter/Module.sc](lit/tests/Converter/Module.sc)
- [lit/tests/Property/Good.sc](lit/tests/Property/Good.sc)
- [lit/tests/SmokeTest.sc](lit/tests/SmokeTest.sc)
- [src/main/scala/circt/stage/Annotations.scala](src/main/scala/circt/stage/Annotations.scala)
- [src/main/scala/circt/stage/CIRCTOptions.scala](src/main/scala/circt/stage/CIRCTOptions.scala)
- [src/main/scala/circt/stage/ChiselStage.scala](src/main/scala/circt/stage/ChiselStage.scala)
- [src/main/scala/circt/stage/package.scala](src/main/scala/circt/stage/package.scala)
- [src/main/scala/circt/stage/phases/CIRCT.scala](src/main/scala/circt/stage/phases/CIRCT.scala)
- [src/main/scala/circt/stage/phases/Checks.scala](src/main/scala/circt/stage/phases/Checks.scala)

</details>



This document provides a technical overview of CIRCT (Circuit IR Compiler and Tools) integration in Chisel. It explains how Chisel uses CIRCT to compile FIRRTL IR into Verilog/SystemVerilog and other target formats, and how users can control and customize this compilation process. For information about the general compilation pipeline, see [Compilation Pipeline](#5).

## Overview of CIRCT Integration

CIRCT is an LLVM-based hardware compiler infrastructure that efficiently compiles FIRRTL IR to Verilog, SystemVerilog, and other formats. Chisel integrates CIRCT through two primary mechanisms:

1. The `firtool` executable - Invoked by the CIRCT phase to process FIRRTL IR
2. The Panama-based bindings - Provides direct API access to CIRCT functionality using the Java Foreign Function & Memory API

```mermaid
flowchart TD
    subgraph "Chisel Compilation Flow"
        UserCode["User Chisel Code"] --> ChiselStage["ChiselStage"]
        ChiselStage --> Elaborate["Elaboration Phase"]
        Elaborate --> Convert["Convert Phase (Chisel to FIRRTL)"]
        Convert --> FirrtlIR["FIRRTL IR"]
    end

    subgraph "CIRCT Backend"
        FirrtlIR --> CIRCTPhase["CIRCT Phase"]
        CIRCTPhase --> Firtool["firtool Executable"]
        CIRCTPhase --> PanamaCIRCT["Panama CIRCT Bindings"]
        
        Firtool --> |"Process FIRRTL"| CIRCTPipeline["CIRCT Pipeline"]
        PanamaCIRCT --> |"Direct API"| CIRCTPipeline
        
        CIRCTPipeline --> Outputs["Output Formats"]
    end
    
    subgraph "Outputs"
        Verilog["Verilog"]
        SystemVerilog["SystemVerilog"]
        MLIR["MLIR"]
        FIRRTLDialect["FIRRTL Dialect"]
        Btor2["Btor2"]
    end
    
    CIRCTPipeline --> Verilog
    CIRCTPipeline --> SystemVerilog
    CIRCTPipeline --> MLIR
    CIRCTPipeline --> FIRRTLDialect
    CIRCTPipeline --> Btor2
```

The version of firtool used by Chisel is specified in `etc/circt.json`:

Sources: [etc/circt.json:1-4]()

## The CIRCT Phase

The core integration component is the `CIRCT` phase in `circt.stage.phases.CIRCT`, which is responsible for:

1. Filtering annotations for CIRCT processing
2. Serializing FIRRTL IR (either to memory or file)
3. Resolving and invoking the firtool executable
4. Processing outputs and annotations

```mermaid
flowchart TB
    FirrtlIR["FIRRTL IR"] --> CIRCT["CIRCT Phase"]
    
    subgraph "CIRCT Phase Implementation"
        direction TB
        FilterAnnos["Filter Annotations"] --> SerializeFIR["Serialize FIRRTL"]
        SerializeFIR --> ResolveFirtool["Resolve firtool Binary"]
        ResolveFirtool --> BuildCommand["Build firtool Command"]
        BuildCommand --> InvokeFirtool["Invoke firtool"]
        InvokeFirtool --> ProcessOutput["Process Output"]
    end
    
    CIRCT --> CIRCTPhaseImpl["CIRCT Phase Implementation"]
    CIRCTPhaseImpl --> Output["Output Files & Annotations"]
```

The CIRCT phase handles various outputs based on the specified target:

| Target | Description | Output Format |
|--------|-------------|---------------|
| CHIRRTL | Chisel's FIRRTL (skips CIRCT) | FIRRTL |
| FIRRTL | FIRRTL dialect of MLIR | MLIR (.fir.mlir) |
| HW | Hardware dialect of MLIR | MLIR (.hw.mlir) |
| Verilog | Standard Verilog | Verilog (.v) |
| SystemVerilog | SystemVerilog | SystemVerilog (.sv) |
| Btor2 | Format for model checking | Btor2 (.btor2) |

Sources: [src/main/scala/circt/stage/phases/CIRCT.scala:123-324](), [src/main/scala/circt/stage/Annotations.scala:40-62]()

## ChiselStage and CIRCT Integration

The entry point for CIRCT integration is the `circt.stage.ChiselStage` class, which provides a convenient API for compiling Chisel designs using CIRCT:

```mermaid
classDiagram
    class ChiselStage {
        +run(annotations: AnnotationSeq): AnnotationSeq
        +elaborate(gen: => RawModule, args: Array[String]): ElaboratedCircuit
        +emitCHIRRTL(gen: => RawModule): String
        +emitSystemVerilog(gen: => RawModule): String
        +emitVerilog(gen: => RawModule): String
        +emitFIRRTLDialect(gen: => RawModule): String
        +emitHWDialect(gen: => RawModule): String
        +emitBtor2(gen: => RawModule): String
    }
    
    ChiselStage --> PhaseManager: uses
    PhaseManager --> Elaborate: runs
    PhaseManager --> Convert: runs
    PhaseManager --> CIRCT: runs
```

The `ChiselStage` class provides various methods to compile Chisel designs to different target formats:

- `emitCHIRRTL`: Elaborates a Chisel circuit into a CHIRRTL string
- `emitSystemVerilog`: Compiles a Chisel circuit to SystemVerilog
- `emitFIRRTLDialect`: Compiles a Chisel circuit to FIRRTL dialect
- `emitHWDialect`: Compiles a Chisel circuit to HW dialect
- `emitBtor2`: Compiles a Chisel circuit to btor2

Sources: [src/main/scala/circt/stage/ChiselStage.scala:18-252]()

## Panama-based CIRCT Bindings

The Panama-based bindings provide direct API access to CIRCT functionality through Java's Foreign Function Interface. This allows more efficient and flexible interaction with CIRCT without spawning external processes.

```mermaid
classDiagram
    class PanamaCIRCT {
        -arena: Arena
        -mlirCtx: MlirContext
        +mlirModuleCreateEmpty()
        +firrtlTypeGet*()
        +circtFirtoolPopulate*()
    }
    
    class PanamaCIRCTConverter {
        -circt: PanamaCIRCT
        -firCtx: FirContext
        -mlirRootModule: MlirModule
        +convert()
        +referTo()
        +emitConnect()
    }
    
    class PanamaCIRCTPassManager {
        -circt: PanamaCIRCT
        -mlirModule: MlirModule
        -options: CirctFirtoolFirtoolOptions
        +populatePreprocessTransforms()
        +populateCHIRRTLToLowFIRRTL()
        +populateLowFIRRTLToHW()
        +populateHWToSV()
        +populateExportVerilog()
        +run()
    }
    
    class FirContext {
        +opCircuit: Op
        +opModules: Seq[(String, Op)]
        +whenStack: Stack[WhenContext]
        +valueCache: ValueCache
        +innerSymCache: InnerSymCache
    }
    
    PanamaCIRCTConverter --> PanamaCIRCT: uses
    PanamaCIRCTConverter --> FirContext: manages
    PanamaCIRCTPassManager --> PanamaCIRCT: uses
```

Key components:

1. **PanamaCIRCT**: Core class providing access to CIRCT C API through Panama
2. **PanamaCIRCTConverter**: Converts between Chisel/FIRRTL constructs and CIRCT's MLIR representation
3. **PanamaCIRCTPassManager**: Manages CIRCT optimization passes
4. **FirContext**: Maintains state during conversion process

The Panama bindings are defined using JExtract to generate bindings to the CIRCT C API, with binding configuration specified in files like `circtpanamabinding/includeFunctions.txt` and `circtpanamabinding/includeStructs.txt`.

Sources: [panamalib/src/PanamaCIRCT.scala:1-544](), [panamaconverter/src/PanamaCIRCTConverter.scala:1-100](), [panamaconverter/src/PanamaCIRCTPassManager.scala:1-34]()

## CIRCT Compilation Pipeline

The CIRCT compilation pipeline transforms FIRRTL IR into various target formats through a series of passes:

```mermaid
flowchart LR
    FIRRTL["FIRRTL IR"] --> |"CIRCT Phase"| InputProcessing["Input Processing"]
    InputProcessing --> PassManager["CIRCT Pass Manager"]
    
    subgraph "CIRCT Pass Pipeline"
        direction LR
        Preprocess["Preprocess\nTransforms"] --> CHIRRTLToLowFIRRTL["CHIRRTL to\nLow FIRRTL"]
        CHIRRTLToLowFIRRTL --> LowFIRRTLToHW["Low FIRRTL\nto HW Dialect"]
        LowFIRRTLToHW --> HWToSV["HW to\nSystem Verilog"]
        HWToSV --> ExportVerilog["Export\nVerilog"]
    end
    
    PassManager --> CIRCTPipeline["CIRCT Pass Pipeline"]
    CIRCTPipeline --> OutputProcessing["Output Processing"]
    
    OutputProcessing --> |"Verilog"| Verilog["Verilog Files"]
    OutputProcessing --> |"SystemVerilog"| SystemVerilog["SystemVerilog Files"]
    OutputProcessing --> |"MLIR"| MLIR["MLIR Files"]
    OutputProcessing --> |"Btor2"| Btor2["Btor2 Files"]
```

The pass pipeline can be controlled through both the CIRCT Phase options and direct usage of the PanamaCIRCTPassManager.

Sources: [src/main/scala/circt/stage/phases/CIRCT.scala:242-262](), [panamaconverter/src/PanamaCIRCTPassManager.scala:19-33]()

## Configuration and Options

CIRCT behavior can be customized through various options and annotations.

### CIRCT Options

The `CIRCTOptions` class provides configuration for the CIRCT phase:

```scala
class CIRCTOptions private[stage] (
  val outputFile:        Option[File] = None,
  val preserveAggregate: Option[PreserveAggregate.Type] = None,
  val target:            Option[CIRCTTarget.Type] = None,
  val firtoolOptions:    Seq[String] = Seq.empty,
  val splitVerilog:      Boolean = false,
  val firtoolBinaryPath: Option[String] = None,
  val dumpFir:           Boolean = false
)
```

### Firtool Options

For more detailed control, `FirtoolOptions` provides extensive configuration for firtool behavior:

| Option Category | Example Options |
|-----------------|-----------------|
| Output Control | `OutputFilename`, `SplitVerilog` |
| Optimization | `DisableOptimization`, `PreserveAggregate` |
| Verification | `VerificationFlavor`, `ExtractTestCode` |
| Debug | `BuildMode`, `StripDebugInfo` |
| Memory | `LowerMemories`, `ReplSeqMem` |

Sources: [src/main/scala/circt/stage/CIRCTOptions.scala:15-36](), [panamalib/src/FirtoolOptions.scala:8-85](), [panamalib/src/PanamaFirtoolOption.scala:1-95]()

## Usage Examples

### Basic Usage with ChiselStage

```scala
import circt.stage.ChiselStage

// Compile to SystemVerilog
val verilogOutput = ChiselStage.emitSystemVerilog(new MyModule)

// Compile with custom options
val verilogOutput = ChiselStage.emitSystemVerilog(
  new MyModule,
  Array("--target-dir", "output"),
  Array("--split-verilog")
)

// Compile to FIRRTL dialect
val firrtlDialect = ChiselStage.emitFIRRTLDialect(new MyModule)

// Compile to HW dialect
val hwDialect = ChiselStage.emitHWDialect(new MyModule)
```

### Using the Panama API

For more direct control, the Panama API can be used:

```scala
import chisel3.panamaconverter.PanamaCIRCTConverter

// Get a converter for the module
val converter = panamaconverter.getConverter(new MyModule)

// Configure and run passes
val pm = converter.passManager()
pm.populatePreprocessTransforms()
pm.populateCHIRRTLToLowFIRRTL()
pm.populateLowFIRRTLToHW()
pm.populateHWToSV()
pm.run()

// Get Verilog output
val verilogString = panamaconverter.verilogString(new MyModule)
```

Sources: [lit/utility/src/package.scala:8-51](), [lit/tests/SmokeTest.sc:38-47]()

## CIRCT Error Handling

The CIRCT phase includes robust error handling, particularly for issues with the firtool binary:

1. **FirtoolNotFound**: Thrown when the firtool binary cannot be found or resolved
2. **FirtoolNonZeroExitCode**: Thrown when firtool exits with an error code

The error messages include version compatibility information and detailed output from the firtool process.

Sources: [src/main/scala/circt/stage/phases/CIRCT.scala:80-120]()

---

# Page: Simulation and Testing

# Simulation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/simulator/ControlAPI.scala](src/main/scala/chisel3/simulator/ControlAPI.scala)
- [src/main/scala/chisel3/simulator/EphemeralSimulator.scala](src/main/scala/chisel3/simulator/EphemeralSimulator.scala)
- [src/main/scala/chisel3/simulator/PeekPokeAPI.scala](src/main/scala/chisel3/simulator/PeekPokeAPI.scala)
- [src/main/scala/chisel3/simulator/Simulator.scala](src/main/scala/chisel3/simulator/Simulator.scala)
- [src/main/scala/chisel3/simulator/SimulatorAPI.scala](src/main/scala/chisel3/simulator/SimulatorAPI.scala)
- [src/main/scala/chisel3/simulator/package.scala](src/main/scala/chisel3/simulator/package.scala)
- [src/main/scala/chisel3/simulator/scalatest/package.scala](src/main/scala/chisel3/simulator/scalatest/package.scala)
- [src/test/resources/chisel3/simulator/Baz.sv](src/test/resources/chisel3/simulator/Baz.sv)
- [src/test/resources/chisel3/simulator/Qux.sv](src/test/resources/chisel3/simulator/Qux.sv)
- [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala](src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala)
- [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala](src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala)
- [src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala](src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala)

</details>



This section covers Chisel's simulation and testing infrastructure, which enables users to verify hardware designs by running behavioral simulations. The simulation system compiles Chisel designs to SystemVerilog and executes them using industry-standard simulators like Verilator or VCS, providing APIs to interact with signals during simulation.

For detailed information on specific subsystems, see:
- [Simulation Framework](#7.1) - APIs for controlling simulations and interacting with signals
- [Simulation Backends](#7.2) - Backend simulator integration and workspace management  
- [Testing Utilities](#7.3) - ScalaTest integration and testing best practices

For information on the earlier stages of the compilation pipeline that produce the SystemVerilog used by simulation, see [Compilation Pipeline](#6).

## Overview

Chisel's simulation system bridges hardware description and behavioral verification by:

1. **Elaborating** Chisel modules into an internal representation
2. **Generating** SystemVerilog using CIRCT/firtool
3. **Compiling** SystemVerilog with a simulator backend (Verilator or VCS)
4. **Executing** the compiled simulation with user-provided stimulus
5. **Interacting** with the design through peek/poke and control APIs

The system is designed around pluggable simulator backends and provides both low-level control (direct port access) and high-level convenience (peek/poke on Chisel types).

```mermaid
graph TB
    subgraph "User Code"
        TestCode["Test Code<br/>(ScalaTest spec)"]
        DUT["Chisel Module<br/>(hardware design)"]
    end
    
    subgraph "Simulation APIs"
        ChiselSim["ChiselSim trait<br/>(combines all APIs)"]
        SimAPI["SimulatorAPI<br/>simulate(), simulateRaw()"]
        PeekPokeAPI["PeekPokeAPI<br/>peek(), poke(), expect()"]
        ControlAPI["ControlAPI<br/>enableWaves()"]
    end
    
    subgraph "Simulation Core"
        Simulator["Simulator[T] trait<br/>(backend wrapper)"]
        Workspace["Workspace<br/>(file management)"]
        ElaboratedModule["ElaboratedModule[T]<br/>(elaborated design + ports)"]
        SimulatedModule["SimulatedModule[T]<br/>(runtime controller)"]
    end
    
    subgraph "Backend"
        Backend["Backend trait<br/>(pluggable simulator)"]
        Verilator["verilator.Backend"]
        VCS["vcs.Backend"]
    end
    
    subgraph "Artifacts"
        SV["SystemVerilog .sv"]
        Testbench["testbench.sv<br/>(generated wrapper)"]
        Binary["Simulation executable"]
    end
    
    TestCode --> ChiselSim
    ChiselSim --> SimAPI
    ChiselSim --> PeekPokeAPI
    ChiselSim --> ControlAPI
    
    SimAPI --> Simulator
    Simulator --> Workspace
    Simulator --> Backend
    
    DUT --> Workspace
    Workspace --> ElaboratedModule
    Workspace --> SV
    Workspace --> Testbench
    
    Backend --> Verilator
    Backend --> VCS
    Backend --> Binary
    
    Binary --> SimulatedModule
    ElaboratedModule --> SimulatedModule
    
    PeekPokeAPI --> SimulatedModule
    ControlAPI --> SimulatedModule
    
    style ChiselSim fill:#f9f9f9
    style Simulator fill:#f9f9f9
    style SimulatedModule fill:#f9f9f9
```

**Simulation System Architecture**

Sources: [src/main/scala/chisel3/simulator/Simulator.scala:1-361](), [src/main/scala/chisel3/simulator/package.scala:1-288](), [src/main/scala/chisel3/simulator/SimulatorAPI.scala:1-158]()

## Core Components

### ChiselSim Trait

The `ChiselSim` trait is the primary user-facing interface that combines three API traits:

| API Trait | Purpose | Key Methods |
|-----------|---------|-------------|
| `SimulatorAPI` | Lifecycle management | `simulate()`, `simulateRaw()`, `simulateTests()` |
| `PeekPokeAPI` | Signal interaction | `peek()`, `poke()`, `expect()` |
| `ControlAPI` | Simulation control | `enableWaves()`, `disableWaves()` |

Users typically extend `ChiselSim` in their test classes to gain access to all simulation functionality. The ScalaTest-integrated version (`chisel3.simulator.scalatest.ChiselSim`) adds test framework integration.

Sources: [src/main/scala/chisel3/simulator/package.scala:28-28](), [src/main/scala/chisel3/simulator/scalatest/package.scala:25-34]()

### Module Lifecycle

```mermaid
graph LR
    subgraph "Elaboration Phase"
        ChiselModule["T extends Module"]
        Builder["Builder.build()"]
        Circuit["Circuit + IR"]
        FIRRTL["FIRRTL generation"]
        Firtool["firtool compilation"]
        SV["SystemVerilog files"]
    end
    
    subgraph "Workspace Management"
        Workspace["Workspace<br/>generateWorkspaceSources()"]
        Ports["getModuleInfoPorts()"]
        ModuleInfo["ModuleInfo<br/>(port metadata)"]
    end
    
    subgraph "Simulation Phase"
        ElabMod["ElaboratedModule[T]<br/>(wrapped: T, ports, layers)"]
        Backend["Backend.compile()"]
        Simulation["Simulation executable"]
        Controller["Simulation.Controller<br/>(DPI-C bridge)"]
        SimMod["SimulatedModule[T]<br/>(runtime access)"]
    end
    
    ChiselModule --> Builder
    Builder --> Circuit
    Circuit --> FIRRTL
    FIRRTL --> Firtool
    Firtool --> SV
    
    SV --> Workspace
    ChiselModule --> Workspace
    Workspace --> Ports
    Ports --> ModuleInfo
    
    Workspace --> ElabMod
    ModuleInfo --> ElabMod
    
    ElabMod --> Backend
    Backend --> Simulation
    Simulation --> Controller
    ElabMod --> SimMod
    Controller --> SimMod
    
    style ElabMod fill:#f9f9f9
    style SimMod fill:#f9f9f9
```

**Module Transformation from Elaboration to Simulation**

The key wrapper types are:

- **`ElaboratedModule[T]`**: Contains the original Chisel module (`wrapped: T`), extracted port mappings (`ports: Seq[(Data, ModuleInfo.Port)]`), and layer information. Created during workspace setup.

- **`SimulatedModule[T]`**: Wraps an `ElaboratedModule[T]` with a `Simulation.Controller`, providing runtime access to ports and control functions. Used during simulation execution.

Sources: [src/main/scala/chisel3/simulator/package.scala:33-51](), [src/main/scala/chisel3/simulator/package.scala:131-162]()

### Simulator Trait

The `Simulator[T <: Backend]` trait is the core abstraction that manages the simulation lifecycle:

```mermaid
graph TB
    subgraph "Simulator Trait Contract"
        Methods["simulate[Module, Result]<br/>• module: => T<br/>• chiselOpts: Array[String]<br/>• firtoolOpts: Array[String]<br/>• settings: Settings[T]<br/>• body: SimulatedModule[T] => Result"]
        Backend["backend: T<br/>(pluggable simulator)"]
        Config["Configuration<br/>• tag: String<br/>• workspacePath: String<br/>• commonCompilationSettings<br/>• backendSpecificSettings"]
    end
    
    subgraph "Workflow"
        W1["1. Create Workspace"]
        W2["2. Elaborate module"]
        W3["3. Generate SystemVerilog"]
        W4["4. Compile with backend"]
        W5["5. Execute simulation body"]
        W6["6. Post-process logs"]
    end
    
    Methods --> W1
    Backend --> W4
    Config --> W1
    
    W1 --> W2
    W2 --> W3
    W3 --> W4
    W4 --> W5
    W5 --> W6
    
    style Methods fill:#f9f9f9
```

**Simulator Trait Workflow**

Concrete implementations provide the backend instance and configuration. Example from tests:

```scala
class VerilatorSimulator(val workspacePath: String) extends Simulator[verilator.Backend] {
  val backend = verilator.Backend.initializeFromProcessEnvironment()
  val tag = "verilator"
  val commonCompilationSettings = CommonCompilationSettings()
  val backendSpecificCompilationSettings = verilator.Backend.CompilationSettings.default
}
```

Sources: [src/main/scala/chisel3/simulator/Simulator.scala:94-361](), [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala:11-16]()

### Workspace Management

The `Workspace` class handles file organization and artifact generation. Key responsibilities:

| Method | Purpose |
|--------|---------|
| `elaborateGeneratedModule()` | Elaborates a Chisel module and extracts port information |
| `generateWorkspaceSources()` | Invokes ChiselStage to produce SystemVerilog files |
| `getModuleInfoPorts()` | Recursively flattens aggregate ports into leaf elements |
| `generateAdditionalSources()` | Creates testbench wrapper with DPI-C interface |
| `compile()` | Invokes backend to compile SystemVerilog to executable |

The workspace uses a defined directory structure:

```
workspacePath/
├── primary-sources/      # Generated SystemVerilog from firtool
├── generated-sources/    # testbench.sv wrapper
├── support-artifacts/    # Intermediate build files
└── workdir-{tag}/        # Backend-specific build directory
    ├── Makefile
    ├── simulation-log.txt
    └── simulation executable
```

Sources: [src/main/scala/chisel3/simulator/package.scala:130-286]()

## Simulation Workflow

### Basic Simulation

The most common simulation pattern uses `simulate()` with a `Module` (includes implicit clock/reset):

```scala
simulate(new MyModule) { dut =>
  // Implicit reset procedure runs first
  dut.io.input.poke(42.U)
  dut.clock.step()
  dut.io.output.expect(84.U)
}
```

This internally:
1. Calls `simulateRaw()` with the module
2. Applies `ResetProcedure.module()` to properly initialize reset
3. Executes the user stimulus
4. Completes in-flight commands and checks for assertion failures

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:81-104](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:23-47]()

### Raw Simulation

For `RawModule` designs without implicit clock/reset, use `simulateRaw()`:

```scala
simulateRaw(new MyRawModule) { dut =>
  // No reset procedure - user has full control
  dut.io.input.poke(42.U)
  // Must manually control clocks if present
}
```

This provides direct access without any initialization, useful for designs with custom clock/reset schemes or asynchronous logic.

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:34-60]()

### Peek/Poke API

The peek/poke API provides high-level interaction with Chisel types:

```mermaid
graph TB
    subgraph "Type Support"
        Element["Element Types<br/>UInt, SInt, Bool, Reset, EnumType"]
        Aggregate["Aggregate Types<br/>Bundle (Record), Vec"]
    end
    
    subgraph "Operations"
        Peek["peek(): T<br/>• Returns literal value<br/>• Triggers evaluation if needed"]
        Poke["poke(literal: T): Unit<br/>• Sets port value<br/>• Requires literal argument"]
        Expect["expect(expected: T): Unit<br/>• Compares current value<br/>• Throws on mismatch"]
        ExpectPartial["expectPartial(expected: T): Unit<br/>• Skips DontCare elements<br/>• For aggregates only"]
    end
    
    subgraph "Internal Mechanism"
        SimPort["Simulation.Port<br/>(svsim port handle)"]
        DPIC["DPI-C calls<br/>(C++ ↔ SystemVerilog)"]
        Testbench["testbench.sv<br/>(generated wrapper)"]
    end
    
    Element --> Peek
    Aggregate --> Peek
    Element --> Poke
    Aggregate --> Poke
    Element --> Expect
    Aggregate --> Expect
    Aggregate --> ExpectPartial
    
    Peek --> SimPort
    Poke --> SimPort
    Expect --> SimPort
    
    SimPort --> DPIC
    DPIC --> Testbench
    
    style Peek fill:#f9f9f9
    style Poke fill:#f9f9f9
    style Expect fill:#f9f9f9
```

**Peek/Poke API Architecture**

Key features:
- Implicit conversions enable `dut.io.port.poke(value)` syntax
- Supports all Chisel types including `Record`, `Vec`, `EnumType`
- `expectPartial()` allows testing with `DontCare` placeholders in aggregates
- Automatic evaluation between poke and peek operations
- Detailed error messages with source location for failures

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:1-573]()

### Settings and Configuration

The `Settings[T]` class configures simulation behavior:

| Setting | Purpose | Example |
|---------|---------|---------|
| `verilogLayers` | Control which layers to compile | `LayerControl.DisableAll` |
| `preprocessorDefines` | SystemVerilog macros | `ASSERT_VERBOSE_COND=signal` |
| `plusArgs` | Simulator plusargs | `PlusArg("value", Some("42"))` |
| `randomization` | Initial register/memory values | `Randomization.random` |
| `enableWavesAtTimeZero` | Waveform capture from start | `true` |

Example usage:

```scala
simulate(
  new MyModule,
  settings = Settings.default[MyModule].copy(
    enableWavesAtTimeZero = true,
    randomization = Randomization.uninitialized
  )
) { dut => ... }
```

Sources: [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:118-147](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:364-426]()

## Advanced Features

### Clock Control

The `TestableClock` implicit class extends clock manipulation:

```scala
// Step N cycles with specified period (in timesteps)
dut.clock.step(cycles = 10, period = 10)

// Step until sentinel condition
dut.clock.stepUntil(
  sentinelPort = dut.io.done,
  sentinelValue = 1,
  maxCycles = 100,
  period = 10
)
```

The `period` parameter specifies the total clock period in simulation timesteps, with half-period high and half-period low phases.

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:286-328]()

### Waveform Dumping

Waveforms require two steps:

1. **Compilation**: Configure backend with trace support
```scala
implicit val simulator = HasSimulator.simulators.verilator(
  verilatorSettings = verilator.Backend.CompilationSettings.default
    .withTraceStyle(Some(TraceStyle(TraceKind.Vcd, ...)))
)
```

2. **Runtime**: Enable tracing during simulation
```scala
simulate(new MyModule) { dut =>
  enableWaves()  // From ControlAPI
  dut.clock.step(10)
}
```

Or enable from time zero via settings:
```scala
simulate(
  new MyModule,
  settings = Settings.default.copy(enableWavesAtTimeZero = true)
) { dut => ... }
```

Sources: [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:246-313](), [src/main/scala/chisel3/simulator/ControlAPI.scala:1-38]()

### Assertion Handling

The simulator automatically detects and reports assertion failures:

1. **Simulation execution** logs to `simulation-log.txt`
2. **Post-processing** scans for backend-specific assertion patterns (via `backend.assertionFailed` regex)
3. **Exception** thrown if assertions found, with extracted failure messages

This works for:
- `chisel3.assert()` statements
- `ltl.AssertProperty()` temporal assertions
- SystemVerilog assertions in external modules

Sources: [src/main/scala/chisel3/simulator/Simulator.scala:109-133](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:68-116]()

### External Module Integration

Chisel supports including external SystemVerilog through multiple mechanisms:

| Method | API | Usage |
|--------|-----|-------|
| Inline | `setInline(filename, content)` | Small snippets |
| Resource | `addResource(path)` | Files in resources directory |
| Path | `addPath(path)` | Absolute or relative file paths |

Example:
```scala
class ExternalModule extends ExtModule {
  val a = IO(Output(Bool()))
  setInline("ExternalModule.sv", """
    |module ExternalModule(output a);
    |  assign a = 1'b1;
    |endmodule
  """.stripMargin)
}
```

The workspace automatically includes these files in the compilation.

Sources: [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala:100-140]()

### Layer-Based Verification

Chisel's layer system allows conditional compilation of debug/verification logic:

```scala
object DebugLayer extends Layer(LayerConfig.Extract())

class MyModule extends Module {
  block(DebugLayer) {
    chisel3.assert(condition, "debug assertion")
  }
}

// Disable layer to avoid compilation issues
simulate(
  new MyModule,
  settings = Settings.default.copy(
    verilogLayers = LayerControl.Disable(DebugLayer)
  )
) { dut => ... }
```

This is useful when verification constructs are unsupported by the backend (e.g., SVA temporal operators in Verilator).

Sources: [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala:298-335]()

## Type Classes and Implicits

The simulation system uses several implicit type classes for configuration and dependency injection:

| Type Class | Purpose |
|------------|---------|
| `HasSimulator` | Provides simulator instance (Verilator, VCS, or custom) |
| `HasTestingDirectory` | Configures output directory for artifacts |
| `ChiselOptionsModifications` | Modifies Chisel elaboration options |
| `FirtoolOptionsModifications` | Modifies firtool compilation options |
| `CommonSettingsModifications` | Modifies shared compilation settings |
| `BackendSettingsModifications` | Modifies backend-specific settings |

These enable customization without modifying method signatures. Example:

```scala
// Override simulator selection
implicit val customSimulator = HasSimulator.simulators.verilator(...)

// Override output directory
implicit val customDir = HasTestingDirectory.custom(Paths.get("/tmp/tests"))

simulate(new MyModule) { dut => ... }
// Uses implicit type class instances
```

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:34-104](), [src/main/scala/chisel3/simulator/Simulator.scala:150-171]()

## Error Handling

### Exception Hierarchy

```mermaid
graph TB
    RuntimeException["RuntimeException"]
    
    PeekPokeException["PeekPokeApiException<br/>(NoStackTrace)"]
    SimException["Simulator Exceptions<br/>(NoStackTrace)"]
    
    FailedExpectation["FailedExpectationException[T]<br/>• observed: T<br/>• expected: T"]
    Uninitialized["UninitializedElementException<br/>• DontCare in expected value"]
    
    AssertionFailed["AssertionFailed<br/>• simulatorOutput: String"]
    Timeout["Timeout<br/>• timesteps: BigInt"]
    TestFailed["TestFailed<br/>• signaled failure"]
    TestsFailed["TestsFailed<br/>• results: Seq[SimulatedTest]"]
    
    RuntimeException --> PeekPokeException
    RuntimeException --> SimException
    
    PeekPokeException --> FailedExpectation
    PeekPokeException --> Uninitialized
    
    SimException --> AssertionFailed
    SimException --> Timeout
    SimException --> TestFailed
    SimException --> TestsFailed
    
    style FailedExpectation fill:#f9f9f9
    style AssertionFailed fill:#f9f9f9
```

**Simulation Exception Hierarchy**

All simulation exceptions include:
- Dramatic formatted messages with headers
- Source location information (file, line, column)
- Contextual code snippets showing the failure point
- `NoStackTrace` to reduce noise in test output

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:75-133](), [src/main/scala/chisel3/simulator/Simulator.scala:34-73]()

### Error Messages

Error messages are designed for clarity:

```
Failed Expectation
---
Observed value: '12'
Expected value: '5'
Expectation failed: observed value 12.U(4.W) != 5.U(3.W)
 @[SimulatorSpec.scala:88:18]
---

        gcd.io.result.expect(5)
                      ^
```

Sources: [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala:74-98]()

## Integration with ScalaTest

The `chisel3.simulator.scalatest.ChiselSim` trait combines simulation APIs with ScalaTest features:

```scala
import chisel3.simulator.scalatest.ChiselSim
import org.scalatest.funspec.AnyFunSpec

class MySpec extends AnyFunSpec with ChiselSim {
  describe("MyModule") {
    it("should compute correctly") {
      simulate(new MyModule) { dut =>
        dut.io.input.poke(42.U)
        dut.clock.step()
        dut.io.output.expect(84.U)
      }
    }
  }
}
```

This integration provides:
- Automatic test directory management based on test name
- Configuration via command-line options (see `HasCliOptions`)
- Test isolation with separate workspaces per test

Sources: [src/main/scala/chisel3/simulator/scalatest/package.scala:10-36](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:19-608]()

## Ephemeral Simulations

For quick, throwaway simulations, use `EphemeralSimulator`:

```scala
import chisel3.simulator.EphemeralSimulator._

simulate(new MyModule) { dut =>
  dut.io.input.poke(42.U)
  // Artifacts automatically deleted on JVM exit
}
```

This is useful for REPL experimentation or simple verification scripts where artifact management is unimportant.

Sources: [src/main/scala/chisel3/simulator/EphemeralSimulator.scala:1-35]()

---

# Page: Simulation Framework

# Simulation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/simulator/ControlAPI.scala](src/main/scala/chisel3/simulator/ControlAPI.scala)
- [src/main/scala/chisel3/simulator/EphemeralSimulator.scala](src/main/scala/chisel3/simulator/EphemeralSimulator.scala)
- [src/main/scala/chisel3/simulator/PeekPokeAPI.scala](src/main/scala/chisel3/simulator/PeekPokeAPI.scala)
- [src/main/scala/chisel3/simulator/Simulator.scala](src/main/scala/chisel3/simulator/Simulator.scala)
- [src/main/scala/chisel3/simulator/SimulatorAPI.scala](src/main/scala/chisel3/simulator/SimulatorAPI.scala)
- [src/main/scala/chisel3/simulator/package.scala](src/main/scala/chisel3/simulator/package.scala)
- [src/main/scala/chisel3/simulator/scalatest/package.scala](src/main/scala/chisel3/simulator/scalatest/package.scala)
- [src/test/resources/chisel3/simulator/Baz.sv](src/test/resources/chisel3/simulator/Baz.sv)
- [src/test/resources/chisel3/simulator/Qux.sv](src/test/resources/chisel3/simulator/Qux.sv)
- [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala](src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala)
- [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala](src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala)
- [src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala](src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala)

</details>



The Simulation Framework provides high-level APIs for simulating Chisel circuits in Scala. It abstracts over backend simulators (Verilator, VCS) with a unified interface centered on the `ChiselSim` trait, which combines three API layers: `SimulatorAPI` for module lifecycle management, `PeekPokeAPI` for signal manipulation, and `ControlAPI` for runtime controls like waveform dumping. This framework enables writing testbenches in idiomatic Scala that compile Chisel modules to SystemVerilog, invoke backend simulators, and interact with running simulations through a bidirectional protocol.

For details on backend simulator integration, workspace management, and the C++ driver protocol, see [Simulation Backends](#7.2). For ScalaTest utilities and testing best practices, see [Testing Utilities](#7.3).

## Architecture Overview

The framework is organized as a trait hierarchy where users mix in `ChiselSim` to access all simulation capabilities:

```mermaid
graph TB
    subgraph "User Space"
        TestClass["Test Class<br/>(extends AnyFunSpec with ChiselSim)"]
    end
    
    subgraph "ChiselSim Trait"
        ChiselSimTrait["chisel3.simulator.ChiselSim"]
        SimAPI["SimulatorAPI"]
        PeekPokeAPI["PeekPokeAPI"]
        ControlAPI["ControlAPI"]
    end
    
    subgraph "Core Types"
        ElabMod["ElaboratedModule[T]<br/>Wraps Chisel module + ports"]
        SimMod["SimulatedModule[T]<br/>Wraps ElaboratedModule + Controller"]
        AnySimMod["AnySimulatedModule<br/>Base class with port mapping"]
    end
    
    subgraph "Backend Integration"
        Simulator["Simulator[T <: Backend]"]
        Workspace["Workspace<br/>File management"]
        Backend["Backend (Verilator/VCS)"]
        Controller["Simulation.Controller<br/>svsim protocol"]
    end
    
    TestClass --> ChiselSimTrait
    ChiselSimTrait --> SimAPI
    ChiselSimTrait --> PeekPokeAPI
    ChiselSimTrait --> ControlAPI
    
    SimAPI --> Simulator
    PeekPokeAPI --> AnySimMod
    ControlAPI --> AnySimMod
    
    Simulator --> Workspace
    Simulator --> Backend
    Workspace --> ElabMod
    
    SimMod --> ElabMod
    SimMod --> Controller
    SimMod -.inherits.-> AnySimMod
    
    style ChiselSimTrait fill:#f9f9f9
    style SimAPI fill:#e8f4f8
    style PeekPokeAPI fill:#e8f4f8
    style ControlAPI fill:#e8f4f8
```

**ChiselSim Trait Composition**

Sources: [src/main/scala/chisel3/simulator/package.scala:28](), [src/main/scala/chisel3/simulator/SimulatorAPI.scala:12](), [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:552](), [src/main/scala/chisel3/simulator/ControlAPI.scala:5]()

## SimulatorAPI: Module Lifecycle

`SimulatorAPI` defines methods for elaborating and simulating Chisel modules. The two primary methods are `simulate()` for `Module` types (with automatic reset) and `simulateRaw()` for `RawModule` types (manual reset control).

```mermaid
graph LR
    subgraph "simulate() - Module with reset"
        A1["simulate[T <: Module]"] --> B1["simulateRaw[T]"]
        B1 --> C1["ResetProcedure.module()"]
        C1 --> D1["User stimulus"]
    end
    
    subgraph "simulateRaw() - RawModule"
        A2["simulateRaw[T <: RawModule]"] --> B2["Simulator.simulate()"]
        B2 --> C2["Workspace.elaborateGeneratedModule()"]
        C2 --> D2["ChiselStage.execute()"]
        D2 --> E2["firtool → SystemVerilog"]
        E2 --> F2["Backend.compile()"]
        F2 --> G2["Simulation.run()"]
        G2 --> H2["User stimulus in body"]
    end
    
    style A1 fill:#f9f9f9
    style A2 fill:#f9f9f9
```

**Simulation Flow for Module vs RawModule**

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:34-104](), [src/main/scala/chisel3/simulator/Simulator.scala:150-171]()

### simulate() - Standard Module Simulation

The `simulate()` method is the recommended API for testing `Module` instances. It automatically performs a reset sequence before invoking user stimulus:

```scala
def simulate[T <: Module](
  module:                => T,
  chiselOpts:            Array[String] = Array.empty,
  firtoolOpts:           Array[String] = Array.empty,
  settings:              Settings[T] = Settings.default[T],
  additionalResetCycles: Int = 0,
  subdirectory:          Option[String] = None
)(stimulus: (T) => Unit)
```

The reset procedure ([src/main/scala/chisel3/simulator/SimulatorAPI.scala:95-104]()):
1. Asserts `reset` high
2. Steps clock several cycles
3. Deasserts `reset`
4. Steps clock one more cycle
5. Invokes user `stimulus` function

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:81-104]()

### simulateRaw() - RawModule Simulation

The `simulateRaw()` method provides lower-level control for `RawModule` types without automatic reset handling:

```scala
def simulateRaw[T <: RawModule](
  module:       => T,
  chiselOpts:   Array[String] = Array.empty,
  firtoolOpts:  Array[String] = Array.empty,
  settings:     Settings[T] = Settings.defaultRaw[T],
  subdirectory: Option[String] = None
)(stimulus: (T) => Unit)
```

Users must manually control all signals including clock and reset. This is useful for designs with custom clock/reset topologies or when precise timing control is required.

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:34-60]()

### Parameters and Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `module` | `=> T` | By-name parameter generating the Chisel module |
| `chiselOpts` | `Array[String]` | Chisel compiler options (e.g., `--dump-fir`) |
| `firtoolOpts` | `Array[String]` | firtool options (e.g., `--strip-debug-info`) |
| `settings` | `Settings[T]` | Simulation settings (randomization, layers, etc.) |
| `subdirectory` | `Option[String]` | Optional subdirectory under test output directory |
| `stimulus` | `(T) => Unit` | User-provided stimulus function |

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:34-60](), [src/main/scala/chisel3/simulator/SimulatorAPI.scala:81-104]()

## PeekPokeAPI: Signal Manipulation

`PeekPokeAPI` provides methods for reading (`peek`), writing (`poke`), and verifying (`expect`) signal values during simulation. It uses implicit conversions to add these methods to Chisel `Data` types.

```mermaid
graph TB
    subgraph "Type Classes"
        Peekable["Peekable[T]<br/>peek()"]
        Pokable["Pokable[T]<br/>poke()"]
        PeekPokable["PeekPokable[T]<br/>extends Peekable + Pokable"]
    end
    
    subgraph "Element Types"
        TestableElement["TestableElement[T]<br/>encode(), peekValue()"]
        TestableBool["TestableBool"]
        TestableUInt["TestableUInt"]
        TestableSInt["TestableSInt"]
        TestableEnum["TestableEnum[T]"]
        TestableReset["TestableReset"]
    end
    
    subgraph "Aggregate Types"
        TestableAggregate["TestableAggregate[T]<br/>expectPartial()"]
        TestableRecord["TestableRecord[T]"]
        TestableVec["TestableVec[T]"]
    end
    
    subgraph "Special Types"
        TestableClock["TestableClock<br/>step(), stepUntil()"]
    end
    
    PeekPokable --> Peekable
    PeekPokable --> Pokable
    
    TestableElement --> PeekPokable
    TestableBool --> TestableElement
    TestableUInt --> TestableElement
    TestableSInt --> TestableElement
    TestableEnum --> TestableElement
    TestableReset --> TestableElement
    
    TestableAggregate --> PeekPokable
    TestableRecord --> TestableAggregate
    TestableVec --> TestableAggregate
    
    TestableClock --> Pokable
    
    style PeekPokable fill:#f9f9f9
    style TestableElement fill:#e8f4f8
    style TestableAggregate fill:#e8f4f8
```

**PeekPokeAPI Type Hierarchy**

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:15-73](), [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:155-283](), [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:134-153]()

### Basic Operations

**Peek**: Read the current value of a signal as a literal:
```scala
val value: UInt = dut.io.out.peek()
val bigIntValue: BigInt = dut.io.out.peekValue().asBigInt
```

**Poke**: Set the value of an input signal:
```scala
dut.io.in.poke(42.U)
dut.io.enable.poke(true.B)
```

**Expect**: Assert that a signal has an expected value:
```scala
dut.io.result.expect(12.U)
dut.io.valid.expect(true.B)
dut.io.status.expect(42)  // Can use BigInt directly
```

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:169-282]()

### Clock Control

The `TestableClock` implicit class adds clock stepping methods:

```scala
clock.step()              // Step 1 cycle with default period 10 timesteps
clock.step(cycles = 10)   // Step 10 cycles
clock.step(cycles = 5, period = 20)  // Custom period

// Step until condition or max cycles
clock.stepUntil(
  sentinelPort = dut.io.done,
  sentinelValue = 1,
  maxCycles = 100
)
```

The `step()` method ([src/main/scala/chisel3/simulator/PeekPokeAPI.scala:289-307]()):
- Toggles clock between 0 and 1
- Each phase lasts `period / 2` timesteps
- Calls `controller.run(0)` if `cycles == 0` to evaluate combinational logic

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:286-328]()

### Aggregate Types

**Record (Bundle)**: Peek/poke entire bundles as literals:
```scala
val bundleLit = dut.io.bundle.peek()
dut.io.bundle.poke(BundleType().Lit(_.field1 -> 1.U, _.field2 -> 2.U))
dut.io.bundle.expect(expectedBundle)
```

**Vec**: Peek/poke entire vectors:
```scala
val vecLit = dut.io.vec.peek()
dut.io.vec.poke(Vec(4, UInt(8.W)).Lit(0 -> 1.U, 1 -> 2.U, 2 -> 3.U, 3 -> 4.U))
dut.io.vec.expect(expectedVec)
```

**Partial Expectations**: Skip uninitialized elements using `expectPartial()`:
```scala
dut.io.bundle.expectPartial(
  BundleType().Lit(_.field1 -> 1.U, _.field2 -> DontCare)
)
```

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:381-444](), [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:446-503]()

### Implicit Conversions

The `PeekPokeAPI` trait provides implicit conversions from Chisel types to their testable equivalents:

| Chisel Type | Testable Type | Methods |
|-------------|---------------|---------|
| `Clock` | `TestableClock` | `step()`, `stepUntil()` |
| `Bool` | `TestableBool` | `peek()`, `poke()`, `expect()`, `peekBoolean()` |
| `UInt` | `TestableUInt` | `peek()`, `poke()`, `expect()` |
| `SInt` | `TestableSInt` | `peek()`, `poke()`, `expect()` (signed) |
| `Reset` | `TestableReset` | `peek()`, `poke()` |
| `EnumType` | `TestableEnum[T]` | `peek()`, `poke()`, `expect()` |
| `Record` | `TestableRecord[T]` | `peek()`, `poke()`, `expect()`, `expectPartial()` |
| `Vec[T]` | `TestableVec[T]` | `peek()`, `poke()`, `expect()`, `expectPartial()` |

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:552-573]()

### Error Handling

The framework throws typed exceptions for simulation failures:

**FailedExpectationException**: Thrown when `expect()` fails ([src/main/scala/chisel3/simulator/PeekPokeAPI.scala:84-113]()):
- Reports observed vs expected values
- Includes source location and code snippet
- Example: `FailedExpectationException(observed = 12, expected = 5, ...)`

**UninitializedElementException**: Thrown when expecting an aggregate with uninitialized fields ([src/main/scala/chisel3/simulator/PeekPokeAPI.scala:115-133]())

Sources: [src/main/scala/chisel3/simulator/PeekPokeAPI.scala:75-133]()

## ControlAPI: Simulation Controls

`ControlAPI` provides runtime control over simulation behavior, primarily waveform dumping:

```scala
def enableWaves(): Unit
def disableWaves(): Unit
```

These methods control the simulator's trace output in real-time. To use them:
1. Configure the backend with trace support (e.g., Verilator with `--trace`)
2. Optionally enable `enableWavesAtTimeZero` in `Settings`
3. Call `enableWaves()` or `disableWaves()` during simulation

Sources: [src/main/scala/chisel3/simulator/ControlAPI.scala:1-37]()

## Core Types

### ElaboratedModule[T]

`ElaboratedModule[T]` wraps a Chisel module after elaboration, storing metadata needed for simulation:

```scala
final class ElaboratedModule[T] private[simulator] (
  private[simulator] val wrapped: T,
  private[simulator] val ports:   Seq[(Data, ModuleInfo.Port)],
  private[simulator] val layers:  Seq[chisel3.layer.Layer]
)
```

- `wrapped`: The actual Chisel module instance
- `ports`: Mapping of Chisel `Data` to `ModuleInfo.Port` (name, gettable/settable)
- `layers`: Layer hierarchy from design elaboration
- Created by `Workspace.elaborateGeneratedModule()` ([src/main/scala/chisel3/simulator/package.scala:131-141]())

Sources: [src/main/scala/chisel3/simulator/package.scala:33-41]()

### SimulatedModule[T]

`SimulatedModule[T]` extends `AnySimulatedModule` and connects an `ElaboratedModule[T]` to a `Simulation.Controller`:

```scala
final class SimulatedModule[T] private[simulator] (
  private[simulator] val elaboratedModule: ElaboratedModule[T],
  controller:                              Simulation.Controller
) extends AnySimulatedModule(elaboratedModule.ports, controller) {
  def wrapped: T = elaboratedModule.wrapped
}
```

Provides:
- Access to the original module via `wrapped`
- Port mapping through `simulationPorts` (inherited from `AnySimulatedModule`)
- Automatic peek/poke command batching via `willPoke()`, `willPeek()`, `willEvaluate()`

Sources: [src/main/scala/chisel3/simulator/package.scala:46-51]()

### AnySimulatedModule

`AnySimulatedModule` is the base class for simulated modules, managing:

**Port Mapping** ([src/main/scala/chisel3/simulator/package.scala:58-74]()):
- Maps Chisel `Data` to `Simulation.Port` from svsim
- Supports identity views via `reifyIdentityView()`
- Throws exception for non-identity views (e.g., complex dataviews)

**Peek/Poke State** ([src/main/scala/chisel3/simulator/package.scala:78-102]()):
- `evaluateBeforeNextPeek`: Ensures `controller.run(0)` between poke and peek
- `shouldCompleteInFlightCommands`: Batches commands until `completeSimulation()`
- Accessed via `AnySimulatedModule.current` dynamic variable

Sources: [src/main/scala/chisel3/simulator/package.scala:52-111]()

### Workspace and Module Elaboration

The elaboration flow transforms Chisel modules to simulation-ready artifacts:

```mermaid
graph LR
    A["generateModule: () => T"] --> B["ChiselStage.execute()"]
    B --> C["CIRCT/firtool"]
    C --> D["SystemVerilog .sv files"]
    D --> E["Move to primarySourcesPath"]
    E --> F["getModuleInfoPorts()"]
    F --> G["ElaboratedModule[T]"]
    
    B --> H["DesignAnnotation<br/>(layers)"]
    H --> G
    
    F --> I["Infer port names<br/>from Bundle/Vec structure"]
    I --> F
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style G fill:#e8f4f8
```

**Workspace Elaboration Pipeline**

Key methods in `ChiselWorkspace` implicit class:

**generateWorkspaceSources()** ([src/main/scala/chisel3/simulator/package.scala:171-239]()):
- Invokes `ChiselStage.execute()` with `--target systemverilog --split-verilog`
- Moves generated `.sv`, `.v`, `.vh`, `.cc`, `.cpp`, `.h` files to `primarySourcesPath`
- Returns `GeneratedWorkspaceInfo` with DUT, test harnesses, and annotations

**getModuleInfoPorts()** ([src/main/scala/chisel3/simulator/package.scala:241-277]()):
- Traverses `Bundle` and `Vec` hierarchies to infer flat port names
- Filters out zero-width ports (optimized away by firtool)
- Maps ports as `isGettable`/`isSettable` based on `ActualDirection`

**elaborateGeneratedModule()** ([src/main/scala/chisel3/simulator/package.scala:131-141]()):
- Combines above steps
- Initializes `ModuleInfo` with port metadata
- Returns `ElaboratedModule[T]`

Sources: [src/main/scala/chisel3/simulator/package.scala:130-286]()

## Settings and Configuration

### Settings[T]

The `Settings[T]` class (not shown in provided files but referenced extensively) configures simulation behavior:

| Setting | Type | Description |
|---------|------|-------------|
| `preprocessorDefines` | `ElaboratedModule[T] => Map[String, String]` | Verilog preprocessor macros |
| `verilogLayers` | `LayerControl.Type` | Which layers to compile (EnableAll, DisableAll, etc.) |
| `plusArgs` | `Seq[PlusArg]` | SystemVerilog `$test$plusargs` / `$value$plusargs` |
| `randomization` | `Randomization` | Uninitialized register/memory values |
| `enableWavesAtTimeZero` | `Boolean` | Start waveform dumping immediately |

Factory methods:
- `Settings.default[T <: Module]`: For `Module` with implicit clock/reset
- `Settings.defaultRaw[T <: RawModule]`: For `RawModule` without defaults

Sources: Referenced in [src/main/scala/chisel3/simulator/Simulator.scala:233](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:123-131]()

### HasSimulator

`HasSimulator` is a type class that provides a `Simulator` implementation:

```scala
implicit val hasSimulator: HasSimulator = HasSimulator.simulators.verilator()
```

Typical usage in tests:
- `HasSimulator.simulators.verilator(verilatorSettings = ...)`: Configure Verilator backend
- `HasSimulator.simulators.vcs(vcsSettings = ...)`: Configure VCS backend

Sources: Referenced in [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:213-227]()

### Implicit Modifications

The simulation framework supports modifying compiler and simulator options via implicit parameters:

| Implicit | Type | Purpose |
|----------|------|---------|
| `ChiselOptionsModifications` | `Array[String] => Array[String]` | Modify Chisel compiler options |
| `FirtoolOptionsModifications` | `Array[String] => Array[String]` | Modify firtool options |
| `CommonSettingsModifications` | `CommonCompilationSettings => ...` | Modify svsim common settings |
| `BackendSettingsModifications` | `CompilationSettings => ...` | Modify backend-specific settings |

These allow tests to override defaults without changing the API surface.

Sources: [src/main/scala/chisel3/simulator/Simulator.scala:156-159]()

## ScalaTest Integration

The `scalatest.ChiselSim` trait integrates simulation with ScalaTest:

```scala
import chisel3.simulator.scalatest.ChiselSim
import org.scalatest.funspec.AnyFunSpec

class MySpec extends AnyFunSpec with ChiselSim {
  describe("MyModule") {
    it("should compute GCD") {
      simulate(new GCD()) { dut =>
        dut.io.a.poke(24.U)
        dut.io.b.poke(36.U)
        dut.clock.step(10)
        dut.io.result.expect(12.U)
      }
    }
  }
}
```

The ScalaTest integration adds:

**HasCliOptions** and **HasConfigMap**: Parse command-line options from ScalaTest's `configMap`
- Supports `-chisel-opt` flags (e.g., `-chisel-opt --dump-fir`)
- Supports `-firtool-opt` flags
- Supports `--emit-vcd` to enable waveform dumping

**TestingDirectory**: Automatic test output directory management
- Default: `test_run_dir/<class-name>/<test-name>/`
- Can be overridden via `HasTestingDirectory` implicit

Sources: [src/main/scala/chisel3/simulator/scalatest/package.scala:25-34]()

## EphemeralSimulator

`EphemeralSimulator` provides a simplified API for quick simulations without persistent artifacts:

```scala
import chisel3.simulator.EphemeralSimulator._

simulate(new MyModule()) { dut =>
  dut.io.in.poke(42.U)
  dut.clock.step()
  dut.io.out.expect(42.U)
}
```

Key differences from full `ChiselSim`:
- Automatically deletes output directory after simulation
- Uses temporary directory via `HasTestingDirectory.temporary(deleteOnExit = true)`
- Provides only `simulateRaw()` with peek/poke API
- No ScalaTest integration, configuration options, or persistent waveforms

Sources: [src/main/scala/chisel3/simulator/EphemeralSimulator.scala:1-34]()

## Example: Complete Simulation Workflow

```mermaid
sequenceDiagram
    participant User as Test Code
    participant SimAPI as SimulatorAPI
    participant Sim as Simulator
    participant WS as Workspace
    participant CIRCT as ChiselStage/firtool
    participant Backend as Backend (Verilator)
    participant Ctrl as Simulation.Controller
    
    User->>SimAPI: simulate(new MyModule()) { dut => ... }
    SimAPI->>Sim: simulator.simulate(module, settings)
    
    Sim->>WS: workspace.elaborateGeneratedModule()
    WS->>CIRCT: ChiselStage.execute(chiselOpts, firtoolOpts)
    CIRCT-->>WS: SystemVerilog files + annotations
    WS->>WS: getModuleInfoPorts(), initializeModuleInfo()
    WS-->>Sim: ElaboratedModule[T]
    
    Sim->>Backend: workspace.compile(backend, settings)
    Backend-->>Sim: Simulation (compiled executable)
    
    Sim->>Ctrl: simulation.runElaboratedModule(elaboratedModule) { ... }
    Ctrl->>Ctrl: Start simulation process
    
    loop User Stimulus
        User->>Ctrl: dut.io.in.poke(42.U)
        User->>Ctrl: dut.clock.step()
        User->>Ctrl: dut.io.out.expect(42.U)
    end
    
    Ctrl->>Ctrl: completeSimulation() / completeInFlightCommands()
    Ctrl-->>User: Simulation result
    
    User->>User: Assert/verify results
```

**End-to-End Simulation Sequence**

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:81-104](), [src/main/scala/chisel3/simulator/Simulator.scala:150-359](), [src/main/scala/chisel3/simulator/package.scala:113-128]()

---

# Page: Simulation Backends

# Simulation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/simulator/ControlAPI.scala](src/main/scala/chisel3/simulator/ControlAPI.scala)
- [src/main/scala/chisel3/simulator/EphemeralSimulator.scala](src/main/scala/chisel3/simulator/EphemeralSimulator.scala)
- [src/main/scala/chisel3/simulator/PeekPokeAPI.scala](src/main/scala/chisel3/simulator/PeekPokeAPI.scala)
- [src/main/scala/chisel3/simulator/Simulator.scala](src/main/scala/chisel3/simulator/Simulator.scala)
- [src/main/scala/chisel3/simulator/SimulatorAPI.scala](src/main/scala/chisel3/simulator/SimulatorAPI.scala)
- [src/main/scala/chisel3/simulator/package.scala](src/main/scala/chisel3/simulator/package.scala)
- [src/main/scala/chisel3/simulator/scalatest/package.scala](src/main/scala/chisel3/simulator/scalatest/package.scala)
- [src/test/resources/chisel3/simulator/Baz.sv](src/test/resources/chisel3/simulator/Baz.sv)
- [src/test/resources/chisel3/simulator/Qux.sv](src/test/resources/chisel3/simulator/Qux.sv)
- [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala](src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala)
- [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala](src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala)
- [src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala](src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala)
- [svsim/.clang-format](svsim/.clang-format)
- [svsim/src/main/resources/simulation-driver.cpp](svsim/src/main/resources/simulation-driver.cpp)
- [svsim/src/main/scala/Backend.scala](svsim/src/main/scala/Backend.scala)
- [svsim/src/main/scala/Workspace.scala](svsim/src/main/scala/Workspace.scala)
- [svsim/src/main/scala/vcs/Backend.scala](svsim/src/main/scala/vcs/Backend.scala)
- [svsim/src/main/scala/verilator/Backend.scala](svsim/src/main/scala/verilator/Backend.scala)
- [svsim/src/test/resources/Finish.sv](svsim/src/test/resources/Finish.sv)
- [svsim/src/test/resources/Initial.sv](svsim/src/test/resources/Initial.sv)
- [svsim/src/test/resources/SIntTest.sv](svsim/src/test/resources/SIntTest.sv)
- [svsim/src/test/scala/BackendSpec.scala](svsim/src/test/scala/BackendSpec.scala)
- [svsim/src/test/scala/Resources.scala](svsim/src/test/scala/Resources.scala)

</details>



## Purpose and Scope

This document describes the simulation backends supported by Chisel's simulation framework. Simulation backends provide the actual simulator implementations that execute Verilog code generated from Chisel designs. For information about the overall simulation framework, see [Simulation Framework](#6.1).

## Overview of the Simulation Backend System

Simulation backends in Chisel are implemented through the `svsim` package, which provides a consistent API for interacting with different hardware simulators. The system supports commercial simulators like Synopsys VCS and open-source alternatives like Verilator.

```mermaid
graph TD
    subgraph "User API Layer"
        User["User Test Code"] --> |uses| PeekPoke["Peek/Poke API"]
        PeekPoke --> |interacts with| Simulation["Simulation"]
    end
    
    subgraph "Backend Interface Layer"
        Simulation --> |uses| Backend["Backend Trait"]
        Backend --> |extended by| VCSBackend["VCS Backend"]
        Backend --> |extended by| VerilatorBackend["Verilator Backend"]
        Backend --> |can be extended by| CustomBackend["Custom Backend"]
    end
    
    subgraph "Execution Layer"
        VCSBackend --> |generates parameters for| VCS["VCS Simulator"]
        VerilatorBackend --> |generates parameters for| Verilator["Verilator"]
        CustomBackend --> |generates parameters for| OtherSim["Other Simulator"]
        
        VCS --> |produces| VCSBinary["Simulation Executable"]
        Verilator --> |produces| VerilatorBinary["Simulation Executable"]
        OtherSim --> |produces| OtherBinary["Simulation Executable"]
    end
    
    subgraph "Communication Layer"
        Simulation --> |starts and communicates with| SimProcess["Simulation Process"]
        SimProcess --> |reads from/writes to| VCSBinary
        SimProcess --> |reads from/writes to| VerilatorBinary
        SimProcess --> |reads from/writes to| OtherBinary
    end
```

Sources: [svsim/src/main/scala/Backend.scala](), [svsim/src/main/scala/Simulation.scala](), [svsim/src/main/scala/vcs/Backend.scala](), [svsim/src/main/scala/verilator/Backend.scala]()

## Backend Interface

All simulation backends implement the `Backend` trait, which defines the common interface that simulation backends must provide.

```mermaid
classDiagram
    class Backend {
        <<trait>>
        +type CompilationSettings <: Backend.Settings
        +generateParameters(outputBinaryName, topModuleName, additionalHeaderPaths, commonSettings, backendSpecificSettings): Backend.Parameters
        +escapeDefine(string): String
        +assertionFailed: Regex
    }
    
    class BackendParameters {
        +compilerPath: String
        +compilerInvocation: Parameters.Invocation
        +simulationInvocation: Parameters.Invocation
    }
    
    class Invocation {
        +arguments: Seq[String]
        +environment: Seq[(String, String)]
    }
    
    Backend ..> BackendParameters : "generates"
    BackendParameters *-- Invocation : "contains"
```

The key components of the `Backend` trait include:

- `CompilationSettings`: A backend-specific type that defines the settings for compilation
- `generateParameters`: Converts high-level settings into backend-specific parameters
- `escapeDefine`: Handles backend-specific escaping of preprocessor define directives
- `assertionFailed`: A regex pattern used to detect assertion failures in simulation output

Sources: [svsim/src/main/scala/Backend.scala:144-164]()

## Available Backends

Chisel provides two built-in simulation backends: VCS and Verilator.

### VCS Backend

The VCS backend interfaces with Synopsys VCS, a commercial simulator that offers high performance and advanced features like coverage analysis.

#### Initialization

The VCS backend requires certain environment variables to be set:
- `VCS_HOME`: Path to the VCS installation
- Either `SNPSLMD_LICENSE_FILE` or `LM_LICENSE_FILE`: Path to the license file

```scala
val backend = vcs.Backend.initializeFromProcessEnvironment()
```

#### Compilation Settings

VCS offers extensive settings for simulation and coverage:

| Setting Category | Description | Example Settings |
|------------------|-------------|------------------|
| Trace Settings | Control waveform tracing | VCD, VPD, FSDB formats |
| Coverage Settings | Control coverage collection | Line, condition, FSM, toggle, branch |
| Assertion Settings | Control assertion behavior | Max failures |
| License Settings | Control license behavior | Wait for license |

Sources: [svsim/src/main/scala/vcs/Backend.scala:243-256](), [svsim/src/main/scala/vcs/Backend.scala:258-284]()

### Verilator Backend

The Verilator backend interfaces with Verilator, an open-source Verilog/SystemVerilog simulator that compiles designs to optimized C++ models.

#### Initialization

The Verilator backend requires the `verilator` executable to be in the PATH:

```scala
val backend = verilator.Backend.initializeFromProcessEnvironment()
```

#### Compilation Settings

Verilator's settings are more focused on compilation optimization:

| Setting | Description |
|---------|-------------|
| traceStyle | Control waveform tracing (VCD) |
| outputSplit | Split generated C++ files for faster compilation |
| outputSplitCFuncs | Split generated C functions |
| disabledWarnings | Warnings to disable |
| disableFatalExitOnWarnings | Prevent warnings from causing compilation failure |
| enableAllAssertions | Enable all assertions |

Sources: [svsim/src/main/scala/verilator/Backend.scala:17-24](), [svsim/src/main/scala/verilator/Backend.scala:26-35]()

## Compilation Process

The compilation process converts a Chisel design to a simulation executable:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant WS as "Workspace"
    participant Backend as "Backend"
    participant BE as "Backend Engine (VCS/Verilator)"
    
    User->>WS: elaborate(moduleInfo)
    User->>WS: generateAdditionalSources()
    User->>WS: compile(backend)(settings)
    WS->>Backend: generateParameters(...)
    Backend->>WS: parameters
    WS->>WS: Create workingDirectory
    WS->>BE: Execute compiler with parameters
    BE->>WS: Compiled simulation executable
    WS->>User: Simulation object
```

The compilation process involves several steps:
1. Elaborate the module to get its structure
2. Generate additional sources needed for simulation
3. Generate backend-specific parameters
4. Set up the working directory
5. Execute the backend compiler
6. Return a `Simulation` object that can be used to run the simulation

Sources: [svsim/src/main/scala/Workspace.scala:336-523]()

## Simulation Execution

Once compiled, the simulation can be executed and controlled:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Sim as "Simulation"
    participant Ctrl as "Controller"
    participant Proc as "Simulation Process"
    
    User->>Sim: run(body)
    Sim->>Proc: Start simulation process
    Sim->>Ctrl: Create controller
    Sim->>User: Call body(controller)
    User->>Ctrl: port("name")
    Ctrl->>User: Port object
    User->>Ctrl: port.set(value)
    Ctrl->>Proc: Send SET command
    Proc->>Ctrl: Send ACK message
    User->>Ctrl: port.get()
    Ctrl->>Proc: Send GET command
    Proc->>Ctrl: Send BITS message
    Ctrl->>User: Value
    User->>Ctrl: run(timesteps)
    Ctrl->>Proc: Send RUN command
    Proc->>Ctrl: Send ACK message
    User->>Ctrl: completeInFlightCommands()
    Ctrl->>Proc: Flush commands and process responses
    User-->>Sim: Return from body
    Sim->>Ctrl: sendCommand(Done)
    Sim->>Proc: Wait for process to exit
    Sim->>User: Return result
```

The simulation execution provides a command/message interface:
1. User code calls `run` on the `Simulation` with a function that operates on a `Controller`
2. The `Controller` provides methods to interact with the simulation
3. Commands are sent to the simulation process and responses are processed
4. When the function returns, the simulation is gracefully shut down

Sources: [svsim/src/main/scala/Simulation.scala:9-102](), [svsim/src/main/scala/Simulation.scala:113-320]()

## Simulation Commands and Messages

Communication between the controller and simulation process uses a simple protocol:

### Commands (Controller to Simulation)

| Command | Format | Description |
|---------|--------|-------------|
| Done | `D` | Signal simulation to exit |
| Log | `L` | Request simulation log |
| GetBits | `G [s|u] <port id>` | Get port value (signed or unsigned) |
| SetBits | `S <port id> <value>` | Set port value |
| Run | `R <timesteps>` | Run for specified timesteps |
| Tick | `T <port id> <in-phase>,<out-of-phase>-<timesteps>*<max-cycles> [<sentinel id>=<value>]` | Clock port for specified cycles |
| Trace | `W [1|0]` | Enable/disable tracing |

### Messages (Simulation to Controller)

| Message | Format | Description |
|---------|--------|-------------|
| Ready | `r ready` | Simulation started successfully |
| Error | `e <message>` | Error occurred |
| Ack | `k ack` | Command acknowledged |
| Bits | `b <bit-width> <value>` | Port value |
| Log | `l <byte-count> <log data>` | Simulation log |

Sources: [svsim/src/main/resources/simulation-driver.cpp:77-154](), [svsim/src/main/scala/Simulation.scala:349-377]()

## Creating Custom Backends

You can create custom backends by implementing the `Backend` trait. This example shows a simple wrapper around the Verilator backend:

```scala
case class CustomVerilatorBackend(actualBackend: verilator.Backend) extends Backend {
  type CompilationSettings = verilator.Backend.CompilationSettings
  
  override def generateParameters(
    outputBinaryName:        String,
    topModuleName:           String,
    additionalHeaderPaths:   Seq[String],
    commonSettings:          CommonCompilationSettings,
    backendSpecificSettings: CompilationSettings
  ): Backend.Parameters = {
    actualBackend.generateParameters(
      outputBinaryName,
      topModuleName,
      additionalHeaderPaths,
      commonSettings,
      backendSpecificSettings
    )
  }

  override def escapeDefine(string: String): String = string

  override val assertionFailed = "^.*Assertion failed in.*".r
}
```

A custom backend must:
1. Define a `CompilationSettings` type
2. Implement `generateParameters` to convert settings to backend parameters
3. Implement `escapeDefine` for preprocessor defines
4. Define an `assertionFailed` regex to detect failures

Sources: [svsim/src/test/scala/BackendSpec.scala:127-148]()

## Using Simulation Backends

### Basic Example

```scala
// Initialize the backend
val backend = verilator.Backend.initializeFromProcessEnvironment()

// Create a workspace
val workspace = new svsim.Workspace("my_workspace")
workspace.reset()

// Add sources, elaborate, and generate additional sources
workspace.elaborateModule(moduleInfo)
workspace.generateAdditionalSources()

// Compile with the backend
val simulation = workspace.compile(backend)(
  workingDirectoryTag = "verilator",
  commonSettings = CommonCompilationSettings(),
  backendSpecificSettings = verilator.Backend.CompilationSettings(
    traceStyle = Some(verilator.Backend.CompilationSettings.TraceStyle.Vcd())
  ),
  customSimulationWorkingDirectory = None,
  verbose = false
)

// Run the simulation
simulation.run() { controller =>
  // Get ports to interact with
  val clock = controller.port("clock")
  val input = controller.port("input")
  val output = controller.port("output")
  
  // Enable tracing
  controller.setTraceEnabled(true)
  
  // Set inputs
  input.set(42)
  
  // Run simulation with clock ticking
  clock.tick(
    inPhaseValue = 0,
    outOfPhaseValue = 1,
    timestepsPerPhase = 1,
    maxCycles = 10,
    sentinel = None
  )
  
  // Check outputs
  output.check() { value =>
    println(s"Output: ${value.asBigInt}")
  }
}
```

Sources: [svsim/src/test/scala/BackendSpec.scala:257-321]()

## Advanced Features

### Coverage Analysis with VCS

VCS provides comprehensive coverage analysis capabilities:

```scala
val simulation = workspace.compile(backend)(
  workingDirectoryTag = "vcs",
  commonSettings = CommonCompilationSettings(),
  backendSpecificSettings = vcs.Backend.CompilationSettings(
    coverageSettings = vcs.Backend.CoverageSettings(
      line = true,
      cond = true,
      fsm = true,
      tgl = true,
      assert = true,
      branch = true
    ),
    toggleCoverageSettings = vcs.Backend.ToggleCoverageSettings(
      assign = true,
      portsonly = true
    ),
    branchCoverageSettings = vcs.Backend.BranchCoverageSettings(
      values = true
    )
  ),
  customSimulationWorkingDirectory = None,
  verbose = false
)
```

The coverage data will be stored in a VCS coverage database (.vdb file) that can be analyzed with VCS tools.

Sources: [svsim/src/test/scala/BackendSpec.scala:40-120]()

### PlusArgs Support

Both VCS and Verilator backends support Verilog plusargs for runtime configuration:

```scala
val simulation = workspace.compile(backend)(
  workingDirectoryTag = "verilator",
  commonSettings = CommonCompilationSettings(
    simulationSettings = CommonSimulationSettings.default.copy(
      plusArgs = Seq(
        new PlusArg(name = "value", value = Some("42")),
        new PlusArg(name = "enable_feature", value = None)
      )
    )
  ),
  backendSpecificSettings = compilationSettings,
  customSimulationWorkingDirectory = None,
  verbose = false
)
```

These plusargs can be accessed in Verilog using `$value$plusargs` and `$test$plusargs`.

Sources: [svsim/src/test/scala/BackendSpec.scala:472-507](), [svsim/src/test/resources/PlusArg.sv:1-15]()

## Conclusion

Simulation backends provide the connection between Chisel's high-level test API and the actual hardware simulators. The modular design allows for different simulators to be used with the same test code, providing flexibility and enabling both open-source and commercial simulation flows.

For more information on how to write tests using these backends, see [Testing Utilities](#6.3).

---

# Page: Testing Utilities

# Testing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/chisel3/simulator/ControlAPI.scala](src/main/scala/chisel3/simulator/ControlAPI.scala)
- [src/main/scala/chisel3/simulator/EphemeralSimulator.scala](src/main/scala/chisel3/simulator/EphemeralSimulator.scala)
- [src/main/scala/chisel3/simulator/PeekPokeAPI.scala](src/main/scala/chisel3/simulator/PeekPokeAPI.scala)
- [src/main/scala/chisel3/simulator/Simulator.scala](src/main/scala/chisel3/simulator/Simulator.scala)
- [src/main/scala/chisel3/simulator/SimulatorAPI.scala](src/main/scala/chisel3/simulator/SimulatorAPI.scala)
- [src/main/scala/chisel3/simulator/package.scala](src/main/scala/chisel3/simulator/package.scala)
- [src/main/scala/chisel3/simulator/scalatest/package.scala](src/main/scala/chisel3/simulator/scalatest/package.scala)
- [src/main/scala/chisel3/util/Counter.scala](src/main/scala/chisel3/util/Counter.scala)
- [src/test/resources/chisel3/simulator/Baz.sv](src/test/resources/chisel3/simulator/Baz.sv)
- [src/test/resources/chisel3/simulator/Qux.sv](src/test/resources/chisel3/simulator/Qux.sv)
- [src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala](src/test/scala-2/chiselTests/simulator/SimulatorSpec.scala)
- [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala](src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala)
- [src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala](src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala)

</details>



This page documents the testing utilities and patterns for writing unit tests with Chisel, focusing on ScalaTest integration, test configuration management, and best practices. For general simulation APIs, see page 7.1. For simulation backends, see page 7.2.

## Overview

Chisel provides testing utilities that integrate with ScalaTest to streamline hardware verification. The core components include:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `ChiselSim` trait | ScalaTest integration | Combines simulation APIs with test utilities |
| `HasConfigMap` | Test configuration | Access to ScalaTest configuration map |
| `HasTestingDirectory` | Directory management | Automatic test artifact organization |
| CLI options traits | Command-line control | Override simulator settings from command line |

**Diagram: Testing Utilities Architecture**

```mermaid
graph TB
    subgraph "ScalaTest Test Suite"
        TestClass["Test Class<br/>(extends AnyFunSpec)"]
    end
    
    subgraph "ChiselSim Trait Hierarchy"
        ChiselSimTrait["chisel3.simulator.scalatest.ChiselSim"]
        BaseChiselSim["chisel3.simulator.ChiselSim"]
        HasConfigMap["HasConfigMap"]
        HasCliOptions["HasCliOptions"]
        TestingDirectory["TestingDirectory"]
    end
    
    subgraph "Simulation APIs"
        SimulatorAPI["SimulatorAPI<br/>(simulate, simulateRaw)"]
        PeekPokeAPI["PeekPokeAPI<br/>(peek, poke, expect)"]
        ControlAPI["ControlAPI<br/>(enableWaves)"]
    end
    
    TestClass --> ChiselSimTrait
    ChiselSimTrait --> BaseChiselSim
    ChiselSimTrait --> HasConfigMap
    ChiselSimTrait --> HasCliOptions
    ChiselSimTrait --> TestingDirectory
    
    BaseChiselSim --> SimulatorAPI
    BaseChiselSim --> PeekPokeAPI
    BaseChiselSim --> ControlAPI
    
    style ChiselSimTrait fill:#e8e8e8
    style BaseChiselSim fill:#e8e8e8
```

Sources: [src/main/scala/chisel3/simulator/scalatest/package.scala:1-37](), [src/main/scala/chisel3/simulator/package.scala:28-29]()

## ChiselSim Trait

The `chisel3.simulator.scalatest.ChiselSim` trait provides a complete testing environment by combining simulation APIs with ScalaTest infrastructure. Tests extend this trait to gain access to simulation methods.

**Diagram: ChiselSim Trait Composition**

```mermaid
graph LR
    subgraph "chisel3.simulator.scalatest.ChiselSim"
        A["HasCliOptions"]
        B["HasConfigMap"]
        C["Cli.ChiselOpts"]
        D["Cli.EmitVcd"]
        E["Cli.FirtoolOpts"]
        F["TestingDirectory"]
        G["chisel3.simulator.ChiselSim"]
    end
    
    subgraph "Base APIs"
        G1["ControlAPI"]
        G2["PeekPokeAPI"]
        G3["SimulatorAPI"]
    end
    
    G --> G1
    G --> G2
    G --> G3
```

### Basic Test Structure

A typical test class structure:

```scala
import chisel3.simulator.scalatest.ChiselSim
import org.scalatest.funspec.AnyFunSpec
import org.scalatest.matchers.should.Matchers

class MyModuleSpec extends AnyFunSpec with Matchers with ChiselSim {
  describe("MyModule") {
    it("should perform basic operation") {
      simulate(new MyModule) { dut =>
        dut.io.input.poke(5.U)
        dut.clock.step()
        dut.io.output.expect(10.U)
      }
    }
  }
}
```

The `ChiselSim` trait provides these simulation methods:

| Method | Module Type | Initialization | Use Case |
|--------|-------------|----------------|----------|
| `simulate` | `Module` | Automatic reset | Standard modules with clock/reset |
| `simulateRaw` | `RawModule` | Manual control | Modules without implicit clock/reset |
| `simulateTests` | `HasTests` | Per-test harness | Inline test verification |

Sources: [src/main/scala/chisel3/simulator/scalatest/package.scala:25-34](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:19-47]()

### Simulation Options

Tests can customize simulation behavior through parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `chiselOpts` | `Array[String]` | Chisel elaboration options |
| `firtoolOpts` | `Array[String]` | CIRCT firtool options |
| `settings` | `Settings[T]` | Simulation-specific settings |
| `subdirectory` | `Option[String]` | Test artifact subdirectory |

Example with custom settings:

```scala
simulate(
  new MyModule,
  chiselOpts = Array("--dump-fir"),
  firtoolOpts = Array("--strip-debug-info"),
  settings = Settings.default.copy(
    enableWavesAtTimeZero = true,
    randomization = Randomization.random
  )
) { dut => 
  // test body
}
```

Sources: [src/main/scala/chisel3/simulator/SimulatorAPI.scala:81-104](), [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:294-313]()

## HasConfigMap

The `HasConfigMap` trait provides access to ScalaTest's configuration map, which can pass parameters from the command line or build configuration into tests.

**Diagram: Configuration Access Flow**

```mermaid
graph LR
    subgraph "Test Invocation"
        CLI["sbt 'testOnly <TestName>'"]
        BuildConfig["build.sbt configuration"]
    end
    
    subgraph "ScalaTest Framework"
        ConfigMap["configMap: Map[String, Any]"]
    end
    
    subgraph "Test Class"
        HasConfigMapTrait["HasConfigMap trait"]
        TestMethod["test method"]
    end
    
    CLI --> ConfigMap
    BuildConfig --> ConfigMap
    ConfigMap --> HasConfigMapTrait
    HasConfigMapTrait --> TestMethod
```

### Usage

The `configMap` field is available within test methods (inside `it`, `describe` blocks):

```scala
class MySpec extends AnyFunSpec with HasConfigMap with ChiselSim {
  it("should use config values") {
    val iterations = configMap.getOrElse("iterations", 100).asInstanceOf[Int]
    simulate(new MyModule) { dut =>
      for (_ <- 0 until iterations) {
        // test logic
      }
    }
  }
}
```

**Important:** `configMap` must only be accessed inside test methods. Accessing it outside test context (e.g., in class initialization) will throw a `RuntimeException`.

Sources: [src/test/scala-2/chiselTests/testing/scalatest/HasConfigMapSpec.scala:1-27](), [src/main/scala/chisel3/simulator/scalatest/package.scala:27]()

## Testing Directory Management

The `TestingDirectory` trait (part of `ChiselSim`) automatically manages test artifact directories. By default, tests write to `build/chiselsim/<TestClassName>/<testDescription>/`.

### Custom Directory Configuration

Override the default directory using implicit `HasTestingDirectory`:

```scala
implicit val customDirectory = new HasTestingDirectory {
  override def getDirectory = 
    FileSystems.getDefault().getPath("my_custom_dir")
}

simulate(new Foo()) { _ => }(
  hasSimulator = implicitly[HasSimulator],
  testingDirectory = customDirectory,
  // other implicits
)
```

### Subdirectory Organization

Use the `subdirectory` parameter to organize related tests:

```scala
simulate(new MyModule, subdirectory = Some("feature_tests")) { dut =>
  // Test artifacts go to:
  // build/chiselsim/<TestClass>/feature_tests/...
}
```

Sources: [src/test/scala-2/chiselTests/simulator/scalatest/ChiselSimSpec.scala:149-210](), [src/main/scala/chisel3/simulator/SimulatorAPI.scala:39-60]()

## Command Line Options

The `ChiselSim` trait includes several CLI option traits that allow test configuration from the command line:

**Diagram: CLI Options Processing**

```mermaid
graph TB
    subgraph "CLI Option Traits"
        ChiselOpts["Cli.ChiselOpts"]
        FirtoolOpts["Cli.FirtoolOpts"]
        EmitVcd["Cli.EmitVcd"]
    end
    
    subgraph "Option Processing"
        ConfigMap["configMap"]
        Modifications["ChiselOptionsModifications<br/>FirtoolOptionsModifications"]
    end
    
    subgraph "Simulation"
        Elaborate["Chisel Elaboration"]
        Compile["CIRCT Compilation"]
        Waveforms["Waveform Dumping"]
    end
    
    ChiselOpts --> Modifications
    FirtoolOpts --> Modifications
    EmitVcd --> ConfigMap
    
    Modifications --> Elaborate
    Modifications --> Compile
    ConfigMap --> Waveforms
```

### Available CLI Options

| Trait | Option | Effect |
|-------|--------|--------|
| `Cli.ChiselOpts` | `--chisel-opts` | Pass options to Chisel elaboration |
| `Cli.FirtoolOpts` | `--firtool-opts` | Pass options to firtool |
| `Cli.EmitVcd` | `--emit-vcd` | Enable waveform dumping |

Example invocation:

```bash
sbt 'testOnly MySpec -- --emit-vcd --firtool-opts="--lowering-options=disallowLocalVariables"'
```

Sources: [src/main/scala/chisel3/simulator/scalatest/package.scala:28-31]()

## Best Practices

1. **Reset Handling**: Always initialize counters properly and consider reset conditions in your tests
2. **Range Selection**: Choose counter ranges that efficiently cover your test cases
3. **Wrap Detection**: Use wrap signals to detect test completion or sequence boundaries
4. **Parameterization**: Create parameterized test benches with configurable counter sizes to enable scalable tests

## Related Utilities

While the Counter is a fundamental testing utility, it is often used alongside other testing components in the Chisel ecosystem:

- **DecoupledDriver**: For testing interfaces with ready/valid handshaking
- **ValidDriver**: For testing interfaces with valid signals
- **PeekPokeTester**: For direct manipulation of input/output signals
- **ExpectUtils**: For verifying expected values during simulation

For more information on these components, refer to the [Simulation Framework](#6.1) documentation.

Sources: [src/main/scala/chisel3/util/Counter.scala](https://github.com/chipsalliance/chisel)

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [README.md](README.md)
- [SETUP.md](SETUP.md)

</details>



This document provides an overview for contributing to the Chisel project itself—the compiler, standard library, and associated tooling. It covers setting up your development environment, understanding the contribution workflow, and testing your changes locally.

**Scope**: This page focuses on contributing to the Chisel repository at https://github.com/chipsalliance/chisel. For information about using Chisel in your own hardware projects, see [Getting Started](#2). For detailed information about the build system, see [Build System](#8.1); for CI/CD infrastructure, see [CI/CD Pipeline](#8.2); for code contribution guidelines, see [Contributing Code](#8.3); and for repository organization, see [Repository Structure](#8.4).

## Prerequisites

To develop Chisel locally, you need several tools installed on your system:

| Tool | Purpose | Version Guidance |
|------|---------|------------------|
| JDK | Run Scala compiler and build tools | Java 8 or later |
| SBT or Mill | Build Chisel from source | Latest stable |
| firtool | Generate Verilog from FIRRTL | Version specified in `etc/circt.json` |
| Verilator | Run simulation tests | v5.0+ recommended |
| Yosys | Required for some tests | Latest from OSS CAD Suite |
| Espresso | Logic minimization tests | v2.4+ |
| Slang | SystemVerilog parsing tests | v7.0+ |
| FileCheck | Verify test outputs | LLVM 12+ |

Sources: [SETUP.md:1-141](), [README.md:293-309](), [.github/workflows/test.yml:51-65]()

### Installation Quick Start

**Ubuntu/Debian:**
```bash
# Install JDK and SBT
sudo apt-get install default-jdk
# Follow https://www.scala-sbt.org/download.html for SBT

# Install firtool
wget -q -O - https://github.com/llvm/circt/releases/download/firtool-1.56.1/circt-full-shared-linux-x64.tar.gz | tar -zx
export PATH=$PATH:$PWD/firtool-1.56.1/bin

# Install FileCheck
sudo apt install llvm-19-tools
export PATH=$PATH:/usr/lib/llvm-19/bin
```

**macOS:**
```bash
brew install sbt verilator
# Download firtool as shown above for Linux
```

Sources: [SETUP.md:14-87](), [SETUP.md:107-140]()

## Getting the Source Code

Clone the repository and verify you can build it:

```bash
git clone https://github.com/chipsalliance/chisel.git
cd chisel
./mill chisel[].compile
```

The Mill build tool (referenced via `./mill`) will automatically download dependencies and compile the project. The `chisel[]` syntax refers to all cross-compiled Scala versions (typically 2.13 and 3).

Sources: [README.md:295-301]()

## Development Workflow

```mermaid
graph TB
    Fork["Fork Repository on GitHub"]
    Clone["Clone Your Fork Locally"]
    Branch["Create Feature Branch"]
    Develop["Make Changes to Source Code"]
    Format["Run scalafmt"]
    Test["Run Tests Locally"]
    Commit["Commit Changes"]
    Push["Push to Your Fork"]
    PR["Open Pull Request"]
    Review["Code Review Process"]
    Merge["Merge to main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Format
    Format --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Merge
    
    Test -.-> Develop
    Review -.-> Develop
```

**Contributor Workflow Diagram**: Shows the complete cycle from forking the repository through code review to merging.

Sources: [README.md:244-246]()

### Step-by-Step Contribution Process

1. **Fork and Clone**: Fork the repository on GitHub, then clone your fork locally

2. **Create a Branch**: Create a feature branch for your changes
   ```bash
   git checkout -b my-feature-branch
   ```

3. **Make Changes**: Edit source files in the appropriate module directories (see [Repository Structure](#8.4))

4. **Format Code**: Run the Scalafmt code formatter
   ```bash
   ./mill __.checkFormat  # Check formatting
   ./mill __.reformat     # Auto-format all files
   ```

5. **Test Locally**: Run the test suite (see Testing section below)

6. **Commit and Push**: Commit your changes and push to your fork

7. **Open Pull Request**: Create a PR on GitHub targeting the `main` branch

Sources: [.scalafmt.conf:1-33](), [.github/workflows/test.yml:208-211]()

## Project Structure

Chisel consists of multiple sub-projects compiled separately:

```mermaid
graph TB
    subgraph "Core Modules"
        macros["macros<br/>(Scala macros)"]
        firrtl["firrtl<br/>(Legacy FIRRTL compiler remnants)"]
        svsim["svsim<br/>(SystemVerilog simulation)"]
        core["core<br/>(Main Chisel compiler)"]
    end
    
    subgraph "Build Outputs"
        plugin["plugin<br/>(Scala compiler plugin)"]
        main["src/main<br/>(Standard library + util)"]
        stdlib["stdlib<br/>(Experimental std library)"]
        chisel["chisel<br/>(Unified artifact)"]
    end
    
    subgraph "Testing"
        tests["Test Suites"]
        integration["Integration Tests"]
        lit["Lit Tests"]
    end
    
    core --> firrtl
    core --> svsim
    core --> macros
    main --> core
    stdlib --> core
    chisel --> core
    chisel --> plugin
    chisel --> main
    chisel --> firrtl
    chisel --> svsim
    
    tests --> core
    tests --> main
    integration --> chisel
    lit --> chisel
```

**Project Module Dependencies**: Shows how the sub-projects depend on each other and aggregate into the final `chisel` artifact.

| Module | Path | Purpose |
|--------|------|---------|
| `macros` | [macros/]() | Scala macros used throughout Chisel |
| `firrtl` | [firrtl/]() | Vestigial Scala FIRRTL compiler code |
| `svsim` | [svsim/]() | SystemVerilog simulation backend |
| `core` | [core/]() | Core Chisel language implementation |
| `plugin` | [plugin/]() | Scalac compiler plugin |
| `src/main` | [src/main/]() | Standard library and utilities |
| `stdlib` | [stdlib/]() | Experimental standard library |

Sources: [README.md:354-365]()

### Key Directories

The repository is organized as follows:

```
chisel/
├── core/              # Core compiler (Builder, Data types, FIRRTL generation)
├── firrtl/            # Legacy FIRRTL compiler remnants
├── macros/            # Scala macro definitions
├── plugin/            # Scala compiler plugin
├── svsim/             # Simulation infrastructure
├── src/main/          # Standard library (chisel3.util.*)
├── stdlib/            # Experimental standard library
├── .github/           # CI/CD workflow definitions
│   └── workflows/
│       ├── test.yml   # Main testing workflow
│       └── ...
├── build.mill         # Mill build configuration
└── README.md          # Project documentation
```

Sources: [README.md:354-365](), [.github/workflows/test.yml:1-338]()

## Testing Your Changes

Chisel has a comprehensive test suite covering multiple aspects:

```mermaid
graph LR
    subgraph "Test Types"
        Unit["Unit Tests<br/>(ScalaTest)"]
        Lit["Lit Tests<br/>(FileCheck)"]
        Integration["Integration Tests"]
        Mima["Binary Compatibility<br/>(MiMa)"]
        Format["Code Formatting<br/>(scalafmt)"]
    end
    
    subgraph "Test Commands"
        MillTest["./mill chisel[_].test"]
        LitTest["./mill lit.cross[].run"]
        IntTest["./mill integration-tests.cross[].test"]
        MimaTest["./mill __.mimaReportBinaryIssues"]
        FmtTest["./mill __.checkFormat"]
    end
    
    subgraph "Dependencies"
        Verilator["Verilator"]
        FileCheck["FileCheck"]
        Yosys["Yosys"]
        Espresso["Espresso"]
        Slang["Slang"]
    end
    
    Unit --> MillTest
    Lit --> LitTest
    Integration --> IntTest
    Mima --> MimaTest
    Format --> FmtTest
    
    MillTest --> Verilator
    MillTest --> Yosys
    LitTest --> FileCheck
    IntTest --> Verilator
```

**Testing Infrastructure**: Shows the different test types, their corresponding commands, and required external dependencies.

Sources: [.github/workflows/test.yml:1-338](), [README.md:303-315]()

### Running Tests Locally

**All Unit Tests:**
```bash
./mill chisel[].test
```
This runs the main test suite across all Scala versions. Note that `chisel[]` expands to cross-compiled versions (e.g., `chisel[2.13]`, `chisel[3]`).

**Specific Test Suite:**
```bash
./mill core.cross[2.13].test
./mill svsim.cross[2.13].test
```

**With Full Output:**
```bash
./mill -j0 chisel[_].test -oF
```
The `-j0` flag disables parallelism, and `-oF` shows full test output.

**Lit Tests** (require FileCheck):
```bash
./mill lit.cross[].run
```

**Format Check:**
```bash
./mill __.checkFormat
```

**Binary Compatibility:**
```bash
./mill __.mimaReportBinaryIssues
```

Sources: [README.md:311-315](), [.github/workflows/test.yml:92-93](), [.github/workflows/test.yml:138](), [.github/workflows/test.yml:155](), [.github/workflows/test.yml:211]()

### CI Test Matrix

The CI system runs tests across multiple configurations:

| Job | Purpose | Command |
|-----|---------|---------|
| `ci` | Unit tests across Scala versions | `./mill -j0 firrtl.cross[].test + svsim.cross[].test + chisel[_].test` |
| `lit` | FileCheck-based tests | `./mill lit.cross[].run` |
| `mima` | Binary compatibility | `./mill __.mimaReportBinaryIssues` |
| `mill` | Build verification | `./mill compileAll` |
| `doc` | Format checking | `./mill __.checkFormat` |
| `integration` | Integration tests | `./mill -j0 integration-tests.cross[].test` |
| `benchmark` | Performance tests | `./mill benchmark.runJmh` |
| `std` | Standard library | `./mill stdlib.cross[_].compile` |
| `website` | Website build | `make -C website build` |

Sources: [.github/workflows/test.yml:41-332]()

## Publishing Local Versions

To test Chisel changes in other projects, publish a local SNAPSHOT version:

```bash
# Publish to local Ivy repository
./mill unipublish.publishLocal
```

This places compiled artifacts in `~/.ivy2/local/org.chipsalliance/`. The version string is automatically determined by Git state and appears as `<version>+<n>-<commit>-SNAPSHOT`.

**Check Current Version:**
```bash
./mill show unipublish.publishVersion
# Example output: 7.1.1+16-767b9eb3-SNAPSHOT
```

**Use in Other Projects:**

In your downstream project's `build.sbt`:
```scala
val chiselVersion = "7.1.1+16-767b9eb3-SNAPSHOT"
addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
```

**Clean Local Cache:**
```bash
rm -rf ~/.ivy2/local/org.chipsalliance/
```

Sources: [README.md:317-338]()

## Code Style and Formatting

Chisel uses Scalafmt for consistent code formatting. The configuration is in [.scalafmt.conf:1-33]().

**Key Style Rules:**
- Maximum line length: 120 characters
- Scala 2.13 source compatibility with Scala 3 dialect
- Alignment enabled for most constructs
- Rewrite rules: `SortImports`, `PreferCurlyFors`, `AvoidInfix`

**Format Configuration:**
```scala
version = 3.8.5
runner.dialect = scala213source3
maxColumn = 120
align = most
rewrite.rules = [SortImports, PreferCurlyFors, AvoidInfix]
```

The CI system automatically checks formatting in all pull requests via the `doc` job.

Sources: [.scalafmt.conf:1-33](), [.github/workflows/test.yml:196-211]()

## Development Environment Tips

**Ignored Files:**

The [.gitignore:1-28]() file specifies which files Git should ignore:
- Build outputs: `out/`, `target/`, `build/`
- Generated files: `*.fir`, `*.v`, `test_run_dir/`
- IDE files: `.idea`, `.vscode`, `.metals`, `.bloop`
- Mill artifacts: `.scala-build`, `.bsp`

**IDE Setup:**

Most contributors use IntelliJ IDEA or Metals (VS Code). After cloning:
1. Import as an SBT or Mill project
2. Let the IDE index the codebase
3. Install Scala plugin if not already present

Sources: [.gitignore:1-28]()

## Understanding the Architecture

Before contributing, understanding Chisel's three-phase architecture helps:

```mermaid
graph TB
    subgraph "Phase 1: Elaboration"
        UserCode["User Chisel Code"]
        Builder["Builder<br/>(chisel3.internal.Builder)"]
        DynamicContext["DynamicContext<br/>(Global state)"]
    end
    
    subgraph "Phase 2: FIRRTL Generation"
        ChiselIR["Chisel Internal IR<br/>(chisel3.firrtl.*)"]
        Converter["FIRRTL Converter"]
        FirrtlIR["FIRRTL IR"]
        Serializer["FIRRTL Serializer"]
    end
    
    subgraph "Phase 3: Hardware Generation"
        ChiselStage["ChiselStage"]
        CIRCTStage["CIRCTStage"]
        Firtool["firtool<br/>(CIRCT binary)"]
        Verilog["SystemVerilog Output"]
    end
    
    UserCode --> Builder
    Builder --> DynamicContext
    DynamicContext --> ChiselIR
    ChiselIR --> Converter
    Converter --> FirrtlIR
    FirrtlIR --> Serializer
    Serializer --> ChiselStage
    ChiselStage --> CIRCTStage
    CIRCTStage --> Firtool
    Firtool --> Verilog
```

**Chisel Compilation Architecture**: The three-phase compilation flow from user code to hardware.

**Phase 1 - Elaboration**: The `Builder` in `chisel3.internal.Builder` maintains global elaboration state, constructing the hardware graph as user code executes.

**Phase 2 - FIRRTL Generation**: The `Converter` transforms Chisel's internal IR (`chisel3.firrtl.*`) into standard FIRRTL IR, which the `Serializer` outputs as text.

**Phase 3 - Hardware Compilation**: `ChiselStage` and `CIRCTStage` invoke the external `firtool` binary to generate SystemVerilog.

Sources: [README.md:340-352]()

### Component Responsibilities

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `Builder` | `chisel3.internal.Builder` | Global state management during elaboration |
| `Module` | `chisel3.Module` | Base class for hardware modules |
| `Data` | `chisel3.Data` | Base class for hardware types |
| IR Classes | `chisel3.firrtl.*` | Internal representation of circuits |
| `Converter` | `chisel3.firrtl.Converter` | Transform Chisel IR to FIRRTL IR |
| `Emitter` | `chisel3.firrtl.Emitter` | Serialize FIRRTL to text |
| `ChiselStage` | `chisel3.stage.ChiselStage` | High-level compilation API |

For deeper architectural details, see the [Compilation Pipeline](#6) documentation.

Sources: [README.md:340-352]()

## Getting Help

If you encounter issues or have questions:

1. **Check Documentation**: Review the [README.md:255-280]() and website documentation
2. **Search Issues**: Look for similar problems in GitHub Issues
3. **Gitter Chat**: Join the [Chisel Gitter channel](https://gitter.im/freechipsproject/chisel3) for quick questions
4. **Dev Meetings**: Chisel development meetings occur Mondays 9-10am PT, with notes at the link in [README.md:269-273]()
5. **File an Issue**: For bugs or feature requests, open a GitHub issue with a minimal reproduction

Sources: [README.md:255-273]()

## Next Steps

- **Build System Details**: See [Build System](#8.1) for SBT/Mill configuration and cross-compilation
- **CI/CD Infrastructure**: See [CI/CD Pipeline](#8.2) for GitHub Actions workflows and release process
- **Contribution Guidelines**: See [Contributing Code](#8.3) for PR guidelines and code review process
- **Repository Layout**: See [Repository Structure](#8.4) for detailed module organization

Sources: [README.md:1-385]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/chisel-example.scala](.github/scripts/chisel-example.scala)
- [.github/scripts/generate-scala-cli-example.sh](.github/scripts/generate-scala-cli-example.sh)
- [.github/workflows/ci-circt-nightly.yml](.github/workflows/ci-circt-nightly.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala](benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala)
- [build.mill](build.mill)
- [docs/package.mill](docs/package.mill)
- [docs/src/cookbooks/testing.md](docs/src/cookbooks/testing.md)
- [docs/src/installation.md](docs/src/installation.md)
- [lit/package.mill](lit/package.mill)
- [mill](mill)
- [plugin/package.mill](plugin/package.mill)
- [release.mill](release.mill)
- [src/main/scala/chisel3/testing/scalatest/HasConfigMap.scala](src/main/scala/chisel3/testing/scalatest/HasConfigMap.scala)

</details>



The Chisel build system uses Mill as its primary build tool. The build configuration manages cross-compilation for Scala 2.13 and Scala 3, aggregates multiple modules into a single published artifact, and orchestrates dependencies on external tools like firtool.

## Overview

Chisel uses [Mill](https://mill-build.com) for its build system, defined primarily in [build.mill:1-331]() and [release.mill:1-186](). The build supports both SBT and Mill for end users, with Mill being the primary development tool.

```mermaid
graph TB
    subgraph "Build Inputs"
        buildmill["build.mill"]
        releasemill["release.mill"]
        millwrapper["mill script"]
        circtjson["etc/circt.json"]
    end
    
    subgraph "Build Tool"
        millexec["Mill 1.0.6"]
    end
    
    subgraph "Build Modules"
        v["v (version & config)"]
        chisel["chisel cross-module"]
        core["core cross-module"]
        firrtl["firrtl cross-module"]
        svsim["svsim cross-module"]
        macros["macros cross-module"]
        plugin["plugin cross-module"]
        unipublish["unipublish aggregator"]
    end
    
    subgraph "External Tools"
        firtool["firtool (CIRCT)"]
        verilator["Verilator"]
        filecheck["FileCheck"]
    end
    
    buildmill --> millexec
    releasemill --> millexec
    circtjson --> v
    millwrapper --> millexec
    
    v --> chisel
    v --> plugin
    v --> unipublish
    
    core --> chisel
    firrtl --> chisel
    svsim --> chisel
    macros --> core
    plugin --> chisel
    
    chisel --> unipublish
    core --> unipublish
    firrtl --> unipublish
    svsim --> unipublish
    macros --> unipublish
    
    unipublish --> firtool
    chisel --> verilator
    chisel --> filecheck
```

Sources: [build.mill:1-331](), [release.mill:1-186](), [mill:1-328]()

## Mill Build Tool

The repository includes a Mill wrapper script at [mill:1-328]() that automatically downloads and manages the Mill version. The Mill version is specified in the build file header using the special comment syntax `//| mill-version: 1.0.6` at [build.mill:1]().

The wrapper script:
- Checks for `.mill-version` file or `//| mill-version:` comment in build file
- Downloads Mill binary from Maven Central or GitHub releases
- Caches downloaded versions in `~/.cache/mill/download`
- Attempts to use system-installed Mill if version matches

Sources: [mill:1-328](), [build.mill:1]()

## Project Modules

Chisel consists of five core compilation units that are cross-compiled for Scala 2.13 and Scala 3:

```mermaid
graph TB
    subgraph "Core Modules (Cross-Compiled)"
        macros["macros<br/>Scala macros"]
        firrtl["firrtl<br/>Legacy FIRRTL IR"]
        svsim["svsim<br/>SystemVerilog simulator"]
        core["core<br/>Main Chisel implementation"]
        chisel["chisel (src/main)<br/>Utilities and stdlib"]
    end
    
    subgraph "Additional Modules"
        plugin["plugin<br/>Compiler plugin"]
        stdlib["stdlib<br/>Standard library"]
        integrationtests["integration-tests<br/>Integration tests"]
        lit["lit<br/>Lit tests"]
        docs["docs<br/>Documentation"]
        benchmark["benchmark<br/>JMH benchmarks"]
    end
    
    subgraph "Aggregator"
        unipublish["unipublish<br/>Single artifact publisher"]
    end
    
    macros --> core
    firrtl --> core
    svsim --> core
    core --> chisel
    
    chisel --> stdlib
    chisel --> integrationtests
    chisel --> lit
    chisel --> docs
    chisel --> benchmark
    
    macros --> unipublish
    firrtl --> unipublish
    svsim --> unipublish
    core --> unipublish
    chisel --> unipublish
    
    plugin -.-> chisel
```

The module dependency structure is defined at [build.mill:62-78]() in the `v.buildUnits()` method. Each module extends traits defined in [build.mill:203-240]():
- `ChiselCrossModule`: Base cross-compilation support
- `HasScala2MacroAnno`: Adds `-Ymacro-annotations` for Scala 2
- `HasScalaPlugin`: Configures chisel-plugin
- `HasCommonOptions`: Common scalac options

Sources: [build.mill:62-78](), [build.mill:203-240](), [build.mill:296-328](), [README.md:354-365]()

## Cross-Compilation

Chisel cross-compiles for multiple Scala versions defined at [build.mill:18-21]() and [build.mill:48-58]():

| Configuration | Value | Definition |
|--------------|-------|------------|
| Scala 2.13 minor versions | 0-18 | `scala213MinorVersion = 18` at [build.mill:18]() |
| Scala 3 version | 3.4 | `scala3MinorVersion = "3.4"` at [build.mill:21]() |
| Default cross versions | `["2.13", "3"]` | `scalaCrossVersions` at [build.mill:48]() |
| Default Scala version | 2.13.18 | Computed via `scalaCrossToVersion` at [build.mill:50-53]() |

The cross-compilation system works through:

1. **Cross module syntax**: `chisel[2.13]` or `chisel[3]` selects Scala version
2. **Empty bracket notation**: `chisel[]` uses first version in list (2.13)
3. **ChiselCrossModule trait**: Converts cross version to full version at [build.mill:203-206]()

The plugin has special cross-compilation handling at [build.mill:40-46]() - it compiles for every minor Scala 2.13 version (2.13.0 through 2.13.18) plus Scala 3, but Java 21+ requires Scala 2.13.11+ so versions 2.13.0-2.13.10 are skipped on newer JVMs.

```mermaid
graph LR
    subgraph "Scala Versions"
        s213["Scala 2.13.0-2.13.18"]
        s3["Scala 3.4"]
    end
    
    subgraph "Cross Modules"
        chisel213["chisel[2.13]"]
        chisel3["chisel[3]"]
        plugin213_0["plugin[2.13.0]"]
        plugin213_18["plugin[2.13.18]"]
        plugin3["plugin[3.4]"]
    end
    
    subgraph "Published Artifacts"
        chisel_213["chisel_2.13"]
        chisel_3["chisel_3"]
        plugin_213_0["chisel-plugin_2.13.0"]
        plugin_213_18["chisel-plugin_2.13.18"]
        plugin_3["chisel-plugin_3.4"]
    end
    
    s213 --> chisel213
    s3 --> chisel3
    s213 --> plugin213_0
    s213 --> plugin213_18
    s3 --> plugin3
    
    chisel213 --> chisel_213
    chisel3 --> chisel_3
    plugin213_0 --> plugin_213_0
    plugin213_18 --> plugin_213_18
    plugin3 --> plugin_3
```

Sources: [build.mill:18-58](), [build.mill:203-206](), [plugin/package.mill:19-58]()

## Dependencies

### Scala Library Dependencies

Maven dependencies are defined in the `v` object at [build.mill:84-100]():

| Dependency | Version | Usage |
|-----------|---------|-------|
| `os-lib` | 0.10.7 | File system operations |
| `upickle` | 3.3.1 | JSON parsing (for circt.json) |
| `firtool-resolver` | 2.0.1 | Manages firtool downloads |
| `scalatest` | 3.2.19 | Testing framework |
| `scalacheck` | 3.2.19.0 | Property-based testing |
| `json4s-native` | 4.1.0 | JSON processing |
| `dataclass` | 0.2.7 | Data class generation |
| `commons-text` | 1.15.0 | String utilities |
| `scopt` | 4.1.0 | Command-line parsing |
| `mdoc` | 2.8.2 | Documentation generation |

Scala version-specific dependencies are created via functions at [build.mill:96-99]():
- `scalaReflect(scalaVersion)`: Scala reflection library
- `scala2Compiler(scalaVersion)`: Scala 2 compiler
- `scala3Compiler(scalaVersion)`: Scala 3 compiler

### External Tool Dependencies

External tools are required for testing and compilation:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| firtool | FIRRTL to Verilog compilation | Managed by `circt` module at [build.mill:243-293]() |
| Verilator | Verilog simulation | Must be in PATH |
| FileCheck | Output verification in tests | Must be in PATH |
| Yosys | Synthesis (OSS CAD Suite) | Must be in PATH |
| Espresso | Logic minimization | Must be in PATH |
| Slang | SystemVerilog parsing | Must be in PATH |

Sources: [build.mill:84-100](), [build.mill:243-293](), [.github/workflows/test.yml:51-65]()

## Unipublish Aggregation

The `unipublish` module at [release.mill:37-185]() aggregates five separate compilation units into a single `chisel` artifact. This simplifies dependency management for users.

```mermaid
graph LR
    subgraph "Source Modules"
        macros213["macros[2.13]"]
        firrtl213["firrtl[2.13]"]
        svsim213["svsim[2.13]"]
        core213["core[2.13]"]
        chisel213["chisel[2.13]"]
    end
    
    subgraph "Aggregation"
        unipublish["unipublish<br/>(aggregates all)"]
    end
    
    subgraph "Published Artifact"
        chiseljar["chisel_2.13-7.x.x.jar<br/>(single artifact)"]
    end
    
    macros213 --> unipublish
    firrtl213 --> unipublish
    svsim213 --> unipublish
    core213 --> unipublish
    chisel213 --> unipublish
    
    unipublish --> chiseljar
```

The aggregation is implemented through:

1. **Component list**: Defined at [release.mill:83]() as `Seq(firrtl.cross, svsim.cross, macros.cross, core.cross, chisel)`
2. **Aggregated classpath**: All component local classpaths combined via [release.mill:92]()
3. **Aggregated sources**: All component sources combined via [release.mill:95]()
4. **Source JAR**: Combined from all component sources at [release.mill:105-110]()
5. **Unified documentation**: ScalaDoc generated from all sources via [release.mill:161-184]()

The `unipublish` module:
- Publishes as artifact name `chisel` (not `unipublish`) via [release.mill:45]()
- Uses only default Scala version (2.13.18) at [release.mill:39]()
- Checks binary compatibility with MiMa at [release.mill:47-68]()
- Also publishes the plugin for default Scala version via [release.mill:71-80]()

Sources: [release.mill:37-185]()

## Plugin Build

The `plugin` module at [plugin/package.mill:19-58]() has special build requirements:

| Feature | Implementation |
|---------|---------------|
| Full Scala version | `crossFullScalaVersion = true` at [plugin/package.mill:25]() |
| Multiple versions | Compiles for every Scala 2.13.x and Scala 3 |
| Java 8 bytecode | Uses `-release:8` or `-target:jvm-1.8` at [plugin/package.mill:32-36]() |
| No common options | Does not use `scala2CommonOptions` due to compatibility |
| Separate resources | Uses `resources-2` or `resources-3` at [plugin/package.mill:54-57]() |

The plugin is published with full version in artifact name (e.g., `chisel-plugin_2.13.18`) to ensure exact Scala version match, as compiler plugins must match the compiler version exactly.

Sources: [plugin/package.mill:19-58](), [build.mill:40-46]()

## Version Management

Chisel version is computed dynamically from git history at [build.mill:154-181](). The version calculation:

1. Finds the most recent git tag: `git describe --tags --abbrev=0`
2. If no commits since tag: Use tag as version (e.g., `7.2.0`)
3. If commits exist: Compute `<tag>+<commits>-<hash>-SNAPSHOT` format

Example version computation:
- Tag: `v7.1.0`
- Commits since tag: 16
- Commit hash: `767b9eb3`
- Final version: `7.1.1+16-767b9eb3-SNAPSHOT`

The version is:
- Used by `publishVersion` at [release.mill:32]()
- Accessible via `./mill show unipublish.publishVersion`
- Included in `BuildInfo` for runtime access
- Used to determine SNAPSHOT vs release at [release.mill:42]()

Sources: [build.mill:154-181](), [release.mill:32](), [release.mill:42]()

## CIRCT/firtool Management

The `circt` module at [build.mill:243-293]() manages firtool downloads:

```mermaid
graph TB
    env1["Check CIRCT_INSTALL_PATH env var"]
    env2["Check if firtool in PATH"]
    download["Download from GitHub releases"]
    extract["Extract to ~/.cache/mill/download"]
    circtjson["Read version from etc/circt.json"]
    
    circtjson --> env1
    env1 -- "Not set" --> download
    env1 -- "Set" --> env2
    download --> extract
```

The firtool version is read from [etc/circt.json] at [build.mill:29-36](), which contains:
```json
{
  "version": "firtool-1.xx.x"
}
```

The download URLs are constructed at [build.mill:253-254]() as:
```
https://github.com/llvm/circt/releases/download/firtool-{version}/circt-full-shared-{os}-{platform}.tar.gz
```

Environment variable usage:
- `CIRCT_INSTALL_PATH`: Override download location (checked at [build.mill:271]())
- `CHISEL_FIRTOOL_PATH`: Used by Chisel runtime, set by CI at [.github/workflows/test.yml:82-83]()

The download is cached using `Task(persistent = true)` at [build.mill:270]() to avoid repeated downloads.

Sources: [build.mill:243-293](), [build.mill:29-36](), [.github/workflows/test.yml:71-90]()

## Common Build Tasks

Mill provides various tasks for development:

| Command | Purpose | Implementation |
|---------|---------|---------------|
| `./mill compileAll` | Compile all modules | Custom command at [build.mill:185-187]() |
| `./mill chisel[].compile` | Compile chisel module | Built-in Mill task |
| `./mill chisel[].test` | Run chisel tests | Test configuration at [build.mill:316-327]() |
| `./mill __.test` | Run all tests | Wildcard selector |
| `./mill __.checkFormat` | Check code formatting | ScalafmtModule at [build.mill:298]() |
| `./mill __.reformat` | Reformat code | ScalafmtModule at [build.mill:298]() |
| `./mill unipublish.publishLocal` | Publish to local Ivy | PublishModule task |
| `./mill __.mimaReportBinaryIssues` | Check binary compatibility | Mima trait at [release.mill:37]() |
| `./mill show unipublish.publishVersion` | Display current version | Version task at [build.mill:154]() |

The test configuration at [build.mill:316-327]() includes:
- Uses ScalaTest framework
- Disables sandbox for now (line 320)
- Groups tests into batches of 8 for parallel execution (line 326)
- Suppresses certain Scala 3 warnings (line 324)

Formatting is enforced via `.scalafmt.conf` using scalafmt 3.8.5 with `scala213source3` dialect.

Sources: [build.mill:185-187](), [build.mill:316-327](), [build.mill:298](), [.scalafmt.conf:1-33]()

## User Configuration

Users integrate Chisel into projects via build tool dependencies:

### SBT Configuration

From [README.md:226-242]():
```scala
scalaVersion := "2.13.18"
val chiselVersion = "7.2.0"
addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
```

### Scala CLI Configuration

From [.github/scripts/chisel-example.scala:1-6]():
```scala
//> using scala 2.13.18
//> using dep org.chipsalliance::chisel:7.2.0
//> using plugin org.chipsalliance:::chisel-plugin:7.2.0
```

The `:::` syntax in Scala CLI specifies full cross-version (equivalent to SBT's `CrossVersion.full`), required because the plugin must exactly match the Scala compiler version.

Sources: [README.md:226-242](), [.github/scripts/chisel-example.scala:1-6]()

## CI Build Integration

CI workflows at [.github/workflows/test.yml:1-338]() invoke Mill tasks:

| CI Job | Mill Command |
|--------|-------------|
| `ci` | `./mill -j0 firrtl.cross[].test -oF + svsim.cross[].test -oF + chisel[_].test -oF` |
| `lit` | `./mill lit.cross[].run` |
| `mima` | `./mill __.mimaReportBinaryIssues` |
| `mill` | `./mill compileAll` |
| `doc` | `./mill __.checkFormat` |
| `integration` | `./mill -j0 integration-tests.cross[].test -oF` |
| `benchmark` | `./mill benchmark.runJmh` |
| `std` | `./mill stdlib.cross[_].compile` |
| `website` | `make -C website build` |

The `-j0` flag enables parallel execution, and `-oF` passes test output formatting to ScalaTest.

Sources: [.github/workflows/test.yml:92](), [.github/workflows/test.yml:138](), [.github/workflows/test.yml:155](), [.github/workflows/test.yml:193](), [.github/workflows/test.yml:211](), [.github/workflows/test.yml:244](), [.github/workflows/test.yml:261](), [.github/workflows/test.yml:282](), [.github/workflows/test.yml:322]()

## CI Integration

The build system is tightly integrated with the CI pipeline (GitHub Actions) to ensure quality and compatibility. The CI system runs various build and test tasks on different configurations:

```mermaid
flowchart LR
    subgraph "CI Jobs"
        CI["Main CI Tests"]
        Mill["Mill Compile"]
        Doc["Formatting Check"]
        Integration["Integration Tests"]
        Benchmark["Benchmark"]
        StdLib["Standard Library"]
        Website["Website Build"]
        ScalaCLI["Scala-CLI Example"]
    end

    subgraph "Mill Commands"
        TestCmd["./mill chisel[].test"]
        CompileCmd["./mill compileAll"]
        FormatCmd["./mill __.checkFormat"]
        IntegrationCmd["./mill integration-tests.cross[].test"]
        BenchmarkCmd["./mill benchmark.runJmh"]
        StdLibCmd["./mill stdlib.cross[_].compile"]
        WebsiteCmd["make -C website build"]
    end

    CI --> TestCmd
    Mill --> CompileCmd
    Doc --> FormatCmd
    Integration --> IntegrationCmd
    Benchmark --> BenchmarkCmd
    StdLib --> StdLibCmd
    Website --> WebsiteCmd
```

The CI configuration supports various parameters like Java version, Scala version, and CIRCT version, making it flexible for testing different environments.

Sources: [.github/workflows/test.yml:41-275]()

## Common Build Issues and Solutions

| Issue | Solution |
|-------|----------|
| Missing dependencies | Ensure Verilator, Yosys, and Espresso are installed and in your PATH |
| CIRCT/firtool not found | Set CHISEL_FIRTOOL_PATH to point to your firtool installation |
| Cross-compilation errors | Ensure you're using a compatible Scala version (typically 2.13.x) |
| Local publishing conflicts | Remove `~/.ivy2/local/org.chipsalliance/` to clean old publications |

Sources: [README.md:305-313](), [README.md:329-330]()

## Version Management

The build system handles versioning for Chisel, with the version typically defined in the build configuration. For development builds, the version usually follows the pattern `<version>+<n>-<commit hash>-SNAPSHOT`.

Sources: [README.md:378-380]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/chisel-example.scala](.github/scripts/chisel-example.scala)
- [.github/scripts/generate-scala-cli-example.sh](.github/scripts/generate-scala-cli-example.sh)
- [.github/workflows/ci-circt-nightly.yml](.github/workflows/ci-circt-nightly.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala](benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala)
- [build.mill](build.mill)
- [docs/package.mill](docs/package.mill)
- [docs/src/cookbooks/testing.md](docs/src/cookbooks/testing.md)
- [docs/src/installation.md](docs/src/installation.md)
- [lit/package.mill](lit/package.mill)
- [mill](mill)
- [plugin/package.mill](plugin/package.mill)
- [release.mill](release.mill)
- [src/main/scala/chisel3/testing/scalatest/HasConfigMap.scala](src/main/scala/chisel3/testing/scalatest/HasConfigMap.scala)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by the Chisel project. It describes the automated testing, building, and deployment processes that ensure code quality and reliability. For information about the specific build system used by Chisel, see [Build System](#7.1).

## Overview

The Chisel CI/CD pipeline is implemented using GitHub Actions and covers testing, compilation verification, formatting checks, integration testing, benchmarking, and documentation generation. The pipeline automatically runs on pull requests, push events to the main branch, and on scheduled intervals to ensure code quality.

```mermaid
flowchart TD
    PR["Pull Request"] --> |"Triggers"| CI["CI/CD Pipeline"]
    Push["Push to main"] --> |"Triggers"| CI
    Schedule["Scheduled Runs"] --> |"Triggers"| CI
    
    subgraph "CI/CD Pipeline"
        Tests["Unit Tests"] --> Artifacts["Build Artifacts"]
        Format["Formatting Checks"] --> Artifacts
        Integration["Integration Tests"] --> Artifacts
        Benchmark["Benchmarks"] --> Artifacts
        Docs["Documentation"] --> Artifacts
    end
    
    Artifacts --> |"Success"| Merge["Merge Approved"]
    Artifacts --> |"Success on main"| Publish["Publish Artifacts"]
    
    Publish --> |"Publish to"| Maven["Maven Repository"]
    Publish --> |"Deploy"| Website["Project Website"]
```

Sources: [.github/workflows/test.yml:1-275]()

## CI Workflow Structure

The primary CI workflow is defined in the `test.yml` file and consists of multiple jobs that run in parallel. Each job is responsible for a specific aspect of the verification process.

```mermaid
flowchart LR
    subgraph "test.yml"
        Main["Main Workflow"]
        Main --> CI["ci"]
        Main --> Mill["mill"]
        Main --> Doc["doc"]
        Main --> Integration["integration"]
        Main --> Benchmark["benchmark"]
        Main --> Std["std"]
        Main --> Website["website"]
        Main --> ScalaCLI["scala-cli-example"]
    end
    
    CI --> |"Runs"| UnitTests["Unit Tests"]
    Mill --> |"Verifies"| Compilation["Compilation"]
    Doc --> |"Checks"| Formatting["Code Formatting"]
    Integration --> |"Runs"| IntTests["Integration Tests"]
    Benchmark --> |"Runs"| BenchTests["Benchmark Tests"]
    Std --> |"Compiles"| StdLib["Standard Library"]
    Website --> |"Builds"| Docs["Documentation"]
    ScalaCLI --> |"Tests"| Examples["Scala CLI Examples"]
```

Sources: [.github/workflows/test.yml:41-275]()

## Workflow Inputs and Configuration

The test workflow accepts several inputs that configure the build environment, allowing for flexibility in testing against different versions of dependencies.

| Input Parameter | Description | Default Value |
|----------------|-------------|---------------|
| `system` | The GitHub runner to use | `ubuntu-22.04` |
| `jvm` | Java version | `8` |
| `scala` | Scala version | `2.13.16` |
| `espresso` | Espresso version | `2.4` |
| `slang` | Slang version | `7.0` |
| `circt` | CIRCT version | (Optional) |
| `ref` | Git reference to checkout | (Empty string) |

These parameters allow the workflow to be used in different contexts, such as testing pull requests, running scheduled tests, or being called from other workflows with specific configurations.

Sources: [.github/workflows/test.yml:3-39]()

## CI Job Details

The main CI job runs the core test suite and ensures that the library functions correctly.

```mermaid
flowchart TD
    subgraph "CI Job"
        Setup["Setup Environment"] --> |"Next"| Tools["Install Tools"]
        Tools --> |"Next"| RunTests["Run Tests"]
    end
    
    subgraph "Tools Installation"
        Tools --> OSSCad["OSS Cad Suite"]
        Tools --> Espresso["Espresso"]
        Tools --> Slang["Slang"]
        Tools --> FileCheck["FileCheck"]
        Tools --> Java["Java/JVM"]
        Tools --> CIRCT["CIRCT (Optional)"]
    end
    
    RunTests --> |"Uses"| Mill["Mill Build Tool"]
    Mill --> |"Runs"| FirrtlTests["firrtl.cross[].test"]
    Mill --> |"Runs"| SVSimTests["svsim.cross[].test"]
    Mill --> |"Runs"| ChiselTests["chisel[].test"]
```

Sources: [.github/workflows/test.yml:41-92]()

## Formatting and Documentation Jobs

Code quality is maintained through automated formatting checks and documentation generation.

```mermaid
flowchart LR
    subgraph "Documentation & Formatting"
        Doc["Documentation Job"]
        Format["Formatting Job"]
    end
    
    Format --> |"Checks"| BuildScripts["Build Script Formatting"]
    Format --> |"Checks"| SourceFiles["Source File Formatting"]
    
    Doc --> |"Builds"| MDoc["MDocs"]
    Doc --> |"Builds"| Website["Website"]
    Doc --> |"Builds"| Artifact["Website Artifact"]
```

Sources: [.github/workflows/test.yml:132-268]()

## Integration Tests and Benchmarking

The integration tests validate that Chisel components work correctly together, while benchmarks ensure performance.

```mermaid
flowchart TB
    subgraph "Advanced Testing"
        Integration["Integration Tests"]
        Benchmark["Benchmarking"]
    end
    
    Integration --> |"Installs"| Tools["Required Tools"]
    Integration --> |"Runs"| IntTests["Integration Test Suite"]
    
    Benchmark --> |"Runs"| JMH["JMH Benchmarks"]
```

Sources: [.github/workflows/test.yml:150-198]()

## Build Artifacts and Deployment

When the CI pipeline succeeds on the main branch, artifacts are published to repositories for users to access.

| Artifact | Description | Destination |
|----------|-------------|-------------|
| Chisel Library | Main Chisel library | Maven Repository |
| Chisel Plugin | Compiler plugin | Maven Repository |
| Website | Documentation site | GitHub Pages |
| Snapshots | Development versions | Sonatype Snapshots |

The publish version follows the pattern `<version>+<n>-<commit hash>-SNAPSHOT` for development builds, with stable versions published on releases.

Sources: [README.md:372-381]()

## Standard Library Testing

The standard library tests ensure that the Chisel standard utilities function correctly across different Scala versions.

```mermaid
flowchart LR
    subgraph "Standard Library Testing"
        Std["Standard Library Job"]
    end
    
    Std --> |"Uses"| Java["Java Setup"]
    Std --> |"Uses"| OSSCad["OSS Cad Suite"]
    Std --> |"Runs"| Mill["Mill Build Tool"]
    Mill --> |"Compiles"| StdLib["stdlib.cross[_].compile"]
```

Sources: [.github/workflows/test.yml:200-220]()

## CI/CD Workflow Files

The Chisel repository includes several GitHub Actions workflow files that implement the CI/CD pipeline. The main workflow file is `test.yml` which defines the core testing and verification process.

```mermaid
graph TD
    subgraph "GitHub Workflows"
        Test["test.yml"]
        Setup["setup-oss-cad-suite"]
        Espresso["install-espresso"]
        Slang["build-slang"]
        ScalaCLI["build-scala-cli-example.yml"]
    end
    
    Test --> |"Uses"| Setup
    Test --> |"Uses"| Espresso
    Test --> |"Uses"| Slang
    Test --> |"Calls"| ScalaCLI
```

Sources: [.github/workflows/test.yml:52-59](), [.github/workflows/test.yml:270-275]()

## Testing Strategies

The Chisel CI/CD pipeline employs multiple testing strategies to ensure comprehensive coverage:

1. **Unit tests** - Verify individual component functionality
2. **Integration tests** - Validate component interactions
3. **Cross-version testing** - Ensure compatibility with different Scala versions
4. **Format checking** - Maintain consistent code style
5. **Documentation verification** - Ensure documentation accuracy and completeness

Sources: [.github/workflows/test.yml:92](), [.github/workflows/test.yml:181]()

## Release Process

When a new version of Chisel is ready for release, the CI/CD pipeline handles the publication of artifacts to Maven repositories. The version naming follows semantic versioning principles, with development snapshots published to Sonatype and stable releases published to Maven Central.

For more information on the pull request and backporting process, see [Pull Request and Backporting Process](#7.3).

Sources: [README.md:367-381]()

## Environment Dependencies

The CI/CD pipeline relies on several external tools and dependencies:

| Tool/Dependency | Purpose |
|-----------------|---------|
| Tabby OSS Cad Suite | Digital design tools |
| Espresso | Logic minimization |
| Slang | SystemVerilog parser |
| CIRCT | LLVM hardware compiler infrastructure |
| Verilator | Verilog simulator |
| FileCheck | Testing utility |
| JVM | Java runtime |

Sources: [.github/workflows/test.yml:52-76]()

## Conclusion

The Chisel CI/CD pipeline provides robust automated testing and deployment capabilities that ensure code quality, maintain backward compatibility, and facilitate the smooth release of new versions. The pipeline's configuration allows for flexibility in testing different environments and dependencies, making it a crucial component of the Chisel development process.

---

# Page: Contributing Code

# Contributing Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/chisel-example.scala](.github/scripts/chisel-example.scala)
- [.github/scripts/generate-scala-cli-example.sh](.github/scripts/generate-scala-cli-example.sh)
- [.github/workflows/ci-circt-nightly.yml](.github/workflows/ci-circt-nightly.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala](benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala)
- [build.mill](build.mill)
- [docs/package.mill](docs/package.mill)
- [docs/src/cookbooks/testing.md](docs/src/cookbooks/testing.md)
- [docs/src/installation.md](docs/src/installation.md)
- [lit/package.mill](lit/package.mill)
- [mill](mill)
- [plugin/package.mill](plugin/package.mill)
- [release.mill](release.mill)
- [src/main/scala/chisel3/testing/scalatest/HasConfigMap.scala](src/main/scala/chisel3/testing/scalatest/HasConfigMap.scala)

</details>



This page provides guidelines for contributing code changes to the Chisel project. It covers the workflow for making pull requests, code formatting requirements, testing procedures, and the review process.

For information about the build system configuration, see [Build System](#8.1). For details about the CI/CD infrastructure, see [CI/CD Pipeline](#8.2). For an overview of the repository structure, see [Repository Structure](#8.4).

## Overview of Contribution Workflow

The following diagram illustrates the complete workflow for contributing code to Chisel:

```mermaid
graph TB
    subgraph "Pre-Contribution"
        A["Fork Repository"]
        B["Clone Locally"]
        C["Sign CLA<br/>(first PR only)"]
    end
    
    subgraph "Development"
        D["Create Feature Branch"]
        E["Make Code Changes"]
        F["Run Scalafmt<br/>./mill __.reformat"]
        G["Run Tests Locally<br/>./mill chisel[].test"]
    end
    
    subgraph "Submission"
        H["Push to Fork"]
        I["Open Pull Request<br/>against main branch"]
        J["Fill PR Template<br/>Type of Improvement"]
    end
    
    subgraph "Review"
        K["Automated CI Checks<br/>.github/workflows/ci.yml"]
        L["Code Review<br/>by Maintainers"]
        M["Address Feedback"]
    end
    
    subgraph "Merge"
        N["PR Merged to main"]
        O["Backport PRs Opened<br/>(if milestone set)"]
        P["Resolve bp-conflict<br/>(if needed)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> K
    L --> N
    N --> O
    O --> P
```

Sources: [CONTRIBUTING.md:1-20](), [README.md:244-246]()

## Prerequisites

### Signing the CLA

All contributors must sign the Contributor License Agreement (CLA) before their first pull request can be merged. The CLA signature is requested automatically when you open your first pull request.

Sources: [CONTRIBUTING.md:7]()

### Communication Channels

Before starting work on a significant feature, it is recommended to discuss your plans with the community:

- **Gitter/Matrix**: Join the [Chisel Gitter channel](https://gitter.im/freechipsproject/chisel3) for questions and discussions
- **GitHub Issues**: Check for existing issues or create a new one to discuss your proposed changes
- **Chisel Dev Meetings**: Weekly meetings happen Mondays 9:00-10:00 AM PT (meeting notes available in Google Docs)

Sources: [CONTRIBUTING.md:11](), [README.md:269-273]()

## Setting Up Your Development Environment

### Required Dependencies

Before contributing, ensure you have the following installed:

| Dependency | Purpose | Installation Reference |
|------------|---------|----------------------|
| JDK 8+ | Java runtime (JDK 11 for plugin publishing, JDK 21 for CIRCT Panama bindings) | [docs/src/installation.md:53-125]() |
| Mill or SBT | Build tool | [docs/src/installation.md:126-212]() |
| firtool | FIRRTL compiler (managed by Chisel 6.0+) | [docs/src/installation.md:213-227]() |
| Verilator | Verilog simulator | [docs/src/installation.md:229-269]() |
| FileCheck | LLVM test tool | [CONTRIBUTING.md:52](), [SETUP.md:68-87]() |
| Espresso | Logic minimization tool | [.github/workflows/test.yml:53-56]() |
| Slang | SystemVerilog parser | [.github/workflows/test.yml:57-60]() |
| LLVM lit | Test runner | [CONTRIBUTING.md:47-50]() |

Sources: [CONTRIBUTING.md:25-53](), [docs/src/installation.md:40-270](), [SETUP.md:1-140]()

### Building Chisel Locally

```mermaid
graph LR
    subgraph "Build Commands"
        A["./mill compileAll"]
        B["./mill chisel[].compile"]
        C["./mill chisel[].test"]
        D["./mill unipublish.publishLocal"]
    end
    
    subgraph "Artifacts"
        E["Compiled Classes"]
        F["Test Results"]
        G["~/.ivy2/local/<br/>org.chipsalliance/"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> G
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
```

Clone and compile the repository:

```bash
git clone https://github.com/chipsalliance/chisel.git
cd chisel
./mill chisel[].compile
```

Run all tests:

```bash
./mill chisel[].test
```

The `[]` syntax selects the default cross-compilation version. Specific versions can be selected using `chisel[2.13]` or `chisel[3]`.

Sources: [README.md:295-315](), [CONTRIBUTING.md:69-92]()

### Publishing Locally for Testing

To test your changes against other projects that depend on Chisel, publish locally to your Ivy repository:

```bash
./mill unipublish.publishLocal
```

The version can be queried with:

```bash
./mill show unipublish.publishVersion
```

Update dependent projects' `build.sbt` to use the local snapshot version:

```scala
val chiselVersion = "7.1.1+16-767b9eb3-SNAPSHOT"
addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
```

To remove the local publication:

```bash
rm -rf ~/.ivy2/local/org.chipsalliance/
```

Sources: [README.md:317-338](), [CONTRIBUTING.md:317-338]()

## Code Formatting

Chisel enforces strict code formatting using Scalafmt. All code must be formatted before submission.

### Scalafmt Configuration

The formatting rules are defined in [.scalafmt.conf:1-33]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `version` | `3.8.5` | Scalafmt version |
| `runner.dialect` | `scala213source3` | Default Scala 2.13 with Scala 3 source compatibility |
| `maxColumn` | `120` | Maximum line length |
| `align` | `most` | Align tokens for readability |
| `docstrings.style` | `keep` | Preserve existing docstring formatting |
| `lineEndings` | `preserve` | Maintain line endings from original files |

Sources: [.scalafmt.conf:1-33]()

### Formatting Commands

```mermaid
graph TB
    subgraph "Format Source Files"
        A["./mill __.reformat"]
        B["Formats all source files<br/>in chisel, core, svsim,<br/>firrtl, plugin modules"]
    end
    
    subgraph "Format Build Files"
        C["./mill --meta-level 1<br/>mill.scalalib.scalafmt.<br/>ScalafmtModule/<br/>reformatAll sources"]
        D["Formats build.mill<br/>and *.mill files"]
    end
    
    subgraph "Check Only"
        E["./mill __.checkFormat"]
        F["Verify formatting<br/>(no changes)"]
    end
    
    A --> B
    C --> D
    E --> F
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
```

Format all source files:

```bash
./mill __.reformat
```

Format build files (`build.mill` and `*.mill` files):

```bash
./mill --meta-level 1 mill.scalalib.scalafmt.ScalafmtModule/reformatAll sources
```

Check formatting without making changes (CI uses this):

```bash
./mill __.checkFormat
```

The CI workflow verifies formatting in the `doc` job at [.github/workflows/test.yml:196-211]().

Sources: [CONTRIBUTING.md:114-124](), [.github/workflows/test.yml:208-211](), [.scalafmt.conf:1-33]()

## Running Tests Locally

### Test Organization

Chisel tests are organized into several categories:

```mermaid
graph TB
    subgraph "Test Suites"
        A["chisel[].test"]
        B["firrtl.cross[].test"]
        C["svsim.cross[].test"]
        D["integration-tests.cross[].test"]
        E["lit.cross[].run"]
    end
    
    subgraph "Test Types"
        F["ScalaTest Unit Tests<br/>ChiselSpec base class"]
        G["FIRRTL Compilation Tests"]
        H["Simulation Tests<br/>Verilator/VCS"]
        I["Integration Tests"]
        J["LLVM lit + FileCheck Tests"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
```

Sources: [CONTRIBUTING.md:79-91](), [.github/workflows/test.yml:92]()

### Running Tests

Run all Chisel tests:

```bash
./mill chisel[].test
```

Run specific test suites:

```bash
# FIRRTL tests
./mill firrtl.cross[].test

# svsim (simulation) tests
./mill svsim.cross[].test

# Integration tests
./mill integration-tests.cross[].test

# lit tests
./mill lit.cross[].run
```

Run a specific test class with ScalaTest arguments:

```bash
./mill chisel[].test.testOnly chiselTests.VecLiteralSpec -- -z "lits must fit in vec element width"
```

Sources: [CONTRIBUTING.md:79-97](), [README.md:311-327]()

### Simulation Tests

Tests that use simulation backends (`Verilator` or `VCS`) require the simulator to be installed:

```bash
# Check if verilator is available
which verilator

# Install verilator (Ubuntu)
sudo apt install verilator

# Or build from source (recommended)
# See docs/src/installation.md for detailed instructions
```

The simulation framework is defined in the `svsim` module at [svsim/]() and provides backends for both Verilator and VCS.

Sources: [docs/src/installation.md:229-269](), [SETUP.md:39-66](), [README.md:303-309]()

### LLVM lit Tests

Some tests use LLVM's `lit` test framework with `FileCheck` for pattern matching. These tests are located in [lit/tests/]().

Run lit tests:

```bash
./mill lit.cross[].run
```

Run specific lit tests with verbose output:

```bash
./mill lit.cross[].run --filter Module -v
```

The `--filter` option selects tests matching the pattern, and `-v` shows FileCheck debug information.

Sources: [CONTRIBUTING.md:99-111](), [lit/package.mill:44-47]()

### Continuous Integration Test Matrix

The CI system runs tests across multiple configurations defined in [.github/workflows/test.yml:1-338]():

| Job | Purpose | Configuration |
|-----|---------|--------------|
| `ci` | Main test suite | Ubuntu 24.04, JVM 21, Scala 2.13 |
| `lit` | LLVM lit tests | Ubuntu 24.04, Scala CLI, FileCheck |
| `mima` | Binary compatibility | MiMa checks against previous versions |
| `mill` | Build verification | Compile with Mill |
| `doc` | Formatting check | Scalafmt validation |
| `integration` | Integration tests | Full stack with Espresso, Verilator |
| `benchmark` | Performance tests | JMH benchmarks |
| `std` | Standard library | Stdlib compilation |
| `website` | Documentation | Mdoc + website build |

Sources: [.github/workflows/test.yml:41-338]()

## Submitting a Pull Request

### Branch and PR Targeting

All PRs should target the `main` branch. Backports to stable branches are handled automatically by project maintainers.

```mermaid
graph LR
    subgraph "Contributor"
        A["Feature Branch<br/>on Fork"]
        B["Open PR<br/>against main"]
    end
    
    subgraph "Review Process"
        C["CI Checks<br/>test.yml"]
        D["Code Review"]
        E["Address Feedback"]
    end
    
    subgraph "Merge"
        F["Merge to main"]
        G["Mergify Backports<br/>(based on milestone)"]
        H["Stable Branch<br/>(e.g., 3.5.x, 3.6.x)"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> C
    D --> F
    F --> G
    G --> H
```

Sources: [CONTRIBUTING.md:15]()

### PR Template Requirements

When opening a PR, you must fill out the PR template which includes:

**Type of Improvement**: Select the appropriate category for your change:
- API modification
- Backend code generation
- Bugfix
- Dependency update
- Developer infrastructure (build system, CI)
- Documentation
- Feature
- Performance improvement
- Refactoring

The reviewer or maintainer will add a corresponding label to the PR, which determines how the change appears in the release notes.

Sources: [CONTRIBUTING.md:17]()

### Automated Checks

The CI system runs the following checks on every PR:

```mermaid
graph TB
    subgraph "Automated Checks"
        A["test.yml Workflow"]
        B["Check Format<br/>Scalafmt"]
        C["Compile All Modules"]
        D["Run Test Suite<br/>chisel, firrtl, svsim"]
        E["Run lit Tests"]
        F["Binary Compatibility<br/>MiMa"]
        G["Integration Tests"]
        H["Build Website"]
    end
    
    subgraph "Status Checks"
        I["all_tests_passed"]
        J["Required for Merge"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    
    style I fill:#f9f9f9
```

All checks must pass before a PR can be merged. The `all_tests_passed` sentinel job at [.github/workflows/ci.yml:52-67]() ensures that all matrix jobs succeeded.

Sources: [.github/workflows/ci.yml:33-67](), [.github/workflows/test.yml:1-338]()

## Review Process

### Code Review

Pull requests are reviewed by project maintainers. Reviewers will:

1. Verify that tests pass
2. Check code quality and style
3. Ensure changes align with project goals
4. Provide feedback for improvements

Address reviewer feedback by pushing additional commits to your feature branch. The PR will automatically update.

Sources: [CONTRIBUTING.md:1-20]()

### Backporting

When a PR is merged to `main`, maintainers may apply a **milestone** marker (e.g., `3.6.x`, `7.x`) to indicate which stable branches should receive the change. Mergify automatically creates backport PRs to these branches.

```mermaid
graph TB
    subgraph "Backport Workflow"
        A["PR Merged to main"]
        B["Milestone Set<br/>(e.g., 3.6.x)"]
        C["Mergify Creates<br/>Backport PR"]
        D["Auto-Merge Success"]
        E["bp-conflict Label<br/>Manual Resolution Needed"]
    end
    
    subgraph "Conflict Resolution"
        F["Create PR against<br/>mergify/bp/3.6.x/pr-XXXX"]
        G["Resolve Conflicts"]
        H["Maintainer Merges<br/>and Removes bp-conflict"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
    F --> G
    G --> H
```

If a backport PR receives the `bp-conflict` label, it means automatic merging failed. Contributors can help by:

1. Creating a new PR against the existing backport branch (named `mergify/bp/<version>/pr-<number>`)
2. Resolving the conflicts
3. Requesting that maintainers review and merge

Sources: [CONTRIBUTING.md:19]()

## Common Development Tasks

### Discovering Available Commands

Mill's `resolve` command helps discover available projects and tasks:

```bash
# See all projects
./mill resolve _

# See all cross-compile versions for chisel
./mill resolve chisel._

# See all tasks for chisel
./mill resolve chisel.__
```

Sources: [CONTRIBUTING.md:56-66]()

### Testing Against Local Chisel

When developing features that affect downstream projects:

1. Publish Chisel locally:
   ```bash
   ./mill unipublish.publishLocal
   ```

2. Note the version:
   ```bash
   ./mill show unipublish.publishVersion
   # Output: "7.1.1+16-767b9eb3-SNAPSHOT"
   ```

3. Update downstream project's `build.sbt`:
   ```scala
   val chiselVersion = "7.1.1+16-767b9eb3-SNAPSHOT"
   addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
   libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
   ```

Sources: [README.md:317-338]()

### Checking Binary Compatibility

The `mima` job checks binary compatibility against previous versions. Filters for known breaking changes are defined in [release.mill:51-68]().

Run MiMa checks locally:

```bash
./mill __.mimaReportBinaryIssues
```

Sources: [.github/workflows/test.yml:140-155](), [release.mill:37-68]()

### Working with Multiple Scala Versions

Chisel cross-compiles for Scala 2.13 and Scala 3. Version configuration is in [build.mill:15-60]():

| Setting | Value |
|---------|-------|
| `scala213MinorVersion` | `18` (produces `2.13.18`) |
| `scala3MinorVersion` | `3.4` (produces `3.3.4`) |
| `scalaCrossVersions` | `["2.13", "3"]` |

Select specific Scala versions in Mill commands:

```bash
# Default (first in list)
./mill chisel[].test

# Scala 2.13
./mill chisel[2.13].test

# Scala 3
./mill chisel[3].test
```

Sources: [build.mill:15-60](), [CONTRIBUTING.md:83-92]()

## Best Practices

### For New Contributors

For first-time contributors, consider starting with:

1. **Good First Issues**: Check issues labeled [`good first issue`](https://github.com/chipsalliance/chisel3/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
2. **Documentation Improvements**: Review the [website](https://www.chisel-lang.org) for typos or missing content
3. **Test Coverage**: Add tests for existing features

Sources: [CONTRIBUTING.md:13]()

### Code Quality Guidelines

- Keep PRs focused on a single improvement
- Write tests for new features
- Update documentation when changing APIs
- Follow existing code patterns and style
- Add comments for complex logic

### Testing Guidelines

- Run `./mill chisel[].test` before pushing
- Ensure formatting with `./mill __.reformat`
- Test against both Scala 2.13 and Scala 3 when possible
- Add `lit` tests for FIRRTL emission when appropriate

Sources: [CONTRIBUTING.md:1-20](), [README.md:281-353]()

### Performance Considerations

For performance-sensitive changes, consider running benchmarks:

```bash
./mill benchmark.runJmh
```

Benchmarks use JMH (Java Microbenchmark Harness) and are defined in [benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala:1-32]().

Sources: [.github/workflows/test.yml:247-261](), [benchmark/src/main/scala/chisel3/benchmark/Benchmark.scala:1-32]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [README.md](README.md)
- [SETUP.md](SETUP.md)
- [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala](core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala)
- [core/src/main/scala/chisel3/internal/Builder.scala](core/src/main/scala/chisel3/internal/Builder.scala)
- [core/src/main/scala/chisel3/internal/Error.scala](core/src/main/scala/chisel3/internal/Error.scala)
- [src/main/scala/chisel3/stage/ChiselAnnotations.scala](src/main/scala/chisel3/stage/ChiselAnnotations.scala)
- [src/main/scala/chisel3/stage/ChiselOptions.scala](src/main/scala/chisel3/stage/ChiselOptions.scala)
- [src/main/scala/chisel3/stage/package.scala](src/main/scala/chisel3/stage/package.scala)
- [src/main/scala/chisel3/stage/phases/Elaborate.scala](src/main/scala/chisel3/stage/phases/Elaborate.scala)
- [src/main/scala/circt/stage/Shell.scala](src/main/scala/circt/stage/Shell.scala)
- [src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala](src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala)

</details>



## Purpose and Scope

This page documents the physical organization of the Chisel repository, including the role of each sub-project module, key directories, and how they relate to each other. For information about the build system that compiles these modules, see [Build System](#8.1). For CI/CD workflows that test and publish them, see [CI/CD Pipeline](#8.2).

## Top-Level Repository Layout

The Chisel repository is organized into multiple Scala sub-projects (modules), each compiled as a separate compilation unit. The following diagram shows the primary directories and files:

```mermaid
graph TB
    subgraph "Source Modules"
        core["core/<br/>Chisel internals"]
        firrtl["firrtl/<br/>Legacy FIRRTL"]
        macros["macros/<br/>Scala macros"]
        plugin["plugin/<br/>Compiler plugin"]
        srcmain["src/main/<br/>Public API + util"]
        svsim["svsim/<br/>Simulation backend"]
    end
    
    subgraph "Build & CI"
        buildsbt["build.sbt<br/>SBT configuration"]
        buildmill["build.mill<br/>Mill configuration"]
        github[".github/<br/>CI workflows"]
    end
    
    subgraph "Configuration"
        etc["etc/<br/>circt.json version"]
        scalafmt[".scalafmt.conf<br/>Code formatting"]
    end
    
    subgraph "Documentation"
        readme["README.md"]
        setup["SETUP.md"]
        website["website/<br/>Documentation site"]
    end
    
    buildsbt --> core
    buildsbt --> firrtl
    buildsbt --> macros
    buildsbt --> plugin
    buildsbt --> srcmain
    buildsbt --> svsim
    
    github --> buildsbt
```

**Sources:** [README.md:354-366](), [.github/workflows/test.yml](), [.scalafmt.conf](), [SETUP.md]()

### Key Top-Level Files

| File/Directory | Purpose |
|----------------|---------|
| `build.sbt` | SBT build configuration defining all modules and their dependencies |
| `build.mill` | Mill build configuration (alternative to SBT) |
| `.github/workflows/` | GitHub Actions CI/CD workflow definitions |
| `etc/circt.json` | Pins the CIRCT/firtool version used for testing |
| `.scalafmt.conf` | Code formatting configuration for Scalafmt |
| `README.md` | Primary repository documentation |
| `SETUP.md` | Installation and setup instructions |
| `.gitignore` | Git ignore patterns |

**Sources:** [.github/workflows/test.yml](), [.scalafmt.conf:1-33](), [.gitignore]()

## Chisel Sub-Projects and Dependencies

Chisel consists of six primary Scala sub-projects, each serving a distinct role in the compilation pipeline. The following diagram shows their dependency relationships:

```mermaid
graph TB
    macros["macros<br/>Scala macros<br/>(no dependencies)"]
    plugin["plugin<br/>Compiler plugin<br/>(no dependencies)"]
    firrtl["firrtl<br/>Legacy FIRRTL IR<br/>(no dependencies)"]
    svsim["svsim<br/>Simulation backend<br/>(no dependencies)"]
    
    core["core<br/>chisel3.internal.*<br/>Builder, Data, Module"]
    
    srcmain["src/main<br/>chisel3.stage.*<br/>chisel3.util.*<br/>Public API"]
    
    unipublish["chisel<br/>(aggregated artifact)"]
    
    macros --> core
    firrtl --> core
    svsim --> core
    core --> srcmain
    
    srcmain --> unipublish
    core --> unipublish
    plugin --> unipublish
    firrtl --> unipublish
    svsim --> unipublish
    
    style macros fill:#f9f9f9
    style plugin fill:#f9f9f9
    style core fill:#e8e8e8
    style srcmain fill:#e8e8e8
```

**Sources:** [README.md:354-366]()

### Module Descriptions

#### `core` Module

**Location:** `core/src/main/scala/chisel3/`

**Purpose:** Contains the bulk of Chisel's internal implementation, including the elaboration engine and internal IR.

**Key Components:**
- `chisel3.internal.Builder` - Global state management and elaboration orchestration [core/src/main/scala/chisel3/internal/Builder.scala:562-1597]()
- `chisel3.Data` and type hierarchy - Hardware data types (UInt, SInt, Bundle, Vec)
- `chisel3.Module`, `chisel3.RawModule` - Module hierarchy
- `chisel3.internal.firrtl.ir.*` - Chisel internal IR (commands, components)
- `chisel3.internal.firrtl.Converter` - Converts Chisel IR to FIRRTL IR [core/src/main/scala/chisel3/internal/Builder.scala:13]()
- `chisel3.internal.Error`, `chisel3.internal.Namespace` - Error handling and name management [core/src/main/scala/chisel3/internal/Error.scala](), [core/src/main/scala/chisel3/internal/Builder.scala:31-98]()

**Dependencies:** `firrtl`, `svsim`, `macros`

**Sources:** [README.md:358](), [core/src/main/scala/chisel3/internal/Builder.scala:1-114](), [core/src/main/scala/chisel3/internal/Error.scala]()

#### `firrtl` Module

**Location:** `firrtl/`

**Purpose:** Contains vestigial remains of the old Scala FIRRTL compiler. Much of this will likely be absorbed into `core` over time.

**Key Components:**
- Legacy FIRRTL data structures
- Annotation definitions used by both Chisel and CIRCT

**Dependencies:** None

**Note:** This module is being phased out as CIRCT (LLVM-based FIRRTL compiler) replaces the Scala implementation.

**Sources:** [README.md:359]()

#### `macros` Module

**Location:** `macros/`

**Purpose:** Contains most of the Scala macros used throughout Chisel for compile-time code generation and type class derivation.

**Key Features:**
- No internal dependencies (can be compiled standalone)
- Provides macro implementations for automatic naming, plugin support, etc.

**Dependencies:** None

**Sources:** [README.md:360]()

#### `plugin` Module

**Location:** `plugin/`

**Purpose:** Implements the Scalac compiler plugin that provides automatic naming and other compile-time transformations.

**Key Features:**
- Compiler plugin that runs during Scala compilation
- Adds automatic signal naming based on variable names
- No dependencies on other Chisel modules

**Dependencies:** None

**Sources:** [README.md:361]()

#### `src/main` Module

**Location:** `src/main/scala/chisel3/`

**Purpose:** The "main" module that brings everything together and provides the public-facing API.

**Key Components:**
- `chisel3.stage.*` - Elaboration phases and stage infrastructure
  - `ChiselStage`, `ChiselGeneratorAnnotation` [src/main/scala/chisel3/stage/ChiselAnnotations.scala]()
  - `Elaborate` phase [src/main/scala/chisel3/stage/phases/Elaborate.scala]()
  - `ChiselOptions`, `ChiselOptionsView` [src/main/scala/chisel3/stage/ChiselOptions.scala](), [src/main/scala/chisel3/stage/package.scala]()
- `chisel3.util.*` - Standard library (Decoupled, Arbiter, Counter, Queue, etc.)
- `circt.stage.*` - CIRCT integration [src/main/scala/circt/stage/Shell.scala]()

**Dependencies:** `core`

**Philosophy:** "Code that touches lots of APIs that are private to the `chisel3` package should belong in `core`, while code that is pure Chisel should belong in `src/main`" [README.md:365-366]()

**Sources:** [README.md:362](), [src/main/scala/chisel3/stage/ChiselAnnotations.scala](), [src/main/scala/chisel3/stage/phases/Elaborate.scala](), [src/main/scala/circt/stage/Shell.scala]()

#### `svsim` Module

**Location:** `svsim/`

**Purpose:** Low-level library for compiling and controlling SystemVerilog simulations.

**Key Features:**
- Pluggable simulator backends (Verilator, VCS)
- Simulation workspace management
- C++ simulation driver generation
- DPI-C protocol for Scala ↔ SystemVerilog communication

**Dependencies:** None (standalone simulation library)

**Sources:** [README.md:363]()

### Aggregated Artifact: `chisel`

All five component modules (`core`, `plugin`, `firrtl`, `svsim`, and the standard library from `src/main`) are aggregated into a single published artifact named `chisel` via the "unipublish" system. Users typically depend only on this unified artifact rather than individual modules.

**Sources:** [README.md:362-363]()

## Source Directory Structure

Each module follows standard Scala project layout:

```mermaid
graph TB
    subgraph "Module: core"
        core_src["src/main/scala/chisel3/"]
        core_test["src/test/scala/chiselTests/"]
        core_internal["src/main/scala/chisel3/internal/"]
    end
    
    subgraph "Module: src/main"
        main_src["src/main/scala/chisel3/"]
        main_stage["src/main/scala/chisel3/stage/"]
        main_util["src/main/scala/chisel3/util/"]
        main_circt["src/main/scala/circt/"]
    end
    
    subgraph "Tests"
        test_src["src/test/scala-2/<br/>Scala 2.13 tests"]
        test_src3["src/test/scala-3/<br/>Scala 3 tests"]
    end
```

**Standard Directories:**
- `src/main/scala/` - Production Scala source code
- `src/test/scala/` - Test source code
- `src/test/scala-2/` - Scala 2.13-specific tests
- `src/test/scala-3/` - Scala 3-specific tests

**Sources:** [src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala:1]()

## Additional Directories

### `.github/` Directory

Contains GitHub Actions workflow definitions for continuous integration and deployment:

**Key Workflows:**
- `test.yml` - Main test workflow with matrix of Scala versions, JVM versions, and tool versions [.github/workflows/test.yml]()
- Jobs include: `ci` (main tests), `lit` (LLVM-style tests), `mima` (binary compatibility), `doc` (formatting), `integration` (integration tests), `website` (documentation build)

**Sources:** [.github/workflows/test.yml:1-338]()

### `etc/` Directory

Contains configuration files:
- `circt.json` - Specifies the CIRCT version to use for testing, ensuring reproducible builds

**Sources:** [.github/workflows/test.yml:31-34]()

### `website/` Directory

Contains the documentation website built with modern web tooling. Built via `make -C website build` in CI.

**Sources:** [.github/workflows/test.yml:322]()

## Module Dependency Details

The following diagram shows the key classes and their dependencies between modules, bridging from natural language to code entities:

```mermaid
graph TB
    subgraph "macros module"
        MacroGenerated["chisel3.internal.MacroGenerated"]
    end
    
    subgraph "firrtl module"
        Annotation["firrtl.annotations.Annotation"]
        Circuit["firrtl.ir.Circuit"]
    end
    
    subgraph "core module"
        Builder["chisel3.internal.Builder<br/>DynamicContext<br/>ChiselContext"]
        Data["chisel3.Data<br/>UInt, SInt, Bundle, Vec"]
        Module["chisel3.Module<br/>RawModule, BaseModule"]
        Converter["chisel3.internal.firrtl.Converter"]
        ErrorLog["chisel3.internal.ErrorLog<br/>WarningFilter"]
        Definition["chisel3.experimental.hierarchy.core.Definition"]
    end
    
    subgraph "src/main module"
        ChiselStage["chisel3.stage.ChiselStage<br/>ChiselOptions"]
        Elaborate["chisel3.stage.phases.Elaborate"]
        ChiselAnnotations["ChiselGeneratorAnnotation<br/>ChiselCircuitAnnotation<br/>DesignAnnotation"]
        Util["chisel3.util.*<br/>Decoupled, Queue, Arbiter"]
        CIRCTStage["circt.stage.ChiselStage<br/>CIRCTTargetAnnotation"]
    end
    
    MacroGenerated -.-> Definition
    
    Annotation -.-> Builder
    Annotation -.-> ChiselAnnotations
    Circuit -.-> Converter
    
    Builder --> Module
    Builder --> Data
    Builder --> ErrorLog
    Module --> Data
    
    Data --> Util
    Module --> Util
    
    ChiselStage --> Elaborate
    Elaborate --> Builder
    Elaborate --> ChiselAnnotations
    ChiselAnnotations --> Definition
    
    CIRCTStage --> ChiselStage
    
    style Builder fill:#e8e8e8
    style Elaborate fill:#e8e8e8
```

**Key Dependency Flows:**

1. **Elaboration Flow:** `ChiselStage` → `Elaborate` phase → `Builder.build()` → Constructs `Module` hierarchy
2. **IR Conversion:** `Builder` accumulates commands → `Converter.convert()` → Produces FIRRTL `Circuit`
3. **Annotation Flow:** User code → `ChiselGeneratorAnnotation` → `Elaborate` → `ChiselCircuitAnnotation`

**Sources:** [core/src/main/scala/chisel3/internal/Builder.scala:562-702](), [src/main/scala/chisel3/stage/phases/Elaborate.scala:38-85](), [src/main/scala/chisel3/stage/ChiselAnnotations.scala:1-638](), [core/src/main/scala/chisel3/experimental/hierarchy/core/Definition.scala:1-147]()

## Build System Integration

Both SBT and Mill build systems are supported. Key configuration locations:

| Build Tool | Configuration | Module Definition |
|------------|---------------|-------------------|
| SBT | `build.sbt` | Defines sub-projects and dependencies |
| Mill | `build.mill` | Alternative build definition |

The build systems handle:
- Cross-compilation for Scala 2.13 and Scala 3
- Dependency management between modules
- Publishing to Maven Central via unipublish
- Running tests across all modules

For detailed build information, see [Build System](#8.1).

**Sources:** [README.md:295-327]()

## Testing Organization

Tests are organized by module and Scala version:

- `core/src/test/scala/` - Core module tests
- `src/test/scala-2/` - Scala 2.13-specific tests [src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala]()
- `src/test/scala-3/` - Scala 3-specific tests
- Integration tests run via Mill: `./mill integration-tests.cross[].test`
- Lit tests (LLVM FileCheck style): `./mill lit.cross[].run`

**Test Execution Commands:**
```bash
./mill chisel[].test                      # Run main tests
./mill firrtl.cross[].test                # Test firrtl module
./mill svsim.cross[].test                 # Test svsim module
./mill integration-tests.cross[].test    # Integration tests
./mill lit.cross[].run                    # Lit tests
```

**Sources:** [.github/workflows/test.yml:92-138](), [src/test/scala-2/chisel3/stage/ChiselOptionsViewSpec.scala:1-43]()

## Development Workflow

When contributing to Chisel, understanding the module structure helps determine where to place new code:

**Guidelines from README.md:**
- **Private/internal APIs** → `core` module [README.md:365]()
- **Public Chisel APIs** → `src/main` module [README.md:366]()
- **Compiler transformations** → `plugin` module
- **Scala macros** → `macros` module
- **Simulation infrastructure** → `svsim` module

For complete contribution guidelines, see [Contributing Code](#8.3).

**Sources:** [README.md:365-366]()