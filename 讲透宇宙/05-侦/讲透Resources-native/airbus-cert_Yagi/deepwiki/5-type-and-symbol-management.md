<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 5 Type and Symbol Management · fetched 2026-11-16 -->

# Type and Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/symbolinfo.hh](yagi/include/symbolinfo.hh)
- [yagi/include/typeinfo.hh](yagi/include/typeinfo.hh)
- [yagi/src/scope.cc](yagi/src/scope.cc)
- [yagi/src/symbolinfo.cc](yagi/src/symbolinfo.cc)
- [yagi/src/typemanager.cc](yagi/src/typemanager.cc)

</details>



This document covers Yagi's sophisticated system for managing program types and symbols during decompilation. The type and symbol management system serves as a bridge between IDA Pro's database and Ghidra's internal representation, handling type conversion, symbol resolution, and scope management throughout the decompilation process.

For information about the broader decompilation workflow, see [Core Decompilation Engine](#3). For details about specific actions that operate on symbols and types, see [Action System](#6).

## Overview

The type and symbol management system consists of several key components that work together to provide seamless integration between IDA Pro's symbol database and Ghidra's decompiler:

- **TypeManager**: Converts type information from IDA's format to Ghidra's internal type system
- **YagiScope**: Manages symbol resolution and provides a unified interface for symbol lookup
- **Symbol and Type Info Factories**: Abstract interfaces for accessing symbol and type information from the underlying database
- **Memory Location Management**: Tracks variable names and types at specific memory locations during decompilation

```mermaid
graph TB
    subgraph "IDA Pro Database"
        IDASYM["IDA Symbol Database"]
        IDATYPE["IDA Type Database"]
        IDAFUNC["IDA Function Database"]
    end
    
    subgraph "Yagi Bridge Layer"
        SYMBFACT["SymbolInfoFactory"]
        TYPEFACT["TypeInfoFactory"]
        SYMBINFO["SymbolInfo"]
        TYPEINFO["TypeInfo"]
    end
    
    subgraph "Ghidra Integration"
        YAGISCOPE["YagiScope"]
        TYPEMGR["TypeManager"]
        PROXY["ScopeInternal m_proxy"]
        GHIDRATYPE["Ghidra Datatype"]
    end
    
    subgraph "Decompilation Process"
        FUNCDATA["Funcdata"]
        SYMBOL["Symbol"]
        VARNODE["Varnode"]
    end
    
    IDASYM --> SYMBFACT
    IDATYPE --> TYPEFACT
    IDAFUNC --> SYMBFACT
    
    SYMBFACT --> SYMBINFO
    TYPEFACT --> TYPEINFO
    
    SYMBINFO --> YAGISCOPE
    TYPEINFO --> TYPEMGR
    
    YAGISCOPE --> PROXY
    TYPEMGR --> GHIDRATYPE
    
    YAGISCOPE --> FUNCDATA
    TYPEMGR --> FUNCDATA
    PROXY --> SYMBOL
    GHIDRATYPE --> VARNODE
    
    style YAGISCOPE fill:#e1f5fe
    style TYPEMGR fill:#f3e5f5
```

**Sources:** [yagi/src/typemanager.cc:1-246](), [yagi/src/scope.cc:1-474](), [yagi/include/symbolinfo.hh:1-230](), [yagi/include/typeinfo.hh:1-219]()

## TypeManager Architecture

The `TypeManager` class serves as the primary interface for type conversion between IDA Pro's type system and Ghidra's internal type representation. It inherits from Ghidra's `TypeFactory` and provides specialized parsing capabilities.

### Type Conversion Flow

```mermaid
sequenceDiagram
    participant Ghidra as "Ghidra Decompiler"
    participant TypeMgr as "TypeManager"
    participant Factory as "TypeInfoFactory"
    participant Parser as "parseTypeInfo"
    participant Cache as "Type Cache"
    
    Ghidra->>TypeMgr: "findById(name, id, size)"
    TypeMgr->>Cache: "findByIdLocal(name, id)"
    alt "Type cached"
        Cache-->>TypeMgr: "Cached Datatype"
    else "Type not cached"
        TypeMgr->>Factory: "build(name)"
        Factory-->>TypeMgr: "TypeInfo object"
        TypeMgr->>Parser: "parseTypeInfo(typeInfo)"
        Parser-->>TypeMgr: "Ghidra Datatype"
    end
    TypeMgr-->>Ghidra: "Datatype result"
```

**Sources:** [yagi/src/typemanager.cc:17-34]()

### Supported Type Conversions

The `TypeManager::parseTypeInfo` method handles conversion for the following type categories:

| Type Category | IDA Source | Ghidra Target | Handler Method |
|--------------|------------|---------------|----------------|
| Pointer Types | IDA pointer types | `TypePointer` | [typemanager.cc:87-97]() |
| Boolean Types | IDA bool types | `TypeBase(TYPE_BOOL)` | [typemanager.cc:99-104]() |
| Unicode Types | IDA unicode types | `TypeUnicode` | [typemanager.cc:106-111]() |
| Character Types | IDA char types | `TypeChar` | [typemanager.cc:113-118]() |
| Integer Types | IDA integer types | `TypeBase(TYPE_INT)` | [typemanager.cc:120-125]() |
| Float Types | IDA float types | `TypeBase(TYPE_FLOAT)` | [typemanager.cc:127-132]() |
| Struct Types | IDA structures | `TypeStruct` | [typemanager.cc:134-148]() |
| Function Types | IDA function signatures | `TypeCode` | [typemanager.cc:162-166]() |
| Array Types | IDA arrays | `TypeArray` | [typemanager.cc:168-183]() |
| Void Types | IDA void types | `TypeBase(TYPE_VOID)` | [typemanager.cc:150-160]() |

**Sources:** [yagi/src/typemanager.cc:83-193]()

### Function Type Processing

Function types require special handling due to calling convention management and parameter processing:

```mermaid
graph TD
    FUNCTYPE["FuncInfo from TypeInfoFactory"]
    PROTOTYPE["getFuncPrototype()"]
    RETTYPE["Extract Return Type"]
    PARAMS["Extract Parameter Types"]
    CALLCONV["getCallingConv()"]
    
    FUNCTYPE --> PROTOTYPE
    PROTOTYPE --> RETTYPE
    PROTOTYPE --> PARAMS
    FUNCTYPE --> CALLCONV
    
    CALLCONV --> CCCHECK{"Calling Convention Valid?"}
    CCCHECK -->|"Yes"| USECC["Use Specified CC"]
    CCCHECK -->|"No"| DEFAULTCC["Use Default CC"]
    
    DEFAULTCC --> ARCHDEFAULT["m_archi->getDefaultCC()"]
    ARCHDEFAULT --> FALLBACK["First Available CC"]
    
    USECC --> TYPECODE["getTypeCode(model, retType, paramTypes)"]
    FALLBACK --> TYPECODE
    
    TYPECODE --> RESULT["TypeCode with Prototype"]
```

**Sources:** [yagi/src/typemanager.cc:37-80]()

## YagiScope Symbol Resolution

The `YagiScope` class implements Ghidra's `Scope` interface and serves as the primary symbol resolution mechanism. It delegates most operations to an internal `ScopeInternal` proxy while providing custom logic for IDA Pro integration.

### Symbol Lookup Architecture

```mermaid
graph TB
    subgraph "Symbol Lookup Entry Points"
        FINDFUNC["findFunction(addr)"]
        FINDCONT["findContainer(addr, size)"]
        FINDEXT["findExternalRef(addr)"]
        FINDLABEL["findCodeLabel(addr)"]
    end
    
    subgraph "Resolution Process"
        PROXY["m_proxy ScopeInternal"]
        SYMBDB["getSymbolDatabase()"]
        FACTORY["getTypeInfoFactory()"]
    end
    
    subgraph "Symbol Creation"
        ADDFUNC["addFunction()"]
        ADDEXT["addExternalRef()"]
        ADDLABEL["addCodeLabel()"]
        ADDSYMB["addSymbol()"]
    end
    
    subgraph "Post-Processing"
        INJECT["setInjectAttribute()"]
        UPDATE["TypeManager::update()"]
        READONLY["setAttribute(readonly)"]
    end
    
    FINDFUNC --> PROXY
    FINDCONT --> PROXY
    FINDEXT --> PROXY
    FINDLABEL --> PROXY
    
    PROXY -->|"Cache Miss"| SYMBDB
    SYMBDB --> FACTORY
    
    SYMBDB --> ADDFUNC
    SYMBDB --> ADDEXT
    SYMBDB --> ADDLABEL
    SYMBDB --> ADDSYMB
    
    ADDFUNC --> INJECT
    ADDFUNC --> UPDATE
    ADDSYMB --> READONLY
```

**Sources:** [yagi/src/scope.cc:23-59](), [yagi/src/scope.cc:79-154]()

### Symbol Type Classification

The system classifies symbols into distinct categories based on their properties:

```mermaid
graph TD
    SYMBOLINFO["SymbolInfo::getType()"]
    
    SYMBOLINFO --> ISFUNC{"isFunction()"}
    SYMBOLINFO --> ISLABEL{"isLabel()"}
    SYMBOLINFO --> ISIMPORT{"isImport()"}
    
    ISFUNC -->|"true"| FUNCTYPE["Type::Function"]
    ISLABEL -->|"true"| LABELTYPE["Type::Label"]
    ISIMPORT -->|"true"| IMPORTTYPE["Type::Import"]
    
    ISFUNC -->|"false"| ISLABEL
    ISLABEL -->|"false"| ISIMPORT
    ISIMPORT -->|"false"| OTHERTYPE["Type::Other"]
    
    FUNCTYPE --> FUNCHANDLER["addFunction(addr, name)"]
    LABELTYPE --> LABELHANDLER["addCodeLabel(addr, name)"]
    IMPORTTYPE --> IMPORTHANDLER["addExternalRef(addr, name)"]
    OTHERTYPE --> TYPEBUILDER["Build with TypeInfoFactory"]
```

**Sources:** [yagi/src/symbolinfo.cc:30-46](), [yagi/src/scope.cc:110-141]()

## Factory Pattern Implementation

The type and symbol management system uses the factory pattern to abstract access to underlying IDA Pro databases through well-defined interfaces.

### Symbol Information Hierarchy

```mermaid
classDiagram
    class SymbolInfo {
        <<abstract>>
        +uint64_t m_ea
        +string m_name
        +getAddress() uint64_t
        +getName() string
        +getType() Type
        +isFunction() bool*
        +isLabel() bool*
        +isImport() bool*
        +isReadOnly() bool*
        +getFunctionSize() uint64_t*
    }
    
    class FunctionSymbolInfo {
        +unique_ptr~SymbolInfo~ m_symbol
        +getSymbol() SymbolInfo&
        +findStackVar(offset, addrSize) optional~string~*
        +findName(pc, space, offset) optional~string~*
        +saveName(loc, space)*
        +saveType(loc, newType)*
        +clearType(loc) bool*
        +findType(pc, from, offset) optional~TypeInfo~*
    }
    
    class SymbolInfoFactory {
        <<interface>>
        +find(ea) optional~SymbolInfo~*
        +find_function(ea) optional~FunctionSymbolInfo~*
    }
    
    SymbolInfo <|-- "concrete implementations"
    FunctionSymbolInfo *-- SymbolInfo
    SymbolInfoFactory ..> SymbolInfo
    SymbolInfoFactory ..> FunctionSymbolInfo
```

**Sources:** [yagi/include/symbolinfo.hh:13-228]()

### Type Information Hierarchy

```mermaid
classDiagram
    class TypeInfo {
        <<abstract>>
        +getSize() size_t*
        +getName() string*
        +isInt() bool*
        +isBool() bool*
        +isFloat() bool*
        +isVoid() bool*
        +isConst() bool*
        +isChar() bool*
        +isUnicode() bool*
        +toFunc() optional~FuncInfo~*
        +toStruct() optional~StructInfo~*
        +toPtr() optional~PtrInfo~*
        +toArray() optional~ArrayInfo~*
    }
    
    class FuncInfo {
        <<abstract>>
        +isDotDotDot() bool*
        +getFuncPrototype() vector~TypeInfo~*
        +getFuncParamName() vector~string~*
        +getCallingConv() string*
        +getName() string*
    }
    
    class StructInfo {
        <<abstract>>
        +getFields() vector~TypeStructField~*
    }
    
    class PtrInfo {
        <<abstract>>
        +getPointedObject() TypeInfo*
    }
    
    class ArrayInfo {
        <<abstract>>
        +getPointedObject() TypeInfo*
        +getSize() uint64_t*
    }
    
    class TypeInfoFactory {
        <<interface>>
        +build(name) optional~TypeInfo~*
        +build(ea) optional~TypeInfo~*
    }
    
    TypeInfo <|-- "concrete implementations"
    TypeInfo ..> FuncInfo
    TypeInfo ..> StructInfo
    TypeInfo ..> PtrInfo
    TypeInfo ..> ArrayInfo
    TypeInfoFactory ..> TypeInfo
```

**Sources:** [yagi/include/typeinfo.hh:75-218]()

## Memory Location Tracking

The system provides sophisticated tracking of variable names and types at specific memory locations, which is crucial for maintaining consistency between IDA Pro's analysis and Ghidra's decompilation results.

### Variable Management Interface

The `FunctionSymbolInfo` class provides methods for managing local variables within function scope:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `findStackVar` | Locate stack variable by offset | `offset`, `addrSize` |
| `findName` | Find variable name at PC in memory space | `pc`, `space`, `offset` |
| `saveName` | Store variable name for memory location | `MemoryLocation`, `space` |
| `saveType` | Associate type with memory location | `MemoryLocation`, `TypeInfo` |
| `clearType` | Remove type association | `MemoryLocation` |
| `findType` | Retrieve type at memory location | `pc`, `from`, `offset` |

**Sources:** [yagi/include/symbolinfo.hh:156-203]()

## Integration with Decompilation Process

The type and symbol management system integrates tightly with the decompilation workflow, providing just-in-time symbol resolution and type information as the decompiler analyzes code.

### Function Update Process

When the decompiler encounters a function, the `TypeManager::update` method synchronizes the function's type information:

```mermaid
sequenceDiagram
    participant Decompiler as "Ghidra Decompiler"
    participant TypeMgr as "TypeManager"
    participant Factory as "TypeInfoFactory"
    participant FuncData as "Funcdata"
    
    Decompiler->>TypeMgr: "update(funcdata)"
    TypeMgr->>Factory: "build(funcAddress)"
    Factory-->>TypeMgr: "TypeInfo (possibly pointer to function)"
    
    alt "Pointer to Function"
        TypeMgr->>TypeMgr: "Extract pointed function type"
    end
    
    TypeMgr->>TypeMgr: "parseFunc(funcType)"
    TypeMgr->>TypeMgr: "Build TypeCode with prototype"
    TypeMgr->>FuncData: "setPieces(prototype)"
    
    alt "Parameter names available"
        TypeMgr->>FuncData: "Update parameter names"
    end
```

**Sources:** [yagi/src/typemanager.cc:208-245]()

The type and symbol management system forms the foundation for accurate decompilation by ensuring that symbol names, types, and calling conventions are properly translated between IDA Pro's analysis and Ghidra's internal representation.

---

