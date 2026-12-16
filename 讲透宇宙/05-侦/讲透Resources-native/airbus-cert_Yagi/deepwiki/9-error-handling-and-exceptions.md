<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 9 Error Handling and Exceptions · fetched 2026-11-16 -->

# Error Handling and Exceptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/x86_payload_16bits_test.cc](tests/x86_payload_16bits_test.cc)
- [yagi/include/exception.hh](yagi/include/exception.hh)
- [yagi/src/exception.cc](yagi/src/exception.cc)
- [yagi/src/idatype.cc](yagi/src/idatype.cc)

</details>



This page documents Yagi's comprehensive error handling system, which provides specific exception types for different failure modes during decompilation. The system is built around a hierarchical exception model that helps identify and debug issues across the integration between IDA Pro, Ghidra, and the decompilation process.

For information about logging and debugging output during decompilation, see page [8](#8).

## Exception Hierarchy

Yagi implements a structured exception hierarchy with a base `Error` class and specialized exception types for different failure scenarios.

### Exception Class Hierarchy

```mermaid
classDiagram
    class Error {
        -string m_reason
        +Error(string reason)
        +what() const noexcept
    }
    
    class UnknownTypeError {
        +UnknownTypeError(string typeName)
    }
    
    class SymbolIsNotAFunction {
        +SymbolIsNotAFunction(string functionName)
    }
    
    class TypeIsNotAFunction {
        +TypeIsNotAFunction(string typeName)
    }
    
    class UnableToFindFunction {
        +UnableToFindFunction(uint64_t ea)
    }
    
    class UnableToFindType {
        +UnableToFindType(uint32_t typeId)
    }
    
    class UnknownCallingConvention {
        +UnknownCallingConvention(string funcName)
    }
    
    class UnknownCompiler {
        +UnknownCompiler(uint32_t compilerId)
    }
    
    class UnImplementedFunction {
        +UnImplementedFunction(string funcName)
    }
    
    class NoDefaultCallingConvention {
        +NoDefaultCallingConvention()
    }
    
    class NoMoreData {
        +NoMoreData()
    }
    
    class UnableToFoundGhidraFolder {
        +UnableToFoundGhidraFolder()
    }
    
    Error <|-- UnknownTypeError
    Error <|-- SymbolIsNotAFunction
    Error <|-- TypeIsNotAFunction
    Error <|-- UnableToFindFunction
    Error <|-- UnableToFindType
    Error <|-- UnknownCallingConvention
    Error <|-- UnknownCompiler
    Error <|-- UnImplementedFunction
    Error <|-- NoDefaultCallingConvention
    Error <|-- NoMoreData
    Error <|-- UnableToFoundGhidraFolder
```

Sources: [yagi/include/exception.hh:1-135]()

## Exception Categories

The exception system is organized into logical categories based on the type of failure:

| Category | Exception Classes | Purpose |
|----------|------------------|---------|
| **Type System** | `UnknownTypeError`, `UnableToFindType`, `TypeIsNotAFunction` | Type resolution and validation failures |
| **Symbol Resolution** | `SymbolIsNotAFunction`, `UnableToFindFunction` | Symbol lookup and validation issues |
| **Function Analysis** | `UnknownCallingConvention`, `NoDefaultCallingConvention` | Function signature and calling convention problems |
| **Architecture Support** | `UnknownCompiler` | Unsupported compiler or architecture configurations |
| **Data Access** | `NoMoreData` | Insufficient data for decompilation |
| **Installation** | `UnableToFoundGhidraFolder` | Missing or incorrect Yagi installation |
| **Implementation** | `UnImplementedFunction` | Features not yet implemented |

Sources: [yagi/include/exception.hh:34-132]()

## Base Exception Class

The `Error` class serves as the foundation for all Yagi exceptions:

```cpp
class Error : public std::exception
{
protected:
    std::string m_reason;
public:
    explicit Error(std::string reason);
    virtual char const* what() const noexcept override;
};
```

### Key Features

- **Standard Compliance**: Inherits from `std::exception` for compatibility with standard exception handling
- **Message Storage**: Maintains error details in `m_reason` member variable
- **Formatted Output**: Provides `what()` method for retrieving human-readable error messages

Sources: [yagi/include/exception.hh:12-32](), [yagi/src/exception.cc:8-18]()

## Exception Flow During Decompilation

The following diagram shows how exceptions propagate through the decompilation process:

### Decompilation Exception Flow

```mermaid
sequenceDiagram
    participant User
    participant Plugin["Yagi Plugin"]
    participant Arch["YagiArchitecture"]
    participant TypeMgr["TypeManager"]
    participant SymMgr["SymbolManager"]
    participant Ghidra["Ghidra Engine"]
    
    User->>Plugin: "Decompile function"
    Plugin->>Arch: "decompile(address)"
    
    alt Symbol Resolution Failure
        Arch->>SymMgr: "find_function(address)"
        SymMgr-->>Arch: "throw UnableToFindFunction"
        Arch-->>Plugin: "Exception propagated"
        Plugin-->>User: "Error displayed"
    else Type Resolution Failure
        Arch->>TypeMgr: "resolve_type(typeName)"
        TypeMgr-->>Arch: "throw UnknownTypeError"
        Arch-->>Plugin: "Exception propagated"
        Plugin-->>User: "Error displayed"
    else Calling Convention Error
        Arch->>Ghidra: "analyze_function()"
        Ghidra->>Arch: "getCallingConv()"
        Arch-->>Plugin: "throw UnknownCallingConvention"
        Plugin-->>User: "Error displayed"
    else Installation Error
        Plugin->>Arch: "init()"
        Arch-->>Plugin: "throw UnableToFoundGhidraFolder"
        Plugin-->>User: "Installation error"
    end
```

Sources: [yagi/src/exception.cc:48-117](), [yagi/src/idatype.cc:87-105]()

## Specific Exception Types

### Type-Related Exceptions

#### UnknownTypeError
Thrown when a type cannot be resolved from the database.

```cpp
UnknownTypeError::UnknownTypeError(const std::string& typeName)
    : Error("")
{
    std::stringstream ss(m_reason);
    ss << "Unknown type : " << typeName;
    m_reason = ss.str();
}
```

#### UnableToFindType
Thrown when a specific type ID cannot be found in the cache.

```cpp
UnableToFindType::UnableToFindType(uint32_t typeId)
    : Error("")
{
    std::stringstream ss(m_reason);
    ss << "Unable to find a type " << typeId << " in cache";
    m_reason = ss.str();
}
```

#### TypeIsNotAFunction
Thrown when attempting to access a type as a function when it's not.

Sources: [yagi/src/exception.cc:21-63]()

### Symbol-Related Exceptions

#### UnableToFindFunction
Thrown when a function cannot be located at a specified address.

```cpp
UnableToFindFunction::UnableToFindFunction(uint64_t ea)
    : Error("")
{
    std::stringstream ss(m_reason);
    ss << "Unable to find a function at  " << to_hex(ea);
    m_reason = ss.str();
}
```

#### SymbolIsNotAFunction
Thrown when a symbol exists but is not associated with a function.

Sources: [yagi/src/exception.cc:30-54]()

### Function Analysis Exceptions

#### UnknownCallingConvention
Thrown when the calling convention for a function cannot be determined. This is commonly seen in the `IdaFuncInfo::getCallingConv()` method:

```cpp
std::string IdaFuncInfo::getCallingConv() const
{
    func_type_data_t funcInfo;
    if (!m_info.m_type.get_func_details(&funcInfo))
    {
        throw UnknownCallingConvention(m_info.getName());
    }
    
    switch (funcInfo.get_cc())
    {
        // ... handle known calling conventions
        case CM_CC_INVALID:
        case CM_CC_UNKNOWN:
        default:
            throw UnknownCallingConvention(m_info.getName());
    }
}
```

Sources: [yagi/src/exception.cc:66-72](), [yagi/src/idatype.cc:82-106]()

### System-Level Exceptions

#### UnableToFoundGhidraFolder
Critical installation error thrown when Ghidra components cannot be located.

#### NoMoreData
Thrown when the loader cannot retrieve expected data, causing decompilation cancellation.

#### UnknownCompiler
Thrown when an unsupported compiler ID is encountered.

Sources: [yagi/src/exception.cc:75-117]()

## Exception Usage Patterns

### Common Exception Throwing Locations

```mermaid
flowchart TD
    Init["Plugin Initialization"] --> CheckGhidra{"Ghidra folder exists?"}
    CheckGhidra -->|No| ThrowGhidra["throw UnableToFoundGhidraFolder"]
    
    Decompile["Function Decompilation"] --> FindFunc{"Function found?"}
    FindFunc -->|No| ThrowFunc["throw UnableToFindFunction"]
    FindFunc -->|Yes| CheckType{"Type valid?"}
    CheckType -->|No| ThrowType["throw UnknownTypeError"]
    CheckType -->|Yes| GetCC{"Get calling convention"}
    GetCC --> CCValid{"CC recognized?"}
    CCValid -->|No| ThrowCC["throw UnknownCallingConvention"]
    
    LoadData["Data Loading"] --> DataAvail{"Data available?"}
    DataAvail -->|No| ThrowData["throw NoMoreData"]
```

Sources: [yagi/src/exception.cc:1-118](), [yagi/src/idatype.cc:1-365]()

### Exception Handling Best Practices

1. **Specific Exceptions**: Use the most specific exception type for each error condition
2. **Meaningful Messages**: Include relevant context (addresses, type names, function names) in error messages
3. **Proper Propagation**: Allow exceptions to propagate up the call stack to appropriate handling points
4. **Resource Cleanup**: Ensure proper cleanup in exception scenarios using RAII patterns

## Error Message Formatting

All exceptions use `std::stringstream` for consistent message formatting and include relevant contextual information:

- **Addresses**: Formatted using `to_hex()` helper function
- **Names**: Include function names, type names, or other identifiers
- **IDs**: Include numeric identifiers for types, compilers, etc.

Sources: [yagi/src/exception.cc:24-116]()

---

