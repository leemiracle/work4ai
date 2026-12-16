<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/chisel · page 6 Compilation Pipeline · fetched 2026-11-19 -->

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

