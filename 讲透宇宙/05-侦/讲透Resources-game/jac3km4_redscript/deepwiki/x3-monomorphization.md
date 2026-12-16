<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · extra page Monomorphization · fetched 2026-11-16 -->

# Monomorphization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/src/assemble.rs](crates/compiler/backend/src/assemble.rs)
- [crates/compiler/backend/src/monomorph.rs](crates/compiler/backend/src/monomorph.rs)
- [crates/compiler/frontend/src/ir.rs](crates/compiler/frontend/src/ir.rs)
- [crates/compiler/frontend/src/types.rs](crates/compiler/frontend/src/types.rs)
- [crates/decompiler/src/control_flow.rs](crates/decompiler/src/control_flow.rs)

</details>



Monomorphization is the compiler backend process that transforms generic (polymorphic) types and functions into concrete, specialized versions. This phase takes the intermediate representation from the frontend and generates specific instances of generic code for each unique type combination used in the program, enabling efficient bytecode generation.

For information about the preceding IR generation phase, see [Lowering to IR](#4.2.4). For details about the subsequent bytecode generation, see [Bytecode Assembly](#4.3.2).

## Overview

Monomorphization operates on the `LoweredCompilationUnit` produced by the frontend and generates specialized entries in the `ScriptBundle` for each concrete type instantiation. The process ensures that generic classes, methods, and functions are transformed into concrete implementations that can be executed by the REDengine runtime.

The monomorphization process handles several key transformations:
- Generic class instantiation with specific type arguments
- Method specialization for concrete receiver types
- Function specialization with concrete type parameters
- Type parameter resolution and substitution
- Dependency-aware processing to handle interconnected generic code

**Monomorphization Pipeline Overview**
```mermaid
flowchart TD
    LCU["LoweredCompilationUnit"] --> Mono["Monomorphizer"]
    Mono --> Initial["Initial Processing"]
    Initial --> Nullary["Process Nullary Types"]
    Nullary --> AddedItems["Process Added Items"]
    AddedItems --> Backlog["Backlog Processing"]
    Backlog --> MoreWork{"Has Backlog?"}
    MoreWork -->|Yes| Classes["Process Classes"]
    MoreWork -->|No| Complete["Complete"]
    Classes --> Methods["Process Methods"]
    Methods --> Functions["Process Functions"]
    Functions --> MoreWork
    Complete --> Bundle["ScriptBundle with Pool Entries"]
```

Sources: [crates/compiler/backend/src/monomorph.rs:63-93](), [crates/compiler/backend/src/monomorph.rs:95-162]()

## Core Components

The `Monomorphizer` struct serves as the central coordinator for the monomorphization process, maintaining specialized mappings and managing the generation of pool entries.

**Monomorphizer Data Structure Relationships**
```mermaid
graph TB
    Mono["Monomorphizer"] --> Sources["sources: SourceMap"]
    Mono --> Files["files: HashMap<FileId, PoolSourceFileIndex>"]
    Mono --> Classes["classes: IncrementalMap<MonoType, ClassMappings>"]
    Mono --> Enums["enums: IndexMap<TypeId, PoolEnumIndex>"]
    Mono --> Methods["methods: IncrementalMap<Signature<MethodWithReceiver>, PoolFunctionIndex>"]
    Mono --> Functions["functions: IncrementalMap<Signature<FreeFunctionIndex>, PoolFunctionIndex>"]
    Mono --> Types["types: IndexMap<MonoType, PoolTypeIndex>"]
    
    Classes --> ClassMappings["ClassMappings"]
    ClassMappings --> ClassIndex["index: PoolClassIndex"]
    ClassMappings --> MethodMap["methods: IndexMap<FunctionIndex, PoolFunctionIndex>"]
    
    IncrementalMap["IncrementalMap<K,V>"] --> Map["map: IndexMap<K,V>"]
    IncrementalMap --> Pos["pos: Cell<usize>"]
```

Sources: [crates/compiler/backend/src/monomorph.rs:32-41](), [crates/compiler/backend/src/monomorph.rs:846-887]()

### Key Data Structures

| Component | Purpose | Storage Type |
|-----------|---------|--------------|
| `classes` | Maps monomorphic types to class pool entries | `IncrementalMap<MonoType, ClassMappings>` |
| `enums` | Maps enum type IDs to pool enum entries | `IndexMap<TypeId, PoolEnumIndex>` |
| `methods` | Maps method signatures to pool function entries | `IncrementalMap<Signature<MethodWithReceiver>, PoolFunctionIndex>` |
| `functions` | Maps function signatures to pool function entries | `IncrementalMap<Signature<FreeFunctionIndex>, PoolFunctionIndex>` |
| `types` | Maps monomorphic types to pool type entries | `IndexMap<MonoType, PoolTypeIndex>` |

The `IncrementalMap` data structure enables dependency-aware processing by tracking which entries have been processed, allowing the monomorphizer to handle items that depend on other specialized items.

Sources: [crates/compiler/backend/src/monomorph.rs:846-887](), [crates/inputs.rs]()

## Type Specialization Process

Type specialization transforms generic types into concrete `MonoType` instances by substituting type parameters with specific type arguments. The process handles various type categories differently based on their semantic properties.

**Type Specialization Flow**
```mermaid
flowchart TD
    GenericType["Generic Type"] --> TypeSchema{"Type Schema"}
    TypeSchema -->|Aggregate| AggCheck{"Is Struct?"}
    TypeSchema -->|Primitive| PrimCheck{"Primitive Category"}
    TypeSchema -->|Enum| EnumProc["Process Enum"]
    
    AggCheck -->|No| RefWrap["Wrap in ref<T>"]
    AggCheck -->|Yes| DirectProc["Direct Processing"]
    RefWrap --> ClassGen["Generate Class Pool Entry"]
    DirectProc --> ClassGen
    
    PrimCheck -->|ref/wref/script_ref| RefTypeGen["Generate Reference Type"]
    PrimCheck -->|array| ArrayTypeGen["Generate Array Type"]
    PrimCheck -->|Static Array| StaticArrayGen["Generate Static Array Type"]
    PrimCheck -->|Other| ClassGen
    
    EnumProc --> EnumPool["Generate Enum Pool Entry"]
    ClassGen --> TypePool["Add to Type Pool"]
    RefTypeGen --> TypePool
    ArrayTypeGen --> TypePool
    StaticArrayGen --> TypePool
    EnumPool --> TypePool
```

Sources: [crates/compiler/backend/src/monomorph.rs:287-368]()

### Type Processing Rules

The monomorphizer applies specific rules based on type schemas:

- **Aggregate Types**: Non-struct aggregates are automatically wrapped in reference types unless marked with `is_never_ref`
- **Reference Types**: `ref<T>`, `wref<T>`, and `script_ref<T>` generate specialized reference type pool entries
- **Array Types**: Dynamic arrays (`array<T>`) and static arrays (`array<T, N>`) get specialized array type entries
- **Primitive Types**: Basic types like integers and strings are handled directly
- **Enum Types**: Generate enum pool entries with properly sized storage

Sources: [crates/compiler/backend/src/monomorph.rs:313-368]()

## Method and Function Specialization

Method and function specialization creates concrete implementations for each unique combination of type arguments. The process distinguishes between free functions, static methods, and instance methods.

### Signature-Based Specialization

The monomorphizer uses `Signature` types to represent unique combinations of type arguments for functions and methods:

```rust
// Free function specialization
Signature<FreeFunctionIndex>  // Function ID + type arguments
Signature<MethodWithReceiver> // Method ID + receiver type + type arguments
```

**Method Specialization Process**
```mermaid
flowchart TD
    Method["Method Call"] --> Receiver["Determine Receiver Type"]
    Receiver --> TypeArgs["Collect Type Arguments"]
    TypeArgs --> Signature["Create Signature"]
    Signature --> Cache{"In Cache?"}
    Cache -->|Yes| Cached["Return Cached Index"]
    Cache -->|No| Specialize["Specialize Method"]
    
    Specialize --> ParentClass["Ensure Parent Class Exists"]
    ParentClass --> TypeEnv["Build Type Environment"]
    TypeEnv --> Mangle["Generate Mangled Name"]
    Mangle --> PoolEntry["Create Pool Function Entry"]
    PoolEntry --> AddToClass["Add to Parent Class"]
    AddToClass --> CacheResult["Cache Result"]
    CacheResult --> Return["Return Pool Index"]
```

Sources: [crates/compiler/backend/src/monomorph.rs:219-246](), [crates/compiler/backend/src/monomorph.rs:164-217]()

### Name Mangling

The monomorphizer generates unique names for specialized functions and methods using mangling schemes that encode type information:

- **Free Functions**: `{name}{type_args};{param_types}` (if not native/exec)
- **Methods**: `{name}{type_args};{param_types}` (if not native/callback/base_native)
- **Type Encoding**: Uses `MangledType`, `MangledFreeFunction`, and `MangledMethod` formatters

Sources: [crates/compiler/backend/src/monomorph.rs:965-1061]()

## Backlog Processing and Dependency Resolution

The monomorphization process uses a backlog system to handle dependencies between specialized items. Items are processed incrementally, with dependent items added to backlogs for later processing.

**Backlog Processing Cycle**
```mermaid
flowchart TD
    Start["Start Backlog Processing"] --> HasWork{"Has Backlog?"}
    HasWork -->|No| Complete["Processing Complete"]
    HasWork -->|Yes| ProcessClasses["Process Unmarked Classes"]
    
    ProcessClasses --> ClassMethods["Generate Class Methods"]
    ClassMethods --> ProcessMethods["Process Unmarked Methods"]
    ProcessMethods --> ProcessFunctions["Process Unmarked Functions"]
    ProcessFunctions --> HasWork
    
    ClassMethods --> Dependencies["May Add Dependencies"]
    Dependencies --> Backlog["Add to Backlog"]
    Backlog --> HasWork
```

Sources: [crates/compiler/backend/src/monomorph.rs:95-162]()

### IncrementalMap Processing

The `IncrementalMap` data structure tracks processing state:

- `pos`: Current position in the processing queue
- `next_unmarked()`: Returns the next unprocessed item
- `has_backlog()`: Checks if more items need processing

This enables the monomorphizer to process items in dependency order, ensuring that required types and methods are available when needed.

Sources: [crates/compiler/backend/src/monomorph.rs:846-887]()

## Pool Generation and Assembly Integration

The monomorphization phase generates pool entries that serve as input to the bytecode assembly phase. Each specialized item gets a corresponding pool entry with resolved type information.

### Pool Entry Generation

| Item Type | Pool Entry Type | Key Information |
|-----------|----------------|-----------------|
| Classes | `PoolClass` | Type parameters resolved, field types specialized |
| Methods | `PoolFunction` | Parameter types resolved, return type specialized |
| Free Functions | `PoolFunction` | Static functions with specialized signatures |
| Types | `PoolType` | Concrete type representations for the runtime |
| Enums | `PoolEnum` | Sized enum entries with variant information |

The assembly phase consumes these pool entries to generate bytecode instructions that reference the specialized items by their pool indices.

Sources: [crates/compiler/backend/src/monomorph.rs:598-656](), [crates/compiler/backend/src/monomorph.rs:658-694]()

### Integration with Assembly

The `Monomorphizer` is passed to the assembly phase through the `block_builder` function, allowing the assembler to request additional specializations as needed during bytecode generation:

- Type specialization for instruction operands
- Method resolution for call instructions  
- Class instantiation for object creation
- Field access resolution for concrete types

Sources: [crates/compiler/backend/src/assemble.rs:22-44](), [crates/compiler/backend/src/assemble.rs:378-390]()

---

