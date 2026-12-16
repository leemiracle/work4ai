<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/circt · page 2 FIRRTL Dialect System · fetched 2026-11-19 -->

# FIRRTL Dialect System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td](include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td)
- [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td](include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td)
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td](include/circt/Dialect/FIRRTL/FIRRTLExpressions.td)
- [include/circt/Dialect/FIRRTL/FIRRTLStatements.td](include/circt/Dialect/FIRRTL/FIRRTLStatements.td)
- [include/circt/Dialect/FIRRTL/FIRRTLStructure.td](include/circt/Dialect/FIRRTL/FIRRTLStructure.td)
- [include/circt/Dialect/FIRRTL/FIRRTLVisitors.h](include/circt/Dialect/FIRRTL/FIRRTLVisitors.h)
- [lib/Conversion/FIRRTLToHW/LowerToHW.cpp](lib/Conversion/FIRRTLToHW/LowerToHW.cpp)
- [lib/Dialect/FIRRTL/Export/FIREmitter.cpp](lib/Dialect/FIRRTL/Export/FIREmitter.cpp)
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp](lib/Dialect/FIRRTL/FIRRTLFolds.cpp)
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp](lib/Dialect/FIRRTL/FIRRTLOps.cpp)
- [lib/Dialect/FIRRTL/Import/FIRLexer.cpp](lib/Dialect/FIRRTL/Import/FIRLexer.cpp)
- [lib/Dialect/FIRRTL/Import/FIRLexer.h](lib/Dialect/FIRRTL/Import/FIRLexer.h)
- [lib/Dialect/FIRRTL/Import/FIRParser.cpp](lib/Dialect/FIRRTL/Import/FIRParser.cpp)
- [lib/Dialect/FIRRTL/Import/FIRTokenKinds.def](lib/Dialect/FIRRTL/Import/FIRTokenKinds.def)
- [lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp](lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp)
- [test/Conversion/FIRRTLToHW/lower-to-hw-errors.mlir](test/Conversion/FIRRTLToHW/lower-to-hw-errors.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw-module.mlir](test/Conversion/FIRRTLToHW/lower-to-hw-module.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw.mlir](test/Conversion/FIRRTLToHW/lower-to-hw.mlir)
- [test/Dialect/FIRRTL/canonicalization.mlir](test/Dialect/FIRRTL/canonicalization.mlir)
- [test/Dialect/FIRRTL/emit-basic.mlir](test/Dialect/FIRRTL/emit-basic.mlir)
- [test/Dialect/FIRRTL/errors.mlir](test/Dialect/FIRRTL/errors.mlir)
- [test/Dialect/FIRRTL/lower-types.mlir](test/Dialect/FIRRTL/lower-types.mlir)
- [test/Dialect/FIRRTL/parse-basic.fir](test/Dialect/FIRRTL/parse-basic.fir)
- [test/Dialect/FIRRTL/parse-errors.fir](test/Dialect/FIRRTL/parse-errors.fir)
- [test/Dialect/FIRRTL/round-trip.mlir](test/Dialect/FIRRTL/round-trip.mlir)
- [test/Dialect/FIRRTL/simplify-mems.mlir](test/Dialect/FIRRTL/simplify-mems.mlir)
- [test/firtool/print.fir](test/firtool/print.fir)
- [test/firtool/verbatim-parameter.fir](test/firtool/verbatim-parameter.fir)

</details>



The FIRRTL (Flexible Intermediate Representation for RTL) dialect system is the core IR representation within CIRCT for hardware designs. It serves as the primary intermediate representation for hardware circuits, providing a comprehensive set of abstractions for representing digital designs. This page focuses on the FIRRTL dialect implementation, its type system, operations, and compilation flow. For information about specific transformations and passes, see [FIRRTL Optimization and Analysis Passes](#2.3).

## Overview of the FIRRTL Dialect

The FIRRTL dialect provides a structured representation of hardware designs using MLIR's extensible type system and operation semantics. It serves as a key intermediate representation in the hardware compilation pipeline, sitting between high-level hardware descriptions and lower-level representations like the HW dialect.

```mermaid
flowchart TD
    subgraph "Input Formats"
        FIRFile[".fir File"]
        ScalaFIR["Scala FIRRTL"]
        ChiselHDL["Chisel HDL"]
    end

    subgraph "FIRRTL Dialect"
        FIRParser["FIR Parser"]
        FIRRTLDialectIR["FIRRTL Dialect IR"]
        AnalysisPasses["Analysis Passes"]
        TransformPasses["Transform Passes"]
        LoweringPasses["Lowering Passes"]
    end

    subgraph "Target Dialects"
        HWDialect["HW Dialect"]
        CombDialect["Comb Dialect"]
        SVDialect["SV Dialect"]
    end

    FIRFile --> FIRParser
    ScalaFIR --> FIRParser
    ChiselHDL --> FIRParser
    
    FIRParser --> FIRRTLDialectIR
    FIRRTLDialectIR --> AnalysisPasses
    AnalysisPasses --> TransformPasses
    TransformPasses --> LoweringPasses
    
    LoweringPasses --> HWDialect
    HWDialect --> CombDialect
    HWDialect --> SVDialect
```

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:10-22](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:8-11]()

## FIRRTL Type System

The FIRRTL dialect defines a rich type system that represents hardware types with precise semantics.

```mermaid
classDiagram
    class FIRRTLType {
        <<Base Type>>
    }
    
    class FIRRTLBaseType {
        +isPassive()
        +isPasive()
        +containsAnalog()
        +containsConst()
    }
    
    class GroundType {
        <<Ground Types>>
    }
    
    class IntType {
        +getWidth()
        +hasWidth()
    }
    
    class UIntType {
        +UInt~w~
    }
    
    class SIntType {
        +SInt~w~
    }
    
    class ClockType {
        +Clock
    }
    
    class ResetType {
        +Reset
    }
    
    class AsyncResetType {
        +AsyncReset
    }
    
    class AnalogType {
        +Analog~w~
    }
    
    class AggregateType {
        <<Aggregate Types>>
    }
    
    class BundleType {
        +elements: BundleElement[]
        +getElement(name)
        +getFieldID(index)
    }
    
    class FVectorType {
        +elementType: FIRRTLType
        +numElements: uint64_t
        +getFieldID(index)
    }
    
    class RefType {
        +elementType: FIRRTLBaseType
        +forceable: bool
        +layer: SymbolRefAttr
    }
    
    FIRRTLType <|-- FIRRTLBaseType
    FIRRTLType <|-- RefType
    
    FIRRTLBaseType <|-- GroundType
    FIRRTLBaseType <|-- AggregateType
    
    GroundType <|-- IntType
    GroundType <|-- ClockType
    GroundType <|-- ResetType
    GroundType <|-- AsyncResetType
    GroundType <|-- AnalogType
    
    IntType <|-- UIntType
    IntType <|-- SIntType
    
    AggregateType <|-- BundleType
    AggregateType <|-- FVectorType
```

Key features of the FIRRTL type system:

1. **Ground Types**: Fundamental types like `UInt`, `SInt`, `Clock`, `Reset`, `AsyncReset`, and `Analog`
2. **Width Specification**: Integer types can have an explicit width (e.g., `UInt<8>`) or be width-inferred
3. **Aggregate Types**: Composite types including:
   - `Bundle`: Named collection of elements, similar to a struct
   - `Vector`: Array of elements of the same type
4. **Reference Types**: Types that represent references to FIRRTL values
   - `RefType`: Reference to FIRRTL value, can be read-only or forceable (read-write)
5. **Direction and Flip**: Types can have flow direction modifiers for port direction

Sources: [lib/Dialect/FIRRTL/FIRRTLTypes.cpp:12-21](), [include/circt/Dialect/FIRRTL/FIRRTLTypes.h:9-11]()

## FIRRTL Circuit Structure

The FIRRTL dialect models the hardware design hierarchy through a structured representation.

```mermaid
classDiagram
    class CircuitOp {
        +name: StringAttr
        +annotations: ArrayAttr
        +getBodyBlock()
    }
    
    class FModuleLike {
        <<Interface>>
        +getPortTypes()
        +getPortDirections()
        +getPortNames()
        +getPortAnnotations()
    }
    
    class FModuleOp {
        +body: Region
        +ports: PortInfo[]
        +conventions: ConventionAttr
    }
    
    class FExtModuleOp {
        +defname: StringAttr
        +parameters: ArrayAttr
        +ports: PortInfo[]
    }
    
    class FMemModuleOp {
        +depth: uint64_t
        +readLatency: uint64_t
        +writeLatency: uint64_t
        +dataWidth: uint32_t
        +maskBits: uint32_t
    }
    
    class InstanceOp {
        +moduleName: FlatSymbolRefAttr
        +name: StringAttr
        +portDirections: DenseBoolArrayAttr
        +portNames: StrArrayAttr
        +getPortDirection(index)
    }
    
    CircuitOp "1" --o "*" FModuleLike: contains
    FModuleLike <|.. FModuleOp
    FModuleLike <|.. FExtModuleOp
    FModuleLike <|.. FMemModuleOp
    FModuleOp "1" --o "*" InstanceOp: can contain
```

The circuit structure consists of:

1. **Circuit**: Topmost container representing a complete hardware design
2. **Modules**: Design units that can be instantiated
   - `FModuleOp`: Standard module with an implementation body
   - `FExtModuleOp`: External module (blackbox) defined elsewhere
   - `FMemModuleOp`: Memory module with specific memory parameters
3. **Instances**: Instantiations of modules within other modules
4. **Ports**: Interfaces for modules with names, types, and directions

Sources: [include/circt/Dialect/FIRRTL/FIRRTLStructure.td:26-37](), [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td:49-57]()

## FIRRTL Operations

The FIRRTL dialect defines a rich set of operations that represent hardware behavior:

### Hardware Declaration Operations

```mermaid
classDiagram
    class HardwareDeclOp {
        <<Base Class>>
    }
    
    class WireOp {
        +name: StringAttr
        +result: FIRRTLType
        +annotations: ArrayAttr
    }
    
    class RegOp {
        +name: StringAttr
        +result: FIRRTLType
        +clockVal: Value
        +annotations: ArrayAttr
    }
    
    class RegResetOp {
        +name: StringAttr
        +result: FIRRTLType
        +clockVal: Value
        +resetVal: Value
        +resetSignal: Value
    }
    
    class MemOp {
        +name: StringAttr
        +readLatency: uint32_t
        +writeLatency: uint32_t
        +depth: uint64_t
        +readUnderWrite: RUWAttr
        +ports: PortKind[]
    }
    
    class NodeOp {
        +name: StringAttr
        +input: Value
        +result: FIRRTLType
    }
    
    HardwareDeclOp <|-- WireOp
    HardwareDeclOp <|-- RegOp
    HardwareDeclOp <|-- RegResetOp
    HardwareDeclOp <|-- MemOp
    HardwareDeclOp <|-- NodeOp
```

### Expression Operations

```mermaid
flowchart LR
    subgraph "Arithmetic"
        AddPrimOp["add"]
        SubPrimOp["sub"]
        MulPrimOp["mul"]
        DivPrimOp["div"]
        RemPrimOp["rem"]
    end
    
    subgraph "Logical"
        AndPrimOp["and"]
        OrPrimOp["or"]
        XorPrimOp["xor"]
        NotPrimOp["not"]
    end
    
    subgraph "Comparison"
        EQPrimOp["eq"]
        NEQPrimOp["neq"]
        LTPrimOp["lt"]
        LEQPrimOp["leq"]
        GTPrimOp["gt"]
        GEQPrimOp["geq"]
    end
    
    subgraph "Bit Operations"
        BitsPrimOp["bits"]
        HeadPrimOp["head"]
        TailPrimOp["tail"]
        ShlPrimOp["shl"]
        ShrPrimOp["shr"]
        DShlPrimOp["dshl"]
        DShrPrimOp["dshr"]
    end
    
    subgraph "Conversions"
        AsUIntPrimOp["asUInt"]
        AsSIntPrimOp["asSInt"]
        AsClockPrimOp["asClock"]
        AsAsyncResetPrimOp["asAsyncReset"]
    end
    
    subgraph "Constants"
        ConstantOp["constant"]
        SpecialConstantOp["specialconstant"]
        AggregateConstantOp["aggregateconstant"]
    end
```

### Statements and Control Flow

```mermaid
flowchart LR
    subgraph "Connections"
        ConnectOp["connect"]
        MatchingConnectOp["matchingconnect"]
    end
    
    subgraph "Control Flow"
        WhenOp["when"]
        MatchOp["match"]
    end
    
    subgraph "Verification"
        AssertOp["assert"]
        AssumeOp["assume"]
        CoverOp["cover"]
    end
    
    subgraph "Other"
        PrintFOp["printf"]
        StopOp["stop"]
        AttachOp["attach"]
    end
```

Sources: [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td:33-86](), [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td:29-33]()

## FIRRTL Lowering and Transformation Flow

The FIRRTL dialect undergoes a series of transformations within the CIRCT framework:

```mermaid
flowchart TD
    FIRParser["FIR Parser\n(lib/Dialect/FIRRTL/Import/FIRParser.cpp)"]
    FIRRTLDialect["FIRRTL Dialect IR"]
    
    subgraph "Analysis Passes"
        InferTypes["Infer Types"]
        InferWidths["Infer Widths"]
        InferResets["Infer Resets"]
        CheckTypes["Check Types"]
    end
    
    subgraph "Transformation Passes"
        LowerTypes["Lower Types\n(lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp)"]
        Deduplication["Module Deduplication"]
        LowerMemory["Lower Memory"]
        LowerConnections["Lower Connections"]
    end
    
    subgraph "Lowering Passes"
        LowerToHW["Lower to HW\n(lib/Conversion/FIRRTLToHW/LowerToHW.cpp)"]
    end
    
    HWDialect["HW Dialect"]
    SVDialect["SV Dialect"]
    CombDialect["Comb Dialect"]
    
    FIRParser --> FIRRTLDialect
    FIRRTLDialect --> InferTypes
    InferTypes --> InferWidths
    InferWidths --> InferResets
    InferResets --> CheckTypes
    
    CheckTypes --> LowerTypes
    LowerTypes --> Deduplication
    Deduplication --> LowerMemory
    LowerMemory --> LowerConnections
    
    LowerConnections --> LowerToHW
    
    LowerToHW --> HWDialect
    HWDialect --> SVDialect
    HWDialect --> CombDialect
```

Key transformation phases:

1. **Analysis**: Type checking, width inference, reset inference
2. **Transformations**: Lowering aggregate types, module deduplication, memory lowering
3. **Lowering**: Converting FIRRTL constructs to HW dialect constructs

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:235-297](), [lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp:9-26]()

## FIRRTL Dialect Import and Export

The FIRRTL dialect includes import and export capabilities for .fir files:

### Import Process (FIR Parser)

The FIR parser translates textual FIRRTL (.fir files) into the FIRRTL dialect IR:

```mermaid
flowchart LR
    FIRFile[".fir File"]
    FIRLexer["FIR Lexer"]
    FIRParser["FIR Parser"]
    CircuitOp["CircuitOp"]
    ModuleOps["Module Operations"]
    
    FIRFile --> FIRLexer
    FIRLexer --> FIRParser
    FIRParser --> CircuitOp
    CircuitOp --> ModuleOps
```

Key components:
- `FIRLexer`: Tokenizes FIRRTL text into lexical tokens
- `FIRParser`: Parses tokens into FIRRTL dialect operations
- `SharedParserConstants`: Maintains shared state during parsing

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:58-114](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:107-315]()

### Export Process (FIR Emitter)

The FIR emitter translates FIRRTL dialect IR back to textual FIRRTL (.fir files).

Sources: [lib/Dialect/FIRRTL/Export/FIREmitter.cpp:9-11]()

## Flow Analysis in FIRRTL

The FIRRTL dialect includes sophisticated flow analysis to determine how values propagate through the hardware design:

```mermaid
flowchart LR
    subgraph "Flow Types"
        Source["Source (Output)"]
        Sink["Sink (Input)"]
        Duplex["Duplex (Bidirectional)"]
        None["None (No Flow)"]
    end
    
    subgraph "Flow Analysis Functions"
        foldFlow["foldFlow()"]
        isDuplexValue["isDuplexValue()"]
        swapFlow["swapFlow()"]
    end
    
    subgraph "Components with Flow"
        Ports["Module Ports"]
        Wires["Wires (Duplex)"]
        Registers["Registers (Duplex)"]
        Instances["Instance Ports"]
        Subfields["Subfields"]
    end
    
    foldFlow --> Ports
    foldFlow --> Wires
    foldFlow --> Registers
    foldFlow --> Instances
    foldFlow --> Subfields
    
    Wires --> Duplex
    Registers --> Duplex
    Ports --> Source
    Ports --> Sink
    Instances --> Source
    Instances --> Sink
    
    swapFlow --> foldFlow
```

Flow analysis helps determine the direction of signal flow for hardware connections and validation.

Sources: [lib/Dialect/FIRRTL/FIRRTLOps.cpp:102-207]()

## Canonicalization and Optimizations

The FIRRTL dialect includes various canonicalization and optimization patterns:

1. **Constant Folding**: Evaluating constant expressions at compile time
2. **Algebraic Simplifications**: Simplifying expressions like `x + 0 => x`
3. **Dead Code Elimination**: Removing unused operations and connections
4. **Operation Combining**: Merging consecutive operations when possible

Sources: [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:9-21](), [include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td:13-20]()

## Conclusion

The FIRRTL dialect system in CIRCT provides a comprehensive representation of hardware designs with a rich type system, operation set, and transformation capabilities. It serves as the primary intermediate representation for hardware designs in the CIRCT ecosystem, bridging the gap between high-level hardware descriptions and lower-level representations like the HW dialect.

Understanding the FIRRTL dialect system is crucial for working with the CIRCT framework, especially for tasks related to hardware design compilation, analysis, and optimization.

---

