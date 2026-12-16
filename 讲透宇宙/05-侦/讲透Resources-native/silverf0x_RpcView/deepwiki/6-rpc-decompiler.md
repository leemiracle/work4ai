<!-- source: DeepWiki mcp.deepwiki.com · repo silverf0x/RpcView · page 6 RPC Decompiler · fetched 2026-11-16 -->

# RPC Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcDecompiler/IdlFunction.cpp](RpcDecompiler/IdlFunction.cpp)
- [RpcDecompiler/InternalRpcDecompTypeDefs.cpp](RpcDecompiler/InternalRpcDecompTypeDefs.cpp)
- [RpcDecompiler/InternalsRpcUtils.cpp](RpcDecompiler/InternalsRpcUtils.cpp)
- [RpcDecompiler/internalRpcDecompTypeDefs.h](RpcDecompiler/internalRpcDecompTypeDefs.h)

</details>



The RPC Decompiler is a core component within RpcView that transforms binary RPC (Remote Procedure Call) format strings into human-readable Interface Definition Language (IDL) code. This capability allows users to understand and inspect the structure and behavior of RPC interfaces without requiring access to the original source code.

For information about how the decompiler integrates with other RpcView components, see [RpcCore](#4) and [System Architecture](#2).

## Decompilation Process Overview

The RPC decompiler works by parsing RPC format strings extracted from memory, which contain encoded information about RPC interfaces, procedures, and data types. These format strings follow Microsoft's Network Data Representation (NDR) encoding standards and contain detailed information about function signatures, parameter types, and data structures.

**RPC Decompilation Process Flow**
```mermaid
flowchart TD
    A["Binary RPC Format Strings"] --> B["RPC Decompiler"]
    B --> C["Process Format String Parsing"]
    B --> D["Type Format String Parsing"]
    C --> E["Function Structure Analysis"]
    D --> F["Parameter Type Analysis"]
    E --> G["IDL Function Generation"]
    F --> H["IDL Type Generation"]
    G --> I["Complete IDL Interface"]
    H --> I
```

Sources: [RpcDecompiler/IdlFunction.cpp:58-84](), [RpcDecompiler/InternalRpcDecompTypeDefs.cpp:11-69]()

## Decompiler Architecture

The RPC Decompiler uses a context-based architecture where decompilation information and helper functions are passed through a context structure. It processes both procedure format strings and type format strings to construct an in-memory representation of the RPC interface, which is then translated into IDL.

**Decompiler Component Structure**
```mermaid
classDiagram
    class RpcDecompilerCtxt_T {
        +RpcViewHelper_T* pRpcViewHelper
        +RpcDecompilerInfo_T* pRpcDecompilerInfo
        +RpcModuleInfo_T* pRpcModuleInfo
    }
    
    class IdlFunction {
        +unsigned int m_uProcIdx
        +IdlInterface* m_pIdlInterface
        +PROC_HEADER_T m_ProcHeader
        +std::list~IdlType~ m_listArg
        +decode(void* pCtx)
        +decodeProcHeader(void* pCtx)
        +decodeArguments(void* pCtx)
        +dump(std::ostream& o)
    }
    
    class IdlType {
        +ParamID_E m_paramDescrType
        +ProcFormatStringParam_U m_paramContent
        +decode(void* pCtx)
    }
    
    class IdlInterface {
        +std::list~IdlFunction~ m_listFunction
        +std::string m_strInterfaceName
        +GUID m_interfaceGuid
        +decode(void* pCtx)
        +dump(std::ostream& o)
    }
    
    RpcDecompilerCtxt_T --> IdlInterface : Provides context to
    IdlInterface --> IdlFunction : Contains
    IdlFunction --> IdlType : Contains
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:23-28](), [RpcDecompiler/IdlFunction.cpp:10-18]()

## Format String Parsing

The decompiler processes two main types of format strings:

1. **Procedure Format Strings** - Contain information about procedure signatures, including function names, return types, and parameter lists
2. **Type Format Strings** - Contain information about data types used in parameters

### Procedure Format Parsing

Procedure format strings contain headers and parameter descriptions. The decompiler parses these in stages, first decoding the header, then the parameters.

**Procedure Header Structure**
```mermaid
classDiagram
    class PROC_HEADER_T {
        +OI_HEADER_T oiHeader
        +ExplicitHandle_t explicitHandle
        +OIF_HEADER_T oifheader
        +Win2kExt_Header_t win2KextHeader
    }
    
    class OI_HEADER_T {
        +OI_HEADER_BEGINNING_T beginning
        +DWORD dwRpc_flags
        +OI_HEADER_END_T end
    }
    
    class OIF_HEADER_T {
        +WORD constant_client_buffer_size
        +WORD constant_server_buffer_size
        +INTERPRETER_OPT_FLAGS interpreter_opt_flag
        +BYTE number_of_param
    }
    
    class Win2kExt_Header_t {
        +BYTE extension_version
        +INTERPRETER_OPT_FLAGS2 interpreter_opt_flag2
        +WORD clientCorrHint
        +WORD serverCorrHint
        +WORD notifyIndex
        +FloatDoubleMask_t floatDoubleMask
    }
    
    PROC_HEADER_T --> OI_HEADER_T
    PROC_HEADER_T --> OIF_HEADER_T
    PROC_HEADER_T --> Win2kExt_Header_t
```

The procedure header parsing is performed primarily in the `decodeProcHeader` method, which handles:

- OI header parsing (basic RPC function information)
- Explicit handle processing 
- OIF header parsing (intermediate format details)
- Win32 extension parsing (for newer RPC features)

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:329-335](), [RpcDecompiler/IdlFunction.cpp:132-316]()

### Parameter Format Parsing

After the header, the decompiler processes parameters using various parameter descriptor formats depending on the RPC format version (OI or OIF format).

**Parameter Parsing Process**
```mermaid
flowchart TD
    A["Parameter Format String"] --> B["Determine Parameter Type"]
    B --> C{"Format Type?"}
    C -->|"OI Format"| D["Parse OI Parameter Descriptor"]
    C -->|"OIF Format"| E["Parse OIF Parameter Descriptor"]
    D --> F["Determine Parameter Direction"]
    E --> G["Parse Parameter Attributes"]
    F --> H["Parse Parameter Type"]
    G --> H
    H --> I["Simple Type?"]
    I -->|"Yes"| J["Process Built-in Type"]
    I -->|"No"| K["Process Complex Type"]
    K --> L["Parse Type Format String"]
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:405-411](), [RpcDecompiler/internalRpcDecompTypeDefs.h:478-488](), [RpcDecompiler/IdlFunction.cpp:320-366]()

## Type System

The RPC type system supports a wide range of data types, from simple primitives to complex structures, unions, arrays, and pointers. The decompiler maps these binary type representations to their corresponding IDL types.

**RPC Type Hierarchy**
```mermaid
classDiagram
    class FC_TYPE {
        <<enumeration>>
        FC_ZERO
        FC_BYTE
        FC_CHAR
        FC_SMALL
        FC_USMALL
        FC_WCHAR
        FC_SHORT
        FC_USHORT
        FC_LONG
        FC_ULONG
        FC_FLOAT
        FC_HYPER
        FC_DOUBLE
        FC_ENUM16
        FC_ENUM32
        FC_RP
        FC_UP
        FC_OP
        FC_FP
        FC_STRUCT
        FC_PSTRUCT
        FC_CSTRUCT
        FC_CPSTRUCT
        FC_CVSTRUCT
        FC_BOGUS_STRUCT
        FC_CARRAY
        FC_CVARRAY
        FC_SMFARRAY
        FC_LGFARRAY
        ...
    }
    
    class TypeCategory {
        <<enumeration>>
        Simple Types
        Pointer Types
        Array Types
        Structure Types
        Union Types
        String Types
    }
    
    FC_TYPE --> TypeCategory
```

The decompiler handles different type categories:

| Type Category | FC Type Examples | Description |
|---------------|------------------|-------------|
| Simple Types | FC_BYTE, FC_CHAR, FC_SHORT, FC_LONG | Primitive data types like integers and characters |
| Pointer Types | FC_RP, FC_UP, FC_FP, FC_OP | Reference pointers, unique pointers, full pointers, and object pointers |
| Array Types | FC_CARRAY, FC_CVARRAY, FC_SMFARRAY | Conformant arrays, conformant varying arrays, and fixed arrays |
| Structure Types | FC_STRUCT, FC_PSTRUCT, FC_CSTRUCT | Regular structures, pointer-containing structures, and conformant structures |
| Union Types | FC_ENCAPSULATED_UNION, FC_NON_ENCAPSULATED_UNION | Different forms of discriminated unions |
| String Types | FC_C_CSTRING, FC_BSTRING, FC_WSTRING | Character strings, byte strings, and wide strings |

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:537-649]()

## Special Types Handling

The decompiler includes special handling for complex types like pointers, arrays, and structures.

### Pointer Types

Pointers in RPC can be reference pointers, unique pointers, full pointers, or interface pointers, each with different semantics.

**Pointer Type Structure**
```mermaid
classDiagram
    class PointerTypeContent_U {
        +CommonPtrSimple_t commonPtrSimple
        +CommonPtrComplex_t commonPtrComplex
        +InterfacePtrConstantIID_t interfPtrConstantIID
        +InterfacePtrNonConstantIID_t interfPtrNonConstantIID
        +ByteCountPtrSimple_t byteCountPtrSimple
        +ByteCountPtrComplex_t byteCountPtrComplex
    }
    
    class FC_POINTER_ATTRIBUTE {
        <<enumeration>>
        FC_ALLOCATE_ALL_NODES
        FC_DONT_FREE
        FC_ALLOCED_ON_STACK
        FC_SIMPLE_POINTER
        FC_POINTER_DEREF
        FC_MAYBENULL_SIZEIS
    }
    
    class CommonPtrSimple_t {
        +BYTE pointerType
        +BYTE pointer_attributes
        +BYTE simple_type
        +BYTE pad
    }
    
    class CommonPtrComplex_t {
        +BYTE pointerType
        +BYTE pointer_attributes
        +INT16 offset_to_complex_description
    }
    
    PointerTypeContent_U --> CommonPtrSimple_t
    PointerTypeContent_U --> CommonPtrComplex_t
    CommonPtrSimple_t --> FC_POINTER_ATTRIBUTE
    CommonPtrComplex_t --> FC_POINTER_ATTRIBUTE
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:804-819](), [RpcDecompiler/internalRpcDecompTypeDefs.h:879-886]()

### Array Types

The decompiler handles various array types, including fixed-size, conformant, and varying arrays.

**Array Type Structure**
```mermaid
flowchart TD
    A["Array Type"] --> B{"Array Category"}
    B -->|"Fixed-size"| C["SMFixedSizedArrayHeader_t/LGFixedSizedArrayHeader_t"]
    B -->|"Conformant"| D["ConformantArrayHeader_t"]
    B -->|"Conformant Varying"| E["ConformantVaryingArrayHeader_t"]
    B -->|"Varying"| F["SMVaryingArrayHeader_t/LGVaryingArrayHeader_t"]
    B -->|"Complex"| G["ComplexArrayHeader_t"]
    
    C --> H["Element Type"]
    D --> I["Element Type + Conformance Descriptor"]
    E --> J["Element Type + Conformance + Variance Descriptors"]
    F --> K["Element Type + Variance Descriptor"]
    G --> L["Element Type + Complex Conformance"]
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:1016-1035]()

### Correlation Descriptors

Correlation descriptors are used to handle relationships between parameters, such as array sizes or union discriminants.

**Correlation Descriptor Structure**
```mermaid
classDiagram
    class CorrelationDescriptor_U {
        +CorrelationDescriptorNonRobust_t corrDescNonRobust
        +CorrelationDescriptorRobust_t corrDescRobust
    }
    
    class CorrelationDescriptorNonRobust_t {
        +BYTE correlation_type
        +BYTE correlation_operator
        +INT16 offset
    }
    
    class CorrelationDescriptorRobust_t {
        +BYTE correlation_type
        +BYTE correlation_operator
        +INT16 offset
        +NDR_CORRELATION_FLAGS robust_flags
    }
    
    class NDR_CORRELATION_FLAGS {
        +WORD Early: 1
        +WORD Split: 1
        +WORD IsIidIs: 1
        +WORD DontCheck: 1
        +WORD Ranged: 1
        +WORD Unused: 11
    }
    
    CorrelationDescriptor_U --> CorrelationDescriptorNonRobust_t
    CorrelationDescriptor_U --> CorrelationDescriptorRobust_t
    CorrelationDescriptorRobust_t --> NDR_CORRELATION_FLAGS
```

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:725-754](), [RpcDecompiler/internalRpcDecompTypeDefs.h:756-786](), [RpcDecompiler/internalRpcDecompTypeDefs.h:695-711]()

## IDL Code Generation

The final step in the decompilation process is generating IDL code. This is primarily handled by the `dump` methods in the `IdlFunction` class.

**IDL Generation Process**
```mermaid
sequenceDiagram
    participant Function as "IdlFunction"
    participant Type as "IdlType"
    participant Output as "Output Stream"
    
    Function->>Function: getReturnArg()
    Function->>Output: Output return type
    Function->>Output: Output function name
    Function->>Output: Output opening parenthesis
    loop For each argument
        Function->>Type: Check if argument is return
        alt Not return argument
            Function->>Output: Output parameter direction ([in]/[out])
            Function->>Type: Get type info
            Function->>Output: Output parameter type
            Function->>Output: Output parameter name
        end
    end
    Function->>Output: Output closing parenthesis and semicolon
```

The generated IDL includes:
- Function return type
- Function name
- Parameter directions ([in], [out], [in,out])
- Parameter types
- Parameter names

Sources: [RpcDecompiler/IdlFunction.cpp:369-451](), [RpcDecompiler/InternalsRpcUtils.cpp:43-51]()

## Integration with RpcView

The RPC Decompiler integrates with the main RpcView application through the decompiler context structure (`RpcDecompilerCtxt_T`), which provides access to helper functions, decompiler information, and module information.

**Decompiler Integration**
```mermaid
flowchart TD
    A["RpcView Application"] --> B["RpcCoreManager"]
    B --> C["RpcCore"]
    C --> D["RPC Interface Discovery"]
    D --> E["Extract Format Strings"]
    E --> F["RPC Decompiler"]
    F --> G["IdlInterface Creation"]
    G --> H["IdlFunction Creation"]
    H --> I["IdlType Creation"]
    G --> J["Generated IDL Code"]
    J --> K["DecompilationWidget"]
    K --> A
```

The decompiler works with the following main helper functions:
- `RpcGetProcessData` - Reads memory from the target process
- `RpcAlloc`/`RpcFree` - Memory management
- `RpcPrint` - Output generation
- `RpcDebug` - Debugging

These helpers are provided by the RpcViewHelper structure passed through the decompiler context.

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:41-56]()

## Robust Mode Support

The decompiler includes support for handling RPC interfaces compiled with the `/robust` MIDL switch, which adds additional security features to the RPC format strings.

The primary difference is in the correlation descriptors, where robust mode adds additional fields to enhance security:

| Mode | Correlation Descriptor Size | Additional Fields |
|------|----------------------------|------------------|
| Standard | 4 bytes | None |
| Robust | 6 bytes | `NDR_CORRELATION_FLAGS` |

This support allows the decompiler to handle both older and newer RPC interfaces correctly.

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:789](), [RpcDecompiler/internalRpcDecompTypeDefs.h:1038-1039]()

## Error Handling

The decompiler implements error codes and error handling to manage issues that may arise during the decompilation process.

**Decompiler Error Codes**
```mermaid
classDiagram
    class RpcDecompilerErrorCodes_E {
        <<enumeration>>
        RPC_DECOMP_SUCCESS
        RPC_DECOMP_ERROR
        RPC_DECOMP_NULL_PTR
        RPC_DECOMP_NEED_MORE_SOURCE_BYTE
    }
    
    class DECOMP_STATUS {
        <<enumeration>>
        DS_SUCCESS
        DS_ERR
        DS_ERR_IN_DECODE_PROC_HEADER
        DS_ERR_IN_DECODE_PROC_PARAMS
        DS_ERR_INVALID_PARAM
        DS_ERR_UNABLE_TO_READ_MEMORY
        DS_ERR_INVALID_DATA
        DS_ERR_FUNCTION_NOT_PROPERLY_INITIALIZED
    }
    
    RpcDecompilerErrorCodes_E --> DECOMP_STATUS
```

Error handling functions include:
- `RPC_ERROR_FN` - Reports errors
- `RPC_DEBUG_FN` - Provides debug output
- Error status codes returned by decompilation functions

Sources: [RpcDecompiler/internalRpcDecompTypeDefs.h:78-84](), [RpcDecompiler/IdlFunction.cpp:58-84]()

## Function Naming

The decompiler attempts to recover original function names when possible. If the procedure name table is available, function names are extracted from it. Otherwise, generic names based on procedure indices are generated.

```cpp
void IdlFunction::setName(void* pCtx)
{
    // Generate base name with procedure index
    std::stringstream ss;
    ss << "Proc" << std::dec << this->m_uProcIdx;
    
    // If procedure name table is available, append the original name
    if (pRpcDecompilerCtxt->pRpcDecompilerInfo->ppProcNameTable != NULL &&
        pRpcDecompilerCtxt->pRpcDecompilerInfo->ppProcNameTable[this->m_uProcIdx] != NULL) {
        // Append original name
        m_strFunctionName = ss.str() + std::string("_") + convertedName;
        // Replace invalid characters
        std::replace(m_strFunctionName.begin(), m_strFunctionName.end(), ':', '_');
    } else {
        // Use generic name
        m_strFunctionName = ss.str();
    }
}
```

Sources: [RpcDecompiler/IdlFunction.cpp:87-127]()

---

