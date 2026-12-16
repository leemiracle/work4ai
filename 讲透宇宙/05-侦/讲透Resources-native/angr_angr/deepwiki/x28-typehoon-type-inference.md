<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Typehoon: Type Inference · fetched 2026-11-16 -->

# Typehoon: Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/typehoon/_typehash.py](angr/analyses/typehoon/_typehash.py)
- [angr/analyses/typehoon/simple_solver.py](angr/analyses/typehoon/simple_solver.py)
- [angr/analyses/typehoon/translator.py](angr/analyses/typehoon/translator.py)
- [angr/analyses/typehoon/typeconsts.py](angr/analyses/typehoon/typeconsts.py)
- [angr/analyses/typehoon/typehoon.py](angr/analyses/typehoon/typehoon.py)
- [angr/analyses/typehoon/typevars.py](angr/analyses/typehoon/typevars.py)
- [angr/analyses/typehoon/variance.py](angr/analyses/typehoon/variance.py)
- [angr/analyses/variable_recovery/engine_ail.py](angr/analyses/variable_recovery/engine_ail.py)
- [angr/analyses/variable_recovery/engine_base.py](angr/analyses/variable_recovery/engine_base.py)
- [tests/analyses/test_typehoon.py](tests/analyses/test_typehoon.py)

</details>



Typehoon is angr's type inference engine, designed to deduce C-like types for variables and memory locations within a binary. It operates by collecting type constraints during static analysis, primarily from the Variable Recovery Fast (VRF) analysis, and then solving these constraints to produce a set of inferred types. This page details the core components of Typehoon, including type variables, constraints, the simple solver, and the translation process back to angr's `SimType` representation.

## Overview of Typehoon

Typehoon is a spiritual successor to a previous type inference project within angr. It implements a pushdown system to simplify and solve type constraints, largely inspired by the paper "Polymorphic Type Inference for Machine Code" by Noonan, Loginov, and Cok from GrammaTech [angr/analyses/typehoon/typehoon.py:28-32](). The analysis collects type constraints by running `VariableRecoveryFast` on a function [angr/analyses/typehoon/typehoon.py:32-33]().

The `Typehoon` analysis class orchestrates the entire process [angr/analyses/typehoon/typehoon.py:23-23](). It takes a set of constraints, a function type variable, and optional ground truth information as input [angr/analyses/typehoon/typehoon.py:38-49]().

### Key Components

*   **Type Variables (`TypeVariable`)**: Abstract representations of types that are initially unknown.
*   **Type Constants (`TypeConstant`)**: Concrete types like `Int`, `Pointer`, `Struct`, etc.
*   **Type Constraints (`TypeConstraint`)**: Rules that relate type variables and type constants.
*   **Simple Solver (`SimpleSolver`)**: The engine that processes and resolves the type constraints.
*   **Type Translator (`TypeTranslator`)**: Converts between Typehoon's internal `TypeConstant` representation and angr's `SimType` objects.

Sources: [angr/analyses/typehoon/typehoon.py:23-49](), [angr/analyses/typehoon/typeconsts.py:28-28](), [angr/analyses/typehoon/typevars.py:20-20](), [angr/analyses/typehoon/simple_solver.py:147-147](), [angr/analyses/typehoon/translator.py:35-35]()

## Type Variables

Type variables are the core building blocks for representing unknown types during the inference process. They are managed by a `TypeVariableManager` [angr/analyses/typehoon/typevars.py:679-698]().

### Base Type Variables

The most fundamental type variable is `TypeVariable` [angr/analyses/typehoon/typevars.py:600-600](). Each `TypeVariable` has a unique index (`idx`) and can optionally be associated with a `SimVariable` from the `VariableRecoveryFast` analysis [angr/analyses/typehoon/typevars.py:604-605]().

### Derived Type Variables

Derived type variables represent types that are dependent on other type variables or constants. These include:

*   `Load(addr_type, size)`: Represents the type of data loaded from an address `addr_type` with a given `size` [angr/analyses/typehoon/typevars.py:620-620]().
*   `Store(addr_type, data_type, size)`: Represents the type of data stored at `addr_type` with type `data_type` and `size` [angr/analyses/typehoon/typevars.py:635-635]().
*   `Add(type_0, type_1, type_r)`: Represents the result `type_r` of adding `type_0` and `type_1` [angr/analyses/typehoon/typevars.py:141-141]().
*   `Sub(type_0, type_1, type_r)`: Represents the result `type_r` of subtracting `type_1` from `type_0` [angr/analyses/typehoon/typevars.py:210-210]().
*   `AddN(base_type, offset, result_type)`: Represents `result_type` as `base_type` plus a concrete `offset` [angr/analyses/typehoon/typevars.py:281-281]().
*   `SubN(base_type, offset, result_type)`: Represents `result_type` as `base_type` minus a concrete `offset` [angr/analyses/typehoon/typevars.py:339-339]().
*   `ConvertTo(from_type, to_type, result_type)`: Represents `result_type` as `from_type` converted to `to_type` [angr/analyses/typehoon/typevars.py:397-397]().
*   `HasField(struct_type, offset, field_type)`: Indicates that `struct_type` has a field at `offset` with `field_type` [angr/analyses/typehoon/typevars.py:455-455]().
*   `IsArray(array_type, element_type, count)`: Indicates that `array_type` is an array with `element_type` and `count` elements [angr/analyses/typehoon/typevars.py:513-513]().
*   `FuncIn(func_type, arg_idx, arg_type)`: Represents the type of the `arg_idx`-th argument (`arg_type`) of a function `func_type` [angr/analyses/typehoon/typevars.py:542-542]().
*   `FuncOut(func_type, ret_type)`: Represents the return type (`ret_type`) of a function `func_type` [angr/analyses/typehoon/typevars.py:571-571]().
*   `BaseLabel(base_type, label_type)`: Represents a type `label_type` that is a label for `base_type` [angr/analyses/typehoon/typevars.py:650-650]().

```mermaid
graph TD
    subgraph "Type Variables"
        TV[TypeVariable]
        DTV[DerivedTypeVariable]
        Load[Load(addr_type, size)]
        Store[Store(addr_type, data_type, size)]
        Add[Add(type_0, type_1, type_r)]
        Sub[Sub(type_0, type_1, type_r)]
        AddN[AddN(base_type, offset, result_type)]
        SubN[SubN(base_type, offset, result_type)]
        ConvertTo[ConvertTo(from_type, to_type, result_type)]
        HasField[HasField(struct_type, offset, field_type)]
        IsArray[IsArray(array_type, element_type, count)]
        FuncIn[FuncIn(func_type, arg_idx, arg_type)]
        FuncOut[FuncOut(func_type, ret_type)]
        BaseLabel[BaseLabel(base_type, label_type)]

        TV --> DTV
        DTV --> Load
        DTV --> Store
        DTV --> Add
        DTV --> Sub
        DTV --> AddN
        DTV --> SubN
        DTV --> ConvertTo
        DTV --> HasField
        DTV --> IsArray
        DTV --> FuncIn
        DTV --> FuncOut
        DTV --> BaseLabel
    end
```
Title: "Type Variable Hierarchy"

Sources: [angr/analyses/typehoon/typevars.py:600-698](), [angr/analyses/typehoon/typevars.py:141-141](), [angr/analyses/typehoon/typevars.py:210-210](), [angr/analyses/typehoon/typevars.py:281-281](), [angr/analyses/typehoon/typevars.py:339-339](), [angr/analyses/typehoon/typevars.py:397-397](), [angr/analyses/typehoon/typevars.py:455-455](), [angr/analyses/typehoon/typevars.py:513-513](), [angr/analyses/typehoon/typevars.py:542-542](), [angr/analyses/typehoon/typevars.py:571-571](), [angr/analyses/typehoon/typevars.py:620-620](), [angr/analyses/typehoon/typevars.py:635-635](), [angr/analyses/typehoon/typevars.py:650-650]()

## Type Constraints

Type constraints define relationships between type variables and type constants. They are collected during analyses like `VariableRecoveryFast` [angr/analyses/typehoon/typehoon.py:32-33]().

*   `Equivalence(type_a, type_b)`: States that `type_a` and `type_b` must be the same type [angr/analyses/typehoon/typevars.py:32-32]().
*   `Existence(type_)`: States that `type_` must exist (i.e., not be `BottomType`) [angr/analyses/typehoon/typevars.py:61-61]().
*   `Subtype(sub_type, super_type)`: States that `sub_type` must be a subtype of `super_type` [angr/analyses/typehoon/typevars.py:90-90](). This is a crucial constraint for polymorphic type inference.

```mermaid
graph TD
    subgraph "Type Constraints"
        TC[TypeConstraint]
        Equivalence[Equivalence(type_a, type_b)]
        Existence[Existence(type_)]
        Subtype[Subtype(sub_type, super_type)]
        Add[Add(type_0, type_1, type_r)]
        Sub[Sub(type_0, type_1, type_r)]
        AddN[AddN(base_type, offset, result_type)]
        SubN[SubN(base_type, offset, result_type)]
        ConvertTo[ConvertTo(from_type, to_type, result_type)]
        HasField[HasField(struct_type, offset, field_type)]
        IsArray[IsArray(array_type, element_type, count)]
        FuncIn[FuncIn(func_type, arg_idx, arg_type)]
        FuncOut[FuncOut(func_type, ret_type)]
        BaseLabel[BaseLabel(base_type, label_type)]

        TC --> Equivalence
        TC --> Existence
        TC --> Subtype
        TC --> Add
        TC --> Sub
        TC --> AddN
        TC --> SubN
        TC --> ConvertTo
        TC --> HasField
        TC --> IsArray
        TC --> FuncIn
        TC --> FuncOut
        TC --> BaseLabel
    end
```
Title: "Type Constraint Hierarchy"

Sources: [angr/analyses/typehoon/typevars.py:25-25](), [angr/analyses/typehoon/typevars.py:32-32](), [angr/analyses/typehoon/typevars.py:61-61](), [angr/analyses/typehoon/typevars.py:90-90]()

## Type Constants

Type constants are concrete types used in the Typehoon system. They form a lattice structure, allowing for subtype relationships.

Examples of type constants include:

*   `TopType()`: The most general type [angr/analyses/typehoon/typeconsts.py:74-74]().
*   `BottomType()`: The most specific type [angr/analyses/typehoon/typeconsts.py:81-81]().
*   `Int()`, `Int8()`, `Int16()`, `Int32()`, `Int64()`, `Int128()`, `Int256()`, `Int512()`: Integer types of various sizes [angr/analyses/typehoon/typeconsts.py:88-191]().
*   `SInt8()`, `UInt8()`, etc.: Signed and unsigned integer types [angr/analyses/typehoon/typeconsts.py:132-170]().
*   `Float()`, `Float32()`, `Float64()`: Floating-point types [angr/analyses/typehoon/typeconsts.py:206-222]().
*   `Pointer(basetype)`: A pointer to another type [angr/analyses/typehoon/typeconsts.py:225-228](). Specific sizes like `Pointer32` and `Pointer64` exist [angr/analyses/typehoon/typeconsts.py:259-280]().
*   `Array(element, count)`: An array of `count` elements of type `element` [angr/analyses/typehoon/typeconsts.py:300-303]().
*   `Struct(fields, name)`: A structure with defined fields [angr/analyses/typehoon/typeconsts.py:322-325]().
*   `Function(args, ret_type)`: A function type with arguments and a return type [angr/analyses/typehoon/typeconsts.py:400-403]().
*   `Enum()`, `Fd()`, `RustEnum()`: Specific types for enums, file descriptors, and Rust enums [angr/analyses/typehoon/typeconsts.py:430-433](), [angr/analyses/typehoon/typeconsts.py:440-443](), [angr/analyses/typehoon/typeconsts.py:447-450]().

The `TypeLattice` class manages the relationships between these type constants, including a lowest-common-ancestor (LCA) table for efficient lookups [angr/analyses/typehoon/simple_solver.py:147-161](). Separate lattices are defined for 32-bit and 64-bit architectures [angr/analyses/typehoon/simple_solver.py:193-245]().

```mermaid
graph TD
    TC[TypeConstant]
    Top[TopType]
    Bottom[BottomType]
    IntBase[Int]
    FloatBase[Float]
    PointerBase[Pointer]
    ArrayBase[Array]
    StructBase[Struct]
    FunctionBase[Function]
    EnumBase[Enum]
    FdBase[Fd]
    RustEnumBase[RustEnum]

    TC --> Top
    TC --> Bottom
    TC --> IntBase
    TC --> FloatBase
    TC --> PointerBase
    TC --> ArrayBase
    TC --> StructBase
    TC --> FunctionBase
    TC --> EnumBase
    TC --> FdBase
    TC --> RustEnumBase

    IntBase --> Int8
    IntBase --> Int16
    IntBase --> Int32
    IntBase --> Int64
    IntBase --> Int128
    IntBase --> Int256
    IntBase --> Int512
    IntBase --> IntVar

    Int8 --> SInt8
    Int8 --> UInt8
    Int16 --> SInt16
    Int16 --> UInt16
    Int32 --> SInt32
    Int32 --> UInt32
    Int64 --> SInt64
    Int64 --> UInt64

    FloatBase --> Float32
    FloatBase --> Float64

    PointerBase --> Pointer32
    PointerBase --> Pointer64

    Pointer32 -- "basetype" --> TC
    Pointer64 -- "basetype" --> TC
    ArrayBase -- "element" --> TC
    StructBase -- "fields" --> TC
    FunctionBase -- "args" --> TC
    FunctionBase -- "ret_type" --> TC
```
Title: "Type Constant Hierarchy"

Sources: [angr/analyses/typehoon/typeconsts.py:74-74](), [angr/analyses/typehoon/typeconsts.py:81-81](), [angr/analyses/typehoon/typeconsts.py:88-191](), [angr/analyses/typehoon/typeconsts.py:132-170](), [angr/analyses/typehoon/typeconsts.py:206-222](), [angr/analyses/typehoon/typeconsts.py:225-228](), [angr/analyses/typehoon/typeconsts.py:259-280](), [angr/analyses/typehoon/typeconsts.py:300-303](), [angr/analyses/typehoon/typeconsts.py:322-325](), [angr/analyses/typehoon/typeconsts.py:400-403](), [angr/analyses/typehoon/typeconsts.py:430-433](), [angr/analyses/typehoon/typeconsts.py:440-443](), [angr/analyses/typehoon/typeconsts.py:447-450](), [angr/analyses/typehoon/simple_solver.py:147-161](), [angr/analyses/typehoon/simple_solver.py:193-245]()

## The Simple Solver

The `SimpleSolver` class is responsible for resolving the collected type constraints [angr/analyses/typehoon/simple_solver.py:247-247](). It employs a worklist algorithm to iteratively simplify and propagate type information.

### Solver Process

1.  **Initialization**: The solver takes a set of type constraints, a `TypeVariableManager`, and the architecture as input [angr/analyses/typehoon/simple_solver.py:269-279](). It initializes a mapping from type variables to their inferred type constants (`self.solution`) and a worklist of constraints to process [angr/analyses/typehoon/simple_solver.py:280-282]().
2.  **Ground Truth**: If ground truth types are provided, they are immediately applied to the solution [angr/analyses/typehoon/simple_solver.py:284-290]().
3.  **Constraint Processing Loop**: The solver repeatedly pops constraints from the worklist and attempts to simplify them [angr/analyses/typehoon/simple_solver.py:300-301]().
    *   **Equivalence Constraints**: If `type_a == type_b`, the solver attempts to unify them. If one is a `TypeVariable` and the other is a `TypeConstant`, the `TypeVariable` is assigned the `TypeConstant`. If both are `TypeVariables`, they are merged into an equivalence class [angr/analyses/typehoon/simple_solver.py:310-329]().
    *   **Subtype Constraints**: If `sub_type <: super_type`, the solver finds the lowest common ancestor (LCA) in the type lattice. If `sub_type` is a `TypeVariable`, it is constrained to be a subtype of `super_type` [angr/analyses/typehoon/simple_solver.py:331-360]().
    *   **Derived Type Variable Constraints**: Constraints involving `Load`, `Store`, `Add`, `Sub`, `HasField`, `IsArray`, `FuncIn`, `FuncOut`, `AddN`, `SubN`, `ConvertTo`, and `BaseLabel` are handled by specific methods that derive new constraints or update existing type variables based on the operation [angr/analyses/typehoon/simple_solver.py:362-375]().
4.  **Propagation**: When a type variable's solution is updated, all constraints involving that variable are re-added to the worklist for re-evaluation [angr/analyses/typehoon/simple_solver.py:300-301]().
5.  **Structural Inference**: The solver also infers structure layouts based on `HasField` constraints. It maintains a `struct_offsets` dictionary to track fields within inferred structures [angr/analyses/typehoon/simple_solver.py:276-276]().
6.  **Finalization**: After the worklist is empty, the `solution` dictionary contains the inferred `TypeConstant` for each `TypeVariable` [angr/analyses/typehoon/simple_solver.py:280-280]().

```mermaid
graph TD
    A[Start Typehoon Analysis] --> B{Initialize SimpleSolver}
    B --> C[Load Constraints and TypeVariableManager]
    C --> D[Apply Ground Truth (if any)]
    D --> E{Worklist not empty?}
    E -- Yes --> F[Pop Constraint from Worklist]
    F --> G{Constraint Type?}
    G -- Equivalence --> H[Unify or Merge Type Variables]
    G -- Subtype --> I[Find LCA in Type Lattice]
    G -- Derived Type Variable --> J[Derive New Constraints or Update Type Variables]
    H --> K[Update Solution]
    I --> K
    J --> K
    K --> L[Add Affected Constraints to Worklist]
    L --> E
    E -- No --> M[Finalize Solution]
    M --> N[Return Inferred Type Constants]
```
Title: "SimpleSolver Workflow"

Sources: [angr/analyses/typehoon/simple_solver.py:247-247](), [angr/analyses/typehoon/simple_solver.py:269-279](), [angr/analyses/typehoon/simple_solver.py:280-282](), [angr/analyses/typehoon/simple_solver.py:284-290](), [angr/analyses/typehoon/simple_solver.py:300-301](), [angr/analyses/typehoon/simple_solver.py:310-329](), [angr/analyses/typehoon/simple_solver.py:331-360](), [angr/analyses/typehoon/simple_solver.py:362-375](), [angr/analyses/typehoon/simple_solver.py:276-276](), [angr/analyses/typehoon/simple_solver.py:280-280]()

## Translation to SimTypes

After the `SimpleSolver` produces a mapping from `TypeVariable` to `TypeConstant`, the `TypeTranslator` converts these `TypeConstant` objects into angr's `SimType` representation [angr/analyses/typehoon/translator.py:35-35]().

The `TypeTranslator` maintains mappings between `TypeConstant` and `SimType` objects to avoid redundant translations and handle recursive type definitions [angr/analyses/typehoon/translator.py:61-62]().

### Translation Process

1.  **`tc2simtype(tc)`**: This method is the primary entry point for converting a `TypeConstant` (`tc`) to a `SimType` [angr/analyses/typehoon/translator.py:126-128]().
2.  **Dispatching**: Based on the type of `TypeConstant`, a specific handler method is called (e.g., `_translate_Pointer64`, `_translate_Array`, `_translate_Struct`) [angr/analyses/typehoon/translator.py:135-139]().
3.  **Recursive Translation**: For complex types like `Pointer`, `Array`, `Struct`, and `Function`, the translator recursively calls `_tc2simtype` on their constituent `TypeConstant` parts (e.g., `basetype` for `Pointer`, `element` for `Array`, `fields` for `Struct`) [angr/analyses/typehoon/translator.py:164-170](), [angr/analyses/typehoon/translator.py:180-181](), [angr/analyses/typehoon/translator.py:191-192]().
4.  **Struct Deduplication**: For `Struct` types, the translator uses a structural signature cache (`_struct_sig_cache`) to deduplicate auto-generated structs that have identical layouts, ensuring canonical `SimStruct` objects are used [angr/analyses/typehoon/translator.py:43-44](), [angr/analyses/typehoon/translator.py:191-192]().
5.  **Naming**: Auto-generated struct names are created to avoid conflicts with known structs and to include the function address for context [angr/analyses/typehoon/translator.py:85-96]().
6.  **`simtype2tc(simtype)`**: The translator also supports the reverse operation, converting a `SimType` back to a `TypeConstant` [angr/analyses/typehoon/translator.py:141-141](). This is useful for lifting existing `SimType` information into the Typehoon constraint system.

```mermaid
graph TD
    A[Typehoon.solution: Map TypeVariable to TypeConstant] --> B[TypeTranslator.tc2simtype()]
    B --> C{TypeConstant Type?}
    C -- Pointer --> D[Call _translate_PointerX()]
    C -- Array --> E[Call _translate_Array()]
    C -- Struct --> F[Call _translate_Struct()]
    C -- Function --> G[Call _translate_Function()]
    C -- Primitive --> H[Map to SimTypeInt/Float/etc.]

    D --> D1[Recursively translate basetype]
    E --> E1[Recursively translate element type]
    F --> F1[Recursively translate field types]
    G --> G1[Recursively translate arg and return types]

    D1 --> I[Create SimTypePointer]
    E1 --> J[Create SimTypeArray]
    F1 --> K[Create SimStruct (with deduplication)]
    G1 --> L[Create SimTypeFunction]
    H --> M[Create SimTypeInt/Float/etc.]

    I --> N[Add to translated_simtypes cache]
    J --> N
    K --> N
    L --> N
    M --> N

    N --> O[Return SimType]
```
Title: "TypeTranslator Workflow"

Sources: [angr/analyses/typehoon/translator.py:35-35](), [angr/analyses/typehoon/translator.py:61-62](), [angr/analyses/typehoon/translator.py:126-128](), [angr/analyses/typehoon/translator.py:135-139](), [angr/analyses/typehoon/translator.py:164-170](), [angr/analyses/typehoon/translator.py:180-181](), [angr/analyses/typehoon/translator.py:191-192](), [angr/analyses/typehoon/translator.py:43-44](), [angr/analyses/typehoon/translator.py:85-96](), [angr/analyses/typehoon/translator.py:141-141]()

## Integration with Variable Recovery and Decompilation

Typehoon plays a crucial role in angr's decompilation pipeline, particularly in conjunction with `VariableRecoveryFast` (VRF).

The `SimEngineVRAIL` engine, used by VRF, collects type constraints during its analysis of AIL blocks [angr/analyses/variable_recovery/engine_ail.py:30-33](). For example, when an assignment occurs, if both source and destination have associated type variables, a `Subtype` constraint is added [angr/analyses/variable_recovery/engine_ail.py:129-131](). Similarly, memory loads and stores generate `Load` and `Store` derived type variables and related constraints [angr/analyses/variable_recovery/engine_base.py:409-410](), [angr/analyses/variable_recovery/engine_base.py:449-450]().

After VRF completes, the collected constraints are passed to the `Typehoon` analysis [tests/analyses/test_typehoon.py:76-77](). The inferred `SimType`s are then used to update the `VariableManager` and improve the quality of decompiled code [angr/analyses/typehoon/typehoon.py:89-141](). This includes inferring types for stack variables, register variables, and function arguments.

A key feature is the ability to automatically update and back-propagate types. If a function's prototype is refined during decompilation (e.g., by analyzing its internal logic), `Typehoon` can re-run and update the types of variables at call sites, leading to more accurate decompilation results [tests/analyses/test_typehoon.py:103-170]().

Sources: [angr/analyses/variable_recovery/engine_ail.py:30-33](), [angr/analyses/variable_recovery/engine_ail.py:129-131](), [angr/analyses/variable_recovery/engine_base.py:409-410](), [angr/analyses/variable_recovery/engine_base.py:449-450](), [tests/analyses/test_typehoon.py:76-77](), [angr/analyses/typehoon/typehoon.py:89-141](), [tests/analyses/test_typehoon.py:103-170]()

---

