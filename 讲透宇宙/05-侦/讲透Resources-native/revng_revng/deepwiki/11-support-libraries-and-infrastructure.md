<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 11 Support Libraries and Infrastructure · fetched 2026-11-16 -->

# Support Libraries and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Support/Tag.h](include/revng/Support/Tag.h)
- [lib/Support/CMakeLists.txt](lib/Support/CMakeLists.txt)
- [lib/Support/Tag.cpp](lib/Support/Tag.cpp)

</details>



This section covers the foundational support utilities, build systems, compiler configurations, testing suites, documentation generation, and interactive editing analyses that underpin the revng framework. The `revngSupport` library acts as the core building block, compiled with strict C++20 standards and integrated deeply with LLVM/MLIR [lib/Support/CMakeLists.txt:5-35]().

For details on individual child components, see the corresponding sub-sections below.

---

## 11.1 Support Library

The `revngSupport` library provides shared support utilities, assertions, debugging infrastructure, path resolution, and process management used throughout the codebase. It compiles core components like `ProgramRunner.cpp`, `Assert.cpp`, `InitRevng.cpp`, and `MetaAddress.cpp` [lib/Support/CMakeLists.txt:5-35](). It also manages function tags via `Tag.h` and `Tag.cpp`, defining metadata tags such as `UniquedByMetadata`, `UniquedByPrototype`, `Isolated`, and `Helper` [include/revng/Support/Tag.h:42-221](), [lib/Support/Tag.cpp:21-29]().

For details, see [Support Library](#11.1).

```mermaid
graph TB
    subgraph "Support Library Components"
        SUPPORT["revngSupport Library<br/>lib/Support/CMakeLists.txt"]
        TAGS["TagsSet & Tag<br/>include/revng/Support/Tag.h"]
        TAGIMPL["Tag Implementations<br/>lib/Support/Tag.cpp"]
    end
    
    SUPPORT --> TAGS
    TAGS --> TAGIMPL
```
Sources: [lib/Support/CMakeLists.txt:5-35](), [include/revng/Support/Tag.h:42-221](), [lib/Support/Tag.cpp:21-29]()

---

## 11.2 CMake Configuration and Helper Module Processing

The build system is orchestrated by CMake and structured around modern C++20 compilation, LLVM/MLIR integration, and multi-architecture helper module generation. It handles dependency discovery, custom build targets, helper bitcode optimization, and code generators [lib/Support/CMakeLists.txt:71-78]().

For details, see [CMake Configuration and Helper Module Processing](#11.2).

```mermaid
graph TB
    subgraph "Build System Infrastructure"
        CMAKE["Top-Level CMakeLists.txt"]
        SUBCMAKE["lib/Support/CMakeLists.txt"]
        GEN["generate-revngModel-tuple-tree-code"]
    end
    
    CMAKE --> SUBCMAKE
    SUBCMAKE --> GEN
```
Sources: [lib/Support/CMakeLists.txt:5-78]()

---

## 11.3 Testing Infrastructure

revng includes a robust testing framework covering unit tests, filecheck verification, end-to-end decompilation and recompilation test configurations, ABI compatibility checks, and mass testing suites across multiple architectures and binaries.

For details, see [Testing Infrastructure](#11.3).

Sources: [lib/Support/CMakeLists.txt:1-35]()

---

## 11.4 Documentation, Conventions and TypeScript Bindings

Documentation is maintained via MkDocs and restructured rst/md files, supported by automated check-conventions scripts. Additionally, the infrastructure provides TypeScript model bindings, tuple-tree serialization definitions, and the mass-testing report user interface.

For details, see [Documentation, Conventions and TypeScript Bindings](#11.4).

Sources: [lib/Support/CMakeLists.txt:1-35]()

---

## 11.5 Interactive Editing Analyses

To support user interaction and refinement, revng provides interactive editing analyses such as `EditCType`, `EditCBody`, `ClangToModel`, and `LLMRename`. These allow users to modify types and function bodies directly using Clang frontends or language models within the decompilation loop.

For details, see [Interactive Editing Analyses](#11.5).

Sources: [lib/Support/CMakeLists.txt:1-35]()

---

