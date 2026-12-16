<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/circt · page 8 Alternative Frontends and Backends · fetched 2026-11-19 -->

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

