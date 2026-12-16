<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 3 Integration Bridge Components · fetched 2026-11-16 -->

# Integration Bridge Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ArchMap.cpp](src/ArchMap.cpp)
- [src/ArchMap.h](src/ArchMap.h)
- [src/RizinScope.cpp](src/RizinScope.cpp)
- [src/RizinScope.h](src/RizinScope.h)
- [src/RizinTypeFactory.cpp](src/RizinTypeFactory.cpp)
- [src/RizinTypeFactory.h](src/RizinTypeFactory.h)
- [src/RizinUtils.h](src/RizinUtils.h)
- [test/bins/jni-simplified.h](test/bins/jni-simplified.h)

</details>



## Purpose and Scope

This document explains the C++ classes that serve as the integration bridge between Rizin's internal data structures and Ghidra's decompiler components. These bridge classes translate Rizin's representation of programs, symbols, types, and architectures into the corresponding Ghidra abstractions required for decompilation and disassembly.

The integration bridge consists of five main components:
- **RizinScope**: Symbol and function registration (detailed in [Symbol Management](#3.1))
- **RizinTypeFactory**: Type system conversion (detailed in [Type Conversion](#3.2))
- **ArchMap**: Architecture and processor mapping (detailed in [Architecture Mapping](#3.3))
- **CodeXMLParse**: Decompiler output parsing (detailed in [Code XML Parsing and Annotations](#3.4))
- **RizinArchitecture**: Core architecture integration (detailed in [Overview](#1))

For information about how these components are used during decompilation, see [Decompilation System](#4). For details on Sleigh processor support, see [Sleigh Architecture Support](#5).

## Bridge Architecture Overview

The integration bridge operates as a bidirectional translation layer. Rizin maintains analysis data (functions, variables, types, flags) in its own format, while Ghidra's decompiler expects data in specific C++ class hierarchies. The bridge components translate between these representations on-demand during decompilation.

```mermaid
graph TB
    subgraph "Rizin Data Structures"
        RzCore["RzCore<br/>Analysis State"]
        RzAnalysisFunction["RzAnalysisFunction<br/>Function Information"]
        RzAnalysisVar["RzAnalysisVar<br/>Variable Information"]
        RzType["RzType<br/>Type Definitions"]
        RzBaseType["RzBaseType<br/>Named Types"]
        RzFlagItem["RzFlagItem<br/>Flags/Symbols"]
        RzConfig["RzConfig<br/>asm.arch, asm.bits, etc."]
    end
    
    subgraph "Integration Bridge Classes"
        RizinScope["RizinScope<br/>(database.hh)"]
        RizinTypeFactory["RizinTypeFactory<br/>(type.hh)"]
        ArchMap["ArchMap<br/>SleighIdFromCore()"]
        RizinArchitecture["RizinArchitecture<br/>(architecture.hh)"]
    end
    
    subgraph "Ghidra Data Structures"
        GhidraScope["ghidra::Scope<br/>Symbol Database"]
        FunctionSymbol["ghidra::FunctionSymbol<br/>Function Metadata"]
        Datatype["ghidra::Datatype<br/>Type System"]
        TypeStruct["ghidra::TypeStruct"]
        TypePointer["ghidra::TypePointer"]
        LanguageDescription["ghidra::LanguageDescription<br/>Sleigh Processor"]
        Architecture["ghidra::Architecture<br/>Processor Config"]
    end
    
    RzAnalysisFunction --> RizinScope
    RzAnalysisVar --> RizinScope
    RzFlagItem --> RizinScope
    RzType --> RizinTypeFactory
    RzBaseType --> RizinTypeFactory
    RzConfig --> ArchMap
    
    RizinScope --> GhidraScope
    RizinScope --> FunctionSymbol
    RizinTypeFactory --> Datatype
    RizinTypeFactory --> TypeStruct
    RizinTypeFactory --> TypePointer
    ArchMap --> LanguageDescription
    
    RizinArchitecture --> Architecture
    RizinScope -.uses.-> RizinArchitecture
    RizinTypeFactory -.uses.-> RizinArchitecture
    ArchMap -.configures.-> RizinArchitecture
```

**Sources:** [src/RizinScope.h:24-96](), [src/RizinTypeFactory.h:15-42](), [src/ArchMap.h:14-26]()

## Component Class Hierarchy

The bridge components integrate into Ghidra's class hierarchy by extending base classes and implementing required virtual methods. This design allows Ghidra's decompiler to query Rizin data through standard interfaces without modification to Ghidra's core code.

```mermaid
classDiagram
    class ghidra_Scope {
        <<abstract>>
        +findAddr()
        +findContainer()
        +findFunction()
        +addSymbol()
    }
    
    class ghidra_TypeFactory {
        <<abstract>>
        +findById()
        +findByName()
        +getTypeStruct()
        +getTypePointer()
    }
    
    class RizinScope {
        -RizinArchitecture* arch
        -ScopeInternal* cache
        -uint8* next_id
        +registerFunction(RzAnalysisFunction*)
        +registerFlag(RzFlagItem*)
        +registerGlobalVar(RzAnalysisVarGlobal*)
        +queryRizin(Address, bool)
        +findAddr(Address, Address)
        +findContainer(Address, int4, Address)
        +findFunction(Address)
    }
    
    class RizinTypeFactory {
        -RizinArchitecture* arch
        -set~Datatype*~ prototypes
        +fromRzType(RzType*, string*)
        +queryRizin(string&, StackTypes&, bool)
        +addRizinStruct(RzBaseType*, StackTypes&, bool)
        +addRizinEnum(RzBaseType*)
        +addRizinTypedef(RzBaseType*, StackTypes&)
        +addRizinAtomicType(RzBaseType*, StackTypes&)
    }
    
    class ArchMap {
        <<static>>
        +SleighIdFromCore(RzCore*)
        +SleighIdFromSleighAsmConfig(cpu, bits, bigendian, langs)
        -arch_map : map~string ArchMapper~
        -compiler_map : map~string string~
    }
    
    class ArchMapper {
        -Mapper~string~ arch
        -Mapper~string~ flavor
        -Mapper~ut64~ bits
        -Mapper~bool~ big_endian
        +Map(RzCore*)
    }
    
    ghidra_Scope <|-- RizinScope
    ghidra_TypeFactory <|-- RizinTypeFactory
    ArchMap ..> ArchMapper : uses
```

**Sources:** [src/RizinScope.h:24-96](), [src/RizinTypeFactory.h:15-42](), [src/ArchMap.cpp:59-86]()

## Integration Flow During Decompilation

When decompilation occurs, the bridge components are queried in a specific sequence. The `RizinArchitecture` coordinates the overall process, while specialized components handle specific translation tasks.

```mermaid
sequenceDiagram
    participant Core as core_ghidra Plugin
    participant RArch as RizinArchitecture
    participant RScope as RizinScope
    participant RType as RizinTypeFactory
    participant AMap as ArchMap
    participant Ghidra as Ghidra Decompiler
    
    Core->>RArch: Create for function address
    RArch->>AMap: SleighIdFromCore(core)
    AMap->>AMap: Query asm.arch, asm.bits, cfg.bigendian
    AMap-->>RArch: Sleigh ID string
    
    RArch->>RArch: Configure Sleigh processor
    RArch->>RType: Create factory
    RArch->>RScope: Create scope
    
    Ghidra->>RScope: findFunction(addr)
    RScope->>RScope: queryRizin(addr)
    RScope->>RScope: registerFunction(RzAnalysisFunction)
    
    RScope->>RType: fromRzType(var->type)
    RType->>RType: queryRizin(type_name)
    RType->>RType: addRizinStruct/Enum/etc
    RType-->>RScope: ghidra::Datatype*
    
    RScope->>RScope: Build XML for function symbols
    RScope->>RScope: cache->addMapSym(xml)
    RScope-->>Ghidra: ghidra::FunctionSymbol*
    
    Ghidra->>Ghidra: Run decompilation pipeline
```

**Sources:** [src/RizinScope.cpp:98-424](), [src/RizinTypeFactory.cpp:155-189](), [src/ArchMap.cpp:198-213]()

## Component Responsibilities

### RizinScope: Symbol Database Bridge

The `RizinScope` class extends `ghidra::Scope` to provide on-demand symbol registration from Rizin's analysis database. It maintains a `ScopeInternal` cache to avoid re-querying Rizin for already-registered symbols.

**Key methods:**
- `registerFunction(RzAnalysisFunction*)` - Converts Rizin function to Ghidra `FunctionSymbol` with parameters and local variables
- `registerFlag(RzFlagItem*)` - Converts Rizin flags to Ghidra symbols with appropriate types
- `registerGlobalVar(RzAnalysisVarGlobal*)` - Registers global variables with their types
- `queryRizin(Address, bool)` - Main entry point for symbol lookup, delegates to specific register methods
- `findFunction(Address)`, `findAddr(Address)`, `findContainer(Address)` - Required Scope interface implementations

The registration process involves building XML documents that describe symbols in Ghidra's format, then parsing them through Ghidra's internal XML decoder.

For detailed information on symbol registration algorithms and recursion detection, see [Symbol Management (RizinScope)](#3.1).

**Sources:** [src/RizinScope.cpp:16-28](), [src/RizinScope.cpp:98-424](), [src/RizinScope.h:24-96]()

### RizinTypeFactory: Type System Bridge

The `RizinTypeFactory` class extends `ghidra::TypeFactory` to convert between Rizin's `RzType` system and Ghidra's `Datatype` hierarchy. It handles structs, enums, typedefs, pointers, arrays, and function types.

**Key methods:**
- `fromRzType(RzType*, string*)` - Main conversion entry point, handles all type kinds
- `queryRizin(string&, StackTypes&, bool)` - Looks up named types in Rizin's type database
- `addRizinStruct(RzBaseType*, StackTypes&, bool)` - Converts struct with field-by-field translation
- `addRizinEnum(RzBaseType*)` - Converts enum with case-by-case translation
- `addRizinTypedef(RzBaseType*, StackTypes&)` - Resolves and creates typedef aliases
- `addRizinAtomicType(RzBaseType*, StackTypes&)` - Maps primitive types

**Recursion detection:** The `StackTypes` parameter tracks types currently being processed to prevent infinite loops when types reference themselves (e.g., linked lists). The `prototypes` set manages forward declarations for incomplete types.

For detailed information on type conversion algorithms and recursion handling, see [Type Conversion (RizinTypeFactory)](#3.2).

**Sources:** [src/RizinTypeFactory.cpp:14-22](), [src/RizinTypeFactory.cpp:24-153](), [src/RizinTypeFactory.h:15-42]()

### ArchMap: Processor Architecture Mapping

The `ArchMap` system translates Rizin's architecture configuration (from `asm.arch`, `asm.bits`, `asm.cpu`, `cfg.bigendian`) into Ghidra's Sleigh language ID format. Sleigh IDs follow the pattern: `processor:endian:bits:flavor:compiler`.

**Key functions:**
- `SleighIdFromCore(RzCore*)` - Main entry point, queries Rizin config and maps to Sleigh ID
- `SleighIdFromSleighAsmConfig(cpu, bits, bigendian, langs)` - Direct Sleigh ID construction
- `CompilerFromCore(RzCore*)` - Detects compiler from binary format (ELF→gcc, PE→windows, Mach-O→gcc)

**Architecture mappings:** The `arch_map` contains `ArchMapper` instances for supported architectures including x86, ARM/AARCH64, MIPS, PowerPC, SPARC, AVR, M68K, and many others. Each mapper can use custom logic to determine the appropriate Sleigh flavor based on Rizin settings.

For detailed information on architecture mappings and custom mappers, see [Architecture Mapping](#3.3).

**Sources:** [src/ArchMap.cpp:59-86](), [src/ArchMap.cpp:93-174](), [src/ArchMap.cpp:198-213](), [src/ArchMap.h:14-26]()

## Utility Functions for Rizin Data Access

The bridge components frequently iterate over Rizin's list and vector data structures. The `RizinUtils.h` header provides C++ template wrappers that convert C-style iteration into lambda-based iteration compatible with modern C++ code.

**Available utilities:**
- `rz_list_foreach_cpp<T>(RzList*, lambda)` - Iterate `RzList` with type casting
- `rz_vector_foreach_cpp<T>(RzVector*, lambda)` - Iterate `RzVector` with type casting
- `rz_pvector_foreach_cpp<T>(RzPVector*, lambda)` - Iterate `RzPVector` with type casting and early exit support

**Usage example from RizinScope:**
```cpp
rz_pvector_foreach_cpp<RzAnalysisVar>(&fcn->vars, [&](RzAnalysisVar *var) {
    Datatype *type = arch->getTypeFactory()->fromRzType(var->type, &typeError);
    // ... process variable
    return true; // continue iteration
});
```

**Sources:** [src/RizinUtils.h:12-48](), [src/RizinScope.cpp:204-233]()

## Thread Safety and Core Locking

All bridge components that access Rizin's `RzCore` structure must use `RzCoreLock` to ensure thread-safe access. This RAII wrapper acquires a lock on construction and releases it on destruction.

**Lock usage pattern:**
```cpp
{
    RzCoreLock core(arch->getCore());
    // Safe to access core->analysis, core->flags, core->config, etc.
    RzAnalysisFunction *fcn = rz_analysis_get_function_at(core->analysis, addr);
}
// Lock automatically released
```

The lock is critical because Rizin's data structures are not inherently thread-safe, and the core_ghidra plugin may be called from multiple threads in GUI environments like Cutter.

**Sources:** [src/RizinScope.cpp:100](), [src/RizinTypeFactory.cpp:31](), [src/RizinTypeFactory.cpp:149]()

## Error Handling and Warning Propagation

When bridge components encounter errors during translation (e.g., unknown types, invalid configurations), they use `RizinArchitecture::addWarning()` to log warnings that are displayed to the user alongside the decompiled code. This non-fatal error handling allows partial decompilation even when some symbols or types cannot be fully translated.

**Warning examples:**
- Type conversion failures: "Failed to match type X for variable Y to Decompiler type: error"
- Symbol registration issues: "Variable X extends beyond the stackframe"
- Architecture mismatches: "Failed to match register R for arg A"

**Sources:** [src/RizinScope.cpp:165-168](), [src/RizinScope.cpp:210-211](), [src/RizinTypeFactory.cpp:48-50]()

---

