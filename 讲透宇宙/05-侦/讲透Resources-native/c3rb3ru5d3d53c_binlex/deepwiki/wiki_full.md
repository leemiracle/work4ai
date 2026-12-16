# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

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
- [build.rs](build.rs)
- [crates/binlex_tools/binlex-web/src/assets/logo.svg](crates/binlex_tools/binlex-web/src/assets/logo.svg)
- [scripts/binlex-version.ps1](scripts/binlex-version.ps1)
- [scripts/binlex-version.sh](scripts/binlex-version.sh)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This document covers how to install and configure Binlex on different operating systems, including building from source, setting up Python bindings, and using the Docker deployment model. Binlex utilizes a specialized `xtask` build system to manage complex dependencies like LLVM.

## System Requirements

Binlex supports multiple platforms and architectures for binary trait extraction:

| Platform | Architectures | File Formats |
|----------|--------------|--------------|
| Windows | AMD64, I386, CIL | PE |
| Linux | AMD64, I386, CIL | ELF |
| macOS | AMD64, I386, CIL | Mach-O |

Sources: [README.md:39-43](), [Cargo.toml:10-18]()

## Build System Overview

Binlex uses a workspace-based Rust project structure. It includes a custom `xtask` crate to handle the vendoring and patching of `llvm-sys`, which is required for the semantic lifting and embedding subsystems.

### Build Architecture

The following diagram maps the build process to specific code entities and tools.

```mermaid
graph TD
    subgraph "xtask (Build Pre-processing)"
        XT["xtask/src/main.rs"] -- "patches" --> V["vendor/llvm-sys"]
        XT -- "fetches" --> R["Cargo Registry"]
    end

    subgraph "Workspace Build (Cargo)"
        W["Cargo.toml (Workspace)"] --> B_CLI["crates/binlex_tools/binlex"]
        W --> B_YARA["crates/binlex_tools/binlex-yara"]
        W --> B_HASH["crates/binlex_tools/binlex-hash"]
        W --> B_SYM["crates/binlex_tools/binlex-symbols"]
        W --> B_IMG["crates/binlex_tools/binlex-image"]
        W --> B_SRV["crates/binlex_tools/binlex-server"]
    end

    subgraph "Bindings & Plugins"
        PY["bindings/python/"] -- "maturin" --> WHL["Python Wheel"]
        IDA["plugins/ida/"] -- "pip" --> IDAP["IDA Plugin"]
    end

    XT -- "Required by" --> W
```

Sources: [xtask/src/main.rs:8-30](), [Cargo.toml:72-86](), [Makefile:1-51]()

## Building from Source

### Prerequisites

- **Rust Toolchain**: Stable version (2024 edition).
- **LLVM**: Version 22 (required for `llvm-sys` and `inkwell`).
- **Protoc**: Required for gRPC/Protocol Buffer components.
- **System Libs**: `libssl-dev`, `zstd`, `lz4`, `pkg-config`.

Sources: [.github/workflows/cicd.yml:37-39](), [.github/workflows/cicd.yml:121-131](), [Cargo.toml:4-5]()

### Build Steps

1.  **Initialize LLVM Vendor**: Run the `xtask` to patch the local `llvm-sys` dependency.
    ```bash
    cargo run --manifest-path xtask/Cargo.toml
    ```
    Sources: [README.md:60](), [xtask/src/main.rs:8-11]()

2.  **Build Workspace**: Compile the core library and all CLI tools.
    ```bash
    cargo build --release --workspace --exclude binlex-python
    ```
    Sources: [README.md:61](), [Makefile:2]()

### Python Bindings Setup

Binlex uses `maturin` to bridge Rust and Python.

```bash
cd bindings/python/
virtualenv -p python3 venv/
source venv/bin/activate
pip install maturin[patchelf]
maturin develop
```
Sources: [README.md:66-72]()

## Platform-Specific Installation

### Linux (Ubuntu/Debian)

Install LLVM 22 and development headers before building:
```bash
sudo apt-get install llvm-22-dev clang-22 libclang-common-22-dev
make deb
```
Sources: [.github/workflows/cicd.yml:131](), [Makefile:32-35]()

### Linux (Arch Linux)

Binlex provides a `PKGBUILD` that handles a specific linker issue where `makepkg` might discard `zstd` linkage. It uses a linker wrapper to ensure `--no-as-needed` is respected.
```bash
make zst
```
Sources: [PKGBUILD:18-35](), [Makefile:23-30]()

### macOS

Requires LLVM and Vulkan SDK (for `burn` framework acceleration).
```bash
brew install llvm zstd openssl@3 automake autoconf libtool
# Install Vulkan SDK for GPU acceleration support
```
Sources: [.github/workflows/cicd.yml:141-163]()

### Windows

Windows builds exclude `binlex-processor-vex` and related C-based dependencies due to compatibility constraints.
```bash
cargo build --release --workspace --exclude binlex-python --exclude binlex-processor-vex
```
Sources: [.github/workflows/cicd.yml:39]()

## Docker Deployment

For server-side deployments including the vector database and web UI, use Docker Compose.

```bash
# Start using local builds
docker compose -f compose.yml -f compose.local.yml up --build -d

# Start using pre-built images from Docker Hub
docker compose -f compose.yml -f compose.remote.yml up -d
```
Sources: [README.md:92-97]()

## Configuration

Binlex searches for a `binlex.toml` file in standard platform-specific directories.

| OS | Config Path |
|----|-------------|
| Linux | `$XDG_CONFIG_HOME/binlex/binlex.toml` or `~/.config/binlex/` |
| macOS | `~/Library/Application Support/binlex/` |
| Windows | `%APPDATA%\binlex\` |

Sources: [README.md:115-121]()

## Verification

To verify the installation and ensure the genetic lexing engine is functioning correctly:

1.  **Run Workspace Tests**:
    ```bash
    make test
    ```
    Sources: [Makefile:14-15]()

2.  **Verify CLI**:
    ```bash
    ./target/release/binlex --help
    ```
    Sources: [README.md:47]()

3.  **Check Version**:
    ```bash
    ./scripts/binlex-version.sh
    ```
    Sources: [scripts/binlex-version.sh:1-24]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)
- [crates/binlex_tools/binlex-web/src/assets/logo.svg](crates/binlex_tools/binlex-web/src/assets/logo.svg)
- [src/controlflow/block.rs](src/controlflow/block.rs)
- [src/controlflow/function.rs](src/controlflow/function.rs)
- [src/controlflow/graph.rs](src/controlflow/graph.rs)
- [src/controlflow/instruction.rs](src/controlflow/instruction.rs)
- [src/controlflow/mod.rs](src/controlflow/mod.rs)
- [src/genetics/allelepair.rs](src/genetics/allelepair.rs)
- [src/genetics/chromosome.rs](src/genetics/chromosome.rs)
- [src/genetics/gene.rs](src/genetics/gene.rs)

</details>



This page explains the fundamental concepts behind Binlex's genetic approach to binary code analysis. It covers how binary code structures are represented as genetic traits, how these traits are organized hierarchically, and how control flow is modeled for similarity workflows.

## Genetic Hierarchy

Binlex represents binary code using a biological genomics metaphor, organizing code structures into a hierarchical system. This representation enables systematic pattern-level comparison and signature generation across large sample sets [README.md:27-27]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        B3["Function [src/controlflow/function.rs]"]
        B2["Block [src/controlflow/block.rs]"]
        B1["Instruction [src/controlflow/instruction.rs]"]
    end
    
    subgraph "Genetic Space"
        G1["Genome (Trait)"]
        G2["Chromosome [src/genetics/chromosome.rs]"]
        G3["AllelePair [src/genetics/allelepair.rs]"]
        G4["Gene [src/genetics/gene.rs]"]
    end

    B3 --> G1
    B2 --> G1
    B1 --> G1
    G1 --> G2
    G2 --> G3
    G3 --> G4
```

Sources:
- [README.md:27-27]()
- [src/controlflow/mod.rs:30-36]()
- [src/genetics/chromosome.rs:69-74]()

### Genes and Allele Pairs

The smallest unit in Binlex's genetic system is the `Gene`, representing a single nibble (4 bits) of binary data. A `Gene` can either be a concrete value or a wildcard [src/genetics/gene.rs:28-38](). Two genes form an `AllelePair`, which represents a full byte of code or data [src/genetics/allelepair.rs:29-34]().

```mermaid
classDiagram
    class Gene {
        +GeneKind kind
        +Option~u8~ value
        +usize number_of_mutations
        +is_wildcard() bool
        +is_value() bool
        +from_char(c: char)
        +to_char() String
    }
    
    class AllelePair {
        +Gene high
        +Gene low
        +usize number_mutations
        +mutate(high: Gene, low: Gene)
        +to_string() String
    }

    AllelePair "1" *-- "2" Gene : high/low nibbles
```

Sources:
- [src/genetics/gene.rs:28-38]()
- [src/genetics/allelepair.rs:29-34]()

### Chromosomes

A `Chromosome` represents a sequence of code (instructions, blocks, or functions). It encapsulates the raw bytes, a wildcard mask, and various analytical traits like entropy and similarity hashes [src/genetics/chromosome.rs:38-65]().

For details, see [Genetic Representation](#2.1).

## Control Flow Model

Binlex constructs a graph-based representation of binary code to facilitate trait extraction. The `Graph` struct manages the relationship between `Instruction`, `Block`, and `Function` entities [src/controlflow/graph.rs:25-30]().

### Hierarchy and Scoring
1.  **Instruction**: The atomic unit, including mnemonic and operand details [src/controlflow/instruction.rs:101-110]().
2.  **Block**: A basic block of instructions, containing successor and predecessor references [src/controlflow/block.rs:54-86]().
3.  **Function**: A collection of blocks. Binlex identifies whether functions are contiguous or non-contiguous in the binary [src/controlflow/function.rs:53-106]().

Binlex utilizes a **Markov-derived importance scoring system** to weight the significance of specific blocks within a function's control flow [src/controlflow/function.rs:102-104]().

For details, see [Control Flow Analysis](#2.2).

## Instruction Semantics

To bridge the gap between raw disassembly and high-level analysis, Binlex includes a semantic IR layer. This layer models the effects of instructions on the CPU state, including registers and memory [src/controlflow/instruction.rs:131-159]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        D["Disassembly (e.g., 'mov eax, 1')"]
    end

    subgraph "Code Entity Space"
        S["Semantic [src/semantics/mod.rs]"]
        E["SemanticEffect [src/semantics/mod.rs]"]
        T["SemanticTerminator [src/semantics/mod.rs]"]
    end

    D --> S
    S --> E
    S --> T
```

The system tracks `SemanticStatus` (Complete or Partial) to indicate the fidelity of the lifted instruction [src/controlflow/instruction.rs:44-47]().

For details, see [Instruction Semantics](#2.3).

## Similarity and Trait Extraction Pipeline

The primary workflow of Binlex involves extracting traits into a JSON format that includes multiple hashing algorithms for similarity comparison:

| Trait Type | Implementation | Purpose |
| :--- | :--- | :--- |
| **Fuzzy Hash** | `SSDeep`, `TLSH` | Finding similar code with minor variations [src/controlflow/block.rs:98-106](). |
| **Locality Sensitive** | `MinHash32` | Clustering large sets of similar functions [src/controlflow/function.rs:96-98](). |
| **Exact Hash** | `SHA256` | Identifying identical code segments [src/controlflow/instruction.rs:53-55](). |
| **Genetic Pattern** | `Chromosome` | Generating YARA-compatible wildcard patterns [src/genetics/chromosome.rs:38-40](). |

Sources:
- [src/controlflow/function.rs:53-119]()
- [src/controlflow/block.rs:54-121]()
- [src/genetics/chromosome.rs:38-65]()

---

# Page: Genetic Representation

# Genetic Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/src/formats/file.rs](bindings/python/src/formats/file.rs)
- [bindings/python/src/genetics/chromosome.rs](bindings/python/src/genetics/chromosome.rs)
- [src/controlflow/mod.rs](src/controlflow/mod.rs)
- [src/genetics/allelepair.rs](src/genetics/allelepair.rs)
- [src/genetics/chromosome.rs](src/genetics/chromosome.rs)
- [src/genetics/gene.rs](src/genetics/gene.rs)
- [src/genetics/mod.rs](src/genetics/mod.rs)
- [src/hashing/minhash.rs](src/hashing/minhash.rs)
- [src/hashing/sha256.rs](src/hashing/sha256.rs)
- [src/hashing/tlsh.rs](src/hashing/tlsh.rs)

</details>



This document details how Binlex represents binary code using genetic concepts. By mapping binary data to a biological hierarchy—genomes, chromosomes, allele pairs, and genes—Binlex enables fuzzy matching, similarity analysis, and robust YARA rule generation.

## Genetic Hierarchy

Binlex treats code entities (Instructions, Blocks, and Functions) as genetic containers. At the lowest level, binary data is decomposed into nibbles (genes) which aggregate into bytes (allele pairs), forming sequences (chromosomes).

```mermaid
classDiagram
    direction TB
    class "Chromosome" {
        -Vec~u8~ raw_bytes
        -Vec~u8~ wildcard_mask
        -usize number_of_mutations
        +pattern() String
        +allelepairs() Vec~AllelePair~
        +mutate(raw_bytes, wildcard_mask)
    }
    class "AllelePair" {
        +Gene high
        +Gene low
        +usize number_mutations
        +mutate(high, low)
        +genes() Vec~Gene~
    }
    class "Gene" {
        +GeneKind kind
        +Option~u8~ value
        +usize number_of_mutations
        +is_wildcard() bool
        +mutate(char)
    }
    class "GeneKind" {
        <<enumeration>>
        Wildcard
        Value
    }
    Chromosome "1" *-- "many" AllelePair : represents sequence
    AllelePair "1" *-- "2" Gene : consists of
    Gene *-- GeneKind : typed as
```

Sources:
- [src/genetics/chromosome.rs:68-74]()
- [src/genetics/allelepair.rs:29-34]()
- [src/genetics/gene.rs:27-38]()

## Component Definitions

### Genes and Allele Pairs
A `Gene` represents a single hexadecimal nibble (4 bits). It can either be a concrete `Value` or a `Wildcard` [src/genetics/gene.rs:35-38](). An `AllelePair` combines two `Gene` structures (high and low nibbles) to represent a single byte [src/genetics/allelepair.rs:30-34]().

### Chromosomes
The `Chromosome` struct is the primary unit of similarity. It stores the `raw_bytes` and a corresponding `wildcard_mask` [src/genetics/chromosome.rs:70-71]().
- **Masking**: Wildcard bits in the mask indicate which bits of the raw bytes should be ignored during analysis.
- **Mutations**: Every component in the hierarchy tracks `number_of_mutations`, allowing the engine to monitor how patterns evolve during optimization or normalization passes [src/genetics/chromosome.rs:150-160](), [src/genetics/gene.rs:80-82]().

## Pattern Mapping

Binlex bridges the gap between raw binary data and human-readable YARA patterns by mapping `AllelePair` sequences to strings.

```mermaid
graph TD
    subgraph "Natural Language Space (YARA)"
        P["Pattern: '55?1??'"]
    end
    subgraph "Code Entity Space (Binlex)"
        C["Chromosome"]
        AP1["AllelePair(55)"]
        AP2["AllelePair(?1)"]
        AP3["AllelePair(??)"]
        G1["Gene(Value:5)"]
        G2["Gene(Wildcard)"]
    end
    P -->|"Chromosome::from_pattern"| C
    C --> AP1
    C --> AP2
    C --> AP3
    AP2 --> G1
    AP2 --> G2
```

Sources:
- [src/genetics/chromosome.rs:93-96]()
- [src/genetics/chromosome.rs:130-139]()
- [src/genetics/allelepair.rs:59-79]()

## Similarity Analysis and Hashing

Chromosomes are processed into various hash formats to support different types of similarity detection. These hashes are typically calculated on the "masked" bytes—where wildcarded bits are zeroed out to ensure consistent signatures [src/genetics/chromosome.rs:44-46]().

| Method | Implementation | Purpose |
| :--- | :--- | :--- |
| **MinHash** | `MinHash32` | Approximate set similarity (Jaccard) using shingles [src/hashing/minhash.rs:37-50](). |
| **TLSH** | `TLSH` | Locality Sensitive Hashing for finding near-duplicates [src/hashing/tlsh.rs:31-36](). |
| **SSDeep** | `SSDeep` | Context-triggered piecewise hashing (CTPH) for fuzzy matching. |
| **SHA-256** | `SHA256` | Exact match verification for masked patterns [src/hashing/sha256.rs:31-33](). |

```mermaid
graph LR
    subgraph "Chromosome Data"
        RB["Raw Bytes"]
        WM["Wildcard Mask"]
    end
    subgraph "Normalization"
        MB["Masked Bytes (Wildcards Zeroed)"]
    end
    subgraph "Feature Extraction"
        MH["MinHash32"]
        TL["TLSH"]
        SD["SSDeep"]
        SH["SHA256"]
    end
    RB & WM --> MB
    MB --> MH & TL & SD & SH
```

Sources:
- [src/genetics/chromosome.rs:38-65]()
- [src/hashing/minhash.rs:114-136]()
- [src/hashing/tlsh.rs:90-97]()
- [src/hashing/sha256.rs:91-93]()

## Data Flow for YARA Generation

When generating YARA rules, Binlex utilizes the `ChromosomeJson` structure to export metadata. This structure includes the rendered YARA-compatible string, the hex-encoded mask, and the resulting similarity vectors [src/genetics/chromosome.rs:38-65]().

1.  **Extraction**: Disassembled instructions or blocks are converted into `Chromosome` objects.
2.  **Masking**: Architecture-specific lifters identify immediate values or displacements to be wildcarded.
3.  **Vectorization**: The `vector()` method converts the chromosome into a byte array suitable for distance calculations in vector databases like LanceDB [src/genetics/chromosome.rs:47-49]().
4.  **Serialization**: The data is serialized via `serde` for consumption by the `binlex-yara` tool or the web UI [src/genetics/chromosome.rs:37-38]().

Sources:
- [src/genetics/chromosome.rs:38-65]()
- [bindings/python/src/genetics/chromosome.rs:111-115]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/controlflow.md](docs/controlflow.md)
- [src/controlflow/block.rs](src/controlflow/block.rs)
- [src/controlflow/function.rs](src/controlflow/function.rs)
- [src/controlflow/graph.rs](src/controlflow/graph.rs)
- [src/controlflow/instruction.rs](src/controlflow/instruction.rs)
- [src/disassemblers/arm64/disassembler.rs](src/disassemblers/arm64/disassembler.rs)
- [src/disassemblers/mod.rs](src/disassemblers/mod.rs)
- [src/disassemblers/x86/disassembler.rs](src/disassemblers/x86/disassembler.rs)
- [tests/test_block_split.rs](tests/test_block_split.rs)
- [tests/test_instruction_semantics_json.rs](tests/test_instruction_semantics_json.rs)

</details>



This document explains how Binlex analyzes and represents program control flow structures, including the hierarchical relationship between instructions, basic blocks, and functions, as well as the mechanisms for CFG construction and importance scoring.

## Overview

Binlex models disassembly as a control flow graph (CFG) built from a hierarchy of four primary object types. This structure provides the foundation for similarity analysis, semantic lifting, and processor output attachment.

```mermaid
graph TD
    subgraph "Control Flow Hierarchy"
        Graph["Graph (Container)"] --> Function["Function (Entry Point)"]
        Function --> Block["Block (Basic Block)"]
        Block --> Instruction["Instruction (Atomic Unit)"]
    end

    subgraph "Natural Language to Code Entity Mapping"
        Hierarchy["Hierarchy Level"] -- "Represented by" --> Entity["Code Entity"]
        Hierarchy1["Global Analysis"] -- "Graph" --> GraphClass["src/controlflow/graph.rs: Graph"]
        Hierarchy2["Subroutine"] -- "Function" --> FunctionClass["src/controlflow/function.rs: Function"]
        Hierarchy3["Straight-line Code"] -- "Block" --> BlockClass["src/controlflow/block.rs: Block"]
        Hierarchy4["Opcode/Operands"] -- "Instruction" --> InstructionClass["src/controlflow/instruction.rs: Instruction"]
    end
```

Sources:
- [docs/controlflow.md:3-21]()
- [src/controlflow/graph.rs:435-442]()
- [src/controlflow/function.rs:488-490]()

## The Graph Container

The `Graph` class is the top-level container for a disassembled input. It manages the state of disassembly using `GraphQueue` structures, which track addresses through various stages (pending, processed, valid, or invalid).

```mermaid
classDiagram
    class Graph {
        +architecture: Architecture
        +listing: SkipMap~u64, Instruction~
        +blocks: GraphQueue
        +functions: GraphQueue
        +instructions: GraphQueue
        +config: Configuration
        +get_instruction(address) Instruction
    }

    class GraphQueue {
        +queue: SegQueue~u64~
        +processed: SkipSet~u64~
        +valid: SkipSet~u64~
        +invalid: SkipSet~u64~
        +pending: SkipSet~u64~
        +enqueue(address)
        +insert_invalid(address)
    }

    Graph "1" *-- "3" GraphQueue : manages
```

Sources:
- [src/controlflow/graph.rs:70-81]()
- [src/controlflow/graph.rs:435-442]()
- [docs/controlflow.md:31-41]()

## Basic Block Analysis and Splitting

A `Block` represents a basic block: an ordered sequence of instructions with one entry point and one exit point. Binlex performs **block splitting** when a new branch target is discovered that points into the middle of an existing block.

### Block Splitting Mechanism
If the disassembler encounters an address that is already part of a processed block but is now identified as a branch target, the existing block is truncated, and a new block is started at that address to maintain basic block integrity.

```mermaid
graph LR
    subgraph "Block Splitting (Code Entity Space)"
        B1["Original Block (0x1000-0x1010)"]
        Target["New Branch Target: 0x1005"]
        Split["split_successor()"]
        
        B1 --> Split
        Target --> Split
        
        Split --> B1_New["Block A (0x1000-0x1004)"]
        Split --> B2_New["Block B (0x1005-0x1010)"]
    end
```

Sources:
- [src/controlflow/block.rs:53-121]()
- [src/disassemblers/x86/disassembler.rs:183-210]()
- [tests/test_block_split.rs:49-68]()

## Function Analysis

A `Function` in Binlex is defined by its control flow structure rather than just a range of bytes. This allows for the representation of both **contiguous** and **non-contiguous** functions (e.g., functions with cold blocks or tail-call optimizations).

### Contiguous vs. Non-Contiguous
- **Contiguous**: All blocks follow a linear address space without gaps.
- **Non-Contiguous**: Blocks are scattered; the function identity is maintained by the `Graph` tracking block-to-function relationships.

| Property | Description | Code Reference |
| :--- | :--- | :--- |
| **Cyclomatic Complexity** | $E - N + 2P$ where $E$ is edges and $N$ is blocks. | [src/controlflow/function.rs:566-571]() |
| **Contiguous Flag** | Boolean indicating if the byte range is unbroken. | [src/controlflow/function.rs:106-106]() |
| **Markov Scores** | Importance scores for blocks within the function. | [src/controlflow/function.rs:102-104]() |

Sources:
- [src/controlflow/function.rs:53-119]()
- [docs/controlflow.md:198-214]()
- [tests/test_block_split.rs:71-111]()

## Markov Importance Scoring

Binlex implements a Markov-derived importance scoring system for basic blocks within a function. This system models the function as a state machine where blocks are states and control flow edges are transitions. Blocks that are central to the function's control flow (e.g., frequently targeted or part of complex loops) receive higher scores.

The scores are stored in the `markov` field of `FunctionJson` as a map of block addresses to floating-point values.

Sources:
- [src/controlflow/function.rs:102-104]()
- [src/controlflow/function.rs:728-730]()

## Instruction Representation

The `Instruction` is the atomic unit of the CFG. It stores not only the raw bytes and disassembly but also semantic metadata used for lifting and symbolic execution.

- **Control Flow Properties**: Instructions track if they are jumps (`is_jump`), calls (`is_call`), or returns (`is_ret`).
- **Targets**: Branch and fallthrough targets are tracked via the `to` and `fallthrough` fields.

Sources:
- [src/controlflow/instruction.rs:181-220]()
- [src/disassemblers/x86/disassembler.rs:117-164]()

## Summary of Metrics

| Entity | Key Metrics | Source |
| :--- | :--- | :--- |
| **Instruction** | Address, Size, Mnemonic, Operands | [src/controlflow/instruction.rs:181-220]() |
| **Block** | Edge Count, Instruction Count, Entropy | [src/controlflow/block.rs:54-121]() |
| **Function** | Cyclomatic Complexity, Avg Instructions/Block, Markov Scores | [src/controlflow/function.rs:53-119]() |

Sources:
- [src/controlflow/function.rs:80-86]()
- [src/controlflow/block.rs:69-94]()

---

# Page: Instruction Semantics

# Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/project/binlex/semantics/__init__.py](bindings/python/project/binlex/semantics/__init__.py)
- [bindings/python/project/binlex/semantics/__init__.pyi](bindings/python/project/binlex/semantics/__init__.pyi)
- [bindings/python/src/semantics/mod.rs](bindings/python/src/semantics/mod.rs)
- [docs/semantics.md](docs/semantics.md)
- [src/disassemblers/arm64/translate.rs](src/disassemblers/arm64/translate.rs)
- [src/disassemblers/cil/disassembler.rs](src/disassemblers/cil/disassembler.rs)
- [src/disassemblers/x86/translate.rs](src/disassemblers/x86/translate.rs)
- [src/lifters/llvm/prepare.rs](src/lifters/llvm/prepare.rs)
- [src/semantics/ir/instruction.rs](src/semantics/ir/instruction.rs)
- [src/semantics/ir/mod.rs](src/semantics/ir/mod.rs)
- [src/semantics/ir/normalize.rs](src/semantics/ir/normalize.rs)
- [src/semantics/ir/validate.rs](src/semantics/ir/validate.rs)
- [src/semantics/mod.rs](src/semantics/mod.rs)
- [tests/test_instruction_semantics.rs](tests/test_instruction_semantics.rs)

</details>



Instruction Semantics in Binlex represent the intermediate representation (IR) layer that bridges raw disassembly with high-level analysis tasks such as symbolic execution and IR lifting. This layer provides a declarative, architecture-agnostic model of an instruction's side effects, control flow transitions, and register/memory interactions.

## Semantic Model

The core of the semantic layer is the `Semantic` struct [src/semantics/ir/instruction.rs:57-71](), which encapsulates the complete behavior of a single instruction.

### Key Components

| Component | Type | Description |
| :--- | :--- | :--- |
| **Status** | `SemanticStatus` | Indicates if the semantics are `Complete` or `Partial` [src/semantics/ir/instruction.rs:134-137](). |
| **Effects** | `Vec<SemanticEffect>` | A list of state changes (e.g., register updates, memory stores) [src/semantics/ir/instruction.rs:204-266](). |
| **Terminator** | `SemanticTerminator` | Defines how control flow exits the instruction (e.g., Jump, Branch, Call) [src/semantics/ir/instruction.rs:341-365](). |
| **Temporaries** | `Vec<SemanticTemporary>` | Intermediate variables used within the instruction's logic [src/semantics/ir/instruction.rs:149-154](). |
| **Diagnostics** | `Vec<SemanticDiagnostic>` | Error or warning metadata, mandatory for `Partial` status [src/semantics/ir/instruction.rs:383-392](). |

### Semantic Architecture Diagram
This diagram illustrates how the `Semantic` model organizes data from architecture-specific disassemblers into the unified IR.

Title: Semantic Model Data Flow
```mermaid
graph TD
    subgraph "Disassembly Space"
        A["InstructionRecord"] --> B["InstructionDetailX86/Cil/Arm64"]
    end

    subgraph "Code Entity Space"
        B --> C["Semantic [src/semantics/ir/instruction.rs]"]
        C --> D["SemanticEffect [src/semantics/ir/instruction.rs]"]
        C --> E["SemanticTerminator [src/semantics/ir/instruction.rs]"]
        C --> F["SemanticLocation [src/semantics/ir/instruction.rs]"]
        
        D --> G["SemanticExpression [src/semantics/ir/instruction.rs]"]
        E --> G
        F --> G
    end

    subgraph "Status & Diagnostics"
        C --> H["SemanticStatus [src/semantics/ir/instruction.rs]"]
        C --> I["SemanticDiagnostic [src/semantics/ir/instruction.rs]"]
    end
```
Sources: [src/semantics/ir/instruction.rs:57-392](), [src/disassemblers/x86/translate.rs:123-135](), [src/disassemblers/cil/disassembler.rs:185-196]()

## Semantic IR Elements

### Locations and Expressions
*   **SemanticLocation**: Represents a storage destination or source, including `Register`, `Flag`, `ProgramCounter`, `Temporary`, and various `Memory` types (Indexed, Stack, or Addressed) [src/semantics/ir/instruction.rs:157-188]().
*   **SemanticExpression**: Represents a computation. It includes constants, arithmetic operations (`Binary`, `Unary`), type conversions (`Cast`), and memory loads [src/semantics/ir/instruction.rs:268-339]().

### Effects and Terminators
*   **SemanticEffect**: Discrete actions such as `Set` (assigning an expression to a location), `Store` (writing to memory), `Push`/`Pop`, and `Intrinsic` calls [src/semantics/ir/instruction.rs:204-266]().
*   **SemanticTerminator**: Defines the instruction's exit edge. `FallThrough` is used for sequential execution, while `Branch` handles conditional logic with `true_target` and `false_target` expressions [src/semantics/ir/instruction.rs:341-365]().

Sources: [src/semantics/ir/instruction.rs:157-365]()

## Validation and Normalization

To ensure IR consistency before lifting or symbolic execution, Binlex employs a validation and normalization pipeline.

1.  **Validation**: The `validate_instruction_semantics` function [src/semantics/ir/validate.rs:7-37]() enforces rules such as:
    *   `Complete` semantics must not have diagnostics [src/semantics/ir/validate.rs:9-13]().
    *   `Partial` semantics must have at least one diagnostic [src/semantics/ir/validate.rs:14-18]().
    *   Locations and expressions must have non-zero bit widths [src/semantics/ir/validate.rs:23-29]().
2.  **Normalization**: The `normalize_instruction_semantics` function [src/semantics/ir/normalize.rs:5-16]() recursively traverses the IR to standardize expressions and locations, ensuring a canonical form for analysis.

Sources: [src/semantics/ir/validate.rs:7-37](), [src/semantics/ir/normalize.rs:5-16]()

## Architecture-Specific Semantics

Semantics are bridged from disassembly via architecture-specific "Views":

*   **x86/AMD64**: Uses `InstructionDetailX86` and `X86OperandView` to translate Capstone-decoded instructions into semantic IR [src/disassemblers/x86/translate.rs:54-135]().
*   **ARM64**: Follows a similar pattern to x86, mapping registers and memory operands to `SemanticLocation`.
*   **CIL (.NET)**: Uses `InstructionDetailCil` to represent stack-based VM operations in the register-like semantic IR [src/disassemblers/cil/disassembler.rs:185-196]().

### Example: Semantic Translation Flow
Title: x86 to Semantic IR Translation
```mermaid
graph LR
    subgraph "Natural Language Space"
        Mnemonic["'adc eax, ebx'"]
    end

    subgraph "Code Entity Space"
        Capstone["Insn [capstone]"] -- "semantic_instruction_view" --> Detail["InstructionDetailX86 [src/semantics/x86/mod.rs]"]
        Detail -- "Translation Logic" --> Sem["Semantic [src/semantics/ir/instruction.rs]"]
        
        Sem --> Effect["SemanticEffect::Set"]
        Effect --> Loc["SemanticLocation::Register('eax')"]
        Effect --> Expr["SemanticOperationBinary::AddWithCarry"]
    end
```
Sources: [src/disassemblers/x86/translate.rs:118-135](), [tests/test_instruction_semantics.rs:106-113]()

## Python API

The semantics layer is fully exposed to Python via PyO3 bindings, allowing for programmatic inspection and construction of IR.

*   **Classes**: `Semantic`, `SemanticEffect`, `SemanticExpression`, `SemanticLocation` [bindings/python/src/semantics/mod.rs:100-243]().
*   **CPU/ABI Models**: Python users can define declarative CPU models using `SemanticCpu` and `SemanticAbi` [bindings/python/project/binlex/semantics/__init__.py:29-172]().
*   **Usage**: Semantics can be retrieved from an `InstructionRecord` or constructed manually for custom lifters [bindings/python/project/binlex/semantics/__init__.py:174-222]().

Sources: [bindings/python/src/semantics/mod.rs:1-243](), [bindings/python/project/binlex/semantics/__init__.py:1-245]()

---

# Page: APIs and Interfaces

# APIs and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)
- [bindings/python/project/binlex/__init__.py](bindings/python/project/binlex/__init__.py)
- [bindings/python/project/binlex/__init__.pyi](bindings/python/project/binlex/__init__.pyi)
- [bindings/python/src/lib.rs](bindings/python/src/lib.rs)
- [crates/binlex_tools/binlex-web/src/assets/logo.svg](crates/binlex_tools/binlex-web/src/assets/logo.svg)
- [src/lib.rs](src/lib.rs)

</details>



This page provides a high-level overview of the different ways to interact with the Binlex framework. Binlex is designed as a multi-layered system, offering everything from low-level Rust primitives to high-level Python bindings and specialized command-line utilities.

## Interface Overview

Binlex exposes its genetic trait extraction and binary analysis capabilities through four primary interfaces. Each interface is tailored for specific use cases, ranging from manual research to automated pipeline integration.

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["binlex-cli suite"]
        RAPI["Rust API (binlex crate)"]
        PAPI["Python API (PyO3 bindings)"]
    end

    subgraph "Core Logic [src/lib.rs]"
        CFG["controlflow"]
        SEM["semantics"]
        GEN["genetics"]
        LIFT["lifters"]
    end

    subgraph "Data & Config"
        CONF["Configuration [config.rs]"]
        VDB["Vector DB / Server"]
    end

    CLI --> CONF
    RAPI --> CONF
    PAPI --> CONF
    
    CLI --> CFG
    RAPI --> CFG
    PAPI --> CFG
    
    CFG --> SEM
    SEM --> LIFT
    LIFT --> GEN
    GEN --> VDB
```

Sources: [src/lib.rs:23-50](), [README.md:29-38]()

---

## [Command Line Interface](#3.1)

The Binlex CLI suite consists of several specialized tools designed for "Unix-style" piping and automation. These tools typically consume binary files and emit JSON traits, which can be further processed by utilities like `jq`.

*   **`binlex`**: The primary engine for trait extraction (instructions, blocks, functions).
*   **`binlex-yara`**: Generates YARA rules from extracted genetic patterns.
*   **`binlex-hash`**: A utility for calculating specialized hashes (MinHash, TLSH, SHA256).
*   **`binlex-symbols`**: Ingests and converts symbol information for trait enrichment.
*   **`binlex-image`**: Generates visual representations (bitmaps, entropy maps) of binaries.

For details, see [Command Line Interface](#3.1).

Sources: [README.md:45-54]()

---

## [Rust API](#3.2)

The Rust API is the native interface for the Binlex framework, located in the core `binlex` crate. It provides the most performant access to the analysis pipeline and is the foundation upon which all other interfaces are built.

Key components of the Rust API include:
*   **`Configuration`**: The central object managing analysis toggles and processor settings.
*   **`ControlFlow`**: Traits and structures for building and traversing the Graph/Function/Block hierarchy.
*   **`Processor`**: An extensible trait for implementing custom analysis logic that hooks into the extraction lifecycle.

For details, see [Rust API](#3.2).

Sources: [src/lib.rs:26-42](), [src/lib.rs:56-61]()

---

## [Python API](#3.3)

Binlex provides comprehensive Python bindings generated via PyO3. These bindings allow security researchers to perform complex binary analysis, symbolic execution, and IR lifting within Python scripts or Jupyter notebooks.

The Python package `binlex` mirrors the Rust crate structure:
*   **`binlex.controlflow`**: Manage CFGs and genetic hierarchies.
*   **`binlex.lifters`**: Access LLVM and VEX lifting backends.
*   **`binlex.symbolic`**: Interface with the symbolic execution engine.

For details, see [Python API](#3.3).

Sources: [bindings/python/src/lib.rs:78-114](), [bindings/python/project/binlex/__init__.py:31-56]()

---

## [Configuration](#3.4)

Binlex behavior is governed by a unified configuration system. This system allows users to fine-tune the granularity of trait extraction, enable or disable specific lifters, and configure communication with the Binlex Server.

| Interface | Configuration Method |
| :--- | :--- |
| **CLI** | TOML file (default or via `--config`) |
| **Rust** | `binlex::Configuration` struct |
| **Python** | `binlex.Configuration` class |
| **Environment** | `BINLEX_CONFIG` environment variables |

For details, see [Configuration](#3.4).

Sources: [src/lib.rs:56-57](), [README.md:115-121]()

---

## Code Entity Mapping

The following diagram bridges the high-level interface concepts to the specific code entities defined in the `binlex` and `binlex-python` libraries.

```mermaid
graph LR
    subgraph "Python Entity Space"
        PY_CFG["binlex.Configuration"]
        PY_ARCH["binlex.Architecture"]
        PY_SEM["binlex.semantics"]
    end

    subgraph "Rust Entity Space"
        RS_CFG["binlex::config::Configuration"]
        RS_ARCH["binlex::core::Architecture"]
        RS_SEM["binlex::semantics::*"]
        RS_PROC["binlex::processor::Processor"]
    end

    PY_CFG <--> RS_CFG
    PY_ARCH <--> RS_ARCH
    PY_SEM <--> RS_SEM
    
    RS_CFG --> RS_PROC
    RS_SEM --> RS_PROC
```

Sources: [bindings/python/src/lib.rs:104-110](), [src/lib.rs:26-46]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/project/binlex/rules.py](bindings/python/project/binlex/rules.py)
- [bindings/python/project/binlex/rules.pyi](bindings/python/project/binlex/rules.pyi)
- [bindings/python/src/formats/symbol.rs](bindings/python/src/formats/symbol.rs)
- [bindings/python/src/rules/yara.rs](bindings/python/src/rules/yara.rs)
- [crates/binlex_tools/binlex-symbols/src/main.rs](crates/binlex_tools/binlex-symbols/src/main.rs)
- [crates/binlex_tools/binlex-web/src/includes/web_search.inc.rs](crates/binlex_tools/binlex-web/src/includes/web_search.inc.rs)
- [crates/binlex_tools/binlex-web/src/main.rs](crates/binlex_tools/binlex-web/src/main.rs)
- [crates/binlex_tools/binlex/src/main.rs](crates/binlex_tools/binlex/src/main.rs)
- [src/formats/symbol.rs](src/formats/symbol.rs)
- [src/imaging/mod.rs](src/imaging/mod.rs)
- [src/rules/mod.rs](src/rules/mod.rs)
- [src/rules/yara.rs](src/rules/yara.rs)

</details>



The Binlex tool suite provides a comprehensive set of command-line utilities for binary genetic analysis, trait extraction, and rule generation. These tools are designed to work together in a pipeline, often communicating via JSON over standard streams.

## Tool Suite Overview

The framework consists of several specialized binaries:

*   `binlex`: The primary engine for disassembly, control flow analysis, and genetic trait extraction.
*   `binlex-yara`: Generates YARA rules from extracted traits and provides scanning capabilities.
*   `binlex-symbols`: Extracts symbols from various formats (ELF, MachO, PDB, Rizin) to seed the analysis.
*   `binlex-image`: Renders binary data into visual representations (PNG, SVG, Terminal).
*   `binlex-hash`: Specialized hashing utility for binary entities.
*   `binlex-test`: Diagnostic and testing utility for the Binlex environment.

```mermaid
graph TD
    subgraph "Input_Sources"
        Binary["Binary_File"]
        PDB["PDB_File"]
        Rizin["Rizin_JSON"]
    end

    subgraph "Extraction_Layer"
        Symbols["binlex-symbols"]
        Main["binlex"]
    end

    subgraph "Processing_Layer"
        Yara["binlex-yara"]
        Image["binlex-image"]
        JQ["jq_Filters"]
    end

    Binary --> Main
    Binary --> Symbols
    PDB --> Symbols
    Rizin --> Symbols
    Symbols -- "SymbolJson" --> Main
    Main -- "Trait_JSON" --> Yara
    Main -- "Trait_JSON" --> Image
    Main -- "Trait_JSON" --> JQ
```

Sources: [crates/binlex_tools/binlex/src/main.rs:75-115](), [crates/binlex_tools/binlex-symbols/src/main.rs:52-58](), [src/imaging/mod.rs:32-37]()

## binlex (Primary Engine)

The `binlex` CLI is the core tool for trait extraction. It supports PE, ELF, and MachO formats across x86, x64, ARM64, and CIL architectures.

### Execution Flow
The tool follows a multi-stage pipeline, leveraging the `Configuration` struct to manage analysis depth and `Processor` plugins for extended functionality.

```mermaid
sequenceDiagram
    participant CLI as binlex::main
    participant Config as binlex::Configuration
    participant File as binlex::formats::File
    participant Dis as binlex::disassemblers::Disassembler
    participant Proc as binlex::processor::Processor

    CLI->>CLI: validate_args()
    CLI->>Config: apply_cli_overrides()
    CLI->>File: detect_format()
    CLI->>Dis: disassemble()
    loop For Each Trait
        Dis->>Proc: apply_output()
    end
    CLI->>CLI: print_stage_timing()
```

### Key CLI Arguments
| Option | Description | Code Reference |
| :--- | :--- | :--- |
| `-i, --input` | Path to the input binary. | [crates/binlex_tools/binlex/src/main.rs:83-84]() |
| `--stdin` | Read symbol JSON from piped input. | [crates/binlex_tools/binlex/src/main.rs:87-92]() |
| `-a, --architecture` | Force specific architecture (amd64, i386, cil, arm64). | [crates/binlex_tools/binlex/src/main.rs:93-94]() |
| `--processors` | Comma-separated list of enabled processor plugins. | [crates/binlex_tools/binlex/src/main.rs:113-114]() |
| `--minimal` | Strips metadata for smaller JSON output. | [crates/binlex_tools/binlex/src/main.rs:103-104]() |

Sources: [crates/binlex_tools/binlex/src/main.rs:75-115](), [crates/binlex_tools/binlex/src/main.rs:149-200]()

## binlex-symbols (Symbol Extraction)

This utility extracts function boundaries and names to improve `binlex` analysis accuracy. It can parse native symbols or import them from external tools.

### Supported Commands
*   `elf`: Extracts symbols from ELF `.symtab` and `.dynsym`. [crates/binlex_tools/binlex-symbols/src/main.rs:121-139]()
*   `macho`: Extracts symbols from MachO load commands and slices. [crates/binlex_tools/binlex-symbols/src/main.rs:141-162]()
*   `pdb`: Parses Windows PDB files, with optional MSVC demangling. [crates/binlex_tools/binlex-symbols/src/main.rs:164-195]()
*   `rizin`: Imports function lists from Rizin's `aflj` command output. [crates/binlex_tools/binlex-symbols/src/main.rs:197-210]()

### Data Structure: SymbolIoJson
The tool outputs `SymbolIoJson` objects, which `binlex` consumes via `--stdin`.
```rust
pub struct SymbolIoJson {
    pub type_: String,
    pub symbol_type: String,
    pub name: String,
    pub file_offset: Option<u64>,
    pub virtual_address: Option<u64>,
    // ...
}
```
Sources: [src/formats/symbol.rs:56-72](), [crates/binlex_tools/binlex-symbols/src/main.rs:52-58]()

## binlex-yara (Rule Generation)

`binlex-yara` interfaces with the `binlex::rules` module to transform extracted traits into YARA rules.

### Rule Construction Logic
The tool uses the `YARARule` and `YARARuleSet` structs to programmatically build rules.

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        R["binlex::rules::yara::Rule"]
        P["binlex::rules::yara::Pattern"]
        C["binlex::rules::yara::Condition"]
    end

    subgraph "Natural_Language_Space"
        Meta["Metadata (Tags/Comments)"]
        Strings["Hex/Text Patterns"]
        Logic["Boolean Logic"]
    end

    Meta --> R
    Strings --> P
    P --> R
    Logic --> C
    C --> R
    R --> Render["rule_text"]
```

Sources: [src/rules/yara.rs:107-121](), [src/rules/yara.rs:225-253](), [bindings/python/project/binlex/rules.py:86-116]()

## Pipeline Patterns with jq

Binlex is designed for "Unix-style" pipelines. Common patterns include filtering traits by genetic quality or specific attributes.

### Filtering by Architecture and Type
```bash
binlex -i sample.exe | jq 'select(.architecture == "x86_64" and .type == "function")'
```

### Generating YARA from Specific Symbols
```bash
binlex-symbols pdb -i sample.pdb --demangle-msvc-names | \
binlex -i sample.exe --stdin | \
jq -r '.trait' | \
binlex-yara --name "Extracted_Genetic_Rule"
```

### Visualizing High-Entropy Blocks
```bash
binlex -i sample.bin | \
jq 'select(.type == "block" and .entropy > 7.5)' | \
binlex-image --format terminal
```

Sources: [crates/binlex_tools/binlex/src/main.rs:42-45](), [src/imaging/mod.rs:32-35]()

## Diagnostic Tools

### binlex-test
Used to verify the environment and library integrity. It checks for:
1.  Disassembler backend availability (Capstone).
2.  Processor plugin registration.
3.  Architecture support.

Sources: [crates/binlex_tools/binlex/src/main.rs:167-170]()

---

# Page: Rust API

# Rust API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/project/binlex/__init__.py](bindings/python/project/binlex/__init__.py)
- [bindings/python/project/binlex/__init__.pyi](bindings/python/project/binlex/__init__.pyi)
- [bindings/python/src/controlflow/function.rs](bindings/python/src/controlflow/function.rs)
- [bindings/python/src/lib.rs](bindings/python/src/lib.rs)
- [crates/binlex_tools/binlex-test/src/commands/perf.rs](crates/binlex_tools/binlex-test/src/commands/perf.rs)
- [src/config/defaults.rs](src/config/defaults.rs)
- [src/config/io.rs](src/config/io.rs)
- [src/config/processors.rs](src/config/processors.rs)
- [src/config/schema.rs](src/config/schema.rs)
- [src/controlflow/block.rs](src/controlflow/block.rs)
- [src/controlflow/function.rs](src/controlflow/function.rs)
- [src/controlflow/graph.rs](src/controlflow/graph.rs)
- [src/controlflow/instruction.rs](src/controlflow/instruction.rs)
- [src/formats/elf.rs](src/formats/elf.rs)
- [src/formats/macho.rs](src/formats/macho.rs)
- [src/formats/pe.rs](src/formats/pe.rs)
- [src/lib.rs](src/lib.rs)
- [src/processor/api.rs](src/processor/api.rs)
- [src/processor/mod.rs](src/processor/mod.rs)
- [tests/test_lifters_llvm.rs](tests/test_lifters_llvm.rs)

</details>



The Rust API provides programmatic access to Binlex's core functionality, including binary format parsing, control flow graph (CFG) construction, semantic lifting, and genetic trait extraction. It is designed for high-performance analysis and is the foundation upon which the CLI and Python bindings are built.

## Core Structure and Data Flow

The Binlex API is centered around the `Graph` struct, which acts as a central repository for disassembled instructions and their relationships. Analysis entities like `Function` and `Block` are lightweight views into this graph.

### System Mapping: Code Entities

The following diagram bridges high-level analysis concepts to their specific implementation structs within the Rust codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        BinaryFile["Binary File (PE/ELF/MachO)"]
        CFG["Control Flow Graph"]
        Func["Function"]
        BBlock["Basic Block"]
        Inst["Instruction"]
        Trait["Genetic Trait (Chromosome)"]
    end

    subgraph "Code Entity Space"
        PE["PE [src/formats/pe.rs]"]
        ELF["ELF [src/formats/elf.rs]"]
        MACHO["MACHO [src/formats/macho.rs]"]
        Graph["Graph [src/controlflow/graph.rs]"]
        Function["Function [src/controlflow/function.rs]"]
        Block["Block [src/controlflow/block.rs]"]
        Instruction["Instruction [src/controlflow/instruction.rs]"]
        Chromosome["Chromosome [src/genetics/mod.rs]"]
    end

    BinaryFile --> PE
    BinaryFile --> ELF
    BinaryFile --> MACHO
    CFG --> Graph
    Func --> Function
    BBlock --> Block
    Inst --> Instruction
    Trait --> Chromosome

    Graph -- "contains" --> Instruction
    Function -- "references" --> Graph
    Block -- "references" --> Graph
```

Sources:
- [src/controlflow/graph.rs:22-30]()
- [src/controlflow/function.rs:51-119]()
- [src/controlflow/block.rs:53-121]()
- [src/controlflow/instruction.rs:101-110]()

## Configuration

Programmatic use of Binlex requires a `Configuration` object, which controls disassembly behavior, hashing algorithms (MinHash, SSDeep, TLSH), and lifter settings.

| Type | Source | Purpose |
| :--- | :--- | :--- |
| `Configuration` | [src/config/schema.rs:1-100]() | Primary configuration struct for all analysis components. |
| `Architecture` | [src/lib.rs:58-58]() | Enum defining target architectures (AMD64, I386, ARM64, CIL). |

Sources:
- [src/lib.rs:55-61]()
- [src/config/schema.rs:1-100]()

## Binary Format Parsing

Binlex uses the `lief` library internally to parse various executable formats. The API provides wrappers that expose executable sections, symbols, and entry points.

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant PE as "PE/ELF/MACHO Struct"
    participant Image as "Image Struct"
    
    App->>PE: new(bytes, config)
    PE->>PE: architecture()
    PE->>PE: entrypoint_virtual_addresses()
    PE->>PE: image()
    PE-->>Image: returns virtual memory map
```

Sources:
- [src/formats/pe.rs:59-65]()
- [src/formats/elf.rs:43-48]()
- [src/formats/macho.rs:45-50]()

## Control Flow and Disassembly

The analysis pipeline typically follows this flow:
1. Initialize a `Graph`.
2. Use a `Disassembler` to populate the `Graph` with `Instruction` records.
3. Identify `Block` and `Function` boundaries within the `Graph`.

### The Graph and Queues
The `Graph` uses `GraphQueue` to manage addresses during processing stages (valid, invalid, processed).

| Method | Source | Description |
| :--- | :--- | :--- |
| `Graph::new` | [src/controlflow/graph.rs:298-310]() | Initializes a graph for a specific architecture. |
| `Graph::insert_instruction` | [src/controlflow/graph.rs:408-415]() | Adds a disassembled instruction to the graph. |
| `Graph::set_block` | [src/controlflow/graph.rs:435-440]() | Marks an address as the start of a basic block. |
| `Graph::set_function` | [src/controlflow/graph.rs:490-499]() | Marks an address as a function entry point. |

Sources:
- [src/controlflow/graph.rs:70-81]()
- [src/controlflow/graph.rs:298-499]()

## Trait Extraction and Lifting

Once the `Graph` is populated, you can extract genetic traits (`Chromosome`) or lift code to Intermediate Representation (LLVM/VEX).

### Chromosome Generation
Chromosomes represent the "genetic" signature of an entity, incorporating wildcarded bytes (masks) for position-independent matching.

| Entity | Method | Source |
| :--- | :--- | :--- |
| `Instruction` | `chromosome()` | [src/controlflow/instruction.rs:278-315]() |
| `Block` | `chromosome()` | [src/controlflow/block.rs:646-654]() |
| `Function` | `chromosome()` | [src/controlflow/function.rs:795-816]() |

### Semantic Lifting
The `Lifter` trait provides an interface for converting instructions, blocks, or functions into LLVM IR.

```rust
// Example: Lifting a function to LLVM IR
let mut lifter = Lifter::from_architecture(Architecture::I386, config);
lifter.lift_function(&function, None).expect("Lift failed");
let ir = lifter.to_string();
```

Sources:
- [src/lifters/llvm.rs:5-10]()
- [tests/test_lifters_llvm.rs:102-139]()
- [src/controlflow/function.rs:39-42]()

## Common Workflows

### Disassembling a Byte Buffer
This example demonstrates creating a graph from raw bytes and extracting function information.

```rust
use binlex::{Architecture, Configuration};
use binlex::controlflow::{Graph, Function};

let config = Configuration::default();
let mut graph = Graph::new(Architecture::I386, config.clone());

// ... (Disassembly process populates the graph) ...

for func_addr in graph.functions_addresses() {
    let function = Function::new(func_addr, &graph).unwrap();
    println!("Function at 0x{:x}, Size: {}", function.address(), function.size());
}
```

Sources:
- [tests/test_lifters_llvm.rs:13-33]()
- [src/controlflow/graph.rs:298-310]()
- [src/controlflow/function.rs:501-541]()

### Serialization and Deserialization
Binlex entities support extensive JSON serialization for IPC or storage. The `FunctionJsonDeserializer` and `BlockJsonDeserializer` classes allow for rebuilding entity views from JSON strings.

Sources:
- [src/controlflow/function.rs:123-140]()
- [src/controlflow/block.rs:125-142]()
- [bindings/python/src/controlflow/function.rs:57-67]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/project/binlex/controlflow/__init__.py](bindings/python/project/binlex/controlflow/__init__.py)
- [bindings/python/project/binlex/controlflow/__init__.pyi](bindings/python/project/binlex/controlflow/__init__.pyi)
- [bindings/python/project/binlex/formats/__init__.py](bindings/python/project/binlex/formats/__init__.py)
- [bindings/python/project/binlex/formats/__init__.pyi](bindings/python/project/binlex/formats/__init__.pyi)
- [bindings/python/project/binlex/lifters/__init__.py](bindings/python/project/binlex/lifters/__init__.py)
- [bindings/python/project/binlex/lifters/__init__.pyi](bindings/python/project/binlex/lifters/__init__.pyi)
- [bindings/python/project/binlex/lifters/llvm/__init__.py](bindings/python/project/binlex/lifters/llvm/__init__.py)
- [bindings/python/project/binlex/lifters/llvm/__init__.pyi](bindings/python/project/binlex/lifters/llvm/__init__.pyi)
- [bindings/python/project/binlex/symbolic/__init__.py](bindings/python/project/binlex/symbolic/__init__.py)
- [bindings/python/project/binlex/symbolic/__init__.pyi](bindings/python/project/binlex/symbolic/__init__.pyi)
- [bindings/python/src/controlflow/block.rs](bindings/python/src/controlflow/block.rs)
- [bindings/python/src/controlflow/instruction.rs](bindings/python/src/controlflow/instruction.rs)
- [bindings/python/src/formats/elf.rs](bindings/python/src/formats/elf.rs)
- [bindings/python/src/formats/macho.rs](bindings/python/src/formats/macho.rs)
- [bindings/python/src/formats/pe.rs](bindings/python/src/formats/pe.rs)
- [bindings/python/src/symbolic.rs](bindings/python/src/symbolic.rs)
- [examples/python/backwards_slicing.py](examples/python/backwards_slicing.py)
- [examples/python/elf.py](examples/python/elf.py)
- [examples/python/hooking.py](examples/python/hooking.py)
- [examples/python/macho.py](examples/python/macho.py)
- [examples/python/opaque_predicates.py](examples/python/opaque_predicates.py)
- [examples/python/polymorphic.py](examples/python/polymorphic.py)
- [examples/python/stack_strings.py](examples/python/stack_strings.py)
- [src/lifters/error.rs](src/lifters/error.rs)

</details>



The `binlex` Python package provides high-performance bindings to the Rust core using PyO3. These bindings enable advanced binary analysis workflows, including control-flow recovery, semantic lifting to LLVM IR, symbolic execution, and genetic trait extraction directly from Python.

Sources: [bindings/python/project/binlex/controlflow/__init__.py:23-41](), [bindings/python/src/symbolic.rs:26-35]()

## Architecture Overview

The Python API is structured into several specialized modules that mirror the Rust crate's organization. Data flows from raw binary formats into a `Graph` representation, which can then be analyzed for genetics, lifted to IR, or executed symbolically.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["binlex.Configuration"] --> B["binlex.formats.ELF/PE/MACHO"]
        B --> C["binlex.disassemblers.Disassembler"]
        C --> D["binlex.controlflow.Graph"]
        D --> E["binlex.controlflow.Function"]
        E --> F["binlex.semantics.Semantics"]
        F --> G["binlex.symbolic.Executor"]
        F --> H["binlex.lifters.Lifter"]
    end

    subgraph "Natural Language Space"
        I["Analysis Settings"] -.-> A
        J["Binary File Parsing"] -.-> B
        K["CFG Recovery"] -.-> D
        L["Symbolic Execution"] -.-> G
        M["LLVM IR Generation"] -.-> H
    end
```

Sources: [bindings/python/project/binlex/controlflow/__init__.py:49-140](), [bindings/python/project/binlex/symbolic/__init__.py:34-49](), [bindings/python/project/binlex/lifters/__init__.py:34-64]()

## Control Flow Analysis

The `binlex.controlflow` module provides a hierarchical view of the binary: `Graph` -> `Function` -> `Block` -> `Instruction`.

### Key Classes
- **`Graph`**: The root container for recovered control flow entities [bindings/python/project/binlex/controlflow/__init__.py:30]().
- **`Function`**: Represents a collection of blocks. Supports genetic hashing (MinHash, TLSH, SHA256) and Markov importance scoring [bindings/python/project/binlex/controlflow/__init__.pyi:23-60]().
- **`Block`**: A basic block of instructions. Provides access to predecessors and successors [bindings/python/project/binlex/controlflow/__init__.pyi:89-126]().
- **`Instruction`**: A single decoded instruction. Includes `mnemonic`, `operands`, and `disassembly` [bindings/python/project/binlex/controlflow/__init__.py:49-132]().

```mermaid
classDiagram
    class "Graph" {
        +get_function(address)
        +functions()
        +blocks()
    }
    class "Function" {
        +address()
        +blocks()
        +markov()
        +lift()
        +chromosome()
    }
    class "Block" {
        +instructions()
        +successors()
        +predecessors()
        +entropy()
    }
    class "Instruction" {
        +mnemonic()
        +operands()
        +semantic()
        +lift()
    }
    Graph *-- Function
    Function *-- Block
    Block *-- Instruction
```

Sources: [bindings/python/project/binlex/controlflow/__init__.pyi:23-160](), [bindings/python/src/controlflow/block.rs:46-53]()

## Symbolic Execution

The `binlex.symbolic` module allows for symbolic emulation of instruction semantics. This is useful for tasks like deobfuscation and automated string recovery.

### Symbolic Workflow
1. **`CpuState`**: Initialize with a `SemanticCpu` (e.g., `SemanticCpu.i386()`). It manages symbolic registers and memory [bindings/python/project/binlex/symbolic/__init__.py:12-32]().
2. **`Executor`**: The engine that drives execution. Supports `step()`, `run()`, and custom Python hooks [bindings/python/project/binlex/symbolic/__init__.py:34-65]().
3. **`Slice`**: Generated from a `CpuState` to show the backward data-flow dependencies of a specific register or memory location [bindings/python/project/binlex/symbolic/__init__.pyi:24-27]().

```python
from binlex.semantics import SemanticCpu
from binlex.symbolic import CpuState, Executor

cpu = SemanticCpu.i386()
state = CpuState(cpu)
state.set_register("esp", 32, 0x1000)
state.symbolize_register("eax", 32, "input_val")

executor = Executor()
# Execute semantics extracted from instructions
final_states = executor.run(semantics, state)
```

Sources: [examples/python/stack_strings.py:56-69](), [bindings/python/src/symbolic.rs:105-217]()

## Intermediate Representation (Lifters)

Binlex supports lifting binary code to LLVM IR and VEX IR. The `Lifter` class provides a unified interface for these backends.

| Feature | LLVM Backend | VEX Backend |
| :--- | :--- | :--- |
| **Instruction Lifting** | Supported | Supported |
| **Function Lifting** | Supported | Limited |
| **Optimization Passes** | mem2reg, gvn, dce, etc. | No |
| **JIT Execution** | Supported | No |
| **Bitcode Output** | Supported | No |

Sources: [bindings/python/project/binlex/lifters/__init__.py:34-64](), [bindings/python/project/binlex/lifters/llvm/__init__.py:33-141]()

### LLVM JIT Usage
The `LiftedFunction` object can be JIT-compiled into a `NativeFunction`, which is callable directly from Python using `ctypes`-compatible types.

```python
lifted_func = lifter.lift_function(function)
lifted_func.optimize_mem2reg()
native_func = lifted_func.jit(return_type=ctypes.c_int)
result = native_func(1, 2, 3)
```

Sources: [bindings/python/project/binlex/lifters/llvm/__init__.py:232-240](), [bindings/python/project/binlex/lifters/llvm/__init__.pyi:52-67]()

## Binary Formats and Imaging

The `binlex.formats` module handles parsing and address translation for ELF, PE, and Mach-O files. It also provides a `Image` class for raw memory access.

- **`ELF` / `PE` / `MACHO`**: High-level wrappers providing `entrypoint_virtual_addresses()`, `symbols()`, and `executable_virtual_address_ranges()` [bindings/python/project/binlex/formats/__init__.pyi:55-175]().
- **`Image`**: Provides a `mmap()` view of the binary, allowing for efficient reading and writing [bindings/python/project/binlex/formats/__init__.pyi:22-39]().

Sources: [bindings/python/project/binlex/formats/__init__.pyi:22-175](), [bindings/python/src/formats/macho.rs:1-10]() (impl reference)

## Example: Stack String Decryption

This script demonstrates combining disassembly, semantics, and symbolic execution to recover encrypted strings from a shellcode fragment.

```python
# Initialize architecture and config
architecture = Architecture.I386
config = Configuration()

# Assemble and disassemble
shellcode = assembler.assemble(0, assembly_code)
disassembler.disassemble_function(0, graph)
function = graph.get_function(0)

# Setup symbolic state
cpu = SemanticCpu.i386()
state = CpuState(cpu)
state.set_register("esp", 32, stack_base)
state.map_memory(stack_base - stack_size, stack_size)

# Collect semantics and run
semantics = Semantics(semantics=[
    inst.semantic() for block in function.blocks() 
    for inst in block.instructions() if inst.semantic()
])
states = Executor().run(semantics, state)

# Evaluate results
if states[0].satisfiable():
    esp = states[0].evaluate_register("esp", 32)
    print(states[0].read_memory(esp - 4, 32))
```

Sources: [examples/python/stack_strings.py:34-85]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/src/config/config.rs](bindings/python/src/config/config.rs)
- [bindings/python/src/controlflow/function.rs](bindings/python/src/controlflow/function.rs)
- [docs/processors.md](docs/processors.md)
- [src/config/defaults.rs](src/config/defaults.rs)
- [src/config/io.rs](src/config/io.rs)
- [src/config/processors.rs](src/config/processors.rs)
- [src/config/schema.rs](src/config/schema.rs)
- [src/core/architecture.rs](src/core/architecture.rs)
- [src/processor/api.rs](src/processor/api.rs)
- [src/processor/mod.rs](src/processor/mod.rs)
- [src/processor/registry.rs](src/processor/registry.rs)
- [src/runtime/dispatch.rs](src/runtime/dispatch.rs)
- [src/runtime/transports/ipc/pool.rs](src/runtime/transports/ipc/pool.rs)

</details>



This page documents Binlex's configuration system, which controls the behavior of genetic analysis, hashing, IR lifting, and the extensible processor framework. The configuration is managed via a `Configuration` struct, which acts as a thread-safe wrapper around a hierarchical TOML-serializable schema.

Sources: [src/config/schema.rs:225-247](), [src/config/defaults.rs:40-52]()

## Configuration Structure

The configuration is organized into specific subsystems. Each subsystem can be toggled and tuned independently.

```mermaid
classDiagram
    class "Configuration" {
        +threads: usize
        +minimal: bool
        +debug: bool
        +storage: ConfigStorage
        +databases: ConfigDatabases
        +formats: ConfigFormats
        +instructions: ConfigInstructions
        +blocks: ConfigBlocks
        +functions: ConfigFunctions
        +chromosomes: ConfigChromosomes
        +lifters: ConfigLifters
        +embeddings: ConfigEmbeddings
        +processors: ConfigProcessors
    }
    Configuration --> "ConfigFormats"
    Configuration --> "ConfigInstructions" 
    Configuration --> "ConfigBlocks"
    Configuration --> "ConfigFunctions"
    Configuration --> "ConfigChromosomes"
    Configuration --> "ConfigLifters"
    Configuration --> "ConfigProcessors"
```

Sources: [src/config/schema.rs:225-247](), [src/config/defaults.rs:56-170]()

### Core Entity Toggles

Binlex allows granular control over what features are calculated for each code entity (Instructions, Blocks, Functions, and Chromosomes).

| Entity | Hashing (SHA256/MinHash/TLSH) | Lifters (LLVM/VEX) | Embeddings | Heuristics (Entropy) |
|--------|-------------------------------|--------------------|------------|----------------------|
| **Instruction** | N/A | Supported | Supported | N/A |
| **Block** | Supported | Supported | Supported | Supported |
| **Function** | Supported | Supported | Supported | Supported |
| **Chromosome** | Supported | N/A | N/A | Supported |

Sources: [src/config/schema.rs:67-122](), [src/config/defaults.rs:86-137]()

## Processor Configuration

Processors are external analysis modules that communicate with the Binlex core via IPC or HTTP. The `ConfigProcessors` section manages the lifecycle and communication parameters for these workers.

### Global Processor Settings
- **path**: Directory where processor binaries (prefixed with `binlex-processor-`) are located. Defaults to the system config directory.
- **processes**: Number of worker processes to spawn per processor type (default: 2).
- **max_payload_bytes**: Maximum size of data sent over the transport (default: 1GB).
- **restart_on_crash**: If true, Binlex will attempt to respawn workers up to 3 times on failure.

Sources: [src/config/processors.rs:26-39](), [src/runtime/transports/ipc/pool.rs:108-110]()

### Transport Settings
Each processor can be configured to use specific transports. The `ConfigProcessorTransport` allows passing arbitrary key-value options to the transport layer.

```mermaid
graph LR
    subgraph "Code Entity Space"
        B["Block (binlex::controlflow::Block)"]
        F["Function (binlex::controlflow::Function)"]
    end

    subgraph "System Transport Layer"
        IPC["IPC (runtime::transports::ipc::pool::ProcessorPool)"]
        HTTP["HTTP (processor::selection::ProcessorTransport::Http)"]
    end

    subgraph "External Processor Space"
        W["Worker Process (binlex-processor-*)"]
    end

    B -->|execute_graph_transport| IPC
    F -->|execute_graph_transport| HTTP
    IPC --> W
    HTTP --> W
```

Sources: [src/processor/registry.rs:78-109](), [src/runtime/transports/ipc/pool.rs:53-96](), [src/config/schema.rs:43-53]()

## Environment Variables and Paths

Binlex uses standard platform directories for configuration and worker storage.

- **Configuration File**: `binlex.toml`
  - Linux/macOS: `~/.config/binlex/binlex.toml`
  - Windows: `%APPDATA%\binlex\binlex.toml`
- **Processor Search Order**:
  1. Configured `processors.path`
  2. Directory of the current executable
  3. Cargo manifest directories (if in a development environment)
  4. System `PATH`

Sources: [src/config/io.rs:57-59](), [src/runtime/dispatch.rs:130-178]()

## Implementation Details

### Data Flow: Config to Processor
When a processor is invoked (e.g., via `RegisteredProcessor::process_block`), the system:
1. Validates architecture support in `ProcessorRegistration`.
2. Resolves the configured transport (IPC or HTTP) via `RegisteredProcessor::configured_transport`.
3. If IPC, it accesses the `ProcessorPool` (defined in `src/runtime/transports/ipc/pool.rs`), which manages a pool of worker processes.
4. Serializes the request using `postcard` for IPC or `serde_json` for HTTP.

Sources: [src/processor/registry.rs:69-87](), [src/runtime/transports/ipc/pool.rs:98-133]()

### Python API Integration
The Python API provides property getters and setters that map directly to the underlying Rust `Configuration` struct. This is implemented via PyO3, ensuring that changes made in Python scripts are reflected in the analysis engine.

```python
from binlex import Configuration

config = Configuration()
# Enable LLVM lifting for functions
config.functions.lifters.llvm.enabled = True
# Configure MinHash for chromosomes
config.chromosomes.minhash.number_of_hashes = 128
```

Sources: [bindings/python/src/config/config.rs:54-111](), [bindings/python/src/controlflow/function.rs:57-67]()

---

# Page: Binlex Server

# Binlex Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose.remote.yml](compose.remote.yml)
- [compose.yml](compose.yml)
- [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs](crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs)
- [docker/binlex-mcp.Dockerfile](docker/binlex-mcp.Dockerfile)
- [docker/binlex-python.Dockerfile](docker/binlex-python.Dockerfile)
- [docker/binlex-server.Dockerfile](docker/binlex-server.Dockerfile)
- [docker/binlex-web.Dockerfile](docker/binlex-web.Dockerfile)
- [src/server/analyze.rs](src/server/analyze.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



The Binlex Server ecosystem provides a scalable infrastructure for storing, indexing, and querying binary genetic traits and vector embeddings. It moves beyond simple CLI extraction to provide a persistent search engine for code similarity, featuring a web-based interface, an extensible processor framework, and integration with Large Language Models (LLMs) via the Model Context Protocol (MCP).

For details on how to deploy these components, see [Server Setup](#4.1).

## Architecture Overview

The server architecture is composed of three primary services coordinated via Docker Compose: `binlex-server` (the backend processing engine), `binlex-web` (the frontend and relational store), and `binlex-mcp` (the LLM integration layer).

```mermaid
graph TD
    subgraph "Binlex Server Ecosystem"
        WEB["binlex-web"] -- "REST API" --> SRV["binlex-server"]
        MCP["binlex-mcp"] -- "REST API" --> SRV
        
        subgraph "binlex-server [Rust]"
            PROC["Processor Framework"]
            EMB["LLVM Embedding Engine"]
        end

        subgraph "binlex-web [Rust/SQL]"
            LDB[("LocalDB (SQLite)")]
            VDB[("LanceDB (Vectors)")]
        end
    end

    USER["Web Browser"] --> WEB
    LLM["LLM (via Claude/etc)"] --> MCP
```

Sources:
- [compose.yml:1-52]()
- [docker/binlex-server.Dockerfile:1-82]()
- [docker/binlex-web.Dockerfile:1-70]()

## Core Services

### binlex-server
The core backend service responsible for heavy lifting: disassembly, control flow graph (CFG) construction, and trait extraction. It hosts the **Processor Framework**, allowing plugins to intercept analysis events (e.g., `instruction`, `block`, `function`) to generate metadata or embeddings.

*   **Listen Port:** 5000 (default) [docker/binlex-server.Dockerfile:75-75]()
*   **Key Responsibility:** Executing `AnalyzeRequest` payloads to produce `AnalyzeResponse` containing CFGs and vectors [src/server/analyze.rs:16-19]().
*   **Embedding Support:** Primarily utilizes LLVM-based embeddings for instruction and block similarity [src/server/analyze.rs:162-171]().

### binlex-web
The user-facing search portal and data persistence layer. It manages the long-term storage of analyzed samples and provides a "Query Assistant" interface for searching the vector space.

*   **Listen Port:** 8000 (default) [docker/binlex-web.Dockerfile:61-61]()
*   **Databases:** Combines **LanceDB** for high-performance vector similarity search and **SQLite** (LocalDB) for relational metadata like tags and comments [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:47-54]().
*   **Corpus Management:** Organizes data into logical groups like `goodware`, `malware`, or custom project sets [docker/binlex-web.Dockerfile:69-69]().

### binlex-mcp
An implementation of the **Model Context Protocol**, allowing AI agents (like Claude Desktop) to interact with the Binlex ecosystem. It provides "skills" that let an LLM request binary analysis, search for similar functions, or explain code traits directly.

*   **Listen Port:** 3000 (default) [docker/binlex-mcp.Dockerfile:158-158]()
*   **Skills:** Located in `/opt/binlex-mcp/skills`, these define the tools available to the LLM [docker/binlex-mcp.Dockerfile:154-154]().

## Data Analysis Flow

The following diagram bridges the **Natural Language Space** (User/LLM requests) to the **Code Entity Space** (the internal Rust structures and routes).

```mermaid
sequenceDiagram
    participant U as User / LLM
    participant W as binlex-web
    participant S as binlex-server
    participant A as analyze::execute

    U->>W: Upload Sample / Search Query
    W->>S: POST /analyze (AnalyzeRequest)
    S->>A: execute(&Configuration, AnalyzeRequest)
    Note over A: Magic::new(&data)
    A->>A: analyze_pe / analyze_elf
    Note over A: Graph::new(Architecture, Configuration)
    A-->>S: AnalyzeResponse (CFG + Vectors)
    S-->>W: JSON Payload
    W->>W: LocalIndex::graph (LanceDB)
```

Sources:
- [src/server/analyze.rs:16-85]()
- [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:23-37]()

## Component Relationship

The server components interact through a strictly defined set of Rust traits and DTOs (Data Transfer Objects).

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Backend Engine** | `binlex-server` | Hosts the `analyze::execute` logic [src/server/analyze.rs:16-19]() |
| **Vector Storage** | `LocalIndex` | Manages LanceDB collections for `Instruction`, `Block`, and `Function` [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:19-37]() |
| **Relational Store** | `LocalDB` | Stores non-vector data like `Attributes` and `Collection` types [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:51-54]() |
| **Processor API** | `Processor` | Trait for extending analysis (e.g., `binlex-processor-llvm`) [docker/binlex-server.Dockerfile:33-44]() |

## Detailed Subsystems

*   **[Vector Database](#4.2)**: Deep dive into how `LanceDB` handles high-dimensional embeddings and how the `LocalDB` (SQLite) tracks sample metadata and user annotations.
*   **[Processor Framework](#4.3)**: Details on the `Processor` and `GraphProcessor` traits, lifecycle hooks, and how to deploy custom analysis plugins in the `binlex-server` container.

Sources:
- [src/server/analyze.rs:173-208]()
- [docker/binlex-server.Dockerfile:76-81]()
- [compose.yml:1-52]()

---

# Page: Server Setup

# Server Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compose.local.yml](compose.local.yml)
- [compose.remote.yml](compose.remote.yml)
- [compose.yml](compose.yml)
- [crates/binlex_tools/binlex-mcp/skills/yara.toml](crates/binlex_tools/binlex-mcp/skills/yara.toml)
- [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs](crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs)
- [docker/binlex-mcp.Dockerfile](docker/binlex-mcp.Dockerfile)
- [docker/binlex-python.Dockerfile](docker/binlex-python.Dockerfile)
- [docker/binlex-server.Dockerfile](docker/binlex-server.Dockerfile)
- [docker/binlex-web.Dockerfile](docker/binlex-web.Dockerfile)
- [src/databases/lancedb.rs](src/databases/lancedb.rs)
- [src/server/state.rs](src/server/state.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



This page guides users through setting up and configuring the Binlex server environment. The server infrastructure provides vector embedding storage, a web-based search interface, and an Model Context Protocol (MCP) server for LLM integration.

## Architecture Overview

The Binlex server environment is composed of three primary services orchestrated via Docker Compose.

- **binlex-server**: The core backend responsible for trait extraction, vector embedding generation (using LLVM), and managing the processor pipeline.
- **binlex-web**: The web interface and relational metadata provider, utilizing SQLite (`LocalDB`) and LanceDB for vector similarity search.
- **binlex-mcp**: An MCP-compliant server that allows AI agents to interact with the Binlex analysis engine and sample corpus.

### System Data Flow

The following diagram illustrates the interaction between these components and their underlying storage engines.

```mermaid
graph TD
    subgraph "Server Infrastructure"
        WEB["binlex-web (Port 8000)"]
        SRV["binlex-server (Port 5000)"]
        MCP["binlex-mcp (Port 3000)"]
    end

    subgraph "Storage Engines"
        LANCE["LanceDB (Vector Search)"]
        SQL["LocalDB (SQLite)"]
        PROC["Processor Plugins"]
    end

    WEB -- "HTTP API" --> SRV
    WEB -- "Direct Access" --> LANCE
    WEB -- "Direct Access" --> SQL
    SRV -- "IPC/HTTP" --> PROC
    MCP -- "Python Skills" --> WEB
    MCP -- "Local Access" --> PROC
```

Sources: [compose.yml:1-52](), [docker/binlex-web.Dockerfile:60-65](), [docker/binlex-server.Dockerfile:74-81]()

## Deployment

Binlex supports two deployment modes via Docker Compose: local development (building from source) and remote (pulling pre-built images).

### 1. Local Deployment (Build from Source)
This mode uses `compose.local.yml` and builds containers using the provided Dockerfiles.

```bash
# Build and start the environment
docker compose -f compose.yml -f compose.local.yml up --build -d
```

Sources: [compose.local.yml:1-40]()

### 2. Remote Deployment (Pre-built Images)
This mode pulls images from the configured container registry.

```bash
export BINLEX_VERSION=latest
docker compose -f compose.yml -f compose.remote.yml up -d
```

Sources: [compose.remote.yml:1-10]()

## Service Configuration

### binlex-server
The core server handles heavy lifting for embeddings and trait processing. It is configured primarily via environment variables that map to its internal `AppState`.

| Variable | Description | Default |
|----------|-------------|---------|
| `BINLEX_SERVER_LISTEN` | Bind address | `0.0.0.0` |
| `BINLEX_SERVER_PORT` | Port for the server | `5000` |
| `BINLEX_SERVER_EMBEDDINGS` | Embedding engine type | `llvm` |
| `BINLEX_SERVER_PROCESSORS` | List of enabled processors | (empty) |
| `BINLEX_SERVER_PROCESSOR_DIRECTORY` | Path to processor binaries | `/opt/binlex/processors` |

Sources: [docker/binlex-server.Dockerfile:74-81](), [src/server/state.rs:9-14]()

### binlex-web
The web component manages the `LanceDB` vector index and the `LocalDB` relational database.

- **Corpus Management**: By default, the server initializes with three corpora: `default`, `goodware`, and `malware`.
- **Index Storage**: Data is persisted in `/root/.local/share/binlex/index`.

Sources: [docker/binlex-web.Dockerfile:69](), [crates/binlex_tools/binlex-web/src/includes/web_test.inc.rs:6-59]()

## Vector Database Implementation

Binlex uses `LanceDB` for high-performance vector similarity search. The `LanceDB` struct manages connections and schema enforcement for vector data.

```mermaid
graph LR
    subgraph "LanceDB Code Entities"
        LDB["LanceDB Struct"]
        CONN["lancedb::Connection"]
        TABLE["lancedb::Table"]
        SEARCH["vector_search()"]
    end

    LDB -->|"runtime.block_on"| CONN
    CONN --> TABLE
    TABLE --> SEARCH
```

The system enforces a specific schema for vector tables, typically requiring a `vector` column of type `FixedSizeList`.

Sources: [src/databases/lancedb.rs:12-15](), [src/databases/lancedb.rs:132-160](), [src/databases/lancedb.rs:188-201]()

## MCP Server Setup (binlex-mcp)

The `binlex-mcp` service provides an interface for LLMs to perform binary analysis tasks using "Skills" defined in TOML files.

### Configuration
The MCP server initializes its skills from `/opt/binlex-mcp/skills` and stores downloaded samples in the directory defined by `BINLEX_MCP_SAMPLES`.

### Skill Examples
The server comes pre-configured with skills for YARA and network operations:
- `client.requests.fetch`: Fetches remote artifacts.
- `workflow.yara.create`: Programmatically builds YARA rules using the `binlex.rules.YARARule` Python class.
- `workflow.yara.scan`: Compiles and runs YARA scans on local or remote targets.

Sources: [docker/binlex-mcp.Dockerfile:154-165](), [crates/binlex_tools/binlex-mcp/skills/yara.toml:1-115]()

## Processor Pipeline

The server manages an extensible processor framework. Processors are external binaries located in the `BINLEX_SERVER_PROCESSOR_DIRECTORY`.

1. **Registration**: The server identifies available processors using `registered_processor_registrations_for_config`.
2. **Pool Management**: For each enabled processor, an `Arc<ProcessorPool>` is created in the `AppState`.
3. **Transport**: Communication typically occurs via `ProcessorTransport::Ipc` for local containers.

Sources: [src/server/state.rs:16-69](), [docker/binlex-server.Dockerfile:64-70]()

---

# Page: Vector Database

# Vector Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/project/binlex/databases/lancedb.py](bindings/python/project/binlex/databases/lancedb.py)
- [bindings/python/src/databases/lancedb.rs](bindings/python/src/databases/lancedb.rs)
- [bindings/python/src/databases/localdb.rs](bindings/python/src/databases/localdb.rs)
- [bindings/python/src/indexing/local.rs](bindings/python/src/indexing/local.rs)
- [crates/binlex_tools/binlex-mcp/src/server.rs](crates/binlex_tools/binlex-mcp/src/server.rs)
- [crates/binlex_tools/binlex-web/src/assets/js/render.js](crates/binlex_tools/binlex-web/src/assets/js/render.js)
- [crates/binlex_tools/binlex-web/src/includes/web_dto.inc.rs](crates/binlex_tools/binlex-web/src/includes/web_dto.inc.rs)
- [crates/binlex_tools/binlex-web/src/includes/web_helpers.inc.rs](crates/binlex_tools/binlex-web/src/includes/web_helpers.inc.rs)
- [crates/binlex_tools/binlex-web/src/query.rs](crates/binlex_tools/binlex-web/src/query.rs)
- [crates/binlex_tools/binlex-web/tests/query_assistant.test.cjs](crates/binlex_tools/binlex-web/tests/query_assistant.test.cjs)
- [src/clients/web.rs](src/clients/web.rs)
- [src/databases/localdb/core.rs](src/databases/localdb/core.rs)
- [src/databases/localdb/corpus.rs](src/databases/localdb/corpus.rs)
- [src/databases/localdb/mod.rs](src/databases/localdb/mod.rs)
- [src/databases/localdb/tags.rs](src/databases/localdb/tags.rs)
- [src/indexing/local/indexing.rs](src/indexing/local/indexing.rs)
- [src/indexing/local/localdb.rs](src/indexing/local/localdb.rs)
- [src/indexing/local/mutations.rs](src/indexing/local/mutations.rs)
- [src/indexing/local/search.rs](src/indexing/local/search.rs)
- [src/indexing/local/support.rs](src/indexing/local/support.rs)
- [src/indexing/local/tests.rs](src/indexing/local/tests.rs)
- [tests/test_feature_accessors.rs](tests/test_feature_accessors.rs)
- [tests/test_imaging_hashes.rs](tests/test_imaging_hashes.rs)

</details>



This page describes the vector database architecture and indexing pipeline used in Binlex. The system leverages **LanceDB** for high-performance vector similarity search and **SQLite** (LocalDB) for managing relational metadata, tags, and comments.

Sources: [src/indexing/local/mod.rs:1-20](), [src/databases/localdb/core.rs:1-20]()

## Architecture Overview

The vector database is encapsulated within the `LocalIndex` class, which orchestrates data flow between the vector store and the relational database.

```mermaid
graph TD
    subgraph "LocalIndex Storage Layer"
        LI["LocalIndex"] --> LDB["LanceDB (Vector Store)"]
        LI --> SDB["SQLite (LocalDB)"]
        LI --> FS["File System (JSON Cache)"]
    end

    subgraph "Data Entities"
        LDB --> |"Float Vectors"| V["Embeddings"]
        SDB --> |"Metadata"| M["EntityMetadata Table"]
        SDB --> |"Organization"| C["Corpora / Tags / Comments"]
    end

    subgraph "Query Interfaces"
        WS["Web Search Interface"] --> LI
        QA["Query Assistant (LLM)"] --> LI
        MCP["MCP Server"] --> LI
    end
```

Sources: [src/indexing/local/mod.rs:1-50](), [src/databases/localdb/core.rs:23-111]()

## Relational Data (SQLite)

The `LocalDB` struct manages a SQLite database that tracks the state of samples and provides relational context for vector search hits.

### Key Schema Elements
*   **`entity_metadata`**: Stores metrics like cyclomatic complexity, entropy, and instruction counts for every indexed function, block, or instruction [src/databases/localdb/core.rs:88-111]().
*   **`entity_corpora`**: Maps specific code entities to one or more corpora (e.g., "malware", "goodware") [src/databases/localdb/core.rs:49-58]().
*   **`entity_symbols`**: Stores symbol names associated with specific addresses in a sample [src/databases/localdb/core.rs:145-154]().
*   **`entity_comments`**: Provides a threaded commenting system for collaborative analysis [src/databases/localdb/core.rs:118-138]().

Sources: [src/databases/localdb/core.rs:23-172]()

## Vector Similarity Search (LanceDB)

Binlex uses LanceDB to store and query vector embeddings generated from binary code.

### Indexing Pipeline
The indexing process follows a "Stage-then-Commit" pattern. Entries are staged using `index_many` and persisted to the vector index upon calling `commit` [src/indexing/local/tests.rs:126-138]().

```mermaid
sequenceDiagram
    participant P as "Processor / API"
    participant LI as "LocalIndex"
    participant V as "LanceDB"
    participant R as "SQLite (LocalDB)"

    P->>LI: "index_many(vector, metadata)"
    LI->>LI: "Accumulate Entry"
    P->>LI: "commit()"
    LI->>V: "Add Vectors to Table"
    LI->>R: "Upsert entity_metadata"
    LI->>R: "Update corpora_catalog"
```

Sources: [src/indexing/local/indexing.rs:1-100](), [src/indexing/local/tests.rs:79-103]()

## Search and Query Assistant

The search system supports complex queries combining vector similarity with relational filters.

### Query Logic
The `search` function supports a directional compare syntax: `LHS -> RHS`. This allows analysts to find similarities between two different sets of code (e.g., comparing a malware sample against a goodware corpus) [src/indexing/local/tests.rs:167-212]().

### Search Execution Flow
1.  **Parse**: The `Query` is parsed into a `StreamPlan` [crates/binlex_tools/binlex-web/src/query.rs:81-88]().
2.  **Vector Search**: `LocalIndex::nearest` is called to find the top-K neighbors in the vector space [src/indexing/local/tests.rs:140-148]().
3.  **Metadata Join**: Results from LanceDB are joined with SQLite `entity_metadata` to provide context like symbols and tags [src/indexing/local/support.rs:64-126]().

Sources: [crates/binlex_tools/binlex-web/src/query.rs:13-34](), [src/indexing/local/search.rs:1-50]()

## Corpus and Tag Management

Binlex organizes data into **Corpora**. A single code entity can belong to multiple corpora simultaneously [src/indexing/local/mutations.rs:168-186]().

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Corpus** | `entity_corpora` | Logical grouping (e.g., "Cobalt Strike", "Win32") |
| **Tags** | `collection_tags` | Key-value labels for specific entities |
| **Comments** | `entity_comments` | User-provided notes with timestamps and usernames |

Sources: [src/indexing/local/localdb.rs:141-175](), [src/indexing/local/mutations.rs:124-166]()

## Web Search Interface

The `binlex-web` component provides a frontend for interacting with the vector database. It uses a Data Transfer Object (DTO) pattern to bridge the Rust backend and the JavaScript frontend.

```mermaid
graph LR
    subgraph "Web Interface (binlex-web)"
        UI["render.js"] --> |"API Call"| API["web_dto.inc.rs"]
        API --> |"Query Plan"| QP["query.rs"]
    end

    subgraph "Database Layer"
        QP --> LI["LocalIndex"]
    end
```

Sources: [crates/binlex_tools/binlex-web/src/includes/web_dto.inc.rs:27-35](), [crates/binlex_tools/binlex-web/src/assets/js/render.js:19-34]()

## MCP Integration

The `binlex-mcp` server exposes the vector database to LLMs via the Model Context Protocol. This allows a query assistant to:
1.  Execute Python scripts with Binlex bindings [crates/binlex_tools/binlex-mcp/src/server.rs:103-114]().
2.  Retrieve sample metadata and status [crates/binlex_tools/binlex-mcp/src/server.rs:180-195]().
3.  List and run specialized processors [crates/binlex_tools/binlex-mcp/src/server.rs:116-138]().

Sources: [crates/binlex_tools/binlex-mcp/src/server.rs:1-196]()

---

# Page: Processor Framework

# Processor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/src/config/config.rs](bindings/python/src/config/config.rs)
- [docs/controlflow.md](docs/controlflow.md)
- [docs/processors.md](docs/processors.md)
- [src/core/architecture.rs](src/core/architecture.rs)
- [src/processor/registry.rs](src/processor/registry.rs)
- [src/runtime/child.rs](src/runtime/child.rs)
- [src/runtime/dispatch.rs](src/runtime/dispatch.rs)
- [src/runtime/mod.rs](src/runtime/mod.rs)
- [src/runtime/transports/ipc/pool.rs](src/runtime/transports/ipc/pool.rs)
- [src/server/analyze.rs](src/server/analyze.rs)
- [src/server/dto.rs](src/server/dto.rs)
- [src/server/processors.rs](src/server/processors.rs)

</details>



The Binlex Processor Framework is an extensible plugin system designed to perform specialized analysis on disassembled code. Processors operate on the genetic hierarchy (Instructions, Blocks, Functions, and Graphs), allowing developers to attach custom metadata, generate embeddings, or perform complex data-flow analysis that feeds back into the Binlex ecosystem.

## Processor Architecture

The framework is built on a decoupled architecture where the analysis logic is separated from the graph traversal logic. This is achieved through two primary traits: `Processor` and `GraphProcessor`.

### Core Traits

| Trait | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `Processor` | The worker logic. Handles raw request/response types. | `execute()`, `process()` |
| `GraphProcessor` | The adapter logic. Maps Binlex graph entities to processor requests. | `on_instruction()`, `on_block()`, `on_function()`, `on_graph()` |

### Data Flow and Lifecycle Hooks

Processors can hook into five distinct stages of the analysis pipeline. During a graph traversal, Binlex checks the `Configuration` to determine which stages are enabled for a given processor.

1.  **Instruction Stage**: Executed for every `Instruction` in the graph.
2.  **Block Stage**: Executed for every basic `Block`.
3.  **Function Stage**: Executed for every `Function`.
4.  **Graph Stage**: Executed once the full `Graph` is constructed. This stage supports "Fanout," allowing the processor to return a `GraphProcessorFanout` object to update multiple entities at once [src/processor/registry.rs:111-173]().
5.  **Complete Stage**: A final hook called after all other processing stages for all processors have finished [src/processor/registry.rs:175-184]().

### System Component Mapping

The following diagram maps the logical analysis flow to the internal code entities and traits.

Title: Processor Logic Mapping
```mermaid
graph TD
    subgraph "Binlex Core Space"
        G["Graph"] --> F["Function"]
        F --> B["Block"]
        B --> I["Instruction"]
    end

    subgraph "Processor Framework (Code Space)"
        GP_Trait["trait GraphProcessor"]
        P_Trait["trait Processor"]
        
        GP_Trait -- "maps entity to" --> P_Req["Processor::Request"]
        P_Req -- "processed by" --> P_Exec["Processor::execute()"]
        P_Exec -- "returns" --> P_Res["Processor::Response"]
        P_Res -- "attached to entity via" --> GP_Trait
    end

    I -- "on_instruction()" --> GP_Trait
    B -- "on_block()" --> GP_Trait
    F -- "on_function()" --> GP_Trait
    G -- "on_graph()" --> GP_Trait
```
Sources: [docs/processors.md:27-39](), [src/runtime/dispatch.rs:47-74](), [src/processor/registry.rs:89-110]()

---

## Transports and IPC

Processors can run as internal modules or external binaries. External processors communicate via two primary transports: **IPC (Inter-Process Communication)** and **HTTP**.

### IPC Transport and Worker Pools
For high-performance local analysis, Binlex uses a `ProcessorPool` to manage a set of worker processes [src/runtime/transports/ipc/pool.rs:41-51](). 
- **Worker Management**: The pool spawns multiple instances of a processor backend (prefixed with `binlex-processor-`) [src/runtime/dispatch.rs:10-20]().
- **Protocol**: Communication occurs over local sockets using a framed protocol with optional compression [src/runtime/child.rs:47-78]().
- **Fault Tolerance**: If a worker crashes, the pool can automatically restart it if `restart_on_crash` is enabled in the configuration [src/runtime/transports/ipc/pool.rs:109-129]().

### HTTP Transport
The HTTP transport allows processors to be hosted as remote microservices. The `binlex-server` can act as a gateway, receiving `ProcessorHttpRequest` objects and routing them to the appropriate backend [src/server/dto.rs:11-15](), [src/server/processors.rs:20-56]().

Title: Transport and Execution Flow
```mermaid
graph LR
    subgraph "Host Process (Binlex)"
        Pool["ProcessorPool"]
        Registry["ProcessorRegistry"]
    end

    subgraph "Worker Process (External)"
        Child["run_child_loop"]
        Impl["Processor Implementation"]
    end

    Registry -- "execute_graph_transport" --> Pool
    Pool -- "Unix/Named Pipe (Postcard Frames)" --> Child
    Child -- "JSON Request" --> Impl
    Impl -- "JSON Response" --> Child
    Child -- "Response Frame" --> Pool
```
Sources: [src/runtime/transports/ipc/pool.rs:98-133](), [src/runtime/child.rs:80-141](), [src/processor/registry.rs:85-87]()

---

## Implementation Guide

To build a custom processor, a developer must implement the `Processor` and `GraphProcessor` traits and provide a `registration()` function.

### 1. Define the Worker (`Processor`)
The `Processor` trait defines the name of the processor and the types for requests and responses. The `execute` function contains the actual analysis logic.

```rust
impl Processor for MyProcessor {
    const NAME: &'static str = "my-analyzer";
    type Request = MyRequest;
    type Response = MyResponse;

    fn execute(&self, request: Self::Request) -> Result<Self::Response, ProcessorError> {
        // Analysis logic here
        Ok(MyResponse { ... })
    }
}
```
Sources: [docs/processors.md:73-83](), [src/runtime/dispatch.rs:47-52]()

### 2. Define the Adapter (`GraphProcessor`)
The `GraphProcessor` trait determines how the `Graph` entities are converted into the `Request` type defined above.

```rust
impl GraphProcessor for MyProcessor {
    fn function_message(function: &Function<'_>) -> Option<Value> {
        // Extract bytes or metadata to send to the processor
        let bytes = function.bytes()?;
        Some(json!({ "bytes": bytes }))
    }
}
```
Sources: [docs/processors.md:85-95](), [src/processor/registry.rs:107-109]()

### 3. Registration
The registration metadata informs Binlex about the processor's capabilities, supported architectures, and default configuration [src/processor/registry.rs:22-32]().

```rust
pub fn registration() -> ProcessorRegistration {
    external_processor_registration(
        MyProcessor::NAME,
        ">=2.0.0",
        &[ProcessorOs::Linux],
        &[Architecture::AMD64],
        &[ProcessorTransport::Ipc],
        OnGraphOptions::default(),
        default_config
    )
}
```
Sources: [docs/processors.md:110-156](), [src/processor/registry.rs:186-200]()

---

## Processor Registry and Discovery

Binlex discovers processors by searching for binaries with the `binlex-processor-` prefix in several locations:
1.  The directory configured in `ConfigProcessors.path` [src/runtime/dispatch.rs:136-141]().
2.  The directory containing the current executable [src/runtime/dispatch.rs:143-149]().
3.  The system `PATH` environment variable [src/runtime/dispatch.rs:170-177]().

When a processor is discovered, Binlex executes it with the `--describe` flag to retrieve its `ProcessorRegistration` JSON [src/runtime/child.rs:28-32](), [src/runtime/child.rs:168-170](). This metadata is then used to populate the internal `REGISTRATIONS` map [src/processor/registry.rs:202-203]().

Sources: [src/runtime/dispatch.rs:113-184](), [src/processor/registry.rs:34-61]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/ida/.gitignore](plugins/ida/.gitignore)
- [plugins/ida/README.md](plugins/ida/README.md)
- [plugins/ida/binlex_ida.py](plugins/ida/binlex_ida.py)
- [plugins/ida/core/config.py](plugins/ida/core/config.py)
- [plugins/ida/core/context.py](plugins/ida/core/context.py)
- [plugins/ida/core/copying.py](plugins/ida/core/copying.py)
- [plugins/ida/core/disassembly.py](plugins/ida/core/disassembly.py)
- [plugins/ida/core/indexing.py](plugins/ida/core/indexing.py)
- [plugins/ida/core/plugin_runtime.py](plugins/ida/core/plugin_runtime.py)
- [plugins/ida/pyproject.toml](plugins/ida/pyproject.toml)
- [plugins/ida/ui/config_editor.py](plugins/ida/ui/config_editor.py)
- [plugins/ida/ui/dialogs.py](plugins/ida/ui/dialogs.py)
- [plugins/ida/ui/results.py](plugins/ida/ui/results.py)

</details>



The Binlex IDA Pro plugin provides a minimal frontend for `binlex-web`, enabling local disassembly and genetic trait extraction within IDA Pro while leveraging a remote server for indexing, similarity search, and symbol-backed rename suggestions.

For details on the features provided by this integration, see [Plugin Features](#5.1). For documentation on the graphical interface and menus, see [Plugin UI](#5.2).

## Architecture Overview

The plugin is designed to bridge the IDA Pro environment with the Binlex genetic analysis framework and the `binlex-web` server. It performs local disassembly using the `binlex` Python library and communicates with the server via the `Web` client class.

### System Component Bridge
The following diagram illustrates how IDA Pro entities map to Binlex code entities and how they are processed through the plugin architecture.

```mermaid
graph TD
    subgraph "IDA Pro Space"
        A["Screen Cursor / Selection"] -- "ida_kernwin.get_screen_ea()" --> B["EA (Address)"]
        B -- "ida_funcs.get_func()" --> C["ida_funcs.func_t"]
    end

    subgraph "Plugin Core Space"
        C -- "resolve_function_context()" --> D["ResolvedContext"]
        D -- "disassemble_function_graph()" --> E["binlex.controlflow.Graph"]
        E -- "Function(address, graph)" --> F["binlex.controlflow.Function"]
    end

    subgraph "Remote Space (binlex-web)"
        F -- "web.index_graph()" --> G["LanceDB / Vector Store"]
        F -- "web.add_collection_symbol()" --> H["LocalDB (Metadata)"]
    end

    [plugins/ida/core/context.py:150-170]()
    [plugins/ida/core/disassembly.py:90-93]()
    [plugins/ida/core/indexing.py:115-134]()
```
Sources: [plugins/ida/core/context.py:150-170](), [plugins/ida/core/disassembly.py:90-93](), [plugins/ida/core/indexing.py:115-134]().

## Plugin Runtime and Hooks

The plugin lifecycle is managed by the `PluginController` class, which handles action registration, configuration loading, and UI hooks. It uses `ida_kernwin.UI_Hooks` to inject Binlex functionality into IDA's context menus.

### UI Integration Flow
```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Hooks as "PopupHooks"
    participant Ctrl as "PluginController"
    participant Web as "binlex-web"

    IDA->>Hooks: finish_populating_widget_popup()
    Hooks->>Ctrl: attach_disasm_popup()
    Ctrl->>IDA: attach_action_to_popup("binlex:mvp:index.block")
    Note over IDA, Ctrl: User selects "Index Block"
    Ctrl->>Ctrl: action_index_block()
    Ctrl->>Web: index_block(sha256, entity)
```
Sources: [plugins/ida/core/plugin_runtime.py:36-47](), [plugins/ida/core/plugin_runtime.py:49-120]().

## Configuration

The plugin relies on two configuration layers:
1.  **Plugin Configuration (`ida.toml`)**: Managed by the `PluginConfig` class, this stores `web_url`, `web_api_key`, and default indexing settings like `default_corpus`.
2.  **Binlex Configuration (`binlex.toml`)**: Standard Binlex configuration used for local trait extraction and embedding generation.

The plugin provides a built-in editor via `open_config_editor` to modify these files without leaving IDA Pro.

| Configuration Field | Type | Description |
| :--- | :--- | :--- |
| `web_url` | `str` | The URL of the `binlex-web` instance. |
| `web_api_key` | `str` | API key generated from the Binlex web user profile. |
| `default_corpus` | `str` | The target corpus for indexing and searches. |
| `default_threads` | `int` | Number of threads for local disassembly tasks. |

Sources: [plugins/ida/core/config.py:35-43](), [plugins/ida/ui/config_editor.py:13-20]().

## Integration Workflows

### Indexing and Symbols
When indexing functions or blocks, the plugin can optionally "push" symbols to the server. This is controlled by the `IndexRequest` parameters. If `symbol_push_mode` is set to `all` or `prefix`, the plugin uses `web.add_collection_symbol` to associate meaningful names (names not matching `AUTO_NAME_PATTERNS`) with the indexed traits.

### Local Trait Extraction
Before sending data to the server, the plugin performs local analysis:
- **Disassembly**: Uses `binlex.disassemblers.capstone.Disassembler` to build a `Graph`.
- **Genetics**: Extracts `Chromosome` patterns for instructions, blocks, and functions.
- **Hashing**: Generates `MinHash32` and `TLSH` locally for copy/paste or quick comparison.
- **Embeddings**: If local processors are configured, it generates vectors for similarity search.

Sources: [plugins/ida/core/indexing.py:19-25](), [plugins/ida/core/disassembly.py:81-87](), [plugins/ida/core/copying.py:138-160](), [plugins/ida/core/config.py:22-31]().

## Installation

The plugin includes a helper script `binlex_ida.py` to automate installation. It detects the IDA Pro plugins directory across Windows, macOS, and Linux and copies the runtime files.

```bash
# Standard installation
python -m binlex_ida install
```

Sources: [plugins/ida/binlex_ida.py:130-135](), [plugins/ida/README.md:31-37]().

---

# Page: Plugin Features

# Plugin Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/ida/binlex_ida.py](plugins/ida/binlex_ida.py)
- [plugins/ida/core/context.py](plugins/ida/core/context.py)
- [plugins/ida/core/copying.py](plugins/ida/core/copying.py)
- [plugins/ida/core/disassembly.py](plugins/ida/core/disassembly.py)
- [plugins/ida/core/indexing.py](plugins/ida/core/indexing.py)
- [plugins/ida/core/plugin_runtime.py](plugins/ida/core/plugin_runtime.py)
- [plugins/ida/setup.py](plugins/ida/setup.py)
- [plugins/ida/ui/config_editor.py](plugins/ida/ui/config_editor.py)
- [plugins/ida/ui/dialogs.py](plugins/ida/ui/dialogs.py)
- [plugins/ida/ui/results.py](plugins/ida/ui/results.py)

</details>



The Binlex IDA Pro plugin provides a comprehensive suite of features for local binary analysis and remote integration with `binlex-web`. It bridges IDA's disassembly environment with the Binlex genetic trait extraction model, enabling similarity search, indexing, and pattern generation directly from the workspace.

## Core Features

### Local Disassembly and Trait Extraction
The plugin uses the `binlex` Python library to perform local disassembly and trait extraction. This allows users to generate genetic representations (chromosomes) and vector embeddings without leaving IDA.

- **Architecture Support**: Automatically detects `I386` or `AMD64` based on the IDA processor [plugins/ida/core/disassembly.py:21-28]().
- **Graph Construction**: Builds a `binlex.controlflow.Graph` from IDA's internal representation [plugins/ida/core/disassembly.py:77-79]().
- **Context Resolution**: Resolves the specific `ResolvedContext` (Function, Block, or Selection) based on the cursor position or UI selection [plugins/ida/core/context.py:31-41]().

```mermaid
graph TD
    subgraph "IDA_Pro_Space"
        A["ida_kernwin.get_screen_ea()"] --> B["ida_funcs.get_func()"]
        B --> C["idaapi.FlowChart()"]
    end

    subgraph "Binlex_Entity_Space"
        C --> D["binlex.controlflow.Graph"]
        D --> E["binlex.controlflow.Function"]
        D --> F["binlex.controlflow.Block"]
        D --> G["binlex.controlflow.Instruction"]
    end

    E --> H["Genetic_Traits"]
    F --> H
    G --> H
    
    H --> I["MinHash32"]
    H --> J["TLSH"]
    H --> K["Vector_Embeddings"]

    style D stroke-dasharray: 5 5
```
Sources: [plugins/ida/core/disassembly.py:108-127](), [plugins/ida/core/context.py:150-192]()

### Database Indexing
Users can index functions or blocks into the `binlex-web` server. Indexing includes the genetic traits, metadata, and optional symbols for future similarity lookups.

- **Bulk Indexing**: Supports indexing all functions in the current IDB [plugins/ida/core/indexing.py:176-181]().
- **Symbol Pushing**: Can push "meaningful" names (user-defined or non-dummy symbols) to the server to back future rename suggestions [plugins/ida/core/indexing.py:58-78]().
- **Tagging and Corpora**: Supports assigning tags and organizing entities into specific corpora (e.g., "malware", "goodware") [plugins/ida/core/indexing.py:135-151]().

Sources: [plugins/ida/core/indexing.py:80-173](), [plugins/ida/ui/dialogs.py:27-32]()

### Vector Similarity Search
The plugin interfaces with `binlex-web` to perform similarity searches using vector embeddings generated by the GNN model.

- **Similarity Scoring**: Returns matches based on vector distance in the LanceDB backend.
- **Corpora Management**: Users can manage which corpora an entity belongs to directly from the search results [plugins/ida/ui/results.py:15-35]().
- **Rename Suggestions**: If a match has a symbol attached, the plugin can suggest renaming the local function to match the remote entity [plugins/ida/core/search.py:9-11]().

```mermaid
sequenceDiagram
    participant IDA as "IDA_Plugin"
    participant WEB as "binlex-web_Client"
    participant SRV as "Binlex_Server"

    IDA->>IDA: "resolve_function_context()"
    IDA->>WEB: "search_function(vector)"
    WEB->>SRV: "POST /api/v1/search/function"
    SRV-->>WEB: "List[Match]"
    WEB-->>IDA: "search_results"
    IDA->>IDA: "show_results(ResultsPanel)"
```
Sources: [plugins/ida/core/search.py:46-64](), [plugins/ida/ui/results.py:1145-1165]()

## Utility and Helper Features

### YARA Rule Creation
The plugin includes a dedicated dialog for generating YARA rules from the genetic traits of the selected code. It utilizes the `binlex` chromosome patterns to create robust, wildcarded byte signatures.

Sources: [plugins/ida/core/plugin_runtime.py:119-119](), [plugins/ida/ui/yara_dialog.py:17-17]()

### Copy Helpers
A set of context-menu actions allows users to quickly copy various hashes and representations of functions, blocks, or instruction selections to the clipboard.

| Feature | Description |
| :--- | :--- |
| **Vector** | Copies the JSON-encoded embedding vector [plugins/ida/core/copying.py:138-158](). |
| **MinHash** | Copies the MinHash32 hex digest [plugins/ida/core/copying.py:160-184](). |
| **TLSH** | Copies the Trend Micro Locality Sensitive Hash [plugins/ida/core/copying.py:186-207](). |
| **Pattern** | Copies the genetic chromosome pattern (with wildcards) [plugins/ida/core/copying.py:218-223](). |
| **Visual Hashes** | Supports AHash, DHash, and PHash for visual similarity [plugins/ida/core/copying.py:209-216](). |

Sources: [plugins/ida/core/copying.py:11-26](), [plugins/ida/core/plugin_runtime.py:91-116]()

## Integration Architecture

The plugin architecture separates the IDA-specific logic from the Binlex core logic, using a controller pattern to manage UI state and communication.

```mermaid
classDiagram
    class "PluginController" {
        +config: PluginConfig
        +popup_hooks: PopupHooks
        +register_actions()
        +run_safe(callback)
    }
    class "ResolvedContext" {
        +kind: str
        +address: int
        +graph: Graph
        +entity: object
    }
    class "IndexRequest" {
        +corpora: list
        +tags: list
        +symbol_push_mode: str
    }

    "PluginController" ..> "ResolvedContext": "resolves"
    "PluginController" ..> "IndexRequest": "configures"
    "ResolvedContext" --> "binlex.controlflow.Graph": "wraps"
```
Sources: [plugins/ida/core/plugin_runtime.py:49-56](), [plugins/ida/core/context.py:31-41](), [plugins/ida/core/indexing.py:19-25]()

### Configuration Management
The plugin maintains its own configuration file, separate from the global `binlex` config, to store server URLs, API keys, and default search thresholds.

- **Editor**: Includes a built-in UI for editing the TOML configuration [plugins/ida/ui/config_editor.py:13-32]().
- **Validation**: Ensures that required features (like embeddings) are enabled before attempting operations that depend on them [plugins/ida/core/config.py:13-14]().

Sources: [plugins/ida/core/config.py:10-10](), [plugins/ida/ui/config_editor.py:16-20]()

---

# Page: Plugin UI

# Plugin UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/ida/.gitignore](plugins/ida/.gitignore)
- [plugins/ida/README.md](plugins/ida/README.md)
- [plugins/ida/core/config.py](plugins/ida/core/config.py)
- [plugins/ida/core/plugin_runtime.py](plugins/ida/core/plugin_runtime.py)
- [plugins/ida/pyproject.toml](plugins/ida/pyproject.toml)
- [plugins/ida/ui/config_editor.py](plugins/ida/ui/config_editor.py)
- [plugins/ida/ui/results.py](plugins/ida/ui/results.py)

</details>



The Binlex IDA Pro plugin provides a graphical interface for interacting with the `binlex-web` backend and local genetic trait extraction. The UI is built using IDA's `ida_kernwin` and `idaapi` modules, leveraging Qt for complex dialogs.

## UI Controller and Action Management

The `PluginController` class in `plugins/ida/core/plugin_runtime.py` serves as the central hub for the UI. It manages configuration loading, action registration, and popup menu hooks.

### Action Registration Architecture

Actions are registered using the `ACTION_PREFIX` `binlex:mvp:` [plugins/ida/core/plugin_runtime.py:20-20](). The `CallbackActionHandler` wraps the execution of these actions, ensuring they run within a `run_safe` try-except block to prevent IDA crashes [plugins/ida/core/plugin_runtime.py:23-34]().

```mermaid
classDiagram
    class "idaapi.action_handler_t" {
        <<interface>>
        +activate(ctx)
        +update(ctx)
    }
    class "CallbackActionHandler" {
        +callback: function
        +activate(ctx)
        +update(ctx)
    }
    class "PluginController" {
        +config: PluginConfig
        +popup_hooks: PopupHooks
        +register_action(suffix, label, callback)
        +attach_menu_action(path, suffix)
    }
    
    "idaapi.action_handler_t" <|-- "CallbackActionHandler"
    "PluginController" ..> "CallbackActionHandler" : creates
```
Sources: [plugins/ida/core/plugin_runtime.py:20-81]()

## Context Menu Integration

The plugin dynamically populates context menus in the Disassembly (`BWN_DISASM`) and Pseudocode (`BWN_PSEUDOCODE`) views using `UI_Hooks` [plugins/ida/core/plugin_runtime.py:36-48]().

### Menu Hierarchy and Actions

The following table details the primary actions available via the context menu:

| Category | Action Label | Suffix | Description |
| :--- | :--- | :--- | :--- |
| **Index** | Block | `index.block` | Indexes the current basic block to `binlex-web` [plugins/ida/core/plugin_runtime.py:86-86](). |
| **Index** | Function | `index.function` | Indexes the current function [plugins/ida/core/plugin_runtime.py:88-88](). |
| **Search** | Block | `search.block` | Performs vector similarity search for the block [plugins/ida/core/plugin_runtime.py:87-87](). |
| **Search** | Function | `search.function` | Performs vector similarity search for the function [plugins/ida/core/plugin_runtime.py:89-89](). |
| **Copy** | Vector | `copy.vector.*` | Copies the embedding vector to the clipboard [plugins/ida/core/plugin_runtime.py:91-116](). |
| **Copy** | Pattern | `copy.pattern.*` | Copies the wildcarded genetic pattern [plugins/ida/core/plugin_runtime.py:98-116](). |
| **YARA** | YARA Pattern | `create.yara` | Opens the YARA pattern creator dialog [plugins/ida/core/plugin_runtime.py:119-119](). |

Sources: [plugins/ida/core/plugin_runtime.py:82-120](), [plugins/ida/README.md:22-30]()

## Dockable Results Panel

When a search is performed via `search_function` or `search_block`, results are displayed in an interactive results panel.

### Result Interaction Flow

```mermaid
sequenceDiagram
    participant "IDA" as IDA Pro
    participant "PC" as PluginController
    participant "Web" as WebClient (binlex.clients)
    participant "Res" as Results View (ui/results.py)
    
    PC->>Web: search_function(vector)
    Web-->>PC: JSON Results
    PC->>Res: show_results(data)
    Note over Res: User clicks "Corpora"
    Res->>Res: CorporaPopoverDialog(row)
```
Sources: [plugins/ida/core/plugin_runtime.py:89-89](), [plugins/ida/ui/results.py:15-35]()

### Corpora Management Dialog
The `CorporaPopoverDialog` allows users to manage tags (corpora) associated with specific search results. It features:
- **Available Corpora**: A searchable list of existing corpora on the server [plugins/ida/ui/results.py:48-67]().
- **Assigned Corpora**: The corpora currently linked to the specific SHA256/address pair [plugins/ida/ui/results.py:77-98]().
- **Dynamic Creation**: Ability to create new corpora directly from the UI [plugins/ida/ui/results.py:69-72]().

## Configuration Editor

The plugin supports two levels of configuration: the IDA-specific plugin settings (`ida.toml`) and the core Binlex settings (`binlex.toml`).

### Config Editor Dialog
The `ConfigEditorDialog` provides a `QPlainTextEdit` interface to modify TOML files directly within IDA. It includes "Save" and "Reload" functionality, with `on_save` callbacks to refresh the `PluginController` state [plugins/ida/ui/config_editor.py:16-52]().

### Plugin Settings (`PluginConfig`)
Key fields managed via the UI and stored in `ida.toml` include:
- `web_url`: The address of the `binlex-web` instance [plugins/ida/core/config.py:36-36]().
- `web_api_key`: Authentication token for the server [plugins/ida/core/config.py:37-37]().
- `default_corpus`: The default collection for indexing [plugins/ida/core/config.py:39-39]().
- `default_embedding_dimensions`: Vector size (default 64) [plugins/ida/core/config.py:41-41]().

Sources: [plugins/ida/core/config.py:34-44](), [plugins/ida/ui/config_editor.py:13-53]()

## Launcher Actions

The Launcher provides a centralized command palette for quick access to Binlex features. It is accessed via `open_launcher` and maps human-readable strings to internal controller actions.

```mermaid
flowchart LR
    L["Launcher UI"] --> C1["Config"]
    L --> C2["Index Functions"]
    L --> C3["Search Function"]
    
    C1 --> PC["PluginController.action_config()"]
    C2 --> PC2["PluginController.action_index_functions()"]
    C3 --> PC3["PluginController.action_search_function()"]
    
    PC --> CE["ConfigEditorDialog"]
```
Sources: [plugins/ida/core/plugin_runtime.py:127-134](), [plugins/ida/ui/launcher.py]()

## YARA Dialog

The YARA dialog, triggered by `action_create_yara`, allows users to generate YARA rules based on the genetic patterns of the selected code. It interfaces with the `show_yara_creator` function to present a UI for rule naming and pattern refinement [plugins/ida/core/plugin_runtime.py:119-119](), [plugins/ida/ui/yara_dialog.py]().

Sources: [plugins/ida/core/plugin_runtime.py:119-119](), [plugins/ida/ui/yara_dialog.py]()

---

# Page: Analysis Subsystems

# Analysis Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/src/lifters/llvm.rs](bindings/python/src/lifters/llvm.rs)
- [src/embeddings/llvm/block.rs](src/embeddings/llvm/block.rs)
- [src/embeddings/llvm/function.rs](src/embeddings/llvm/function.rs)
- [src/embeddings/llvm/instruction.rs](src/embeddings/llvm/instruction.rs)
- [src/embeddings/mod.rs](src/embeddings/mod.rs)
- [src/lifters/backend.rs](src/lifters/backend.rs)
- [src/lifters/llvm/lifter.rs](src/lifters/llvm/lifter.rs)
- [src/lifters/llvm/lifter/encoding.rs](src/lifters/llvm/lifter/encoding.rs)
- [src/lifters/llvm/lifter/syscalls.rs](src/lifters/llvm/lifter/syscalls.rs)
- [src/symbolic/executor.rs](src/symbolic/executor.rs)
- [src/symbolic/state.rs](src/symbolic/state.rs)

</details>



Binlex provides specialized subsystems for deep binary analysis that extend beyond basic trait extraction. These subsystems allow for the transformation of binary code into intermediate representations (IR), the execution of code in a symbolic environment, and the generation of mathematical embeddings for similarity searching.

### Subsystem Overview

The analysis pipeline typically flows from raw disassembly to semantic IR, which then feeds into the lifters or the symbolic execution engine.

Analysis Subsystem Data Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        [Instruction] --> [Semantics]
        [Block] --> [Semantics]
        [Function] --> [Semantics]
    end

    subgraph "Analysis Subsystems"
        [Semantics] -- "lift_*" --> LLVM["Lifter (LLVM)"]
        [Semantics] -- "step/run" --> SymEx["SymbolicExecutor"]
        LLVM -- "bitcode" --> Embed["Embedding Engine"]
    end

    subgraph "Output Space"
        LLVM --> "JIT / Bitcode"
        SymEx --> "CpuState / Constraints"
        Embed --> "f32 Vectors"
    end
```
**Sources:** [src/lifters/llvm/lifter.rs:163-204](), [src/symbolic/executor.rs:52-70](), [src/embeddings/mod.rs:69-93]()

---

## 6.1 LLVM and VEX Lifters

The lifting subsystem translates architecture-specific instructions into higher-level intermediate representations. The primary backend is the `Lifter` [src/lifters/llvm/lifter.rs:47-57](), which utilizes the LLVM framework via `inkwell`.

*   **LLVM Lifter**: Converts `Semantics` into LLVM IR. It supports lifting individual instructions, basic blocks, and entire functions [src/lifters/llvm/lifter.rs:163-204](). It includes a `JittedFunction` [src/lifters/llvm/lifter.rs:59-63]() capability for executing lifted code directly.
*   **VEX Lifter**: An alternative backend based on the Valgrind VEX library, primarily used for generating IRSB-style text output [src/lifters/backend.rs:12-18]().
*   **Syscall Lowering**: The LLVM lifter can lower traps into native syscalls for specific OS/Architecture pairs (e.g., ARM64 Linux `svc #0`) [src/lifters/llvm/lifter/syscalls.rs:11-63]().

For details, see [LLVM and VEX Lifters](#6.1).

**Sources:** [src/lifters/llvm/lifter.rs:122-156](), [src/lifters/backend.rs:13-18](), [src/lifters/llvm/lifter/syscalls.rs:11-63]()

---

## 6.2 Symbolic Execution

The `SymbolicExecutor` [src/symbolic/executor.rs:7-10]() provides a mechanism to execute code using symbolic values instead of concrete ones. It relies on the `Z3` SMT solver to maintain and solve path constraints.

*   **State Management**: The `SymbolicCpuState` [src/symbolic/state.rs:27-48]() tracks symbolic registers, flags, and memory. It supports memory symbolization and image mapping [src/symbolic/state.rs:183-190]().
*   **Execution Model**: Supports both single-step execution (`step`) and multi-instruction runs (`run`) [src/symbolic/executor.rs:52-70]().
*   **Constraint Solving**: Uses a `Z3Backend` to evaluate if a specific execution path is satisfiable and to generate concrete models for symbolic variables [src/symbolic/state.rs:172-177]().

For details, see [Symbolic Execution](#6.2).

**Sources:** [src/symbolic/executor.rs:7-10](), [src/symbolic/state.rs:27-48](), [src/symbolic/executor.rs:52-70]()

---

## 6.3 Binary Imaging and Embeddings

The embedding subsystem transforms code into fixed-length vector representations (`f32` vectors) suitable for machine learning and similarity search.

*   **Feature Families**: The engine extracts three primary feature types: `semantic` (effects and opcodes), `control_flow` (graph topology), and `sequence` (instruction ordering) [src/embeddings/llvm/block.rs:21-28]().
*   **Lifting Integration**: Embeddings are typically generated by first lifting the code to LLVM bitcode and then analyzing the resulting IR [src/embeddings/llvm/function.rs:12-34]().
*   **Imaging**: Specialized renderers generate visual representations of binary data, including entropy maps and digraphs.

For details, see [Binary Imaging and Embeddings](#6.3).

**Sources:** [src/embeddings/mod.rs:36-40](), [src/embeddings/llvm/block.rs:12-34](), [src/embeddings/llvm/function.rs:12-34]()

---

### Subsystem Interoperability

The following diagram illustrates how the `BuildState` and `LifterBackend` abstractions bridge the gap between high-level analysis requests and the underlying technical implementations.

Subsystem Implementation Mapping
```mermaid
graph LR
    subgraph "Interface (bindings/python/src/lifters/llvm.rs)"
        PyBuild["BuildState"]
    end

    subgraph "Core Backend (src/lifters/backend.rs)"
        RLB["ResolvedLifterBackend"]
        LB["LifterBackend Enum"]
    end

    subgraph "Specialized Engines"
        LLVM_L["src/lifters/llvm/lifter.rs: Lifter"]
        VEX_L["src/lifters/vex/lifter.rs: Lifter"]
        SYM_E["src/symbolic/executor.rs: SymbolicExecutor"]
    end

    PyBuild -- "rebuild()" --> RLB
    RLB -- "Match Llvm" --> LLVM_L
    RLB -- "Match Vex" --> VEX_L
    LB -- "Configuration" --> RLB
```
**Sources:** [bindings/python/src/lifters/llvm.rs:75-83](), [src/lifters/backend.rs:12-18](), [src/lifters/backend.rs:31-35](), [src/lifters/llvm/lifter.rs:47-57]()

---

# Page: LLVM and VEX Lifters

# LLVM and VEX Lifters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/project/binlex/lifters/__init__.py](bindings/python/project/binlex/lifters/__init__.py)
- [bindings/python/project/binlex/lifters/__init__.pyi](bindings/python/project/binlex/lifters/__init__.pyi)
- [bindings/python/project/binlex/lifters/llvm/__init__.py](bindings/python/project/binlex/lifters/llvm/__init__.py)
- [bindings/python/project/binlex/lifters/llvm/__init__.pyi](bindings/python/project/binlex/lifters/llvm/__init__.pyi)
- [bindings/python/project/binlex/lifters/vex.py](bindings/python/project/binlex/lifters/vex.py)
- [bindings/python/project/binlex/lifters/vex.pyi](bindings/python/project/binlex/lifters/vex.pyi)
- [bindings/python/src/lifters/llvm.rs](bindings/python/src/lifters/llvm.rs)
- [bindings/python/src/lifters/vex.rs](bindings/python/src/lifters/vex.rs)
- [crates/llvm-asm/build.rs](crates/llvm-asm/build.rs)
- [examples/python/chromosomes.py](examples/python/chromosomes.py)
- [src/lifters/backend.rs](src/lifters/backend.rs)
- [src/lifters/error.rs](src/lifters/error.rs)
- [src/lifters/llvm/lifter.rs](src/lifters/llvm/lifter.rs)
- [src/lifters/llvm/lifter/effects.rs](src/lifters/llvm/lifter/effects.rs)
- [src/lifters/llvm/lifter/encoding.rs](src/lifters/llvm/lifter/encoding.rs)
- [src/lifters/llvm/lifter/expr.rs](src/lifters/llvm/lifter/expr.rs)
- [src/lifters/llvm/lifter/helpers.rs](src/lifters/llvm/lifter/helpers.rs)
- [src/lifters/llvm/lifter/memory.rs](src/lifters/llvm/lifter/memory.rs)
- [src/lifters/llvm/lifter/native.rs](src/lifters/llvm/lifter/native.rs)
- [src/lifters/llvm/lifter/returns.rs](src/lifters/llvm/lifter/returns.rs)
- [src/lifters/llvm/lifter/state.rs](src/lifters/llvm/lifter/state.rs)
- [src/lifters/llvm/lifter/support.rs](src/lifters/llvm/lifter/support.rs)
- [src/lifters/llvm/lifter/syscalls.rs](src/lifters/llvm/lifter/syscalls.rs)
- [src/lifters/mod.rs](src/lifters/mod.rs)
- [src/lifters/vex/lifter.rs](src/lifters/vex/lifter.rs)
- [src/lifters/vex/mod.rs](src/lifters/vex/mod.rs)
- [tests/vex_lifter.rs](tests/vex_lifter.rs)
- [xtask/templates/llvm-sys-build.rs](xtask/templates/llvm-sys-build.rs)

</details>



The Binlex lifting subsystem provides the capability to translate binary code into high-level Intermediate Representations (IR). This transformation enables advanced analysis tasks such as semantic similarity search, symbolic execution, and JIT compilation of lifted code. The system supports two primary backends: **LLVM**, for deep analysis and execution, and **VEX**, for standard IRSB-style textual representations.

## Lifter Architecture

Binlex abstracts IR generation through a unified interface, allowing users to switch between backends depending on the analysis requirements. The lifting process consumes `Instruction`, `Block`, and `Function` entities from the control flow graph and produces IR artifacts.

### Code Entity Space: Lifter Backend Abstraction

The following diagram illustrates how the abstract `Lifter` facade maps to specific implementation entities in the Rust codebase.

```mermaid
graph TD
    subgraph "Lifter Abstraction Layer"
        Backend["Lifter (src/lifters/backend.rs)"]
        State["BuildState (src/lifters/backend.rs)"]
    end

    subgraph "LLVM Implementation"
        LLVMLifter["Lifter (src/lifters/llvm/lifter.rs)"]
        LowerCtx["LoweringContext (src/lifters/llvm/lifter.rs)"]
        LLVM_IR["inkwell::module::Module"]
    end

    subgraph "VEX Implementation"
        VEXLifter["Lifter (src/lifters/vex/lifter.rs)"]
        Artifacts["Artifact (src/lifters/vex/lifter.rs)"]
        VEX_Text["IRSB Text"]
    end

    Backend --> State
    State --> LLVMLifter
    State --> VEXLifter
    LLVMLifter --> LowerCtx
    LowerCtx --> LLVM_IR
    VEXLifter --> Artifacts
    Artifacts --> VEX_Text
```
**Sources:** [src/lifters/backend.rs:12-18](), [src/lifters/backend.rs:82-97](), [src/lifters/llvm/lifter.rs:47-57](), [src/lifters/vex/lifter.rs:71-75]()

## LLVM Lifter

The LLVM lifter is the most feature-rich backend in Binlex. It uses the `inkwell` wrapper around LLVM to generate bitcode from the `Semantics` of instructions.

### Lifting Process and Normalization
1.  **Lowering**: The `LoweringContext` translates `SemanticExpression` and `SemanticEffect` types into LLVM instructions [src/lifters/llvm/lifter.rs:88-110]().
2.  **Normalization**: During lifting, symbols and mnemonics are sanitized to ensure valid LLVM IR identifiers [src/lifters/llvm/lifter/encoding.rs:23-25]().
3.  **Optimization**: The lifter supports several optimization passes to simplify the lifted code, including `mem2reg`, `instcombine`, `gvn`, and `dce` [bindings/python/project/binlex/lifters/llvm/__init__.py:107-134]().
4.  **Verification**: Modules are verified using `verify_module` to ensure structural integrity [src/lifters/llvm/lifter.rs:7-8]().

### JIT and Execution
The LLVM backend can JIT compile lifted functions into executable machine code via the `JittedFunction` struct [src/lifters/llvm/lifter.rs:59-63](). This allows for "native" execution of lifted IR within the analysis environment.

### Syscall Lowering
Binlex provides specialized support for lowering syscall traps into native inline assembly based on the target architecture and ABI (e.g., Linux vs. Windows syscalls) [src/lifters/llvm/lifter/syscalls.rs:11-63]().

| Architecture | ABI | Method |
| :--- | :--- | :--- |
| AMD64 | Linux | `emit_amd64_linux_syscall_native` |
| ARM64 | Linux | `emit_arm64_linux_syscall_native` |
| I386 | Windows | `emit_i386_windows_syscall_native` |

**Sources:** [src/lifters/llvm/lifter/syscalls.rs:65-120](), [src/lifters/llvm/lifter/syscalls.rs:23-32]()

## VEX Lifter

The VEX lifter provides a lightweight, textual representation of code semantics in the IRSB (Intermediate Representation Storage Block) format.

*   **Implementation**: It converts `Block` and `Function` structures into JSON-based requests which are then rendered into VEX-style text [src/lifters/vex/lifter.rs:29-43]().
*   **Platform Support**: The VEX lifter is currently excluded from Windows builds [src/lifters/mod.rs:6-7]().
*   **Scope**: It primarily serves as a human-readable diagnostic and semantic export format [src/lifters/vex/lifter.rs:179-183]().

**Sources:** [src/lifters/vex/lifter.rs:112-141](), [tests/vex_lifter.rs:101-114]()

## Programmatic Usage

### Rust API
In Rust, the `Lifter` struct in `src/lifters/backend.rs` provides a unified entry point.

```rust
use binlex::lifters::{Lifter, LifterBackend};
let mut lifter = Lifter::new(cpu, config, LifterBackend::Llvm, None)?;
lifter.lift_function(&function, None)?;
let ir = lifter.ir();
```
**Sources:** [src/lifters/backend.rs:116-145]()

### Python API
The Python API provides a high-level facade through the `binlex.lifters.Lifter` class.

```python
from binlex.lifters import Lifter, LifterBackend
from binlex.semantics import SemanticCpu

lifter = Lifter(cpu, config, backend=LifterBackend.LLVM)
lifter.lift_block(block_obj)
lifter.optimize_mem2reg()
print(lifter.ir())
```
**Sources:** [bindings/python/project/binlex/lifters/__init__.py:34-64](), [bindings/python/project/binlex/lifters/llvm/__init__.py:33-58]()

### Lifter Data Flow

The following diagram shows the data flow from a raw instruction to the final IR output.

```mermaid
flowchart LR
    subgraph "Input Space"
        Instr["Instruction (src/controlflow/mod.rs)"]
        Sem["Semantics (src/semantics/mod.rs)"]
    end

    subgraph "Transformation (LLVM)"
        LCtx["LoweringContext"]
        Builder["inkwell::builder::Builder"]
        Passes["Optimizers (src/lifters/llvm/optimizers.rs)"]
    end

    subgraph "Output Space"
        Bitcode["LLVM Bitcode"]
        JIT["JittedFunction"]
    end

    Instr -->|extract| Sem
    Sem --> LCtx
    LCtx --> Builder
    Builder -->|Module| Passes
    Passes --> Bitcode
    Passes -->|ExecutionEngine| JIT
```
**Sources:** [src/lifters/llvm/lifter.rs:177-182](), [src/lifters/llvm/lifter.rs:59-63](), [bindings/python/src/lifters/llvm.rs:103-125]()

---

# Page: Symbolic Execution

# Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/project/binlex/symbolic/__init__.py](bindings/python/project/binlex/symbolic/__init__.py)
- [bindings/python/project/binlex/symbolic/__init__.pyi](bindings/python/project/binlex/symbolic/__init__.pyi)
- [bindings/python/src/controlflow/graph.rs](bindings/python/src/controlflow/graph.rs)
- [bindings/python/src/disassemblers/capstone/disassembler.rs](bindings/python/src/disassemblers/capstone/disassembler.rs)
- [bindings/python/src/disassemblers/cil/disassembler.rs](bindings/python/src/disassemblers/cil/disassembler.rs)
- [bindings/python/src/symbolic.rs](bindings/python/src/symbolic.rs)
- [examples/python/backwards_slicing.py](examples/python/backwards_slicing.py)
- [examples/python/hooking.py](examples/python/hooking.py)
- [examples/python/jit.py](examples/python/jit.py)
- [examples/python/opaque_predicates.py](examples/python/opaque_predicates.py)
- [examples/python/stack_strings.py](examples/python/stack_strings.py)
- [src/disassemblers/capstone/mod.rs](src/disassemblers/capstone/mod.rs)
- [src/symbolic/effects.rs](src/symbolic/effects.rs)
- [src/symbolic/executor.rs](src/symbolic/executor.rs)
- [src/symbolic/expressions.rs](src/symbolic/expressions.rs)
- [src/symbolic/intrinsics/x87.rs](src/symbolic/intrinsics/x87.rs)
- [src/symbolic/memory.rs](src/symbolic/memory.rs)
- [src/symbolic/mod.rs](src/symbolic/mod.rs)
- [src/symbolic/slice.rs](src/symbolic/slice.rs)
- [src/symbolic/state.rs](src/symbolic/state.rs)
- [src/symbolic/terminators.rs](src/symbolic/terminators.rs)

</details>



The Binlex symbolic execution engine provides a mechanism for the formal verification of binary code paths and the recovery of complex runtime data. It operates directly on the `Semantics` IR layer, allowing for architecture-independent analysis of program state, constraint solving, and data provenance tracking.

## Architecture and Data Flow

The symbolic execution subsystem is built around two primary components: the `SymbolicExecutor`, which manages control flow and execution logic, and the `SymbolicCpuState`, which maintains the virtualized environment including registers, memory, and path constraints.

### Symbolic Execution Pipeline

The following diagram illustrates the flow from binary instructions to symbolic state transitions.

**Diagram: Symbolic Execution Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["Assembly Instruction"]
        CPU["Virtual CPU State"]
        Constraints["Path Constraints"]
    end

    subgraph "Code Entity Space"
        S_Sem["semantics::Semantic"]
        S_Exec["symbolic::SymbolicExecutor"]
        S_State["symbolic::SymbolicCpuState"]
        S_Mem["symbolic::FlatMemory"]
        Z3["Z3 SMT Solver"]
    end

    Instruction -->|Lifted to| S_Sem
    S_Exec -->|step/run| S_Sem
    S_Exec -->|Updates| S_State
    S_State -->|Manages| S_Mem
    S_State -->|Pushes| Z3
    Z3 -->|Check| Constraints
```
Sources: [src/symbolic/executor.rs:52-70](), [src/symbolic/state.rs:27-48](), [src/symbolic/memory.rs:68-75]()

## Key Components

### SymbolicExecutor
The `SymbolicExecutor` is the primary driver for execution. It supports two execution models:
1.  **Step Execution**: Executes a single `Semantic` instruction and returns a vector of possible resulting states [src/symbolic/executor.rs:52-63]().
2.  **Run Execution**: Performs multi-step execution, automatically resolving successor indices and handling branches until a breakpoint, hook, or step limit is reached [src/symbolic/executor.rs:65-136]().

### SymbolicCpuState
`SymbolicCpuState` encapsulates the machine state using the Z3 SMT solver backend. It manages:
*   **Registers and Flags**: Mapped as bit-vectors (`BV`) [src/symbolic/state.rs:31-33]().
*   **Memory**: Implemented via `FlatMemory`, which uses a Z3 `Array` to represent the address space [src/symbolic/memory.rs:68-75]().
*   **Constraints**: A collection of boolean expressions that define the current execution path's validity [src/symbolic/state.rs:42]().
*   **Provenance**: Tracking of `def_id` values to enable backward slicing [src/symbolic/state.rs:44-45]().

### Memory Model
The `FlatMemory` system supports both concrete and symbolic operations. It can be backed by a physical file (e.g., a binary image) via `ImageBacking` [src/symbolic/memory.rs:11-16](). When a memory load occurs at a concrete address that has not been "touched" (written to), the executor can transparently pull bytes from the underlying image [src/symbolic/memory.rs:160-173]().

## Execution Model

### Step and Run
The `run` method iterates through instructions by resolving the `SemanticTerminator` of the current instruction [src/symbolic/executor.rs:152-172](). If a branch is encountered where multiple paths are satisfiable, the executor returns all resulting states, effectively performing a breadth-first search of the state space [src/symbolic/executor.rs:113-116]().

### Symbolization and Constraints
Users can symbolize registers or memory regions to introduce variables into the solver:
*   `symbolize_register(name, bits, symbol)`: Replaces a concrete register value with a named symbolic bit-vector [src/symbolic/state.rs:142-157]().
*   `symbolize_memory(address, size, name)`: Symbolizes a range of memory bytes [src/symbolic/state.rs:191-202]().

Path constraints are automatically added during branch execution. The `satisfiable()` method queries the SMT solver to determine if the current set of constraints can be met [bindings/python/src/symbolic.rs:271-278]().

**Diagram: State and Solver Interaction**
```mermaid
sequenceDiagram
    participant User as Python/Rust API
    participant Exec as SymbolicExecutor
    participant State as SymbolicCpuState
    participant Z3 as Z3 Backend

    User->>State: symbolize_register("eax", 32)
    State->>Z3: fresh_bv("register:eax", 32)
    User->>Exec: step(semantics, state)
    Exec->>State: eval_expression(cmp_expr)
    State->>Z3: mk_eq(eax, 0)
    Exec->>State: add_constraint(bool_expr)
    User->>State: satisfiable()
    State->>Z3: check_satisfiability()
    Z3-->>User: True/False
```
Sources: [src/symbolic/state.rs:142-157](), [src/symbolic/executor.rs:52-63](), [bindings/python/src/symbolic.rs:271-278]()

## Backward Slicing

Binlex implements data-flow provenance tracking to support backward slicing. Every symbolic value in the `SymbolicCpuState` can be associated with a `def_id` representing the instruction or operation that produced it [src/symbolic/state.rs:12-15]().

When a slice is requested via `slice_from_register` or `slice_from_memory`, the engine traverses the `DefinitionNode` graph to identify all instructions that contributed to the final value [src/symbolic/state.rs:44-45](). This is particularly useful for identifying the specific instructions involved in calculating a branch condition or a decrypted byte [examples/python/backwards_slicing.py:110-119]().

## Hooks and Practical Use Cases

### Hooks
The Python API allows for native hooks to be injected into the execution loop. When the `program_counter` reaches a hooked address, the executor pauses and transfers control to a Python callback [bindings/python/src/symbolic.rs:186-213](). The callback can inspect the state, modify registers/memory, and return a list of states to continue execution [examples/python/hooking.py:13-33]().

### Practical Applications
*   **Stack Strings**: Executing code that constructs strings on the stack to recover the plaintext [examples/python/stack_strings.py:69-85]().
*   **Opaque Predicates**: Identifying branches where only one direction is satisfiable regardless of input, allowing for CFG deobfuscation [examples/python/opaque_predicates.py:43-62]().
*   **JIT Analysis**: Hooking JIT-compiled code regions to extract decrypted payloads before they are executed [examples/python/jit.py]().

### Implementation Summary Table

| Feature | Code Entity | Role |
| :--- | :--- | :--- |
| **Execution Engine** | `SymbolicExecutor` | Orchestrates instruction stepping and successor resolution. |
| **State Container** | `SymbolicCpuState` | Tracks registers, memory, and path constraints. |
| **Memory Management**| `FlatMemory` | Implements a Z3 Array-backed sparse memory model. |
| **Data Flow** | `DefinitionNode` | Stores provenance information for backward slicing. |
| **SMT Interface** | `Z3Backend` | Wraps the Z3 solver for bit-vector and boolean logic. |

Sources: [src/symbolic/executor.rs:7-10](), [src/symbolic/state.rs:27-48](), [src/symbolic/memory.rs:68-75](), [src/symbolic/state.rs:18-24]()

---

# Page: Binary Imaging and Embeddings

# Binary Imaging and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/project/binlex/imaging/__init__.py](bindings/python/project/binlex/imaging/__init__.py)
- [bindings/python/project/binlex/imaging/__init__.pyi](bindings/python/project/binlex/imaging/__init__.pyi)
- [bindings/python/project/binlex/imaging/pipeline.py](bindings/python/project/binlex/imaging/pipeline.py)
- [bindings/python/project/binlex/imaging/pipeline.pyi](bindings/python/project/binlex/imaging/pipeline.pyi)
- [bindings/python/src/imaging/pipeline.rs](bindings/python/src/imaging/pipeline.rs)
- [bindings/python/src/imaging/png.rs](bindings/python/src/imaging/png.rs)
- [bindings/python/src/imaging/svg.rs](bindings/python/src/imaging/svg.rs)
- [bindings/python/src/imaging/terminal.rs](bindings/python/src/imaging/terminal.rs)
- [src/embeddings/llvm/block.rs](src/embeddings/llvm/block.rs)
- [src/embeddings/llvm/function.rs](src/embeddings/llvm/function.rs)
- [src/embeddings/llvm/instruction.rs](src/embeddings/llvm/instruction.rs)
- [src/embeddings/llvm/mod.rs](src/embeddings/llvm/mod.rs)
- [src/embeddings/mod.rs](src/embeddings/mod.rs)
- [src/imaging/mod.rs](src/imaging/mod.rs)
- [src/imaging/pipeline.rs](src/imaging/pipeline.rs)
- [src/imaging/renderers/bitmap.rs](src/imaging/renderers/bitmap.rs)
- [src/imaging/renderers/digraph.rs](src/imaging/renderers/digraph.rs)
- [src/imaging/renderers/entropy.rs](src/imaging/renderers/entropy.rs)

</details>



This section documents the systems responsible for transforming binary code into visual and mathematical representations. Binlex provides a fluent imaging pipeline for visual analysis and an LLVM-based embedding system for generating high-dimensional vectors used in similarity searching.

## Binary Imaging Pipeline

The imaging system allows for the visualization of raw binary data through various algorithmic lenses. It is implemented as a fluent pipeline where users chain methods to define the rendering logic, color palette, normalization, and output format.

### Pipeline Architecture

The pipeline is structured into four primary stages:
1.  **Renderer Selection**: Defines how bytes are mapped to a 2D grid (e.g., Linear, Digraph, Entropy).
2.  **Palette Selection**: Maps intensity values to specific color schemes.
3.  **Normalization**: Adjusts the resulting image dimensions (Fit, Fill, or Exact).
4.  **Materialization**: Exports the final render to a specific format (PNG, SVG, or Terminal).

### Supported Renderers

| Renderer | Description | Key Parameters |
| :--- | :--- | :--- |
| **Linear** | Standard byte-by-byte visualization. | `cell_size`, `fixed_width` |
| **Bitmap** | Bit-level visualization of the data. | `cell_size`, `fixed_width` |
| **Digraph** | Visualizes byte transitions (Markov chains) on a 256x256 grid. | `axis_size`, `stride`, `intensity` |
| **Entropy** | Visualizes Shannon entropy across a sliding window. | `window_size`, `fixed_width` |
| **Hilbert** | Uses a space-filling curve to preserve data locality in 2D. | `cell_size` |

**Data Flow: Imaging Pipeline**

```mermaid
graph TD
    subgraph "Imaging Initialization"
        A["Input Data (bytes)"] --> B["Imaging::new()"]
    end

    subgraph "Renderer Selection (src/imaging/renderers/)"
        B --> C1["linear()"]
        B --> C2["bitmap()"]
        B --> C3["digraph()"]
        B --> C4["entropy()"]
        B --> C5["hilbert()"]
    end

    subgraph "Palette Selection (src/imaging/palette.rs)"
        C1 & C2 & C3 & C4 & C5 --> D["ImagingRenderer"]
        D --> E1["grayscale()"]
        D --> E2["heatmap()"]
        D --> E3["bluegreen()"]
        D --> E4["redblack()"]
    end

    subgraph "Normalization & Output"
        E1 & E2 & E3 & E4 --> F["ImagingPalette"]
        F --> G1["fit() / fill() / exact()"]
        G1 --> H["ImagingNormalized"]
        H --> I1["png()"]
        H --> I2["svg()"]
        H --> I3["terminal()"]
        F --> I1
    end

    I1 --> J["PNG Output"]
    I2 --> K["SVG Output"]
    I3 --> L["Terminal Output"]
```

**Sources:**
*   Pipeline implementation: [src/imaging/pipeline.rs:43-201]()
*   Python Bindings: [bindings/python/src/imaging/pipeline.rs:35-201]()
*   Renderer definitions: [src/imaging/mod.rs:23-37]()
*   Normalization algorithms: [src/imaging/normalize.rs:1-50]()

---

## LLVM-Based Embeddings

The embedding system generates fixed-length vector representations (embeddings) of binary entities (Instructions, Blocks, and Functions). These vectors enable similarity search by mapping semantic and structural features into a shared geometric space.

### Feature Extraction Process

The embedding process relies on lifting binary code to LLVM IR using the `LlvmLifter`. Once lifted, the IR is optimized to a canonical form before features are extracted.

1.  **Lifting**: The entity is lifted to LLVM bitcode [src/embeddings/llvm/mod.rs:90-118]().
2.  **Optimization**: A series of LLVM passes (`mem2reg`, `sroa`, `gvn`, `cfg`, `dce`) are applied to normalize the IR [src/embeddings/llvm/mod.rs:81-88]().
3.  **Feature Families**: Features are categorized into three families:
    *   **Semantic**: Based on instruction opcodes and helper function calls (e.g., `binlex_load`, `binlex_store`) [src/embeddings/llvm/mod.rs:135-159]().
    *   **Control Flow**: Based on basic block counts, successor counts, and graph depth [src/embeddings/llvm/mod.rs:210-225]().
    *   **Sequence**: Based on n-grams of instruction opcodes [src/embeddings/llvm/mod.rs:200-208]().

### Feature Weighting

Different entity types use different weights for their feature families to optimize for similarity:

| Entity Type | Semantic Weight | Control Flow Weight | Sequence Weight |
| :--- | :--- | :--- | :--- |
| **Instruction** | 0.65 | 0.10 | 0.25 |
| **Block** | 0.60 | 0.15 | 0.25 |
| **Function** | 0.50 | 0.30 | 0.20 |

**System Bridge: Code Entity to Embedding Space**

```mermaid
graph LR
    subgraph "Code Entity Space"
        INST["Instruction"]
        BLK["Block"]
        FUNC["Function"]
    end

    subgraph "Transformation Pipeline"
        LIFT["LlvmLifter"]
        OPT["LLVM Optimizer Passes"]
        EXT["Feature Families Extraction"]
    end

    subgraph "Natural Language / Vector Space"
        VEC["f32 Vector (Embedding)"]
        SIM["Similarity Search (LanceDB)"]
    end

    INST & BLK & FUNC --> LIFT
    LIFT --> OPT
    OPT --> EXT
    EXT --> VEC
    VEC --> SIM
```

### Implementation Details

The `Embedding` struct provides the primary interface for generating vectors. It supports multiple backends, though `Llvm` is the primary implementation.

*   **Instruction Embedding**: `embed_instruction` [src/embeddings/mod.rs:69-77]().
*   **Block Embedding**: `embed_block` [src/embeddings/mod.rs:79-85]().
*   **Function Embedding**: `embed_function` [src/embeddings/mod.rs:87-93]().

The final vector is generated by hashing feature tokens into buckets using `XxHash64` and normalizing the resulting histogram [src/embeddings/llvm/mod.rs:161-181]().

**Sources:**
*   Embedding Backend: [src/embeddings/mod.rs:8-94]()
*   LLVM Feature Extraction: [src/embeddings/llvm/mod.rs:1-230]()
*   Function Embedding: [src/embeddings/llvm/function.rs:12-34]()
*   Block Embedding: [src/embeddings/llvm/block.rs:12-34]()
*   Instruction Embedding: [src/embeddings/llvm/instruction.rs:12-34]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/logo.svg](assets/logo.svg)
- [bindings/python/project/binlex/semantics/__init__.py](bindings/python/project/binlex/semantics/__init__.py)
- [bindings/python/project/binlex/semantics/__init__.pyi](bindings/python/project/binlex/semantics/__init__.pyi)
- [bindings/python/src/config/config.rs](bindings/python/src/config/config.rs)
- [bindings/python/src/lifters/llvm.rs](bindings/python/src/lifters/llvm.rs)
- [bindings/python/src/semantics/mod.rs](bindings/python/src/semantics/mod.rs)
- [crates/binlex_tools/binlex-web/src/assets/logo.svg](crates/binlex_tools/binlex-web/src/assets/logo.svg)
- [docs/processors.md](docs/processors.md)
- [src/controlflow/block.rs](src/controlflow/block.rs)
- [src/controlflow/function.rs](src/controlflow/function.rs)
- [src/controlflow/graph.rs](src/controlflow/graph.rs)
- [src/controlflow/instruction.rs](src/controlflow/instruction.rs)
- [src/controlflow/mod.rs](src/controlflow/mod.rs)
- [src/core/architecture.rs](src/core/architecture.rs)
- [src/genetics/allelepair.rs](src/genetics/allelepair.rs)
- [src/genetics/chromosome.rs](src/genetics/chromosome.rs)
- [src/genetics/gene.rs](src/genetics/gene.rs)
- [src/indexing/local/tests.rs](src/indexing/local/tests.rs)
- [src/lifters/backend.rs](src/lifters/backend.rs)
- [src/lifters/llvm/lifter.rs](src/lifters/llvm/lifter.rs)
- [src/lifters/llvm/lifter/encoding.rs](src/lifters/llvm/lifter/encoding.rs)
- [src/lifters/llvm/lifter/syscalls.rs](src/lifters/llvm/lifter/syscalls.rs)
- [src/processor/registry.rs](src/processor/registry.rs)
- [src/runtime/dispatch.rs](src/runtime/dispatch.rs)
- [src/runtime/transports/ipc/pool.rs](src/runtime/transports/ipc/pool.rs)
- [src/semantics/ir/instruction.rs](src/semantics/ir/instruction.rs)
- [src/semantics/ir/validate.rs](src/semantics/ir/validate.rs)
- [src/semantics/mod.rs](src/semantics/mod.rs)
- [src/symbolic/executor.rs](src/symbolic/executor.rs)
- [src/symbolic/state.rs](src/symbolic/state.rs)
- [tests/test_feature_accessors.rs](tests/test_feature_accessors.rs)
- [tests/test_imaging_hashes.rs](tests/test_imaging_hashes.rs)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used throughout the `binlex` framework. It serves as a reference for engineers to understand the mapping between the genomics-inspired terminology and the underlying binary analysis implementation.

## Genetic Representation Terms

Binlex uses a genomics-inspired hierarchy to model binary structures, enabling systematic similarity analysis and pattern matching.

### Allele Pair
A pair of nibbles (a byte) represented in a YARA-compatible format. An allele pair can be concrete (e.g., `90`) or wildcarded (e.g., `??`, `?0`, `0?`).
*   **Code Pointer:** `AllelePair` struct in [src/genetics/allelepair.rs:1-10]().
*   **Data Flow:** Chromosomes are decomposed into `AllelePair` sequences for YARA rule generation.

### Chromosome
A sequence of `AllelePair` objects representing the byte pattern and wildcard mask of a binary entity (Instruction, Block, or Function).
*   **Code Pointer:** `Chromosome` struct in [src/genetics/chromosome.rs:69-74](); `ChromosomeJson` in [src/genetics/chromosome.rs:38-65]().
*   **Implementation:** Stores `raw_bytes` and a `wildcard_mask` of equal length [src/genetics/chromosome.rs:78-90]().

### Gene
The smallest unit of the genetic model, representing a single nibble (4 bits).
*   **Code Pointer:** `Gene` implementation in [src/genetics/gene.rs:1-10]().

### Genome
A collection of chromosomes that define a higher-level binary entity, such as a basic block or a function.
*   **Reference:** [README.md:27-27]().

---

## Control Flow & Analysis Terms

### Basic Block (Block)
A contiguous sequence of instructions with exactly one entry point and one exit point.
*   **Code Pointer:** `Block` struct in [src/controlflow/block.rs:55-121]().
*   **Key Property:** Includes `successor_references` and `predecessor_references` to build the Control Flow Graph (CFG) [src/controlflow/block.rs:81-86]().

### Function
A collection of basic blocks identified as a single logical unit of execution.
*   **Code Pointer:** `Function` struct in [src/controlflow/function.rs:53-119]().
*   **Attributes:** Tracks `cyclomatic_complexity`, `edges`, and whether the function is `contiguous` [src/controlflow/function.rs:83-106]().

### Graph (Control Flow Graph)
The central data structure managing the relationships between instructions, blocks, and functions.
*   **Code Pointer:** `Graph` struct in [src/controlflow/graph.rs:22-40]().
*   **Implementation:** Uses `GraphQueue` to manage addresses during the discovery and analysis stages [src/controlflow/graph.rs:70-81]().

### Markov Importance
A scoring system that uses Markov chains to determine the relative "importance" or "uniqueness" of blocks within a function's CFG.
*   **Code Pointer:** `markov` field in `FunctionJson` [src/controlflow/function.rs:102-104]().

---

## Semantic & Lifting Terms

### IR (Intermediate Representation)
The architecture-neutral representation of instruction semantics. Binlex uses a custom Semantic IR before lifting to LLVM or VEX.
*   **Code Pointer:** `Semantic` struct in [src/semantics/mod.rs:1-20]().

### Lifter
A component that translates binary instructions or semantic IR into a higher-level IR like LLVM Bitcode or VEX IRSB.
*   **Code Pointer:** `Lifter` trait and `LifterBackend` enum in [src/lifters/backend.rs:13-18]().
*   **Backends:** Supports `Llvm` [src/lifters/llvm/lifter.rs:47-57]() and `Vex` [src/lifters/backend.rs:17-17]().

### Symbolic Executor
An engine that executes instructions using symbolic values instead of concrete bytes, allowing for path exploration and constraint solving.
*   **Code Pointer:** `SymbolicExecutor` in [src/symbolic/executor.rs:7-10]().
*   **State Management:** Uses `SymbolicCpuState` to track register and memory values [src/symbolic/executor.rs:55-55]().

---

## System Architecture Mapping

The following diagrams bridge the gap between high-level system concepts and the specific Rust entities in the codebase.

### Analysis Pipeline Flow
This diagram maps the natural language "Analysis Pipeline" to the specific code entities involved in transforming a binary into traits.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Binary["Target Binary (PE/ELF/Mach-O)"]
        Disasm["Disassembly Stage"]
        Genetics["Genetic Extraction"]
        Lifting["IR Lifting"]
    end

    subgraph "Code Entity Space"
        Config["Configuration (src/config/config.rs)"]
        GraphObj["Graph (src/controlflow/graph.rs)"]
        InstObj["Instruction (src/controlflow/instruction.rs)"]
        ChromObj["Chromosome (src/genetics/chromosome.rs)"]
        LlvmLift["Lifter (src/lifters/llvm/lifter.rs)"]
    end

    Binary --> GraphObj
    GraphObj -- "Iterates" --> InstObj
    InstObj -- "Extract Pattern" --> ChromObj
    InstObj -- "Build Semantics" --> LlvmLift
    Config -- "Toggles Features" --> GraphObj
```
**Sources:** [src/controlflow/graph.rs:22-40](), [src/controlflow/instruction.rs:1-20](), [src/genetics/chromosome.rs:69-74](), [src/lifters/llvm/lifter.rs:47-57]().

### Symbolic Execution Architecture
This diagram maps the symbolic execution concepts to the internal execution state and solver interaction.

```mermaid
graph LR
    subgraph "Execution Model"
        Executor["SymbolicExecutor (src/symbolic/executor.rs)"]
        State["SymbolicCpuState (src/symbolic/state.rs)"]
    end

    subgraph "Semantics Layer"
        Semantics["Semantics (src/semantics/mod.rs)"]
        Terminator["SemanticTerminator (src/semantics/mod.rs)"]
    end

    Executor -- "evaluates" --> State
    Executor -- "interprets" --> Semantics
    Semantics -- "defines exit" --> Terminator
    State -- "check path" --> Solver["Z3 Solver (External)"]
```
**Sources:** [src/symbolic/executor.rs:7-10](), [src/semantics/mod.rs:1-20](), [src/symbolic/executor.rs:103-103]().

---

## Abbreviation Reference Table

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **CFG** | Control Flow Graph | Directed graph of basic blocks. | [src/controlflow/graph.rs:22-40]() |
| **IR** | Intermediate Representation | Platform-independent code. | [src/semantics/mod.rs:1-20]() |
| **JIT** | Just-In-Time | Dynamic compilation of lifted IR. | [src/lifters/llvm/lifter.rs:59-63]() |
| **MCP** | Model Context Protocol | Protocol for LLM tool integration. | [README.md:48-48]() |
| **TLSH** | Trend Micro Locality Sensitive Hash | Fuzzy hash for similarity. | [src/genetics/chromosome.rs:63-64]() |
| **ABI** | Application Binary Interface | Function calling conventions. | [src/lifters/backend.rs:4-4]() |

**Sources:** [src/controlflow/graph.rs:22-40](), [src/semantics/mod.rs:1-20](), [src/lifters/llvm/lifter.rs:59-63](), [README.md:48-48](), [src/genetics/chromosome.rs:63-64](), [src/lifters/backend.rs:4-4]().