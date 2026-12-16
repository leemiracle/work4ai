<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/gtirb · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.static](.ci/Dockerfile.static)
- [README.md](README.md)
- [doc/binary-representation.md](doc/binary-representation.md)
- [doc/cpp/README.md](doc/cpp/README.md)
- [doc/examples/.stack-stamp.svg](doc/examples/.stack-stamp.svg)
- [doc/examples/api-walkthrough.cpp](doc/examples/api-walkthrough.cpp)
- [doc/examples/stack-stamp.md](doc/examples/stack-stamp.md)
- [include/gtirb/DecodeMode.hpp](include/gtirb/DecodeMode.hpp)
- [include/gtirb/IR.hpp](include/gtirb/IR.hpp)
- [include/gtirb/Module.hpp](include/gtirb/Module.hpp)
- [include/gtirb/Section.hpp](include/gtirb/Section.hpp)
- [include/gtirb/Symbol.hpp](include/gtirb/Symbol.hpp)
- [src/IR.cpp](src/IR.cpp)
- [src/Module.cpp](src/Module.cpp)
- [src/Section.cpp](src/Section.cpp)
- [src/Symbol.cpp](src/Symbol.cpp)
- [src/test/IR.test.cpp](src/test/IR.test.cpp)
- [src/test/Module.test.cpp](src/test/Module.test.cpp)
- [src/test/Symbol.test.cpp](src/test/Symbol.test.cpp)
- [src/test/TestHelpers.hpp](src/test/TestHelpers.hpp)

</details>



GTIRB (GrammaTech Intermediate Representation for Binaries) is a machine code analysis and rewriting data structure designed to facilitate communication between binary analysis, transformation, and pretty printing tools. Modeled on LLVM-IR, GTIRB provides a portable, language-agnostic representation of executable binaries that preserves essential information for analysis and rewriting while enabling collaboration between independent tools.

This document covers GTIRB's fundamental architecture, core data model, and multi-language API ecosystem. For detailed information about specific components, see [Core Architecture](#2) for the data model hierarchy, [Language APIs](#3) for programming interfaces, [Build System and CI/CD](#4) for development workflows, and [Serialization and Data Exchange](#5) for cross-language compatibility mechanisms.

## Core Data Model Hierarchy

GTIRB organizes binary representation through a hierarchical containment model where each level represents increasingly granular components of executable files.

```mermaid
graph TB
    IR["IR<br/>Top-level Container"]
    Module["Module<br/>Binary/Library Unit"]
    Section["Section<br/>Named Memory Region"]
    ByteInterval["ByteInterval<br/>Contiguous Byte Sequence"]
    CodeBlock["CodeBlock<br/>Executable Instructions"]
    DataBlock["DataBlock<br/>Data Objects"]
    Symbol["Symbol<br/>Named Reference"]
    ProxyBlock["ProxyBlock<br/>External Reference"]
    
    IR --> Module
    Module --> Section
    Module --> Symbol
    Module --> ProxyBlock
    Section --> ByteInterval
    ByteInterval --> CodeBlock
    ByteInterval --> DataBlock
    
    Symbol -.-> CodeBlock
    Symbol -.-> DataBlock
    Symbol -.-> ProxyBlock
```

The `IR` class serves as the top-level container, holding multiple `Module` instances that represent individual executables or libraries. Each `Module` contains `Section` objects with names like `.text` or `.data`, which in turn contain `ByteInterval` objects representing contiguous byte sequences. `ByteInterval` objects hold the actual binary data and contain `CodeBlock` and `DataBlock` instances that reference specific byte ranges. `Symbol` objects provide named references to blocks or addresses, while `ProxyBlock` objects represent external references for interprocedural analysis.

Sources: [include/gtirb/IR.hpp:42-75](), [include/gtirb/Module.hpp:104-107](), [include/gtirb/Section.hpp:60-66](), [README.md:24-42]()

## Multi-Language API Architecture

GTIRB provides native APIs across multiple programming languages, all built around a common Protocol Buffers serialization layer that ensures cross-language compatibility.

```mermaid
graph LR
    subgraph "Language APIs"
        CppAPI["C++ API<br/>include/gtirb/"]
        PythonAPI["Python API<br/>python/gtirb/"]
        LispAPI["Common Lisp API<br/>cl/gtirb.lisp"]
        JavaAPI["Java API<br/>java/com/grammatech/"]
    end
    
    subgraph "Serialization Layer"
        ProtobufSchema["Protocol Buffers<br/>src/proto/*.proto"]
        IRMessage["proto::IR"]
        ModuleMessage["proto::Module"]
        SectionMessage["proto::Section"]
    end
    
    subgraph "Core Data Classes"
        IRClass["gtirb::IR"]
        ModuleClass["gtirb::Module"]
        SectionClass["gtirb::Section"]
        ByteIntervalClass["gtirb::ByteInterval"]
    end
    
    CppAPI <--> ProtobufSchema
    PythonAPI <--> ProtobufSchema  
    LispAPI <--> ProtobufSchema
    JavaAPI <--> ProtobufSchema
    
    ProtobufSchema --> IRMessage
    ProtobufSchema --> ModuleMessage
    ProtobufSchema --> SectionMessage
    
    IRMessage <--> IRClass
    ModuleMessage <--> ModuleClass
    SectionMessage <--> SectionClass
```

The C++ API in [include/gtirb/]() provides the primary implementation with classes like `gtirb::IR`, `gtirb::Module`, and `gtirb::Section`. Python, Common Lisp, and Java APIs provide language-specific bindings that serialize to and from the same Protocol Buffers format defined in [src/proto/](), ensuring that GTIRB data created in one language can be consumed by tools written in another.

Sources: [README.md:249-260](), [include/gtirb/Module.hpp:28](), [src/IR.cpp:154-160](), [doc/cpp/README.md:1-71]()

## Memory Management and Object Identity

GTIRB uses a centralized `Context` for memory management and UUID-based identity system for cross-references without circular dependencies.

```mermaid
graph TB
    Context["Context<br/>Memory Pool Manager"]
    UUIDSystem["UUID-based Identity<br/>Universal References"]
    
    subgraph "Node Hierarchy"
        NodeBase["Node<br/>Base Class with UUID"]
        IRNode["IR<br/>Kind::IR"]
        ModuleNode["Module<br/>Kind::Module"] 
        SectionNode["Section<br/>Kind::Section"]
        BlockNode["Block Types<br/>CodeBlock/DataBlock"]
    end
    
    subgraph "Observer Pattern"
        ModuleObserver["ModuleObserver<br/>Change Notifications"]
        SectionObserver["SectionObserver<br/>Change Notifications"] 
        ByteIntervalObserver["ByteIntervalObserver<br/>Change Notifications"]
    end
    
    Context --> NodeBase
    UUIDSystem --> NodeBase
    NodeBase --> IRNode
    NodeBase --> ModuleNode
    NodeBase --> SectionNode
    NodeBase --> BlockNode
    
    ModuleNode --> ModuleObserver
    SectionNode --> SectionObserver
    BlockNode --> ByteIntervalObserver
```

All GTIRB objects inherit from the `Node` class and are created through a `Context` object that manages memory allocation and object lifetimes. Each node has a UUID that enables references between objects without requiring pointer-based relationships. The observer pattern ensures that changes to container objects (like moving a `CodeBlock` between `ByteInterval` instances) properly update all dependent indexes and references.

Sources: [include/gtirb/IR.hpp:76-78](), [src/Module.cpp:34-108](), [src/Section.cpp:21-49](), [include/gtirb/Symbol.hpp:43]()

## Serialization and Cross-Language Interoperability  

GTIRB's serialization system enables seamless data exchange between tools written in different programming languages through Protocol Buffers with a standardized file format.

```mermaid
graph LR
    subgraph "File Format"
        MagicHeader["Magic Header<br/>GTIRB + Version"]
        ProtobufData["Protocol Buffers<br/>Serialized IR"]
    end
    
    subgraph "Serialization Methods"
        SaveMethod["IR::save()<br/>Binary Format"]
        LoadMethod["IR::load()<br/>Binary Format"]
        SaveJSONMethod["IR::saveJSON()<br/>JSON Format"]  
        LoadJSONMethod["IR::loadJSON()<br/>JSON Format"]
    end
    
    subgraph "Cross-Language Tools"
        Ddisasm["ddisasm<br/>Binary → GTIRB"]
        GtirbPprinter["gtirb-pprinter<br/>GTIRB → Assembly"]
        StackStamp["gtirb-stack-stamp<br/>GTIRB → GTIRB"]
    end
    
    MagicHeader --> ProtobufData
    ProtobufData <--> SaveMethod
    ProtobufData <--> LoadMethod
    SaveJSONMethod --> ProtobufData
    LoadJSONMethod --> ProtobufData
    
    Ddisasm --> ProtobufData
    ProtobufData --> GtirbPprinter
    ProtobufData <--> StackStamp
```

GTIRB files begin with an 8-byte signature containing the ASCII string "GTIRB" followed by version information, then serialized Protocol Buffers data. The `IR::save()` and `IR::load()` methods handle binary serialization, while `IR::saveJSON()` and `IR::loadJSON()` provide JSON alternatives. This enables tool chains where `ddisasm` produces GTIRB from binaries, transformation tools modify the GTIRB representation, and `gtirb-pprinter` generates assembly output.

Sources: [src/IR.cpp:192-204](), [src/IR.cpp:207-243](), [src/IR.cpp:245-264](), [doc/examples/stack-stamp.md:144-167]()

## Extensibility Through AuxData

GTIRB provides an extensible auxiliary data mechanism that allows tools to store custom analysis results while maintaining type safety and cross-language compatibility.

```mermaid
graph TB
    subgraph "AuxData System"
        AuxDataContainer["AuxDataContainer<br/>Base Class"]
        AuxDataSchema["Schema Registration<br/>registerAuxDataType()"]
        TypedAuxData["Typed AuxData<br/>Template Specialization"]
    end
    
    subgraph "Standard Schemas"
        FunctionEntries["functionEntries<br/>Function Boundaries"]
        Types["types<br/>Type Information"]  
        Comments["comments<br/>Disassembly Comments"]
        Alignment["alignment<br/>Block Alignment"]
    end
    
    subgraph "Storage Format"
        ProtobufAuxData["proto::AuxData<br/>Serialized Tables"]
        CrossLangData["Cross-Language<br/>Data Exchange"]
    end
    
    AuxDataContainer --> AuxDataSchema
    AuxDataSchema --> TypedAuxData
    TypedAuxData --> FunctionEntries
    TypedAuxData --> Types
    TypedAuxData --> Comments  
    TypedAuxData --> Alignment
    
    TypedAuxData --> ProtobufAuxData
    ProtobufAuxData --> CrossLangData
```

Both `IR` and `Module` classes inherit from `AuxDataContainer`, enabling them to store typed auxiliary data tables. Tools must register their schema types using `registerAuxDataType<T>()` before use, ensuring type safety. Standard schemas like `gtirb::schema::FunctionEntries` provide common analysis results, while custom schemas enable tool-specific data storage that remains accessible across different language APIs.

Sources: [doc/examples/api-walkthrough.cpp:17](), [src/test/Module.test.cpp:57-61](), [src/test/IR.test.cpp:205-213](), [README.md:72-80]()

---

