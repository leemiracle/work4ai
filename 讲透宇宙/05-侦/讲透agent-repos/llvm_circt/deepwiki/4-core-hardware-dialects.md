<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/circt · page 4 Core Hardware Dialects · fetched 2026-11-19 -->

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

