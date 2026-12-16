<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/gtirb · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gtirb/IR.hpp](include/gtirb/IR.hpp)
- [include/gtirb/Module.hpp](include/gtirb/Module.hpp)
- [include/gtirb/Node.hpp](include/gtirb/Node.hpp)
- [include/gtirb/Section.hpp](include/gtirb/Section.hpp)
- [include/gtirb/Symbol.hpp](include/gtirb/Symbol.hpp)
- [src/IR.cpp](src/IR.cpp)
- [src/Module.cpp](src/Module.cpp)
- [src/Node.cpp](src/Node.cpp)
- [src/Section.cpp](src/Section.cpp)
- [src/Symbol.cpp](src/Symbol.cpp)
- [src/test/IR.test.cpp](src/test/IR.test.cpp)
- [src/test/Module.test.cpp](src/test/Module.test.cpp)
- [src/test/Node.test.cpp](src/test/Node.test.cpp)
- [src/test/Symbol.test.cpp](src/test/Symbol.test.cpp)

</details>



This document covers GTIRB's fundamental architectural design, including the core data model hierarchy, memory management patterns, and foundational design principles that underpin the entire system. It focuses on the essential classes, relationships, and patterns that define how GTIRB represents and manages binary analysis data structures.

For information about specific data types like ByteIntervals and block structures, see [ByteIntervals and Block Types](#2.3). For details about serialization and cross-language compatibility, see [Serialization and Data Exchange](#5).

## Fundamental Design Principles

GTIRB's architecture is built on several key principles that guide its design and implementation:

### Node-Based Object Model

All major data structures in GTIRB inherit from the `Node` base class, providing a uniform foundation for object identity, lifecycle management, and serialization. Each Node has a unique UUID and is managed by a `Context` object.

### Context-Managed Memory

The `Context` class serves as the central memory manager and object registry for all GTIRB objects. It handles object creation, UUID registration, and cleanup, ensuring that all objects have consistent lifecycle management.

### Hierarchical Data Organization

GTIRB organizes binary data in a strict hierarchy: `IR` contains `Module` objects, which contain `Section` objects, which contain `ByteInterval` objects. This hierarchy mirrors the logical structure of binary files and provides efficient navigation and querying.

### Observer Pattern for Consistency

Changes to the data model are propagated through observer interfaces, ensuring that indices and derived data remain consistent as the IR is modified.

**Core Architecture Foundation**
```mermaid
graph TB
    Context["Context<br/>Memory Manager"]
    Node["Node<br/>Base Class"]
    UUID["UUID<br/>Identity System"]
    Observer["Observer Pattern<br/>Change Propagation"]
    
    Context --> Node
    Context --> UUID
    Node --> UUID
    Observer --> Node
    
    Context -.-> |"manages lifecycle"| Node
    UUID -.-> |"provides identity"| Node
    Observer -.-> |"maintains consistency"| Node
```

Sources: [include/gtirb/Node.hpp:15-135](), [src/Node.cpp:15-31](), [include/gtirb/Context.hpp]()

## Core Data Model Hierarchy

The core data model follows a strict containment hierarchy that represents the logical structure of binary files and analysis results.

### Primary Container Hierarchy

**IR-to-ByteInterval Hierarchy**
```mermaid
graph TD
    IR["IR<br/>Top-level Container"]
    Module["Module<br/>Binary Representation"]
    Section["Section<br/>Named Memory Regions"]  
    ByteInterval["ByteInterval<br/>Contiguous Bytes"]
    CodeBlock["CodeBlock<br/>Executable Code"]
    DataBlock["DataBlock<br/>Data Objects"]
    
    IR --> |"contains"| Module
    Module --> |"contains"| Section
    Section --> |"contains"| ByteInterval
    ByteInterval --> |"contains"| CodeBlock
    ByteInterval --> |"contains"| DataBlock
```

Sources: [include/gtirb/IR.hpp:42-46](), [include/gtirb/Module.hpp:104-107](), [include/gtirb/Section.hpp:60-66]()

### Cross-Cutting Concerns

Beyond the basic hierarchy, several cross-cutting concerns integrate with the core model:

**Integrated Architecture Components**
```mermaid
graph TB
    IR["IR"]
    Module["Module"] 
    CFG["CFG<br/>Control Flow Graph"]
    Symbol["Symbol<br/>Named References"]
    ProxyBlock["ProxyBlock<br/>External References"]
    AuxData["AuxData<br/>Extensible Metadata"]
    
    IR --> Module
    IR --> CFG
    Module --> Symbol
    Module --> ProxyBlock
    Module --> AuxData
    IR --> AuxData
    
    CFG -.-> |"references"| CodeBlock["CodeBlock"]
    CFG -.-> |"references"| ProxyBlock
    Symbol -.-> |"refers to"| CodeBlock
    Symbol -.-> |"refers to"| DataBlock["DataBlock"]
    Symbol -.-> |"refers to"| ProxyBlock
```

Sources: [include/gtirb/IR.hpp:105-114](), [include/gtirb/Module.hpp:279-360](), [include/gtirb/Symbol.hpp:40-176]()

## Node System and Memory Management

### Node Base Class Architecture

The `Node` class provides the foundation for all GTIRB objects, implementing a consistent identity and lifecycle management system.

**Node Class Hierarchy**
```mermaid
graph TD
    Node["Node<br/>Base Class"]
    CfgNode["CfgNode<br/>CFG Participant"]
    CodeBlock["CodeBlock"]
    ProxyBlock["ProxyBlock"] 
    DataBlock["DataBlock"]
    IR["IR"]
    Module["Module"]
    Section["Section"]
    Symbol["Symbol"]
    ByteInterval["ByteInterval"]
    
    Node --> CfgNode
    Node --> DataBlock
    Node --> IR
    Node --> Module
    Node --> Section
    Node --> Symbol
    Node --> ByteInterval
    
    CfgNode --> CodeBlock
    CfgNode --> ProxyBlock
```

Sources: [include/gtirb/Node.hpp:43-60](), [src/Node.cpp:24-28]()

### Context-Based Memory Management

The `Context` class manages object creation, UUID registration, and cleanup for all GTIRB objects. It ensures that:

- All objects have unique UUIDs
- Object lookups by UUID are efficient
- Object lifecycle is properly managed
- Cross-references remain valid

**Context Management System**
```mermaid
graph TB
    Context["Context<br/>Object Manager"]
    UUIDGenerator["UUIDGenerator<br/>boost::uuids::random_generator"]
    NodeRegistry["Node Registry<br/>UUID → Node*"]
    ObjectFactory["Object Factory<br/>C.Create<T>()"]
    
    Context --> UUIDGenerator
    Context --> NodeRegistry
    Context --> ObjectFactory
    
    ObjectFactory -.-> |"creates"| Node["Node Objects"]
    UUIDGenerator -.-> |"assigns UUID"| Node
    NodeRegistry -.-> |"tracks"| Node
```

The `Context::Create<T>()` method serves as the primary factory for all GTIRB objects, ensuring consistent initialization and registration.

Sources: [src/Node.cpp:22-30](), [include/gtirb/Node.hpp:63-75]()

## Observer Pattern and Change Propagation

GTIRB uses the observer pattern extensively to maintain data consistency when objects are modified. This ensures that indices, cross-references, and derived data remain synchronized.

### Observer Interface Architecture

**Change Propagation System**
```mermaid
graph TB
    ModuleObserver["ModuleObserver<br/>Module Change Handler"]
    SectionObserver["SectionObserver<br/>Section Change Handler"]
    SymbolObserver["SymbolObserver<br/>Symbol Change Handler"]
    ByteIntervalObserver["ByteIntervalObserver<br/>ByteInterval Change Handler"]
    
    Module["Module"]
    Section["Section"]
    Symbol["Symbol"]
    ByteInterval["ByteInterval"]
    
    Module --> ModuleObserver
    Section --> SectionObserver
    Symbol --> SymbolObserver  
    ByteInterval --> ByteIntervalObserver
    
    ModuleObserver -.-> |"updates indices"| Module
    SectionObserver -.-> |"updates extent"| Section
    SymbolObserver -.-> |"reorders symbols"| Module
    ByteIntervalObserver -.-> |"propagates changes"| Section
```

### Change Status Management

All observer methods return a `ChangeStatus` enum indicating whether the change was accepted, rejected, or resulted in no change. This provides a consistent interface for handling modification operations.

The observer system handles several types of changes:
- **Name changes**: Update sorted indices when object names change
- **Address changes**: Recompute address-based lookups and extents  
- **Structure changes**: Maintain parent-child relationships
- **Block movement**: Update symbol references and CFG connections

Sources: [src/Module.cpp:26-56](), [src/Section.cpp:21-49](), [include/gtirb/Observer.hpp]()

## Multi-Index Container Architecture

GTIRB makes extensive use of Boost.MultiIndex containers to provide efficient access patterns for different use cases. Each major container maintains multiple sorted indices.

### Module Container Indices

The `Module` class demonstrates the multi-index pattern:

**Module Multi-Index Structure**
```mermaid
graph TD
    Module["Module Container"]
    SymbolSet["SymbolSet<br/>boost::multi_index_container"]
    SectionSet["SectionSet<br/>boost::multi_index_container"]
    
    ByAddress["by_address<br/>Address-sorted Index"]
    ByName["by_name<br/>Name-sorted Index"] 
    ByPointer["by_pointer<br/>Hash-based Index"]
    ByReferent["by_referent<br/>Referent-based Index"]
    
    Module --> SymbolSet
    Module --> SectionSet
    
    SymbolSet --> ByAddress
    SymbolSet --> ByName
    SymbolSet --> ByPointer
    SymbolSet --> ByReferent
    
    SectionSet --> ByAddress
    SectionSet --> ByName
    SectionSet --> ByPointer
```

This design enables:
- O(log n) lookups by address: `findSymbols(Addr)`
- O(log n) lookups by name: `findSymbols(const std::string&)`
- O(1) lookups by pointer: `removeSymbol(Symbol*)`
- O(log n) lookups by referent: `findSymbols(const Node&)`

Sources: [include/gtirb/Module.hpp:122-156](), [include/gtirb/Module.hpp:576-664]()

## Integration Patterns

### Cross-Language Serialization

The core architecture supports cross-language interoperability through Protocol Buffers. Each Node class implements `toProtobuf()` and `fromProtobuf()` methods for serialization.

**Serialization Architecture**
```mermaid
graph TD
    CppAPI["C++ API<br/>Native Implementation"]
    ProtoBuf["Protocol Buffers<br/>Cross-Language Format"] 
    PythonAPI["Python API<br/>Python Bindings"]
    LispAPI["Lisp API<br/>Lisp Bindings"]
    JavaAPI["Java API<br/>Java Bindings"]
    
    CppAPI <--> |"toProtobuf()<br/>fromProtobuf()"| ProtoBuf
    ProtoBuf <--> |"language bindings"| PythonAPI
    ProtoBuf <--> |"language bindings"| LispAPI  
    ProtoBuf <--> |"language bindings"| JavaAPI
```

### CFG Integration

The Control Flow Graph is tightly integrated with the core architecture, automatically maintaining vertices for `CodeBlock` and `ProxyBlock` objects through the observer system.

The `IR::ModuleObserverImpl` handles CFG updates:
- `addCodeBlocks()`: Adds vertices to the CFG [src/IR.cpp:78-89]()
- `removeCodeBlocks()`: Removes vertices from the CFG [src/IR.cpp:92-103]()
- `addProxyBlocks()`: Adds proxy vertices [src/IR.cpp:50-62]()
- `removeProxyBlocks()`: Removes proxy vertices [src/IR.cpp:64-76]()

Sources: [src/IR.cpp:34-108](), [include/gtirb/IR.hpp:301-354]()

---

