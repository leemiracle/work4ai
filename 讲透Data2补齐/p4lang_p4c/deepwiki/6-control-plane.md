<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/p4c · page 6 Control Plane · fetched 2026-11-22 -->

# Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [backends/dpdk/CMakeLists.txt](backends/dpdk/CMakeLists.txt)
- [backends/p4tools/CMakeLists.txt](backends/p4tools/CMakeLists.txt)
- [backends/p4tools/cmake/common.cmake](backends/p4tools/cmake/common.cmake)
- [backends/p4tools/common/CMakeLists.txt](backends/p4tools/common/CMakeLists.txt)
- [backends/p4tools/common/control_plane/CMakeLists.txt](backends/p4tools/common/control_plane/CMakeLists.txt)
- [backends/p4tools/modules/testgen/CMakeLists.txt](backends/p4tools/modules/testgen/CMakeLists.txt)
- [cmake/Abseil.cmake](cmake/Abseil.cmake)
- [cmake/Protobuf.cmake](cmake/Protobuf.cmake)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [control-plane/CMakeLists.txt](control-plane/CMakeLists.txt)
- [control-plane/p4RuntimeArchHandler.cpp](control-plane/p4RuntimeArchHandler.cpp)
- [control-plane/p4RuntimeArchHandler.h](control-plane/p4RuntimeArchHandler.h)
- [control-plane/p4RuntimeArchStandard.cpp](control-plane/p4RuntimeArchStandard.cpp)
- [control-plane/p4RuntimeArchStandard.h](control-plane/p4RuntimeArchStandard.h)
- [control-plane/p4RuntimeSerializer.cpp](control-plane/p4RuntimeSerializer.cpp)
- [control-plane/p4RuntimeSerializer.h](control-plane/p4RuntimeSerializer.h)
- [control-plane/typeSpecConverter.cpp](control-plane/typeSpecConverter.cpp)
- [control-plane/typeSpecConverter.h](control-plane/typeSpecConverter.h)
- [test/gtest/p4runtime.cpp](test/gtest/p4runtime.cpp)

</details>



The Control Plane module in `p4c` generates the P4Runtime API from P4 programs. P4Runtime is a standardized control plane interface that enables external controller software to configure and manage P4-programmable data planes at runtime, including programming tables, manipulating counters and registers, and handling packet-in/packet-out operations.

The control plane API generation system is organized into two main topics:

- **[P4Runtime Serialization](#6.1)**: The core two-pass serialization process that converts P4 IR into P4Info protobuf messages. For details, see [P4Runtime Serialization](#6.1).
- **[Architecture-Specific Handlers](#6.2)**: Architecture-specific implementations that customize control plane generation for v1model, PSA, PNA, and other architectures. For details, see [Architecture-Specific Handlers](#6.2).

## Control Plane API Generation Overview

The Control Plane API generation system transforms a P4 program (IR) into a P4Info protobuf message describing the program's control plane interface. The system processes tables, actions, counters, meters, value sets, controller packet metadata, and other control-plane-visible P4 constructs.

**High-Level Architecture**

```mermaid
flowchart TD
    P4Program["IR::P4Program"] --> generateP4Runtime["P4RuntimeSerializer::generateP4Runtime()"]
    
    generateP4Runtime --> createHandler["Create P4RuntimeArchHandlerIface"]
    generateP4Runtime --> createSymbols["Create P4RuntimeSymbolTable"]
    
    subgraph ArchHandlers["Architecture Handlers"]
        V1ModelHandler["P4RuntimeArchHandlerV1Model"]
        PSAHandler["P4RuntimeArchHandlerPSA"]
        PNAHandler["P4RuntimeArchHandlerPNA"]
        UBPFHandler["P4RuntimeArchHandlerUBPF"]
    end
    
    createHandler --> ArchHandlers
    
    createSymbols --> Pass1["Pass 1: Collect Symbols"]
    Pass1 --> collectTableProperties["collectTableProperties()"]
    Pass1 --> collectExternInstance["collectExternInstance()"]
    Pass1 --> collectExternFunction["collectExternFunction()"]
    
    collectTableProperties --> SymbolTable["P4RuntimeSymbolTable"]
    collectExternInstance --> SymbolTable
    collectExternFunction --> SymbolTable
    
    SymbolTable --> Pass2["Pass 2: Build P4Info"]
    Pass2 --> addTableProperties["addTableProperties()"]
    Pass2 --> addExternInstance["addExternInstance()"]
    Pass2 --> addExternFunction["addExternFunction()"]
    
    addTableProperties --> P4InfoMsg["p4::config::v1::P4Info"]
    addExternInstance --> P4InfoMsg
    addExternFunction --> P4InfoMsg
    
    P4Program --> TypeSpecConverter["TypeSpecConverter::convert()"]
    TypeSpecConverter --> P4TypeInfo["p4::config::v1::P4TypeInfo"]
    P4TypeInfo --> Pass2
    
    P4InfoMsg --> P4RuntimeAPI["P4RuntimeAPI struct"]
    P4RuntimeAPI --> writers["writers namespace"]
    writers --> Binary["writeTo() - Binary"]
    writers --> JSON["writeJsonTo() - JSON"]
    writers --> Text["writeTextTo() - Text"]
```

Sources:
- [control-plane/p4RuntimeSerializer.cpp:507-523]()
- [control-plane/p4RuntimeSerializer.h:90-142]()
- [control-plane/p4RuntimeArchHandler.h:130-199]()
- [control-plane/typeSpecConverter.cpp:78-83]()

## Key Components

### P4RuntimeSerializer

The entry point for P4Runtime API generation is the `P4RuntimeSerializer` class, which orchestrates the entire process of converting a P4 program to a P4Info message.

```mermaid
classDiagram
    class P4RuntimeSerializer {
        -archHandlerBuilders: map<cstring, P4RuntimeArchHandlerBuilderIface*>
        +get(): P4RuntimeSerializer*
        +registerArch(archName, builder)
        +generateP4Runtime(program, arch): P4RuntimeAPI
        +serializeP4RuntimeIfRequired(program, options)
        +resolveArch(options): cstring
    }
    
    class P4RuntimeAPI {
        +p4Info: ::p4::config::v1::P4Info*
        +entries: ::p4::v1::WriteRequest*
        +jsonPrintOptions: JsonPrintOptions
        +serializeP4InfoTo(destination, format)
        +serializeEntriesTo(destination, format)
    }
    
    P4RuntimeSerializer --> P4RuntimeAPI : creates
```

The `P4RuntimeSerializer` singleton:
1. Determines which architecture handler to use based on the architecture name via `resolveArch` [control-plane/p4RuntimeSerializer.h:126-127]().
2. Creates a symbol table for managing control plane entity IDs.
3. Uses the architecture handler to collect symbols from the P4 program.
4. Generates the P4Info message using the internal analyzer.

Sources:
- [control-plane/p4RuntimeSerializer.h:81-133]()
- [control-plane/p4RuntimeSerializer.cpp:395-420]()

### Architecture Handlers

The architecture handlers implement architecture-specific logic for collecting and processing control plane entities.

```mermaid
classDiagram
    class P4RuntimeArchHandlerIface {
        <<interface>>
        +getControlPlaneName(block): cstring
        +collectTableProperties(symbols, tableBlock)
        +collectExternInstance(symbols, externBlock)
        +collectExternMethod(symbols, externMethod)
        +collectExternFunction(symbols, externFunction)
        +collectAssignmentStatement(symbols, assign)
        +addTableProperties(symbols, p4info, table, tableBlock)
        +addExternInstance(symbols, p4info, externBlock)
        +addExternFunction(symbols, p4info, externFunction)
    }
    
    class P4RuntimeArchHandlerCommon~Arch~ {
        #refMap: ReferenceMap*
        #typeMap: TypeMap*
        #evaluatedProgram: ToplevelBlock*
    }
    
    class P4RuntimeArchHandlerV1Model {
        +collectExternFunction()
        +addTableProperties()
        +addExternFunction()
        +getDigestCall(): std::optional~Digest~
        +getSupportsTimeout(): bool
    }
    
    P4RuntimeArchHandlerIface <|-- P4RuntimeArchHandlerCommon
    P4RuntimeArchHandlerCommon <|-- P4RuntimeArchHandlerV1Model
```

The architecture handlers are responsible for:
- Collecting P4 entities that should be exposed to the control plane.
- Handling architecture-specific control plane constructs (e.g., `digest()` calls in `v1model` [control-plane/p4RuntimeArchStandard.cpp:66-112]().
- Adding architecture-specific properties to P4Info entities (e.g., table idle timeout support [control-plane/p4RuntimeArchStandard.cpp:49-54]().

Sources:
- [control-plane/p4RuntimeArchHandler.h:130-199]()
- [control-plane/p4RuntimeArchStandard.cpp:31-137]()

## Two-Pass Architecture

The P4Runtime API generation follows a two-pass architecture:

**Pass 1: Symbol Collection**
- Architecture handler invokes `collect*()` methods for each P4 construct [control-plane/p4RuntimeArchHandler.h:140-157]().
- Symbols are added to `P4RuntimeSymbolTable` with their types.
- IDs are allocated: user-provided `@id` annotations take precedence, otherwise IDs are auto-generated via hash.

**Pass 2: P4Info Generation**
- Architecture handler invokes `add*()` methods to populate protobuf message [control-plane/p4RuntimeArchHandler.h:166-184]().
- Type conversion occurs via `TypeSpecConverter::convert()` [control-plane/typeSpecConverter.h:77-80]().
- Architecture-specific properties are added to entities.

**Symbol Table and ID Management**

```mermaid
flowchart TD
    Program["IR::P4Program"] --> Pass1Collect["Pass 1: Symbol Collection"]
    
    Pass1Collect --> Tables["P4RT_TABLE symbols"]
    Pass1Collect --> Actions["P4RT_ACTION symbols"]
    Pass1Collect --> ValueSets["P4RT_VALUE_SET symbols"]
    Pass1Collect --> ControllerHeaders["P4RT_CONTROLLER_HEADER symbols"]
    
    Tables --> SymbolTable["P4RuntimeSymbolTable"]
    Actions --> SymbolTable
    ValueSets --> SymbolTable
    ControllerHeaders --> SymbolTable
    
    SymbolTable --> CheckID["Check for @id annotation"]
    CheckID -->|"Has @id"| ValidateID["Validate ID format"]
    CheckID -->|"No @id"| AutoGen["Auto-generate via hash"]
    
    ValidateID --> PrefixID["Add 8-bit type prefix"]
    AutoGen --> PrefixID
    
    PrefixID --> IDFormat["Final ID: type(8) | id(24)"]
```

**ID Allocation Rules:**
1. User-defined IDs from `@id` annotations are preserved if valid [test/gtest/p4runtime.cpp:124-135]().
2. For entities without user-defined IDs, an ID is auto-generated based on a hash of the entity's name [test/gtest/p4runtime.cpp:202]().
3. The final ID format is `[type_prefix(8 bits)][id(24 bits)]` where type_prefix comes from `p4::config::v1::P4Ids` [control-plane/p4RuntimeArchHandler.h:61-95]().

Sources:
- [control-plane/p4RuntimeSerializer.cpp:420-503]()
- [control-plane/p4RuntimeSymbolTable.h]()
- [control-plane/p4RuntimeArchHandler.h:54-96]()

### Type Conversion

The `TypeSpecConverter` handles the conversion of P4 types to P4Runtime type specifications.

```mermaid
flowchart TD
    P4Types["P4 Types"] --> TypeSpecConverter["TypeSpecConverter::convert()"]
    
    TypeSpecConverter --> BitTypes["bit<W>, int<W>"]
    TypeSpecConverter --> VarBit["varbit<W>"]
    TypeSpecConverter --> Bool["bool"]
    TypeSpecConverter --> Struct["struct"]
    TypeSpecConverter --> Enum["enum"]
    TypeSpecConverter --> Newtype["newtype"]
    
    BitTypes --> P4TypeInfo["P4TypeInfo protobuf"]
    VarBit --> P4TypeInfo
    Bool --> P4TypeInfo
    Struct --> P4TypeInfo
    Enum --> P4TypeInfo
    Newtype --> P4TypeInfo
    
    TypeSpecConverter --> TypeAnnotations["Type Annotations"]
    TypeAnnotations --> TranslationAnnotation["@p4runtime_translation"]
```

Type conversion is used for match field types, action parameters, and controller packet metadata fields. It also handles `@p4runtime_translation` annotations [control-plane/typeSpecConverter.cpp:32-66]().

Sources:
- [control-plane/typeSpecConverter.h:37-81]()
- [control-plane/typeSpecConverter.cpp:91-154]()

### Output Formats

The P4Runtime API can be serialized in three formats via the `writers` namespace [control-plane/p4RuntimeSerializer.cpp:88-154]():

| Format | Function | Output | Use Case |
|--------|----------|--------|----------|
| Binary Protobuf | `writers::writeTo()` | `.pb` files | Production use by P4Runtime clients |
| JSON | `writers::writeJsonTo()` | `.json` files | Human-readable debugging, testing |
| Text Protobuf | `writers::writeTextTo()` | `.txt` files | Human-readable protobuf inspection |

Sources:
- [control-plane/p4RuntimeSerializer.cpp:95-152]()
- [control-plane/p4RuntimeSerializer.h:48-74]()

---

