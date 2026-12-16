<!-- source: DeepWiki mcp.deepwiki.com · repo kaitai-io/kaitai_struct · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [runtime/README.md](runtime/README.md)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Kaitai Struct project. It serves as a technical reference for onboarding engineers to understand the relationships between the declarative language, the compiler, and the multi-language runtime ecosystem.

## Core Concepts

### .ksy
The declarative YAML-based language used to describe binary data structures [README.md:12-14](). A `.ksy` file contains the schema for a format, which is then processed by the compiler to generate source code [README.md:16-22]().

### ksc (Kaitai Struct Compiler)
The core component responsible for translating `.ksy` specifications into executable parser code in various target languages [README.md:17-18](). It is implemented in Scala and supports multiple output targets including JVM and JavaScript [compiler/.gitmodules:13-15](), [.github/workflows/main.yml:37-44]().

### KaitaiStream
The abstract interface contract that every runtime library must implement [runtime/README.md:1-5](). It defines the primitive operations for reading data, such as seeking, reading integers (signed/unsigned, big/little endian), and handling bitstreams [runtime/README.md:7-65]().

### Umbrella Repository
The `kaitai_struct` repository functions as an "umbrella" that aggregates all project components (compiler, runtimes, tests, formats) as Git submodules [.gitmodules:1-57](). Contributors are advised to fork individual component repositories rather than the umbrella [README.md:5-9]().

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **fastOptJS** | An sbt task used to produce an optimized JavaScript version of the compiler. | [.github/workflows/main.yml:40]() |
| **build-formats** | A script in the `tests` submodule that invokes the compiler to regenerate parser code for all supported formats. | [.github/workflows/main.yml:72-76]() |
| **ci_targets** | A dedicated repository used to store the output of the compiler during CI runs for regression tracking. | [.github/workflows/main.yml:77-91]() |
| **Kaitai Bot** | An automated entity (`kaitai-bot`) used to push regenerated artifacts to the `ci_targets` repository. | [.github/workflows/main.yml:82]() |
| **Processors** | Runtime methods that handle data transformations like `process_zlib` or `process_xor`. | [runtime/README.md:76-83]() |

---

## System Architecture Diagrams

### From Specification to Executable Code
The following diagram illustrates the flow from a natural language concept (the format description) into the code entities managed by the compiler.

```mermaid
graph TD
    subgraph "Natural Language & Spec Space"
        A["Format Description (.ksy)"]
    end

    subgraph "Code Entity Space (Compiler)"
        B["ksc (Kaitai Struct Compiler)"]
        C["compilerJVM/stage"]
        D["fastOptJS"]
    end

    subgraph "Output Artifacts"
        E["Generated Parser (Java/Python/etc.)"]
        F["JS Compiler (kaitai-struct-compiler-fastopt.js)"]
    end

    A -->|"Input to"| B
    B -->|"SBT Task"| C
    B -->|"SBT Task"| D
    C -->|"Produces"| E
    D -->|"Produces"| F
```
**Sources:** [README.md:16-22](), [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:53]()

### Runtime Interface Contract
This diagram maps the logical requirements of a binary parser to the specific method signatures required in the `KaitaiStream` implementation.

```mermaid
graph LR
    subgraph "Logical Requirement"
        R1["Navigate Stream"]
        R2["Read Numbers"]
        R3["Handle Bits"]
        R4["Transform Data"]
    end

    subgraph "Code Entity: KaitaiStream"
        M1["seek(n) / pos()"]
        M2["read_u4le() / read_s8be()"]
        M3["read_bits_int(n)"]
        M4["process_xor(data, key)"]
    end

    R1 -.-> M1
    R2 -.-> M2
    R3 -.-> M3
    R4 -.-> M4
```
**Sources:** [runtime/README.md:7-12](), [runtime/README.md:38-46](), [runtime/README.md:63](), [runtime/README.md:78]()

---

## Directory & Submodule Reference

| Path | Purpose | Source |
| :--- | :--- | :--- |
| `compiler/` | The Scala source for `ksc`. | [.gitmodules:13-15]() |
| `formats/` | Community-contributed `.ksy` format library. | [.gitmodules:25-27]() |
| `runtime/` | Subdirectories for language-specific `KaitaiStream` implementations (e.g., `runtime/cpp_stl`, `runtime/python`). | [.gitmodules:1-9, 16-24, 31-36, 43-57]() |
| `tests/` | Integration tests and the `build-formats` regression suite. | [.gitmodules:10-12]() |
| `visualizer/` | The `ksv` tool for inspecting binary data. | [.gitmodules:28-30]() |
| `benchmarks/` | Performance measurement suite across languages. | [.gitmodules:37-39]() |

**Sources:** [.gitmodules:1-57](), [README.md:35-38](), [README.md:47-49]()