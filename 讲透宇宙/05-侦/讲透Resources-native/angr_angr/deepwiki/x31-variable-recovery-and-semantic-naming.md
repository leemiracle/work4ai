<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Variable Recovery and Semantic Naming · fetched 2026-11-16 -->

# Variable Recovery and Semantic Naming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/edits/cache.py](angr/analyses/decompiler/edits/cache.py)
- [angr/analyses/decompiler/edits/ops.py](angr/analyses/decompiler/edits/ops.py)
- [angr/analyses/decompiler/semantic_naming/__init__.py](angr/analyses/decompiler/semantic_naming/__init__.py)
- [angr/analyses/decompiler/semantic_naming/array_index_naming.py](angr/analyses/decompiler/semantic_naming/array_index_naming.py)
- [angr/analyses/decompiler/semantic_naming/boolean_naming.py](angr/analyses/decompiler/semantic_naming/boolean_naming.py)
- [angr/analyses/decompiler/semantic_naming/call_result_naming.py](angr/analyses/decompiler/semantic_naming/call_result_naming.py)
- [angr/analyses/decompiler/semantic_naming/naming_base.py](angr/analyses/decompiler/semantic_naming/naming_base.py)
- [angr/analyses/decompiler/semantic_naming/orchestrator.py](angr/analyses/decompiler/semantic_naming/orchestrator.py)
- [angr/analyses/decompiler/semantic_naming/pointer_naming.py](angr/analyses/decompiler/semantic_naming/pointer_naming.py)
- [angr/analyses/decompiler/semantic_naming/size_naming.py](angr/analyses/decompiler/semantic_naming/size_naming.py)
- [angr/analyses/typehoon/_typehash.py](angr/analyses/typehoon/_typehash.py)
- [angr/analyses/typehoon/simple_solver.py](angr/analyses/typehoon/simple_solver.py)
- [angr/analyses/typehoon/translator.py](angr/analyses/typehoon/translator.py)
- [angr/analyses/typehoon/typeconsts.py](angr/analyses/typehoon/typeconsts.py)
- [angr/analyses/typehoon/typehoon.py](angr/analyses/typehoon/typehoon.py)
- [angr/analyses/typehoon/typevars.py](angr/analyses/typehoon/typevars.py)
- [angr/analyses/typehoon/variance.py](angr/analyses/typehoon/variance.py)
- [angr/analyses/variable_recovery/engine_ail.py](angr/analyses/variable_recovery/engine_ail.py)
- [angr/analyses/variable_recovery/engine_base.py](angr/analyses/variable_recovery/engine_base.py)
- [angr/analyses/variable_recovery/variable_recovery.py](angr/analyses/variable_recovery/variable_recovery.py)
- [angr/analyses/variable_recovery/variable_recovery_base.py](angr/analyses/variable_recovery/variable_recovery_base.py)
- [angr/analyses/variable_recovery/variable_recovery_fast.py](angr/analyses/variable_recovery/variable_recovery_fast.py)
- [angr/knowledge_plugins/variables/variable_manager.py](angr/knowledge_plugins/variables/variable_manager.py)
- [angr/protos/variables.proto](angr/protos/variables.proto)
- [angr/rust/optimization_passes/rust_calling_convention.py](angr/rust/optimization_passes/rust_calling_convention.py)
- [angr/sim_variable.py](angr/sim_variable.py)
- [tests/analyses/decompiler/test_edits.py](tests/analyses/decompiler/test_edits.py)
- [tests/analyses/decompiler/test_semvar_naming.py](tests/analyses/decompiler/test_semvar_naming.py)
- [tests/analyses/test_typehoon.py](tests/analyses/test_typehoon.py)
- [tests/serialization/test_serialization.py](tests/serialization/test_serialization.py)

</details>



## Overview

Variable Recovery is the stage in angr's decompilation pipeline that transforms the SSA-form virtual variables (VVars) in an AIL graph into properly typed, named program variables suitable for pseudocode generation. This process identifies which virtual variables represent the same program variable across the function, infers their types using a constraint-based system, and assigns them semantic names.

The primary implementation resides in `VariableRecoveryFast`, which performs a data-flow analysis to track variable usage and generate type constraints.

**Sources:** [angr/analyses/variable_recovery/variable_recovery_fast.py:41-81](), [angr/analyses/variable_recovery/variable_recovery_base.py:89-115]()

## Core Architecture

Variable recovery is built on a forward analysis framework that iterates over AIL or VEX blocks to recover variable definitions and locations.

### Variable Recovery Components

```mermaid
graph TD
    subgraph "Analysis Engines"
        VRFast["VariableRecoveryFast<br/>(Main Analysis)"]
        VEXEngine["SimEngineVRVEX<br/>(VEX IR Support)"]
        AILEngine["SimEngineVRAIL<br/>(AIL Support)"]
    end

    subgraph "Data Model"
        VRState["VariableRecoveryFastState<br/>Abstract State"]
        RegRegion["KeyedRegion<br/>(Registers)"]
        StackRegion["KeyedRegion<br/>(Stack)"]
        GlobalRegion["KeyedRegion<br/>(Globals)"]
    end

    subgraph "Type Inference"
        Typehoon["Typehoon Analysis<br/>(Constraint Solver)"]
        SimpleSolver["SimpleSolver<br/>(Type Lattice)"]
        Translator["TypeTranslator<br/>(SimType <-> TypeConstant)"]
    end

    VRFast --> VRState
    VRState --> RegRegion
    VRState --> StackRegion
    VRState --> GlobalRegion
    VRFast --> AILEngine
    VRFast --> VEXEngine
    VRFast --> Typehoon
    Typehoon --> SimpleSolver
    Typehoon --> Translator
```

**Sources:** [angr/analyses/variable_recovery/variable_recovery_fast.py:41-81](), [angr/analyses/variable_recovery/engine_ail.py:28-34](), [angr/analyses/typehoon/typehoon.py:23-49]()

## Variable Identification and Unification

The analysis identifies variables by tracking their storage locations (registers, stack offsets, or memory addresses). 

### SimVariable Hierarchy
Angr uses different `SimVariable` subclasses to represent recovered variables:

| Class | Location | Attributes |
|-------|----------|------------|
| `SimRegisterVariable` | CPU Registers | `reg` (offset), `size` |
| `SimStackVariable` | Function Stack | `offset` (relative to SP/BP), `size` |
| `SimMemoryVariable` | Global Memory | `addr` (absolute address), `size` |
| `SimConstantVariable` | Immediate Values | `value` |

**Sources:** [angr/sim_variable.py:18-243](), [angr/knowledge_plugins/variables/variable_manager.py:197-208]()

### The Variable Manager
The `VariableManagerInternal` class maintains the mapping between code locations and the variables accessed at those points. It stores `SimVariable` objects, their types, and access information.

```mermaid
graph TD
    subgraph "VariableManagerInternal"
        UnifiedVars["_unified_variables<br/>(Set of SimVariables)"]
        VarMap["_variables_to_unified_variables<br/>(Mapping)"]
        AccessMap["_variable_accesses<br/>(Usage Tracking)"]
        TypeMap["variable_to_types<br/>(Inferred SimTypes)"]
        ArrayLengthExprs["array_length_exprs<br/>(VLA dimension expressions)"]
    end

    VVar["AIL VirtualVariable"] --> UnifiedVars
    UnifiedVars --> VarMap
    VarMap --> AccessMap
    AccessMap --> TypeMap
    TypeMap --> ArrayLengthExprs
```

**Sources:** [angr/knowledge_plugins/variables/variable_manager.py:82-145]()

## Type Inference with Typehoon

Type inference is treated as a constraint satisfaction problem. As the `SimEngineVRAIL` or `SimEngineVRVEX` traverses the code, it generates `TypeConstraint` objects. These constraints are then solved by the `Typehoon` analysis using a `SimpleSolver`.

### Constraint Generation Logic
- **Assignments:** `Subtype(src_typevar, dst_typevar)` is generated when an assignment occurs, indicating that the source type must be a subtype of the destination type. [angr/analyses/variable_recovery/engine_ail.py:127-131]()
- **Loads:** `Load(ptr_typevar, result_typevar, offset)` is generated when data is loaded from a pointer, relating the pointer's base type to the loaded value's type. [angr/analyses/typehoon/typevars.py:66-67]()
- **Stores:** `Store(ptr_typevar, value_typevar, offset)` is generated when data is stored to a pointer, relating the pointer's base type to the stored value's type. [angr/analyses/typehoon/typevars.py:67-68]()
- **Function Calls:** Constraints are generated for arguments based on the function's `SimCC` and `SimTypeFunction` to propagate types across function boundaries. [angr/analyses/variable_recovery/engine_ail.py:175-177]()

### Type Lattice
Typehoon uses a lattice to resolve types, defined in `simple_solver.py`. This lattice defines the subtype relationships between various `TypeConstant` objects.

```mermaid
graph TD
    Top["TopType (TOP)"]
    Int["Int (intbase)"]
    Float["Float (floatbase)"]
    Ptr["Pointer (ptr64/ptr32)"]
    Struct["Struct"]
    Array["Array"]
    Enum["Enum"]
    Fd["Fd"]
    RustEnum["RustEnum"]
    Bot["BottomType (BOT)"]

    Top --> Int
    Top --> Float

    Int --> Int512["Int512"]
    Int --> Int256["Int256"]
    Int --> Int128["Int128"]
    Int --> Int64["Int64"]
    Int --> Int32["Int32"]
    Int --> Int16["Int16"]
    Int --> Int8["Int8"]

    Int8 --> SInt8["SInt8"]
    Int8 --> UInt8["UInt8"]
    Int16 --> SInt16["SInt16"]
    Int16 --> UInt16["UInt16"]
    Int32 --> SInt32["SInt32"]
    Int32 --> UInt32["UInt32"]
    Int32 --> Enum
    Int32 --> Fd
    Int64 --> SInt64["SInt64"]
    Int64 --> UInt64["UInt64"]
    Int64 --> Ptr64["Pointer64"]

    Float --> Float32["Float32"]
    Float --> Float64["Float64"]

    Ptr64 --> Bot
    Ptr32["Pointer32"] --> Bot
    Int512 --> Bot
    Int256 --> Bot
    Int128 --> Bot
    SInt8 --> Bot
    UInt8 --> Bot
    SInt16 --> Bot
    UInt16 --> Bot
    SInt32 --> Bot
    UInt32 --> Bot
    SInt64 --> Bot
    UInt64 --> Bot
    Enum --> Bot
    Fd --> Bot
    Float32 --> Bot
    Float64 --> Bot
    Struct --> Bot
    Array --> Bot
    RustEnum --> Bot
```

**Sources:** [angr/analyses/typehoon/simple_solver.py:109-144](), [angr/analyses/typehoon/typeconsts.py:74-280]()

## Implementation Details

### Abstract State Management
The `VariableRecoveryFastState` manages the state of the analysis at any given program point. It performs a merge operation at control-flow join points, which is where **Phi variables** are identified and unified. The `merge` method in `VariableRecoveryFastState` creates `Equivalence` constraints for phi variables, ensuring that all merged variables are assigned the same type.

```python
# Merge logic in VariableRecoveryFastState
def merge(self, others, successor=None):
    # ...
    # add subtype constraints for all replacements
    for v0, v1 in self.phi_variables.items():
        # v0 will be replaced by v1
        if not typevars.has_type_variable_for(v1):
            typevars.add_type_variable(v1, self.tv_manager.new_tv())
        if not typevars.has_type_variable_for(v0):
            typevars.add_type_variable(v0, self.tv_manager.new_tv())
        # Assuming v2 = phi(v0, v1), then we know that v0_typevar == v1_typevar == v2_typevar
        # However, it's possible that neither v0 nor v1 will ever be used in future blocks, which not only makes
        # this phi function useless, but also leads to the incorrect assumption that v1_typevar == v2_typevar.
    # ...
```

**Sources:** [angr/analyses/variable_recovery/variable_recovery_fast.py:109-181]()

### Engine Logic: AIL Handling
The `SimEngineVRAIL` processes AIL statements to update variable definitions and generate type constraints.

| AIL Statement | Handler Function | Action |
|---------------|------------------|--------|
| `Assignment` | `_handle_stmt_Assignment` | Updates register/stack regions, creates type constraints for the assigned value and destination. If the destination is a `VirtualVariable` and the source is a `Phi` expression, it tracks phi variable relationships. [angr/analyses/variable_recovery/engine_ail.py:69-119]() |
| `WeakAssignment` | `_handle_stmt_WeakAssignment` | Creates a `Subtype` constraint between the source and destination type variables. [angr/analyses/variable_recovery/engine_ail.py:127-131]() |
| `Store` | `_handle_stmt_Store` | Tracks memory writes and generates `Store` type constraints for the address and data. [angr/analyses/variable_recovery/engine_ail.py:151-155]() |
| `Call` | `_handle_expr_Call` | Processes arguments and return values using calling conventions, generating `FuncIn` and `FuncOut` type constraints. [angr/analyses/variable_recovery/engine_ail.py:175-177]() |

**Sources:** [angr/analyses/variable_recovery/engine_ail.py:69-177]()

### Type Translation
The `TypeTranslator` bridges the gap between the abstract `TypeConstant` objects used by the solver and the `SimType` objects used by the rest of angr.

- `tc2simtype(tc)`: Converts a `TypeConstant` (e.g., `Int64`) to a `SimType` (e.g., `SimTypeLongLong`). [angr/analyses/typehoon/translator.py:126-128]()
- `simtype2tc(simtype)`: Lifts a `SimType` into the Typehoon domain. [angr/analyses/typehoon/translator.py:141-142]()

The translator handles various `TypeConstant` types, including `Pointer`, `Array`, and `Struct`, recursively translating their base types or fields. For `Struct` types, it can generate new struct names if not already known. [angr/analyses/typehoon/translator.py:164-192]()

### Semantic Naming Orchestrator

After variable recovery and type inference, the `SemanticNamingOrchestrator` applies a series of naming passes to assign meaningful names to variables. This orchestrator is part of the `Clinic` analysis.

```mermaid
graph TD
    A[Decompilation Pipeline] --> B(Clinic Analysis)
    B --> C(SemanticNamingOrchestrator)
    C --> D1(CallResultNaming)
    C --> D2(PointerNaming)
    C --> D3(ArrayIndexNaming)
    C --> D4(BooleanNaming)
    C --> D5(SizeNaming)
    C --> Dn(...)
    D1 --> E[Named Variables]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    Dn --> E
```

The orchestrator iterates through a predefined list of naming passes, each responsible for a specific type of semantic naming. Examples of naming passes include:
- `CallResultNaming`: Names variables based on the return values of known functions. [angr/analyses/decompiler/semantic_naming/call_result_naming.py]()
- `PointerNaming`: Infers names for pointer variables, often based on what they point to. [angr/analyses/decompiler/semantic_naming/pointer_naming.py]()
- `ArrayIndexNaming`: Names variables that are used as array indices. [angr/analyses/decompiler/semantic_naming/array_index_naming.py]()
- `BooleanNaming`: Identifies and names boolean flag variables. [angr/analyses/decompiler/semantic_naming/boolean_naming.py]()
- `SizeNaming`: Names variables that represent sizes or lengths. [angr/analyses/decompiler/semantic_naming/size_naming.py]()

Each naming pass attempts to assign a `name` and sets the `auto_renamed` flag on the `SimVariable` object. [angr/sim_variable.py:51-52]()

**Sources:** [angr/analyses/decompiler/semantic_naming/orchestrator.py](), [angr/analyses/decompiler/semantic_naming/call_result_naming.py](), [angr/analyses/decompiler/semantic_naming/pointer_naming.py](), [angr/analyses/decompiler/semantic_naming/array_index_naming.py](), [angr/analyses/decompiler/semantic_naming/boolean_naming.py](), [angr/analyses/decompiler/semantic_naming/size_naming.py]()

## Summary of Key Classes

| Class | File | Role |
|-------|------|------|
| `VariableRecoveryFast` | `variable_recovery_fast.py` | Main analysis class orchestrating the recovery. |
| `VariableManagerInternal` | `variable_manager.py` | Stores the mapping of variables to locations and types. |
| `Typehoon` | `typehoon.py` | The high-level type inference engine. |
| `SimpleSolver` | `simple_solver.py` | Solves type constraints using a pushdown system. |
| `RichR` | `engine_base.py` | Data domain for the VR engine, wrapping values with type variables. |
| `TypeTranslator` | `translator.py` | Translates between `TypeConstant` and `SimType` objects. |
| `SemanticNamingOrchestrator` | `orchestrator.py` | Coordinates various semantic naming passes. |

**Sources:** [angr/analyses/variable_recovery/variable_recovery_fast.py](), [angr/knowledge_plugins/variables/variable_manager.py](), [angr/analyses/typehoon/typehoon.py](), [angr/analyses/typehoon/simple_solver.py](), [angr/analyses/variable_recovery/engine_base.py](), [angr/analyses/typehoon/translator.py](), [angr/analyses/decompiler/semantic_naming/orchestrator.py]()

---

