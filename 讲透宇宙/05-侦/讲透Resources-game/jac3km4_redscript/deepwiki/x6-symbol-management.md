<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · extra page Symbol Management · fetched 2026-11-16 -->

# Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/stages/resolution/derive_new.rs](crates/compiler/frontend/src/stages/resolution/derive_new.rs)
- [crates/compiler/frontend/src/symbols.rs](crates/compiler/frontend/src/symbols.rs)
- [crates/io/src/index.rs](crates/io/src/index.rs)
- [crates/syntax/ast/src/ast.rs](crates/syntax/ast/src/ast.rs)

</details>



## Purpose and Scope

Symbol Management is the compiler frontend subsystem responsible for maintaining a comprehensive catalog of all program elements - types, functions, methods, fields, and their relationships. This system transforms syntactic declarations from the AST into a semantic representation suitable for type checking, name resolution, and code generation.

For information about the AST structures that feed into symbol management, see [Parsing and AST](#4.2.1). For details on how symbols are used during type inference, see [Name Resolution and Type Inference](#4.2.3).

## Core Symbol Table Architecture

The symbol management system centers around the `Symbols` struct, which serves as the primary registry for all program elements during compilation.

```mermaid
graph TD
    Symbols["Symbols&lt;'ctx&gt;"] --> TypesMap["types: HashMap&lt;TypeId, TypeDef&gt;"]
    Symbols --> FreeFuncs["free_funcs: FreeFunctionMap"]
    
    TypesMap --> TypeDef["TypeDef&lt;'ctx&gt;"]
    TypeDef --> TypeParams["params: Box&lt;[CtxVar]&gt;"]
    TypeDef --> Schema["schema: TypeSchema"]
    TypeDef --> Documentation["doc: Box&lt;[&str]&gt;"]
    
    Schema --> Aggregate["Aggregate (classes/structs)"]
    Schema --> Enum["Enum (enumerations)"]
    Schema --> Primitive["Primitive (built-in types)"]
    
    FreeFuncs --> FreeFunction["FreeFunction&lt;'ctx&gt;"]
```

**Symbol Table Components**

Sources: [crates/compiler/frontend/src/symbols.rs:19-23](), [crates/compiler/frontend/src/symbols.rs:286-309]()

The `Symbols` struct maintains two primary collections:

| Component | Type | Purpose |
|-----------|------|---------|
| `types` | `HashMap<TypeId, TypeDef>` | Maps type identifiers to their complete definitions |
| `free_funcs` | `FreeFunctionMap` | Organizes standalone functions by name with overload support |

## Type System Representation

The symbol management system represents types through a hierarchical schema that distinguishes between different categories of types.

```mermaid
graph TB
    TypeSchema["TypeSchema&lt;'ctx&gt;"] --> AggregateSchema["Aggregate"]
    TypeSchema --> EnumSchema["Enum"] 
    TypeSchema --> PrimitiveSchema["Primitive"]
    
    AggregateSchema --> AggregateStruct["Aggregate&lt;'ctx&gt;"]
    AggregateStruct --> BaseType["base: Option&lt;TypeApp&gt;"]
    AggregateStruct --> Fields["fields: FieldMap"]
    AggregateStruct --> Methods["methods: MethodMap"]
    AggregateStruct --> Flags["flags: AggregateFlags"]
    
    EnumSchema --> EnumStruct["Enum&lt;'ctx&gt;"]
    EnumStruct --> Variants["variants: IndexMap&lt;&str, i64&gt;"]
    
    Fields --> FieldMap["FieldMap&lt;'ctx&gt;"]
    FieldMap --> Field["Field&lt;'ctx&gt;"]
    Field --> FieldType["typ: Type"]
    Field --> FieldFlags["flags: FieldFlags"]
    Field --> Properties["properties: Box&lt;[(Cow&lt;str&gt;, Cow&lt;str&gt;)]&gt;"]
```

**Type Definition Structure**

Sources: [crates/compiler/frontend/src/symbols.rs:304-364](), [crates/compiler/frontend/src/symbols.rs:366-401](), [crates/compiler/frontend/src/symbols.rs:433-516]()

Each `TypeDef` encapsulates:
- **Type Parameters**: Generic type variables with variance annotations
- **Schema**: The actual type structure (aggregate, enum, or primitive)
- **Documentation**: Associated documentation strings

**Aggregate Types** represent classes and structs with:
- **Inheritance**: Optional base type through `TypeApp`
- **Fields**: Organized through `FieldMap` with indexed access
- **Methods**: Managed via `MethodMap` supporting overloads
- **Flags**: Compilation attributes (native, abstract, final, etc.)

## Function Management

The symbol system provides sophisticated function management supporting both free functions and methods with overloading capabilities.

```mermaid
graph TD
    FunctionMap["FunctionMap&lt;N, V&gt;"] --> IndexMapStructure["map: IndexMap&lt;N, Slab&lt;V&gt;&gt;"]
    
    IndexMapStructure --> NameIndex["Name Index"]
    IndexMapStructure --> OverloadSlab["Overload Slab"]
    
    OverloadSlab --> FunctionIndex["FunctionIndex"]
    FunctionIndex --> ItemIndex["item_index: usize"]
    FunctionIndex --> OverloadIndex["overload_index: usize"]
    
    FreeFunctionMap["FreeFunctionMap"] --> QualifiedName["QualifiedName&lt;'ctx&gt;"]
    FreeFunctionMap --> FreeFunction["FreeFunction&lt;'ctx&gt;"]
    
    MethodMap["MethodMap"] --> MethodName["&str"]
    MethodMap --> Method["Method&lt;'ctx&gt;"]
    
    FunctionType["FunctionType&lt;'ctx&gt;"] --> TypeParameters["type_params: Box&lt;[CtxVar]&gt;"]
    FunctionType --> Parameters["params: Box&lt;[Param]&gt;"]
    FunctionType --> ReturnType["return_type: Type"]
```

**Function Organization**

Sources: [crates/compiler/frontend/src/symbols.rs:572-643](), [crates/compiler/frontend/src/symbols.rs:806-888](), [crates/compiler/frontend/src/symbols.rs:722-794]()

The `FunctionMap` structure enables efficient function lookup and overload resolution:

- **Two-Level Indexing**: Functions are first indexed by name, then by overload within a `Slab`
- **Stable Indices**: `FunctionIndex` provides stable references combining item and overload positions
- **Overload Support**: Multiple function signatures can exist under the same name

**Function Types** capture complete signatures including:
- **Generic Parameters**: Type variables with constraints
- **Parameter List**: Typed parameters with optional/out/const flags  
- **Return Type**: Complete return type specification

## Symbol Resolution and Access

The symbol table provides multiple access patterns optimized for different compilation phases.

```mermaid
graph LR
    SymbolLookup["Symbol Lookup Operations"] --> TypeLookup["get_type(TypeId)"]
    SymbolLookup --> FieldLookup["get_field(FieldId)"]
    SymbolLookup --> MethodLookup["get_method(MethodId)"]
    SymbolLookup --> FreeFuncLookup["get_free_function(FreeFunctionIndex)"]
    
    TypeLookup --> TypeDef["TypeDef&lt;'ctx&gt;"]
    FieldLookup --> FieldNameAndDef["(&str, &Field)"]
    MethodLookup --> MethodNameAndDef["(&str, &Method)"]
    FreeFuncLookup --> FuncNameAndDef["(&QualifiedName, &FreeFunction)"]
    
    MethodQueries["Method Queries"] --> QueryByName["query_methods_by_name(TypeId, &str)"]
    MethodQueries --> QueryAll["query_methods(TypeId)"]
    
    QueryByName --> MethodIterator["Iterator&lt;MethodEntry&gt;"]
    QueryAll --> MethodIterator
    
    InheritanceOps["Inheritance Operations"] --> BaseIter["base_iter(TypeId)"]
    InheritanceOps --> IsSubtype["is_subtype(TypeId, TypeId)"]
    InheritanceOps --> LUB["lub(TypeId, TypeId)"]
    InheritanceOps --> GLB["glb(TypeId, TypeId)"]
```

**Symbol Access Patterns**

Sources: [crates/compiler/frontend/src/symbols.rs:94-154](), [crates/compiler/frontend/src/symbols.rs:210-237](), [crates/compiler/frontend/src/symbols.rs:170-200]()

The symbol table supports several access patterns:

| Operation | Purpose | Return Type |
|-----------|---------|-------------|
| `get_type` | Direct type lookup | `Option<&TypeDef>` |
| `get_field` | Field resolution by ID | `Option<(&str, &Field)>` |
| `get_method` | Method resolution by ID | `Option<(&str, &Method)>` |
| `query_methods_by_name` | Method lookup with inheritance | `Iterator<MethodEntry>` |

**Inheritance Support** includes:
- **Base Iteration**: Walking inheritance hierarchies via `base_iter`
- **Subtype Checking**: Determining type relationships with `is_subtype`
- **Type Lattice Operations**: Computing least upper bound (LUB) and greatest lower bound (GLB)

## Symbol Identification and Indexing

The symbol system uses a comprehensive indexing scheme to provide stable, typed references to program elements.

```mermaid
graph TD
    SymbolIds["Symbol Identification"] --> TypeId["TypeId&lt;'ctx&gt;"]
    SymbolIds --> MethodId["MethodId&lt;'ctx&gt;"]
    SymbolIds --> FieldId["FieldId&lt;'ctx&gt;"]
    SymbolIds --> FreeFunctionIndex["FreeFunctionIndex"]
    
    MethodId --> ParentType["parent: TypeId"]
    MethodId --> FuncIndex["index: FunctionIndex"]
    
    FieldId --> FieldParent["parent: TypeId"]
    FieldId --> FieldIndex["index: FieldIndex"]
    
    FunctionIndex --> ItemIdx["item_index: usize"]
    FunctionIndex --> OverloadIdx["overload_index: usize"]
    
    FreeFunctionIndex --> WrappedFuncIndex["FunctionIndex"]
```

**Index Types and Structure**

Sources: [crates/compiler/frontend/src/symbols.rs:646-689](), [crates/compiler/frontend/src/symbols.rs:691-720]()

The indexing system provides:

- **Hierarchical IDs**: `MethodId` and `FieldId` combine parent type with local index
- **Stable References**: Indices remain valid throughout compilation
- **Type Safety**: Each index type is specific to its symbol category
- **Efficient Access**: Direct indexing without string-based lookups

## Integration with Compilation Pipeline

Symbol management bridges the gap between syntactic analysis and semantic processing in the compiler pipeline.

```mermaid
graph TB
    AST["AST (syntax-ast)"] --> SymbolBuilder["Symbol Builder"]
    SymbolBuilder --> Symbols["Symbols&lt;'ctx&gt;"]
    
    Symbols --> NameResolution["Name Resolution"]
    Symbols --> TypeInference["Type Inference"]
    Symbols --> CodeGeneration["Code Generation"]
    
    PredefinedTypes["Predefined Types"] --> SymbolsWithDefaults["with_default_types()"]
    SymbolsWithDefaults --> PrimitiveTypes["Primitive Types (String, Int32, Bool, etc.)"]
    SymbolsWithDefaults --> GenericTypes["Generic Types (Array&lt;T&gt;, Ref&lt;T&gt;, etc.)"]
    SymbolsWithDefaults --> BaseTypes["Base Types (IScriptable)"]
    
    Symbols --> QueryInterface["Query Interface"]
    QueryInterface --> TypeChecking["Type Checking"]
    QueryInterface --> MethodResolution["Method Resolution"]
    QueryInterface --> OverloadResolution["Overload Resolution"]
```

**Pipeline Integration**

Sources: [crates/compiler/frontend/src/symbols.rs:25-92](), [crates/compiler/frontend/src/symbols.rs:240-284]()

The symbol table integrates with the compilation pipeline through:

**Initialization**: The `with_default_types` method populates the symbol table with:
- Built-in primitive types (`String`, `Int32`, `Bool`, etc.)
- Generic container types (`Array<T>`, `Ref<T>`, `Wref<T>`)
- Static array types for fixed-size arrays
- Base framework types (`IScriptable`)

**Compilation Phases**: Symbols support multiple compiler stages:
- **Name Resolution**: Converting identifiers to symbol references
- **Type Inference**: Providing type information for inference algorithms  
- **Code Generation**: Supplying metadata for bytecode emission

**Query Operations**: The symbol table provides rich querying capabilities for:
- Method lookup with inheritance traversal
- Overload resolution based on argument types
- Type relationship checking for subtyping

Sources: [crates/compiler/frontend/src/symbols.rs:1-1347](), [crates/syntax/ast/src/ast.rs:1-1531]()

---

