<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/circt · page 1 CIRCT Overview · fetched 2026-11-19 -->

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

