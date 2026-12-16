<!-- source: DeepWiki mcp.deepwiki.com · repo kaitai-io/kaitai_struct · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



Kaitai Struct (KS) is a declarative language and toolset for parsing binary data structures. It allows developers to describe a format once and automatically generate parser code for a wide variety of programming languages. This document provides a high-level introduction to the project purpose, its umbrella architecture, and how the various components fit together.

## What is Kaitai Struct?

Kaitai Struct is a declarative language used to describe various binary data structures laid out in files or memory, such as binary file formats and network stream packet formats [README.md:12-14](). 

The core philosophy is to replace repetitive, error-prone manual parsing code with a single source of truth: the `.ksy` file [README.md:26-33](). Once a format is described, the Kaitai Struct Compiler (`ksc`) generates source files in a target programming language [README.md:16-19](). These generated modules provide a clean API to access parsed data [README.md:19-22]().

### The Development Workflow

Using Kaitai Struct typically follows a standard lifecycle:
1. **Describe**: Create a `.ksy` file defining the structure [README.md:45]().
2. **Debug**: Use the [Web IDE](https://ide.kaitai.io/) or the console visualizer `ksv` to verify the format [README.md:46-49]().
3. **Compile**: Use `ksc` to generate source code for your target language [README.md:50-51]().
4. **Integrate**: Include the generated code and the small language-specific KS runtime library in your project [README.md:52-54]().
5. **Parse**: Use the generated classes to read binary data [README.md:55-56]().

For a deeper dive into these steps and the underlying logic, see **[Key Concepts](#1.1)**.

## High-Level Architecture

Kaitai Struct is not a single monolithic application but an ecosystem of tools and libraries.

### System Components Diagram

The following diagram illustrates how the system bridges the gap between a declarative `.ksy` specification and a running application.

```mermaid
graph TD
    subgraph "Natural Language / Design Space"
        KSY_FILE["'.ksy' Format Specification"]
    end

    subgraph "Code Entity Space: Tooling"
        KSC["'ksc' (kaitai_struct_compiler)"]
        VISUALIZER["'ksv' (kaitai_struct_visualizer)"]
    end

    subgraph "Code Entity Space: Runtimes & Output"
        GEN_PARSER["Generated Parser Code (e.g., '.py', '.java', '.cpp')"]
        RUNTIME["'KaitaiStream' Runtime Library"]
    end

    KSY_FILE --> KSC
    KSY_FILE --> VISUALIZER
    KSC --> GEN_PARSER
    GEN_PARSER -.->|"depends on"| RUNTIME
    RUNTIME -->|"reads"| BINARY_DATA["Binary Data (File/Stream)"]
```

**Sources:** [README.md:10-22](), [README.md:42-56](), [.gitmodules:1-57]()

## The Umbrella Repository

The `kaitai_struct` repository functions as an **umbrella repository** [README.md:8](). It does not contain the source code for the compiler or runtimes directly; instead, it organizes them as Git submodules [README.md:6-8]().

### Repository Structure

| Component | Submodule Path | Role |
|-----------|----------------|------|
| **Compiler** | `compiler` | The Scala-based compiler (`ksc`) [.gitmodules:13-15]() |
| **Formats** | `formats` | A library of community-contributed `.ksy` files [.gitmodules:25-27]() |
| **Runtimes** | `runtime/*` | Language-specific implementations of the `KaitaiStream` interface [.gitmodules:1-9, 16-24, 31-36, 43-57]() |
| **Tests** | `tests` | Cross-language test suite [.gitmodules:10-12]() |
| **Visualizer** | `visualizer` | The Ruby-based console visualizer (`ksv`) [.gitmodules:28-30]() |

For details on how these submodules are managed and why contributors should fork individual component repos, see **[Project Structure](#1.2)**.

## Supported Languages

The project supports a vast array of target languages through its runtime libraries:

*   **Compiled/Static:** C++/STL, C#, Go, Java, Nim, Rust, Zig.
*   **Scripting/Dynamic:** JavaScript, Lua, Perl, PHP, Python, Ruby.

**Sources:** [.gitmodules:1-57](), [README.md:58-59]()

## Licensing

Kaitai Struct uses a dual-licensing approach to ensure the tooling remains open while the generated code can be used in diverse environments:
*   **Compiler (`ksc`)**: GPLv3+ [README.md:219-220]()
*   **Runtime Libraries**: Typically MIT or Apache 2.0 (permissive), allowing generated parsers to be used in proprietary projects [README.md:221-224]()

---
**Next Steps:**
*   Learn about the `.ksy` format and the `KaitaiStream` contract in **[Key Concepts](#1.1)**.
*   Understand the repository layout and submodule management in **[Project Structure](#1.2)**.

---

