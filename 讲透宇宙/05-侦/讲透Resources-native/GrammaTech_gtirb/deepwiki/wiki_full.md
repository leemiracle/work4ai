# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.static](.ci/Dockerfile.static)
- [.ci/build.py](.ci/build.py)
- [.ci/gitlab-ci.yml](.ci/gitlab-ci.yml)
- [.flake8](.flake8)
- [README.md](README.md)
- [conanfile.py](conanfile.py)
- [cpack-config.cmake](cpack-config.cmake)
- [doc/binary-representation.md](doc/binary-representation.md)
- [doc/cpp/README.md](doc/cpp/README.md)
- [doc/examples/.stack-stamp.svg](doc/examples/.stack-stamp.svg)
- [doc/examples/api-walkthrough.cpp](doc/examples/api-walkthrough.cpp)
- [doc/examples/stack-stamp.md](doc/examples/stack-stamp.md)
- [include/gtirb/DecodeMode.hpp](include/gtirb/DecodeMode.hpp)
- [python/tests/helpers.py](python/tests/helpers.py)
- [src/test/TestHelpers.hpp](src/test/TestHelpers.hpp)

</details>



This document provides installation instructions and initial setup guidance for GTIRB across different platforms and package managers. It covers the essential steps to get GTIRB running and demonstrates basic usage patterns for each supported language API.

For detailed API usage examples, see [Examples and Use Cases](#1.2). For comprehensive API documentation, see the language-specific sections: [C++ API](#3.1), [Python API](#3.2), [Common Lisp API](#3.3), and [Java API](#3.4).

## Installation Overview

GTIRB supports multiple installation methods across different platforms and programming languages. The following diagram shows the available installation paths:

**GTIRB Installation Methods**
```mermaid
graph TB
    subgraph "Python Ecosystem"
        PyPI["PyPI Package<br/>pip install gtirb"]
        PyPIUnstable["Unstable Python<br/>Wheel Downloads"]
    end
    
    subgraph "Linux Packages"  
        APT["APT Repository<br/>Ubuntu 20/22/24"]
        Conan["Conan Packages<br/>Linux GCC/Clang"]
    end
    
    subgraph "Windows"
        WinZip["ZIP Archives<br/>Binary Distributions"]
        ConanWin["Conan Windows<br/>Debug/Release"]
    end
    
    subgraph "Development"
        Docker["Docker Images<br/>grammatech/ddisasm"]
        Source["Source Build<br/>CMake"]
    end
    
    GTIRB[GTIRB Installation] --> PyPI
    GTIRB --> APT  
    GTIRB --> Conan
    GTIRB --> WinZip
    GTIRB --> Docker
    GTIRB --> Source
```

Sources: [README.md:95-169](), [.ci/gitlab-ci.yml:411-507](), [conanfile.py:94-180]()

## Python API Installation

The Python API is the most straightforward installation method for getting started with GTIRB.

### Stable Release
```bash
pip install gtirb
```

### Development Version  
```bash
pip install https://download.grammatech.com/gtirb/files/python/gtirb-0.dev-py3-none-any.whl
```

### Verification
```python
import gtirb
ir = gtirb.IR()
print(f"GTIRB version: {gtirb.__version__}")
```

Sources: [README.md:113-129](), [.ci/gitlab-ci.yml:306-330]()

## C++ API Installation

The C++ API requires additional dependencies and varies by platform.

### Ubuntu Installation

**Add GTIRB APT Repository:**
```bash
wget -O - https://download.grammatech.com/gtirb/files/apt-repo/conf/apt.gpg.key | apt-key add -
echo "deb [arch=amd64] https://download.grammatech.com/gtirb/files/apt-repo focal stable" | sudo tee -a /etc/apt/sources.list
sudo apt-get update
sudo apt-get install libgtirb-dev
```

**Distribution-Specific Packages:**
| Ubuntu Version | Codename | APT Package Components |
|----------------|----------|------------------------|
| Ubuntu 20 | `focal` | `libgtirb`, `libgtirb-dev`, `libgtirb-dbg` |  
| Ubuntu 22 | `jammy` | `libgtirb`, `libgtirb-dev`, `libgtirb-dbg` |
| Ubuntu 24 | `noble` | `libgtirb`, `libgtirb-dev`, `libgtirb-dbg` |

### Windows Installation

Download and extract ZIP archives from `https://download.grammatech.com/gtirb/files/windows-release/`:
- `gtirb-<version>.win10.x64.zip` - Runtime library
- `gtirb-dev-<version>.win10.x64.zip` - Development headers and libraries

### Requirements

**C++ Build Dependencies:**
- CMake 3.10.0 or higher
- Protocol Buffers 3.0.0 or later  
- Boost 1.68.0 or later
- C++17 compatible compiler

**Linking Requirements:**
```bash
# Shared library build
g++ -lgtirb your_program.cpp

# Static library build  
g++ -lgtirb -lgtirb_proto your_program.cpp
```

Sources: [README.md:131-169](), [doc/cpp/README.md:19-65](), [cpack-config.cmake:12-47]()

## Language-Specific Setup

**C++ API Package Detection**
```mermaid
graph LR
    CMake["CMakeLists.txt<br/>find_package(gtirb REQUIRED)"]
    Headers["include/gtirb/<br/>gtirb.hpp"]
    Link["Linker Flags<br/>-lgtirb -lgtirb_proto"]
    
    CMake --> Headers
    CMake --> Link
    Headers --> Compile["C++ Compilation"]
    Link --> Compile
```

**Common Lisp Setup:**
```lisp
(ql:quickload '(:gtirb :gtirb-functions :gtirb-capstone))
```

**Java API Setup:**
```xml
<!-- Maven dependency in pom.xml -->
<dependency>
    <groupId>com.grammatech</groupId> 
    <artifactId>gtirb</artifactId>
    <version>LATEST</version>
</dependency>
```

Sources: [doc/cpp/README.md:54-65](), [doc/examples/stack-stamp.md:127-142]()

## Basic Usage Verification

### C++ Basic Usage
```cpp
#include <gtirb/gtirb.hpp>
#include <iostream>

int main() {
    gtirb::Context ctx;
    auto* ir = gtirb::IR::Create(ctx);
    auto* module = ir->addModule(ctx, "test");
    std::cout << "Created GTIRB IR with module: " 
              << module->getName() << std::endl;
    return 0;
}
```

### Python Basic Usage  
```python
import gtirb

# Create new IR
ir = gtirb.IR()
module = gtirb.Module(name="test", ir=ir)
print(f"Created GTIRB IR with module: {module.name}")

# Load existing GTIRB file
ir_loaded = gtirb.IR.load_protobuf("example.gtirb")
```

### Serialization Verification
```python
# Save GTIRB to file
ir.save_protobuf("output.gtirb")

# Verify file structure (8-byte signature + protobuf data)
with open("output.gtirb", "rb") as f:
    signature = f.read(8)
    print(f"GTIRB signature: {signature}")
```

Sources: [doc/examples/api-walkthrough.cpp:8-30](), [README.md:232-246]()

## Development Environment

### Docker Setup
```bash
docker pull grammatech/ddisasm:latest
docker run -it grammatech/ddisasm bash
```

### Source Build
```bash
git clone https://github.com/GrammaTech/gtirb.git
cd gtirb
mkdir build && cd build
cmake .. -DGTIRB_CXX_API=ON -DGTIRB_PY_API=ON  
cmake --build .
ctest
```

**CMake Configuration Options:**
| Option | Description | Default |
|--------|-------------|---------|
| `GTIRB_CXX_API` | Build C++ API | OFF |
| `GTIRB_PY_API` | Build Python API | OFF |  
| `GTIRB_CL_API` | Build Common Lisp API | OFF |
| `GTIRB_JAVA_API` | Build Java API | OFF |
| `GTIRB_BUILD_SHARED_LIBS` | Build shared libraries | ON |

Sources: [README.md:170-193](), [.ci/gitlab-ci.yml:134-162]()

## Next Steps

After successful installation:

1. **Try Examples**: Work through the examples in [Examples and Use Cases](#1.2)
2. **Read API Documentation**: Explore language-specific APIs in sections [3.1](#3.1)-[3.4](#3.4)  
3. **Understand Data Model**: Review the [Core Architecture](#2) for deeper understanding
4. **Binary Analysis**: Use with `ddisasm` for binary disassembly and `gtirb-pprinter` for code generation

Sources: [README.md:216-261](), [doc/examples/stack-stamp.md:1-36]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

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
- [python/gtirb/__init__.py](python/gtirb/__init__.py)
- [python/gtirb/cfg.py](python/gtirb/cfg.py)
- [python/tests/test_cfg.py](python/tests/test_cfg.py)
- [python/tests/test_deep_eq.py](python/tests/test_deep_eq.py)
- [python/tests/test_ir.py](python/tests/test_ir.py)
- [python/tests/test_properties.py](python/tests/test_properties.py)
- [python/tests/test_repr.py](python/tests/test_repr.py)
- [src/test/TestHelpers.hpp](src/test/TestHelpers.hpp)

</details>



This document provides practical examples and concrete use cases demonstrating how to use GTIRB for binary analysis and transformation tasks. It covers real-world scenarios including security hardening transformations, basic IR manipulation, and common analysis workflows. For installation and setup information, see [Getting Started](#1.1). For detailed architectural concepts, see [Core Architecture](#2).

## Binary Analysis and Transformation Workflow

GTIRB supports a complete binary analysis and transformation pipeline, from disassembly to rewritten executables. The following diagram illustrates the typical workflow and the key components involved:

```mermaid
flowchart TD
    Binary["Input Binary\n(ELF, PE, Mach-O)"] --> Disasm["ddisasm\nDisassembler"]
    Disasm --> GTIRB1["GTIRB File\n(.gtirb)"]
    GTIRB1 --> Analysis["Analysis Tools\n(Custom Python/C++/Lisp)"]
    GTIRB1 --> Transform["Transformation Tools\n(gtirb-stack-stamp)"]
    Analysis --> GTIRB2["Modified GTIRB\n(with AuxData)"]
    Transform --> GTIRB3["Transformed GTIRB\n(modified CFG/blocks)"]
    GTIRB2 --> PrettyPrint["gtirb-pprinter\nCode Generator"]
    GTIRB3 --> PrettyPrint
    PrettyPrint --> Assembly["Assembly Output\n(.s file)"]
    Assembly --> Linker["as/ld\nAssembler/Linker"]
    Linker --> NewBinary["Modified Binary\n(executable)"]
```

**Binary Analysis Workflow Components**

This workflow demonstrates how GTIRB serves as an intermediate representation that enables tool interoperability. The `ddisasm` disassembler produces GTIRB files that can be analyzed and transformed by multiple tools before being reassembled.

Sources: [README.md:98-111](), [doc/examples/stack-stamp.md:10-23]()

## Stack Stamp Security Transformation

The stack-stamp transformation is a comprehensive example of implementing binary hardening using GTIRB. It demonstrates ROP (Return-Oriented Programming) defense by encrypting return addresses on the stack.

### Stack Stamp Architecture

```mermaid
flowchart TD
    IR["gtirb::IR"] --> Module["gtirb::Module"]
    Module --> Functions["Function Detection\n(gtirb-functions)"]
    Module --> CFG["gtirb::CFG\nControl Flow Graph"]
    
    Functions --> EntryBlocks["Function Entry\nCodeBlocks"]
    Functions --> ExitBlocks["Function Exit\nCodeBlocks"] 
    
    EntryBlocks --> Encrypt["Insert Encryption\nxorl $SECRET,(%rsp)"]
    ExitBlocks --> Decrypt["Insert Decryption\nxorl $SECRET,(%rsp)"]
    
    CFG --> EdgeAnalysis["Edge Analysis\nReturn/Call patterns"]
    EdgeAnalysis --> Encrypt
    EdgeAnalysis --> Decrypt
    
    Encrypt --> ModifiedCFG["Modified CFG\nNew CodeBlocks"]
    Decrypt --> ModifiedCFG
    ModifiedCFG --> OutputIR["Hardened IR"]
```

**Stack Stamp Implementation Flow**

The transformation identifies function boundaries using auxiliary data, inserts encryption at function entries, and decryption at exits. Each function gets a unique secret key stored as an immediate operand in XOR instructions.

Sources: [doc/examples/stack-stamp.md:198-228]()

### Multi-Language Implementation Comparison

The stack-stamp example is implemented in all three GTIRB API languages, demonstrating different approaches:

| Language | Key Classes | Implementation Style |
|----------|-------------|---------------------|
| **Python** | `gtirb.IR`, `gtirb.CodeBlock`, `gtirb.CFG` | Pythonic iteration with `gtirb_functions` |
| **C++** | `gtirb::IR`, `gtirb::CodeBlock`, `gtirb::CFG` | Template-based with Boost.Graph integration |
| **Common Lisp** | Proto-backed classes, functional patterns | S-expression based manipulation |

Sources: [doc/examples/stack-stamp.md:244-290]()

## API Walkthrough Examples

The following examples demonstrate fundamental GTIRB operations across different API languages. These patterns form the foundation for most binary analysis and transformation tasks.

### Core IR Construction Pattern

```mermaid
graph TD
    Context["gtirb::Context\nMemory Management"] --> IR["gtirb::IR::Create()"]
    IR --> Module["gtirb::Module::Create()\nname='example'"]
    Module --> Section["gtirb::Section::Create()\nname='.text'"]
    Section --> ByteInterval["gtirb::ByteInterval::Create()\nAddr(2048), size=466"]
    ByteInterval --> DataBlock["gtirb::DataBlock::Create()\nsize=6, offset=0"]
    ByteInterval --> CodeBlock["gtirb::CodeBlock::Create()\nsize=4, offset=12"]
    Module --> Symbol["gtirb::Symbol::Create()\nname='data1', payload=DataBlock"]
    IR --> CFG["gtirb::CFG\naddEdge(B1, B2, label)"]
```

**GTIRB Object Creation Hierarchy**

This pattern shows the typical object creation sequence where each level contains and manages the objects below it. The `Context` manages memory lifecycle for all objects.

Sources: [doc/examples/api-walkthrough.cpp:22-86]()

### Symbol and Block Resolution Example

The following C++ code pattern demonstrates how to query GTIRB for symbols and blocks:

```cpp
// Symbol lookup by address - multiple results possible
for (const auto& Sym : M->findSymbols(Addr(2054))) {
    assert(Sym.getName() == "data2" || Sym.getName() == "duplicateReferent");
    assert(Sym.getReferent<DataBlock>() == D2);
}

// Block lookup by address range
auto Blocks = M->findBlocksAt(Addr(2048), Addr(4096));
```

This pattern handles the reality that multiple symbols can reference the same address and multiple blocks can overlap at the same location.

Sources: [doc/examples/api-walkthrough.cpp:92-116]()

### Control Flow Graph Manipulation

```mermaid
graph LR
    CodeBlock1["gtirb::CodeBlock\nB1"] -->|"EdgeType::Fallthrough"| CodeBlock2["gtirb::CodeBlock\nB2"]
    CodeBlock1 -->|"EdgeType::Branch\nconditional=true"| CodeBlock3["gtirb::CodeBlock\nB3"]
    CodeBlock2 -->|"EdgeType::Call"| ProxyBlock["gtirb::ProxyBlock\nExternal Function"]
    
    subgraph "Edge Labels"
        Label1["ConditionalEdge::OnFalse\nDirectEdge::IsDirect\nEdgeType::Fallthrough"]
        Label2["ConditionalEdge::OnTrue\nDirectEdge::IsDirect\nEdgeType::Branch"]
    end
```

**CFG Edge Types and Labels**

The CFG uses strongly-typed edge labels to distinguish different types of control flow transfers. This enables precise control flow analysis and transformation.

Sources: [doc/examples/api-walkthrough.cpp:68-75](), [python/gtirb/cfg.py:24-76]()

## Common Use Case Patterns

### Loading and Saving GTIRB Files

**C++ Pattern:**
```cpp
// Loading
Context C;
std::ifstream In("path/to/file");
auto* IR = gtirb::IR::load(C, In);

// Saving  
std::ofstream Out("path/to/file");
IR->save(Out);
```

**Python Pattern:**
```python
# Loading
ir = gtirb.IR.load_protobuf("ls.gtirb")

# Saving
ir.save_protobuf("ls-modified.gtirb")
```

Sources: [doc/examples/api-walkthrough.cpp:163-167](), [python/tests/test_ir.py:68-75]()

### AuxData Usage for Analysis Results

AuxData enables tools to share analysis results through standardized schemas:

```mermaid
graph TD
    Schema["gtirb::schema::Types\nPredefined Schema"] --> AuxData["gtirb::AuxData\nType-safe Container"]
    CustomSchema["Custom Schema\nUser-defined"] --> AuxData
    
    AuxData --> ModuleData["Module::aux_data\nPer-module metadata"]
    AuxData --> IRData["IR::aux_data\nGlobal metadata"]
    
    ModuleData --> TypeInfo["Block Type Information\n{UUID -> 'string', UUID -> 'uleb128'}"]
    IRData --> GlobalAnalysis["Cross-module Analysis\nFunction boundaries, etc."]
```

**AuxData Schema Architecture**

AuxData provides extensible metadata storage with type safety and cross-language compatibility through Protocol Buffers serialization.

Sources: [doc/examples/api-walkthrough.cpp:84-86](), [doc/examples/api-walkthrough.cpp:152-158]()

### Symbolic Expression Handling

Symbolic expressions represent relocations and address calculations that depend on symbol values:

```mermaid
graph TD
    ByteInterval["gtirb::ByteInterval\nContains raw bytes"] --> SymExpr["Symbolic Expressions\nMap<offset, expression>"]
    
    Symbol["gtirb::Symbol\nNamed reference"] --> SymAddrConst["SymAddrConst\nSymbol + constant offset"]
    Symbol --> SymAddrAddr["SymAddrAddr\nSymbol1 - Symbol2 * scale + offset"]
    
    SymAddrConst --> SymExpr
    SymAddrAddr --> SymExpr
    
    SymExpr --> Relocation["Relocation Information\nFor assembler/linker"]
```

**Symbolic Expression Types**

GTIRB represents complex address calculations through symbolic expressions, enabling accurate relocation handling during binary transformation.

Sources: [doc/examples/api-walkthrough.cpp:77-78](), [doc/binary-representation.md:99-118]()

### Iteration and Query Patterns

GTIRB provides multiple ways to iterate over objects, each with different ordering guarantees:

| Method | Ordering | Use Case |
|--------|----------|----------|
| `Module::blocks()` | Address, size, kind, decode_mode, UUID | Address-based analysis |
| `ByteInterval::blocks()` | Offset, size, kind, decode_mode, UUID | Within-section processing |
| `CFG::vertices()` | Unordered | Graph algorithms |
| `IR::cfg_nodes()` | Unordered | Find all CFG participants |

Sources: [doc/cpp/README.md:72-92](), [python/tests/test_properties.py:36-127]()

---

# Page: Core Architecture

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

# Page: Data Model Hierarchy

# Data Model Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gtirb/IR.hpp](include/gtirb/IR.hpp)
- [include/gtirb/Module.hpp](include/gtirb/Module.hpp)
- [include/gtirb/Section.hpp](include/gtirb/Section.hpp)
- [include/gtirb/Symbol.hpp](include/gtirb/Symbol.hpp)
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
- [src/IR.cpp](src/IR.cpp)
- [src/Module.cpp](src/Module.cpp)
- [src/Section.cpp](src/Section.cpp)
- [src/Symbol.cpp](src/Symbol.cpp)
- [src/test/IR.test.cpp](src/test/IR.test.cpp)
- [src/test/Module.test.cpp](src/test/Module.test.cpp)
- [src/test/Symbol.test.cpp](src/test/Symbol.test.cpp)

</details>



This page explains GTIRB's fundamental data model hierarchy and the relationships between core entities. The hierarchy represents how binary analysis artifacts are organized from the top-level IR container down to individual code and data blocks. This document covers the structural containment relationships and how different GTIRB entities reference each other.

For information about memory management and object lifecycle, see [Memory Management and Node System](#2.2). For details about the ByteInterval and block implementation, see [ByteIntervals and Block Types](#2.3).

## Core Hierarchy Overview

GTIRB uses a strict containment hierarchy where each level represents increasingly fine-grained binary analysis artifacts:

**Containment Hierarchy: IR → Module → Section → ByteInterval → Block**

```mermaid
graph TD
    IR["IR<br/>Top-level container"]
    Module1["Module<br/>Binary/Library"]
    Module2["Module<br/>Binary/Library"]
    Section1["Section<br/>Named region"]
    Section2["Section<br/>Named region"]
    ByteInterval1["ByteInterval<br/>Contiguous bytes"]
    ByteInterval2["ByteInterval<br/>Contiguous bytes"]
    CodeBlock1["CodeBlock"]
    DataBlock1["DataBlock"]
    CodeBlock2["CodeBlock"]
    
    CFG["CFG<br/>Control Flow Graph"]
    Symbol1["Symbol"]
    Symbol2["Symbol"]
    ProxyBlock1["ProxyBlock<br/>External reference"]
    
    IR --> Module1
    IR --> Module2
    IR --> CFG
    Module1 --> Section1
    Module1 --> Section2
    Module1 --> Symbol1
    Module1 --> Symbol2
    Module1 --> ProxyBlock1
    Section1 --> ByteInterval1
    Section2 --> ByteInterval2
    ByteInterval1 --> CodeBlock1
    ByteInterval1 --> DataBlock1
    ByteInterval2 --> CodeBlock2
    
    CFG -.-> CodeBlock1
    CFG -.-> CodeBlock2
    CFG -.-> ProxyBlock1
    Symbol1 -.-> CodeBlock1
    Symbol2 -.-> DataBlock1
```

Sources: [include/gtirb/IR.hpp:42-75](), [include/gtirb/Module.hpp:104-107](), [include/gtirb/Section.hpp:60-66](), [python/gtirb/ir.py:38-44]()

## IR Level

The `IR` class serves as the top-level container holding all binary analysis results. Each `IR` instance represents a complete analysis session.

```mermaid
graph LR
    IR["IR"]
    Modules["modules<br/>ModuleSet"]
    CFG["cfg<br/>CFG"]
    AuxData["aux_data<br/>AuxDataContainer"]
    Version["version<br/>int"]
    
    IR --> Modules
    IR --> CFG
    IR --> AuxData
    IR --> Version
    
    Module1["Module"]
    Module2["Module"]
    Edge1["Edge"]
    Edge2["Edge"]
    
    Modules --> Module1
    Modules --> Module2
    CFG --> Edge1
    CFG --> Edge2
```

**Key IR Properties:**
- `modules`: Collection of `Module` objects indexed by name and pointer
- `cfg`: Control Flow Graph connecting `CodeBlock` and `ProxyBlock` nodes
- `aux_data`: Extensible metadata storage
- `version`: Protobuf schema version

**C++ API:**
- Iterator types: `module_iterator`, `const_module_iterator`
- Access methods: `modules_begin()`, `modules_end()`, `findModules(name)`
- CFG access: `getCFG()`

**Python API:**
- `modules`: `_ModuleList` with automatic parent-child relationship management
- `cfg`: `CFG` object with edge collection
- Properties for cross-module iteration: `proxy_blocks`, `sections`, `symbols`

Sources: [include/gtirb/IR.hpp:76-104](), [python/gtirb/ir.py:38-89](), [src/IR.cpp:110-116]()

## Module Level

The `Module` class represents a single loadable binary (executable or library) with its metadata and contained sections.

```mermaid
graph TD
    Module["Module"]
    
    Properties["Binary Properties"]
    BinaryPath["binary_path<br/>string"]
    FileFormat["file_format<br/>FileFormat"]
    ISA["isa<br/>ISA"]
    ByteOrder["byte_order<br/>ByteOrder"]
    PreferredAddr["preferred_addr<br/>Addr"]
    RebaseDelta["rebase_delta<br/>int64_t"]
    EntryPoint["entry_point<br/>CodeBlock*"]
    
    Collections["Collections"]
    Sections["sections<br/>SectionSet"]
    Symbols["symbols<br/>SymbolSet"]
    ProxyBlocks["proxies<br/>ProxyBlockSet"]
    
    Module --> Properties
    Module --> Collections
    Properties --> BinaryPath
    Properties --> FileFormat
    Properties --> ISA
    Properties --> ByteOrder
    Properties --> PreferredAddr
    Properties --> RebaseDelta
    Properties --> EntryPoint
    
    Collections --> Sections
    Collections --> Symbols
    Collections --> ProxyBlocks
```

**Module Properties:**
- **File Metadata**: `binary_path`, `file_format` (ELF, PE, MACHO, etc.), `name`
- **Architecture**: `isa` (X64, ARM64, etc.), `byte_order` (Little/Big endian)
- **Memory Layout**: `preferred_addr`, `rebase_delta`, `entry_point`

**Module Collections:**
Each collection uses Boost.MultiIndex for efficient multi-key access:
- `sections`: Indexed by address, name, and pointer
- `symbols`: Indexed by address, name, pointer, and referent
- `proxies`: Simple set of external reference blocks

**C++ Multi-Index Access Patterns:**
```cpp
// By address
auto sections_at_addr = module->findSectionsAt(addr);
// By name  
auto sections_named = module->findSections("main");
// By symbol referent
auto symbols_for_block = module->findSymbols(*code_block);
```

Sources: [include/gtirb/Module.hpp:107-183](), [python/gtirb/module.py:32-56](), [src/Module.cpp:73-80]()

## Section Level

The `Section` class represents named memory regions (e.g., ".text", ".data", ".bss") containing related byte intervals.

```mermaid
graph TD
    Section["Section"]
    
    Metadata["Section Metadata"]
    Name["name<br/>string"]
    Flags["flags<br/>set&lt;SectionFlag&gt;"]
    
    Content["Content Organization"]
    ByteIntervals["byte_intervals<br/>ByteIntervalSet"]
    IntervalAddrs["ByteIntervalAddrs<br/>interval_map"]
    
    SectionFlags["SectionFlag Values"]
    Readable["Readable"]
    Writable["Writable"]
    Executable["Executable"]
    Loaded["Loaded"]
    Initialized["Initialized"]
    ThreadLocal["ThreadLocal"]
    
    AddressQueries["Address-based Queries"]
    FindAt["findByteIntervalsAt(addr)"]
    FindOn["findByteIntervalsOn(addr)"]
    
    Section --> Metadata
    Section --> Content
    Metadata --> Name
    Metadata --> Flags
    Content --> ByteIntervals
    Content --> IntervalAddrs
    
    Flags --> SectionFlags
    SectionFlags --> Readable
    SectionFlags --> Writable
    SectionFlags --> Executable
    SectionFlags --> Loaded
    SectionFlags --> Initialized
    SectionFlags --> ThreadLocal
    
    Content --> AddressQueries
    AddressQueries --> FindAt
    AddressQueries --> FindOn
```

**Section Address Calculation:**
- `getAddress()`: Returns lowest address of contained `ByteInterval` objects
- `getSize()`: Returns span from lowest to highest address
- Returns `std::nullopt` if any `ByteInterval` lacks an address

**Interval Index:**
Sections maintain a `boost::icl::interval_map` for efficient address-based queries:
- Maps address intervals to sets of overlapping `ByteInterval` objects
- Automatically updated when `ByteInterval` addresses change via observer pattern

Sources: [include/gtirb/Section.hpp:60-330](), [python/gtirb/section.py:24-33](), [src/Section.cpp:51-59]()

## ByteInterval and Block Level

`ByteInterval` represents contiguous byte sequences with contained code and data blocks. This is where actual binary content is stored.

```mermaid
graph TD
    ByteInterval["ByteInterval"]
    
    AddressInfo["Address Information"]
    Address["address<br/>optional&lt;Addr&gt;"]
    Size["size<br/>uint64_t"]
    Contents["contents<br/>bytes"]
    
    BlockCollections["Block Collections"]
    Blocks["blocks<br/>BlockSet"]
    BlockAddrs["BlockAddrs<br/>interval_map"]
    SymExprs["symbolic_expressions<br/>map&lt;offset,SymExpr&gt;"]
    
    BlockTypes["Block Types"]
    CodeBlock["CodeBlock<br/>Executable instructions"]
    DataBlock["DataBlock<br/>Data objects"]
    
    AddressResolution["Address Resolution"]
    BlockToAddr["Block offset + interval address"]
    SymExprResolution["Symbolic expression resolution"]
    
    ByteInterval --> AddressInfo
    ByteInterval --> BlockCollections
    AddressInfo --> Address
    AddressInfo --> Size
    AddressInfo --> Contents
    
    BlockCollections --> Blocks
    BlockCollections --> BlockAddrs
    BlockCollections --> SymExprs
    
    Blocks --> BlockTypes
    BlockTypes --> CodeBlock
    BlockTypes --> DataBlock
    
    ByteInterval --> AddressResolution
    AddressResolution --> BlockToAddr
    AddressResolution --> SymExprResolution
```

**ByteInterval Properties:**
- `address`: Optional fixed memory address
- `size`: Total size including uninitialized bytes (BSS)
- `contents`: Actual byte data (length ≤ size)

**Block Address Calculation:**
```
block_address = byte_interval.address + block.offset
```

**Block Organization:**
- All blocks stored in single `ByteInterval` share relative positioning constraints
- `CodeBlock`: Executable instructions with decode mode and size
- `DataBlock`: Data objects with size but no decode semantics

Sources: [python/gtirb/byteinterval.py:36-64](), [python/gtirb/block.py:52-146](), [include/gtirb/Section.hpp:163-298]()

## Cross-Cutting Relationships

Two primary mechanisms enable cross-references between hierarchy levels: Symbols and the Control Flow Graph.

```mermaid
graph TD
    subgraph "Containment Hierarchy"
        IR --> Module
        Module --> Section  
        Section --> ByteInterval
        ByteInterval --> CodeBlock
        ByteInterval --> DataBlock
    end
    
    subgraph "Cross-References"
        Symbol1["Symbol<br/>name: 'main'"]
        Symbol2["Symbol<br/>name: 'data_ptr'"]
        CFGEdge1["CFG Edge<br/>Fall-through"]
        CFGEdge2["CFG Edge<br/>Call"]
    end
    
    subgraph "External References"
        ProxyBlock["ProxyBlock<br/>External function"]
    end
    
    Symbol1 -.-> CodeBlock
    Symbol2 -.-> DataBlock
    CFGEdge1 -.-> CodeBlock
    CFGEdge2 -.-> ProxyBlock
    
    Module --> Symbol1
    Module --> Symbol2
    Module --> ProxyBlock
    IR --> CFGEdge1
    IR --> CFGEdge2
```

**Symbol Reference Patterns:**
- **Node Referent**: `Symbol` → `CodeBlock`/`DataBlock`/`ProxyBlock`
- **Address Referent**: `Symbol` → `Addr` (absolute address)
- **Multi-Index**: Symbols indexed by name, address, and referent for efficient lookup

**CFG Connectivity:**
- Vertices: `CodeBlock` and `ProxyBlock` instances
- Edges: Represent control flow with labels (fall-through, call, return, etc.)
- Cross-module: CFG edges can span `Module` boundaries via `ProxyBlock`

**Observer Pattern Updates:**
When blocks move between `ByteInterval` objects, observers automatically update:
- Symbol address indices in containing `Module`
- CFG vertex addresses in containing `IR`
- Section interval maps

Sources: [include/gtirb/Symbol.hpp:40-176](), [include/gtirb/Module.hpp:139-156](), [src/Module.cpp:326-386](), [python/gtirb/symbol.py:19-31]()

---

# Page: Memory Management and Node System

# Memory Management and Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cpp/Doxyfile.in](doc/cpp/Doxyfile.in)
- [include/gtirb/Allocator.hpp](include/gtirb/Allocator.hpp)
- [include/gtirb/AuxData.hpp](include/gtirb/AuxData.hpp)
- [include/gtirb/Casting.hpp](include/gtirb/Casting.hpp)
- [include/gtirb/Context.hpp](include/gtirb/Context.hpp)
- [include/gtirb/Node.hpp](include/gtirb/Node.hpp)
- [src/AuxData.cpp](src/AuxData.cpp)
- [src/Context.cpp](src/Context.cpp)
- [src/Node.cpp](src/Node.cpp)
- [src/Serialization.cpp](src/Serialization.cpp)
- [src/Serialization.hpp](src/Serialization.hpp)
- [src/test/Allocator.test.cpp](src/test/Allocator.test.cpp)
- [src/test/AuxData.test.cpp](src/test/AuxData.test.cpp)
- [src/test/Node.test.cpp](src/test/Node.test.cpp)

</details>



This document covers GTIRB's memory management architecture and the Node base class system that underlies all GTIRB entities. It explains how `Context` manages object lifecycles, the UUID-based referencing system, and specialized memory allocators.

For information about the data model hierarchy (IR→Module→Section→ByteInterval), see [Data Model Hierarchy](#2.1). For details about AuxData extensibility mechanisms, see [AuxData System](#2.6).

## Context-Based Memory Management

GTIRB uses a centralized memory management approach through the `Context` class, which owns and manages the lifecycle of all Node objects. The Context acts as a factory and registry for all GTIRB entities.

### Context Architecture

```mermaid
graph TB
    Context["Context<br/>Memory Manager"]
    UuidMap["std::map&lt;UUID, Node*&gt;<br/>UUID Registry"]
    
    subgraph "Specialized Allocators"
        NodeAlloc["SpecificBumpPtrAllocator&lt;Node&gt;"]
        IRAlloc["SpecificBumpPtrAllocator&lt;IR&gt;"]
        ModuleAlloc["SpecificBumpPtrAllocator&lt;Module&gt;"]
        SectionAlloc["SpecificBumpPtrAllocator&lt;Section&gt;"]
        ByteIntervalAlloc["SpecificBumpPtrAllocator&lt;ByteInterval&gt;"]
        CodeBlockAlloc["SpecificBumpPtrAllocator&lt;CodeBlock&gt;"]
        DataBlockAlloc["SpecificBumpPtrAllocator&lt;DataBlock&gt;"]
        ProxyBlockAlloc["SpecificBumpPtrAllocator&lt;ProxyBlock&gt;"]
        SymbolAlloc["SpecificBumpPtrAllocator&lt;Symbol&gt;"]
    end
    
    Context --> UuidMap
    Context --> NodeAlloc
    Context --> IRAlloc
    Context --> ModuleAlloc
    Context --> SectionAlloc
    Context --> ByteIntervalAlloc
    Context --> CodeBlockAlloc
    Context --> DataBlockAlloc
    Context --> ProxyBlockAlloc
    Context --> SymbolAlloc
```

The Context maintains separate allocators for each Node type, enabling type-specific memory optimization. When a Node is created, the Context:

1. Allocates memory from the appropriate specialized allocator
2. Registers the Node's UUID in the lookup map
3. Returns a pointer to the constructed object

Sources: [include/gtirb/Context.hpp:64-84](), [src/Context.cpp:58-84]()

### Memory Allocation Strategy

GTIRB uses bump-pointer allocation for high-performance memory management:

| Allocator Type | Purpose | Characteristics |
|---|---|---|
| `SpecificBumpPtrAllocator<T>` | Type-specific allocation | No individual deallocation, bulk cleanup on destruction |
| `BumpPtrAllocatorImpl` | Underlying allocator | Slab-based allocation with exponential growth |
| Slab Management | Memory chunks | 4KB default slab size, grows exponentially |

The allocators provide O(1) allocation with minimal fragmentation by using contiguous memory slabs.

Sources: [include/gtirb/Allocator.hpp:111-282](), [include/gtirb/Context.hpp:70-78]()

## Node Base Class System

All GTIRB entities inherit from the `Node` base class, which provides UUID-based identity and type information.

### Node Hierarchy and Kind System

```mermaid
graph TB
    Node["Node<br/>(Kind::Node)"]
    CfgNode["CfgNode<br/>(Kind::CfgNode)"]
    CodeBlock["CodeBlock<br/>(Kind::CodeBlock)"]
    ProxyBlock["ProxyBlock<br/>(Kind::ProxyBlock)"]
    DataBlock["DataBlock<br/>(Kind::DataBlock)"]
    IR["IR<br/>(Kind::IR)"]
    Module["Module<br/>(Kind::Module)"]
    Section["Section<br/>(Kind::Section)"]
    Symbol["Symbol<br/>(Kind::Symbol)"]
    ByteInterval["ByteInterval<br/>(Kind::ByteInterval)"]
    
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

Each Node has a `Kind` enum value that enables:
- Fast type checking without RTTI
- Safe downcasting using the casting system
- Hierarchical type relationships (e.g., `CodeBlock` is a `CfgNode` is a `Node`)

Sources: [include/gtirb/Node.hpp:47-60](), [src/Node.cpp:24-30]()

### Node Construction and Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant Context
    participant UUIDGenerator
    participant Allocator
    participant Node
    
    Client->>Context: Create<NodeType>()
    Context->>Allocator: Allocate<NodeType>()
    Allocator-->>Context: void* memory
    Context->>UUIDGenerator: generate UUID
    UUIDGenerator-->>Context: UUID
    Context->>Node: construct in allocated memory
    Node->>Context: registerNode(UUID, this)
    Context-->>Client: NodeType* pointer
```

Node objects cannot be copied or moved - they have a fixed identity tied to their UUID and Context.

Sources: [include/gtirb/Node.hpp:85-97](), [src/Node.cpp:21-30]()

## UUID System and Node Lookup

GTIRB uses UUIDs (`boost::uuids::uuid`) to provide globally unique identifiers for all Node objects.

### UUID Management

```mermaid
graph LR
    subgraph "UUID Generation"
        Generator["boost::uuids::random_generator<br/>UUIDGenerator"]
    end
    
    subgraph "UUID Registry"
        UuidMap["std::map&lt;UUID, Node*&gt;<br/>Context::UuidMap"]
    end
    
    subgraph "Node Lookup"
        GetByUUID["Node::getByUUID()"]
        FindNode["Context::findNode()"]
    end
    
    Generator --> UuidMap
    UuidMap --> GetByUUID
    UuidMap --> FindNode
```

The UUID system provides:

- **Unique Identity**: Each Node gets a cryptographically random UUID
- **Cross-Reference Resolution**: Nodes can reference each other by UUID
- **Serialization Stability**: UUIDs remain consistent across save/load cycles
- **Fast Lookup**: O(log n) UUID-to-Node resolution via `std::map`

Sources: [src/Node.cpp:21-22](), [include/gtirb/Context.hpp:83-87](), [include/gtirb/Node.hpp:66-75]()

## Casting System

GTIRB provides a type-safe casting system that works without C++ RTTI, using the Node `Kind` enum for type identification.

### Casting Operations

| Operation | Purpose | Safety |
|---|---|---|
| `isa<T>(node)` | Type checking | Returns bool, never fails |
| `cast<T>(node)` | Asserting cast | Asserts type match, faster |
| `dyn_cast<T>(node)` | Safe cast | Returns nullptr on type mismatch |
| `cast_or_null<T>(node)` | Nullable asserting cast | Handles null input |
| `dyn_cast_or_null<T>(node)` | Nullable safe cast | Handles null input and type mismatch |

### Casting Implementation

```mermaid
graph TB
    subgraph "Type Checking (isa)"
        IsaImpl["isa_impl&lt;To, From&gt;"]
        ClassOf["To::classof()"]
        KindCheck["classofKind(Kind)"]
    end
    
    subgraph "Cast Operations"
        Cast["cast&lt;T&gt;()"]
        DynCast["dyn_cast&lt;T&gt;()"]
        Assert["assert(isa&lt;T&gt;())"]
    end
    
    IsaImpl --> ClassOf
    ClassOf --> KindCheck
    Cast --> Assert
    DynCast --> IsaImpl
    Assert --> IsaImpl
```

The casting system leverages the `Kind` enum hierarchy to determine type relationships efficiently:

```cpp
// Example: checking if CodeBlock is a CfgNode
static bool classofKind(Kind K) {
    return K >= Kind::CfgNode && K <= Kind::LAST_CfgNode;
}
```

Sources: [include/gtirb/Casting.hpp:250-315](), [include/gtirb/Node.hpp:109-112]()

## Memory Allocators

GTIRB uses specialized bump-pointer allocators that optimize for the typical usage patterns of binary analysis applications.

### BumpPtrAllocator Architecture

```mermaid
graph TB
    subgraph "BumpPtrAllocatorImpl"
        CurPtr["char* CurPtr<br/>Current allocation pointer"]
        End["char* End<br/>End of current slab"]
        Slabs["std::vector&lt;void*&gt;<br/>Memory slabs"]
        CustomSlabs["std::vector&lt;pair&lt;void*, size_t&gt;&gt;<br/>Large allocations"]
    end
    
    subgraph "Slab Management"
        SlabSize["4KB default slab size"]
        GrowthStrategy["Exponential growth<br/>Double every 128 slabs"]
        LargeAllocs["Custom slabs for large objects"]
    end
    
    CurPtr --> Slabs
    End --> Slabs
    Slabs --> SlabSize
    SlabSize --> GrowthStrategy
    CustomSlabs --> LargeAllocs
```

### Allocation Characteristics

| Feature | Implementation | Benefit |
|---|---|---|
| **Bump Pointer** | Linear allocation within slabs | O(1) allocation time |
| **Slab Growth** | Exponential size increase | Reduces allocation frequency |
| **No Individual Free** | Bulk deallocation only | Eliminates fragmentation |
| **Alignment Handling** | Automatic alignment adjustment | Memory efficiency |
| **Large Object Support** | Separate custom-sized slabs | Handles arbitrary object sizes |

The allocator is optimized for GTIRB's "allocate many, free all at once" usage pattern typical in binary analysis workflows.

Sources: [include/gtirb/Allocator.hpp:111-282](), [src/test/Allocator.test.cpp:39-62]()

## Object Lifecycle Management

GTIRB's object lifecycle follows a strict pattern managed entirely by the Context.

### Lifecycle Phases

```mermaid
stateDiagram-v2
    [*] --> Allocated : Context::Create<T>()
    Allocated --> Registered : registerNode(UUID, this)
    Registered --> Active : Construction complete
    Active --> Active : Normal usage
    Active --> Cleanup : Context destruction
    Cleanup --> Unregistered : unregisterNode(this)
    Unregistered --> Deallocated : ~Node()
    Deallocated --> [*] : Memory freed
```

### Memory Cleanup Strategy

When a Context is destroyed, cleanup occurs in this order:

1. **Node Destructors**: All Node destructors are called automatically by `SpecificBumpPtrAllocator<T>::~SpecificBumpPtrAllocator()`
2. **UUID Unregistration**: Each Node unregisters itself from the UUID map in `~Node()`
3. **Slab Deallocation**: All memory slabs are freed by the allocators
4. **UUID Map Cleanup**: The UUID map is destroyed

This approach ensures proper cleanup without requiring explicit deallocation calls.

Sources: [src/Node.cpp:30](), [include/gtirb/Allocator.hpp:333-356](), [src/Context.cpp:34-46]()

---

# Page: ByteIntervals and Block Types

# ByteIntervals and Block Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gtirb/ByteInterval.hpp](include/gtirb/ByteInterval.hpp)
- [include/gtirb/CodeBlock.hpp](include/gtirb/CodeBlock.hpp)
- [include/gtirb/DataBlock.hpp](include/gtirb/DataBlock.hpp)
- [include/gtirb/ProxyBlock.hpp](include/gtirb/ProxyBlock.hpp)
- [src/ByteInterval.cpp](src/ByteInterval.cpp)
- [src/CodeBlock.cpp](src/CodeBlock.cpp)
- [src/DataBlock.cpp](src/DataBlock.cpp)
- [src/ProxyBlock.cpp](src/ProxyBlock.cpp)
- [src/test/ByteInterval.test.cpp](src/test/ByteInterval.test.cpp)
- [src/test/Section.test.cpp](src/test/Section.test.cpp)

</details>



This document covers GTIRB's ByteInterval system and the block types (CodeBlock, DataBlock, ProxyBlock) that represent different kinds of binary content. ByteIntervals are the core abstraction for contiguous regions of bytes in binary analysis, providing the foundation for address resolution and block organization. For information about the broader data model hierarchy, see [Data Model Hierarchy](#2.1). For control flow graph construction using these blocks, see [Control Flow Graph](#2.4).

## ByteInterval Fundamentals

A `ByteInterval` represents a contiguous region of bytes in a binary with optional address information. It serves as a container for blocks while maintaining their relative ordering and providing efficient address-based queries.

```mermaid
graph TB
    subgraph "ByteInterval Structure"
        BI["ByteInterval<br/>Address: optional<Addr><br/>Size: uint64_t<br/>Bytes: vector<uint8_t>"]
        
        subgraph "Block Storage"
            BlockSet["BlockSet<br/>(multi_index_container)"]
            BlockOffsets["BlockIntMap<br/>(interval_map)"]
            SymExprs["SymbolicExpressionMap"]
        end
        
        subgraph "Contained Blocks"
            CB1["CodeBlock<br/>Offset: 0<br/>Size: 4"]
            CB2["CodeBlock<br/>Offset: 8<br/>Size: 6"]
            DB1["DataBlock<br/>Offset: 16<br/>Size: 8"]
        end
    end
    
    BI --> BlockSet
    BI --> BlockOffsets
    BI --> SymExprs
    BlockSet --> CB1
    BlockSet --> CB2
    BlockSet --> DB1
```

**ByteInterval Address Semantics**

Sources: [include/gtirb/ByteInterval.hpp:111-124]()

The key principle governing ByteInterval organization is relative movement safety:

- **Different ByteIntervals**: Safe to move blocks relative to each other in memory
- **Same ByteInterval**: Unknown safety - blocks maintain fixed relative positions

```mermaid
graph LR
    subgraph "Safe Movement"
        BI1["ByteInterval 1<br/>Block A"]
        BI2["ByteInterval 2<br/>Block B"]
        BI1 -.->|"Safe to reorder"| BI2
    end
    
    subgraph "Fixed Relative Position"
        BI3["ByteInterval 3"]
        BA["Block A<br/>Offset: 0"]
        BB["Block B<br/>Offset: 8"]
        BC["Block C<br/>Offset: 16"]
        BI3 --> BA
        BI3 --> BB
        BI3 --> BC
        BA -->|"Fixed relative<br/>positions"| BB
        BB --> BC
    end
```

Sources: [include/gtirb/ByteInterval.hpp:119-123]()

## Block Types and Hierarchy

GTIRB defines three primary block types with distinct purposes and capabilities:

| Block Type | Parent Container | CFG Participation | Has Address | Purpose |
|------------|-----------------|-------------------|-------------|---------|
| `CodeBlock` | `ByteInterval` | Yes (inherits `CfgNode`) | Yes | Executable instructions |
| `DataBlock` | `ByteInterval` | No | Yes | Data objects |
| `ProxyBlock` | `Module` | Yes (inherits `CfgNode`) | No | CFG placeholders |

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        Node["Node<br/>(base class)"]
        CfgNode["CfgNode<br/>(CFG participant)"]
        
        Node --> CodeBlock["CodeBlock<br/>Size: uint64_t<br/>DecodeMode: enum"]
        Node --> DataBlock["DataBlock<br/>Size: uint64_t"]
        Node --> CfgNode
        CfgNode --> CodeBlock
        CfgNode --> ProxyBlock["ProxyBlock<br/>(no size/address)"]
    end
    
    subgraph "Container Relationships"
        ByteInterval["ByteInterval"] 
        Module["Module"]
        
        ByteInterval -->|"contains"| CodeBlock
        ByteInterval -->|"contains"| DataBlock
        Module -->|"contains"| ProxyBlock
    end
```

Sources: [include/gtirb/CodeBlock.hpp:47](), [include/gtirb/DataBlock.hpp:44](), [include/gtirb/ProxyBlock.hpp:49]()

### CodeBlock Details

`CodeBlock` represents executable code with ISA-specific attributes:

- **Size**: Number of bytes occupied
- **DecodeMode**: ISA variant (e.g., ARM vs Thumb)
- **CFG Integration**: Can be source/target of control flow edges

Sources: [include/gtirb/CodeBlock.hpp:71-85]()

### DataBlock Details  

`DataBlock` represents data objects without execution semantics:

- **Size**: Number of bytes occupied  
- **No DecodeMode**: Data has no execution context
- **No CFG Integration**: Cannot participate in control flow

Sources: [include/gtirb/DataBlock.hpp:74-78]()

### ProxyBlock Details

`ProxyBlock` serves as a CFG placeholder for external or unknown references:

- **No Size/Address**: Represents abstract control flow targets
- **Module Container**: Stored directly in Module, not ByteInterval
- **CFG Integration**: Primary purpose is CFG edge endpoints

Common use cases:
- Calls to external functions
- Indirect jumps with unknown targets
- Inter-module control flow

Sources: [include/gtirb/ProxyBlock.hpp:34-48]()

## Address Resolution Architecture

ByteInterval provides sophisticated address resolution through multiple indexing mechanisms:

```mermaid
graph TB
    subgraph "Address Query Types"
        AtQuery["findBlocksAt<br/>(exact address match)"]
        OnQuery["findBlocksOn<br/>(overlapping address)"]
        OffsetQuery["findBlocksAtOffset<br/>(offset from ByteInterval)"]
        RangeQuery["findBlocksAt(low, high)<br/>(address range)"]
    end
    
    subgraph "Index Structures"
        BlockSet["BlockSet<br/>by_offset index<br/>by_pointer index"]
        BlockIntMap["BlockIntMap<br/>interval_map<offset, blocks>"]
    end
    
    subgraph "Resolution Process"
        AddressIn["Input: Addr"]
        CheckAddress["ByteInterval.Address?"]
        CalcOffset["Offset = Addr - BI.Address"]
        IndexLookup["Query appropriate index"]
        BlocksOut["Output: block_range"]
    end
    
    AddressIn --> CheckAddress
    CheckAddress -->|"has address"| CalcOffset
    CheckAddress -->|"no address"| EmptyResult["Empty Range"]
    CalcOffset --> IndexLookup
    IndexLookup --> BlocksOut
    
    IndexLookup --> BlockSet
    IndexLookup --> BlockIntMap
```

Sources: [include/gtirb/ByteInterval.hpp:441-467](), [include/gtirb/ByteInterval.hpp:224-226]()

### Query Method Categories

**Exact Position Queries** (`findBlocksAt*`):
- Find blocks that start at specific addresses/offsets
- Use `BlockSet` with offset-based ordering
- Return blocks with exact offset matches

**Overlapping Queries** (`findBlocksOn*`):
- Find blocks containing specific addresses/offsets  
- Use `BlockIntMap` interval structure
- Return all blocks whose ranges include the query point

**Address vs Offset Variants**:
- Address methods: Require `ByteInterval::Address` to be set
- Offset methods: Work directly with ByteInterval-relative positions

Sources: [include/gtirb/ByteInterval.hpp:469-581]()

## Internal Data Structures

### Block Storage System

```mermaid
graph TB
    subgraph "Block Multi-Index (BlockSet)"
        ByOffset["by_offset index<br/>ordered_non_unique<br/>BlockOffsetLess comparator"]
        ByPointer["by_pointer index<br/>hashed_unique<br/>Node* key"]
    end
    
    subgraph "Interval Map (BlockIntMap)"
        IntervalTree["boost::icl::interval_map<br/>Key: uint64_t offset<br/>Value: set<Block*>"]
        Intervals["[0,4) -> {BlockA}<br/>[8,14) -> {BlockB}<br/>[16,24) -> {BlockC}"]
    end
    
    subgraph "Block Structure"
        BlockStruct["struct Block<br/>Offset: uint64_t<br/>Node: Node*"]
    end
    
    ByOffset --> BlockStruct
    ByPointer --> BlockStruct
    IntervalTree --> Intervals
```

Sources: [include/gtirb/ByteInterval.hpp:214-226]()

The `BlockSet` uses Boost Multi-Index for dual access patterns:
- **by_offset**: Ordered by offset for range queries and iteration
- **by_pointer**: Hashed by Node* for O(1) block-to-offset lookup

The `BlockIntMap` provides interval-based queries:
- Maps byte ranges to sets of overlapping blocks
- Automatically maintained when blocks are added/resized
- Enables efficient "blocks containing address X" queries

### Observer Pattern Integration

ByteInterval implements observer notifications for block modifications:

```mermaid
graph LR
    subgraph "Block Observers"
        CBObs["CodeBlockObserverImpl"]
        DBObs["DataBlockObserverImpl"]
    end
    
    subgraph "Change Events"
        SizeChange["sizeChange(Block*, oldSize, newSize)"]
        ModeChange["decodeModeChange(CodeBlock*, oldMode, newMode)"]
    end
    
    subgraph "ByteInterval Updates"
        UpdateMap["updateIntervalMap()"]
        UpdateSort["updateBlockSortOrder()"]
    end
    
    CBObs --> SizeChange
    CBObs --> ModeChange
    DBObs --> SizeChange
    
    SizeChange --> UpdateMap
    SizeChange --> UpdateSort
    ModeChange --> UpdateSort
```

Sources: [src/ByteInterval.cpp:29-52](), [src/ByteInterval.cpp:396-448]()

When blocks change size or properties, the ByteInterval:
1. Updates the interval map to reflect new byte ranges
2. Re-sorts blocks in the offset-ordered index
3. Notifies parent containers of the changes

This ensures all indexing structures remain consistent and queries return accurate results.

Sources: [src/ByteInterval.cpp:413-442]()

---

# Page: Control Flow Graph

# Control Flow Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gtirb/CFG.hpp](include/gtirb/CFG.hpp)
- [include/gtirb/CodeBlock.hpp](include/gtirb/CodeBlock.hpp)
- [include/gtirb/DataBlock.hpp](include/gtirb/DataBlock.hpp)
- [include/gtirb/ProxyBlock.hpp](include/gtirb/ProxyBlock.hpp)
- [src/CFG.cpp](src/CFG.cpp)
- [src/CodeBlock.cpp](src/CodeBlock.cpp)
- [src/DataBlock.cpp](src/DataBlock.cpp)
- [src/ProxyBlock.cpp](src/ProxyBlock.cpp)
- [src/test/CFG.test.cpp](src/test/CFG.test.cpp)

</details>



The Control Flow Graph (CFG) system provides interprocedural control flow analysis capabilities for GTIRB. It represents control flow relationships between executable code blocks and external references using a directed graph structure built on Boost.Graph.

For information about the individual block types that can participate in the CFG, see [ByteIntervals and Block Types](#2.3). For details about the data model hierarchy that contains CFGs, see [Data Model Hierarchy](#2.1).

## CFG Architecture and Core Types

The GTIRB CFG is implemented as a Boost.Graph `adjacency_list` that maintains vertices representing code locations and edges representing control flow transfers. The graph supports parallel edges, bidirectional traversal, and preserves vertex identifiers across modifications.

```mermaid
graph TB
    subgraph "CFG Core Types"
        CFG["CFG<br/>(boost::adjacency_list)"]
        CfgBuilder["CfgBuilder<br/>Template Helper"]
        VertexDescriptor["CFG::vertex_descriptor<br/>Boost Graph Vertex ID"]
        EdgeDescriptor["CFG::edge_descriptor<br/>Boost Graph Edge ID"]
    end
    
    subgraph "CFG Nodes (Vertices)"
        CfgNode["CfgNode<br/>Abstract Base Class"]
        CodeBlock["CodeBlock<br/>Executable Code"]
        ProxyBlock["ProxyBlock<br/>External References"]
    end
    
    subgraph "Edge Properties"
        EdgeLabel["EdgeLabel<br/>std::optional<tuple>"]
        ConditionalEdge["ConditionalEdge<br/>OnTrue/OnFalse"]
        DirectEdge["DirectEdge<br/>IsDirect/IsIndirect"]
        EdgeType["EdgeType<br/>Branch/Call/Return/etc"]
    end
    
    CFG --> CfgNode
    CfgNode --> CodeBlock
    CfgNode --> ProxyBlock
    CFG --> EdgeLabel
    EdgeLabel --> ConditionalEdge
    EdgeLabel --> DirectEdge
    EdgeLabel --> EdgeType
    
    CfgBuilder --> CFG
```

**CFG Type Definition and Construction**

The core `CFG` type is defined using a template helper to ensure consistency between the graph configuration and vertex descriptor mapping:

Sources: [include/gtirb/CFG.hpp:82-105]()

```mermaid
graph LR
    subgraph "CFG Template Configuration"
        OutEdgeListS["boost::listS<br/>Allow Parallel Edges"]
        VertexListS["boost::listS<br/>Preserve IDs"]
        DirectedS["boost::bidirectionalS<br/>In/Out Edge Access"]
        VertexBundle["CfgNode*<br/>Vertex Data"]
        EdgeBundle["EdgeLabel<br/>Edge Data"]
        GraphBundle["unordered_map<br/>Node→Descriptor Lookup"]
    end
    
    OutEdgeListS --> CFG
    VertexListS --> CFG
    DirectedS --> CFG
    VertexBundle --> CFG
    EdgeBundle --> CFG
    GraphBundle --> CFG
```

The graph maintains an internal mapping from `CfgNode*` to `vertex_descriptor` to enable efficient node-based operations.

Sources: [include/gtirb/CFG.hpp:95](), [src/CFG.cpp:87-97]()

## CFG Node Types and Hierarchy

CFG vertices represent different types of code locations through a hierarchy of `CfgNode` subclasses. Each node type serves a specific purpose in control flow representation.

```mermaid
graph TB
    subgraph "Node Class Hierarchy"
        Node["Node<br/>UUID-based Base"]
        CfgNode["CfgNode<br/>CFG Vertex Base"]
        CodeBlock["CodeBlock<br/>size: uint64_t<br/>decode_mode: DecodeMode<br/>Parent: ByteInterval*"]
        ProxyBlock["ProxyBlock<br/>Parent: Module*"]
    end
    
    subgraph "Node Capabilities"
        CodeBlockOps["CodeBlock Operations<br/>getAddress()<br/>getOffset()<br/>bytes_begin/end()"]
        ProxyBlockOps["ProxyBlock Operations<br/>getModule()"]
    end
    
    Node --> CfgNode
    CfgNode --> CodeBlock
    CfgNode --> ProxyBlock
    CodeBlock --> CodeBlockOps
    ProxyBlock --> ProxyBlockOps
```

**CodeBlock**: Represents executable instructions with a known size and memory location. Provides byte-level access to instruction data through its parent `ByteInterval`.

**ProxyBlock**: Represents external references, indirect jump targets, or other control flow endpoints that don't correspond to specific instructions in the current module.

Sources: [include/gtirb/CodeBlock.hpp:47-430](), [include/gtirb/ProxyBlock.hpp:49-108]()

## Edge Labels and Control Flow Types

CFG edges can carry optional labels that provide detailed information about the type of control flow transfer. Edge labels are structured as tuples containing three orthogonal properties.

```mermaid
graph TB
    subgraph "EdgeLabel Structure"
        EdgeLabel["EdgeLabel<br/>std::optional<tuple>"]
        Conditional["ConditionalEdge<br/>OnTrue | OnFalse"]
        Direct["DirectEdge<br/>IsDirect | IsIndirect"]
        Type["EdgeType<br/>6 Transfer Types"]
    end
    
    subgraph "EdgeType Values"
        Branch["Branch<br/>Conditional/Unconditional"]
        Call["Call<br/>Function Call"]
        Fallthrough["Fallthrough<br/>Sequential Execution"]
        Return["Return<br/>Function Return"]
        Syscall["Syscall<br/>System Call"]
        Sysret["Sysret<br/>System Return"]
    end
    
    EdgeLabel --> Conditional
    EdgeLabel --> Direct
    EdgeLabel --> Type
    Type --> Branch
    Type --> Call
    Type --> Fallthrough
    Type --> Return
    Type --> Syscall
    Type --> Sysret
```

The edge label system enables precise classification of control flow:

- **ConditionalEdge**: Distinguishes conditional branches that fire on true vs false conditions
- **DirectEdge**: Differentiates direct jumps/calls from indirect transfers
- **EdgeType**: Classifies the semantic purpose of the control flow transfer

Sources: [include/gtirb/CFG.hpp:49-74](), [src/CFG.cpp:23-85]()

## Graph Operations and Vertex Management

The CFG provides a set of operations for constructing and modifying the graph structure. These operations handle the mapping between `CfgNode` objects and Boost.Graph vertex descriptors.

| Operation | Purpose | Return Type |
|-----------|---------|-------------|
| `addVertex(CfgNode*, CFG&)` | Add node to graph | `pair<vertex_descriptor, bool>` |
| `removeVertex(CfgNode*, CFG&)` | Remove node and edges | `bool` |
| `getVertex(CfgNode*, CFG&)` | Find vertex descriptor | `optional<vertex_descriptor>` |
| `addEdge(CfgNode*, CfgNode*, CFG&)` | Create edge | `optional<edge_descriptor>` |
| `removeEdge(CfgNode*, CfgNode*, CFG&)` | Remove all edges | `bool` |
| `removeEdge(CfgNode*, CfgNode*, EdgeLabel, CFG&)` | Remove labeled edges | `bool` |

**Vertex Operations**

Adding vertices is idempotent - adding the same `CfgNode*` multiple times returns the existing vertex descriptor without modification.

```mermaid
graph LR
    subgraph "addVertex Process"
        CheckExists["Check IdTable<br/>for existing node"]
        CreateVertex["boost::add_vertex()"]
        UpdateMappings["Update CfgNode* → vertex_descriptor<br/>Update vertex → CfgNode*"]
    end
    
    CheckExists -->|"Not found"| CreateVertex
    CreateVertex --> UpdateMappings
    CheckExists -->|"Found"| Return["Return existing<br/>descriptor, false"]
    UpdateMappings --> Success["Return new<br/>descriptor, true"]
```

**Edge Operations**

Edge creation requires both endpoints to exist in the graph. The system supports parallel edges and provides specialized removal operations for labeled edges.

Sources: [include/gtirb/CFG.hpp:201-274](), [src/CFG.cpp:87-170]()

## Iteration and Graph Traversal

The CFG provides multiple iterator types for different traversal patterns. Each iterator type offers both const and non-const variants.

```mermaid
graph TB
    subgraph "Iterator Types"
        cfg_iterator["cfg_iterator<br/>All CFG Nodes"]
        block_iterator["block_iterator<br/>CodeBlocks Only"]
        predecessors["cfg_predecessors_range<br/>Incoming Edges"]
        successors["cfg_successors_range<br/>Outgoing Edges"]
    end
    
    subgraph "Iterator Implementation"
        cfg_node_iter_base["cfg_node_iter_base<br/>Base Iterator"]
        transform_iterator["boost::transform_iterator<br/>Type Filtering"]
        filter_iterator["boost::filter_iterator<br/>Null Filtering"]
    end
    
    subgraph "Range Functions"
        nodes["nodes(CFG&)<br/>All Vertices"]
        blocks["blocks(CFG&)<br/>CodeBlocks Only"]
        cfgPredecessors["cfgPredecessors(CFG&, CfgNode*)"]
        cfgSuccessors["cfgSuccessors(CFG&, CfgNode*)"]
    end
    
    cfg_iterator --> cfg_node_iter_base
    block_iterator --> transform_iterator
    block_iterator --> filter_iterator
    predecessors --> cfgPredecessors
    successors --> cfgSuccessors
    
    nodes --> cfg_iterator
    blocks --> block_iterator
```

**Node Traversal**

The `nodes()` function returns all vertices in the CFG, while `blocks()` filters to only `CodeBlock` instances, excluding `ProxyBlock` objects.

**Edge Traversal**

Predecessor and successor iteration returns pairs of `(CfgNode*, EdgeLabel)`, enabling access to both the connected node and the edge properties.

```cpp
// Example traversal pattern from test code
for (auto [PredNode, EdgeLabel] : gtirb::cfgPredecessors(G, N)) {
    // Process predecessor and edge label
}
```

Sources: [include/gtirb/CFG.hpp:107-463](), [src/CFG.cpp:172-197](), [src/test/CFG.test.cpp:233-308]()

## Serialization and Protocol Buffers

The CFG supports serialization through Protocol Buffers, enabling cross-language data exchange and persistent storage.

```mermaid
graph LR
    subgraph "Serialization Process"
        CFGObject["CFG Object"]
        toProtobuf["toProtobuf()<br/>Vertices → UUID<br/>Edges → Source/Target UUID<br/>Labels → proto::EdgeLabel"]
        ProtobufMessage["proto::CFG Message"]
    end
    
    subgraph "Deserialization Process"
        ProtobufMessage2["proto::CFG Message"]
        fromProtobuf["fromProtobuf()<br/>UUID → Node Lookup<br/>dyn_cast<CfgNode><br/>Validate Node Types"]
        CFGObject2["CFG Object"]
    end
    
    CFGObject --> toProtobuf
    toProtobuf --> ProtobufMessage
    ProtobufMessage2 --> fromProtobuf
    fromProtobuf --> CFGObject2
```

**Security Considerations**

The deserialization process uses `dyn_cast_or_null<CfgNode>()` instead of `cast<>()` to safely handle potentially malicious input data, since UUIDs in protobuf messages could reference nodes of incorrect types.

**Test Interface**

The system provides `cfgSave()` and `cfgLoad()` functions specifically for testing purposes, allowing direct serialization of CFG objects independent of the full IR serialization system.

Sources: [src/CFG.cpp:199-278](), [src/test/CFG.test.cpp:483-550]()

---

# Page: Symbolic Expressions

# Symbolic Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gtirb/IR.hpp](include/gtirb/IR.hpp)
- [include/gtirb/Module.hpp](include/gtirb/Module.hpp)
- [include/gtirb/Section.hpp](include/gtirb/Section.hpp)
- [include/gtirb/Symbol.hpp](include/gtirb/Symbol.hpp)
- [include/gtirb/SymbolicExpression.hpp](include/gtirb/SymbolicExpression.hpp)
- [proto/ByteInterval.proto](proto/ByteInterval.proto)
- [proto/CodeBlock.proto](proto/CodeBlock.proto)
- [proto/DataBlock.proto](proto/DataBlock.proto)
- [proto/SymbolicExpression.proto](proto/SymbolicExpression.proto)
- [src/IR.cpp](src/IR.cpp)
- [src/Module.cpp](src/Module.cpp)
- [src/Section.cpp](src/Section.cpp)
- [src/Symbol.cpp](src/Symbol.cpp)
- [src/SymbolicExpression.cpp](src/SymbolicExpression.cpp)
- [src/test/IR.test.cpp](src/test/IR.test.cpp)
- [src/test/Module.test.cpp](src/test/Module.test.cpp)
- [src/test/Symbol.test.cpp](src/test/Symbol.test.cpp)
- [src/test/SymbolicExpression.test.cpp](src/test/SymbolicExpression.test.cpp)

</details>



This document covers the symbolic expression system in GTIRB, which provides a mechanism for representing relocations and complex address calculations that reference symbols. Symbolic expressions encode operations like "symbol + offset" or "(symbol1 - symbol2) / scale" that require resolution during linking or loading.

For information about the symbols that symbolic expressions reference, see [Symbol System](#2.6). For details about where symbolic expressions are stored in the data model, see [ByteIntervals and Block Types](#2.3).

## Core Types and Structure

The symbolic expression system is built around a variant type that can represent different kinds of symbolic operations:

```mermaid
classDiagram
    class SymbolicExpression {
        <<variant>>
        +SymAddrConst
        +SymAddrAddr
    }
    
    class SymAddrConst {
        +int64_t Offset
        +Symbol* Sym
        +SymAttributeSet Attributes
    }
    
    class SymAddrAddr {
        +int64_t Scale
        +int64_t Offset  
        +Symbol* Sym1
        +Symbol* Sym2
        +SymAttributeSet Attributes
    }
    
    class SymAttributeSet {
        <<set>>
        +SymAttribute elements
    }
    
    class SymAttribute {
        <<enum>>
        GOT
        PLT
        PCREL
        GOTOFF
        TLS
        ...
    }
    
    SymbolicExpression --> SymAddrConst
    SymbolicExpression --> SymAddrAddr
    SymAddrConst --> Symbol
    SymAddrAddr --> Symbol
    SymAddrConst --> SymAttributeSet
    SymAddrAddr --> SymAttributeSet
    SymAttributeSet --> SymAttribute
```

Sources: [include/gtirb/SymbolicExpression.hpp:129-165]()

### SymAddrConst

The `SymAddrConst` type represents symbolic expressions of the form "Symbol + Offset". This is the most common type of symbolic expression, used for simple symbolic references with a constant displacement.

### SymAddrAddr  

The `SymAddrAddr` type represents more complex expressions of the form "(Sym1 - Sym2) / Scale + Offset". This supports operations like computing the difference between two symbols, which is commonly used for position-independent code and relative addressing.

### Symbolic Attributes

The `SymAttribute` enum provides architecture-specific relocation labels that modify how symbolic expressions should be resolved. These include common ELF relocations like `GOT`, `PLT`, and `PCREL`, as well as architecture-specific attributes for ARM, MIPS, x86, and PowerPC.

Sources: [include/gtirb/SymbolicExpression.hpp:40-125](), [proto/SymbolicExpression.proto:40-115]()

## Integration with GTIRB Data Model

Symbolic expressions are stored within `ByteInterval` objects and can be associated with specific byte offsets. This allows them to represent relocations or symbolic references at precise locations within the binary data.

```mermaid
graph TB
    IR["IR"]
    Module["Module"]
    Section["Section"] 
    ByteInterval["ByteInterval"]
    SymExpMap["symbolic_expressions<br/>map<uint64_t, SymbolicExpression>"]
    SymAddrConst["SymAddrConst"]
    SymAddrAddr["SymAddrAddr"]
    Symbol1["Symbol*"]
    Symbol2["Symbol*"]
    
    IR --> Module
    Module --> Section
    Section --> ByteInterval
    ByteInterval --> SymExpMap
    SymExpMap --> SymAddrConst
    SymExpMap --> SymAddrAddr
    SymAddrConst --> Symbol1
    SymAddrAddr --> Symbol1
    SymAddrAddr --> Symbol2
    
    SymExpMap -.->|"offset -> expression"| SymAddrConst
    SymExpMap -.->|"offset -> expression"| SymAddrAddr
```

Sources: [include/gtirb/Module.hpp:26](), [proto/ByteInterval.proto:34]()

## Storage and Access Patterns

Symbolic expressions are stored as a map within `ByteInterval` objects, where the key is the byte offset and the value is the `SymbolicExpression`. The `Module` class provides iteration over all symbolic expressions across all its byte intervals.

The symbolic expression system supports both mutable and const access patterns through iterator ranges:

```mermaid
graph LR
    Module["Module"] 
    SymExpIter["symbolic_expression_iterator"]
    SymExpRange["symbolic_expression_range"]
    SymExpElement["SymbolicExpressionElement<br/>{offset, SymbolicExpression&}"]
    
    Module --> SymExpIter
    Module --> SymExpRange
    SymExpIter --> SymExpElement
    SymExpRange --> SymExpElement
```

Sources: [include/gtirb/Module.hpp:1028-1056](), [src/test/Module.test.cpp:97-101]()

## Serialization Architecture

The symbolic expression serialization system uses Protocol Buffers with a visitor pattern to handle the variant types:

```mermaid
graph TD
    SymbolicExpression["SymbolicExpression"]
    ProtoSymExp["proto::SymbolicExpression"]
    SymbolicVisitor["SymbolicVisitor"]
    ProtoAddrConst["proto::SymAddrConst"]
    ProtoAddrAddr["proto::SymAddrAddr"]
    SymAttributeProto["proto::SymAttribute[]"]
    
    SymbolicExpression -->|"toProtobuf()"| SymbolicVisitor
    SymbolicVisitor --> ProtoSymExp
    ProtoSymExp --> ProtoAddrConst
    ProtoSymExp --> ProtoAddrAddr  
    ProtoSymExp --> SymAttributeProto
    
    ProtoSymExp -->|"fromProtobuf()"| SymbolicExpression
```

The `SymbolicVisitor` class handles serialization by visiting each variant type and populating the appropriate protobuf message fields. Symbol references are serialized as UUIDs that must be resolved during deserialization.

Sources: [src/SymbolicExpression.cpp:40-74](), [proto/SymbolicExpression.proto:117-125]()

## Symbol Resolution and Error Handling

During deserialization, symbolic expressions must resolve symbol UUIDs back to `Symbol` objects. The system includes validation to ensure referenced symbols exist:

- `SymAddrConst` expressions require that `Sym` is not null after resolution
- `SymAddrAddr` expressions require that both `Sym1` and `Sym2` are not null after resolution  
- Failed symbol resolution causes deserialization to return false

This validation ensures the integrity of symbolic references throughout the IR.

Sources: [src/SymbolicExpression.cpp:83-102](), [src/Module.cpp:167-176]()

## Usage in Binary Analysis

Symbolic expressions serve several key purposes in binary analysis and transformation:

1. **Relocation Representation**: Encode relocations that need to be resolved by the linker
2. **Position-Independent Code**: Support relative addressing through symbol differences
3. **Architecture Abstraction**: Provide a unified representation for different relocation types across architectures
4. **Transformation Preservation**: Maintain symbolic relationships during binary rewriting

The attribute system allows preservation of architecture-specific relocation semantics while providing a common interface for analysis tools.

Sources: [include/gtirb/SymbolicExpression.hpp:36-39](), [src/test/SymbolicExpression.test.cpp:65-99]()

---

# Page: AuxData System

# AuxData System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AuxData.md](AuxData.md)
- [CHANGELOG.md](CHANGELOG.md)
- [doc/cpp/Doxyfile.in](doc/cpp/Doxyfile.in)
- [include/gtirb/Allocator.hpp](include/gtirb/Allocator.hpp)
- [include/gtirb/AuxData.hpp](include/gtirb/AuxData.hpp)
- [include/gtirb/AuxDataSchema.hpp](include/gtirb/AuxDataSchema.hpp)
- [include/gtirb/Casting.hpp](include/gtirb/Casting.hpp)
- [include/gtirb/Context.hpp](include/gtirb/Context.hpp)
- [java/com/grammatech/gtirb/AuxDataSchemas.java](java/com/grammatech/gtirb/AuxDataSchemas.java)
- [java/com/grammatech/gtirb/auxdatacodec/ListCodec.java](java/com/grammatech/gtirb/auxdatacodec/ListCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/MapCodec.java](java/com/grammatech/gtirb/auxdatacodec/MapCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/SetCodec.java](java/com/grammatech/gtirb/auxdatacodec/SetCodec.java)
- [src/AuxData.cpp](src/AuxData.cpp)
- [src/Context.cpp](src/Context.cpp)
- [src/Serialization.cpp](src/Serialization.cpp)
- [src/Serialization.hpp](src/Serialization.hpp)
- [src/test/Allocator.test.cpp](src/test/Allocator.test.cpp)
- [src/test/AuxData.test.cpp](src/test/AuxData.test.cpp)
- [version.txt](version.txt)

</details>



The AuxData System provides an extensible mechanism for storing auxiliary metadata on GTIRB IR and Module objects in a portable, type-safe manner that supports cross-language serialization. This system enables clients to attach custom data while maintaining compatibility across different GTIRB language APIs and serialization boundaries.

For information about the core GTIRB data model hierarchy, see [Data Model Hierarchy](#2.1). For details on serialization mechanisms beyond AuxData, see [Serialization and Data Exchange](#5).

## Core Architecture

The AuxData system is built around a base `AuxData` class with a templated implementation `AuxDataImpl<Schema>` that provides type safety through compile-time schema definitions. The system uses a trait-based serialization mechanism to convert arbitrary C++ types to portable byte representations.

```mermaid
graph TB
    subgraph "AuxData Class Hierarchy"
        AuxData["AuxData<br/>Base Class"]
        AuxDataImpl["AuxDataImpl&lt;Schema&gt;<br/>Template Implementation"]
        SerializedForm["SerializedForm<br/>Raw Bytes + Type Name"]
    end
    
    subgraph "Schema System"
        Schema["Schema Struct<br/>Name + Type Definition"]
        FunctionBlocks["FunctionBlocks<br/>functionBlocks"]
        Alignment["Alignment<br/>alignment"] 
        Comments["Comments<br/>comments"]
    end
    
    subgraph "Serialization Traits"
        AuxDataTraits["auxdata_traits&lt;T&gt;<br/>Serialization Functions"]
        ToByteRange["ToByteRange<br/>Byte Writer"]
        FromByteRange["FromByteRange<br/>Byte Reader"]
    end
    
    AuxData --> AuxDataImpl
    AuxDataImpl --> SerializedForm
    AuxDataImpl --> Schema
    Schema --> FunctionBlocks
    Schema --> Alignment  
    Schema --> Comments
    AuxDataImpl --> AuxDataTraits
    AuxDataTraits --> ToByteRange
    AuxDataTraits --> FromByteRange
```

**AuxData Core Architecture**

The `AuxData` base class provides a polymorphic interface for storing serialized data, while `AuxDataImpl<Schema>` provides the typed implementation that enforces schema compliance at compile time.

Sources: [include/gtirb/AuxData.hpp:613-696](), [include/gtirb/AuxData.hpp:698-767]()

## Schema Definition System

Schemas define both the name and C++ type for AuxData tables, ensuring consistent serialization and enabling cross-language compatibility. Each schema is a struct containing a static `Name` constant and a `Type` typedef.

```mermaid
graph LR
    subgraph "Schema Definition Pattern"
        SchemaStruct["struct MySchema {<br/>static constexpr char* Name<br/>typedef SomeType Type<br/>}"]
        
        Example1["struct FunctionBlocks {<br/>Name = 'functionBlocks'<br/>Type = map&lt;UUID, set&lt;UUID&gt;&gt;<br/>}"]
        
        Example2["struct Alignment {<br/>Name = 'alignment'<br/>Type = map&lt;UUID, uint64_t&gt;<br/>}"]
    end
    
    subgraph "Usage"
        Registration["AuxDataContainer::<br/>registerAuxDataType&lt;Schema&gt;()"]
        Storage["module.addAuxData&lt;Schema&gt;(data)"]
        Retrieval["module.getAuxData&lt;Schema&gt;()"]
    end
    
    SchemaStruct --> Example1
    SchemaStruct --> Example2
    Example1 --> Registration
    Example2 --> Registration
    Registration --> Storage
    Registration --> Retrieval
```

**Schema Definition and Usage Pattern**

The schema system provides compile-time type checking while enabling runtime polymorphism through the base `AuxData` interface. Schemas must be registered before use to enable proper deserialization.

Sources: [include/gtirb/AuxDataSchema.hpp:35-117](), [AuxData.md:21-84]()

## Serialization Trait System

The serialization system uses `auxdata_traits` specializations to define how different types are converted to and from byte sequences. The system supports primitives, containers, tuples, variants, and user-defined types.

```mermaid
graph TB
    subgraph "Supported Type Categories"
        Primitives["Primitives<br/>int*, uint*, bool, float, double"]
        Containers["Containers<br/>vector, list, deque, map, set"]
        Tuples["Tuples<br/>std::tuple, std::pair"]
        Variants["Variants<br/>std::variant&lt;Args...&gt;"]
        GTIRB["GTIRB Types<br/>Addr, UUID, Offset"]
    end
    
    subgraph "Trait Specializations"
        DefaultSer["default_serialization&lt;T&gt;<br/>Direct byte copy"]
        ContainerTraits["Container traits<br/>is_sequence, is_mapping, is_set"]
        TupleTraits["tuple_traits&lt;T&gt;<br/>Element-wise serialization"]
        VariantTraits["variant traits<br/>Index + value serialization"]
    end
    
    subgraph "Byte Conversion"
        ToBytes["toBytes(object, ToByteRange)"]
        FromBytes["fromBytes(object, FromByteRange)"] 
        TypeName["type_name() -> string"]
    end
    
    Primitives --> DefaultSer
    Containers --> ContainerTraits
    Tuples --> TupleTraits
    Variants --> VariantTraits
    
    DefaultSer --> ToBytes
    ContainerTraits --> ToBytes
    TupleTraits --> ToBytes
    VariantTraits --> ToBytes
    
    ToBytes --> FromBytes
    FromBytes --> TypeName
```

**AuxData Serialization Trait System**

The trait system provides extensibility while maintaining type safety. Each supported type has corresponding `toBytes`, `fromBytes`, and `type_name` functions that handle portable serialization.

Sources: [include/gtirb/AuxData.hpp:205-610](), [include/gtirb/AuxData.hpp:244-290]()

## Cross-Language Implementation

The AuxData system is implemented across all GTIRB language APIs with consistent serialization using Protocol Buffers. Each language provides native container support while maintaining compatibility.

```mermaid
graph TB
    subgraph "C++ Implementation"  
        CppAuxData["AuxData/AuxDataImpl"]
        CppTraits["auxdata_traits&lt;T&gt;"]
        CppSchemas["gtirb::schema namespace"]
    end
    
    subgraph "Java Implementation"
        JavaAuxData["AuxDataSchema&lt;T&gt;"]
        JavaCodecs["Codec&lt;T&gt; interfaces"]
        JavaSchemas["AuxDataSchemas class"]
    end
    
    subgraph "Serialization Layer"
        ProtobufMsg["proto::AuxData<br/>{type_name, data}"]
        ByteArray["Raw byte array<br/>Little-endian format"]
        TypeString["Portable type string<br/>e.g., 'mapping&lt;UUID,sequence&lt;UUID&gt;&gt;'"]
    end
    
    subgraph "Common Schemas"
        Sanctioned["Sanctioned Schemas<br/>functionBlocks, alignment, etc."]
        Provisional["Provisional Schemas<br/>profile, encodings, etc."]
    end
    
    CppAuxData --> ProtobufMsg
    JavaAuxData --> ProtobufMsg
    ProtobufMsg --> ByteArray
    ProtobufMsg --> TypeString
    
    CppSchemas --> Sanctioned
    JavaSchemas --> Sanctioned
    Sanctioned --> Provisional
```

**Cross-Language AuxData Architecture**

All language implementations serialize to the same Protocol Buffers format, enabling data exchange between different GTIRB APIs while maintaining type information through portable type strings.

Sources: [java/com/grammatech/gtirb/AuxDataSchemas.java:28-160](), [include/gtirb/AuxData.hpp:649-673](), [src/AuxData.cpp:19-33]()

## Standard Schema Categories

GTIRB defines two categories of standard schemas: sanctioned schemas recommended for production use, and provisional schemas under consideration for sanctioned status.

| Category | Examples | Purpose |
|----------|----------|---------|
| **Sanctioned** | `functionBlocks`, `alignment`, `comments`, `elfDynamicInit` | Stable schemas for interoperability |
| **Provisional** | `profile`, `encodings`, `binaryType`, `libraries` | Experimental schemas under evaluation |

### Key Sanctioned Schemas

```mermaid
graph LR
    subgraph "Function Analysis"
        FunctionBlocks["functionBlocks<br/>map&lt;UUID, set&lt;UUID&gt;&gt;<br/>Function → CodeBlocks"]
        FunctionEntries["functionEntries<br/>map&lt;UUID, set&lt;UUID&gt;&gt;<br/>Function → Entry Points"]  
        FunctionNames["functionNames<br/>map&lt;UUID, UUID&gt;<br/>Function → Symbol"]
    end
    
    subgraph "Binary Properties"
        Alignment["alignment<br/>map&lt;UUID, uint64_t&gt;<br/>Object → Alignment Requirement"]
        Types["types<br/>map&lt;UUID, string&gt;<br/>DataBlock → C++ Type"]
        Comments["comments<br/>map&lt;Offset, string&gt;<br/>Location → Comment"]
    end
    
    subgraph "ELF-Specific"
        ElfDynamicInit["elfDynamicInit<br/>UUID<br/>DT_INIT CodeBlock"]
        ElfStackExec["elfStackExec<br/>bool<br/>Stack executable flag"]
        ElfSoname["elfSoname<br/>string<br/>DT_SONAME value"]
    end
```

**Standard AuxData Schema Categories**

These schemas provide standardized ways to store common binary analysis information, ensuring tools can exchange data reliably across different implementations.

Sources: [AuxData.md:88-252](), [include/gtirb/AuxDataSchema.hpp:35-117](), [java/com/grammatech/gtirb/AuxDataSchemas.java:35-143]()

---

# Page: Language APIs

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

# Page: C++ API

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cpp/Doxyfile.in](doc/cpp/Doxyfile.in)
- [include/gtirb/Allocator.hpp](include/gtirb/Allocator.hpp)
- [include/gtirb/AuxData.hpp](include/gtirb/AuxData.hpp)
- [include/gtirb/Casting.hpp](include/gtirb/Casting.hpp)
- [include/gtirb/Context.hpp](include/gtirb/Context.hpp)
- [include/gtirb/IR.hpp](include/gtirb/IR.hpp)
- [include/gtirb/Module.hpp](include/gtirb/Module.hpp)
- [include/gtirb/Section.hpp](include/gtirb/Section.hpp)
- [include/gtirb/Symbol.hpp](include/gtirb/Symbol.hpp)
- [src/AuxData.cpp](src/AuxData.cpp)
- [src/Context.cpp](src/Context.cpp)
- [src/IR.cpp](src/IR.cpp)
- [src/Module.cpp](src/Module.cpp)
- [src/Section.cpp](src/Section.cpp)
- [src/Serialization.cpp](src/Serialization.cpp)
- [src/Serialization.hpp](src/Serialization.hpp)
- [src/Symbol.cpp](src/Symbol.cpp)
- [src/test/Allocator.test.cpp](src/test/Allocator.test.cpp)
- [src/test/AuxData.test.cpp](src/test/AuxData.test.cpp)
- [src/test/IR.test.cpp](src/test/IR.test.cpp)
- [src/test/Module.test.cpp](src/test/Module.test.cpp)
- [src/test/Symbol.test.cpp](src/test/Symbol.test.cpp)

</details>



The C++ API provides the primary interface for working with GTIRB data structures in C++. This document covers the core classes, header organization, memory management patterns, and C++-specific features like type casting and iterators. For information about serialization mechanisms, see [Serialization and Data Exchange](#5). For details about the underlying data model concepts, see [Core Architecture](#2).

## Header Organization

The C++ API headers are organized in `include/gtirb/` with a clear separation between core data model classes and utility components:

```mermaid
graph TB
    subgraph "Core Data Model Headers"
        IR["IR.hpp<br/>Top-level container"]
        Module["Module.hpp<br/>Binary representation"]
        Section["Section.hpp<br/>Named memory regions"]
        Symbol["Symbol.hpp<br/>Named references"]
    end
    
    subgraph "Memory Management"
        Context["Context.hpp<br/>Object lifecycle"]
        Allocator["Allocator.hpp<br/>Specialized allocators"]
    end
    
    subgraph "Type System"
        Node["Node.hpp<br/>Base class"]
        Casting["Casting.hpp<br/>Type operations"]
    end
    
    subgraph "Extensibility"
        AuxData["AuxData.hpp<br/>Auxiliary data"]
        Observer["Observer.hpp<br/>Change notifications"]
    end
    
    IR --> Module
    Module --> Section
    Module --> Symbol
    Node --> IR
    Node --> Module
    Context --> Node
```

**Basic Usage Pattern**:
```cpp
#include <gtirb/Context.hpp>
#include <gtirb/IR.hpp>
#include <gtirb/Module.hpp>

gtirb::Context Ctx;
auto* IR = gtirb::IR::Create(Ctx);
auto* Module = IR->addModule(Ctx, "example");
```

Sources: [include/gtirb/IR.hpp:15-16](), [include/gtirb/Module.hpp:15-16](), [include/gtirb/Context.hpp:15-16]()

## Context-Based Memory Management

The `Context` class manages object lifetimes and provides thread-safe memory allocation through specialized bump pointer allocators:

```mermaid
graph TB
    Context["Context"]
    NodeAlloc["NodeAllocator<br/>SpecificBumpPtrAllocator"]
    CodeBlockAlloc["CodeBlockAllocator"]
    DataBlockAlloc["DataBlockAllocator"]
    UUIDMap["UuidMap<br/>std::map&lt;UUID, Node*&gt;"]
    
    Context --> NodeAlloc
    Context --> CodeBlockAlloc  
    Context --> DataBlockAlloc
    Context --> UUIDMap
    
    subgraph "Node Creation"
        CreateIR["IR::Create(Context&)"]
        CreateModule["Module::Create(Context&, name)"]
        CreateSection["Section::Create(Context&, name)"]
    end
    
    Context --> CreateIR
    Context --> CreateModule
    Context --> CreateSection
```

**Memory Management Pattern**:
- All GTIRB objects must be created through factory methods that take a `Context&`
- The `Context` owns all allocated memory and releases it on destruction
- Objects are registered in `UuidMap` for cross-references and serialization
- Thread safety requires external synchronization of `Context` access

Sources: [include/gtirb/Context.hpp:50-67](), [src/Context.cpp:36-43]()

## Core Class Hierarchy

The C++ API implements a Node-based hierarchy with factory creation patterns:

```mermaid
graph TB
    Node["Node<br/>Base class with UUID"]
    AuxDataContainer["AuxDataContainer<br/>Extensible metadata"]
    
    IR["IR<br/>Create(Context&)"]
    Module["Module<br/>Create(Context&, name)"]
    Section["Section<br/>Create(Context&, name)"]
    ByteInterval["ByteInterval"]
    Symbol["Symbol<br/>Create(Context&, ...)"]
    
    CfgNode["CfgNode<br/>Control flow participant"]
    CodeBlock["CodeBlock"]
    DataBlock["DataBlock"]
    ProxyBlock["ProxyBlock"]
    
    Node --> AuxDataContainer
    AuxDataContainer --> IR
    AuxDataContainer --> Module
    Node --> Section
    Node --> ByteInterval
    Node --> Symbol
    Node --> CfgNode
    CfgNode --> CodeBlock
    CfgNode --> DataBlock
    CfgNode --> ProxyBlock
```

**Key Characteristics**:
- No public constructors - use static `Create()` methods
- No copy/move constructors for main classes
- UUID-based identity managed by `Context`
- Parent-child relationships maintained automatically

Sources: [include/gtirb/IR.hpp:76-103](), [include/gtirb/Module.hpp:107-177](), [include/gtirb/Node.hpp]()

## Type System and Casting

The C++ API provides LLVM-style casting operations without RTTI overhead:

```mermaid
graph LR
    Node["Node*"]
    
    subgraph "Casting Operations"
        isa["isa&lt;T&gt;(node)<br/>Type checking"]
        cast["cast&lt;T&gt;(node)<br/>Asserts valid cast"]
        dyn_cast["dyn_cast&lt;T&gt;(node)<br/>Returns nullptr on failure"]
        cast_or_null["cast_or_null&lt;T&gt;(node)<br/>Handles null input"]
    end
    
    Node --> isa
    Node --> cast
    Node --> dyn_cast
    Node --> cast_or_null
    
    subgraph "Type Hierarchy"
        CfgNodeCast["CfgNode*"]
        CodeBlockCast["CodeBlock*"]
        DataBlockCast["DataBlock*"]
        ProxyBlockCast["ProxyBlock*"]
    end
    
    cast --> CfgNodeCast
    dyn_cast --> CodeBlockCast
    cast_or_null --> DataBlockCast
    isa --> ProxyBlockCast
```

**Usage Pattern**:
```cpp
// Type checking
if (gtirb::isa<gtirb::CodeBlock>(node)) { ... }

// Safe casting with null check
if (auto* CB = gtirb::dyn_cast_or_null<gtirb::CodeBlock>(node)) {
    // Use CB...
}

// Assert-based casting (use when type is guaranteed)
auto* Module = gtirb::cast<gtirb::Module>(node);
```

Sources: [include/gtirb/Casting.hpp:52-73](), [include/gtirb/Casting.hpp:76-120]()

## Iterator Patterns and Ranges

The C++ API uses Boost.Iterator extensively to provide efficient range-based iteration:

```mermaid
graph TB
    subgraph "Module Iterators"
        ModuleSections["sections()<br/>boost::iterator_range"]
        ModuleSymbols["symbols()<br/>Multiple orderings"]
        ModuleCodeBlocks["code_blocks()<br/>Address-ordered"]
    end
    
    subgraph "Iterator Types"
        IndirectIter["boost::indirect_iterator<br/>Dereferences automatically"]
        TransformIter["boost::transform_iterator<br/>Applies function"]
        MergeSortedIter["MergeSortedIterator<br/>Merges multiple ranges"]
    end
    
    subgraph "Ordering Strategies"
        ByAddress["by_address<br/>boost::multi_index tag"]
        ByName["by_name<br/>boost::multi_index tag"]
        ByPointer["by_pointer<br/>boost::multi_index tag"]
    end
    
    ModuleSections --> IndirectIter
    ModuleSymbols --> ByAddress
    ModuleSymbols --> ByName
    ModuleCodeBlocks --> MergeSortedIter
    
    IndirectIter --> TransformIter
    ByAddress --> ByPointer
```

**Multi-Index Pattern**:
The API uses `boost::multi_index_container` to provide multiple simultaneous orderings:

```cpp
// Symbol iteration by different orderings
module->symbols_by_name()    // Alphabetical by name
module->symbols_by_addr()    // By memory address
module->symbols()            // Arbitrary order (fastest)

// Range-based searching
auto range = module->findSymbols("function_name");
for (auto& symbol : range) { ... }
```

Sources: [include/gtirb/Module.hpp:364-406](), [include/gtirb/Module.hpp:124-156]()

## Observer Pattern Implementation

The C++ API implements a comprehensive observer system for tracking changes:

```mermaid
graph TB
    subgraph "Observer Hierarchy"
        ModuleObserver["ModuleObserver<br/>Module changes"]
        SectionObserver["SectionObserver<br/>Section changes"]
        SymbolObserver["SymbolObserver<br/>Symbol changes"]
        ByteIntervalObserver["ByteIntervalObserver<br/>ByteInterval changes"]
    end
    
    subgraph "Observer Methods"
        AddBlocks["addCodeBlocks()<br/>addDataBlocks()"]
        RemoveBlocks["removeCodeBlocks()<br/>removeDataBlocks()"]
        NameChange["nameChange()"]
        ExtentChange["changeExtent()"]
    end
    
    subgraph "Change Status"
        Accepted["ChangeStatus::Accepted"]
        NoChange["ChangeStatus::NoChange"] 
        Rejected["ChangeStatus::Rejected"]
    end
    
    ModuleObserver --> AddBlocks
    SectionObserver --> RemoveBlocks
    SymbolObserver --> NameChange
    ByteIntervalObserver --> ExtentChange
    
    AddBlocks --> Accepted
    RemoveBlocks --> NoChange
    NameChange --> Rejected
```

**Observer Registration Pattern**:
- Observers are automatically registered during parent-child relationships
- All observer methods return `ChangeStatus` to allow rejection
- The IR maintains CFG consistency through module observers

Sources: [include/gtirb/Observer.hpp](), [src/Module.cpp:26-56](), [src/IR.cpp:34-108]()

## AuxData System Integration

The C++ API provides type-safe auxiliary data storage with schema validation:

```mermaid
graph TB
    subgraph "AuxData Components"
        AuxDataContainer["AuxDataContainer<br/>Base class"]
        AuxDataTraits["auxdata_traits&lt;T&gt;<br/>Serialization"]
        SchemaRegistration["registerAuxDataType&lt;Schema&gt;()"]
    end
    
    subgraph "Supported Types"
        Integral["Integral types<br/>int32_t, uint64_t"]
        Containers["Containers<br/>vector, map, set"]
        GTIRBTypes["GTIRB types<br/>Addr, UUID, Offset"]
        Tuples["std::tuple, std::pair"]
    end
    
    subgraph "Usage Pattern"
        AddAux["addAuxData&lt;Schema&gt;(data)"]
        GetAux["getAuxData&lt;Schema&gt;()"]
        RemoveAux["removeAuxData&lt;Schema&gt;()"]
    end
    
    AuxDataContainer --> AddAux
    AuxDataTraits --> Integral
    SchemaRegistration --> Containers
    
    AddAux --> GetAux
    GetAux --> RemoveAux
```

**Schema Definition Pattern**:
```cpp
// Define schema in gtirb::schema namespace
namespace gtirb::schema {
struct FunctionBounds {
    static constexpr const char* Name = "functionBounds";
    typedef std::map<UUID, std::tuple<Addr, Addr>> Type;
};
}

// Register and use
AuxDataContainer::registerAuxDataType<gtirb::schema::FunctionBounds>();
module->addAuxData<gtirb::schema::FunctionBounds>(boundaryData);
```

Sources: [include/gtirb/AuxData.hpp:206-233](), [src/test/Module.test.cpp:57-61](), [include/gtirb/AuxDataContainer.hpp]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/gtirb/auxdata.py](python/gtirb/auxdata.py)
- [python/gtirb/block.py](python/gtirb/block.py)
- [python/gtirb/byteinterval.py](python/gtirb/byteinterval.py)
- [python/gtirb/ir.py](python/gtirb/ir.py)
- [python/gtirb/module.py](python/gtirb/module.py)
- [python/gtirb/node.py](python/gtirb/node.py)
- [python/gtirb/offset.py](python/gtirb/offset.py)
- [python/gtirb/section.py](python/gtirb/section.py)
- [python/gtirb/serialization.py](python/gtirb/serialization.py)
- [python/gtirb/symbol.py](python/gtirb/symbol.py)
- [python/gtirb/symbolicexpression.py](python/gtirb/symbolicexpression.py)
- [python/gtirb/util.py](python/gtirb/util.py)
- [python/tests/test_node_from_uuid.py](python/tests/test_node_from_uuid.py)
- [python/tests/test_serialization.py](python/tests/test_serialization.py)

</details>



The Python API provides comprehensive Python bindings for GTIRB, implementing the core data model with Pythonic patterns and a sophisticated serialization system. This includes Python-specific features like dynamic deserialization, UUID-based node caching, and a flexible codec architecture for cross-language data exchange.

For information about the underlying C++ implementation, see [C++ API](#3.1). For details about multi-language serialization protocols, see [Protocol Buffers and Codecs](#5.1).

## Core Python Class Hierarchy

The Python API implements the GTIRB data model using a hierarchical class structure with strong parent-child relationships and automatic index management.

```mermaid
graph TB
    subgraph "Node Base Class"
        Node["Node<br/>(node.py)"]
    end
    
    subgraph "AuxDataContainer Hierarchy"
        AuxDataContainer["AuxDataContainer<br/>(auxdata.py)"]
        IR["IR<br/>(ir.py)"]
        Module["Module<br/>(module.py)"]
    end
    
    subgraph "Section and ByteInterval"
        Section["Section<br/>(section.py)"]
        ByteInterval["ByteInterval<br/>(byteinterval.py)"]
    end
    
    subgraph "Block Hierarchy"
        Block["Block<br/>(block.py)"]
        ByteBlock["ByteBlock<br/>(block.py)"]
        CfgNode["CfgNode<br/>(block.py)"]
        CodeBlock["CodeBlock<br/>(block.py)"]
        DataBlock["DataBlock<br/>(block.py)"]
        ProxyBlock["ProxyBlock<br/>(block.py)"]
    end
    
    subgraph "Symbol and Supporting"
        Symbol["Symbol<br/>(symbol.py)"]
        Offset["Offset<br/>(offset.py)"]
    end
    
    Node --> AuxDataContainer
    AuxDataContainer --> IR
    AuxDataContainer --> Module
    Node --> Section
    Node --> ByteInterval
    Node --> Block
    Node --> Symbol
    
    Block --> ByteBlock
    Block --> CfgNode
    ByteBlock --> CodeBlock
    ByteBlock --> DataBlock
    CfgNode --> CodeBlock
    CfgNode --> ProxyBlock
    
    IR --> Module
    Module --> Section
    Module --> Symbol
    Module --> ProxyBlock
    Section --> ByteInterval
    ByteInterval --> ByteBlock
```

The hierarchy implements containment relationships where parent classes maintain specialized `SetWrapper` and `ListWrapper` collections that automatically manage UUID caches and indices when children are added or removed.

**Sources:** [python/gtirb/node.py:21-102](), [python/gtirb/ir.py:38-432](), [python/gtirb/module.py:32-610](), [python/gtirb/section.py:24-403](), [python/gtirb/block.py:19-434]()

## Python Serialization System

The Python API implements a comprehensive codec-based serialization system that enables type-safe cross-language data exchange through Protocol Buffers.

```mermaid
graph LR
    subgraph "Serialization Class"
        Serialization["Serialization<br/>_parse_type()<br/>decode()/encode()"]
        Codecs["codecs: Dict[str, Type[Codec]]"]
    end
    
    subgraph "Base Codec Classes"
        Codec["Codec<br/>decode()/encode()"]
        IntegerCodec["IntegerCodec<br/>Uint64Codec, Int32Codec, etc."]
        FloatCodec["FloatCodec<br/>Float32Codec, Float64Codec"]
    end
    
    subgraph "Collection Codecs"
        MappingCodec["MappingCodec<br/>Dict serialization"]
        SequenceCodec["SequenceCodec<br/>List serialization"]
        SetCodec["SetCodec<br/>Set serialization"]
        TupleCodec["TupleCodec<br/>Tuple serialization"]
    end
    
    subgraph "GTIRB-Specific Codecs"
        UUIDCodec["UUIDCodec<br/>Node/UUID resolution"]
        OffsetCodec["OffsetCodec<br/>Offset serialization"]
        VariantCodec["VariantCodec<br/>Union type support"]
    end
    
    subgraph "Type Parsing System"
        SubtypeTree["SubtypeTree<br/>Parsed type representation"]
        TypeParser["_parse_type()<br/>string -> SubtypeTree"]
    end
    
    Serialization --> Codecs
    Codecs --> Codec
    Codec --> IntegerCodec
    Codec --> FloatCodec
    Codec --> MappingCodec
    Codec --> SequenceCodec
    Codec --> SetCodec
    Codec --> TupleCodec
    Codec --> UUIDCodec
    Codec --> OffsetCodec
    Codec --> VariantCodec
    
    Serialization --> TypeParser
    TypeParser --> SubtypeTree
```

The `Serialization` class maintains a registry of codecs that can encode and decode typed data. Each codec implements the `Codec` interface with `decode()` and `encode()` methods that handle specific data types. The type parsing system converts string type names like `"mapping<string,sequence<UUID>>"` into `SubtypeTree` objects for recursive serialization.

**Sources:** [python/gtirb/serialization.py:652-875](), [python/gtirb/serialization.py:100-141](), [python/gtirb/serialization.py:742-822]()

## Node Management and UUID System

The Python API implements sophisticated node lifecycle management with automatic UUID caching and parent-child relationship maintenance.

```mermaid
graph TB
    subgraph "IR UUID Cache System"
        IR_Cache["IR._local_uuid_cache<br/>Dict[UUID, Node]"]
        IR_get_by_uuid["IR.get_by_uuid()<br/>UUID lookup"]
    end
    
    subgraph "Node Lifecycle Management"
        Node_add["Node._add_to_uuid_cache()"]
        Node_remove["Node._remove_from_uuid_cache()"]
        Node_from_protobuf["Node._from_protobuf()"]
    end
    
    subgraph "Collection Wrappers"
        SetWrapper_add["SetWrapper.add()<br/>Automatic parent assignment"]
        SetWrapper_discard["SetWrapper.discard()<br/>Cache cleanup"]
        ListWrapper_append["ListWrapper.append()<br/>Parent management"]
    end
    
    subgraph "Index Management"
        Module_symbol_index["Module._symbol_name_index<br/>Module._symbol_referent_index"]
        Section_interval_index["Section._interval_index<br/>LazyIntervalTree"]
        ByteInterval_interval_tree["ByteInterval._interval_tree<br/>Block spatial queries"]
    end
    
    IR_Cache --> IR_get_by_uuid
    IR_get_by_uuid --> Node_from_protobuf
    
    SetWrapper_add --> Node_add
    SetWrapper_discard --> Node_remove
    ListWrapper_append --> Node_add
    
    Node_add --> IR_Cache
    Node_remove --> IR_Cache
    
    SetWrapper_add --> Module_symbol_index
    SetWrapper_add --> Section_interval_index
    SetWrapper_add --> ByteInterval_interval_tree
```

The system maintains bidirectional relationships where adding a node to a container automatically sets the node's parent pointer and updates relevant indices. The UUID cache enables efficient cross-references and supports lazy deserialization during protobuf loading.

**Sources:** [python/gtirb/ir.py:419-432](), [python/gtirb/node.py:54-80](), [python/gtirb/module.py:148-173](), [python/gtirb/section.py:59-83]()

## Pythonic Features and Patterns

The Python API provides several Pythonic conveniences and patterns that make working with GTIRB data natural for Python developers.

### Property-Based Access Patterns

The API uses Python properties extensively to provide computed access to related data:

| Class | Property | Description | Implementation |
|-------|----------|-------------|----------------|
| `Module` | `byte_intervals` | All ByteIntervals in module | [python/gtirb/module.py:413-418]() |
| `Module` | `code_blocks` | All CodeBlocks in module | [python/gtirb/module.py:429-434]() |
| `Section` | `address` | Computed section address | [python/gtirb/section.py:226-242]() |
| `ByteBlock` | `contents` | Block's byte contents | [python/gtirb/block.py:114-121]() |
| `ByteBlock` | `address` | Computed absolute address | [python/gtirb/block.py:124-129]() |

### Iterator-Based Collection Access

Collections are accessed through Python iterators that chain across the hierarchy:

```python
# Examples from the API
ir.code_blocks  # Iterator[CodeBlock] across all modules
module.byte_intervals  # Iterator[ByteInterval] across all sections
section.data_blocks  # Iterator[DataBlock] across all intervals
```

### Indexed Attribute System

The `_IndexedAttribute` descriptor automatically updates parent indices when attributes change, as seen in symbols and blocks that maintain spatial and name-based indices.

**Sources:** [python/gtirb/util.py:291-349](), [python/gtirb/symbol.py:27-30](), [python/gtirb/block.py:62-63]()

## Address and Offset Query System

The Python API provides comprehensive spatial query capabilities using interval trees and efficient search algorithms.

```mermaid
graph TB
    subgraph "Query Methods by Level"
        IR_queries["IR queries<br/>sections_on/at()<br/>code_blocks_on/at()<br/>symbolic_expressions_at()"]
        Module_queries["Module queries<br/>sections_on/at()<br/>byte_intervals_on/at()<br/>data_blocks_on/at()"]
        Section_queries["Section queries<br/>byte_intervals_on/at()<br/>code_blocks_on/at()"]
        ByteInterval_queries["ByteInterval queries<br/>byte_blocks_on/at()<br/>code_blocks_on_offset()"]
    end
    
    subgraph "Spatial Data Structures"
        LazyIntervalTree["LazyIntervalTree<br/>Deferred index construction"]
        IntervalTree["intervaltree.IntervalTree<br/>Spatial indexing backend"]
        AddressInterval["_address_interval()<br/>Node -> Interval conversion"]
        OffsetInterval["_offset_interval()<br/>Offset-based intervals"]
    end
    
    subgraph "Query Implementation"
        nodes_on["nodes_on()<br/>Overlap queries"]
        nodes_at["nodes_at()<br/>Start position queries"]
        get_desired_range["get_desired_range()<br/>int|range normalization"]
    end
    
    IR_queries --> Module_queries
    Module_queries --> Section_queries
    Section_queries --> ByteInterval_queries
    
    Section_queries --> LazyIntervalTree
    ByteInterval_queries --> LazyIntervalTree
    LazyIntervalTree --> IntervalTree
    
    IntervalTree --> AddressInterval
    IntervalTree --> OffsetInterval
    
    nodes_on --> get_desired_range
    nodes_at --> get_desired_range
```

The query system uses lazy interval trees that are only constructed when first accessed, providing O(log n) spatial queries. All query methods accept either single addresses or Python `range` objects for batch queries.

**Sources:** [python/gtirb/lazyintervaltree.py](), [python/gtirb/util.py:379-406](), [python/gtirb/section.py:263-284](), [python/gtirb/byteinterval.py:431-461]()

## AuxData System

The Python AuxData system provides extensible metadata storage with lazy deserialization and automatic type management.

```mermaid
graph LR
    subgraph "AuxData Classes"
        AuxData["AuxData<br/>data: Any<br/>type_name: str"]
        AuxDataContainer["AuxDataContainer<br/>aux_data: Dict[str, AuxData]"]
        LazyDataContainer["_LazyDataContainer<br/>Deferred deserialization"]
    end
    
    subgraph "Serialization Integration"
        AuxData_serializer["AuxData.serializer<br/>Global Serialization instance"]
        encode_decode["encode()/decode()<br/>Type-safe serialization"]
        lazy_loading["Lazy loading<br/>get_data() on first access"]
    end
    
    subgraph "Usage Pattern"
        IR_auxdata["IR.aux_data<br/>Global metadata"]
        Module_auxdata["Module.aux_data<br/>Module-specific metadata"]
        custom_codecs["Custom codecs<br/>User extensible"]
    end
    
    AuxData --> LazyDataContainer
    AuxDataContainer --> AuxData
    
    AuxData --> AuxData_serializer
    AuxData_serializer --> encode_decode
    LazyDataContainer --> lazy_loading
    
    AuxDataContainer --> IR_auxdata
    AuxDataContainer --> Module_auxdata
    AuxData_serializer --> custom_codecs
```

The AuxData system supports lazy deserialization where data remains serialized until first accessed via the `.data` property. Custom codecs can be registered with the global `AuxData.serializer` instance to support new data types.

**Sources:** [python/gtirb/auxdata.py:52-156](), [python/gtirb/auxdata.py:17-50](), [python/gtirb/serialization.py:674-701]()

---

# Page: Common Lisp API

# Common Lisp API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/test-install.lisp](.ci/test-install.lisp)
- [cl/README.md](cl/README.md)
- [cl/dot.lisp](cl/dot.lisp)
- [cl/gtirb.asd](cl/gtirb.asd)
- [cl/gtirb.lisp](cl/gtirb.lisp)
- [cl/package.lisp](cl/package.lisp)
- [cl/ranged.lisp](cl/ranged.lisp)
- [cl/test.lisp](cl/test.lisp)
- [cl/update.lisp](cl/update.lisp)
- [cl/utility.lisp](cl/utility.lisp)
- [cl/validate.lisp](cl/validate.lisp)
- [cl/version.lisp](cl/version.lisp)
- [python/tests/hello.gtirb](python/tests/hello.gtirb)

</details>



The Common Lisp API provides a functional programming interface to the GTIRB intermediate representation for binary analysis and transformation. This API wraps the underlying Protocol Buffers serialization format with idiomatic Common Lisp classes and provides additional functionality for address-based queries, CFG manipulation, and extensible metadata through the AuxData system.

For information about the core GTIRB data model concepts, see [Core Architecture](#2). For details about Protocol Buffers serialization, see [Serialization and Data Exchange](#5). For build system integration, see [Build System and CI/CD](#4).

## Installation and Setup

The Common Lisp API is distributed as an ASDF system with dependencies on the Protocol Buffers library and several Common Lisp utilities. The system is defined in [cl/gtirb.asd:1-99]() and requires the `protobuf` library for serialization support.

The main package exports key functions and classes for GTIRB manipulation:

```lisp
(ql:quickload :gtirb)
(use-package :gtirb)
```

**Sources:** [cl/gtirb.asd:1-99](), [cl/README.md:15-27]()

## Core Architecture and Class Hierarchy

The Common Lisp API is built around a system of "proto-backed" classes that provide Lisp-native interfaces while maintaining synchronization with underlying Protocol Buffer objects for serialization.

### Proto-Backed Class System

```mermaid
graph TB
    gtirb-node["gtirb-node<br/>Base class with UUID"]
    proto-backed["proto-backed<br/>Serializable objects"]
    
    gtirb["gtirb<br/>Top-level IR container"]
    module["module<br/>Binary/library representation"]
    section["section<br/>Named memory regions"]
    byte-interval["byte-interval<br/>Contiguous byte sequences"]
    
    code-block["code-block<br/>Executable code blocks"]
    data-block["data-block<br/>Data objects"]
    symbol["symbol<br/>Named references"]
    
    gtirb-node --> proto-backed
    proto-backed --> gtirb
    proto-backed --> module
    proto-backed --> section
    proto-backed --> byte-interval
    proto-backed --> code-block
    proto-backed --> data-block
    proto-backed --> symbol
    
    gtirb --> module
    module --> section
    module --> symbol
    section --> byte-interval
    byte-interval --> code-block
    byte-interval --> data-block
```

The `define-proto-backed-class` macro at [cl/gtirb.lisp:231-395]() automatically generates CLOS classes that maintain synchronization between Lisp slots and Protocol Buffer fields through `:from-proto` and `:to-proto` conversion functions.

### Data Model Hierarchy

```mermaid
graph TB
    IR["gtirb (IR)<br/>modules, cfg, aux-data<br/>by-uuid, by-address"]
    
    MOD["module<br/>name, binary-path, isa<br/>sections, symbols, proxies"]
    SEC["section<br/>name, flags<br/>byte-intervals"]
    BI["byte-interval<br/>address, size, contents<br/>blocks, symbolic-expressions"]
    
    CB["code-block<br/>size, decode-mode<br/>offset, bytes"]
    DB["data-block<br/>size<br/>offset, bytes"]
    
    SYM["symbol<br/>name, payload<br/>value | referent-uuid"]
    
    CFG["cfg (digraph)<br/>nodes (UUIDs)<br/>edges with edge-label"]
    EL["edge-label<br/>conditional, direct<br/>edge-type"]
    
    IR --> MOD
    IR --> CFG
    MOD --> SEC
    MOD --> SYM
    SEC --> BI
    BI --> CB
    BI --> DB
    CFG --> EL
```

**Sources:** [cl/gtirb.lisp:408-467](), [cl/gtirb.lisp:545-608](), [cl/gtirb.lisp:717-734](), [cl/gtirb.lisp:829-1026]()

## Object Lifecycle and UUID Management

The Common Lisp API uses a `Context`-like pattern through the top-level `gtirb` object, which maintains hash tables for UUID-based and address-based object lookup.

### UUID-Based Object Resolution

```mermaid
graph LR
    subgraph "gtirb Object"
        by-uuid["by-uuid<br/>hash-table<br/>UUID -> Object"]
        by-address["by-address<br/>ranged data structure<br/>Address -> UUID"]
    end
    
    subgraph "Object Methods"
        get-uuid["get-uuid<br/>Retrieve object by UUID"]
        set-uuid["(setf get-uuid)<br/>Register object"]
        at-address["at-address<br/>Find objects at address"]
        on-address["on-address<br/>Find objects in range"]
    end
    
    by-uuid --> get-uuid
    by-uuid --> set-uuid
    by-address --> at-address
    by-address --> on-address
```

The UUID system enables cross-references between objects without circular dependencies. Objects are automatically registered in the hash table when their UUID is set, and address-based lookup is maintained through a ranged interval tree.

**Sources:** [cl/gtirb.lisp:488-512](), [cl/ranged.lisp:1-40]()

## Control Flow Graph Representation

The CFG is represented using the Common Lisp `graph` library as a `digraph` where nodes contain UUIDs of code blocks and edges are labeled with `edge-label` objects.

```mermaid
graph TB
    subgraph "CFG Structure"
        digraph["graph:digraph<br/>nodes: list of UUIDs<br/>edges: (source target) . edge-label"]
        
        edge-label["edge-label<br/>conditional: boolean<br/>direct: boolean<br/>edge-type: :branch | :call | :fallthrough | :return"]
    end
    
    subgraph "CFG Operations"
        nodes["(graph:nodes cfg)<br/>Get all node UUIDs"]
        edges["(graph:edges-w-values cfg)<br/>Get edges with labels"]
        lookup["(get-uuid uuid gtirb)<br/>Resolve UUID to code-block"]
    end
    
    digraph --> nodes
    digraph --> edges
    edge-label --> edges
    nodes --> lookup
```

The CFG is automatically serialized to/from Protocol Buffers through custom conversion functions at [cl/gtirb.lisp:417-453]().

**Sources:** [cl/gtirb.lisp:417-453](), [cl/gtirb.lisp:651-663]()

## AuxData System

The AuxData system provides extensible metadata storage with typed schemas. AuxData can be attached to both `gtirb` (IR-level) and `module` objects.

### AuxData Type System

```mermaid
graph TB
    subgraph "AuxData Entry"
        name["String name key"]
        aux-data["aux-data object<br/>aux-data-type<br/>aux-data-data"]
    end
    
    subgraph "Type Descriptors"
        basic["Basic types:<br/>:string, :uint64-t, :int64-t<br/>:boolean, :uuid, :bytes"]
        composite["Composite types:<br/>:sequence, :mapping, :set<br/>:tuple, :variant"]
        offset["Offset type:<br/>:offset -> element-id + displacement"]
    end
    
    name --> aux-data
    aux-data --> basic
    aux-data --> composite
    aux-data --> offset
```

AuxData encoding and decoding is handled through functions like `aux-data-encode` and `aux-data-decode` that convert between Lisp objects and Protocol Buffer byte sequences based on the type schema.

**Sources:** [cl/gtirb.lisp:1027-1500](), [cl/test.lisp:124-153]()

## I/O Operations and Serialization

### File I/O Functions

```mermaid
graph LR
    subgraph "Reading"
        read-gtirb["read-gtirb<br/>source -> gtirb object"]
        read-proto["read-proto<br/>class source -> proto object"]
        check-magic["check-magic-header<br/>Validate GTIRB magic bytes"]
    end
    
    subgraph "Writing"
        write-gtirb["write-gtirb<br/>gtirb path -> file"]
        write-proto["write-proto<br/>proto path -> file"]
        write-magic["write-magic-header<br/>Write GTIRB magic bytes"]
    end
    
    subgraph "Synchronization"
        update-proto["update-proto<br/>Sync Lisp slots to protobuf"]
    end
    
    read-gtirb --> read-proto
    read-proto --> check-magic
    write-gtirb --> update-proto
    write-gtirb --> write-proto
    write-proto --> write-magic
```

The I/O system supports reading from files, pathnames, and streams, with automatic Protocol Buffer version checking through magic header validation.

**Sources:** [cl/gtirb.lisp:97-113](), [cl/utility.lisp:38-109]()

## Address-Based Queries and Memory Layout

The API provides efficient address-based lookups through a ranged interval tree that maps memory addresses to object UUIDs.

### Address Query Methods

```mermaid
graph TB
    subgraph "Address Operations"
        at-address["at-address object address<br/>Find objects starting at exact address"]
        on-address["on-address object start-addr end-addr<br/>Find objects in address range"]
        address-range["address-range object<br/>Get address range of object"]
    end
    
    subgraph "Address Storage"
        insert["insert-address gtirb item start end<br/>Register object in address index"]
        delete["delete-address gtirb item start end<br/>Remove from address index"]
    end
    
    subgraph "Block Access"
        bytes["bytes block<br/>Get/set block contents"]
        size["size block<br/>Get block size"]
        offset["offset block<br/>Get offset within byte-interval"]
    end
    
    at-address --> insert
    on-address --> insert
    address-range --> bytes
    insert --> bytes
    bytes --> size
    bytes --> offset
```

Blocks can be dynamically resized, with automatic adjustment of symbolic expressions and AuxData tables that reference byte offsets.

**Sources:** [cl/gtirb.lisp:502-512](), [cl/gtirb.lisp:1501-1800](), [cl/test.lisp:272-327]()

## Symbolic Expressions and Relocations

Symbolic expressions represent relocations and complex address calculations within byte intervals.

```mermaid
graph TB
    subgraph "Symbolic Expression Types"
        sym-addr-const["sym-addr-const<br/>symbol-uuid: reference to symbol"]
        sym-addr-addr["sym-addr-addr<br/>symbol1-uuid, symbol2-uuid<br/>scale, offset"]
    end
    
    subgraph "Expression Storage"
        se-map["symbolic-expressions<br/>hash-table: offset -> symbolic-expression"]
        se-attrs["Attribute flags:<br/>:got, :plt, :pcrel, :tls, etc."]
    end
    
    subgraph "Offset Management"
        se-update["Automatic offset adjustment<br/>when byte contents change"]
        preserve["*preserve-symbolic-expressions*<br/>Control automatic updates"]
    end
    
    sym-addr-const --> se-map
    sym-addr-addr --> se-map
    se-map --> se-attrs
    se-map --> se-update
    se-update --> preserve
```

**Sources:** [cl/gtirb.lisp:759-828](), [cl/gtirb.lisp:1800-2000]()

## Validation and Quality Assurance

The validation system provides checks for GTIRB data structure integrity.

```mermaid
graph TB
    subgraph "Validation Framework"
        validate["validate object<br/>Run validation checks"]
        check["check object requirement<br/>Execute individual check"]
        requirements["*requirements*<br/>A-list of checks by type"]
    end
    
    subgraph "Built-in Checks"
        size-match["size-matches-contents<br/>Verify size/content consistency"]
        no-overlap["nothing-overlaps<br/>Check for address overlaps"]
        refs-exist["all-referents-exist<br/>Validate UUID references"]
        symexp-valid["symbolic-expression-size-well-formed<br/>Check expression metadata"]
    end
    
    validate --> check
    check --> requirements
    requirements --> size-match
    requirements --> no-overlap
    requirements --> refs-exist
    requirements --> symexp-valid
```

**Sources:** [cl/validate.lisp:1-120]()

## Utility Tools and Extensions

### DOT Graph Export

The API includes DOT graph export functionality for CFG visualization:

```lisp
(to-dot-file gtirb-object "output.dot")
```

### Version Upgrade Utilities

The `update` module provides utilities for upgrading GTIRB files between Protocol Buffer versions, handling schema changes and data migration.

### Testing Framework

The test suite at [cl/test.lisp:1-586]() provides comprehensive examples of API usage patterns, including:
- Round-trip serialization tests
- Address-based query validation  
- Symbolic expression manipulation
- AuxData encoding/decoding
- Block content modification

**Sources:** [cl/dot.lisp:1-41](), [cl/update.lisp:1-367](), [cl/test.lisp:74-586]()

---

# Page: Java API

# Java API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/CMakeLists.txt](java/CMakeLists.txt)
- [java/com/grammatech/gtirb/AuxDataContainer.java](java/com/grammatech/gtirb/AuxDataContainer.java)
- [java/com/grammatech/gtirb/AuxDataSchema.java](java/com/grammatech/gtirb/AuxDataSchema.java)
- [java/com/grammatech/gtirb/ByteBlock.java](java/com/grammatech/gtirb/ByteBlock.java)
- [java/com/grammatech/gtirb/ByteInterval.java](java/com/grammatech/gtirb/ByteInterval.java)
- [java/com/grammatech/gtirb/CodeBlock.java](java/com/grammatech/gtirb/CodeBlock.java)
- [java/com/grammatech/gtirb/DataBlock.java](java/com/grammatech/gtirb/DataBlock.java)
- [java/com/grammatech/gtirb/Module.java](java/com/grammatech/gtirb/Module.java)
- [java/com/grammatech/gtirb/ProxyBlock.java](java/com/grammatech/gtirb/ProxyBlock.java)
- [java/com/grammatech/gtirb/Section.java](java/com/grammatech/gtirb/Section.java)
- [java/com/grammatech/gtirb/Symbol.java](java/com/grammatech/gtirb/Symbol.java)
- [java/pom.xml.in](java/pom.xml.in)
- [java/tests/TestAuxData.java](java/tests/TestAuxData.java)

</details>



This document covers the Java API for GTIRB, providing object-oriented access to GTIRB's intermediate representation from Java applications. The Java API implements the complete GTIRB data model with type-safe serialization, auxiliary data management, and Maven-based packaging. For information about GTIRB's core architecture and data model concepts, see [Core Architecture](#2). For details about other language bindings, see [C++ API](#3.1), [Python API](#3.2), and [Common Lisp API](#3.3).

## API Architecture

The Java API follows an object-oriented design that mirrors GTIRB's hierarchical data model. All major GTIRB entities are represented as Java classes extending a common `Node` base class with UUID-based identity management.

**Java API Class Hierarchy**
```mermaid
graph TB
    Node["Node<br/>Base class with UUID"]
    AuxDataContainer["AuxDataContainer<br/>Extends Node"]
    ByteBlock["ByteBlock<br/>Abstract base for blocks"]
    TreeListItem["TreeListItem<br/>Interface for indexed items"]
    
    IR["IR<br/>Top-level container"]
    Module["Module<br/>Binary representation"]
    Section["Section<br/>Memory regions"]
    ByteInterval["ByteInterval<br/>Contiguous bytes"]
    
    CodeBlock["CodeBlock<br/>Executable code"]
    DataBlock["DataBlock<br/>Data objects"]
    ProxyBlock["ProxyBlock<br/>CFG placeholders"]
    Symbol["Symbol<br/>Named references"]
    
    Node --> AuxDataContainer
    Node --> ByteBlock
    Node --> ProxyBlock
    Node --> Symbol
    AuxDataContainer --> IR
    AuxDataContainer --> Module
    Node --> Section
    Node --> ByteInterval
    ByteBlock --> CodeBlock
    ByteBlock --> DataBlock
    
    TreeListItem -.-> ByteInterval
    TreeListItem -.-> Section
    TreeListItem -.-> ByteBlock
```

**Sources:** [java/com/grammatech/gtirb/Node.java:1-50](), [java/com/grammatech/gtirb/AuxDataContainer.java:32-33](), [java/com/grammatech/gtirb/ByteBlock.java:26-27]()

## Core Data Model Classes

### IR and Module Classes

The `IR` class serves as the top-level container, managing collections of `Module` objects that represent individual binaries or libraries.

```mermaid
graph LR
    IR["IR<br/>com.grammatech.gtirb.IR"]
    Module["Module<br/>com.grammatech.gtirb.Module"]
    FileFormat["FileFormat enum<br/>ELF, PE, MACHO, etc."]
    ISA["ISA enum<br/>X64, ARM64, etc."]
    ByteOrder["ByteOrder enum<br/>LittleEndian, BigEndian"]
    
    IR --> Module
    Module --> FileFormat
    Module --> ISA
    Module --> ByteOrder
```

The `Module` class encapsulates binary metadata and collections:
- Binary path, preferred address, and rebase delta
- File format (`FileFormat.ELF`, `FileFormat.PE`, etc.)
- Instruction set architecture (`ISA.X64`, `ISA.ARM64`, etc.)
- Collections of sections, symbols, and proxy blocks
- Entry point reference

**Sources:** [java/com/grammatech/gtirb/Module.java:35-85](), [java/com/grammatech/gtirb/Module.java:40-71]()

### Section and ByteInterval Management

Sections contain ordered collections of `ByteInterval` objects using a tree-based indexing system for efficient address-based lookups.

```mermaid
graph TB
    Section["Section<br/>TreeListItem implementation"]
    ByteInterval["ByteInterval<br/>TreeListItem implementation"] 
    SectionFlags["SectionFlag enum<br/>Readable, Writable, Executable"]
    TreeMap["TreeMap&lt;Long, List&lt;ByteInterval&gt;&gt;<br/>Address-indexed storage"]
    
    Section --> SectionFlags
    Section --> TreeMap
    TreeMap --> ByteInterval
    
    ByteInterval --> BlockTree["TreeMap&lt;Long, List&lt;ByteBlock&gt;&gt;"]
    ByteInterval --> SymExprTree["TreeMap&lt;Long, SymbolicExpression&gt;"]
```

The `ByteInterval` class provides address-based query methods:
- `findCodeBlocksOn(long address)` - blocks intersecting an address
- `findCodeBlocksAt(long startAddress, long endAddress)` - blocks starting in range
- `insertSymbolicExpression(long offset, SymbolicExpression symbolicExpression)`

**Sources:** [java/com/grammatech/gtirb/Section.java:36-37](), [java/com/grammatech/gtirb/ByteInterval.java:44-48](), [java/com/grammatech/gtirb/ByteInterval.java:479-492]()

### Block Types and Symbolic Expressions

ByteIntervals contain two types of blocks representing different memory content:

```mermaid
graph TB
    ByteBlock["ByteBlock<br/>Abstract base"]
    CodeBlock["CodeBlock<br/>Executable instructions"]
    DataBlock["DataBlock<br/>Data objects"]
    DecodeMode["DecodeMode enum<br/>Default, Thumb"]
    SymbolicExpression["SymbolicExpression<br/>Address calculations"]
    
    ByteBlock --> CodeBlock
    ByteBlock --> DataBlock
    CodeBlock --> DecodeMode
    ByteInterval --> SymbolicExpression
```

`CodeBlock` includes decode mode for ISA variations (e.g., ARM Thumb mode), while `DataBlock` represents data objects that may contain symbolic references.

**Sources:** [java/com/grammatech/gtirb/CodeBlock.java:25-35](), [java/com/grammatech/gtirb/DataBlock.java:25-26](), [java/com/grammatech/gtirb/ByteInterval.java:675-689]()

## AuxData System

The Java API implements a type-safe auxiliary data system using generic schemas and codecs for serialization.

### AuxDataContainer and Schema System

```mermaid
graph LR
    AuxDataContainer["AuxDataContainer<br/>Base class"]
    AuxDataSchema["AuxDataSchema&lt;T&gt;<br/>Type-safe schema"]
    Codec["Codec&lt;T&gt;<br/>Serialization interface"]
    AuxData["AuxData<br/>Inner container class"]
    
    AuxDataContainer --> AuxDataSchema
    AuxDataSchema --> Codec
    AuxDataContainer --> AuxData
    AuxData --> Codec
```

The system provides type safety through generic parameters:
```java
AuxDataSchema<Long> schema = new AuxDataSchema<>("myData", LongCodec.UINT64);
module.putAuxData(schema, 42L);
Optional<Long> value = module.getAuxData(schema);
```

**Sources:** [java/com/grammatech/gtirb/AuxDataContainer.java:32-33](), [java/com/grammatech/gtirb/AuxDataSchema.java:12-26]()

### Codec Architecture

The codec system supports complex data structures through composition:

```mermaid
graph TB
    Codec["Codec&lt;T&gt;<br/>Base interface"]
    PrimitiveCodecs["Primitive Codecs<br/>BoolCodec, IntegerCodec, StringCodec"]
    CollectionCodecs["Collection Codecs<br/>ListCodec, MapCodec, SetCodec"]
    TupleCodecs["Tuple Codecs<br/>Tuple1Codec through Tuple5Codec"]
    VariantCodecs["Variant Codecs<br/>Variant2Codec, Variant3Codec, Variant11Codec"]
    
    Codec --> PrimitiveCodecs
    Codec --> CollectionCodecs  
    Codec --> TupleCodecs
    Codec --> VariantCodecs
```

Complex nested structures are built by composing codecs:
```java
// Map<UUID, List<Float>> structure
MapCodec<UUID, List<Float>> codec = new MapCodec<>(
    new UuidCodec(),
    new ListCodec<>(new FloatCodec(), ArrayList::new),
    HashMap::new);
```

**Sources:** [java/tests/TestAuxData.java:221-227](), [java/CMakeLists.txt:53-74]()

## Serialization and Protocol Buffers

The Java API implements bidirectional serialization to Protocol Buffers for cross-language compatibility.

### Serialization Architecture

```mermaid
graph LR
    JavaObjects["Java Objects<br/>IR, Module, etc."]
    Protobuf["Protocol Buffers<br/>*.proto definitions"]
    ByteStreams["Byte Streams<br/>File I/O"]
    
    JavaObjects -->|"toProtobuf()"| Protobuf
    Protobuf -->|"fromProtobuf()"| JavaObjects
    Protobuf <--> ByteStreams
```

Each major class implements serialization methods:
- `toProtobuf()` - converts to protocol buffer builder
- `fromProtobuf(proto)` - static factory method for deserialization

Example serialization workflow:
```java
IR ir = new IR();
// ... populate IR
ByteArrayOutputStream os = new ByteArrayOutputStream();
ir.saveFile(os);

ByteArrayInputStream is = new ByteArrayInputStream(os.toByteArray());
IR loadedIr = IR.loadFile(is);
```

**Sources:** [java/tests/TestAuxData.java:323-328](), [java/com/grammatech/gtirb/ByteInterval.java:776-809]()

## Build System and Maven Integration

The Java API uses Maven for build management and distribution.

### Maven Configuration

```mermaid
graph TB
    CMake["CMake Build System<br/>java/CMakeLists.txt"]
    Maven["Maven Configuration<br/>pom.xml"]
    Protobuf["Protocol Buffer Generation<br/>*.proto -> *.java"]
    JARs["Generated Artifacts<br/>gtirb_api-X.Y.Z.jar"]
    
    CMake --> Maven
    CMake --> Protobuf
    Maven --> JARs
```

The build system generates three JAR files:
- Main library JAR
- Sources JAR for development
- Javadoc JAR for documentation

Maven coordinates: `com.grammatech.gtirb:gtirb_api:X.Y.Z`

**Sources:** [java/CMakeLists.txt:152-157](), [java/pom.xml.in:4-8]()

### Testing Framework

The API includes comprehensive JUnit 5 tests demonstrating usage patterns:

```mermaid
graph LR
    JUnitTests["JUnit Test Suite<br/>tests/*.java"]
    TestAuxData["TestAuxData<br/>AuxData system tests"]
    TestByteIntervals["TestByteIntervals<br/>Memory structure tests"]
    TestIrSanity["TestIrSanity<br/>Basic IR operations"]
    
    JUnitTests --> TestAuxData
    JUnitTests --> TestByteIntervals
    JUnitTests --> TestIrSanity
```

Tests cover serialization round-trips, AuxData codec validation, and IR construction patterns, providing executable documentation for API usage.

**Sources:** [java/CMakeLists.txt:194-205](), [java/tests/TestAuxData.java:302-339]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/build.py](.ci/build.py)
- [.ci/gitlab-ci.yml](.ci/gitlab-ci.yml)
- [.flake8](.flake8)
- [CMakeLists.txt](CMakeLists.txt)
- [conanfile.py](conanfile.py)
- [cpack-config.cmake](cpack-config.cmake)
- [include/gtirb/gtirb.hpp](include/gtirb/gtirb.hpp)
- [python/tests/helpers.py](python/tests/helpers.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/TypedNodeTest.cpp](src/test/TypedNodeTest.cpp)

</details>



This page documents GTIRB's comprehensive build system architecture, continuous integration pipeline, and packaging strategy. The build system supports multi-language APIs (C++, Python, Common Lisp, Java) across multiple platforms and generates various package formats for distribution.

For information about language-specific API configurations, see [Language APIs](#3). For details about packaging formats and distribution channels, see [Packaging and Distribution](#4.3).

## Overview

GTIRB employs a sophisticated multi-stage build system orchestrated through GitLab CI/CD. The system builds Docker images, performs quality checks, compiles across multiple configurations, creates packages, validates them, and deploys to various repositories.

### Build System Architecture

```mermaid
graph TB
    subgraph "CI Pipeline Orchestration"
        GitLabCI["gitlab-ci.yml<br/>Pipeline Definition"]
        BuildImages["build-images Stage<br/>Docker Image Creation"]
        Prebuild["prebuild Stage<br/>Code Quality Checks"]
        Build["build Stage<br/>Multi-Config Compilation"]
        BuildInstallers["build-installers Stage<br/>Package Creation"]
        TestStages["test-* Stages<br/>Package Validation"]
        Deploy["deploy Stage<br/>Artifact Deployment"]
    end
    
    subgraph "Build System Core"
        CMakeRoot["CMakeLists.txt<br/>Root Configuration"]
        CMakeSrc["src/CMakeLists.txt<br/>Library Build"]
        CMakeTest["src/test/CMakeLists.txt<br/>Test Configuration"]
        CPackConfig["cpack-config.cmake<br/>Package Configuration"]
    end
    
    subgraph "Package Managers"
        ConanFile["conanfile.py<br/>Conan Configuration"]
        SetupPy["python/setup.py<br/>Python Packaging"]
        MavenPom["java/pom.xml<br/>Java Packaging"]
    end
    
    subgraph "Build Environments"
        Ubuntu20["ubuntu20 Image<br/>Dockerfile.ubuntu20"]
        Ubuntu22["ubuntu22 Image<br/>Dockerfile.ubuntu22"] 
        Ubuntu24["ubuntu24 Image<br/>Dockerfile.ubuntu24"]
        StaticImage["static Image<br/>Dockerfile.static"]
        WindowsEnv["Windows Build Environment<br/>VirtualBox Runners"]
    end
    
    GitLabCI --> BuildImages
    BuildImages --> Ubuntu20
    BuildImages --> Ubuntu22
    BuildImages --> Ubuntu24
    BuildImages --> StaticImage
    
    BuildImages --> Prebuild
    Prebuild --> Build
    Build --> BuildInstallers
    BuildInstallers --> TestStages
    TestStages --> Deploy
    
    Build --> CMakeRoot
    CMakeRoot --> CMakeSrc
    CMakeRoot --> CMakeTest
    
    BuildInstallers --> ConanFile
    BuildInstallers --> CPackConfig
    BuildInstallers --> SetupPy
    BuildInstallers --> MavenPom
```

Sources: [.ci/gitlab-ci.yml:1-809](), [CMakeLists.txt:1-609](), [src/CMakeLists.txt:1-239](), [cpack-config.cmake:1-48]()

## GitLab CI/CD Pipeline

The pipeline consists of 8 sequential stages that build, test, and deploy GTIRB across multiple platforms and package formats.

### Pipeline Stages and Jobs

```mermaid
graph TB
    subgraph "Stage 1: build-images"
        ImageUbuntu20["build-ci-image-ubuntu20<br/>Dockerfile.ubuntu20"]
        ImageUbuntu22["build-ci-image-ubuntu22<br/>Dockerfile.ubuntu22"]
        ImageUbuntu24["build-ci-image-ubuntu24<br/>Dockerfile.ubuntu24"]
        ImageStatic["build-ci-image-static<br/>Dockerfile.static"]
    end
    
    subgraph "Stage 2: prebuild"
        CheckFormat["check-format<br/>pre-commit validation"]
    end
    
    subgraph "Stage 3: build"
        BuildDocs["build-docs<br/>Documentation Generation"]
        BuildUbuntu20["build-ubuntu20-gcc<br/>GTIRB_CXX_API=ON"]
        BuildUbuntu22["build-ubuntu22-gcc<br/>GTIRB_CXX_API=ON"]
        BuildUbuntu24["build-ubuntu24-gcc<br/>GTIRB_CXX_API=ON"]
        BuildStatic["build-static<br/>GTIRB_BUILD_SHARED_LIBS=OFF"]
        BuildJava["build-java<br/>GTIRB_JAVA_API=ON"]
        BuildLisp["build-lisp<br/>GTIRB_CL_API=ON"]
        BuildPython["build-ubuntu*-python<br/>GTIRB_PY_API=ON"]
        GenerateCoverage["generate-coverage<br/>ENABLE_CODE_COVERAGE=ON"]
    end
    
    subgraph "Stage 4: build-installers"
        PythonWheel["python-wheel<br/>pip3 wheel build/python"]
        UbuntuPackages["build-ubuntu*-packages<br/>cpack -G DEB"]
    end
    
    subgraph "Stage 5-7: test-*"
        TestCapstone["test-capstone-example<br/>libcapstone integration"]
        TestInstall["test-default-install<br/>installation validation"]
        TestInterop["test-interop<br/>cross-language testing"]
        TestPackages["test-ubuntu*-libgtirb-*<br/>package validation"]
    end
    
    subgraph "Stage 8: deploy"
        ConanLinux["conan-linux-gcc*<br/>Conan package upload"]
        ConanWindows["conan-windows-*<br/>Windows package creation"]
        ExternalPyPI["external-pypi<br/>PyPI.org upload"]
        InternalPyPI["internal-pypi<br/>internal PyPI upload"]
        MavenUpload["maven-central-upload<br/>Maven Central deployment"]
    end
    
    ImageUbuntu20 --> CheckFormat
    ImageUbuntu22 --> CheckFormat
    ImageUbuntu24 --> CheckFormat
    ImageStatic --> CheckFormat
    
    CheckFormat --> BuildDocs
    CheckFormat --> BuildUbuntu20
    CheckFormat --> BuildUbuntu22
    CheckFormat --> BuildUbuntu24
    CheckFormat --> BuildStatic
    CheckFormat --> BuildJava
    CheckFormat --> BuildLisp
    CheckFormat --> BuildPython
    CheckFormat --> GenerateCoverage
    
    BuildUbuntu24 --> PythonWheel
    BuildUbuntu20 --> UbuntuPackages
    BuildUbuntu22 --> UbuntuPackages
    BuildUbuntu24 --> UbuntuPackages
    
    BuildUbuntu24 --> TestCapstone
    BuildUbuntu24 --> TestInstall
    PythonWheel --> TestInterop
    UbuntuPackages --> TestPackages
    
    CheckFormat --> ConanLinux
    CheckFormat --> ConanWindows
    PythonWheel --> ExternalPyPI
    PythonWheel --> InternalPyPI
    BuildJava --> MavenUpload
```

Sources: [.ci/gitlab-ci.yml:16-27](), [.ci/gitlab-ci.yml:84-244](), [.ci/gitlab-ci.yml:306-809]()

### Key Build Variables and Configuration

The pipeline uses several important configuration variables:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `IMAGE_TAG` | Docker image versioning | `$CI_COMMIT_REF_SLUG` |
| `CONAN_VERSION` | Conan package manager version | `1.59` |
| `MAKE_JOBS` | Parallel build limit | `8` |
| `GTIRB_*_API` | API enable flags | Various per job |
| `BUILD_TYPE` | CMake build type | `RelWithDebInfo`/`Debug` |
| `PACKAGE_POLICY` | Package format policy | `unix`/`conan` |

Sources: [.ci/gitlab-ci.yml:1-15](), [.ci/gitlab-ci.yml:134-162]()

## CMake Build System

The CMake system provides cross-platform build support with fine-grained control over language APIs and build configurations.

### CMake Configuration Hierarchy

```mermaid
graph TB
    subgraph "Root Configuration"
        RootCMake["CMakeLists.txt<br/>Project: GTIRB<br/>Version from version.txt"]
        VersionTxt["version.txt<br/>VERSION_MAJOR/MINOR/PATCH<br/>VERSION_PROTOBUF"]
        MacrosCMake["Macros.cmake<br/>gtirb_add_library()<br/>gtirb_find_python()"]
    end
    
    subgraph "API Configuration"
        CxxAPI["GTIRB_CXX_API<br/>C++ library build"]
        PythonAPI["GTIRB_PY_API<br/>Python bindings"]
        LispAPI["GTIRB_CL_API<br/>Common Lisp bindings"]
        JavaAPI["GTIRB_JAVA_API<br/>Java bindings"]
    end
    
    subgraph "Build Components"
        ProtoSub["proto/<br/>Protocol Buffers"]
        SrcSub["src/<br/>C++ library"]
        PythonSub["python/<br/>Python package"]
        ClSub["cl/<br/>Lisp package"]
        JavaSub["java/<br/>Java package"]
        DocSub["doc/<br/>Documentation"]
    end
    
    subgraph "Dependencies"
        Boost["Boost >= 1.68<br/>Multi-index containers"]
        Protobuf["Protocol Buffers >= 3.0<br/>Serialization"]
        GoogleTest["GoogleTest<br/>Unit testing framework"]
        JUnit["JUnit Platform<br/>Java testing"]
    end
    
    RootCMake --> VersionTxt
    RootCMake --> MacrosCMake
    
    RootCMake --> CxxAPI
    RootCMake --> PythonAPI 
    RootCMake --> LispAPI
    RootCMake --> JavaAPI
    
    CxxAPI --> SrcSub
    CxxAPI --> ProtoSub
    PythonAPI --> PythonSub
    LispAPI --> ClSub
    JavaAPI --> JavaSub
    
    SrcSub --> Boost
    SrcSub --> Protobuf
    SrcSub --> GoogleTest
    JavaSub --> JUnit
    
    RootCMake --> DocSub
```

Sources: [CMakeLists.txt:10-28](), [CMakeLists.txt:96-202](), [CMakeLists.txt:454-473]()

### Core Build Options

The CMake system provides extensive configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `GTIRB_BUILD_SHARED_LIBS` | Build shared libraries | `ON` |
| `GTIRB_ENABLE_TESTS` | Enable unit tests | `ON` |
| `GTIRB_CXX_API` | Build C++ API | `ON` |
| `GTIRB_PY_API` | Build Python API | `ON` |
| `GTIRB_CL_API` | Build Common Lisp API | `ON` |
| `GTIRB_JAVA_API` | Build Java API | `ON` |
| `ENABLE_CODE_COVERAGE` | Code coverage instrumentation | `OFF` |
| `GTIRB_STRIP_DEBUG_SYMBOLS` | Strip debug symbols | `OFF` |

Sources: [CMakeLists.txt:57-111]()

### Library Target Configuration

```mermaid
graph TB
    subgraph "gtirb Library Target"
        LibTarget["gtirb<br/>SHARED/STATIC Library"]
        ProtoTarget["gtirb_proto<br/>Protocol Buffer Library"]
        Headers["Public Headers<br/>include/gtirb/*.hpp"]
        Sources["Source Files<br/>src/*.cpp"]
    end
    
    subgraph "Target Properties"
        Version["VERSION: GTIRB_VERSION<br/>set_target_properties()"]
        Includes["Include Directories<br/>$<BUILD_INTERFACE:...>"]
        Definitions["Compile Definitions<br/>GTIRB_gtirb_EXPORTS"]
        LinkLibs["Link Libraries<br/>Boost, Protobuf, gtirb_proto"]
    end
    
    subgraph "Platform-Specific"
        MSVCFlags["MSVC Options<br/>-bigobj -W4 -WX"]
        GccFlags["GCC/Clang Options<br/>-Wall -Wextra -Werror"]
        WindowsRC["Windows Resources<br/>version.rc"]
    end
    
    LibTarget --> ProtoTarget
    LibTarget --> Headers
    LibTarget --> Sources
    
    LibTarget --> Version
    LibTarget --> Includes
    LibTarget --> Definitions
    LibTarget --> LinkLibs
    
    LibTarget --> MSVCFlags
    LibTarget --> GccFlags
    LibTarget --> WindowsRC
```

Sources: [src/CMakeLists.txt:101-174](), [src/CMakeLists.txt:214-238]()

## Package Generation System

GTIRB generates multiple package formats for different distribution channels and package managers.

### Package Creation Pipeline

```mermaid
graph TB
    subgraph "Debian Packages (CPack)"
        LibPackage["libgtirb<br/>CPACK_GTIRB_PACKAGE=debian-lib<br/>Runtime library"]
        DevPackage["libgtirb-dev<br/>CPACK_GTIRB_PACKAGE=debian-dev<br/>Development headers"]
        DbgPackage["libgtirb-dbg<br/>CPACK_GTIRB_PACKAGE=debian-debug<br/>Debug symbols"]
    end
    
    subgraph "Python Packages"
        PythonWheel["gtirb-*.whl<br/>pip3 wheel --no-deps"]
        UnstableWheel["gtirb-unstable.whl<br/>master branch builds"]
    end
    
    subgraph "Conan Packages"
        ConanLinux["conan create<br/>Linux GCC 9/11"]
        ConanWindows["conan create<br/>Windows MSVC"]
        Conan32["conan create<br/>Windows 32-bit"]
    end
    
    subgraph "Java Packages"
        MavenJar["gtirb-*.jar<br/>Maven build"]
        MavenPom["pom.xml<br/>Maven Central metadata"]
    end
    
    subgraph "Package Dependencies"
        DebianDeps["libstdc++6, libc6<br/>libprotobuf17/23/32t64"]
        ConanDeps["boost/1.69.0<br/>protobuf/3.15.5"]
        PythonDeps["protobuf<br/>typing_extensions"]
    end
    
    LibPackage --> DebianDeps
    DevPackage --> LibPackage
    DbgPackage --> LibPackage
    
    ConanLinux --> ConanDeps
    ConanWindows --> ConanDeps
    Conan32 --> ConanDeps
    
    MavenJar --> MavenPom
```

Sources: [cpack-config.cmake:12-47](), [.ci/gitlab-ci.yml:306-330](), [.ci/gitlab-ci.yml:411-507](), [conanfile.py:94-180]()

### Deployment Targets

The build system deploys packages to multiple repositories:

| Package Type | Repository | Conditions |
|--------------|------------|------------|
| Debian | APT (public/internal) | `stable`/`unstable` components |
| Python | PyPI.org | `release-*` branches only |
| Python | Internal PyPI | `master` + `release-*` branches |
| Conan | GitLab Conan Registry | Archived channels |
| Java | Maven Central | All builds |
| Windows | File servers | `master` + `release-*` branches |

Sources: [.ci/gitlab-ci.yml:508-564](), [.ci/gitlab-ci.yml:711-796]()

### Version Management

Version information flows through the build system via multiple mechanisms:

```mermaid
graph LR
    subgraph "Version Sources"
        VersionTxt["version.txt<br/>VERSION_MAJOR 2<br/>VERSION_MINOR 1<br/>VERSION_PATCH 0<br/>VERSION_PROTOBUF 5"]
        GitBranch["Git Branch<br/>CI_COMMIT_REF_NAME"]
    end
    
    subgraph "CMake Variables" 
        CMakeVersion["GTIRB_*_VERSION<br/>CMAKE_MATCH_*"]
        ProjectVersion["PROJECT_VERSION<br/>GTIRB_VERSION"]
    end
    
    subgraph "Package Versions"
        CPackVersion["CPACK_PACKAGE_VERSION_*<br/>Debian packages"]
        ConanVersion["conanfile.get_gtirb_version()<br/>Conan packages"]
        PythonVersion["setup.py version<br/>Python packages"]
        JavaVersion["pom.xml version<br/>Java packages"]
    end
    
    subgraph "Branch-based Suffixes"
        DevSuffix[".dev suffix<br/>master branch"]
        StableSuffix["No suffix<br/>release-* branches"]
        SnapshotSuffix["-SNAPSHOT<br/>Java packages"]
    end
    
    VersionTxt --> CMakeVersion
    GitBranch --> CMakeVersion
    CMakeVersion --> ProjectVersion
    
    ProjectVersion --> CPackVersion
    VersionTxt --> ConanVersion
    GitBranch --> ConanVersion
    ProjectVersion --> PythonVersion
    ProjectVersion --> JavaVersion
    
    GitBranch --> DevSuffix
    GitBranch --> StableSuffix
    GitBranch --> SnapshotSuffix
```

Sources: [CMakeLists.txt:10-28](), [conanfile.py:9-32](), [.ci/gitlab-ci.yml:517-561]()

## Testing and Quality Assurance

The build system includes comprehensive testing at multiple levels to ensure package quality and cross-language compatibility.

### Test Categories

| Test Type | Purpose | Implementation |
|-----------|---------|----------------|
| Unit Tests | API functionality | Google Test (C++), unittest (Python), JUnit (Java) |
| Integration Tests | Cross-language interop | `test-interop.sh` |
| Package Tests | Installation validation | `test-install-*.sh` |
| Format Checks | Code style | `pre-commit` hooks |
| Coverage Tests | Code coverage | `gcovr`, `coverage.py` |

Sources: [.ci/gitlab-ci.yml:84-112](), [.ci/gitlab-ci.yml:331-410](), [.ci/gitlab-ci.yml:606-695]()

The build system represents a sophisticated example of multi-language, multi-platform CI/CD orchestration with comprehensive package generation and deployment automation.

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/adjust-coverage-paths.py](.ci/adjust-coverage-paths.py)
- [CMakeLists.txt](CMakeLists.txt)
- [include/gtirb/gtirb.hpp](include/gtirb/gtirb.hpp)
- [python/.coveragerc](python/.coveragerc)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/setup.py.in](python/setup.py.in)
- [python/version.py.in](python/version.py.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/TypedNodeTest.cpp](src/test/TypedNodeTest.cpp)

</details>



This document covers GTIRB's CMake build system configuration, including build options, multi-language API support, dependency management, and testing framework integration. The CMake system orchestrates building C++, Python, Common Lisp, and Java APIs with their respective testing frameworks.

For information about the CI/CD pipeline that uses this build system, see [CI/CD Pipeline](#4.2). For details about packaging and distribution, see [Packaging and Distribution](#4.3).

## Overview

GTIRB uses CMake as its primary build system to coordinate building multiple language APIs and their dependencies. The build system is structured hierarchically with the main configuration at the project root and specialized configurations for each API.

### CMake Project Structure

```mermaid
graph TB
    subgraph "Root Configuration"
        MainCMake["CMakeLists.txt<br/>Project Root"]
        VersionFile["version.txt<br/>Version Source"]
        MacrosFile["Macros.cmake<br/>Custom Functions"]
    end
    
    subgraph "API Configurations"
        CppCMake["src/CMakeLists.txt<br/>C++ API Build"]
        PyCMake["python/CMakeLists.txt<br/>Python API Build"]
        ClCMake["cl/CMakeLists.txt<br/>Common Lisp Build"]
        JavaCMake["java/CMakeLists.txt<br/>Java API Build"]
    end
    
    subgraph "Protocol Buffers"
        ProtoCMake["proto/CMakeLists.txt<br/>Proto Definitions"]
        ProtoFiles["*.proto files<br/>Schema Definitions"]
    end
    
    subgraph "Testing Frameworks"
        CppTests["src/test/CMakeLists.txt<br/>Google Test Setup"]
        TestBinaries["TestGTIRB + PrepTestGTIRB<br/>C++ Test Executables"]
        PythonTests["unittest + mypy<br/>Python Testing"]
        JavaTests["JUnit Integration<br/>Java Testing"]
    end
    
    MainCMake --> CppCMake
    MainCMake --> PyCMake
    MainCMake --> ClCMake
    MainCMake --> JavaCMake
    MainCMake --> ProtoCMake
    
    CppCMake --> CppTests
    ProtoCMake --> ProtoFiles
    VersionFile --> MainCMake
    MacrosFile --> MainCMake
```

Sources: [CMakeLists.txt:1-609](), [src/CMakeLists.txt:1-239](), [python/CMakeLists.txt:1-132](), [src/test/CMakeLists.txt:1-151]()

## Version Management and Project Setup

The CMake configuration begins by reading version information from a centralized `version.txt` file and establishing project-wide settings.

### Version Configuration Variables

```mermaid
graph LR
    VersionFile["version.txt"]
    
    subgraph "Extracted Variables"
        MajorVar["GTIRB_MAJOR_VERSION"]
        MinorVar["GTIRB_MINOR_VERSION"] 
        PatchVar["GTIRB_PATCH_VERSION"]
        ProtoVar["GTIRB_PROTOBUF_VERSION"]
    end
    
    subgraph "CMake Project Setup"
        ProjectCmd["project(GTIRB VERSION)"]
        PackageBranch["PACKAGE_BRANCH = master"]
    end
    
    VersionFile --> MajorVar
    VersionFile --> MinorVar
    VersionFile --> PatchVar
    VersionFile --> ProtoVar
    
    MajorVar --> ProjectCmd
    MinorVar --> ProjectCmd
    PatchVar --> ProjectCmd
```

The version extraction uses regex matching to parse version components from `version.txt` and sets corresponding CMake variables used throughout the build system.

Sources: [CMakeLists.txt:8-28]()

## Build Configuration Options

GTIRB provides extensive configuration options to control build behavior, API selection, and compilation settings.

### Core Build Options

| Option | Default | Purpose |
|--------|---------|---------|
| `GTIRB_ENABLE_TESTS` | ON | Enable building and running unit tests |
| `GTIRB_BUILD_SHARED_LIBS` | ON | Build shared libraries instead of static |
| `GTIRB_RUN_CLANG_TIDY` | ON | Enable clang-tidy static analysis |
| `ENABLE_CODE_COVERAGE` | OFF | Build with code coverage instrumentation |
| `GTIRB_STRIP_DEBUG_SYMBOLS` | OFF | Strip debug symbols and set build-id |

### API Selection Options

| Option | Default | Purpose |
|--------|---------|---------|
| `GTIRB_CXX_API` | ON | Whether C++ API is built |
| `GTIRB_PY_API` | ON | Whether Python API is built |  
| `GTIRB_CL_API` | ON | Whether Common Lisp API is built |
| `GTIRB_JAVA_API` | ON | Whether Java API is built |

The build system includes logic to automatically disable APIs when required dependencies are not found, providing graceful fallback behavior.

Sources: [CMakeLists.txt:57-111](), [CMakeLists.txt:113-202]()

## Multi-Language API Support

The CMake configuration detects and validates dependencies for each language API, automatically enabling or disabling APIs based on availability.

### Language API Detection Flow

```mermaid
flowchart TD
    Start["API Detection Start"]
    
    subgraph "C++ API Detection"
        CxxCheck["Check CMAKE_CXX_STANDARD=17"]
        GccCheck["Verify gcc >= 7.0.0"]
        CxxResult["Set CXX_API"]
    end
    
    subgraph "Python API Detection"
        PythonFind["gtirb_find_python()"]
        PythonVersion["Check Python >= 3.6"]
        PythonResult["Set PY_API"]
    end
    
    subgraph "Common Lisp Detection"
        LispFind["find_program(LISP sbcl)"]
        QuicklispCheck["Check QUICKLISP installation"]
        LispVersion["Verify SBCL >= 1.4.5"]
        LispResult["Set CL_API"]
    end
    
    subgraph "Java API Detection"
        JavaFind["find_package(Java 1.8.0)"]
        MavenFind["find_program(MVN mvn)"]
        JavaResult["Set JAVA_API"]
    end
    
    Start --> CxxCheck
    Start --> PythonFind
    Start --> LispFind
    Start --> JavaFind
    
    CxxCheck --> GccCheck --> CxxResult
    PythonFind --> PythonVersion --> PythonResult
    LispFind --> QuicklispCheck --> LispVersion --> LispResult
    JavaFind --> MavenFind --> JavaResult
```

Sources: [CMakeLists.txt:114-202]()

### Compiler-Specific Configuration

The build system applies different compiler flags and settings based on the detected compiler:

**MSVC Configuration:**
- Parallel compilation with `/MP` flag
- Security enhancements with `/sdl`
- Big object support with `/bigobj` for large template instantiations
- Specific warning suppressions for protobuf compatibility

**GCC/Clang Configuration:**
- Wall, Wextra, and Werror for strict warnings
- Position-independent code with `-fPIC`
- Generic CPU tuning with `-mtune=generic`

Sources: [CMakeLists.txt:256-330](), [src/CMakeLists.txt:20-31]()

## Testing Framework Integration

GTIRB integrates multiple testing frameworks for comprehensive validation across all language APIs.

### Testing Architecture

```mermaid
graph TB
    subgraph "C++ Testing (Google Test)"
        GTestDownload["googletest-download<br/>External Project"]
        GTestTargets["gtest + gtest_main<br/>CMake Targets"]
        TestGTIRB["TestGTIRB<br/>Main Test Executable"]
        PrepTestGTIRB["PrepTestGTIRB<br/>Setup Test Binary"]
        SchemaTest["testgtirb_schemac++<br/>Schema Registration Tests"]
        UtilsTest["testgtirb_deprecated_utils<br/>Deprecated API Tests"]
    end
    
    subgraph "Python Testing"
        Unittest["unittest discover<br/>Test Discovery"]
        MypyCheck["mypy gtirb<br/>Type Checking"]
        CoverageRun["coverage run<br/>Coverage Analysis"]
    end
    
    subgraph "Java Testing"
        JUnitDownload["JUnit Platform Console<br/>External Download"]
        JUnitStandalone["junit-platform-console-standalone-1.10.0.jar"]
    end
    
    subgraph "Test Execution"
        CTestMain["testgtirbc++<br/>Sequential C++ Tests"]
        PythonTestTarget["testgtirbpy<br/>Python Test Target"]
    end
    
    GTestDownload --> GTestTargets
    GTestTargets --> TestGTIRB
    GTestTargets --> PrepTestGTIRB
    GTestTargets --> SchemaTest
    GTestTargets --> UtilsTest
    
    TestGTIRB --> CTestMain
    PrepTestGTIRB --> CTestMain
    
    Unittest --> PythonTestTarget
    MypyCheck --> PythonTestTarget
    CoverageRun --> PythonTestTarget
    
    JUnitDownload --> JUnitStandalone
```

### Google Test Integration

The C++ testing uses an external project approach to download and build Google Test at configure time. This ensures consistent test framework availability across all platforms.

**Test Binary Architecture:**
- `TestGTIRB`: Main test executable containing comprehensive unit tests
- `PrepTestGTIRB`: Auxiliary binary for testing unregistered AuxData schemas  
- Sequential execution model where `PrepTestGTIRB` prepares test data for `TestGTIRB`

Sources: [CMakeLists.txt:357-399](), [src/test/CMakeLists.txt:96-103]()

### Python Testing Integration

Python testing combines multiple validation approaches:
- **unittest**: Standard Python unit testing framework
- **mypy**: Optional type checking when `protoc-gen-mypy` is available
- **coverage**: Code coverage analysis when `ENABLE_CODE_COVERAGE` is set

The CMake configuration automatically detects available tools and configures appropriate test commands.

Sources: [python/CMakeLists.txt:101-124]()

## Dependency Management

GTIRB's CMake configuration manages complex dependencies including Protocol Buffers, Boost libraries, and language-specific toolchains.

### Protocol Buffers Configuration

Protocol Buffers support varies by language API requirements:
- Common Lisp API requires protobuf >= 3.7.0
- Other APIs require protobuf >= 3.0.0
- Automatic detection of `protoc` compiler with fatal error if missing
- Version-specific compatibility flags for older protobuf versions

### Boost Library Integration

The C++ API requires Boost >= 1.68 with specific configuration:
- Suppression of outdated message warnings
- Compatibility between CMake's internal Boost support and Boost's native CMake support
- Normalization of target names between different Boost discovery methods

Sources: [CMakeLists.txt:422-448](), [CMakeLists.txt:334-352]()

## Build Targets and Installation

The CMake system defines comprehensive build targets for libraries, executables, and development tools.

### Primary Build Targets

| Target | Purpose | Dependencies |
|--------|---------|--------------|
| `gtirb` | Main C++ library | `gtirb_proto`, Boost, Protobuf |
| `gtirb_proto` | Protocol buffer definitions | protoc |
| `pygtirb` | Python package build | `py-proto` |
| `py-proto` | Python protobuf generation | protoc |
| `python-wheel` | Python wheel package | pygtirb |

### Installation Components

The build system organizes installation into logical components:
- `library`: Main gtirb library files
- `headers`: Public C++ header files  
- `cmake_config`: CMake configuration files for find_package
- `cmake_target`: CMake target exports
- `license`: License files (policy-dependent location)
- `debug-file`: Debug symbols (when strip option enabled)

Sources: [src/CMakeLists.txt:214-238](), [CMakeLists.txt:520-531](), [CMakeLists.txt:537-564]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/build.py](.ci/build.py)
- [.ci/gitlab-ci.yml](.ci/gitlab-ci.yml)
- [.flake8](.flake8)
- [conanfile.py](conanfile.py)
- [cpack-config.cmake](cpack-config.cmake)
- [python/tests/helpers.py](python/tests/helpers.py)

</details>



This document covers the GitLab CI/CD pipeline architecture for GTIRB, including build stages, package creation, testing workflows, and deployment orchestration. The pipeline manages multi-platform builds, multiple language APIs, and various package distribution formats.

For CMake build system configuration details, see [CMake Configuration](#4.1). For specific packaging formats and distribution mechanisms, see [Packaging and Distribution](#4.3).

## Pipeline Overview

The GTIRB CI/CD pipeline implements a comprehensive multi-stage workflow that builds, tests, packages, and deploys across multiple platforms and package managers. The pipeline is defined in [.ci/gitlab-ci.yml:16-26]() with ten distinct stages.

```mermaid
graph TD
    subgraph "Stage 1: build-images"
        BuildUbuntu20["build-ci-image-ubuntu20"]
        BuildUbuntu22["build-ci-image-ubuntu22"] 
        BuildUbuntu24["build-ci-image-ubuntu24"]
        BuildStatic["build-ci-image-static"]
    end
    
    subgraph "Stage 2: prebuild"
        CheckFormat["check-format"]
    end
    
    subgraph "Stage 3: build"
        BuildDocs["build-docs"]
        BuildGCC20["build-ubuntu20-gcc"]
        BuildGCC22["build-ubuntu22-gcc"]
        BuildGCC24["build-ubuntu24-gcc"]
        BuildDebug["build-ubuntu24-gcc-debug"]
        BuildClang["build-ubuntu24-clang-debug"]
        BuildStaticJob["build-static"]
        BuildJava["build-java"]
        BuildLisp["build-lisp"]
        BuildPy20["build-ubuntu20-python"]
        BuildPy24["build-ubuntu24-python"]
        Coverage["generate-coverage"]
    end
    
    subgraph "Stage 4: build-installers"
        PythonWheel["python-wheel"]
        PythonUnstable["python-wheel-unstable"]
        UbuntuPackages20["build-ubuntu20-packages"]
        UbuntuPackages22["build-ubuntu22-packages"]
        UbuntuPackages24["build-ubuntu24-packages"]
    end
    
    subgraph "Stage 5-7: test-*"
        TestCapstone["test-capstone-example"]
        TestInstall["test-default-install"]
        TestInterop["test-interop"]
        SetupApt["setup-*-test-apt-repo"]
        TestLibDev["test-*-libgtirb-dev"]
        TestLib["test-*-libgtirb"]
    end
    
    subgraph "Stage 8-10: deploy/upload"
        ConanDeploy["conan-linux-*"]
        ConanWindows["conan-windows-*"]
        PyPIExternal["external-pypi"]
        PyPIInternal["internal-pypi"]
        APTDeploy["apt-*-upload"]
        MavenUpload["maven-central-upload"]
        WindowsUpload["windows-upload-*"]
    end
    
    BuildUbuntu20 --> CheckFormat
    BuildUbuntu22 --> CheckFormat
    BuildUbuntu24 --> CheckFormat
    BuildStatic --> CheckFormat
    
    CheckFormat --> BuildGCC20
    CheckFormat --> BuildGCC22
    CheckFormat --> BuildGCC24
    CheckFormat --> BuildJava
    CheckFormat --> BuildPy24
    
    BuildGCC24 --> PythonWheel
    BuildGCC20 --> UbuntuPackages20
    BuildGCC22 --> UbuntuPackages22
    BuildGCC24 --> UbuntuPackages24
    
    PythonWheel --> TestInterop
    UbuntuPackages24 --> SetupApt
    SetupApt --> TestLibDev
    TestLibDev --> TestLib
    
    TestLib --> ConanDeploy
    TestLib --> PyPIExternal
    TestLib --> PyPIInternal
    TestLib --> APTDeploy
```

Sources: [.ci/gitlab-ci.yml:16-26](), [.ci/gitlab-ci.yml:31-59]()

## Build Image Management

The pipeline begins by building Docker images using Kaniko for consistent build environments across different Ubuntu versions and configurations.

```mermaid
graph LR
    subgraph "Docker Image Build Process"
        KanikoExecutor["gcr.io/kaniko-project/executor:debug"]
        
        subgraph "Build Configurations"
            Ubuntu20Config["Dockerfile.ubuntu20<br/>IMAGE_NAME: ubuntu20"]
            Ubuntu22Config["Dockerfile.ubuntu22<br/>IMAGE_NAME: ubuntu22"]
            Ubuntu24Config["Dockerfile.ubuntu24<br/>IMAGE_NAME: ubuntu24"]
            StaticConfig["Dockerfile.static<br/>IMAGE_NAME: static"]
        end
        
        subgraph "Registry Destinations"
            InternalRegistry["$DOCKER_REGISTRY/$CI_PROJECT_PATH/$IMAGE_NAME:$IMAGE_TAG"]
            LatestTag["$DOCKER_REGISTRY/$CI_PROJECT_PATH/$IMAGE_NAME:latest"]
            CacheRepo["$DOCKER_REGISTRY/$CI_PROJECT_PATH/$IMAGE_NAME/cache"]
        end
    end
    
    KanikoExecutor --> Ubuntu20Config
    KanikoExecutor --> Ubuntu22Config
    KanikoExecutor --> Ubuntu24Config
    KanikoExecutor --> StaticConfig
    
    Ubuntu20Config --> InternalRegistry
    Ubuntu22Config --> InternalRegistry
    Ubuntu24Config --> InternalRegistry
    StaticConfig --> InternalRegistry
    
    InternalRegistry --> LatestTag
    InternalRegistry --> CacheRepo
```

The build image process uses the `.build-ci-image` template defined in [.ci/gitlab-ci.yml:31-58](). Each image build job sets specific `DOCKERFILE_PATH` and `IMAGE_NAME` variables, with caching enabled through `--cache-repo` for performance optimization.

Sources: [.ci/gitlab-ci.yml:31-82](), [.ci/gitlab-ci.yml:60-82]()

## Build Matrix and Configurations

The build stage implements a comprehensive matrix of compiler versions, build types, and API configurations using the `.build-template` defined in [.ci/gitlab-ci.yml:134-162]().

| Job Name | Image | Compiler | Build Type | APIs Enabled | Package Policy |
|----------|-------|----------|------------|--------------|----------------|
| `build-ubuntu20-gcc` | ubuntu20 | g++ | RelWithDebInfo | CXX | unix |
| `build-ubuntu22-gcc` | ubuntu22 | g++ | RelWithDebInfo | CXX | unix |
| `build-ubuntu24-gcc` | ubuntu24 | g++ | RelWithDebInfo | CXX | unix |
| `build-ubuntu24-gcc-debug` | ubuntu24 | g++ | Debug | CXX | unix |
| `build-ubuntu24-clang-debug` | ubuntu24 | clang++ | Debug | CXX | unix |
| `build-static` | static | g++ | RelWithDebInfo | CXX | - |
| `build-java` | ubuntu24 | - | - | JAVA | - |
| `build-lisp` | ubuntu20 | - | - | CL | - |
| `build-ubuntu20-python` | ubuntu20 | - | - | PY | - |
| `build-ubuntu24-python` | ubuntu24 | - | - | PY | - |

The build configuration is controlled through CMake variables set in [.ci/gitlab-ci.yml:147-159](), including `GTIRB_CXX_API`, `GTIRB_PY_API`, `GTIRB_CL_API`, and `GTIRB_JAVA_API` flags.

Sources: [.ci/gitlab-ci.yml:134-243](), [.ci/gitlab-ci.yml:164-243]()

## Package Creation Workflow

The `build-installers` stage creates multiple package formats for different distribution channels and platforms.

```mermaid
graph TD
    subgraph "Python Packaging"
        BuildPy24["build-ubuntu24-python"]
        PythonWheel["python-wheel<br/>pip3 wheel --no-deps"]
        UnstableWheel["python-wheel-unstable<br/>gtirb-unstable-py3-none-any.whl"]
    end
    
    subgraph "Debian Packaging"
        BuildGCC20["build-ubuntu20-gcc"]
        BuildGCC22["build-ubuntu22-gcc"]
        BuildGCC24["build-ubuntu24-gcc"]
        
        DebPackages20["build-ubuntu20-packages<br/>cpack -G DEB"]
        DebPackages22["build-ubuntu22-packages<br/>cpack -G DEB"]
        DebPackages24["build-ubuntu24-packages<br/>cpack -G DEB"]
        
        LibPackage["CPACK_GTIRB_PACKAGE=debian-lib<br/>libgtirb"]
        DevPackage["CPACK_GTIRB_PACKAGE=debian-dev<br/>libgtirb-dev"]
        DbgPackage["CPACK_GTIRB_PACKAGE=debian-debug<br/>libgtirb-dbg"]
    end
    
    subgraph "Conan Packaging"
        ConanBuild[".ci/build.py<br/>conan create . $conan_ref"]
        ConanUpload["conan upload --all --remote gitlab"]
    end
    
    BuildPy24 --> PythonWheel
    PythonWheel --> UnstableWheel
    
    BuildGCC20 --> DebPackages20
    BuildGCC22 --> DebPackages22
    BuildGCC24 --> DebPackages24
    
    DebPackages20 --> LibPackage
    DebPackages20 --> DevPackage
    DebPackages20 --> DbgPackage
    
    ConanBuild --> ConanUpload
```

The Debian packaging process uses CPack configuration from [cpack-config.cmake:12-47]() to generate three package types: library (`libgtirb`), development (`libgtirb-dev`), and debug symbols (`libgtirb-dbg`).

Sources: [.ci/gitlab-ci.yml:306-330](), [.ci/gitlab-ci.yml:566-592](), [cpack-config.cmake:12-47]()

## Testing and Validation Pipeline

The pipeline implements comprehensive testing across multiple stages to validate package integrity and installation procedures.

```mermaid
graph TD
    subgraph "Package Installation Tests"
        TestDefaultInstall["test-default-install<br/>make install && test-install-all.sh"]
        TestStaticInstall["test-default-install-static<br/>test-install-static.sh"]
        TestDifferentPrefix["test-install-different-prefix<br/>CMAKE_INSTALL_PREFIX=/tmp/prefix"]
        TestDestdir["test-install-with-destdir<br/>DESTDIR=/tmp/destdir"]
    end
    
    subgraph "Debian Package Tests"
        SetupAptRepo["setup-*-test-apt-repo<br/>dpkg-scanpackages"]
        TestLibDev["test-*-libgtirb-dev<br/>apt install libgtirb-dev"]
        TestLib["test-*-libgtirb<br/>apt install libgtirb"]
        TestDbg["test-*-libgtirb-dbg<br/>debug symbols validation"]
    end
    
    subgraph "Integration Tests"
        TestCapstone["test-capstone-example<br/>libcapstone-dev integration"]
        TestInterop["test-interop<br/>Python-C++ interoperability"]
    end
    
    subgraph "Code Quality"
        CheckFormat["check-format<br/>pre-commit run --all-files"]
        Coverage["generate-coverage<br/>gcovr + coverage"]
        ReportCppCov["report-coverage-cpp"]
        ReportPyCov["report-coverage-py"]
    end
    
    CheckFormat --> TestDefaultInstall
    TestDefaultInstall --> SetupAptRepo
    SetupAptRepo --> TestLibDev
    TestLibDev --> TestLib
    
    Coverage --> ReportCppCov
    Coverage --> ReportPyCov
    
    TestInterop --> TestLib
```

The testing workflow uses shell scripts like `test-install-all.sh` and `test-install-static.sh` to validate installation procedures across different configurations. Coverage reporting uses `gcovr` for C++ code and Python's `coverage` module for Python code analysis.

Sources: [.ci/gitlab-ci.yml:331-410](), [.ci/gitlab-ci.yml:594-695](), [.ci/gitlab-ci.yml:271-296]()

## Deployment and Distribution Matrix

The final pipeline stages deploy packages to multiple repositories and distribution channels based on branch conditions and package types.

```mermaid
graph TD
    subgraph "Python Distribution"
        ExternalPyPI["external-pypi<br/>twine upload to PyPI<br/>release-* branches only"]
        InternalPyPI["internal-pypi<br/>repypi repository<br/>master + release-*"]
        UnstableWheel["python-wheel-unstable<br/>master branch only"]
    end
    
    subgraph "Conan Distribution"
        ConanLinuxGCC9["conan-linux-gcc9<br/>ubuntu20"]
        ConanLinuxGCC11["conan-linux-gcc11<br/>ubuntu22"]
        ConanWindows["conan-windows-*<br/>Debug + Release"]
        ConanRegistry["gitlab conan registry<br/>archived channels"]
    end
    
    subgraph "APT Distribution"
        APTPublicUnstable["apt-public-*-unstable<br/>master → unstable component"]
        APTPublicStable["apt-public-*-stable<br/>release-* → stable component"]
        APTInternalUnstable["apt-internal-*-unstable<br/>master → internal unstable"]
        APTInternalStable["apt-internal-*-stable<br/>release-* → internal stable"]
    end
    
    subgraph "Other Distribution"
        MavenCentral["maven-central-upload<br/>Java packages<br/>master + release-*"]
        WindowsPublic["windows-upload-public<br/>release-* + master"]
        WindowsInternal["windows-upload-internal<br/>release-* + master"]
    end
    
    ConanLinuxGCC9 --> ConanRegistry
    ConanLinuxGCC11 --> ConanRegistry
    ConanWindows --> ConanRegistry
    
    APTPublicUnstable --> APTPublicStable
    APTInternalUnstable --> APTInternalStable
```

Distribution is controlled by GitLab CI rules defined throughout [.ci/gitlab-ci.yml:512-795](). The `external-pypi` job only runs on `release-*` branches, while `internal-pypi` and unstable uploads run on both `master` and release branches.

Sources: [.ci/gitlab-ci.yml:508-563](), [.ci/gitlab-ci.yml:411-506](), [.ci/gitlab-ci.yml:711-795]()

## Pipeline Variables and Configuration

The pipeline uses several key variables and configuration patterns defined in [.ci/gitlab-ci.yml:1-15]():

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `IMAGE_TAG` | Docker image versioning | `$CI_COMMIT_REF_SLUG` |
| `EXTRA_INDEX_URL` | Private PyPI repository | GitLab package registry URL |
| `CONAN_VERSION` | Conan package manager version | `1.59` |
| `MAKE_JOBS` | Build parallelism limit | `8` |
| `PROJECT_ID` | GitLab project identifier | `$CI_PROJECT_ID` |
| `PIPELINE_ID` | CI pipeline identifier | `$CI_PIPELINE_ID` |

The Conan integration uses [conanfile.py:9-32]() for version detection and [.ci/build.py:15-34]() for automated building and uploading to the GitLab Conan registry.

Sources: [.ci/gitlab-ci.yml:1-15](), [conanfile.py:34-92](), [.ci/build.py:8-34]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/build.py](.ci/build.py)
- [.ci/gitlab-ci.yml](.ci/gitlab-ci.yml)
- [.flake8](.flake8)
- [AuxData.md](AuxData.md)
- [CHANGELOG.md](CHANGELOG.md)
- [conanfile.py](conanfile.py)
- [cpack-config.cmake](cpack-config.cmake)
- [include/gtirb/AuxDataSchema.hpp](include/gtirb/AuxDataSchema.hpp)
- [java/com/grammatech/gtirb/AuxDataSchemas.java](java/com/grammatech/gtirb/AuxDataSchemas.java)
- [java/com/grammatech/gtirb/auxdatacodec/ListCodec.java](java/com/grammatech/gtirb/auxdatacodec/ListCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/MapCodec.java](java/com/grammatech/gtirb/auxdatacodec/MapCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/SetCodec.java](java/com/grammatech/gtirb/auxdatacodec/SetCodec.java)
- [python/tests/helpers.py](python/tests/helpers.py)
- [version.txt](version.txt)

</details>



This document covers GTIRB's comprehensive packaging and distribution system, which creates packages in multiple formats for different platforms and languages, and distributes them to various repositories. The system supports C++, Python, Common Lisp, and Java APIs through a unified CI/CD pipeline that builds packages for Ubuntu, Windows, and static configurations.

For information about the build system configuration, see [CMake Configuration](#4.1). For details about the CI/CD pipeline stages, see [CI/CD Pipeline](#4.2).

## Package Format Matrix

GTIRB's packaging system creates multiple package types targeting different ecosystems and use cases:

| Package Format | Target Language | Platforms | Repositories |
|----------------|-----------------|-----------|--------------|
| Conan | C++ | Linux (Ubuntu 20/22), Windows | Internal GitLab Conan registry |
| Debian (DEB) | C++ | Ubuntu 20.04, 22.04, 24.04 | Public/Internal APT repositories |
| Python Wheels | Python | Platform-independent | PyPI (external), Internal PyPI |
| Java JAR/Maven | Java | Platform-independent | Maven Central |
| Windows ZIP | C++ | Windows (x64, x86) | Internal file servers |

**Package Creation Architecture**

```mermaid
flowchart TB
    subgraph "Build Matrix"
        U20["Ubuntu 20.04<br/>gcc/clang"]
        U22["Ubuntu 22.04<br/>gcc/clang"] 
        U24["Ubuntu 24.04<br/>gcc/clang"]
        Win["Windows<br/>MSVC"]
        Static["Static Build<br/>Alpine/gcc"]
    end
    
    subgraph "Package Creators"
        ConanPkg["conanfile.py<br/>Conan Packages"]
        CPack["cpack-config.cmake<br/>Debian Packages"]
        PythonWheel["setup.py<br/>Python Wheels"]
        MavenPom["pom.xml<br/>Maven JAR"]
        WinZip["Windows ZIP<br/>Manual Assembly"]
    end
    
    subgraph "Output Packages"
        ConanOut[".conan packages"]
        DebOut[".deb packages<br/>libgtirb, libgtirb-dev, libgtirb-dbg"]
        WheelOut[".whl files<br/>gtirb-*-py3-none-any.whl"]
        JarOut[".jar + pom.xml"]
        ZipOut[".zip archives<br/>gtirb-*.win10.x64.zip"]
    end
    
    U20 --> ConanPkg
    U22 --> ConanPkg
    U20 --> CPack
    U22 --> CPack 
    U24 --> CPack
    U24 --> PythonWheel
    U24 --> MavenPom
    Win --> WinZip
    
    ConanPkg --> ConanOut
    CPack --> DebOut
    PythonWheel --> WheelOut
    MavenPom --> JarOut
    WinZip --> ZipOut
```

Sources: [.ci/gitlab-ci.yml:1-809](), [conanfile.py:1-180](), [cpack-config.cmake:1-48]()

## CI/CD Pipeline Stages

The packaging system is orchestrated through a multi-stage GitLab CI pipeline defined in `.ci/gitlab-ci.yml`:

**Pipeline Stage Flow**

```mermaid
flowchart TD
    subgraph "Stage 1: Preparation"
        BuildImages["build-images<br/>Docker Image Creation"]
        Prebuild["prebuild<br/>Code Quality & Formatting"]
    end
    
    subgraph "Stage 2: Compilation"
        Build["build<br/>Multi-Platform Compilation"]
        BuildDocs["build-docs<br/>Documentation Generation"]
    end
    
    subgraph "Stage 3: Package Creation"
        BuildInstallers["build-installers<br/>Package Assembly"]
        PythonWheel["python-wheel<br/>Wheel Creation"]
        DebianPkg["build-ubuntu*-packages<br/>DEB Package Creation"]
    end
    
    subgraph "Stage 4: Testing"
        TestSetup["test-setup<br/>Repository Setup"]
        TestPackages1["test-packages1<br/>Installation Tests"]
        TestPackages2["test-packages2<br/>Runtime Tests"]
    end
    
    subgraph "Stage 5: Distribution"
        Deploy["deploy<br/>Conan & PyPI Upload"]
        DeployApt["deploy-apt<br/>APT Repository Upload"]
        Upload["upload<br/>File Server Upload"]
    end
    
    BuildImages --> Prebuild
    Prebuild --> Build
    Prebuild --> BuildDocs
    Build --> BuildInstallers
    Build --> PythonWheel
    Build --> DebianPkg
    BuildInstallers --> TestSetup
    PythonWheel --> TestSetup
    DebianPkg --> TestSetup
    TestSetup --> TestPackages1
    TestPackages1 --> TestPackages2
    TestPackages2 --> Deploy
    Deploy --> DeployApt
    DeployApt --> Upload
```

Sources: [.ci/gitlab-ci.yml:16-27](), [.ci/gitlab-ci.yml:134-163](), [.ci/gitlab-ci.yml:306-330]()

## Distribution Repositories

GTIRB packages are distributed to multiple repositories based on the branch and package type:

**Repository Distribution Matrix**

```mermaid
flowchart LR
    subgraph "Package Sources"
        Master["master branch<br/>Development Packages"]
        Release["release-* branch<br/>Stable Packages"]
    end
    
    subgraph "Conan Repositories"
        ConanInt["Internal GitLab<br/>Conan Registry"]
    end
    
    subgraph "Python Repositories"
        PyPIExt["External PyPI<br/>pypi.org"]
        PyPIInt["Internal PyPI<br/>GitLab Package Registry"]
    end
    
    subgraph "APT Repositories"
        APTPublic["Public APT<br/>apt.grammatech.com"]
        APTInternal["Internal APT<br/>Internal Registry"]
    end
    
    subgraph "Java Repositories"
        MavenCentral["Maven Central"]
    end
    
    subgraph "File Servers"
        FilePublic["Public File Server"]
        FileInternal["Internal File Server"]
    end
    
    Master --> ConanInt
    Release --> ConanInt
    Master --> PyPIInt
    Release --> PyPIExt
    Release --> PyPIInt
    Master --> APTPublic
    Release --> APTPublic
    Master --> APTInternal
    Release --> APTInternal
    Master --> MavenCentral
    Release --> MavenCentral
    Master --> FilePublic
    Release --> FilePublic
    Master --> FileInternal
    Release --> FileInternal
```

Sources: [.ci/gitlab-ci.yml:508-564](), [.ci/gitlab-ci.yml:717-756](), [.ci/gitlab-ci.yml:757-796]()

## Conan Package Configuration

The Conan packaging system is defined in `conanfile.py` and handles C++ library distribution:

**Conan Package Properties**

```mermaid
flowchart TB
    subgraph "Version Management"
        VersionTxt["version.txt<br/>VERSION_MAJOR 2<br/>VERSION_MINOR 3<br/>VERSION_PATCH 1"]
        BranchLogic["Branch Logic<br/>master -> 'dev'<br/>release-* -> stable"]
    end
    
    subgraph "Dependencies"
        Boost["boost/1.69.0"]
        Protobuf["protobuf/3.15.5"]
    end
    
    subgraph "Build Configuration"
        Settings["Settings<br/>os, build_type, compiler, arch"]
        Options["Options<br/>GTIRB_BUILD_SHARED_LIBS<br/>GTIRB_STRIP_DEBUG_SYMBOLS"]
    end
    
    subgraph "Conan Channels"
        MasterChannel["master -> 'master' channel"]
        ReleaseChannel["release-* -> 'stable' channel"]
        ArchivedChannels["Archived: master, stable"]
    end
    
    VersionTxt --> BranchLogic
    BranchLogic --> MasterChannel
    BranchLogic --> ReleaseChannel
    MasterChannel --> ArchivedChannels
    ReleaseChannel --> ArchivedChannels
    
    Boost --> Settings
    Protobuf --> Settings
    Settings --> Options
```

The `Properties` class in `conanfile.py` manages versioning and channel assignment:

- **Version Detection**: Reads from `version.txt` or uses branch-based versioning
- **Channel Mapping**: `branch_to_channel()` function maps Git branches to Conan channels
- **Archive Policy**: Only `master` and `stable` channels are archived in GitLab

Sources: [conanfile.py:9-32](), [conanfile.py:34-92](), [version.txt:1-5]()

## Debian Package Structure

The Debian packaging system creates three complementary packages using CPack:

**Debian Package Components**

```mermaid
flowchart TB
    subgraph "Package Types"
        LibPkg["libgtirb<br/>Runtime Library"]
        DevPkg["libgtirb-dev<br/>Development Headers"]
        DbgPkg["libgtirb-dbg<br/>Debug Symbols"]
    end
    
    subgraph "Components Mapping"
        LibComp["LIB_COMPONENTS<br/>library, license"]
        DevComp["DEV_COMPONENTS<br/>headers, proto_library<br/>cmake_config, cmake_target"]
        DbgComp["debug-file"]
    end
    
    subgraph "Platform Variants"
        Focal["focal (Ubuntu 20.04)<br/>libprotobuf17"]
        Jammy["jammy (Ubuntu 22.04)<br/>libprotobuf23"]
        Noble["noble (Ubuntu 24.04)<br/>libprotobuf32t64"]
    end
    
    LibPkg --> LibComp
    DevPkg --> DevComp
    DbgPkg --> DbgComp
    
    LibComp --> Focal
    LibComp --> Jammy
    LibComp --> Noble
```

The `cpack-config.cmake` file defines platform-specific dependencies:

- **Runtime Dependencies**: Platform-specific protobuf library versions
- **Development Dependencies**: Includes Boost and protobuf development packages
- **Debug Package**: Contains debug symbols with automatic dependency on runtime package

Sources: [cpack-config.cmake:8-47](), [.ci/gitlab-ci.yml:566-593]()

## Python Package Distribution

Python packaging follows a dual-channel strategy for development and release versions:

**Python Package Flow**

```mermaid
flowchart TB
    subgraph "Package Creation"
        Setup["setup.py.in<br/>Template Configuration"]
        CMakeConfig["CMake Python Configuration<br/>GTIRB_PY_API=ON"]
        WheelBuild["pip3 wheel --no-deps build/python<br/>Creates gtirb-*-py3-none-any.whl"]
    end
    
    subgraph "Version Strategy"
        MasterDev["master branch<br/>Creates .dev versions"]
        ReleaseBranch["release-* branches<br/>Creates stable versions"]
        UnstableWheel["python-wheel-unstable<br/>gtirb-unstable-py3-none-any.whl"]
    end
    
    subgraph "Distribution Targets"
        InternalPyPI["internal-pypi job<br/>GitLab Package Registry<br/>Both master & release-*"]
        ExternalPyPI["external-pypi job<br/>pypi.org<br/>Only release-* branches"]
        VersionValidation["Version Validation<br/>No .dev on external<br/>No duplicate versions"]
    end
    
    Setup --> CMakeConfig
    CMakeConfig --> WheelBuild
    WheelBuild --> MasterDev
    WheelBuild --> ReleaseBranch
    MasterDev --> UnstableWheel
    MasterDev --> InternalPyPI
    ReleaseBranch --> InternalPyPI
    ReleaseBranch --> ExternalPyPI
    InternalPyPI --> VersionValidation
    ExternalPyPI --> VersionValidation
```

Key validation rules enforced by the CI system:

- **Development Versions**: Only `.dev` versions can be uploaded from `master`
- **Version Ordering**: Master uploads must have version ≥ repository version
- **External Restrictions**: No `.dev` versions allowed on external PyPI
- **Duplicate Prevention**: Automatic cleanup of old packages on master uploads

Sources: [.ci/gitlab-ci.yml:306-330](), [.ci/gitlab-ci.yml:508-564](), [.ci/gitlab-ci.yml:318-329]()

## Package Testing and Validation

Each package type undergoes comprehensive testing before distribution:

**Package Testing Matrix**

```mermaid
flowchart TB
    subgraph "Debian Package Tests"
        DevTest["test-ubuntu*-libgtirb-dev<br/>Install dev package<br/>Compile test program"]
        RuntimeTest["test-ubuntu*-libgtirb<br/>Install runtime package<br/>Execute test program"]
        DebugTest["test-ubuntu*-libgtirb-dbg<br/>Verify debug symbols<br/>Check .debug files"]
    end
    
    subgraph "Python Package Tests"
        InteropTest["test-interop<br/>Cross-language compatibility<br/>C++ ↔ Python data exchange"]
        InstallTest["Install wheel<br/>Import gtirb module<br/>Basic functionality"]
    end
    
    subgraph "Installation Tests"
        DefaultInstall["test-default-install<br/>make install + test"]
        PrefixInstall["test-install-different-prefix<br/>/tmp/prefix installation"]
        DestdirInstall["test-install-with-destdir<br/>DESTDIR staging"]
        StaticInstall["test-default-install-static<br/>Static library linkage"]
    end
    
    subgraph "Repository Setup"
        AptRepo["setup-ubuntu*-test-apt-repo<br/>Local APT repository<br/>dpkg-scanpackages"]
    end
    
    AptRepo --> DevTest
    DevTest --> RuntimeTest
    DevTest --> DebugTest
    InteropTest --> InstallTest
```

The testing system verifies:

- **Package Installation**: Successful installation and dependency resolution
- **Compilation**: Ability to compile against installed headers
- **Runtime Execution**: Proper library loading and basic functionality
- **Debug Symbols**: Correct debug symbol installation and accessibility
- **Cross-Language Interoperability**: Data exchange between C++ and Python APIs

Sources: [.ci/gitlab-ci.yml:594-696](), [.ci/gitlab-ci.yml:402-410](), [.ci/gitlab-ci.yml:344-401]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/Dockerfile.ubuntu20](.ci/Dockerfile.ubuntu20)
- [.ci/Dockerfile.ubuntu22](.ci/Dockerfile.ubuntu22)
- [.ci/Dockerfile.ubuntu24](.ci/Dockerfile.ubuntu24)
- [.gitignore](.gitignore)
- [CMakeLists.googletest](CMakeLists.googletest)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [include/gtirb/version.h.in](include/gtirb/version.h.in)
- [python/requirements-dev.txt](python/requirements-dev.txt)

</details>



This document covers the Docker-based development environments, dependency management systems, and development tooling setup for GTIRB. It focuses on the containerized build environments and the tools required for local development across multiple programming languages.

For information about the overall CI/CD pipeline orchestration, see [CI/CD Pipeline](#4.2). For package creation and distribution details, see [Packaging and Distribution](#4.3).

## Docker Build Environments

GTIRB uses Docker containers to provide consistent, reproducible development environments across multiple Ubuntu LTS versions. The development environment supports multi-language development with C++, Python, Java, and Common Lisp APIs.

```mermaid
graph TB
    subgraph "Docker Images"
        Ubuntu20["ubuntu:20.04<br/>(.ci/Dockerfile.ubuntu20)"]
        Ubuntu22["ubuntu:22.04<br/>(.ci/Dockerfile.ubuntu22)"]
        Ubuntu24["ubuntu:24.04<br/>(.ci/Dockerfile.ubuntu24)"]
    end
    
    subgraph "Base System Dependencies"
        BuildTools["build-essential<br/>cmake<br/>autoconf<br/>libtool"]
        Compilers["clang<br/>clang-format<br/>gcc (via build-essential)"]
        Languages["python3<br/>default-jdk<br/>sbcl"]
        Protobuf["libprotobuf-dev<br/>libprotoc-dev<br/>protobuf-compiler"]
    end
    
    subgraph "Development Tools"
        VCS["git"]
        Editors["emacs-nox<br/>elpa-paredit<br/>slime"]
        Documentation["doxygen<br/>graphviz"]
        PackageManagers["maven<br/>python3-pip"]
    end
    
    subgraph "Python Virtual Environment"
        VirtualEnv["/opt/venv<br/>Python Virtual Environment"]
        DevRequirements["mypy==0.961<br/>mypy-protobuf==3.3.0<br/>pre-commit<br/>types-protobuf==3.20.4"]
    end
    
    Ubuntu20 --> BuildTools
    Ubuntu22 --> BuildTools
    Ubuntu24 --> BuildTools
    
    Ubuntu20 --> Compilers
    Ubuntu22 --> Compilers
    Ubuntu24 --> Compilers
    
    Ubuntu20 --> Languages
    Ubuntu22 --> Languages
    Ubuntu24 --> Languages
    
    Ubuntu20 --> Protobuf
    Ubuntu22 --> Protobuf
    Ubuntu24 --> Protobuf
    
    Ubuntu20 --> VCS
    Ubuntu22 --> VCS
    Ubuntu24 --> VCS
    
    Ubuntu20 --> Editors
    Ubuntu22 --> Editors
    Ubuntu24 --> Editors
    
    Ubuntu20 --> Documentation
    Ubuntu22 --> Documentation
    Ubuntu24 --> Documentation
    
    Ubuntu20 --> PackageManagers
    Ubuntu22 --> PackageManagers
    Ubuntu24 --> PackageManagers
    
    Languages --> VirtualEnv
    VirtualEnv --> DevRequirements
```

**Sources:** [.ci/Dockerfile.ubuntu20:1-50](), [.ci/Dockerfile.ubuntu22:1-41](), [.ci/Dockerfile.ubuntu24:1-45]()

### Ubuntu Version Support

The Docker environments support three Ubuntu LTS versions with platform-specific configurations:

| Ubuntu Version | Docker File | Special Considerations |
|----------------|-------------|------------------------|
| 20.04 LTS | `.ci/Dockerfile.ubuntu20` | Maven upgrade to 3.9.3 for bug fixes |
| 22.04 LTS | `.ci/Dockerfile.ubuntu22` | Standard configuration |
| 24.04 LTS | `.ci/Dockerfile.ubuntu24` | Explicit `libstdc++-14-dev` dependency |

The Ubuntu 20.04 environment includes a manual Maven installation to address illegal reflective access warnings in the default repository version [.ci/Dockerfile.ubuntu20:40-45](). The Ubuntu 24.04 environment requires explicit installation of `libstdc++-14-dev` due to a version mismatch with the clang package [.ci/Dockerfile.ubuntu24:26-29]().

**Sources:** [.ci/Dockerfile.ubuntu20:40-45](), [.ci/Dockerfile.ubuntu24:26-29]()

## Language Runtime Dependencies

The development environment provides comprehensive support for all GTIRB language APIs through carefully managed runtime dependencies.

```mermaid
graph LR
    subgraph "C++ Development"
        ClangCompiler["clang"]
        ClangFormat["clang-format"]
        CMakeBuild["cmake"]
        ProtobufDev["libprotobuf-dev<br/>libprotoc-dev"]
        BoostHeaders["libboost-dev"]
    end
    
    subgraph "Python Development"
        Python3Runtime["python3"]
        PipManager["python3-pip"]
        VirtualEnvTool["python3-venv"]
        PythonSetupTools["python3-setuptools"]
        MyPyChecker["mypy==0.961"]
        ProtobufTypes["mypy-protobuf==3.3.0<br/>types-protobuf==3.20.4"]
    end
    
    subgraph "Java Development"
        JavaJDK["default-jdk"]
        MavenBuild["maven (3.9.3)"]
    end
    
    subgraph "Common Lisp Development"
        SBCLRuntime["sbcl"]
        SlimeIDE["slime"]
        EmacsEditor["emacs-nox<br/>elpa-paredit"]
    end
    
    subgraph "Documentation System"
        DoxygenTool["doxygen"]
        GraphvizRenderer["graphviz"]
    end
    
    ClangCompiler --> CMakeBuild
    ProtobufDev --> ClangCompiler
    BoostHeaders --> ClangCompiler
    
    Python3Runtime --> VirtualEnvTool
    VirtualEnvTool --> PipManager
    PipManager --> MyPyChecker
    PipManager --> ProtobufTypes
    
    JavaJDK --> MavenBuild
    
    SBCLRuntime --> SlimeIDE
    SlimeIDE --> EmacsEditor
    
    DoxygenTool --> GraphvizRenderer
```

**Sources:** [.ci/Dockerfile.ubuntu20:8-38](), [python/requirements-dev.txt:1-5]()

### Python Virtual Environment Configuration

All Docker environments establish a Python virtual environment at `/opt/venv` with the `PATH` configured to prioritize virtual environment binaries [.ci/Dockerfile.ubuntu20:6-7](). The development dependencies are installed from `python/requirements-dev.txt` which includes:

- `mypy==0.961` for static type checking
- `mypy-protobuf==3.3.0` for Protocol Buffers type stubs
- `pre-commit` for automated code quality checks
- `types-protobuf==3.20.4` for Protocol Buffers type annotations

**Sources:** [.ci/Dockerfile.ubuntu20:6-7](), [.ci/Dockerfile.ubuntu20:47-49](), [python/requirements-dev.txt:1-5]()

## Development Tooling Setup

The development environment includes comprehensive tooling for code quality, testing, and documentation generation.

### Code Quality Tools

```mermaid
graph TB
    subgraph "Pre-commit Hook System"
        PreCommitConfig[".pre-commit-config.yaml"]
        PreCommitInstall["pre-commit install"]
        PreCommitRun["pre-commit run"]
    end
    
    subgraph "C++ Code Quality"
        ClangFormatConfig[".clang-format"]
        ClangFormatTool["clang-format"]
        CMakeFormatConfig[".cmake-format"]
        CMakeFormatTool["cmake-format"]
    end
    
    subgraph "Python Code Quality"
        BlackFormatter["black (79 char limit)"]
        Flake8Linter["flake8 (PEP8)"]
        MyPyChecker["mypy static typing"]
    end
    
    subgraph "Testing Framework"
        GoogleTestFramework["Google Test (C++)"]
        PythonUnittest["unittest (Python)"]
        TestPerformance["< 0.5s per test"]
    end
    
    PreCommitConfig --> ClangFormatTool
    PreCommitConfig --> BlackFormatter
    PreCommitConfig --> CMakeFormatTool
    PreCommitInstall --> PreCommitRun
    
    ClangFormatConfig --> ClangFormatTool
    CMakeFormatConfig --> CMakeFormatTool
    
    GoogleTestFramework --> TestPerformance
    PythonUnittest --> TestPerformance
```

**Sources:** [CONTRIBUTING.md:48-71](), [CONTRIBUTING.md:74-76](), [CONTRIBUTING.md:173-185]()

### External Dependency Management

GTIRB uses CMake's `ExternalProject` functionality to manage external dependencies like Google Test:

```mermaid
graph LR
    subgraph "External Project Configuration"
        GoogleTestCMake["CMakeLists.googletest"]
        ExternalProjectAdd["ExternalProject_add"]
        GitRepository["https://github.com/google/googletest.git"]
        GitTag["v1.15.2"]
    end
    
    subgraph "Build Directories"
        SourceDir["googletest-src/"]
        BinaryDir["googletest-build/"]
        DownloadDir["googletest-download/"]
    end
    
    subgraph "Ignored Artifacts"
        GitIgnoreEntries[".gitignore<br/>googletest-download/<br/>googletest-src/"]
    end
    
    GoogleTestCMake --> ExternalProjectAdd
    ExternalProjectAdd --> GitRepository
    GitRepository --> GitTag
    ExternalProjectAdd --> SourceDir
    ExternalProjectAdd --> BinaryDir
    ExternalProjectAdd --> DownloadDir
    
    SourceDir --> GitIgnoreEntries
    BinaryDir --> GitIgnoreEntries
    DownloadDir --> GitIgnoreEntries
```

**Sources:** [CMakeLists.googletest:1-17](), [.gitignore:20-22]()

The Google Test integration downloads version 1.15.2 from the official repository and configures it as an external project without executing build or install commands during the configure phase [CMakeLists.googletest:6-16]().

## Version Management

The development environment includes automated version management through CMake template processing:

```mermaid
graph LR
    subgraph "Version Source"
        VersionTxt["version.txt<br/>(repository root)"]
        SemanticVersion["X.Y.Z format<br/>(offset by one)"]
        ProtobufVersion["VERSION_PROTOBUF"]
    end
    
    subgraph "Template Processing"
        VersionTemplate["include/gtirb/version.h.in"]
        CMakeSubstitution["@PROJECT_VERSION_MAJOR@<br/>@PROJECT_VERSION_MINOR@<br/>@PROJECT_VERSION_PATCH@<br/>@GTIRB_PROTOBUF_VERSION@"]
    end
    
    subgraph "Generated Headers"
        VersionHeader["include/gtirb/version.h"]
        VersionMacros["GTIRB_MAJOR_VERSION<br/>GTIRB_MINOR_VERSION<br/>GTIRB_PATCH_VERSION<br/>GTIRB_VERSION_STRING<br/>GTIRB_PROTOBUF_VERSION"]
        GitIgnore[".gitignore<br/>/include/gtirb/version.h"]
    end
    
    VersionTxt --> SemanticVersion
    VersionTxt --> ProtobufVersion
    SemanticVersion --> CMakeSubstitution
    ProtobufVersion --> CMakeSubstitution
    
    VersionTemplate --> CMakeSubstitution
    CMakeSubstitution --> VersionHeader
    VersionHeader --> VersionMacros
    VersionHeader --> GitIgnore
```

**Sources:** [include/gtirb/version.h.in:19-48](), [.gitignore:28](), [CONTRIBUTING.md:25-39]()

The version system uses a semantic versioning scheme offset by one, where the major version increments rarely, the minor version increments for backwards-incompatible changes, and the patch version increments for new features [CONTRIBUTING.md:25-32]().

## Build Artifact Management

The development environment carefully manages build artifacts and temporary files through comprehensive `.gitignore` configurations:

| Artifact Category | Patterns | Purpose |
|------------------|----------|---------|
| CMake Build | `CMakeCache.txt`, `CMakeFiles/`, `build/` | CMake generated files |
| Compiled Code | `*.o`, `*.fasl`, `*.out` | Object files and executables |
| Documentation | `doc/html/`, `build-doc/` | Generated documentation |
| External Dependencies | `googletest-*/`, `gsl-*/` | Downloaded external projects |
| Language-Specific | `__pycache__/`, `.mypy_cache/`, `*.pc` | Python and pkg-config artifacts |
| IDE Files | `.vscode/` | Editor configurations |

**Sources:** [.gitignore:1-36]()

The artifact management ensures that only source code and configuration files are tracked in version control, while all generated content is excluded.

---

# Page: Serialization and Data Exchange

# Serialization and Data Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gtirb/SymbolicExpression.hpp](include/gtirb/SymbolicExpression.hpp)
- [proto/ByteInterval.proto](proto/ByteInterval.proto)
- [proto/CodeBlock.proto](proto/CodeBlock.proto)
- [proto/DataBlock.proto](proto/DataBlock.proto)
- [proto/SymbolicExpression.proto](proto/SymbolicExpression.proto)
- [python/gtirb/serialization.py](python/gtirb/serialization.py)
- [python/tests/test_node_from_uuid.py](python/tests/test_node_from_uuid.py)
- [python/tests/test_serialization.py](python/tests/test_serialization.py)
- [src/SymbolicExpression.cpp](src/SymbolicExpression.cpp)
- [src/test/SymbolicExpression.test.cpp](src/test/SymbolicExpression.test.cpp)

</details>



This document covers GTIRB's cross-language serialization mechanisms and data interchange patterns. GTIRB uses Protocol Buffers as the primary serialization format to enable data exchange between C++, Python, Common Lisp, and Java APIs. The Python API additionally provides a sophisticated codec architecture for type-safe serialization of auxiliary data.

For information about specific Protocol Buffers schemas and codec implementations, see [Protocol Buffers and Codecs](#5.1). For details about error handling patterns during serialization, see [Error Handling](#5.2).

## Cross-Language Serialization Architecture

GTIRB's serialization system operates at two levels: Protocol Buffers for core IR data structures, and language-specific codec systems for extensible auxiliary data. This design enables both strong cross-language compatibility and extensibility within individual language APIs.

```mermaid
graph TB
    subgraph "Python API"
        PyIR["IR (Python)"]
        PyModule["Module (Python)"]
        PyAuxData["AuxData (Python)"]
        PySerializer["Serialization"]
        PyCodecs["Codec Registry"]
    end
    
    subgraph "Protocol Buffers Layer"
        ProtoIR["IR.proto"]
        ProtoModule["Module.proto"]
        ProtoSymExpr["SymbolicExpression.proto"]
        ProtoBuf["Binary Protocol Buffer"]
    end
    
    subgraph "C++ API"
        CppIR["gtirb::IR"]
        CppModule["gtirb::Module"]  
        CppSymExpr["gtirb::SymbolicExpression"]
        CppContext["gtirb::Context"]
    end
    
    PyIR -->|"toProtobuf()"| ProtoIR
    PyModule -->|"toProtobuf()"| ProtoModule
    PyAuxData -->|"PySerializer.encode()"| ProtoBuf
    
    ProtoIR -->|"serialize()"| ProtoBuf
    ProtoModule -->|"serialize()"| ProtoBuf
    ProtoSymExpr -->|"serialize()"| ProtoBuf
    
    ProtoBuf -->|"parse()"| ProtoIR
    ProtoBuf -->|"parse()"| ProtoModule
    ProtoBuf -->|"PySerializer.decode()"| PyAuxData
    
    ProtoIR -->|"fromProtobuf()"| CppIR
    ProtoModule -->|"fromProtobuf()"| CppModule
    ProtoSymExpr -->|"fromProtobuf()"| CppSymExpr
    
    PyCodecs -.-> PySerializer
    CppContext -.-> CppIR
```

Sources: [python/gtirb/serialization.py:652-875](), [src/SymbolicExpression.cpp:69-127](), [proto/SymbolicExpression.proto:15-125]()

## Protocol Buffers Integration

Protocol Buffers serve as GTIRB's primary serialization format, providing schema-defined, versioned, cross-language data exchange. Each core GTIRB entity has a corresponding `.proto` definition that specifies its binary representation.

```mermaid
graph LR
    subgraph "Core GTIRB Entities"
        IRNode["gtirb::IR"]
        ModuleNode["gtirb::Module"]
        SymExpr["gtirb::SymbolicExpression"]
        ByteInt["gtirb::ByteInterval"]
    end
    
    subgraph "Protocol Buffer Schemas"
        IRProto["IR.proto"]
        ModuleProto["Module.proto"]  
        SymExprProto["SymbolicExpression.proto"]
        ByteIntProto["ByteInterval.proto"]
    end
    
    subgraph "Serialization Functions"
        ToProto["toProtobuf()"]
        FromProto["fromProtobuf()"]
        Serialize["SerializeToOstream()"]
        Parse["ParseFromIstream()"]
    end
    
    IRNode -->|"converts to"| IRProto
    ModuleNode -->|"converts to"| ModuleProto
    SymExpr -->|"converts to"| SymExprProto
    ByteInt -->|"converts to"| ByteIntProto
    
    IRProto --> ToProto
    ModuleProto --> ToProto
    SymExprProto --> ToProto
    ByteIntProto --> ToProto
    
    ToProto --> Serialize
    Parse --> FromProto
    
    FromProto --> IRNode
    FromProto --> ModuleNode
    FromProto --> SymExpr
    FromProto --> ByteInt
```

Sources: [proto/SymbolicExpression.proto:24-34](), [proto/ByteInterval.proto:31-39](), [src/SymbolicExpression.cpp:69-105]()

The Protocol Buffer definitions include support for complex nested structures. For example, `SymbolicExpression.proto` defines variant types for different symbolic expression forms:

| Proto Message | C++ Type | Purpose |
|---------------|----------|---------|
| `SymAddrConst` | `gtirb::SymAddrConst` | "Symbol + Offset" expressions |
| `SymAddrAddr` | `gtirb::SymAddrAddr` | "(Sym1 - Sym2) / Scale + Offset" expressions |
| `SymAttribute` | `gtirb::SymAttribute` | Relocation attribute flags |

## Python Codec Architecture

The Python API extends basic Protocol Buffer serialization with a sophisticated codec system for auxiliary data. The `Serialization` class manages a registry of type-specific codecs that provide type-safe encoding and decoding of complex data structures.

```mermaid
graph TB
    subgraph "Serialization Class"
        SerializationClass["Serialization"]
        CodecRegistry["codecs: Dict[str, Type[Codec]]"]
        ParseType["_parse_type()"]
        DecodeTree["_decode_tree()"]
        EncodeTree["_encode_tree()"]
    end
    
    subgraph "Built-in Codecs"
        StringCodec["StringCodec"]
        UUIDCodec["UUIDCodec"]
        MappingCodec["MappingCodec"]
        SequenceCodec["SequenceCodec"]
        VariantCodec["VariantCodec"]
        IntCodecs["Int64Codec, Uint32Codec, etc."]
    end
    
    subgraph "Type System"
        SubtypeTree["SubtypeTree"]
        TypeParser["Type Name Parser"]
        TypeHints["mapping<string,sequence<UUID>>"]
    end
    
    subgraph "Data Flow"
        RawBytes["Binary Data"]
        PythonObj["Python Objects"]
        TypeName["Type Name String"]
    end
    
    SerializationClass --> CodecRegistry
    SerializationClass --> ParseType
    SerializationClass --> DecodeTree
    SerializationClass --> EncodeTree
    
    CodecRegistry --> StringCodec
    CodecRegistry --> UUIDCodec
    CodecRegistry --> MappingCodec
    CodecRegistry --> SequenceCodec
    CodecRegistry --> VariantCodec
    CodecRegistry --> IntCodecs
    
    TypeName --> ParseType
    ParseType --> SubtypeTree
    SubtypeTree --> DecodeTree
    SubtypeTree --> EncodeTree
    
    RawBytes --> DecodeTree
    DecodeTree --> PythonObj
    PythonObj --> EncodeTree
    EncodeTree --> RawBytes
    
    DecodeTree -.-> CodecRegistry
    EncodeTree -.-> CodecRegistry
```

Sources: [python/gtirb/serialization.py:652-701](), [python/gtirb/serialization.py:702-875](), [python/gtirb/serialization.py:143-188]()

### Codec Registration and Type Parsing

The codec system uses string-based type names that are parsed into structured type trees. Each codec handles a specific type pattern and can recursively invoke other codecs for nested types:

| Codec Class | Type Name | Purpose |
|-------------|-----------|---------|
| `StringCodec` | `"string"` | UTF-8 encoded strings |
| `UUIDCodec` | `"UUID"` | UUIDs and Node references |
| `MappingCodec` | `"mapping<K,V>"` | Dictionary-like structures |
| `SequenceCodec` | `"sequence<T>"` | List-like structures |
| `VariantCodec` | `"variant<T1,T2,...>"` | Union types |

The `SubtypeTree` class represents parsed type names as a recursive structure that captures both the primary type and its generic parameters.

## Cross-Language UUID Resolution

A critical aspect of GTIRB's serialization is maintaining object identity across language boundaries through UUID-based references. The `UUIDCodec` demonstrates this pattern by attempting to resolve UUIDs to actual Node objects during deserialization.

```mermaid
sequenceDiagram
    participant PyObj as "Python Object"
    participant UUIDCodec as "UUIDCodec"
    participant BinaryStream as "Binary Stream"
    participant CacheFn as "get_by_uuid()"
    participant IRCache as "IR UUID Cache"
    
    Note over PyObj,IRCache: Encoding Process
    PyObj->>UUIDCodec: encode(Node/UUID)
    UUIDCodec->>BinaryStream: write(uuid.bytes)
    
    Note over PyObj,IRCache: Decoding Process  
    BinaryStream->>UUIDCodec: read(16 bytes)
    UUIDCodec->>UUIDCodec: UUID(bytes)
    UUIDCodec->>CacheFn: get_by_uuid(uuid)
    CacheFn->>IRCache: lookup(uuid)
    
    alt Node Found
        IRCache-->>CacheFn: return Node
        CacheFn-->>UUIDCodec: return Node
        UUIDCodec-->>PyObj: return Node
    else Node Not Found
        IRCache-->>CacheFn: return None
        CacheFn-->>UUIDCodec: return None
        UUIDCodec-->>PyObj: return raw UUID
    end
```

Sources: [python/gtirb/serialization.py:564-602](), [python/tests/test_serialization.py:91-157](), [python/tests/test_node_from_uuid.py:13-86]()

## Error Handling and Graceful Degradation

The serialization system includes robust error handling that enables graceful degradation when encountering unknown data types. The `UnknownData` class preserves binary data that cannot be decoded, allowing it to be re-encoded without loss.

When the decoder encounters an unknown codec name, it catches the `UnknownCodecError` and returns the entire binary blob as `UnknownData`. During encoding, `UnknownData` instances are written directly to the output stream without interpretation.

Sources: [python/gtirb/serialization.py:645-651](), [python/gtirb/serialization.py:849-852](), [python/gtirb/serialization.py:863-867]()

---

# Page: Protocol Buffers and Codecs

# Protocol Buffers and Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/gtirb/serialization.py](python/gtirb/serialization.py)
- [python/tests/test_node_from_uuid.py](python/tests/test_node_from_uuid.py)
- [python/tests/test_serialization.py](python/tests/test_serialization.py)

</details>



This document covers GTIRB's codec architecture for type-safe serialization and cross-language data exchange. The codec system provides a framework for encoding and decoding complex data structures to binary format, enabling interoperability between GTIRB's multiple language APIs (C++, Python, Common Lisp, Java) through Protocol Buffer serialization.

For information about AuxData extensibility mechanisms, see [AuxData System](#2.6). For error handling patterns across GTIRB, see [Error Handling](#5.2).

## Codec Architecture Overview

GTIRB's serialization system implements a codec-based architecture where each data type has a dedicated encoder/decoder pair. The system supports complex nested types through a type parsing mechanism that handles generic containers like `mapping<string,sequence<UUID>>`.

**Codec Architecture and Type System**
```mermaid
graph TB
    subgraph "Core Serialization System"
        Serialization["Serialization<br/>Central Orchestrator"]
        SubtypeTree["SubtypeTree<br/>Parsed Type Representation"]
        TypeParser["_parse_type()<br/>Type String Parser"]
    end
    
    subgraph "Base Codec Infrastructure"
        BaseCodec["Codec<br/>Abstract Base Class"]
        EncodeMethod["encode()<br/>Object → BinaryIO"]
        DecodeMethod["decode()<br/>BinaryIO → Object"]
    end
    
    subgraph "Container Codecs"
        MappingCodec["MappingCodec<br/>dict serialization"]
        SequenceCodec["SequenceCodec<br/>list serialization"]
        SetCodec["SetCodec<br/>set serialization"]
        TupleCodec["TupleCodec<br/>tuple serialization"]
        VariantCodec["VariantCodec<br/>union type support"]
    end
    
    subgraph "Primitive Codecs"
        StringCodec["StringCodec<br/>UTF-8 strings"]
        BoolCodec["BoolCodec<br/>boolean values"]
        UUIDCodec["UUIDCodec<br/>UUID/Node references"]
        OffsetCodec["OffsetCodec<br/>UUID + displacement"]
    end
    
    subgraph "Numeric Codecs"
        IntegerCodec["IntegerCodec<br/>Base integer class"]
        Uint64Codec["Uint64Codec"]
        Int64Codec["Int64Codec"]
        FloatCodec["FloatCodec<br/>Base float class"]
        Float32Codec["Float32Codec"]
        Float64Codec["Float64Codec"]
    end
    
    Serialization --> TypeParser
    TypeParser --> SubtypeTree
    Serialization --> BaseCodec
    BaseCodec --> EncodeMethod
    BaseCodec --> DecodeMethod
    
    BaseCodec <|-- MappingCodec
    BaseCodec <|-- SequenceCodec
    BaseCodec <|-- SetCodec
    BaseCodec <|-- TupleCodec
    BaseCodec <|-- VariantCodec
    BaseCodec <|-- StringCodec
    BaseCodec <|-- BoolCodec
    BaseCodec <|-- UUIDCodec
    BaseCodec <|-- OffsetCodec
    BaseCodec <|-- IntegerCodec
    BaseCodec <|-- FloatCodec
    
    IntegerCodec <|-- Uint64Codec
    IntegerCodec <|-- Int64Codec
    FloatCodec <|-- Float32Codec
    FloatCodec <|-- Float64Codec
```

Sources: [python/gtirb/serialization.py:100-141](), [python/gtirb/serialization.py:652-701]()

## Type System and Parsing

The serialization system uses a sophisticated type parsing mechanism that converts string-based type specifications into structured `SubtypeTree` objects. This enables support for complex nested generic types.

**Type Parsing and SubtypeTree Structure**
```mermaid
graph TB
    subgraph "Type String Examples"
        Simple["'string'"]
        Generic["'sequence&lt;UUID&gt;'"]
        Nested["'mapping&lt;string,set&lt;UUID&gt;&gt;'"]
        Complex["'variant&lt;string,int64_t,mapping&lt;string,sequence&lt;UUID&gt;&gt;&gt;'"]
    end
    
    subgraph "Parsing Process"
        TypeString["Type String Input"]
        Tokenizer["findall() Tokenizer<br/>Splits on &lt;,&gt;,"]
        Parser["parse() Recursive Parser<br/>Handles nested brackets"]
        SubtypeTree["SubtypeTree(name, subtypes)"]
    end
    
    subgraph "SubtypeTree Structure"
        Name["name: str<br/>Base type identifier"]
        Subtypes["subtypes: Sequence[SubtypeTree]<br/>Nested type parameters"]
        Examples["Examples:<br/>('string', ())<br/>('sequence', (('UUID', ()),))<br/>('mapping', (('string', ()), ('set', (('UUID', ()),)))"]
    end
    
    Simple --> TypeString
    Generic --> TypeString
    Nested --> TypeString
    Complex --> TypeString
    
    TypeString --> Tokenizer
    Tokenizer --> Parser
    Parser --> SubtypeTree
    
    SubtypeTree --> Name
    SubtypeTree --> Subtypes
    SubtypeTree --> Examples
```

The `SubtypeTree` class represents parsed type information as a recursive structure where each node contains a type name and a sequence of child subtypes. This structure drives the codec selection and recursive encoding/decoding process.

Sources: [python/gtirb/serialization.py:57-84](), [python/gtirb/serialization.py:742-822]()

## Built-in Codec Types

GTIRB provides a comprehensive set of built-in codecs organized into several categories:

| Codec Category | Codec Classes | Supported Types |
|----------------|---------------|-----------------|
| **Primitive** | `StringCodec`, `BoolCodec` | UTF-8 strings, boolean values |
| **Integer** | `Uint64Codec`, `Uint32Codec`, `Uint16Codec`, `Uint8Codec`, `Int64Codec`, `Int32Codec`, `Int16Codec`, `Int8Codec` | Signed/unsigned integers of various sizes |
| **Floating Point** | `Float32Codec`, `Float64Codec` | IEEE 754 single/double precision floats |
| **Container** | `MappingCodec`, `SequenceCodec`, `SetCodec`, `TupleCodec` | dict, list, set, tuple collections |
| **GTIRB-Specific** | `UUIDCodec`, `OffsetCodec`, `VariantCodec` | Node references, address offsets, union types |

### Specialized GTIRB Codecs

#### UUIDCodec
The `UUIDCodec` handles both raw UUIDs and Node references, automatically resolving UUIDs to Node objects when a cache lookup function is provided:

```python
# During decoding, UUIDs are resolved to Node objects if available
uuid = UUID(bytes=raw_bytes.read(16))
existing_node = None if get_by_uuid is None else get_by_uuid(uuid)
return uuid if existing_node is None else existing_node
```

#### OffsetCodec
The `OffsetCodec` serializes `gtirb.Offset` objects which represent a UUID reference plus a byte displacement:

```python
# Encodes UUID + 64-bit displacement
UUIDCodec.encode(out, val.element_id)
Uint64Codec.encode(out, val.displacement)
```

#### VariantCodec
The `VariantCodec` implements union types by storing an index indicating which variant member is active, followed by the encoded value:

```python
# Encodes: 8-byte index + encoded value of selected type
out.write(variant.index.to_bytes(8, byteorder="little"))
serialization._encode_tree(out, variant.val, subtypes[variant.index])
```

Sources: [python/gtirb/serialization.py:564-602](), [python/gtirb/serialization.py:190-224](), [python/gtirb/serialization.py:604-643]()

## Serialization Orchestration

The `Serialization` class serves as the central orchestrator, maintaining a registry of codec classes and providing the main `encode` and `decode` methods. It handles recursive type parsing and codec dispatching.

**Serialization Process Flow**
```mermaid
flowchart TD
    subgraph "Encoding Process"
        EncodeStart["encode(out, val, type_name)"]
        ParseEncodeType["_parse_type(type_name)"]
        EncodeTree["_encode_tree(out, val, type_tree)"]
        LookupEncodeCodec["codecs[type_tree.name]"]
        CallEncodeCodec["codec.encode(...)"]
    end
    
    subgraph "Decoding Process"
        DecodeStart["decode(raw_bytes, type_name, get_by_uuid)"]
        ParseDecodeType["_parse_type(type_name)"]
        DecodeTree["_decode_tree(raw_bytes, type_tree, get_by_uuid)"]
        LookupDecodeCodec["codecs[type_tree.name]"]
        CallDecodeCodec["codec.decode(...)"]
    end
    
    subgraph "Codec Registry"
        CodecsDict["codecs: Dict[str, Type[Codec]]<br/>'string' → StringCodec<br/>'mapping' → MappingCodec<br/>'UUID' → UUIDCodec<br/>etc."]
    end
    
    EncodeStart --> ParseEncodeType
    ParseEncodeType --> EncodeTree
    EncodeTree --> LookupEncodeCodec
    LookupEncodeCodec --> CallEncodeCodec
    
    DecodeStart --> ParseDecodeType
    ParseDecodeType --> DecodeTree
    DecodeTree --> LookupDecodeCodec
    LookupDecodeCodec --> CallDecodeCodec
    
    LookupEncodeCodec -.-> CodecsDict
    LookupDecodeCodec -.-> CodecsDict
```

The `Serialization` class maintains a `codecs` dictionary mapping type names to codec classes. This registry can be extended at runtime to support custom types:

```python
# Built-in codec registration
self.codecs: Dict[str, Type[Codec]] = {
    "string": StringCodec,
    "mapping": MappingCodec,
    "UUID": UUIDCodec,
    "uint64_t": Uint64Codec,
    # ... additional codecs
}
```

Sources: [python/gtirb/serialization.py:674-701](), [python/gtirb/serialization.py:824-875]()

## Error Handling and Robustness

The codec system implements a comprehensive error handling strategy with specialized exception types and graceful degradation for unknown codecs.

### Exception Hierarchy

| Exception Type | Purpose | Usage |
|----------------|---------|-------|
| `CodecError` | Base exception for all codec-related errors | Catch-all for codec issues |
| `DecodeError` | Errors during deserialization | Invalid binary data, type mismatches |
| `EncodeError` | Errors during serialization | Unsupported object types |
| `TypeNameError` | Malformed type specifications | Invalid syntax in type strings |
| `UnknownCodecError` | Unknown codec encountered | Missing codec registration |

### Unknown Codec Handling

The system provides graceful degradation when encountering unknown codecs by using the `UnknownData` class:

```python
# During decode: if codec is unknown, return raw bytes
try:
    return self._decode_tree(io.BytesIO(all_bytes), parse_tree, get_by_uuid)
except UnknownCodecError:
    # Return a blob of bytes for unknown codecs
    return UnknownData(all_bytes)

# During encode: if data is UnknownData, write raw bytes
if isinstance(val, UnknownData):
    out.write(val)
    return
```

This approach ensures that GTIRB files can be processed even when they contain data types not supported by the current codec registry.

Sources: [python/gtirb/serialization.py:27-56](), [python/gtirb/serialization.py:645-651](), [python/gtirb/serialization.py:849-852]()

## Cross-Language Compatibility

The codec system is designed to support cross-language interoperability through Protocol Buffers. While the Python implementation provides the most comprehensive codec system, the binary format produced is compatible with other GTIRB language bindings.

### Binary Format Standardization

All codecs use consistent binary representations:
- **Little-endian byte order** for all multi-byte values
- **Length-prefixed strings** using UTF-8 encoding  
- **Fixed-size integers** (8, 16, 32, 64 bits) with explicit signedness
- **IEEE 754 floating point** representation
- **Container length prefixes** using 64-bit unsigned integers

### UUID-Based Cross-References

The `UUIDCodec` enables cross-language object references by serializing 128-bit UUIDs that can be resolved to objects in any language binding:

```python
# Serializes the same 16-byte UUID representation across all languages
if isinstance(val, Node):
    out.write(val.uuid.bytes)  # Always 16 bytes
elif isinstance(val, UUID):
    out.write(val.bytes)       # Always 16 bytes
```

This ensures that references between GTIRB objects remain valid regardless of which language API created or loaded the data.

Sources: [python/gtirb/serialization.py:564-602](), [python/gtirb/serialization.py:425-428](), [python/gtirb/serialization.py:531-533]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gtirb/ErrorOr.hpp](include/gtirb/ErrorOr.hpp)
- [python/gtirb/serialization.py](python/gtirb/serialization.py)
- [python/tests/test_node_from_uuid.py](python/tests/test_node_from_uuid.py)
- [python/tests/test_serialization.py](python/tests/test_serialization.py)
- [src/ErrorOr.cpp](src/ErrorOr.cpp)

</details>



This document covers GTIRB's error handling mechanisms across all language APIs. GTIRB employs different error handling strategies depending on the language: the C++ API uses an `ErrorOr<T>` template for type-safe error propagation, while Python uses exception-based handling with a comprehensive hierarchy for serialization errors.

For information about serialization mechanisms themselves, see [Protocol Buffers and Codecs](#5.1).

## C++ ErrorOr Template System

GTIRB's C++ API centers around the `ErrorOr<T>` template class, which provides a type-safe alternative to exceptions or null pointer returns. This template represents either a successful result of type `T` or error information.

### ErrorOr Structure and Usage

```mermaid
classDiagram
    class ErrorOr~T~ {
        -bool HasError
        -union storage
        +ErrorOr(error_code, string)
        +ErrorOr(ErrorInfo)
        +ErrorOr(T value)
        +bool operator bool()
        +T* operator->()
        +T& operator*()
        +T& get()
        +ErrorInfo getError()
    }
    
    class ErrorInfo {
        +std::error_code ErrorCode
        +std::string Msg
        +string message()
    }
    
    ErrorOr~T~ --> ErrorInfo : "contains when HasError=true"
    ErrorOr~T~ --> T : "contains when HasError=false"
```

The `ErrorOr<T>` template uses a discriminated union to store either the successful value or error information. Key operations include:

- **Construction**: Can be constructed from error codes, `ErrorInfo` objects, or success values
- **Boolean conversion**: Returns `true` if the operation succeeded
- **Dereference operators**: Provide access to the contained value (undefined behavior if error exists)
- **Error retrieval**: `getError()` returns the `ErrorInfo` if an error occurred

**Sources**: [include/gtirb/ErrorOr.hpp:81-271](), [src/ErrorOr.cpp:4-12]()

### ErrorInfo Details

The `ErrorInfo` struct combines a standard `std::error_code` with an optional descriptive message. This provides both machine-readable error classification and human-readable details for debugging.

**Sources**: [include/gtirb/ErrorOr.hpp:34-50](), [src/ErrorOr.cpp:6-10]()

## Python Exception Hierarchy

The Python API uses a structured exception hierarchy, primarily focused around serialization operations where most complex error conditions arise.

### Serialization Exception Structure

```mermaid
classDiagram
    class CodecError {
        <<exception>>
        +Base class for codec exceptions
    }
    
    class DecodeError {
        <<exception>>
        +An exception during decoding
    }
    
    class EncodeError {
        <<exception>>
        +An exception during encoding
    }
    
    class TypeNameError {
        <<exception>>
        +string hint
        +__init__(hint: str)
        +A type name is malformed
    }
    
    class UnknownCodecError {
        <<exception>>
        +string name
        +__init__(name: str) 
        +An unknown codec name is encountered
    }
    
    CodecError <|-- DecodeError
    CodecError <|-- EncodeError
    EncodeError <|-- TypeNameError
    CodecError <|-- UnknownCodecError
```

**Sources**: [python/gtirb/serialization.py:27-55]()

### Error Recovery Mechanisms

The serialization system implements graceful degradation when encountering unknown or malformed data:

| Error Type | Recovery Strategy | Result |
|------------|------------------|---------|
| `UnknownCodecError` | Fall back to `UnknownData` blob | Preserves raw bytes for round-trip |
| `TypeNameError` | Propagate exception | Fails fast on malformed type specifications |
| `DecodeError`/`EncodeError` | Propagate exception | Fails fast on data corruption |

**Sources**: [python/gtirb/serialization.py:645-875]()

## Error Propagation Patterns

### C++ Pattern: ErrorOr Chaining

```cpp
ErrorOr<Buffer> getBuffer();

auto buffer = getBuffer();
if (error_code ec = buffer.getError())
    return ec;
buffer->write("data");
```

The `ErrorOr<T>` template encourages explicit error checking at each operation. The boolean conversion operator and `getError()` method provide clean error propagation without exceptions.

**Sources**: [include/gtirb/ErrorOr.hpp:60-68]()

### Python Pattern: Exception Handling with Fallbacks

The Python serialization system demonstrates sophisticated error recovery:

```mermaid
flowchart TD
    A["Serialization._decode_tree()"] --> B["Look up codec by name"]
    B --> C{"Codec exists?"}
    C -->|Yes| D["codec.decode()"]
    C -->|No| E["raise UnknownCodecError"]
    E --> F["Catch in decode()"]
    F --> G["Return UnknownData(raw_bytes)"]
    D --> H{"Decode successful?"}
    H -->|Yes| I["Return decoded object"]
    H -->|No| J["Propagate DecodeError"]
```

**Sources**: [python/gtirb/serialization.py:702-723](), [python/gtirb/serialization.py:824-852]()

## Codec-Specific Error Handling

Individual codecs implement type-specific validation and error reporting:

### Type Validation Patterns

| Codec | Validation | Error Type |
|-------|-----------|------------|
| `MappingCodec` | Subtype count validation | `DecodeError`/`EncodeError` |
| `SequenceCodec` | Single subtype requirement | `DecodeError`/`EncodeError` |
| `IntegerCodec` | No subtypes allowed | `DecodeError`/`EncodeError` |
| `UUIDCodec` | Node vs UUID type checking | `EncodeError` |

**Sources**: [python/gtirb/serialization.py:143-602]()

### UUID Lookup Error Handling

The UUID codec demonstrates graceful fallback when node lookups fail:

1. Attempt to resolve UUID to existing node via `get_by_uuid`
2. If node found, return the node object
3. If not found, return raw `UUID` object
4. Never fails - always returns valid result

**Sources**: [python/gtirb/serialization.py:564-602](), [python/tests/test_serialization.py:91-158]()

## Testing Error Conditions

The test suite extensively validates error handling behavior:

### Unknown Codec Testing

```python
def test_unknown_codec(self):
    serializer = gtirb.serialization.Serialization()
    blob = serializer.decode(b"abcd", "foobar")  # Unknown codec
    self.assertIsInstance(blob, gtirb.serialization.UnknownData)
    # Round-trip preservation
    ostream = io.BytesIO()
    serializer.encode(ostream, blob, "foobar")
    self.assertEqual(ostream.getvalue(), b"abcd")
```

This demonstrates the system's ability to preserve unknown data through serialization round-trips without loss.

**Sources**: [python/tests/test_serialization.py:60-67](), [python/tests/test_serialization.py:69-90]()

### Node Lookup Error Testing

The `get_by_uuid` mechanism handles missing nodes gracefully by returning `None`:

```python
def test_get_by_uuid_failed(self):
    bad_id = uuid.uuid4()
    node = gtirb.IR().get_by_uuid(bad_id)
    self.assertIsNone(node)  # No exception thrown
```

**Sources**: [python/tests/test_node_from_uuid.py:8-11]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AuxData.md](AuxData.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [include/gtirb/AuxDataSchema.hpp](include/gtirb/AuxDataSchema.hpp)
- [include/gtirb/version.h.in](include/gtirb/version.h.in)
- [java/com/grammatech/gtirb/AuxDataSchemas.java](java/com/grammatech/gtirb/AuxDataSchemas.java)
- [java/com/grammatech/gtirb/auxdatacodec/ListCodec.java](java/com/grammatech/gtirb/auxdatacodec/ListCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/MapCodec.java](java/com/grammatech/gtirb/auxdatacodec/MapCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/SetCodec.java](java/com/grammatech/gtirb/auxdatacodec/SetCodec.java)
- [version.txt](version.txt)

</details>



This document covers guidelines, workflows, and technical requirements for contributing to the GTIRB project. It focuses on development processes, code standards, testing requirements, and version management procedures that ensure code quality and compatibility across the multi-language GTIRB ecosystem.

For information about the overall build system architecture and CI/CD pipeline, see [Build System and CI/CD](#4). For details about individual language APIs and their specific patterns, see [Language APIs](#3).

## Contributing Workflow

The GTIRB project follows a structured contribution process that integrates with automated validation and testing systems.

### Contribution Process Flow

```mermaid
graph TD
    Dev["Developer"]
    CLA["CLA Signed"]
    Fork["Fork Repository"]
    PreCommit["pre-commit Hooks"]
    LocalTest["Local Testing"]
    PR["Pull Request"]
    CI["CI/CD Pipeline"]
    CodeReview["Code Review"]
    Merge["Merge to Main"]

    Dev --> CLA
    CLA --> Fork
    Fork --> PreCommit
    PreCommit --> LocalTest
    LocalTest --> PR
    PR --> CI
    CI --> CodeReview
    CodeReview --> Merge

    PreCommit --> ClangFormat["clang-format"]
    PreCommit --> CMakeFormat["cmake-format"]
    PreCommit --> Black["Black (Python)"]
    PreCommit --> Flake8["flake8 (PEP8)"]

    CI --> BuildImages["build-images"]
    CI --> Prebuild["prebuild"]
    CI --> Build["build"]
    CI --> TestSetup["test-setup"]
    CI --> TestPackages["test-packages"]
```

**Contributor License Agreement**: All contributors must complete the GrammaTech CLA located at [GrammaTech-CLA-GTIRB.pdf](). The completed form should be emailed to `CLA@GrammaTech.com`. Contributors retain copyright but grant GrammaTech unlimited license to their work.

**Pre-commit Integration**: The project uses `pre-commit` for automated code formatting and validation. Install with `pip3 install pre-commit` and run `pre-commit install` in the repository root to enable automatic formatting on each commit.

Sources: [CONTRIBUTING.md:1-71](), [.ci/gitlab-ci.yml]()

## Code Requirements by Language

### C++ Code Standards

The C++ codebase follows strict formatting and design guidelines enforced through automated tooling.

#### Naming Conventions and Style
- **Types**: `UpperCamelCase` for classes, structs, enums
- **Variables/Members**: `UpperCamelCase` 
- **Functions/Methods**: `lowerCamelCase`
- **Enum Members**: `UpperCamelCase`
- **Formatting**: All code formatted with `clang-format` using [.clang-format]() configuration

#### Thread Safety Requirements
- No static variables or globals
- Free functions must not maintain state
- Careful iterator usage to prevent invalidation
- Const-correctness throughout

#### Performance Considerations
- Minimize includes in headers, especially [CFG.hpp]() and [ByteInterval.hpp]() which are expensive
- Forward declare when possible instead of including protobuf headers
- Push boost includes to `.cpp` files when feasible

Sources: [CONTRIBUTING.md:72-141]()

### Python Code Standards

Python code must comply with PEP8 and use automated formatting tools.

#### Formatting and Style Requirements
- **PEP8 Compliance**: Enforced via `flake8`
- **Formatting**: `Black` with 79-character line length
- **Naming**: `UpperCamelCase` for types, `UPPER_CASE` for constants, `snake_case` for other identifiers
- **Compatibility**: Support all Python 3 versions

#### Testing Framework
- Built-in `unittest` framework
- Unit tests limited to 0.5 seconds maximum execution time
- Test files follow standard Python testing patterns

Sources: [CONTRIBUTING.md:171-198]()

### Java and Common Lisp Standards

Both Java and Common Lisp APIs follow their respective language conventions while maintaining compatibility with the GTIRB serialization system through Protocol Buffers integration.

Sources: [java/com/grammatech/gtirb/AuxDataSchemas.java:1-403](), [include/gtirb/AuxDataSchema.hpp:1-161]()

## Testing Architecture

The GTIRB testing system spans multiple languages and platforms with comprehensive validation requirements.

### Multi-Language Testing Pipeline

```mermaid
graph TB
    TestPhase["test-setup Phase"]
    CppTests["C++ Tests (Google Test)"]
    PythonTests["Python Tests (unittest)"]
    JavaTests["Java Tests (JUnit5)"]
    LispTests["Common Lisp Tests"]

    TestPhase --> CppTests
    TestPhase --> PythonTests  
    TestPhase --> JavaTests
    TestPhase --> LispTests

    CppTests --> UnitTests["Unit Tests"]
    CppTests --> SystemTests["System Tests"]
    CppTests --> IntegrationTests["Integration Tests"]

    UnitTests --> GccLinux["GCC/Linux"]
    UnitTests --> ClangLinux["Clang/Linux"]
    UnitTests --> VSWindows["Visual Studio/Windows"]

    PythonTests --> UnittestFramework["unittest Module"]
    JavaTests --> JUnit5["JUnit5 Framework"]

    TestValidation["make check Validation"]
    TestPhase --> TestValidation
```

#### Test Requirements
- **All code must be tested**: Untested code should be removed
- **Performance limits**: No unit test exceeds 0.5 seconds
- **Cross-platform validation**: C++ tested on Linux (GCC/Clang) and Windows (Visual Studio)
- **Test naming**: Prefixed with test type (`Unit_`, `System_`, `Integration_`)

Sources: [CONTRIBUTING.md:15-17](), [CONTRIBUTING.md:142-150](), [CONTRIBUTING.md:192-198]()

## Version Management System

GTIRB uses a dual-version system tracking both API versions and Protocol Buffer schema versions.

### Version Management Architecture

```mermaid
graph LR
    VersionTxt["version.txt"]
    ApiVersion["API Version (X.Y.Z)"]
    ProtoVersion["Protobuf Version"]
    
    VersionTxt --> ApiVersion
    VersionTxt --> ProtoVersion
    
    ApiVersion --> MajorChanges["X: Major Updates"]
    ApiVersion --> BackwardIncompat["Y: Breaking Changes"]  
    ApiVersion --> NewFeatures["Z: New Features"]
    
    ProtoVersion --> ProtoSchema["proto/ Schema Changes"]
    ProtoVersion --> Serialization["Serialized Format Changes"]
    
    ApiVersion --> VersionHeader["include/gtirb/version.h.in"]
    ApiVersion --> ChangelogMd["CHANGELOG.md"]
    
    ProtoSchema --> CrossLangCompat["Cross-Language Compatibility"]
```

#### Versioning Strategy
- **API Versioning**: Modified semantic versioning offset by one due to rapid development
  - `X`: Major updates (rarely incremented)  
  - `Y`: Backwards-incompatible changes
  - `Z`: New feature additions
- **Protobuf Versioning**: Independent versioning for serialization format compatibility
  - Incremented for any protobuf schema changes
  - Ensures cross-language serialization compatibility

#### Current Version Status
- **API Version**: `2.3.1` ([version.txt:1-3]())
- **Protobuf Version**: `4` ([version.txt:4]())

Sources: [CONTRIBUTING.md:25-39](), [version.txt:1-5](), [include/gtirb/version.h.in:1-49]()

## AuxData Schema Development

Contributing new AuxData schemas requires following established patterns for cross-language compatibility.

### Schema Definition Pattern

```mermaid
graph TB
    Schema["AuxData Schema Definition"]
    CppSchema["C++ Schema (AuxDataSchema.hpp)"]
    JavaSchema["Java Schema (AuxDataSchemas.java)"]
    PythonCodec["Python Codec"]
    LispSupport["Common Lisp Support"]
    
    Schema --> CppSchema
    Schema --> JavaSchema
    Schema --> PythonCodec
    Schema --> LispSupport
    
    CppSchema --> SanctionedCpp["Sanctioned Schemas"]
    CppSchema --> ProvisionalCpp["Provisional Schemas"]
    
    JavaSchema --> CodecChain["Codec Chain"]
    CodecChain --> MapCodec["MapCodec"]
    CodecChain --> ListCodec["ListCodec"]
    CodecChain --> SetCodec["SetCodec"]
    
    Registration["Schema Registration"]
    CppSchema --> Registration
    Registration --> AuxDataContainer["AuxDataContainer::registerAuxDataType"]
```

#### Schema Development Process
1. **Define in C++**: Add schema class to [include/gtirb/AuxDataSchema.hpp]()
2. **Implement Java codec**: Create corresponding entry in [java/com/grammatech/gtirb/AuxDataSchemas.java]()
3. **Add Python support**: Implement codec in Python serialization system
4. **Register schema**: Call `AuxDataContainer::registerAuxDataType<T>()` before use
5. **Documentation**: Update [AuxData.md]() with schema definition

#### Sanctioned vs Provisional Schemas
- **Sanctioned**: Stable schemas in `gtirb::schema` namespace, unlikely to change
- **Provisional**: Experimental schemas in `gtirb::provisional_schema`, may be promoted or deprecated

Sources: [include/gtirb/AuxDataSchema.hpp:32-158](), [java/com/grammatech/gtirb/AuxDataSchemas.java:28-402](), [AuxData.md:88-523]()

## Build System Integration

The development process integrates with the CMake build system and multi-stage CI/CD pipeline for comprehensive validation.

### Development Build Validation

```mermaid
graph TD
    DevChanges["Code Changes"]
    LocalBuild["Local CMake Build"]
    MakeCheck["make check"]
    PreCommit["pre-commit run"]
    
    DevChanges --> LocalBuild
    LocalBuild --> MakeCheck
    MakeCheck --> PreCommit
    
    LocalBuild --> CppBuild["C++ API Build"]
    LocalBuild --> PythonBuild["Python API Build"]
    LocalBuild --> JavaBuild["Java API Build"]
    LocalBuild --> LispBuild["Common Lisp Build"]
    
    MakeCheck --> AllTestsPass["All Tests Must Pass"]
    PreCommit --> FormatValidation["Format Validation"]
    
    CITrigger["CI/CD Pipeline"]
    PreCommit --> CITrigger
    
    CITrigger --> BuildImages["Docker Image Creation"]
    CITrigger --> MultiPlatform["Multi-Platform Testing"]
    CITrigger --> PackageGeneration["Package Generation"]
```

#### Local Development Requirements
- **Build validation**: `make check` must pass before submitting changes
- **CMake integration**: All APIs configured through unified CMake system  
- **Format compliance**: `pre-commit` hooks enforce formatting standards
- **Cross-platform testing**: Changes validated on multiple OS/compiler combinations

Sources: [CONTRIBUTING.md:15-17](), [.ci/gitlab-ci.yml]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [include/gtirb/version.h.in](include/gtirb/version.h.in)

</details>



This document provides comprehensive guidelines for contributing code, documentation, and other changes to the GTIRB project. It covers code quality standards, development workflows, testing requirements, and best practices across all supported languages (C++, Python, Common Lisp, and Java). 

For information about version management and release processes, see [Versioning and Releases](#6.2). For details about the build system architecture, see [Build System and CI/CD](#4).

## Code Quality Standards

### General Requirements

All contributions must adhere to fundamental quality standards that ensure consistency and maintainability across the codebase:

- Text files must not contain trailing whitespace and must end with a trailing newline
- All tests must pass before contribution acceptance via `make check` 
- Contributors must complete the Contributor License Agreement (CLA) found at `GrammaTech-CLA-GTIRB.pdf` and submit it to `CLA@GrammaTech.com`
- CMake files must be formatted using `cmake-format` with the provided `.cmake-format` configuration

### Pre-commit Hook Workflow

The project uses `pre-commit` to enforce code quality standards automatically. The workflow integrates multiple formatting tools:

```mermaid
graph TD
    Developer["Developer Commits Code"]
    PreCommit["pre-commit Hook Triggered"]
    ClangFormat["clang-format<br/>(C++ Code)"]
    Black["Black Formatter<br/>(Python Code)"]
    CMakeFormat["cmake-format<br/>(CMake Files)"]
    Flake8["flake8<br/>(Python Linting)"]
    Success["Commit Accepted"]
    Failure["Commit Rejected<br/>Fix Issues"]
    
    Developer --> PreCommit
    PreCommit --> ClangFormat
    PreCommit --> Black
    PreCommit --> CMakeFormat
    PreCommit --> Flake8
    
    ClangFormat --> Success
    Black --> Success
    CMakeFormat --> Success
    Flake8 --> Success
    
    ClangFormat --> Failure
    Black --> Failure
    CMakeFormat --> Failure
    Flake8 --> Failure
    
    Failure --> Developer
```

Installation requires `pip3 install pre-commit` followed by `pre-commit install` in the repository root. The configuration is defined in `.pre-commit-config.yaml`.

**Sources:** [CONTRIBUTING.md:48-70]()

## Language-Specific Requirements

### C++ Code Standards

C++ code must follow strict guidelines for consistency and thread safety:

**Formatting and Style:**
- All code formatted with `clang-format` using provided `.clang-format` configuration
- Follow C++ Core Guidelines recommendations
- Use `UpperCamelCase` for types, enums, variables, and class members
- Use `lowerCamelCase` for functions and methods
- Avoid `using namespace std`

**Thread Safety Requirements:**
- No static variables or globals
- Free functions must not maintain state
- Exercise caution with iterators to prevent invalidation
- Maintain const-correctness throughout

**Performance Guidelines:**
- Use `#include` sparingly with forward declarations when possible
- Avoid including `CFG.hpp` and `ByteInterval.hpp` unless absolutely necessary
- Push Boost header inclusions into `.cpp` files when possible
- Avoid protobuf headers in `.hpp` files unless enum values are required

**Sources:** [CONTRIBUTING.md:72-141]()

### Python Code Standards

Python code must adhere to PEP8 standards with additional formatting requirements:

- All code must be PEP8 compliant, verified using `flake8`
- Code must be formatted with `Black` (line length 79 characters)
- Support all Python 3 versions
- Use `UpperCamelCase` for types, `UPPER_CASE` for constants, `snake_case` for other identifiers

**Sources:** [CONTRIBUTING.md:171-197]()

## Testing Architecture

The testing system spans multiple languages and frameworks with consistent performance requirements:

```mermaid
graph TB
    subgraph "C++ Testing"
        GoogleTest["Google Test Framework"]
        CppUnits["Unit Tests<br/>(Unit_ prefix)"]
        CppSystem["System Tests<br/>(System_ prefix)"]
        CppIntegration["Integration Tests<br/>(Integration_ prefix)"]
    end
    
    subgraph "Python Testing"
        PythonUnittest["unittest Framework"]
        PyTests["Python Test Suite"]
    end
    
    subgraph "Cross-Platform Testing"
        Linux["Linux (GCC + Clang)"]
        Windows["Windows (Visual Studio)"]
    end
    
    subgraph "Performance Requirements"
        TimeLimit["Max 0.5 seconds per unit test"]
        MakeCheck["make check validation"]
    end
    
    GoogleTest --> CppUnits
    GoogleTest --> CppSystem
    GoogleTest --> CppIntegration
    
    CppUnits --> Linux
    CppUnits --> Windows
    PyTests --> Linux
    PyTests --> Windows
    
    CppUnits --> TimeLimit
    PyTests --> TimeLimit
    
    Linux --> MakeCheck
    Windows --> MakeCheck
    PythonUnittest --> PyTests
```

All unit tests must complete within 0.5 seconds and follow the naming convention with prefixes `Unit_`, `System_`, or `Integration_` for C++ tests.

**Sources:** [CONTRIBUTING.md:142-150](), [CONTRIBUTING.md:192-197]()

## Build Performance Guidelines

Critical performance considerations to prevent build time regression:

### Header Inclusion Strategy

```mermaid
graph LR
    subgraph "Expensive Headers"
        CFGHeader["CFG.hpp<br/>(~2500 transitive includes)"]
        ByteInterval["ByteInterval.hpp<br/>(Heavy Boost dependencies)"]
        ProtobufHeaders["Protobuf Headers<br/>(100s of transitive includes)"]
        BoostHeaders["Boost Headers<br/>(200+ transitive per header)"]
    end
    
    subgraph "Mitigation Strategies"
        ForwardDecl["Forward Declarations"]
        CppIncludes["Include in .cpp only"]
        AvoidEnum["Avoid unless enum values needed"]
    end
    
    subgraph "Build Impact"
        CompileTime["Compilation Time"]
        TransitiveHeaders["Transitive Header Count"]
    end
    
    CFGHeader --> CompileTime
    ByteInterval --> CompileTime
    ProtobufHeaders --> CompileTime
    BoostHeaders --> CompileTime
    
    ForwardDecl --> CFGHeader
    CppIncludes --> ProtobufHeaders
    CppIncludes --> BoostHeaders
    AvoidEnum --> ProtobufHeaders
    
    ForwardDecl --> TransitiveHeaders
    CppIncludes --> TransitiveHeaders
```

Key principles:
- Avoid including `CFG.hpp` and `ByteInterval.hpp` in headers when possible
- Use forward declarations instead of includes for class types
- Include protobuf headers in `.cpp` files unless enum values are required
- Push Boost header inclusions to implementation files

**Sources:** [CONTRIBUTING.md:120-141]()

## Documentation Standards

Documentation follows a multi-format approach supporting API documentation across all languages:

### Markdown Documentation Requirements

- File names start with `gtirb` prefix
- Use `.md` extension with GitHub markdown syntax  
- Wrap content at 80 columns
- Integrate into Doxygen via `INPUT` rule in `/doc/general/Doxyfile.in`
- Update `MDFILES_IN` in `/doc/general/CMakeLists.txt`

### API Documentation Build System

The documentation system supports conditional building based on available tools:

- `-DGTIRB_CXX_API=OFF`: Disable C++ API docs (requires Doxygen)
- `-DGTIRB_CL_API=OFF`: Disable Common Lisp API docs (requires SBCL/Quicklisp/SDT)
- `-DGTIRB_PY_API=OFF`: Disable Python API docs (requires Sphinx and dependencies)

Build with `cmake --build . --target doc` after configuration.

**Sources:** [CONTRIBUTING.md:199-284](), [CONTRIBUTING.md:293-317]()

## Version Management Standards

GTIRB uses a modified semantic versioning approach with separate Protobuf versioning:

### GTIRB Version Format (X.Y.Z)

- **X**: Major updates (incremented rarely)
- **Y**: Backwards incompatible changes 
- **Z**: New features (backwards compatible)

This deviates from standard semantic versioning to account for the project's early stage and frequent breaking changes.

### Protobuf Version Management

The `VERSION_PROTOBUF` in `version.txt` increments whenever protobuf files under `proto/` change in any way affecting serialized output, even for potentially backwards-compatible changes. This ensures strict compatibility tracking across language bindings.

**Sources:** [CONTRIBUTING.md:25-39]()

---

# Page: Versioning and Releases

# Versioning and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AuxData.md](AuxData.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [include/gtirb/AuxDataSchema.hpp](include/gtirb/AuxDataSchema.hpp)
- [include/gtirb/version.h.in](include/gtirb/version.h.in)
- [java/com/grammatech/gtirb/AuxDataSchemas.java](java/com/grammatech/gtirb/AuxDataSchemas.java)
- [java/com/grammatech/gtirb/auxdatacodec/ListCodec.java](java/com/grammatech/gtirb/auxdatacodec/ListCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/MapCodec.java](java/com/grammatech/gtirb/auxdatacodec/MapCodec.java)
- [java/com/grammatech/gtirb/auxdatacodec/SetCodec.java](java/com/grammatech/gtirb/auxdatacodec/SetCodec.java)
- [version.txt](version.txt)

</details>



This document covers GTIRB's version management strategy, release processes, and compatibility policies across the multi-language ecosystem. It explains the semantic versioning approach, protobuf compatibility handling, and automated release pipeline that distributes packages to multiple repositories.

For information about development workflows and contribution guidelines, see [Contributing Guidelines](#6.1). For details about CI/CD pipeline implementation, see [CI/CD Pipeline](#4.2).

## Version Numbering Scheme

GTIRB uses a modified semantic versioning scheme with separate tracking for API and protobuf compatibility. The version structure follows the pattern `X.Y.Z` with specific increment rules designed for the project's rapid development phase.

### Version Components

```mermaid
graph TB
    subgraph "GTIRB Version Structure"
        Version["X.Y.Z + Protobuf Version"]
        Major["X - Major Updates<br/>Rare, significant changes"]
        Minor["Y - Breaking Changes<br/>Backwards incompatible"]
        Patch["Z - New Features<br/>Additive changes"]
        Proto["Protobuf Version<br/>Serialization compatibility"]
    end
    
    Version --> Major
    Version --> Minor  
    Version --> Patch
    Version --> Proto
    
    subgraph "Version Files"
        VersionTxt["version.txt<br/>VERSION_MAJOR=2<br/>VERSION_MINOR=3<br/>VERSION_PATCH=1<br/>VERSION_PROTOBUF=4"]
        VersionH["version.h.in<br/>GTIRB_MAJOR_VERSION<br/>GTIRB_MINOR_VERSION<br/>GTIRB_PATCH_VERSION<br/>GTIRB_PROTOBUF_VERSION"]
    end
    
    VersionTxt --> Version
    VersionH --> Version
```

**Sources:** [version.txt:1-5](), [include/gtirb/version.h.in:19-46](), [CONTRIBUTING.md:25-39]()

### Increment Rules

| Component | Increment Trigger | Impact |
|-----------|-------------------|--------|
| **Major (X)** | Fundamental architecture changes | Rare, major redesign |
| **Minor (Y)** | Backwards-incompatible API changes | Client code may break |
| **Patch (Z)** | New features, bug fixes | Additive only |
| **Protobuf** | Any protobuf schema modification | Serialization compatibility |

The versioning strategy is "offset by one" from traditional semantic versioning to accommodate frequent breaking changes during active development without reaching excessively high version numbers.

**Sources:** [CONTRIBUTING.md:25-32](), [CONTRIBUTING.md:34-39]()

## Protobuf Version Compatibility

GTIRB maintains separate protobuf versioning to handle serialization compatibility independently from API changes. This ensures precise control over binary format compatibility across language bindings.

```mermaid
graph LR
    subgraph "Protobuf Versioning Strategy"
        ProtoFiles["Proto Files<br/>src/proto/"]
        ProtoVersion["VERSION_PROTOBUF<br/>Current: 4"]
        SerializedData["GTIRB Files<br/>.gtirb format"]
    end
    
    subgraph "Version Triggers"
        SchemaChange["Schema Modifications"]
        FieldAddition["Field Additions"]
        EnumChanges["Enum Changes"]
        MessageChanges["Message Structure"]
    end
    
    ProtoFiles --> ProtoVersion
    SchemaChange --> ProtoVersion
    FieldAddition --> ProtoVersion
    EnumChanges --> ProtoVersion
    MessageChanges --> ProtoVersion
    
    ProtoVersion --> SerializedData
    
    subgraph "Historical Breaking Changes"
        V0to1["v0 → v1<br/>Major IR restructure"]
        V1to2["v1 → v2<br/>Symbolic expressions"]
        V2to3["v2 → v3<br/>Decode mode enum"]
        V3to4["v3 → v4<br/>Magic header"]
    end
```

**Sources:** [CONTRIBUTING.md:34-39](), [version.txt:4](), [CHANGELOG.md:56-71]()

### Breaking Changes History

Notable protobuf compatibility breaks documented in the changelog:

- **Version 1.11.0**: Symbolic expression attributes replaced with composable labels
- **Version 1.10.9**: Added magic identifier and version prefix to file format
- **Version 1.10.9**: Converted decode mode from integer to protobuf enum
- **Version 1.0.0**: Complete IR restructure introducing `ByteInterval` system

**Sources:** [CHANGELOG.md:56-71](), [CHANGELOG.md:234-288]()

## Release Process and Automation

The release process is fully automated through GitLab CI/CD, orchestrating builds across multiple platforms, languages, and package formats. The pipeline ensures consistent versioning and compatibility testing before distribution.

```mermaid
graph TB
    subgraph "Release Pipeline Stages"
        VersionBump["Version Bump<br/>version.txt update"]
        BuildImages["build-images<br/>Docker environments"]
        Prebuild["prebuild<br/>Quality checks"]
        Build["build<br/>Multi-platform compilation"]
        BuildInstallers["build-installers<br/>Package creation"]
        TestPackages["test-packages<br/>Installation validation"]
        Deploy["deploy<br/>Repository deployment"]
    end
    
    subgraph "Build Matrix"
        Ubuntu20["Ubuntu 20.04"]
        Ubuntu22["Ubuntu 22.04"] 
        Ubuntu24["Ubuntu 24.04"]
        Static["Static Builds"]
        Windows["Windows Builds"]
    end
    
    subgraph "Language APIs"
        CppAPI["C++ libgtirb"]
        PythonAPI["Python gtirb"]
        JavaAPI["Java Maven"]
        LispAPI["Common Lisp"]
    end
    
    VersionBump --> BuildImages
    BuildImages --> Prebuild
    Prebuild --> Build
    Build --> BuildInstallers
    BuildInstallers --> TestPackages
    TestPackages --> Deploy
    
    Build --> Ubuntu20
    Build --> Ubuntu22
    Build --> Ubuntu24
    Build --> Static
    Build --> Windows
    
    Build --> CppAPI
    Build --> PythonAPI
    Build --> JavaAPI
    Build --> LispAPI
```

**Sources:** [.ci/gitlab-ci.yml](), architecture diagrams from system overview

## Package Distribution

GTIRB releases are distributed through multiple package repositories and formats, each targeting specific language ecosystems and deployment scenarios.

```mermaid
graph TB
    subgraph "Package Creation"
        ConanPkg["Conan Packages<br/>conanfile.py"]
        DebianPkg["Debian Packages<br/>cpack-config.cmake"] 
        PythonWheel["Python Wheels<br/>setup.py"]
        MavenJar["Maven JARs<br/>pom.xml"]
    end
    
    subgraph "Distribution Repositories"
        ConanRepo["Conan Registry<br/>conan.grammatech.com"]
        APTRepo["APT Repository<br/>apt.grammatech.com"] 
        PyPIExt["External PyPI<br/>pypi.org"]
        PyPIInt["Internal PyPI<br/>pypi.grammatech.com"]
        MavenCentral["Maven Central<br/>Central Repository"]
    end
    
    subgraph "Version Consistency"
        VersionSync["Synchronized Versioning<br/>All packages same version"]
        MetadataSync["Metadata Consistency<br/>Dependencies aligned"]
    end
    
    ConanPkg --> ConanRepo
    DebianPkg --> APTRepo
    PythonWheel --> PyPIExt
    PythonWheel --> PyPIInt
    MavenJar --> MavenCentral
    
    VersionSync --> ConanPkg
    VersionSync --> DebianPkg
    VersionSync --> PythonWheel
    VersionSync --> MavenJar
    
    MetadataSync --> VersionSync
```

**Sources:** Architecture overview diagrams, [setup.py](), [pom.xml](), [conanfile.py]()

### Package Format Details

| Format | Repository | Language | Use Case |
|--------|------------|----------|----------|
| **Conan** | conan.grammatech.com | C++ | Native development |
| **Debian** | apt.grammatech.com | C++ | Ubuntu/Debian systems |
| **PyPI Wheel** | pypi.org | Python | Python ecosystem |
| **Maven JAR** | Maven Central | Java | Java development |

## Version Compatibility Across APIs

Each language API maintains version compatibility through synchronized releases and consistent dependency management. However, API-specific considerations apply for major version transitions.

```mermaid
graph TB
    subgraph "API Version Alignment"
        CoreVersion["Core GTIRB Version<br/>X.Y.Z"]
        CppVersion["C++ API Version<br/>libgtirb.so.X.Y.Z"]
        PythonVersion["Python Package<br/>gtirb==X.Y.Z"]
        JavaVersion["Java Artifact<br/>gtirb-X.Y.Z.jar"]
        LispVersion["Lisp Package<br/>:gtirb X.Y.Z"]
    end
    
    subgraph "Compatibility Considerations"
        ProtobufCompat["Protobuf Compatibility<br/>Cross-language serialization"]
        AuxDataCompat["AuxData Schema<br/>Type system alignment"] 
        APIBreaking["Breaking Changes<br/>Language-specific impacts"]
    end
    
    CoreVersion --> CppVersion
    CoreVersion --> PythonVersion
    CoreVersion --> JavaVersion
    CoreVersion --> LispVersion
    
    ProtobufCompat --> CppVersion
    ProtobufCompat --> PythonVersion
    ProtobufCompat --> JavaVersion
    ProtobufCompat --> LispVersion
    
    AuxDataCompat --> APIBreaking
```

**Sources:** [AuxData.md:1-85](), [include/gtirb/AuxDataSchema.hpp:1-160](), [java/com/grammatech/gtirb/AuxDataSchemas.java:1-402]()

### API-Specific Breaking Changes

Major version updates may impact language APIs differently:

- **C++ API**: ABI compatibility breaks require relinking
- **Python API**: Type annotation changes, import structure modifications  
- **Java API**: Complete API redesigns (as seen in v2.0.0)
- **Common Lisp API**: Proto-backed class interface changes

**Sources:** [CHANGELOG.md:41-48](), [CHANGELOG.md:150-153]()

## Breaking Changes and Migration

GTIRB documents breaking changes extensively and provides migration guidance through changelog entries and compatibility notes.

### Migration Strategy

```mermaid
graph TB
    subgraph "Breaking Change Process"
        ChangeDoc["Document Breaking Changes<br/>CHANGELOG.md entries"]
        VersionIncrement["Increment Minor Version<br/>Y component"]
        MigrationGuide["Migration Documentation<br/>API change details"]
        TestingStrategy["Compatibility Testing<br/>Multi-version validation"]
    end
    
    subgraph "Historical Migrations"
        V1_0_0["v1.0.0 IR Restructure<br/>ByteInterval introduction"]
        V2_0_0["v2.0.0 Java API<br/>Complete redesign"]
        V2_1_0["v2.1.0 Namespace<br/>Utility function moves"]
        V2_2_0["v2.2.0 Boost<br/>Version requirement"]
    end
    
    ChangeDoc --> VersionIncrement
    VersionIncrement --> MigrationGuide
    MigrationGuide --> TestingStrategy
    
    TestingStrategy --> V1_0_0
    TestingStrategy --> V2_0_0 
    TestingStrategy --> V2_1_0
    TestingStrategy --> V2_2_0
```

**Sources:** [CHANGELOG.md:1-329](), [CONTRIBUTING.md:25-39]()

### Current Version Status

As of the latest release:
- **GTIRB Version**: 2.3.1 (unreleased)
- **Protobuf Version**: 4
- **Supported Platforms**: Ubuntu 20.04+, Windows, Static builds
- **Deprecated**: Ubuntu 18, GCC 7 (removed in v1.10.8)

**Sources:** [version.txt:1-5](), [CHANGELOG.md:1-3](), [CHANGELOG.md:72-75]()