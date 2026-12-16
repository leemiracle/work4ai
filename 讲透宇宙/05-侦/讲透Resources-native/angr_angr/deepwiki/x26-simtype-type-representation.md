<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page SimType: Type Representation · fetched 2026-11-16 -->

# SimType: Type Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/calling_conventions.py](angr/calling_conventions.py)
- [angr/sim_type.py](angr/sim_type.py)
- [angr/utils/library.py](angr/utils/library.py)
- [angr/utils/types.py](angr/utils/types.py)
- [tests/knowledge_plugins/functions/test_function_manager_lmdb.py](tests/knowledge_plugins/functions/test_function_manager_lmdb.py)
- [tests/test_calling_conventions.py](tests/test_calling_conventions.py)
- [tests/types/test_types.py](tests/types/test_types.py)

</details>



This document describes the SimType type system used throughout angr to represent C/C++ data types. SimType provides a hierarchical type representation that supports type parsing, size calculation, memory extraction/storage, and architecture-specific type resolution. For information about how types are used in function calling conventions, see [Calling Conventions (SimCC)](). For library function signatures, see [SimProcedures: Library Function Modeling]().

## Overview

The SimType system provides an abstract representation of C and C++ types that is independent of any particular binary or architecture. Types can be created programmatically, parsed from C/C++ declarations, or loaded from type libraries. Once created, types can be associated with an architecture to resolve platform-specific details like sizes and alignments.

SimType serves multiple purposes in angr:
- **Type tracking in symbolic execution**: Maintaining type information for memory locations and registers.
- **Function signature matching**: Describing argument and return types for function calls via `SimTypeFunction` [angr/sim_type.py:2207-2210]().
- **Decompilation**: Generating properly-typed C pseudocode in the structured code generator.
- **Memory layout**: Calculating struct offsets and sizes for different architectures in `SimStruct` [angr/sim_type.py:1631-1635]().

Sources: [angr/sim_type.py:38-51](), [angr/sim_type.py:1631-1635](), [angr/sim_type.py:2207-2210]()

## SimType Base Class Architecture

Title: SimType Class Hierarchy
```mermaid
graph TB
    SimType["SimType<br/>Base Class"]
    
    SimTypeBottom["SimTypeBottom<br/>Type Error"]
    SimTypeTop["SimTypeTop<br/>void/any"]
    SimTypeReg["SimTypeReg<br/>Register-Sized"]
    SimTypeNum["SimTypeNum<br/>Arbitrary-Width Numeric"]
    SimTypePointer["SimTypePointer<br/>Pointer Types"]
    SimTypeReference["SimTypeReference<br/>C++ References"]
    SimTypeArray["SimTypeArray<br/>Array Types"]
    SimStruct["SimStruct<br/>Struct Types"]
    SimUnion["SimUnion<br/>Union Types"]
    SimTypeFunction["SimTypeFunction<br/>Function Signatures"]
    SimCppClass["SimCppClass<br/>C++ Class"]
    SimTypeBitfield["SimTypeBitfield<br/>Bitfield"]
    SimTypeEnum["SimTypeEnum<br/>Enum"]
    RustSimEnum["RustSimEnum<br/>Rust Enum"]
    
    SimType --> SimTypeBottom
    SimType --> SimTypeTop
    SimType --> SimTypeReg
    SimType --> SimTypeNum
    SimType --> SimTypePointer
    SimType --> SimTypeReference
    SimType --> SimTypeArray
    SimType --> SimStruct
    SimType --> SimUnion
    SimType --> SimTypeFunction
    SimType --> SimCppClass
    SimType --> SimTypeBitfield
    SimType --> SimTypeEnum
    SimTypeEnum --> RustSimEnum
    
    SimTypeInt["SimTypeInt<br/>int/unsigned int"]
    SimTypeChar["SimTypeChar<br/>char"]
    SimTypeFloat["SimTypeFloat<br/>float/double"]
    SimTypeDouble["SimTypeDouble<br/>double"]
    SimTypeBool["SimTypeBool<br/>bool"]
    SimTypeFd["SimTypeFd<br/>file descriptor"]
    SimTypeWideChar["SimTypeWideChar<br/>wchar_t"]
    
    SimTypeReg --> SimTypeInt
    SimTypeReg --> SimTypeChar
    SimTypeReg --> SimTypeFloat
    SimTypeReg --> SimTypeDouble
    SimTypeReg --> SimTypeBool
    SimTypeReg --> SimTypeFd
    SimTypeReg --> SimTypeWideChar
```

All types inherit from the `SimType` base class, which provides common functionality:

| Field/Property | Description |
|----------------|-------------|
| `label` | Optional string label for the type [angr/sim_type.py:56-56]() |
| `qualifier` | Type qualifiers (e.g., "const", "volatile") [angr/sim_type.py:58-58]() |
| `_arch` | Associated architecture (`archinfo.Arch`) [angr/sim_type.py:57-57]() |
| `size` | Property that returns size in bits; may require arch [angr/sim_type.py:114-118]() |
| `alignment` | Property that returns alignment in bytes [angr/sim_type.py:121-130]() |

Key methods:

| Method | Purpose |
|--------|---------|
| `with_arch(arch)` | Create a copy with architecture attached [angr/sim_type.py:132-137]() |
| `extract(state, addr)` | Load value from memory [angr/sim_type.py:163-164]() |
| `store(state, addr, value)` | Store value to memory [angr/sim_type.py:166-167]() |
| `to_json()` | Serialize the type to a JSON-compatible dictionary [angr/sim_type.py:183-185]() |
| `c_repr(name)` | Generate C declaration string [angr/sim_type.py:157-162]() |

Sources: [angr/sim_type.py:38-202]()

## Primitive Types

### Numeric and Integer Types

Title: Integer Type Resolution
```mermaid
graph LR
    subgraph "Arch-Dependent (SimTypeInt)"
        "sizeof['int']" --> SimTypeInt
        "sizeof['short']" --> SimTypeShort
        "sizeof['long']" --> SimTypeLong
        "sizeof['long long']" --> SimTypeLongLong
    end
    
    subgraph "Fixed-Width (SimTypeNum)"
        "8 bits" --> SimTypeChar
        "8 bits" --> SimTypeBool
        "32 bits" --> SimTypeFd
        "N bits" --> SimTypeNum
        "16 bits" --> SimTypeWideChar
    end
```

**Architecture-Dependent Integer Types**

`SimTypeInt`, `SimTypeShort`, `SimTypeLong`, and `SimTypeLongLong` do not have a fixed size until associated with an architecture. The size is resolved from `arch.sizeof[type_name]` [angr/sim_type.py:415-419]().

**Fixed-Size Numeric Types**

`SimTypeNum` allows arbitrary-width integers with explicit sizes [angr/sim_type.py:843-847]().
- `SimTypeChar`: 8-bit character type [angr/sim_type.py:465-468]().
- `SimTypeBool`: Boolean type, stored as 8 bits [angr/sim_type.py:516-520]().
- `SimTypeFd`: Represents a file descriptor, typically 32 bits [angr/sim_type.py:534-538]().
- `SimTypeWideChar`: Represents `wchar_t`, typically 16 or 32 bits depending on the architecture [angr/sim_type.py:490-493]().

Sources: [angr/sim_type.py:406-882]()

### Floating-Point Types

Floating-point types integrate with Claripy's floating-point support:
- `SimTypeFloat`: 32-bit single-precision (IEEE 754) [angr/sim_type.py:1387-1390]().
- `SimTypeDouble`: 64-bit double-precision [angr/sim_type.py:1410-1413]().
- `SimTypeLongDouble`: Architecture-dependent extended precision [angr/sim_type.py:1434-1437]().

Sources: [angr/sim_type.py:1387-1461]()

## Composite Types

### Structures (SimStruct)

`SimStruct` represents C structures with named fields. Field offsets can be explicitly specified or automatically calculated based on alignment when `with_arch()` is called [angr/sim_type.py:1631-1635]().

**SimStructValue**
When extracting a struct from memory, a `SimStructValue` is returned [angr/sim_type.py:1927-1930](). It provides access to field values as attributes or via dictionary lookup [angr/sim_type.py:1968-1972]().

Sources: [angr/sim_type.py:1631-2086]()

### Unions (SimUnion)

`SimUnion` represents C unions, where all members share the same memory location. The size of a union is the size of its largest member [angr/sim_type.py:2089-2092]().

Sources: [angr/sim_type.py:2089-2190]()

### C++ Classes (SimCppClass)

`SimCppClass` represents C++ classes. Similar to `SimStruct`, it can have members and a size. An "opaque" `SimCppClass` is one whose definition angr never saw, resulting in no members and a size forced to one word [angr/calling_conventions.py:135-141]().

Sources: [angr/sim_type.py:2193-2204](), [angr/calling_conventions.py:135-141]()

### Arrays (SimTypeArray)

Arrays are represented by `SimTypeArray` with an element type and optional length [angr/sim_type.py:1068-1072]().
- `SimTypeFixedSizeArray` is an alias for `SimTypeArray` [angr/sim_type.py:1155-1160]().
- `SimTypeString`: Special array for NUL-terminated byte strings [angr/sim_type.py:1163-1166]().

Sources: [angr/sim_type.py:1068-1160]()

## Pointer and Reference Types

### Pointers (SimTypePointer)

`SimTypePointer` represents pointer types with a `pts_to` target [angr/sim_type.py:884-887]().
It supports `PointerDisposition` to indicate if a pointer is an input, output, or both [angr/sim_type.py:892-893]().

| Disposition | Meaning |
|-------------|---------|
| `IN` | Input parameter, not modified [angr/sim_type.py:902]() |
| `OUT` | Output parameter, always written [angr/sim_type.py:903]() |
| `IN_OUT` | Both input and output [angr/sim_type.py:904]() |

Sources: [angr/sim_type.py:884-1002]()

### References (SimTypeReference)

`SimTypeReference` represents C++ reference types, which are essentially pointers that cannot be null and are implicitly dereferenced [angr/sim_type.py:1005-1008]().

Sources: [angr/sim_type.py:1005-1065]()

## Type Parsing

Title: Type Parsing Data Flow
```mermaid
graph TB
    Input["C/C++ Code String"] --> Parser["parse_file() / parse_cpp_file()"]
    Parser --> Pycparser["pycparser (C)"]
    Parser --> CxxHP["cxxheaderparser (C++)"]
    
    Pycparser --> OutputC["dict[name, SimType]"]
    CxxHP --> OutputCPP["dict[name, SimTypeCppFunction]"]
    
    OutputC --> Register["register_types()"]
    OutputCPP --> Register
    
    Register --> GlobalStore["ALL_TYPES"]
```

**C Type Parsing**
`parse_file()` parses C type declarations using `pycparser` [angr/sim_type.py:3195-3200](). It returns a tuple containing function prototypes and defined types [angr/sim_type.py:3215-3220](). The utility function `convert_cproto_to_py` [angr/utils/library.py:76-108]() can convert a C-style function declaration string into its `SimTypeFunction` representation.

**C++ Type Parsing**
`parse_cpp_file()` handles C++ specific constructs like classes (`SimCppClass`), namespaces, and templates using `cxxheaderparser` [angr/sim_type.py:3574-3580](). The utility function `convert_cppproto_to_py` [angr/utils/library.py:111-145]() converts C++ function declarations into `SimTypeCppFunction` objects.

Sources: [angr/sim_type.py:3195-3572](), [angr/sim_type.py:3574-3870](), [angr/utils/library.py:73-106](), [angr/utils/library.py:111-145]()

## Serialization and Resolution

### JSON Serialization
Types can be serialized to JSON using `to_json()` [angr/sim_type.py:183-185]() and reconstructed using `from_json()` [angr/sim_type.py:204-206](). The `_ident` field in JSON maps to specific type classes (e.g., `"struct"` for `SimStruct`) [angr/sim_type.py:49-50]().

### SimTypeRef and Dereferencing
`SimTypeRef` acts as a forward reference or a placeholder for a named type [angr/sim_type.py:2480-2483](). These references are resolved during analysis using `dereference_simtype()`, which looks up names in a `SimTypeCollection` [angr/utils/types.py:79-102](). This is crucial for handling mutually recursive types or types defined out of order.

Sources: [angr/sim_type.py:183-253](), [angr/utils/types.py:79-153]()

## Type Analysis and Inference

The `CallingConventionAnalysis` uses `SimType` to represent the recovered prototype of a function [angr/analyses/calling_convention/calling_convention.py:149-150]().
- `FactCollector` collects information about register and stack usage to infer types [angr/analyses/calling_convention/fact_collector.py:41-44]().
- `is_sane_register_variable` filters registers that are unlikely to be function arguments based on the architecture [angr/analyses/calling_convention/utils.py:12-14]().
- `refine_locs_with_struct_type` [angr/calling_conventions.py:144-191]() is used to refine argument locations based on the structure of a type, ensuring that composite types are correctly mapped to registers or stack slots.

Sources: [angr/analyses/calling_convention/calling_convention.py:85-152](), [angr/analyses/calling_convention/fact_collector.py:41-128](), [angr/analyses/calling_convention/utils.py:12-63](), [angr/calling_conventions.py:144-191]()

---

