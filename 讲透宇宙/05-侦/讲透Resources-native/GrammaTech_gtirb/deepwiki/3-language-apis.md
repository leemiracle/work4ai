<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/gtirb · page 3 Language APIs · fetched 2026-11-16 -->

# Language APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/gtirb/gtirb.hpp](include/gtirb/gtirb.hpp)
- [python/gtirb/auxdata.py](python/gtirb/auxdata.py)
- [python/gtirb/block.py](python/gtirb/block.py)
- [python/gtirb/byteinterval.py](python/gtirb/byteinterval.py)
- [python/gtirb/ir.py](python/gtirb/ir.py)
- [python/gtirb/module.py](python/gtirb/module.py)
- [python/gtirb/node.py](python/gtirb/node.py)
- [python/gtirb/offset.py](python/gtirb/offset.py)
- [python/gtirb/section.py](python/gtirb/section.py)
- [python/gtirb/symbol.py](python/gtirb/symbol.py)
- [python/gtirb/symbolicexpression.py](python/gtirb/symbolicexpression.py)
- [python/gtirb/util.py](python/gtirb/util.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/TypedNodeTest.cpp](src/test/TypedNodeTest.cpp)

</details>



GTIRB provides a multi-language API ecosystem that enables binary analysis and transformation across different programming environments. This page covers the architecture and implementation of language-specific bindings for C++, Python, Common Lisp, and Java, along with the cross-language serialization mechanisms that ensure interoperability.

For detailed information about the core data model that underlies all language APIs, see [Core Architecture](#2). For build system configuration and package distribution, see [Build System and CI/CD](#4).

## Multi-Language Architecture Overview

GTIRB's language APIs are built around a unified data model with Protocol Buffers providing cross-language serialization. Each language API provides native idioms and patterns while maintaining compatibility with the same underlying IR structure.

```mermaid
graph TB
    subgraph "Core Data Model"
        IR["IR (Top-level Container)"]
        Module["Module (Binary Representation)"]
        Section["Section (Memory Regions)"] 
        ByteInterval["ByteInterval (Contiguous Bytes)"]
        Block["Block Types (Code/Data/Proxy)"]
        Symbol["Symbol (Named References)"]
    end

    subgraph "C++ API (Primary)"
        CppIR["gtirb::IR"]
        CppModule["gtirb::Module"]
        CppSection["gtirb::Section"]
        CppByteInterval["gtirb::ByteInterval"]
        CppBlock["gtirb::CodeBlock<br/>gtirb::DataBlock<br/>gtirb::ProxyBlock"]
        CppSymbol["gtirb::Symbol"]
    end

    subgraph "Python API"
        PyIR["gtirb.IR"]
        PyModule["gtirb.Module"]
        PySection["gtirb.Section"] 
        PyByteInterval["gtirb.ByteInterval"]
        PyBlock["gtirb.CodeBlock<br/>gtirb.DataBlock<br/>gtirb.ProxyBlock"]
        PySymbol["gtirb.Symbol"]
    end

    subgraph "Common Lisp API"
        LispIR["gtirb:ir"]
        LispModule["gtirb:module"]
        LispSection["gtirb:section"]
        LispByteInterval["gtirb:byte-interval"]
        LispBlock["gtirb:code-block<br/>gtirb:data-block<br/>gtirb:proxy-block"]
        LispSymbol["gtirb:symbol"]
    end

    subgraph "Java API"
        JavaIR["com.grammatech.gtirb.IR"]
        JavaModule["com.grammatech.gtirb.Module"]
        JavaSection["com.grammatech.gtirb.Section"]
        JavaByteInterval["com.grammatech.gtirb.ByteInterval"]
        JavaBlock["com.grammatech.gtirb.CodeBlock<br/>com.grammatech.gtirb.DataBlock<br/>com.grammatech.gtirb.ProxyBlock"]
        JavaSymbol["com.grammatech.gtirb.Symbol"]
    end

    subgraph "Serialization Layer"
        ProtoBuf["Protocol Buffers<br/>(.proto files)"]
        Codecs["Language-Specific Codecs"]
    end

    IR --> CppIR
    Module --> CppModule
    Section --> CppSection
    ByteInterval --> CppByteInterval
    Block --> CppBlock
    Symbol --> CppSymbol

    IR --> PyIR
    Module --> PyModule
    Section --> PySection
    ByteInterval --> PyByteInterval
    Block --> PyBlock
    Symbol --> PySymbol

    IR --> LispIR
    Module --> LispModule
    Section --> LispSection
    ByteInterval --> LispByteInterval
    Block --> LispBlock
    Symbol --> LispSymbol

    IR --> JavaIR
    Module --> JavaModule
    Section --> JavaSection
    ByteInterval --> JavaByteInterval
    Block --> JavaBlock
    Symbol --> JavaSymbol

    CppIR <--> ProtoBuf
    PyIR <--> ProtoBuf
    LispIR <--> ProtoBuf
    JavaIR <--> ProtoBuf
    
    ProtoBuf --> Codecs
```

**Multi-Language API Architecture**

Sources: [CMakeLists.txt:96-99](), [python/gtirb/ir.py:38-44](), [include/gtirb/gtirb.hpp:24-37]()

## Build System Integration

The CMake build system orchestrates compilation and testing of all language APIs through configurable options and dependency detection.

```mermaid
graph TB
    subgraph "CMake Configuration"
        MainCMake["CMakeLists.txt"]
        CxxOption["GTIRB_CXX_API"]
        PyOption["GTIRB_PY_API"]
        ClOption["GTIRB_CL_API"]
        JavaOption["GTIRB_JAVA_API"]
    end

    subgraph "Dependency Detection"
        BoostDetect["Boost 1.68+ Detection"]
        PythonDetect["Python 3.6+ Detection"]
        LispDetect["SBCL + Quicklisp Detection"]
        JavaDetect["Java 1.8+ + Maven Detection"]
        ProtobufDetect["Protocol Buffers Detection"]
    end

    subgraph "Build Targets"
        CxxBuild["src/CMakeLists.txt<br/>libgtirb"]
        PyBuild["python/CMakeLists.txt<br/>setup.py"]
        ClBuild["cl/CMakeLists.txt<br/>gtirb.lisp"]
        JavaBuild["java/CMakeLists.txt<br/>pom.xml"]
    end

    subgraph "Testing Integration"
        CxxTest["TestGTIRB<br/>Google Test"]
        PyTest["unittest<br/>Python tests"]
        ClTest["SBCL test runner"]
        JavaTest["JUnit platform"]
    end

    MainCMake --> CxxOption
    MainCMake --> PyOption
    MainCMake --> ClOption
    MainCMake --> JavaOption

    CxxOption --> BoostDetect
    PyOption --> PythonDetect
    ClOption --> LispDetect
    JavaOption --> JavaDetect

    BoostDetect --> CxxBuild
    PythonDetect --> PyBuild
    LispDetect --> ClBuild
    JavaDetect --> JavaBuild

    CxxBuild --> CxxTest
    PyBuild --> PyTest
    ClBuild --> ClTest
    JavaBuild --> JavaTest

    ProtobufDetect --> CxxBuild
    ProtobufDetect --> PyBuild
    ProtobufDetect --> ClBuild
    ProtobufDetect --> JavaBuild
```

**Build System Language API Integration**

Sources: [CMakeLists.txt:114-202](), [CMakeLists.txt:455-469](), [src/CMakeLists.txt:1-4]()

## C++ API (Primary Implementation)

The C++ API serves as the reference implementation and foundation for all other language bindings. It provides direct access to the core GTIRB data structures with full performance and feature completeness.

### Core Class Structure

The primary C++ classes are located in [include/gtirb/]() and implemented in [src/]():

- `gtirb::IR` - Top-level container for the entire intermediate representation
- `gtirb::Module` - Represents a single binary or library 
- `gtirb::Section` - Named sections within a module (e.g., `.text`, `.data`)
- `gtirb::ByteInterval` - Contiguous regions of bytes with associated metadata
- `gtirb::CodeBlock`, `gtirb::DataBlock`, `gtirb::ProxyBlock` - Block types within intervals
- `gtirb::Symbol` - Named references to blocks or addresses
- `gtirb::CFG` - Control flow graph representation
- `gtirb::AuxData` - Extensible auxiliary data system

### Memory Management

The C++ API uses a `gtirb::Context` for centralized memory management and UUID-based object lookup. All GTIRB objects are created through factory methods that register them with the context.

Sources: [include/gtirb/gtirb.hpp:24-37](), [src/CMakeLists.txt:39-67](), [src/test/TypedNodeTest.cpp:53-57]()

## Python API

The Python API provides Pythonic interfaces to GTIRB data structures with automatic serialization and deserialization capabilities. It includes comprehensive type hints and supports both imperative and functional programming patterns.

### Core Python Classes

Located in [python/gtirb/](), the Python API mirrors the C++ structure:

- `gtirb.IR` - Implements lazy loading and Protobuf serialization 
- `gtirb.Module` - Provides indexed access to symbols and blocks
- `gtirb.Section` - Supports address-based queries with interval trees
- `gtirb.ByteInterval` - Manages byte content and symbolic expressions
- `gtirb.CodeBlock`, `gtirb.DataBlock`, `gtirb.ProxyBlock` - Block implementations with observer patterns
- `gtirb.Symbol` - Symbol management with automatic indexing
- `gtirb.AuxData` - Lazy deserialization with type-safe codecs

### Python-Specific Features

The Python API includes several language-specific enhancements:

- **Lazy Deserialization**: `AuxData` objects defer deserialization until accessed
- **Observer Pattern**: Automatic index maintenance when objects are modified  
- **Type Safety**: Comprehensive type hints and runtime type checking
- **Address Queries**: Efficient address-based lookup using interval trees

### Serialization Architecture

```mermaid
graph LR
    subgraph "Python Serialization Stack"
        PyObject["Python GTIRB Objects"]
        LazyContainer["_LazyDataContainer"]
        Serialization["gtirb.Serialization"]
        Codecs["Type-Specific Codecs"]
        ProtobufPy["Python Protobuf Messages"]
    end

    subgraph "File I/O"
        GTIRBFile["GTIRB File"]
        MagicHeader["GTIRB Magic + Version"]
        ProtobufData["Serialized Protobuf Data"]
    end

    PyObject <--> LazyContainer
    LazyContainer <--> Serialization
    Serialization <--> Codecs
    Codecs <--> ProtobufPy
    
    ProtobufPy <--> GTIRBFile
    GTIRBFile --> MagicHeader
    GTIRBFile --> ProtobufData
```

**Python API Serialization Architecture**

Sources: [python/gtirb/ir.py:138-184](), [python/gtirb/auxdata.py:17-44](), [python/gtirb/module.py:242-296]()

## Common Lisp API

The Common Lisp API provides functional programming interfaces to GTIRB with emphasis on immutable data structures and symbolic computation. It integrates with the Common Lisp ecosystem through Quicklisp packaging.

### Lisp-Specific Design

The Common Lisp API leverages Lisp's strengths:

- **Symbolic Computation**: Natural handling of symbolic expressions and relocations
- **Functional Style**: Emphasis on pure functions and immutable transformations  
- **CLOS Integration**: Uses Common Lisp Object System for extensible class hierarchies
- **Reader Macros**: Custom syntax for GTIRB-specific operations

### Build Requirements

The Lisp API requires:
- SBCL 1.4.5 or later
- Quicklisp installation for dependency management
- Protocol Buffers support through Lisp libraries

Sources: [CMakeLists.txt:144-180]()

## Java API  

The Java API provides object-oriented access to GTIRB with integration into the Java ecosystem through Maven packaging and JUnit testing.

### Java Class Structure

The Java API follows standard Java naming conventions:

- Package: `com.grammatech.gtirb`
- Classes mirror C++ structure with Java naming conventions
- Maven-based build system with standard directory layout
- JUnit-based testing framework

### Maven Integration

The Java API integrates with Maven for:
- Dependency management
- Build lifecycle management  
- Automated testing with JUnit Platform
- Artifact packaging and distribution

Sources: [CMakeLists.txt:183-202](), [src/test/CMakeLists.txt:404-420]()

## Cross-Language Serialization

All language APIs share a common Protocol Buffers-based serialization format that ensures full interoperability. GTIRB files created in one language can be read and modified by any other language API.

### Protocol Buffers Schema

The serialization format includes:

- **File Header**: Magic bytes `GTIRB` plus version information
- **IR Structure**: Complete representation of the IR hierarchy
- **Type Versioning**: Schema version compatibility checking
- **Extension Support**: Forward-compatible auxiliary data encoding

### Version Compatibility

GTIRB maintains Protocol Buffers schema compatibility:

- Version information stored in both file header and IR message
- Automatic version validation during deserialization
- Error reporting for version mismatches

Sources: [python/gtirb/ir.py:152-172](), [CMakeLists.txt:21-22]()

---

