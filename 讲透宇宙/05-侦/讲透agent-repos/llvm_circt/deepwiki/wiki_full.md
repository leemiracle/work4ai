# Page: CIRCT Overview

# CIRCT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VerilogGeneration.md](docs/VerilogGeneration.md)
- [include/circt-c/Firtool/Firtool.h](include/circt-c/Firtool/Firtool.h)
- [include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td](include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td)
- [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td](include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td)
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td](include/circt/Dialect/FIRRTL/FIRRTLExpressions.td)
- [include/circt/Dialect/FIRRTL/FIRRTLStatements.td](include/circt/Dialect/FIRRTL/FIRRTLStatements.td)
- [include/circt/Dialect/FIRRTL/FIRRTLStructure.td](include/circt/Dialect/FIRRTL/FIRRTLStructure.td)
- [include/circt/Dialect/FIRRTL/FIRRTLVisitors.h](include/circt/Dialect/FIRRTL/FIRRTLVisitors.h)
- [include/circt/Dialect/FIRRTL/Passes.h](include/circt/Dialect/FIRRTL/Passes.h)
- [include/circt/Dialect/FIRRTL/Passes.td](include/circt/Dialect/FIRRTL/Passes.td)
- [include/circt/Dialect/HW/HW.td](include/circt/Dialect/HW/HW.td)
- [include/circt/Dialect/HW/HWAggregates.td](include/circt/Dialect/HW/HWAggregates.td)
- [include/circt/Dialect/HW/HWAttributesNaming.td](include/circt/Dialect/HW/HWAttributesNaming.td)
- [include/circt/Dialect/HW/HWMiscOps.td](include/circt/Dialect/HW/HWMiscOps.td)
- [include/circt/Dialect/HW/HWOpInterfaces.h](include/circt/Dialect/HW/HWOpInterfaces.h)
- [include/circt/Dialect/HW/HWOpInterfaces.td](include/circt/Dialect/HW/HWOpInterfaces.td)
- [include/circt/Dialect/HW/HWOps.h](include/circt/Dialect/HW/HWOps.h)
- [include/circt/Dialect/HW/HWOps.td](include/circt/Dialect/HW/HWOps.td)
- [include/circt/Dialect/HW/HWStructure.td](include/circt/Dialect/HW/HWStructure.td)
- [include/circt/Dialect/HW/HWTypeDecls.td](include/circt/Dialect/HW/HWTypeDecls.td)
- [include/circt/Dialect/HW/HWTypes.h](include/circt/Dialect/HW/HWTypes.h)
- [include/circt/Dialect/HW/HWTypes.td](include/circt/Dialect/HW/HWTypes.td)
- [include/circt/Dialect/HW/HWTypesImpl.td](include/circt/Dialect/HW/HWTypesImpl.td)
- [include/circt/Dialect/SV/SV.td](include/circt/Dialect/SV/SV.td)
- [include/circt/Dialect/SV/SVExpressions.td](include/circt/Dialect/SV/SVExpressions.td)
- [include/circt/Dialect/SV/SVInOutOps.td](include/circt/Dialect/SV/SVInOutOps.td)
- [include/circt/Dialect/SV/SVOps.h](include/circt/Dialect/SV/SVOps.h)
- [include/circt/Dialect/SV/SVStatements.td](include/circt/Dialect/SV/SVStatements.td)
- [include/circt/Dialect/SV/SVTypeDecl.td](include/circt/Dialect/SV/SVTypeDecl.td)
- [include/circt/Dialect/SV/SVTypes.td](include/circt/Dialect/SV/SVTypes.td)
- [include/circt/Dialect/SV/SVVisitors.h](include/circt/Dialect/SV/SVVisitors.h)
- [include/circt/Firtool/Firtool.h](include/circt/Firtool/Firtool.h)
- [include/circt/Support/BackedgeBuilder.h](include/circt/Support/BackedgeBuilder.h)
- [include/circt/Support/LoweringOptions.h](include/circt/Support/LoweringOptions.h)
- [include/circt/Support/LoweringOptionsParser.h](include/circt/Support/LoweringOptionsParser.h)
- [lib/Bindings/Python/dialects/sv.py](lib/Bindings/Python/dialects/sv.py)
- [lib/CAPI/Firtool/Firtool.cpp](lib/CAPI/Firtool/Firtool.cpp)
- [lib/Conversion/CalyxToHW/CalyxToHW.cpp](lib/Conversion/CalyxToHW/CalyxToHW.cpp)
- [lib/Conversion/ExportVerilog/ExportVerilog.cpp](lib/Conversion/ExportVerilog/ExportVerilog.cpp)
- [lib/Conversion/ExportVerilog/PrepareForEmission.cpp](lib/Conversion/ExportVerilog/PrepareForEmission.cpp)
- [lib/Conversion/FIRRTLToHW/LowerToHW.cpp](lib/Conversion/FIRRTLToHW/LowerToHW.cpp)
- [lib/Dialect/FIRRTL/Export/FIREmitter.cpp](lib/Dialect/FIRRTL/Export/FIREmitter.cpp)
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp](lib/Dialect/FIRRTL/FIRRTLFolds.cpp)
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp](lib/Dialect/FIRRTL/FIRRTLOps.cpp)
- [lib/Dialect/FIRRTL/Import/FIRLexer.cpp](lib/Dialect/FIRRTL/Import/FIRLexer.cpp)
- [lib/Dialect/FIRRTL/Import/FIRLexer.h](lib/Dialect/FIRRTL/Import/FIRLexer.h)
- [lib/Dialect/FIRRTL/Import/FIRParser.cpp](lib/Dialect/FIRRTL/Import/FIRParser.cpp)
- [lib/Dialect/FIRRTL/Import/FIRTokenKinds.def](lib/Dialect/FIRRTL/Import/FIRTokenKinds.def)
- [lib/Dialect/FIRRTL/Transforms/CMakeLists.txt](lib/Dialect/FIRRTL/Transforms/CMakeLists.txt)
- [lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp](lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp)
- [lib/Dialect/HW/HWOpInterfaces.cpp](lib/Dialect/HW/HWOpInterfaces.cpp)
- [lib/Dialect/HW/HWOps.cpp](lib/Dialect/HW/HWOps.cpp)
- [lib/Dialect/HW/HWTypes.cpp](lib/Dialect/HW/HWTypes.cpp)
- [lib/Dialect/SV/CMakeLists.txt](lib/Dialect/SV/CMakeLists.txt)
- [lib/Dialect/SV/SVOps.cpp](lib/Dialect/SV/SVOps.cpp)
- [lib/Firtool/CMakeLists.txt](lib/Firtool/CMakeLists.txt)
- [lib/Firtool/Firtool.cpp](lib/Firtool/Firtool.cpp)
- [lib/Support/BackedgeBuilder.cpp](lib/Support/BackedgeBuilder.cpp)
- [lib/Support/LoweringOptions.cpp](lib/Support/LoweringOptions.cpp)
- [test/Conversion/CalyxToHW/basic.mlir](test/Conversion/CalyxToHW/basic.mlir)
- [test/Conversion/CalyxToHW/primitives.mlir](test/Conversion/CalyxToHW/primitives.mlir)
- [test/Conversion/ExportVerilog/disallow-local-vars.mlir](test/Conversion/ExportVerilog/disallow-local-vars.mlir)
- [test/Conversion/ExportVerilog/hw-dialect.mlir](test/Conversion/ExportVerilog/hw-dialect.mlir)
- [test/Conversion/ExportVerilog/hw-typedecls.mlir](test/Conversion/ExportVerilog/hw-typedecls.mlir)
- [test/Conversion/ExportVerilog/misc-lowering-opts.mlir](test/Conversion/ExportVerilog/misc-lowering-opts.mlir)
- [test/Conversion/ExportVerilog/name-legalize.mlir](test/Conversion/ExportVerilog/name-legalize.mlir)
- [test/Conversion/ExportVerilog/prepare-for-emission.mlir](test/Conversion/ExportVerilog/prepare-for-emission.mlir)
- [test/Conversion/ExportVerilog/sv-dialect.mlir](test/Conversion/ExportVerilog/sv-dialect.mlir)
- [test/Conversion/ExportVerilog/sv-interfaces.mlir](test/Conversion/ExportVerilog/sv-interfaces.mlir)
- [test/Conversion/ExportVerilog/verilog-basic.mlir](test/Conversion/ExportVerilog/verilog-basic.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw-errors.mlir](test/Conversion/FIRRTLToHW/lower-to-hw-errors.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw-module.mlir](test/Conversion/FIRRTLToHW/lower-to-hw-module.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw.mlir](test/Conversion/FIRRTLToHW/lower-to-hw.mlir)
- [test/Dialect/Calyx/emit-comb-component.mlir](test/Dialect/Calyx/emit-comb-component.mlir)
- [test/Dialect/Calyx/emit-custom-primitives.mlir](test/Dialect/Calyx/emit-custom-primitives.mlir)
- [test/Dialect/Calyx/emit-static.mlir](test/Dialect/Calyx/emit-static.mlir)
- [test/Dialect/FIRRTL/canonicalization.mlir](test/Dialect/FIRRTL/canonicalization.mlir)
- [test/Dialect/FIRRTL/emit-basic.mlir](test/Dialect/FIRRTL/emit-basic.mlir)
- [test/Dialect/FIRRTL/errors.mlir](test/Dialect/FIRRTL/errors.mlir)
- [test/Dialect/FIRRTL/lower-types.mlir](test/Dialect/FIRRTL/lower-types.mlir)
- [test/Dialect/FIRRTL/parse-basic.fir](test/Dialect/FIRRTL/parse-basic.fir)
- [test/Dialect/FIRRTL/parse-errors.fir](test/Dialect/FIRRTL/parse-errors.fir)
- [test/Dialect/FIRRTL/round-trip.mlir](test/Dialect/FIRRTL/round-trip.mlir)
- [test/Dialect/FIRRTL/simplify-mems.mlir](test/Dialect/FIRRTL/simplify-mems.mlir)
- [test/Dialect/HW/basic.mlir](test/Dialect/HW/basic.mlir)
- [test/Dialect/HW/errors.mlir](test/Dialect/HW/errors.mlir)
- [test/Dialect/HW/typedecls.mlir](test/Dialect/HW/typedecls.mlir)
- [test/Dialect/SV/basic.mlir](test/Dialect/SV/basic.mlir)
- [test/Dialect/SV/errors.mlir](test/Dialect/SV/errors.mlir)
- [test/firtool/firtool.fir](test/firtool/firtool.fir)
- [test/firtool/print.fir](test/firtool/print.fir)
- [test/firtool/style.fir](test/firtool/style.fir)
- [test/firtool/verbatim-parameter.fir](test/firtool/verbatim-parameter.fir)
- [tools/firtool/firtool.cpp](tools/firtool/firtool.cpp)

</details>



This document provides a high-level introduction to CIRCT (Circuit IR Compilers and Tools), its architecture, major components, and design philosophy. CIRCT is a hardware compiler infrastructure project built on MLIR (Multi-Level Intermediate Representation) that provides a modern, reusable compiler infrastructure for hardware design tools.

## What is CIRCT?

CIRCT is a framework for building hardware compiler infrastructure, with the goal of making hardware design more productive through better compiler optimization, analysis, and transformation tools. The name "CIRCT" stands for "Circuit IR Compilers and Tools."

CIRCT is built on the MLIR framework (from the LLVM project), which provides robust infrastructure for defining specialized compiler IRs, transformations, and analyses. CIRCT leverages MLIR's dialect system to represent hardware concepts at multiple levels of abstraction.

## System Architecture

The CIRCT system is organized around a collection of MLIR dialects, each representing hardware at different levels of abstraction. These dialects form a progressive lowering pipeline, from high-level hardware descriptions down to concrete implementations.

### Core Dialect Ecosystem

**Dialect Lowering Pipeline with Key Files**

```mermaid
flowchart TD
    subgraph "Input_Parsing"
        FIRFile[".fir files"]
        SVFile[".sv files"]
        PythonDSL["PyCDE Python"]
    end
    
    subgraph "High_Level_Dialects"
        FIRRTLDialect["FIRRTL Dialect<br/>FIRRTLOps.cpp<br/>FIRParser.cpp"]
        MooreDialect["Moore Dialect<br/>ImportVerilog"]
        PyCDESystem["PyCDE System"]
    end
    
    subgraph "Mid_Level_Dialects"
        HWDialect["HW Dialect<br/>HWOps.cpp<br/>HWModuleOp, InstanceOp"]
        CombDialect["Comb Dialect<br/>Combinational logic"]
        SeqDialect["Seq Dialect<br/>Sequential logic"]
    end
    
    subgraph "Backend_Dialects"
        SVDialect["SV Dialect<br/>SVOps.cpp<br/>SystemVerilog constructs"]
        LLVMDialect["LLVM Dialect<br/>For simulation"]
    end
    
    subgraph "Output_Generation"
        VerilogExport["ExportVerilog<br/>ExportVerilog.cpp<br/>PrepareForEmission.cpp"]
        LLVMExport["LLVM IR Export"]
    end
    
    FIRFile --> FIRRTLDialect
    SVFile --> MooreDialect
    PythonDSL --> PyCDESystem
    
    FIRRTLDialect -->|"LowerToHW.cpp<br/>LowerFIRRTLToHW pass"| HWDialect
    FIRRTLDialect --> CombDialect
    FIRRTLDialect --> SeqDialect
    
    MooreDialect -->|"MooreToCore pass"| HWDialect
    PyCDESystem --> HWDialect
    
    HWDialect --> SVDialect
    CombDialect --> SVDialect
    SeqDialect --> SVDialect
    
    SVDialect --> VerilogExport
    HWDialect --> VerilogExport
    
    HWDialect -->|"HWToLLVM pass"| LLVMDialect
    LLVMDialect --> LLVMExport
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1-880](), [lib/Dialect/FIRRTL/FIRRTLOps.cpp:1-350](), [lib/Dialect/HW/HWOps.cpp:1-250](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:1-100](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:1-100]()

### Key Dialects and Operations

1. **FIRRTL Dialect** ([lib/Dialect/FIRRTL/FIRRTLOps.cpp]()):
   - Main operations: `firrtl.circuit`, `firrtl.module`, `firrtl.instance`, `firrtl.connect`
   - Represents hardware in Flexible Intermediate Representation for RTL
   - Rich type system with `UIntType`, `SIntType`, `BundleType`, `FVectorType`
   - Entry point for `.fir` file parsing via `FIRParser` class

2. **HW Dialect** ([lib/Dialect/HW/HWOps.cpp]()):
   - Main operations: `hw.module`, `hw.instance`, `hw.output`, `hw.constant`
   - Structural hardware representation (modules, ports, instances)
   - Central dialect that other dialects lower to
   - Module interface represented by `HWModuleOp` and `HWModuleExternOp`

3. **Comb Dialect**:
   - Operations for combinational logic: `comb.add`, `comb.and`, `comb.mux`, `comb.extract`
   - Pure combinational operations with no side effects

4. **SV Dialect** ([lib/Dialect/SV/SVOps.cpp]()):
   - SystemVerilog-specific constructs: `sv.always`, `sv.ifdef`, `sv.verbatim`
   - Used for final code generation and SystemVerilog emission

5. **Seq Dialect**:
   - Sequential logic operations: `seq.compreg`, `seq.firreg`
   - Clock domain and register operations

Sources: [lib/Dialect/FIRRTL/FIRRTLOps.cpp:1-100](), [lib/Dialect/HW/HWOps.cpp:1-100](), [lib/Dialect/SV/SVOps.cpp:1-100]()

## FIRRTL Compilation Pipeline

The FIRRTL compilation pipeline is the most critical subsystem in CIRCT, transforming FIRRTL input into optimized hardware implementations. The pipeline is orchestrated by the `firtool` command-line utility.

**FIRRTL Compilation Stages with Pass Names**

```mermaid
flowchart TD
    FIRFile[".fir File"] -->|"FIRLexer<br/>FIRParser"| FIRRTLDialect["FIRRTL Dialect IR<br/>CircuitOp"]
    
    FIRRTLDialect --> Stage1["Stage 1: Preprocessing"]
    Stage1 --> Stage2["Stage 2: Annotation Processing"]
    Stage2 --> Stage3["Stage 3: Type Inference"]
    Stage3 --> Stage4["Stage 4: Optimization"]
    Stage4 --> Stage5["Stage 5: Lowering"]
    
    Stage1 -.->|"LowerOpenAggs<br/>ResolvePaths"| A1["Normalize IR"]
    
    Stage2 -.->|"LowerFIRRTLAnnotations<br/>LowerIntmodules"| A2["Process metadata<br/>Grand Central transforms"]
    
    Stage3 -.->|"InferWidths<br/>InferResets<br/>ConstraintSolver"| A3["Resolve types<br/>Check constraints"]
    
    Stage4 -.->|"IMConstProp<br/>Dedup<br/>ModuleInliner"| A4["Constant propagation<br/>Module deduplication"]
    
    Stage5 -.->|"LowerTypes<br/>ExpandWhens<br/>LowerFIRRTLToHW"| A5["Aggregate flattening<br/>Control flow removal"]
    
    Stage5 --> HWDialect["HW/Comb/Seq<br/>Dialect IR"]
    HWDialect -->|"PrepareForEmission<br/>ExportVerilog"| VerilogOut["SystemVerilog Output"]
    
    FirtoolCLI["firtool<br/>firtool.cpp<br/>populatePreprocessTransforms()<br/>populateCHIRRTLToLowFIRRTL()<br/>populateLowFIRRTLToHW()"] -.orchestrates.-> Stage1
    FirtoolCLI -.orchestrates.-> Stage2
    FirtoolCLI -.orchestrates.-> Stage3
    FirtoolCLI -.orchestrates.-> Stage4
    FirtoolCLI -.orchestrates.-> Stage5
```

Sources: [tools/firtool/firtool.cpp:1-300](), [lib/Firtool/Firtool.cpp:1-200](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1-100](), [include/circt/Dialect/FIRRTL/Passes.td:1-200]()

### FIRRTL Compilation Process Details

1. **Parsing** ([lib/Dialect/FIRRTL/Import/FIRParser.cpp:110-320]()):
   - `FIRLexer` tokenizes the input `.fir` file
   - `FIRParser` constructs FIRRTL dialect operations
   - Creates `CircuitOp` containing `FModuleOp` operations

2. **Annotation Processing** ([include/circt/Dialect/FIRRTL/Passes.td:28-56]()):
   - `LowerFIRRTLAnnotations` pass processes JSON annotations
   - `GrandCentral` transforms generate SystemVerilog interfaces
   - Annotation metadata attached to operations and types

3. **Type Inference** ([lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp]()):
   - `InferWidths` pass resolves unknown integer widths using constraint solving
   - `InferResets` pass determines reset types (async vs sync)
   - Type checking ensures correctness

4. **Optimization** ([include/circt/Dialect/FIRRTL/Passes.td:58-100]()):
   - `IMConstProp`: Inter-module constant propagation
   - `Dedup`: Removes duplicate module definitions
   - `ModuleInliner`: Inlines module instances

5. **Lowering** ([lib/Conversion/FIRRTLToHW/LowerToHW.cpp:210-880]()):
   - `LowerTypes` pass flattens aggregate types (bundles, vectors)
   - `ExpandWhens` converts conditional statements to multiplexers
   - `LowerFIRRTLToHW` converts FIRRTL operations to HW/Comb/Seq dialect
   - State tracked in `CircuitLoweringState` class

6. **Verilog Export** ([lib/Conversion/ExportVerilog/ExportVerilog.cpp](), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp]()):
   - `PrepareForEmission` legalizes IR for emission (wire spilling, operation lowering)
   - `ExportVerilog` generates SystemVerilog text in parallel
   - Module-level emission with `ModuleEmitter` class

The `firtool` utility ([tools/firtool/firtool.cpp]()) orchestrates this pipeline through functions like `populatePreprocessTransforms()`, `populateCHIRRTLToLowFIRRTL()`, and `populateLowFIRRTLToHW()`.

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:110-320](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:210-880](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:1-100](), [tools/firtool/firtool.cpp:1-300]()

## Type System

CIRCT defines a rich type system for representing hardware concepts. The type hierarchy spans multiple dialects, with each dialect building on MLIR's base type system.

**FIRRTL and HW Type Hierarchy**

```mermaid
classDiagram
    class Type {
        <<MLIR Base>>
    }
    
    class FIRRTLBaseType {
        +getRecursiveTypeProperties()
        +isGround()
        +getBitWidthOrSentinel()
    }
    
    class IntType {
        <<FIRRTLTypes.h>>
        +getWidth() Optional~int32_t~
        +hasWidth() bool
        +isUnsigned() bool
    }
    
    class UIntType {
        +create(MLIRContext, int32_t)
    }
    
    class SIntType {
        +create(MLIRContext, int32_t)
    }
    
    class ClockType {
        "1-bit clock signal"
    }
    
    class ResetType {
        "Abstract reset type"
    }
    
    class AsyncResetType {
        "Asynchronous reset"
    }
    
    class BundleType {
        +getElements() ArrayRef~BundleElement~
        +getElementIndex(StringRef)
        +getFieldID(unsigned)
    }
    
    class FVectorType {
        +getElementType() FIRRTLBaseType
        +getNumElements() size_t
    }
    
    class HWStructType {
        <<HWTypes.td>>
        +getElements() ArrayRef
    }
    
    class HWArrayType {
        +getElementType() Type
        +getNumElements() uint64_t
    }
    
    Type <|-- FIRRTLBaseType
    
    FIRRTLBaseType <|-- IntType
    IntType <|-- UIntType
    IntType <|-- SIntType
    FIRRTLBaseType <|-- ClockType
    FIRRTLBaseType <|-- ResetType
    FIRRTLBaseType <|-- AsyncResetType
    FIRRTLBaseType <|-- BundleType
    FIRRTLBaseType <|-- FVectorType
    
    Type <|-- HWStructType
    Type <|-- HWArrayType
```

**Key Type Classes and Their Roles:**

| Type Class | File | Description | Key Methods |
|------------|------|-------------|-------------|
| `FIRRTLBaseType` | FIRRTLTypes.h | Base for all FIRRTL types | `isGround()`, `getBitWidthOrSentinel()` |
| `UIntType`, `SIntType` | FIRRTLTypes.h | Unsigned/signed integers | `getWidth()`, `hasWidth()` |
| `BundleType` | FIRRTLTypes.h | Aggregate with named fields | `getElements()`, `getFieldIndex()` |
| `FVectorType` | FIRRTLTypes.h | Fixed-size array | `getElementType()`, `getNumElements()` |
| `ClockType` | FIRRTLTypes.h | Clock signals | Single-bit specialized type |
| `hw::StructType` | HWTypes.td | HW dialect structure | Hardware-level aggregates |
| `hw::ArrayType` | HWTypes.td | HW dialect array | Hardware-level arrays |

**Type Lowering:** During compilation, FIRRTL aggregate types (`BundleType`, `FVectorType`) are lowered to ground types by the `LowerTypes` pass ([lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp:1-150]()), which flattens bundles into individual signals and vectors into arrays.

Sources: [include/circt/Dialect/FIRRTL/FIRRTLTypes.h](), [include/circt/Dialect/FIRRTL/FIRRTLTypes.td](), [include/circt/Dialect/HW/HWTypes.td](), [lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp:1-150]()

### FIRRTL Types

The FIRRTL dialect provides these key types:

- **Ground Types**:
  - `UIntType`, `SIntType`: Integer types with optional widths
  - `ClockType`: Clock signals
  - `ResetType`, `AsyncResetType`: Reset signals
  - `AnalogType`: Bidirectional signals

- **Aggregate Types**:
  - `BundleType`: Record-like structure with named fields
  - `FVectorType`: Fixed-size array of elements

### HW Types

The HW dialect provides hardware-specific types:

- `ModuleType`: Represents a hardware module's interface
- `ArrayType`: Fixed-size array
- `StructType`: Record-like structure with named fields
- `InOutType`: Bidirectional port

## Hardware Module Representation

Hardware modules are the fundamental units of hardware design in CIRCT. They are represented differently in FIRRTL and HW dialects, with the former providing high-level constructs and the latter providing structural RTL representation.

**FIRRTL Module Structure with Operations**

```mermaid
flowchart TD
    Circuit["firrtl.circuit<br/>FIRRTLOps.cpp:CircuitOp<br/>Top-level container"]
    
    Module["firrtl.module<br/>FModuleOp<br/>portNames, portDirections,<br/>portTypes attributes"]
    
    ExtModule["firrtl.extmodule<br/>FExtModuleOp<br/>External module declaration"]
    
    Instance["firrtl.instance<br/>InstanceOp<br/>moduleName, portDirections"]
    
    Connect["firrtl.connect<br/>firrtl.matchingconnect<br/>ConnectOp, MatchingConnectOp"]
    
    Wire["firrtl.wire<br/>WireOp<br/>annotations, name"]
    
    Reg["firrtl.reg<br/>firrtl.regreset<br/>RegOp, RegResetOp"]
    
    Mem["firrtl.mem<br/>MemOp<br/>readLatency, writeLatency"]
    
    When["firrtl.when<br/>WhenOp<br/>condition, thenRegion"]
    
    Node["firrtl.node<br/>NodeOp<br/>Named reference"]
    
    Circuit --> Module
    Circuit --> ExtModule
    Module --> Instance
    Module --> Connect
    Module --> Wire
    Module --> Reg
    Module --> Mem
    Module --> When
    Module --> Node
```

**HW Module Structure after Lowering**

```mermaid
flowchart TD
    HWModule["hw.module<br/>HWModuleOp<br/>Structural RTL module<br/>HWOps.cpp:100-250"]
    
    HWInstance["hw.instance<br/>InstanceOp<br/>instanceName, moduleName"]
    
    HWOutput["hw.output<br/>OutputOp<br/>Module outputs"]
    
    HWConstant["hw.constant<br/>ConstantOp<br/>APInt values"]
    
    CombOps["comb.add, comb.mux,<br/>comb.extract, etc.<br/>Combinational operations"]
    
    SeqOps["seq.compreg<br/>seq.firreg<br/>Registers"]
    
    HWModule --> HWInstance
    HWModule --> CombOps
    HWModule --> SeqOps
    HWModule --> HWOutput
    CombOps --> HWConstant
```

### Module Port Representation

**FIRRTL Module Ports** ([lib/Dialect/FIRRTL/FIRRTLOps.cpp:654-720]()):
- Represented as block arguments in the module's body region
- Each port has: name (`StringAttr`), type (`FIRRTLBaseType`), direction (`Direction::In/Out`)
- Port metadata stored in attributes: `portNames`, `portDirections`, `portTypes`, `portAnnotations`
- Access via `getPortName()`, `getPortDirection()`, `getPortType()` methods on `FModuleLike` interface

**HW Module Ports** ([lib/Dialect/HW/HWOps.cpp:100-250]()):
- Similar structure but uses HW types instead of FIRRTL types
- Ports represented by `hw::PortInfo` structures
- Input ports are block arguments, output ports connect to `hw.output` operation

### Key Operations

| Operation | Class | File | Purpose |
|-----------|-------|------|---------|
| `firrtl.circuit` | `CircuitOp` | FIRRTLOps.cpp:463-649 | Top-level container for all modules |
| `firrtl.module` | `FModuleOp` | FIRRTLOps.cpp:654-720 | Defines a hardware module with ports and body |
| `firrtl.instance` | `InstanceOp` | FIRRTLOps.cpp | Creates module instance |
| `firrtl.connect` | `ConnectOp` | FIRRTLOps.cpp | Connects two signals (width extension allowed) |
| `firrtl.wire` | `WireOp` | FIRRTLOps.cpp | Declares a wire |
| `hw.module` | `HWModuleOp` | HWOps.cpp:100-250 | HW dialect module (after lowering) |
| `hw.instance` | `InstanceOp` | HWOps.cpp | HW dialect instance |

Sources: [lib/Dialect/FIRRTL/FIRRTLOps.cpp:463-720](), [lib/Dialect/HW/HWOps.cpp:100-250](), [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td](), [include/circt/Dialect/FIRRTL/FIRRTLStructure.td]()

## Integration with MLIR

CIRCT leverages MLIR's infrastructure for:

1. **Dialect Definition**: Each dialect defines its operations, types, and attributes.
2. **Pass Infrastructure**: Transformation and analysis passes use MLIR's pass framework.
3. **Pattern Rewriting**: Canonicalization and other transformations use MLIR's pattern rewriting.
4. **Operation Verification**: Operations have custom verification logic to ensure correctness.

```mermaid
flowchart LR
    MLIR["MLIR Core\nDialect infrastructure\nPass framework\nPattern rewriting"]
    
    FIRRTL["FIRRTL Dialect"]
    HW["HW Dialect"]
    Comb["Comb Dialect"]
    SV["SV Dialect"]
    
    MLIR --> FIRRTL
    MLIR --> HW
    MLIR --> Comb
    MLIR --> SV
    
    FIRRTL --> HW
    HW <--> Comb
    HW --> SV
```

Sources: [CMakeLists.txt], [lib/Dialect/FIRRTL/FIRRTLOps.cpp], [lib/Dialect/HW/HWOps.cpp]

## Tools and Utilities

CIRCT provides several command-line tools for working with hardware designs:

**Command-Line Tools**

| Tool | Source File | Purpose | Key Options |
|------|-------------|---------|-------------|
| `firtool` | [tools/firtool/firtool.cpp]() | Compiles FIRRTL to Verilog/SystemVerilog | `--format`, `--output-format`, `--annotation-file` |
| `circt-opt` | Standard MLIR tool | Applies transformation passes to MLIR | `-pass-pipeline`, `--verify-each` |
| `circt-translate` | Standard MLIR tool | Converts between formats | `-import-firrtl`, `-export-verilog` |

**firtool Compilation Stages** ([tools/firtool/firtool.cpp:70-300]()):

```mermaid
flowchart LR
    Input["Input: .fir file<br/>or MLIR file"] --> Parse["Parse Stage<br/>FIRParser or<br/>MLIR parser"]
    
    Parse --> Pipeline["Pass Pipeline<br/>populatePreprocessTransforms()<br/>populateCHIRRTLToLowFIRRTL()<br/>populateLowFIRRTLToHW()"]
    
    Pipeline --> Export["Export Stage<br/>ExportVerilog or<br/>MLIR bytecode"]
    
    Export --> Output["Output:<br/>.sv files,<br/>.mlir files,<br/>or BTOR2"]
    
    Options["FirtoolOptions<br/>Command-line flags"] -.configure.-> Pipeline
```

**Common firtool Usage:**

```bash
# Compile FIRRTL to Verilog
firtool input.fir -o output.sv

# Emit split Verilog (one file per module)
firtool input.fir --output-format=split-verilog -o output_dir/

# Stop at HW dialect (for debugging)
firtool input.fir --output-format=ir-hw -o output.mlir

# With annotation files
firtool input.fir --annotation-file=anno.json -o output.sv
```

**Pass Pipeline Configuration** ([lib/Firtool/Firtool.cpp:27-200]()):
- `populatePreprocessTransforms()`: Annotation lowering, path resolution
- `populateCHIRRTLToLowFIRRTL()`: Type inference, optimization
- `populateLowFIRRTLToHW()`: Convert FIRRTL to HW dialect
- Pipeline configured via `FirtoolOptions` class

Sources: [tools/firtool/firtool.cpp:1-300](), [lib/Firtool/Firtool.cpp:27-200]()

## Building and Developing CIRCT

CIRCT is built using CMake and requires LLVM/MLIR as dependencies. The project follows LLVM coding standards and uses LLVM's build infrastructure.

Key development files:
- [CMakeLists.txt]: Main build configuration
- [integration_test/lit.cfg.py]: Test infrastructure configuration
- [README.md]: Project overview and getting started guide

## Conclusion

CIRCT provides a modern, extensible framework for hardware compiler infrastructure based on MLIR. Its multi-dialect design allows for representing hardware at different levels of abstraction, enabling powerful optimizations and transformations across the entire compilation pipeline.

The project is actively developed and continues to add new features and capabilities to support hardware design, verification, and optimization.

---

# Page: FIRRTL Dialect System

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

# Page: FIRRTL Parser and Emitter

# FIRRTL Parser and Emitter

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



The FIRRTL Parser and Emitter system provides bidirectional translation between textual FIRRTL (Flexible Intermediate Representation for RTL) `.fir` files and CIRCT's internal MLIR representation using the FIRRTL dialect. This page documents the architecture, implementation, and usage of both the parser (import) and emitter (export) components. For details about the FIRRTL dialect itself, see [FIRRTL Dialect Operations and Types](#2.2).

## Overview

The FIRRTL system consists of two main components:

1. **FIRParser**: Translates textual FIRRTL `.fir` files into MLIR operations in the FIRRTL dialect. This is the primary entry point for FIRRTL designs into the CIRCT compilation flow.

2. **FIREmitter**: Converts FIRRTL dialect operations back to textual `.fir` format. This enables debugging, inspection, and interoperability with other FIRRTL tools.

### Bidirectional Translation Flow

```mermaid
flowchart LR
    subgraph "Textual FIRRTL"
        firFile[".fir File<br/>FIRRTL version 5.1.0<br/>circuit MyCircuit :"]
    end
    
    subgraph "CIRCT Internal Representation"
        mlirOps["MLIR Operations<br/>firrtl.circuit<br/>firrtl.module<br/>firrtl.connect"]
    end
    
    subgraph "Output FIRRTL"
        outFir[".fir File<br/>Regenerated FIRRTL"]
    end
    
    firFile -->|FIRParser<br/>FIRLexer| mlirOps
    mlirOps -->|FIREmitter<br/>PrettyPrinter| outFir
```

### Capabilities

Both parser and emitter handle the complete FIRRTL language specification:
- **Version declarations**: `FIRRTL version x.y.z` headers with feature compatibility checking
- **Circuit structure**: `circuit` declarations containing module definitions
- **Module declarations**: `module`, `extmodule`, `intmodule`, `memmodule` with port lists
- **Type system**: Ground types (UInt, SInt, Clock, Reset, AsyncReset, Analog), aggregate types (bundles, vectors), reference types (Probe, RWProbe), and property types
- **Statements**: Connect, when, instance, wire, register, memory declarations, printf, assert, assume, cover
- **Expressions**: Primitive operations, subfield/subindex/subaccess, literals, type casts
- **Annotations**: Inline `%[...]` annotations
- **Location tracking**: Source locations and `@[...]` info markers for debugging

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:1-56](), [lib/Dialect/FIRRTL/Export/FIREmitter.cpp:1-37]()
</old_str>

<old_str>
### FIRLexer: Lexical Analysis

The `FIRLexer` performs lexical analysis, converting raw text into a stream of `FIRToken` objects. It maintains the current position in the source buffer and provides tokens on demand to the parser.

**Token Categories** (defined in `FIRTokenKinds.def`):

| Category | Examples | Usage |
|----------|----------|-------|
| Markers | `eof`, `error` | End of file and error conditions |
| Identifiers | `identifier`, `literal_identifier` | Variable names, module names (backtick-quoted: `` `name` ``) |
| Literals | `integer`, `signed_integer`, `string`, `floatingpoint`, `version`, `radix_specified_integer` | Numeric constants, version numbers |
| Punctuation | `period`, `comma`, `colon`, `less`, `greater`, `lparen`, `rparen`, `lbrace`, `rbrace`, `lsquare`, `rsquare` | Structural delimiters |
| Keywords | `circuit`, `module`, `extmodule`, `input`, `output`, `wire`, `reg`, `when`, `else`, `connect`, etc. | FIRRTL language keywords |
| Special | `fileinfo` (`@[...]`), `inlineannotation` (`%[...]`) | Location and annotation metadata |

**Key Methods**:
- `lexToken()`: Advances to the next token by scanning the input
- `getToken()`: Returns the current token without advancing
- `getIndentation(FIRToken)`: Returns indentation level for indent-sensitive parsing
- `translateLocation(SMLoc)`: Converts source location to MLIR Location attribute

The lexer handles:
- Integer literals in multiple bases (decimal, hexadecimal `0hABC`, octal `0o777`, binary `0b1010`, legacy string format `"h123"`)
- Floating-point literals for parameters
- String literals with escape sequences
- Comments (`;` to end of line)
- Indentation-based scoping

Sources: [lib/Dialect/FIRRTL/Import/FIRLexer.cpp:1-400](), [lib/Dialect/FIRRTL/Import/FIRTokenKinds.def:1-190]()
</old_str>
<new_str>
## System Architecture

### Component Overview Diagram

```mermaid
flowchart TD
    subgraph "Input Processing"
        firFile[".fir File"]
        annoFile[".anno.json File"]
    end
    
    subgraph "Lexical Analysis"
        firFile --> FIRLexer["FIRLexer"]
        FIRLexer --> FIRToken["FIRToken Stream"]
        subgraph "Token Types (FIRTokenKinds.def)"
            tokKeyword["Keywords: circuit, module, wire, etc"]
            tokLiteral["Literals: integer, string, version"]
            tokPunct["Punctuation: period, colon, lparen"]
            tokId["Identifiers: identifier, literal_identifier"]
        end
    end
    
    subgraph "Syntactic Analysis"
        FIRToken --> FIRParser["FIRParser"]
        
        subgraph "SharedParserConstants"
            spcContext["MLIRContext *context"]
            spcOptions["FIRParserOptions options"]
            spcAliasMap["StringMap<FIRRTLType> aliasMap"]
            spcClassMap["DenseMap<StringRef, ClassLike> classMap"]
            spcCache["emptyArrayAttr, loIdentifier, hiIdentifier"]
        end
        
        FIRParser --> SharedParserConstants
        
        subgraph "Parser Methods"
            parseCircuit["parseCircuit()"]
            parseModule["parseModule()"]
            parseType["parseType()"]
            parseStatement["parseStatement()"]
            parseExpression["parseExpression()"]
            parseOptionalAnnotations["parseOptionalAnnotations()"]
        end
        
        FIRParser --> parseCircuit
        FIRParser --> parseModule
        FIRParser --> parseType
    end
    
    subgraph "Annotation Processing"
        annoFile --> FIRAnnotations["FIRAnnotations"]
        parseOptionalAnnotations --> FIRAnnotations
    end
    
    subgraph "MLIR IR Construction"
        parseCircuit --> CircuitOp["firrtl.circuit"]
        parseModule --> FModuleOp["firrtl.module / firrtl.extmodule"]
        parseStatement --> StmtOps["firrtl.connect, firrtl.wire, firrtl.instance"]
        parseExpression --> ExprOps["firrtl.add, firrtl.subfield, firrtl.constant"]
        FIRAnnotations --> AnnotationSet["AnnotationSet attached to ops"]
    end
    
    subgraph "Output"
        CircuitOp --> MLIRModule["MLIR Module with FIRRTL Dialect"]
        FModuleOp --> MLIRModule
        StmtOps --> MLIRModule
        ExprOps --> MLIRModule
        AnnotationSet --> MLIRModule
    end
    
    MLIRModule --> NextPass["Downstream FIRRTL Passes (Type Inference, Lowering)"]
```

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:63-103](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:114-314](), [lib/Dialect/FIRRTL/Import/FIRTokenKinds.def:1-190]()
</thinking>

### Class Hierarchy and Relationships Diagram

```mermaid
classDiagram
    class FIRLexer {
        -curPtr: const char*
        -curToken: FIRToken
        +lexToken() void
        +getToken() const FIRToken&
        +getIndentation() optional~unsigned~
        +translateLocation(SMLoc) Location
    }
    
    class FIRToken {
        -kind: Kind
        -spelling: StringRef
        -loc: SMLoc
        +getKind() Kind
        +getSpelling() StringRef
        +getLoc() SMLoc
        +is(Kind) bool
        +isNot(Kind) bool
    }
    
    class SharedParserConstants {
        +context: MLIRContext*
        +options: FIRParserOptions
        +aliasMap: StringMap~FIRRTLType~
        +classMap: DenseMap~StringRef, ClassLike~
        +emptyArrayAttr: ArrayAttr
        +loIdentifier: StringAttr
        +hiIdentifier: StringAttr
        +amountIdentifier: StringAttr
        +placeholderInnerRef: hw::InnerRefAttr
    }
    
    class FIRParser {
        -version: FIRVersion
        -constants: SharedParserConstants&
        -lexer: FIRLexer&
        -locatorFilenameCache: StringAttr
        -fileLineColLocCache: FileLineColLoc
        +parseCircuit() ParseResult
        +parseModule() ParseResult
        +parseType(FIRRTLType&) ParseResult
        +parseOptionalAnnotations(SMLoc&, StringRef&) ParseResult
        +parseIntLit(APInt&) ParseResult
        +parseId(StringRef&) ParseResult
        +emitError(SMLoc, Twine) InFlightDiagnostic
    }
    
    class LocWithInfo {
        -parser: FIRParser*
        -firLoc: SMLoc
        -infoLoc: optional~Location~
        +parseOptionalInfo() ParseResult
        +getLoc() Location
        +setDefaultLoc(Location) void
    }
    
    FIRParser --> FIRLexer : uses
    FIRParser --> SharedParserConstants : references
    FIRLexer --> FIRToken : produces
    FIRParser --> LocWithInfo : creates
```

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:63-103](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:114-314](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:379-433]()

## System Architecture

```mermaid
flowchart TD
    subgraph "FIR File Parsing"
        fir["FIR File(.fir)"] --> lexer["FIRLexer"]
        lexer --> tokens["FIRTokens"]
        tokens --> parser["FIRParser"]
        
        subgraph "Shared Parser State"
            constants["SharedParserConstants"]
            typeAliasMap["Type Alias Map"]
            classMap["Class Map"]
            macros["Common Identifiers/Values"]
        end
        
        parser <--> constants
    end
    
    subgraph "CIRCT IR Construction"
        parser --> circuit["FIRRTL Circuit Op"]
        parser --> modules["FIRRTL Module Ops"]
        parser --> expressions["FIRRTL Expressions"]
        parser --> statements["FIRRTL Statements"]
        parser --> annotations["FIRRTL Annotations"]
    end
    
    circuit --> compiler["CIRCT Compiler"]
    compiler --> HW["HW Dialect"]
    compiler --> Verilog["Verilog Output"]
```

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:61-102](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:109-313]()

## Parser Implementation

The parser implementation uses a recursive descent approach to process FIRRTL syntax. It consists of several key components:

## FIRRTL Version Handling

The parser enforces version-specific language features through `FIRVersion` (major, minor, patch) checking. The FIRRTL file must start with `FIRRTL version x.y.z` where `x.y.z >= 2.0.0`.

### Version Checking Flow Diagram

```mermaid
flowchart TD
    start["parseVersionLit()"] --> split["Split version string 'a.b.c'"]
    split --> parse["Parse major, minor, patch as APInt"]
    parse --> validate["Check >= minimumFIRVersion (2.0.0)"]
    validate -->|Valid| store["Store in FIRParser.version"]
    validate -->|Invalid| error["emitError: FIRRTL version must be >= 2.0.0"]
    
    store --> parsing["Continue parsing"]
    
    parsing --> feature["Encounter version-dependent feature"]
    feature --> require["requireFeature(FIRVersion, feature, loc)"]
    require -->|version >= required| allow["Parse feature"]
    require -->|version < required| errorFeat["emitError: feature is a FIRRTL x.y.z+ feature"]
    
    feature --> removed["removedFeature(FIRVersion, feature, loc)"]
    removed -->|version < removed| allow2["Parse feature"]
    removed -->|version >= removed| errorRem["emitError: feature was removed in FIRRTL x.y.z"]
```

**Key Methods**:
- `parseVersionLit(const Twine &message)`: Parses `version` token into `FIRParser.version` (major, minor, patch)
- `requireFeature(FIRVersion minimum, StringRef feature, SMLoc loc)`: Checks if `version >= minimum`, emits error if not
- `removedFeature(FIRVersion removedVersion, StringRef feature, SMLoc loc)`: Checks if `version < removedVersion`, emits error if not

**Example Version Checks**:
- Radix-specified integer literals (`0h`, `0o`, `0d`, `0b`): Require FIRRTL 2.4.0+ ([FIRParser.cpp:554-555]())
- String-encoded integers (`"h..."`, `"o..."`, `"b..."`): Removed in FIRRTL 3.0.0+ ([FIRParser.cpp:576-578]())
- Colored probes (probes with layer annotations): Require FIRRTL 4.0.0+ ([FIRParser.cpp:1060-1061]())

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:660-683](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:177-200](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:554-578]()

### Parser Architecture

The main parser consists of:

1. `FIRParser` - Core parsing logic
2. `SharedParserConstants` - Shared state across all parser instances (used for parallel parsing)

The parser is organized using a hierarchy of parsing methods:

- Top-level circuit and module parsing
- Type parsing
- Expression parsing
- Statement parsing
- Port and parameter parsing

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:109-313]()

### Parsing Process

The parsing process follows these main steps:

1. Initialize parser with input file and version information
2. Parse the `FIRRTL version x.y.z` header
3. Parse the `circuit name :` declaration
4. Process circuit body, including:
   - Module declarations
   - External module declarations
   - Memory module declarations
5. For each module, parse:
   - Ports
   - Statement block
   - Parameters and annotations

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:600-900]() (approximate, as the file is very large)

## Type System Parsing

The `parseType(FIRRTLType &result, const Twine &message)` method handles the complete FIRRTL type system through recursive descent parsing. It populates the `result` parameter with the parsed type and returns success/failure.

### Type Parsing Decision Tree Diagram

```mermaid
flowchart TD
    parseType["parseType(FIRRTLType &result)"] --> checkToken{"getToken().getKind()"}
    
    checkToken -->|kw_Clock| clock["ClockType::get(context)"]
    checkToken -->|kw_Reset| reset["ResetType::get(context)"]
    checkToken -->|kw_AsyncReset| asyncreset["AsyncResetType::get(context)"]
    checkToken -->|kw_UInt/kw_SInt/kw_Analog| intType["Parse optional width<br/>UIntType/SIntType/AnalogType::get(context, width)"]
    checkToken -->|kw_Inst| instType["Parse '<' Id '>'<br/>Look up class in classMap<br/>Return classOp.getInstanceType()"]
    checkToken -->|kw_AnyRef| anyref["AnyRefType::get(context)"]
    checkToken -->|kw_Domain| domain["DomainType::get(context)"]
    checkToken -->|kw_Probe/kw_RWProbe| probe["Parse '<' type (',' layers)? '>'<br/>RefType::get(innerType, forceable, layer)"]
    checkToken -->|kw_const| constType["Parse type<br/>Add const modifier"]
    checkToken -->|kw_String| string["StringType::get(context)"]
    checkToken -->|kw_Integer| integer["FIntegerType::get(context)"]
    checkToken -->|kw_Bool| bool["BoolType::get(context)"]
    checkToken -->|kw_Double| double["DoubleType::get(context)"]
    checkToken -->|kw_Path| path["PathType::get(context)"]
    checkToken -->|kw_List| list["parseListType()<br/>ListType::get(context, elementType)"]
    checkToken -->|l_brace_bar| enum["parseEnumType()"]
    checkToken -->|l_brace| bundle["Parse bundle fields<br/>field: (flip)? fieldId ':' type<br/>BundleType::get(context, elements)"]
    checkToken -->|identifier| alias["Look up in aliasMap<br/>Return aliased type"]
    
    bundle --> recurse["Recursive parseType() for each field"]
    probe --> recurse2["Recursive parseType() for inner type"]
    
    parseType --> array["Check for '[' intLit ']' suffix<br/>FVectorType::get(elementType, size)"]
```

**Type Categories**:

| Type | Syntax Example | Result Type |
|------|----------------|-------------|
| Ground types | `UInt<8>`, `SInt<32>`, `Clock`, `Reset`, `AsyncReset`, `Analog<4>` | `UIntType`, `SIntType`, `ClockType`, `ResetType`, `AsyncResetType`, `AnalogType` |
| Bundles | `{ a: UInt<8>, flip b: SInt<16> }` | `BundleType` with elements |
| Vectors | `UInt<8>[10]` | `FVectorType` of element type and size |
| Reference types | `Probe<UInt<8>>`, `RWProbe<UInt<8>, A.B>` | `RefType` (read-only or forceable) with optional layer |
| Enum types | `{| A, B = 2, C : UInt<8> |}` | `FEnumType` with variants |
| Property types | `String`, `Integer`, `Bool`, `Double`, `Path` | `StringType`, `FIntegerType`, `BoolType`, `DoubleType`, `PathType` |
| List types | `List<Integer>` | `ListType` of element property type |
| Const types | `const UInt<8>` | Type with const modifier |
| Type aliases | `MyType` (resolved from `type MyType = ...`) | Aliased type from `aliasMap` |
| Instance types | `Inst<MyClass>` | `ClassType` instance (for object-oriented constructs) |

**Special Parsing Cases**:
- **Optional width**: Ground types can have `<intLit>` or omit width for unknown width
- **Flip modifier**: Bundle fields can have `flip` to reverse the direction
- **Enum values**: Enum variants can specify explicit integer values and associated data types
- **Layers**: Probe types can specify color layers (FIRRTL 4.0.0+) for layer-based design

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:959-1229](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:808-912]()

## Annotation Handling

FIRRTL supports annotations through two mechanisms: inline annotations embedded in `.fir` files and external annotations in `.anno.json` files. The parser handles inline annotations; external annotations are loaded separately and merged.

### Inline Annotation Parsing Diagram

```mermaid
flowchart TD
    parse["Parsing operation or declaration"] --> check["getToken().is(FIRToken::inlineannotation)?"]
    check -->|No| continue["Continue parsing without annotations"]
    check -->|Yes| extract["Extract JSON blob from '%[...]' token"]
    
    extract --> location["Store annotation SMLoc"]
    location --> spelling["result = getTokenSpelling().drop_front(2).drop_back(1)"]
    spelling --> consume["consumeToken(FIRToken::inlineannotation)"]
    consume --> attach["Attach annotation string to operation/port"]
    
    attach --> convert["Later: Convert JSON string to AnnotationSet"]
    convert --> process["Process by LowerAnnotations pass"]
```

**`parseOptionalAnnotations(SMLoc &loc, StringRef &result)` Method**:
- Checks if current token is `FIRToken::inlineannotation` (syntax: `%[JSON]`)
- Extracts the JSON blob by dropping the `%[` prefix and `]` suffix
- Stores the source location in `loc` parameter
- Returns the JSON string in `result` parameter
- This JSON is later processed by `FIRAnnotations` helpers to convert to structured `AnnotationSet`

**Annotation Format**:
```
%[{"class": "circt.SomeAnnotation", "target": "~Circuit|Module>wire", "value": 42}]
```

**Annotation Attachment Points**:
- **Circuits**: Attached to `firrtl.circuit` operation
- **Modules**: Attached to `firrtl.module` or `firrtl.extmodule` operations
- **Ports**: Attached to individual port entries in port annotations array
- **Statements/Declarations**: Attached to `firrtl.wire`, `firrtl.reg`, `firrtl.instance`, etc.

The parser stores annotations as string attributes which are later converted to structured annotations by `importAnnotationsFromJSONRaw` and processed by the annotation system (see [Annotation Processing and Resolution](#3.1)).

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:497-508](), [lib/Dialect/FIRRTL/Import/FIRAnnotations.h:1-50]()

## Expression Parsing

The parser handles various FIRRTL expressions:

1. Literals (constants, special constants)
2. References (to wires, registers, nodes, ports)
3. Subfield, subindex, and subaccess operations
4. Primitive operations (add, sub, mul, etc.)
5. Type conversion operations (asUInt, asSInt, etc.)

Most primitive operations are parsed using the `emitPrimExpr` method which handles the general case of primitive operations with operands and attributes.

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:615-641](), [lib/Dialect/FIRRTL/Import/FIRLexer.cpp:127-144]()

## Statement Parsing

The parser processes various FIRRTL statements:

1. Connect and MatchingConnect statements
2. When statements (conditionals)
3. Wire, Register, and Memory declarations
4. Instances of modules
5. Print, Assert, Assume, and Cover statements

These statements are parsed in the context of a module body.

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:1300-1500]() (approximate, as the file is very large), [lib/Dialect/FIRRTL/FIRRTLStatements.td:25-192]()

## Location Tracking and Info Locators

The parser maintains detailed source location information for error diagnostics and debug information. It combines two location sources: the `.fir` file location and optional `@[...]` info markers that reference original source locations.

### Location Tracking System Diagram

```mermaid
flowchart TD
    subgraph "Location Sources"
        firLoc["SMLoc: Position in .fir file"]
        infoMarker["@[SourceFile.scala 123:45] Info marker"]
    end
    
    subgraph "LocWithInfo Helper Class"
        create["LocWithInfo(firLoc, parser)"]
        create --> parseInfo["parseOptionalInfo()"]
        parseInfo --> check{"Found @info marker?"}
        check -->|No| useFir["infoLoc = parser->translateLocation(firLoc)"]
        check -->|Yes| parseMarker["parseOptionalInfoLocator(loc)"]
        parseMarker --> policy{"infoLocatorHandling policy"}
        policy -->|IgnoreInfo| useFir2["Use .fir location"]
        policy -->|PreferInfo| useInfo["infoLoc = info marker location"]
        policy -->|FusedInfo| fused["infoLoc = FusedLoc(info, firLoc)"]
    end
    
    subgraph "Location Usage"
        getLoc["getLoc()"] --> return["Return infoLoc or fall back to firLoc"]
        return --> attach["Attach to MLIR operation"]
        attach --> diagnostic["Used in error messages and debug info"]
    end
```

**`LocWithInfo` Helper Class**:
- Encapsulates location tracking for each parsed construct
- Stores both `.fir` file location (`SMLoc firLoc`) and optional info marker location (`std::optional<Location> infoLoc`)
- `parseOptionalInfo()`: Checks for and parses `@[...]` info marker
- `getLoc()`: Returns the appropriate location based on policy
- `setDefaultLoc(Location)`: Provides fallback location if no info marker exists

**`parseOptionalInfoLocator(LocationAttr &result)` Method**:
- Checks if current token is `FIRToken::fileinfo` (syntax: `@[file 123:45]`)
- Parses the info string using `maybeStringToLocation` helper
- Respects `FIRParserOptions::InfoLocHandling` policy:
  - `IgnoreInfo`: Don't parse info markers, return immediately
  - `PreferInfo`: Use info marker location, discard .fir location
  - `FusedInfo`: Create `FusedLoc` combining both locations
- Caches `FileLineColLoc` using `locatorFilenameCache` and `fileLineColLocCache` for efficiency

**Info Marker Format**:
```
@[filename.scala 42:13]
```

This location tracking enables precise error messages that point to the original Chisel/FIRRTL source, not just the emitted `.fir` file.

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:379-433](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:437-468](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:155-163]()

## Parallel Parsing Support

The parser is designed to support parallel parsing of multiple modules through the `SharedParserConstants` class, which allows multiple `FIRParser` instances to share immutable state.

### Shared State Architecture Diagram

```mermaid
flowchart TD
    subgraph "Single SharedParserConstants Instance"
        spc["SharedParserConstants"]
        spcFields["• MLIRContext *context<br/>• FIRParserOptions options<br/>• StringMap<FIRRTLType> aliasMap<br/>• DenseMap<StringRef, ClassLike> classMap<br/>• ArrayAttr emptyArrayAttr<br/>• StringAttr lo/hi/amountIdentifier<br/>• hw::InnerRefAttr placeholderInnerRef"]
        spc --> spcFields
    end
    
    subgraph "Multiple Parser Instances"
        parser1["FIRParser 1<br/>Parsing Module A"]
        parser2["FIRParser 2<br/>Parsing Module B"]
        parser3["FIRParser 3<br/>Parsing Module C"]
        
        state1["• FIRLexer lexer1<br/>• FIRVersion version<br/>• locatorFilenameCache"]
        state2["• FIRLexer lexer2<br/>• FIRVersion version<br/>• locatorFilenameCache"]
        state3["• FIRLexer lexer3<br/>• FIRVersion version<br/>• locatorFilenameCache"]
        
        parser1 --> state1
        parser2 --> state2
        parser3 --> state3
    end
    
    parser1 -.read-only reference.-> spc
    parser2 -.read-only reference.-> spc
    parser3 -.read-only reference.-> spc
    
    state1 --> module1["firrtl.module @A"]
    state2 --> module2["firrtl.module @B"]
    state3 --> module3["firrtl.module @C"]
    
    module1 --> circuit["firrtl.circuit 'Top'"]
    module2 --> circuit
    module3 --> circuit
```

**Design Rationale**:
- `SharedParserConstants` contains immutable, context-wide state that can be safely shared across threads
- Each `FIRParser` has its own `FIRLexer` and parsing state for independent operation
- Type aliases and class definitions are stored in shared maps for cross-module references
- Common attributes (like `emptyArrayAttr`, identifier strings) are cached once to reduce memory allocation

**Comment from source code** ([FIRParser.cpp:305-307]()):
> "FIRParser is subclassed and reinstantiated. Do not add additional non-trivial state here, add it to SharedParserConstants."

This architecture enables efficient parallel parsing of large FIRRTL designs with many modules.

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:63-103](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:301-310]()

## Integration with CIRCT Compilation Flow

The FIRRTL parser serves as the entry point for FIRRTL designs into the CIRCT compilation pipeline. The parsed IR undergoes multiple transformation stages before being lowered to synthesizable Verilog.

### Compilation Pipeline Integration Diagram

```mermaid
flowchart LR
    subgraph "Input"
        firFile[".fir File<br/>FIRRTL Text"]
        annoFile[".anno.json<br/>Annotations"]
    end
    
    firFile --> importFirrtl["circt-translate<br/>--import-firrtl"]
    annoFile --> importFirrtl
    
    importFirrtl --> parse["FIRParser::parseCircuit()"]
    parse --> firrtlIR["MLIR Module with<br/>firrtl.circuit<br/>firrtl.module<br/>firrtl.wire, etc."]
    
    subgraph "FIRRTL Dialect Passes (Cluster 1, 10)"
        firrtlIR --> typeInference["InferWidths<br/>InferResets"]
        typeInference --> annotations["LowerAnnotations<br/>GrandCentral<br/>BlackBoxReader"]
        annotations --> optimize["IMConstProp<br/>Dedup<br/>IMDeadCodeElim"]
        optimize --> lowerTypes["LowerTypes<br/>Flatten aggregates"]
    end
    
    subgraph "FIRRTL to HW Lowering (Cluster 3)"
        lowerTypes --> lowerToHW["LowerFIRRTLToHW"]
        lowerToHW --> hwIR["hw.module<br/>comb.add<br/>sv.always"]
    end
    
    subgraph "Export (Cluster 2)"
        hwIR --> exportVerilog["ExportVerilog"]
        exportVerilog --> verilog[".sv/.v Files<br/>SystemVerilog"]
    end
```

**Key Transformations After Parsing**:
1. **Type Inference** ([Type Inference](#2.3)): Resolve unknown widths and reset types
2. **Annotation Processing** ([Annotation Processing](#3.1)): Lower and apply annotations like DontTouch, GrandCentral interfaces
3. **Type Lowering** ([LowerTypes](lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp)): Flatten aggregate types (bundles, vectors) into ground types
4. **FIRRTL to HW** ([FIRRTL to HW Lowering](#2.5)): Convert FIRRTL operations to HW/Comb/SV dialect operations
5. **Export Verilog** ([Verilog Export System](#5.1)): Emit synthesizable Verilog text

The parser's output (`firrtl.circuit` with `firrtl.module` operations) is the foundation that all subsequent passes build upon.

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:1-56](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:676-750]()

## Error Handling

The parser provides robust error handling:

1. Lexer errors for invalid tokens or characters
2. Parser errors for syntax issues
3. Semantic errors for type mismatches or invalid operations
4. Version compatibility errors

All errors include source location information for better debugging.

```mermaid
flowchart TD
    error["Error detected"] --> emitError["emitError(location, message)"]
    emitError --> diagnostic["Create diagnostic with source location"]
    diagnostic --> abort["Abort current parsing operation"]
    abort --> recover["Attempt recovery if possible"]
```

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:321-333](), [test/Dialect/FIRRTL/parse-errors.fir:1-50]()

## Integration with CIRCT

The FIRRTL parser is a key component in the CIRCT compilation flow:

```mermaid
flowchart LR
    fir["FIRRTL .fir File"] --> parser["FIRRTL Parser"]
    parser --> firrtlDialect["FIRRTL Dialect IR"]
    firrtlDialect --> passes["FIRRTL Optimization Passes"]
    passes --> lowering["Lowering to HW Dialect"]
    lowering --> hwDialect["HW Dialect IR"]
    hwDialect --> codeGen["Code Generation (Verilog, SystemVerilog)"]
    
    subgraph "FIRRTL to HW Conversion"
        lowering
        moduleConversion["Module Conversion"]
        typeConversion["Type Conversion"]
        expressionConversion["Expression Conversion"]
    end
```

The parser creates the initial FIRRTL dialect representation that serves as input to optimization passes and eventual lowering to hardware description languages.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1-12](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:630-655]()

## Usage Example

The parser is typically used through the `firtool` command-line utility:

```
firtool input.fir --format=fir --mlir-print-debuginfo
```

The parser is also used by translation registrations to enable importing FIRRTL files in the MLIR ecosystem.

Sources: [test/Dialect/FIRRTL/parse-basic.fir:1-5](), [test/firtool/print.fir:1-4]()

## Common Parsing Patterns

The parser implements several common parsing patterns to handle FIRRTL syntax:

1. **Token Consumption**: `consumeToken()`, `consumeIf()` for advancing the lexer
2. **List Parsing**: `parseListUntil()` for comma-separated lists
3. **Type Parsing**: `parseType()`, `parseOptionalWidth()` for type declarations
4. **Expression Parsing**: Based on primitive operation signatures
5. **Error Recovery**: Strategic error recovery to continue parsing after errors

Sources: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:213-246](), [lib/Dialect/FIRRTL/Import/FIRParser.cpp:348-368]()

## Summary

The FIRRTL Parser and Import system provides a robust mechanism for converting textual FIRRTL files into CIRCT's internal representation. It handles the full FIRRTL language specification with version checking, comprehensive error reporting, and integration with the larger CIRCT ecosystem. The parser is structured to be maintainable and extensible as the FIRRTL language evolves.

---

# Page: FIRRTL Operations and Types

# FIRRTL Operations and Types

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



This document describes the operations and type system of the FIRRTL dialect. It covers the concrete MLIR operation definitions, type hierarchies, and how operations interact with the type system through type inference and canonicalization.

For information about parsing `.fir` files into these operations, see [FIRRTL Parser and Import](#2.1). For details on how FIRRTL operations are lowered to HW/SV dialects, see [FIRRTL to HW Lowering](#2.5). For type-level transformations like width inference, see [Type Inference](#2.3).

---

## Type System Overview

The FIRRTL type system is organized into several categories: base types for primitive hardware values, aggregate types for structured data, reference types for non-local access, and property types for compile-time values.

### Type Hierarchy

**Title: FIRRTL Type Class Hierarchy**

```mermaid
graph TB
    FIRRTLType["FIRRTLType<br/>mlir::Type base"]
    
    subgraph "FIRRTLBaseType"
        GroundTypes["Ground Types<br/>isGround() = true"]
        AggregateTypes["Aggregate Types<br/>isGround() = false"]
        
        GroundTypes --> UIntType["UIntType<br/>getWidth(): int32_t<br/>file: FIRRTLTypes.td"]
        GroundTypes --> SIntType["SIntType<br/>getWidth(): int32_t<br/>file: FIRRTLTypes.td"]
        GroundTypes --> ClockType["ClockType<br/>file: FIRRTLTypes.td"]
        GroundTypes --> ResetType["ResetType<br/>file: FIRRTLTypes.td"]
        GroundTypes --> AsyncResetType["AsyncResetType<br/>file: FIRRTLTypes.td"]
        GroundTypes --> AnalogType["AnalogType<br/>getWidth(): int32_t<br/>file: FIRRTLTypes.td"]
        
        AggregateTypes --> BundleType["BundleType<br/>getElements(): ArrayRef<BundleElement><br/>getFieldID(idx): unsigned"]
        AggregateTypes --> FVectorType["FVectorType<br/>getElementType(): FIRRTLBaseType<br/>getNumElements(): size_t"]
    end
    
    subgraph "Reference Types"
        RefType["RefType<br/>getType(): FIRRTLBaseType<br/>getForceable(): bool<br/>getLayer(): SymbolRefAttr"]
    end
    
    subgraph "Property Types"
        PropertyType["PropertyType"]
        PropertyType --> IntegerType["IntegerType"]
        PropertyType --> StringType["StringType"]
        PropertyType --> ListType["ListType<br/>getElementType(): PropertyType"]
        PropertyType --> ClassType["ClassType<br/>getNameAttr(): FlatSymbolRefAttr"]
    end
    
    FIRRTLType --> FIRRTLBaseType
    FIRRTLBaseType --> GroundTypes
    FIRRTLBaseType --> AggregateTypes
    FIRRTLType --> RefType
    FIRRTLType --> PropertyType
    
    subgraph "Type Aliases"
        BaseTypeAliasType["BaseTypeAliasType<br/>getName(): StringAttr<br/>file: FIRRTLTypes.td"]
    end
    
    FIRRTLBaseType --> BaseTypeAliasType
```

**Sources:**
- Type definitions: [include/circt/Dialect/FIRRTL/FIRRTLTypes.td]()
- Type parsing: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:940-1178]()
- Type utilities: [lib/Dialect/FIRRTL/FIRRTLTypes.cpp]()

### Base Type Properties

FIRRTL base types track several critical properties that affect compilation:

| Property | Description | Tracked By |
|----------|-------------|------------|
| Width | Bit width for integer types | `getWidth()` / `hasWidth()` |
| Signedness | Signed vs unsigned integers | `isSigned()` / `isUnsigned()` |
| Passivity | No flipped fields | `isPassive()` |
| Containment | Contains analog, const, etc. | `containsAnalog()`, `containsConst()` |
| Ground | No aggregate structure | `isGround()` |

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLTypes.cpp]()
- [lib/Dialect/FIRRTL/Import/FIRParser.cpp:1016-1035]()

### Type Parsing in .fir Files

**Title: FIRRTL Type Parsing Functions and Grammar**

The `FIRParser::parseType()` method at [lib/Dialect/FIRRTL/Import/FIRParser.cpp:940-1178]() dispatches to specific parsing functions based on token kind.

```mermaid
graph TB
    subgraph "Parser Entry Point"
        parseType["ParseResult parseType(<br/>  FIRRTLType &result,<br/>  const Twine &message)<br/>file: FIRParser.cpp:940"]
    end
    
    subgraph "Simple Type Tokens"
        parseType --> CheckToken["switch (getToken().getKind())"]
        CheckToken --> UInt["case kw_UInt:<br/>parseOptionalWidth(&width)<br/>UIntType::get(context, width)"]
        CheckToken --> SInt["case kw_SInt:<br/>parseOptionalWidth(&width)<br/>SIntType::get(context, width)"]
        CheckToken --> Clock["case kw_Clock:<br/>ClockType::get(context)"]
        CheckToken --> Reset["case kw_Reset:<br/>ResetType::get(context)"]
        CheckToken --> AsyncReset["case kw_AsyncReset:<br/>AsyncResetType::get(context)"]
    end
    
    subgraph "Aggregate Type Tokens"
        CheckToken --> Bundle["case l_brace:<br/>Parse bundle fields:<br/>  flip? id ':' type<br/>BundleType::get(fields, context)"]
        CheckToken --> Vector["After base type, check l_square:<br/>parseIntLit(&size)<br/>FVectorType::get(elementType, size)"]
        CheckToken --> Enum["case kw_enum:<br/>parseEnumType(result)<br/>lines 1108-1155"]
    end
    
    subgraph "Reference Type Tokens"
        CheckToken --> Probe["case kw_Probe:<br/>parse '&lt;' type (',' layer)? '&gt;'<br/>RefType::get(type, false, layer)"]
        CheckToken --> RWProbe["case kw_RWProbe:<br/>parse '&lt;' type (',' layer)? '&gt;'<br/>RefType::get(type, true, layer)"]
    end
    
    subgraph "Helper Functions"
        parseOptionalWidth["ParseResult parseOptionalWidth(<br/>  int32_t &result)<br/>Parses '&lt;' intLit '&gt;'<br/>Returns -1 if absent"]
        
        parseEnumType["ParseResult parseEnumType(<br/>  FIRRTLType &result)<br/>file: FIRParser.cpp:1108-1155"]
        
        parseFieldId["ParseResult parseFieldId(<br/>  StringRef &result)<br/>Accepts id or literal_identifier"]
    end
    
    UInt --> parseOptionalWidth
    SInt --> parseOptionalWidth
    Bundle --> parseFieldId
    Enum --> parseEnumType
```

**Sources:**
- Main type parsing: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:940-1178]()
- Width parsing: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:689-697]()
- Enum parsing: [lib/Dialect/FIRRTL/Import/FIRParser.cpp:1108-1155]()
- Token kinds: [lib/Dialect/FIRRTL/Import/FIRTokenKinds.def]()
- Test examples: [test/Dialect/FIRRTL/parse-basic.fir:58-73]()

---

## Operation Categories

FIRRTL operations are organized into four main categories based on their syntactic and semantic roles.

### Operation Taxonomy

**Title: FIRRTL Operation Categories and TableGen Definitions**

```mermaid
graph TB
    subgraph "Structural Operations"
        CircuitOp["CircuitOp<br/>mnemonic: firrtl.circuit<br/>file: FIRRTLStructure.td:26-123<br/>traits: IsolatedFromAbove, SymbolTable"]
        FModuleOp["FModuleOp<br/>mnemonic: firrtl.module<br/>file: FIRRTLStructure.td<br/>interface: FModuleLike"]
        FExtModuleOp["FExtModuleOp<br/>mnemonic: firrtl.extmodule<br/>file: FIRRTLStructure.td<br/>interface: FModuleLike"]
        InstanceOp["InstanceOp<br/>mnemonic: firrtl.instance<br/>file: FIRRTLDeclarations.td:49-129<br/>interface: FInstanceLike"]
    end
    
    subgraph "Declaration Operations"
        WireOp["WireOp<br/>mnemonic: firrtl.wire<br/>file: FIRRTLDeclarations.td<br/>base: HardwareDeclOp"]
        RegOp["RegOp<br/>mnemonic: firrtl.reg<br/>file: FIRRTLDeclarations.td<br/>args: clock"]
        RegResetOp["RegResetOp<br/>mnemonic: firrtl.regreset<br/>file: FIRRTLDeclarations.td<br/>args: clock, reset, init"]
        NodeOp["NodeOp<br/>mnemonic: firrtl.node<br/>file: FIRRTLDeclarations.td<br/>flow: Source"]
        MemOp["MemOp<br/>mnemonic: firrtl.mem<br/>file: FIRRTLDeclarations.td<br/>method: getMemPortKindFromType()"]
    end
    
    subgraph "Expression Operations"
        ConstantOp["ConstantOp<br/>mnemonic: firrtl.constant<br/>file: FIRRTLExpressions.td:89-111<br/>traits: Pure, ConstantLike"]
        AddPrimOp["AddPrimOp<br/>mnemonic: firrtl.add<br/>file: FIRRTLExpressions.td<br/>base: FIRRTLExprOp"]
        AndPrimOp["AndPrimOp<br/>mnemonic: firrtl.and<br/>file: FIRRTLExpressions.td<br/>fold: constFoldFIRRTLBinaryOp"]
        MuxPrimOp["MuxPrimOp<br/>mnemonic: firrtl.mux<br/>file: FIRRTLExpressions.td<br/>inferReturnType()"]
        SubfieldOp["SubfieldOp<br/>mnemonic: firrtl.subfield<br/>file: FIRRTLExpressions.td<br/>attr: fieldIndex"]
        SubindexOp["SubindexOp<br/>mnemonic: firrtl.subindex<br/>file: FIRRTLExpressions.td<br/>attr: index"]
    end
    
    subgraph "Statement Operations"
        ConnectOp["ConnectOp<br/>mnemonic: firrtl.connect<br/>file: FIRRTLStatements.td<br/>Last Connect Semantics"]
        MatchingConnectOp["MatchingConnectOp<br/>mnemonic: firrtl.matchingconnect<br/>file: FIRRTLStatements.td<br/>Strict type match"]
        WhenOp["WhenOp<br/>mnemonic: firrtl.when<br/>file: FIRRTLStatements.td<br/>traits: RecursiveMemoryEffects"]
        PrintFOp["PrintFOp<br/>mnemonic: firrtl.printf<br/>file: FIRRTLStatements.td"]
    end
```

**Sources:**
- Structure ops: [include/circt/Dialect/FIRRTL/FIRRTLStructure.td:26-123]()
- Declaration ops: [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td:29-300]()
- Expression ops: [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td:32-700]()
- Statement ops: [include/circt/Dialect/FIRRTL/FIRRTLStatements.td]()
- Op implementations: [lib/Dialect/FIRRTL/FIRRTLOps.cpp]()

---

## Structural Operations

Structural operations define the modular hierarchy and connectivity of FIRRTL designs.

### Circuit and Module Operations

```mermaid
graph TB
    CircuitOp["CircuitOp<br/>class: CircuitOp<br/>file: FIRRTLStructure.td"]
    
    CircuitOp --> FModuleOp["FModuleOp<br/>class: FModuleOp<br/>Hardware module body"]
    CircuitOp --> FExtModuleOp["FExtModuleOp<br/>class: FExtModuleOp<br/>External declaration"]
    CircuitOp --> FMemModuleOp["FMemModuleOp<br/>class: FMemModuleOp<br/>Memory generator"]
    
    FModuleOp --> Ports["Port Definitions<br/>portDirections: DenseBoolArrayAttr<br/>portNames: StrArrayAttr<br/>portTypes: Type array<br/>portAnnotations: ArrayAttr"]
    
    FModuleOp --> Body["Module Body<br/>Region with operations"]
    
    Body --> InstanceOp["InstanceOp<br/>moduleName: FlatSymbolRefAttr<br/>results: port values"]
    Body --> DeclOps["Declaration Ops<br/>Wire, Reg, Node, Mem"]
    Body --> StmtOps["Statement Ops<br/>Connect, When, etc."]
```

The `CircuitOp` serves as the top-level container with `IsolatedFromAbove`, `SymbolTable`, and `InnerRefNamespace` traits. Modules implement the `FModuleLike` interface, providing uniform access to port information.

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLStructure.td:26-123]()
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp:466-648]()

### Instance Operation Details

`InstanceOp` instantiates modules and provides access to their ports as SSA values:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `moduleName` | `FlatSymbolRefAttr` | Target module symbol |
| `name` | `StrAttr` | Instance name |
| `nameKind` | `NameKindAttr` | Name preservation hint |
| `portDirections` | `DenseBoolArrayAttr` | Input/output directions |
| `portNames` | `StrArrayAttr` | Port names |
| `portAnnotations` | `PortAnnotationsAttr` | Per-port metadata |
| `layers` | `LayerArrayAttr` | Layer requirements |
| `lowerToBind` | `UnitAttr` | Use SystemVerilog bind |

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td:49-129]()
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp]()
- [test/Dialect/FIRRTL/parse-basic.fir:303-307]()

---

## Declaration Operations

Declaration operations create storage locations and intermediate values in the hardware design.

### Storage Declarations

```mermaid
graph LR
    subgraph "Wire Declaration"
        WireOp["WireOp<br/>createWire()"]
        WireOp --> WireValue["Result: wire value<br/>Type: FIRRTLBaseType<br/>Flow: Duplex"]
    end
    
    subgraph "Register Declaration"
        RegOp["RegOp<br/>clock: ClockType"]
        RegResetOp["RegResetOp<br/>clock: ClockType<br/>reset: ResetType<br/>resetValue: FIRRTLBaseType"]
        
        RegOp --> RegValue["Result: register value<br/>Flow: Duplex"]
        RegResetOp --> RegResetValue["Result: register value<br/>Flow: Duplex"]
    end
    
    subgraph "Node Declaration"
        NodeOp["NodeOp<br/>input: FIRRTLType"]
        NodeOp --> NodeValue["Result: node value<br/>Flow: Source<br/>Single assignment"]
    end
    
    subgraph "Memory Declaration"
        MemOp["MemOp<br/>readLatency: ui32<br/>writeLatency: ui32<br/>depth: ui64<br/>dataType: FIRRTLBaseType"]
        MemOp --> MemPorts["Results: memory ports<br/>Type: Bundle with fields<br/>- addr, en, clk, data<br/>- mask (write), wmode (readwrite)"]
    end
```

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td]()
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp:104-142]()
- [test/Dialect/FIRRTL/parse-basic.fir:92-130]()

### Memory Port Structures

Memory operations return bundle-typed ports whose structure depends on the port kind. The `getMemPortKindFromType()` function at [lib/Dialect/FIRRTL/FIRRTLOps.cpp:145-182]() determines the kind by examining field names.

| Port Kind | Bundle Fields | Determined By |
|-----------|---------------|---------------|
| Read | `addr`, `en`, `clk`, `data` | `fields == (addr\|en\|clk\|data)` |
| Write | `addr`, `en`, `clk`, `data`, `mask` | `fields == (addr\|en\|clk\|data\|mask)` |
| ReadWrite | `addr`, `en`, `clk`, `rdata`, `wdata`, `wmask`, `wmode` | `fields == (addr\|en\|clk\|wdata\|wmask\|rdata\|wmode)` |
| Debug | Other field combinations | Default case |

Field detection uses bit flags (lines 146-173) and a `StringSwitch` to map field names to bit positions. The MemOp at [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td]() defines memory attributes like `readLatency`, `writeLatency`, and `depth`.

**Sources:**
- Port kind detection: [lib/Dialect/FIRRTL/FIRRTLOps.cpp:145-182]()
- MemOp definition: [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td]()
- Memory port subfields: [lib/Dialect/FIRRTL/FIRRTLOps.cpp:122-142]()
- Test examples: [test/Dialect/FIRRTL/parse-basic.fir]()

---

## Expression Operations

Expression operations compute values from operands and include arithmetic, logical, bitwise, comparison, and type conversion operations.

### Arithmetic Operations

```mermaid
graph TB
    subgraph "Binary Arithmetic"
        AddPrimOp["AddPrimOp<br/>Result width: max(w1,w2)+1"]
        SubPrimOp["SubPrimOp<br/>Result width: max(w1,w2)+1"]
        MulPrimOp["MulPrimOp<br/>Result width: w1+w2"]
        DivPrimOp["DivPrimOp<br/>Result width: w1"]
        RemPrimOp["RemPrimOp<br/>Result width: min(w1,w2)"]
    end
    
    subgraph "Shift Operations"
        ShlPrimOp["ShlPrimOp<br/>Static shift left<br/>Result width: w+amount"]
        ShrPrimOp["ShrPrimOp<br/>Static shift right<br/>Result width: w-amount"]
        DShlPrimOp["DShlPrimOp<br/>Dynamic shift left<br/>Result width: w+2^n-1"]
        DShrPrimOp["DShrPrimOp<br/>Dynamic shift right<br/>Result width: w"]
    end
    
    subgraph "Type Inference"
        inferReturnType["FIRRTLExprOp::inferReturnType()<br/>Called by InferTypeOpInterface"]
        inferReturnType --> WidthCalculation["Width calculation<br/>Based on operand widths<br/>and operation semantics"]
    end
    
    AddPrimOp --> inferReturnType
    MulPrimOp --> inferReturnType
    DShlPrimOp --> inferReturnType
```

All expression operations inherit from `FIRRTLExprOp` and implement `InferTypeOpInterface`, allowing the result type to be computed from operand types and attributes.

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td:32-87]()
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:409-539]()
- [test/Dialect/FIRRTL/canonicalization.mlir:67-114]()

### Bitwise and Logical Operations

| Operation | Mnemonic | Width Rule | Constant Folding |
|-----------|----------|------------|------------------|
| `AndPrimOp` | `firrtl.and` | `max(w1, w2)` | `x & 0 → 0`, `x & -1 → x`, `x & x → x` |
| `OrPrimOp` | `firrtl.or` | `max(w1, w2)` | `x \| 0 → x`, `x \| -1 → -1`, `x \| x → x` |
| `XorPrimOp` | `firrtl.xor` | `max(w1, w2)` | `x ^ 0 → x`, `x ^ x → 0` |
| `NotPrimOp` | `firrtl.not` | `w` | `~(~x) → x` |
| `AndRPrimOp` | `firrtl.andr` | `1` | All bits set check |
| `OrRPrimOp` | `firrtl.orr` | `1` | Any bit set check |
| `XorRPrimOp` | `firrtl.xorr` | `1` | Parity check |

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td]()
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:542-656]()
- [test/Dialect/FIRRTL/canonicalization.mlir:116-319]()

### Bit Manipulation Operations

```mermaid
graph LR
    subgraph "Bit Selection"
        BitsPrimOp["BitsPrimOp<br/>Extract bits [hi:lo]<br/>firrtl.bits"]
        HeadPrimOp["HeadPrimOp<br/>Extract high n bits<br/>firrtl.head"]
        TailPrimOp["TailPrimOp<br/>Drop high n bits<br/>firrtl.tail"]
    end
    
    subgraph "Bit Construction"
        CatPrimOp["CatPrimOp<br/>Concatenate values<br/>firrtl.cat<br/>Width: w1+w2+..."]
        PadPrimOp["PadPrimOp<br/>Extend to width<br/>firrtl.pad<br/>Zero/sign extend"]
    end
    
    subgraph "Type Conversions"
        AsUIntPrimOp["AsUIntPrimOp<br/>Convert to UInt<br/>firrtl.asUInt"]
        AsSIntPrimOp["AsSIntPrimOp<br/>Convert to SInt<br/>firrtl.asSInt"]
        AsClockPrimOp["AsClockPrimOp<br/>Convert to Clock<br/>firrtl.asClock"]
        AsAsyncResetPrimOp["AsAsyncResetPrimOp<br/>Convert to AsyncReset<br/>firrtl.asAsyncReset"]
    end
```

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td]()
- [test/Dialect/FIRRTL/parse-basic.fir:265-298]()
- [test/Dialect/FIRRTL/canonicalization.mlir]()

### Comparison Operations

Comparison operations return `UInt<1>` and implement standard comparison semantics:

```mermaid
graph TB
    CompOps["Comparison Operations<br/>Result: UInt&lt;1&gt;"]
    
    CompOps --> EqPrimOp["EqPrimOp (==)<br/>firrtl.eq"]
    CompOps --> NeqPrimOp["NeqPrimOp (!=)<br/>firrtl.neq"]
    CompOps --> LtPrimOp["LtPrimOp (&lt;)<br/>firrtl.lt"]
    CompOps --> LeqPrimOp["LeqPrimOp (&lt;=)<br/>firrtl.leq"]
    CompOps --> GtPrimOp["GtPrimOp (&gt;)<br/>firrtl.gt"]
    CompOps --> GeqPrimOp["GeqPrimOp (&gt;=)<br/>firrtl.geq"]
    
    subgraph "Canonicalization"
        NotOfCompare["not(cmp) → opposite_cmp<br/>not(eq) → neq<br/>not(lt) → geq<br/>etc."]
    end
    
    EqPrimOp --> NotOfCompare
```

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:321-373]()
- [test/Dialect/FIRRTL/canonicalization.mlir:321-373]()

### Multiplexer Operation

`MuxPrimOp` selects between two values based on a selector:

```
%result = firrtl.mux(%sel, %high, %low) : (UInt<1>, T, T) -> T
```

- When `sel` is 1, returns `high`
- When `sel` is 0, returns `low`
- Result type is determined by widening operand types to a common width

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td]()
- [test/Dialect/FIRRTL/parse-basic.fir:280-281]()

---

## Statement Operations

Statement operations control execution flow and perform side effects like assignments and I/O.

### Connection Operations

```mermaid
graph TB
    subgraph "Connection Types"
        ConnectOp["ConnectOp (firrtl.connect)<br/>Partial connect with<br/>flow-based semantics"]
        StrictConnectOp["StrictConnectOp (firrtl.matchingconnect)<br/>Strict connect requiring<br/>matching types"]
    end
    
    subgraph "Connection Semantics"
        FlowCheck["Flow Compatibility<br/>Source → Sink<br/>Sink → Source (for flips)"]
        TypeCheck["Type Compatibility<br/>StrictConnect: exact match<br/>Connect: width extension OK"]
    end
    
    ConnectOp --> FlowCheck
    StrictConnectOp --> FlowCheck
    StrictConnectOp --> TypeCheck
    
    subgraph "Last Connect Semantics"
        LCS["Last Connect Semantics (LCS)<br/>Later connects override earlier<br/>Applies per leaf element"]
    end
    
    ConnectOp --> LCS
```

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp]()
- [test/Dialect/FIRRTL/parse-basic.fir:96-130]()

### Conditional Operations

`WhenOp` implements conditional execution with optional `else` regions:

```mlir
firrtl.when %condition : !firrtl.uint<1> {
  // Then region
} else {
  // Else region (optional)
}
```

When operations can be nested and support `else when` chaining. The operation uses `RecursiveMemoryEffects` to indicate that memory effects depend on the body regions.

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLStatements.td]()
- [test/Dialect/FIRRTL/parse-basic.fir:207-251]()

### Verification and I/O Operations

| Operation | Purpose | Arguments |
|-----------|---------|-----------|
| `PrintFOp` | Printf-style output | `clock`, `cond`, `formatString`, `operands` |
| `StopOp` | Stop simulation | `clock`, `cond`, `exitCode` |
| `AssertOp` | Assertion check | `clock`, `predicate`, `enable`, `message` |
| `AssumeOp` | Assumption | `clock`, `predicate`, `enable`, `message` |
| `CoverOp` | Coverage point | `clock`, `predicate`, `enable`, `message` |

All verification operations include an optional `name` attribute for identification.

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLStatements.td]()
- [test/Dialect/FIRRTL/parse-basic.fir:253-263]()
- [test/firtool/print.fir]()

---

## Type Inference System

FIRRTL operations implement automatic type inference through the `InferTypeOpInterface`, eliminating the need for explicit type annotations in most cases.

### Type Inference Architecture

**Title: Type Inference Call Chain from MLIR Interface to FIRRTL Implementation**

```mermaid
graph TB
    subgraph "MLIR Standard Interface"
        InferTypeOpInterface["InferTypeOpInterface<br/>from mlir/IR/InferTypeOpInterface.h"]
        InferTypeOpInterface --> inferReturnTypes["static LogicalResult inferReturnTypes(<br/>  MLIRContext *context,<br/>  std::optional&lt;Location&gt; loc,<br/>  ValueRange operands,<br/>  DictionaryAttr attrs,<br/>  RegionRange regions,<br/>  SmallVectorImpl&lt;Type&gt; &results)"]
    end
    
    subgraph "FIRRTL Base Class"
        FIRRTLExprOp["FIRRTLExprOp<br/>file: FIRRTLExpressions.td:32-87<br/>Base for expression ops"]
        
        FIRRTLExprOp --> inferReturnType["static FIRRTLType inferReturnType(<br/>  ValueRange operands,<br/>  DictionaryAttr attrs,<br/>  OpaqueProperties properties,<br/>  RegionRange regions,<br/>  std::optional&lt;Location&gt; loc)"]
        
        inferReturnTypes --> inferReturnType
        
        FIRRTLExprOp --> isCompatibleReturnTypes["static bool isCompatibleReturnTypes(<br/>  TypeRange l, TypeRange r)<br/>Uses areAnonymousTypesEquivalent()"]
    end
    
    subgraph "Width Calculation Example"
        inferReturnType --> GetOperandType["type_cast&lt;IntType&gt;(operand.getType())"]
        GetOperandType --> GetWidth["intType.getWidthOrSentinel()<br/>Returns: int32_t (-1 if unknown)"]
        GetWidth --> ApplyRule["Apply operation-specific rule<br/>E.g., AddPrimOp: max(w1,w2)+1"]
        ApplyRule --> ConstructType["UIntType::get(context, resultWidth)<br/>or SIntType::get(context, resultWidth)"]
    end
    
    subgraph "Concrete Examples"
        AddOp["AddPrimOp::inferReturnType()<br/>file: lib/Dialect/FIRRTL/FIRRTLOps.cpp<br/>Rule: max(w1,w2)+1"]
        MulOp["MulPrimOp::inferReturnType()<br/>file: lib/Dialect/FIRRTL/FIRRTLOps.cpp<br/>Rule: w1+w2"]
        BitsOp["BitsPrimOp::inferReturnType()<br/>file: lib/Dialect/FIRRTL/FIRRTLOps.cpp<br/>Rule: hi-lo+1 (from attrs)"]
        
        AddOp -.implements.-> inferReturnType
        MulOp -.implements.-> inferReturnType
        BitsOp -.implements.-> inferReturnType
    end
```

**Sources:**
- Base class definition: [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td:32-87]()
- Interface implementation: [lib/Dialect/FIRRTL/FIRRTLOps.cpp]()
- Width calculation helpers: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:124-128]()

### Width Inference Rules

Different operation categories follow specific width calculation rules:

| Operation Category | Width Rule | Example |
|-------------------|------------|---------|
| Addition/Subtraction | `max(w1, w2) + 1` | `UInt<4> + UInt<6>` → `UInt<7>` |
| Multiplication | `w1 + w2` | `UInt<4> * UInt<6>` → `UInt<10>` |
| Division | `w1` (dividend width) | `UInt<8> / UInt<4>` → `UInt<8>` |
| Remainder | `min(w1, w2)` | `UInt<8> % UInt<4>` → `UInt<4>` |
| Bitwise AND/OR/XOR | `max(w1, w2)` | `UInt<4> & UInt<6>` → `UInt<6>` |
| Shift left (static) | `w + amount` | `shl(UInt<4>, 3)` → `UInt<7>` |
| Shift right (static) | `max(w - amount, 0)` | `shr(UInt<4>, 2)` → `UInt<2>` |
| Dynamic shift left | `w + 2^n - 1` | `dshl(UInt<4>, UInt<2>)` → `UInt<7>` |
| Comparison | Always `UInt<1>` | `eq(_, _)` → `UInt<1>` |
| Bits extraction | `hi - lo + 1` | `bits(x, 5, 2)` → `UInt<4>` |
| Concatenation | `w1 + w2 + ...` | `cat(UInt<4>, UInt<2>)` → `UInt<6>` |

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp]()
- [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:124-128]()

### Type Constraints and Validation

Type inference must respect several constraints enforced during parsing and verification:

```mermaid
graph TB
    subgraph "Constraints Enforced"
        GroundTypeCheck["Ground Type Check<br/>Many ops require ground types<br/>No bundles/vectors"]
        
        IntTypeCheck["Integer Type Check<br/>Arithmetic ops require<br/>UInt or SInt"]
        
        WidthCheck["Width Constraints<br/>Some ops require known widths<br/>or compatible width relationships"]
        
        SignednessCheck["Signedness Rules<br/>Operations may require<br/>signed or unsigned operands"]
    end
    
    subgraph "Verification Points"
        ParseTime["Parse Time<br/>FIRParser validation"]
        OpVerify["Op Verification<br/>verify() methods"]
        TypeInferPass["Type Inference Pass<br/>InferWidths/InferResets"]
    end
    
    GroundTypeCheck --> ParseTime
    IntTypeCheck --> ParseTime
    WidthCheck --> OpVerify
    SignednessCheck --> OpVerify
    
    ParseTime --> TypeInferPass
    OpVerify --> TypeInferPass
```

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp]()
- [test/Dialect/FIRRTL/parse-errors.fir]()
- [test/Dialect/FIRRTL/errors.mlir]()

---

## Constant Folding and Canonicalization

FIRRTL implements extensive constant folding and canonicalization to simplify operations at compile time.

### Folding Infrastructure

**Title: Constant Folding and Canonicalization Code Paths**

```mermaid
graph TB
    subgraph "MLIR Folder Interface"
        FoldMethod["OpFoldResult fold(FoldAdaptor adaptor)<br/>Defined in each op class<br/>file: lib/Dialect/FIRRTL/FIRRTLFolds.cpp"]
        CanonicalizeMethod["void getCanonicalizationPatterns(<br/>  RewritePatternSet &results,<br/>  MLIRContext *context)<br/>file: lib/Dialect/FIRRTL/FIRRTLFolds.cpp"]
    end
    
    subgraph "Helper Functions"
        ConstFold["Attribute constFoldFIRRTLBinaryOp(<br/>  Operation *op,<br/>  ArrayRef&lt;Attribute&gt; operands,<br/>  BinOpKind opKind,<br/>  function_ref&lt;APInt(APSInt, APSInt)&gt; calculate)<br/>file: FIRRTLFolds.cpp:221-282"]
        
        ConstFold --> ExtendConstants["std::optional&lt;APSInt&gt; getExtendedConstant(<br/>  Value operand,<br/>  Attribute constant,<br/>  int32_t destWidth)<br/>file: FIRRTLFolds.cpp:159-178"]
        
        ExtendConstants --> GetConstant["std::optional&lt;APSInt&gt; getConstant(<br/>  Attribute operand)<br/>file: FIRRTLFolds.cpp:181-189"]
        
        ExtendConstants --> Calculate["APInt result = calculate(lhs, rhs)<br/>Returns: getIntAttr(type, result)"]
    end
    
    subgraph "Pattern Sources"
        DRRPatterns["Declarative Rewrite Rules<br/>file: FIRRTLCanonicalization.td<br/>Uses MLIR DRR framework<br/>E.g., moveConstAdd, AddOfZero"]
        
        CppPatterns["C++ Pattern Classes<br/>file: FIRRTLFolds.cpp<br/>E.g., patterns::moveConstAdd<br/>Registered via results.insert&lt;Pattern&gt;()"]
    end
    
    FoldMethod --> ConstFold
    CanonicalizeMethod --> DRRPatterns
    CanonicalizeMethod --> CppPatterns
    
    subgraph "Example Fold Implementations"
        AddFold["AddPrimOp::fold()<br/>file: FIRRTLFolds.cpp:409-413<br/>Calls constFoldFIRRTLBinaryOp<br/>with lambda: [](a,b) { return a + b; }"]
        DivFold["DivPrimOp::fold()<br/>file: FIRRTLFolds.cpp:449-490<br/>Special case: div(x,x) → 1<br/>Special case: div(0,x) → 0"]
        AndFold["AndPrimOp::fold()<br/>file: FIRRTLFolds.cpp:542-558<br/>Check: x & 0 → 0<br/>Check: x & -1 → x"]
    end
```

**Sources:**
- Binary op folding: [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:221-282]()
- Constant extraction: [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:159-189]()
- Specific op folds: [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:409-656]()
- DRR patterns: [include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td:23-300]()

### Key Folding Patterns

**Arithmetic Identity Patterns:**
- `add(x, 0)` → `x`
- `sub(x, 0)` → `x`
- `mul(x, 1)` → `x`
- `mul(x, 0)` → `0`
- `div(x, 1)` → `x` (for UInt only)
- `div(x, x)` → `1`
- `rem(x, x)` → `0`

**Bitwise Identity Patterns:**
- `and(x, 0)` → `0`
- `and(x, -1)` → `x`
- `and(x, x)` → `x`
- `or(x, 0)` → `x`
- `or(x, -1)` → `-1`
- `or(x, x)` → `x`
- `xor(x, 0)` → `x`
- `xor(x, x)` → `0`

**Comparison Simplifications:**
- `not(eq(a, b))` → `neq(a, b)`
- `not(lt(a, b))` → `geq(a, b)`
- Constant comparison evaluation

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:409-656]()
- [test/Dialect/FIRRTL/canonicalization.mlir]()

### Canonicalization with Name Propagation

The canonicalization system preserves or propagates operation names when rewriting:

```mermaid
graph LR
    subgraph "Name Handling"
        OldOp["Old Operation<br/>name attribute"]
        
        NewOp["New Operation<br/>Updated name"]
        
        OldOp --> CheckName["isOkToPropagateName()<br/>Check if pure or wire-like"]
        CheckName --> MoveHint["moveNameHint()<br/>Copy name to new op"]
        MoveHint --> NewOp
        
        CheckName --> Drop["Drop name<br/>For stateful ops"]
    end
    
    subgraph "Droppable Names"
        DroppableCheck["hasDroppableName()<br/>FNamableOp interface<br/>nameKind == DroppableName"]
        
        DroppableCheck --> CanDrop["Name can be dropped<br/>during optimization"]
    end
```

Name propagation ensures that meaningful names from the source are preserved through optimizations while allowing intermediate or compiler-generated names to be dropped.

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:44-69]()
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:119-142]()

### Constant Value Handling

The folding system handles several special cases for constant values:

```mermaid
graph TB
    subgraph "Constant Representation"
        ConstantOp["ConstantOp<br/>Integer constants<br/>APSIntAttr value"]
        
        SpecialConstantOp["SpecialConstantOp<br/>Clock/Reset constants<br/>BoolAttr value"]
        
        AggregateConstantOp["AggregateConstantOp<br/>Bundle/Vector constants<br/>ArrayAttr fields"]
    end
    
    subgraph "Special Values"
        InvalidValue["InvalidValue<br/>Treated as zero<br/>in constant folding"]
        
        ZeroWidth["Zero-Width Values<br/>Always fold to zero<br/>Independent of value"]
    end
    
    subgraph "Constant Extraction"
        getConstant["getConstant(Attribute)<br/>Extract APSInt value"]
        
        getExtendedConstant["getExtendedConstant()<br/>Extend to target width<br/>Handle zero-width"]
    end
    
    ConstantOp --> getConstant
    SpecialConstantOp --> getConstant
    InvalidValue --> getExtendedConstant
    ZeroWidth --> getExtendedConstant
    
    getConstant --> getExtendedConstant
```

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:152-189]()
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp:369-403]()

---

## Aggregate Type Operations

Operations for accessing and manipulating bundle and vector types enable hierarchical data structures.

### Subfield and Subindex Operations

**Title: Aggregate Access Operations and Flow Computation**

```mermaid
graph TB
    subgraph "Bundle Access"
        SubfieldOp["SubfieldOp<br/>mnemonic: firrtl.subfield<br/>file: FIRRTLExpressions.td<br/>getFieldIndex(): unsigned"]
        
        SubfieldOp --> GetElement["bundleType.getElement(fieldIndex)<br/>Returns: BundleElement<br/>Contains: name, type, isFlip"]
        
        GetElement --> ReturnType["result type = element.type<br/>Check flip for flow"]
    end
    
    subgraph "Vector Access"
        SubindexOp["SubindexOp<br/>mnemonic: firrtl.subindex<br/>file: FIRRTLExpressions.td<br/>getIndex(): unsigned"]
        
        SubaccessOp["SubaccessOp<br/>mnemonic: firrtl.subaccess<br/>file: FIRRTLExpressions.td<br/>index: Value (runtime)"]
        
        SubindexOp --> BoundsCheck["Verify: index &lt; getNumElements()<br/>file: FIRRTLOps.cpp verify()"]
        SubaccessOp --> DynamicAccess["Runtime bounds not checked<br/>Returns: elementType"]
    end
    
    subgraph "Flow Computation"
        foldFlow["Flow foldFlow(Value val, Flow flow)<br/>file: FIRRTLOps.cpp:214-287<br/>Recursively compute flow"]
        
        foldFlow --> TypeSwitch["TypeSwitch&lt;Operation *, Flow&gt;(op)"]
        
        TypeSwitch --> SubfieldCase["Case SubfieldOp:<br/>bool isFlipped = op.isFieldFlipped()<br/>return foldFlow(input,<br/>  isFlipped ? swapFlow(flow) : flow)"]
        
        TypeSwitch --> SubindexCase["Case SubindexOp:<br/>return foldFlow(input, flow)<br/>No flip for vectors"]
        
        TypeSwitch --> BaseCase["Wire/Reg: Flow::Duplex<br/>Port: check Direction<br/>Instance: check Direction"]
    end
    
    SubfieldOp --> foldFlow
    SubindexOp --> foldFlow
    SubaccessOp --> foldFlow
```

**Sources:**
- Operation definitions: [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td]()
- Flow computation: [lib/Dialect/FIRRTL/FIRRTLOps.cpp:214-287]()
- Flow utilities: [lib/Dialect/FIRRTL/FIRRTLOps.cpp:184-212]()
- Test cases: [test/Dialect/FIRRTL/parse-basic.fir:122-131]()

### Bundle and Vector Creation

```mermaid
graph LR
    subgraph "Aggregate Construction"
        BundleCreateOp["BundleCreateOp<br/>fields: variadic operands<br/>result: BundleType"]
        
        VectorCreateOp["VectorCreateOp<br/>elements: variadic operands<br/>result: VectorType"]
    end
    
    subgraph "Type Requirements"
        TypeMatch["Element types must match<br/>aggregate element types<br/>Order significant"]
    end
    
    subgraph "Lowering"
        LowerTypes["LowerTypes Pass<br/>Expand aggregates to scalars<br/>Replace with individual values"]
    end
    
    BundleCreateOp --> TypeMatch
    VectorCreateOp --> TypeMatch
    
    BundleCreateOp --> LowerTypes
    VectorCreateOp --> LowerTypes
```

**Sources:**
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td:157-192]()
- [lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp]()

### Type Lowering for Aggregates

The `LowerTypes` pass flattens aggregate types into scalar components:

| Pass Phase | Action |
|------------|--------|
| Port Expansion | Module ports with bundle/vector types split into multiple scalar ports |
| Wire Flattening | Aggregate wires become multiple scalar wires with suffix naming |
| Subfield Elimination | `subfield` ops removed, replaced with direct scalar wire references |
| Connect Expansion | Aggregate connects become per-leaf scalar connects |

**Sources:**
- [lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp:59-196]()
- [test/Dialect/FIRRTL/lower-types.mlir]()

---

## Reference Type Operations

Reference types (`RefType`) provide non-local, probe-based access to values across module boundaries.

### Reference Type System

```mermaid
graph TB
    subgraph "RefType Properties"
        RefType["RefType<br/>Base: FIRRTLBaseType<br/>Forceable: bool<br/>Layer: optional SymbolRefAttr"]
        
        RefType --> ProbeRef["Probe (read-only)<br/>forceable = false"]
        RefType --> RWProbeRef["RWProbe (forceable)<br/>forceable = true"]
        RefType --> ColoredProbe["Colored Probe<br/>layer != null<br/>Layer requirements"]
    end
    
    subgraph "Reference Operations"
        RefSendOp["RefSendOp<br/>Create reference to value<br/>Flow: Source"]
        
        RefResolveOp["RefResolveOp<br/>Dereference probe<br/>Read value"]
        
        RefCastOp["RefCastOp<br/>Cast reference type<br/>Layer compatibility"]
        
        RefSubOp["RefSubOp<br/>Sub-element of reference<br/>Like subfield for probes"]
    end
    
    subgraph "Forceable Operations"
        RefForceOp["RefForceOp<br/>Force value through RWProbe"]
        
        RefForceInitialOp["RefForceInitialOp<br/>Force initial value"]
        
        RefReleaseOp["RefReleaseOp<br/>Release force"]
    end
    
    RWProbeRef --> RefForceOp
    RWProbeRef --> RefReleaseOp
```

**Sources:**
- [lib/Dialect/FIRRTL/Import/FIRParser.cpp:1046-1107]()
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp:362-461]()

### Layer Compatibility Checking

Reference types with layer colors must satisfy layer compatibility requirements:

```mermaid
graph TB
    subgraph "Layer Compatibility Rules"
        SrcLayer["Source Layer<br/>Layer of the reference"]
        DstLayer["Destination Layer<br/>Layer at use site"]
        
        SrcLayer --> Check["isLayerCompatibleWith()"]
        DstLayer --> Check
        
        Check --> Rule1["Rule 1: No color → any color<br/>Uncolored probe compatible with all"]
        Check --> Rule2["Rule 2: Colored → uncolored<br/>Not compatible"]
        Check --> Rule3["Rule 3: Prefix check<br/>Src must be prefix of Dst<br/>A compatible with A.B.C"]
    end
    
    subgraph "Layer Requirements"
        AmbientLayers["getAmbientLayersAt(op)<br/>Layers active at location"]
        
        EffectiveLayers["getLayersFor(value)<br/>Union of ambient + type color"]
        
        Verification["checkLayerCompatibility()<br/>Verify src ⊆ dst"]
    end
```

**Sources:**
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp:396-461]()

---

## Summary

This document has covered:

1. **Type System**: The FIRRTL type hierarchy including base types (UInt, SInt, Clock, Reset, Analog), aggregate types (Bundle, Vector), reference types (RefType), and property types for compile-time values.

2. **Operation Categories**: Structural operations (Circuit, Module, Instance), declaration operations (Wire, Reg, Node, Mem), expression operations (arithmetic, logical, bitwise, comparison, type conversion), and statement operations (Connect, When, verification).

3. **Type Inference**: The `InferTypeOpInterface` implementation with operation-specific width calculation rules for automatic result type computation.

4. **Constant Folding**: The fold and canonicalization infrastructure including identity pattern recognition, constant propagation, and name preservation during rewrites.

5. **Aggregate Operations**: Subfield, subindex, and aggregate creation operations with flow analysis and type lowering to scalar representations.

6. **Reference Types**: Non-local probe-based access with layer compatibility checking for ensuring correct hierarchical requirements.

Key implementation files include:
- Type definitions: [include/circt/Dialect/FIRRTL/FIRRTLTypes.td]()
- Operation definitions: [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td](), [FIRRTLDeclarations.td](), [FIRRTLStatements.td](), [FIRRTLStructure.td]()
- Implementations: [lib/Dialect/FIRRTL/FIRRTLOps.cpp](), [FIRRTLFolds.cpp]()
- Parser: [lib/Dialect/FIRRTL/Import/FIRParser.cpp]()

**Sources:**
- All sections of this document
- [lib/Dialect/FIRRTL/Import/FIRParser.cpp]()
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp]()
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp]()
- [include/circt/Dialect/FIRRTL/]() (all .td files)

---

# Page: Type Inference System

# Type Inference (Widths and Resets)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Dialect/FIRRTL/Transforms/InferResets.cpp](lib/Dialect/FIRRTL/Transforms/InferResets.cpp)
- [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp](lib/Dialect/FIRRTL/Transforms/InferWidths.cpp)
- [test/Dialect/FIRRTL/infer-resets-errors.mlir](test/Dialect/FIRRTL/infer-resets-errors.mlir)
- [test/Dialect/FIRRTL/infer-resets.mlir](test/Dialect/FIRRTL/infer-resets.mlir)
- [test/Dialect/FIRRTL/infer-widths-errors.mlir](test/Dialect/FIRRTL/infer-widths-errors.mlir)
- [test/Dialect/FIRRTL/infer-widths.mlir](test/Dialect/FIRRTL/infer-widths.mlir)

</details>



## Purpose and Scope

This page documents the type inference system in the FIRRTL dialect, which automatically determines concrete types for signals that are declared with abstract or uninferred types. The system consists of two major components: **width inference** for determining bit widths of integer types (`uint` and `sint`), and **reset inference** for determining concrete reset types (`asyncreset` vs `uint<1>`) from abstract `reset` types. These passes execute during Stage 2 of the firtool compilation pipeline before types are lowered to HW dialect.

For information about the overall FIRRTL dialect and its type system, see [FIRRTL Operations and Types](#2.2). For details on the compilation pipeline stages, see [Compilation Pipeline Stages](#6.2).

## Overview

The FIRRTL type inference system consists of two cooperating passes that resolve abstract types:

1. **InferWidths Pass** - Resolves uninferred integer widths (`!firrtl.uint`, `!firrtl.sint`) to concrete widths
2. **InferResets Pass** - Resolves abstract `!firrtl.reset` types to either `!firrtl.asyncreset` or `!firrtl.uint<1>`

The `InferWidths` pass uses a constraint-based approach with the `ConstraintSolver` class, representing width relationships as expressions (`VarExpr`, `AddExpr`, `MaxExpr`) and detecting unsatisfiable constraints via `LinIneq` canonicalization. The `InferResets` pass traces reset networks using `llvm::EquivalenceClasses<ResetSignal>` and infers types by analyzing connection patterns. Both passes preserve the `InstanceGraph` analysis and execute in Stage 2 of the firtool pipeline before type lowering.

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:1-50](), [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:1-50](), [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:448-543]()

## Width Inference System

**InferWidths Pass Architecture**

```mermaid
graph TB
    subgraph "Input IR Operations"
        WireOp["firrtl.wire<br/>!firrtl.uint"]
        RegOp["firrtl.reg<br/>!firrtl.sint"]
        ConstOp["firrtl.constant<br/>!firrtl.uint&lt;42&gt;"]
        ArithOps["firrtl.add<br/>firrtl.mul<br/>firrtl.dshl"]
    end
    
    subgraph "Constraint Expression Types"
        VarExpr["VarExpr<br/>Free variable<br/>fields: constraint,<br/>upperBound"]
        KnownExpr["KnownExpr<br/>int32_t value"]
        AddExpr["AddExpr<br/>lhs + rhs"]
        MaxExpr["MaxExpr<br/>max(lhs, rhs)"]
        PowExpr["PowExpr<br/>2^arg"]
    end
    
    subgraph "ConstraintSolver Class"
        Allocators["Allocator&lt;VarExpr&gt;<br/>InternedAllocator&lt;KnownExpr&gt;<br/>InternedAllocator&lt;BinaryExpr&gt;"]
        Methods["addGeqConstraint()<br/>addLeqConstraint()<br/>solve()"]
        CheckCycles["checkCycles()<br/>Returns LinIneq"]
        SolveExpr["solveExpr()<br/>Computes int32_t"]
    end
    
    subgraph "LinIneq Struct"
        Fields["recScale: int32_t<br/>recBias: int32_t<br/>nonrecBias: int32_t<br/>failed: bool"]
        SatCheck["sat() method<br/>checks satisfiability"]
    end
    
    WireOp --> VarExpr
    RegOp --> VarExpr
    ConstOp --> KnownExpr
    ArithOps --> AddExpr
    ArithOps --> MaxExpr
    
    VarExpr --> Methods
    KnownExpr --> Methods
    AddExpr --> Methods
    
    Methods --> CheckCycles
    CheckCycles --> Fields
    Fields --> SatCheck
    SatCheck --> SolveExpr
    SolveExpr --> UpdateIR["Update operation<br/>result types"]
```
</old_str>
<new_str>
**InferWidths Pass Architecture**

```mermaid
graph TB
    subgraph "Input_IR_Operations"
        WireOp["firrtl.wire<br/>!firrtl.uint"]
        RegOp["firrtl.reg<br/>!firrtl.sint"]
        ConstOp["firrtl.constant<br/>!firrtl.uint&lt;42&gt;"]
        ArithOps["firrtl.add<br/>firrtl.mul<br/>firrtl.dshl"]
    end
    
    subgraph "Constraint_Expression_Types"
        VarExpr["VarExpr<br/>Free variable<br/>fields: constraint,<br/>upperBound"]
        KnownExpr["KnownExpr<br/>int32_t value"]
        AddExpr["AddExpr<br/>lhs + rhs"]
        MaxExpr["MaxExpr<br/>max(lhs, rhs)"]
        PowExpr["PowExpr<br/>2^arg"]
    end
    
    subgraph "ConstraintSolver_Class"
        Allocators["Allocator&lt;VarExpr&gt;<br/>InternedAllocator&lt;KnownExpr&gt;<br/>InternedAllocator&lt;BinaryExpr&gt;"]
        Methods["addGeqConstraint()<br/>addLeqConstraint()<br/>solve()"]
        CheckCycles["checkCycles()<br/>Returns LinIneq"]
        SolveExpr["solveExpr()<br/>Computes int32_t"]
    end
    
    subgraph "LinIneq_Struct"
        Fields["recScale: int32_t<br/>recBias: int32_t<br/>nonrecBias: int32_t<br/>failed: bool"]
        SatCheck["sat() method<br/>checks satisfiability"]
    end
    
    WireOp --> VarExpr
    RegOp --> VarExpr
    ConstOp --> KnownExpr
    ArithOps --> AddExpr
    ArithOps --> MaxExpr
    
    VarExpr --> Methods
    KnownExpr --> Methods
    AddExpr --> Methods
    
    Methods --> CheckCycles
    CheckCycles --> Fields
    Fields --> SatCheck
    SatCheck --> SolveExpr
    SolveExpr --> UpdateIR["Update operation<br/>result types"]
```

The `InferWidthsPass` (registered as `firrtl-infer-widths`) operates in several phases:

1. **Constraint Generation**: The pass walks the IR and calls `ConstraintSolver::var()` for each uninferred width, creating `VarExpr` instances. Operations generate constraints via `addGeqConstraint()` and `addLeqConstraint()`.
2. **Cycle Detection**: The `solve()` method calls `checkCycles()` for each variable, which returns a `LinIneq` representation and checks `sat()` to detect unsatisfiable constraints like `x >= 2*x`.
3. **Solution**: The `solveExpr()` function uses a worklist-based DFS to compute solutions, memoizing results in `Expr::solution` fields.
4. **Type Update**: Solutions are applied to IR by updating `FModuleOp` port types and operation result types.

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:624-726](), [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:1054-1166]()

### Constraint Expression System

The width inference constraint system uses a typed expression hierarchy defined in [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:88-323](). Each expression type inherits from the `Expr` base class and uses CRTP (Curiously Recurring Template Pattern) via `ExprBase` and `UnaryExprBase`/`BinaryExprBase`:

**Expression Type Hierarchy**

```mermaid
graph TB
    Expr["Expr<br/>enum Kind<br/>getSolution()<br/>setSolution()<br/>hash_value()"]
    
    VarExpr["VarExpr : ExprBase<br/>constraint: Expr*<br/>upperBound: Expr*<br/>upperBoundSolution"]
    
    DerivedExpr["DerivedExpr : ExprBase<br/>assigned: Expr*<br/>for InvalidValueOp"]
    
    KnownExpr["KnownExpr : ExprBase<br/>int32_t value<br/>in constructor"]
    
    IdExpr["IdExpr : ExprBase<br/>arg: Expr* const<br/>tracks location"]
    
    UnaryExprBase["UnaryExprBase<br/>arg: Expr* const"]
    PowExpr["PowExpr<br/>2^arg"]
    
    BinaryExprBase["BinaryExprBase<br/>args[2]: Expr* const<br/>lhs(), rhs()"]
    AddExpr["AddExpr<br/>lhs + rhs"]
    MaxExpr["MaxExpr<br/>max(lhs, rhs)"]
    MinExpr["MinExpr<br/>min(lhs, rhs)"]
    
    Expr --> VarExpr
    Expr --> DerivedExpr
    Expr --> KnownExpr
    Expr --> IdExpr
    Expr --> UnaryExprBase
    Expr --> BinaryExprBase
    
    UnaryExprBase --> PowExpr
    BinaryExprBase --> AddExpr
    BinaryExprBase --> MaxExpr
    BinaryExprBase --> MinExpr
```

**Key Expression Types:**

| Class | Purpose | Fields | Code Location |
|-------|---------|--------|---------------|
| `VarExpr` | Free variable for unknown width | `constraint`: lower bound<br>`upperBound`: upper bound | [158-172]() |
| `DerivedExpr` | Width derived from connects (for `InvalidValueOp`) | `assigned`: equivalent expression | [178-187]() |
| `KnownExpr` | Constant width value | Stores solution in base class | [218-228]() |
| `IdExpr` | Identity wrapper to track constraint location | `arg`: wrapped expression | [203-215]() |
| `PowExpr` | Power of two (2^arg) for shift ops | Inherits from `UnaryExprBase` | [257-260]() |
| `AddExpr` | Sum of widths (lhs + rhs) | Inherits from `BinaryExprBase` | [295-300]() |
| `MaxExpr` | Maximum of two widths | Inherits from `BinaryExprBase` | [303-308]() |
| `MinExpr` | Minimum of two widths | Inherits from `BinaryExprBase` | [311-316]() |

Expressions are allocated using `InternedAllocator<T>` (for `KnownExpr`, `IdExpr`, `UnaryExpr`, `BinaryExpr`) which deduplicates structurally equivalent expressions via `DenseSet` with custom hash and equality. `VarExpr` and `DerivedExpr` use non-interned `Allocator<T>` since each represents a unique IR value.

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:88-323](), [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:329-398]()

### Constraint Solver Architecture

The `ConstraintSolver` class (defined at [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:624-724]()) manages constraint generation, cycle detection, and solution computation:

**ConstraintSolver Class Structure**

```mermaid
graph TB
    subgraph "Memory_Management"
        BumpAlloc["llvm::BumpPtrAllocator<br/>allocator"]
        VarsAlloc["Allocator&lt;VarExpr&gt; vars"]
        DerivsAlloc["Allocator&lt;DerivedExpr&gt; derivs"]
        KnownsAlloc["InternedAllocator&lt;KnownExpr&gt; knowns"]
        IdsAlloc["InternedAllocator&lt;IdExpr&gt; ids"]
        UnsAlloc["InternedAllocator&lt;UnaryExpr&gt; uns"]
        BinsAlloc["InternedAllocator&lt;BinaryExpr&gt; bins"]
    end
    
    subgraph "Data_Structures"
        VarExprs["vector&lt;VarExpr*&gt; varExprs"]
        DerivedExprs["vector&lt;DerivedExpr*&gt; derivedExprs"]
        Info["ContextInfo info<br/>DenseMap&lt;Expr*, FieldRef&gt;"]
        Locs["DenseMap&lt;Expr*, Location&gt; locs"]
        CurrentInfo["FieldRef currentInfo"]
        CurrentLoc["optional&lt;Location&gt; currentLoc"]
    end
    
    subgraph "Public_Methods"
        Var["var() → VarExpr*"]
        Derived["derived() → DerivedExpr*"]
        Known["known(int32_t) → KnownExpr*"]
        AddGeq["addGeqConstraint(VarExpr*, Expr*)"]
        AddLeq["addLeqConstraint(VarExpr*, Expr*)"]
        Solve["solve() → LogicalResult"]
        SetContext["setCurrentContextInfo(FieldRef)"]
    end
    
    subgraph "Private_Methods"
        CheckCycles["checkCycles(var, expr, seenVars)<br/>→ LinIneq"]
        EmitError["emitUninferredWidthError(VarExpr*)"]
    end
    
    BumpAlloc --> VarsAlloc
    BumpAlloc --> DerivsAlloc
    BumpAlloc --> KnownsAlloc
    
    VarsAlloc --> VarExprs
    DerivsAlloc --> DerivedExprs
    
    Var --> VarExprs
    Derived --> DerivedExprs
    Known --> KnownsAlloc
    
    AddGeq --> Info
    SetContext --> CurrentInfo
    CurrentInfo --> Info
    
    Solve --> CheckCycles
    CheckCycles --> EmitError
```

**Allocator Organization:**

The solver uses a shared `llvm::BumpPtrAllocator` to manage memory for all expression types:
- **Non-interned**: `Allocator<VarExpr>` and `Allocator<DerivedExpr>` allocate unique instances
- **Interned**: `InternedAllocator<T>` for `KnownExpr`, `IdExpr`, `UnaryExpr`, `BinaryExpr` deduplicates via `DenseSet<T*, InternedSlotInfo<T>>`

**Constraint Management Methods:**

| Method | Signature | Behavior |
|--------|-----------|----------|
| `addGeqConstraint` | `(VarExpr *lhs, Expr *rhs) → Expr*` | Sets `lhs->constraint = max(existing, rhs)`, wraps first constraint in `IdExpr` for location tracking |
| `addLeqConstraint` | `(VarExpr *lhs, Expr *rhs) → Expr*` | Sets `lhs->upperBound = min(existing, rhs)`, used for analog `attach` operations |

**Context Tracking for Diagnostics:**

- `ContextInfo info`: Maps each `Expr*` to a `SmallSetVector<FieldRef>` indicating which IR values/fields contributed to the expression
- `locs`: Maps each `Expr*` to a `SmallSetVector<Location>` for source location tracking
- During constraint generation, `setCurrentContextInfo(fieldRef)` and `setCurrentLocation(loc)` are called before creating expressions, automatically populating the maps

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:624-724](), [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:679-702]()

### Linear Inequality Canonicalization

The solver uses `LinIneq` to detect unsatisfiable constraints by canonicalizing them into the form: `x >= max(a*x + b, c) + (failed ? ∞ : 0)`

```mermaid
graph TB
    Constraint["Variable constraint<br/>x >= expr"]
    CheckCycles["checkCycles(var, expr)"]
    
    subgraph "LinIneq Canonicalization"
        RecTerm["Recursive term:<br/>a*x + b"]
        NonRecTerm["Non-recursive term:<br/>c"]
        Failed["Failed flag:<br/>unsatisfiable"]
    end
    
    subgraph "Operations"
        MaxOp["max(L, R)<br/>→ max(a_L, a_R)*x<br/>+ max(b_L, b_R),<br/>max(c_L, c_R)"]
        AddOp["L + R<br/>→ Complex 4-term<br/>expansion"]
        PowOp["2^arg<br/>→ Check a=0,<br/>c < 31"]
    end
    
    Constraint --> CheckCycles
    CheckCycles --> RecTerm
    CheckCycles --> NonRecTerm
    CheckCycles --> Failed
    
    RecTerm --> MaxOp
    RecTerm --> AddOp
    NonRecTerm --> PowOp
```

**LinIneq Structure:**

| Field | Meaning | Example |
|-------|---------|---------|
| `recScale` (a) | Coefficient of recursive term | In `x >= 2*x + 3`, a = 2 |
| `recBias` (b) | Bias of recursive term | In `x >= 2*x + 3`, b = 3 |
| `nonrecBias` (c) | Non-recursive constant | In `x >= max(x-1, 5)`, c = 5 |
| `failed` | Unsatisfiable flag | Set when constraint cannot be satisfied |

**Satisfiability Check (`LinIneq::sat()`):**

A constraint `x >= max(a*x + b, c)` is satisfiable if and only if:
- `failed == false`, AND
- `a <= 1`, AND
- If `a == 1`, then `b <= 0`

This detects problematic patterns like `x >= x + 1` (unsatisfiable) or `x >= 2*x` (unsatisfiable).

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:405-622](), [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:745-840]()

### Constraint Solving Algorithm

```mermaid
graph TB
    Start["solve() entry point"]
    
    subgraph "Phase 1: Cycle Detection"
        CheckVars["For each VarExpr"]
        RunCheck["checkCycles(var)"]
        LinCheck["LinIneq.sat()"]
        ReportErr["Emit error if<br/>unsatisfiable"]
    end
    
    subgraph "Phase 2: Solution"
        SolveVars["For each VarExpr"]
        CallSolve["solveExpr(constraint)"]
        DFS["DFS traversal<br/>with worklist"]
        Memoize["Memoize solutions<br/>in Expr.solution"]
        SetSol["VarExpr.setSolution()"]
    end
    
    subgraph "Phase 3: Bounds Check"
        CheckBounds["For each VarExpr"]
        SolveUpper["solveExpr(upperBound)"]
        CompareBounds["Compare lower <= upper"]
        BoundsErr["Emit error if<br/>bounds conflict"]
    end
    
    Start --> CheckVars
    CheckVars --> RunCheck
    RunCheck --> LinCheck
    LinCheck --> ReportErr
    
    ReportErr --> SolveVars
    SolveVars --> CallSolve
    CallSolve --> DFS
    DFS --> Memoize
    Memoize --> SetSol
    
    SetSol --> CheckBounds
    CheckBounds --> SolveUpper
    SolveUpper --> CompareBounds
    CompareBounds --> BoundsErr
```

**Phase 1: Cycle Detection**
- For each `VarExpr`, call `checkCycles(var, var->constraint, seenVars)`
- Recursively walk expression tree, substituting other variables
- Build `LinIneq` representation and check satisfiability
- Report errors with full diagnostic context if unsatisfiable

**Phase 2: Solution Computation**
- For each `VarExpr`, call `solveExpr(var->constraint, seenVars, worklist)`
- Use worklist-based DFS to evaluate expressions bottom-up
- Break recursion by returning `nullopt` for variables seen in current path
- Memoize results in `Expr::solution` for non-recursive subexpressions
- Set `VarExpr::solution` with computed width (constrained >= 0)

**Phase 3: Bounds Verification**
- For each `VarExpr` with `upperBound`, solve upper bound expression
- Verify `solution <= upperBoundSolution`
- Report error if bounds conflict (e.g., from `attach` operations on analogs)

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:1054-1166](), [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:872-1006]()

### Width Constraint Generation

The pass generates constraints by visiting operations and imposing width relationships based on FIRRTL semantics:

**Constraint Generation Patterns:**

| Operation | Constraint Pattern | Example |
|-----------|-------------------|---------|
| `firrtl.add` | `result >= max(lhs, rhs) + 1` | `add(ui<4>, ui<6>)` → `ui<7>` |
| `firrtl.mul` | `result >= lhs + rhs` | `mul(ui<4>, ui<6>)` → `ui<10>` |
| `firrtl.dshl` | `result >= lhs + 2^rhs - 1` | `dshl(ui<4>, ui<3>)` → `ui<11>` |
| `firrtl.bits` | `result = high - low + 1` | `bits x, 7 to 3` → `ui<5>` |
| `firrtl.shl` | `result >= input + amount` | `shl(ui<4>, 3)` → `ui<7>` |
| `firrtl.mux` | `result >= max(high, low)` | `mux(sel, ui<4>, ui<6>)` → `ui<6>` |
| `firrtl.connect` | `dest >= src` | Connect imposes constraint |

**Special Cases:**

- **Ports and wires**: Create `VarExpr` for each uninferred width
- **Constants**: Create `KnownExpr` with constant width
- **InvalidValue**: Create `DerivedExpr` that inherits width from connects
- **Aggregates**: Recursively generate constraints for subfields/subindices
- **Module boundaries**: Propagate constraints through instance ports

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:1224-1818]()

### IR Type Update

After solving, the pass updates types throughout the IR:

```mermaid
graph LR
    Solution["VarExpr.solution<br/>Computed widths"]
    
    subgraph "Type Update"
        Ports["Module ports"]
        Wires["Wires/Nodes/Regs"]
        Ops["Operation results"]
        Instances["Instance ports"]
    end
    
    subgraph "Type Construction"
        BaseType["Get base FIRRTLType"]
        SetWidth["Set width in type"]
        ReplaceType["replaceAllUsesWith"]
    end
    
    Solution --> Ports
    Solution --> Wires
    Solution --> Ops
    Solution --> Instances
    
    Ports --> BaseType
    Wires --> BaseType
    Ops --> BaseType
    Instances --> BaseType
    
    BaseType --> SetWidth
    SetWidth --> ReplaceType
```

The type update phase walks the IR and replaces abstract width types with concrete ones:

1. **Module Ports**: Update `FModuleOp` port types using `setPortTypes()`
2. **Operations**: For each operation with uninferred result types, compute concrete type and update via `setType()`
3. **Special Handling**:
   - `ConnectOp`: May need to insert `bits`, `pad`, `shl`, or `shr` operations to match widths
   - Aggregate types: Recursively update nested field widths
   - Module instances: Update instance result types to match callee ports

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:1820-2068]()

## Reset Inference System

### Architecture Overview

The `InferResetsPass` (registered as `firrtl-infer-resets`) consists of two independent stages: reset type inference and full reset implementation.

**InferResets Pass Architecture**

```mermaid
graph TB
    subgraph "Stage_1_Reset_Type_Inference"
        TraceResets["traceResets(CircuitOp)<br/>Build reset networks"]
        ResetClasses["llvm::EquivalenceClasses<br/>&lt;ResetSignal&gt; resetClasses"]
        ResetDrives["DenseMap&lt;ResetSignal,<br/>ResetDrives&gt; resetDrives"]
        InferAndUpdate["inferAndUpdateResets()"]
        InferReset["inferReset(ResetNetwork)<br/>→ FailureOr&lt;ResetKind&gt;"]
        UpdateReset["updateReset(network, kind)"]
    end
    
    subgraph "Stage_2_Full_Reset_Implementation"
        CollectAnnos["collectAnnos(CircuitOp)<br/>Find FullResetAnnotation"]
        AnnotatedResets["DenseMap&lt;Operation*,<br/>Value&gt; annotatedResets"]
        BuildDomains["buildDomains(CircuitOp)"]
        Domains["MapVector&lt;FModuleOp,<br/>ResetDomain&gt; domains"]
        DetermineImpl["determineImpl()"]
        ImplementFull["implementFullReset()"]
    end
    
    subgraph "Data_Structures"
        ResetSignalStruct["ResetSignal<br/>FieldRef field<br/>FIRRTLBaseType type"]
        ResetDriveStruct["ResetDrive<br/>dst: ResetSignal<br/>src: ResetSignal<br/>loc: Location"]
        ResetDomainStruct["ResetDomain<br/>isTop: bool<br/>rootReset: Value<br/>localReset: Value"]
    end
    
    TraceResets --> ResetClasses
    TraceResets --> ResetDrives
    ResetClasses --> InferAndUpdate
    ResetDrives --> InferAndUpdate
    InferAndUpdate --> InferReset
    InferReset --> UpdateReset
    
    CollectAnnos --> AnnotatedResets
    AnnotatedResets --> BuildDomains
    BuildDomains --> Domains
    Domains --> DetermineImpl
    DetermineImpl --> ImplementFull
    
    ResetClasses -.uses.-> ResetSignalStruct
    ResetDrives -.contains.-> ResetDriveStruct
    Domains -.contains.-> ResetDomainStruct
```

The `InferResetsPass` implements two independent but sequential stages:

**Stage 1: Reset Type Inference** - Resolves abstract `!firrtl.reset` types to concrete types:
- `traceResets()` walks the circuit and builds equivalence classes of connected reset signals
- `inferReset()` analyzes each network and determines if it's async or sync based on drives
- `updateReset()` updates all `FIRRTLType` instances in the network with the inferred concrete type

**Stage 2: Full Reset Implementation** - Implements `FullResetAnnotation` on modules:
- `collectAnnos()` finds modules with reset annotations and validates them
- `buildDomains()` recursively propagates reset domains through the instance hierarchy
- `determineImpl()` decides how to wire reset signals (add port, reuse port, use local wire)
- `implementFullReset()` modifies `RegOp` to `RegResetOp` and handles sync-to-async conversion

The pass preserves the `InstanceGraph` analysis and runs after `InferWidths` in the firtool pipeline.

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:448-585](), [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:545-585]()

### Reset Network Tracing

The `traceResets()` method builds a global graph of connected reset signals using LLVM's `EquivalenceClasses` data structure:

**Reset Network Tracing Flow**

```mermaid
graph TB
    subgraph "Reset_Signal_Structure"
        ResetSignal["ResetSignal struct<br/>FieldRef field<br/>FIRRTLBaseType type<br/>operator&lt;, operator=="]
    end
    
    subgraph "Tracing_Process"
        TraceCircuit["traceResets(CircuitOp)<br/>Walk all modules"]
        TraceInst["traceResets(InstanceOp)<br/>Connect instance ports"]
        TraceValue["traceResets(Value)<br/>Extract reset signals"]
        TraceConnect["traceResets(dst, src, loc)<br/>Merge networks"]
        TraceTypes["traceResets(Type, Value, ...)<br/>Handle aggregates"]
    end
    
    subgraph "Data_Updates"
        UnionSets["resetClasses.unionSets(dst, src)<br/>Merge equivalence classes"]
        RecordDrive["resetDrives[leader].push_back(<br/>ResetDrive{dst, src, loc})"]
        GetNetwork["getResetNetwork(signal)<br/>→ iterator range"]
    end
    
    subgraph "Reset_Drive_Record"
        ResetDrive["ResetDrive struct<br/>dst: ResetSignal<br/>src: ResetSignal<br/>loc: Location"]
    end
    
    TraceCircuit --> TraceInst
    TraceCircuit --> TraceValue
    TraceInst --> TraceConnect
    TraceValue --> TraceConnect
    TraceConnect --> TraceTypes
    TraceTypes --> UnionSets
    UnionSets --> RecordDrive
    RecordDrive -.creates.-> ResetDrive
    
    ResetSignal -.used_by.-> UnionSets
    GetNetwork -.queries.-> UnionSets
```

**Key Data Structures:**

| Structure | Type | Definition | Purpose |
|-----------|------|------------|---------|
| `ResetSignal` | `struct` | [269-279]() | Combines `FieldRef` and `FIRRTLBaseType` to identify a specific reset signal |
| `ResetDrive` | `struct` | [285-292]() | Records a single connection: `{dst, src, loc}` |
| `ResetDrives` | `SmallVector<ResetDrive, 1>` | [295]() | List of all connections for a network |
| `resetClasses` | `llvm::EquivalenceClasses<ResetSignal>` | [522]() | Groups connected resets into equivalence classes |
| `resetDrives` | `DenseMap<ResetSignal, ResetDrives>` | [525]() | Maps network leader to its connection list |

**Tracing Algorithm:**

The `traceResets(CircuitOp)` method at [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:769-852]() walks the circuit:

1. For each module, walk operations looking for reset signals
2. Extract resets from:
   - Module ports (via `BlockArgument`)
   - Wire/node declarations
   - Operation results
   - Instance ports
3. For `ConnectOp`/`MatchingConnectOp`, call `traceResets(dst, src, loc)`
4. The `traceResets` overloads recursively handle:
   - Aggregate types by field ID (bundles, vectors)
   - Type conversions (unwrap const, handle reset casts)
   - Module boundaries through instances

The `traceResets(Value dst, Value src, Location loc)` at [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:854-877]() creates `ResetSignal` objects and calls `resetClasses.unionSets()` to merge networks and `resetDrives[leader].push_back()` to record the connection.

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:264-299](), [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:752-1019]()

### Reset Type Inference Algorithm

```mermaid
graph TB
    Start["For each reset network"]
    
    subgraph "Drive Analysis"
        GetDrives["Get ResetDrives for<br/>network"]
        CountAsync["Count async drives<br/>asyncreset sources"]
        CountSync["Count sync drives<br/>uint&lt;1&gt; sources"]
        CountInvalid["Count invalid drives<br/>InvalidValueOp"]
    end
    
    subgraph "Type Decision"
        CheckAll["All drives are<br/>invalid?"]
        DefaultBool["Infer uint&lt;1&gt;<br/>default"]
        CheckMajority["async > sync?"]
        InferAsync["Infer asyncreset"]
        InferSync["Infer uint&lt;1&gt;"]
    end
    
    subgraph "Conflict Detection"
        CheckConflict["Both async and sync<br/>drives?"]
        EmitError["Emit error with<br/>drive locations"]
    end
    
    Start --> GetDrives
    GetDrives --> CountAsync
    GetDrives --> CountSync
    GetDrives --> CountInvalid
    
    CountAsync --> CheckAll
    CheckAll -->|Yes| DefaultBool
    CheckAll -->|No| CheckMajority
    
    CheckMajority -->|Yes| InferAsync
    CheckMajority -->|No| InferSync
    
    CheckMajority --> CheckConflict
    CheckConflict -->|Conflict| EmitError
```

**Type Inference Logic (`inferReset()`):**

1. Get all `ResetDrive` records for the network
2. Classify each drive by examining the source signal's type:
   - `!firrtl.asyncreset` → async drive
   - `!firrtl.uint<1>` → sync drive
   - `InvalidValueOp` → invalid drive (ignored for inference)
3. Apply inference rules:
   - If **only invalid drives**: default to `uint<1>` (sync)
   - If **no conflicting drives**: infer based on majority type
   - If **conflicting drives** (both async and sync): emit error with detailed diagnostics
4. Return `ResetKind::Async` or `ResetKind::Sync`

**Error Reporting:**

When conflicts are detected, the pass emits a comprehensive error showing:
- Primary diagnostic on the "root" signal (heuristically determined)
- Notes showing each conflicting drive location
- "Majority" information (which type has more connections)

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:1021-1127]()

### Full Reset Implementation

The second stage of reset inference implements the `FullResetAnnotation` system, which automatically adds reset logic to registers:

```mermaid
graph TB
    subgraph "Annotation Processing"
        FindAnnos["Scan modules for<br/>FullResetAnnotation<br/>ExcludeFromFullReset"]
        StoreReset["annotatedResets map<br/>module → reset signal"]
    end
    
    subgraph "Domain Building"
        TopModule["Start at top module"]
        TraverseInst["Traverse instances"]
        PropagateReset["Propagate reset signal<br/>through hierarchy"]
        BuildDomains["domains map<br/>module → ResetDomain"]
    end
    
    subgraph "Implementation"
        DetImpl["Determine how to<br/>implement reset"]
        ReusePort["Reuse existing port?"]
        AddPort["Add new port"]
        InsertMux["Insert mux for<br/>sync→async conversion"]
        RegToRegReset["Replace reg with<br/>regreset"]
    end
    
    FindAnnos --> StoreReset
    StoreReset --> TopModule
    TopModule --> TraverseInst
    TraverseInst --> PropagateReset
    PropagateReset --> BuildDomains
    
    BuildDomains --> DetImpl
    DetImpl --> ReusePort
    DetImpl --> AddPort
    ReusePort --> InsertMux
    AddPort --> InsertMux
    InsertMux --> RegToRegReset
```

**Reset Domain Structure:**

```cpp
struct ResetDomain {
  bool isTop;              // Is this the domain root?
  Value rootReset;         // The reset signal for this domain
  StringAttr resetName;    // Name of reset signal
  Type resetType;          // Type (!firrtl.asyncreset or !firrtl.uint<1>)
  Value localReset;        // Local implementation (port/wire)
  optional<unsigned> existingPort;  // Reuse existing port?
}
```

**Annotation Processing (`collectAnnos()`):**

1. Scan each module for annotations:
   - `circt.FullResetAnnotation` on port/wire → sets `annotatedResets[module] = value`
   - `circt.ExcludeFromFullResetAnnotation` on module → sets `annotatedResets[module] = nullptr`
2. Validate annotations:
   - Only one reset annotation per module
   - `resetType` attribute must be "async" or "sync"
   - Signal type must match `resetType` attribute

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:1212-1328]()

### Reset Domain Propagation

```mermaid
graph TB
    Root["Module with<br/>FullResetAnnotation"]
    
    subgraph "Domain Inference"
        GetDomain["Get annotated reset<br/>or inherit from parent"]
        VisitInst["Visit instance ops"]
        RecurseChild["Recursively process<br/>child module"]
        RecordDomain["domains[module]<br/>.push(domain, path)"]
    end
    
    subgraph "Conflict Detection"
        CheckMulti["Module in multiple<br/>domains?"]
        EmitConflict["Emit error with<br/>instance paths"]
    end
    
    Root --> GetDomain
    GetDomain --> VisitInst
    VisitInst --> RecurseChild
    RecurseChild --> RecordDomain
    
    RecordDomain --> CheckMulti
    CheckMulti -->|Yes| EmitConflict
```

**Domain Building Algorithm (`buildDomains()`):**

1. Start with modules that have `FullResetAnnotation` (domain roots)
2. For each root module:
   - Create `ResetDomain` with `isTop = true`, `rootReset` from annotation
   - Call `buildDomains(module, path, resetValue, instGraph)`
3. `buildDomains()` recursively:
   - For each `InstanceOp` in current module:
     - Get child module
     - Check if child has own annotation (becomes new domain)
     - Otherwise inherit parent's reset domain
     - Record in `domains[childModule].push({domain, instancePath})`
     - Recurse into child
4. After traversal, check each module:
   - If `domains[module].size() > 1`: emit error (conflicting domains)
   - Include full instance paths in error message

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:1380-1481]()

### Reset Implementation Strategies

The pass determines how to implement reset for each module based on its domain:

**Implementation Cases:**

| Case | Condition | Action |
|------|-----------|--------|
| **Skip** | Module has `ExcludeFromFullResetAnnotation` | No changes |
| **Use Local** | `domain.isTop == true` and reset is port/wire of this module | Use `domain.rootReset` directly |
| **Add Port** | `domain.isTop == false`, no matching port | Add new reset port to module, wire to instances |
| **Reuse Port** | `domain.isTop == false`, matching port exists | Use existing port, update type if needed |

**Port Reuse Logic (`determineImpl()`):**

```cpp
// Try to find existing port with matching name
for (unsigned i = 0; i < module.getNumPorts(); ++i) {
  if (module.getPortNameAttr(i) == domain.resetName) {
    // Check if type matches
    if (module.getPortType(i) == domain.resetType) {
      domain.existingPort = i;  // Reuse this port
    } else {
      // Type mismatch → must add new port
    }
    break;
  }
}
```

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:1483-1526]()

### Register Reset Insertion

```mermaid
graph TB
    FindReg["Find RegOp or<br/>RegResetOp"]
    
    subgraph "RegOp (no reset)"
        CreateZero["createZeroValue()<br/>Construct reset value"]
        CreateRegReset["Replace with<br/>RegResetOp"]
    end
    
    subgraph "RegResetOp (has reset)"
        CheckType["Check existing<br/>reset type"]
        KeepAsync["Existing async →<br/>keep unchanged"]
        KeepSync["Full reset is sync →<br/>keep unchanged"]
        ConvertSync["Existing sync +<br/>full reset async"]
        MoveSyncToMux["Move sync reset<br/>to mux on connects"]
        ReplaceReg["Replace with new<br/>RegResetOp"]
    end
    
    FindReg -->|RegOp| CreateZero
    CreateZero --> CreateRegReset
    
    FindReg -->|RegResetOp| CheckType
    CheckType -->|async| KeepAsync
    CheckType -->|sync, full=sync| KeepSync
    CheckType -->|sync, full=async| ConvertSync
    ConvertSync --> MoveSyncToMux
    MoveSyncToMux --> ReplaceReg
```

**Reset Value Construction:**

For `RegOp` without reset, the pass constructs a "zero" value of the register's type:

- `UIntType`, `SIntType`: `ConstantOp` with value 0
- `ClockType`: `AsClockPrimOp(0)`
- `AsyncResetType`: `AsAsyncResetPrimOp(0)`
- `BundleType`: Create wire, connect zero to each field recursively
- `FVectorType`: Create wire, connect zero to each element
- `FEnumType`: Create first variant with zero value, or bitcast from zero

**Sync-to-Async Conversion (`insertResetMux()`):**

When a register has a sync reset but the full reset is async:

1. Keep the sync reset value expression
2. For each `ConnectOp` targeting the register:
   - Insert `MuxPrimOp(syncReset, syncResetValue, connectValue)`
   - Replace connect's source with the mux result
3. Update the `RegResetOp` to use async reset with zero value
4. This moves the sync reset into data path rather than control

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:120-257](), [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:1575-1694]()

## Integration with Compilation Pipeline

Both width and reset inference execute during Stage 2 of the firtool pipeline:

```mermaid
graph LR
    subgraph "Stage 1: Preprocessing"
        LowerAggs["LowerOpenAggs"]
        LowerAnnos["LowerFIRRTLAnnotations"]
    end
    
    subgraph "Stage 2: CHIRRTL → Low FIRRTL"
        LowerSigs["LowerSignatures"]
        InferWidths["InferWidths"]
        InferResets["InferResets"]
        LowerTypes["LowerFIRRTLTypes"]
        ExpandWhens["ExpandWhens"]
    end
    
    subgraph "Stage 3: Low FIRRTL → HW"
        GrandCentral["GrandCentral"]
        LowerToHW["LowerFIRRTLToHW"]
    end
    
    LowerAggs --> LowerAnnos
    LowerAnnos --> LowerSigs
    LowerSigs --> InferWidths
    InferWidths --> InferResets
    InferResets --> LowerTypes
    LowerTypes --> ExpandWhens
    ExpandWhens --> GrandCentral
    GrandCentral --> LowerToHW
```

**Execution Order:**

1. `InferWidths` runs first to resolve all `!firrtl.uint` → `!firrtl.uint<N>`
2. `InferResets` runs after widths are known to resolve `!firrtl.reset` → concrete type
3. Both must complete before `LowerFIRRTLTypes` which assumes all types are concrete

**Pass Dependencies:**

- `InferWidths` requires: No aggregate lowering yet (operates on bundles/vectors)
- `InferResets` requires: Width inference complete (needs to know reset signal widths)
- Both preserve: `InstanceGraph` analysis for efficient traversal

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:1-50](), [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:545-585]()

## Diagnostic and Error Handling

Both passes provide detailed error messages when inference fails:

**Width Inference Errors:**

| Error Type | Condition | Example Message |
|------------|-----------|-----------------|
| Unconstrained | No constraints on variable | "uninferred width: port 'x' is unconstrained" |
| Recursive | Constraint `x >= x + k` where k > 0 | "is constrained to be wider than itself" |
| Conflicting Bounds | `x >= a` and `x <= b` where `a > b` | "cannot satisfy all width requirements" |
| External Module | Uninferred width in `extmodule` | "extern module has ports of uninferred width" |

**Reset Inference Errors:**

| Error Type | Condition | Example Message |
|------------|-----------|-----------------|
| Conflicting Types | Network has both async and sync drives | "simultaneously connected to async and sync resets" |
| Never Driven | Reset network has no concrete type source | "reset network never driven with concrete type" |
| Domain Conflict | Module instantiated in multiple domains | "instantiated in different reset domains" |
| Annotation Mismatch | Wrong target or type for annotation | "'FullResetAnnotation' cannot target module" |

**Diagnostic Context:**

Both passes track provenance information to provide helpful diagnostics:

- `ContextInfo` maps expressions/signals to originating IR values
- `locs` maps to source locations for "constrained here" notes
- Instance paths shown for domain conflicts
- Full chain of constraints shown for unsatisfiable widths

**Sources:** [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:47-62](), [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:587-614](), [test/Dialect/FIRRTL/infer-widths-errors.mlir](), [test/Dialect/FIRRTL/infer-resets-errors.mlir]()

---

# Page: Optimization and Transformation Passes

# FIRRTL Optimization and Analysis Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Dialect/FIRRTL/FIRRTLAnnotations.h](include/circt/Dialect/FIRRTL/FIRRTLAnnotations.h)
- [include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td](include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td)
- [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td](include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td)
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td](include/circt/Dialect/FIRRTL/FIRRTLExpressions.td)
- [include/circt/Dialect/FIRRTL/FIRRTLStatements.td](include/circt/Dialect/FIRRTL/FIRRTLStatements.td)
- [include/circt/Dialect/FIRRTL/FIRRTLStructure.td](include/circt/Dialect/FIRRTL/FIRRTLStructure.td)
- [include/circt/Dialect/FIRRTL/FIRRTLVisitors.h](include/circt/Dialect/FIRRTL/FIRRTLVisitors.h)
- [lib/Conversion/FIRRTLToHW/LowerToHW.cpp](lib/Conversion/FIRRTLToHW/LowerToHW.cpp)
- [lib/Dialect/FIRRTL/Export/FIREmitter.cpp](lib/Dialect/FIRRTL/Export/FIREmitter.cpp)
- [lib/Dialect/FIRRTL/FIRRTLAnnotations.cpp](lib/Dialect/FIRRTL/FIRRTLAnnotations.cpp)
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp](lib/Dialect/FIRRTL/FIRRTLFolds.cpp)
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp](lib/Dialect/FIRRTL/FIRRTLOps.cpp)
- [lib/Dialect/FIRRTL/Import/FIRLexer.cpp](lib/Dialect/FIRRTL/Import/FIRLexer.cpp)
- [lib/Dialect/FIRRTL/Import/FIRLexer.h](lib/Dialect/FIRRTL/Import/FIRLexer.h)
- [lib/Dialect/FIRRTL/Import/FIRParser.cpp](lib/Dialect/FIRRTL/Import/FIRParser.cpp)
- [lib/Dialect/FIRRTL/Import/FIRTokenKinds.def](lib/Dialect/FIRRTL/Import/FIRTokenKinds.def)
- [lib/Dialect/FIRRTL/Transforms/AssignOutputDirs.cpp](lib/Dialect/FIRRTL/Transforms/AssignOutputDirs.cpp)
- [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp](lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp)
- [lib/Dialect/FIRRTL/Transforms/Dedup.cpp](lib/Dialect/FIRRTL/Transforms/Dedup.cpp)
- [lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp](lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp)
- [lib/Dialect/FIRRTL/Transforms/ModuleInliner.cpp](lib/Dialect/FIRRTL/Transforms/ModuleInliner.cpp)
- [test/Conversion/FIRRTLToHW/lower-to-hw-errors.mlir](test/Conversion/FIRRTLToHW/lower-to-hw-errors.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw-module.mlir](test/Conversion/FIRRTLToHW/lower-to-hw-module.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw.mlir](test/Conversion/FIRRTLToHW/lower-to-hw.mlir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Companion.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Companion.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.anno.json](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.anno.json)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/PortDelete.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/PortDelete.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir.anno.json](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir.anno.json)
- [test/Dialect/FIRRTL/assign-output-dirs.mlir](test/Dialect/FIRRTL/assign-output-dirs.mlir)
- [test/Dialect/FIRRTL/blackbox-reader.mlir](test/Dialect/FIRRTL/blackbox-reader.mlir)
- [test/Dialect/FIRRTL/canonicalization.mlir](test/Dialect/FIRRTL/canonicalization.mlir)
- [test/Dialect/FIRRTL/dedup-errors.mlir](test/Dialect/FIRRTL/dedup-errors.mlir)
- [test/Dialect/FIRRTL/dedup-locations.mlir](test/Dialect/FIRRTL/dedup-locations.mlir)
- [test/Dialect/FIRRTL/dedup.mlir](test/Dialect/FIRRTL/dedup.mlir)
- [test/Dialect/FIRRTL/emit-basic.mlir](test/Dialect/FIRRTL/emit-basic.mlir)
- [test/Dialect/FIRRTL/errors.mlir](test/Dialect/FIRRTL/errors.mlir)
- [test/Dialect/FIRRTL/inliner.mlir](test/Dialect/FIRRTL/inliner.mlir)
- [test/Dialect/FIRRTL/lower-types-aggregate.mlir](test/Dialect/FIRRTL/lower-types-aggregate.mlir)
- [test/Dialect/FIRRTL/lower-types.mlir](test/Dialect/FIRRTL/lower-types.mlir)
- [test/Dialect/FIRRTL/parse-basic.fir](test/Dialect/FIRRTL/parse-basic.fir)
- [test/Dialect/FIRRTL/parse-errors.fir](test/Dialect/FIRRTL/parse-errors.fir)
- [test/Dialect/FIRRTL/round-trip.mlir](test/Dialect/FIRRTL/round-trip.mlir)
- [test/Dialect/FIRRTL/simplify-mems.mlir](test/Dialect/FIRRTL/simplify-mems.mlir)
- [test/firtool/blackbox-directories.fir](test/firtool/blackbox-directories.fir)
- [test/firtool/blackbox.mlir](test/firtool/blackbox.mlir)
- [test/firtool/dedup-modules-with-output-dirs.fir](test/firtool/dedup-modules-with-output-dirs.fir)
- [test/firtool/print.fir](test/firtool/print.fir)
- [test/firtool/verbatim-parameter.fir](test/firtool/verbatim-parameter.fir)

</details>



This page documents the key optimization and analysis passes in the FIRRTL dialect of CIRCT. These passes operate on circuits represented in the FIRRTL IR and are responsible for type inference, module optimization, and circuit transformation. The passes described here are crucial for transforming high-level FIRRTL into a form suitable for lowering to the HW dialect. For information about the FIRRTL to HW lowering process itself, see [FIRRTL to HW Lowering](#2.4).

## Width Inference

Width inference is a critical analysis pass in the FIRRTL compilation pipeline that resolves uninferred or abstract widths in the IR. FIRRTL allows specifying types without concrete bit widths in source code, but hardware ultimately requires precise bit widths for every signal.

The `InferWidths` pass traverses the IR, collects width constraints, and solves these constraints to determine concrete widths for all signals.

### Constraint System

The width inference algorithm uses a constraint-based approach that models the relationship between signal widths using a system of linear inequalities.

```mermaid
flowchart TD
    subgraph "Width Inference Process"
        direction TB
        Collection["Constraint Collection"] --> Solving["Constraint Solving"]
        Solving --> Update["IR Update"]
    end

    subgraph "Constraint Expressions"
        VarExpr["Variable Expression"]
        KnownExpr["Known Width Expression"]
        MaxExpr["Max Expression"]
        AddExpr["Addition Expression"]
        PowExpr["Power Expression"]
    end

    Collection --> VarExpr
    Collection --> KnownExpr
    Collection --> MaxExpr
    Collection --> AddExpr
    Collection --> PowExpr
```

Sources: [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:85-321]()

### Expression Hierarchy

Width inference uses a hierarchy of constraint expressions to model width relationships.

```mermaid
classDiagram
    class Expr {
        +Kind getKind()
        +print(os)
        +getSolution()
    }
    
    class VarExpr {
        +constraint: Expr*
        +upperBound: Expr*
    }
    
    class KnownExpr {
        +int32_t value
    }
    
    class BinaryExpr {
        +Expr* lhs()
        +Expr* rhs()
    }
    
    class MaxExpr {
    }
    
    class AddExpr {
    }
    
    class PowExpr {
        +Expr* arg
    }
    
    Expr <|-- VarExpr
    Expr <|-- KnownExpr
    Expr <|-- BinaryExpr
    Expr <|-- PowExpr
    
    BinaryExpr <|-- MaxExpr
    BinaryExpr <|-- AddExpr
```

Sources: [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:110-321]()

### Constraint Solver

The `ConstraintSolver` class manages the collection and resolution of width constraints. The solver works by:

1. Creating variable expressions for each signal with an uninferred width
2. Building constraints based on FIRRTL operations (e.g., addition, multiplication)
3. Checking for recursive constraints that would lead to infinite width
4. Solving the constraint system
5. Updating the IR with concrete width types

Key capabilities of the constraint solver include:

- Detection of impossible constraints (cyclic dependencies)
- Maximum/minimum width determination
- Handling of width dependent operations like concatenation and shifts

Sources: [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp:624-840]()

### Width Inference Rules

The width inference pass enforces type-specific rules for different FIRRTL operations:

| Operation Category | Width Rules |
|-------------------|-------------|
| Add/Sub | Result width = max(lhs, rhs) + 1 |
| Mul | Result width = lhs + rhs |
| Div | Result width = lhs |
| Comparison | Always results in UInt<1> |
| Concat | Result width = sum of operand widths |
| DynamicShift | Result width = lhs + 2^(rhs width) - 1 |
| StaticShift | Result width depends on amount |

Sources: [test/Dialect/FIRRTL/infer-widths.mlir:81-206]()

## Reset Inference

Reset inference is another critical analysis pass that determines the concrete types of abstract reset signals in the FIRRTL circuit.

### Purpose and Approach

FIRRTL allows `reset` types without specifying whether they are synchronous (`uint<1>`) or asynchronous (`asyncreset`). The `InferResets` pass:

1. Traces reset signals through the circuit to build reset networks
2. Analyzes how each reset is used
3. Infers whether each reset network should be synchronous or asynchronous
4. Updates the IR with concrete reset types
5. Optionally adds full reset capability to registers

```mermaid
flowchart TD
    subgraph "Reset Inference Process"
        direction TB
        TraceResets["Trace Reset Networks"] --> Infer["Infer Reset Types"]
        Infer --> UpdateIR["Update IR Types"]
        UpdateIR --> ImplementFullReset["Implement Full Reset"]
    end

    subgraph "Reset Networks"
        AbstractReset["Abstract Reset"]
        SyncReset["Synchronous Reset (uint<1>)"]
        AsyncReset["Asynchronous Reset (asyncreset)"]
        
        AbstractReset --> SyncReset
        AbstractReset --> AsyncReset
    end
```

Sources: [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:332-573]()

### Reset Networks and Driving Values

The pass builds "reset networks" by tracking connections between reset signals. It then analyzes what concrete types drive each network:

- If a reset network is only driven by asynchronous resets, it becomes an asynchronous reset
- If a reset network is only driven by synchronous resets, it becomes a synchronous reset
- If a reset network is driven by both types, an error is reported

Sources: [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:254-296]()

### Full Reset Implementation

The pass also supports adding "full reset" capability to a module. This allows specifying a default reset for all registers in a module through annotations:

1. `FullResetAnnotation` marks a port or wire as the full reset signal for a module
2. `ExcludeFromFullResetAnnotation` marks a module as not requiring full reset
3. Otherwise, modules inherit reset domains from parent modules

When implementing full resets, the pass:
- Determines the local reset signal to use
- Converts regular registers to reset-enabled registers
- Creates zero reset values for each register's type
- Handles both synchronous and asynchronous resets appropriately

Sources: [lib/Dialect/FIRRTL/Transforms/InferResets.cpp:417-477]()

## Module Deduplication

Module deduplication (`Dedup` pass) identifies and merges functionally equivalent modules in the circuit, reducing redundancy and circuit size.

### Structural Hashing

The deduplication process uses structural hashing to efficiently identify equivalent modules:

```mermaid
flowchart TD
    subgraph "Deduplication Process"
        direction TB
        HashModules["Hash Modules"] --> FindEquivalence["Find Equivalent Groups"]
        FindEquivalence --> MergeModules["Merge Modules"]
        MergeModules --> UpdateInstances["Update Instances"]
    end

    subgraph "Module Hash Computation"
        Ops["Module Operations"]
        Ports["Module Ports"]
        Types["Type Information"]
        Connections["Connection Structure"]
        Names["Name-Independent"]
        
        Ops --> ModuleHash["Module Hash"]
        Ports --> ModuleHash
        Types --> ModuleHash
        Connections --> ModuleHash
        Names --> ModuleHash
    end
```

Sources: [lib/Dialect/FIRRTL/Transforms/Dedup.cpp:138-379]()

### Equivalence Determination

The deduplication pass doesn't just rely on hashing but also performs deep structural comparison to ensure modules are truly equivalent:

- Port types and directions must match
- Internal operations must have the same structure
- Connections must have equivalent patterns
- Module semantics must be preserved

For modules marked with `MustDeduplicateAnnotation`, the pass enforces deduplication and reports detailed errors if deduplication fails.

Sources: [lib/Dialect/FIRRTL/Transforms/Dedup.cpp:387-691]()

### Non-Local Anchor (NLA) Handling

FIRRTL uses Non-Local Anchors (NLAs) to reference entities across module boundaries. When deduplicating modules, the pass must carefully update NLAs:

1. Identify all NLAs that reference the modules being deduplicated
2. Determine which NLAs to keep, update, or eliminate
3. Update NLA paths to point to the canonical module versions

Sources: [lib/Dialect/FIRRTL/NLATable.cpp:17-65]()

## Module Inlining

The module inliner (`Inliner` pass) inlines module instances to flatten the hierarchy in the FIRRTL circuit.

### Inlining Process

```mermaid
flowchart TD
    subgraph "Module Inlining Process"
        direction TB
        Annotation["Identify Inline/Flatten Annotations"] --> Traversal["Top-down Circuit Traversal"]
        Traversal --> Clone["Clone Module Bodies"]
        Clone --> Remap["Remap Values"]
        Remap --> FixSymbols["Fix Symbols and References"]
    end

    subgraph "Inlining Types"
        Basic["Basic Inlining"]
        Flatten["Module Flattening"]
        
        Basic --> TargetedModule["Targeted Module Only"]
        Flatten --> EntireHierarchy["Entire Sub-hierarchy"]
    end
```

Sources: [lib/Dialect/FIRRTL/Transforms/ModuleInliner.cpp:489-612]()

### Annotation-Driven Inlining

The inliner is controlled by two key annotations:

1. `InlineAnnotation`: Marks a module to be inlined into all of its instantiation sites
2. `FlattenAnnotation`: Marks a module to be flattened, meaning all its internal instances are recursively inlined

The inliner processes these annotations, building a work list of modules to process in a top-down fashion.

Sources: [test/Dialect/FIRRTL/inliner.mlir:33-83]()

### Name and Symbol Handling

One of the most challenging aspects of inlining is handling names and symbols to prevent conflicts:

- Instance ports must be mapped to wires in the parent module
- Internal names must be prefixed with the instance name
- Operations with inner symbols need updated names
- References to inlined operations must be updated

The inliner carefully manages the renaming process to maintain proper references throughout the circuit.

Sources: [lib/Dialect/FIRRTL/Transforms/ModuleInliner.cpp:402-464]()

### Non-Local Anchor Updates

Similar to deduplication, the inliner must carefully update NLAs when modules are inlined:

1. Track which modules are inlined or flattened
2. Update NLA paths that reference inlined modules
3. Handle special cases like NLA roots being inlined

The `MutableNLA` class provides utilities for modifying NLAs safely during the inlining process.

Sources: [lib/Dialect/FIRRTL/Transforms/ModuleInliner.cpp:59-394]()

## Integration in the FIRRTL Compilation Pipeline

These optimization and analysis passes are crucial components of the FIRRTL compilation pipeline. They typically run in this order:

1. Width Inference: Determines concrete bit widths for all signals
2. Reset Inference: Resolves abstract reset types to concrete types
3. Module Deduplication: Eliminates redundant modules
4. Module Inlining: Flattens the hierarchy as needed

These passes prepare the FIRRTL circuit for subsequent lowering steps, like conversion to the HW dialect.

```mermaid
flowchart LR
    subgraph "FIRRTL Optimization Pipeline"
        direction LR
        InferWidths["Infer Widths"] --> InferResets["Infer Resets"]
        InferResets --> Dedup["Module Deduplication"]
        Dedup --> Inliner["Module Inliner"]
        Inliner --> OtherPasses["Other FIRRTL Passes"]
        OtherPasses --> LowerToHW["Lower to HW Dialect"]
    end
```

Sources: [lib/Dialect/FIRRTL/Transforms/InferWidths.cpp](), [lib/Dialect/FIRRTL/Transforms/InferResets.cpp](), [lib/Dialect/FIRRTL/Transforms/Dedup.cpp](), [lib/Dialect/FIRRTL/Transforms/ModuleInliner.cpp]()

---

# Page: FIRRTL to HW Lowering

# FIRRTL to HW Lowering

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



## Purpose and Scope

This page documents the `LowerFIRRTLToHW` pass, which converts FIRRTL dialect operations into HW, Comb, and Seq dialect operations. This is the central transformation that bridges high-level FIRRTL hardware descriptions to lower-level structural representations suitable for Verilog emission.

For information about FIRRTL operations and types, see [FIRRTL Operations and Types](#2.2). For the subsequent preparation and emission of SystemVerilog, see [Verilog Generation Pipeline](#5). For FIRRTL type lowering (aggregate flattening) that precedes this pass, see [Type Inference System](#2.3).

## Overview

The `LowerFIRRTLToHW` pass is the primary conversion point from the FIRRTL dialect to the core hardware dialects (HW, Comb, Seq). It transforms:
- **FIRRTL modules** → HW modules
- **FIRRTL expressions** → Comb operations
- **FIRRTL registers** → Seq operations  
- **FIRRTL verification statements** → Verif operations
- **FIRRTL printf/stop** → SV operations

This pass operates on an entire FIRRTL circuit and produces a mixed HW/Comb/Seq/SV representation that can be emitted as SystemVerilog.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1-50]()

## Compilation Pipeline Position

```mermaid
graph LR
    A["FIRRTL Parser"] --> B["Annotation Processing"]
    B --> C["Type Inference<br/>(InferWidths, InferResets)"]
    C --> D["Type Lowering<br/>(LowerTypes)"]
    D --> E["Optimization<br/>(ConstProp, Dedup)"]
    E --> F["ExpandWhens"]
    F --> G["LowerFIRRTLToHW"]
    G --> H["HW/Comb/Seq IR"]
    H --> I["PrepareForEmission"]
    I --> J["ExportVerilog"]
```

The `LowerFIRRTLToHW` pass executes after aggregate types have been flattened (by `LowerTypes`) and control flow has been expanded (by `ExpandWhens`), producing a fully elaborated HW representation.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:686-880]()

## Core Components

### Pass Structure

```mermaid
graph TB
    subgraph "FIRRTLModuleLowering Pass"
        A["runOnOperation()"]
        B["CircuitLoweringState"]
        C["lowerModule()"]
        D["lowerExtModule()"]
        E["lowerMemModule()"]
        F["lowerModuleBody()"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    C --> F
    
    B -->|"maintains"| G["Module Mappings"]
    B -->|"maintains"| H["Instance Graph"]
    B -->|"maintains"| I["Type Aliases"]
    B -->|"tracks"| J["DUT/TestHarness"]
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:622-673]()

### CircuitLoweringState

The `CircuitLoweringState` class is a shared state object that coordinates lowering across all modules in a circuit. Key responsibilities:

| Field | Purpose |
|-------|---------|
| `oldToNewModuleMap` | Maps FIRRTL modules to lowered HW modules |
| `instanceGraph` | Cached hierarchy information for DUT detection |
| `dutModules` | Set of modules instantiated under DUT |
| `typeAliases` | Records FIRRTL type aliases → HW type decls |
| `nlaTable` | Non-local annotation tracking |
| `binds` | Collects `sv.bind` operations for later emission |
| `fragments` | Tracks which fragments each module uses |
| `usedPrintf`, `usedAssertVerboseCond`, etc. | Flags for header generation |

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:218-567]()

## Module Lowering

### Module Type Mapping

```mermaid
graph LR
    subgraph "FIRRTL Module Types"
        A["FModuleOp"]
        B["FExtModuleOp"]
        C["FMemModuleOp"]
    end
    
    subgraph "HW Module Types"
        D["hw::HWModuleOp"]
        E["hw::HWModuleExternOp<br/>or<br/>sv::SVVerbatimModuleOp"]
        F["hw::HWModuleExternOp"]
    end
    
    A -->|"lowerModule()"| D
    B -->|"lowerExtModule()"| E
    C -->|"lowerMemModule()"| F
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:719-780]()

### Port Lowering

The `lowerPorts()` function converts FIRRTL port information to HW port information:

```mermaid
graph TB
    A["FIRRTL PortInfo"] --> B["Extract Direction"]
    B --> C["Lower Type"]
    C --> D["Handle Annotations"]
    D --> E["Create hw::PortInfo"]
    
    F["Bundle with flips"] -->|"flattened by<br/>LowerTypes"| G["Individual scalar ports"]
    G --> C
```

**Key conversions:**
- FIRRTL `in/out` → HW `Input/Output`
- FIRRTL types → HW types via `lowerType()`
- Flip bundles are already flattened before this pass
- Zero-width ports are preserved but marked

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1164-1287]()

### Module Body Lowering Process

The `lowerModuleBody()` function processes each FIRRTL module's operations in reverse order:

```mermaid
graph TB
    A["Walk operations<br/>in reverse"] --> B["TypeSwitch on<br/>operation type"]
    B --> C["Expression Ops"]
    B --> D["Declaration Ops"]
    B --> E["Statement Ops"]
    B --> F["Verification Ops"]
    
    C --> G["Lower to Comb ops"]
    D --> H["Lower to HW wires/instances"]
    E --> I["Lower to SV constructs"]
    F --> J["Lower to Verif/SV ops"]
```

**Reverse order processing:** Users are visited before their definitions, allowing temporary operations (like `subfield`) to be bypassed when the producer is lowered.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:2828-3145]()

## Operation Lowering Details

### Expression Lowering

FIRRTL expression operations are converted to Comb dialect operations:

| FIRRTL Operation | Comb/HW Operation | Notes |
|------------------|-------------------|-------|
| `firrtl.add` | `comb.add` | May require zero-extension |
| `firrtl.sub` | `comb.sub` | May require sign-extension |
| `firrtl.mul` | `comb.mul` | Width extension required |
| `firrtl.div` | `comb.divs/divu` | Signed vs unsigned |
| `firrtl.and/or/xor` | `comb.and/or/xor` | Bitwise operations |
| `firrtl.mux` | `comb.mux` | Ternary select |
| `firrtl.cat` | `comb.concat` | Concatenation |
| `firrtl.bits` | `comb.extract` | Bit extraction |
| `firrtl.pad` | `comb.concat` with zeros | Width extension |

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1802-2300]()

### Register Lowering

FIRRTL registers are converted to Seq dialect operations:

```mermaid
graph LR
    A["firrtl.reg"] -->|"simple register"| B["seq.compreg"]
    C["firrtl.regreset"] -->|"register with reset"| D["seq.compreg<br/>with reset/resetValue"]
    
    E["clock input"] --> B
    E --> D
    F["reset signal"] --> D
    G["reset value"] --> D
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:2301-2400]()

### Memory Lowering

FIRRTL memories (`FMemModuleOp`) are lowered to external HW modules that represent memory implementations:

```mermaid
graph TB
    A["firrtl.mem"] --> B["hw.module.extern"]
    B --> C["Memory parameters<br/>in attributes"]
    
    D["Read/Write/ReadWrite ports"] --> E["Flattened bundle ports"]
    E --> B
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1572-1638]()

### Verification Statement Lowering

```mermaid
graph TB
    A["firrtl.assert"] --> B["verif.assert or<br/>sv.assert"]
    C["firrtl.assume"] --> D["verif.assume or<br/>sv.assume"]
    E["firrtl.cover"] --> F["verif.cover or<br/>sv.cover"]
    
    G["VerificationFlavor"] -->|"SVA"| B
    G -->|"SVA"| D
    G -->|"SVA"| F
    
    G -->|"LTL"| H["verif.assert<br/>(LTL-based)"]
```

The verification flavor is controlled by the `verificationFlavor` pass option, which determines whether to use SystemVerilog Assertions (SVA) or LTL-based verification constructs.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:3441-3640]()

### Printf and Stop Lowering

```mermaid
graph LR
    A["firrtl.printf"] --> B["sv.ifdef PRINTF_COND"]
    B --> C["sv.always @posedge clock"]
    C --> D["sv.if enable"]
    D --> E["sv.fwrite"]
    
    F["firrtl.stop"] --> G["sv.ifdef STOP_COND"]
    G --> H["sv.always @posedge clock"]
    H --> I["sv.if enable"]
    I --> J["sv.fatal or sv.finish"]
```

These operations generate preprocessor guards (`PRINTF_COND`, `STOP_COND`) to enable conditional compilation.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:3641-3900]()

## Type Conversion

### Type Lowering Function

The `lowerType()` function in `CircuitLoweringState` converts FIRRTL types to HW types:

```mermaid
graph TB
    A["FIRRTL Type"] --> B{"Type Category"}
    
    B -->|"Ground Types"| C["UInt/SInt → IntegerType"]
    B -->|"Clock/Reset"| D["Preserved as-is"]
    B -->|"Bundle"| E["hw::StructType"]
    B -->|"Vector"| F["hw::ArrayType"]
    B -->|"TypeAlias"| G["hw::TypeAliasType"]
    
    G --> H["RecordTypeAlias"]
    H --> I["hw::TypeScopeOp"]
    I --> J["hw::TypedeclOp"]
```

**Type Alias Handling:**
- FIRRTL `BaseTypeAliasType` → HW `TypeAliasType`
- Global `TypeScopeOp` created per circuit
- All type declarations placed in this scope
- Ensures deterministic ordering

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:345-354](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:493-553]()

### Zero-Width Handling

Zero-width types are a special case in FIRRTL:

```mermaid
graph LR
    A["UInt<0> or SInt<0>"] --> B{"Context"}
    B -->|"Operation result"| C["Replaced with<br/>constant 0"]
    B -->|"Wire/Register"| D["Create zero-width<br/>HW wire"]
    B -->|"Connect"| E["Connect deleted"]
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:62-66]()

## Special Handling

### Instance Lowering

```mermaid
graph TB
    A["firrtl.instance"] --> B["Lookup target module"]
    B --> C["Get lowered HW module"]
    C --> D["Create hw.instance"]
    
    E["lowerToBind annotation"] -->|"true"| F["Create sv.bind"]
    F --> G["Move to circuit level"]
    
    H["Result types"] --> I["Flip inputs/outputs<br/>for HW"]
```

Instances marked with `lowerToBind` are converted to SystemVerilog bind statements and moved outside the module body.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:4500-4700]()

### DUT and TestHarness Detection

The lowering state tracks the Design-Under-Test (DUT) and test harness:

```mermaid
graph TB
    A["Circuit Modules"] --> B{"Has MarkDUTAnnotation?"}
    B -->|"Yes"| C["Set as DUT"]
    B -->|"No"| D["Top module is DUT"]
    
    E["Instance Graph"] --> F["Compute dutModules set"]
    F --> G["Used for output<br/>directory selection"]
    
    H["TestHarness"] -->|"if DUT != top"| I["Set to top module"]
```

This information is used to determine output directories and hierarchy file generation.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:253-279]()

### File Header Generation

The pass generates preprocessor macros and utility functions at the circuit level:

| Header Fragment | Condition | Purpose |
|----------------|-----------|---------|
| `PRINTF_COND_FRAGMENT` | `usedPrintf` | Printf enable macro |
| `ASSERT_VERBOSE_COND_FRAGMENT` | `usedAssertVerboseCond` | Assertion verbosity |
| `STOP_COND_FRAGMENT` | `usedStopCond` | Stop condition macro |
| `CIRCT_LIB_LOGGING_FRAGMENT` | `usedFileDescriptorLib` | File descriptor utilities |

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:882-935]()

## Pass Options

The `LowerFIRRTLToHW` pass accepts configuration options:

| Option | Type | Purpose |
|--------|------|---------|
| `enableAnnotationWarning` | bool | Warn about unprocessed annotations |
| `verificationFlavor` | enum | Choose SVA vs LTL verification style |

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:676-684]()

## Parallel Execution

The pass lowers module bodies in parallel for performance:

```mermaid
graph TB
    A["Sequential Phase"] --> B["Lower module ports"]
    B --> C["Create HW module shells"]
    C --> D["Freeze type aliases"]
    
    D --> E["Parallel Phase"]
    E --> F["lowerModuleBody()<br/>for each module"]
    
    G["Thread-safe<br/>CircuitLoweringState"] --> F
```

The `CircuitLoweringState` uses mutexes to protect shared data structures during parallel body lowering.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:841-847]()

## Verification and Error Handling

After lowering, the `verifyOpLegality()` function ensures no FIRRTL operations or types remain:

```mermaid
graph TB
    A["Walk all operations"] --> B{"Check operation"}
    B -->|"FIRRTL dialect"| C["Emit error"]
    B -->|"Other dialect"| D["Check types"]
    
    D --> E{"Has FIRRTL types?"}
    E -->|"Yes"| F["Emit error"]
    E -->|"No"| G["Continue"]
```

This ensures the lowering is complete and no FIRRTL constructs leak through to later passes.

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:85-122]()

---

# Page: Annotation System

# Annotation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/FIRRTL/FIRRTLAnnotations.md](docs/Dialects/FIRRTL/FIRRTLAnnotations.md)
- [include/circt/Dialect/FIRRTL/AnnotationDetails.h](include/circt/Dialect/FIRRTL/AnnotationDetails.h)
- [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h](include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h)
- [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp](lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp)
- [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp](lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp)
- [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp)
- [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp](lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir)
- [test/Dialect/FIRRTL/SFCTests/data-taps.fir](test/Dialect/FIRRTL/SFCTests/data-taps.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup-errors.fir](test/Dialect/FIRRTL/SFCTests/dedup-errors.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup.fir](test/Dialect/FIRRTL/SFCTests/dedup.fir)
- [test/Dialect/FIRRTL/annotations-errors.fir](test/Dialect/FIRRTL/annotations-errors.fir)
- [test/Dialect/FIRRTL/annotations-errors.mlir](test/Dialect/FIRRTL/annotations-errors.mlir)
- [test/Dialect/FIRRTL/annotations.fir](test/Dialect/FIRRTL/annotations.fir)
- [test/Dialect/FIRRTL/annotations.mlir](test/Dialect/FIRRTL/annotations.mlir)
- [test/Dialect/FIRRTL/grand-central-errors.mlir](test/Dialect/FIRRTL/grand-central-errors.mlir)
- [test/Dialect/FIRRTL/grand-central.mlir](test/Dialect/FIRRTL/grand-central.mlir)
- [test/firtool/name-preservation.fir](test/firtool/name-preservation.fir)

</details>



This document describes FIRRTL's annotation system, which provides a mechanism to attach arbitrary metadata to circuit elements and control compilation behavior. Annotations are used extensively throughout the FIRRTL compilation pipeline to communicate design intent, optimization directives, and transformation requirements.

For information about specific Grand Central transforms and interface generation, see [Grand Central Interface Generation](#3.2). For details on how annotations interact with the FIRRTL type system during lowering, see [FIRRTL to HW Lowering](#2.5).

## Purpose and Scope

Annotations in CIRCT serve as an extension mechanism to the FIRRTL IR, allowing:
- Attachment of metadata to specific circuit elements (modules, instances, ports, wires, etc.)
- Control of compiler passes and transformations
- Cross-module references and wiring specifications
- Generation of external collateral (interfaces, bindings, output files)

The annotation system provides the infrastructure for parsing, resolving, applying, and transforming annotations throughout the compilation flow.

Sources: [docs/Dialects/FIRRTL/FIRRTLAnnotations.md:1-56]()

## Annotation Structure

Annotations are represented as JSON dictionaries with a mandatory `class` field and an optional `target` field:

```json
{
  "class": "firrtl.transforms.DontTouchAnnotation",
  "target": "~MyCircuit|MyModule>foo"
}
```

### Core Fields

| Field | Required | Description |
|-------|----------|-------------|
| `class` | Yes | Fully-qualified annotation class name (e.g., Java class in Scala FIRRTL Compiler) |
| `target` | No | Target string identifying the circuit element(s) to annotate |
| Additional fields | No | Arbitrary annotation-specific metadata |

### Annotation Lifecycle

```mermaid
graph LR
    JSON["JSON Annotation File<br/>(.anno.json)"]
    Raw["rawAnnotations<br/>Circuit Attribute"]
    Scatter["Scattered Annotations<br/>(Operation/Port Attributes)"]
    Apply["Applied/Transformed<br/>(Modified IR)"]
    Remove["Annotations Removed"]
    
    JSON -->|"Parse"| Raw
    Raw -->|"LowerAnnotations Pass"| Scatter
    Scatter -->|"Pass-Specific Logic"| Apply
    Apply -->|"Cleanup"| Remove
    
    Raw -.->|"Inline Syntax: %[[{...}]]"| Raw
```

Sources: [docs/Dialects/FIRRTL/FIRRTLAnnotations.md:9-37](), [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp:24-62]()

## Target System

Targets identify specific hardware elements within a FIRRTL circuit using a hierarchical path syntax.

### Target Syntax

```
target ::= "~" circuit ("|" module ("/" instance ":" module)* (">" reference)?)?
reference ::= name ("[" index "]" | "." field)*
```

### Target Components

```mermaid
graph TB
    Target["Target String"]
    Circuit["Circuit Name<br/>~Foo"]
    Module["Module Name<br/>|Bar"]
    InstPath["Instance Path<br/>/inst1:Mod1/inst2:Mod2"]
    Ref["Reference<br/>&gt;wire.field[0]"]
    
    Target --> Circuit
    Target --> Module
    Target --> InstPath
    Target --> Ref
    
    style Target fill:#f9f9f9
```

### Target Types

| Type | Syntax Example | Description |
|------|----------------|-------------|
| Circuit | `~Foo` | Entire circuit |
| Module (Local) | `~Foo\|Bar` | All instances of module Bar |
| Instance (Non-local) | `~Foo\|Top/a:Bar` | Specific instance path |
| Component | `~Foo\|Bar>wire` | Named element in module |
| Aggregate | `~Foo\|Bar>bundle.field[2]` | Subfield/subindex of aggregate |

Sources: [docs/Dialects/FIRRTL/FIRRTLAnnotations.md:56-115](), [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:26-58]()

## Annotation Processing Pipeline

### High-Level Flow

```mermaid
graph TB
    Input["Annotation JSON<br/>(External File or Inline)"]
    Parse["importAnnotationsFromJSONRaw<br/>lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp"]
    RawAttr["rawAnnotations Attribute<br/>on CircuitOp"]
    Lower["LowerAnnotationsPass<br/>lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp"]
    Resolve["Target Resolution<br/>resolveEntities, tokenizePath"]
    Apply["Annotation Application<br/>Registered Handlers"]
    Transform["Pass-Specific Transforms<br/>GrandCentral, Wiring, etc."]
    
    Input --> Parse
    Parse --> RawAttr
    RawAttr --> Lower
    Lower --> Resolve
    Resolve --> Apply
    Apply --> Transform
```

### Target Resolution Process

```mermaid
graph TB
    RawTarget["Raw Target String<br/>'~Foo|Bar/inst:Baz&gt;wire.field'"]
    Canonicalize["canonicalizeTarget<br/>Convert legacy format"]
    Tokenize["tokenizePath<br/>Parse into TokenAnnoTarget"]
    ResolveEnts["resolveEntities<br/>Lookup modules/instances"]
    FindField["findFieldID<br/>Resolve aggregate path"]
    Result["AnnoPathValue<br/>(instances, ref, fieldIdx)"]
    
    RawTarget --> Canonicalize
    Canonicalize --> Tokenize
    Tokenize --> ResolveEnts
    ResolveEnts --> FindField
    FindField --> Result
    
    Tokenize -.->|"TokenAnnoTarget"| TokenStruct["circuit: StringRef<br/>instances: [(mod, inst)]<br/>module: StringRef<br/>name: StringRef<br/>component: [TargetToken]"]
    Result -.->|"AnnoPathValue"| ResultStruct["instances: [InstanceOp]<br/>ref: AnnoTarget<br/>fieldIdx: unsigned"]
```

Sources: [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:140-346](), [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:60-121]()

## Key Components and Data Structures

### Annotation Target Representation

```mermaid
classDiagram
    class AnnoTarget {
        <<variant>>
        +OpAnnoTarget
        +PortAnnoTarget
    }
    
    class OpAnnoTarget {
        +Operation* op
        +getOp()
        +getType()
    }
    
    class PortAnnoTarget {
        +FModuleLike op
        +unsigned portNo
        +getPortNo()
        +getType()
    }
    
    class TokenAnnoTarget {
        +StringRef circuit
        +SmallVector instances
        +StringRef module
        +StringRef name
        +SmallVector component
        +toVector()
    }
    
    class AnnoPathValue {
        +SmallVector~InstanceOp~ instances
        +AnnoTarget ref
        +unsigned fieldIdx
        +isLocal()
    }
    
    AnnoTarget <|-- OpAnnoTarget
    AnnoTarget <|-- PortAnnoTarget
    TokenAnnoTarget --> AnnoPathValue : "resolved to"
    AnnoPathValue --> AnnoTarget : "contains"
```

Sources: [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:26-81]()

### Annotation Record System

The annotation system uses a registry pattern to map annotation classes to handler functions:

```mermaid
graph TB
    AnnoRecord["AnnoRecord<br/>(resolver, applier)"]
    Resolver["Resolver Function<br/>DictionaryAttr → AnnoPathValue"]
    Applier["Applier Function<br/>AnnoPathValue → LogicalResult"]
    Registry["annotationRecords<br/>StringMap&lt;AnnoRecord&gt;"]
    
    AnnoRecord --> Resolver
    AnnoRecord --> Applier
    Registry -->|"lookup by class"| AnnoRecord
    
    Resolver -.->|"stdResolve"| StdRes["Standard: Parse 'target' field"]
    Resolver -.->|"noResolve"| NoRes["No-target: Return circuit"]
    Resolver -.->|"tryResolve"| TryRes["Optional: Use target if present"]
    
    Applier -.->|"applyWithoutTarget"| Apply1["Remove target, attach to IR"]
    Applier -.->|"custom logic"| Apply2["Pass-specific transformation"]
```

Key annotation records are defined in [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:592-603]():

```cpp
static llvm::StringMap<AnnoRecord> annotationRecords{{
    {"circt.test", {stdResolve, applyWithoutTarget<true>}},
    {"circt.testLocalOnly", {stdResolve, applyWithoutTarget<>}},
    {"circt.testNT", {noResolve, applyWithoutTarget<>}},
    // ... auto-generated records from FIRRTLAnnotations.td
}};
```

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:139-236](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:576-628]()

### Target Caching for Performance

```mermaid
graph TB
    CircuitCache["CircuitTargetCache<br/>DenseMap&lt;Operation*, AnnoTargetCache&gt;"]
    ModCache["AnnoTargetCache<br/>Per-module cache"]
    Targets["DenseMap&lt;StringRef, AnnoTarget&gt;<br/>Name → Target mapping"]
    
    CircuitCache -->|"getOrCreateCacheFor(module)"| ModCache
    ModCache -->|"gatherTargets()"| Walk["Walk module operations"]
    Walk -->|"insertOp(), insertPort()"| Targets
    
    Targets -.->|"lookup(name)"| Target["AnnoTarget<br/>(OpAnnoTarget or PortAnnoTarget)"]
```

The caching system avoids repeatedly walking modules during annotation resolution:

Sources: [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:146-241](), [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:381-388]()

## LowerAnnotations Pass

The `LowerAnnotationsPass` is the central orchestrator that processes all annotations and distributes them throughout the IR.

### Pass Architecture

```mermaid
graph TB
    CircuitOp["CircuitOp<br/>(with rawAnnotations)"]
    PassInit["LowerAnnotationsPass::runOnOperation()"]
    ApplyLoop["For each annotation in rawAnnotations"]
    Lookup["getAnnotationHandler(class)"]
    Record["AnnoRecord<br/>(resolver + applier)"]
    Resolve["resolver(anno, state)"]
    Apply["applier(target, anno, state)"]
    Wiring["solveWiringProblems()"]
    Output["Scattered Annotations<br/>(on operations/ports)"]
    
    CircuitOp --> PassInit
    PassInit --> ApplyLoop
    ApplyLoop --> Lookup
    Lookup --> Record
    Record --> Resolve
    Resolve --> Apply
    ApplyLoop --> Wiring
    Apply --> Output
    
    Resolve -.->|"AnnoPathValue"| Target["instances: [InstanceOp]<br/>ref: AnnoTarget<br/>fieldIdx: unsigned"]
```

### Key Functions in LowerAnnotationsPass

| Function | Purpose | Location |
|----------|---------|----------|
| `applyAnnotation` | Apply single annotation using registered handler | [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:649-685]() |
| `legacyToWiringProblems` | Convert legacy source/sink annotations | [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:689-705]() |
| `solveWiringProblems` | Connect sources to sinks across hierarchy | [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:714-1138]() |

### ApplyState Context

The `ApplyState` structure carries context through annotation processing:

```cpp
struct ApplyState {
  CircuitOp circuit;
  SymbolTable &symTbl;
  CircuitTargetCache &targetCaches;
  InstancePathCache &instancePathCache;
  HierPathCache hierPathCache;
  CircuitNamespace &circuitNamespace;
  SmallVector<WiringProblem> wiringProblems;
  // ...
}
```

Sources: [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:294-344](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:634-647]()

## Standard Annotation Handlers

### Resolver Functions

```mermaid
graph TB
    Resolvers["Standard Resolvers"]
    
    Resolvers --> StdResolve["stdResolve<br/>Parse 'target' field<br/>Requires valid target"]
    Resolvers --> NoResolve["noResolve<br/>Return CircuitOp<br/>For no-target annotations"]
    Resolvers --> TryResolve["tryResolve<br/>Use target if present<br/>Else return CircuitOp"]
    
    StdResolve --> Parse["stdResolveImpl<br/>1. canonicalizeTarget<br/>2. tokenizePath<br/>3. resolveEntities"]
```

### Applier Functions

```mermaid
graph TB
    Appliers["Standard Appliers"]
    
    Appliers --> WithoutTarget["applyWithoutTarget<br/>Strip 'target' field<br/>Attach to IR"]
    Appliers --> Custom["Custom Appliers<br/>Pass-specific logic"]
    
    WithoutTarget --> Local["Local Target<br/>Direct attachment"]
    WithoutTarget --> NonLocal["Non-local Target<br/>1. scatterNonLocalPath<br/>2. buildNLA<br/>3. Add circt.nonlocal"]
    
    Custom --> DUT["applyDUTAnno<br/>Set module public"]
    Custom --> Convention["applyConventionAnno<br/>Set port convention"]
    Custom --> OutputDir["applyOutputDirAnno<br/>Set output_file attr"]
    Custom --> LoadMem["applyLoadMemoryAnno<br/>Set memory init"]
```

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:143-236](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:241-551]()

## Non-Local Annotations and NLAs

Non-local annotations reference circuit elements through instance hierarchies and require special handling.

### NLA (Non-Local Anchor) Generation

```mermaid
graph TB
    NonLocalAnno["Non-local Annotation<br/>~Foo|Top/a:Bar/b:Baz&gt;wire"]
    BuildNLA["buildNLA(target, state)"]
    HierPath["hw::HierPathOp<br/>[@Top::@a_sym, @Bar::@b_sym, @Baz]"]
    Scatter["Scatter along path"]
    
    NonLocalAnno --> BuildNLA
    BuildNLA --> SymAdd["Add inner_sym to instances"]
    SymAdd --> HierPath
    HierPath --> Scatter
    
    Scatter --> Top["@Top: No annotation"]
    Scatter --> InstA["InstanceOp 'a': inner_sym"]
    Scatter --> InstB["InstanceOp 'b': inner_sym"]
    Scatter --> Wire["WireOp 'wire': annotation<br/>+ circt.nonlocal = @nla"]
```

The `buildNLA` function creates hierarchical paths:

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:110-138](), [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:394-414]()

## Grand Central Annotations

Grand Central is a specialized annotation system for generating SystemVerilog interfaces and cross-module references (XMRs).

### Grand Central Annotation Classes

```mermaid
graph TB
    GC["Grand Central Annotations"]
    
    GC --> Extract["ExtractGrandCentralAnnotation<br/>Specifies output directory"]
    GC --> View["ViewAnnotation.companion<br/>Marks companion module"]
    GC --> Bundle["AugmentedBundleType<br/>Interface definition"]
    GC --> Ground["AugmentedGroundType<br/>Interface field (with id)"]
    GC --> Vector["AugmentedVectorType<br/>Array of fields"]
    GC --> MemTap["MemTapAnnotation<br/>Memory introspection"]
    
    Bundle --> Ground
    Bundle --> Vector
    Bundle --> Bundle
```

### Grand Central Processing Flow

```mermaid
graph TB
    Annos["Circuit-level<br/>Grand Central Annotations"]
    GCPass["GrandCentralPass<br/>lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp"]
    
    Annos --> GCPass
    GCPass --> Parse["fromAttr / fromViewAttr<br/>Parse AugmentedType"]
    Parse --> Traverse["traverseField / traverseBundle<br/>Build interface structure"]
    Traverse --> CreateIface["Create sv::InterfaceOp<br/>with signals"]
    CreateIface --> GenXMR["Generate XMR assignments<br/>sv.verbatim with symbols"]
    GenXMR --> YAML["Optional: Generate YAML<br/>hierarchy description"]
    
    CreateIface -.->|"InterfaceElemsBuilder"| IfaceData["iFaceName: StringAttr<br/>elementsList: Properties"]
    GenXMR -.->|"VerbatimXMRbuilder"| XMRData["val: Value<br/>str: StringAttr<br/>syms: ArrayAttr"]
```

Key Grand Central data structures:

| Type | Purpose | Location |
|------|---------|----------|
| `InterfaceElemsBuilder` | Accumulates interface definition | [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:567-580]() |
| `VerbatimXMRbuilder` | Constructs XMR assignment strings | [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:555-563]() |
| `CompanionInfo` | Tracks companion module information | [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:540-545]() |

Sources: [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:1-780](), [test/Dialect/FIRRTL/grand-central.mlir:1-577]()

## Common Annotation Classes

### Built-in FIRRTL Annotations

| Annotation Class | Purpose | Handler |
|------------------|---------|---------|
| `firrtl.transforms.DontTouchAnnotation` | Prevent optimization | Applied as attribute |
| `sifive.enterprise.firrtl.MarkDUTAnnotation` | Mark design-under-test | `applyDUTAnno` |
| `firrtl.transforms.NoDedupAnnotation` | Prevent module deduplication | Checked by Dedup pass |
| `firrtl.passes.InlineAnnotation` | Mark for module inlining | ModuleInliner pass |
| `firrtl.annotations.LoadMemoryAnnotation` | Initialize memory contents | `applyLoadMemoryAnno` |

### Directory and Output Control

| Annotation Class | Purpose |
|------------------|---------|
| `firrtl.transforms.BlackBoxTargetDirAnno` | Set blackbox output directory |
| `sifive.enterprise.firrtl.OutputDirAnnotation` | Set module output directory |
| `sifive.enterprise.grandcentral.ExtractGrandCentralAnnotation` | Grand Central output location |

### Wiring and Connectivity

| Annotation Class | Purpose |
|------------------|---------|
| `firrtl.transforms.DontTouchAnnotation` | Mark source for wiring |
| Legacy `SourceAnnotation`/`SinkAnnotation` | Connect signals across hierarchy |

Sources: [include/circt/Dialect/FIRRTL/AnnotationDetails.h:25-37](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:592-603]()

## Annotation JSON Import

Annotations are imported from JSON files using the LLVM JSON library:

```mermaid
graph LR
    JSONFile["Annotation JSON File<br/>.anno.json"]
    Import["importAnnotationsFromJSONRaw<br/>lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp"]
    Array["json::Array<br/>of json::Objects"]
    Convert["convertJSONToAttribute<br/>for each field"]
    Dict["DictionaryAttr<br/>for each annotation"]
    RawAnnos["rawAnnotations<br/>ArrayAttr on CircuitOp"]
    
    JSONFile --> Import
    Import --> Array
    Array --> Convert
    Convert --> Dict
    Dict --> RawAnnos
```

The import process validates:
- JSON is an array of objects
- Each object has required fields
- Field values are convertible to MLIR attributes

Sources: [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp:24-62]()

## Testing and Examples

### Test Organization

The test suite demonstrates annotation functionality:

| Test File | Focus Area |
|-----------|------------|
| `test/Dialect/FIRRTL/annotations.fir` | Basic annotation parsing and scattering |
| `test/Dialect/FIRRTL/annotations.mlir` | Annotation lowering and target resolution |
| `test/Dialect/FIRRTL/grand-central.mlir` | Grand Central interface generation |
| `test/Dialect/FIRRTL/annotations-errors.fir` | Error handling for malformed annotations |
| `test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/` | End-to-end Grand Central tests |

### Example: DontTouchAnnotation

From [test/Dialect/FIRRTL/annotations.fir:1-56]():

```firrtl
circuit Foo: %[[
  {
    "class": "circt.testNT",
    "string": "a",
    "integer": 42,
    "boolean": true
  }
]]
  public module Foo:
    skip
```

This demonstrates inline annotation syntax with various JSON data types.

### Example: Non-local Annotation

From [test/Dialect/FIRRTL/annotations.mlir:556-586]():

```mlir
firrtl.circuit "Foo" attributes {
  rawAnnotations = [
    {
      class = "circt.test",
      target = "~Foo|Foo/bar:Bar/baz:Baz"
    }
  ]
}
```

This creates a hierarchical path annotation that traverses instances.

Sources: [test/Dialect/FIRRTL/annotations.fir:1-110](), [test/Dialect/FIRRTL/annotations.mlir:1-700](), [test/Dialect/FIRRTL/grand-central.mlir:1-577]()

---

# Page: Annotation Processing and Resolution

# Annotation Processing and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/FIRRTL/FIRRTLAnnotations.md](docs/Dialects/FIRRTL/FIRRTLAnnotations.md)
- [include/circt/Dialect/FIRRTL/AnnotationDetails.h](include/circt/Dialect/FIRRTL/AnnotationDetails.h)
- [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h](include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h)
- [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp](lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp)
- [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp](lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp)
- [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp)
- [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp](lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir)
- [test/Dialect/FIRRTL/SFCTests/data-taps.fir](test/Dialect/FIRRTL/SFCTests/data-taps.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup-errors.fir](test/Dialect/FIRRTL/SFCTests/dedup-errors.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup.fir](test/Dialect/FIRRTL/SFCTests/dedup.fir)
- [test/Dialect/FIRRTL/annotations-errors.fir](test/Dialect/FIRRTL/annotations-errors.fir)
- [test/Dialect/FIRRTL/annotations-errors.mlir](test/Dialect/FIRRTL/annotations-errors.mlir)
- [test/Dialect/FIRRTL/annotations.fir](test/Dialect/FIRRTL/annotations.fir)
- [test/Dialect/FIRRTL/annotations.mlir](test/Dialect/FIRRTL/annotations.mlir)
- [test/Dialect/FIRRTL/grand-central-errors.mlir](test/Dialect/FIRRTL/grand-central-errors.mlir)
- [test/Dialect/FIRRTL/grand-central.mlir](test/Dialect/FIRRTL/grand-central.mlir)
- [test/firtool/name-preservation.fir](test/firtool/name-preservation.fir)

</details>



This page describes the core annotation processing infrastructure in CIRCT's FIRRTL dialect, specifically the `LowerAnnotations` pass and its associated helper functions. This pass is responsible for consuming circuit-level annotations (stored as JSON-like dictionaries) and applying them to the appropriate MLIR operations as attributes. It handles target string parsing, non-local annotation resolution, hierarchical path construction, and annotation-driven circuit transformations.

For information about specific annotation consumers like Grand Central interface generation, see [Grand Central Transforms](#3.2). For details on black box file loading and annotation-based output directory control, see [Black Box Integration](#3.3).

## Overview

Annotations in FIRRTL are metadata objects that describe properties, constraints, or transformations that should be applied to circuit elements. They originate from the Scala FIRRTL Compiler (SFC) and are represented as dictionaries with:
- A `class` field identifying the annotation type
- A `target` field specifying what circuit element(s) the annotation applies to
- Additional fields containing annotation-specific data

The annotation processing pipeline consists of three main stages:

```mermaid
graph LR
    Input["Circuit with<br/>rawAnnotations"] --> Parse["Target Parsing<br/>(tokenizePath)"]
    Parse --> Resolve["Target Resolution<br/>(resolveEntities)"]
    Resolve --> Apply["Annotation Application<br/>(applier functions)"]
    Apply --> Output["Operations with<br/>attribute annotations"]
    
    Parse --> TokenAnnoTarget["TokenAnnoTarget:<br/>circuit, module, instances,<br/>name, component"]
    Resolve --> AnnoPathValue["AnnoPathValue:<br/>instances[], ref,<br/>fieldIdx"]
    Apply --> Scattered["Scattered Annotations<br/>& NLAs"]
```

**Diagram: Annotation Processing Pipeline**

The pipeline transforms string-based targets into concrete references to IR operations, handles both local and non-local annotations, and ensures that annotations remain synchronized with the IR throughout compilation.

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:1-760](), [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:1-260]()

## Target String Syntax and Parsing

### Target Syntax

Annotation targets use a hierarchical path syntax to identify specific circuit elements:

```
~CircuitName|ModuleName/inst1:Module1/inst2:Module2>elementName.field[index]
```

| Component | Description | Example |
|-----------|-------------|---------|
| `~CircuitName` | Circuit reference (optional) | `~Foo` |
| `ModuleName` | Target module | `Bar` |
| `/inst:Mod` | Instance path (for non-local) | `/a:Sub/b:Leaf` |
| `>elementName` | Named element in module | `>wire` |
| `.field` | Bundle field access | `.data` |
| `[index]` | Vector index access | `[3]` |

The `TokenAnnoTarget` struct represents a parsed target:

```mermaid
classDiagram
    class TokenAnnoTarget {
        +StringRef circuit
        +SmallVector~pair~ instances
        +StringRef module
        +StringRef name
        +SmallVector~TargetToken~ component
        +toVector() void
        +str() string
    }
    
    class TargetToken {
        +StringRef name
        +bool isIndex
    }
    
    TokenAnnoTarget --> TargetToken : contains
```

**Diagram: TokenAnnoTarget Structure**

### Parsing Process

The `tokenizePath()` function splits a target string into components:

**Example Target**: `~Foo|Bar/inst:Baz>wire.field[0]`

1. **Circuit extraction**: `circuit = "Foo"`
2. **Instance path parsing**: `instances = [("Bar", "inst")]`
3. **Module extraction**: `module = "Baz"`
4. **Name extraction**: `name = "wire"`
5. **Component parsing**: `component = [{name="field", isIndex=false}, {name="0", isIndex=true}]`

The implementation handles legacy annotation formats by canonicalizing them to modern syntax in `canonicalizeTarget()`.

Sources: [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:139-329](), [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:27-58]()

## Target Resolution

Once a target string is parsed into a `TokenAnnoTarget`, it must be resolved to actual MLIR operations. This process is handled by `resolveEntities()`.

### Resolution Data Structures

```mermaid
graph TB
    subgraph "Caches"
        CircuitTargetCache["CircuitTargetCache<br/>DenseMap&lt;Operation*, AnnoTargetCache&gt;"]
        AnnoTargetCache["AnnoTargetCache<br/>DenseMap&lt;StringRef, AnnoTarget&gt;"]
    end
    
    subgraph "Resolved Targets"
        AnnoPathValue["AnnoPathValue<br/>- instances: SmallVector&lt;InstanceOp&gt;<br/>- ref: AnnoTarget<br/>- fieldIdx: unsigned"]
        AnnoTarget["AnnoTarget (variant)<br/>- OpAnnoTarget<br/>- PortAnnoTarget"]
    end
    
    subgraph "IR Operations"
        FModuleOp["FModuleOp"]
        InstanceOp["InstanceOp"]
        WireOp["WireOp/RegOp/etc"]
    end
    
    CircuitTargetCache --> AnnoTargetCache
    AnnoTargetCache --> AnnoTarget
    AnnoPathValue --> AnnoTarget
    AnnoPathValue --> InstanceOp
    AnnoTarget --> FModuleOp
    AnnoTarget --> WireOp
```

**Diagram: Target Resolution Data Structures**

### Resolution Algorithm

The resolution process in `resolveEntities()`:

1. **Validate Circuit Name**: Verify the target's circuit name matches the actual circuit
2. **Resolve Instance Hierarchy**: For non-local targets, resolve each instance in the path
3. **Resolve Module**: Lookup the target module using the symbol table
4. **Resolve Named Element**: Find the named element (wire, register, port, etc.) within the module
5. **Resolve Aggregate Components**: Process field/index accesses to compute the final `fieldIdx`
6. **Handle Instance Targets**: If targeting an instance, redirect to the instantiated module

**Key Functions**:
- `tokenizePath()`: String → `TokenAnnoTarget`
- `resolveEntities()`: `TokenAnnoTarget` → `AnnoPathValue`
- `findFieldID()`: Aggregate accesses → field ID integer

Sources: [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:166-287](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:143-184]()

## Non-Local Annotations and NLA Creation

Non-local annotations apply to operations that are instantiated through a hierarchy. CIRCT uses Non-Local Anchors (NLAs), represented by `hw.hierpath` operations, to maintain these hierarchical relationships.

### NLA Structure

```mermaid
graph LR
    subgraph "Non-Local Target"
        Path["~Top|Top/foo:Mid/bar:Leaf>wire"]
    end
    
    subgraph "NLA Creation"
        Build["buildNLA()"]
        Scatter["scatterNonLocalPath()"]
    end
    
    subgraph "IR Representation"
        HierPath["hw.hierpath @nla<br/>[@Top::@foo_sym,<br/> @Mid::@bar_sym,<br/> @Leaf]"]
        TopMod["firrtl.module @Top<br/>instance foo sym @foo_sym"]
        MidMod["firrtl.module @Mid<br/>instance bar sym @bar_sym"]
        LeafMod["firrtl.module @Leaf<br/>%wire {circt.nonlocal = @nla}"]
    end
    
    Path --> Build
    Build --> HierPath
    Scatter --> TopMod
    Scatter --> MidMod
    Scatter --> LeafMod
```

**Diagram: Non-Local Annotation Processing**

### NLA Creation Process

When `applyWithoutTargetImpl()` encounters a non-local target (where `!target.isLocal()`):

1. **Build Symbol References**: `buildNLA()` creates inner symbols on instances along the path
2. **Create HierPath**: Construct `hw.hierpath` with module and instance symbols
3. **Replace Target Field**: Replace `"target"` with `"circt.nonlocal"` referencing the NLA
4. **Apply to Final Target**: Attach annotation to the leaf operation

**Example Transformation**:

Input annotation:
```json
{
  "class": "circt.test",
  "target": "~Top|Top/foo:Mid/bar:Leaf>wire"
}
```

Output MLIR:
```mlir
hw.hierpath private @nla [@Top::@foo, @Mid::@bar, @Leaf]
firrtl.module @Leaf {
  %wire = firrtl.wire {annotations = [{circt.nonlocal = @nla, class = "circt.test"}]}
}
```

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:110-137](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:202-229]()

## Annotation Records and the Driver Table

The `annotationRecords` map is the central dispatch table that determines how each annotation class is processed. Each entry maps an annotation class string to an `AnnoRecord` containing:

```mermaid
classDiagram
    class AnnoRecord {
        +resolver: function
        +applier: function
    }
    
    class Resolver {
        <<function>>
        DictionaryAttr anno
        ApplyState state
        ---
        returns optional~AnnoPathValue~
    }
    
    class Applier {
        <<function>>
        AnnoPathValue target
        DictionaryAttr anno
        ApplyState state
        ---
        returns LogicalResult
    }
    
    AnnoRecord --> Resolver
    AnnoRecord --> Applier
    
    note for Resolver "Examples:\n- stdResolve\n- noResolve\n- tryResolve"
    note for Applier "Examples:\n- applyWithoutTarget\n- applyDUTAnno\n- applyConventionAnno"
```

**Diagram: AnnoRecord Structure**

### Standard Resolvers

| Resolver | Behavior |
|----------|----------|
| `stdResolve` | Parse `"target"` field and resolve to IR |
| `noResolve` | Always resolve to circuit (for targetless annotations) |
| `tryResolve` | Resolve target if present, else circuit |

### Standard Appliers

| Applier | Behavior |
|---------|----------|
| `applyWithoutTarget<>` | Remove `"target"` field, attach remaining fields as attributes |
| `applyWithoutTarget<true>` | Like above, but allow non-local annotations |
| `drop` | Silently discard annotation (for known but ignorable annotations) |

### Common Annotation Handlers

**Examples from the Driver Table**:

```
dontTouchAnnoClass → {stdResolve, applyWithoutTarget<true>}
dutAnnoClass → {stdResolve, applyDUTAnno}
conventionAnnoClass → {stdResolve, applyConventionAnno}
extractGrandCentralClass → {noResolve, applyWithoutTarget<false, CircuitOp>}
```

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:576-690](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:197-236]()

## Wiring Problems

Wiring problems are a framework for automatically connecting signals across module boundaries based on annotations. They solve the problem of "boring" signals through the module hierarchy without manual port additions.

### Wiring Problem Structure

```mermaid
graph TB
    subgraph "Source Annotation"
        SrcAnno["wiringSourceAnnoClass<br/>on ~Top|Leaf1>source"]
    end
    
    subgraph "Sink Annotation"
        SinkAnno["wiringSinkAnnoClass<br/>on ~Top|Leaf2>sink"]
    end
    
    subgraph "Wiring Problem"
        Problem["WiringProblem<br/>- source: AnnoPathValue<br/>- sink: AnnoPathValue<br/>- newNameHint: StringAttr<br/>- refTypeUsage: enum"]
    end
    
    subgraph "Module Modifications"
        AddPorts["Add ports to<br/>intermediate modules"]
        Connect["Add connections<br/>through hierarchy"]
    end
    
    SrcAnno --> Problem
    SinkAnno --> Problem
    Problem --> AddPorts
    AddPorts --> Connect
```

**Diagram: Wiring Problem Solving**

### Wiring Algorithm

The `solveWiringProblems()` function implements a two-phase approach:

**Phase 1: Compute Module Modifications**
1. For each wiring problem, find the least common ancestor (LCA) module
2. Determine which ports need to be added to each module in the path
3. Build a map of `FModuleLike` → `PortsToAdd`

**Phase 2: Apply Modifications (Leaf to Root)**
1. Walk modules in post-order (leaves before roots)
2. Add computed ports to each module
3. Update all instances of modified modules
4. Add connections to wire source through to sink

**RefType vs Base Type**: Wiring can use either:
- **Base types**: Physical wires added to modules
- **RefTypes** (`!firrtl.probe`/`!firrtl.rwprobe`): Symbolic references that don't add ports

### Legacy Wiring Support

The pass also handles legacy "SourceAnnotation" and "SinkAnnotation" which use a `"pin"` field as the connection key. `legacyToWiringProblems()` converts these to modern `WiringProblem` structures.

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:763-1557](), [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h:346-376]()

## ApplyState and Pass Infrastructure

The `ApplyState` struct maintains state throughout annotation processing:

```mermaid
classDiagram
    class ApplyState {
        +CircuitOp circuit
        +SymbolTable symTbl
        +CircuitTargetCache targetCaches
        +InstancePathCache instancePathCache
        +HierPathCache hierPathCache
        +SmallVector~WiringProblem~ wiringProblems
        +DenseMap legacyWiringProblems
        +getNamespace() CircuitNamespace
    }
    
    class LowerAnnotationsPass {
        +SmallVector~DictionaryAttr~ worklistAttrs
        +applyAnnotation() LogicalResult
        +legacyToWiringProblems() LogicalResult
        +solveWiringProblems() LogicalResult
    }
    
    LowerAnnotationsPass --> ApplyState : uses
```

**Diagram: Pass State Management**

### Pass Execution Flow

The `LowerAnnotationsPass::runOnOperation()` method:

1. **Collect Annotations**: Extract `rawAnnotations` from circuit into `worklistAttrs`
2. **Process Annotations**: For each annotation:
   - Lookup handler in `annotationRecords`
   - Call resolver to get target
   - Call applier to attach annotation
3. **Convert Legacy Wiring**: Transform old-style annotations to wiring problems
4. **Solve Wiring**: Add ports and connections for all wiring problems
5. **Remove rawAnnotations**: Clean up circuit-level annotation array

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:708-721](), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:723-779]()

## Key Annotation Classes

The following table summarizes major annotation classes handled by this pass:

| Annotation Class | Purpose | Resolver | Applier |
|------------------|---------|----------|---------|
| `dontTouchAnnoClass` | Prevent optimization of element | `stdResolve` | `applyWithoutTarget<true>` |
| `dutAnnoClass` | Mark DUT module | `stdResolve` | `applyDUTAnno` |
| `conventionAnnoClass` | Control port lowering | `stdResolve` | `applyConventionAnno` |
| `forceNameAnnoClass` | Preserve names | `stdResolve` | `applyWithoutTarget<true>` |
| `flattenAnnoClass` | Flatten module hierarchy | `stdResolve` | `applyWithoutTarget<false>` |
| `inlineAnnoClass` | Inline module | `stdResolve` | `applyWithoutTarget<false>` |
| `noDedupAnnoClass` | Prevent deduplication | `stdResolve` | `applyWithoutTarget<false>` |
| `wiringSinkAnnoClass` | Wiring sink endpoint | `stdResolve` | `applyWiring` |
| `wiringSourceAnnoClass` | Wiring source endpoint | `stdResolve` | `applyWiring` |
| `extractGrandCentralClass` | Grand Central extraction | `noResolve` | `applyWithoutTarget<false>` |
| `blackBoxInlineAnnoClass` | Inline black box file | External | BlackBoxReader |
| `blackBoxPathAnnoClass` | Black box file path | External | BlackBoxReader |

Annotation class string constants are defined in [include/circt/Dialect/FIRRTL/AnnotationDetails.h:24-175]().

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:592-677](), [include/circt/Dialect/FIRRTL/AnnotationDetails.h:1-180]()

## Error Handling and Diagnostics

The annotation processing infrastructure provides detailed error messages for common failure modes:

**Target Resolution Failures**:
- Circuit name mismatch
- Module not found
- Instance not found
- Named element not found
- Invalid field/index access

**Annotation Application Failures**:
- Non-local annotation on operation that must be local
- Targeting wrong operation type
- Missing required annotation fields

Each error includes the full annotation dictionary and target string to aid debugging.

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:158-184](), [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp:169-286]()

---

# Page: Grand Central Interface Generation

# Grand Central and Annotation Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/FIRRTL/FIRRTLAnnotations.md](docs/Dialects/FIRRTL/FIRRTLAnnotations.md)
- [include/circt/Dialect/FIRRTL/AnnotationDetails.h](include/circt/Dialect/FIRRTL/AnnotationDetails.h)
- [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h](include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h)
- [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp](lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp)
- [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp](lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp)
- [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp)
- [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp](lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir)
- [test/Dialect/FIRRTL/SFCTests/data-taps.fir](test/Dialect/FIRRTL/SFCTests/data-taps.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup-errors.fir](test/Dialect/FIRRTL/SFCTests/dedup-errors.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup.fir](test/Dialect/FIRRTL/SFCTests/dedup.fir)
- [test/Dialect/FIRRTL/annotations-errors.fir](test/Dialect/FIRRTL/annotations-errors.fir)
- [test/Dialect/FIRRTL/annotations-errors.mlir](test/Dialect/FIRRTL/annotations-errors.mlir)
- [test/Dialect/FIRRTL/annotations.fir](test/Dialect/FIRRTL/annotations.fir)
- [test/Dialect/FIRRTL/annotations.mlir](test/Dialect/FIRRTL/annotations.mlir)
- [test/Dialect/FIRRTL/grand-central-errors.mlir](test/Dialect/FIRRTL/grand-central-errors.mlir)
- [test/Dialect/FIRRTL/grand-central.mlir](test/Dialect/FIRRTL/grand-central.mlir)
- [test/firtool/name-preservation.fir](test/firtool/name-preservation.fir)

</details>



Grand Central is a system within CIRCT that processes FIRRTL annotations to generate SystemVerilog interfaces and cross-module references, providing access to internal signals across module hierarchies. This page explains how Grand Central processes annotations to create these interfaces and establish connections between them and the internal circuit signals.

For information about general FIRRTL annotation handling beyond Grand Central, see the [FIRRTL Optimization and Analysis Passes](#2.3) page.

## Annotation Processing Background

Annotations in FIRRTL are structured metadata objects attached to circuit components that influence compilation and code generation. The FIRRTL compiler uses a dedicated pass to process these annotations.

### Annotation Structure

Annotations are represented as dictionary attributes with a "class" field indicating the annotation type, and potentially a "target" field specifying which circuit component the annotation applies to.

```mermaid
classDiagram
    class Annotation {
        class: String
        target: Optional~String~
        [additional fields...]
    }
    
    class GrandCentralAnnotation {
        class: "sifive.enterprise.grandcentral.*"
        [GC-specific fields]
    }
    
    Annotation <|-- GrandCentralAnnotation
```

Sources: [include/circt/Dialect/FIRRTL/AnnotationDetails.h:93-137](include/circt/Dialect/FIRRTL/AnnotationDetails.h:93-137), [docs/Dialects/FIRRTL/FIRRTLAnnotations.md:1-50](docs/Dialects/FIRRTL/FIRRTLAnnotations.md:1-50)

### Grand Central Annotation Types

Grand Central uses several specific annotation types:

| Annotation Class | Purpose |
|------------------|---------|
| `sifive.enterprise.grandcentral.AugmentedBundleType` | Defines an interface structure |
| `sifive.enterprise.grandcentral.AugmentedGroundType` | Defines a leaf signal in an interface |
| `sifive.enterprise.grandcentral.AugmentedVectorType` | Defines a vector type in an interface |
| `sifive.enterprise.grandcentral.ViewAnnotation` | Links interfaces to companion modules |
| `sifive.enterprise.grandcentral.ViewAnnotation.companion` | Marks companion modules |
| `sifive.enterprise.grandcentral.ExtractGrandCentralAnnotation` | Configures output locations |
| `sifive.enterprise.grandcentral.GrandCentralHierarchyFileAnnotation` | Specifies YAML output file |

Sources: [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:598-617](lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:598-617), [include/circt/Dialect/FIRRTL/AnnotationDetails.h:93-137](include/circt/Dialect/FIRRTL/AnnotationDetails.h:93-137)

## Grand Central Processing Pipeline

The Grand Central pass processes annotations to generate SystemVerilog interfaces and establish connections to the circuit:

```mermaid
flowchart TD
    A["FIRRTL Circuit with Annotations"] --> B["Lower Annotations Pass"]
    B --> C["Grand Central Pass"]
    
    subgraph "Grand Central Pass"
        D1["Parse Grand Central Annotations"]
        D2["Identify Companion Modules"]
        D3["Find All Leaf Signals"]
        D4["Generate SystemVerilog Interfaces"]
        D5["Generate XMRs (Cross-Module References)"]
        D6["Generate YAML (if requested)"]
    end
    
    C --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
    
    D6 --> E["Updated FIRRTL Circuit with\nInterfaces and XMRs"]
```

Sources: [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:592-778](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:592-778)

## Interface Structure and Generation

Grand Central generates SystemVerilog interfaces based on the annotated structure defined in `AugmentedBundleType` annotations.

### Interface Element Types

Interfaces can contain various types of elements:

```mermaid
classDiagram
    class AugmentedBundleType {
        defName: String
        elements: Array~AugmentedElement~
        id: Integer
        name: String
    }
    
    class AugmentedElement {
        name: String
        description?: String
    }
    
    class AugmentedGroundType {
        id: Integer
    }
    
    class AugmentedVectorType {
        elements: Array~AugmentedElement~
    }
    
    AugmentedBundleType --> AugmentedElement: contains
    AugmentedElement <|-- AugmentedGroundType
    AugmentedElement <|-- AugmentedVectorType
    AugmentedElement <|-- AugmentedBundleType: nested
```

Sources: [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:77-117](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:77-117)

### The Companion Module

A companion module is a special module that:

1. Instantiates the generated interfaces
2. Contains the cross-module references that connect interfaces to actual circuit signals
3. Acts as a bridge between the interfaces and the design

```mermaid
flowchart TD
    A["Design Module"] --> B["Companion Module\n(instantiated inside design)"]
    B --> C["SystemVerilog Interface\n(instantiated inside companion)"]
    D["Internal Design Signals"] -.->|"XMRs connect signals\nto interface ports"| C
```

Sources: [test/Dialect/FIRRTL/grand-central.mlir:210-363](test/Dialect/FIRRTL/grand-central.mlir:210-363), [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:457-495](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:457-495)

### Cross-Module References (XMRs)

Grand Central generates cross-module references (XMRs) to connect interface signals to the actual circuit signals. These references use SystemVerilog's hierarchical path syntax to access signals across module boundaries.

Example XMR generation:
```
assign MyInterface.signal = Top.submodule.internal_signal;
```

Sources: [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:473-526](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:473-526)

## Grand Central Commands and Options

Grand Central's behavior can be configured with compilation options:

```
--grand-central-companion-mode=[instantiate|bind|drop]
```

The mode determines how companion modules are handled:
- `instantiate`: Companion modules are instantiated directly in the design (default)
- `bind`: Companion modules are connected to the design using SystemVerilog binds
- `drop`: Companion modules are dropped from the output

Sources: [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Companion.fir:1-4](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Companion.fir:1-4)

## YAML Output Generation

Grand Central can generate YAML descriptions of the interfaces using the `GrandCentralHierarchyFileAnnotation`. This provides a machine-readable description of the interfaces, useful for documentation or integration with other tools.

Example YAML output:
```yaml
- name: MyInterface
  fields:
    - name: signal1
      description: "Description of signal1"
      dimensions: []
      width: 1
    - name: vector
      dimensions: [4]
      width: 8
  instances: []
```

Sources: [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:384-397](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:384-397), [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:777-777](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:777-777)

## Example: Interface Hierarchy

This example shows how Grand Central can create complex hierarchical interfaces:

1. **Ground Type Interface**: Simple scalar signals
   ```verilog
   interface GroundView;
     logic foo;  // description of foo
     logic bar;  // multi-line description of bar
   endinterface
   ```

2. **Vector Interface**: Arrays of signals
   ```verilog
   interface VectorView;
     logic vector[2];
   endinterface
   ```

3. **Bundle Interface**: Nested interfaces
   ```verilog
   interface Bundle;
     logic foo;
     logic bar;
   endinterface
   
   interface BundleView;
     Bundle bundle();
   endinterface
   ```

4. **Vector of Bundle Interface**: Arrays of interfaces
   ```verilog
   interface Bundle2;
     logic foo;
     logic bar;
   endinterface
   
   interface VectorOfBundleView;
     Bundle2 vector[1]();
   endinterface
   ```

Sources: [test/Dialect/FIRRTL/grand-central.mlir:7-187](test/Dialect/FIRRTL/grand-central.mlir:7-187), [test/Dialect/FIRRTL/grand-central.mlir:372-452](test/Dialect/FIRRTL/grand-central.mlir:372-452)

## Related Features: Data Taps and Memory Taps

Grand Central includes two related mechanisms:

1. **Data Taps**: Connect signals from one part of the design to another without modifying the RTL
   ```json
   {
     "class": "sifive.enterprise.grandcentral.DataTapModuleSignalKey",
     "module": "~Top|BlackBox",
     "internalPath": "foo.bar.in",
     "sink": "~Top|Top>tap_0"
   }
   ```

2. **Memory Taps**: Similar to Data Taps but specifically for accessing memory elements
   ```json
   {
     "class": "sifive.enterprise.grandcentral.MemTapAnnotation",
     "source": "~Top|Child>always",
     "sink": ["~Top|Top>tap_2[0]", "~Top|Top>tap_2[1]"]
   }
   ```

Sources: [test/Dialect/FIRRTL/SFCTests/data-taps.fir:11-58](test/Dialect/FIRRTL/SFCTests/data-taps.fir:11-58), [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:606-617](lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp:606-617)

## Error Handling

The Grand Central pass performs validation on the annotations and reports errors for issues such as:

- Missing or duplicate extraction annotations
- Invalid types in interfaces (non-ground types)
- Missing required annotation fields
- Structural errors in interface definitions

Sources: [test/Dialect/FIRRTL/grand-central-errors.mlir:1-99](test/Dialect/FIRRTL/grand-central-errors.mlir:1-99)

## Conclusion

Grand Central is a powerful system for exposing internal signals through SystemVerilog interfaces. By processing annotations, it creates well-defined interfaces that provide access to signals across module hierarchies, making it easier to debug, test, and monitor hardware designs.

---

# Page: Black Box and Output Directory Management

# Black Box and Output Directory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/FIRRTL/FIRRTLAnnotations.md](docs/Dialects/FIRRTL/FIRRTLAnnotations.md)
- [include/circt/Dialect/FIRRTL/AnnotationDetails.h](include/circt/Dialect/FIRRTL/AnnotationDetails.h)
- [include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h](include/circt/Dialect/FIRRTL/FIRRTLAnnotationHelper.h)
- [include/circt/Dialect/FIRRTL/FIRRTLAnnotations.h](include/circt/Dialect/FIRRTL/FIRRTLAnnotations.h)
- [lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp](lib/Dialect/FIRRTL/FIRRTLAnnotationHelper.cpp)
- [lib/Dialect/FIRRTL/FIRRTLAnnotations.cpp](lib/Dialect/FIRRTL/FIRRTLAnnotations.cpp)
- [lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp](lib/Dialect/FIRRTL/Import/FIRAnnotations.cpp)
- [lib/Dialect/FIRRTL/Transforms/AssignOutputDirs.cpp](lib/Dialect/FIRRTL/Transforms/AssignOutputDirs.cpp)
- [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp](lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp)
- [lib/Dialect/FIRRTL/Transforms/Dedup.cpp](lib/Dialect/FIRRTL/Transforms/Dedup.cpp)
- [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp](lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp)
- [lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp](lib/Dialect/FIRRTL/Transforms/LowerAnnotations.cpp)
- [lib/Dialect/FIRRTL/Transforms/ModuleInliner.cpp](lib/Dialect/FIRRTL/Transforms/ModuleInliner.cpp)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Companion.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Companion.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.anno.json](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.anno.json)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/HWRename.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/PortDelete.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/PortDelete.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir)
- [test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir.anno.json](test/Dialect/FIRRTL/SFCTests/GrandCentralInterfaces/Wire.fir.anno.json)
- [test/Dialect/FIRRTL/SFCTests/data-taps.fir](test/Dialect/FIRRTL/SFCTests/data-taps.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup-errors.fir](test/Dialect/FIRRTL/SFCTests/dedup-errors.fir)
- [test/Dialect/FIRRTL/SFCTests/dedup.fir](test/Dialect/FIRRTL/SFCTests/dedup.fir)
- [test/Dialect/FIRRTL/annotations-errors.fir](test/Dialect/FIRRTL/annotations-errors.fir)
- [test/Dialect/FIRRTL/annotations-errors.mlir](test/Dialect/FIRRTL/annotations-errors.mlir)
- [test/Dialect/FIRRTL/annotations.fir](test/Dialect/FIRRTL/annotations.fir)
- [test/Dialect/FIRRTL/annotations.mlir](test/Dialect/FIRRTL/annotations.mlir)
- [test/Dialect/FIRRTL/assign-output-dirs.mlir](test/Dialect/FIRRTL/assign-output-dirs.mlir)
- [test/Dialect/FIRRTL/blackbox-reader.mlir](test/Dialect/FIRRTL/blackbox-reader.mlir)
- [test/Dialect/FIRRTL/dedup-errors.mlir](test/Dialect/FIRRTL/dedup-errors.mlir)
- [test/Dialect/FIRRTL/dedup-locations.mlir](test/Dialect/FIRRTL/dedup-locations.mlir)
- [test/Dialect/FIRRTL/dedup.mlir](test/Dialect/FIRRTL/dedup.mlir)
- [test/Dialect/FIRRTL/grand-central-errors.mlir](test/Dialect/FIRRTL/grand-central-errors.mlir)
- [test/Dialect/FIRRTL/grand-central.mlir](test/Dialect/FIRRTL/grand-central.mlir)
- [test/Dialect/FIRRTL/inliner.mlir](test/Dialect/FIRRTL/inliner.mlir)
- [test/Dialect/FIRRTL/lower-types-aggregate.mlir](test/Dialect/FIRRTL/lower-types-aggregate.mlir)
- [test/firtool/blackbox-directories.fir](test/firtool/blackbox-directories.fir)
- [test/firtool/blackbox.mlir](test/firtool/blackbox.mlir)
- [test/firtool/dedup-modules-with-output-dirs.fir](test/firtool/dedup-modules-with-output-dirs.fir)
- [test/firtool/name-preservation.fir](test/firtool/name-preservation.fir)

</details>



This document describes the CIRCT infrastructure for managing black box external modules and their associated Verilog source files, as well as the system for assigning output directories to generated files. This system processes annotations to locate black box source files, manages file content, and determines appropriate output locations for generated Verilog.

For information about Grand Central interface generation and its output directory handling, see [Grand Central Interface Generation](#3.2). For general annotation processing, see [Annotation Processing and Resolution](#3.1).

## Purpose and Scope

Black boxes in FIRRTL are external modules (represented by `FExtModuleOp`) whose implementations are provided as Verilog source files rather than being defined in FIRRTL. This system:

1. Reads Verilog source content for black boxes based on annotations
2. Associates source files with external module declarations
3. Manages output directories for both black box files and generated modules
4. Creates `emit.file` operations to control file emission during Verilog export

## Black Box Annotation Classes

The system recognizes three primary annotation classes for black box management:

| Annotation Class | Purpose | Key Fields |
|-----------------|---------|------------|
| `firrtl.transforms.BlackBoxInlineAnno` | Inline Verilog directly in annotation | `name` (filename), `text` (Verilog content) |
| `firrtl.transforms.BlackBoxPathAnno` | Path to external Verilog file | `path` (file location) |
| `firrtl.transforms.BlackBoxTargetDirAnno` | Output directory for black boxes | `targetDir` (directory path) |

Additional related annotations:

- `firrtl.transforms.BlackBoxResourceFileNameAnno` - Resource file name specification
- `sifive.enterprise.grandcentral.ExtractGrandCentralAnnotation` - Includes `directory` field for Grand Central outputs
- `sifive.enterprise.firrtl.TestBenchDirAnnotation` - Testbench output directory
- `firrtl.transforms.ExtractCoverageAnnotation` - Coverage output directory

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:1-300](), [include/circt/Dialect/FIRRTL/AnnotationDetails.h:1-38]()

## BlackBoxReader Pass Architecture

```mermaid
flowchart TD
    Circuit["CircuitOp"] --> Pass["BlackBoxReaderPass"]
    Pass --> ProcessCircuitAnnos["Process Circuit-Level Annotations"]
    ProcessCircuitAnnos --> ExtractDirs["Extract targetDir, coverDir, testBenchDir"]
    
    Pass --> IterateExtModules["Iterate FExtModuleOp instances"]
    IterateExtModules --> ProcessModAnnos["Process Module Annotations"]
    
    ProcessModAnnos --> CheckInline{"BlackBoxInlineAnno?"}
    ProcessModAnnos --> CheckPath{"BlackBoxPathAnno?"}
    
    CheckInline -->|Yes| ExtractInline["Extract inline text from annotation"]
    CheckPath -->|Yes| LoadFile["loadFile(): Read Verilog from disk"]
    
    ExtractInline --> CreateInfo["Create AnnotationInfo"]
    LoadFile --> CreateInfo
    
    CreateInfo --> TrackFile["Track in filenameToAnnotationInfo map"]
    TrackFile --> UpdateLCA["Update output directory to LCA if needed"]
    
    UpdateLCA --> CreateVerbatim["Create emit.verbatim / emit.file ops"]
    CreateVerbatim --> SetOutputFile["Set output_file attribute on extmodule"]
```

**BlackBoxReader Pass Flow**

The `BlackBoxReaderPass` processes annotations to associate Verilog source content with external modules and determine output locations.

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:80-300]()

### Key Data Structures

**AnnotationInfo Structure**

```mermaid
classDiagram
    class AnnotationInfo {
        +StringAttr name
        +hw::OutputFileAttr outputFileAttr
        +StringAttr inlineText
    }
    
    class OutputFileAttr {
        +StringRef directory
        +StringRef filename
        +BoolAttr excludeFromFilelist
    }
    
    AnnotationInfo --> OutputFileAttr : contains
```

The `AnnotationInfo` struct encapsulates all information needed to generate a black box file:

- `name` - The filename for the black box Verilog
- `outputFileAttr` - Complete output file specification including directory
- `inlineText` - The Verilog source code (if inline) or null (if from file)

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:56-76]()

### Annotation Processing Methods

The pass implements `runOnAnnotation()` to process each black box annotation:

[lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:238-300]()

This method:
1. Identifies annotation class (inline vs. path)
2. Extracts or loads Verilog content
3. Determines output file path using `getOutputFile()`
4. Populates `AnnotationInfo` structure
5. Returns true if annotation should be removed from the module

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:238-300]()

## File Loading and Path Resolution

### Loading External Files

The `loadFile()` method handles reading Verilog from disk:

```mermaid
flowchart TD
    LoadFile["loadFile(op, inputPath, builder)"] --> NormalizePath["Normalize path using llvm::sys::path"]
    NormalizePath --> CheckCache{"Already loaded?"}
    
    CheckCache -->|Yes| ReturnCached["Return cached StringAttr"]
    CheckCache -->|No| OpenFile["Open file with MemoryBuffer"]
    
    OpenFile --> ReadSuccess{"Success?"}
    ReadSuccess -->|No| EmitError["Emit error diagnostic"]
    ReadSuccess -->|Yes| CreateStringAttr["Create StringAttr from buffer"]
    
    CreateStringAttr --> CacheResult["Cache in loadedFiles map"]
    CacheResult --> ReturnAttr["Return StringAttr"]
```

**File Loading Process**

The method includes caching to avoid reading the same file multiple times and proper error handling for missing or unreadable files.

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:302-350]()

### Output Directory Resolution

The `getOutputFile()` method determines the appropriate output directory for a black box file:

```mermaid
flowchart TD
    GetOutput["getOutputFile(origOp, fileNameAttr, isCover)"] --> CheckCover{"isCover == true?"}
    
    CheckCover -->|Yes| UseCoverDir["Use coverDir"]
    CheckCover -->|No| CheckTestbench{"In testbench hierarchy?"}
    
    CheckTestbench -->|Yes| UseTestbenchDir["Use testBenchDir"]
    CheckTestbench -->|No| CheckDUT{"In DUT hierarchy?"}
    
    CheckDUT -->|Yes| UseTargetDir["Use targetDir"]
    CheckDUT -->|No| UseOutputDir["Use module's output_file directory"]
    
    UseCoverDir --> CreateAttr["Create hw::OutputFileAttr"]
    UseTestbenchDir --> CreateAttr
    UseTargetDir --> CreateAttr
    UseOutputDir --> CreateAttr
    
    CreateAttr --> SetExclude["Set excludeFromFilelist if needed"]
    SetExclude --> Return["Return OutputFileAttr"]
```

**Output Directory Decision Tree**

The method uses instance hierarchy analysis to determine if a module is in the DUT or testbench, affecting output directory selection.

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:351-450]()

## Multiple Module Deduplication Handling

When multiple external modules reference the same black box file (e.g., due to different parameters preventing deduplication), the system computes the Lowest Common Ancestor (LCA) of their output directories:

```mermaid
flowchart TD
    FirstModule["First extmodule references 'foo.v'"] --> RecordInfo1["Record in filenameToAnnotationInfo"]
    RecordInfo1 --> Store["Store: foo.v -> {dir: 'dut/', ...}"]
    
    SecondModule["Second extmodule references 'foo.v'"] --> CheckExisting{"Filename exists in map?"}
    CheckExisting -->|Yes| ComputeLCA["Compute LCA of directories"]
    
    ComputeLCA --> UpdateMap["Update map with LCA directory"]
    
    Example["Example: 'dut/subA/' and 'dut/subB/'"] --> ResultLCA["LCA = 'dut/'"]
```

**LCA Computation for Shared Files**

This ensures that a single black box file shared by multiple modules is placed in a directory that is accessible to all instances.

The LCA computation uses `makeCommonPrefix()`:

[lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:210-225]()

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:210-225](), [circt/Support/Path.h]()

## Output Directory Assignment Pass

The `AssignOutputDirsPass` is a separate pass that assigns output directories to modules before black box processing:

```mermaid
flowchart TD
    Circuit["CircuitOp"] --> Collect["Collect OutputDirAnnotation on modules"]
    Collect --> BuildMap["Build module -> directory map"]
    
    BuildMap --> Traverse["Traverse instance hierarchy"]
    Traverse --> CheckAnno{"Module has OutputDirAnnotation?"}
    
    CheckAnno -->|Yes| SetDir["Set output_file attribute on module"]
    CheckAnno -->|No| InheritDir["Inherit parent's directory"]
    
    SetDir --> PropagateDown["Propagate to child instances"]
    InheritDir --> PropagateDown
```

**AssignOutputDirs Pass Flow**

This pass runs before BlackBoxReader and establishes the base output directory structure.

Sources: [lib/Dialect/FIRRTL/Transforms/AssignOutputDirs.cpp:1-150]()

## Integration with Emit Dialect

The BlackBoxReader creates operations from the Emit dialect to represent files:

```mermaid
classDiagram
    class EmitFileOp {
        +StringAttr filename
        +hw::OutputFileAttr output_file
        +Region body
    }
    
    class EmitVerbatimOp {
        +StringAttr text
        +ArrayAttr symbols
    }
    
    class FExtModuleOp {
        +StringAttr moduleName
        +hw::OutputFileAttr output_file
    }
    
    EmitFileOp --> EmitVerbatimOp : contains
    FExtModuleOp --> EmitFileOp : references via output_file
```

**Emit Dialect Integration**

For inline black boxes, the pass creates:
1. `emit.file` with the filename and output directory
2. `emit.verbatim` containing the Verilog text inside the file's region

For path-based black boxes, it creates similar structures after loading the file content.

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:260-290]()

## File Tracking and Deduplication

The pass maintains a `filenameToAnnotationInfo` map to track which files need to be emitted:

```mermaid
flowchart TD
    Map["filenameToAnnotationInfo: MapVector&lt;StringAttr, AnnotationInfo&gt;"]
    
    Module1["ExtModule A references 'foo.v' @ dut/a/"] --> TryEmplace1["try_emplace('foo.v', info)"]
    TryEmplace1 -->|New| InsertMap["Insert into map"]
    
    Module2["ExtModule B references 'foo.v' @ dut/b/"] --> TryEmplace2["try_emplace('foo.v', info)"]
    TryEmplace2 -->|Exists| UpdateLCA["Compute LCA, update existing entry"]
    
    InsertMap --> FinalMap["Map: 'foo.v' -> {dir: 'dut/a/', ...}"]
    UpdateLCA --> FinalMap2["Map: 'foo.v' -> {dir: 'dut/', ...}"]
    
    FinalMap --> EmitOnce["Emit file only once"]
    FinalMap2 --> EmitOnce
```

**File Deduplication Strategy**

The `MapVector` ensures:
- Each filename is emitted only once
- The output directory is the LCA of all references
- Original insertion order is preserved

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:112-113](), [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:210-225]()

## Annotation Examples

### BlackBoxInlineAnno Example

```json
{
  "class": "firrtl.transforms.BlackBoxInlineAnno",
  "target": "~Circuit|MyExtModule",
  "name": "MyBlackBox.v",
  "text": "module MyBlackBox(input a, output b);\n  assign b = a;\nendmodule\n"
}
```

This annotation:
- Targets external module `MyExtModule`
- Specifies inline Verilog content
- Will generate file `MyBlackBox.v` with the provided text

### BlackBoxPathAnno Example

```json
{
  "class": "firrtl.transforms.BlackBoxPathAnno",
  "target": "~Circuit|MyExtModule", 
  "path": "resources/MyBlackBox.v"
}
```

This annotation:
- Targets external module `MyExtModule`
- References external file at `resources/MyBlackBox.v`
- BlackBoxReader will load and cache the file content

Sources: [test/Dialect/FIRRTL/blackbox-reader.mlir:1-200](), [test/firtool/blackbox.mlir:1-100]()

## Directory Hierarchy Management

The system uses `InstanceInfo` analysis to determine module placement in the design hierarchy:

```mermaid
flowchart TD
    Module["FExtModuleOp"] --> GetInfo["instanceInfo->hasDut(module)"]
    GetInfo --> IsDUT{"In DUT?"}
    
    IsDUT -->|Yes| CheckDUTDir{"targetDir set?"}
    IsDUT -->|No| CheckTestbench{"In testbench?"}
    
    CheckDUTDir -->|Yes| UseDUTTarget["Use targetDir"]
    CheckDUTDir -->|No| UseModuleDir["Use module's output_file dir"]
    
    CheckTestbench -->|Yes| UseTestbenchDir["Use testBenchDir"]
    CheckTestbench -->|No| UseModuleDir
    
    UseDUTTarget --> SetAttr["Set output_file attribute"]
    UseTestbenchDir --> SetAttr
    UseModuleDir --> SetAttr
```

**Hierarchy-Based Directory Selection**

The hierarchy analysis ensures:
- DUT modules use the target directory (typically the main output directory)
- Testbench modules use the testbench directory
- Other modules inherit from their parent's output directory

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:351-450]()

## Pass Execution Flow

```mermaid
sequenceDiagram
    participant Circuit as CircuitOp
    participant BBR as BlackBoxReaderPass
    participant Annos as AnnotationSet
    participant Files as File System
    participant Emit as Emit Dialect Ops
    
    Circuit->>BBR: runOnOperation()
    BBR->>Circuit: Get circuit-level annotations
    BBR->>BBR: Extract targetDir, coverDir, testBenchDir
    
    BBR->>Circuit: Iterate FExtModuleOp
    loop For each extmodule
        BBR->>Annos: Get module annotations
        Annos->>BBR: Return AnnotationSet
        
        alt BlackBoxInlineAnno
            BBR->>BBR: Extract inline text
        else BlackBoxPathAnno
            BBR->>Files: loadFile(path)
            Files->>BBR: Return Verilog content
        end
        
        BBR->>BBR: getOutputFile(extmodule)
        BBR->>BBR: Create AnnotationInfo
        BBR->>BBR: Track in filenameToAnnotationInfo
        BBR->>Emit: Create emit.file and emit.verbatim
        BBR->>Annos: Update module with output_file attr
    end
    
    BBR->>Circuit: Modified circuit with Emit ops
```

**BlackBoxReader Pass Execution Sequence**

This sequence shows the complete flow from circuit processing through file emission.

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:116-300]()

## Special Handling for Coverage and Testbench Files

The system provides special directory handling for verification-related files:

```mermaid
flowchart TD
    ExtModule["FExtModuleOp"] --> CheckAnno{"Has internalVerifBlackBoxAnno?"}
    
    CheckAnno -->|Yes| SetCover["isCover = true"]
    CheckAnno -->|No| SetNormal["isCover = false"]
    
    SetCover --> CheckCoverDir{"coverDir set?"}
    CheckCoverDir -->|Yes| UseCoverDir["Use coverDir for output"]
    CheckCoverDir -->|No| UseFallback["Use targetDir"]
    
    SetNormal --> NormalFlow["Normal directory resolution"]
    
    UseCoverDir --> MarkExclude["Set excludeFromFilelist = true"]
    UseFallback --> NormalFlow
    
    MarkExclude --> Result["Files in coverage directory excluded from filelist"]
```

**Coverage File Handling**

Coverage-related black boxes are:
- Placed in the `coverDir` when specified
- Excluded from filelists to prevent synthesis tools from processing them
- Identified by the `internalVerifBlackBoxAnno` annotation

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:192-200](), [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:351-400]()

## Grand Central Integration

The Grand Central pass also manages output directories for generated interface files:

[lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:705-710]()

When `ExtractGrandCentralAnnotation` is present:
- The `directory` field specifies where to place generated SystemVerilog interfaces
- The companion module's `output_file` attribute is set accordingly
- This integrates with the same `hw::OutputFileAttr` infrastructure used by BlackBoxReader

Sources: [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:527-537](), [lib/Dialect/FIRRTL/Transforms/GrandCentral.cpp:705-710]()

## Summary

The black box and output directory management system provides:

1. **Annotation-driven black box sourcing** - Supports both inline Verilog and external file references
2. **Intelligent directory placement** - Uses hierarchy analysis to place files appropriately (DUT vs. testbench)
3. **File deduplication** - Ensures each unique file is emitted once, computing LCA for shared files
4. **Integration with Emit dialect** - Creates proper file emission operations for Verilog export
5. **Special handling** - Supports coverage files and testbench-specific directories

This infrastructure ensures that external module implementations are properly associated with their declarations and placed in appropriate output locations during Verilog generation.

Sources: [lib/Dialect/FIRRTL/Transforms/BlackBoxReader.cpp:1-450](), [lib/Dialect/FIRRTL/Transforms/AssignOutputDirs.cpp:1-150]()

---

# Page: Core Hardware Dialects

# Core Hardware Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/Comb/RationaleComb.md](docs/Dialects/Comb/RationaleComb.md)
- [docs/VerilogGeneration.md](docs/VerilogGeneration.md)
- [include/circt/Dialect/Comb/Comb.td](include/circt/Dialect/Comb/Comb.td)
- [include/circt/Dialect/Comb/CombOps.h](include/circt/Dialect/Comb/CombOps.h)
- [include/circt/Dialect/Comb/Combinational.td](include/circt/Dialect/Comb/Combinational.td)
- [include/circt/Dialect/HW/HW.td](include/circt/Dialect/HW/HW.td)
- [include/circt/Dialect/HW/HWAggregates.td](include/circt/Dialect/HW/HWAggregates.td)
- [include/circt/Dialect/HW/HWAttributesNaming.td](include/circt/Dialect/HW/HWAttributesNaming.td)
- [include/circt/Dialect/HW/HWMiscOps.td](include/circt/Dialect/HW/HWMiscOps.td)
- [include/circt/Dialect/HW/HWOpInterfaces.h](include/circt/Dialect/HW/HWOpInterfaces.h)
- [include/circt/Dialect/HW/HWOpInterfaces.td](include/circt/Dialect/HW/HWOpInterfaces.td)
- [include/circt/Dialect/HW/HWOps.h](include/circt/Dialect/HW/HWOps.h)
- [include/circt/Dialect/HW/HWOps.td](include/circt/Dialect/HW/HWOps.td)
- [include/circt/Dialect/HW/HWStructure.td](include/circt/Dialect/HW/HWStructure.td)
- [include/circt/Dialect/HW/HWTypeDecls.td](include/circt/Dialect/HW/HWTypeDecls.td)
- [include/circt/Dialect/HW/HWTypes.h](include/circt/Dialect/HW/HWTypes.h)
- [include/circt/Dialect/HW/HWTypes.td](include/circt/Dialect/HW/HWTypes.td)
- [include/circt/Dialect/HW/HWTypesImpl.td](include/circt/Dialect/HW/HWTypesImpl.td)
- [include/circt/Dialect/SV/SV.td](include/circt/Dialect/SV/SV.td)
- [include/circt/Dialect/SV/SVExpressions.td](include/circt/Dialect/SV/SVExpressions.td)
- [include/circt/Dialect/SV/SVInOutOps.td](include/circt/Dialect/SV/SVInOutOps.td)
- [include/circt/Dialect/SV/SVOps.h](include/circt/Dialect/SV/SVOps.h)
- [include/circt/Dialect/SV/SVStatements.td](include/circt/Dialect/SV/SVStatements.td)
- [include/circt/Dialect/SV/SVTypeDecl.td](include/circt/Dialect/SV/SVTypeDecl.td)
- [include/circt/Dialect/SV/SVTypes.td](include/circt/Dialect/SV/SVTypes.td)
- [include/circt/Dialect/SV/SVVisitors.h](include/circt/Dialect/SV/SVVisitors.h)
- [include/circt/Support/BackedgeBuilder.h](include/circt/Support/BackedgeBuilder.h)
- [include/circt/Support/LoweringOptions.h](include/circt/Support/LoweringOptions.h)
- [include/circt/Support/LoweringOptionsParser.h](include/circt/Support/LoweringOptionsParser.h)
- [lib/Bindings/Python/dialects/sv.py](lib/Bindings/Python/dialects/sv.py)
- [lib/Conversion/CalyxToHW/CalyxToHW.cpp](lib/Conversion/CalyxToHW/CalyxToHW.cpp)
- [lib/Conversion/ExportVerilog/ExportVerilog.cpp](lib/Conversion/ExportVerilog/ExportVerilog.cpp)
- [lib/Conversion/ExportVerilog/PrepareForEmission.cpp](lib/Conversion/ExportVerilog/PrepareForEmission.cpp)
- [lib/Conversion/ExportVerilog/PruneZeroValuedLogic.cpp](lib/Conversion/ExportVerilog/PruneZeroValuedLogic.cpp)
- [lib/Dialect/Comb/CombFolds.cpp](lib/Dialect/Comb/CombFolds.cpp)
- [lib/Dialect/Comb/CombOps.cpp](lib/Dialect/Comb/CombOps.cpp)
- [lib/Dialect/HW/HWOpInterfaces.cpp](lib/Dialect/HW/HWOpInterfaces.cpp)
- [lib/Dialect/HW/HWOps.cpp](lib/Dialect/HW/HWOps.cpp)
- [lib/Dialect/HW/HWTypes.cpp](lib/Dialect/HW/HWTypes.cpp)
- [lib/Dialect/SV/CMakeLists.txt](lib/Dialect/SV/CMakeLists.txt)
- [lib/Dialect/SV/SVOps.cpp](lib/Dialect/SV/SVOps.cpp)
- [lib/Support/BackedgeBuilder.cpp](lib/Support/BackedgeBuilder.cpp)
- [lib/Support/LoweringOptions.cpp](lib/Support/LoweringOptions.cpp)
- [test/Conversion/CalyxToHW/basic.mlir](test/Conversion/CalyxToHW/basic.mlir)
- [test/Conversion/CalyxToHW/primitives.mlir](test/Conversion/CalyxToHW/primitives.mlir)
- [test/Conversion/ExportVerilog/disallow-local-vars.mlir](test/Conversion/ExportVerilog/disallow-local-vars.mlir)
- [test/Conversion/ExportVerilog/hw-dialect.mlir](test/Conversion/ExportVerilog/hw-dialect.mlir)
- [test/Conversion/ExportVerilog/hw-typedecls.mlir](test/Conversion/ExportVerilog/hw-typedecls.mlir)
- [test/Conversion/ExportVerilog/misc-lowering-opts.mlir](test/Conversion/ExportVerilog/misc-lowering-opts.mlir)
- [test/Conversion/ExportVerilog/name-legalize.mlir](test/Conversion/ExportVerilog/name-legalize.mlir)
- [test/Conversion/ExportVerilog/prepare-for-emission.mlir](test/Conversion/ExportVerilog/prepare-for-emission.mlir)
- [test/Conversion/ExportVerilog/pruning.mlir](test/Conversion/ExportVerilog/pruning.mlir)
- [test/Conversion/ExportVerilog/sv-dialect.mlir](test/Conversion/ExportVerilog/sv-dialect.mlir)
- [test/Conversion/ExportVerilog/sv-interfaces.mlir](test/Conversion/ExportVerilog/sv-interfaces.mlir)
- [test/Conversion/ExportVerilog/verilog-basic.mlir](test/Conversion/ExportVerilog/verilog-basic.mlir)
- [test/Dialect/Calyx/emit-comb-component.mlir](test/Dialect/Calyx/emit-comb-component.mlir)
- [test/Dialect/Calyx/emit-custom-primitives.mlir](test/Dialect/Calyx/emit-custom-primitives.mlir)
- [test/Dialect/Calyx/emit-static.mlir](test/Dialect/Calyx/emit-static.mlir)
- [test/Dialect/Comb/basic.mlir](test/Dialect/Comb/basic.mlir)
- [test/Dialect/Comb/canonicalization.mlir](test/Dialect/Comb/canonicalization.mlir)
- [test/Dialect/Comb/errors.mlir](test/Dialect/Comb/errors.mlir)
- [test/Dialect/HW/basic.mlir](test/Dialect/HW/basic.mlir)
- [test/Dialect/HW/canonicalization.mlir](test/Dialect/HW/canonicalization.mlir)
- [test/Dialect/HW/errors.mlir](test/Dialect/HW/errors.mlir)
- [test/Dialect/HW/typedecls.mlir](test/Dialect/HW/typedecls.mlir)
- [test/Dialect/SV/basic.mlir](test/Dialect/SV/basic.mlir)
- [test/Dialect/SV/errors.mlir](test/Dialect/SV/errors.mlir)
- [test/firtool/firtool.fir](test/firtool/firtool.fir)
- [test/firtool/style.fir](test/firtool/style.fir)

</details>



## Purpose and Scope

This page provides an overview of the four core hardware dialects that form the mid-level intermediate representation in CIRCT: **HW**, **Comb**, **Seq**, and **SV**. These dialects represent hardware structures and operations at an abstraction level suitable for synthesis and optimization, positioned between high-level frontend IRs (like FIRRTL) and final output formats (like Verilog). For information about FIRRTL dialect operations, see [FIRRTL Operations and Types](#2.2). For details about Verilog emission, see [Verilog Export System](#5.1).

This page covers the role of each dialect, their relationships, and how they work together. Detailed documentation for each dialect is provided in the following subpages:
- [HW Dialect](#4.1) - Structural hardware elements (modules, instances, aggregates)
- [Comb Dialect](#4.2) - Combinational logic operations (arithmetic, bitwise, comparison)
- [SV Dialect](#4.3) - SystemVerilog constructs (procedural blocks, interfaces, assertions)
- [Seq Dialect](#4.4) - Sequential logic (registers, clock domains, memories)

**Sources:** [lib/Conversion/ExportVerilog/ExportVerilog.cpp:1-69](), [lib/Dialect/HW/HWOps.cpp:1-67](), [include/circt/Dialect/HW/HWStructure.td:1-28]()

## Dialect Architecture Overview

The core hardware dialects provide a layered representation where each dialect has a specific responsibility. The following diagram shows the four dialects and their primary operation classes:

```mermaid
graph TB
    subgraph "Structural: HW Dialect"
        HWModuleOp["hw::HWModuleOp<br/>Module definition"]
        InstanceOp["hw::InstanceOp<br/>Module instantiation"]
        OutputOp["hw::OutputOp<br/>Module outputs"]
        ArrayCreateOp["hw::ArrayCreateOp<br/>Aggregate creation"]
        StructExtractOp["hw::StructExtractOp<br/>Field access"]
    end
    
    subgraph "Combinational: Comb Dialect"
        AddOp["comb::AddOp<br/>Addition"]
        AndOp["comb::AndOp<br/>Bitwise AND"]
        MuxOp["comb::MuxOp<br/>Multiplexer"]
        ICmpOp["comb::ICmpOp<br/>Comparison"]
        ExtractOp["comb::ExtractOp<br/>Bit extraction"]
        ConcatOp["comb::ConcatOp<br/>Concatenation"]
    end
    
    subgraph "Sequential: Seq Dialect"
        CompRegOp["seq::CompRegOp<br/>Clocked register"]
        FirRegOp["seq::FirRegOp<br/>FIRRTL-style register"]
        FirMemOp["seq::FirMemOp<br/>Memory"]
        ClockGateOp["seq::ClockGateOp<br/>Clock gating"]
    end
    
    subgraph "SystemVerilog: SV Dialect"
        AlwaysOp["sv::AlwaysOp<br/>Always block"]
        AlwaysFFOp["sv::AlwaysFFOp<br/>Always_ff block"]
        WireOp["sv::WireOp<br/>Wire declaration"]
        RegOp["sv::RegOp<br/>Reg declaration"]
        InterfaceOp["sv::InterfaceOp<br/>Interface definition"]
        AssignOp["sv::AssignOp<br/>Continuous assign"]
    end
    
    HWModuleOp -->|contains| AddOp
    HWModuleOp -->|contains| CompRegOp
    HWModuleOp -->|contains| AlwaysOp
    AddOp -->|used in| MuxOp
    CompRegOp -->|lowered to| RegOp
    AlwaysFFOp -->|contains| AssignOp
```

**Diagram: Core Hardware Dialect Operation Classes**

**Sources:** [include/circt/Dialect/HW/HWStructure.td:114-238](), [include/circt/Dialect/Comb/Combinational.td:1-300](), [include/circt/Dialect/Seq/Seq.td:1-200](), [include/circt/Dialect/SV/SVStatements.td:1-400]()

## Dialect Layering and Abstraction Levels

The core hardware dialects form a mid-level representation (Layer 3) positioned between frontend IRs and output formats. The following diagram illustrates the compilation flow through these dialects:

```mermaid
graph TB
    subgraph "Layer 4: Frontend IRs"
        FIRRTL["firrtl::CircuitOp<br/>firrtl::FModuleOp"]
        Moore["moore::SVModuleOp<br/>moore::ProcedureOp"]
        Calyx["calyx::ComponentOp<br/>calyx::GroupOp"]
    end
    
    subgraph "Layer 3: Core Hardware Dialects"
        HW_L3["hw::HWModuleOp<br/>hw::InstanceOp<br/>hw::OutputOp"]
        Comb_L3["comb::AddOp<br/>comb::MuxOp<br/>comb::ExtractOp"]
        Seq_L3["seq::CompRegOp<br/>seq::FirRegOp<br/>seq::FirMemOp"]
        SV_L3["sv::AlwaysOp<br/>sv::WireOp<br/>sv::InterfaceOp"]
    end
    
    subgraph "Layer 2: Preparation"
        PrepareForEmission["PrepareForEmission pass<br/>Wire spilling<br/>Legalization"]
    end
    
    subgraph "Layer 1: Output"
        ExportVerilog["ExportVerilog pass<br/>Parallel emission"]
        Verilog["SystemVerilog .sv files"]
    end
    
    FIRRTL -->|LowerFIRRTLToHW| HW_L3
    FIRRTL -->|LowerFIRRTLToHW| Comb_L3
    FIRRTL -->|LowerFIRRTLToHW| Seq_L3
    
    Moore -->|MooreToCore| HW_L3
    Moore -->|MooreToCore| Comb_L3
    
    Calyx -->|CalyxToHW| HW_L3
    
    HW_L3 --> PrepareForEmission
    Comb_L3 --> PrepareForEmission
    Seq_L3 --> PrepareForEmission
    SV_L3 --> PrepareForEmission
    
    PrepareForEmission --> ExportVerilog
    ExportVerilog --> Verilog
```

**Diagram: Dialect Layering and Compilation Flow**

The **Layer 3 core dialects** (HW, Comb, Seq, SV) provide a unified representation suitable for both synthesis and Verilog emission. High-level dialects (FIRRTL, Moore, Calyx) lower to these core dialects, which then pass through preparation (`PrepareForEmission`) before parallel emission to SystemVerilog.

**Sources:** [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1-100](), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:1-50](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:1-100]()

## Type System Integration

All four core dialects share and extend a common type system centered around the HW dialect's types. The following table shows the types defined by each dialect:

| Dialect | Type Classes | Description | Example |
|---------|-------------|-------------|---------|
| **HW** | `hw.IntegerType` | Standard signless integers | `i32`, `i1` |
| | `hw.ArrayType` | Packed arrays | `!hw.array<8xi4>` |
| | `hw.StructType` | Packed structures | `!hw.struct<a: i1, b: i4>` |
| | `hw.EnumType` | Enumerations | `!hw.enum<A, B, C>` |
| | `hw.UnionType` | Tagged unions | `!hw.union<a: i8, b: i16>` |
| | `hw.InOutType` | References to wires/regs | `!hw.inout<i32>` |
| | `hw.UnpackedArrayType` | Unpacked arrays | `!hw.uarray<10xi8>` |
| | `hw.TypeAliasType` | Named type aliases | `!hw.typealias<@MyType>` |
| **Comb** | _(uses HW types)_ | All operations use HW types | — |
| **SV** | `sv.InterfaceType` | SystemVerilog interfaces | `!sv.interface<@MyIntf>` |
| | `sv.ModportType` | Interface modports | `!sv.modport<@MyModport>` |
| | `sv.UnpackedOpenArrayType` | Open arrays | `!sv.uarray<i8>` |
| **Seq** | _(uses HW types)_ | All operations use HW types | — |

The type system is defined primarily in [lib/Dialect/HW/HWTypes.cpp:1-74]() with key type definitions in [include/circt/Dialect/HW/HWTypesImpl.td:1-30](). The type canonicalization function `getCanonicalType()` unwraps `TypeAliasType` to get the underlying type.

**Sources:** [lib/Dialect/HW/HWTypes.cpp:49-71](), [include/circt/Dialect/HW/HWTypes.td:1-100](), [include/circt/Dialect/SV/SVTypes.td:1-50]()

## HW Dialect: Structural Hardware

The **HW dialect** provides the structural foundation for hardware designs through modules, instances, and hierarchical organization. It defines the module-level interface that other dialects operate within.

### Key Operations

```mermaid
graph LR
    HWModuleOp["hw.module<br/>HWModuleOp"]
    InstanceOp["hw.instance<br/>InstanceOp"]
    OutputOp["hw.output<br/>OutputOp"]
    ConstantOp["hw.constant<br/>ConstantOp"]
    WireOp["hw.wire<br/>WireOp"]
    
    HWModuleOp -->|"contains"| InstanceOp
    HWModuleOp -->|"terminates with"| OutputOp
    HWModuleOp -->|"contains"| ConstantOp
    HWModuleOp -->|"contains"| WireOp
```

**Diagram: HW Dialect Structural Operations**

Key operation classes:
- `hw::HWModuleOp` - Defines a hardware module with ports [lib/Dialect/HW/HWOps.cpp:519-780]()
- `hw::InstanceOp` - Instantiates a module [lib/Dialect/HW/HWOps.cpp:1150-1350]()
- `hw::OutputOp` - Terminates module with output values [lib/Dialect/HW/HWOps.cpp:900-950]()
- `hw::ConstantOp` - Constant values [lib/Dialect/HW/HWOps.cpp:267-344]()
- `hw::WireOp` - Named wire with optional symbol [lib/Dialect/HW/HWOps.cpp:347-401]()

### Aggregate Operations

HW provides operations for creating and manipulating aggregate types:

| Operation | Class | Description |
|-----------|-------|-------------|
| `hw.array_create` | `hw::ArrayCreateOp` | Create array from elements |
| `hw.array_get` | `hw::ArrayGetOp` | Extract element from array |
| `hw.array_slice` | `hw::ArraySliceOp` | Extract subarray |
| `hw.array_concat` | `hw::ArrayConcatOp` | Concatenate arrays |
| `hw.struct_create` | `hw::StructCreateOp` | Create struct from fields |
| `hw.struct_extract` | `hw::StructExtractOp` | Extract struct field |
| `hw.struct_inject` | `hw::StructInjectOp` | Update struct field |

These operations are defined in [include/circt/Dialect/HW/HWAggregates.td:1-200]() and implemented in [lib/Dialect/HW/HWOps.cpp:1500-2200]().

**Sources:** [lib/Dialect/HW/HWOps.cpp:267-900](), [include/circt/Dialect/HW/HWStructure.td:114-238](), [include/circt/Dialect/HW/HWAggregates.td:1-50]()

## Comb Dialect: Combinational Logic

The **Comb dialect** provides pure combinational operations with no implicit state or side effects. All operations are marked with the `Pure` trait, indicating they have no memory effects.

### Operation Categories

```mermaid
graph TB
    subgraph "Arithmetic Operations"
        Add["comb.add<br/>AddOp"]
        Sub["comb.sub<br/>SubOp"]
        Mul["comb.mul<br/>MulOp"]
        DivU["comb.divu<br/>DivUOp"]
        DivS["comb.divs<br/>DivSOp"]
    end
    
    subgraph "Bitwise Operations"
        And["comb.and<br/>AndOp"]
        Or["comb.or<br/>OrOp"]
        Xor["comb.xor<br/>XorOp"]
    end
    
    subgraph "Comparison Operations"
        ICmp["comb.icmp<br/>ICmpOp<br/>eq, ne, slt, ult..."]
    end
    
    subgraph "Bit Manipulation"
        Extract["comb.extract<br/>ExtractOp"]
        Concat["comb.concat<br/>ConcatOp"]
        Replicate["comb.replicate<br/>ReplicateOp"]
    end
    
    subgraph "Selection Operations"
        Mux["comb.mux<br/>MuxOp"]
    end
    
    subgraph "Shift Operations"
        Shl["comb.shl<br/>ShlOp"]
        ShrU["comb.shru<br/>ShrUOp"]
        ShrS["comb.shrs<br/>ShrSOp"]
    end
```

**Diagram: Comb Dialect Operation Categories**

### Example Operation Usage

From [test/Dialect/Comb/canonicalization.mlir:1-100]():

```mlir
%c1 = hw.constant 1 : i4
%c2 = hw.constant 2 : i4
%add = comb.add %a, %c1, %c2 : i4        // Variadic addition
%and = comb.and %a, %b, %c : i4          // Variadic AND
%mux = comb.mux %cond, %true_val, %false_val : i4
%extract = comb.extract %value from 2 : (i8) -> i4
%concat = comb.concat %high, %low : i4, i4
```

### Canonicalization and Folding

Comb operations implement extensive canonicalization patterns in [lib/Dialect/Comb/CombFolds.cpp:1-1200](). Key optimizations include:

- **Constant folding** - `constFoldBinaryOp()` at [lib/Dialect/Comb/CombFolds.cpp:311-321]()
- **Operation flattening** - `tryFlatteningOperands()` at [lib/Dialect/Comb/CombFolds.cpp:108-181]()
- **Width narrowing** - `narrowOperationWidth()` at [lib/Dialect/Comb/CombFolds.cpp:216-258]()
- **Identity elimination** - Removing operations like `x & -1` or `x | 0`
- **Algebraic simplification** - Transforming `x ^ x` to `0`, etc.

**Sources:** [include/circt/Dialect/Comb/Combinational.td:1-300](), [lib/Dialect/Comb/CombFolds.cpp:1-1200](), [lib/Dialect/Comb/CombOps.cpp:1-500]()

## SV Dialect: SystemVerilog Constructs

The **SV dialect** provides SystemVerilog-specific operations that don't fit into the pure combinational or structural model. This includes procedural blocks, state elements, and simulation constructs.

### Procedural Blocks

```mermaid
graph TB
    subgraph "Procedural Operations"
        Always["sv.always<br/>AlwaysOp<br/>posedge/negedge"]
        AlwaysFF["sv.alwaysff<br/>AlwaysFFOp<br/>with reset"]
        Initial["sv.initial<br/>InitialOp"]
        AlwaysComb["sv.alwayscomb<br/>AlwaysCombOp"]
    end
    
    subgraph "State Elements"
        Wire["sv.wire<br/>WireOp"]
        Reg["sv.reg<br/>RegOp"]
        Logic["sv.logic<br/>LogicOp"]
    end
    
    subgraph "Control Flow"
        If["sv.if<br/>IfOp"]
        IfDef["sv.ifdef<br/>IfDefOp"]
        IfDefProc["sv.ifdef.procedural<br/>IfDefProceduralOp"]
    end
    
    Always -->|"contains"| If
    AlwaysFF -->|"contains"| If
    Initial -->|"contains"| If
```

**Diagram: SV Dialect Procedural Structure**

### Assignment Operations

The SV dialect provides multiple assignment types reflecting SystemVerilog semantics:

| Operation | Class | Context | Description |
|-----------|-------|---------|-------------|
| `sv.assign` | `sv::AssignOp` | Non-procedural | Continuous assignment |
| `sv.bpassign` | `sv::BPAssignOp` | Procedural (blocking) | Blocking assignment `=` |
| `sv.passign` | `sv::PAssignOp` | Procedural (non-blocking) | Non-blocking `<=` |
| `sv.force` | `sv::ForceOp` | Procedural | Force wire value |
| `sv.release` | `sv::ReleaseOp` | Procedural | Release forced wire |

Defined in [include/circt/Dialect/SV/SVInOutOps.td:1-300]() and implemented in [lib/Dialect/SV/SVOps.cpp:1-1000]().

### Interface System

SV provides operations for SystemVerilog interfaces:

```mlir
sv.interface @MyInterface {
  sv.interface.signal @data : i32
  sv.interface.signal @valid : i1
  sv.interface.modport @source (output "data", output "valid")
  sv.interface.modport @sink (input "data", input "valid")
}
```

Operations include:
- `sv.interface` - Defines interface [lib/Dialect/SV/SVOps.cpp:1200-1400]()
- `sv.interface.signal` - Declares signal in interface
- `sv.interface.modport` - Defines modport
- `sv.modport.get` - Access modport from interface instance

### Macro System

```mlir
sv.macro.decl @SYNTHESIS
sv.macro.ref @RESET_RANDOM
sv.ifdef @SYNTHESIS { /* synthesis code */ }
%val = sv.macro.ref.expr @PRINTF_COND_() : () -> i1
```

Macro operations include:
- `sv.macro.decl` - Declares a macro identifier [lib/Dialect/SV/SVOps.cpp:199-238]()
- `sv.macro.ref` - References a macro (statement context)
- `sv.macro.ref.expr` - References a macro (expression context) [lib/Dialect/SV/SVOps.cpp:143-175]()
- `sv.ifdef` / `sv.ifdef.procedural` - Conditional compilation

**Sources:** [include/circt/Dialect/SV/SVStatements.td:1-400](), [include/circt/Dialect/SV/SVInOutOps.td:1-300](), [include/circt/Dialect/SV/SVExpressions.td:1-300](), [lib/Dialect/SV/SVOps.cpp:1-2000]()

## Seq Dialect: Sequential Logic

The **Seq dialect** provides operations for sequential elements including registers, memories, and clock manipulation. It represents clocked storage elements and abstracts away specific implementation details of how state is stored.

### Register Operations

The Seq dialect provides multiple register operation types to represent different register semantics:

```mermaid
graph TB
    subgraph "Register Types"
        CompRegOp["seq::CompRegOp<br/>Composable register<br/>Optional reset, name, enable"]
        FirRegOp["seq::FirRegOp<br/>FIRRTL-style register<br/>From firrtl.reg lowering"]
        CompRegClockEnabledOp["seq::CompRegClockEnabledOp<br/>Clock-enabled register<br/>Explicit clock enable"]
    end
    
    subgraph "Clock Operations"
        ClockGateOp["seq::ClockGateOp<br/>Conditional clock<br/>Gate enable signal"]
        ClockMuxOp["seq::ClockMuxOp<br/>Clock multiplexer<br/>Select between clocks"]
        ClockDividerOp["seq::ClockDividerOp<br/>Clock divider<br/>Divide by power of 2"]
    end
    
    subgraph "Memory Operations"
        FirMemOp["seq::FirMemOp<br/>FIRRTL memory<br/>Multiple read/write ports"]
        ReadPortOp["seq::ReadPortOp<br/>Memory read port"]
        WritePortOp["seq::WritePortOp<br/>Memory write port"]
    end
    
    CompRegOp -->|"uses"| ClockGateOp
    CompRegClockEnabledOp -->|"uses"| ClockGateOp
    FirMemOp -->|"contains"| ReadPortOp
    FirMemOp -->|"contains"| WritePortOp
```

**Diagram: Seq Dialect Operation Structure**

### Register Example

From [test/Dialect/Seq/basic.mlir:1-100]():

```mlir
// Basic register with reset
%reg1 = seq.compreg %input, %clock reset %reset, %resetValue : i32

// Register with symbolic reset
%reg2 = seq.compreg sym @myreg %input, %clock 
  reset %reset, %resetValue : i32

// Clock-enabled register
%gated_clock = seq.clock_gate %clock, %enable
%reg3 = seq.compreg %input, %gated_clock : i32
```

### Memory Operations

Seq provides `seq::FirMemOp` for representing memories with multiple read and write ports:

```mlir
%mem = seq.firmem 0, 1, 0, 1 
  {depth = 1024 : i64, name = "memory", readLatency = 1 : i32, 
   writeLatency = 1 : i32} : 
  <8 x 32, i1, i1, i1, i1>
```

Memory operations are lowered from FIRRTL memory constructs and maintain port-level semantics for read/write behavior.

### Clock Manipulation

Clock manipulation operations enable power-aware design:

| Operation | Class | Description |
|-----------|-------|-------------|
| `seq.clock_gate` | `seq::ClockGateOp` | Gate clock with enable signal |
| `seq.clock_mux` | `seq::ClockMuxOp` | Multiplex between clock sources |
| `seq.clock_div` | `seq::ClockDividerOp` | Divide clock by power of 2 |

**Sources:** [include/circt/Dialect/Seq/Seq.td:1-400](), [lib/Dialect/Seq/SeqOps.cpp:1-800](), [test/Dialect/Seq/basic.mlir:1-200]()

## Dialect Integration and Compilation Flow

The four core dialects work together throughout the compilation pipeline. The following diagram shows how operations from different dialects combine in a typical module:

```mermaid
graph TB
    Module["hw::HWModuleOp<br/>@Example"]
    
    subgraph "Combinational: comb::"
        AddOp["AddOp<br/>%sum = comb.add"]
        MuxOp["MuxOp<br/>%sel = comb.mux"]
        ExtractOp["ExtractOp<br/>%bit = comb.extract"]
    end
    
    subgraph "Sequential: seq::"
        CompRegOp["CompRegOp<br/>%reg = seq.compreg"]
        ClockGateOp["ClockGateOp<br/>%gclk = seq.clock_gate"]
    end
    
    subgraph "SystemVerilog: sv::"
        WireOp["WireOp<br/>%w = sv.wire"]
        AlwaysFFOp["AlwaysFFOp<br/>sv.alwaysff"]
        BPAssignOp["BPAssignOp<br/>sv.bpassign"]
    end
    
    subgraph "Structural: hw::"
        InstanceOp["InstanceOp<br/>hw.instance"]
        OutputOp["OutputOp<br/>hw.output"]
    end
    
    Module --> WireOp
    Module --> CompRegOp
    Module --> AlwaysFFOp
    Module --> InstanceOp
    Module --> OutputOp
    
    AlwaysFFOp --> MuxOp
    AlwaysFFOp --> BPAssignOp
    MuxOp --> AddOp
    MuxOp --> ExtractOp
    CompRegOp --> ClockGateOp
```

**Diagram: Multi-Dialect Module Composition**

### Verilog Emission Pipeline

The emission to SystemVerilog occurs in two phases implemented in separate passes:

```mermaid
graph LR
    subgraph "Phase 1: PrepareForEmission"
        Input["Core Dialect IR<br/>hw, comb, seq, sv"]
        WireSpilling["Wire Spilling<br/>lowerUsersToTemporaryWire()"]
        Legalization["Legalization<br/>lowerInstanceResults()<br/>spillWiresForInstanceInputs()"]
        Lowering["Operation Lowering<br/>lowerFullyAssociativeOp()"]
        Prepared["Prepared IR<br/>Legal for emission"]
        
        Input --> WireSpilling
        WireSpilling --> Legalization
        Legalization --> Lowering
        Lowering --> Prepared
    end
    
    subgraph "Phase 2: ExportVerilog"
        Prepared2["Prepared IR"]
        ModuleEmit["Module Emission<br/>ModuleEmitter class"]
        StmtEmit["Statement Emission<br/>StmtEmitter class"]
        ExprEmit["Expression Emission<br/>ExprEmitter class"]
        Verilog["SystemVerilog .sv"]
        
        Prepared2 --> ModuleEmit
        ModuleEmit --> StmtEmit
        StmtEmit --> ExprEmit
        ExprEmit --> Verilog
    end
    
    Prepared -.->|parallel emission| Prepared2
```

**Diagram: Two-Phase Verilog Emission**

**Phase 1: PrepareForEmission** [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:1-600]()

This phase mutates the IR to ensure it is legal for emission:

- **Wire spilling** - `lowerUsersToTemporaryWire()` creates wires for operations that cannot be inlined [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:224-306]()
- **Instance legalization** - `lowerInstanceResults()` and `spillWiresForInstanceInputs()` ensure instance ports connect properly [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:83-195]()
- **Operation lowering** - `lowerFullyAssociativeOp()` breaks up variadic operations into binary trees [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:385-418]()

**Phase 2: ExportVerilog** [lib/Conversion/ExportVerilog/ExportVerilog.cpp:1-12000]()

This phase emits Verilog in parallel without modifying IR:

- **Module emission** - `ModuleEmitter` class handles `hw::HWModuleOp` to Verilog module
- **Statement emission** - `StmtEmitter` class for procedural SV ops and instances
- **Expression emission** - `ExprEmitter` class uses visitor pattern for Comb operations [lib/Conversion/ExportVerilog/ExportVerilog.cpp:2000-4000]()

The `isVerilogExpression()` predicate [lib/Conversion/ExportVerilog/ExportVerilog.cpp:250-266]() classifies operations as expressions (can be inlined) versus statements (require separate emission).

**Sources:** [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:1-600](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:1-1000](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:250-900]()

## Key Design Principles

### Separation of Concerns

The four dialects maintain clear boundaries:

- **HW**: Structure and hierarchy only (modules, instances, aggregates)
- **Comb**: Pure combinational logic with no side effects (marked `Pure`)
- **Seq**: Sequential state elements (registers, memories, clocks)
- **SV**: Procedural blocks and SystemVerilog-specific constructs

This separation is enforced through operation traits:
- `ProceduralOp` trait - Must be in procedural context [include/circt/Dialect/SV/SVOps.td:1-50]()
- `NonProceduralOp` trait - Must be in non-procedural context  
- `Pure` trait - No memory effects (all Comb ops)
- Region kinds - `Graph` region for HW modules, `ProceduralRegion` for SV always blocks

### Type System Sharing

All dialects share HW dialect types through the `getCanonicalType()` mechanism [lib/Dialect/HW/HWTypes.cpp:49-56](). This allows operations from different dialects to interoperate seamlessly while maintaining type safety.

### Optimization Infrastructure

Each dialect implements two-level optimization:

1. **Folding** - `fold()` methods for constant evaluation [lib/Dialect/Comb/CombFolds.cpp:264-303]()
2. **Canonicalization** - Pattern-based transformations [lib/Dialect/Comb/CombFolds.cpp:586-683]()

The `isCombinational()` predicate [lib/Dialect/HW/HWOps.cpp:59-67]() identifies which operations are purely combinational. Sequential operations like `seq::CompRegOp` and procedural operations like `sv::AlwaysOp` return false for this predicate.

### Verification

Operations use MLIR's verification infrastructure:
- `LogicalResult verify()` methods for operation-specific checks
- `verifyInProceduralRegion()` / `verifyInNonProceduralRegion()` helpers [lib/Dialect/SV/SVOps.cpp:58-70]()
- Type compatibility checks via `hw::type_isa<>()` and `hw::type_dyn_cast<>()` helpers

**Sources:** [lib/Dialect/HW/HWOps.cpp:59-67](), [lib/Dialect/Comb/CombFolds.cpp:1-300](), [lib/Dialect/SV/SVOps.cpp:58-70](), [include/circt/Dialect/HW/HWTypes.td:1-100]()

---

# Page: HW Dialect - Structural Hardware

# HW Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Dialect/HW/HW.td](include/circt/Dialect/HW/HW.td)
- [include/circt/Dialect/HW/HWAggregates.td](include/circt/Dialect/HW/HWAggregates.td)
- [include/circt/Dialect/HW/HWAttributesNaming.td](include/circt/Dialect/HW/HWAttributesNaming.td)
- [include/circt/Dialect/HW/HWMiscOps.td](include/circt/Dialect/HW/HWMiscOps.td)
- [include/circt/Dialect/HW/HWOpInterfaces.h](include/circt/Dialect/HW/HWOpInterfaces.h)
- [include/circt/Dialect/HW/HWOpInterfaces.td](include/circt/Dialect/HW/HWOpInterfaces.td)
- [include/circt/Dialect/HW/HWOps.h](include/circt/Dialect/HW/HWOps.h)
- [include/circt/Dialect/HW/HWOps.td](include/circt/Dialect/HW/HWOps.td)
- [include/circt/Dialect/HW/HWStructure.td](include/circt/Dialect/HW/HWStructure.td)
- [include/circt/Dialect/HW/HWTypeDecls.td](include/circt/Dialect/HW/HWTypeDecls.td)
- [include/circt/Dialect/HW/HWTypes.h](include/circt/Dialect/HW/HWTypes.h)
- [include/circt/Dialect/HW/HWTypes.td](include/circt/Dialect/HW/HWTypes.td)
- [include/circt/Dialect/HW/HWTypesImpl.td](include/circt/Dialect/HW/HWTypesImpl.td)
- [include/circt/Dialect/SV/SVTypes.td](include/circt/Dialect/SV/SVTypes.td)
- [include/circt/Support/BackedgeBuilder.h](include/circt/Support/BackedgeBuilder.h)
- [lib/Conversion/CalyxToHW/CalyxToHW.cpp](lib/Conversion/CalyxToHW/CalyxToHW.cpp)
- [lib/Dialect/HW/HWOpInterfaces.cpp](lib/Dialect/HW/HWOpInterfaces.cpp)
- [lib/Dialect/HW/HWOps.cpp](lib/Dialect/HW/HWOps.cpp)
- [lib/Dialect/HW/HWTypes.cpp](lib/Dialect/HW/HWTypes.cpp)
- [lib/Support/BackedgeBuilder.cpp](lib/Support/BackedgeBuilder.cpp)
- [test/Conversion/CalyxToHW/basic.mlir](test/Conversion/CalyxToHW/basic.mlir)
- [test/Conversion/CalyxToHW/primitives.mlir](test/Conversion/CalyxToHW/primitives.mlir)
- [test/Conversion/ExportVerilog/hw-typedecls.mlir](test/Conversion/ExportVerilog/hw-typedecls.mlir)
- [test/Dialect/Calyx/emit-comb-component.mlir](test/Dialect/Calyx/emit-comb-component.mlir)
- [test/Dialect/Calyx/emit-custom-primitives.mlir](test/Dialect/Calyx/emit-custom-primitives.mlir)
- [test/Dialect/Calyx/emit-static.mlir](test/Dialect/Calyx/emit-static.mlir)
- [test/Dialect/HW/basic.mlir](test/Dialect/HW/basic.mlir)
- [test/Dialect/HW/errors.mlir](test/Dialect/HW/errors.mlir)
- [test/Dialect/HW/typedecls.mlir](test/Dialect/HW/typedecls.mlir)

</details>



The HW (Hardware) Dialect is a core component of the CIRCT infrastructure that provides fundamental hardware abstraction primitives. It defines operations and types for representing hardware modules, structural components, and common hardware data types. This dialect serves as the foundation for hardware description in CIRCT, providing a base layer upon which other dialects can build.

For information about combinational operations (bitwise, arithmetic, etc.), see [Combinational Logic (Comb) Dialect](#3.2).
For SystemVerilog-specific functionality, see [SystemVerilog (SV) Dialect](#3.3).

## Core Abstractions and Purpose

The HW dialect implements several key abstractions for hardware design:

1. **Hardware Types**: Provides type primitives including structs, arrays, enums, and inout types
2. **Module System**: Defines operations for hardware modules, instances, and connectivity
3. **Instantiation Mechanisms**: Supports instantiating modules and connecting signals
4. **Type Declaration System**: Allows defining named types with type aliasing

The dialect focuses on structural aspects of hardware design rather than behavioral modeling, which is handled by other dialects in the CIRCT ecosystem.

Sources: [include/circt/Dialect/HW/HWTypes.h]()), [include/circt/Dialect/HW/HWTypes.td]()), [lib/Dialect/HW/HWTypes.cpp]())

## Relationship to Other Dialects

```mermaid
flowchart TD
    subgraph "Core Dialects"
        direction TB
        HW["HW Dialect\n(Module structure, types)"]
        Comb["Comb Dialect\n(Combinational logic)"]
        SV["SV Dialect\n(SystemVerilog constructs)"]
    end
    
    subgraph "Frontend Dialects"
        FIRRTL["FIRRTL Dialect"]
        Moore["Moore Dialect"]
    end
    
    subgraph "Backend Outputs"
        Verilog["Verilog Generation"]
        LLVM["LLVM IR"]
    end
    
    FIRRTL --> HW
    Moore --> HW
    
    HW <--> Comb
    HW <--> SV
    
    HW --> Verilog
    SV --> Verilog
    HW --> LLVM
```

The HW dialect provides the core abstractions that frontend formats (like FIRRTL) lower into, and that backend formats (like Verilog) are generated from. It works together with the Comb dialect (for combinational logic) and the SV dialect (for SystemVerilog-specific constructs).

Sources: [include/circt/Dialect/HW/HW.td]())

## Type System

The HW dialect provides a comprehensive type system for hardware representation:

```mermaid
classDiagram
    class Type {
        <<MLIR>>
    }
    
    class HWValueType {
        +getBitWidth(): int64_t
        +isHWValueType(): bool
    }
    
    class IntType {
        +getWidth(): Attribute
    }
    
    class ArrayType {
        +getElementType(): Type
        +getNumElements(): size_t
    }
    
    class StructType {
        +getElements(): ArrayRef<FieldInfo>
        +getFieldIndex(StringRef): Optional<uint32_t>
    }
    
    class UnionType {
        +getElements(): ArrayRef<FieldInfo>
        +getFieldIndex(StringRef): Optional<uint32_t>
    }
    
    class EnumType {
        +getFields(): ArrayAttr
        +getBitWidth(): size_t
    }
    
    class InOutType {
        +getElementType(): Type
    }
    
    class TypeAliasType {
        +getInnerType(): Type
        +getCanonicalType(): Type
        +getTypeDecl(): TypedeclOp
    }
    
    Type <|-- HWValueType
    HWValueType <|-- IntType
    HWValueType <|-- ArrayType
    HWValueType <|-- StructType
    HWValueType <|-- UnionType
    HWValueType <|-- EnumType
    Type <|-- InOutType
    Type <|-- TypeAliasType
```

### Type Catalog

| Type | Description | Example |
|------|-------------|---------|
| `IntType` | Parameterized integer types | `!hw.int<42>` |
| `ArrayType` | Fixed-sized arrays | `!hw.array<10xi8>` |
| `UnpackedArrayType` | SystemVerilog unpacked arrays | `!hw.uarray<10xi8>` |
| `StructType` | Structure of named fields | `!hw.struct<a: i1, b: i8>` |
| `UnionType` | Untagged unions | `!hw.union<a: i1, b: i8>` |
| `EnumType` | Enumeration of values | `!hw.enum<A, B, C>` |
| `InOutType` | Wire/connection semantics | `!hw.inout<i32>` |
| `TypeAliasType` | Named type references | `!hw.typealias<@scope::@type, i8>` |

The type system is designed to represent hierarchical hardware structures with bit-precise abstractions. The `getBitWidth()` function provides a way to determine the width of a type, which is important for hardware synthesis.

Sources: [lib/Dialect/HW/HWTypes.cpp:45-146]()), [include/circt/Dialect/HW/HWTypesImpl.td:46-205]()), [include/circt/Dialect/HW/HWTypes.td:15-81]())

### Type Declaration System

The HW dialect provides a mechanism for declaring named types through the type declaration system:

```mermaid
flowchart LR
    TypeScope["hw.type_scope @scope { ... }"]
    TypeDecl["hw.typedecl @name : type"]
    TypeAlias["!hw.typealias<@scope::@name, type>"]
    
    TypeScope -->|contains| TypeDecl
    TypeDecl -->|referenced by| TypeAlias
    TypeAlias -->|resolves to| CanonicalType["Canonical Type"]
```

Type declarations allow for creating named types that can be referenced elsewhere, similar to typedefs in C/C++. The type alias system provides a way to refer to these named types while also maintaining knowledge of the underlying canonical type.

Sources: [include/circt/Dialect/HW/HWTypeDecls.td]()), [test/Conversion/ExportVerilog/hw-typedecls.mlir]())

## Module System

The HW module system defines various operations for declaring hardware modules and instantiating them.

### Module Operations

The HW dialect provides several module-like operations:

```mermaid
classDiagram
    class HWModuleLike {
        <<Interface>>
        +getPortList(): SmallVector<PortInfo>
        +getHWModuleType(): ModuleType
        +getInputTypes(): SmallVector<Type>
        +getOutputTypes(): SmallVector<Type>
    }
    
    class HWModuleOp {
        +getBody(): Region
        +getInputNames(): SmallVector<Attribute>
        +getOutputNames(): SmallVector<Attribute>
    }
    
    class HWModuleExternOp {
        +getVerilogModuleName(): StringRef
    }
    
    class HWModuleGeneratedOp {
        +getGeneratorKind(): FlatSymbolRefAttr
    }
    
    class OutputOp {
        +getOutputs(): ValueRange
    }
    
    HWModuleLike <|.. HWModuleOp
    HWModuleLike <|.. HWModuleExternOp
    HWModuleLike <|.. HWModuleGeneratedOp
```

| Operation | Description |
|-----------|-------------|
| `hw.module` | Defines a hardware module with inputs, outputs, and a body |
| `hw.module.extern` | References an external hardware module (e.g., from SystemVerilog) |
| `hw.module.generated` | References a module that will be produced by some external generator |
| `hw.output` | Terminates a module body and specifies its outputs |

Example of a simple HW module:

```mlir
hw.module @example(in %a: i32, in %b: i32, out result: i32) {
  %sum = comb.add %a, %b : i32
  hw.output %sum : i32
}
```

Sources: [include/circt/Dialect/HW/HWStructure.td:114-238]()), [lib/Dialect/HW/HWOps.cpp:512-796]())

### Instantiation

Module instantiation is handled by the `hw.instance` operation:

```mermaid
flowchart LR
    Module["hw.module @M(...)"]
    Instance["hw.instance \"inst\" @M(...)"]
    
    Module -->|referenced by| Instance
    Instance -->|gets signals from| Inputs["Input Values"]
    Instance -->|provides| Outputs["Output Values"]
```

Example of module instantiation:

```mlir
%result = hw.instance "adder1" @example(a: %val1: i32, b: %val2: i32) -> (result: i32)
```

The instance operation refers to a module by symbol and connects inputs and outputs according to the module's signature.

Sources: [include/circt/Dialect/HW/HWStructure.td:456-510]()), [lib/Dialect/HW/HWOps.cpp]())

## Structural Operations

The HW dialect provides several operations for working with hardware structures:

### Constants and Wires

```mlir
// Creating constant values
%c42_i8 = hw.constant 42 : i8

// Creating wires (named signal edges)
%myWire = hw.wire %value : i32
%wire = hw.wire %value sym @symbolName : i32
```

### Aggregate Operations

The HW dialect provides operations for working with aggregate types (arrays and structs):

| Operation | Description |
|-----------|-------------|
| `hw.array_create` | Creates an array from values |
| `hw.array_get` | Gets a value from an array at an index |
| `hw.array_slice` | Extracts a sub-range from an array |
| `hw.array_concat` | Concatenates arrays |
| `hw.struct_create` | Creates a struct from values |
| `hw.struct_extract` | Extracts a field from a struct |
| `hw.struct_inject` | Updates a field in a struct |
| `hw.struct_explode` | Breaks a struct into its constituent parts |

Example operations:

```mlir
// Array operations
%array = hw.array_create %val1, %val2, %val3 : i32
%element = hw.array_get %array[%idx] : !hw.array<3xi32>, i2

// Struct operations
%struct = hw.struct_create (%a, %b) : !hw.struct<foo: i32, bar: i8>
%field = hw.struct_extract %struct["foo"] : !hw.struct<foo: i32, bar: i8>
```

Sources: [include/circt/Dialect/HW/HWAggregates.td]()), [test/Dialect/HW/basic.mlir]())

## Interface System

The HW dialect defines several interfaces that provide common functionality across multiple operations:

### Key Interfaces

```mermaid
classDiagram
    class PortList {
        <<Interface>>
        +getPortList(): SmallVector<PortInfo>
        +getNumPorts(): size_t
        +getNumInputPorts(): size_t
        +getNumOutputPorts(): size_t
    }
    
    class HWModuleLike {
        <<Interface>>
        +getHWModuleType(): ModuleType
        +getInputTypes(): SmallVector<Type>
        +getOutputTypes(): SmallVector<Type>
        +getInputNames(): SmallVector<Attribute>
        +getOutputNames(): SmallVector<Attribute>
    }
    
    class HWInstanceLike {
        <<Interface>>
        +getInputs(): ValueRange
        +getResults(): ValueRange
        +getInputName(size_t): StringAttr
        +getOutputName(size_t): StringAttr
    }
    
    class InnerSymbol {
        <<Interface>>
        +getInnerNameAttr(): StringAttr
        +getInnerName(): Optional<StringRef>
        +setInnerSymbol(StringAttr): void
    }
    
    PortList <|-- HWModuleLike
    PortList <|-- HWInstanceLike
```

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `PortList` | Common interface for operations with ports | `getPortList()`, `getNumPorts()` |
| `HWModuleLike` | Interface for module-like operations | `getHWModuleType()`, `getInputTypes()`, `getOutputTypes()` |
| `HWInstanceLike` | Interface for instance-like operations | `getInputs()`, `getResults()`, `getInputName()` |
| `InnerSymbol` | Interface for operations with inner symbols | `getInnerName()`, `setInnerSymbol()` |

These interfaces enable generic algorithms to work with different module and instance variants consistently.

Sources: [include/circt/Dialect/HW/HWOpInterfaces.td:21-653]()), [lib/Dialect/HW/HWOpInterfaces.cpp]())

## Error Handling and Verification

The HW dialect includes various verification functions to ensure the correctness of operations and types:

- Type verification (e.g., valid struct field names, valid array dimensions)
- Module port and instance verification
- Parameter validation

The verification helps catch errors early in the compilation process, before they propagate to later stages.

Sources: [test/Dialect/HW/errors.mlir]()), [lib/Dialect/HW/HWOps.cpp]())

## Conclusion

The HW dialect provides the fundamental building blocks for hardware representation in CIRCT. It defines a comprehensive type system, module system, and set of structural operations that enable the description of hardware components at a high level of abstraction. This dialect forms the foundation upon which other dialects can build, providing a common infrastructure for hardware design in CIRCT.

---

# Page: Comb Dialect - Combinational Logic

# Combinational Logic (Comb) Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/Comb/RationaleComb.md](docs/Dialects/Comb/RationaleComb.md)
- [include/circt/Dialect/Comb/Comb.td](include/circt/Dialect/Comb/Comb.td)
- [include/circt/Dialect/Comb/CombOps.h](include/circt/Dialect/Comb/CombOps.h)
- [include/circt/Dialect/Comb/Combinational.td](include/circt/Dialect/Comb/Combinational.td)
- [lib/Conversion/ExportVerilog/PruneZeroValuedLogic.cpp](lib/Conversion/ExportVerilog/PruneZeroValuedLogic.cpp)
- [lib/Dialect/Comb/CombFolds.cpp](lib/Dialect/Comb/CombFolds.cpp)
- [lib/Dialect/Comb/CombOps.cpp](lib/Dialect/Comb/CombOps.cpp)
- [test/Conversion/ExportVerilog/pruning.mlir](test/Conversion/ExportVerilog/pruning.mlir)
- [test/Dialect/Comb/basic.mlir](test/Dialect/Comb/basic.mlir)
- [test/Dialect/Comb/canonicalization.mlir](test/Dialect/Comb/canonicalization.mlir)
- [test/Dialect/Comb/errors.mlir](test/Dialect/Comb/errors.mlir)
- [test/Dialect/HW/canonicalization.mlir](test/Dialect/HW/canonicalization.mlir)

</details>



The Combinational Logic (Comb) dialect provides a generic representation of combinational logic operations in CIRCT. It serves as a fundamental building block dialect for hardware design, focusing specifically on operations where outputs depend solely on current inputs (without state or memory elements).

For operations with state or sequential logic, see the HW Dialect [3.1] and SystemVerilog (SV) Dialect [3.3].

## Role in CIRCT Architecture

The Comb dialect is one of the core dialects in CIRCT, working closely with the HW dialect to represent hardware functionality. It sits at a lower level of abstraction than dialects like FIRRTL, but is not directly tied to a specific hardware description language.

```mermaid
flowchart TD
    subgraph "Core Dialects"
        direction TB
        HW["HW Dialect\nHardware Types/Modules"]
        Comb["Comb Dialect\nCombinational Logic"]
        SV["SV Dialect\nSystemVerilog Constructs"]
    end
    
    subgraph "Frontend Dialects"
        FIRRTL["FIRRTL Dialect"]
        Moore["Moore Dialect"]
    end
    
    subgraph "Target Representations"
        Verilog["Verilog/SystemVerilog"]
        LLHD["LLHD"]
    end
    
    FIRRTL --> HW
    Moore --> HW
    HW <--> Comb
    Comb --> SV
    HW --> SV
    HW --> Verilog
    SV --> Verilog
    Comb --> Verilog
```

Sources: [include/circt/Dialect/Comb/Comb.td:21-31]()</br>
         [include/circt/Dialect/Comb/CombOps.h:13-25]()

## Operation Categories

The Comb dialect provides several categories of operations that represent different aspects of combinational logic:

```mermaid
classDiagram
    class CombOp {
        <<Abstract Base Class>>
    }
    
    class ArithmeticOps {
        AddOp
        SubOp
        MulOp
        DivUOp/DivSOp
        ModUOp/ModSOp
        ShlOp
        ShrUOp/ShrSOp
    }
    
    class LogicalOps {
        AndOp
        OrOp
        XorOp
    }
    
    class ComparisonOps {
        ICmpOp
    }
    
    class BitManipulationOps {
        ExtractOp
        ConcatOp
        ReplicateOp
    }
    
    class OtherOps {
        MuxOp
        ParityOp
    }
    
    CombOp <|-- ArithmeticOps
    CombOp <|-- LogicalOps
    CombOp <|-- ComparisonOps
    CombOp <|-- BitManipulationOps
    CombOp <|-- OtherOps
```

Sources: [include/circt/Dialect/Comb/Combinational.td:63-86]()</br>
         [include/circt/Dialect/Comb/Combinational.td:117-158]()</br>
         [include/circt/Dialect/Comb/Combinational.td:174-175]()</br>
         [include/circt/Dialect/Comb/Combinational.td:206-268]()</br>
         [include/circt/Dialect/Comb/Combinational.td:270-288]()

### Common Traits and Structure

Most Comb operations share these characteristics:

- **Pure operations**: No side effects
- **Type consistency**: Many operations require the same type for operands and results
- **Integer types**: Operations primarily work with the `IntegerType` from MLIR
- **Two-state logic attribute**: Many operations support a `twoState` attribute indicating whether the operation explicitly ignores X/Z values

Sources: [include/circt/Dialect/Comb/Combinational.td:21-35]()</br>
         [include/circt/Dialect/Comb/Combinational.td:36-53]()

## Key Operations

### Arithmetic Operations

These operations perform arithmetic functions on integer values:

| Operation | Description | Example Syntax |
|-----------|-------------|----------------|
| `add` | Addition (variadic) | `%result = comb.add %a, %b : i32` |
| `sub` | Subtraction | `%result = comb.sub %a, %b : i32` |
| `mul` | Multiplication (variadic) | `%result = comb.mul %a, %b : i32` |
| `divu/divs` | Unsigned/signed division | `%result = comb.divu %a, %b : i32` |
| `modu/mods` | Unsigned/signed modulo | `%result = comb.modu %a, %b : i32` |
| `shl` | Shift left | `%result = comb.shl %a, %b : i32` |
| `shru/shrs` | Unsigned/signed shift right | `%result = comb.shru %a, %b : i32` |

Sources: [include/circt/Dialect/Comb/Combinational.td:63-76]()</br>
         [lib/Dialect/Comb/CombOps.cpp:267-270]()

### Logical Operations

These operations perform bitwise logical functions:

| Operation | Description | Example Syntax |
|-----------|-------------|----------------|
| `and` | Bitwise AND (variadic) | `%result = comb.and %a, %b, %c : i32` |
| `or` | Bitwise OR (variadic) | `%result = comb.or %a, %b : i32` |
| `xor` | Bitwise XOR (variadic) | `%result = comb.xor %a, %b : i32` |

The `xor` operation with an all-ones constant as the right operand acts as a binary NOT operation, which can be checked with `isBinaryNot()`.

Sources: [include/circt/Dialect/Comb/Combinational.td:78-86]()</br>
         [lib/Dialect/Comb/CombOps.cpp:271-276]()</br>
         [lib/Dialect/Comb/CombOps.cpp:277-285]()

### Comparison Operation

The `icmp` operation performs various comparisons based on a predicate:

```mlir
%result = comb.icmp eq %a, %b : i32  // Equal
%result = comb.icmp slt %a, %b : i32  // Signed less than
```

Available predicates:
- Equality: `eq`, `ne` (equal, not equal)
- Signed comparison: `slt`, `sle`, `sgt`, `sge`
- Unsigned comparison: `ult`, `ule`, `ugt`, `uge`
- SystemVerilog comparison: `ceq`, `cne`, `weq`, `wne`

Sources: [include/circt/Dialect/Comb/Combinational.td:92-115]()</br>
         [lib/Dialect/Comb/CombOps.cpp:118-209]()

### Bit Manipulation Operations

| Operation | Description | Example Syntax |
|-----------|-------------|----------------|
| `extract` | Extract bits from an integer | `%result = comb.extract %input from 2 : (i8) -> i4` |
| `concat` | Concatenate multiple integers | `%result = comb.concat %a, %b : i4, i4` |
| `replicate` | Repeat a value multiple times | `%result = comb.replicate %a : (i4) -> i12` |

Sources: [include/circt/Dialect/Comb/Combinational.td:180-267]()</br>
         [lib/Dialect/Comb/CombOps.cpp:238-255]()</br>
         [lib/Dialect/Comb/CombOps.cpp:300-327]()

### Other Operations

| Operation | Description | Example Syntax |
|-----------|-------------|----------------|
| `mux` | Select based on condition | `%result = comb.mux %cond, %true_val, %false_val : i32` |
| `parity` | Compute parity (XOR reduction) | `%result = comb.parity %a : i8` |

Sources: [include/circt/Dialect/Comb/Combinational.td:269-318]()

## Analysis and Transformation Capabilities

### KnownBits Analysis

The `KnownBits` analysis examines values to determine which bits are known to be zero, which are known to be one, and which are unknown:

```mermaid
flowchart TD
    Value["Hardware Value"] --> KnownBits["computeKnownBits()"]
    KnownBits --> ZeroBits["Zero Bits\nBits known to be 0"]
    KnownBits --> OneBits["One Bits\nBits known to be 1"]
    KnownBits --> UnknownBits["Unknown Bits\nCould be 0 or 1"]
```

This analysis is particularly useful for optimizations and determining constant ranges.

Sources: [lib/Dialect/Comb/CombAnalysis.cpp:22-89]()</br>
         [include/circt/Dialect/Comb/CombOps.h:42-47]()

### Visitor Pattern

The dialect provides a `CombinationalVisitor` template for traversing and processing Comb IR:

```mermaid
classDiagram
    class CombinationalVisitor~ConcreteType, ResultType, ExtraArgs~ {
        +dispatchCombinationalVisitor(Operation*)
        +visitBinaryComb(Operation*)
        +visitUnaryComb(Operation*)
        +visitVariadicComb(Operation*)
        +visitInvalidComb(Operation*)
        +visitUnhandledComb(Operation*)
    }
    
    class UserVisitor {
        +visitBinaryComb(AddOp)
        +visitVariadicComb(AndOp)
        ...
    }
    
    CombinationalVisitor <|-- UserVisitor : Extends
```

The visitor pattern makes it easier to apply custom logic to different types of combinational operations.

Sources: [include/circt/Dialect/Comb/CombVisitors.h:23-108]()

## Optimization and Transformations

The Comb dialect implements various optimizations and transformations through folding and canonicalization:

### Constant Folding

Operations with constant operands are evaluated at compile time:

```mlir
// Before folding
%c2_i4 = hw.constant 2 : i4
%c3_i4 = hw.constant 3 : i4
%add = comb.add %c2_i4, %c3_i4 : i4

// After folding
%c5_i4 = hw.constant 5 : i4
```

Each operation implements a `fold` method that computes the result when operands are constant.

Sources: [lib/Dialect/Comb/CombFolds.cpp:346-356]()</br>
         [lib/Dialect/Comb/CombFolds.cpp:487-502]()

### Canonicalization Patterns

The Comb dialect implements numerous canonicalization patterns:

1. **Flattening nested operations**:
   ```mlir
   // Before: and(a, and(b, c))
   // After:  and(a, b, c)
   ```

2. **Identity operations**:
   ```mlir
   // Before: and(x, -1)
   // After:  x
   ```

3. **Annulment operations**:
   ```mlir
   // Before: and(x, 0)
   // After:  0
   ```

4. **Idempotent operations**:
   ```mlir
   // Before: and(x, x)
   // After:  x
   ```

5. **Strength reduction**:
   - `add(x, x)` → `shl(x, 1)` (shift left by 1)
   - `mul(x, 2)` → `shl(x, 1)` (shift left by 1)
   - Simplifying `extract` operations on `concat`

Sources: [lib/Dialect/Comb/CombFolds.cpp:144-217]()</br>
         [lib/Dialect/Comb/CombFolds.cpp:507-716]()</br>
         [lib/Dialect/Comb/CombFolds.cpp:294-397]()</br>
         [lib/Dialect/Comb/CombFolds.cpp:398-481]()

## Cross-Block Dataflow Behavior

An important implementation detail is how the Comb dialect handles operations across different blocks:

```mermaid
flowchart TD
    subgraph "Block 1"
        Op1["comb.add %a, %b"]
    end
    
    subgraph "Block 2"
        Op2["comb.and %result_from_block1, %c"]
    end
    
    Op1 --> Op2
    
    NotCanon["No canonicalization\nacross block boundaries"]
```

The dialect conservatively treats cross-block dataflow as a canonicalization barrier. This preserves semantics while enabling efficient canonicalization within single-block constructs (like `hw.module` bodies).

Sources: [lib/Dialect/Comb/CombFolds.cpp:24-37]()

## Helper Functions and Utilities

The Comb dialect provides several helper functions for common operations:

- `createOrFoldSExt`: Create a sign extension operation
- `createOrFoldNot`: Create a logical NOT operation
- `extractBits`: Extract individual bits from a value
- `constructMuxTree`: Construct a multiplexer tree from selectors and leaf nodes

Sources: [lib/Dialect/Comb/CombOps.cpp:25-112]()

## Implementation Internals

### Operation Base Classes

Operations in the Comb dialect are organized through a hierarchy of base classes:

- `CombOp`: Base class for all Comb operations
- `BinOp`/`UTBinOp`: Base classes for binary operations
- `VariadicOp`/`UTVariadicOp`: Base classes for variadic operations (taking any number of operands)
- `UnaryI1ReductionOp`: Base class for unary reduction operations that produce i1 results

Sources: [include/circt/Dialect/Comb/Combinational.td:21-53]()</br>
         [include/circt/Dialect/Comb/Combinational.td:165-172]()

## Example Usage

Simple examples of the Comb dialect:

```mlir
// Arithmetic
%sum = comb.add %a, %b : i32
%product = comb.mul %a, %b, %c : i32

// Logical operations
%and_result = comb.and %a, %b : i8
%or_result = comb.or %a, %b, %c : i8

// Bit manipulation
%extracted = comb.extract %value from 4 : (i16) -> i8
%concatenated = comb.concat %high, %low : i4, i4
%replicated = comb.replicate %bit : (i1) -> i8

// Comparison and selection
%is_equal = comb.icmp eq %a, %b : i32
%selected = comb.mux %condition, %if_true, %if_false : i32
```

Sources: [test/Dialect/Comb/canonicalization.mlir:4-11]()</br>
         [test/Dialect/Comb/canonicalization.mlir:96-125]()

---

# Page: SV Dialect - SystemVerilog Constructs

# SystemVerilog (SV) Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VerilogGeneration.md](docs/VerilogGeneration.md)
- [include/circt/Dialect/SV/SV.td](include/circt/Dialect/SV/SV.td)
- [include/circt/Dialect/SV/SVExpressions.td](include/circt/Dialect/SV/SVExpressions.td)
- [include/circt/Dialect/SV/SVInOutOps.td](include/circt/Dialect/SV/SVInOutOps.td)
- [include/circt/Dialect/SV/SVOps.h](include/circt/Dialect/SV/SVOps.h)
- [include/circt/Dialect/SV/SVStatements.td](include/circt/Dialect/SV/SVStatements.td)
- [include/circt/Dialect/SV/SVTypeDecl.td](include/circt/Dialect/SV/SVTypeDecl.td)
- [include/circt/Dialect/SV/SVVisitors.h](include/circt/Dialect/SV/SVVisitors.h)
- [include/circt/Support/LoweringOptions.h](include/circt/Support/LoweringOptions.h)
- [include/circt/Support/LoweringOptionsParser.h](include/circt/Support/LoweringOptionsParser.h)
- [lib/Bindings/Python/dialects/sv.py](lib/Bindings/Python/dialects/sv.py)
- [lib/Conversion/ExportVerilog/ExportVerilog.cpp](lib/Conversion/ExportVerilog/ExportVerilog.cpp)
- [lib/Conversion/ExportVerilog/PrepareForEmission.cpp](lib/Conversion/ExportVerilog/PrepareForEmission.cpp)
- [lib/Dialect/SV/CMakeLists.txt](lib/Dialect/SV/CMakeLists.txt)
- [lib/Dialect/SV/SVOps.cpp](lib/Dialect/SV/SVOps.cpp)
- [lib/Support/LoweringOptions.cpp](lib/Support/LoweringOptions.cpp)
- [test/Conversion/ExportVerilog/disallow-local-vars.mlir](test/Conversion/ExportVerilog/disallow-local-vars.mlir)
- [test/Conversion/ExportVerilog/hw-dialect.mlir](test/Conversion/ExportVerilog/hw-dialect.mlir)
- [test/Conversion/ExportVerilog/misc-lowering-opts.mlir](test/Conversion/ExportVerilog/misc-lowering-opts.mlir)
- [test/Conversion/ExportVerilog/name-legalize.mlir](test/Conversion/ExportVerilog/name-legalize.mlir)
- [test/Conversion/ExportVerilog/prepare-for-emission.mlir](test/Conversion/ExportVerilog/prepare-for-emission.mlir)
- [test/Conversion/ExportVerilog/sv-dialect.mlir](test/Conversion/ExportVerilog/sv-dialect.mlir)
- [test/Conversion/ExportVerilog/sv-interfaces.mlir](test/Conversion/ExportVerilog/sv-interfaces.mlir)
- [test/Conversion/ExportVerilog/verilog-basic.mlir](test/Conversion/ExportVerilog/verilog-basic.mlir)
- [test/Dialect/SV/basic.mlir](test/Dialect/SV/basic.mlir)
- [test/Dialect/SV/errors.mlir](test/Dialect/SV/errors.mlir)
- [test/firtool/firtool.fir](test/firtool/firtool.fir)
- [test/firtool/style.fir](test/firtool/style.fir)

</details>



The SystemVerilog (SV) Dialect is one of the core dialects in CIRCT, providing a representation of SystemVerilog language constructs within the MLIR infrastructure. This dialect enables working with SystemVerilog semantics, including procedural blocks, interfaces, and various expressions commonly found in SystemVerilog hardware description language.

The SV dialect serves as an important component in the CIRCT ecosystem, particularly in lowering operations from higher-level representations to SystemVerilog code that can be simulated or synthesized.

## Dialect Architecture

The SV dialect is positioned as a mid-level dialect in CIRCT's compilation flow, working closely with the HW dialect (for hardware types and module structure) and Comb dialect (for combinational logic expressions).

```mermaid
flowchart TD
    subgraph "Core Dialects"
        HW["HW Dialect"]
        Comb["Comb Dialect"]
        SV["SV Dialect"]
    end
    
    subgraph "Higher Level Dialects"
        FIRRTL["FIRRTL Dialect"]
        Moore["Moore Dialect"]
    end
    
    subgraph "Export"
        VerilogEmitter["Verilog Emitter"]
    end
    
    FIRRTL --> HW
    Moore --> HW
    
    HW <--> SV
    HW <--> Comb
    Comb --> SV
    
    SV --> VerilogEmitter
    HW --> VerilogEmitter
```

Sources:
- [include/circt/Dialect/SV/SVOps.cpp:13-19]()

## Core Concepts

### Procedural vs. Non-Procedural Contexts

One of the fundamental concepts in the SV dialect is the distinction between procedural and non-procedural contexts, mirroring SystemVerilog's own structure:

1. **Procedural contexts**: Code within procedural blocks like `always`, `always_ff`, `initial`, etc.
2. **Non-procedural contexts**: Module-level declarations, continuous assignments, etc.

Many operations in the SV dialect are restricted to one context or the other. The dialect provides verification functions to enforce these constraints:

```mermaid
flowchart TD
    Operation["SV Operation"]
    ProcCheck["verifyInProceduralRegion()"]
    NonProcCheck["verifyInNonProceduralRegion()"]
    
    Operation --> ProcCheck
    Operation --> NonProcCheck
    
    ProcCheck --> Success["Success if in procedural region"]
    ProcCheck --> Failure["Failure if not in procedural region"]
    
    NonProcCheck --> Success2["Success if in non-procedural region"]
    NonProcCheck --> Failure2["Failure if in procedural region"]
```

Sources:
- [lib/Dialect/SV/SVOps.cpp:56-68]()
- [test/Dialect/SV/errors.mlir:36-68]()

### Operation Categories

The SV dialect operations can be broadly categorized as follows:

```mermaid
flowchart TD
    SV["SV Dialect Operations"]
    
    Expr["Expressions"]
    Decl["Declarations"]
    CtrlFlow["Control Flow"]
    Stmt["Statements"]
    Intf["Interface Operations"]
    Verif["Verification"]
    
    SV --> Expr
    SV --> Decl
    SV --> CtrlFlow
    SV --> Stmt
    SV --> Intf
    SV --> Verif
    
    Expr --> VerbatimExpr["VerbatimExprOp"]
    Expr --> ConstantX["ConstantXOp"]
    Expr --> ConstantZ["ConstantZOp"]
    Expr --> MacroRef["MacroRefExprOp"]
    
    Decl --> Wire["WireOp"]
    Decl --> Reg["RegOp"]
    Decl --> Logic["LogicOp"]
    Decl --> LocalParam["LocalParamOp"]
    
    CtrlFlow --> If["IfOp"]
    CtrlFlow --> Case["CaseOp"]
    CtrlFlow --> Always["AlwaysOp"]
    CtrlFlow --> AlwaysFF["AlwaysFFOp"]
    CtrlFlow --> AlwaysComb["AlwaysCombOp"]
    CtrlFlow --> Initial["InitialOp"]
    CtrlFlow --> IfDef["IfDefOp"]
    
    Stmt --> Assign["AssignOp"]
    Stmt --> BPAssign["BPAssignOp"]
    Stmt --> PAssign["PAssignOp"]
    
    Intf --> Interface["InterfaceOp"]
    Intf --> Signal["InterfaceSignalOp"]
    Intf --> Modport["InterfaceModportOp"]
```

Sources:
- [include/circt/Dialect/SV/SVVisitors.h:28-72]()

## Expression Operations

The SV dialect provides operations for various SystemVerilog expressions:

### Constants and Verbatim Expressions

- **ConstantXOp**: Represents a SystemVerilog 'x' value
- **ConstantZOp**: Represents a SystemVerilog 'z' value
- **ConstantStrOp**: Represents a string constant
- **VerbatimExprOp**: Embeds raw SystemVerilog text as an expression
- **VerbatimExprSEOp**: Similar to VerbatimExprOp but allows side effects

```mlir
// Examples of constant operations
%x_value = sv.constantX : i1
%z_value = sv.constantZ : i32
%str_value = sv.constantStr "hello"

// Verbatim expression with substitution
%expr = sv.verbatim.expr "some_signal_{{0}}" (%other_value) : (i32) -> i32
```

Sources:
- [include/circt/Dialect/SV/SVExpressions.td:37-101]() for verbatim expressions
- [include/circt/Dialect/SV/SVExpressions.td:157-202]() for constant operations
- [lib/Dialect/SV/SVOps.cpp:111-137]() for implementation details

### Macro References

- **MacroRefExprOp**: References a SystemVerilog macro as a pure expression
- **MacroRefExprSEOp**: References a SystemVerilog macro as a side-effecting expression

```mlir
// Referencing a macro named RANDOM
%value = sv.macro.ref.expr @RANDOM() : () -> i32
```

Sources:
- [include/circt/Dialect/SV/SVExpressions.td:103-155]()
- [lib/Dialect/SV/SVOps.cpp:143-181]() for implementation

### System Functions

- **SFormatFOp**: Represents the `$sformatf` system function
- **TimeOp**: Represents the `$time` system function
- **STimeOp**: Represents the `$stime` system function

```mlir
// Format string with substitution
%formatted = sv.sformatf "Value: %d" (%some_value) : i32
```

Sources:
- [include/circt/Dialect/SV/SVExpressions.td:204-304]()
- [test/Dialect/SV/basic.mlir:435-438]() for usage example

## Declaration Operations

The SV dialect provides operations for SystemVerilog declarations:

### Wire, Reg, and Logic

- **WireOp**: Declares a SystemVerilog wire
- **RegOp**: Declares a SystemVerilog reg
- **LogicOp**: Declares a SystemVerilog logic variable

```mlir
// Declare a wire
%wire = sv.wire : !hw.inout<i32>

// Declare a reg with name and inner symbol
%reg = sv.reg sym @regSym : !hw.inout<i32>

// Declare a logic
%logic = sv.logic : !hw.inout<i1>
```

Sources:
- [include/circt/Dialect/SV/SVInOutOps.td:19-53]() for WireOp
- [include/circt/Dialect/SV/SVInOutOps.td:55-90]() for RegOp
- [include/circt/Dialect/SV/SVInOutOps.td:237-270]() for LogicOp
- [lib/Dialect/SV/SVOps.cpp:287-334]() for RegOp implementation
- [test/Dialect/SV/basic.mlir:192-200]() for usage examples

### Parameters

- **LocalParamOp**: Declares a SystemVerilog localparam

```mlir
// Declare a localparam
%param_x = sv.localparam {value = 11 : i42} : i42
```

Sources:
- [include/circt/Dialect/SV/SVExpressions.td:219-235]()
- [lib/Dialect/SV/SVOps.cpp:248-262]() for implementation
- [test/Dialect/SV/basic.mlir:13-14]() for usage example

## Control Flow Operations

The SV dialect supports various SystemVerilog control flow constructs:

### Conditional Operations

- **IfOp**: Represents an if-else statement
- **IfDefOp**: Represents an `ifdef` directive (non-procedural)
- **IfDefProceduralOp**: Represents an `ifdef` directive (procedural)

```mlir
// If statement
%condition = hw.constant true
sv.if %condition {
  // Then branch
} else {
  // Else branch
}

// Ifdef directive
sv.ifdef @SYNTHESIS {
  // When SYNTHESIS is defined
} else {
  // When SYNTHESIS is not defined
}
```

Sources:
- [include/circt/Dialect/SV/SVStatements.td:45-188]()
- [lib/Dialect/SV/SVOps.cpp:371-486]() for implementation
- [test/Dialect/SV/basic.mlir:24-41]() for usage examples

### Always Blocks

- **AlwaysOp**: Represents a generic `always` block
- **AlwaysCombOp**: Represents an `always_comb` block
- **AlwaysFFOp**: Represents an `always_ff` block with clock and optional reset

```mlir
// Regular always block
sv.always posedge %clock {
  // Block body
}

// Always_comb block
sv.alwayscomb {
  // Block body
}

// Always_ff block with synchronous reset
sv.alwaysff(posedge %clock) {
  // Main block
} (syncreset : posedge %reset) {
  // Reset block
}
```

Sources:
- [include/circt/Dialect/SV/SVStatements.td:207-317]()
- [lib/Dialect/SV/SVOps.cpp:577-709]() for implementation
- [test/Dialect/SV/basic.mlir:61-91]() for usage examples

### Case Statements

- **CaseOp**: Represents a case statement, including casex and casez variants

```mlir
// Case statement
sv.case %value : i8
case b0: {
  // Case body for 0
}
case b1: {
  // Case body for 1
}
default: {
  // Default case body
}
```

Sources:
- [include/circt/Dialect/SV/SVStatements.td:345-404]()
- [lib/Dialect/SV/SVOps.cpp:744-1004]() for implementation
- [test/Dialect/SV/basic.mlir:118-129]() for usage examples

## Statement Operations

The SV dialect provides various statement operations:

### Assignment Operations

- **AssignOp**: Continuous assignment (non-procedural)
- **BPAssignOp**: Blocking procedural assignment
- **PAssignOp**: Non-blocking procedural assignment

```mlir
// Continuous assignment
%wire = sv.wire : !hw.inout<i1>
sv.assign %wire, %value : i1

// Blocking assignment (inside procedural block)
sv.bpassign %wire, %value : i1

// Non-blocking assignment (inside procedural block)
sv.passign %wire, %value : i1
```

Sources:
- [include/circt/Dialect/SV/SVStatements.td:409-449]()
- [test/Dialect/SV/basic.mlir:204-215]() for usage examples

### System Tasks

- **FWriteOp**: Represents the `$fwrite` system task
- **FFlushOp**: Represents the `$fflush` system task
- **StopOp**: Represents the `$stop` system task
- **FinishOp**: Represents the `$finish` system task

```mlir
// Write to a file descriptor
%fd = hw.constant 0x80000002 : i32
sv.fwrite %fd, "Hello, world!\n"

// Flush file descriptor
sv.fflush fd %fd

// Stop simulation
sv.stop 1

// Finish simulation
sv.finish 1
```

Sources:
- [include/circt/Dialect/SV/SVStatements.td:508-695]()
- [test/Dialect/SV/basic.mlir:32-39]() for fwrite example
- [test/Dialect/SV/basic.mlir:232-242]() for system tasks examples
- [test/Dialect/SV/basic.mlir:440-447]() for fflush example

## Interface Operations

The SV dialect provides comprehensive support for SystemVerilog interfaces:

### Interface Definition and Instantiation

- **InterfaceOp**: Defines a SystemVerilog interface
- **InterfaceSignalOp**: Declares a signal within an interface
- **InterfaceModportOp**: Declares a modport within an interface
- **InterfaceInstanceOp**: Instantiates an interface

```mermaid
flowchart LR
    IntfOp["InterfaceOp"]
    SignalOp["InterfaceSignalOp"]
    ModportOp["InterfaceModportOp"]
    InstanceOp["InterfaceInstanceOp"]
    GetOp["GetModportOp"]
    ReadOp["ReadInterfaceSignalOp"]
    AssignOp["AssignInterfaceSignalOp"]
    
    IntfOp --> SignalOp
    IntfOp --> ModportOp
    IntfOp --> InstanceOp
    
    InstanceOp --> GetOp
    InstanceOp --> ReadOp
    InstanceOp --> AssignOp
```

Example usage:

```mlir
// Define an interface
sv.interface @MyInterface {
  // Declare signals
  sv.interface.signal @data : i32
  sv.interface.signal @valid : i1
  
  // Declare modports
  sv.interface.modport @producer (output @data, output @valid)
  sv.interface.modport @consumer (input @data, input @valid)
}

// Instantiate the interface
%iface = sv.interface.instance : !sv.interface<@MyInterface>

// Get a modport
%producer = sv.modport.get %iface @producer : 
  !sv.interface<@MyInterface> -> !sv.modport<@MyInterface::@producer>

// Read a signal
%data = sv.interface.signal.read %iface (@MyInterface::@data) : i32

// Assign a signal
sv.interface.signal.assign %iface (@MyInterface::@valid) = %some_value : i1
```

Sources:
- [include/circt/Dialect/SV/SVTypeDecl.td:20-360]()
- [test/Dialect/SV/errors.mlir:3-22]() for verification examples

## Type System

The SV dialect defines specialized types to support SystemVerilog features:

### Interface Types

- **InterfaceType**: Represents a SystemVerilog interface type
- **ModportType**: Represents a SystemVerilog modport type

```mermaid
flowchart TD
    Types["SV Dialect Types"]
    
    Interface["InterfaceType<br>!sv.interface<@name>"]
    Modport["ModportType<br>!sv.modport<@interface::@port>"]
    InOut["InOutType<br>!hw.inout<type>"]
    
    Types --> Interface
    Types --> Modport
    Types --> InOut
```

Sources:
- [include/circt/Dialect/SV/SVTypeDecl.td:183-207]()

### InOut Types

The SV dialect leverages the `!hw.inout<T>` type from the HW dialect to represent SystemVerilog inout constructs. Operations that work with inout types include:

- **ReadInOutOp**: Reads a value from an inout
- **ArrayIndexInOutOp**: Indexes into an inout array
- **IndexedPartSelectInOutOp**: Selects a slice of bits from an inout
- **StructFieldInOutOp**: Selects a field from an inout struct

Sources:
- [include/circt/Dialect/SV/SVInOutOps.td:145-235]()

## Integration with Other Dialects

The SV dialect integrates closely with other CIRCT dialects:

1. **HW Dialect**: The SV dialect uses HW types extensively and often cooperates with HW for module structure
2. **Comb Dialect**: Logic operations from the Comb dialect are used for expression building

For example, the SV dialect's canonicalization patterns for the `IfOp` use `comb.and` and `comb.not` to simplify conditions:

```
// In If canonicalization:
auto cond = comb::createOrFoldNot(op.getLoc(), op.getCond(), rewriter);
```

Sources:
- [lib/Dialect/SV/SVOps.cpp:521-572]() for interaction with Comb
- [lib/Dialect/SV/SVOps.cpp:13-19]() for dialect includes

## Visitor Pattern

The SV dialect provides a visitor pattern to make it easier to traverse and process SV operations:

```mermaid
flowchart TD
    Visitor["SV::Visitor Template Class"]
    
    DispatchMethod["dispatchSVVisitor()"]
    DefaultHandler["visitUnhandledSV()"]
    
    ConcreteVisitor["User-Defined Concrete Visitor"]
    
    Visitor --> DispatchMethod
    Visitor --> DefaultHandler
    Visitor --> ConcreteVisitor
    
    DispatchMethod --> TypeSwitch["TypeSwitch<Operation*>"]
```

Sources:
- [include/circt/Dialect/SV/SVVisitors.h:22-202]()

## SV Dialect vs SystemVerilog Language

The SV dialect provides a direct mapping to SystemVerilog language constructs while enabling integration with the MLIR and CIRCT ecosystem. It allows precise control over generated SystemVerilog code while leveraging compiler infrastructure for optimizations and transformations.

Sources:
- All files reviewed collectively

---

# Page: Seq Dialect - Sequential Logic

# Seq Dialect - Sequential Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td](include/circt/Dialect/FIRRTL/FIRRTLCanonicalization.td)
- [include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td](include/circt/Dialect/FIRRTL/FIRRTLDeclarations.td)
- [include/circt/Dialect/FIRRTL/FIRRTLExpressions.td](include/circt/Dialect/FIRRTL/FIRRTLExpressions.td)
- [include/circt/Dialect/FIRRTL/FIRRTLStatements.td](include/circt/Dialect/FIRRTL/FIRRTLStatements.td)
- [include/circt/Dialect/FIRRTL/FIRRTLStructure.td](include/circt/Dialect/FIRRTL/FIRRTLStructure.td)
- [include/circt/Dialect/FIRRTL/FIRRTLVisitors.h](include/circt/Dialect/FIRRTL/FIRRTLVisitors.h)
- [include/circt/Dialect/HW/HW.td](include/circt/Dialect/HW/HW.td)
- [include/circt/Dialect/HW/HWAggregates.td](include/circt/Dialect/HW/HWAggregates.td)
- [include/circt/Dialect/HW/HWAttributesNaming.td](include/circt/Dialect/HW/HWAttributesNaming.td)
- [include/circt/Dialect/HW/HWMiscOps.td](include/circt/Dialect/HW/HWMiscOps.td)
- [include/circt/Dialect/HW/HWOpInterfaces.h](include/circt/Dialect/HW/HWOpInterfaces.h)
- [include/circt/Dialect/HW/HWOpInterfaces.td](include/circt/Dialect/HW/HWOpInterfaces.td)
- [include/circt/Dialect/HW/HWOps.h](include/circt/Dialect/HW/HWOps.h)
- [include/circt/Dialect/HW/HWOps.td](include/circt/Dialect/HW/HWOps.td)
- [include/circt/Dialect/HW/HWStructure.td](include/circt/Dialect/HW/HWStructure.td)
- [include/circt/Dialect/HW/HWTypeDecls.td](include/circt/Dialect/HW/HWTypeDecls.td)
- [include/circt/Dialect/HW/HWTypes.h](include/circt/Dialect/HW/HWTypes.h)
- [include/circt/Dialect/HW/HWTypes.td](include/circt/Dialect/HW/HWTypes.td)
- [include/circt/Dialect/HW/HWTypesImpl.td](include/circt/Dialect/HW/HWTypesImpl.td)
- [include/circt/Dialect/SV/SVTypes.td](include/circt/Dialect/SV/SVTypes.td)
- [include/circt/Support/BackedgeBuilder.h](include/circt/Support/BackedgeBuilder.h)
- [lib/Conversion/CalyxToHW/CalyxToHW.cpp](lib/Conversion/CalyxToHW/CalyxToHW.cpp)
- [lib/Conversion/FIRRTLToHW/LowerToHW.cpp](lib/Conversion/FIRRTLToHW/LowerToHW.cpp)
- [lib/Dialect/FIRRTL/Export/FIREmitter.cpp](lib/Dialect/FIRRTL/Export/FIREmitter.cpp)
- [lib/Dialect/FIRRTL/FIRRTLFolds.cpp](lib/Dialect/FIRRTL/FIRRTLFolds.cpp)
- [lib/Dialect/FIRRTL/FIRRTLOps.cpp](lib/Dialect/FIRRTL/FIRRTLOps.cpp)
- [lib/Dialect/FIRRTL/Import/FIRLexer.cpp](lib/Dialect/FIRRTL/Import/FIRLexer.cpp)
- [lib/Dialect/FIRRTL/Import/FIRLexer.h](lib/Dialect/FIRRTL/Import/FIRLexer.h)
- [lib/Dialect/FIRRTL/Import/FIRParser.cpp](lib/Dialect/FIRRTL/Import/FIRParser.cpp)
- [lib/Dialect/FIRRTL/Import/FIRTokenKinds.def](lib/Dialect/FIRRTL/Import/FIRTokenKinds.def)
- [lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp](lib/Dialect/FIRRTL/Transforms/LowerTypes.cpp)
- [lib/Dialect/HW/HWOpInterfaces.cpp](lib/Dialect/HW/HWOpInterfaces.cpp)
- [lib/Dialect/HW/HWOps.cpp](lib/Dialect/HW/HWOps.cpp)
- [lib/Dialect/HW/HWTypes.cpp](lib/Dialect/HW/HWTypes.cpp)
- [lib/Support/BackedgeBuilder.cpp](lib/Support/BackedgeBuilder.cpp)
- [test/Conversion/CalyxToHW/basic.mlir](test/Conversion/CalyxToHW/basic.mlir)
- [test/Conversion/CalyxToHW/primitives.mlir](test/Conversion/CalyxToHW/primitives.mlir)
- [test/Conversion/ExportVerilog/hw-typedecls.mlir](test/Conversion/ExportVerilog/hw-typedecls.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw-errors.mlir](test/Conversion/FIRRTLToHW/lower-to-hw-errors.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw-module.mlir](test/Conversion/FIRRTLToHW/lower-to-hw-module.mlir)
- [test/Conversion/FIRRTLToHW/lower-to-hw.mlir](test/Conversion/FIRRTLToHW/lower-to-hw.mlir)
- [test/Dialect/Calyx/emit-comb-component.mlir](test/Dialect/Calyx/emit-comb-component.mlir)
- [test/Dialect/Calyx/emit-custom-primitives.mlir](test/Dialect/Calyx/emit-custom-primitives.mlir)
- [test/Dialect/Calyx/emit-static.mlir](test/Dialect/Calyx/emit-static.mlir)
- [test/Dialect/FIRRTL/canonicalization.mlir](test/Dialect/FIRRTL/canonicalization.mlir)
- [test/Dialect/FIRRTL/emit-basic.mlir](test/Dialect/FIRRTL/emit-basic.mlir)
- [test/Dialect/FIRRTL/errors.mlir](test/Dialect/FIRRTL/errors.mlir)
- [test/Dialect/FIRRTL/lower-types.mlir](test/Dialect/FIRRTL/lower-types.mlir)
- [test/Dialect/FIRRTL/parse-basic.fir](test/Dialect/FIRRTL/parse-basic.fir)
- [test/Dialect/FIRRTL/parse-errors.fir](test/Dialect/FIRRTL/parse-errors.fir)
- [test/Dialect/FIRRTL/round-trip.mlir](test/Dialect/FIRRTL/round-trip.mlir)
- [test/Dialect/FIRRTL/simplify-mems.mlir](test/Dialect/FIRRTL/simplify-mems.mlir)
- [test/Dialect/HW/basic.mlir](test/Dialect/HW/basic.mlir)
- [test/Dialect/HW/errors.mlir](test/Dialect/HW/errors.mlir)
- [test/Dialect/HW/typedecls.mlir](test/Dialect/HW/typedecls.mlir)
- [test/firtool/print.fir](test/firtool/print.fir)
- [test/firtool/verbatim-parameter.fir](test/firtool/verbatim-parameter.fir)

</details>



## Purpose and Scope

This document describes the **Seq dialect**, which provides operations and types for representing sequential logic in CIRCT. The Seq dialect is one of the mid-level hardware dialects that sits between high-level hardware description languages (like FIRRTL) and low-level SystemVerilog emission.

The Seq dialect specifically handles:
- Clock and reset signals
- Register operations and clocking semantics
- Sequential timing elements
- Clock domain management

For combinational logic operations, see [Comb Dialect - Combinational Logic](#4.2). For structural hardware constructs, see [HW Dialect - Structural Hardware](#4.1). For the lowering process from FIRRTL, see [FIRRTL to HW Lowering](#2.5).

Sources: [High-level architecture diagrams](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:31]()

## Role in the CIRCT Compilation Flow

The Seq dialect occupies a critical position in the CIRCT compilation pipeline as the canonical representation for sequential logic primitives after high-level dialects are lowered but before final SystemVerilog emission.

```mermaid
graph TB
    subgraph "High-Level Dialects"
        FIRRTL["FIRRTL Dialect<br/>RegOp, RegResetOp"]
        MOORE["Moore Dialect<br/>SV Sequential"]
    end
    
    subgraph "Mid-Level Hardware Dialects"
        SEQ["Seq Dialect<br/>Sequential Logic"]
        HW["HW Dialect<br/>Structural"]
        COMB["Comb Dialect<br/>Combinational"]
    end
    
    subgraph "Backend Dialect"
        SV["SV Dialect<br/>SystemVerilog Constructs"]
    end
    
    FIRRTL -->|"LowerFIRRTLToHW<br/>firrtl::RegOp → seq ops"| SEQ
    FIRRTL -->|"Structure"| HW
    FIRRTL -->|"Expressions"| COMB
    
    MOORE -->|"MooreToCore"| SEQ
    MOORE -->|"MooreToCore"| HW
    MOORE -->|"MooreToCore"| COMB
    
    SEQ -->|"PrepareForEmission"| SV
    HW -->|"PrepareForEmission"| SV
    COMB -->|"PrepareForEmission"| SV
    
    SV -->|"ExportVerilog"| VERILOG["SystemVerilog Output"]
```

Sources: [High-level architecture diagrams](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1-51]()

## Type System

### Clock Types

The Seq dialect introduces specialized clock-related types that are distinct from generic integer types used in combinational logic.

**Clock Type (`!seq.clock`)**

The fundamental clock signal type. Clock types are used to represent clock signals that drive sequential elements like registers.

```mermaid
graph LR
    subgraph "FIRRTL Types"
        FCLOCK["!firrtl.clock"]
        FARESET["!firrtl.asyncreset"]
        FRESET["!firrtl.reset"]
    end
    
    subgraph "Seq Types"
        SCLOCK["!seq.clock"]
    end
    
    subgraph "HW Types"
        HINT1["!hw.int<1>"]
    end
    
    FCLOCK -->|"LowerToHW"| SCLOCK
    FARESET -->|"convert"| HINT1
    FRESET -->|"convert"| HINT1
    
    SCLOCK -.->|"used by"| REGS["seq.firreg<br/>seq.compreg"]
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:771](), [test/Conversion/FIRRTLToHW/lower-to-hw.mlir:79-94]()

## Sequential Operations

### Clock Constants

**`seq.const_clock` Operation**

Produces constant clock values (high or low).

Example from lowering:
```
// FIRRTL constant clock
%c0_clock = firrtl.specialconstant 0 : !firrtl.clock

// Lowered to Seq
%clock_low = seq.const_clock low
```

Sources: [test/Conversion/FIRRTLToHW/lower-to-hw.mlir:79]()

### Register Operations

The Seq dialect provides register operations that are produced when lowering FIRRTL register declarations.

```mermaid
graph TB
    subgraph "FIRRTL Register Operations"
        REGOP["firrtl.reg<br/>Basic register"]
        REGRSTOP["firrtl.regreset<br/>Register with reset"]
    end
    
    subgraph "Lowering Process"
        LOWER["LowerFIRRTLToHW Pass<br/>FIRRTLModuleLowering"]
    end
    
    subgraph "Seq Dialect Operations"
        FIRREG["seq.firreg<br/>FIRRTL-style register"]
        COMPREG["seq.compreg<br/>Compressible register"]
    end
    
    subgraph "Components"
        CLOCK["Clock signal<br/>!seq.clock"]
        RESET["Reset signal<br/>!hw.int<1>"]
        INPUT["Input value"]
        OUTPUT["Output value"]
    end
    
    REGOP -->|"converts to"| LOWER
    REGRSTOP -->|"converts to"| LOWER
    
    LOWER --> FIRREG
    LOWER --> COMPREG
    
    CLOCK --> FIRREG
    CLOCK --> COMPREG
    RESET --> COMPREG
    INPUT --> FIRREG
    INPUT --> COMPREG
    FIRREG --> OUTPUT
    COMPREG --> OUTPUT
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:31](), [lib/Dialect/FIRRTL/FIRRTLOps.cpp:113-114]()

## Lowering from FIRRTL

The primary source of Seq dialect operations is the lowering of FIRRTL sequential constructs. This happens in the `LowerFIRRTLToHW` pass.

### Register Lowering

FIRRTL register operations are converted to Seq dialect register operations with explicit clock and reset handling:

**FIRRTL `RegOp` → Seq Operations**

The basic FIRRTL register:
```
%reg = firrtl.reg %clock : !firrtl.clock, !firrtl.uint<32>
```

Is lowered to a Seq register with clock type preservation:
```
%reg = seq.firreg %input clock %clock : !seq.clock
```

**FIRRTL `RegResetOp` → Seq Operations with Reset**

FIRRTL register with reset:
```
%reg = firrtl.regreset %clock, %reset, %resetValue : 
  !firrtl.clock, !firrtl.uint<1>, !firrtl.uint<32>, !firrtl.uint<32>
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1-51]()

### Clock and Reset Conversion

```mermaid
graph LR
    subgraph "FIRRTL Clock Handling"
        FCLK["Clock Port<br/>in %clock: !firrtl.clock"]
        FRST["Reset Port<br/>in %reset: !firrtl.reset"]
        FARST["AsyncReset Port<br/>in %asyncreset: !firrtl.asyncreset"]
    end
    
    subgraph "Seq/HW Types After Lowering"
        SCLK["Clock Argument<br/>in %clock: !seq.clock"]
        HRST["Reset Argument<br/>in %reset: !hw.int<1>"]
        HARST["AsyncReset Argument<br/>in %asyncreset: !hw.int<1>"]
    end
    
    FCLK -->|"LowerToHW<br/>preserves type"| SCLK
    FRST -->|"LowerToHW<br/>converts to int"| HRST
    FARST -->|"LowerToHW<br/>converts to int"| HARST
```

Sources: [test/Conversion/FIRRTLToHW/lower-to-hw.mlir:64-95](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:771]()

## Integration with Other Mid-Level Dialects

The Seq dialect works in concert with HW, Comb, and SV dialects to represent complete hardware modules.

### Collaboration with HW Dialect

The HW dialect provides structural containers (modules, instances) while Seq provides the sequential elements within those structures:

```mermaid
graph TB
    subgraph "hw.module Definition"
        MOD["hw.module @Example<br/>in %clock: !seq.clock<br/>in %data: i32"]
        
        subgraph "Module Body"
            WIRE["hw.wire (structural)"]
            REG["seq.firreg (sequential)"]
            COMB_OP["comb.add (combinational)"]
        end
        
        OUTPUT["hw.output (structural)"]
    end
    
    MOD --> WIRE
    MOD --> REG
    MOD --> COMB_OP
    WIRE --> OUTPUT
    REG --> OUTPUT
    COMB_OP --> OUTPUT
    
    REG -.->|"driven by"| COMB_OP
    REG -.->|"clocked by"| CLOCK["clock signal"]
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:646-671](), [test/Conversion/FIRRTLToHW/lower-to-hw.mlir:63-100]()

### Collaboration with Comb Dialect

Combinational logic (Comb dialect) often drives sequential elements:

```
// Combinational logic
%sum = comb.add %a, %b : i32

// Sequential storage
%reg = seq.firreg %sum clock %clk : i32
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:14]()

### Emission to SystemVerilog

The Seq dialect operations are ultimately lowered to SV dialect constructs during the `PrepareForEmission` pass, then emitted as SystemVerilog:

```mermaid
graph LR
    subgraph "Seq Operations"
        FIRREG["seq.firreg %input<br/>clock %clk"]
        CONST["seq.const_clock low"]
    end
    
    subgraph "PrepareForEmission"
        PREP["Wire spilling<br/>Operation lowering"]
    end
    
    subgraph "SV Operations"
        ALWAYS["sv.always @posedge"]
        ASSIGN["sv.assign"]
        IFDEF["sv.ifdef guards"]
    end
    
    subgraph "SystemVerilog Output"
        VERILOG["always @(posedge clk)<br/>  reg <= input;"]
    end
    
    FIRREG --> PREP
    CONST --> PREP
    PREP --> ALWAYS
    PREP --> ASSIGN
    PREP --> IFDEF
    ALWAYS --> VERILOG
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:883-907](), [High-level architecture diagrams]()

## Example: Complete Register Lowering

### FIRRTL Input

```mlir
firrtl.module @RegisterExample(
  in %clock: !firrtl.clock,
  in %reset: !firrtl.uint<1>,
  in %data: !firrtl.uint<8>,
  out %q: !firrtl.uint<8>
) {
  %c0_ui8 = firrtl.constant 0 : !firrtl.uint<8>
  %reg = firrtl.regreset %clock, %reset, %c0_ui8 : 
    !firrtl.clock, !firrtl.uint<1>, !firrtl.uint<8>, !firrtl.uint<8>
  firrtl.connect %reg, %data : !firrtl.uint<8>, !firrtl.uint<8>
  firrtl.connect %q, %reg : !firrtl.uint<8>, !firrtl.uint<8>
}
```

### After LowerFIRRTLToHW

```mlir
hw.module @RegisterExample(
  in %clock: !seq.clock,
  in %reset: i1,
  in %data: i8,
  out q: i8
) {
  %c0_i8 = hw.constant 0 : i8
  %reg = seq.compreg %data, %clock reset %reset, %c0_i8 : i8
  hw.output %reg : i8
}
```

Sources: [test/Conversion/FIRRTLToHW/lower-to-hw.mlir:1-2]()

## Key Classes and Implementation Details

### Core Implementation Files

| Component | File Path | Description |
|-----------|-----------|-------------|
| Seq operations include | [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:31]() | Import of Seq dialect ops |
| Clock type usage | [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:771]() | Clock type construction in SimulationOp |
| Test coverage | [test/Conversion/FIRRTLToHW/lower-to-hw.mlir:79-94]() | Clock constant and wire examples |

### Type Relationships

```mermaid
graph TB
    subgraph "Type Hierarchy"
        BASE["Type (MLIR base)"]
        
        subgraph "FIRRTL Types"
            FCLOCK["ClockType"]
            FRESET["ResetType"]
            FASYNCRESET["AsyncResetType"]
        end
        
        subgraph "Seq Types"
            SCLOCK["ClockType"]
        end
        
        subgraph "HW Types"
            HINT["IntType"]
        end
    end
    
    BASE --> FCLOCK
    BASE --> FRESET
    BASE --> FASYNCRESET
    BASE --> SCLOCK
    BASE --> HINT
    
    FCLOCK -.->|"lowers to"| SCLOCK
    FRESET -.->|"lowers to"| HINT
    FASYNCRESET -.->|"lowers to"| HINT
```

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:771](), [test/Conversion/FIRRTLToHW/lower-to-hw.mlir:9-12]()

## Usage Patterns

### Clock Distribution

Clock signals in Seq dialect maintain their type through the hierarchy:

```
hw.module @Top(in %clk: !seq.clock) {
  %out1, %out2 = hw.instance "sub" @SubModule(clk: %clk: !seq.clock)
  hw.output
}

hw.module @SubModule(in %clk: !seq.clock, out a: i8, out b: i8) {
  %reg_a = seq.firreg %input_a clock %clk : i8
  %reg_b = seq.firreg %input_b clock %clk : i8
  hw.output %reg_a, %reg_b : i8, i8
}
```

### Reset Handling

Reset signals are converted to regular integer types but maintain semantic meaning through operation usage:

```
// With synchronous reset
%reg_sync = seq.compreg %data, %clock reset %reset, %resetval : i32

// With asynchronous reset (modeled as synchronous in Seq)
%reg_async = seq.compreg %data, %clock reset %asyncreset, %resetval : i32
```

Sources: [test/Conversion/FIRRTLToHW/lower-to-hw.mlir:64-100]()

## Verification and Simulation

The Seq dialect also interacts with verification constructs. For example, simulation operations may have clock arguments:

```mlir
verif.simulation @SimExample {
^bb0(%clk: !seq.clock, %reset: i1):
  // Simulation body using clock
}
```

This is created during lowering of FIRRTL `SimulationOp`:

Sources: [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:765-776]()

## Summary

The Seq dialect serves as the canonical representation for sequential logic in CIRCT's mid-level IR. It provides:

1. **Type safety** through dedicated `!seq.clock` type
2. **Clear semantics** for register operations with explicit clock and reset
3. **Clean abstraction** between high-level HDL (FIRRTL) and low-level emission (SV)
4. **Integration** with HW (structural) and Comb (combinational) dialects

The dialect is primarily populated by the `LowerFIRRTLToHW` pass and consumed by the `PrepareForEmission` and `ExportVerilog` passes in the compilation flow.

Sources: [High-level architecture diagrams](), [lib/Conversion/FIRRTLToHW/LowerToHW.cpp:1-880]()

---

# Page: Verilog Generation Pipeline

# Code Generation and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VerilogGeneration.md](docs/VerilogGeneration.md)
- [include/circt/Dialect/SV/SV.td](include/circt/Dialect/SV/SV.td)
- [include/circt/Dialect/SV/SVExpressions.td](include/circt/Dialect/SV/SVExpressions.td)
- [include/circt/Dialect/SV/SVInOutOps.td](include/circt/Dialect/SV/SVInOutOps.td)
- [include/circt/Dialect/SV/SVOps.h](include/circt/Dialect/SV/SVOps.h)
- [include/circt/Dialect/SV/SVStatements.td](include/circt/Dialect/SV/SVStatements.td)
- [include/circt/Dialect/SV/SVTypeDecl.td](include/circt/Dialect/SV/SVTypeDecl.td)
- [include/circt/Dialect/SV/SVVisitors.h](include/circt/Dialect/SV/SVVisitors.h)
- [include/circt/Support/LoweringOptions.h](include/circt/Support/LoweringOptions.h)
- [include/circt/Support/LoweringOptionsParser.h](include/circt/Support/LoweringOptionsParser.h)
- [lib/Bindings/Python/dialects/sv.py](lib/Bindings/Python/dialects/sv.py)
- [lib/Conversion/ExportVerilog/ExportVerilog.cpp](lib/Conversion/ExportVerilog/ExportVerilog.cpp)
- [lib/Conversion/ExportVerilog/PrepareForEmission.cpp](lib/Conversion/ExportVerilog/PrepareForEmission.cpp)
- [lib/Dialect/SV/CMakeLists.txt](lib/Dialect/SV/CMakeLists.txt)
- [lib/Dialect/SV/SVOps.cpp](lib/Dialect/SV/SVOps.cpp)
- [lib/Support/LoweringOptions.cpp](lib/Support/LoweringOptions.cpp)
- [test/Conversion/ExportVerilog/disallow-local-vars.mlir](test/Conversion/ExportVerilog/disallow-local-vars.mlir)
- [test/Conversion/ExportVerilog/hw-dialect.mlir](test/Conversion/ExportVerilog/hw-dialect.mlir)
- [test/Conversion/ExportVerilog/misc-lowering-opts.mlir](test/Conversion/ExportVerilog/misc-lowering-opts.mlir)
- [test/Conversion/ExportVerilog/name-legalize.mlir](test/Conversion/ExportVerilog/name-legalize.mlir)
- [test/Conversion/ExportVerilog/prepare-for-emission.mlir](test/Conversion/ExportVerilog/prepare-for-emission.mlir)
- [test/Conversion/ExportVerilog/sv-dialect.mlir](test/Conversion/ExportVerilog/sv-dialect.mlir)
- [test/Conversion/ExportVerilog/sv-interfaces.mlir](test/Conversion/ExportVerilog/sv-interfaces.mlir)
- [test/Conversion/ExportVerilog/verilog-basic.mlir](test/Conversion/ExportVerilog/verilog-basic.mlir)
- [test/Dialect/SV/basic.mlir](test/Dialect/SV/basic.mlir)
- [test/Dialect/SV/errors.mlir](test/Dialect/SV/errors.mlir)
- [test/firtool/firtool.fir](test/firtool/firtool.fir)
- [test/firtool/style.fir](test/firtool/style.fir)

</details>



The Code Generation and Export system in CIRCT is responsible for transforming various hardware dialects (like HW, Comb, and SV) into Verilog and SystemVerilog output. This system handles everything from preparing the IR for emission to name legalization and final code formatting. The result is synthesizable Verilog code that can be processed by downstream EDA tools.

## Architecture Overview

The Code Generation and Export system consists of several key components that work together to transform CIRCT dialects into Verilog code.

```mermaid
flowchart TB
    subgraph "Input"
        MLIR["MLIR Module with HW/SV/Comb Dialects"]
    end
    
    subgraph "Processing Pipeline"
        direction TB
        PreparePass["PrepareForEmission Pass"]
        LegalizeNames["Name Legalization"]
        ExportVerilog["ExportVerilog Pass"]
    end
    
    subgraph "Configuration"
        LoweringOptions["LoweringOptions"]
    end
    
    subgraph "Output"
        Verilog["Verilog/SystemVerilog Files"]
    end
    
    MLIR --> PreparePass
    PreparePass --> LegalizeNames
    LegalizeNames --> ExportVerilog
    ExportVerilog --> Verilog
    
    LoweringOptions --> PreparePass
    LoweringOptions --> LegalizeNames
    LoweringOptions --> ExportVerilog
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:18-68](lib/Conversion/ExportVerilog/ExportVerilog.cpp:18-68), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:8-17](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:8-17), [lib/Conversion/ExportVerilog/LegalizeNames.cpp:1-13](lib/Conversion/ExportVerilog/LegalizeNames.cpp:1-13)

## Export Process Flow

The Verilog export process follows these main steps:

```mermaid
sequenceDiagram
    participant IR as "CIRCT IR (HW/SV/Comb)"
    participant Prepare as "PrepareForEmission"
    participant Legalize as "LegalizeNames"
    participant Export as "ExportVerilog"
    participant Output as "Verilog Output"
    
    IR->>Prepare: 1. Transform IR for emission
    Note over Prepare: Spill wires, handle complex expressions,<br>prepare instance connections
    
    Prepare->>Legalize: 2. Legalize names
    Note over Legalize: Ensure all names are valid Verilog<br>and resolve naming conflicts
    
    Legalize->>Export: 3. Process modules and operations
    Note over Export: Visit each operation in the IR<br>and emit corresponding Verilog
    
    Export->>Output: 4. Generate formatted Verilog code
    Note over Output: Format with proper indentation,<br>line breaks, and comments
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:58-118](lib/Conversion/ExportVerilog/ExportVerilog.cpp:58-118), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:35-48](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:35-48)

## Key Components

### PrepareForEmission

The `PrepareForEmission` pass is the first stage in the export process. It transforms the IR to make it suitable for Verilog emission by performing several key operations:

1. **Wire Spilling**: Converts complex expressions into temporary wires to make them expressible in Verilog
2. **Instance Connections**: Ensures instance inputs and outputs have proper connections
3. **Procedural Content Handling**: Prepares procedural regions for proper emission
4. **Always-Inline Operations**: Manages operations that need to be inlined at their use sites

```mermaid
flowchart TD
    IR["Input IR"] --> PreparePass["PrepareForEmission Pass"]
    PreparePass --> SpillWires["Spill Complex Expressions to Wires"]
    PreparePass --> HandleInstances["Handle Instance Connections"]
    PreparePass --> ManageProcedural["Manage Procedural Regions"]
    PreparePass --> ProcessInline["Process Always-Inline Operations"]
    
    SpillWires --> PreparedIR["Prepared IR"]
    HandleInstances --> PreparedIR
    ManageProcedural --> PreparedIR
    ProcessInline --> PreparedIR
```

The `shouldSpillWire` function determines whether an expression needs to be converted to a wire:

[lib/Conversion/ExportVerilog/PrepareForEmission.cpp:68-74](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:68-74)

Wire spilling is performed by `lowerUsersToTemporaryWire`, which creates a wire and assigns the expression to it:

[lib/Conversion/ExportVerilog/PrepareForEmission.cpp:230-306](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:230-306)

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:49-195](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:49-195), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:307-370](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:307-370)

### Name Legalization

The name legalization process ensures that all identifiers in the generated Verilog are legal and don't conflict with keywords or other identifiers. This is handled by several key classes:

- `GlobalNameResolver`: Handles global name resolution and legalization
- `NameCollisionResolver`: Resolves conflicts between names
- `FieldNameResolver`: Handles struct field names in particular

```mermaid
classDiagram
    class GlobalNameResolver {
        +legalizeModuleNames()
        +legalizeInterfaceNames()
        +legalizeFunctionNames()
        +gatherEnumPrefixes()
    }
    
    class NameCollisionResolver {
        +getLegalName()
        +insertUsedName()
    }
    
    class GlobalNameTable {
        +getParameterVerilogName()
        +getEnumPrefix()
        +addReservedNames()
    }
    
    class FieldNameResolver {
        +getRenamedFieldName()
        +getEnumFieldName()
    }
    
    GlobalNameResolver --> GlobalNameTable: creates
    GlobalNameResolver --> NameCollisionResolver: uses
    FieldNameResolver --> GlobalNameTable: references
    NameCollisionResolver --> "LoweringOptions": references
```

The legalization process renames identifiers that conflict with Verilog keywords or other identifiers, ensuring uniqueness across the design.

Sources: [lib/Conversion/ExportVerilog/LegalizeNames.cpp:31-94](lib/Conversion/ExportVerilog/LegalizeNames.cpp:31-94), [lib/Conversion/ExportVerilog/LegalizeNames.cpp:99-140](lib/Conversion/ExportVerilog/LegalizeNames.cpp:99-140)

### ExportVerilog

The `ExportVerilog` pass is the final stage that processes the prepared IR and emits Verilog code. It includes several key components:

- `VerilogEmitter`: Main class that coordinates the emission process
- Dialect Visitors: Specific visitors for each dialect (HW, Comb, SV)
- Pretty Printing: Handles code formatting and indentation

```mermaid
flowchart TD
    ExportVerilog["ExportVerilog Pass"] --> VerilogEmitter["VerilogEmitter"]
    VerilogEmitter --> ProcessModules["Process Modules and Interfaces"]
    ProcessModules --> EmitHeader["Emit Module Headers"]
    ProcessModules --> EmitBody["Emit Module Bodies"]
    
    EmitBody --> HWVisitor["HW Dialect Visitor"]
    EmitBody --> CombVisitor["Comb Dialect Visitor"]
    EmitBody --> SVVisitor["SV Dialect Visitor"]
    
    HWVisitor --> PrettyPrinter["Pretty Printer"]
    CombVisitor --> PrettyPrinter
    SVVisitor --> PrettyPrinter
    
    PrettyPrinter --> VerilogCode["Verilog Code"]
```

The exporter uses expression precedence handling to ensure correct parenthesization:

[lib/Conversion/ExportVerilog/ExportVerilog.cpp:78-97](lib/Conversion/ExportVerilog/ExportVerilog.cpp:78-97)

Location information can be included as comments in the output:

[lib/Conversion/ExportVerilog/ExportVerilog.cpp:456-698](lib/Conversion/ExportVerilog/ExportVerilog.cpp:456-698)

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:119-218](lib/Conversion/ExportVerilog/ExportVerilog.cpp:119-218), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:699-866](lib/Conversion/ExportVerilog/ExportVerilog.cpp:699-866)

## LoweringOptions Configuration

The `LoweringOptions` class provides extensive configuration options for controlling the Verilog export process. These options affect both the preparation and emission phases.

```mermaid
classDiagram
    class LoweringOptions {
        +bool noAlwaysComb
        +bool allowExprInEventControl
        +bool disallowPackedArrays
        +bool disallowPackedStructAssignments
        +bool disallowLocalVariables
        +bool enforceVerifLabels
        +unsigned maximumNumberOfTermsPerExpression
        +unsigned emittedLineLength
        +bool explicitBitcast
        +LocationInfoStyle locationInfoStyle
        +bool disallowPortDeclSharing
        +bool disallowExpressionInliningInPorts
        +bool disallowMuxInlining
        +bool mitigateVivadoArrayIndexConstPropBug
        +bool emitWireInPorts
        +bool emitBindComments
        +bool caseInsensitiveKeywords
        +parse(StringRef options)
        +toString()
        +parseFromAttribute(ModuleOp module)
    }
    
    class LocationInfoStyle {
        <<enumeration>>
        Plain
        WrapInAtSquareBracket
        None
    }
    
    class WireSpillingHeuristic {
        <<enumeration>>
        SpillLargeTermsWithNamehints
    }
    
    LoweringOptions --> LocationInfoStyle
    LoweringOptions --> WireSpillingHeuristic
```

Key categories of options include:

1. **Language Feature Control**: Options like `noAlwaysComb` control whether SystemVerilog-specific features are used
2. **Output Formatting**: Options like `emittedLineLength` and `locationInfoStyle` control the appearance of the output
3. **Compatibility Options**: Options like `disallowPackedArrays` and `mitigateVivadoArrayIndexConstPropBug` ensure compatibility with older tools
4. **Code Generation Control**: Options like `maximumNumberOfTermsPerExpression` and `wireSpillingHeuristicSet` control how code is generated

The options can be set programmatically or via command-line flags with the `--lowering-options` flag.

Sources: [include/circt/Support/LoweringOptions.h:12-173](include/circt/Support/LoweringOptions.h:12-173), [lib/Support/LoweringOptions.cpp:24-208](lib/Support/LoweringOptions.cpp:24-208)

## Wire Spilling and Expression Handling

One of the most important aspects of the export process is handling complex expressions. The system uses several heuristics to determine when to "spill" an expression to a wire:

```mermaid
flowchart TD
    Expression["Expression in IR"] --> CheckInline{"Can be inlined?"}
    CheckInline -->|Yes| Inline["Emit inline"]
    CheckInline -->|No| SpillWire["Spill to wire"]
    
    CheckInline --> CheckTerms{"Too many terms?"}
    CheckTerms -->|Yes| SpillWire
    
    CheckInline --> CheckUses{"Multiple uses?"}
    CheckUses -->|Yes| SpillWire
    
    CheckInline --> CheckStructure{"Structural constraints?"}
    CheckStructure -->|Yes| SpillWire
    
    SpillWire --> Wire["Temporary wire declaration"]
    Wire --> UseWire["Use wire reference"]
```

Several key functions determine whether an expression should be inlined or spilled:

- `isExpressionEmittedInline`: Determines if an expression can be emitted inline
- `isExpressionUnableToInline`: Checks if an expression can never be inlined due to Verilog structural constraints
- `isDuplicatableExpression`: Checks if an expression can be duplicated when it has multiple uses

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:870-894](lib/Conversion/ExportVerilog/ExportVerilog.cpp:870-894), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:730-817](lib/Conversion/ExportVerilog/ExportVerilog.cpp:730-817)

## Name Handling and Symbol References

The system carefully manages names and symbol references throughout the export process:

```mermaid
flowchart TD
    Symbol["Symbol in IR"] --> IsKeyword{"Is Verilog keyword?"}
    IsKeyword -->|Yes| Rename["Append suffix (e.g., '_0')"]
    IsKeyword -->|No| CheckCollision{"Name collision?"}
    
    CheckCollision -->|Yes| Rename
    CheckCollision -->|No| UseOriginal["Use original name"]
    
    Rename --> UpdateReferences["Update all references"]
    UseOriginal --> UpdateReferences
    
    UpdateReferences --> EmitVerilog["Emit to Verilog"]
```

The system maintains a global name table to track renamed symbols and ensure consistent use throughout the generated code:

[lib/Conversion/ExportVerilog/ExportVerilogInternals.h:42-86](lib/Conversion/ExportVerilog/ExportVerilogInternals.h:42-86)

The `getVerilogValueName` function retrieves the Verilog name for a value:

[lib/Conversion/ExportVerilog/ExportVerilog.cpp:976-988](lib/Conversion/ExportVerilog/ExportVerilog.cpp:976-988)

Sources: [lib/Conversion/ExportVerilog/LegalizeNames.cpp:141-446](lib/Conversion/ExportVerilog/LegalizeNames.cpp:141-446)

## Usage Examples

The Code Generation and Export system is typically used through the `ExportVerilog` pass or the `firtool` command-line utility. Here are some basic usage patterns:

1. **Using the pass in MLIR-based tools**:
```
circt-opt input.mlir -export-verilog > output.sv
```

2. **Using with specific lowering options**:
```
circt-opt input.mlir --test-apply-lowering-options='options=noAlwaysComb,emittedLineLength=120' -export-verilog
```

3. **With firtool** (for FIRRTL input):
```
firtool input.fir --lowering-options=disallowLocalVariables --verilog > output.sv
```

The lowering options can be embedded directly in the IR using an attribute:

[lib/Support/LoweringOptions.cpp:196-208](lib/Support/LoweringOptions.cpp:196-208)

Sources: [test/firtool/style.fir:1-12](test/firtool/style.fir:1-12), [docs/VerilogGeneration.md:53-75](docs/VerilogGeneration.md:53-75)

## Common Challenges and Solutions

The Verilog export system addresses several common challenges in generating high-quality Verilog code:

1. **Expression Complexity**: Handles complex expressions by spilling to temporary wires when needed
2. **Name Collisions**: Resolves conflicts between identifiers and with Verilog keywords
3. **Tool Compatibility**: Provides options to ensure compatibility with various Verilog tools
4. **Location Information**: Preserves source location information as comments in the output
5. **Code Formatting**: Uses a sophisticated pretty-printing system for readable output

The system addresses compatibility issues with options like `disallowLocalVariables` for older Verilog tools:

[test/Conversion/ExportVerilog/disallow-local-vars.mlir:1-17](test/Conversion/ExportVerilog/disallow-local-vars.mlir:1-17)

Sources: [docs/VerilogGeneration.md:13-40](docs/VerilogGeneration.md:13-40)

## Related Systems

The Code Generation and Export system interfaces with several other CIRCT systems:

1. For FIRRTL Dialect lowering to HW and emission, see [FIRRTL to HW Lowering](#2.4)
2. For SystemVerilog import via the Moore dialect, see [SystemVerilog to CIRCT Conversion](#6.2)

The system is built on top of the core hardware dialects (HW, Comb, SV) and their visitors:

[lib/Conversion/ExportVerilog/ExportVerilog.cpp:19-34](lib/Conversion/ExportVerilog/ExportVerilog.cpp:19-34)

---

# Page: Preparation and IR Legalization

# Preparation and IR Legalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VerilogGeneration.md](docs/VerilogGeneration.md)
- [include/circt/Dialect/SV/SV.td](include/circt/Dialect/SV/SV.td)
- [include/circt/Dialect/SV/SVExpressions.td](include/circt/Dialect/SV/SVExpressions.td)
- [include/circt/Dialect/SV/SVInOutOps.td](include/circt/Dialect/SV/SVInOutOps.td)
- [include/circt/Dialect/SV/SVOps.h](include/circt/Dialect/SV/SVOps.h)
- [include/circt/Dialect/SV/SVStatements.td](include/circt/Dialect/SV/SVStatements.td)
- [include/circt/Dialect/SV/SVTypeDecl.td](include/circt/Dialect/SV/SVTypeDecl.td)
- [include/circt/Dialect/SV/SVVisitors.h](include/circt/Dialect/SV/SVVisitors.h)
- [include/circt/Support/LoweringOptions.h](include/circt/Support/LoweringOptions.h)
- [include/circt/Support/LoweringOptionsParser.h](include/circt/Support/LoweringOptionsParser.h)
- [lib/Bindings/Python/dialects/sv.py](lib/Bindings/Python/dialects/sv.py)
- [lib/Conversion/ExportVerilog/ExportVerilog.cpp](lib/Conversion/ExportVerilog/ExportVerilog.cpp)
- [lib/Conversion/ExportVerilog/PrepareForEmission.cpp](lib/Conversion/ExportVerilog/PrepareForEmission.cpp)
- [lib/Dialect/SV/CMakeLists.txt](lib/Dialect/SV/CMakeLists.txt)
- [lib/Dialect/SV/SVOps.cpp](lib/Dialect/SV/SVOps.cpp)
- [lib/Support/LoweringOptions.cpp](lib/Support/LoweringOptions.cpp)
- [test/Conversion/ExportVerilog/disallow-local-vars.mlir](test/Conversion/ExportVerilog/disallow-local-vars.mlir)
- [test/Conversion/ExportVerilog/hw-dialect.mlir](test/Conversion/ExportVerilog/hw-dialect.mlir)
- [test/Conversion/ExportVerilog/misc-lowering-opts.mlir](test/Conversion/ExportVerilog/misc-lowering-opts.mlir)
- [test/Conversion/ExportVerilog/name-legalize.mlir](test/Conversion/ExportVerilog/name-legalize.mlir)
- [test/Conversion/ExportVerilog/prepare-for-emission.mlir](test/Conversion/ExportVerilog/prepare-for-emission.mlir)
- [test/Conversion/ExportVerilog/sv-dialect.mlir](test/Conversion/ExportVerilog/sv-dialect.mlir)
- [test/Conversion/ExportVerilog/sv-interfaces.mlir](test/Conversion/ExportVerilog/sv-interfaces.mlir)
- [test/Conversion/ExportVerilog/verilog-basic.mlir](test/Conversion/ExportVerilog/verilog-basic.mlir)
- [test/Dialect/SV/basic.mlir](test/Dialect/SV/basic.mlir)
- [test/Dialect/SV/errors.mlir](test/Dialect/SV/errors.mlir)
- [test/firtool/firtool.fir](test/firtool/firtool.fir)
- [test/firtool/style.fir](test/firtool/style.fir)

</details>



## Purpose and Scope

This page documents the **PrepareForEmission** pass, which is the first phase of the Verilog generation pipeline. This pass transforms and legalizes the IR to ensure it can be correctly emitted as Verilog/SystemVerilog. Unlike the emission phase (see [5.2](#5.2)), this pass modifies the IR extensively to resolve structural issues, introduce temporary wires, and apply code quality heuristics.

The preparation phase is critical because the emission phase operates in parallel across modules and cannot modify the IR. All transformations necessary for correct Verilog output must happen during preparation.

## Overview

The `PrepareForEmission` pass performs IR legalization and transformations in a single walk through the module hierarchy. Its primary responsibilities include:

1. **Wire Spilling**: Converting expressions into temporary wires when they cannot be emitted inline
2. **Instance Port Legalization**: Ensuring instance inputs are driven by wires/ports and outputs connect to wires
3. **Procedural Region Handling**: Hoisting or rewriting operations in procedural contexts
4. **Declaration Placement**: Moving declarations to appropriate locations
5. **Prettification**: Applying heuristics to improve output readability

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:1-18]()

## Preparation Pass Architecture

```mermaid
graph TB
    Input["Input IR<br/>(HW/Comb/Seq/SV)"]
    PrepPass["PrepareForEmission Pass"]
    Output["Legalized IR<br/>(Ready for Emission)"]
    
    Input --> PrepPass
    PrepPass --> Output
    
    subgraph PrepPass["PrepareForEmission Pass"]
        direction TB
        Phase1["Phase 1: Wire Spilling<br/>shouldSpillWire()"]
        Phase2["Phase 2: Instance Legalization<br/>spillWiresForInstanceInputs()<br/>lowerInstanceResults()"]
        Phase3["Phase 3: Procedural Handling<br/>hoistNonSideEffectExpr()<br/>rewriteSideEffectingExpr()"]
        Phase4["Phase 4: Expression Lowering<br/>lowerAlwaysInlineOperation()<br/>lowerFullyAssociativeOp()"]
        Phase5["Phase 5: Prettification<br/>prettifyAfterLegalization()"]
        
        Phase1 --> Phase2
        Phase2 --> Phase3
        Phase3 --> Phase4
        Phase4 --> Phase5
    end
    
    Options["LoweringOptions<br/>Configuration"]
    Options -.configures.-> PrepPass
```

**Preparation Pass Execution Flow**

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:1-850]()

## Wire Spilling and Temporary Creation

Wire spilling is the process of converting an expression into a temporary wire when it cannot be emitted inline. This is necessary for several reasons:

- **Verilog Restrictions**: Some contexts require simple wire names (e.g., bit-select operands, event control)
- **Multiple Uses**: Expressions with multiple uses that aren't duplicatable
- **Complexity Control**: Large expressions that exceed term limits
- **Tool Compatibility**: Operations unsupported by certain EDA tools

```mermaid
graph TD
    Expr["Expression Operation"]
    Check1{"isVerilogExpression()?"}
    Check2{"isExpressionEmittedInline()?"}
    Check3{"shouldSpillWire()?"}
    Inline["Emit Inline"]
    Spill["lowerUsersToTemporaryWire()"]
    
    Expr --> Check1
    Check1 -->|No| Inline
    Check1 -->|Yes| Check2
    Check2 -->|Yes| Check3
    Check2 -->|No| Spill
    Check3 -->|Yes| Spill
    Check3 -->|No| Inline
    
    subgraph "shouldSpillWire() Criteria"
        C1["- Not a port/wire read"]
        C2["- Not simple expression"]
        C3["- Used in bit-select"]
        C4["- Used in event control"]
        C5["- Multiple uses + not duplicatable"]
        C6["- Exceeds term limit"]
    end
    
    subgraph "Spill Process"
        CreateWire["Create sv.wire or sv.logic"]
        CreateAssign["Create sv.assign or sv.bpassign"]
        ReplaceUses["Replace uses with read_inout"]
    end
    
    Spill --> CreateWire
    CreateWire --> CreateAssign
    CreateAssign --> ReplaceUses
```

**Wire Spilling Decision Tree**

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:68-74](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:730-822](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:873-900]()

### Wire Creation Functions

The pass provides several functions for creating temporary wires:

| Function | Purpose | Wire Type | Region Type |
|----------|---------|-----------|-------------|
| `lowerUsersToTemporaryWire()` | General expression spilling | `sv.wire` or `sv.logic` | Graph or Procedural |
| `spillWiresForInstanceInputs()` | Instance input legalization | `sv.wire` | Graph (module body) |
| `lowerInstanceResults()` | Instance output legalization | `sv.wire` | Graph (module body) |
| `lowerFunctionCallResults()` | Function call output handling | `sv.wire` or `sv.logic` | Graph or Procedural |

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:224-306](), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:83-109](), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:150-195]()

### Example: Wire Spilling for Multiple Uses

```mlir
// Before preparation
%result = comb.add %a, %b : i8
%use1 = comb.xor %result, %c : i8
%use2 = comb.and %result, %d : i8
%use3 = comb.or %result, %e : i8

// After preparation (if not duplicatable)
%temp_wire = sv.wire : !hw.inout<i8>
%result = comb.add %a, %b : i8
sv.assign %temp_wire, %result : i8
%temp_read1 = sv.read_inout %temp_wire : !hw.inout<i8>
%use1 = comb.xor %temp_read1, %c : i8
%temp_read2 = sv.read_inout %temp_wire : !hw.inout<i8>
%use2 = comb.and %temp_read2, %d : i8
// ...
```

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:224-306]()

## Instance Port Legalization

Hardware instances have strict requirements on how their ports are connected. The preparation pass ensures:

1. **Instance Inputs**: Must be driven by simple wire reads or module ports
2. **Instance Outputs**: Must drive wires (not used directly in expressions)

```mermaid
graph LR
    subgraph "Before Legalization"
        A1["Complex Expression"]
        I1["hw.instance"]
        U1["Direct Users"]
        
        A1 -->|operand| I1
        I1 -->|result| U1
    end
    
    subgraph "After Legalization"
        E2["Expression"]
        W2["sv.wire"]
        A2["sv.assign"]
        R2["sv.read_inout"]
        I2["hw.instance"]
        W3["sv.wire"]
        A3["sv.assign"]
        R3["sv.read_inout"]
        U2["Users"]
        
        E2 --> A2
        A2 --> W2
        W2 --> R2
        R2 -->|simple operand| I2
        I2 -->|result| A3
        A3 --> W3
        W3 --> R3
        R3 --> U2
    end
```

**Instance Port Legalization Transformation**

### Instance Input Processing

The function `spillWiresForInstanceInputs()` processes each operand of an instance:

```cpp
// Simplified logic from PrepareForEmission.cpp
for (size_t opNum = 0; opNum < instance.getNumOperands(); ++opNum) {
  auto src = instance.getOperand(opNum);
  
  if (isSimpleReadOrPort(src))
    continue;  // Already legal
    
  // Create temporary wire
  auto newWire = sv::WireOp::create(builder, src.getType(), name);
  auto newWireRead = ReadInOutOp::create(builder, newWire);
  auto connect = AssignOp::create(builder, newWire, src);
  
  instance.setOperand(opNum, newWireRead);
}
```

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:83-109]()

### Instance Output Processing

The function `lowerInstanceResults()` handles instance outputs:

- Creates a wire for each output
- Assigns the instance result to the wire
- Replaces all uses with reads from the wire
- Special case: Single use going directly to `hw.output` is not changed

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:150-195]()

### Helper Function: `isSimpleReadOrPort()`

This function determines if a value is already in a legal form for instance inputs:

- Returns `true` for block arguments (module ports)
- Returns `true` for reads from `sv.wire`, `sv.reg`, or `sv.logic`
- Returns `false` for complex expressions

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:50-65]()

## Procedural Region Handling

SystemVerilog has different rules for procedural regions (inside `always`, `initial`, etc.) versus graph regions. The preparation pass handles these differences:

### Procedural vs Non-Procedural Regions

| Aspect | Procedural Region | Non-Procedural Region |
|--------|-------------------|----------------------|
| Examples | `sv.always`, `sv.initial`, `sv.alwaysff` | `hw.module` body |
| Declarations | `sv.logic` (automatic) | `sv.wire`, `sv.reg` |
| Assignments | `sv.bpassign` (blocking) | `sv.assign` (continuous) |
| Expression Constraints | More restrictive | More permissive |

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:114-141]()

### Hoisting Non-Side-Effect Expressions

The function `hoistNonSideEffectExpr()` moves expressions from procedural regions to graph regions when `disallowLocalVariables` option is set:

```mermaid
graph TD
    Op["Operation in Procedural Region"]
    Check1{"disallowLocalVariables?"}
    Check2{"isExpressionAlwaysInline()?"}
    Check3{"Can hoist to top?"}
    Stay["Keep in place"]
    Hoist["Move to parent"]
    HoistTop["Move to module top"]
    
    Op --> Check1
    Check1 -->|No| Stay
    Check1 -->|Yes| Check2
    Check2 -->|Yes + InOut| Check3
    Check2 -->|No| Check3
    Check3 -->|Yes| HoistTop
    Check3 -->|No| Hoist
```

**Expression Hoisting Logic**

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:509-563]()

### Rewriting Side-Effecting Expressions

Side-effecting expressions in procedural regions must be handled specially when `disallowLocalVariables` is enabled:

1. Create a `sv.reg` at the top level
2. Replace all uses with a `sv.read_inout` of the reg
3. Add a `sv.bpassign` after the expression to assign to the reg

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:472-507]()

## Expression Inlining Control

The preparation pass manages which expressions are emitted inline versus spilled to wires.

### Always-Inline Operations

Some operations must always be inlined or duplicated at their use sites:

- Constants (`hw.constant`)
- Simple extracts (`comb.extract`)
- Array/struct access with constant indices
- Small verbatim expressions
- XMR references (`sv.xmr`, `sv.xmrref`)

The function `lowerAlwaysInlineOperation()` handles these by duplicating the operation at each use site if it has multiple uses.

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:308-370](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:130-187]()

### Unable to Inline

The function `isExpressionUnableToInline()` determines if an operation cannot be inlined:

| Reason | Example | Action |
|--------|---------|--------|
| Bitcast dimension mismatch | Bitcast changes structure | Spill to wire |
| Struct/union creation | `hw.struct_create` | Spill to wire |
| Aggregate constants | `hw.aggregate_constant` | Spill to wire |
| Bit-select source | Used as operand[0] of extract | Spill to wire |
| Event control | Used in sensitivity list | Spill to wire |
| Long verbatim | >32 characters | Spill to wire |

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:730-822]()

### Variadic Operation Lowering

Variadic fully-associative operations (like `comb.add` with 3+ operands) are lowered to binary trees:

```cpp
// Before: %result = comb.add %a, %b, %c, %d : i8
// After:
//   %0 = comb.add %a, %b : i8
//   %1 = comb.add %c, %d : i8  
//   %result = comb.add %0, %1 : i8
```

This is done by `lowerFullyAssociativeOp()` which recursively splits operands.

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:383-421]()

## Prettification and Heuristics

After basic legalization, the pass applies heuristics to improve output quality.

### EmittedExpressionStateManager

This class tracks the AST size of expressions to make spilling decisions:

```cpp
struct EmittedExpressionState {
  size_t size = 0;  // Number of terms in expression tree
  
  void mergeState(const EmittedExpressionState &state) {
    size += state.size;
  }
};
```

The manager visits operations and computes expression sizes recursively. Large expressions are spilled based on:

- `maximumNumberOfTermsPerExpression` option (default: 256 terms)
- `wireSpillingHeuristic` settings
- `sv.namehint` attributes

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:582-777]()

### Prettification Process

The function `prettifyAfterLegalization()` walks the IR after basic legalization:

1. Calculate expression sizes using `EmittedExpressionStateManager`
2. Apply heuristic-based wire spilling
3. Move declarations to block start if `disallowDeclAssignments` is set

```mermaid
graph TD
    Block["Block in Module"]
    Walk["Walk Operations"]
    Check1{"isVerilogExpression()?"}
    Check2{"shouldSpillWireBasedOnState()?"}
    Spill["lowerUsersToTemporaryWire()"]
    Recurse["Recurse into regions"]
    MoveDecl["Move declarations to top<br/>(if disallowDeclAssignments)"]
    Next["Next Operation"]
    
    Block --> Walk
    Walk --> Check1
    Check1 -->|Yes| Check2
    Check1 -->|No| Recurse
    Check2 -->|Yes| Spill
    Check2 -->|No| Recurse
    Spill --> Recurse
    Recurse --> Next
    Next --> Walk
    Walk -->|Done| MoveDecl
```

**Prettification Walk Algorithm**

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:779-816]()

### Heuristics for Wire Spilling

The `shouldSpillWireBasedOnState()` function applies several heuristics:

1. **Term Limit**: Spill if expression exceeds `maximumNumberOfTermsPerExpression`
2. **Namehint Heuristic**: Spill expressions with `sv.namehint` that don't start with `_`
3. **Named Term Limit**: For namehints starting with `_`, spill if size exceeds `wireSpillingNamehintTermLimit`

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:727-777]()

### Reusing Existing Wires

The function `reuseExistingInOut()` optimizes wire usage:

- If an expression has exactly one `sv.assign` use and other uses
- Replace other uses with reads from the assigned wire
- Avoids creating duplicate wires

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:676-725]()

## Configuration via LoweringOptions

The `LoweringOptions` class controls preparation behavior:

| Option | Default | Effect |
|--------|---------|--------|
| `disallowLocalVariables` | false | Forces hoisting out of procedural regions |
| `disallowExpressionInliningInPorts` | false | Always spill port-connected expressions |
| `disallowMuxInlining` | false | Always spill `comb.mux` operations |
| `allowExprInEventControl` | false | Allows expressions in sensitivity lists |
| `maximumNumberOfTermsPerExpression` | 256 | Term limit for spilling |
| `wireSpillingHeuristicSet` | empty | Enabled heuristics |
| `wireSpillingNamehintTermLimit` | 100 | Term limit for namehint heuristic |
| `disallowDeclAssignments` | false | Moves declarations to block start |
| `emittedLineLength` | 90 | Target line length for formatting |

Sources: [include/circt/Support/LoweringOptions.h:63-139](), [lib/Support/LoweringOptions.cpp:52-135]()

### Setting Options

Options can be set via:

1. **Command-line**: `--test-apply-lowering-options='options=...'`
2. **Module attribute**: `circt.loweringOptions` string attribute
3. **API**: Directly constructing `LoweringOptions` object

Example command-line usage:
```bash
circt-opt --test-apply-lowering-options='options=disallowLocalVariables,maximumNumberOfTermsPerExpression=100' input.mlir
```

Sources: [lib/Support/LoweringOptions.cpp:24-27](), [lib/Support/LoweringOptions.cpp:52-135]()

## Key Helper Functions

### Name Inference

The function `inferStructuralNameForTemporary()` generates names for temporary wires:

- Looks for `sv.namehint` attribute
- Falls back to operation name patterns
- Adds prefixes like `_` for internal temporaries

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:296-299]()

### Procedural Region Detection

Several helper functions identify procedural contexts:

- `findParentInNonProceduralRegion()`: Finds first parent in graph region
- `findLogicOpInsertionPoint()`: Finds where to insert `sv.logic` declarations
- Operations with `ProceduralRegion` trait: `sv.always`, `sv.initial`, `sv.alwaysff`

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:458-470](), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:372-381]()

### Movable Declaration Check

The function `isMovableDeclaration()` identifies declarations that can be safely moved:

- Must have `InOutType` or `sv::InterfaceType` result
- All operands must be constant expressions
- Used for declaration hoisting to block start

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:565-576]()

## Special Transformations

### Add with Negative Constant Rewrite

The function `rewriteAddWithNegativeConstant()` transforms:
```
%result = comb.add %a, %neg_const
// becomes:
%pos_const = hw.constant <negated value>
%result = comb.sub %a, %pos_const
```

This produces prettier Verilog: `a - 5` instead of `a + -5`.

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:423-438]()

### Struct Explode Lowering

The function `lowerStructExplodeOp()` replaces `hw.struct_explode` with individual `hw.struct_extract` operations for each field.

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:440-456]()

### Wire Declaration Lowering

For `hw.wire` operations, the pass applies special handling:

- Converts to `sv.wire` with separate assignment
- Determines optimal placement for declaration and assignment
- Handles initialization values

This is managed by the `WireLowering` structure and related functions.

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:818-956]()

## Summary

The `PrepareForEmission` pass is a critical legalization and transformation phase that:

1. **Ensures Correctness**: Transforms IR to meet Verilog syntactic requirements
2. **Enables Parallelism**: Produces immutable IR for parallel emission
3. **Improves Quality**: Applies heuristics for readable output
4. **Handles Tool Quirks**: Accommodates various EDA tool limitations

The pass operates as a single pre-emission walk, coordinating multiple transformation concerns through helper functions and configuration options. Its output is ready for the parallel emission phase documented in [5.2](#5.2).

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:1-1500]()

---

# Page: Verilog Export and Emission

# Verilog Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VerilogGeneration.md](docs/VerilogGeneration.md)
- [include/circt/Dialect/SV/SV.td](include/circt/Dialect/SV/SV.td)
- [include/circt/Dialect/SV/SVExpressions.td](include/circt/Dialect/SV/SVExpressions.td)
- [include/circt/Dialect/SV/SVInOutOps.td](include/circt/Dialect/SV/SVInOutOps.td)
- [include/circt/Dialect/SV/SVOps.h](include/circt/Dialect/SV/SVOps.h)
- [include/circt/Dialect/SV/SVStatements.td](include/circt/Dialect/SV/SVStatements.td)
- [include/circt/Dialect/SV/SVTypeDecl.td](include/circt/Dialect/SV/SVTypeDecl.td)
- [include/circt/Dialect/SV/SVVisitors.h](include/circt/Dialect/SV/SVVisitors.h)
- [include/circt/Support/LoweringOptions.h](include/circt/Support/LoweringOptions.h)
- [include/circt/Support/LoweringOptionsParser.h](include/circt/Support/LoweringOptionsParser.h)
- [lib/Bindings/Python/dialects/sv.py](lib/Bindings/Python/dialects/sv.py)
- [lib/Conversion/ExportVerilog/ExportVerilog.cpp](lib/Conversion/ExportVerilog/ExportVerilog.cpp)
- [lib/Conversion/ExportVerilog/PrepareForEmission.cpp](lib/Conversion/ExportVerilog/PrepareForEmission.cpp)
- [lib/Dialect/SV/CMakeLists.txt](lib/Dialect/SV/CMakeLists.txt)
- [lib/Dialect/SV/SVOps.cpp](lib/Dialect/SV/SVOps.cpp)
- [lib/Support/LoweringOptions.cpp](lib/Support/LoweringOptions.cpp)
- [test/Conversion/ExportVerilog/disallow-local-vars.mlir](test/Conversion/ExportVerilog/disallow-local-vars.mlir)
- [test/Conversion/ExportVerilog/hw-dialect.mlir](test/Conversion/ExportVerilog/hw-dialect.mlir)
- [test/Conversion/ExportVerilog/misc-lowering-opts.mlir](test/Conversion/ExportVerilog/misc-lowering-opts.mlir)
- [test/Conversion/ExportVerilog/name-legalize.mlir](test/Conversion/ExportVerilog/name-legalize.mlir)
- [test/Conversion/ExportVerilog/prepare-for-emission.mlir](test/Conversion/ExportVerilog/prepare-for-emission.mlir)
- [test/Conversion/ExportVerilog/sv-dialect.mlir](test/Conversion/ExportVerilog/sv-dialect.mlir)
- [test/Conversion/ExportVerilog/sv-interfaces.mlir](test/Conversion/ExportVerilog/sv-interfaces.mlir)
- [test/Conversion/ExportVerilog/verilog-basic.mlir](test/Conversion/ExportVerilog/verilog-basic.mlir)
- [test/Dialect/SV/basic.mlir](test/Dialect/SV/basic.mlir)
- [test/Dialect/SV/errors.mlir](test/Dialect/SV/errors.mlir)
- [test/firtool/firtool.fir](test/firtool/firtool.fir)
- [test/firtool/style.fir](test/firtool/style.fir)

</details>



The Verilog Export System is responsible for generating SystemVerilog and Verilog code from CIRCT's internal IR representations. This system handles the conversion of dialects such as HW, Comb, and SV into valid, human-readable Verilog/SystemVerilog code that can be consumed by downstream EDA tools. For information about the HW to LLVM conversion, see [HW to LLVM Conversion](#4.2).

## System Architecture

The Verilog Export System is structured into distinct phases to separate concerns and enable parallel processing during emission. The system follows a "prepare, then emit" architecture that ensures modifications to the IR occur before the parallel emission phase.

```mermaid
flowchart TD
    subgraph "Input IR"
        HW["HW Dialect"]
        Comb["Comb Dialect"]
        SV["SV Dialect"]
    end
    
    subgraph "Export Verilog Pipeline"
        direction LR
        Prepare["Prepare For Emission"]
        Legalize["Legalize Names"]
        Export["Export Verilog"]
    end
    
    subgraph "Configuration"
        Options["LoweringOptions"]
    end
    
    HW --> Prepare
    Comb --> Prepare
    SV --> Prepare
    Options --> Prepare
    Options --> Legalize
    Options --> Export
    
    Prepare --> Legalize --> Export
    
    Export --> VerilogOutput["Verilog/SystemVerilog Files"]
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:11-15](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:18-36](), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:8-16]()

## Export Process Phases

The export process consists of three main phases:

### 1. Preparation Phase

The preparation phase transforms the IR to make it suitable for emission. This phase runs before the emission phase and is allowed to mutate the IR. Key tasks include:

- Introducing temporary wires for complex expressions
- Resolving cyclic dependencies
- Handling always-inline operations
- Ensuring proper ordering of statements
- Lowering of variadic operations into binary operations
- Spilling function call results to wires

```mermaid
flowchart LR
    IR["Input IR"] --> PreparePass["PrepareForEmission Pass"]
    PreparePass --> DependencyFix["Fix Cyclic Dependencies"]
    DependencyFix --> SpillWires["Spill Complex Expressions to Wires"]
    SpillWires --> TemporaryCreate["Create Temporary Variables"]
    TemporaryCreate --> LegalIR["IR Ready for Emission"]
```

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:8-16](), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:230-306](), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:379-460]()

### 2. Name Legalization Phase

This phase ensures all identifiers in the design are legal Verilog names and do not conflict with Verilog keywords or other identifiers. Key tasks include:

- Renaming modules, interfaces, and variables with illegal names
- Resolving name collisions
- Handling reserved names
- Managing field names in structs
- Creating name uniquification with numeric suffixes when needed

```mermaid
flowchart TD
    IR["IR with Original Names"] --> NameLegalizer["Name Legalization Pass"]
    NameLegalizer --> CheckKeywords["Check for Verilog Keywords"]
    CheckKeywords --> ReservedCheck["Check Reserved Names"]
    ReservedCheck --> Uniquify["Uniquify Colliding Names"]
    Uniquify --> LegalIR["IR with Legal Names"]
```

Sources: [lib/Conversion/ExportVerilog/LegalizeNames.cpp:9-11](), [lib/Conversion/ExportVerilog/LegalizeNames.cpp:40-45]()

### 3. Emission Phase

The emission phase walks the IR and produces Verilog output. This phase operates in parallel across multiple modules and is not allowed to modify the IR. Key features include:

- Pretty printing with indentation and line wrapping
- Expression precedence handling
- Parallel emission of modules
- Location information inclusion
- Proper Verilog syntax for different constructs

```mermaid
flowchart TD
    IR["IR with Legal Names"] --> ParallelEmitter["Parallel Emission"]
    ParallelEmitter --> Modules["Module Emission"]
    ParallelEmitter --> Interfaces["Interface Emission"]
    
    Modules --> Declarations["Declaration Emission"]
    Modules --> Logic["Logic Emission"]
    Modules --> Instances["Instance Emission"]
    
    Declarations --> Output["Verilog Output Files"]
    Logic --> Output
    Instances --> Output
    Interfaces --> Output
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:11-15](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:74-93]()

## Key Components

### VerilogEmitterState

The `VerilogEmitterState` class maintains the mutable state shared across various emitters. It manages:

- The current indentation level
- Output file handling
- Cached information about operations
- Symbol caching
- Expression emission context

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:995-1016]()

### SharedEmitterState

Manages state that is shared between multiple emitter instances, enabling parallel emission of modules.

### GlobalNameTable

The `GlobalNameTable` class keeps track of global names at the module/interface level. It is built during a global pass over the entire design and then frozen to allow concurrent access during parallel emission.

Key responsibilities:
- Tracking renamed parameters
- Managing enum prefixes
- Maintaining a list of reserved names

```mermaid
classDiagram
    class GlobalNameTable {
        +getParameterVerilogName(module, paramName)
        +getEnumPrefix(type)
        +addReservedNames(nameResolver)
        -renamedParams: Map
        -enumPrefixes: Map
        -reservedNames: Set
    }
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilogInternals.h:43-86](), [lib/Conversion/ExportVerilog/LegalizeNames.cpp:31-34]()

### NameCollisionResolver

The `NameCollisionResolver` class handles name conflicts and produces legal Verilog identifiers.

Key responsibilities:
- Checking against Verilog keywords
- Generating unique names when conflicts occur
- Tracking used names
- Providing legal name alternatives

```mermaid
classDiagram
    class NameCollisionResolver {
        +getLegalName(originalName)
        +insertUsedName(name)
        -nextGeneratedNameIDs: Map
    }
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilogInternals.h:92-117](), [lib/Conversion/ExportVerilog/LegalizeNames.cpp:40-45]()

### LoweringOptions

The `LoweringOptions` class provides configuration options that control how Verilog is generated. These options allow customization of the export process to accommodate different EDA tool requirements and coding styles.

```mermaid
classDiagram
    class LoweringOptions {
        +parse(options, errorHandler)
        +toString()
        +setAsAttribute(module)
        +parseFromAttribute(module)
        +noAlwaysComb: bool
        +allowExprInEventControl: bool
        +disallowPackedArrays: bool
        +disallowLocalVariables: bool
        +emittedLineLength: int
        +explicitBitcast: bool
        +maximumNumberOfTermsPerExpression: int
        +locationInfoStyle: enum
    }
```

Sources: [lib/Support/LoweringOptions.cpp:24-31](), [include/circt/Support/LoweringOptions.h:62-89]()

## Precedence Handling

The Verilog Export System carefully manages operator precedence to ensure correct Verilog code generation. This is essential because incorrect handling of precedence can lead to semantically different code than intended.

```mermaid
flowchart TD
    subgraph "Verilog Operator Precedence"
        direction TB
        HighestPrec["Symbol (Highest)"]
        Selection["Selection (., [], $signed())"]
        Unary["Unary Operators (~, -, &, |, ^)"]
        Multiply["Multiplication (*, /, %)"]
        Addition["Addition (+, -)"]
        Shift["Shift (<<, >>, >>>, <<<)"]
        Comparison["Comparison (<, <=, >, >=)"]
        Equality["Equality (==, !=)"]
        BitwiseAnd["Bitwise AND (&)"]
        BitwiseXor["Bitwise XOR (^)"]
        BitwiseOr["Bitwise OR (|)"]
        LogicalAnd["Logical AND (&&)"]
        LogicalOr["Logical OR (||)"]
        Conditional["Conditional (?:)"]
    end
```

The emitter uses a `SubExprInfo` structure to track precedence and signedness information for each subexpression:

```mermaid
classDiagram
    class SubExprInfo {
        +precedence: VerilogPrecedence
        +signedness: SubExprSignResult
    }
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:78-116]()

## Configuration Options

The Verilog Export System provides extensive configuration options through the `LoweringOptions` class. These options allow users to customize the output for different EDA tools and coding standards.

| Option | Description | Default |
|--------|-------------|---------|
| `noAlwaysComb` | Emits `always @(*)` instead of `always_comb` | false |
| `allowExprInEventControl` | Allows expressions in sensitivity lists | false |
| `disallowPackedArrays` | Eliminates packed arrays for tools that don't support them | false |
| `disallowLocalVariables` | Avoids emitting local variables in procedural blocks | false |
| `emittedLineLength` | Maximum line length for emitted Verilog | 80 |
| `explicitBitcast` | Uses explicit casting for different bit widths | false |
| `maximumNumberOfTermsPerExpression` | Limits expression size before splitting | 8 |
| `locationInfoStyle` | Controls how source locations are included | None |
| `disallowMuxInlining` | Prevents inline emission of multiplexers | false |
| `emitBindComments` | Adds comments for bind statements | false |

Sources: [include/circt/Support/LoweringOptions.h:62-126](), [lib/Support/LoweringOptions.cpp:52-130]()

## Expression Handling

The Verilog Export System implements sophisticated handling of expressions, including:

### Determination of Inline Expressions

The system decides which expressions to emit inline versus those that should be assigned to temporary wires. This decision is based on:

- Complexity of the expression
- Usage count (multiple uses often need temporary wires)
- Expression type (some expressions cannot be inlined in Verilog)
- LoweringOptions configuration

```mermaid
flowchart TD
    Expr["Expression"] --> MultiUse{"Multiple\nUses?"}
    MultiUse -->|Yes| Duplicatable{"Is\nDuplicatable?"}
    MultiUse -->|No| StructImpose{"Structural\nConstraints?"}
    
    Duplicatable -->|Yes| Inline["Emit Inline"]
    Duplicatable -->|No| Spill["Spill to Wire"]
    
    StructImpose -->|Yes| Spill
    StructImpose -->|No| Inline
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:130-147](), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:869-894]()

### Handling Special Cases

The system has special handling for various expression types:

- Variadic operations (like AND/OR with many inputs)
- Bit selection and array indexing
- Aggregate creation and access
- Constant expressions
- SystemVerilog verbatim expressions

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:385-421]()

## Location Information

The system can optionally include source location information in the generated Verilog. This is controlled by the `locationInfoStyle` option and is useful for debugging and traceability.

```mermaid
flowchart LR
    LocationInfo["Location Information"] --> LocationStyle{"Style\nSetting"}
    LocationStyle -->|None| NoLoc["No Location Info"]
    LocationStyle -->|Plain| PlainLoc["Plain Text Location"]
    LocationStyle -->|WrapInAtSquareBracket| SV["SV-style @[location]"]
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:477-530]()

## Integration with CIRCT Dialects

The Verilog Export System integrates with multiple CIRCT dialects to enable comprehensive Verilog generation:

- **HW Dialect**: Core hardware constructs like modules, wires, registers
- **Comb Dialect**: Combinational logic operations
- **SV Dialect**: SystemVerilog-specific constructs
- **Verif Dialect**: Verification constructs like assertions
- **LTL Dialect**: Linear Temporal Logic for formal properties

The system uses visitor patterns to dispatch to the appropriate handlers for each dialect's operations.

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:63-68](), [include/circt/Dialect/SV/SVVisitors.h:22-82]()

## Conclusion

The Verilog Export System is a powerful and flexible framework for generating Verilog and SystemVerilog code from CIRCT's internal representations. It provides extensive customization options, ensures syntactically and semantically correct output, and handles the complexities of Verilog's expression precedence and naming rules.

The system's architecture, with its separate preparation and emission phases, enables both clean IR transformations and efficient parallel code generation, making it suitable for handling large designs while still producing high-quality output.

---

# Page: LLVM Backend for Simulation

# LLVM Backend for Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Conversion/HWToLLVM.h](include/circt/Conversion/HWToLLVM.h)
- [lib/Conversion/HWToLLVM/CMakeLists.txt](lib/Conversion/HWToLLVM/CMakeLists.txt)
- [lib/Conversion/HWToLLVM/HWToLLVM.cpp](lib/Conversion/HWToLLVM/HWToLLVM.cpp)
- [test/Conversion/HWToLLVM/convert_aggregates.mlir](test/Conversion/HWToLLVM/convert_aggregates.mlir)
- [test/Conversion/HWToLLVM/spill_alignment.mlir](test/Conversion/HWToLLVM/spill_alignment.mlir)

</details>



## Purpose and Scope

This page documents the LLVM backend for hardware simulation in CIRCT. The LLVM backend enables the execution and simulation of hardware designs by converting high-level hardware IR to LLVM IR, which can then be compiled to native machine code or executed using LLVM's JIT infrastructure.

This page provides an overview of the LLVM backend's architecture and purpose. For detailed information on specific conversion paths:
- HW dialect to LLVM conversion: see [HW to LLVM Conversion](#6.1)
- LLHD dialect to LLVM conversion: see [LLHD to LLVM Conversion](#6.2)

For information about simulation-specific dialects and operations, see [Simulation/Verification Dialects](#1) in the CIRCT Overview.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:1-24]()

## Overview

The LLVM backend provides a compilation path from hardware descriptions to executable code, enabling:

1. **Fast Simulation**: Hardware designs can be compiled to native machine code for execution speeds orders of magnitude faster than traditional event-driven simulators
2. **Software Co-simulation**: Hardware modules can be linked with software components in a unified execution environment
3. **Verification**: Testbenches and assertions can be executed directly without requiring specialized simulation tools
4. **Prototyping**: Hardware algorithms can be rapidly prototyped and tested using standard software development workflows

The backend supports two primary input dialects:
- **HW Dialect**: Structural hardware representation (modules, instances, combinational logic)
- **LLHD Dialect**: Multi-level hardware description language with temporal semantics

Sources: [include/circt/Conversion/HWToLLVM.h:1-15]()

## Dialect Lowering Architecture

```mermaid
graph TB
    subgraph "Input Dialects"
        HW["HW Dialect<br/>hw::HWDialect"]
        LLHD["LLHD Dialect<br/>Multi-Level HDL"]
        COMB["Comb Dialect<br/>Combinational Logic"]
        SEQ["Seq Dialect<br/>Sequential Logic"]
    end
    
    subgraph "Conversion Passes"
        HWToLLVM["HWToLLVM Pass<br/>ConvertHWToLLVM"]
        LLHDToLLVM["LLHDToLLVM Pass<br/>ConvertLLHDToLLVM"]
    end
    
    subgraph "LLVM Dialect"
        LLVM_OPS["LLVM Operations<br/>llvm.alloca<br/>llvm.load/store<br/>llvm.getelementptr<br/>llvm.extractvalue<br/>llvm.insertvalue"]
        LLVM_TYPES["LLVM Types<br/>LLVMArrayType<br/>LLVMStructType<br/>LLVMPointerType"]
        LLVM_GLOBALS["Global Constants<br/>llvm.mlir.global"]
    end
    
    subgraph "Execution Targets"
        LLVM_IR["LLVM IR<br/>.ll files"]
        MACHINE_CODE["Native Code<br/>JIT or AOT Compilation"]
    end
    
    HW --> HWToLLVM
    COMB --> HWToLLVM
    SEQ --> HWToLLVM
    LLHD --> LLHDToLLVM
    
    HWToLLVM --> LLVM_OPS
    HWToLLVM --> LLVM_TYPES
    HWToLLVM --> LLVM_GLOBALS
    LLHDToLLVM --> LLVM_OPS
    
    LLVM_OPS --> LLVM_IR
    LLVM_TYPES --> LLVM_IR
    LLVM_GLOBALS --> LLVM_IR
    
    LLVM_IR --> MACHINE_CODE
```

**Diagram: LLVM Backend Conversion Flow**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:26-33](), [include/circt/Conversion/HWToLLVM.h:30-31]()

## Type System Mapping

The LLVM backend converts hardware-specific types to LLVM types that can be efficiently represented in memory and manipulated using LLVM instructions.

| HW Dialect Type | LLVM Dialect Type | Representation |
|-----------------|-------------------|----------------|
| `hw::ArrayType` | `LLVM::LLVMArrayType` | Homogeneous array with element type and size |
| `hw::StructType` | `LLVM::LLVMStructType` | Heterogeneous struct with named fields |
| `IntegerType` | `IntegerType` | Direct mapping (1:1) |
| Aggregates (const) | `llvm.mlir.global` | Global constants for immutable data |

**Endianness Handling**: The conversion accounts for differences in field ordering between HW and LLVM representations. HW arrays and structs use a specific ordering that is converted to LLVM's expected layout using the `HWToLLVMEndianessConverter`.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:775-791](), [include/circt/Conversion/HWToLLVM.h:35-43]()

## Array Spilling Strategy

A critical aspect of the LLVM backend is the **array spilling** mechanism, which handles the conversion of hardware arrays (aggregate values in SSA form) to memory-resident representations required by LLVM's GEP (GetElementPtr) instructions.

```mermaid
graph LR
    subgraph "HW Dialect - SSA Values"
        ARR_VAL["hw.array<br/>SSA Value"]
        ARR_GET["hw.array_get<br/>Dynamic Index"]
    end
    
    subgraph "LLVM Dialect - Memory Operations"
        ALLOCA["llvm.alloca<br/>Stack Allocation"]
        STORE["llvm.store<br/>Materialize Array"]
        GEP["llvm.getelementptr<br/>Index Calculation"]
        LOAD["llvm.load<br/>Extract Element"]
    end
    
    ARR_VAL --> ALLOCA
    ARR_VAL --> STORE
    ALLOCA --> GEP
    ARR_GET --> GEP
    GEP --> LOAD
```

**Diagram: Array Spilling for Dynamic Indexing**

The `HWToLLVMArraySpillCache` class manages this process:

- **Early Spilling Mode** (`spillArraysEarly=true`): Arrays from non-HW operations are pre-spilled to the stack before conversion
- **On-Demand Spilling** (`spillArraysEarly=false`): Arrays are spilled only when accessed by operations requiring memory addresses
- **Spill Reuse**: The cache tracks spilled arrays to avoid redundant stack allocations

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:85-196](), [include/circt/Conversion/HWToLLVM.h:45-71]()

## Operation Conversion Patterns

The HW to LLVM conversion implements specific patterns for each category of operations:

### Extraction Operations
- **`hw.array_get`** → `llvm.alloca` + `llvm.store` + `llvm.getelementptr` + `llvm.load`
- **`hw.array_slice`** → Similar to array_get but with bitcast for type adjustment
- **`hw.struct_extract`** → `llvm.extractvalue` (direct index access)
- **`hw.struct_explode`** → Multiple `llvm.extractvalue` operations

### Injection Operations
- **`hw.array_inject`** → `llvm.alloca` + `llvm.store` + `llvm.getelementptr` + `llvm.store` + `llvm.load`
- **`hw.struct_inject`** → `llvm.insertvalue` (direct field update)

### Creation Operations
- **`hw.array_create`** → Series of `llvm.insertvalue` into `llvm.mlir.undef`
- **`hw.array_concat`** → Extract from inputs, insert into result array
- **`hw.struct_create`** → Series of `llvm.insertvalue` into `llvm.mlir.undef`
- **`hw.aggregate_constant`** → `llvm.mlir.global` (for constants) or dynamic construction

### Index Safety
For non-power-of-2 array sizes or size-1 arrays, the conversion inserts bounds checking using `llvm.intr.umin` to prevent out-of-bounds access.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:220-513](), [test/Conversion/HWToLLVM/convert_aggregates.mlir:1-98]()

## Constant Optimization

Constant aggregate values (arrays and structs) are converted to LLVM global variables to avoid runtime construction overhead:

```mermaid
graph TB
    subgraph "HW IR"
        AGG_CONST["hw.aggregate_constant<br/>[0, 1, 2, 3]"]
    end
    
    subgraph "Global Storage"
        GLOBAL["llvm.mlir.global<br/>@_aggregate_const_global<br/>internal constant"]
        INIT["Initializer Region<br/>DenseElementsAttr or<br/>Dynamic Construction"]
    end
    
    subgraph "Usage Site"
        ADDR_OF["llvm.mlir.addressof<br/>@_aggregate_const_global"]
        LOAD["llvm.load<br/>Load Array Value"]
    end
    
    AGG_CONST --> GLOBAL
    GLOBAL --> INIT
    GLOBAL --> ADDR_OF
    ADDR_OF --> LOAD
```

**Diagram: Constant Aggregate Global Generation**

The conversion maintains a `constAggregateGlobalsMap` to deduplicate identical constants across the module, ensuring each unique constant value is stored only once.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:547-769](), [test/Conversion/HWToLLVM/convert_aggregates.mlir:100-151]()

## Pass Configuration

The `ConvertHWToLLVM` pass is configured through command-line options and programmatic APIs:

**Pass Options:**
- `spillArraysEarly`: Controls whether arrays are pre-spilled before conversion (default: false)

**Conversion Infrastructure:**
- Uses MLIR's `LLVMTypeConverter` for type mapping
- Employs `ConversionTarget` to mark HW operations as illegal
- Implements partial conversion to preserve non-HW operations

**Entry Points:**
```cpp
void populateHWToLLVMTypeConversions(LLVMTypeConverter &converter);
void populateHWToLLVMConversionPatterns(
    LLVMTypeConverter &converter,
    RewritePatternSet &patterns,
    Namespace &globals,
    DenseMap<std::pair<Type, ArrayAttr>, LLVM::GlobalOp> &constAggregateGlobalsMap,
    std::optional<HWToLLVMArraySpillCache> &spillCacheOpt);
```

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:797-872](), [include/circt/Conversion/HWToLLVM.h:73-85]()

## Alignment and Data Layout

The conversion respects MLIR's data layout specifications to ensure proper alignment of stack-allocated arrays and structures. This is particularly important for types with non-standard alignment requirements:

```cpp
auto alignment = static_cast<unsigned>(
    DataLayout::closest(block->getParentOp())
        .getTypePreferredAlignment(spillVal.getType()));
alignment = std::max(4u, alignment);
```

The test file `spill_alignment.mlir` demonstrates alignment handling for 128-bit aligned `i65` arrays, ensuring the `llvm.alloca` instruction receives the correct alignment attribute.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:97-103](), [test/Conversion/HWToLLVM/spill_alignment.mlir:1-37]()

## Integration with Simulation Pipeline

The LLVM backend serves as the final stage in the simulation compilation pipeline:

```mermaid
graph LR
    FIRRTL["FIRRTL/Moore<br/>High-Level HDL"] --> HW["HW/Comb/Seq<br/>Mid-Level IR"]
    HW --> LLVM_CONV["HWToLLVM Pass<br/>ConvertHWToLLVM"]
    LLHD_IN["LLHD Dialect<br/>Temporal Semantics"] --> LLHD_CONV["LLHDToLLVM Pass<br/>ConvertLLHDToLLVM"]
    LLVM_CONV --> LLVM_IR["LLVM IR"]
    LLHD_CONV --> LLVM_IR
    LLVM_IR --> EXEC["Simulation Execution<br/>JIT or Binary"]
```

**Diagram: Simulation Compilation Pipeline**

Once lowered to LLVM IR, hardware designs can be:
1. **JIT Compiled**: Using LLVM's JIT infrastructure for interactive simulation
2. **AOT Compiled**: Compiled to native binaries for deployment
3. **Linked with Software**: Combined with C/C++ testbenches or verification libraries
4. **Optimized**: Subjected to LLVM's extensive optimization passes

Sources: [lib/Conversion/HWToLLVM/CMakeLists.txt:1-16]()

## Limitations and Considerations

**Memory Model**: The conversion assumes a flat address space and does not model hardware-specific memory hierarchies (caches, memories with timing characteristics).

**Timing**: Temporal semantics (clock cycles, delays) are not preserved in the HW-to-LLVM conversion. For cycle-accurate simulation, use the LLHD-to-LLVM path which maintains temporal information.

**Aggregate Handling**: Large aggregates may result in significant stack usage due to spilling. The early spilling mode can help optimize this by pre-allocating buffers.

**Compatibility**: The conversion targets the LLVM dialect as defined by MLIR, ensuring compatibility with MLIR's LLVM IR translation infrastructure.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:1-24]()

---

# Page: HW to LLVM Conversion

# HW to LLVM Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Conversion/HWToLLVM.h](include/circt/Conversion/HWToLLVM.h)
- [lib/Conversion/HWToLLVM/CMakeLists.txt](lib/Conversion/HWToLLVM/CMakeLists.txt)
- [lib/Conversion/HWToLLVM/HWToLLVM.cpp](lib/Conversion/HWToLLVM/HWToLLVM.cpp)
- [test/Conversion/HWToLLVM/convert_aggregates.mlir](test/Conversion/HWToLLVM/convert_aggregates.mlir)
- [test/Conversion/HWToLLVM/spill_alignment.mlir](test/Conversion/HWToLLVM/spill_alignment.mlir)

</details>



## Purpose and Scope

The HW to LLVM conversion system lowers operations from the HW dialect to the LLVM dialect, enabling hardware designs to be compiled for simulation and execution. This conversion transforms structural hardware representations (modules, arrays, structs) into LLVM IR that can be executed by LLVM-based simulators or compiled to native code.

For lowering LLHD dialect operations to LLVM for signal simulation, see [LLHD to LLVM Conversion](#6.2). For information about the HW dialect itself, see [HW Dialect - Structural Hardware](#4.1).

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:1-28]()

## Conversion Overview

```mermaid
graph TB
    subgraph "Input: HW Dialect IR"
        HWOps["HW Operations<br/>hw::ConstantOp<br/>hw::ArrayCreateOp<br/>hw::ArrayGetOp<br/>hw::StructCreateOp"]
        HWTypes["HW Types<br/>hw::ArrayType<br/>hw::StructType<br/>IntegerType"]
    end
    
    subgraph "Conversion Infrastructure"
        TypeConv["LLVMTypeConverter<br/>convertArrayType()<br/>convertStructType()"]
        Patterns["Conversion Patterns<br/>HWConstantOpConversion<br/>ArrayGetOpConversion<br/>StructExtractOpConversion"]
        EndianConv["HWToLLVMEndianessConverter<br/>convertToLLVMEndianess()"]
        SpillCache["HWToLLVMArraySpillCache<br/>spillNonHWOps()<br/>lookup()/map()"]
    end
    
    subgraph "Output: LLVM Dialect IR"
        LLVMOps["LLVM Operations<br/>LLVM::ConstantOp<br/>LLVM::AllocaOp<br/>LLVM::GEPOp<br/>LLVM::LoadOp/StoreOp"]
        LLVMTypes["LLVM Types<br/>LLVM::LLVMArrayType<br/>LLVM::LLVMStructType<br/>LLVM::LLVMPointerType"]
    end
    
    HWOps --> Patterns
    HWTypes --> TypeConv
    TypeConv --> LLVMTypes
    Patterns --> LLVMOps
    Patterns -.uses.-> EndianConv
    Patterns -.uses.-> SpillCache
    EndianConv -.operates on.-> HWTypes
    SpillCache -.manages.-> LLVMOps
```

**Diagram: HW to LLVM Conversion Architecture**

The conversion system consists of three main components:
- **Type Converter**: Maps HW types to LLVM types with endianness adjustments
- **Conversion Patterns**: Transform individual HW operations to LLVM operations
- **Array Spill Cache**: Manages stack-allocated buffers for array values

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:808-872](), [include/circt/Conversion/HWToLLVM.h:73-84]()

## Type Conversions

### Array Type Conversion

HW arrays are converted to LLVM array types with identical element counts but reversed element ordering for endianness:

| HW Type | LLVM Type | Notes |
|---------|-----------|-------|
| `!hw.array<N x T>` | `!llvm.array<N x T'>` | T' is recursively converted |
| Element order | Little-endian | Index N-1-i in HW maps to index i in LLVM |

```mermaid
graph LR
    HWArray["hw::ArrayType<br/>getElementType()<br/>getNumElements()"]
    ConvertFn["convertArrayType()<br/>line 775-778"]
    LLVMArray["LLVM::LLVMArrayType<br/>elementTy, numElements"]
    
    HWArray --> ConvertFn
    ConvertFn --> LLVMArray
```

**Diagram: Array Type Conversion Flow**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:775-778]()

### Struct Type Conversion

HW structs are converted to LLVM struct types with field order reversed for little-endian representation:

| HW Struct Field Order | LLVM Struct Field Order |
|----------------------|-------------------------|
| `{a: T1, b: T2, c: T3}` | `{T3', T2', T1'}` (reversed) |

The `HWToLLVMEndianessConverter` class provides index mapping utilities:

```mermaid
graph TB
    subgraph "HWToLLVMEndianessConverter"
        ConvertIdx["convertToLLVMEndianess(type, index)<br/>Returns: N-index-1"]
        StructIdx["llvmIndexOfStructField(type, name)<br/>Finds field, converts index"]
    end
    
    ArrayType["hw::ArrayType<br/>N elements"] --> ConvertIdx
    StructType["hw::StructType<br/>field name"] --> StructIdx
    
    ConvertIdx --> Result1["LLVM index:<br/>little-endian position"]
    StructIdx --> Result2["LLVM field index:<br/>reversed position"]
```

**Diagram: Endianness Index Conversion**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:38-67](), [lib/Conversion/HWToLLVM/HWToLLVM.cpp:780-791]()

## Array Spilling and Buffer Management

### Why Array Spilling is Required

LLVM arrays are value types, but operations like `hw.array_get` and `hw.array_inject` require indexed access. The conversion uses **stack spilling**: arrays are allocated on the stack and accessed via pointers and GEP (GetElementPtr) operations.

```mermaid
graph TB
    subgraph "Array Access Pattern"
        HWArrayVal["HW Array Value<br/>SSA value"]
        Alloca["LLVM::AllocaOp<br/>Stack allocation"]
        Store["LLVM::StoreOp<br/>Materialize array"]
        GEP["LLVM::GEPOp<br/>Index computation"]
        Load["LLVM::LoadOp<br/>Extract element"]
    end
    
    HWArrayVal --> Alloca
    Alloca --> Store
    Store --> GEP
    GEP --> Load
```

**Diagram: Array Spilling for Indexed Access**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:88-106]()

### HWToLLVMArraySpillCache

The `HWToLLVMArraySpillCache` optimizes array access by caching stack-allocated buffers:

| Method | Purpose |
|--------|---------|
| `spillNonHWOps()` | Pre-spill arrays from non-HW dialects before conversion |
| `map(arrayValue, bufferPtr)` | Associate an LLVM array with its buffer pointer |
| `lookup(arrayValue)` | Retrieve cached buffer pointer to avoid re-allocation |

```mermaid
graph TB
    subgraph "Spill Cache Workflow"
        NonHWOp["Non-HW Operation<br/>produces hw::ArrayType"]
        SpillEarly["spillNonHWOps()<br/>line 108-140"]
        Cache["spillMap<br/>DenseMap<Value,Value>"]
        ArrayGetOp["ArrayGetOpConversion<br/>line 341-369"]
        Lookup["lookup(arrayValue)<br/>line 150-165"]
        Reuse["Reuse cached buffer<br/>Avoid re-allocation"]
    end
    
    NonHWOp --> SpillEarly
    SpillEarly --> Cache
    ArrayGetOp --> Lookup
    Lookup --> Cache
    Cache --> Reuse
```

**Diagram: Array Spill Cache Optimization**

When `spillArraysEarly` is enabled, the cache pre-allocates buffers for array-producing operations from foreign dialects, then reuses those buffers during conversion instead of creating new allocations.

Sources: [include/circt/Conversion/HWToLLVM.h:45-71](), [lib/Conversion/HWToLLVM/HWToLLVM.cpp:108-196]()

### Index Extension for Safety

Array indices are zero-extended by one bit before GEP operations to prevent signed overflow:

```mermaid
graph LR
    Index["Array Index<br/>i1, i3, etc."]
    ZExt["zextByOne()<br/>line 76-82"]
    Extended["Extended Index<br/>i2, i4, etc."]
    GEP["LLVM::GEPOp<br/>Safe indexing"]
    
    Index --> ZExt
    ZExt --> Extended
    Extended --> GEP
```

**Diagram: Index Extension for GEP Safety**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:76-82](), [lib/Conversion/HWToLLVM/HWToLLVM.cpp:356]()

## Operation Conversion Patterns

### Value Creation Operations

| HW Operation | LLVM Pattern | Description |
|--------------|--------------|-------------|
| `hw.constant` | `HWConstantOpConversion` | Direct constant mapping |
| `hw.array_create` | `HWDynamicArrayCreateOpConversion` | InsertValue sequence |
| `hw.struct_create` | `HWStructCreateOpConversion` | InsertValue with endianness |
| `hw.aggregate_constant` | `AggregateConstantOpConversion` | Global constant with initializer |

#### Constant Array Conversion Pattern

```mermaid
graph TB
    subgraph "hw.aggregate_constant Conversion"
        ConstOp["hw.aggregate_constant<br/>[0:i32, 1:i32]"]
        Global["LLVM::GlobalOp<br/>Internal linkage<br/>Constant flag"]
        InitRegion["Initializer Region<br/>constructAggregate()"]
        AddrOf["LLVM::AddressOfOp<br/>Get global address"]
        Load["LLVM::LoadOp<br/>Load array value"]
    end
    
    ConstOp --> Global
    Global --> InitRegion
    Global --> AddrOf
    AddrOf --> Load
```

**Diagram: Aggregate Constant to Global Conversion**

Constant aggregates are materialized as LLVM global variables. Multi-dimensional integer arrays use `DenseElementsAttr`, while nested structs use an initializer region with `constructAggregate()`.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:547-580](), [lib/Conversion/HWToLLVM/HWToLLVM.cpp:704-769]()

### Extraction Operations

| HW Operation | Conversion Strategy | LLVM Operations |
|--------------|-------------------|-----------------|
| `hw.struct_extract` | Direct field access | `LLVM::ExtractValueOp` |
| `hw.struct_explode` | Multiple extracts | Multiple `ExtractValueOp` |
| `hw.array_get` | Stack spill + GEP | `AllocaOp`, `StoreOp`, `GEPOp`, `LoadOp` |
| `hw.array_slice` | GEP to subarray | `AllocaOp`, `GEPOp`, `LoadOp` |

#### Array Get Conversion

```mermaid
graph TB
    ArrayGet["hw.array_get arr[idx]<br/>line 341"]
    CheckCache["spillCacheOpt->lookup(arr)<br/>line 349-350"]
    CacheHit{{"Cache hit?"}}
    UseCache["Use cached buffer"]
    SpillStack["spillValueOnStack()<br/>line 352"]
    ZExt["zextByOne(index)<br/>line 356"]
    GEP["LLVM::GEPOp[0, zextIdx]<br/>line 361-364"]
    Load["LLVM::LoadOp<br/>line 365"]
    
    ArrayGet --> CheckCache
    CheckCache --> CacheHit
    CacheHit -->|Yes| UseCache
    CacheHit -->|No| SpillStack
    UseCache --> ZExt
    SpillStack --> ZExt
    ZExt --> GEP
    GEP --> Load
```

**Diagram: hw.array_get Conversion Flow**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:341-369]()

#### Array Slice Conversion

Array slicing uses GEP to compute a pointer to a sub-array, then loads the slice:

```
hw.array_slice input[lowIndex] : !hw.array<N x T> -> !hw.array<M x T>
```

Converts to:
1. Spill input array to stack buffer
2. GEP with zero-extended `lowIndex` to compute sub-array pointer
3. Load M elements starting from computed pointer

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:376-409]()

### Injection Operations

| HW Operation | Conversion Strategy | Key Steps |
|--------------|-------------------|-----------|
| `hw.struct_inject` | Value modification | Single `LLVM::InsertValueOp` |
| `hw.array_inject` | Stack buffer update | Alloca, Store, GEP, Store, Load |

#### Array Inject with Bounds Clamping

For non-power-of-2 array sizes, array inject clamps the index to prevent out-of-bounds writes:

```mermaid
graph TB
    ArrayInject["hw.array_inject arr[idx], val<br/>Size N"]
    CheckSize{{"N == 1 OR<br/>!isPowerOf2(N)?"}}
    AddPadding["Allocate size N+1<br/>Extra OOB element"]
    Clamp["UMin(zextIdx, N)<br/>Clamp to valid range"]
    NormalPath["Allocate size N<br/>Standard path"]
    Store1["Store array to buffer"]
    GEP["GEP to index position"]
    Store2["Store new value"]
    Load["Load modified array"]
    
    ArrayInject --> CheckSize
    CheckSize -->|Yes| AddPadding
    CheckSize -->|No| NormalPath
    AddPadding --> Clamp
    Clamp --> Store1
    NormalPath --> Store1
    Store1 --> GEP
    GEP --> Store2
    Store2 --> Load
```

**Diagram: Array Inject with Safety Clamping**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:277-333]()

### Concatenation Operations

`hw.array_concat` concatenates multiple arrays by extracting elements from each input array (in reverse order for endianness) and inserting them into a result array:

```mermaid
graph LR
    Input1["Input[0]<br/>Array 1"]
    Input2["Input[1]<br/>Array 2"]
    Undef["LLVM::UndefOp<br/>Result array"]
    ExtractSeq["ExtractValue loop<br/>Little-endian order"]
    InsertSeq["InsertValue loop<br/>Build result"]
    Result["Concatenated array"]
    
    Input1 --> ExtractSeq
    Input2 --> ExtractSeq
    Undef --> InsertSeq
    ExtractSeq --> InsertSeq
    InsertSeq --> Result
```

**Diagram: Array Concatenation Pattern**

The conversion iterates through input arrays in reverse (due to little-endian ordering) and builds the result using extract/insert value pairs.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:445-485]()

## Alignment and Data Layout

The conversion respects MLIR's data layout specifications for determining alignment:

```mermaid
graph TB
    DataLayout["DataLayout::closest(op)<br/>Query data layout"]
    GetAlign["getTypePreferredAlignment(type)<br/>Query type alignment"]
    MinAlign["max(4u, alignment)<br/>Minimum 4-byte alignment"]
    Alloca["LLVM::AllocaOp<br/>alignment attribute"]
    
    DataLayout --> GetAlign
    GetAlign --> MinAlign
    MinAlign --> Alloca
```

**Diagram: Alignment Computation**

All `AllocaOp` operations use at least 4-byte alignment, with higher alignments for types that require them (e.g., 16-byte for i65 arrays in test cases).

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:97-100](), [lib/Conversion/HWToLLVM/HWToLLVM.cpp:312-314](), [test/Conversion/HWToLLVM/spill_alignment.mlir:1-37]()

## Conversion Pass

### Pass Configuration

The `ConvertHWToLLVM` pass is defined with the following options:

| Option | Type | Purpose |
|--------|------|---------|
| `spillArraysEarly` | `bool` | Enable pre-spilling of arrays from non-HW ops |

```mermaid
graph TB
    PassDef["ConvertHWToLLVM Pass<br/>line 798-806"]
    Setup["Pass Setup<br/>line 839-856"]
    TypeConv["populateHWToLLVMTypeConversions()<br/>line 832-837"]
    PatternPop["populateHWToLLVMConversionPatterns()<br/>line 808-830"]
    SpillOpt{{"spillArraysEarly?"}}
    SpillNonHW["spillCacheOpt->spillNonHWOps()<br/>line 853-854"]
    Conversion["applyPartialConversion()<br/>line 869-871"]
    
    PassDef --> Setup
    Setup --> TypeConv
    TypeConv --> SpillOpt
    SpillOpt -->|Yes| SpillNonHW
    SpillOpt -->|No| PatternPop
    SpillNonHW --> PatternPop
    PatternPop --> Conversion
```

**Diagram: Pass Execution Flow**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:798-872]()

### Pattern Registration

The `populateHWToLLVMConversionPatterns()` function registers all conversion patterns:

| Pattern Category | Patterns Registered |
|-----------------|---------------------|
| Value Creation | `HWConstantOpConversion`, `HWDynamicArrayCreateOpConversion`, `HWStructCreateOpConversion`, `AggregateConstantOpConversion` |
| Extraction | `StructExplodeOpConversion`, `StructExtractOpConversion` |
| Injection | `StructInjectOpConversion`, `ArrayInjectOpConversion` |
| Array Operations | `ArrayGetOpConversion`, `ArraySliceOpConversion`, `ArrayConcatOpConversion` |

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:808-830]()

### Conversion Target

The pass uses an `LLVMConversionTarget` that:
- Marks the entire `hw::HWDialect` as illegal (must be converted)
- Marks all non-HW operations as dynamically legal (preserved)
- Disables pattern rollback for use with the spill cache

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:857-860]()

## Common Conversion Patterns

### Stack Allocation Pattern

Most array operations follow this common pattern:

```
1. Create constant 1 for alloca size
2. Allocate buffer with computed alignment
3. Store array value to buffer
4. Perform GEP or other pointer operations
5. Load result from buffer
```

### Endianness Handling Pattern

All aggregate operations (arrays, structs) apply endianness conversion:

```
HW Index i -> LLVM Index = N - i - 1
```

This ensures consistent little-endian representation in LLVM.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:38-48]()

## Integration with CIRCT

The HW to LLVM conversion is part of CIRCT's simulation path:

```mermaid
graph LR
    HWDialect["HW Dialect<br/>Structural IR"]
    HWToLLVM["HW to LLVM<br/>This Pass"]
    LLVMDialect["LLVM Dialect<br/>Executable IR"]
    LLVMBackend["LLVM Backend<br/>Native Code"]
    
    HWDialect --> HWToLLVM
    HWToLLVM --> LLVMDialect
    LLVMDialect --> LLVMBackend
```

**Diagram: Simulation Path Integration**

For signal-level simulation, LLHD operations are also lowered to LLVM (see [LLHD to LLVM Conversion](#6.2)).

Sources: [lib/Conversion/HWToLLVM/CMakeLists.txt:1-16]()

---

# Page: LLHD to LLVM Conversion

# LLHD to LLVM Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Conversion/HWToLLVM.h](include/circt/Conversion/HWToLLVM.h)
- [lib/Conversion/HWToLLVM/CMakeLists.txt](lib/Conversion/HWToLLVM/CMakeLists.txt)
- [lib/Conversion/HWToLLVM/HWToLLVM.cpp](lib/Conversion/HWToLLVM/HWToLLVM.cpp)
- [test/Conversion/HWToLLVM/convert_aggregates.mlir](test/Conversion/HWToLLVM/convert_aggregates.mlir)
- [test/Conversion/HWToLLVM/spill_alignment.mlir](test/Conversion/HWToLLVM/spill_alignment.mlir)

</details>



## Purpose and Scope

This document describes the LLHD to LLVM dialect conversion, which lowers LLHD (Low Level Hardware Description) operations to LLVM dialect IR for hardware simulation and execution. LLHD represents behavioral hardware semantics including signals, processes, and temporal operations.

For structural hardware lowering to LLVM, see [HW to LLVM Conversion](#6.1). For LLHD dialect operations and semantics, refer to the LLHD dialect documentation.

**Note**: The actual LLHDToLLVM conversion implementation files were not present in the analyzed codebase. This document describes the architectural role and expected conversion patterns based on the CIRCT system design and analogous conversion passes.

## Architectural Context

From the CIRCT architecture, LLHD serves as a simulation-oriented dialect within the verification and simulation subsystem:

```mermaid
graph TB
    MOORE["Moore Dialect"]
    LLHD["LLHD Dialect<br/>Multi-Level HDL"]
    HW["HW Dialect"]
    LLVM["LLVM Dialect"]
    SIM_RT["Simulation Runtime<br/>(JIT/Execution)"]
    
    MOORE -->|"MooreToCore"| LLHD
    MOORE -->|"MooreToCore"| HW
    
    HW -->|"HWToLLVM"| LLVM
    LLHD -->|"LLHDToLLVM"| LLVM
    
    LLVM --> SIM_RT
    
    subgraph "Structural"
        HW
    end
    
    subgraph "Behavioral"
        LLHD
    end
```

Sources: Based on CIRCT architecture diagrams (Diagram 1, Diagram 4)

The conversion path serves these purposes:
- Enable execution of behavioral HDL models
- Support hardware simulation through LLVM execution engines
- Interface with simulation runtimes for event-driven behavior
- Provide a path from high-level HDL (via Moore) to executable simulation

## Conversion Responsibilities

The LLHDToLLVM conversion handles distinct concerns from HW to LLVM:

| Aspect | HW to LLVM | LLHD to LLVM |
|--------|-----------|--------------|
| **Focus** | Structural hardware (modules, instances) | Behavioral simulation (signals, processes) |
| **Semantics** | Data aggregation, hierarchy | Temporal behavior, event-driven execution |
| **Operations** | Arrays, structs, constants | Signals, processes, time delays |
| **Output Use** | Static structure representation | Dynamic simulation execution |

## Expected Conversion Patterns

### Signal Operations

LLHD signals represent time-varying hardware values. Expected lowering:
- Signal declarations → LLVM global or stack-allocated memory
- Signal reads (probes) → LLVM load operations
- Signal writes (drives) → LLVM store operations + simulation runtime calls

### Process Lowering

LLHD processes represent concurrent behavioral blocks:
- Process bodies → LLVM functions
- Process instantiation → Runtime registration calls
- Wait/suspend operations → Runtime yield calls
- Sensitivity lists → Event subscription setup

### Temporal Operations

Time-based LLHD operations map to simulation runtime:
- Time delays → Scheduling function calls
- Event waiting → Simulation event queue interaction
- Time advancement → Runtime time management calls

Sources: Based on LLHD dialect architectural role and simulation requirements

## Type Conversion Strategy

Following the pattern established in HW to LLVM conversion, type conversions would map:

```mermaid
graph LR
    subgraph "LLHD Types"
        SIG["Signal Types"]
        TIME["Time Types"]
        DATA["Hardware Data Types"]
    end
    
    subgraph "LLVM Types"
        PTR["!llvm.ptr<br/>(signal storage)"]
        INT["Integer Types<br/>(time values)"]
        NATIVE["Native Types<br/>(i32, array, struct)"]
    end
    
    SIG --> PTR
    TIME --> INT
    DATA --> NATIVE
```

The HW to LLVM conversion provides reference implementations at [lib/Conversion/HWToLLVM/HWToLLVM.cpp:775-791]() for array and struct type conversions that would inform similar LLHD type lowering.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:775-791](), [include/circt/Conversion/HWToLLVM.h:74-84]()

## Infrastructure Pattern

Based on the HW to LLVM conversion pattern, the LLHD to LLVM pass would utilize:

### Pass Structure
```mermaid
graph TB
    PASS["LLHDToLLVMLoweringPass"]
    CONV["LLVMTypeConverter"]
    TARGET["LLVMConversionTarget"]
    PATTERNS["ConversionPatterns"]
    
    PASS --> CONV
    PASS --> TARGET
    PASS --> PATTERNS
    
    CONV -->|"registers"| TYPE_CONV["Type Conversions"]
    PATTERNS -->|"registers"| OP_CONV["Operation Patterns"]
    
    TARGET -->|"marks illegal"| LLHD_OPS["LLHD Operations"]
    TARGET -->|"marks legal"| LLVM_OPS["LLVM Operations"]
```

The pass infrastructure would follow the pattern in [lib/Conversion/HWToLLVM/HWToLLVM.cpp:798-872]():
1. Define pass inheriting from conversion base
2. Set up `LLVMTypeConverter` with type conversions
3. Configure `LLVMConversionTarget` for legalization
4. Populate `RewritePatternSet` with operation patterns
5. Apply partial conversion with dialect conversion framework

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:798-872]()

### Conversion Pattern Registration

Following [lib/Conversion/HWToLLVM/HWToLLVM.cpp:808-830](), pattern registration would include:

```mermaid
graph TB
    POP_FUNC["populateLLHDToLLVMConversionPatterns()"]
    
    subgraph "Pattern Categories"
        SIG_PAT["Signal Patterns"]
        PROC_PAT["Process Patterns"]
        TEMP_PAT["Temporal Patterns"]
        TYPE_PAT["Type Patterns"]
    end
    
    POP_FUNC --> SIG_PAT
    POP_FUNC --> PROC_PAT
    POP_FUNC --> TEMP_PAT
    POP_FUNC --> TYPE_PAT
    
    SIG_PAT --> REWRITE["RewritePatternSet"]
    PROC_PAT --> REWRITE
    TEMP_PAT --> REWRITE
    TYPE_PAT --> CONVERTER["LLVMTypeConverter"]
```

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:808-830]()

## Relationship to HW to LLVM Conversion

The HW to LLVM conversion [lib/Conversion/HWToLLVM/HWToLLVM.cpp:1-873]() provides several relevant patterns:

### Array Spilling Pattern
[lib/Conversion/HWToLLVM/HWToLLVM.cpp:85-196]() implements `HWToLLVMArraySpillCache`:
- Materializes arrays in stack-allocated buffers
- Caches buffer pointers for reuse across operations  
- Handles alignment requirements [test/Conversion/HWToLLVM/spill_alignment.mlir:1-38]()

LLHD signal storage might employ similar buffer management strategies.

### Endianness Handling
[lib/Conversion/HWToLLVM/HWToLLVM.cpp:38-67]() provides `HWToLLVMEndianessConverter`:
- Converts between hardware and LLVM element ordering
- Handles struct field indexing [lib/Conversion/HWToLLVM/HWToLLVM.cpp:51-67]()

Signal indexing and sub-signal access would need similar conversions.

### Aggregate Operations
Extraction patterns [lib/Conversion/HWToLLVM/HWToLLVM.cpp:220-270]():
- `StructExtractOpConversion` uses LLVM `extractvalue`
- `StructExplodeOpConversion` unpacks all fields
- `StructInjectOpConversion` uses LLVM `insertvalue`

LLHD signal slicing and field access would follow analogous patterns.

### Memory Allocation
[lib/Conversion/HWToLLVM/HWToLLVM.cpp:88-106]() shows stack allocation pattern:
- `LLVM::AllocaOp` for temporary buffers
- `LLVM::StoreOp` and `LLVM::LoadOp` for value materialization
- Alignment calculation using `DataLayout`

Signal storage allocation would use the same LLVM operations.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:1-873](), [test/Conversion/HWToLLVM/convert_aggregates.mlir:1-226]()

## Build Configuration

Following the pattern in [lib/Conversion/HWToLLVM/CMakeLists.txt:1-16](), an LLHD to LLVM library would be structured as:

```
add_circt_conversion_library(CIRCTLLHDToLLVM
  LLHDToLLVM.cpp
  
  LINK_LIBS PUBLIC
  CIRCTLLHD
  CIRCTSupport
  MLIRLLVMCommonConversion
  MLIRTransforms
)
```

Dependencies would include:
- LLHD dialect library for operation definitions
- MLIR LLVM common conversion utilities
- LLVM Core components for IR construction

Sources: [lib/Conversion/HWToLLVM/CMakeLists.txt:1-16]()

## Testing Approach

Based on [test/Conversion/HWToLLVM/convert_aggregates.mlir:1-226](), testing would verify:

### Signal Operation Lowering
- Signal declaration → Memory allocation
- Signal probe → Load operation
- Signal drive → Store + runtime call

### Process Conversion
- Process body → Function definition
- Wait statements → Runtime yield calls
- Process initialization → Registration

### Temporal Semantics
- Time delays → Scheduling calls
- Event waiting → Event queue interaction

Test structure:
```
// RUN: circt-opt %s --convert-llhd-to-llvm | FileCheck %s

// CHECK-LABEL: @signalTest
func.func @signalTest() {
  // CHECK: llvm.alloca
  // CHECK: llvm.load
  // CHECK: llvm.store
  ...
}
```

Sources: [test/Conversion/HWToLLVM/convert_aggregates.mlir:1-226](), [test/Conversion/HWToLLVM/spill_alignment.mlir:1-38]()

## Simulation Runtime Interface

The converted LLVM IR would interface with a simulation runtime providing:

| Runtime Function | Purpose |
|-----------------|---------|
| Signal registration | Initialize signal storage |
| Event scheduling | Queue future signal updates |
| Process scheduling | Manage process execution |
| Time management | Advance simulation time |
| Event notification | Trigger waiting processes |

These runtime calls would be materialized as LLVM function calls to external functions linked with the simulation executable.

Sources: Based on simulation architecture requirements

## Integration with Compilation Pipeline

```mermaid
graph TB
    INPUT["SystemVerilog/HDL Input"]
    IMPORT["ImportVerilog"]
    MOORE["Moore Dialect"]
    LOWER["MooreToCore Pass"]
    
    subgraph "Target Dialects"
        HW["HW Dialect"]
        LLHD["LLHD Dialect"]
    end
    
    subgraph "LLVM Backend"
        HW_CONV["HWToLLVM Pass"]
        LLHD_CONV["LLHDToLLVM Pass"]
        LLVM["LLVM Dialect"]
    end
    
    EXEC["Executable Simulation"]
    
    INPUT --> IMPORT
    IMPORT --> MOORE
    MOORE --> LOWER
    
    LOWER --> HW
    LOWER --> LLHD
    
    HW --> HW_CONV
    LLHD --> LLHD_CONV
    
    HW_CONV --> LLVM
    LLHD_CONV --> LLVM
    
    LLVM --> EXEC
```

The LLHD to LLVM conversion enables:
- SystemVerilog behavioral models → Executable simulation
- Moore dialect processes → LLVM functions
- Hardware simulation → Native execution via JIT

Sources: Based on CIRCT architecture diagrams

---

# Page: firtool - FIRRTL Compiler Driver

# firtool - FIRRTL Compiler Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt-c/Firtool/Firtool.h](include/circt-c/Firtool/Firtool.h)
- [include/circt/Dialect/FIRRTL/Passes.h](include/circt/Dialect/FIRRTL/Passes.h)
- [include/circt/Dialect/FIRRTL/Passes.td](include/circt/Dialect/FIRRTL/Passes.td)
- [include/circt/Firtool/Firtool.h](include/circt/Firtool/Firtool.h)
- [lib/CAPI/Firtool/Firtool.cpp](lib/CAPI/Firtool/Firtool.cpp)
- [lib/Dialect/FIRRTL/Transforms/CMakeLists.txt](lib/Dialect/FIRRTL/Transforms/CMakeLists.txt)
- [lib/Firtool/CMakeLists.txt](lib/Firtool/CMakeLists.txt)
- [lib/Firtool/Firtool.cpp](lib/Firtool/Firtool.cpp)
- [tools/firtool/firtool.cpp](tools/firtool/firtool.cpp)

</details>



## Purpose and Scope

`firtool` is the primary command-line driver for compiling FIRRTL circuits to SystemVerilog. It orchestrates the complete FIRRTL compilation pipeline by coordinating multiple transformation stages, from initial FIRRTL parsing through final Verilog emission. The tool provides a unified interface to configure and execute the entire compilation flow described in the CIRCT architecture.

This document covers the `firtool` driver architecture, its main components, and how it coordinates the compilation pipeline. For detailed information about configuration options and command-line flags, see [FirtoolOptions and Configuration](#7.1). For the multi-stage pass pipeline organization, see [Compilation Pipeline Stages](#7.2).

For information about individual FIRRTL transformation passes, see the [FIRRTL Dialect System](#2). For Verilog emission details, see the [Verilog Generation Pipeline](#5).

## Architecture Overview

The `firtool` system consists of three main layers: the command-line tool executable, a library of pipeline configuration functions, and a C API for programmatic access.

### Component Structure

```mermaid
graph TB
    subgraph "Command-Line Layer"
        CLI["firtool executable<br/>tools/firtool/firtool.cpp"]
        CLIOPTS["Command-line Options<br/>--format, -o, --disable-opt, etc."]
    end
    
    subgraph "Library Layer"
        FIRTOOLLIB["Firtool Library<br/>lib/Firtool/Firtool.cpp"]
        OPTS["FirtoolOptions<br/>Configuration State"]
        POPULATE["Pipeline Population Functions<br/>populatePreprocessTransforms<br/>populateCHIRRTLToLowFIRRTL<br/>populateLowFIRRTLToHW<br/>populateHWToSV<br/>populateExportVerilog"]
    end
    
    subgraph "C API Layer"
        CAPI["C API Bindings<br/>lib/CAPI/Firtool/Firtool.cpp"]
        CAPIHDR["C API Header<br/>include/circt-c/Firtool/Firtool.h"]
    end
    
    subgraph "MLIR Infrastructure"
        PM["PassManager"]
        DIALECTS["FIRRTL/HW/SV/Seq Dialects"]
        PASSES["Transformation Passes"]
    end
    
    CLI --> CLIOPTS
    CLIOPTS --> OPTS
    CLI --> FIRTOOLLIB
    FIRTOOLLIB --> OPTS
    FIRTOOLLIB --> POPULATE
    POPULATE --> PM
    PM --> PASSES
    PASSES --> DIALECTS
    
    CAPI --> FIRTOOLLIB
    CAPIHDR --> CAPI
    
    style CLI fill:#ffe1e1
    style OPTS fill:#e1f5ff
    style POPULATE fill:#e1ffe1
    style PM fill:#fff4e1
```

**Sources:** [tools/firtool/firtool.cpp](), [lib/Firtool/Firtool.cpp](), [include/circt/Firtool/Firtool.h](), [lib/CAPI/Firtool/Firtool.cpp]()

### Key Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `main()` | [tools/firtool/firtool.cpp:848]() | Entry point, parses command-line options |
| `executeFirtool()` | [tools/firtool/firtool.cpp:769]() | Top-level compilation orchestration |
| `processBuffer()` | [tools/firtool/firtool.cpp:398]() | Processes a single input buffer |
| `FirtoolOptions` | [include/circt/Firtool/Firtool.h:32]() | Configuration state container |
| `populatePreprocessTransforms()` | [lib/Firtool/Firtool.cpp:27]() | Initial annotation and type lowering |
| `populateCHIRRTLToLowFIRRTL()` | [lib/Firtool/Firtool.cpp:57]() | High to low FIRRTL transformation |
| `populateLowFIRRTLToHW()` | [lib/Firtool/Firtool.cpp:232]() | FIRRTL to HW dialect conversion |
| `populateHWToSV()` | [lib/Firtool/Firtool.cpp:324]() | HW to SystemVerilog dialect |
| `populateExportVerilog()` | [lib/Firtool/Firtool.cpp:413]() | Final Verilog emission |

**Sources:** [tools/firtool/firtool.cpp:1-941](), [lib/Firtool/Firtool.cpp:1-468](), [include/circt/Firtool/Firtool.h:1-502]()

## Compilation Flow

The `firtool` driver executes a linear sequence of compilation stages, each implemented as a call to a pipeline population function that adds passes to an MLIR `PassManager`.

### Main Execution Sequence

```mermaid
graph TB
    START["main()"] --> INIT["Initialize LLVM/MLIR<br/>Register dialects and passes"]
    INIT --> PARSECLI["Parse command-line options<br/>Create FirtoolOptions"]
    PARSECLI --> SETUPIO["Setup input/output files<br/>Create SourceMgr"]
    SETUPIO --> DETECT["Auto-detect input format<br/>.fir or .mlir/.mlirbc"]
    
    DETECT --> PARSE{"Input Format?"}
    PARSE -->|".fir"| FIRPARSE["FIRParser<br/>importFIRFile()"]
    PARSE -->|".mlir"| MLIRPARSE["MLIR Parser<br/>parseSourceFile()"]
    
    FIRPARSE --> MODULE["OwningOpRef<ModuleOp>"]
    MLIRPARSE --> MODULE
    
    MODULE --> PM["Create PassManager<br/>Enable timing/verification"]
    PM --> PREPROC["populatePreprocessTransforms()"]
    
    PREPROC --> PARSEONLY{"Output == ParseOnly?"}
    PARSEONLY -->|"Yes"| EMIT
    PARSEONLY -->|"No"| HIGHFIR["populateCHIRRTLToLowFIRRTL()"]
    
    HIGHFIR --> LOWFIR{"Output == IRFir?"}
    LOWFIR -->|"Yes"| EMIT
    LOWFIR -->|"No"| TOHW["populateLowFIRRTLToHW()"]
    
    TOHW --> IRHW{"Output == IRHW?"}
    IRHW -->|"Yes"| EMIT
    IRHW -->|"No"| TOSV["populateHWToSV()"]
    
    TOSV --> FORMAT{"Output Format?"}
    FORMAT -->|"Verilog"| VERILOG["populateExportVerilog()"]
    FORMAT -->|"SplitVerilog"| SPLITV["populateExportSplitVerilog()"]
    FORMAT -->|"BTOR2"| BTOR["populateHWToBTOR2()"]
    FORMAT -->|"IR*"| EMIT
    
    VERILOG --> RUN["pm.run(module)"]
    SPLITV --> RUN
    BTOR --> RUN
    
    RUN --> EMIT["Emit output<br/>printOp() or already emitted"]
    EMIT --> EXIT["Exit without teardown"]
    
    style START fill:#ffe1e1
    style MODULE fill:#e1f5ff
    style PM fill:#fff4e1
    style EMIT fill:#e1ffe1
```

**Sources:** [tools/firtool/firtool.cpp:769-842](), [tools/firtool/firtool.cpp:398-596]()

### Pipeline Population Functions

Each stage of the compilation is populated by calling a dedicated function that adds the appropriate passes to the `PassManager`. These functions are defined in the firtool library and can be called programmatically.

```mermaid
graph LR
    subgraph "Stage 1: Preprocessing"
        PREPROC["populatePreprocessTransforms"]
        PREPROC --> CHECKRECUR["CheckRecursiveInstantiation"]
        PREPROC --> CHECKLAYERS["CheckLayers"]
        PREPROC --> LOWEROAGG["LowerOpenAggs"]
        PREPROC --> RESOLVEPATHS["ResolvePaths"]
        PREPROC --> LOWERANNOS["LowerFIRRTLAnnotations"]
    end
    
    subgraph "Stage 2: CHIRRTL to Low FIRRTL"
        CHIRRTL["populateCHIRRTLToLowFIRRTL"]
        CHIRRTL --> LOWERSIG["LowerSignatures"]
        CHIRRTL --> INFERWIDTH["InferWidths"]
        CHIRRTL --> INFERRESET["InferResets"]
        CHIRRTL --> DEDUP["Dedup"]
        CHIRRTL --> LOWERTYPES["LowerFIRRTLTypes"]
        CHIRRTL --> EXPANDWHENS["ExpandWhens"]
    end
    
    subgraph "Stage 3: Low FIRRTL to HW"
        TOHW["populateLowFIRRTLToHW"]
        TOHW --> LOWERXMR["LowerXMR"]
        TOHW --> LOWERLAYERS["LowerLayers"]
        TOHW --> GRANDCENTRAL["GrandCentral"]
        TOHW --> LOWERFIRTOHW["LowerFIRRTLToHWPass"]
    end
    
    subgraph "Stage 4: HW to SV"
        TOSV["populateHWToSV"]
        TOSV --> LOWERSIM["LowerSimToSV"]
        TOSV --> LOWERSEQ["LowerSeqToSV"]
        TOSV --> LOWERVERIF["LowerVerifToSV"]
        TOSV --> HWMEM["HWMemSimImpl"]
    end
    
    subgraph "Stage 5: Export"
        EXPORT["populateExportVerilog"]
        EXPORT --> PREPEMIT["PrepareForEmission"]
        EXPORT --> EXPORTV["ExportVerilog"]
    end
```

**Sources:** [lib/Firtool/Firtool.cpp:27-468](), [include/circt/Firtool/Firtool.h:467-496]()

## FirtoolOptions Configuration

The `FirtoolOptions` class encapsulates all configuration parameters for the compilation pipeline. It provides both a programmatic API and command-line integration.

### FirtoolOptions Class Structure

The `FirtoolOptions` class contains numerous fields controlling different aspects of compilation:

| Category | Key Options | Default |
|----------|-------------|---------|
| **Output Control** | `outputFilename` | `"-"` (stdout) |
| | `outputAnnotationFilename` | `""` |
| | `blackBoxRootPath` | `""` |
| **Optimization** | `disableOptimization` | `false` |
| | `disableLayerSink` | `false` |
| | `disableAggressiveMergeConnections` | `false` |
| | `disableWireElimination` | `false` |
| **Type Preservation** | `preserveAggregate` | `None` |
| | `preserveMode` | `None` |
| **Debug** | `enableDebugInfo` | `false` |
| | `stripDebugInfo` | `false` |
| | `stripFirDebugInfo` | `false` |
| **Build Mode** | `buildMode` | `BuildModeDefault` |
| **Deduplication** | `noDedup` | `false` |
| | `dedupClasses` | `true` |
| **Memory Handling** | `lowerMemories` | `false` |
| | `replSeqMem` | `false` |
| | `ignoreReadEnableMem` | `false` |
| **Randomization** | `disableRandom` | `None` |
| **Verification** | `verificationFlavor` | - |
| | `lintStaticAsserts` | `false` |
| | `lintXmrsInDesign` | `false` |

**Sources:** [include/circt/Firtool/Firtool.h:32-463](), [lib/Firtool/Firtool.cpp:473-896]()

### Command-Line to Code Mapping

The following diagram maps major command-line flags to their internal representations:

```mermaid
graph TB
    subgraph "Input/Output Flags"
        INFLAG["-format=fir|mlir"]
        OUTFLAG["-o <filename>"]
        SPLITFLAG["--split-input-file"]
    end
    
    subgraph "Optimization Flags"
        DISABLEOPT["--disable-opt"]
        NOLAYERSINK["--disable-layer-sink"]
        NODEDUP["--no-dedup"]
    end
    
    subgraph "Preservation Flags"
        PRESAGG["--preserve-aggregate"]
        PRESVAL["--preserve-values"]
    end
    
    subgraph "Debug Flags"
        DEBUGG["-g"]
        STRIPFIR["--strip-fir-debug-info"]
        STRIPDEBUG["--strip-debug-info"]
    end
    
    subgraph "Code: FirtoolOptions Fields"
        OUTFIELD["outputFilename"]
        DISOPTFIELD["disableOptimization"]
        LAYERSINKFIELD["disableLayerSink"]
        NODEDUPFIELD["noDedup"]
        PRESAGGFIELD["preserveAggregate"]
        PRESVALFIELD["preserveMode"]
        DEBUGFIELD["enableDebugInfo"]
        STRIPFIRFIELD["stripFirDebugInfo"]
        STRIPDEBUGFIELD["stripDebugInfo"]
    end
    
    OUTFLAG --> OUTFIELD
    DISABLEOPT --> DISOPTFIELD
    NOLAYERSINK --> LAYERSINKFIELD
    NODEDUP --> NODEDUPFIELD
    PRESAGG --> PRESAGGFIELD
    PRESVAL --> PRESVALFIELD
    DEBUGG --> DEBUGFIELD
    STRIPFIR --> STRIPFIRFIELD
    STRIPDEBUG --> STRIPDEBUGFIELD
    
    subgraph "Code: executeFirtool()"
        EXEC["Line 769-842<br/>Creates FirtoolOptions<br/>from command-line"]
    end
    
    OUTFIELD --> EXEC
    DISOPTFIELD --> EXEC
    LAYERSINKFIELD --> EXEC
```

**Sources:** [tools/firtool/firtool.cpp:81-310](), [lib/Firtool/Firtool.cpp:473-896]()

### Build Modes

The `buildMode` option provides preset configurations:

```mermaid
graph LR
    BUILDMODE["buildMode setting"]
    
    BUILDMODE --> DEFAULT["BuildModeDefault<br/>Uses explicit preserveMode"]
    BUILDMODE --> DEBUG["BuildModeDebug<br/>Sets preserveMode=Named<br/>Retains meaningful names"]
    BUILDMODE --> RELEASE["BuildModeRelease<br/>Sets preserveMode=None<br/>Aggressive optimization"]
    
    DEFAULT --> GETPRES["getPreserveMode()"]
    DEBUG --> GETPRES
    RELEASE --> GETPRES
    
    GETPRES --> DROPNAME["DropName pass<br/>Uses preserve mode"]
```

**Sources:** [include/circt/Firtool/Firtool.h:75-85](), [lib/Firtool/Firtool.cpp:84]()

## Input Processing

The `firtool` driver supports two input formats: native FIRRTL (`.fir`) and MLIR text/bytecode (`.mlir`, `.mlirbc`).

### Input Format Detection and Parsing

```mermaid
graph TB
    OPENFILE["openInputFile(inputFilename)"]
    OPENFILE --> DETECT{"inputFormat specified?"}
    
    DETECT -->|"Yes"| USESPEC["Use specified format"]
    DETECT -->|"No"| AUTO["Auto-detect from extension"]
    
    AUTO --> CHECKFIR{"ends_with('.fir')?"}
    CHECKFIR -->|"Yes"| SETFIR["inputFormat = InputFIRFile"]
    CHECKFIR -->|"No"| CHECKMLIR{"ends_with('.mlir')<br/>or is bytecode?"}
    CHECKMLIR -->|"Yes"| SETMLIR["inputFormat = InputMLIRFile"]
    CHECKMLIR -->|"No"| ERROR["Error: unknown format"]
    
    USESPEC --> PARSE
    SETFIR --> PARSE
    SETMLIR --> PARSE
    
    PARSE{"inputFormat?"}
    PARSE -->|"FIR"| FIRPARSER["FIRParser<br/>importFIRFile()"]
    PARSE -->|"MLIR"| MLIRPARSER["parseSourceFile()"]
    
    FIRPARSER --> PARSETIMER["Nested timing scope"]
    MLIRPARSER --> PARSETIMER
    
    PARSETIMER --> MODULE["OwningOpRef<ModuleOp>"]
```

**Sources:** [tools/firtool/firtool.cpp:784-797](), [tools/firtool/firtool.cpp:428-457]()

### Split Input Processing

The `--split-input-file` flag enables processing multiple independent circuits from a single file:

```mermaid
graph TB
    SPLIT["splitInputFile flag"]
    SPLIT -->|"false"| SINGLE["processInputSplit()"]
    SPLIT -->|"true"| MULTI["splitAndProcessBuffer()"]
    
    MULTI --> SPLITBUF["Split buffer on<br/>'// -----' markers"]
    SPLITBUF --> LOOP["For each split"]
    LOOP --> SINGLE
    
    SINGLE --> SOURCEMGR["Create SourceMgr<br/>Add buffer"]
    SOURCEMGR --> HANDLER{"verifyDiagnostics?"}
    HANDLER -->|"Yes"| VERIFYHANDLER["SourceMgrDiagnosticVerifierHandler"]
    HANDLER -->|"No"| REGULARHANDLER["SourceMgrDiagnosticHandler<br/>FileLineColLocsAsNotesDiagnosticHandler<br/>ErrorDiagnosticDumper"]
    
    VERIFYHANDLER --> PROCBUF["processBuffer()"]
    REGULARHANDLER --> PROCBUF
```

**Sources:** [tools/firtool/firtool.cpp:736-764](), [tools/firtool/firtool.cpp:704-732]()

## Pass Manager Integration

The `firtool` driver extensively uses MLIR's `PassManager` infrastructure, with custom instrumentation for verbose output and timing.

### Pass Manager Setup

```mermaid
graph TB
    PM["PassManager pm(&context)"]
    PM --> ENABLEVERIFY["pm.enableVerifier(verifyPasses)"]
    ENABLEVERIFY --> ENABLETIMING["pm.enableTiming(ts)"]
    
    ENABLETIMING --> VERBOSE{"verbosePassExecutions?"}
    VERBOSE -->|"Yes"| INSTRUMENT["pm.addInstrumentation(<br/>VerbosePassInstrumentation)"]
    VERBOSE -->|"No"| APPLYCL
    
    INSTRUMENT --> APPLYCL["applyPassManagerCLOptions(pm)"]
    
    APPLYCL --> STAGE1["populatePreprocessTransforms(pm, opt)"]
    STAGE1 --> STAGE2["populateCHIRRTLToLowFIRRTL(pm, opt)"]
    STAGE2 --> STAGE3["populateLowFIRRTLToHW(pm, opt, inputFilename)"]
    STAGE3 --> STAGE4["populateHWToSV(pm, opt)"]
    STAGE4 --> STAGE5["populateExport*(pm, opt, ...)"]
    
    STAGE5 --> RUN["pm.run(module.get())"]
```

**Sources:** [tools/firtool/firtool.cpp:470-582]()

### Verbose Pass Execution Instrumentation

The `VerbosePassInstrumentation` class provides detailed logging of pass execution:

```mermaid
graph LR
    VERBOSE["verbosePassExecutions flag"]
    VERBOSE --> INSTRUMENT["VerbosePassInstrumentation<br/>CircuitOp, ModuleOp"]
    
    INSTRUMENT --> BEFORE["runBeforePass()<br/>Log pass name + timestamp"]
    BEFORE --> RUNPASS["Execute pass"]
    RUNPASS --> AFTER["runAfterPass()<br/>Log duration"]
    
    AFTER --> STDERR["stderr output:<br/>'[firtool] Running pass...'<br/>'[firtool] -- Done in X.XXX sec'"]
```

**Sources:** [tools/firtool/firtool.cpp:473-477](), [tools/firtool/firtool.cpp:421-466]()

## Plugin System

The `firtool` driver supports loading external pass plugins at four different pipeline stages.

### Plugin Insertion Points

```mermaid
graph TB
    PLUGIN["--load-pass-plugin<br/>Load .so/.dylib"]
    PLUGIN --> REGISTER["plugin.registerPassRegistryCallbacks()"]
    
    STAGE1["After FIR Parsing"] --> HIGH["--high-firrtl-pass-plugin<br/>Insert passes in MLIR text format"]
    STAGE2["Before HW Lowering"] --> LOW["--low-firrtl-pass-plugin<br/>Insert passes in MLIR text format"]
    STAGE3["After HW Lowering"] --> HW["--hw-pass-plugin<br/>Insert passes in MLIR text format"]
    STAGE4["After SV Lowering"] --> SV["--sv-pass-plugin<br/>Insert passes in MLIR text format"]
    
    HIGH --> PARSE1["parsePassPipeline(highFIRRTLPassPlugin, pm)"]
    LOW --> PARSE2["parsePassPipeline(lowFIRRTLPassPlugin, pm)"]
    HW --> PARSE3["parsePassPipeline(hwPassPlugin, pm)"]
    SV --> PARSE4["parsePassPipeline(svPassPlugin, pm)"]
```

**Sources:** [tools/firtool/firtool.cpp:146-171](), [tools/firtool/firtool.cpp:492-527](), [tools/firtool/firtool.cpp:859-870]()

## C API

The firtool library provides a C API for programmatic access, enabling integration with other tools and languages.

### C API Structure

The C API mirrors the C++ API structure with opaque handles and conversion functions:

| C API Function | C++ Implementation | Purpose |
|----------------|-------------------|---------|
| `circtFirtoolOptionsCreateDefault()` | `new FirtoolOptions()` | Create default options |
| `circtFirtoolOptionsDestroy()` | `delete unwrap(options)` | Destroy options |
| `circtFirtoolOptionsSet*()` | `unwrap(options)->set*()` | Configure options |
| `circtFirtoolPopulatePreprocessTransforms()` | `firtool::populatePreprocessTransforms()` | Add preprocessing passes |
| `circtFirtoolPopulateCHIRRTLToLowFIRRTL()` | `firtool::populateCHIRRTLToLowFIRRTL()` | Add CHIRRTL lowering |
| `circtFirtoolPopulateLowFIRRTLToHW()` | `firtool::populateLowFIRRTLToHW()` | Add FIRRTL to HW lowering |
| `circtFirtoolPopulateHWToSV()` | `firtool::populateHWToSV()` | Add HW to SV lowering |
| `circtFirtoolPopulateExportVerilog()` | `firtool::populateExportVerilog()` | Add Verilog export |
| `circtFirtoolPopulateExportSplitVerilog()` | `firtool::populateExportSplitVerilog()` | Add split Verilog export |

**Sources:** [lib/CAPI/Firtool/Firtool.cpp:1-385](), [include/circt-c/Firtool/Firtool.h:1-256]()

### C API Usage Pattern

```mermaid
graph TB
    CREATE["circtFirtoolOptionsCreateDefault()"]
    CREATE --> CONFIGURE["circtFirtoolOptionsSet*()<br/>Configure options"]
    
    CONFIGURE --> PM["Create MlirPassManager"]
    PM --> POP1["circtFirtoolPopulatePreprocessTransforms()"]
    POP1 --> POP2["circtFirtoolPopulateCHIRRTLToLowFIRRTL()"]
    POP2 --> POP3["circtFirtoolPopulateLowFIRRTLToHW()"]
    POP3 --> POP4["circtFirtoolPopulateHWToSV()"]
    POP4 --> POP5["circtFirtoolPopulateExportVerilog()"]
    
    POP5 --> RUN["mlirPassManagerRun()"]
    RUN --> DESTROY["circtFirtoolOptionsDestroy()"]
```

**Sources:** [lib/CAPI/Firtool/Firtool.cpp:324-384]()

## Output Formats

The `firtool` driver supports multiple output formats controlled by command-line flags.

### Output Format Selection

| Format | Flag | Description | Implementation |
|--------|------|-------------|----------------|
| Parse Only | `--parse-only` | FIRRTL after parsing and annotation lowering | Stop after preprocessing |
| IR FIR | `--ir-fir` | FIRRTL dialect after full pipeline | Stop after CHIRRTL lowering |
| IR HW | `--ir-hw` | HW dialect | Stop after FIRRTL to HW lowering |
| IR SV | `--ir-sv` | SV dialect | Stop after HW to SV lowering |
| IR Verilog | `--ir-verilog` | IR after Verilog preparation | Run ExportVerilog but discard output |
| Verilog | `--verilog` (default) | Single SystemVerilog file | `populateExportVerilog()` |
| Split Verilog | `--split-verilog` | Multiple files, one per module | `populateExportSplitVerilog()` |
| BTOR2 | `--btor2` | BTOR2 format for verification | `populateHWToBTOR2()` |
| Disabled | `--disable-output` | No output | Skip output emission |

**Sources:** [tools/firtool/firtool.cpp:173-202](), [tools/firtool/firtool.cpp:541-578]()

### Intermediate IR Dumps

Additional flags control intermediate IR output:

```mermaid
graph LR
    HWOUT["--output-hw-mlir"]
    FINALMLIR["--output-final-mlir"]
    
    HWOUT --> DUMPIR1["DumpIRPass after<br/>populateLowFIRRTLToHW()"]
    FINALMLIR --> FINALIZE["populateFinalizeIR()"]
    FINALIZE --> DUMPIR2["DumpIRPass after<br/>ExportVerilog"]
```

**Sources:** [tools/firtool/firtool.cpp:519-520](), [tools/firtool/firtool.cpp:571-577]()

## Diagnostic Handling

The `firtool` driver provides sophisticated diagnostic handling with multiple output modes.

### Diagnostic Handler Stack

```mermaid
graph TB
    VERIFY{"verifyDiagnostics?"}
    
    VERIFY -->|"No"| REGULAR["Regular diagnostics"]
    VERIFY -->|"Yes"| VERIFIER["Diagnostic verification mode"]
    
    REGULAR --> SOURCEMGR["SourceMgrDiagnosticHandler<br/>Emit to stderr"]
    SOURCEMGR --> FILELOC["FileLineColLocsAsNotesDiagnosticHandler<br/>Attach location notes"]
    FILELOC --> ERRORDUMP["ErrorDiagnosticDumper<br/>JSON output if configured"]
    
    VERIFIER --> VERIFYHANDLER["SourceMgrDiagnosticVerifierHandler<br/>Check against expected-error markers"]
```

**Sources:** [tools/firtool/firtool.cpp:598-623](), [tools/firtool/firtool.cpp:625-699](), [tools/firtool/firtool.cpp:719-731]()

### Error Diagnostics JSON Output

The `--output-error-diagnostics` flag enables JSON export of error diagnostics:

```mermaid
graph LR
    FLAG["--output-error-diagnostics"]
    FLAG --> HANDLER["ErrorDiagnosticDumper"]
    
    HANDLER --> CAPTURE["Capture error diagnostics<br/>convertToJSON()"]
    CAPTURE --> JSON["json::OStream<br/>Array of error objects"]
    
    JSON --> FIELDS["Fields:<br/>- message<br/>- location array<br/>- severity"]
```

**Sources:** [tools/firtool/firtool.cpp:625-699](), [tools/firtool/firtool.cpp:220-223]()

## Threading and Parallelism

The `firtool` driver supports parallel compilation through MLIR's threading infrastructure.

### Thread Pool Configuration

```mermaid
graph TB
    NUMTHREADS["--num-threads N<br/>(alias: -j N)"]
    NUMTHREADS --> STRATEGY["ThreadPoolStrategy =<br/>hardware_concurrency(numThreads)"]
    
    STRATEGY --> PARALLEL["llvm::parallel::strategy"]
    STRATEGY --> POOL["DefaultThreadPool(strategy)"]
    
    POOL --> CONTEXT["MLIRContext with<br/>Threading::DISABLED initially"]
    CONTEXT --> SETPOOL["context.setThreadPool(threadPool)"]
    
    SETPOOL --> PM["PassManager parallelizes<br/>eligible passes"]
```

**Sources:** [tools/firtool/firtool.cpp:301-309](), [tools/firtool/firtool.cpp:916-928]()

## Timing and Performance Measurement

The driver includes comprehensive timing measurement capabilities.

### Timing Infrastructure

```mermaid
graph LR
    TM["DefaultTimingManager tm"]
    TM --> CL["applyDefaultTimingManagerCLOptions(tm)"]
    CL --> ROOT["tm.getRootScope()"]
    
    ROOT --> NESTED["TimingScope nesting<br/>- FIR Parser<br/>- MLIR Parser<br/>- Pass execution<br/>- Output emission"]
    
    NESTED --> REPORT["Timing report to stderr"]
```

**Sources:** [tools/firtool/firtool.cpp:772-774](), [tools/firtool/firtool.cpp:429](), [tools/firtool/firtool.cpp:454]()

---

# Page: FirtoolOptions and Configuration

# FirtoolOptions and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt-c/Firtool/Firtool.h](include/circt-c/Firtool/Firtool.h)
- [include/circt/Dialect/FIRRTL/Passes.h](include/circt/Dialect/FIRRTL/Passes.h)
- [include/circt/Dialect/FIRRTL/Passes.td](include/circt/Dialect/FIRRTL/Passes.td)
- [include/circt/Firtool/Firtool.h](include/circt/Firtool/Firtool.h)
- [lib/CAPI/Firtool/Firtool.cpp](lib/CAPI/Firtool/Firtool.cpp)
- [lib/Dialect/FIRRTL/Transforms/CMakeLists.txt](lib/Dialect/FIRRTL/Transforms/CMakeLists.txt)
- [lib/Firtool/CMakeLists.txt](lib/Firtool/CMakeLists.txt)
- [lib/Firtool/Firtool.cpp](lib/Firtool/Firtool.cpp)
- [tools/firtool/firtool.cpp](tools/firtool/firtool.cpp)

</details>



This page documents the `FirtoolOptions` class and its configuration mechanisms. The `FirtoolOptions` class is the central configuration object that controls the behavior of the firtool compilation pipeline. For information about the actual pipeline stages and their execution, see [Compilation Pipeline Stages](#7.2).

## Overview

The `FirtoolOptions` class encapsulates all configuration settings for the firtool compiler. It provides a type-safe interface for controlling compilation behavior across all pipeline stages, from FIRRTL parsing through Verilog emission. The class supports three primary configuration methods: command-line options, C API setters, and direct programmatic access.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["Command-Line Arguments<br/>(firtool.cpp:81-309)"]
        CAPI["C API Setters<br/>(Firtool.cpp:34-318)"]
        PROG["Programmatic Setters<br/>(Firtool.h:173-409)"]
    end
    
    subgraph "FirtoolOptions Class"
        OPT["FirtoolOptions<br/>(Firtool.h:32-463)"]
        FIELDS["Configuration Fields<br/>- outputFilename<br/>- buildMode<br/>- preserveMode<br/>- optimization flags<br/>- memory settings<br/>- etc."]
    end
    
    subgraph "Pipeline Population"
        PRE["populatePreprocessTransforms()"]
        CHIRRTL["populateCHIRRTLToLowFIRRTL()"]
        LOWHW["populateLowFIRRTLToHW()"]
        HWSV["populateHWToSV()"]
        EXPORT["populateExportVerilog()"]
    end
    
    CLI --> OPT
    CAPI --> OPT
    PROG --> OPT
    OPT --> FIELDS
    
    OPT --> PRE
    OPT --> CHIRRTL
    OPT --> LOWHW
    OPT --> HWSV
    OPT --> EXPORT
```

**Sources:** [include/circt/Firtool/Firtool.h:32-463](), [tools/firtool/firtool.cpp:81-309](), [lib/CAPI/Firtool/Firtool.cpp:25-384]()

## Configuration Methods

### Command-Line Configuration

The firtool command-line tool defines options that are parsed into a `FirtoolOptions` instance. Command-line options are registered using LLVM's `cl::opt` system and read by the firtool executable.

```mermaid
graph LR
    MAIN["main()<br/>(firtool.cpp:848)"]
    PARSE["cl::ParseCommandLineOptions()<br/>(firtool.cpp:913)"]
    CLOPT["Command-Line Options<br/>(firtool.cpp:81-309)"]
    FOPT["FirtoolOptions instance<br/>(firtool.cpp:931)"]
    EXEC["executeFirtool()<br/>(firtool.cpp:769)"]
    
    MAIN --> PARSE
    CLOPT --> PARSE
    PARSE --> FOPT
    FOPT --> EXEC
```

Example command-line options include:
- `-o` / `outputFilename` - Output file or directory
- `--disable-opt` - Disable optimizations
- `--preserve-values` - Control value preservation
- `--O` - Build mode (debug/release)

**Sources:** [tools/firtool/firtool.cpp:81-309](), [tools/firtool/firtool.cpp:848-940]()

### C API Configuration

The C API provides a language-agnostic interface for configuring firtool from external tools. Each option has a corresponding setter function that accepts C-compatible types.

```mermaid
graph TB
    CREATE["circtFirtoolOptionsCreateDefault()"]
    OPTS["CirctFirtoolFirtoolOptions<br/>(opaque pointer)"]
    
    SET1["circtFirtoolOptionsSetOutputFilename()"]
    SET2["circtFirtoolOptionsSetBuildMode()"]
    SET3["circtFirtoolOptionsSetDisableOptimization()"]
    SET4["circtFirtoolOptionsSet...<br/>(40+ setter functions)"]
    
    POP1["circtFirtoolPopulatePreprocessTransforms()"]
    POP2["circtFirtoolPopulateCHIRRTLToLowFIRRTL()"]
    POP3["circtFirtoolPopulateLowFIRRTLToHW()"]
    
    CREATE --> OPTS
    OPTS --> SET1
    OPTS --> SET2
    OPTS --> SET3
    OPTS --> SET4
    
    OPTS --> POP1
    OPTS --> POP2
    OPTS --> POP3
```

**Sources:** [include/circt-c/Firtool/Firtool.h:79-253](), [lib/CAPI/Firtool/Firtool.cpp:25-384]()

### Programmatic Configuration

C++ code can directly instantiate and configure `FirtoolOptions` objects using builder-style setter methods.

```cpp
// Example usage pattern
firtool::FirtoolOptions options;
options.setOutputFilename("output.v")
       .setDisableOptimization(false)
       .setBuildMode(FirtoolOptions::BuildModeRelease)
       .setPreserveAggregate(firrtl::PreserveAggregate::Vec);
```

**Sources:** [include/circt/Firtool/Firtool.h:173-409]()

## Option Categories

### Output Control Options

These options control where and how output files are generated.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `outputFilename` | `std::string` | `"-"` | Output filename or directory path |
| `outputAnnotationFilename` | `std::string` | `""` | Output file for trace annotations |
| `exportModuleHierarchy` | `bool` | `false` | Emit module hierarchy JSON files |

**Sources:** [include/circt/Firtool/Firtool.h:412-450]()

### Build Mode and Optimization Options

Build mode is a high-level setting that controls optimization and value preservation defaults.

| Option | Type | Values | Description |
|--------|------|--------|-------------|
| `buildMode` | `BuildMode` | `BuildModeDefault`, `BuildModeDebug`, `BuildModeRelease` | Controls optimization level |
| `disableOptimization` | `bool` | `false` | Disable all optimizations |
| `disableLayerSink` | `bool` | `false` | Disable layer sinking optimization |
| `disableAggressiveMergeConnections` | `bool` | `false` | Disable aggressive connection merging |
| `disableWireElimination` | `bool` | `false` | Disable wire elimination pass |
| `noDedup` | `bool` | `false` | Disable module deduplication |
| `dedupClasses` | `bool` | `true` | Deduplicate FIRRTL classes |

The `buildMode` affects the effective `preserveMode`:
- `BuildModeDebug` → `PreserveValues::Named`
- `BuildModeRelease` → `PreserveValues::None`
- `BuildModeDefault` → Uses explicit `preserveMode` setting

**Sources:** [include/circt/Firtool/Firtool.h:37-85](), [include/circt/Firtool/Firtool.h:423-428]()

### Type and Value Preservation Options

Control how aggregate types and named values are preserved through compilation.

| Option | Type | Values | Description |
|--------|------|--------|-------------|
| `preserveAggregate` | `PreserveAggregate::PreserveMode` | `None`, `OneDimVec`, `Vec`, `All` | Controls aggregate type lowering |
| `preserveMode` | `PreserveValues::PreserveMode` | `Strip`, `None`, `Named`, `All` | Controls value name preservation |

**Aggregate Preservation Modes:**
- `None` - Lower all aggregates to ground types
- `OneDimVec` - Preserve 1D vectors only (e.g., `UInt<2>[3]`)
- `Vec` - Preserve all vectors
- `All` - Preserve vectors and bundles

**Value Preservation Modes:**
- `Strip` - Strip all names
- `None` - Best-effort preservation
- `Named` - Preserve meaningful names (not starting with `_`)
- `All` - Preserve all values

**Sources:** [include/circt/Firtool/Firtool.h:420-421](), [include/circt/Dialect/FIRRTL/Passes.h:26-60]()

### Annotation Processing Options

Control how FIRRTL annotations are processed and lowered.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `disableAnnotationsUnknown` | `bool` | `false` | Ignore unknown annotations during parsing |
| `disableAnnotationsClassless` | `bool` | `false` | Ignore classless annotations |
| `lowerAnnotationsNoRefTypePorts` | `bool` | `false` | Create real ports instead of ref ports |
| `enableAnnotationWarning` | `bool` | `false` | Emit warnings for annotation issues |

**Sources:** [include/circt/Firtool/Firtool.h:414-417]()

### Memory Configuration Options

Options controlling memory lowering and implementation.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `lowerMemories` | `bool` | `false` | Lower memories to mask arrays |
| `replSeqMem` | `bool` | `false` | Replace sequential memories for macro replacement |
| `replSeqMemFile` | `std::string` | `""` | File for sequential memory metadata |
| `ignoreReadEnableMem` | `bool` | `false` | Ignore read enable signals |
| `vbToBV` | `bool` | `false` | Transform vector-of-bundles to bundle-of-vectors |

**Sources:** [include/circt/Firtool/Firtool.h:432-436]()

### Randomization Control

Control initialization randomization for registers and memories.

| Option | Type | Values | Description |
|--------|------|--------|-------------|
| `disableRandom` | `RandomKind` | `None`, `Mem`, `Reg`, `All` | Disable randomization for specific elements |

The `isRandomEnabled(RandomKind)` method checks if randomization is enabled for a given kind.

**Sources:** [include/circt/Firtool/Firtool.h:38](), [include/circt/Firtool/Firtool.h:71-73](), [include/circt/Firtool/Firtool.h:437]()

### Debug Information Options

Control generation and preservation of debug information.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `enableDebugInfo` | `bool` | `false` | Generate FIRRTL-level debug tracking |
| `stripDebugInfo` | `bool` | `false` | Strip all debug info from output |
| `stripFirDebugInfo` | `bool` | `false` | Strip only `.fir` file debug info |

**Sources:** [include/circt/Firtool/Firtool.h:422](), [include/circt/Firtool/Firtool.h:451-452]()

### Verification and Assertion Options

Control verification operation lowering and checking.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `verificationFlavor` | `VerificationFlavor` | - | Verification construct lowering style |
| `symbolicValueLowering` | `SymbolicValueLowering` | - | How to lower symbolic values |
| `lintStaticAsserts` | `bool` | - | Check static assertions during compilation |
| `lintXmrsInDesign` | `bool` | - | Lint for cross-module references |

**Sources:** [include/circt/Firtool/Firtool.h:441](), [include/circt/Firtool/Firtool.h:456-459]()

### Clock Gate Configuration

Options for externalizing clock gate modules.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `ckgModuleName` | `std::string` | - | External clock gate module name |
| `ckgInputName` | `std::string` | - | Clock input port name |
| `ckgOutputName` | `std::string` | - | Clock output port name |
| `ckgEnableName` | `std::string` | - | Enable port name |
| `ckgTestEnableName` | `std::string` | - | Test enable port name |
| `ckgInstName` | `std::string` | - | Instance name pattern |

These are aggregated via `getClockGateOptions()` into a `seq::ExternalizeClockGateOptions` struct.

**Sources:** [include/circt/Firtool/Firtool.h:101-114](), [include/circt/Firtool/Firtool.h:444-449]()

### SystemVerilog Emission Options

Control how SystemVerilog is emitted.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `emitSeparateAlwaysBlocks` | `bool` | `false` | Emit separate always blocks instead of merging |
| `addMuxPragmas` | `bool` | `false` | Add synthesis pragmas to mux operations |
| `addVivadoRAMAddressConflictSynthesisBugWorkaround` | `bool` | `false` | Add workaround for Vivado bug |

**Sources:** [include/circt/Firtool/Firtool.h:442-443]()

### Grand Central and View Options

Options for Grand Central interface generation.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `companionMode` | `CompanionMode` | `Bind` | How to handle companion modules |
| `noViews` | `bool` | `false` | Delete FIRRTL view intrinsics |

**Companion Modes:**
- `Bind` - Lower to SystemVerilog binds
- `Instantiate` - Instantiate in design
- `Drop` - Remove from design

**Sources:** [include/circt/Firtool/Firtool.h:62-70](), [include/circt/Firtool/Firtool.h:429-430]()

### Domain and Layer Options

Control domain checking and layer handling.

| Option | Type | Values | Description |
|--------|------|--------|-------------|
| `domainMode` | `DomainMode` | `Strip`, `Disable`, `Check`, `Infer`, `InferAll` | Domain checking/inference mode |
| `emitAllBindFiles` | `bool` | `false` | Emit bind files for private modules |

The `toInferDomainsPassMode()` method converts `DomainMode` to `firrtl::InferDomainsMode` for pass configuration.

**Sources:** [include/circt/Firtool/Firtool.h:40-69](), [include/circt/Firtool/Firtool.h:462]()

### Black Box and File Path Options

Control external file handling.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `blackBoxRootPath` | `std::string` | `""` | Root path for black box annotations |

**Sources:** [include/circt/Firtool/Firtool.h:433]()

### Miscellaneous Options

Additional configuration flags.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `probesToSignals` | `bool` | `false` | Convert probes to non-probe signals |
| `fixupEICGWrapper` | `bool` | `false` | Lower EICG_wrapper modules to clock gate intrinsics |
| `disableCSEinClasses` | `bool` | `false` | Disable CSE in class modules only |
| `selectDefaultInstanceChoice` | `bool` | - | Select default for instance choice operations |
| `inlineInputOnlyModules` | `bool` | - | Inline modules with only input ports |

**Sources:** [include/circt/Firtool/Firtool.h:419](), [include/circt/Firtool/Firtool.h:453-461]()

## FirtoolOptions Class Structure

The `FirtoolOptions` class follows a builder pattern with fluent setter methods.

```mermaid
classDiagram
    class FirtoolOptions {
        +FirtoolOptions()
        
        +getOutputFilename() StringRef
        +getPreserveMode() PreserveMode
        +isRandomEnabled(RandomKind) bool
        +getClockGateOptions() ExternalizeClockGateOptions
        +shouldDisableOptimization() bool
        +40+ other getters...
        
        +setOutputFilename(StringRef) FirtoolOptions&
        +setBuildMode(BuildMode) FirtoolOptions&
        +setDisableOptimization(bool) FirtoolOptions&
        +40+ other setters...
        
        -std::string outputFilename
        -BuildMode buildMode
        -bool disableOptimization
        -PreserveMode preserveMode
        -40+ other fields...
    }
    
    class BuildMode {
        <<enumeration>>
        BuildModeDefault
        BuildModeDebug
        BuildModeRelease
    }
    
    class RandomKind {
        <<enumeration>>
        None
        Mem
        Reg
        All
    }
    
    class DomainMode {
        <<enumeration>>
        Strip
        Disable
        Check
        Infer
        InferAll
    }
    
    FirtoolOptions --> BuildMode
    FirtoolOptions --> RandomKind
    FirtoolOptions --> DomainMode
```

**Sources:** [include/circt/Firtool/Firtool.h:32-463]()

## Pipeline Integration

`FirtoolOptions` is passed to pipeline population functions that configure the pass manager based on the settings.

```mermaid
graph TB
    OPT["FirtoolOptions<br/>instance"]
    
    subgraph "Pipeline Population Functions"
        PRE["populatePreprocessTransforms()<br/>(Firtool.cpp:27-54)"]
        CHIRRTL["populateCHIRRTLToLowFIRRTL()<br/>(Firtool.cpp:57-229)"]
        LOWHW["populateLowFIRRTLToHW()<br/>(Firtool.cpp:232-321)"]
        HWSV["populateHWToSV()<br/>(Firtool.cpp:324-370)"]
        PREP["populatePrepareForExportVerilog()<br/>(Firtool.cpp:374-410)"]
        EXPORT["populateExportVerilog()<br/>(Firtool.cpp:413-431)"]
    end
    
    subgraph "Pass Manager Configuration"
        PM["PassManager"]
        PASSES["Individual Passes<br/>- LowerAnnotations<br/>- InferWidths<br/>- Dedup<br/>- etc."]
    end
    
    OPT --> PRE
    OPT --> CHIRRTL
    OPT --> LOWHW
    OPT --> HWSV
    OPT --> PREP
    OPT --> EXPORT
    
    PRE --> PM
    CHIRRTL --> PM
    LOWHW --> PM
    HWSV --> PM
    PREP --> PM
    EXPORT --> PM
    
    PM --> PASSES
```

### Option Usage by Pipeline Stage

Each pipeline stage queries relevant options:

**Preprocessing (`populatePreprocessTransforms`):**
- `shouldDisableClasslessAnnotations()`
- `shouldDisableUnknownAnnotations()`
- `shouldLowerNoRefTypePortAnnotations()`
- `shouldEnableDebugInfo()`
- `shouldFixupEICGWrapper()`
- `getDomainMode()`

**CHIRRTL to Low FIRRTL (`populateCHIRRTLToLowFIRRTL`):**
- `shouldSelectDefaultInstanceChoice()`
- `shouldDisableOptimization()`
- `shouldDisableCSEinClasses()`
- `getPreserveMode()`
- `shouldReplaceSequentialMemories()`
- `shouldIgnoreReadEnableMemories()`
- `shouldDedup()`
- `shouldDedupClasses()`
- `shouldConvertVecOfBundle()`
- `shouldLowerMemories()`
- `getPreserveAggregate()`
- `isRandomEnabled(RandomKind::Reg)`
- `shouldDisableAggressiveMergeConnections()`
- `shouldInlineInputOnlyModules()`

**Low FIRRTL to HW (`populateLowFIRRTLToHW`):**
- `shouldDisableLayerSink()`
- `getEmitAllBindFiles()`
- `getOutputFilename()`
- `getCompanionMode()`
- `getNoViews()`
- `getBlackBoxRootPath()`
- `getOutputAnnotationFilename()`
- `getLintStaticAsserts()`
- `getLintXmrsInDesign()`
- `shouldEnableAnnotationWarning()`
- `getVerificationFlavor()`

**HW to SV (`populateHWToSV`):**
- `getSymbolicValueLowering()`
- `getClockGateOptions()`
- `isRandomEnabled(RandomKind::Reg)`
- `isRandomEnabled(RandomKind::Mem)`
- `shouldEmitSeparateAlwaysBlocks()`
- `shouldReplaceSequentialMemories()`
- `shouldIgnoreReadEnableMemories()`
- `shouldAddMuxPragmas()`
- `shouldAddVivadoRAMAddressConflictSynthesisBugWorkaround()`

**Export Verilog Preparation:**
- `shouldStripFirDebugInfo()`
- `shouldStripDebugInfo()`
- `shouldExportModuleHierarchy()`

**Sources:** [lib/Firtool/Firtool.cpp:27-467]()

## Configuration Flow in firtool Executable

```mermaid
sequenceDiagram
    participant Main as main()
    participant CL as CommandLine Parser
    participant Opts as FirtoolOptions
    participant Exec as executeFirtool()
    participant PM as PassManager
    participant Pop as Pipeline Populators
    
    Main->>CL: ParseCommandLineOptions()
    Note over CL: Parse CLI flags into<br/>global cl::opt variables
    
    Main->>Opts: Create default instance
    Note over Opts: Reads values from<br/>global cl::opt variables
    
    Main->>Exec: executeFirtool(context, opts)
    
    Exec->>PM: Create PassManager
    
    Exec->>Pop: populatePreprocessTransforms(pm, opts)
    Pop->>Opts: Query options
    Pop->>PM: Add configured passes
    
    Exec->>Pop: populateCHIRRTLToLowFIRRTL(pm, opts)
    Pop->>Opts: Query options
    Pop->>PM: Add configured passes
    
    Exec->>Pop: populateLowFIRRTLToHW(pm, opts, filename)
    Pop->>Opts: Query options
    Pop->>PM: Add configured passes
    
    Exec->>Pop: populateHWToSV(pm, opts)
    Pop->>Opts: Query options
    Pop->>PM: Add configured passes
    
    Exec->>Pop: populateExportVerilog(pm, opts, os)
    Pop->>Opts: Query options
    Pop->>PM: Add configured passes
    
    Exec->>PM: pm.run(module)
    Note over PM: Execute all passes<br/>with configured behavior
```

**Sources:** [tools/firtool/firtool.cpp:769-842](), [tools/firtool/firtool.cpp:848-940](), [lib/Firtool/Firtool.cpp:27-467]()

## C API Option Registration

The C API provides a wrapper that exposes `FirtoolOptions` to C and other languages.

```mermaid
graph LR
    subgraph "C API Layer"
        CSTRUCT["CirctFirtoolFirtoolOptions<br/>(opaque struct)"]
        CCREATE["circtFirtoolOptionsCreateDefault()"]
        CSET["circtFirtoolOptionsSet...()<br/>(40+ setters)"]
        CPOP["circtFirtoolPopulate...()<br/>(6 populators)"]
    end
    
    subgraph "C++ Implementation"
        CPPCLASS["FirtoolOptions<br/>(C++ class)"]
        CPPSET["set...() methods"]
        CPPPOP["populate...() functions"]
    end
    
    CCREATE -->|"new FirtoolOptions()"| CPPCLASS
    CSET -->|"unwrap()->set...()"| CPPSET
    CPOP -->|"firtool::populate...()"| CPPPOP
    
    CSTRUCT -->|"wraps"| CPPCLASS
```

The C API uses `wrap()` and `unwrap()` macros to convert between opaque C handles and C++ pointers:

```cpp
DEFINE_C_API_PTR_METHODS(CirctFirtoolFirtoolOptions,
                         circt::firtool::FirtoolOptions)
```

**Sources:** [lib/CAPI/Firtool/Firtool.cpp:18-19](), [include/circt-c/Firtool/Firtool.h:21-23]()

## Command-Line Option Registration

Command-line options in `firtool.cpp` are mapped to `FirtoolOptions` fields through a `FirtoolCmdOptions` struct that holds `cl::opt` instances. The registration function `registerFirtoolCLOptions()` makes these available globally.

```mermaid
graph TB
    subgraph "Command-Line Definitions"
        CLOPT1["cl::opt<std::string> outputFilename"]
        CLOPT2["cl::opt<BuildMode> buildMode"]
        CLOPT3["cl::opt<bool> disableOptimization"]
        CLOPT4["40+ other cl::opt variables"]
    end
    
    subgraph "FirtoolCmdOptions Struct"
        CMDSTRUCT["FirtoolCmdOptions<br/>(Firtool.cpp:477-821)"]
    end
    
    subgraph "FirtoolOptions Instance"
        OPTINST["FirtoolOptions()<br/>constructor reads cl::opt values"]
    end
    
    CLOPT1 --> CMDSTRUCT
    CLOPT2 --> CMDSTRUCT
    CLOPT3 --> CMDSTRUCT
    CLOPT4 --> CMDSTRUCT
    
    CMDSTRUCT --> OPTINST
```

The `FirtoolOptions()` default constructor reads values from the global command-line option variables to initialize its fields.

**Sources:** [lib/Firtool/Firtool.cpp:473-821](), [tools/firtool/firtool.cpp:81-309]()

---

# Page: Compilation Pipeline Stages

# Compilation Pipeline Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt-c/Firtool/Firtool.h](include/circt-c/Firtool/Firtool.h)
- [include/circt/Dialect/FIRRTL/Passes.h](include/circt/Dialect/FIRRTL/Passes.h)
- [include/circt/Dialect/FIRRTL/Passes.td](include/circt/Dialect/FIRRTL/Passes.td)
- [include/circt/Firtool/Firtool.h](include/circt/Firtool/Firtool.h)
- [lib/CAPI/Firtool/Firtool.cpp](lib/CAPI/Firtool/Firtool.cpp)
- [lib/Dialect/FIRRTL/Transforms/CMakeLists.txt](lib/Dialect/FIRRTL/Transforms/CMakeLists.txt)
- [lib/Firtool/CMakeLists.txt](lib/Firtool/CMakeLists.txt)
- [lib/Firtool/Firtool.cpp](lib/Firtool/Firtool.cpp)
- [tools/firtool/firtool.cpp](tools/firtool/firtool.cpp)

</details>



This document describes the multi-stage compilation pipeline orchestrated by the `firtool` command-line tool. The pipeline transforms FIRRTL input through several intermediate representations before emitting SystemVerilog output or other formats.

For information about configuring the pipeline through command-line options and the C API, see [FirtoolOptions and Configuration](#7.1). For details about specific FIRRTL transformation passes, see [Optimization and Transformation Passes](#2.4).

## Pipeline Overview

The `firtool` compilation pipeline is organized into sequential stages, each performing a specific category of transformations. The pipeline is implemented as a series of pass manager population functions that add passes to an MLIR `PassManager` instance. The main pipeline stages are:

1. **Preprocessing** - Input validation and normalization
2. **CHIRRTL to Low FIRRTL** - High-level FIRRTL lowering and optimization
3. **Low FIRRTL to HW** - Conversion to hardware dialect
4. **HW to SV** - SystemVerilog-specific lowering
5. **Export/Emission** - Final output generation

The following diagram shows the high-level pipeline flow:

```mermaid
graph TB
    INPUT["Input .fir or .mlir file"]
    PARSE["FIRParser / MLIR Parser"]
    
    PREPROCESS["Stage 1: Preprocessing<br/>populatePreprocessTransforms"]
    CHIRRTL["Stage 2: CHIRRTL to Low FIRRTL<br/>populateCHIRRTLToLowFIRRTL"]
    TOHW["Stage 3: Low FIRRTL to HW<br/>populateLowFIRRTLToHW"]
    TOSV["Stage 4: HW to SV<br/>populateHWToSV"]
    EXPORT["Stage 5: Export<br/>populateExportVerilog"]
    FINALIZE["Stage 6: Finalize<br/>populateFinalizeIR"]
    
    OUTPUT["Output .sv files"]
    
    INPUT --> PARSE
    PARSE --> PREPROCESS
    PREPROCESS --> CHIRRTL
    CHIRRTL --> TOHW
    TOHW --> TOSV
    TOSV --> EXPORT
    EXPORT --> FINALIZE
    FINALIZE --> OUTPUT
    
    PARSE -.."OutputParseOnly<br/>flag"..-> OUTPUT_EARLY["Early exit<br/>FIRRTL IR"]
    CHIRRTL -.."OutputIRFir<br/>flag"..-> OUTPUT_FIR["Low FIRRTL IR"]
    TOHW -.."OutputIRHW<br/>flag"..-> OUTPUT_HW["HW IR"]
    TOSV -.."OutputIRSV<br/>flag"..-> OUTPUT_SV_IR["SV IR"]
```

Sources: [tools/firtool/firtool.cpp:398-596](), [lib/Firtool/Firtool.cpp:27-467]()

## Stage 1: Preprocessing

The preprocessing stage validates the input circuit and performs initial normalization. This stage is always executed regardless of output format.

**Entry Point**: `firtool::populatePreprocessTransforms`

### Pass Sequence

```mermaid
graph TB
    START["CircuitOp"]
    
    CHECK_RECUR["CheckRecursiveInstantiation"]
    CHECK_LAYERS["CheckLayers"]
    LOWER_OPEN["LowerOpenAggs"]
    RESOLVE_PATHS["ResolvePaths"]
    LOWER_ANNOS["LowerFIRRTLAnnotations"]
    MAT_DEBUG["MaterializeDebugInfo<br/>(optional)"]
    LOWER_INT["LowerIntmodules"]
    LOWER_INTR["LowerIntrinsics"]
    INFER_DOM["InferDomains<br/>(optional)"]
    
    START --> CHECK_RECUR
    CHECK_RECUR --> CHECK_LAYERS
    CHECK_LAYERS --> LOWER_OPEN
    LOWER_OPEN --> RESOLVE_PATHS
    RESOLVE_PATHS --> LOWER_ANNOS
    LOWER_ANNOS --> MAT_DEBUG
    MAT_DEBUG --> LOWER_INT
    LOWER_INT --> LOWER_INTR
    LOWER_INTR --> INFER_DOM
    
    INFER_DOM --> END["Preprocessed CircuitOp"]
```

| Pass | Purpose |
|------|---------|
| `CheckRecursiveInstantiation` | Validates that module instantiation graph is acyclic |
| `CheckLayers` | Validates layer definitions and usage |
| `LowerOpenAggs` | Converts "open" aggregates to hardware-only types |
| `ResolvePaths` | Converts `UnresolvedPathOp` to `PathOp` |
| `LowerFIRRTLAnnotations` | Lowers annotations to usable forms (see [Annotation Processing](#3.1)) |
| `MaterializeDebugInfo` | Generates debug ops to track values (if `--g` flag set) |
| `LowerIntmodules` | Converts intrinsic module instances to `firrtl.int.generic` ops |
| `LowerIntrinsics` | Lowers generic intrinsic ops to implementations |
| `InferDomains` | Validates or infers clock domains (based on domain mode) |

Sources: [lib/Firtool/Firtool.cpp:27-55]()

## Stage 2: CHIRRTL to Low FIRRTL

This stage performs the bulk of FIRRTL-level transformations, converting from high-level CHIRRTL (with behavioral memories, complex types, and control flow) to a lower-level FIRRTL representation suitable for hardware generation.

**Entry Point**: `firtool::populateCHIRRTLToLowFIRRTL`

### Major Sub-stages

The CHIRRTL to Low FIRRTL stage consists of several conceptual sub-stages:

```mermaid
graph TB
    START["High-Level FIRRTL<br/>(CHIRRTL)"]
    
    SPEC["Instance Choice<br/>Specialization"]
    SIG["Signature Lowering"]
    HIER["Hierarchy Injection"]
    TYPE["Type System<br/>Resolution"]
    OPT1["Initial Optimization"]
    INLINE["Module Inlining<br/>& Flattening"]
    OPT2["Advanced Optimization"]
    META["Metadata Generation"]
    CLEANUP["Cleanup & DCE"]
    
    START --> SPEC
    SPEC --> SIG
    SIG --> HIER
    HIER --> TYPE
    TYPE --> OPT1
    OPT1 --> INLINE
    INLINE --> OPT2
    OPT2 --> META
    META --> CLEANUP
    
    CLEANUP --> END["Low FIRRTL"]
```

### Type System Resolution

```mermaid
graph LR
    subgraph "Type Resolution"
        LOWER_SIG["LowerSignatures"]
        PASSIVE["PassiveWires"]
        DROP_NAME["DropName"]
        LOWER_CHIRRTL["LowerCHIRRTL"]
        LOWER_MATCH["LowerMatches"]
        INFER_WIDTH["InferWidths"]
        INFER_RESET["InferResets"]
        DROP_CONST["DropConst"]
        LOWER_TYPES["LowerFIRRTLTypes"]
    end
    
    LOWER_SIG --> PASSIVE
    PASSIVE --> DROP_NAME
    DROP_NAME --> LOWER_CHIRRTL
    LOWER_CHIRRTL --> LOWER_MATCH
    LOWER_MATCH --> INFER_WIDTH
    INFER_WIDTH --> INFER_RESET
    INFER_RESET --> DROP_CONST
    DROP_CONST --> LOWER_TYPES
```

| Pass | Purpose |
|------|---------|
| `SpecializeOption` | Resolves instance choice operations |
| `LowerSignatures` | Lowers aggregate types in module signatures |
| `InjectDUTHierarchy` | Adds hierarchy level outside DUT (if specified) |
| `PassiveWires` | Eliminates flips from aggregate wire types |
| `DropName` | Converts interesting names to droppable (based on preserve mode) |
| `LowerCHIRRTL` | Converts behavioral memories to standard FIRRTL memories |
| `LowerMatches` | Converts match statements to when statements |
| `InferWidths` | Infers width of all types (see [Type Inference System](#2.3)) |
| `MemToRegOfVec` | Converts combinational memories to register vectors |
| `InferResets` | Infers reset synchronicity and adds implicit resets |
| `DropConst` | Removes const modifiers from types |
| `LowerFIRRTLTypes` | Splits aggregate types to ground types |

### Optimization and Transformation

```mermaid
graph TB
    DEDUP["Dedup<br/>(optional)"]
    VB_TO_BV["VBToBV<br/>(optional)"]
    FLATTEN_MEM["FlattenMemory"]
    EXPAND_WHEN["ExpandWhens"]
    SFC["SFCCompat"]
    CHECK_LOOPS["CheckCombLoops"]
    SPEC_LAYERS["SpecializeLayers"]
    INLINER["Inliner"]
    LAYER_MERGE["LayerMerge"]
    RAND_REG["RandomizeRegisterInit<br/>(optional)"]
    CSE["CSE<br/>(optional)"]
    INFER_RW["InferReadWrite<br/>(optional)"]
    LOWER_MEM["LowerMemory<br/>(optional)"]
    IMCP["IMConstProp<br/>(optional)"]
    
    DEDUP --> VB_TO_BV
    VB_TO_BV --> FLATTEN_MEM
    FLATTEN_MEM --> EXPAND_WHEN
    EXPAND_WHEN --> SFC
    SFC --> CHECK_LOOPS
    CHECK_LOOPS --> SPEC_LAYERS
    SPEC_LAYERS --> INLINER
    INLINER --> LAYER_MERGE
    LAYER_MERGE --> RAND_REG
    RAND_REG --> CSE
    CSE --> INFER_RW
    INFER_RW --> LOWER_MEM
    LOWER_MEM --> IMCP
```

| Pass | Purpose |
|------|---------|
| `Dedup` | Deduplicates structurally equivalent modules |
| `VBToBV` | Converts vectors-of-bundles to bundles-of-vectors |
| `FlattenMemory` | Flattens aggregate memory data types to UInt |
| `ExpandWhens` | Removes all when conditional blocks (see [FIRRTL to HW Lowering](#2.5)) |
| `SFCCompat` | Performs SFC compatibility fixes |
| `CheckCombLoops` | Detects and reports combinational cycles |
| `SpecializeLayers` | Specializes layers based on configuration |
| `ProbesToSignals` | Converts probe ops to signals (if enabled) |
| `Inliner` | Inlines/flattens modules based on annotations |
| `LayerMerge` | Merges layer blocks referencing same layer |
| `RandomizeRegisterInit` | Adds randomization to register initialization |
| `InferReadWrite` | Merges read/write memory ports to read-write ports |
| `LowerMemory` | Lowers memories to generated modules |
| `IMConstProp` | Inter-module constant propagation |

### Metadata and Cleanup

```mermaid
graph LR
    ADD_PORTS["AddSeqMemPorts"]
    METADATA["CreateSiFiveMetadata"]
    EXTRACT["ExtractInstances"]
    SYM_DCE["SymbolDCE"]
    INNER_DCE["InnerSymbolDCE"]
    ELIM_WIRES["EliminateWires<br/>(optional)"]
    CANON["SimpleCanonicalization<br/>(optional)"]
    REG_OPT["RegisterOptimizer<br/>(optional)"]
    IMCP2["IMConstProp<br/>(optional)"]
    IMDCE["IMDeadCodeElim<br/>(optional)"]
    MERGE["MergeConnections"]
    VECT["Vectorization<br/>(optional)"]
    
    ADD_PORTS --> METADATA
    METADATA --> EXTRACT
    EXTRACT --> SYM_DCE
    SYM_DCE --> INNER_DCE
    INNER_DCE --> ELIM_WIRES
    ELIM_WIRES --> CANON
    CANON --> REG_OPT
    REG_OPT --> IMCP2
    IMCP2 --> IMDCE
    IMDCE --> MERGE
    MERGE --> VECT
```

Sources: [lib/Firtool/Firtool.cpp:57-230]()

## Stage 3: Low FIRRTL to HW

This stage converts low-level FIRRTL to the HW dialect, which represents hardware structures (modules, instances, ports) and operations (combinational, sequential).

**Entry Point**: `firtool::populateLowFIRRTLToHW`

### Pass Sequence

```mermaid
graph TB
    START["Low FIRRTL CircuitOp"]
    
    POP_INST["PopulateInstanceChoiceSymbols"]
    LAYER_SINK["LayerSink<br/>(optional)"]
    LOWER_XMR["LowerXMR"]
    LOWER_LAYERS["LowerLayers"]
    ASSIGN_DIRS["AssignOutputDirs"]
    GRAND_CENT["GrandCentral"]
    BBOX["BlackBoxReader"]
    TRACES["ResolveTraces"]
    LOWER_DPI["LowerDPI"]
    LOWER_DOM["LowerDomains"]
    LOWER_CLASS["LowerClasses"]
    VERIFY_OBJ["VerifyObjectFields"]
    LINT["Lint"]
    TO_HW["LowerFIRRTLToHW"]
    VERIFY_INNER["VerifyInnerRefNamespace"]
    VERIFY_ASSERT["VerifyClockedAssertLike"]
    
    START --> POP_INST
    POP_INST --> LAYER_SINK
    LAYER_SINK --> LOWER_XMR
    LOWER_XMR --> LOWER_LAYERS
    LOWER_LAYERS --> ASSIGN_DIRS
    ASSIGN_DIRS --> GRAND_CENT
    GRAND_CENT --> BBOX
    BBOX --> TRACES
    TRACES --> LOWER_DPI
    LOWER_DPI --> LOWER_DOM
    LOWER_DOM --> LOWER_CLASS
    LOWER_CLASS --> VERIFY_OBJ
    VERIFY_OBJ --> LINT
    LINT --> TO_HW
    TO_HW --> VERIFY_INNER
    VERIFY_INNER --> VERIFY_ASSERT
    
    VERIFY_ASSERT --> END["HW/Comb/Seq Dialects"]
```

| Pass | Purpose |
|------|---------|
| `PopulateInstanceChoiceSymbols` | Populates instance macros for instance choice ops |
| `LayerSink` | Sinks operations into layer blocks when possible |
| `LowerXMR` | Lowers RefType ops and ports to XMRs (see [FIRRTL to HW Lowering](#2.5)) |
| `LowerLayers` | Converts layers to other constructs (binds or instances) |
| `AssignOutputDirs` | Assigns output directories for generated files |
| `GrandCentral` | Resolves Grand Central interface generation (see [Grand Central](#3.2)) |
| `BlackBoxReader` | Reads black box source files into IR (see [Black Box Management](#3.3)) |
| `ResolveTraces` | Updates and writes trace annotations to file |
| `LowerDPI` | Lowers DPI operations |
| `LowerDomains` | Lowers clock domain operations |
| `LowerClasses` | Converts FIRRTL classes to OM classes |
| `VerifyObjectFields` | Validates OM object fields |
| `Lint` | Checks static asserts and XMRs |
| `LowerFIRRTLToHW` | Main FIRRTL to HW conversion (see [FIRRTL to HW Lowering](#2.5)) |
| `VerifyInnerRefNamespace` | Validates inner symbols and references |
| `VerifyClockedAssertLike` | Validates verification operations |

Sources: [lib/Firtool/Firtool.cpp:232-322]()

## Stage 4: HW to SV

This stage lowers HW dialect operations to SystemVerilog-specific constructs, preparing for Verilog emission.

**Entry Point**: `firtool::populateHWToSV`

### Pass Sequence

```mermaid
graph TB
    START["HW/Comb/Seq Dialects"]
    
    STRIP_CONTRACTS["StripContracts"]
    LOWER_TESTS["LowerTests"]
    LOWER_SYMBOLIC["LowerSymbolicValues"]
    EXT_CLKGATE["ExternalizeClockGate"]
    SIM_TO_SV["LowerSimToSV"]
    SEQ_TO_SV["LowerSeqToSV"]
    VERIF_TO_SV["LowerVerifToSV"]
    MEM_SIM["HWMemSimImpl"]
    CSE_OPT["CSE<br/>(optional)"]
    CANON_OPT["SimpleCanonicalization<br/>(optional)"]
    HW_CLEANUP["HWCleanup<br/>(optional)"]
    VERIFY["Verification Passes"]
    
    START --> STRIP_CONTRACTS
    STRIP_CONTRACTS --> LOWER_TESTS
    LOWER_TESTS --> LOWER_SYMBOLIC
    LOWER_SYMBOLIC --> EXT_CLKGATE
    EXT_CLKGATE --> SIM_TO_SV
    SIM_TO_SV --> SEQ_TO_SV
    SEQ_TO_SV --> VERIF_TO_SV
    VERIF_TO_SV --> MEM_SIM
    MEM_SIM --> CSE_OPT
    CSE_OPT --> CANON_OPT
    CANON_OPT --> HW_CLEANUP
    HW_CLEANUP --> VERIFY
    
    VERIFY --> END["HW/Comb/SV Dialects"]
```

| Pass | Purpose |
|------|---------|
| `StripContracts` | Removes contract operations |
| `LowerTests` | Lowers test operations |
| `LowerSymbolicValues` | Lowers symbolic value operations |
| `ExternalizeClockGate` | Externalizes clock gate implementations |
| `LowerSimToSV` | Converts Sim dialect ops to SV (DPI, printf, etc.) |
| `LowerSeqToSV` | Converts Seq dialect ops to SV (registers, always blocks) |
| `LowerVerifToSV` | Converts Verif dialect ops to SV assertions |
| `HWMemSimImpl` | Implements memories using simulation constructs |
| `HWCleanup` | Merges always blocks and performs cleanup |

Sources: [lib/Firtool/Firtool.cpp:324-371]()

## Stage 5: Export and Emission

This stage prepares the IR for emission and generates the final SystemVerilog output.

**Entry Point**: `firtool::populateExportVerilog` or `firtool::populateExportSplitVerilog`

### Preparation for Emission

```mermaid
graph TB
    START["HW/Comb/SV IR"]
    
    VERIFY_ASSERT["VerifyClockedAssertLike"]
    LEGALIZE["HWLegalizeModules"]
    PRETTIFY["PrettifyVerilog<br/>(optional)"]
    STRIP_FIR["StripDebugInfo<br/>(.fir locations)"]
    STRIP_ALL["StripDebugInfo<br/>(all locations)"]
    HIER["HWExportModuleHierarchy<br/>(optional)"]
    VERIFY_INNER["VerifyInnerRefNamespace"]
    VERIFY_OBJ["VerifyObjectFields"]
    
    START --> VERIFY_ASSERT
    VERIFY_ASSERT --> LEGALIZE
    LEGALIZE --> PRETTIFY
    PRETTIFY --> STRIP_FIR
    STRIP_FIR --> STRIP_ALL
    STRIP_ALL --> HIER
    HIER --> VERIFY_INNER
    VERIFY_INNER --> VERIFY_OBJ
    
    VERIFY_OBJ --> PREPARED["Prepared IR"]
```

| Pass | Purpose |
|------|---------|
| `VerifyClockedAssertLike` | Final validation of verification ops |
| `HWLegalizeModules` | Legalizes unsupported operations within modules |
| `PrettifyVerilog` | Improves Verilog emission quality (wire spilling, etc.) |
| `StripDebugInfo` | Strips debug information (controlled by flags) |
| `HWExportModuleHierarchy` | Emits module hierarchy JSON |

### Emission

```mermaid
graph LR
    PREPARED["Prepared IR"]
    
    EXPORT_SINGLE["ExportVerilog"]
    EXPORT_SPLIT["ExportSplitVerilog"]
    
    SINGLE_FILE["Single .sv file"]
    MULTI_FILES["Multiple .sv files<br/>(one per module)"]
    
    PREPARED --> EXPORT_SINGLE
    PREPARED --> EXPORT_SPLIT
    
    EXPORT_SINGLE --> SINGLE_FILE
    EXPORT_SPLIT --> MULTI_FILES
```

The actual emission is performed by the `ExportVerilog` or `ExportSplitVerilog` passes, which traverse the IR and generate SystemVerilog text. For details on the emission implementation, see [Verilog Export and Emission](#5.2).

Sources: [lib/Firtool/Firtool.cpp:373-441](), [tools/firtool/firtool.cpp:541-568]()

## Stage 6: IR Finalization

After Verilog export, the IR is finalized to clean up temporary constructs and prepare for final output.

**Entry Point**: `firtool::populateFinalizeIR`

### Pass Sequence

```mermaid
graph LR
    EXPORTED["Post-Export IR"]
    
    FINALIZE["FinalizeIR"]
    FREEZE["FreezePaths"]
    
    EXPORTED --> FINALIZE
    FINALIZE --> FREEZE
    
    FREEZE --> FINAL["Finalized IR"]
```

| Pass | Purpose |
|------|---------|
| `FinalizeIR` | Drops verbatim ops representing sideband files |
| `FreezePaths` | Freezes OM paths |

This stage only runs when emitting final MLIR output (via `--output-final-mlir` flag) after Verilog emission.

Sources: [lib/Firtool/Firtool.cpp:443-449](), [tools/firtool/firtool.cpp:570-578]()

## Pipeline Control Flow

The main orchestration logic in `firtool` selectively executes pipeline stages based on command-line options and output format:

```mermaid
graph TB
    START["Parse Input"]
    
    PREPROC["Stage 1:<br/>populatePreprocessTransforms"]
    
    CHECK_PARSE["OutputParseOnly?"]
    
    HIGH_PLUGIN["High FIRRTL Plugin<br/>(optional)"]
    
    CHIRRTL_STAGE["Stage 2:<br/>populateCHIRRTLToLowFIRRTL"]
    
    LOW_PLUGIN["Low FIRRTL Plugin<br/>(optional)"]
    
    CHECK_FIR["OutputIRFir?"]
    
    TOHW_STAGE["Stage 3:<br/>populateLowFIRRTLToHW"]
    
    HW_PLUGIN["HW Plugin<br/>(optional)"]
    
    CHECK_HW["OutputIRHW?"]
    
    TOSV_STAGE["Stage 4:<br/>populateHWToSV"]
    
    SV_PLUGIN["SV Plugin<br/>(optional)"]
    
    CHECK_SV["OutputIRSV?"]
    
    EXPORT_STAGE["Stage 5:<br/>Export Verilog"]
    
    CHECK_MLIR["mlirOutFile set?"]
    
    FINALIZE_STAGE["Stage 6:<br/>populateFinalizeIR"]
    
    DUMP_MLIR["Dump MLIR"]
    
    OUTPUT["Output"]
    
    START --> PREPROC
    PREPROC --> CHECK_PARSE
    
    CHECK_PARSE -->|Yes| OUTPUT
    CHECK_PARSE -->|No| HIGH_PLUGIN
    
    HIGH_PLUGIN --> CHIRRTL_STAGE
    
    CHIRRTL_STAGE --> LOW_PLUGIN
    
    LOW_PLUGIN --> CHECK_FIR
    
    CHECK_FIR -->|Yes| OUTPUT
    CHECK_FIR -->|No| TOHW_STAGE
    
    TOHW_STAGE --> HW_PLUGIN
    
    HW_PLUGIN --> CHECK_HW
    
    CHECK_HW -->|Yes| OUTPUT
    CHECK_HW -->|No| TOSV_STAGE
    
    TOSV_STAGE --> SV_PLUGIN
    
    SV_PLUGIN --> CHECK_SV
    
    CHECK_SV -->|Yes| OUTPUT
    CHECK_SV -->|No| EXPORT_STAGE
    
    EXPORT_STAGE --> CHECK_MLIR
    
    CHECK_MLIR -->|Yes| FINALIZE_STAGE
    CHECK_MLIR -->|No| OUTPUT
    
    FINALIZE_STAGE --> DUMP_MLIR
    DUMP_MLIR --> OUTPUT
```

### Output Format Modes

| Format | Flag | Pipeline Stages |
|--------|------|----------------|
| Parse Only | `--parse-only` | Stage 1 only |
| FIRRTL IR | `--ir-fir` | Stages 1-2 |
| HW IR | `--ir-hw` | Stages 1-3 |
| SV IR | `--ir-sv` | Stages 1-4 |
| Verilog IR | `--ir-verilog` | Stages 1-5 (discards output) |
| Verilog | `--verilog` (default) | Stages 1-5 |
| Split Verilog | `--split-verilog` | Stages 1-5 (directory output) |
| BTOR2 | `--btor2` | Stages 1-3 + BTOR2 pipeline |

Sources: [tools/firtool/firtool.cpp:173-203](), [tools/firtool/firtool.cpp:481-528]()

## Custom Pass Plugins

The pipeline supports injection of custom passes at specific points via command-line plugin options:

| Plugin Option | Injection Point | Format |
|--------------|-----------------|--------|
| `--high-firrtl-pass-plugin` | After preprocessing, before CHIRRTL lowering | MLIR textual pass pipeline |
| `--low-firrtl-pass-plugin` | After CHIRRTL lowering, before HW lowering | MLIR textual pass pipeline |
| `--hw-pass-plugin` | After HW lowering, before SV lowering | MLIR textual pass pipeline |
| `--sv-pass-plugin` | After SV lowering, before export | MLIR textual pass pipeline |

These plugin passes are parsed using MLIR's `parsePassPipeline` function and inserted into the pass manager at the specified points.

Sources: [tools/firtool/firtool.cpp:145-171](), [tools/firtool/firtool.cpp:492-527]()

## Alternative Pipeline: BTOR2 Emission

For formal verification, `firtool` supports an alternative pipeline that emits BTOR2 format instead of Verilog:

**Entry Point**: `firtool::populateHWToBTOR2`

```mermaid
graph TB
    START["HW IR"]
    
    LOWER_LTL["LowerLTLToCore"]
    SHIFT_REG["LowerSeqShiftReg"]
    COMPREG["LowerSeqCompRegCE"]
    PREP_FORMAL["PrepareForFormal"]
    FLATTEN["FlattenModules"]
    TO_BTOR2["ConvertHWToBTOR2"]
    
    START --> LOWER_LTL
    LOWER_LTL --> SHIFT_REG
    SHIFT_REG --> COMPREG
    COMPREG --> PREP_FORMAL
    PREP_FORMAL --> FLATTEN
    FLATTEN --> TO_BTOR2
    
    TO_BTOR2 --> OUTPUT["BTOR2 file"]
```

This pipeline runs stages 1-3, then applies formal verification-specific transformations before converting to BTOR2 format.

Sources: [lib/Firtool/Firtool.cpp:452-467](), [tools/firtool/firtool.cpp:512-516]()

## Key Code Entities

### Pipeline Population Functions

| Function | File | Purpose |
|----------|------|---------|
| `firtool::populatePreprocessTransforms` | [lib/Firtool/Firtool.cpp:27-55]() | Adds preprocessing passes |
| `firtool::populateCHIRRTLToLowFIRRTL` | [lib/Firtool/Firtool.cpp:57-230]() | Adds CHIRRTL lowering passes |
| `firtool::populateLowFIRRTLToHW` | [lib/Firtool/Firtool.cpp:232-322]() | Adds FIRRTL to HW conversion passes |
| `firtool::populateHWToSV` | [lib/Firtool/Firtool.cpp:324-371]() | Adds HW to SV lowering passes |
| `firtool::populateExportVerilog` | [lib/Firtool/Firtool.cpp:413-431]() | Adds Verilog export passes |
| `firtool::populateExportSplitVerilog` | [lib/Firtool/Firtool.cpp:433-441]() | Adds split Verilog export passes |
| `firtool::populateFinalizeIR` | [lib/Firtool/Firtool.cpp:443-449]() | Adds IR finalization passes |
| `firtool::populateHWToBTOR2` | [lib/Firtool/Firtool.cpp:452-467]() | Adds BTOR2 emission passes |

### Orchestration Functions

| Function | File | Purpose |
|----------|------|---------|
| `processBuffer` | [tools/firtool/firtool.cpp:398-596]() | Main pipeline orchestration for a single buffer |
| `executeFirtool` | [tools/firtool/firtool.cpp:769-842]() | Top-level entry point |

### Configuration

| Class | File | Purpose |
|-------|------|---------|
| `FirtoolOptions` | [include/circt/Firtool/Firtool.h:32-463]() | Pipeline configuration options |

Sources: [include/circt/Firtool/Firtool.h:467-497](), [lib/Firtool/Firtool.cpp:1-468](), [tools/firtool/firtool.cpp:1-940]()

---

# Page: Alternative Frontends and Backends

# Alternative Frontends and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/PyCDE/src/pycde/__init__.py](frontends/PyCDE/src/pycde/__init__.py)
- [frontends/PyCDE/src/pycde/devicedb.py](frontends/PyCDE/src/pycde/devicedb.py)
- [frontends/PyCDE/src/pycde/instance.py](frontends/PyCDE/src/pycde/instance.py)
- [frontends/PyCDE/src/pycde/module.py](frontends/PyCDE/src/pycde/module.py)
- [frontends/PyCDE/src/pycde/support.py](frontends/PyCDE/src/pycde/support.py)
- [frontends/PyCDE/src/pycde/system.py](frontends/PyCDE/src/pycde/system.py)
- [include/circt/Dialect/Calyx/Calyx.td](include/circt/Dialect/Calyx/Calyx.td)
- [include/circt/Dialect/Calyx/CalyxControl.td](include/circt/Dialect/Calyx/CalyxControl.td)
- [include/circt/Dialect/Calyx/CalyxHelpers.h](include/circt/Dialect/Calyx/CalyxHelpers.h)
- [include/circt/Dialect/Calyx/CalyxInterfaces.td](include/circt/Dialect/Calyx/CalyxInterfaces.td)
- [include/circt/Dialect/Calyx/CalyxLoweringUtils.h](include/circt/Dialect/Calyx/CalyxLoweringUtils.h)
- [include/circt/Dialect/Calyx/CalyxOps.h](include/circt/Dialect/Calyx/CalyxOps.h)
- [include/circt/Dialect/Calyx/CalyxPrimitives.td](include/circt/Dialect/Calyx/CalyxPrimitives.td)
- [include/circt/Dialect/Calyx/CalyxStructure.td](include/circt/Dialect/Calyx/CalyxStructure.td)
- [include/circt/Dialect/Moore/MooreOps.td](include/circt/Dialect/Moore/MooreOps.td)
- [include/circt/Dialect/Sim/CMakeLists.txt](include/circt/Dialect/Sim/CMakeLists.txt)
- [include/circt/Dialect/Sim/SimOps.h](include/circt/Dialect/Sim/SimOps.h)
- [include/circt/Dialect/Sim/SimOps.td](include/circt/Dialect/Sim/SimOps.td)
- [lib/Conversion/ImportVerilog/AssertionExpr.cpp](lib/Conversion/ImportVerilog/AssertionExpr.cpp)
- [lib/Conversion/ImportVerilog/CMakeLists.txt](lib/Conversion/ImportVerilog/CMakeLists.txt)
- [lib/Conversion/ImportVerilog/Expressions.cpp](lib/Conversion/ImportVerilog/Expressions.cpp)
- [lib/Conversion/ImportVerilog/ImportVerilogInternals.h](lib/Conversion/ImportVerilog/ImportVerilogInternals.h)
- [lib/Conversion/ImportVerilog/Statements.cpp](lib/Conversion/ImportVerilog/Statements.cpp)
- [lib/Conversion/ImportVerilog/Structure.cpp](lib/Conversion/ImportVerilog/Structure.cpp)
- [lib/Conversion/MooreToCore/MooreToCore.cpp](lib/Conversion/MooreToCore/MooreToCore.cpp)
- [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp](lib/Conversion/SCFToCalyx/SCFToCalyx.cpp)
- [lib/Dialect/Calyx/CalyxOps.cpp](lib/Dialect/Calyx/CalyxOps.cpp)
- [lib/Dialect/Calyx/Export/CalyxEmitter.cpp](lib/Dialect/Calyx/Export/CalyxEmitter.cpp)
- [lib/Dialect/Calyx/Transforms/CalyxHelpers.cpp](lib/Dialect/Calyx/Transforms/CalyxHelpers.cpp)
- [lib/Dialect/Calyx/Transforms/CalyxLoweringUtils.cpp](lib/Dialect/Calyx/Transforms/CalyxLoweringUtils.cpp)
- [lib/Dialect/Calyx/Transforms/CompileControl.cpp](lib/Dialect/Calyx/Transforms/CompileControl.cpp)
- [lib/Dialect/Moore/MooreOps.cpp](lib/Dialect/Moore/MooreOps.cpp)
- [lib/Dialect/Sim/CMakeLists.txt](lib/Dialect/Sim/CMakeLists.txt)
- [lib/Dialect/Sim/SimOps.cpp](lib/Dialect/Sim/SimOps.cpp)
- [lib/Dialect/Sim/Transforms/ProceduralizeSim.cpp](lib/Dialect/Sim/Transforms/ProceduralizeSim.cpp)
- [test/Conversion/ImportVerilog/basic.sv](test/Conversion/ImportVerilog/basic.sv)
- [test/Conversion/ImportVerilog/builtins.sv](test/Conversion/ImportVerilog/builtins.sv)
- [test/Conversion/ImportVerilog/errors.sv](test/Conversion/ImportVerilog/errors.sv)
- [test/Conversion/ImportVerilog/procedures.sv](test/Conversion/ImportVerilog/procedures.sv)
- [test/Conversion/MooreToCore/basic.mlir](test/Conversion/MooreToCore/basic.mlir)
- [test/Conversion/MooreToCore/dpi-open-array.mlir](test/Conversion/MooreToCore/dpi-open-array.mlir)
- [test/Conversion/MooreToCore/errors.mlir](test/Conversion/MooreToCore/errors.mlir)
- [test/Conversion/SCFToCalyx/convert_controlflow.mlir](test/Conversion/SCFToCalyx/convert_controlflow.mlir)
- [test/Conversion/SCFToCalyx/convert_memory.mlir](test/Conversion/SCFToCalyx/convert_memory.mlir)
- [test/Conversion/SCFToCalyx/convert_simple.mlir](test/Conversion/SCFToCalyx/convert_simple.mlir)
- [test/Conversion/SCFToCalyx/errors.mlir](test/Conversion/SCFToCalyx/errors.mlir)
- [test/Dialect/Calyx/canonicalization.mlir](test/Dialect/Calyx/canonicalization.mlir)
- [test/Dialect/Calyx/compile-control.mlir](test/Dialect/Calyx/compile-control.mlir)
- [test/Dialect/Calyx/emit.mlir](test/Dialect/Calyx/emit.mlir)
- [test/Dialect/Calyx/errors.mlir](test/Dialect/Calyx/errors.mlir)
- [test/Dialect/Calyx/go-insertion.mlir](test/Dialect/Calyx/go-insertion.mlir)
- [test/Dialect/Calyx/remove-groups.mlir](test/Dialect/Calyx/remove-groups.mlir)
- [test/Dialect/Calyx/round-trip.mlir](test/Dialect/Calyx/round-trip.mlir)
- [test/Dialect/Moore/basic.mlir](test/Dialect/Moore/basic.mlir)
- [test/Dialect/Moore/canonicalizers.mlir](test/Dialect/Moore/canonicalizers.mlir)
- [test/Dialect/Sim/canonicalization.mlir](test/Dialect/Sim/canonicalization.mlir)
- [test/Dialect/Sim/format-strings.mlir](test/Dialect/Sim/format-strings.mlir)
- [test/Dialect/Sim/print-canon.mlir](test/Dialect/Sim/print-canon.mlir)
- [test/Dialect/Sim/proceduralize-sim.mlir](test/Dialect/Sim/proceduralize-sim.mlir)
- [test/Dialect/Sim/round-trip.mlir](test/Dialect/Sim/round-trip.mlir)
- [test/Dialect/Sim/sim-errors.mlir](test/Dialect/Sim/sim-errors.mlir)

</details>



This document covers CIRCT's conversion paths that exist outside the primary FIRRTL→Verilog compilation flow. These alternative systems provide:

1. **SystemVerilog Import**: A frontend for parsing SystemVerilog source files and converting them to MLIR through the Moore dialect
2. **PyCDE Python Frontend**: A Python-embedded DSL for hardware design and system generation
3. **Calyx Accelerator Backend**: A compilation path for generating hardware accelerators from structured control flow

For information about the main FIRRTL compilation pipeline, see page 7 (firtool Compiler Driver). For details about the core hardware dialects (HW, Comb, SV), see page 4 (Core Hardware Dialects).

---

## System Architecture Overview

**Diagram: Alternative Frontend and Backend Architecture**

```mermaid
graph TB
    subgraph "SystemVerilog_Import"[SystemVerilog Import Frontend]
        SV_Files[".sv Files"]
        SlangParser["slang::ast::Compilation<br/>(External Parser)"]
        Context["ImportVerilog::Context"]
        RootVisitor["RootVisitor<br/>Structure.cpp"]
        ExprVisitor["ExprVisitor<br/>Expressions.cpp"]
        StmtVisitor["StmtVisitor<br/>Statements.cpp"]
        MooreDialect["Moore Dialect<br/>SVModuleOp, ProcedureOp"]
    end
    
    subgraph "PyCDE_Frontend"[PyCDE Python Frontend]
        PythonDSL["Python Code<br/>@module decorators"]
        System["pycde.System"]
        ModuleBuilder["ModuleLikeBuilderBase"]
        HWOps["HW Dialect Ops<br/>hw.module, hw.instance"]
    end
    
    subgraph "Core_Dialects"[Core Hardware Dialects]
        HW["HW Dialect"]
        Comb["Comb Dialect"]
        LLHD["LLHD Dialect"]
        Sim["Sim Dialect"]
    end
    
    subgraph "Calyx_Backend"[Calyx Accelerator Backend]
        SCF["SCF Dialect<br/>scf.for, scf.while"]
        BuildOpGroups["BuildOpGroups<br/>SCFToCalyx.cpp:323"]
        ComponentLoweringState["ComponentLoweringState"]
        CalyxDialect["Calyx Dialect<br/>ComponentOp, GroupOp"]
        CalyxEmitter["CalyxEmitter<br/>Export/CalyxEmitter.cpp"]
        FutilFiles[".futil Files"]
    end
    
    subgraph "Outputs"[Output Formats]
        Verilog["SystemVerilog<br/>.sv Files"]
    end
    
    SV_Files --> SlangParser
    SlangParser --> Context
    Context --> RootVisitor
    Context --> ExprVisitor
    Context --> StmtVisitor
    RootVisitor --> MooreDialect
    ExprVisitor --> MooreDialect
    StmtVisitor --> MooreDialect
    
    PythonDSL --> System
    System --> ModuleBuilder
    ModuleBuilder --> HWOps
    
    MooreDialect -->|"MooreToCore Pass"| HW
    MooreDialect -->|"MooreToCore Pass"| LLHD
    MooreDialect -->|"MooreToCore Pass"| Comb
    MooreDialect -->|"MooreToCore Pass"| Sim
    
    HWOps --> HW
    
    SCF --> BuildOpGroups
    BuildOpGroups --> ComponentLoweringState
    ComponentLoweringState --> CalyxDialect
    CalyxDialect --> CalyxEmitter
    CalyxEmitter --> FutilFiles
    
    HW --> Verilog
    LLHD --> Verilog
```

**Sources**: [lib/Conversion/ImportVerilog/Expressions.cpp:1-20](), [lib/Conversion/MooreToCore/MooreToCore.cpp:1-50](), [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:1-50](), [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:1-30]()

---

## SystemVerilog Import Pipeline

The SystemVerilog import frontend provides a path to bring existing SystemVerilog code into CIRCT's MLIR-based infrastructure. This is particularly useful for:
- Analyzing and transforming existing SystemVerilog designs
- Integrating legacy SystemVerilog IP with MLIR-based tools
- Creating simulation models from SystemVerilog descriptions

### Import Architecture

**Diagram: ImportVerilog Conversion Flow**

```mermaid
graph LR
    subgraph "Slang_Integration"[Slang Integration]
        SlangCompilation["slang::ast::Compilation"]
        SlangSymbols["Type-checked AST Nodes<br/>ModuleSymbol, SubroutineSymbol"]
    end
    
    subgraph "Context_Management"[Context Management]
        Context["ImportVerilog::Context<br/>ImportVerilogInternals.h:86"]
        ValueTable["valueSymbols<br/>DenseMap"]
        ModuleMap["moduleOps<br/>DenseMap"]
    end
    
    subgraph "Visitor_Classes"[Visitor Classes]
        BaseVisitor["BaseVisitor<br/>Structure.cpp:37"]
        RootVisitor["RootVisitor<br/>Structure.cpp:138"]
        PackageVisitor["PackageVisitor<br/>Structure.cpp:172"]
        ModuleVisitor["ModuleVisitor<br/>Structure.cpp:190"]
        ExprVisitor["ExprVisitor<br/>Expressions.cpp:160"]
        StmtVisitor["StmtVisitor<br/>Statements.cpp:25"]
    end
    
    subgraph "Moore_Operations"[Moore Operations]
        SVModuleOp["moore.module<br/>MooreOps.td:56"]
        ProcedureOp["moore.procedure<br/>MooreOps.td:147"]
        VariableOp["moore.variable<br/>MooreOps.td:219"]
        NetOp["moore.net<br/>MooreOps.td:262"]
        ReadOp["moore.read<br/>MooreOps.td:310"]
    end
    
    SlangCompilation --> SlangSymbols
    SlangSymbols --> Context
    Context --> ValueTable
    Context --> ModuleMap
    Context --> RootVisitor
    
    RootVisitor --> PackageVisitor
    RootVisitor --> ModuleVisitor
    ModuleVisitor --> ExprVisitor
    ModuleVisitor --> StmtVisitor
    
    ModuleVisitor --> SVModuleOp
    StmtVisitor --> ProcedureOp
    ModuleVisitor --> VariableOp
    ModuleVisitor --> NetOp
    ExprVisitor --> ReadOp
```

**Key Components**:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `ImportVerilog::Context` | [lib/Conversion/ImportVerilog/ImportVerilogInternals.h:86-200]() | Manages conversion state, symbol tables, builders |
| `RootVisitor` | [lib/Conversion/ImportVerilog/Structure.cpp:138-166]() | Handles top-level constructs (packages, functions, global variables) |
| `ExprVisitor` | [lib/Conversion/ImportVerilog/Expressions.cpp:160-180]() | Converts expressions (lvalues and rvalues) with visitor pattern |
| `StmtVisitor` | [lib/Conversion/ImportVerilog/Statements.cpp:25-45]() | Converts procedural statements (assignments, control flow) |
| `ModuleLowering` | [lib/Conversion/ImportVerilog/ImportVerilogInternals.h:61-67]() | Tracks module conversion state and ports |
| `slang::ast::Compilation` | External dependency | Third-party SystemVerilog parser and type checker |

**Sources**: [lib/Conversion/ImportVerilog/Structure.cpp:1-50](), [lib/Conversion/ImportVerilog/Expressions.cpp:1-50](), [lib/Conversion/ImportVerilog/ImportVerilogInternals.h:88-150]()

### Moore Dialect Overview

The Moore dialect serves as an intermediate representation that closely mirrors SystemVerilog semantics before lowering to core dialects. Key characteristics:

- **Module Structure**: `moore.module` operations with input/output ports
- **Procedural Blocks**: `moore.procedure` with kinds: `initial`, `final`, `always`, `always_comb`, `always_latch`, `always_ff`
- **Variables and Nets**: `moore.variable` and `moore.net` (wire, tri, wand, etc.)
- **Type System**: Four-valued logic types (`!moore.l1`, `!moore.l32`), two-valued types (`!moore.i1`, `!moore.i32`)
- **Classes**: `moore.class.classdecl` with properties, methods, and inheritance

**Example Moore IR**:
```mlir
moore.module @Counter(in %clk : !moore.i1, out cnt : !moore.i32) {
  %reg = moore.variable : <i32>
  moore.procedure always_ff {
    %val = moore.read %reg : <i32>
    %inc = moore.add %val, %c1 : i32
    moore.blocking_assign %reg, %inc : i32
    moore.return
  }
  %out_val = moore.read %reg : <i32>
  moore.output %out_val : !moore.i32
}
```

**Sources**: [lib/Dialect/Moore/MooreOps.cpp:29-92](), [include/circt/Dialect/Moore/MooreOps.td:56-201](), [test/Conversion/ImportVerilog/basic.sv:41-74](), [test/Dialect/Moore/basic.mlir:1-50]()

---

## Moore to Core Dialects Lowering

The `MooreToCore` pass converts Moore operations to the core CIRCT dialects (HW, Comb, LLHD). This lowering bridges the gap between SystemVerilog semantics and CIRCT's hardware representation.

### Conversion Patterns

**Diagram: MooreToCore Conversion Patterns**

```mermaid
graph TB
    subgraph "Moore_Structural"[Moore Structural Ops]
        M_Module["moore.module<br/>SVModuleOp"]
        M_Instance["moore.instance<br/>InstanceOp"]
        M_Output["moore.output<br/>OutputOp"]
    end
    
    subgraph "Moore_Declarations"[Moore Declaration Ops]
        M_Variable["moore.variable<br/>VariableOp"]
        M_Net["moore.net<br/>NetOp"]
        M_Read["moore.read<br/>ReadOp"]
        M_AssignedVar["moore.assigned_variable<br/>AssignedVariableOp"]
    end
    
    subgraph "Moore_Procedural"[Moore Procedural Ops]
        M_Procedure["moore.procedure<br/>ProcedureOp"]
        M_Initial["ProcedureKind::Initial"]
        M_Always["ProcedureKind::AlwaysComb"]
        M_WaitEvent["moore.wait_event<br/>WaitEventOp"]
    end
    
    subgraph "Moore_Expressions"[Moore Expression Ops]
        M_Concat["moore.concat<br/>ConcatOp"]
        M_Extract["moore.extract<br/>ExtractOp"]
        M_Add["moore.add<br/>AddOp"]
    end
    
    subgraph "Conversion_Patterns"[Conversion Patterns]
        SVModuleConv["SVModuleOpConversion<br/>MooreToCore.cpp:328"]
        ProcedureConv["ProcedureOpConversion<br/>MooreToCore.cpp:438"]
        InstanceConv["InstanceOpConversion<br/>MooreToCore.cpp:371"]
    end
    
    subgraph "HW_Dialect"[HW Dialect]
        HW_Module["hw.module<br/>HWModuleOp"]
        HW_Instance["hw.instance<br/>InstanceOp"]
        HW_Output["hw.output<br/>OutputOp"]
        HW_Wire["hw.wire"]
    end
    
    subgraph "LLHD_Dialect"[LLHD Dialect]
        LLHD_Sig["llhd.sig"]
        LLHD_Prb["llhd.prb"]
        LLHD_Process["llhd.process<br/>ProcessOp"]
        LLHD_Wait["llhd.wait<br/>WaitOp"]
        LLHD_Halt["llhd.halt<br/>HaltOp"]
    end
    
    subgraph "Comb_Dialect"[Comb Dialect]
        Comb_Concat["comb.concat<br/>ConcatOp"]
        Comb_Extract["comb.extract<br/>ExtractOp"]
        Comb_Add["comb.add<br/>AddOp"]
    end
    
    M_Module --> SVModuleConv
    M_Instance --> InstanceConv
    M_Procedure --> ProcedureConv
    
    SVModuleConv --> HW_Module
    InstanceConv --> HW_Instance
    M_Output --> HW_Output
    
    M_Variable --> LLHD_Sig
    M_Net --> LLHD_Sig
    M_Read --> LLHD_Prb
    M_AssignedVar --> HW_Wire
    
    ProcedureConv --> LLHD_Process
    M_Initial --> LLHD_Halt
    M_Always --> LLHD_Wait
    M_WaitEvent --> LLHD_Wait
    
    M_Concat --> Comb_Concat
    M_Extract --> Comb_Extract
    M_Add --> Comb_Add
```

**Major Conversion Operations**:

| Moore Operation | Target Operations | Conversion Pattern | Implementation |
|----------------|-------------------|-------------------|----------------|
| `moore.module` | `hw.module` | `SVModuleOpConversion` | [lib/Conversion/MooreToCore/MooreToCore.cpp:328-358]() |
| `moore.output` | `hw.output` | `OutputOpConversion` | [lib/Conversion/MooreToCore/MooreToCore.cpp:360-369]() |
| `moore.instance` | `hw.instance` | `InstanceOpConversion` | [lib/Conversion/MooreToCore/MooreToCore.cpp:371-393]() |
| `moore.procedure` | `llhd.process`, `llhd.final` | `ProcedureOpConversion` | [lib/Conversion/MooreToCore/MooreToCore.cpp:438-516]() |
| `moore.wait_event` | `llhd.wait` with event detection | `WaitEventOpConversion` | [lib/Conversion/MooreToCore/MooreToCore.cpp:519-700]() |
| `moore.concat` | `comb.concat` | `ConcatOpConv` | [lib/Conversion/MooreToCore/MooreToCore.cpp:1066-1089]() |
| `moore.assigned_variable` | `hw.wire` | `AssignedVarOpConv` | [lib/Conversion/MooreToCore/MooreToCore.cpp:1036-1044]() |

**Sources**: [lib/Conversion/MooreToCore/MooreToCore.cpp:328-700](), [test/Conversion/MooreToCore/basic.mlir:1-100]()

### Class Handling

The Moore dialect supports SystemVerilog classes with properties, methods, and inheritance. During lowering to core dialects:

1. **Class Declarations** (`moore.class.classdecl`) → LLVM struct types
2. **Class Instantiation** (`moore.class.new`) → `llvm.call @malloc` for heap allocation
3. **Property Access** (`moore.class.property_ref`) → `llvm.getelementptr` for field addressing
4. **Inheritance** → Prefix layout with base class struct

The `ClassTypeCache` tracks resolved struct layouts and field paths. Each class is lowered to an `LLVM::LLVMStructType` with base-first layout for inheritance:

```cpp
// ClassTypeCache structure from MooreToCore.cpp:54-97
struct ClassTypeCache {
  struct ClassStructInfo {
    LLVM::LLVMStructType classBody;
    DenseMap<StringRef, SmallVector<unsigned, 2>> propertyPath;
  };
  // Maps SymbolRefAttr → ClassStructInfo
  DenseMap<Attribute, ClassStructInfo> classToStructMap;
};
```

**Inheritance Lowering Example**:
```mlir
// SystemVerilog class
class Base;
  int x;
endclass

class Derived extends Base;
  int y;
endclass

// Lowered to LLVM struct with base-first layout:
// Derived = { Base, y } where Base = { x }
// Property path for y in Derived: [1]
// Property path for x in Derived: [0, 0]
```

**Sources**: [lib/Conversion/MooreToCore/MooreToCore.cpp:52-203](), [lib/Conversion/MooreToCore/MooreToCore.cpp:711-840]()

---

## PyCDE Python Frontend

PyCDE provides a Python-embedded domain-specific language for hardware design. Unlike other frontends that parse source files, PyCDE uses Python decorators and classes to directly generate MLIR hardware descriptions.

### PyCDE Architecture

**Diagram: PyCDE System Components**

```mermaid
graph TB
    subgraph "Python_DSL"[Python DSL Layer]
        UserCode["User Python Code<br/>@module decorator"]
        ModuleClass["Module subclass<br/>pycde.module.Module"]
        SystemClass["System class<br/>pycde.system.System"]
    end
    
    subgraph "Builder_Layer"[Builder Layer]
        ModuleBuilder["ModuleLikeBuilderBase<br/>module.py:299"]
        PortProxy["PortProxyBase<br/>module.py:122"]
        Generator["Generator decorator<br/>module.py:105"]
        BlockContext["_BlockContext<br/>module.py:71"]
    end
    
    subgraph "CIRCT_Generation"[CIRCT IR Generation]
        OpBuilder["mlir.OpBuilder"]
        HWModule["hw.module"]
        HWInstance["hw.instance"]
        HWOutput["hw.output"]
    end
    
    subgraph "System_Management"[System Management]
        OpCache["_OpCache<br/>system.py:67"]
        InstanceRoots["_instance_roots<br/>system.py:71"]
        PassManager["passmanager.PassManager"]
    end
    
    UserCode --> ModuleClass
    ModuleClass --> SystemClass
    SystemClass --> ModuleBuilder
    ModuleBuilder --> PortProxy
    ModuleBuilder --> Generator
    Generator --> BlockContext
    
    ModuleBuilder --> OpBuilder
    OpBuilder --> HWModule
    OpBuilder --> HWInstance
    OpBuilder --> HWOutput
    
    SystemClass --> OpCache
    SystemClass --> InstanceRoots
    SystemClass --> PassManager
```

**Key Classes and Functions**:

| Component | Location | Purpose |
|-----------|----------|---------|
| `System` | [frontends/PyCDE/src/pycde/system.py:32-98]() | Top-level design manager, runs passes |
| `Module` | [frontends/PyCDE/src/pycde/module.py:299-400]() | Base class for hardware modules |
| `ModuleLikeBuilderBase` | [frontends/PyCDE/src/pycde/module.py:299-350]() | Generates MLIR from Python methods |
| `PortProxyBase` | [frontends/PyCDE/src/pycde/module.py:122-200]() | Provides port access in generators |
| `Generator` | [frontends/PyCDE/src/pycde/module.py:105-119]() | Decorator for generation functions |
| `_BlockContext` | [frontends/PyCDE/src/pycde/module.py:71-102]() | Tracks symbols within generation scope |

**Example PyCDE Usage**:
```python
from pycde import System, Module, Input, Output, generator
from pycde.types import types

class Counter(Module):
  clk = Input(types.i1)
  cnt = Output(types.i32)
  
  @generator
  def construct(ports):
    # Generate hardware using Python
    reg = types.i32.reg()
    inc = reg + types.i32(1)
    reg.assign(ports.clk, inc)
    ports.cnt = reg

# Create system and generate
system = System([Counter], name="counter_system")
system.generate()
system.emit_outputs()
```

**PyCDE Compilation Flow**:
1. User defines `Module` subclasses with `@generator` methods
2. `System` instantiates top modules, triggering `construct()` calls
3. `ModuleLikeBuilderBase` converts Python operations to MLIR ops
4. `System.generate()` materializes the full hierarchy
5. `System.run_passes()` applies CIRCT lowering passes
6. `System.emit_outputs()` generates SystemVerilog

**Sources**: [frontends/PyCDE/src/pycde/system.py:32-203](), [frontends/PyCDE/src/pycde/module.py:71-350](), [frontends/PyCDE/src/pycde/instance.py:1-50]()

---

## Calyx Accelerator Backend

The Calyx backend provides a compilation path from high-level structured control flow to hardware accelerators with explicit control/datapath separation. This is particularly useful for:
- Generating hardware from high-level languages (C/C++ via MLIR)
- Creating dataflow accelerators with predictable timing
- Enabling aggressive hardware optimizations through explicit control

### SCF to Calyx Conversion

**Diagram: SCFToCalyx Conversion Pass**

```mermaid
graph TB
    subgraph "Input_SCF"[Input: SCF Dialect Operations]
        SCF_For["scf.for<br/>ForOp"]
        SCF_While["scf.while<br/>WhileOp"]
        SCF_If["scf.if<br/>IfOp"]
        SCF_Par["scf.parallel<br/>ParallelOp"]
        SCF_Yield["scf.yield<br/>YieldOp"]
        Arith_Add["arith.addi<br/>AddIOp"]
    end
    
    subgraph "Pattern_Classes"[Conversion Pattern Classes]
        BuildOpGroups["BuildOpGroups<br/>SCFToCalyx.cpp:323"]
        BuildWhileGroups["BuildWhileGroups<br/>SCFToCalyx.cpp:2246"]
        BuildForGroups["BuildForGroups<br/>SCFToCalyx.cpp:2446"]
        BuildIfGroups["BuildIfGroups<br/>SCFToCalyx.cpp:2095"]
        BuildControl["BuildControl<br/>SCFToCalyx.cpp:2600"]
    end
    
    subgraph "State_Management"[State Management]
        ComponentLoweringState["ComponentLoweringState<br/>SCFToCalyx.cpp:306"]
        WhileScheduleable["WhileScheduleable<br/>SCFToCalyx.cpp:114"]
        ForScheduleable["ForScheduleable<br/>SCFToCalyx.cpp:119"]
        IfScheduleable["IfScheduleable<br/>SCFToCalyx.cpp:110"]
    end
    
    subgraph "Calyx_Component"[Calyx Component Structure]
        ComponentOp["calyx.component<br/>ComponentOp"]
        CellsBlock["Cells Block<br/>Primitives"]
        WiresBlock["calyx.wires<br/>WiresOp"]
        ControlBlock["calyx.control<br/>ControlOp"]
    end
    
    subgraph "Calyx_Wires"[Calyx Wires Operations]
        GroupOp["calyx.group<br/>GroupOp"]
        AssignOp["calyx.assign<br/>AssignOp"]
        GroupDone["calyx.group_done<br/>GroupDoneOp"]
    end
    
    subgraph "Calyx_Control"[Calyx Control Operations]
        SeqOp["calyx.seq<br/>SeqOp"]
        ParOp["calyx.par<br/>ParOp"]
        IfOp["calyx.if<br/>IfOp"]
        WhileOp["calyx.while<br/>WhileOp"]
        RepeatOp["calyx.repeat<br/>RepeatOp"]
        EnableOp["calyx.enable<br/>EnableOp"]
    end
    
    SCF_For --> BuildOpGroups
    SCF_While --> BuildOpGroups
    SCF_If --> BuildOpGroups
    Arith_Add --> BuildOpGroups
    
    BuildOpGroups --> BuildWhileGroups
    BuildOpGroups --> BuildForGroups
    BuildOpGroups --> BuildIfGroups
    
    BuildWhileGroups --> ComponentLoweringState
    BuildForGroups --> ComponentLoweringState
    BuildIfGroups --> ComponentLoweringState
    
    ComponentLoweringState --> WhileScheduleable
    ComponentLoweringState --> ForScheduleable
    ComponentLoweringState --> IfScheduleable
    
    WhileScheduleable --> BuildControl
    ForScheduleable --> BuildControl
    IfScheduleable --> BuildControl
    
    BuildControl --> ComponentOp
    ComponentOp --> CellsBlock
    ComponentOp --> WiresBlock
    ComponentOp --> ControlBlock
    
    WiresBlock --> GroupOp
    GroupOp --> AssignOp
    GroupOp --> GroupDone
    
    ControlBlock --> SeqOp
    ControlBlock --> ParOp
    ControlBlock --> IfOp
    ControlBlock --> WhileOp
    ControlBlock --> RepeatOp
    SeqOp --> EnableOp
```

**Conversion Architecture**:

| SCF Operation | Calyx Datapath | Calyx Control | Pattern Class | Implementation |
|---------------|----------------|---------------|---------------|----------------|
| `scf.for` | Loop counter register, increment group | `calyx.repeat` or `calyx.while` | `BuildForGroups` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:2446-2600]() |
| `scf.while` | Condition evaluation group | `calyx.while` with condition group | `BuildWhileGroups` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:2246-2445]() |
| `scf.if` | Condition register | `calyx.if` with true/false branches | `BuildIfGroups` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:2095-2245]() |
| `scf.parallel` | Unrolled into parallel groups | `calyx.par` of enables | `BuildParGroups` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:1900-2000]() |
| `arith.addi` | `std_add` primitive, assignment group | `calyx.enable` of assignment group | `buildOp<AddIOp>` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:1310-1340]() |
| `memref.load` | Memory read group with address | `calyx.enable` of read group | `buildOp<LoadOp>` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:1756-1850]() |

**State Management Classes**:

| Class | Location | Purpose |
|-------|----------|---------|
| `ComponentLoweringState` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:306-315]() | Tracks registers, groups, and control scheduling |
| `ScfWhileOp` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:64-84]() | Wrapper for `scf.while` with loop interface |
| `ScfForOp` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:86-104]() | Wrapper for `scf.for` with loop interface |
| `WhileScheduleable` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:114-117]() | Scheduleable item for while loops |
| `ForScheduleable` | [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:119-124]() | Scheduleable item for for loops with bound |

**Sources**: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:64-315](), [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:2095-2600]()

### Calyx Dialect Structure

A Calyx component has three main regions:

1. **Cells Region**: Declares hardware primitives and subcomponents
2. **Wires Region**: Defines groups (datapath operations with completion signals)
3. **Control Region**: Specifies control flow using sequential, parallel, conditional, and loop constructs

**Example Calyx Component**:
```mlir
calyx.component @main(%in: i32, %go: i1, %clk: i1, %reset: i1) 
                     -> (%out: i32, %done: i1) {
  // Cells: declare hardware primitives
  %add.left, %add.right, %add.out = calyx.std_add @adder : i32, i32, i32
  %reg.in, %reg.write_en, %reg.clk, %reg.reset, %reg.out, %reg.done = 
    calyx.register @reg : i32, i1, i1, i1, i32, i1
  
  // Wires: define datapath groups
  calyx.wires {
    calyx.group @compute_sum {
      calyx.assign %add.left = %in : i32
      calyx.assign %add.right = %reg.out : i32
      calyx.assign %reg.in = %add.out : i32
      calyx.assign %reg.write_en = %true : i1
      calyx.group_done %reg.done : i1
    }
  }
  
  // Control: specify execution order
  calyx.control {
    calyx.seq {
      calyx.enable @compute_sum
    }
  }
}
```

**Calyx Operation Types**:

| Operation Category | Operations | Description |
|-------------------|-----------|-------------|
| Component Structure | `calyx.component`, `calyx.wires`, `calyx.control` | Top-level structure |
| Primitives | `calyx.register`, `calyx.std_add`, `calyx.std_mult_pipe` | Hardware primitives ([include/circt/Dialect/Calyx/CalyxPrimitives.td:1-100]()) |
| Groups | `calyx.group`, `calyx.comb_group`, `calyx.static_group` | Datapath grouping |
| Assignments | `calyx.assign`, `calyx.group_done` | Wire connections |
| Control | `calyx.seq`, `calyx.par`, `calyx.if`, `calyx.while`, `calyx.repeat` | Control flow |
| Memory | `calyx.memory`, `calyx.seq_memory` | Memory primitives |

**Sources**: [lib/Dialect/Calyx/CalyxOps.cpp:1-240](), [include/circt/Dialect/Calyx/CalyxStructure.td:1-200](), [include/circt/Dialect/Calyx/CalyxPrimitives.td:1-100](), [test/Conversion/SCFToCalyx/convert_simple.mlir:1-50]()

---

## Calyx Native Format Export

The Calyx dialect can be exported to `.futil` format, which is the native input format for the Calyx compiler. This allows CIRCT-generated designs to use the Calyx compiler's backend capabilities.

### CalyxEmitter Architecture

```mermaid
graph TB
    subgraph "CIRCT Calyx IR"
        Component["calyx.component"]
        Wires["calyx.wires"]
        Control["calyx.control"]
        Cells["Cell Declarations"]
    end
    
    subgraph "CalyxEmitter Pass"
        Emitter["CalyxEmitter Class"]
        ImportTracker["ImportTracker<br/>Track Library Dependencies"]
        PortInfo["Port Information<br/>Directions, Attributes"]
    end
    
    subgraph "Futil Format"
        Imports["import statements"]
        CompDecl["component declarations"]
        CellDecl["cells declarations"]
        WiresBlock["wires block"]
        ControlBlock["control block"]
    end
    
    Component --> Emitter
    Wires --> Emitter
    Control --> Emitter
    Cells --> ImportTracker
    
    Emitter --> CompDecl
    ImportTracker --> Imports
    Wires --> WiresBlock
    Control --> ControlBlock
    Cells --> CellDecl
```

**Emitter Components**:

| Component | Responsibility | Implementation |
|-----------|----------------|----------------|
| `ImportTracker` | Determine required library imports | [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:94-127]() |
| `CalyxEmitter` | Main emitter class driving emission | [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:127-200]() |
| `emitComponent` | Emit component signature and body | [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:259-380]() |
| `emitWires` | Emit group assignments and connections | [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:410-570]() |
| `emitControl` | Emit control flow structure | [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:580-850]() |
| `emitGroup` | Emit individual group bodies | [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:460-510]() |

**Library Import Mapping**:

| Calyx Primitive | Library | Example |
|-----------------|---------|---------|
| `calyx.register`, `calyx.std_add` | `primitives/compile.futil` | Register, adder |
| `calyx.std_gt`, `calyx.std_eq`, `calyx.std_mux` | `primitives/core.futil` | Comparators, mux |
| `calyx.memory` | `primitives/memories/comb.futil` | Combinational memory |
| `calyx.seq_memory` | `primitives/memories/seq.futil` | Sequential memory |
| `calyx.mult_pipe` | `primitives/binary_operators.futil` | Pipelined multiplier |

**Example Futil Output**:
```
import "primitives/core.futil";
import "primitives/compile.futil";

component main(in: 32, @go go: 1, @clk clk: 1, @reset reset: 1) -> (out: 32, @done done: 1) {
  cells {
    adder = std_add(32);
    reg = std_reg(32);
  }
  wires {
    group compute_sum {
      adder.left = in;
      adder.right = reg.out;
      reg.in = adder.out;
      reg.write_en = 1'b1;
      compute_sum[done] = reg.done;
    }
  }
  control {
    seq { compute_sum; }
  }
}
```

**Sources**: [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:94-350](), [test/Dialect/Calyx/emit.mlir:1-100]()

---

## Comparison and Use Cases

| Feature | SystemVerilog Import | Calyx Backend |
|---------|---------------------|---------------|
| **Primary Use** | Import existing SV designs | Generate accelerators from HLL |
| **Input Format** | `.sv` SystemVerilog files | SCF (structured control flow) MLIR |
| **Intermediate IR** | Moore dialect | Calyx dialect |
| **Output Format** | HW/LLHD → Verilog | `.futil` → Calyx compiler |
| **Type System** | 4-valued logic, classes, packages | 2-valued logic, explicit timing |
| **Control Model** | Implicit (procedural blocks) | Explicit (control/datapath separation) |
| **Target Applications** | Legacy IP integration, simulation | HLS, dataflow accelerators |

**When to Use SystemVerilog Import**:
- Analyzing or transforming existing SystemVerilog codebases
- Creating LLHD-based simulation models from SystemVerilog
- Integrating SystemVerilog IP with MLIR-based optimization passes

**When to Use Calyx Backend**:
- Compiling high-level programs (C/C++) to hardware via MLIR
- Generating accelerators with predictable, cycle-accurate timing
- Leveraging Calyx's resource sharing and scheduling optimizations
- Targeting FPGAs through the Calyx compiler ecosystem

**Sources**: [lib/Conversion/ImportVerilog/ImportVerilogInternals.h:88-150](), [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:306-320](), [lib/Dialect/Calyx/Export/CalyxEmitter.cpp:1-30]()

---

# Page: PyCDE - Python Hardware Description Frontend

# PyCDE - Python Hardware Description Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/PyCDE/src/pycde/__init__.py](frontends/PyCDE/src/pycde/__init__.py)
- [frontends/PyCDE/src/pycde/devicedb.py](frontends/PyCDE/src/pycde/devicedb.py)
- [frontends/PyCDE/src/pycde/instance.py](frontends/PyCDE/src/pycde/instance.py)
- [frontends/PyCDE/src/pycde/module.py](frontends/PyCDE/src/pycde/module.py)
- [frontends/PyCDE/src/pycde/support.py](frontends/PyCDE/src/pycde/support.py)
- [frontends/PyCDE/src/pycde/system.py](frontends/PyCDE/src/pycde/system.py)

</details>



## Purpose and Scope

PyCDE (Python Circuit Design Environment) is a Python-based hardware description language that serves as a frontend to the CIRCT compiler infrastructure. It allows hardware designers to describe digital circuits using Python classes and methods, which are then compiled into CIRCT's HW dialect IR and eventually to SystemVerilog. PyCDE provides a modern, object-oriented API for hardware design with support for generators, parameterization, and hierarchical instantiation.

This document covers the PyCDE frontend system including module definition, instantiation, the compilation pipeline, and instance hierarchy management. For information about the HW dialect that PyCDE generates, see [HW Dialect - Structural Hardware](#4.1). For information about CIRCT's compilation to SystemVerilog, see [Verilog Generation Pipeline](#5).

Sources: [frontends/PyCDE/src/pycde/system.py:32-39](), [frontends/PyCDE/src/pycde/__init__.py:1-37]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph "Python User Code"
        UserModule["User Module Classes<br/>(inherit from Module)"]
        UserGen["@generator methods<br/>define module body"]
        UserParams["@modparams decorator<br/>for parameterization"]
    end
    
    subgraph "PyCDE Core Classes"
        System["System<br/>frontends/PyCDE/src/pycde/system.py:32"]
        Module["Module<br/>frontends/PyCDE/src/pycde/module.py:608"]
        ModuleBuilder["ModuleBuilder<br/>frontends/PyCDE/src/pycde/module.py:495"]
        Instance["Instance<br/>frontends/PyCDE/src/pycde/instance.py:16"]
    end
    
    subgraph "CIRCT IR Generation"
        OpCache["_OpCache<br/>frontends/PyCDE/src/pycde/system.py:540"]
        HWModuleOp["hw.HWModuleOp<br/>CIRCT IR"]
        HWInstanceOp["hw.InstanceOp<br/>CIRCT IR"]
    end
    
    subgraph "Compilation Pipeline"
        Generate["generate()<br/>Build module bodies"]
        RunPasses["run_passes()<br/>CIRCT transformations"]
        EmitOutputs["emit_outputs()<br/>SystemVerilog emission"]
    end
    
    UserModule --> Module
    UserGen --> ModuleBuilder
    UserParams --> ModuleBuilder
    
    System --> OpCache
    System --> Generate
    
    Module --> ModuleBuilder
    ModuleBuilder --> HWModuleOp
    Module --> Instance
    
    OpCache --> HWModuleOp
    OpCache --> HWInstanceOp
    
    Generate --> RunPasses
    RunPasses --> EmitOutputs
    
    EmitOutputs --> SV["SystemVerilog Files"]
```

**PyCDE Architecture**: User-defined modules inherit from `Module` and use `@generator` decorators. The `System` class manages the design, caches CIRCT operations via `_OpCache`, and orchestrates the compilation pipeline from generation through CIRCT passes to Verilog emission.

Sources: [frontends/PyCDE/src/pycde/system.py:32-518](), [frontends/PyCDE/src/pycde/module.py:475-493](), [frontends/PyCDE/src/pycde/module.py:608-671]()

---

## The System Class

The `System` class is the central manager for a PyCDE design. It maintains the MLIR module, manages module generation, caches operations, and orchestrates the compilation pipeline.

### System Creation and Configuration

```mermaid
graph LR
    Create["System(__init__)"] --> Config["Configuration"]
    Config --> TopMods["top_modules: List[Type[Module]]"]
    Config --> Name["name: str"]
    Config --> OutDir["output_directory: str"]
    Config --> Debug["debug: bool"]
    
    Create --> Init["Initialization"]
    Init --> MLIRMod["ir.Module.create()"]
    Init --> OpCache["_OpCache"]
    Init --> GenQueue["_generate_queue"]
    Init --> InstRoots["_instance_roots"]
```

**System Initialization Flow**: The `System` constructor takes a list of top-level modules and creates an MLIR module to hold the generated IR. It initializes internal caches and queues for managing generation and instances.

Sources: [frontends/PyCDE/src/pycde/system.py:48-99]()

Key `System` attributes and methods:

| Member | Type | Purpose |
|--------|------|---------|
| `mod` | `ir.Module` | The MLIR module containing all generated IR |
| `top_modules` | `List[Type[Module]]` | List of root modules to generate |
| `_op_cache` | `_OpCache` | Caches CIRCT operations and manages symbols |
| `_generate_queue` | `List` | Queue of modules with generators to execute |
| `output_directory` | `pathlib.Path` | Directory for generated files |
| `generate()` | method | Execute all queued generators to build module bodies |
| `run_passes()` | method | Run CIRCT lowering and optimization passes |
| `emit_outputs()` | method | Generate SystemVerilog output files |
| `compile()` | method | Convenience method: generate + run_passes + emit_outputs |

Sources: [frontends/PyCDE/src/pycde/system.py:41-46](), [frontends/PyCDE/src/pycde/system.py:345-359](), [frontends/PyCDE/src/pycde/system.py:480-518]()

### Context Management

`System` uses Python's context manager protocol. When entering a `System` context with `with System(...)`, it becomes the "current" system accessible via `System.current()`. This allows PyCDE operations to implicitly access the active system.

```mermaid
graph TD
    Enter["with System(...):"] --> SetToken["_current_system.set(self)"]
    SetToken --> UserCode["User code executes"]
    UserCode --> Current["System.current()"]
    Current --> GetToken["_current_system.get()"]
    GetToken --> ReturnSys["Return active System"]
    UserCode --> Exit["__exit__"]
    Exit --> ResetToken["_current_system.reset()"]
```

**System Context Management**: Using `with System(...)` makes that system the current active system, accessible via `System.current()` throughout the context.

Sources: [frontends/PyCDE/src/pycde/system.py:319-333](), [frontends/PyCDE/src/pycde/system.py:29]()

---

## Module Definition with the Module Class

PyCDE modules are defined by subclassing the `Module` class. The module definition includes input/output port declarations and optional generator methods.

### Module Metaclass and Builder

```mermaid
graph TB
    UserClass["User-defined Module class"] --> Metaclass["ModuleLikeType metaclass<br/>frontends/PyCDE/src/pycde/module.py:475"]
    Metaclass --> CreateBuilder["Create ModuleBuilder instance"]
    CreateBuilder --> ScanCls["scan_cls()<br/>Find Input/Output ports<br/>Find @generator methods"]
    ScanCls --> CreateProxy["create_port_proxy()<br/>Generate port accessor class"]
    CreateProxy --> AddAccessors["add_external_port_accessors()<br/>Add output properties"]
    
    subgraph "Module Attributes"
        Inputs["Input port declarations"]
        Outputs["Output port declarations"]
        Generators["@generator decorated methods"]
        Constants["Constant declarations"]
    end
    
    ScanCls --> Inputs
    ScanCls --> Outputs
    ScanCls --> Generators
    ScanCls --> Constants
```

**Module Metaclass Processing**: The `ModuleLikeType` metaclass processes each `Module` subclass, scanning for ports and generators, creating port accessor proxies, and setting up the module builder infrastructure.

Sources: [frontends/PyCDE/src/pycde/module.py:475-493](), [frontends/PyCDE/src/pycde/module.py:247-300]()

### Port Declaration

Ports are declared as class attributes using `Input` and `Output` objects with their types:

```mermaid
graph LR
    Scan["scan_cls()"] --> FindInput["Find Input attributes"]
    Scan --> FindOutput["Find Output attributes"]
    
    FindInput --> SetIdx["Set port.idx"]
    FindInput --> SetName["Set port.name"]
    FindInput --> AddToList["Add to self.ports"]
    
    FindOutput --> SetIdx
    FindOutput --> SetName
    FindOutput --> AddToList
    
    AddToList --> CheckClock["Check if Clock type"]
    AddToList --> CheckReset["Check if Reset type"]
    CheckClock --> AddClockSet["Add to self.clocks set"]
    CheckReset --> AddResetSet["Add to self.resets set"]
```

**Port Scanning**: During module class initialization, `ModuleBuilder.scan_cls()` finds all `Input` and `Output` attributes, assigns indices, and tracks special port types like clocks and resets.

Sources: [frontends/PyCDE/src/pycde/module.py:247-300](), [frontends/PyCDE/src/pycde/module.py:218-223]()

### Generator Methods

Generator methods define the body of a module. They are decorated with `@generator` and receive a port proxy object to access inputs and set outputs:

```mermaid
graph TB
    Decorator["@generator decorator"] --> CreateGen["Create Generator object<br/>Store gen_func and loc"]
    CreateGen --> StoreInClass["Store in cls_dct"]
    
    subgraph "Generator Execution"
        CallGen["generate() called"] --> GetEntry["Get module entry block"]
        GetEntry --> CreateProxy["Create port proxy instance<br/>with block arguments"]
        CreateProxy --> SetupCtxt["GeneratorCtxt setup<br/>BackedgeBuilder<br/>InsertionPoint<br/>Location"]
        SetupCtxt --> CallFunc["Call gen_func(ports)"]
        CallFunc --> CheckOutputs["Check unconnected outputs"]
        CheckOutputs --> CreateOutput["hw.OutputOp"]
    end
```

**Generator Execution Flow**: When a module with a generator is generated, the system creates a port proxy, sets up the MLIR context, calls the generator function, verifies all outputs are connected, and creates the `hw.OutputOp`.

Sources: [frontends/PyCDE/src/pycde/module.py:105-119](), [frontends/PyCDE/src/pycde/module.py:591-606]()

### Port Proxy Pattern

The `ModuleBuilder` creates a custom port proxy class for each module to provide efficient port access:

| Port Proxy Feature | Implementation |
|-------------------|----------------|
| Input access | Properties using `_get_input(idx)` |
| Output assignment | Properties with setters using `_set_output(idx, signal)` |
| Type checking | Automatic type verification on output assignment |
| Named access | Dictionary-style access via `_output_port_lookup` |

Sources: [frontends/PyCDE/src/pycde/module.py:301-331](), [frontends/PyCDE/src/pycde/module.py:122-184]()

---

## Module Instantiation

Modules are instantiated by calling their constructor with input signals. The `Module.__init__` method handles instance creation and verification.

### Instantiation Flow

```mermaid
graph TB
    UserCall["Module(instance_name=..., **inputs)"] --> Init["Module.__init__()"]
    Init --> GetSig["inspect.signature(instantiate)"]
    Init --> CreateName["Generate unique instance_name"]
    CreateName --> UniquifySymbol["_BlockContext.uniquify_symbol()"]
    
    Init --> CallInstantiate["ModuleBuilder.instantiate()"]
    CallInstantiate --> CheckPorts["Verify input ports exist"]
    CheckPorts --> CheckTypes["Verify input signal types"]
    CheckTypes --> ConvertInputs["Convert to CIRCT values"]
    ConvertInputs --> GetCirctMod["Get CIRCT module op"]
    GetCirctMod --> CreateInst["hw.InstanceBuilder()"]
    CreateInst --> Verify["inst.operation.verify()"]
    
    Init --> SetAppID["Set appid if provided"]
    Init --> RegisterProxy["Register with _op_cache"]
```

**Module Instantiation Process**: When a module is instantiated, PyCDE verifies all required inputs are provided with correct types, converts them to CIRCT values, creates an `hw.InstanceOp`, and registers the instance with the system's operation cache.

Sources: [frontends/PyCDE/src/pycde/module.py:626-658](), [frontends/PyCDE/src/pycde/module.py:538-590]()

### Input Signal Handling

During instantiation, input signals are processed as follows:

```mermaid
graph TD
    InputDict["inputs: Dict[str, Signal]"] --> CheckName["name in port_input_lookup?"]
    CheckName -->|No| Error1["Raise PortError"]
    CheckName -->|Yes| GetPort["Get port declaration"]
    
    GetPort --> CheckType["isinstance(signal, Signal)?"]
    CheckType -->|Yes| VerifyType["signal.type == port.type?"]
    VerifyType -->|No| Error2["Raise ValueError"]
    VerifyType -->|Yes| ExtractValue["circt_inputs[name] = signal.value"]
    
    CheckType -->|No| CheckNone["signal is None?"]
    CheckNone -->|Yes| CreateZero["create_const_zero(port.type)"]
    CheckNone -->|No| ConvertConst["port.type(signal)"]
    
    ExtractValue --> BuildInst["Build hw.InstanceOp"]
    CreateZero --> BuildInst
    ConvertConst --> BuildInst
```

**Input Signal Processing**: Input signals are verified against port declarations. Signals extract their CIRCT values, None creates zero constants (for extern modules), and other values are converted to hardware constants.

Sources: [frontends/PyCDE/src/pycde/module.py:541-575]()

---

## Parameterized Modules with @modparams

The `@modparams` decorator enables module parameterization, allowing modules to be generated with different configurations.

### Parameterization Mechanism

```mermaid
graph TB
    Decorator["@modparams decorator<br/>frontends/PyCDE/src/pycde/module.py:672"] --> InspectFunc["Inspect function signature<br/>Disallow *args, **kwargs"]
    
    UserCall["user_func(param1, param2)"] --> CallDecorator["__call__() method"]
    CallDecorator --> BindParams["sig.bind() arguments"]
    BindParams --> FilterParams["Filter params<br/>exclude _prefixed args"]
    
    FilterParams --> CheckCache["Check _MODULE_CACHE"]
    CheckCache -->|Hit| ReturnCached["Return cached class"]
    CheckCache -->|Miss| CallFunc["Call user function"]
    
    CallFunc --> GetClass["Returns Module subclass"]
    GetClass --> SetParams["cls._builder.parameters = params"]
    SetParams --> CacheClass["Store in _MODULE_CACHE"]
    CacheClass --> ReturnClass["Return parameterized class"]
```

**Parameterized Module Caching**: The `@modparams` decorator caches generated module classes based on parameter values. The cache key is `(function, DictAttr(params))`, ensuring identical parameter values return the same module class.

Sources: [frontends/PyCDE/src/pycde/module.py:672-724](), [frontends/PyCDE/src/pycde/module.py:58-66]()

### Module Name Generation for Parameters

Parameterized modules get unique names incorporating parameter values:

```mermaid
graph LR
    BaseName["Base module name"] --> AddParams["For each parameter"]
    AddParams --> Sanitize["Sanitize to alphanumeric"]
    Sanitize --> Append["Append _paramName_paramValue"]
    Append --> Clean["Remove special chars"]
    Clean --> FinalName["Module_param1val1_param2val2"]
```

**Parameterized Module Naming**: The `_create_module_name()` function generates readable module names by appending sanitized parameter name-value pairs to the base name.

Sources: [frontends/PyCDE/src/pycde/module.py:31-56]()

---

## Instance Hierarchy Navigation

PyCDE provides a rich API for navigating and manipulating the instance hierarchy of a design.

### Instance Hierarchy Classes

```mermaid
graph TB
    InstanceHierarchyRoot["InstanceHierarchyRoot<br/>frontends/PyCDE/src/pycde/instance.py:275"] --> ModuleInstance1["ModuleInstance"]
    
    ModuleInstance1["ModuleInstance<br/>frontends/PyCDE/src/pycde/instance.py:109"] --> ModuleInstance2["ModuleInstance"]
    ModuleInstance1 --> RegInstance["RegInstance<br/>frontends/PyCDE/src/pycde/instance.py:251"]
    ModuleInstance1 --> Instance["Instance<br/>frontends/PyCDE/src/pycde/instance.py:16"]
    
    ModuleInstance2 --> MoreInst["...more instances"]
    
    subgraph "Instance Properties"
        PathProp["path: list[Instance]"]
        NameProp["name: str"]
        SymbolProp["symbol: InnerSymAttr"]
        InsideOf["inside_of: Module"]
        Parent["parent: Instance"]
    end
    
    InstanceHierarchyRoot --> PathProp
    InstanceHierarchyRoot --> NameProp
    ModuleInstance1 --> SymbolProp
    ModuleInstance1 --> InsideOf
    ModuleInstance1 --> Parent
```

**Instance Hierarchy Structure**: The instance hierarchy is rooted at `InstanceHierarchyRoot` and contains `ModuleInstance`, `RegInstance`, and generic `Instance` objects. Each instance knows its parent, the module containing it, and its path from the root.

Sources: [frontends/PyCDE/src/pycde/instance.py:275-317](), [frontends/PyCDE/src/pycde/instance.py:109-220](), [frontends/PyCDE/src/pycde/instance.py:16-107]()

### Accessing the Instance Hierarchy

```mermaid
graph TD
    GetInstance["system.get_instance(mod_cls, instance_name)"] --> CheckQueue["Assert generate_queue is empty"]
    CheckQueue --> CheckCache["Check _instance_roots cache"]
    CheckCache -->|Hit| ReturnCached["Return cached root"]
    CheckCache -->|Miss| CreateRoot["InstanceHierarchyRoot(mod, name, sys)"]
    CreateRoot --> CreateHierOp["msft.InstanceHierarchyOp.create()"]
    CreateHierOp --> CacheRoot["Cache in _instance_roots"]
    CacheRoot --> ReturnRoot["Return new root"]
    
    ReturnRoot --> UserNav["User navigation"]
    UserNav --> GetChildren["inst.children"]
    GetChildren --> GetInnerSyms["_op_cache.get_inner_sym_ops_in_module()"]
    GetInnerSyms --> CreateInsts["Create Instance objects"]
    
    UserNav --> GetItem["inst['child_name']"]
    GetItem --> LookupChild["_children()[InnerSymAttr]"]
```

**Instance Hierarchy Access**: Call `system.get_instance()` to get a root, then navigate using `.children` dictionary or `inst['child_name']` indexing. The system caches instances and lazily creates them as needed.

Sources: [frontends/PyCDE/src/pycde/system.py:360-369](), [frontends/PyCDE/src/pycde/instance.py:159-180]()

### Dynamic Instance Operations

The instance hierarchy is backed by MSFT dialect operations for placement and attributes:

| Instance Method | CIRCT Operation | Purpose |
|----------------|-----------------|---------|
| `inst.place()` | `msft.PDPhysLocationOp` | Assign physical location |
| `inst.add_named_attribute()` | `msft.DynamicInstanceVerbatimAttrOp` | Add custom attributes |
| `inst.appid` | `esi.AppIDAttr` | Get assigned application ID |
| `inst.walk(callback)` | N/A | Traverse instance tree |

Sources: [frontends/PyCDE/src/pycde/instance.py:64-79](), [frontends/PyCDE/src/pycde/instance.py:187-220](), [frontends/PyCDE/src/pycde/instance.py:99-107]()

---

## Operation Cache and Symbol Management

The `_OpCache` class manages the bidirectional mapping between PyCDE Python objects and CIRCT IR operations.

### OpCache Architecture

```mermaid
graph TB
    OpCache["_OpCache<br/>frontends/PyCDE/src/pycde/system.py:540"]
    
    subgraph "Symbol Management"
        Symbols["_symbols: Dict[str, ir.OpView]<br/>symbol -> CIRCT op"]
        PyProxySymbols["_pyproxy_symbols: dict[_PyProxy, str]<br/>Python object -> symbol"]
        SymbolPyProxy["_symbol_pyproxy: dict[str, _PyProxy]<br/>symbol -> Python object"]
    end
    
    subgraph "Instance Caching"
        InstHierCache["_instance_hier_cache<br/>InstanceHierarchyOp cache"]
        InstCache["_instance_cache<br/>DynamicInstanceOp cache"]
        InnerSymCache["_module_inside_sym_cache<br/>inner_sym lookup"]
    end
    
    OpCache --> Symbols
    OpCache --> PyProxySymbols
    OpCache --> SymbolPyProxy
    OpCache --> InstHierCache
    OpCache --> InstCache
    OpCache --> InnerSymCache
    
    CreateSymbol["create_symbol(pyproxy)"] --> GenerateUnique["Generate unique symbol"]
    GenerateUnique --> InstallOp["install_op(pyproxy, op, symbol)"]
    InstallOp --> UpdateCaches["Update all mappings"]
```

**Operation Cache Structure**: `_OpCache` maintains bidirectional mappings between Python proxy objects and CIRCT operations, manages symbol uniqueness, and caches instance hierarchy operations for efficient lookup.

Sources: [frontends/PyCDE/src/pycde/system.py:540-778]()

### Symbol Creation and Installation

The symbol creation process ensures uniqueness and establishes mappings:

```mermaid
graph TD
    CreateSymbol["create_symbol(pyproxy)"] --> CheckExists["pyproxy in _pyproxy_symbols?"]
    CheckExists -->|Yes| ReturnNone["Return (None, None)"]
    CheckExists -->|No| Sanitize["Sanitize pyproxy.name<br/>to alphanumeric"]
    Sanitize --> CheckUnique["symbol in self.symbols?"]
    CheckUnique -->|Yes| Increment["Append _counter"]
    CheckUnique -->|No| CreateInstall["Create install callback"]
    CreateInstall --> ReturnSymbol["Return (symbol, install_func)"]
    
    Increment --> CheckUnique
    
    CallInstall["User calls install(op)"] --> Install["install_op(pyproxy, op, symbol)"]
    Install --> VerifySym["Verify op.sym_name matches"]
    Install --> UpdateSymbols["symbols[symbol] = op"]
    Install --> UpdateProxySymbols["_pyproxy_symbols[pyproxy] = symbol"]
    Install --> UpdateSymbolProxy["_symbol_pyproxy[symbol] = pyproxy"]
```

**Symbol Creation Flow**: `create_symbol()` generates a unique symbol name by sanitizing the proxy's name and appending counters if needed. It returns an install callback that updates all mappings when called with the created operation.

Sources: [frontends/PyCDE/src/pycde/system.py:629-649](), [frontends/PyCDE/src/pycde/system.py:608-628]()

### Operation Release and Memory Management

Before transitioning to MLIR C++ (e.g., running passes), the cache releases all operation references:

```mermaid
graph LR
    ReleaseOps["release_ops()"] --> ClearSymbols["_symbols = None"]
    ReleaseOps --> ClearInstCache["_instance_hier_cache = None"]
    ReleaseOps --> ClearMaps["Clear cache dicts"]
    ReleaseOps --> NotifyProxies["proxy.clear_op_refs()"]
    NotifyProxies --> GC["gc.collect()"]
```

**Memory Management**: `release_ops()` clears all cached CIRCT operations before running passes to prevent Python from holding references that would interfere with MLIR's memory management.

Sources: [frontends/PyCDE/src/pycde/system.py:571-590]()

---

## Compilation Pipeline

The PyCDE compilation pipeline transforms Python module definitions into SystemVerilog through multiple stages of CIRCT passes.

### Pipeline Stages

```mermaid
graph TB
    UserCode["User Module Definitions"] --> Generate["generate()<br/>Execute @generator functions"]
    Generate --> Initial["INITIAL_LOWERING_PASSES"]
    
    subgraph "INITIAL_LOWERING_PASSES"
        VerifyESI1["verify-esi-connections"]
        ConnectServices["esi-connect-services"]
        GenerateCall["Call generate() again"]
        TypeAliases["TypeAlias.declare_aliases()"]
    end
    
    Initial --> Pipeline["PIPELINE_DIALECT_PASSES"]
    
    subgraph "PIPELINE_DIALECT_PASSES"
        ExplicitRegs["pipeline-explicit-regs"]
        LowerPipeline["lower-pipeline-to-hw"]
    end
    
    Pipeline --> ESIManifest["ESI_MANIFEST_PASSES"]
    
    subgraph "ESI_MANIFEST_PASSES"
        BuildManifest["esi-appid-hier, esi-build-manifest"]
        LowerMSFT["msft-lower-constructs, msft-lower-instances"]
        CleanMeta["esi-clean-metadata"]
    end
    
    ESIManifest --> Final["FINAL_LOWERING_PASSES"]
    
    subgraph "FINAL_LOWERING_PASSES"
        LowerSeq["lower-seq-hlmem, lower-seq-fifo"]
        LowerESI["lower-esi-to-physical, lower-esi-to-hw"]
        LowerToSV["lower-hw-to-sv, lower-seq-to-sv"]
        Prettify["prettify-verilog, hw-cleanup"]
        ExportTCL["msft-export-tcl"]
    end
    
    Final --> EmitOutputs["emit_outputs()<br/>export_split_verilog()"]
    EmitOutputs --> SVFiles["SystemVerilog .sv files"]
```

**Compilation Pipeline Stages**: The pipeline consists of four main stages: initial lowering (ESI setup and type aliases), pipeline dialect lowering, ESI manifest generation, and final lowering to SystemVerilog constructs.

Sources: [frontends/PyCDE/src/pycde/system.py:426-478](), [frontends/PyCDE/src/pycde/system.py:480-518]()

### Generation Phase

The generation phase builds module bodies by executing generator functions:

```mermaid
graph TD
    Generate["generate()"] --> CheckQueue["_generate_queue empty?"]
    CheckQueue -->|No| PopModule["Pop module builder"]
    PopModule --> GetOp["Get module's CIRCT op"]
    GetOp --> AddBlock["Add entry block"]
    AddBlock --> CreateProxy["Create port proxy"]
    CreateProxy --> SetupContext["Setup GeneratorCtxt<br/>BackedgeBuilder<br/>InsertionPoint<br/>Location"]
    SetupContext --> CallGen["Call gen_func(ports)"]
    CallGen --> VerifyOutputs["Check all outputs connected"]
    VerifyOutputs --> CreateOutput["Create hw.OutputOp"]
    CreateOutput --> CheckQueue
    
    CheckQueue -->|Yes| Verify["Verify module operation"]
    Verify --> BuildAppID["Build AppIDIndex"]
    BuildAppID --> Done["Generation complete"]
```

**Generation Phase**: The `generate()` method processes the queue of modules with generators, executing each generator function within the proper MLIR context and verifying all outputs are connected.

Sources: [frontends/PyCDE/src/pycde/system.py:345-359](), [frontends/PyCDE/src/pycde/module.py:591-606]()

### Pass Execution with Debugging

The `_run_pass_list()` method executes passes with optional debug output:

| Feature | Implementation |
|---------|---------------|
| Pass string formatting | Substitutes `{tops}`, `{verilog_file}`, `{tcl_file}`, `{platform}` |
| Python pass support | Accepts Python callables as passes |
| Debug output | Writes IR to `after_{pass_run_name}_pass_{idx}.mlir` |
| Op cache release | Calls `release_ops()` before/after each pass |
| Error handling | Wraps exceptions with pass context info |

Sources: [frontends/PyCDE/src/pycde/system.py:371-425]()

---

## Module Import and Integration

PyCDE can import existing CIRCT modules into the Python environment, allowing interoperation with non-PyCDE hardware.

### MLIR Import

```mermaid
graph TB
    ImportMLIR["import_mlir(module_str or file)"] --> Parse["ir.Module.parse()"]
    Parse --> RunLowering["Run optional lowering passes"]
    RunLowering --> IterateOps["For each op in module"]
    
    IterateOps --> Preprocess["preprocess_op(op)"]
    Preprocess --> CheckImporter["importer provided?"]
    CheckImporter -->|Yes| CallCustom["Call custom importer"]
    CheckImporter -->|No| BuiltinImport["import_builtin(op)"]
    
    BuiltinImport --> CheckHWMod["isinstance HWModuleOp?"]
    CheckHWMod -->|Yes| ImportHW["import_hw_module()"]
    ImportHW --> CreateModClass["Create Module subclass"]
    CreateModClass --> ExtractPorts["Extract input/output ports"]
    
    BuiltinImport --> CheckRAM["isinstance RAMDeclOp?"]
    CheckRAM -->|Yes| ImportRAM["_import_ram_decl()"]
    
    BuiltinImport --> CheckSymName["Has sym_name?"]
    CheckSymName -->|Yes| CreateOpaque["OpaquePyProxy"]
    
    ImportHW --> InstallCache["Install in _op_cache"]
    ImportRAM --> InstallCache
    CreateOpaque --> InstallCache
    
    InstallCache --> AppendBody["Append to system.body"]
    AppendBody --> SetOutputFile["Set output_file attribute"]
```

**MLIR Import Flow**: `import_mlir()` parses external MLIR, optionally runs lowering passes, then iterates through operations. HW modules are imported as PyCDE `Module` subclasses, while other symboled ops become `OpaquePyProxy` objects.

Sources: [frontends/PyCDE/src/pycde/system.py:171-284](), [frontends/PyCDE/src/pycde/module.py:749-784]()

### HW Module Import

The `import_hw_module()` function converts a `hw.HWModuleOp` into a PyCDE `Module` class:

```mermaid
graph LR
    HWModOp["hw.HWModuleOp"] --> GetName["Extract module name"]
    HWModOp --> GetType["Get hw.ModuleType"]
    
    GetType --> ExtractInputs["For each input:<br/>Create Input object"]
    GetType --> ExtractOutputs["For each output:<br/>Create Output object"]
    
    ExtractInputs --> BuildDict["Build class dict"]
    ExtractOutputs --> BuildDict
    
    BuildDict --> SetBuilder["Set BuilderType = ImportedModSpec"]
    BuildDict --> CreateType["type(name, (Module,), dict)"]
    
    CreateType --> InitBuilder["cls._builder.go()"]
    InitBuilder --> ReturnClass["Return Module subclass"]
```

**HW Module Import**: Imported HW modules become standard PyCDE `Module` subclasses with ports extracted from the CIRCT module type. They use `ImportedModSpec` as their builder, which does not re-create the operation.

Sources: [frontends/PyCDE/src/pycde/module.py:749-784]()

---

## Integration with CIRCT Dialects

PyCDE generates CIRCT IR operations from the HW, Comb, Seq, and other dialects. Understanding this mapping is key to comprehending PyCDE's role in the compilation flow.

### PyCDE to CIRCT IR Mapping

```mermaid
graph TB
    subgraph "PyCDE Python Classes"
        PyModule["Module with @generator"]
        PyInput["Input/Output ports"]
        PySignal["Signal objects"]
        PyInstance["Module instantiation"]
    end
    
    subgraph "CIRCT HW Dialect"
        HWModule["hw.HWModuleOp"]
        HWInstance["hw.InstanceOp"]
        HWOutput["hw.OutputOp"]
    end
    
    subgraph "CIRCT Comb/Seq Dialects"
        CombOps["comb.add, comb.mux, etc"]
        SeqOps["seq.compreg, seq.fifo"]
    end
    
    PyModule --> HWModule
    PyInput --> HWModule
    PySignal --> CombOps
    PySignal --> SeqOps
    PyInstance --> HWInstance
    PyModule --> HWOutput
    
    HWModule --> LowerToSV["Lower to SV dialect"]
    CombOps --> LowerToSV
    SeqOps --> LowerToSV
    LowerToSV --> SystemVerilog["SystemVerilog output"]
```

**PyCDE to CIRCT Mapping**: PyCDE `Module` classes become `hw.HWModuleOp`, instantiations become `hw.InstanceOp`, and `Signal` operations become Comb/Seq dialect operations. These are eventually lowered to SV dialect and emitted as SystemVerilog.

Sources: [frontends/PyCDE/src/pycde/module.py:498-536](), [frontends/PyCDE/src/pycde/module.py:582-590]()

### Operation Creation in Generators

Within generator functions, PyCDE uses CIRCT Python bindings to create operations:

| PyCDE Pattern | CIRCT Operation | Source |
|--------------|-----------------|--------|
| Module class | `hw.HWModuleOp` | [module.py:505-512]() |
| Module instantiation | `hw.InstanceBuilder` | [module.py:582-590]() |
| Output statement | `hw.OutputOp` | [module.py:605]() |
| Generator body ops | Various Comb/Seq ops | User generator code |

The generator context provides insertion points and location tracking to ensure operations are created in the correct MLIR blocks with proper source locations.

Sources: [frontends/PyCDE/src/pycde/module.py:441-473]()

### Attributes and Metadata

PyCDE modules can specify attributes and metadata that are attached to the generated CIRCT operations:

```mermaid
graph TD
    ModuleClass["Module class"] --> HasMetadata["Has 'metadata' classvar?"]
    HasMetadata -->|Yes| CreateMeta["add_metadata()"]
    HasMetadata -->|No| DefaultMeta["add_metadata(None)"]
    
    CreateMeta --> SymbolMeta["esi.SymbolMetadataOp"]
    DefaultMeta --> SymbolMeta
    
    ModuleClass --> HasConstants["Has Constant declarations?"]
    HasConstants -->|Yes| SymbolConst["esi.SymbolConstantsOp"]
    
    ModuleClass --> HasAttributes["Has 'Attributes' classvar?"]
    HasAttributes -->|Yes| ConvertAttrs["Convert to ir.Attributes"]
    ConvertAttrs --> AttachToOp["Attach to HWModuleOp"]
    
    ModuleClass --> HasParams["Has parameters?"]
    HasParams -->|Yes| ParamAttr["Add 'pycde.parameters' attribute"]
```

**Module Metadata and Attributes**: PyCDE supports metadata (name, version, repo, commit), constants, custom attributes, and parameters, all of which are converted to MLIR attributes on the generated operations.

Sources: [frontends/PyCDE/src/pycde/module.py:363-440]()

---

## Summary

PyCDE provides a Python-based hardware description language that integrates seamlessly with the CIRCT compiler infrastructure:

- **System Class**: Central manager for designs, handles MLIR module creation, operation caching, and compilation orchestration
- **Module Definition**: Python classes with port declarations and `@generator` methods define hardware modules
- **Parameterization**: `@modparams` decorator enables parameterized module generation with caching
- **Instantiation**: Type-safe module instantiation with input verification
- **Instance Hierarchy**: Rich API for navigating and manipulating the instance tree
- **Operation Cache**: Bidirectional mapping between Python objects and CIRCT operations
- **Compilation Pipeline**: Multi-stage pass pipeline from Python to SystemVerilog
- **CIRCT Integration**: Direct generation of HW/Comb/Seq dialect IR for lowering to SystemVerilog

PyCDE serves as the frontend in the CIRCT ecosystem, generating HW dialect IR (see [HW Dialect](#4.1)) that flows through the standard CIRCT lowering pipeline (see [Verilog Generation Pipeline](#5)) to produce synthesizable SystemVerilog output.

Sources: [frontends/PyCDE/src/pycde/system.py:1-804](), [frontends/PyCDE/src/pycde/module.py:1-785](), [frontends/PyCDE/src/pycde/instance.py:1-331]()

---

# Page: Moore Dialect and SystemVerilog Import

# Moore Dialect and SystemVerilog Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Dialect/Moore/MooreOps.td](include/circt/Dialect/Moore/MooreOps.td)
- [include/circt/Dialect/Sim/CMakeLists.txt](include/circt/Dialect/Sim/CMakeLists.txt)
- [include/circt/Dialect/Sim/SimOps.h](include/circt/Dialect/Sim/SimOps.h)
- [include/circt/Dialect/Sim/SimOps.td](include/circt/Dialect/Sim/SimOps.td)
- [lib/Conversion/ImportVerilog/AssertionExpr.cpp](lib/Conversion/ImportVerilog/AssertionExpr.cpp)
- [lib/Conversion/ImportVerilog/CMakeLists.txt](lib/Conversion/ImportVerilog/CMakeLists.txt)
- [lib/Conversion/ImportVerilog/Expressions.cpp](lib/Conversion/ImportVerilog/Expressions.cpp)
- [lib/Conversion/ImportVerilog/ImportVerilogInternals.h](lib/Conversion/ImportVerilog/ImportVerilogInternals.h)
- [lib/Conversion/ImportVerilog/Statements.cpp](lib/Conversion/ImportVerilog/Statements.cpp)
- [lib/Conversion/ImportVerilog/Structure.cpp](lib/Conversion/ImportVerilog/Structure.cpp)
- [lib/Conversion/MooreToCore/MooreToCore.cpp](lib/Conversion/MooreToCore/MooreToCore.cpp)
- [lib/Dialect/Moore/MooreOps.cpp](lib/Dialect/Moore/MooreOps.cpp)
- [lib/Dialect/Sim/CMakeLists.txt](lib/Dialect/Sim/CMakeLists.txt)
- [lib/Dialect/Sim/SimOps.cpp](lib/Dialect/Sim/SimOps.cpp)
- [lib/Dialect/Sim/Transforms/ProceduralizeSim.cpp](lib/Dialect/Sim/Transforms/ProceduralizeSim.cpp)
- [test/Conversion/ImportVerilog/basic.sv](test/Conversion/ImportVerilog/basic.sv)
- [test/Conversion/ImportVerilog/builtins.sv](test/Conversion/ImportVerilog/builtins.sv)
- [test/Conversion/ImportVerilog/errors.sv](test/Conversion/ImportVerilog/errors.sv)
- [test/Conversion/ImportVerilog/procedures.sv](test/Conversion/ImportVerilog/procedures.sv)
- [test/Conversion/MooreToCore/basic.mlir](test/Conversion/MooreToCore/basic.mlir)
- [test/Conversion/MooreToCore/dpi-open-array.mlir](test/Conversion/MooreToCore/dpi-open-array.mlir)
- [test/Conversion/MooreToCore/errors.mlir](test/Conversion/MooreToCore/errors.mlir)
- [test/Dialect/Moore/basic.mlir](test/Dialect/Moore/basic.mlir)
- [test/Dialect/Moore/canonicalizers.mlir](test/Dialect/Moore/canonicalizers.mlir)
- [test/Dialect/Sim/canonicalization.mlir](test/Dialect/Sim/canonicalization.mlir)
- [test/Dialect/Sim/format-strings.mlir](test/Dialect/Sim/format-strings.mlir)
- [test/Dialect/Sim/print-canon.mlir](test/Dialect/Sim/print-canon.mlir)
- [test/Dialect/Sim/proceduralize-sim.mlir](test/Dialect/Sim/proceduralize-sim.mlir)
- [test/Dialect/Sim/round-trip.mlir](test/Dialect/Sim/round-trip.mlir)
- [test/Dialect/Sim/sim-errors.mlir](test/Dialect/Sim/sim-errors.mlir)

</details>



## Purpose and Scope

This document describes the Moore dialect and the SystemVerilog import infrastructure in CIRCT. The Moore dialect provides an MLIR representation of SystemVerilog constructs that closely mirrors the source language semantics. The ImportVerilog frontend uses the Slang compiler library to parse SystemVerilog source files and convert them into Moore dialect operations. The MooreToCore conversion pass lowers Moore operations to the core CIRCT dialects (HW, Comb, SV, LLHD) for further optimization and code generation.

For information about the FIRRTL frontend and compilation flow, see [FIRRTL Dialect System](#2). For details on the core hardware dialects, see [Core Hardware Dialects](#4). For Verilog emission, see [Verilog Export System](#5.1).

---

## Architecture Overview

The Moore dialect serves as an intermediate representation between SystemVerilog source code and the core CIRCT dialects. The conversion flow consists of two major stages:

```mermaid
graph TB
    subgraph "Input"
        SV[".sv Files<br/>SystemVerilog Source"]
    end
    
    subgraph "ImportVerilog Frontend"
        Slang["Slang Library<br/>SV Parser"]
        Context["Context<br/>Conversion State"]
        Structure["Structure.cpp<br/>Modules, Packages"]
        Expressions["Expressions.cpp<br/>Expr Conversion"]
        Statements["Statements.cpp<br/>Stmt Conversion"]
    end
    
    subgraph "Moore Dialect"
        SVModuleOp["SVModuleOp<br/>Module Definition"]
        ProcedureOp["ProcedureOp<br/>initial/always/etc"]
        VariableOp["VariableOp<br/>Variables"]
        NetOp["NetOp<br/>Nets"]
        ExprOps["Expression Ops<br/>Add, Concat, etc"]
        AssignOps["Assignment Ops<br/>Blocking/NonBlocking"]
        ClassOps["Class Ops<br/>OOP Support"]
    end
    
    subgraph "MooreToCore Conversion"
        TypeConv["TypeConverter<br/>Moore→Core Types"]
        ModuleConv["SVModuleOpConversion"]
        ProcedureConv["ProcedureOpConversion"]
        ExprConv["Expression Patterns"]
        ClassConv["Class Type Cache"]
    end
    
    subgraph "Core Dialects"
        HW["HW Dialect<br/>hw.module"]
        LLHD["LLHD Dialect<br/>llhd.process, llhd.sig"]
        Comb["Comb Dialect<br/>comb.add, comb.and"]
        SV["SV Dialect<br/>sv.always"]
    end
    
    SV --> Slang
    Slang --> Context
    Context --> Structure
    Context --> Expressions
    Context --> Statements
    
    Structure --> SVModuleOp
    Expressions --> ExprOps
    Statements --> ProcedureOp
    Statements --> VariableOp
    Statements --> AssignOps
    Structure --> ClassOps
    
    SVModuleOp --> ModuleConv
    ProcedureOp --> ProcedureConv
    ExprOps --> ExprConv
    VariableOp --> TypeConv
    ClassOps --> ClassConv
    
    ModuleConv --> HW
    ProcedureConv --> LLHD
    ExprConv --> Comb
    TypeConv --> LLHD
    ClassConv --> LLHD
    
    style ImportVerilog fill:#e1f5ff
    style Moore fill:#fff4e1
    style MooreToCore fill:#ffe1e1
```

**Sources:** [lib/Conversion/ImportVerilog/ImportVerilogInternals.h:1-235](), [lib/Conversion/MooreToCore/MooreToCore.cpp:1-50]()

---

## Moore Dialect Type System

The Moore dialect provides a rich type system that directly represents SystemVerilog types, including both two-state and four-state logic values, packed and unpacked types, and object-oriented constructs.

### Type Hierarchy

```mermaid
graph TB
    subgraph "Packed Types"
        IntType["IntType<br/>Two-state: i32, i1<br/>Four-state: l32, l1"]
        ArrayType["ArrayType<br/>Packed arrays<br/>bit[7:0][3:0]"]
        StructType["StructType<br/>struct packed"]
        UnionType["UnionType<br/>union packed"]
    end
    
    subgraph "Unpacked Types"
        RefType["RefType<br/>References to storage<br/>!moore.ref<T>"]
        UnpackedArrayType["UnpackedArrayType<br/>Unpacked arrays<br/>int arr[10]"]
        UnpackedStructType["UnpackedStructType<br/>struct (unpacked)"]
        StringType["StringType<br/>string"]
        EventType["EventType<br/>event"]
        ClassHandleType["ClassHandleType<br/>Class references"]
    end
    
    subgraph "Special Types"
        TimeType["TimeType<br/>time values"]
        RealType["RealType<br/>real, shortreal"]
        ModuleType["ModuleType<br/>Module signatures"]
    end
    
    IntType --> ArrayType
    ArrayType --> StructType
    IntType --> UnionType
    
    RefType --> IntType
    RefType --> ArrayType
    RefType --> UnpackedArrayType
    RefType --> ClassHandleType
```

**Sources:** [include/circt/Dialect/Moore/MooreTypes.td:1-300](), [lib/Dialect/Moore/MooreTypes.cpp:1-500]()

### Domain System

The Moore dialect distinguishes between two-state (`TwoValued`) and four-state (`FourValued`) logic values. Two-state values use `i` prefix (e.g., `!moore.i32`), while four-state values use `l` prefix (e.g., `!moore.l32`) to represent X and Z states.

| SV Type | Moore Type | Domain | Description |
|---------|------------|--------|-------------|
| `bit` | `!moore.i1` | TwoValued | Two-state bit |
| `logic` | `!moore.l1` | FourValued | Four-state logic |
| `int` | `!moore.i32` | TwoValued | Signed 32-bit integer |
| `integer` | `!moore.l32` | FourValued | Four-state 32-bit |
| `bit [7:0]` | `!moore.i8` | TwoValued | Packed array |
| `string` | `!moore.string` | N/A | String type |
| `real` | `!moore.f64` | N/A | 64-bit float |

**Sources:** [include/circt/Dialect/Moore/MooreTypes.td:50-150]()

---

## Moore Dialect Operations

### Structural Operations

The Moore dialect provides operations for defining and instantiating modules, managing procedural blocks, and declaring storage elements.

```mermaid
graph TB
    subgraph "Module Definition"
        SVModuleOp["moore.module<br/>Module declaration<br/>Ports, Body region"]
        OutputOp["moore.output<br/>Module terminator<br/>Output assignments"]
        InstanceOp["moore.instance<br/>Module instantiation<br/>Port connections"]
    end
    
    subgraph "Procedural Blocks"
        ProcedureOp["moore.procedure<br/>Kind: initial/final/<br/>always/always_comb/<br/>always_latch/always_ff"]
        ReturnOp["moore.return<br/>Procedure terminator"]
        WaitEventOp["moore.wait_event<br/>Event control<br/>@(posedge/negedge)"]
        DetectEventOp["moore.detect_event<br/>Event detection"]
    end
    
    subgraph "Storage Elements"
        VariableOp["moore.variable<br/>var declarations<br/>Optional initializer"]
        NetOp["moore.net<br/>Net declarations<br/>wire, tri, etc"]
        ReadOp["moore.read<br/>Read variable value"]
        GlobalVariableOp["moore.global_variable<br/>Package variables"]
    end
    
    SVModuleOp --> OutputOp
    SVModuleOp --> InstanceOp
    SVModuleOp --> ProcedureOp
    ProcedureOp --> ReturnOp
    ProcedureOp --> WaitEventOp
    WaitEventOp --> DetectEventOp
    ProcedureOp --> VariableOp
    VariableOp --> ReadOp
```

**Sources:** [include/circt/Dialect/Moore/MooreOps.td:56-370](), [lib/Dialect/Moore/MooreOps.cpp:29-196]()

### Expression Operations

Moore provides a comprehensive set of expression operations that directly map to SystemVerilog operators:

| Category | Operations | Examples |
|----------|-----------|----------|
| Arithmetic | `moore.add`, `moore.sub`, `moore.mul`, `moore.div*` | `a + b`, `a * b` |
| Bitwise | `moore.and`, `moore.or`, `moore.xor`, `moore.not` | `a & b`, `~a` |
| Comparison | `moore.eq`, `moore.ne`, `moore.ult`, `moore.slt` | `a == b`, `a < b` |
| Reduction | `moore.reduce_and`, `moore.reduce_or`, `moore.reduce_xor` | `&a`, `^a` |
| Bit Manipulation | `moore.extract`, `moore.concat`, `moore.replicate` | `a[7:0]`, `{a,b}` |
| Conversion | `moore.conversion`, `moore.bool_cast`, `moore.trunc`, `moore.zext` | Type casts |
| Special | `moore.conditional`, `moore.shl`, `moore.shr` | `a ? b : c`, `a << b` |

**Sources:** [include/circt/Dialect/Moore/MooreOps.td:600-1200]()

### Assignment Operations

The Moore dialect distinguishes between different assignment types to preserve SystemVerilog semantics:

```mermaid
graph LR
    subgraph "Continuous"
        ContinuousAssignOp["moore.assign<br/>Continuous assign<br/>assign x = y"]
        DelayedContinuousAssignOp["moore.delayed_assign<br/>With delay<br/>assign #10ns x = y"]
    end
    
    subgraph "Procedural"
        BlockingAssignOp["moore.blocking_assign<br/>Blocking: x = y<br/>Effects visible<br/>immediately"]
        NonBlockingAssignOp["moore.nonblocking_assign<br/>Non-blocking: x <= y<br/>Scheduled for<br/>next time step"]
        DelayedNonBlockingAssignOp["moore.delayed_nonblocking_assign<br/>With delay<br/>x <= #10ns y"]
    end
```

**Sources:** [include/circt/Dialect/Moore/MooreOps.td:374-461]()

### Class Support

Moore includes operations for object-oriented programming features in SystemVerilog:

| Operation | Purpose | Example |
|-----------|---------|---------|
| `moore.class.classdecl` | Class declaration | `class Foo; ... endclass` |
| `moore.class.propertydecl` | Property declaration | `int x;` |
| `moore.class.new` | Object allocation | `obj = new()` |
| `moore.class.property_ref` | Property access | `obj.x` |
| `moore.class.upcast` | Cast to base class | Inheritance |

**Sources:** [include/circt/Dialect/Moore/MooreOps.td:1400-1550]()

---

## SystemVerilog Import (ImportVerilog)

The ImportVerilog frontend converts SystemVerilog source files into Moore dialect operations using the Slang compiler library for parsing and semantic analysis.

### Frontend Architecture

```mermaid
graph TB
    subgraph "Slang_Integration"
        SourceManager["slang::SourceManager"]
        Compilation["slang::ast::Compilation"]
        AST["Slang AST:<br/>InstanceBodySymbol<br/>VariableSymbol<br/>ProceduralBlockSymbol"]
    end
    
    subgraph "Context_State"
        Context["Context class"]
        ValueSymbols["valueSymbols:<br/>ScopedHashTable<br/>Symbol*→Value"]
        ModuleLoweringMap["moduleLowerings:<br/>DenseMap<br/>InstanceBodySymbol*<br/>→ModuleLowering*"]
        FunctionLoweringMap["functionLowerings:<br/>DenseMap<br/>SubroutineSymbol*<br/>→FunctionLowering*"]
        ClassLoweringMap["classLowerings:<br/>DenseMap<br/>ClassType*<br/>→ClassLowering*"]
        LoopStack["loopStack:<br/>SmallVector<LoopFrame>"]
    end
    
    subgraph "Visitor_Pattern"
        BaseVisitor["BaseVisitor<br/>(base class)"]
        RootVisitor["RootVisitor:<br/>PackageSymbol<br/>SubroutineSymbol"]
        PackageVisitor["PackageVisitor:<br/>Package members"]
        ModuleVisitor["ModuleVisitor:<br/>InstanceSymbol<br/>ProceduralBlockSymbol<br/>VariableSymbol"]
        ExprVisitor["ExprVisitor<br/>(lvalue/rvalue)"]
        StmtVisitor["StmtVisitor:<br/>IfStatement<br/>ForLoopStatement<br/>AssignmentExpression"]
    end
    
    Compilation --> AST
    AST --> Context
    Context --> ValueSymbols
    Context --> ModuleLoweringMap
    Context --> FunctionLoweringMap
    Context --> ClassLoweringMap
    
    BaseVisitor --> RootVisitor
    BaseVisitor --> PackageVisitor
    BaseVisitor --> ModuleVisitor
    Context --> ExprVisitor
    Context --> StmtVisitor
```

**Sources:** [lib/Conversion/ImportVerilog/ImportVerilogInternals.h:109-204](), [lib/Conversion/ImportVerilog/Structure.cpp:37-133]()

### Conversion Flow

The conversion process follows a structured flow through different AST node types:

**Phase 1: Structure Conversion** ([lib/Conversion/ImportVerilog/Structure.cpp:136-520]()):
- `RootVisitor::visit(PackageSymbol)` → calls `Context::convertPackage()`
- `Context::convertModuleHeader()` → creates `moore.module` with `hw::ModuleType` ports
- `Context::convertModuleBody()` → invokes `ModuleVisitor` for body members
- `ModuleVisitor::visit(InstanceSymbol)` → creates `moore.instance` with port connections
- `ModuleVisitor::visit(ProceduralBlockSymbol)` → creates `moore.procedure` using `convertProcedureKind()`
- `ModuleVisitor::visit(VariableSymbol)` → creates `moore.variable` or `moore.net` based on symbol kind

**Phase 2: Expression Conversion** ([lib/Conversion/ImportVerilog/Expressions.cpp:159-1580]()):
- `ExprVisitor::visit(NamedValueExpression)` → looks up value in `Context::valueSymbols`, inserts `moore.read`
- `ExprVisitor::visit(ElementSelectExpression)` → creates `moore.extract`, `moore.dyn_extract`, or `moore.string.get`
- `ExprVisitor::visit(RangeSelectExpression)` → uses `getSelectIndex()` helper for dynamic indexing
- `ExprVisitor::visit(BinaryExpression)` → maps to `moore.add`, `moore.and`, `moore.eq`, etc.
- `ExprVisitor::visit(ConversionExpression)` → calls `Context::materializeConversion()`
- `ExprVisitor::visit(ConcatenationExpression)` → creates `moore.concat` (rvalue) or `moore.concat_ref` (lvalue)
- `ExprVisitor::visit(CallExpression)` → handles system tasks like `$display`, `$finish`

**Phase 3: Statement Conversion** ([lib/Conversion/ImportVerilog/Statements.cpp:24-650]()):
- `StmtVisitor::visit(StatementList)` → iterates through statements checking for unreachable code
- `StmtVisitor::visit(BlockStatement)` → processes `begin...end` blocks or fork-join constructs
- `StmtVisitor::visit(ConditionalStatement)` → creates `cf.cond_br` with true/false successor blocks
- `StmtVisitor::visit(CaseStatement)` → generates chain of `moore.case_eq` + `cf.cond_br`
- `StmtVisitor::visit(ForLoopStatement)` → creates check/body/step blocks with `LoopFrame` for break/continue
- `StmtVisitor::visit(ForeachLoopStatement)` → uses `recursiveForeach()` for multi-dimensional iteration
- `StmtVisitor::visit(ExpressionStatement)` → handles assignments via `convertRvalueExpression()` or creates assign ops
- `StmtVisitor::visit(TimedStatement)` → calls `Context::convertTimingControl()` for delay/event control

**Sources:** [lib/Conversion/ImportVerilog/Structure.cpp:136-520](), [lib/Conversion/ImportVerilog/Expressions.cpp:159-1580](), [lib/Conversion/ImportVerilog/Statements.cpp:24-650]()

### Example: Module Conversion

For SystemVerilog input:
```systemverilog
module Counter(input clk, output [7:0] count);
  logic [7:0] count_reg;
  always_ff @(posedge clk) count_reg <= count_reg + 1;
  assign count = count_reg;
endmodule
```

The conversion creates:
1. `moore.module @Counter` with input `clk: !moore.l1` and output `count: !moore.l8`
2. `moore.variable` for `count_reg` 
3. `moore.procedure always_ff` containing the increment logic
4. `moore.assign` for the continuous output assignment

**Sources:** [test/Conversion/ImportVerilog/basic.sv:1-200]()

---

## Lowering to Core Dialects (MooreToCore)

The MooreToCore conversion pass transforms Moore dialect operations into a combination of HW, LLHD, Comb, and other core CIRCT dialects suitable for simulation and synthesis.

### Type Conversion Strategy

```mermaid
graph LR
    subgraph "Moore Types"
        MooreInt["!moore.i32<br/>!moore.l32"]
        MooreRef["!moore.ref<T>"]
        MooreArray["!moore.array<N x T>"]
        MooreStruct["!moore.struct<{...}>"]
        MooreClass["!moore.class<@Foo>"]
    end
    
    subgraph "Core Types"
        MLIRInt["i32<br/>MLIR integer"]
        LLHDRef["!llhd.ref<T><br/>Signal reference"]
        HWArray["!hw.array<N x T>"]
        HWStruct["!hw.struct<{...}>"]
        LLVMPtr["!llvm.ptr<br/>Opaque pointer"]
    end
    
    MooreInt --> MLIRInt
    MooreRef --> LLHDRef
    MooreArray --> HWArray
    MooreStruct --> HWStruct
    MooreClass --> LLVMPtr
```

**Sources:** [lib/Conversion/MooreToCore/MooreToCore.cpp:200-260]()

### Conversion Patterns

The MooreToCore pass uses a pattern-based conversion approach with the following major patterns:

**Structural Conversions:**
- `SVModuleOpConversion`: `moore.module` → `hw.module` ([lib/Conversion/MooreToCore/MooreToCore.cpp:328-358]())
  - Uses `getModulePortInfo()` to convert module signature to `hw::ModulePortInfo`
  - Creates `hw::HWModuleOp::create()` with converted port info
  - Preserves `SymbolTable::getSymbolVisibility()` attributes
  - Calls `rewriter.convertRegionTypes()` then inlines body region

- `OutputOpConversion`: `moore.output` → `hw.output` ([lib/Conversion/MooreToCore/MooreToCore.cpp:360-369]())
  - Simple replacement using `rewriter.replaceOpWithNewOp<hw::OutputOp>()`
  
- `InstanceOpConversion`: `moore.instance` → `hw.instance` ([lib/Conversion/MooreToCore/MooreToCore.cpp:371-393]())
  - Creates `hw::InstanceOp::create()` with input/output name attributes
  - Maps port connections using `getInputs()`, `getInputNamesAttr()`, `getOutputNamesAttr()`
  - Replaces all uses and erases original operation

**Procedural Conversions:**
- `ProcedureOpConversion`: `moore.procedure` → `llhd.process` or `llhd.final` ([lib/Conversion/MooreToCore/MooreToCore.cpp:438-517]())
  - `ProcedureKind::Initial` → `llhd::ProcessOp::create()` with `llhd::HaltOp` terminator
  - `ProcedureKind::Final` → `llhd::FinalOp::create()` with `llhd::HaltOp` terminator
  - `ProcedureKind::Always` → `llhd::ProcessOp` with empty entry block + `cf::BranchOp` loop
  - `ProcedureKind::AlwaysComb`/`AlwaysLatch` → calls `getValuesToObserve()`, creates `llhd::WaitOp` with sensitivity list
  - Converts all `moore.return` ops to `cf::BranchOp` back to entry or wait block

- `WaitEventOpConversion`: `moore.wait_event` → `llhd.wait` with edge detection ([lib/Conversion/MooreToCore/MooreToCore.cpp:519-700]())
  - Creates three blocks: `waitBlock`, `checkBlock`, `resumeBlock` 
  - Clones `wait_event` body to collect "before" values from `moore.detect_event` ops
  - Uses `getValuesToObserve()` helper to find externally-defined signals
  - Creates `llhd::WaitOp` that resumes at `checkBlock` when observed values change
  - Implements `computeTrigger()` lambda for edge detection using `comb::ICmpOp`, `comb::AndOp`, `comb::OrOp`

**Declaration Conversions:**
- `VariableOpConversion`: `moore.variable` → `llhd.sig` ([lib/Conversion/MooreToCore/MooreToCore.cpp:862-901]())
  - Uses `typeConverter->convertType()` to get signal element type
  - Creates zero initializer or converts provided `getInitial()` value
  - Creates `llhd::SigOp` with converted type and init value
  - Replaces variable reference with signal reference
  
- `NetOpConversion`: `moore.net` → `llhd.sig` with optional drive ([lib/Conversion/MooreToCore/MooreToCore.cpp:903-944]())
  - Similar to `VariableOpConversion` but checks for `getAssignment()` attribute
  - If assignment exists, creates `llhd::DrvOp` to drive the signal
  - Uses `llhd::ConstantTimeOp::create()` for zero delay

**Expression Conversions:**
Arithmetic and logical operations map directly to Comb dialect:
- `moore.add` → `comb.add`
- `moore.and` → `comb.and`
- `moore.concat` → `comb.concat`
- `moore.extract` → `comb.extract` or `hw.array_slice`
- Reduction operations use `comb.icmp` with constant comparisons

**Class Conversions:**
Classes are converted to LLVM struct types using a multi-pattern approach:
- `ClassDeclOpConversion`: Creates LLVM identified struct type ([lib/Conversion/MooreToCore/MooreToCore.cpp:842-870]())
  - Calls `resolveClassStructBody()` to recursively resolve class hierarchy
  - Erases original `moore.class.classdecl` operation
  
- `ClassNewOpConversion`: Allocates heap storage via `malloc` ([lib/Conversion/MooreToCore/MooreToCore.cpp:797-840]())
  - Looks up LLVM struct type from `ClassTypeCache`
  - Calls `getOrCreateMalloc()` helper to declare/get `malloc` function ([lib/Conversion/MooreToCore/MooreToCore.cpp:99-115]())
  - Computes allocation size using `DataLayout::getTypeStoreSize()`
  - Creates `LLVM::CallOp` to malloc returning opaque `!llvm.ptr`
  
- `ClassPropertyRefOpConversion`: GEP into struct fields ([lib/Conversion/MooreToCore/MooreToCore.cpp:711-771]())
  - Retrieves field path from `ClassTypeCache::getFieldPath()`
  - Creates `LLVM::GEPOp` with field indices
  - Supports base class property access via inheritance path
  
- `ClassTypeCache`: Maintains struct layout and field paths ([lib/Conversion/MooreToCore/MooreToCore.cpp:53-97]())
  - Nested struct `ClassStructInfo` holds `LLVM::LLVMStructType` and property paths
  - `resolveClassStructBody()` implements base-first layout for single inheritance ([lib/Conversion/MooreToCore/MooreToCore.cpp:124-195]())
  - Base class members get leading `0` index for subobject access

**Sources:** [lib/Conversion/MooreToCore/MooreToCore.cpp:1-3500]()

### Edge Detection Implementation

The `moore.wait_event` with edge-triggered conditions requires special handling. The conversion creates three blocks:

```mermaid
graph TB
    Wait["wait block:<br/>Read 'before' values<br/>llhd.wait observed_signals<br/>→ check"]
    Check["check block:<br/>Read 'after' values<br/>Compute edge triggers<br/>cf.cond_br triggered<br/>→ resume or wait"]
    Resume["resume block:<br/>Continue execution"]
    
    Wait --> Check
    Check -->|No edge| Wait
    Check -->|Edge detected| Resume
```

Edge detection logic for `@(posedge x)`:
1. Read `before` value in wait block
2. Wait for any observed signal change
3. Read `after` value in check block
4. Compute: `trigger = !before && after`
5. Branch to resume if trigger is true

**Sources:** [lib/Conversion/MooreToCore/MooreToCore.cpp:452-654]()

---

## Example Compilation Flow

### Input SystemVerilog
```systemverilog
module Adder(input [7:0] a, b, output [7:0] sum);
  assign sum = a + b;
endmodule
```

### Stage 1: Moore Dialect (after ImportVerilog)
```mlir
moore.module @Adder(
  in %a: !moore.l8,
  in %b: !moore.l8, 
  out sum: !moore.l8
) {
  %0 = moore.read %a : <l8>
  %1 = moore.read %b : <l8>
  %2 = moore.add %0, %1 : l8
  moore.output %2 : !moore.l8
}
```

### Stage 2: Core Dialects (after MooreToCore)
```mlir
hw.module @Adder(
  in %a: i8,
  in %b: i8,
  out sum: i8
) {
  %0 = comb.add %a, %b : i8
  hw.output %0 : i8
}
```

**Sources:** [test/Conversion/ImportVerilog/basic.sv:102-199](), [test/Conversion/MooreToCore/basic.mlir:1-100]()

---

## Testing and Verification

The Moore dialect and ImportVerilog frontend have comprehensive test coverage:

### Test Categories

| Test File | Coverage | Key Tests |
|-----------|----------|-----------|
| [test/Conversion/ImportVerilog/basic.sv]() | Core language features | Modules, variables, nets, assignments, procedures |
| [test/Conversion/ImportVerilog/classes.sv]() | OOP features | Class declarations, inheritance, properties, methods |
| [test/Conversion/ImportVerilog/builtins.sv]() | System tasks | `$display`, `$finish`, `$stop`, formatting |
| [test/Conversion/ImportVerilog/errors.sv]() | Error reporting | Unsupported constructs, type errors |
| [test/Conversion/MooreToCore/basic.mlir]() | Lowering correctness | Moore→Core conversions |
| [test/Dialect/Moore/basic.mlir]() | Dialect verification | Operation syntax, semantics |
| [test/Dialect/Moore/canonicalizers.mlir]() | Optimizations | Constant folding, pattern rewrites |

**Sources:** [test/Conversion/ImportVerilog/basic.sv:1-2000](), [test/Conversion/MooreToCore/basic.mlir:1-1000](), [test/Dialect/Moore/basic.mlir:1-500]()

---

## Integration with CIRCT Pipeline

The Moore dialect integrates into the CIRCT compilation flow at the frontend stage:

```mermaid
graph LR
    SV[".sv Files"] -->|circt-translate<br/>--import-verilog| Moore["Moore<br/>Dialect"]
    Moore -->|--convert-moore-to-core| Core["HW/LLHD/Comb<br/>Dialects"]
    Core -->|Further passes| Export["Verilog<br/>Export"]
    
    Moore -->|circt-opt<br/>--canonicalize| MooreOpt["Optimized<br/>Moore"]
    MooreOpt --> Core
```

Key tools:
- `circt-translate --import-verilog`: Invokes ImportVerilog frontend
- `circt-opt --convert-moore-to-core`: Runs MooreToCore lowering
- `circt-verilog --ir-moore`: Round-trip test through Moore

**Sources:** [test/Conversion/ImportVerilog/basic.sv:1-3](), [test/Conversion/MooreToCore/basic.mlir:1-2]()

---

## Implementation Details

### Class Type Lowering

Classes require special handling due to SystemVerilog's single inheritance model:

**ClassTypeCache Structure** ([lib/Conversion/MooreToCore/MooreToCore.cpp:52-96]()):
- Maintains mapping from class symbol to LLVM struct type
- Stores GEP paths for property access
- Handles base-first (prefix) layout for inheritance

**Memory Allocation** ([lib/Conversion/MooreToCore/MooreToCore.cpp:98-114]()):
- Classes allocated on heap via `malloc`
- Size computed using `DataLayout::getTypeSize`
- Returns opaque `!llvm.ptr`

**Property Access** ([lib/Conversion/MooreToCore/MooreToCore.cpp:711-771]()):
- GEP chain follows inheritance hierarchy
- Derived properties start after base subobject
- Upcasting is no-op in opaque pointer mode

**Sources:** [lib/Conversion/MooreToCore/MooreToCore.cpp:52-860]()

### Shift Operation Width Adjustment

Shift operations require careful width handling ([lib/Conversion/MooreToCore/MooreToCore.cpp:204-230]()):

The `adjustIntegerWidth` function ensures shift amounts fit the target width:
1. If shift is too narrow → zero-extend
2. If shift is too wide:
   - Check high bits are zero
   - If zero: extract low bits
   - If non-zero: return max value (saturate)

This prevents undefined behavior from oversized shifts while matching SystemVerilog semantics.

**Sources:** [lib/Conversion/MooreToCore/MooreToCore.cpp:204-230]()

---

# Page: Calyx Dialect for Hardware Accelerators

# SCF to Calyx Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Dialect/Calyx/Calyx.td](include/circt/Dialect/Calyx/Calyx.td)
- [include/circt/Dialect/Calyx/CalyxControl.td](include/circt/Dialect/Calyx/CalyxControl.td)
- [include/circt/Dialect/Calyx/CalyxHelpers.h](include/circt/Dialect/Calyx/CalyxHelpers.h)
- [include/circt/Dialect/Calyx/CalyxInterfaces.td](include/circt/Dialect/Calyx/CalyxInterfaces.td)
- [include/circt/Dialect/Calyx/CalyxLoweringUtils.h](include/circt/Dialect/Calyx/CalyxLoweringUtils.h)
- [include/circt/Dialect/Calyx/CalyxOps.h](include/circt/Dialect/Calyx/CalyxOps.h)
- [include/circt/Dialect/Calyx/CalyxPrimitives.td](include/circt/Dialect/Calyx/CalyxPrimitives.td)
- [include/circt/Dialect/Calyx/CalyxStructure.td](include/circt/Dialect/Calyx/CalyxStructure.td)
- [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp](lib/Conversion/SCFToCalyx/SCFToCalyx.cpp)
- [lib/Dialect/Calyx/CalyxOps.cpp](lib/Dialect/Calyx/CalyxOps.cpp)
- [lib/Dialect/Calyx/Export/CalyxEmitter.cpp](lib/Dialect/Calyx/Export/CalyxEmitter.cpp)
- [lib/Dialect/Calyx/Transforms/CalyxHelpers.cpp](lib/Dialect/Calyx/Transforms/CalyxHelpers.cpp)
- [lib/Dialect/Calyx/Transforms/CalyxLoweringUtils.cpp](lib/Dialect/Calyx/Transforms/CalyxLoweringUtils.cpp)
- [lib/Dialect/Calyx/Transforms/CompileControl.cpp](lib/Dialect/Calyx/Transforms/CompileControl.cpp)
- [test/Conversion/SCFToCalyx/convert_controlflow.mlir](test/Conversion/SCFToCalyx/convert_controlflow.mlir)
- [test/Conversion/SCFToCalyx/convert_memory.mlir](test/Conversion/SCFToCalyx/convert_memory.mlir)
- [test/Conversion/SCFToCalyx/convert_simple.mlir](test/Conversion/SCFToCalyx/convert_simple.mlir)
- [test/Conversion/SCFToCalyx/errors.mlir](test/Conversion/SCFToCalyx/errors.mlir)
- [test/Dialect/Calyx/canonicalization.mlir](test/Dialect/Calyx/canonicalization.mlir)
- [test/Dialect/Calyx/compile-control.mlir](test/Dialect/Calyx/compile-control.mlir)
- [test/Dialect/Calyx/emit.mlir](test/Dialect/Calyx/emit.mlir)
- [test/Dialect/Calyx/errors.mlir](test/Dialect/Calyx/errors.mlir)
- [test/Dialect/Calyx/go-insertion.mlir](test/Dialect/Calyx/go-insertion.mlir)
- [test/Dialect/Calyx/remove-groups.mlir](test/Dialect/Calyx/remove-groups.mlir)
- [test/Dialect/Calyx/round-trip.mlir](test/Dialect/Calyx/round-trip.mlir)

</details>



This document describes the CIRCT system for converting from the Structured Control Flow (SCF) dialect to the Calyx hardware dialect. This conversion transforms high-level control structures like loops and conditionals into hardware components, wiring, and control schedules that can be further processed by the Calyx ecosystem.

## Overview

The SCF to Calyx conversion system transforms MLIR programs written using the SCF dialect (which provides structured control flow operations) into equivalent Calyx hardware descriptions. This enables generating hardware designs from high-level structured programming constructs.

The system focuses on these primary conversions:
- SCF operations (if, while, for, parallel) → Calyx control structures
- Arithmetic operations → Calyx primitive components
- Memory operations → Calyx memory components
- Functions → Calyx components

## Architecture Overview

The SCF to Calyx conversion follows a pattern-based approach using MLIR's rewriting infrastructure. The system consists of specialized state tracking classes that maintain conversion context and patterns that transform operations.

```mermaid
flowchart TD
    subgraph "Conversion System"
        SCFToCalyxPass["SCFToCalyx Pass"] --> ComponentLoweringState
        ComponentLoweringState --> LoopInterfaces["Loop State Interfaces"]
        ComponentLoweringState --> IfInterface["If State Interface"]
        ComponentLoweringState --> SeqInterface["Sequential Op Interface"]
        ComponentLoweringState --> Scheduler["Scheduler Interface"]
        
        SCFToCalyxPass --> BuildOpGroups["BuildOpGroups Pattern"]
        BuildOpGroups --> OpConverters["Operation Converters"]
        
        OpConverters --> ArithConverters["Arithmetic Converters"]
        OpConverters --> CtrlFlowConverters["Control Flow Converters"]
        OpConverters --> LoopConverters["Loop Converters"]
        OpConverters --> MemConverters["Memory Converters"]
        
        LoopConverters --> ScfWhileAdapter["ScfWhileOp Adapter"]
        LoopConverters --> ScfForAdapter["ScfForOp Adapter"]
        LoopConverters --> ScfParallelAdapter["ScfParallelOp Adapter"]
    end
    
    subgraph "Output Constructs"
        ArithConverters --> CalyxPrimitives["Calyx Primitives"]
        CtrlFlowConverters --> CalyxControl["Calyx Control"]
        LoopConverters --> CalyxControl
        MemConverters --> CalyxMemory["Calyx Memory"]
        
        CalyxPrimitives --> CalyxComponent["Calyx Component"]
        CalyxControl --> CalyxComponent
        CalyxMemory --> CalyxComponent
    end
```

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:51-137](), [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:296-307]()

## Conversion Process

The conversion process follows these steps:

1. **Entry Point Identification**: The pass identifies the function to convert as either explicitly specified or the only function in the module.

2. **Function to Component Conversion**: The SCF function is converted to a Calyx component with ports derived from function arguments and results.

3. **Operation Conversion**: Each operation in the function is matched and converted to appropriate Calyx constructs through the `BuildOpGroups` pattern.

4. **Component Scheduling**: The system schedules operations within blocks, maintaining execution order through Calyx control structures.

5. **Wire and Control Generation**: The conversion creates both structural (wires) and scheduling (control) sections of the Calyx component.

```mermaid
flowchart TD
    SCFInput["SCF Input IR"] --> FuncToComp["Convert Function to Component"]
    FuncToComp --> OpConversion["Convert Individual Operations"]
    OpConversion --> WireGen["Generate Wires Section"]
    OpConversion --> ControlGen["Generate Control Section"]
    WireGen --> CalyxOutput["Calyx Output IR"]
    ControlGen --> CalyxOutput
    
    subgraph "Operation Conversion Process"
        direction TB
        ArithOp["Arithmetic Op"] --> LibraryOp["Calyx Library Op"]
        IfOp["scf.if"] --> CalyxIf["calyx.if"]
        WhileOp["scf.while"] --> CalyxWhile["calyx.while"]
        ForOp["scf.for"] --> CalyxRepeat["calyx.repeat/while"]
        MemOp["Memory Op"] --> CalyxMem["Calyx Memory Op"]
    end
```

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:330-395]()

## Key Components

### ComponentLoweringState

The central class for maintaining conversion state, inheriting from multiple interfaces to handle different aspects of the conversion:

```mermaid
classDiagram
    class ComponentLoweringState {
        +getComponentOp() : ComponentOp
        +addBlockArgReg(Block*, RegisterOp, unsigned)
        +getBlockArgRegs(Block*) : Map
        +getUniqueName(StringRef) : String
        +registerEvaluatingGroup(Value, GroupInterface)
        +registerMemoryInterface(Value, MemoryInterface)
    }
    
    ComponentLoweringState --|> ComponentLoweringStateInterface
    ComponentLoweringState --|> WhileLoopLoweringStateInterface
    ComponentLoweringState --|> ForLoopLoweringStateInterface
    ComponentLoweringState --|> IfLoweringStateInterface
    ComponentLoweringState --|> SeqOpLoweringStateInterface
    ComponentLoweringState --|> SchedulerInterface
    
    class SchedulerInterface {
        +addBlockScheduleable(Block*, Scheduleable)
        +getBlockScheduleables(Block*) : Vector
    }
    
    class IfLoweringStateInterface {
        +setCondReg(IfOp, RegisterOp)
        +getCondReg(IfOp) : RegisterOp
        +setThenGroup(IfOp, GroupOp)
        +getThenGroup(IfOp) : GroupOp
        +setElseGroup(IfOp, GroupOp)
        +getElseGroup(IfOp) : GroupOp
    }
```

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:302-311](), [include/circt/Dialect/Calyx/CalyxLoweringUtils.h:236-258]()

### BuildOpGroups

The main pattern for converting operations to Calyx constructs. It works by:

1. Walking through operations in the SCF function
2. Matching and converting each operation type
3. Building appropriate Calyx primitives, groups, and control structures

This pattern handles the bulk of the conversion work, with specialized methods for different operation types.

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:319-765]()

### SCF Interface Adapters

These adapters provide common interfaces for different SCF operations:

1. **ScfWhileOp**: Adapts SCF while loops to the `WhileOpInterface`
   - Implements methods to access condition and body blocks
   - Provides iteration argument management
   - Handles condition value extraction

2. **ScfForOp**: Adapts SCF for loops to the `RepeatOpInterface`
   - Provides body access methods
   - Computes trip count when possible
   - Handles iteration argument management

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:63-102]()

## Conversion Patterns

### Arithmetic Operations

Arithmetic operations are converted to Calyx primitive library operations:

| SCF Operation | Calyx Equivalent |
|---------------|------------------|
| `arith.addi`  | `calyx.std_add`  |
| `arith.subi`  | `calyx.std_sub`  |
| `arith.muli`  | `calyx.std_mult_pipe` |
| `arith.divui` | `calyx.std_divu_pipe` |
| `arith.cmpi`  | `calyx.std_eq/neq/lt/gt` |

Combinational operations are mapped to Calyx combinational groups, while sequential operations (like multiplication) map to groups with registers to store results.

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:406-430](), [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:597-665]()

### Control Flow Conversion

Control flow operations are converted to equivalent Calyx control structures:

#### `scf.if` to `calyx.if`

The `scf.if` operation is converted to a Calyx if-else control structure with:
- A combinational group for the condition
- Groups for the then and else bodies
- Register assignments for passing values

```mermaid
flowchart TD
    SCFIf["scf.if %cond {
        // then body
    } else {
        // else body
    }"] --> CalyxCond["calyx.comb_group @cond {
        // compute condition
    }"]
    
    SCFIf --> CalyxIf["calyx.if %cond with @cond {
        // converted then body
    } else {
        // converted else body
    }"]
```

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:441-442]()

#### `scf.while` to `calyx.while`

While loops are converted with:
- Groups for initializing iteration arguments
- A combinational group for the condition
- Groups for the loop body
- Register assignments for iteration variables

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:440]()

#### `scf.for` to `calyx.while` or `calyx.repeat`

For loops are converted to either:
- `calyx.repeat` when the loop bound is constant
- `calyx.while` when the bound is dynamic

The conversion includes managing the iteration counter through registers and groups.

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:440]()

### Memory Operations

Memory operations are converted to Calyx memory components and operations:

| SCF Operation | Calyx Equivalent |
|---------------|------------------|
| `memref.alloc` | `calyx.memory` |
| `memref.load` | Group with memory read |
| `memref.store` | Group with memory write |

The conversion handles both internal and external memories, creating appropriate Calyx memory interfaces.

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:433-435](), [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:766-856]()

## Example Conversions

### Simple Arithmetic

**Input (SCF)**:
```mlir
func.func @main(%a0 : i32, %a1 : i32) -> i32 {
  %0 = arith.addi %a0, %a1 : i32
  %1 = arith.shli %0, %a0 : i32
  %2 = arith.subi %1, %0 : i32
  return %2 : i32
}
```

**Output (Calyx)**:
```mlir
calyx.component @main(%in0: i32, %in1: i32, %clk: i1 {clk}, %reset: i1 {reset}, %go: i1 {go}) -> (%out0: i32, %done: i1 {done}) {
  %true = hw.constant true
  %std_sub_0.left, %std_sub_0.right, %std_sub_0.out = calyx.std_sub @std_sub_0 : i32, i32, i32
  %std_lsh_0.left, %std_lsh_0.right, %std_lsh_0.out = calyx.std_lsh @std_lsh_0 : i32, i32, i32
  %std_add_0.left, %std_add_0.right, %std_add_0.out = calyx.std_add @std_add_0 : i32, i32, i32
  %ret_arg0_reg.in, %ret_arg0_reg.write_en, %ret_arg0_reg.clk, %ret_arg0_reg.reset, %ret_arg0_reg.out, %ret_arg0_reg.done = calyx.register @ret_arg0_reg : i32, i1, i1, i1, i32, i1
  
  calyx.wires {
    calyx.assign %out0 = %ret_arg0_reg.out : i32
    calyx.group @ret_assign_0 {
      calyx.assign %ret_arg0_reg.in = %std_sub_0.out : i32
      calyx.assign %ret_arg0_reg.write_en = %true : i1
      calyx.assign %std_sub_0.left = %std_lsh_0.out : i32
      calyx.assign %std_lsh_0.left = %std_add_0.out : i32
      calyx.assign %std_add_0.left = %in0 : i32
      calyx.assign %std_add_0.right = %in1 : i32
      calyx.assign %std_lsh_0.right = %in0 : i32
      calyx.assign %std_sub_0.right = %std_add_0.out : i32
      calyx.group_done %ret_arg0_reg.done : i1
    }
  }
  
  calyx.control {
    calyx.seq {
      calyx.enable @ret_assign_0
    }
  }
}
```

Sources: [test/Conversion/SCFToCalyx/convert_simple.mlir:3-33]()

### Conditional Branching

**Input (SCF)**:
```mlir
func.func @main(%in0: i32, %in1: i32) -> i32 {
  %0 = arith.cmpi slt, %in0, %in1 : i32
  %1 = scf.if %0 -> i32 {
    scf.yield %in0 : i32
  } else {
    scf.yield %in1 : i32
  }
  return %1 : i32
}
```

**Output (Calyx)**:
```mlir
calyx.component @main(%in0: i32, %in1: i32, %clk: i1 {clk}, %reset: i1 {reset}, %go: i1 {go}) -> (%out0: i32, %done: i1 {done}) {
  %true = hw.constant true
  %std_slt_0.left, %std_slt_0.right, %std_slt_0.out = calyx.std_slt @std_slt_0 : i32, i32, i1
  %ret_arg0_reg.in, %ret_arg0_reg.write_en, %ret_arg0_reg.clk, %ret_arg0_reg.reset, %ret_arg0_reg.out, %ret_arg0_reg.done = calyx.register @ret_arg0_reg : i32, i1, i1, i1, i32, i1
  %bb3_arg0_reg.in, %bb3_arg0_reg.write_en, %bb3_arg0_reg.clk, %bb3_arg0_reg.reset, %bb3_arg0_reg.out, %bb3_arg0_reg.done = calyx.register @bb3_arg0_reg : i32, i1, i1, i1, i32, i1
  
  calyx.wires {
    calyx.assign %out0 = %ret_arg0_reg.out : i32
    calyx.comb_group @bb0_0 {
      calyx.assign %std_slt_0.left = %in0 : i32
      calyx.assign %std_slt_0.right = %in1 : i32
    }
    calyx.group @bb1_to_bb3 {
      calyx.assign %bb3_arg0_reg.in = %in0 : i32
      calyx.assign %bb3_arg0_reg.write_en = %true : i1
      calyx.group_done %bb3_arg0_reg.done : i1
    }
    calyx.group @bb2_to_bb3 {
      calyx.assign %bb3_arg0_reg.in = %in1 : i32
      calyx.assign %bb3_arg0_reg.write_en = %true : i1
      calyx.group_done %bb3_arg0_reg.done : i1
    }
    calyx.group @ret_assign_0 {
      calyx.assign %ret_arg0_reg.in = %bb3_arg0_reg.out : i32
      calyx.assign %ret_arg0_reg.write_en = %true : i1
      calyx.group_done %ret_arg0_reg.done : i1
    }
  }
  
  calyx.control {
    calyx.seq {
      calyx.if %std_slt_0.out with @bb0_0 {
        calyx.seq {
          calyx.enable @bb1_to_bb3
        }
      } else {
        calyx.seq {
          calyx.enable @bb2_to_bb3
        }
      }
      calyx.enable @ret_assign_0
    }
  }
}
```

Sources: [test/Conversion/SCFToCalyx/convert_controlflow.mlir:3-40]()

### Loop Operations

**Input (SCF)**:
```mlir
func.func @main(%lb : i32, %ub : i32) -> i32 {
  %c1 = arith.constant 1 : i32
  %init = arith.constant 0 : i32
  %result = scf.while (%arg0 = %lb, %arg1 = %init) : (i32, i32) -> (i32, i32) {
    %cond = arith.cmpi slt, %arg0, %ub : i32
    scf.condition(%cond) %arg0, %arg1 : i32, i32
  } do {
  ^bb0(%arg0: i32, %arg1: i32):
    %next = arith.addi %arg0, %c1 : i32
    %sum = arith.addi %arg1, %arg0 : i32
    scf.yield %next, %sum : i32, i32
  }
  return %result#1 : i32
}
```

**Output (Calyx)**:
Converts to a `calyx.while` with initialization groups, condition groups, and body groups that handle iteration variables through registers.

Sources: [test/Conversion/SCFToCalyx/convert_controlflow.mlir:211-280]()

## Usage

### Command-Line Options

The SCF to Calyx conversion pass is invoked with `--lower-scf-to-calyx`:

```bash
circt-opt --lower-scf-to-calyx <input.mlir>
```

Options:
- `--lower-scf-to-calyx="top-level-function=<name>"`: Specify the function to convert
- `--lower-scf-to-calyx="write-json=<filename>"`: Generate a JSON file with external memory information

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:322-325]()

### Common Patterns and Idioms

1. **Register-based Communication**: Values are passed between groups using registers
2. **Combinational vs. Sequential Groups**: Combinational operations use `comb_group`, sequential ones use `group`
3. **Group-done Signaling**: Groups signal completion using `calyx.group_done`
4. **Control Scheduling**: Sequential operations are scheduled using `calyx.seq` and parallel ones with `calyx.par`

## Limitations

1. Loops must be structured as `scf` operations (not arbitrary CFG backedges)
2. Memory operations currently support up to two dimensions
3. Recursion is not supported
4. Dynamic control flow that cannot be represented with Calyx control structures is not supported

Sources: [test/Conversion/SCFToCalyx/errors.mlir:15-22]()

## Implementation Details

The implementation of SCF to Calyx conversion is primarily located in:
- [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp]()

Key supporting libraries include:
- [lib/Dialect/Calyx/CalyxHelpers.cpp]()
- [lib/Dialect/Calyx/CalyxLoweringUtils.cpp]()

The pass is registered in the CIRCT conversion passes infrastructure and can be used as part of larger compilation pipelines.

Sources: [lib/Conversion/SCFToCalyx/SCFToCalyx.cpp:43-46]()