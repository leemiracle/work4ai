<!-- source: DeepWiki mcp.deepwiki.com · repo c3rb3ru5d3d53c/binlex · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cicd.yml](.github/workflows/cicd.yml)
- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [PKGBUILD](PKGBUILD)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)
- [bindings/python/project/binlex/__init__.py](bindings/python/project/binlex/__init__.py)
- [bindings/python/project/binlex/__init__.pyi](bindings/python/project/binlex/__init__.pyi)
- [bindings/python/src/lib.rs](bindings/python/src/lib.rs)
- [crates/binlex_tools/binlex-web/src/assets/logo.svg](crates/binlex_tools/binlex-web/src/assets/logo.svg)
- [src/lib.rs](src/lib.rs)

</details>



Binlex is a high-performance framework designed for extracting and analyzing "genetic traits" from binary files. By modeling binary code through a genomics-inspired hierarchy, it enables systematic reverse engineering, malware hunting, and large-scale similarity workflows. The framework treats instructions, basic blocks, and functions as discrete genetic entities, allowing for pattern-level comparison and signature generation.

For installation instructions, see [Installation and Setup](#1.1). For details on specific components like the server or IDA plugin, see [Binlex Server](#4) and [IDA Pro Integration](#5).

## Core Architecture

Binlex bridges the gap between raw binary data and high-level semantic analysis. It supports multiple platforms (Linux, macOS, Windows) and formats (PE, ELF, Mach-O) for architectures including AMD64, I386, and CIL [README.md:39-44]().

### Analysis Pipeline

The following diagram illustrates how Binlex transitions from "Natural Language Space" concepts to "Code Entity Space" structures defined in the Rust core.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Binary File"]
        Logic["Control Flow"]
        Trait["Genetic Traits"]
    end

    subgraph "Code Entity Space"
        Fmt["formats::Format"]
        Cfg["controlflow::Graph"]
        Gen["genetics::Genome"]
        Proc["processor::Processor"]
    end

    Input --> Fmt
    Fmt --> Cfg
    Cfg --> Gen
    Gen --> Proc
    Logic -.-> Cfg
    Trait -.-> Gen
```
Sources: [src/lib.rs:23-50](), [README.md:27-38]()

## Genetic Code Representation

Binlex represents binary code using a biological analogy to facilitate fuzzy matching and mutation analysis [README.md:27-28]().

```mermaid
classDiagram
    class "Genome" {
        +type: String
        +architecture: Architecture
        +address: u64
        +chromosome: Chromosome
    }
    note for Genome "Represents a Function, Block, or Instruction"

    class "Chromosome" {
        +pattern: String
        +feature: Vec~u8~
        +hashes: HashingSuite
    }
    note for Chromosome "Contains wildcarded byte patterns"

    class "AllelePair" {
        +high: Gene
        +low: Gene
    }
    note for AllelePair "Represents a single Byte"

    class "Gene" {
        +value: u8
    }
    note for Gene "Represents a single Nibble"

    Genome *-- Chromosome
    Chromosome *-- AllelePair
    AllelePair *-- Gene
```

- **Genome**: The top-level container for a code entity (Instruction, Block, or Function) [README.md:27]().
- **Chromosome**: A sequence of bytes or wildcarded patterns extracted from the genome [README.md:27]().
- **AllelePair**: A single byte, viewed as a pair of nibbles [README.md:27]().
- **Gene**: The smallest unit of analysis, representing a 4-bit nibble [README.md:27]().

Sources: [README.md:27-28](), [src/lib.rs:33]()

## Key Features and Tool Suite

Binlex includes a comprehensive suite of command-line tools and libraries to support various analysis workflows [README.md:45-54]().

### Tool Suite
- `binlex`: The primary utility for trait extraction [README.md:47]().
- `binlex-yara`: Generates YARA rules from extracted patterns [README.md:53]().
- `binlex-server`: A high-performance transport server for `http` and `ipc` workflows [README.md:49]().
- `binlex-hash` & `binlex-symbols`: Utilities for hashing and symbol ingestion [README.md:50-52]().
- `binlex-mcp`: An implementation of the Model Context Protocol for AI/LLM integration [README.md:48]().

### Analysis Subsystems
Binlex integrates advanced analysis capabilities beyond simple disassembly:
- **Semantic IR**: Architecture-independent semantic modeling [src/lib.rs:46]().
- **Symbolic Execution**: A symbolic engine for register and memory state tracking [src/lib.rs:49]().
- **Lifters**: Support for lifting code to LLVM or VEX IR [src/lib.rs:39]().
- **Embeddings**: Vector generation for similarity search using `burn` and `lancedb` [Cargo.toml:49-53]().

Sources: [README.md:29-54](), [Cargo.toml:19-64]()

## High-Level System Mapping

This diagram maps high-level system components to their respective modules and implementation files.

```mermaid
graph LR
    subgraph "Core Framework"
        Core["core::Architecture"]
        Cfg["controlflow::Graph"]
        Sem["semantics::SemanticModel"]
    end

    subgraph "Interfaces"
        CLI["crates/binlex_tools/*"]
        Py["bindings/python/*"]
        IDA["plugins/ida/*"]
    end

    subgraph "Storage & Search"
        DB["databases::VectorDB"]
        Serv["server::BinlexServer"]
    end

    CLI --> Core
    Py --> Core
    IDA --> Serv
    Serv --> DB
    Core --> Cfg
    Cfg --> Sem
```
Sources: [src/lib.rs:23-50](), [Cargo.toml:72-86](), [README.md:82-97]()

## Integration Points

Binlex provides multiple interfaces for different user profiles:
- **Rust API**: For building high-performance analysis tools [README.md:57-62]().
- **Python Bindings**: PyO3-based bindings for rapid prototyping and data science [README.md:64-72]().
- **IDA Pro Plugin**: Integration for interactive reverse engineering [README.md:82-88]().
- **Docker**: Pre-configured environments for `binlex-server`, `binlex-web`, and `binlex-mcp` [README.md:90-97]().

For detailed API documentation, see [APIs and Interfaces](#3).

---

