<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/chisel · page 3 Core Language Reference · fetched 2026-11-19 -->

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

