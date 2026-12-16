<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/chisel · page 2 Getting Started · fetched 2026-11-19 -->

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

