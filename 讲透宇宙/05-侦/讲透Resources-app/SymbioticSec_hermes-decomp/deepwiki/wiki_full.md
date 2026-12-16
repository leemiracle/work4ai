# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs](crates/hbc-decomp-cli/src/commands/write_cmd.rs)
- [crates/hbc-decomp-cli/src/tui/gitdiff.rs](crates/hbc-decomp-cli/src/tui/gitdiff.rs)
- [crates/hbc-decomp-mcp/Cargo.toml](crates/hbc-decomp-mcp/Cargo.toml)
- [crates/hbc-decomp/Cargo.toml](crates/hbc-decomp/Cargo.toml)
- [mcp-config.example.json](mcp-config.example.json)
- [readme_banner.png](readme_banner.png)

</details>



`hermes-decomp` is a comprehensive toolkit for reverse-engineering **Hermes bytecode** (`.hbc`), the specialized JavaScript execution format used by the Hermes engine in React Native applications. It supports bytecode versions from **HBC 40 to 99** [README.md:5-6]().

The project provides a high-performance Rust library for decompilation and analysis, a feature-rich CLI for manual investigation, and a Model Context Protocol (MCP) server for integrating decompiler capabilities into AI-assisted workflows.

## System Architecture

The project is organized as a Cargo workspace containing three primary crates [Cargo.toml:1-7]():

*   **`hbc-decomp`**: The core library implementing the decompilation pipeline, IR generation, analysis passes, and bytecode modification logic [crates/hbc-decomp/Cargo.toml:2-6]().
*   **`hbc-decomp-cli`**: The primary user interface, providing a command-line tool and an interactive Terminal User Interface (TUI) for exploring `.hbc` files [README.md:31-40]().
*   **`hbc-decomp-mcp`**: A server implementation that exposes decompiler tools to AI assistants via the Model Context Protocol [crates/hbc-decomp-mcp/Cargo.toml:2-6]().

### Component Interaction Diagram

The following diagram illustrates how the different crates interact and the flow from raw bytecode to high-level representations.

**System Component Flow**
```mermaid
graph TD
    subgraph "Workspace"
        CLI["hbc-decomp-cli (Binary)"]
        MCP["hbc-decomp-mcp (Binary)"]
        LIB["hbc-decomp (Library)"]
    end

    HBC[".hbc File"] --> LIB
    LIB -->|"Lifts to IR"| IR["Intermediate Representation"]
    IR -->|"Transformation Pipeline"| JS["JavaScript Output"]
    IR -->|"Assembly Path"| HASM["HASM (Hermes Assembly)"]

    LIB -.->|"Used by"| CLI
    LIB -.->|"Used by"| MCP
    
    CLI -->|"Commands: decompile, tui, xref"| LIB
    MCP -->|"Tools: decompile_function, list_modules"| LIB
```
**Sources:** [Cargo.toml:1-7](), [crates/hbc-decomp-mcp/Cargo.toml:14-14](), [README.md:46-53]()

## Key Capabilities

The toolkit is divided into two primary functional paths: the **Read/Analyze Path** and the **Write Path**.

### Read and Analyze Path
The decompiler uses a multi-stage pipeline to recover JavaScript source code. For large bundles, it utilizes an on-disk cache (`.hdcache`) to speed up subsequent analysis sessions [README.md:59-59]().
*   **Decompilation**: Full-bundle or function-level recovery of JavaScript.
*   **Analysis**: Cross-references (`xref`), call graph generation, and closure/environment analysis [README.md:51-51]().
*   **TUI**: An interactive explorer for navigating disassembly, decompilation, and module structures side-by-side [README.md:38-38]().

### Write Path (Bytecode Modification)
The toolkit supports direct modification of bytecode without requiring the original source code. Note that these tools patch the bytecode or assembly directly; they do **not** recompile modified JavaScript back into bytecode [README.md:60-60]().
*   **HASM**: A textual assembly format for Hermes bytecode [crates/hbc-decomp-cli/src/commands/write_cmd.rs:120-121]().
*   **Patching**: Support for patching strings, replacing function bodies, and injecting stubs (e.g., `LogEntry` or `NopPad`) [crates/hbc-decomp-cli/src/commands/write_cmd.rs:209-213]().

### Code Entity Mapping
This diagram bridges high-level features to the specific internal modules and functions that handle them.

**Feature to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Decompile Function"]
        S2["Patch String"]
        S3["Generate Frida Hooks"]
        S4["Assemble HASM"]
    end

    subgraph "Code Entity Space"
        E1["hbc_decomp::PipelineContext"]
        E2["hbc_decomp::patch_string_by_id"]
        E3["hbc_decomp::generate_frida_for_file"]
        E4["hbc_decomp::parse_hasm_with_context"]
    end

    S1 --- E1
    S2 --- E2
    S3 --- E3
    S4 --- E4
```
**Sources:** [crates/hbc-decomp-cli/src/commands/write_cmd.rs:5-9](), [crates/hbc-decomp-cli/src/commands/write_cmd.rs:120-121](), [crates/hbc-decomp-cli/src/commands/write_cmd.rs:166-166]()

## Getting Started

To begin using `hermes-decomp`, you can either download pre-built binaries for your platform or build the workspace from source using Cargo.

*   **Installation**: Binaries are available for Linux, macOS, and Windows [README.md:9-15]().
*   **Building**: Requires Rust 1.70+. Run `cargo build --release` to produce the `hermes-decomp` and `hermes-mcp` binaries [README.md:23-29]().

For detailed instructions on installation, building, and a quick-start guide to common commands, see **[Getting Started: Installation and Quick Start](#1.1)**.

## Workspace Layout

The project follows a standard Rust workspace structure. Understanding the boundaries between the library and the consumer crates is essential for contributors.

*   **`crates/hbc-decomp`**: Contains the logic for `BytecodeFile` parsing, `IRBuilder`, and the transformation passes.
*   **`crates/hbc-decomp-cli`**: Contains CLI argument parsing, TUI implementation, and command dispatchers.
*   **`crates/hbc-decomp-mcp`**: Implements the Model Context Protocol handlers and session management for AI integration.

For a detailed breakdown of the crates and their internal module structures, see **[Workspace Structure and Crates](#1.2)**.

## Contributing

Contributions are welcome via Pull Requests. It is recommended to open an issue first to discuss proposed changes [CONTRIBUTING.md:5-9](). Ensure that all tests pass across the workspace before submission [CONTRIBUTING.md:14-15]().

**Sources:** [README.md:73-75](), [CONTRIBUTING.md:1-21]()

---

# Page: Getting Started: Installation and Quick Start

# Getting Started: Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [crates/hbc-decomp-cli/Cargo.toml](crates/hbc-decomp-cli/Cargo.toml)
- [crates/hbc-decomp-cli/src/commands/update_cmd.rs](crates/hbc-decomp-cli/src/commands/update_cmd.rs)
- [crates/hbc-decomp-cli/src/tui/gitdiff.rs](crates/hbc-decomp-cli/src/tui/gitdiff.rs)
- [crates/hbc-decomp/build.rs](crates/hbc-decomp/build.rs)
- [crates/hbc-decomp/src/secrets.rs](crates/hbc-decomp/src/secrets.rs)
- [mcp-config.example.json](mcp-config.example.json)
- [readme_banner.png](readme_banner.png)

</details>



This page provides a technical guide for setting up `hermes-decomp`, including binary installation, building from source, and utilizing the integrated self-update mechanism. It also covers the primary command-line workflows for analyzing Hermes Bytecode (`.hbc`) files.

## Installation Methods

### Pre-built Binaries
The project distributes pre-built binaries for Linux, macOS, and Windows via GitHub Releases. The `hbc-decomp-cli` crate is compiled into the `hermes-decomp` binary, while `hbc-decomp-mcp` is compiled into `hermes-mcp` [README.md:9-29]().

| Platform | Architecture | Asset Suffix |
| :--- | :--- | :--- |
| **Linux** | x86_64 | `linux-x86_64` |
| **Linux** | ARM64 | `linux-arm64` |
| **macOS** | ARM64 (Apple Silicon) | `macos-arm64` |
| **macOS** | x86_64 (Intel) | `macos-x86_64` |
| **Windows** | x86_64 | `windows-x86_64` |

**Verification:**
After downloading, verify the integrity of the artifacts using the provided SHA-256 checksums:
```bash
shasum -a 256 -c SHA256SUMS
```
[README.md:17-17]()

### Building from Source
Building requires the Rust toolchain (version 1.70+). The workspace consists of three primary crates: the core library, the CLI, and the MCP server [crates/hbc-decomp-cli/Cargo.toml:1-15]().

```bash
git clone https://github.com/SymbioticSec/hermes-decomp.git
cd hermes-decomp
cargo build --release --workspace
```
The resulting binaries will be located in `target/release/hermes-decomp` and `target/release/hermes-mcp` [README.md:27-29]().

**Sources:** [README.md:7-29](), [crates/hbc-decomp-cli/Cargo.toml:1-37](), [.github/workflows/build.yml:1-58]()

---

## Self-Update Mechanism

The `hermes-decomp` CLI includes a built-in `update` command that interacts with the GitHub Releases API to manage versions without external package managers.

### Implementation Details
The update logic is implemented in `crates/hbc-decomp-cli/src/commands/update_cmd.rs`. It uses a synchronous networking stack (`ureq`) to avoid the overhead of `tokio` in the CLI [crates/hbc-decomp-cli/src/commands/update_cmd.rs:1-5]().

**Update Workflow:**
1.  **Platform Detection:** The `platform_suffix()` function maps `std::env::consts::OS` and `ARCH` to the release asset naming convention [crates/hbc-decomp-cli/src/commands/update_cmd.rs:19-28]().
2.  **Release Discovery:** Fetches JSON from `api.github.com/repos/SymbioticSec/hermes-decomp/releases/latest` and parses it into a `Release` struct using `semver` for version comparison [crates/hbc-decomp-cli/src/commands/update_cmd.rs:72-109]().
3.  **Verification:** Downloads the `SHA256SUMS` file and the platform-specific archive. It computes the SHA-256 of the archive and validates it against the expected hash [crates/hbc-decomp-cli/src/commands/update_cmd.rs:120-144]().
4.  **Atomic Replacement:** The binary is extracted from the archive (using `flate2`/`tar` for Unix or `zip` for Windows) and written to a temporary "staged" path. The `self-replace` crate is then used to atomically swap the running executable [crates/hbc-decomp-cli/src/commands/update_cmd.rs:147-213]().

### Update Commands
```bash
hermes-decomp update --check       # Check for newer versions
hermes-decomp update --install     # Install latest version
hermes-decomp update --version v0.1.7 # Install specific version
```
[README.md:20-21]()

**Sources:** [crates/hbc-decomp-cli/src/commands/update_cmd.rs:1-213](), [crates/hbc-decomp-cli/Cargo.toml:24-31]()

---

## Quick Start Walkthrough

The decompiler provides several modes of operation, ranging from high-level information gathering to deep static analysis and bytecode modification.

### Data Flow: CLI to Core Library
The following diagram illustrates how a CLI command triggers the underlying library components.

**CLI Command Execution Flow**
```mermaid
graph TD
    subgraph "hbc-decomp-cli"
        A["main()"] --> B["Command Dispatcher"]
        B -- "decompile" --> C["decompile_cmd.rs"]
        B -- "info" --> D["info_cmd.rs"]
    end

    subgraph "hbc-decomp"
        C --> E["BytecodeFile::parse()"]
        E --> F["PipelineContext"]
        F --> G["Decompilation Pipeline"]
        G --> H["JavaScript Output"]
        
        D --> E
        E --> I["BytecodeHeader Analysis"]
    end

    style A stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [crates/hbc-decomp-cli/src/main.rs:1-12](), [README.md:31-40](), [crates/hbc-decomp/src/secrets.rs:3-5]()

### Common Commands

#### 1. Inspecting the Bundle
To view the HBC version, function count, and string table statistics:
```bash
hermes-decomp info app.hbc
```
[README.md:34-34]()

#### 2. Disassembly
To view the raw Hermes instructions for a specific function:
```bash
hermes-decomp disasm app.hbc --function 5 --info --show-offsets
```
[README.md:35-35]()

#### 3. Decompilation
Full bundle decompilation uses the `.hdcache` system by default to speed up subsequent runs [README.md:59-59]().
```bash
hermes-decomp decompile app.hbc -o out.js
```
To decompile a single function for quick analysis:
```bash
hermes-decomp decompile app.hbc --function 42
```
[README.md:36-37]()

#### 4. Interactive TUI
The Terminal User Interface provides a multi-pane view for browsing functions, viewing cross-references, and comparing disassembly with decompiled code [crates/hbc-decomp-cli/src/tui/gitdiff.rs:14-16]().
```bash
hermes-decomp tui app.hbc
```
[README.md:38-38]()

#### 5. Secret Scanning
The decompiler includes a `secrets` command that scans the HBC string table using regex patterns for credentials (AWS keys, JWTs, API tokens) [crates/hbc-decomp/src/secrets.rs:23-81]().
```bash
hermes-decomp secrets app.hbc
```
[README.md:52-52]()

**Sources:** [README.md:31-62](), [crates/hbc-decomp/src/secrets.rs:1-132]()

---

## Build-Time Configuration

The `hbc-decomp` library uses a `build.rs` script to embed bytecode definitions directly into the binary. This ensures that the decompiler supports specific HBC versions (40-99) without requiring external JSON files at runtime.

**Build-Time Data Integration**
```mermaid
graph LR
    subgraph "Resources"
        R1["bytecode/*.json"]
        R2["builtins/*.json"]
    end

    subgraph "build.rs"
        B1["parse_version()"]
        B2["emit_build_fingerprint()"]
        B3["FNV-1a Hasher"]
    end

    subgraph "Generated Code"
        G1["bytecode_formats.rs"]
        G2["DECOMP_BUILD_FINGERPRINT"]
    end

    R1 --> B1
    B1 --> G1
    R2 --> G1
    B2 --> B3
    B3 --> G2
```

### Build Fingerprinting
The `emit_build_fingerprint` function in `build.rs` calculates an FNV-1a hash of all source files and embedded resources. This hash is injected as the `DECOMP_BUILD_FINGERPRINT` environment variable [crates/hbc-decomp/build.rs:121-140](). This fingerprint is used by the `.hdcache` system to invalidate caches if the decompiler itself has been modified, preventing stale analysis results [crates/hbc-decomp/build.rs:116-120]().

**Sources:** [crates/hbc-decomp/build.rs:1-168](), [README.md:59-62]()

---

# Page: Workspace Structure and Crates

# Workspace Structure and Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs](crates/hbc-decomp-cli/src/commands/write_cmd.rs)
- [crates/hbc-decomp-mcp/Cargo.toml](crates/hbc-decomp-mcp/Cargo.toml)
- [crates/hbc-decomp/Cargo.toml](crates/hbc-decomp/Cargo.toml)
- [crates/hbc-decomp/src/file/parser/buffer.rs](crates/hbc-decomp/src/file/parser/buffer.rs)
- [crates/hbc-decomp/src/file/parser/function.rs](crates/hbc-decomp/src/file/parser/function.rs)
- [crates/hbc-decomp/src/io.rs](crates/hbc-decomp/src/io.rs)
- [crates/hbc-decomp/src/lib.rs](crates/hbc-decomp/src/lib.rs)

</details>



The `hermes-decomp` project is organized as a Cargo workspace containing three primary crates. This structure separates the core decompilation logic from the user interfaces, allowing the library to be integrated into other Rust projects while providing a standalone CLI and an AI-compatible MCP server.

### Workspace Layout

The workspace is defined in the root `Cargo.toml` and includes three members:
*   `hbc-decomp`: The core library containing the decompilation pipeline and bytecode parsing logic [Cargo.toml:1-7]().
*   `hbc-decomp-cli`: The command-line interface and interactive TUI [Cargo.toml:5-5]().
*   `hbc-decomp-mcp`: A Model Context Protocol (MCP) server for AI assistant integration [Cargo.toml:6-6]().

### Crate Dependencies and Data Flow

The following diagram illustrates the relationship between the crates and the high-level flow of data from a raw `.hbc` file to various outputs.

**Crate Dependency and Data Flow**
```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["hbc-decomp-cli"]
        MCP["hbc-decomp-mcp"]
    end

    subgraph "Core Logic"
        LIB["hbc-decomp (Library)"]
    end

    HBC_FILE[".hbc Binary"] --> LIB
    LIB --> CLI
    LIB --> MCP

    CLI --> DISASM["Disassembly / TUI"]
    CLI --> JS_OUT["JavaScript Source"]
    CLI --> PATCH["Patched .hbc"]
    
    MCP --> AI_TOOLS["AI Tool Responses"]

    style LIB stroke-width:2px
```
**Sources:** [Cargo.toml:1-7](), [crates/hbc-decomp-mcp/Cargo.toml:14-14](), [crates/hbc-decomp/src/lib.rs:1-15]()

---

## 1. Core Library: `hbc-decomp`

The `hbc-decomp` crate is the engine of the project. it provides the tools for parsing, disassembling, and decompiling Hermes bytecode (`.hbc`) files [crates/hbc-decomp/src/lib.rs:1-5]().

### Key Responsibilities
1.  **Parsing**: Handles binary structures like `BytecodeHeader`, `FunctionHeader`, and the string table [crates/hbc-decomp/src/lib.rs:76-78]().
2.  **IR Generation**: Lifts bytecode into a Control Flow Graph (CFG) of Intermediate Representation (IR) nodes via `IRBuilder` [crates/hbc-decomp/src/lib.rs:81-84]().
3.  **Analysis**: Performs closure resolution, Metro module detection, and structure analysis [crates/hbc-decomp/src/lib.rs:86-90]().
4.  **Transformation**: A multi-stage pipeline that simplifies IR and recovers patterns like JSX or async/await [crates/hbc-decomp/src/lib.rs:92-96]().
5.  **Write Path**: Independent of the decompiler, this module provides `patch_function_body`, `inject_stub`, and `serialize_file` for modifying bundles [crates/hbc-decomp/src/lib.rs:113-119]().

### Implementation Details
The library configures a global Rayon thread pool with a 64MB stack size via `configure_thread_pool` to prevent stack overflows during deep recursion in CFG structure recovery on large bundles [crates/hbc-decomp/src/lib.rs:37-52]().

**Sources:** [crates/hbc-decomp/src/lib.rs:7-19](), [crates/hbc-decomp/src/lib.rs:45-52](), [crates/hbc-decomp/src/lib.rs:113-119]()

---

## 2. CLI Binary: `hbc-decomp-cli`

The `hbc-decomp-cli` crate provides the primary user interface. It consumes the `hbc-decomp` library to expose various commands for reverse engineering.

### System Mapping: CLI to Library Entities
The CLI maps user commands directly to library functions and types.

**CLI Command to Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Command Space"
        CMD_ASM["asm / patch-function"]
        CMD_DECOMP["decompile"]
        CMD_SECRETS["secrets"]
        CMD_FRIDA["frida-hooks"]
    end

    subgraph "Library Entity Space"
        LIB_PATCH["patch_function_body()"]
        LIB_DECOMP["Decompiler / PipelineContext"]
        LIB_SCAN["scan_secrets()"]
        LIB_FRIDA["generate_frida_for_file()"]
    end

    CMD_ASM --> LIB_PATCH
    CMD_DECOMP --> LIB_DECOMP
    CMD_SECRETS --> LIB_SCAN
    CMD_FRIDA --> LIB_FRIDA
```
**Sources:** [crates/hbc-decomp-cli/src/commands/write_cmd.rs:5-9](), [crates/hbc-decomp-cli/src/commands/write_cmd.rs:44-44](), [crates/hbc-decomp-cli/src/commands/write_cmd.rs:82-82](), [crates/hbc-decomp-cli/src/commands/write_cmd.rs:121-121]()

### Write Path Safety
The CLI includes logic to warn users when performing write operations on "Modern" HBC files (version 97+ with 12-byte headers), as some features like full file creation are restricted to legacy formats, even though patching and injection are supported [crates/hbc-decomp-cli/src/commands/write_cmd.rs:18-34]().

---

## 3. MCP Server: `hbc-decomp-mcp`

The `hbc-decomp-mcp` crate implements the Model Context Protocol. It allows AI agents (like Claude Desktop) to interact with the decompiler through a standardized JSON-RPC interface.

### Architecture
It uses the `rmcp` crate to handle server transports (stdio or HTTP) and `tokio` for asynchronous execution [crates/hbc-decomp-mcp/Cargo.toml:15-16](). The server wraps the `hbc-decomp` library's `PipelineContext` to provide stateful sessions where a bytecode file is loaded once and queried multiple times by the AI.

### Key Components
*   **Transport**: Supports both standard I/O and HTTP via `axum` [crates/hbc-decomp-mcp/Cargo.toml:15-20]().
*   **Tool Router**: Maps MCP tool calls (e.g., `decompile_function`) to internal library calls, similar to the CLI dispatcher but returning structured JSON.

**Sources:** [crates/hbc-decomp-mcp/Cargo.toml:1-22]()

---

## Bytecode Parsing Infrastructure

Across all crates, the parsing of the physical `.hbc` file relies on a specialized `ByteReader` and format-specific logic.

### Parsing Logic Association
The library differentiates between `Legacy16` and `Modern12` function headers, which dictate how metadata is packed into the binary.

**Bytecode Parsing Association**
```mermaid
graph TD
    subgraph "Natural Language Concept"
        HDR["Function Header"]
        BUF["Literal Buffer"]
        STR["String Table"]
    end

    subgraph "Code Entity Space"
        P_HDR["parse_function_headers()"]
        P_BUF["read_buffer_series()"]
        P_READ["ByteReader"]
        
        L_16["FunctionHeaderLayout::Legacy16"]
        M_12["FunctionHeaderLayout::Modern12"]
    end

    HDR --> P_HDR
    P_HDR --> L_16
    P_HDR --> M_12
    BUF --> P_BUF
    P_BUF --> P_READ
    STR --> P_READ
```
**Sources:** [crates/hbc-decomp/src/file/parser/function.rs:21-24](), [crates/hbc-decomp/src/file/parser/function.rs:33-33](), [crates/hbc-decomp/src/file/parser/function.rs:88-88](), [crates/hbc-decomp/src/file/parser/buffer.rs:18-23](), [crates/hbc-decomp/src/io.rs:3-6]()

### Data Handling
*   **`ByteReader`**: Provides safe, bounds-checked reading with `capacity_hint` to prevent OOM attacks from corrupt headers [crates/hbc-decomp/src/io.rs:29-31](). It supports LEB128 and SLEB128 encodings used throughout the Hermes format [crates/hbc-decomp/src/io.rs:113-157]().
*   **`LiteralValue`**: The `read_buffer_series` function decodes complex JavaScript literals (Numbers, Strings, Booleans, Null) from the Hermes data buffer [crates/hbc-decomp/src/file/parser/buffer.rs:83-120]().

**Sources:** [crates/hbc-decomp/src/io.rs:97-111](), [crates/hbc-decomp/src/file/parser/buffer.rs:58-81]()

---

# Page: Core Library: hbc-decomp

# Core Library: hbc-decomp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-mcp/Cargo.toml](crates/hbc-decomp-mcp/Cargo.toml)
- [crates/hbc-decomp/Cargo.toml](crates/hbc-decomp/Cargo.toml)
- [crates/hbc-decomp/src/file/parser/buffer.rs](crates/hbc-decomp/src/file/parser/buffer.rs)
- [crates/hbc-decomp/src/file/parser/function.rs](crates/hbc-decomp/src/file/parser/function.rs)
- [crates/hbc-decomp/src/io.rs](crates/hbc-decomp/src/io.rs)
- [crates/hbc-decomp/src/lib.rs](crates/hbc-decomp/src/lib.rs)
- [docs/LIBRARY.md](docs/LIBRARY.md)

</details>



The `hbc-decomp` crate is the foundational library of the `hermes-decomp` workspace. It provides the technical machinery required to parse Hermes bytecode (`.hbc`), lift it into a high-level Intermediate Representation (IR), perform complex data-flow and structural analysis, and ultimately generate idiomatic JavaScript.

The library is designed for high performance and safety, utilizing a multi-phase pipeline that supports parallel processing via `rayon` [crates/hbc-decomp/src/lib.rs:37-52]().

## Architecture Overview

The decompilation process is organized into five distinct phases, orchestrated by the `PipelineContext` [crates/hbc-decomp/src/lib.rs:104-110]().

### Decompilation Pipeline Flow

```mermaid
graph TD
    subgraph "Phase 1: Parsing"
        A["BytecodeFile::new()"] --> B["parse_function_headers"]
        B --> C["BytecodeFormat (Opcode Tables)"]
    end

    subgraph "Phase 2: IR Generation"
        C --> D["IRBuilder"]
        D --> E["CFGBuilder"]
    end

    subgraph "Phase 3: Analysis"
        E --> F["ClosureContext Analysis"]
        F --> G["IPA (Inter-Procedural)"]
        G --> H["Structure Recovery"]
    end

    subgraph "Phase 4: Transformation"
        H --> I["SSA & Propagation"]
        I --> J["Pattern Recovery (JSX, Async)"]
    end

    subgraph "Phase 5: Codegen"
        J --> K["Codegen Engine"]
        K --> L["JavaScript Output"]
    end

    style A fill:none,stroke-dasharray: 5 5
    style L fill:none,stroke-dasharray: 5 5
```
**Sources:** [crates/hbc-decomp/src/lib.rs:7-16](), [docs/LIBRARY.md:40-47]()

---

## Major Subsystems

### 1. Bytecode Parsing and File Structure
This subsystem handles the binary deserialization of the `.hbc` format. It uses a `ByteReader` [crates/hbc-decomp/src/io.rs:3-6]() to navigate the file sections, including the string table, function headers, and instruction streams. It supports multiple header layouts, including `Legacy16` (pre-v97) and `Modern12` (v97+) [crates/hbc-decomp/src/file/parser/function.rs:28-88]().

For details, see [Bytecode Parsing and File Structure](#2.1).

### 2. IR Generation
The library lifts raw `Instruction` [crates/hbc-decomp/src/file/structure.rs]() objects into a Control Flow Graph (CFG) composed of `Statement` and `Expression` nodes [crates/hbc-decomp/src/lib.rs:81-84](). This phase abstracts away register-based bytecode into a format suitable for high-level analysis.

For details, see [IR Generation: Bytecode to Intermediate Representation](#2.2).

### 3. Analysis Passes
Once the IR is generated, the library performs several analysis passes to recover semantics lost during compilation:
*   **Closure Analysis:** Tracks environment slots and variable captures [crates/hbc-decomp/src/lib.rs:86-90]().
*   **IPA:** Resolves names and property access across function boundaries.
*   **Metro Detection:** Identifies React Native Metro bundle structures and module boundaries.

For details, see [Analysis Passes](#2.3).

### 4. Transformation Passes
The transformation engine consists of a multi-stage pipeline (26+ stages) that simplifies the IR. This includes SSA conversion, constant propagation, and the recovery of complex patterns like `async/await` and `JSX` [crates/hbc-decomp/src/lib.rs:92-96]().

For details, see [Transformation Passes](#2.4).

### 5. Decompilation Pipeline and Caching
The `PipelineContext` manages the execution of all phases. It includes a caching layer (`.hdcache`) that stores analyzed IR to speed up subsequent decompilation of large bundles [crates/hbc-decomp/src/lib.rs:104-110]().

For details, see [Decompilation Pipeline and Caching](#2.5).

---

## Public API Example

The library's primary entry point is the `Decompiler` struct.

```rust
use hbc_decomp::{Decompiler, DecompileOptionsV2};

let bytes = std::fs::read("app.hbc").unwrap();
let decompiler = Decompiler::new(&bytes).unwrap();

// Standard optimized decompilation
let options = DecompileOptionsV2::optimized();
let output = decompiler.decompile_function(0, &options).unwrap();
println!("{}", output);
```
**Sources:** [crates/hbc-decomp/src/lib.rs:23-32](), [docs/LIBRARY.md:12-28]()

---

## Write Path (Bytecode Modification)

Separate from the decompilation pipeline, the library provides a "Write Path" for modifying existing Hermes bundles without full recompilation. This includes:
*   **HASM:** A textual assembly format for Hermes instructions [crates/hbc-decomp/src/lib.rs:113-119]().
*   **Patching:** Utilities for replacing function bodies or modifying the string table [crates/hbc-decomp/src/lib.rs:116-117]().

For details, see [Write Path: Bytecode Modification](#3).

---

## Code Entity Mapping

| Logic Space | Code Entity (Struct/Enum/Module) | File Path |
| :--- | :--- | :--- |
| **Binary Reader** | `ByteReader` | [crates/hbc-decomp/src/io.rs]() |
| **HBC File Model** | `BytecodeFile` | [crates/hbc-decomp/src/file/structure.rs]() |
| **IR Representation** | `CFG`, `BasicBlock`, `Statement` | [crates/hbc-decomp/src/ir/mod.rs]() |
| **Transformation** | `propagate`, `simplify_expr` | [crates/hbc-decomp/src/transforms/mod.rs]() |
| **JavaScript Output** | `Codegen` | [crates/hbc-decomp/src/transforms/codegen.rs]() |
| **Orchestration** | `PipelineContext` | [crates/hbc-decomp/src/pipeline/context.rs]() |

**Sources:** [crates/hbc-decomp/src/lib.rs:54-126]()

---

# Page: Bytecode Parsing and File Structure

# Bytecode Parsing and File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [crates/hbc-decomp/build.rs](crates/hbc-decomp/build.rs)
- [crates/hbc-decomp/resources/bytecode/Bytecode98.json](crates/hbc-decomp/resources/bytecode/Bytecode98.json)
- [crates/hbc-decomp/src/analysis/ipa/inference.rs](crates/hbc-decomp/src/analysis/ipa/inference.rs)
- [crates/hbc-decomp/src/disasm.rs](crates/hbc-decomp/src/disasm.rs)
- [crates/hbc-decomp/src/file/parser/buffer.rs](crates/hbc-decomp/src/file/parser/buffer.rs)
- [crates/hbc-decomp/src/file/parser/function.rs](crates/hbc-decomp/src/file/parser/function.rs)
- [crates/hbc-decomp/src/file/parser/helpers.rs](crates/hbc-decomp/src/file/parser/helpers.rs)
- [crates/hbc-decomp/src/file/parser/instructions.rs](crates/hbc-decomp/src/file/parser/instructions.rs)
- [crates/hbc-decomp/src/file/structure.rs](crates/hbc-decomp/src/file/structure.rs)
- [crates/hbc-decomp/src/io.rs](crates/hbc-decomp/src/io.rs)
- [crates/hbc-decomp/src/lib.rs](crates/hbc-decomp/src/lib.rs)
- [crates/hbc-decomp/src/pipeline/batch.rs](crates/hbc-decomp/src/pipeline/batch.rs)
- [crates/hbc-decomp/src/pipeline/mod.rs](crates/hbc-decomp/src/pipeline/mod.rs)
- [crates/hbc-decomp/src/secrets.rs](crates/hbc-decomp/src/secrets.rs)

</details>



This section details the initial phase of the decompilation pipeline: transforming a raw Hermes Bytecode (`.hbc`) binary into a structured `BytecodeFile` object. This involves navigating the Hermes file format, handling version-specific header layouts, and decoding variable-length instruction streams.

## Overview of the Parsing Pipeline

The parsing process is managed by the `hbc-decomp` library and is the first stage of the `PipelineContext` initialization [crates/hbc-decomp/src/lib.rs:11-12](). It uses a specialized `ByteReader` to safely traverse the binary data, ensuring that corrupt or malicious files do not cause buffer overflows or excessive memory allocations [crates/hbc-decomp/src/io.rs:21-31]().

### Data Flow: From Binary to Structured File

| Stage | Responsibility | Key Entities |
| :--- | :--- | :--- |
| **Header Parsing** | Validates magic numbers and determines the bytecode version. | `BytecodeHeader`, `HeaderLayout` |
| **Section Mapping** | Identifies the start and end of various data tables (strings, functions, etc.). | `SectionInfo`, `ByteReader` |
| **Header Decoding** | Parses function headers using either Legacy16 or Modern12 bitfield layouts. | `FunctionHeader`, `FunctionHeaderLayout` |
| **String Table** | Decodes UTF-8 and UTF-16 strings and identifies JavaScript identifiers. | `StringTableEntry` |
| **Instruction Decoding** | Disassembles raw bytes into opcode/operand pairs based on the version's format. | `Instruction`, `BytecodeFormat` |

Sources: [crates/hbc-decomp/src/lib.rs:74-78](), [crates/hbc-decomp/src/file/parser/function.rs:21-28]()

## The Bytecode Header and Layouts

Every HBC file begins with a `BytecodeHeader`. The decompiler supports two primary layouts for this header and the subsequent function headers, which changed significantly in Hermes version 97.

### Function Header Layouts
1.  **Legacy16 (Pre-v97):** A 16-byte bitfield structure. It uses a 128-bit word to pack fields like `offset`, `param_count`, and `registers` [crates/hbc-decomp/src/file/parser/function.rs:33-58]().
2.  **Modern12 (v97+):** A 12-byte bitfield structure optimized for newer Hermes features like `loop_depth` and split register counts (number vs. non-pointer) [crates/hbc-decomp/src/file/parser/function.rs:88-120]().

### Overflow Handling
If a function's metadata (e.g., number of registers or bytecode size) exceeds the capacity of the small bitfield, the `FLAG_OVERFLOWED` bit is set [crates/hbc-decomp/src/file/parser/function.rs:60-61](). The decompiler then treats the inline header as a pointer to a "large" out-of-line header structure [crates/hbc-decomp/src/file/parser/function.rs:122-125]().

### Entity Association Diagram: Parsing Logic
The following diagram maps the high-level parsing concepts to the specific Rust structs and functions that implement them.

```mermaid
graph TD
    subgraph "File Space"
        HBC["Raw .hbc Binary"]
    end

    subgraph "Code Entity Space (hbc-decomp)"
        BR["ByteReader (io.rs)"]
        BCH["BytecodeHeader (format.rs)"]
        PFH["parse_function_headers (parser/function.rs)"]
        BF["BytecodeFile (file/structure.rs)"]
        
        subgraph "Header Layouts"
            L16["Legacy16 (u128 bitfield)"]
            M12["Modern12 (96-bit word)"]
        end
    end

    HBC --> BR
    BR --> BCH
    BCH --> PFH
    PFH --> L16
    PFH --> M12
    L16 --> BF
    M12 --> BF
```
Sources: [crates/hbc-decomp/src/io.rs:3-6](), [crates/hbc-decomp/src/format.rs:77-77](), [crates/hbc-decomp/src/file/parser/function.rs:21-24]()

## Instruction Decoding and Opcode Tables

Hermes uses a variable-length instruction format. To decode these, the decompiler requires a `BytecodeFormat`—a schema defining every valid opcode and its operand types for a specific Hermes version.

### Build-Time Opcode Generation
Rather than hardcoding tables, the project uses `build.rs` to scan `resources/bytecode/*.json` files at compile time [crates/hbc-decomp/build.rs:13-23](). These JSON files contain the official opcode definitions for versions 42 through 98+.
- `build.rs` generates `bytecode_formats.rs` in the `OUT_DIR` [crates/hbc-decomp/build.rs:28-30]().
- It embeds these tables using `include_str!` for high-performance access at runtime [crates/hbc-decomp/build.rs:59-60]().

### The Decoding Loop
The `decode_function_instructions` function iterates through a function's bytecode segment [crates/hbc-decomp/src/file/parser/instructions.rs:6-10](). For each instruction:
1. It reads the first byte as the **Opcode** [crates/hbc-decomp/src/file/parser/instructions.rs:38]().
2. It looks up the opcode definition in the `BytecodeFormat` [crates/hbc-decomp/src/file/parser/instructions.rs:39-42]().
3. It consumes the following bytes based on the defined **OperandTypes** (e.g., `Reg8`, `UInt32`, `Addr32`) [crates/hbc-decomp/src/file/parser/instructions.rs:44-50]().

Sources: [crates/hbc-decomp/build.rs:1-114](), [crates/hbc-decomp/src/file/parser/instructions.rs:33-62](), [crates/hbc-decomp/resources/bytecode/Bytecode98.json:1-40]()

## String Table and Literal Buffers

Hermes stores strings and complex literals in centralized buffers to reduce redundancy.

### String Table
The `BytecodeFile` maintains a list of `StringTableEntry` objects. During parsing, the decompiler handles:
- **UTF-8 vs UTF-16:** Hermes supports both encodings within the same bundle [crates/hbc-decomp/src/file/structure.rs:208-209]().
- **Identifier Identification:** Certain strings are flagged as JS identifiers, which is crucial for property name recovery [crates/hbc-decomp/src/file/structure.rs:209-210]().

### Literal Value Buffers
Complex objects and arrays are stored in a specialized "buffer series." The `read_buffer_series` function decodes these using a tagged format [crates/hbc-decomp/src/file/parser/buffer.rs:18-23]():
- **Tags:** Identify the type (e.g., `Null`, `Number`, `ShortString`) [crates/hbc-decomp/src/file/parser/buffer.rs:6-16]().
- **Lengths:** Indicate how many values of that type follow [crates/hbc-decomp/src/file/parser/buffer.rs:61-66]().

### Entity Association Diagram: Data Extraction
This diagram shows how different data types are extracted from the file structure and used by the analysis layers.

```mermaid
graph LR
    subgraph "BytecodeFile (file/structure.rs)"
        ST["String Table"]
        LB["Literal Buffers"]
        IH["Identifier Hashes"]
    end

    subgraph "Extraction Logic"
        RBS["read_buffer_series (parser/buffer.rs)"]
        SS["scan_secrets (secrets.rs)"]
    end

    subgraph "Output/Analysis"
        LV["LiteralValue"]
        SH["SecretHit"]
    end

    ST --> RBS
    LB --> RBS
    RBS --> LV
    ST --> SS
    SS --> SH
```
Sources: [crates/hbc-decomp/src/file/parser/buffer.rs:18-23](), [crates/hbc-decomp/src/secrets.rs:101-103]()

## Secret Scanning
As part of the file structure analysis, the decompiler can scan the parsed string table for sensitive information using `scan_secrets` [crates/hbc-decomp/src/secrets.rs:101-102](). It uses a set of pre-defined regex patterns for AWS keys, Stripe tokens, Slack webhooks, and generic API keys [crates/hbc-decomp/src/secrets.rs:31-79](). This is performed directly on the `BytecodeFile` strings before any IR is generated.

Sources: [crates/hbc-decomp/src/secrets.rs:1-132]()

---

# Page: IR Generation: Bytecode to Intermediate Representation

# IR Generation: Bytecode to Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/file/parser/parsing.rs](crates/hbc-decomp/src/file/parser/parsing.rs)
- [crates/hbc-decomp/src/ir/builder/dispatch.rs](crates/hbc-decomp/src/ir/builder/dispatch.rs)
- [crates/hbc-decomp/src/ir/builder/env_state.rs](crates/hbc-decomp/src/ir/builder/env_state.rs)
- [crates/hbc-decomp/src/ir/builder/mod.rs](crates/hbc-decomp/src/ir/builder/mod.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_call.rs](crates/hbc-decomp/src/ir/builder/opcodes_call.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_environment.rs](crates/hbc-decomp/src/ir/builder/opcodes_environment.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs](crates/hbc-decomp/src/ir/builder/opcodes_flow.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs](crates/hbc-decomp/src/ir/builder/opcodes_generator.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_obj.rs](crates/hbc-decomp/src/ir/builder/opcodes_obj.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_prop.rs](crates/hbc-decomp/src/ir/builder/opcodes_prop.rs)
- [crates/hbc-decomp/src/ir/cfg/mod.rs](crates/hbc-decomp/src/ir/cfg/mod.rs)
- [crates/hbc-decomp/src/pipeline/ir_gen.rs](crates/hbc-decomp/src/pipeline/ir_gen.rs)
- [crates/hbc-decomp/src/transforms/mod.rs](crates/hbc-decomp/src/transforms/mod.rs)

</details>



The IR generation phase is the first stage of the decompilation pipeline, responsible for lifting raw Hermes Bytecode (HBC) instructions into a high-level **Control Flow Graph (CFG)** composed of **Statement** and **Expression** nodes. This process transforms linear bytecode into a structured representation that captures the logic of the original JavaScript.

### The IR Generation Pipeline

The generation process is orchestrated by `generate_ir` in `crates/hbc-decomp/src/pipeline/ir_gen.rs`. It follows a multi-stage flow to move from raw bytes to a refined IR.

| Stage | Name | Description |
| :--- | :--- | :--- |
| **F1** | **IR Build** | `IRBuilder` and `CFGBuilder` parse bytecode and dispatch to opcode handlers. |
| **F2** | **SSA Conversion** | Transforms the IR into Static Single Assignment form using `transform_to_ssa`. |
| **F3** | **Propagation** | Performs cross-block and intra-block copy/constant propagation. |
| **F4** | **Simplification** | Runs `simplify_statements` to reduce complex expressions. |
| **F5** | **Structure Recovery** | `StructureAnalysis` converts the CFG into nested `if`, `while`, and `try` blocks. |

**Sources:** [crates/hbc-decomp/src/pipeline/ir_gen.rs:22-67]()

---

### Core Components: IRBuilder and CFGBuilder

The lifting process relies on two primary classes that work in tandem to construct the function's representation.

#### 1. IRBuilder
The `IRBuilder` iterates through the instructions of a function. It maintains the state required to resolve operands, such as string indices and register numbers.
*   **Key Function**: `build_function(function_id)` iterates through bytecode, identifying basic block boundaries (jump targets) and calling the dispatch logic [crates/hbc-decomp/src/ir/builder/ir_builder.rs:16-16]().

#### 2. CFGBuilder
The `CFGBuilder` manages the actual graph structure. It tracks the `current_block` and provides methods to emit IR nodes or terminate blocks.
*   `emit(stmt)`: Adds a `Statement` to the active block [crates/hbc-decomp/src/ir/builder/mod.rs:60-64]().
*   `terminate(term)`: Sets the `Terminator` (Jump, Branch, Return, Throw) for the active block [crates/hbc-decomp/src/ir/builder/mod.rs:66-70]().
*   `get_or_create_block(offset)`: Maps bytecode offsets to `BlockId`s to handle forward and backward jumps [crates/hbc-decomp/src/ir/builder/mod.rs:51-58]().

**Sources:** [crates/hbc-decomp/src/ir/builder/mod.rs:22-94](), [crates/hbc-decomp/src/ir/cfg/mod.rs:44-50]()

---

### The Dispatch Pipeline

Every instruction is passed through `dispatch_instruction` in `crates/hbc-decomp/src/ir/builder/dispatch.rs`. This function acts as a router, matching the opcode name against specialized handler categories.

#### Opcode Handler Categories

| Category | Module | Handled Operations |
| :--- | :--- | :--- |
| **Load** | `opcodes_load.rs` | `Mov`, `LoadConstString`, `LoadParam`, `GetGlobalObject`. |
| **Arithmetic** | `opcodes_arith.rs` | `Add`, `Sub`, `Mul`, `BitAnd`, `Eq`, `TypeOf`, `Inc`. |
| **Property** | `opcodes_prop.rs` | `GetById`, `PutByVal`, `DelById`, `TypeOfIs`. |
| **Call** | `opcodes_call.rs` | `Call`, `Construct`, `CreateClosure`. |
| **Environment** | `opcodes_environment.rs` | `CreateEnvironment`, `LoadFromEnvironment`. |
| **Flow** | `opcodes_flow.rs` | `Jmp`, `JmpTrue`, `Ret`, `Throw`, `SwitchImm`. |

**Sources:** [crates/hbc-decomp/src/ir/builder/dispatch.rs:24-68]()

---

### Control Flow and Terminators

The `FlowResult` enum determines how the `IRBuilder` handles the result of an instruction. If an instruction produces a `Jump`, `Branch`, or `Return`, the current basic block is closed, and a `Terminator` is applied.

#### Control Flow Mapping
*   **Unconditional Jumps**: `handle_jmp` creates a `Terminator::Jump(target)` [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs:37-40]().
*   **Conditional Branches**: `handle_jmp_cond` (e.g., `JmpTrue`) calculates the `target` and `fallthrough` offsets to create a `Terminator::Branch` [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs:44-64]().
*   **Switches**: `handle_switch_imm` processes `SwitchImm` opcodes into a `Terminator::Switch` with multiple case targets [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs:28-33]().

#### Type Specialization: TypeOfIs
Modern Hermes (HBC >= 97) uses bitmasks for type checks. The IR generator reconstructs these into readable expressions like `typeof x === "string"` or `typeof x !== "object"` via `typeof_is_condition` [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs:139-167]().

**Sources:** [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs:9-34](), [crates/hbc-decomp/src/ir/cfg/mod.rs:8-13]()

---

### Data Flow and Environment Tracking

Because Hermes uses a register-based VM with explicit environment objects for closures, the IR generator must track the "nesting level" of environment registers.

#### EnvRegMap
The `EnvRegMap` tracks which environment level (0 = current, 1 = parent, etc.) is stored in which register.
*   When `CreateEnvironment r0` is called, `r0` is mapped to level 0 [crates/hbc-decomp/src/ir/builder/env_state.rs:54-54]().
*   When `GetEnvironment r1, 1` is called, `r1` is mapped to level 1 [crates/hbc-decomp/src/ir/builder/env_state.rs:55-55]().
*   `LoadFromEnvironment` uses this map to emit a `ClosureVar { level, slot }`, allowing later analysis passes to resolve variable names correctly [crates/hbc-decomp/src/ir/builder/env_state.rs:9-11]().

**Sources:** [crates/hbc-decomp/src/ir/builder/env_state.rs:15-45]()

---

### Code Entity Space Bridge

The following diagrams illustrate the relationship between bytecode concepts and the Rust entities that process them.

#### Bytecode Dispatch Logic
```mermaid
graph TD
    subgraph "Bytecode Space"
        INST["Instruction (Opcode + Operands)"]
    end

    subgraph "Code Entity Space: Dispatch"
        DISPATCH["dispatch_instruction()"]
        ENV["try_env_handlers()"]
        LOAD["try_load_handlers()"]
        ARITH["try_arith_handlers()"]
        FLOW["try_flow_handlers()"]
    end

    subgraph "IR Node Space"
        STMT["Statement"]
        EXPR["Expression"]
        FRES["FlowResult"]
    end

    INST --> DISPATCH
    DISPATCH --> ENV
    DISPATCH --> LOAD
    DISPATCH --> ARITH
    DISPATCH --> FLOW

    ENV --> FRES
    LOAD --> STMT
    ARITH --> STMT
    FLOW --> FRES
```
**Sources:** [crates/hbc-decomp/src/ir/builder/dispatch.rs:24-68](), [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs:9-34]()

#### CFG Construction Workflow
```mermaid
graph LR
    subgraph "Input"
        BC["BytecodeStream"]
    end

    subgraph "Processing: IRBuilder"
        IRB["IRBuilder::build_function()"]
        CFGB["CFGBuilder"]
    end

    subgraph "Output: CFG"
        BB["BasicBlock"]
        TERM["Terminator"]
    end

    BC --> IRB
    IRB -->|1. Create Blocks| CFGB
    IRB -->|2. Emit Stmts| CFGB
    IRB -->|3. Terminate| CFGB
    CFGB --> BB
    CFGB --> TERM
```
**Sources:** [crates/hbc-decomp/src/ir/builder/mod.rs:22-94](), [crates/hbc-decomp/src/ir/cfg/mod.rs:44-50]()

---

### Property and Call Handling

Property access and function calls require special handling due to the Hermes frame layout.

*   **Member Access**: `handle_get_by_id` converts string indices into `PropertyKey::Ident` [crates/hbc-decomp/src/ir/builder/opcodes_prop.rs:8-41]().
*   **Super Calls**: `handle_get_by_id_with_receiver` (HBC >= 97) is specifically used for `super.prop` access and is reconstructed as `Expression::Value(Value::Super)` [crates/hbc-decomp/src/ir/builder/opcodes_prop.rs:51-77]().
*   **Implicit Arguments**: Instructions like `Call` do not encode argument registers directly. The `IRBuilder` uses `resolve_implicit_args_from` to calculate argument registers based on the `frame_size` and `THIS_ARG_FROM_TOP` constant [crates/hbc-decomp/src/ir/builder/opcodes_call.rs:25-37]().

**Sources:** [crates/hbc-decomp/src/ir/builder/opcodes_prop.rs:1-112](), [crates/hbc-decomp/src/ir/builder/opcodes_call.rs:74-95]()

---

# Page: Analysis Passes

# Analysis Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs](crates/hbc-decomp-cli/src/commands/decompile_cmd.rs)
- [crates/hbc-decomp/src/analysis/closure/context.rs](crates/hbc-decomp/src/analysis/closure/context.rs)
- [crates/hbc-decomp/src/analysis/closure/info.rs](crates/hbc-decomp/src/analysis/closure/info.rs)
- [crates/hbc-decomp/src/analysis/ipa/mod.rs](crates/hbc-decomp/src/analysis/ipa/mod.rs)
- [crates/hbc-decomp/src/analysis/loops.rs](crates/hbc-decomp/src/analysis/loops.rs)
- [crates/hbc-decomp/src/analysis/naming/generation.rs](crates/hbc-decomp/src/analysis/naming/generation.rs)
- [crates/hbc-decomp/src/analysis/naming/registers.rs](crates/hbc-decomp/src/analysis/naming/registers.rs)
- [crates/hbc-decomp/src/analysis/reaching.rs](crates/hbc-decomp/src/analysis/reaching.rs)
- [crates/hbc-decomp/src/analysis/structure/loops.rs](crates/hbc-decomp/src/analysis/structure/loops.rs)
- [crates/hbc-decomp/src/analysis/structure/recovery.rs](crates/hbc-decomp/src/analysis/structure/recovery.rs)
- [crates/hbc-decomp/src/format.rs](crates/hbc-decomp/src/format.rs)
- [crates/hbc-decomp/src/ir/builder/ir_builder.rs](crates/hbc-decomp/src/ir/builder/ir_builder.rs)

</details>



Analysis passes operate on the lifted Intermediate Representation (IR) to recover semantic information that is not explicitly present in the Hermes bytecode. These passes perform tasks ranging from local register role inference to global inter-procedural name propagation and control flow structurization.

The analysis subsystem bridges the gap between raw `Statement` and `Expression` nodes and a high-level understanding of the program's closure structure, variable naming, and module relationships.

### Analysis Pipeline Overview

The analysis passes are typically orchestrated by the `Decompiler` and `PipelineContext` during the decompilation process [crates/hbc-decomp/src/pipeline/context.rs:1-20](). The following diagram illustrates the flow of information through the primary analysis components:

**Analysis Data Flow**
```mermaid
graph TD
    subgraph "IR Space"
        [CFG] --> [StructureAnalysis]
        [CFG] --> [RegisterAnalysis]
    end

    subgraph "Analysis Space"
        [StructureAnalysis] --> [ClosureInfo::analyze]
        [RegisterAnalysis] --> [NamingGeneration]
        [ClosureInfo::analyze] --> [ClosureContext]
        [ClosureContext] --> [IPA::run_ipa]
        [MetroRegistry] --> [IPA::run_ipa]
    end

    subgraph "Result Space"
        [IPA::run_ipa] --> [GlobalAnalysis]
        [GlobalAnalysis] --> [FinalCodegen]
    end

    [CFGBuilder] -- "crates/hbc-decomp/src/ir/builder/ir_builder.rs:37-59" --> [CFG]
    [StructureAnalysis] -- "crates/hbc-decomp/src/analysis/structure/recovery.rs:21-60" --> [Structure]
    [ClosureInfo::analyze] -- "crates/hbc-decomp/src/analysis/closure/info.rs:77-86" --> [ClosureInfo]
    [IPA::run_ipa] -- "crates/hbc-decomp/src/analysis/ipa/mod.rs:41-45" --> [GlobalAnalysis]
```

**Sources:** [crates/hbc-decomp/src/ir/builder/ir_builder.rs:37-59](), [crates/hbc-decomp/src/analysis/structure/recovery.rs:21-60](), [crates/hbc-decomp/src/analysis/closure/info.rs:77-86](), [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-45]()

---

### Closure and Environment Analysis
Hermes manages captured variables through environment slots. The `ClosureInfo` struct tracks these slots, recording whether they hold constants, functions, or variables [crates/hbc-decomp/src/analysis/closure/info.rs:11-21](). 

Key responsibilities include:
* **Slot Tracking:** Mapping environment levels and slots to stable names, handling aggressive slot reuse by the Hermes compiler [crates/hbc-decomp/src/analysis/closure/info.rs:51-75]().
* **Async/Generator Propagation:** Propagating `async` and `generator` flags from outer wrappers to inner implementation bodies [crates/hbc-decomp/src/analysis/closure/context.rs:109-132]().
* **Metro Role Assignment:** Identifying parameters of Metro factory functions (e.g., `require`, `module`, `exports`) and naming their captured closure slots accordingly [crates/hbc-decomp/src/analysis/closure/info.rs:179-187]().

For details, see [Closure and Environment Analysis](#2.3.1).

**Sources:** [crates/hbc-decomp/src/analysis/closure/info.rs:11-75](), [crates/hbc-decomp/src/analysis/closure/context.rs:109-132]()

---

### Inter-Procedural Analysis (IPA)
The IPA pass performs cross-function analysis to improve naming and detect dead code across the entire bytecode bundle. It constructs a `CallGraph` to track relationships between functions [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-54]().

Key responsibilities include:
* **Parameter Naming:** Voting on parameter names based on how they are used at call sites and within function bodies [crates/hbc-decomp/src/analysis/ipa/mod.rs:117-133]().
* **Link Propagation:** Propagating names through `ParamLink` structures, connecting callers to callees in both top-down and bottom-up passes [crates/hbc-decomp/src/analysis/ipa/mod.rs:136-174]().
* **Heuristic Inference:** Using error strings and property access patterns to guess semantic names for generic arguments [crates/hbc-decomp/src/analysis/ipa/mod.rs:76-114]().

For details, see [Inter-Procedural Analysis (IPA)](#2.3.2).

**Sources:** [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-174]()

---

### Metro Module Detection
This pass identifies React Native / Metro bundles and recovers the original module structure. It builds a `MetroRegistry` that maps internal Hermes function IDs to module paths and names.

Key responsibilities include:
* **Bundle Detection:** Identifying the Metro factory pattern and the `__d` (define) or `define` calls.
* **Dependency Mapping:** Resolving `require(n)` calls using the module's `dependencyMap`.

For details, see [Metro Module Detection and Propagation](#2.3.3).

---

### Structure Recovery
The structure recovery phase (or "Structurization") converts the flat Control Flow Graph (CFG) into nested JavaScript constructs like `if`, `while`, `for`, and `try/catch` [crates/hbc-decomp/src/analysis/structure/recovery.rs:21-60]().

| Component | Role | Code Entity |
|-----------|------|-------------|
| **Loop Detection** | Identifies back-edges and loop headers using dominator analysis. | `detect_loops` [crates/hbc-decomp/src/analysis/loops.rs:21-74]() |
| **Dominator Analysis** | Computes which blocks must be passed through to reach others. | `compute_dominators` [crates/hbc-decomp/src/analysis/loops.rs:110-167]() |
| **Loop Recovery** | Converts detected loops into `While`, `For`, or `DoWhile` IR nodes. | `recover_loop` [crates/hbc-decomp/src/analysis/structure/loops.rs:6-51]() |
| **Exception Recovery** | Collapses multiple Hermes exception ranges into single `TryCatch` blocks. | `recover_structure` [crates/hbc-decomp/src/analysis/structure/recovery.rs:90-111]() |

**Sources:** [crates/hbc-decomp/src/analysis/loops.rs:21-167](), [crates/hbc-decomp/src/analysis/structure/recovery.rs:21-111]()

---

### Naming and Register Analysis
Register analysis infers the "role" of a register based on its usage (e.g., whether it is used as an object, array, or function) to generate meaningful variable names [crates/hbc-decomp/src/analysis/naming/registers.rs:37-45]().

**Register Naming Heuristics**
```mermaid
graph TD
    [RegisterInfo] --> [infer_role_from_value]
    [RegisterInfo] --> [infer_type_from_properties]
    
    subgraph "Naming Logic"
        [infer_type_from_properties] -- "latitude/longitude" --> [location]
        [infer_type_from_properties] -- "email/password" --> [user]
        [RegisterRole::Array] --> [arr]
        [RegisterRole::Function] -- "Babel helper" --> [fname]
        [RegisterRole::Function] -- "Generic" --> [fn]
    end

    [generate_name] -- "crates/hbc-decomp/src/analysis/naming/generation.rs:33-96" --> [Final Name]
```

**Sources:** [crates/hbc-decomp/src/analysis/naming/registers.rs:5-35](), [crates/hbc-decomp/src/analysis/naming/generation.rs:4-31]()

---

### Reaching Definitions
The `ReachingDefs` analysis determines which assignments to a register might reach a specific point in the CFG [crates/hbc-decomp/src/analysis/reaching.rs:19-22](). While currently reserved for future optimization passes like global constant propagation, the infrastructure performs fixed-point iteration using Reverse Postorder (RPO) to track `DefSite` locations [crates/hbc-decomp/src/analysis/reaching.rs:25-76]().

**Sources:** [crates/hbc-decomp/src/analysis/reaching.rs:6-76]()

---

# Page: Closure and Environment Analysis

# Closure and Environment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs](crates/hbc-decomp-cli/src/commands/decompile_cmd.rs)
- [crates/hbc-decomp/src/analysis/closure/context.rs](crates/hbc-decomp/src/analysis/closure/context.rs)
- [crates/hbc-decomp/src/analysis/closure/info.rs](crates/hbc-decomp/src/analysis/closure/info.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/depmap_rewrite.rs](crates/hbc-decomp/src/analysis/metro/propagation/depmap_rewrite.rs)
- [crates/hbc-decomp/src/transforms/var_naming/analysis.rs](crates/hbc-decomp/src/transforms/var_naming/analysis.rs)
- [crates/hbc-decomp/src/transforms/var_naming/closure_definitions.rs](crates/hbc-decomp/src/transforms/var_naming/closure_definitions.rs)
- [crates/hbc-decomp/src/transforms/var_naming/closure_inference.rs](crates/hbc-decomp/src/transforms/var_naming/closure_inference.rs)
- [crates/hbc-decomp/src/transforms/var_naming/closure_usage.rs](crates/hbc-decomp/src/transforms/var_naming/closure_usage.rs)
- [crates/hbc-decomp/src/transforms/var_naming/state.rs](crates/hbc-decomp/src/transforms/var_naming/state.rs)

</details>



Closure and environment analysis is a critical subsystem in `hbc-decomp` responsible for recovering the lexical scope structure of the original JavaScript source. Hermes bytecode aggressively lowers lexical variables into environment slots, often stripping variable names and reusing slots for different purposes. This analysis tracks these slots, resolves parent-child function relationships, propagates async/generator flags, and applies heuristics to recover meaningful variable names.

## Overview of Environment Tracking

Hermes uses environment objects to store variables that are captured by nested functions. These are accessed via `GetEnv` and `StoreEnv` instructions (and their variants). The decompiler represents these as `ClosureVar` IR nodes.

### Key Data Structures

*   **`ClosureInfo`**: Stores a mapping of environment slots to their inferred values and names for a single function scope. [crates/hbc-decomp/src/analysis/closure/info.rs:24-26]()
*   **`ClosureContext`**: A global registry that tracks the relationships between all functions in the bytecode file, including parent-child links and aggregated closure information. [crates/hbc-decomp/src/analysis/closure/context.rs:43-51]()
*   **`ClosureSlotValue`**: An enum representing the type of data stored in an environment slot (e.g., a function, a constant, a regex, or a variable). [crates/hbc-decomp/src/analysis/closure/info.rs:12-21]()

### Level and Slot Encoding
To support multi-level closure resolution (accessing a grandparent's scope), the system encodes the lexical `level` and the `slot` index into a single 32-bit key.
*   **High 8 bits**: Lexical level (0 = current, 1 = parent, etc.).
*   **Low 24 bits**: Slot index within that environment.
[crates/hbc-decomp/src/analysis/closure/info.rs:7-9]()

## The Analysis Pipeline

The following diagram illustrates how closure information is extracted and propagated through the system.

### Closure Information Flow
```mermaid
graph TD
    subgraph "Function Scope Analysis"
        A["IR Statements"] --> B["ClosureInfo::analyze"]
        B --> C["analyze_stmt"]
        C --> D["store_slot"]
    end

    subgraph "Global Context Integration"
        D --> E["ClosureContext::add_closure_info"]
        F["IRBuilder"] --> G["ClosureContext::add_child"]
        E & G --> H["ClosureContext::get_closure_info_for(id)"]
    end

    subgraph "Naming & Recovery"
        H --> I["infer_name_from_closure_usage"]
        I --> J["rename_closure_variables_cross_function"]
    end

    style A fill:none
    style J fill:none
```
**Sources:** [crates/hbc-decomp/src/analysis/closure/info.rs:77-86](), [crates/hbc-decomp/src/analysis/closure/context.rs:58-64](), [crates/hbc-decomp/src/transforms/var_naming/closure_definitions.rs:17-20]()

## Slot Reuse and Stability

Hermes reuses environment slots aggressively. A slot might hold a `RegExp` literal at the start of a function and a temporary calculation result later. `ClosureInfo` implements "reuse-aware merge" logic to ensure that ephemeral values do not overwrite stable names.

*   **Stable Values**: Functions and Constants are considered stable. [crates/hbc-decomp/src/analysis/closure/context.rs:28-30]()
*   **Ephemeral Names**: Names like `tmp`, `sum`, `r0`, or `result` are considered ephemeral and are prevented from renaming a slot that already has a stable identity. [crates/hbc-decomp/src/analysis/closure/context.rs:6-26]()
*   **RegExp Handling**: If a slot is used for both a `RegExp` and a non-regex value, the system drops the `RegExp` naming to avoid emitting confusing `re{N}` names for mixed-use slots. [crates/hbc-decomp/src/analysis/closure/info.rs:58-61]()

## Async and Generator Propagation

Hermes (and Babel) lower `async` functions into a chain of generator wrappers. The actual logic resides in an inner generator function, while the outer wrapper handles the async state machine.

1.  **Detection**: Modern bytecode uses `CreateAsyncClosure`. Legacy code is detected via patterns like `_asyncToGenerator`. [crates/hbc-decomp/src/analysis/closure/context.rs:102-104]()
2.  **Propagation**: The `propagate_async_to_generators` function iteratively marks inner generators as `async` if their parent wrapper is marked async. This handles the multi-level chain: `Metro Factory` -> `Async Wrapper` -> `Generator Body`. [crates/hbc-decomp/src/analysis/closure/context.rs:109-132]()

## Metro Factory Role Assignment

In Metro (React Native) bundles, module factory functions receive specific parameters (e.g., `require`, `module`, `exports`, `dependencyMap`). When these parameters are stored in environment slots for use by nested functions, `hbc-decomp` renames them from generic indices to their functional roles.

| Generic Name | Metro Role | Purpose |
| :--- | :--- | :--- |
| `arg0` | `global` | The global object |
| `arg1` | `require` | Module resolution function |
| `arg2` | `metroImportDefault` | Helper for ESM default imports |
| `arg3` | `metroImportAll` | Helper for ESM namespace imports |
| `arg4` | `dependencyMap` | Array of absolute module IDs |

**Sources:** [crates/hbc-decomp/src/analysis/closure/info.rs:179-187](), [crates/hbc-decomp/src/analysis/metro/propagation/depmap_rewrite.rs:164-175]()

## Closure Naming Heuristics

When debug symbols are missing, names are recovered by analyzing how a captured variable is used across all functions that capture it.

### Cross-Function Aggregation
The `rename_closure_variables_cross_function` pass collects usage data for a specific parent slot from all sibling functions. If one sibling calls `closure_N.useState()`, the system can infer `React` as the name for that slot across all other siblings. [crates/hbc-decomp/src/transforms/var_naming/closure_definitions.rs:17-40]()

### Usage Analysis Patterns
The `infer_name_from_closure_usage` function applies several heuristics:

| Pattern | Inferred Name |
| :--- | :--- |
| Accessed methods: `.log`, `.warn`, `.error` | `logger` |
| Accessed hooks: `useState`, `useEffect` | `React` |
| Accessed properties: `jsx`, `jsxs` | `React` |
| Only property accessed is `.current` | `ref` |
| Heavy indexing (`slot[i]`) | `dependencyMap` or `table` |
| Spread usage (`...slot`) with no other access | `args` |

**Sources:** [crates/hbc-decomp/src/transforms/var_naming/closure_inference.rs:4-109]()

### Variable Recovery System Architecture
This diagram bridges the IR representation of closures to the naming recovery logic.

```mermaid
graph LR
    subgraph "Code Entity Space"
        SV["ClosureSlotValue"]
        CI["ClosureInfo"]
        CUI["ClosureUsageInfo"]
    end

    subgraph "Naming Logic (Natural Language Space)"
        IN["infer_name_from_closure_usage"]
        CNM["closure_name_from_method"]
        RH["React/Hook Heuristics"]
    end

    SV -- "stored in" --> CI
    CI -- "aggregated into" --> CUI
    CUI -- "input to" --> IN
    IN -- "uses" --> RH
    CNM -- "provides hints to" --> IN

    style SV stroke-dasharray: 5 5
    style CI stroke-dasharray: 5 5
    style CUI stroke-dasharray: 5 5
```
**Sources:** [crates/hbc-decomp/src/analysis/closure/info.rs:12-26](), [crates/hbc-decomp/src/transforms/var_naming/closure_usage.rs:103-115](), [crates/hbc-decomp/src/transforms/var_naming/closure_inference.rs:4-60]()

---

# Page: Inter-Procedural Analysis (IPA)

# Inter-Procedural Analysis (IPA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/tui/modules.rs](crates/hbc-decomp-cli/src/tui/modules.rs)
- [crates/hbc-decomp/src/analysis/ipa/error_string_hints.rs](crates/hbc-decomp/src/analysis/ipa/error_string_hints.rs)
- [crates/hbc-decomp/src/analysis/ipa/graph.rs](crates/hbc-decomp/src/analysis/ipa/graph.rs)
- [crates/hbc-decomp/src/analysis/ipa/inference.rs](crates/hbc-decomp/src/analysis/ipa/inference.rs)
- [crates/hbc-decomp/src/analysis/ipa/mod.rs](crates/hbc-decomp/src/analysis/ipa/mod.rs)
- [crates/hbc-decomp/src/analysis/ipa/resolution.rs](crates/hbc-decomp/src/analysis/ipa/resolution.rs)
- [crates/hbc-decomp/src/analysis/ipa/structs.rs](crates/hbc-decomp/src/analysis/ipa/structs.rs)
- [crates/hbc-decomp/src/analysis/ipa/traversal.rs](crates/hbc-decomp/src/analysis/ipa/traversal.rs)
- [crates/hbc-decomp/src/analysis/metro/detection.rs](crates/hbc-decomp/src/analysis/metro/detection.rs)
- [crates/hbc-decomp/src/analysis/metro/registry.rs](crates/hbc-decomp/src/analysis/metro/registry.rs)
- [crates/hbc-decomp/src/disasm.rs](crates/hbc-decomp/src/disasm.rs)
- [crates/hbc-decomp/src/file/parser/helpers.rs](crates/hbc-decomp/src/file/parser/helpers.rs)
- [crates/hbc-decomp/src/file/parser/instructions.rs](crates/hbc-decomp/src/file/parser/instructions.rs)
- [crates/hbc-decomp/src/ir/builder/ir_builder.rs](crates/hbc-decomp/src/ir/builder/ir_builder.rs)
- [crates/hbc-decomp/src/transforms/inline/declarations.rs](crates/hbc-decomp/src/transforms/inline/declarations.rs)
- [crates/hbc-decomp/src/transforms/inline/mod.rs](crates/hbc-decomp/src/transforms/inline/mod.rs)

</details>



Inter-Procedural Analysis (IPA) is a global analysis phase in `hbc-decomp` that operates across function boundaries to recover semantic information lost during compilation to Hermes bytecode. Its primary goals are to recover descriptive parameter names, resolve property access on modules, and identify dead code across the entire bundle [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-51]().

## Overview of the IPA Pipeline

The IPA pass is orchestrated by `run_ipa` and proceeds through three major phases: structural collection, local inference, and global propagation [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-200]().

### IPA Data Flow and Execution

The following diagram illustrates how information flows from raw IR through various hint providers into the final `GlobalAnalysis` struct.

**Diagram: IPA Information Flow**
```mermaid
graph TD
    subgraph "Phase 1: Collection"
        A["IR Functions (BTreeMap<u32, Vec<Statement>>)"] --> B["traversal::collect_info"]
        B --> C["CallGraph Construction"]
        B --> D["ParamLink Discovery"]
        B --> E["Initial Call Site Hints"]
    end

    subgraph "Phase 2: Local Inference"
        A --> F["body_hints::infer_param_names_from_body"]
        A --> G["error_string_hints::hints_from_error_strings"]
        F --> H["Self-Param Hints"]
        G --> H
    end

    subgraph "Phase 3: Global Propagation"
        E --> I["inference::vote_on_names"]
        H --> I
        I --> J["Topological Propagation (Top-Down)"]
        J --> K["Topological Propagation (Bottom-Up)"]
    end

    K --> L["GlobalAnalysis Output"]
    
    style L stroke-width:4px
```
Sources: [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-200](), [crates/hbc-decomp/src/analysis/ipa/traversal.rs:33-58](), [crates/hbc-decomp/src/analysis/ipa/inference.rs:5-15]()

## Parameter Name Recovery

Hermes bytecode strips parameter names, referring to them only by index (e.g., `arg0`, `arg1`). IPA recovers these names using three primary heuristics:

### 1. Call-Site Voting
When a function is called, the decompiler looks at the expressions passed as arguments. If a variable named `email` is passed to `arg0` of `function_123`, a hint is generated [crates/hbc-decomp/src/analysis/ipa/inference.rs:7-15](). The `vote_on_names` function aggregates these hints across all call sites, discarding generic names (like `r0`, `tmp`, `arg`) and selecting the most frequent descriptive name [crates/hbc-decomp/src/analysis/ipa/inference.rs:16-50]().

### 2. Body Usage Hints
The decompiler analyzes how a parameter is used within its own function body:
*   **Object Property Hints**: If a parameter is used as `arg0.username`, it suggests `arg0` is a `user` or `username` [crates/hbc-decomp/src/analysis/ipa/inference.rs:58-79]().
*   **Error String Hints**: If a function contains `throw new Error("invalid email")` and uses `arg0` nearby, `email` is extracted as a hint [crates/hbc-decomp/src/analysis/ipa/error_string_hints.rs:12-18]().
*   **Well-known Callbacks**: Parameters for callbacks in methods like `map`, `filter`, or `then` are assigned standard names like `item`, `index`, or `result` [crates/hbc-decomp/src/analysis/ipa/traversal.rs:151-168]().

### 3. Topological Propagation
Once initial names are established, they are propagated through the `CallGraph` using `ParamLink` structures [crates/hbc-decomp/src/analysis/ipa/structs.rs:25-30](). A `ParamLink` exists when `function A` passes its own `arg0` directly to `function B`'s `arg1` [crates/hbc-decomp/src/analysis/ipa/mod.rs:139-142]().
*   **Top-Down**: Caller names propagate to callees [crates/hbc-decomp/src/analysis/ipa/mod.rs:149-174]().
*   **Bottom-Up**: Callee names propagate back to callers [crates/hbc-decomp/src/analysis/ipa/mod.rs:176-200]().

Sources: [crates/hbc-decomp/src/analysis/ipa/inference.rs:5-50](), [crates/hbc-decomp/src/analysis/ipa/error_string_hints.rs:7-18](), [crates/hbc-decomp/src/analysis/ipa/mod.rs:148-200]()

## Callee and Property Resolution

IPA must resolve what function is being called even when the call is indirect (e.g., `mod.export()`). This is handled by `resolve_callee` in `resolution.rs` [crates/hbc-decomp/src/analysis/ipa/resolution.rs:11-70]().

**Diagram: Callee Resolution Logic**
```mermaid
flowchart TD
    Start["resolve_callee(Expression)"] --> Type{Expression Type}
    
    Type -- "Function { id }" --> Direct["Return id"]
    
    Type -- "Member { object, property }" --> Member["get_base_name(object)"]
    Member --> DefCheck{"Is base a Module?"}
    DefCheck -- Yes --> Metro["Lookup property in MetroRegistry.exports"]
    DefCheck -- No --> NameIndex["Lookup property name in FunctionNameIndex"]
    
    Type -- "Value::Variable(name)" --> VarCheck{"Is name in Defs?"}
    VarCheck -- Yes --> DefResolve["Resolve Definition (Function/Module)"]
    VarCheck -- No --> UniqueCheck["Is name unique in FunctionNameIndex?"]
    
    UniqueCheck -- Yes --> Final["Return unique ID"]
    UniqueCheck -- No --> Fail["Return None"]
    
    Metro --> Final
    NameIndex --> Final
```
Sources: [crates/hbc-decomp/src/analysis/ipa/resolution.rs:11-70](), [crates/hbc-decomp/src/analysis/ipa/traversal.rs:91-147]()

### Key Resolution Components
| Component | Role | File Reference |
| :--- | :--- | :--- |
| `Definition` | Enum tracking if a register/variable holds a Function, Module, or Global | [crates/hbc-decomp/src/analysis/ipa/traversal.rs:10-22]() |
| `FunctionNameIndex` | A map from string names to all function IDs sharing that name | [crates/hbc-decomp/src/analysis/ipa/resolution.rs:9-9]() |
| `MetroRegistry` | Maps module IDs to their exports and names | [crates/hbc-decomp/src/analysis/ipa/mod.rs:25-25]() |
| `collect_definitions` | Scans statements to populate the local `defs` map | [crates/hbc-decomp/src/analysis/ipa/traversal.rs:60-89]() |

Sources: [crates/hbc-decomp/src/analysis/ipa/traversal.rs:10-89](), [crates/hbc-decomp/src/analysis/ipa/resolution.rs:1-20]()

## Implementation Details

### The CallGraph
The `CallGraph` tracks directed edges between function IDs. It is used to compute the topological order (post-order) required for efficient name propagation [crates/hbc-decomp/src/analysis/ipa/mod.rs:144-146](). It also identifies "dead code" by finding functions that are never reachable from the entry point or exported modules [crates/hbc-decomp/src/analysis/ipa/mod.rs:202-205]().

### Convergence and Constraints
*   **MAX_PARAM_SLOTS**: To prevent memory exhaustion from corrupt bytecode, parameter analysis is capped at 65,536 slots [crates/hbc-decomp/src/analysis/ipa/mod.rs:21-21]().
*   **MAX_PARAM_LINK_ITERATIONS**: Fixed-point propagation is limited to 20 iterations to guarantee termination, though most bundles converge in 2-5 [crates/hbc-decomp/src/analysis/ipa/mod.rs:27-29]().
*   **Generic Name Filtering**: The `is_generic_name` utility prevents names like `temp`, `val`, or `_` from being propagated as semantic parameter names [crates/hbc-decomp/src/analysis/ipa/inference.rs:141-162]().

Sources: [crates/hbc-decomp/src/analysis/ipa/mod.rs:21-205](), [crates/hbc-decomp/src/analysis/ipa/inference.rs:141-162]()

---

# Page: Metro Module Detection and Propagation

# Metro Module Detection and Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/tui/content.rs](crates/hbc-decomp-cli/src/tui/content.rs)
- [crates/hbc-decomp/src/analysis/ipa/graph.rs](crates/hbc-decomp/src/analysis/ipa/graph.rs)
- [crates/hbc-decomp/src/analysis/ipa/structs.rs](crates/hbc-decomp/src/analysis/ipa/structs.rs)
- [crates/hbc-decomp/src/analysis/metro/detection.rs](crates/hbc-decomp/src/analysis/metro/detection.rs)
- [crates/hbc-decomp/src/analysis/metro/mod.rs](crates/hbc-decomp/src/analysis/metro/mod.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs](crates/hbc-decomp/src/analysis/metro/propagation/mod.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/phases.rs](crates/hbc-decomp/src/analysis/metro/propagation/phases.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs](crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs)
- [crates/hbc-decomp/src/analysis/metro/registry.rs](crates/hbc-decomp/src/analysis/metro/registry.rs)
- [crates/hbc-decomp/src/transforms/chain_access/mod.rs](crates/hbc-decomp/src/transforms/chain_access/mod.rs)
- [crates/hbc-decomp/src/transforms/chain_access/usage.rs](crates/hbc-decomp/src/transforms/chain_access/usage.rs)
- [crates/hbc-decomp/src/transforms/class_patterns/analyzer/emit.rs](crates/hbc-decomp/src/transforms/class_patterns/analyzer/emit.rs)
- [crates/hbc-decomp/src/transforms/cleanup/advanced.rs](crates/hbc-decomp/src/transforms/cleanup/advanced.rs)
- [crates/hbc-decomp/src/transforms/cleanup/chain.rs](crates/hbc-decomp/src/transforms/cleanup/chain.rs)
- [crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs](crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs)

</details>



The `hermes-decomp` library includes a specialized analysis subsystem for identifying and reconstructing the structure of **Metro** (React Native) bundles. Metro bundles are characterized by a large top-level function that executes a sequence of module definitions, typically involving a "factory" function for each module and a dependency map.

## Overview of Metro Detection

Metro detection begins during the initial analysis of the bundle's entry point. The decompiler looks for calls to the Metro module definition function (often named `__d` or `define` in the source, but appearing as anonymous calls in the bytecode).

### Data Structures

The primary container for Metro-specific information is the `MetroRegistry` [crates/hbc-decomp/src/analysis/metro/registry.rs]().

| Type | Description |
| :--- | :--- |
| `MetroRegistry` | Stores the mapping of module IDs to `MetroModule` metadata and function IDs to modules. |
| `MetroModule` | Contains the module's ID, its backing `function_id`, its recovered name, and its list of dependencies. |
| `FactoryRoles` | Tracks the parameter indices for standard Metro factory arguments: `global`, `require`, `module`, `exports`, and `dependencyMap`. |

### Detection Logic
The `MetroDetector` scans the top-level statements of the entry function to identify module definitions [crates/hbc-decomp/src/analysis/metro/detection.rs]().

1.  **Pattern Matching**: It identifies calls that follow the Metro definition signature: `define(factory_func, module_id, dependency_array)`.
2.  **Role Assignment**: It determines the `FactoryRoles` for each module. Metro factories typically receive parameters in a fixed order (e.g., `(global, require, module, exports, dependencyMap)`), but this can vary. The decompiler uses the parameter count and usage patterns to assign these roles [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:39-46]().

## Module Name Propagation

Because Metro bundles often strip original file paths, `hermes-decomp` employs a multi-phase propagation strategy to recover meaningful module names. This is orchestrated by `propagate_module_names` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:67-71]().

### Propagation Phases

| Phase | Logic | Implementation |
| :--- | :--- | :--- |
| **0: Reverse Require** | Scans all factories for `varName = require(id)`. If `varName` is meaningful (e.g., `AuthService`), it votes to name module `id` as "AuthService". | `reverse_require_naming` [crates/hbc-decomp/src/analysis/metro/propagation/phases.rs:17-20]() |
| **0b: Body Inference** | Analyzes the exported properties and internal string constants of a module to guess its name. | `infer_module_name_from_stmts` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:21]() |
| **0c: Re-export** | If a module simply does `module.exports = require(other)`, it inherits the name of `other`. | `propagate_reexport_names` [crates/hbc-decomp/src/analysis/metro/propagation/phases.rs:142-145]() |
| **0d: Chain Naming** | Thin wrappers around a single dependency inherit that dependency's name through iterative convergence. | [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:109-140]() |
| **1: Closure Sync** | Propagates recovered names into `ClosureContext` so that captured modules (e.g., `closure_1`) are renamed to the module name. | `propagate_module_names_to_closures` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:161]() |

### Meaningful Name Validation
To avoid naming modules after generic registers or temporary variables, the system filters names through `is_meaningful_require_name` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:53-65](). It rejects:
*   Single-letter names.
*   Register patterns (e.g., `r0`, `v123`).
*   Generic prefixes like `tmp`, `arg`, or `module_` [crates/hbc-decomp/src/analysis/metro/mod.rs:9-17]().
*   Common JS terms like `exports`, `default`, or `Object` [crates/hbc-decomp/src/analysis/metro/mod.rs:20-31]().

## Dependency Map and Require Resolution

Metro modules resolve dependencies via a `dependencyMap` array passed to the factory. A call to `require(0)` inside a factory does not necessarily mean "require module 0"; it means "require the module at index 0 of this module's dependency map."

### Resolution Logic
The `resolve_require_module` function [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs:8-14]() handles three primary cases:

1.  **Direct ID**: `require(123)` where 123 is a literal integer [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs:34-36]().
2.  **Map Lookup**: `require(dependencyMap[0])`. The system identifies `dependencyMap` via `FactoryRoles` and looks up the absolute ID at index 0 in the `MetroModule.dependencies` list [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs:72-103]().
3.  **Interop Wrappers**: Handles patterns like `_interopDefault(require(123))` by recursing into the arguments [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs:95-102]().

### Late Dependency Map Rewriting
After `ClosureContext` is fully resolved, the decompiler performs a late pass `rewrite_dependency_maps_late` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:11](). This replaces numeric indices in the IR (e.g., `dependencyMap[5]`) with the actual recovered module name or absolute ID, making the resulting JavaScript more readable.

## Architectural Data Flow

The following diagram illustrates how Metro metadata flows from the initial detection in the entry function through the propagation phases to final code generation.

### Metro Analysis Pipeline
```mermaid
graph TD
    subgraph "Detection Phase"
        ENTRY["Entry Function IR"] --> DETECTOR["MetroDetector::analyze_statements"]
        DETECTOR --> REGISTRY["MetroRegistry"]
        DETECTOR --> ROLES["FactoryRoles"]
    end

    subgraph "Propagation Phase"
        REGISTRY --> REV_REQ["reverse_require_naming"]
        REV_REQ --> VOTE["Name Voting & Filtering"]
        VOTE --> INF["infer_module_name_from_stmts"]
        INF --> REEXP["propagate_reexport_names"]
    end

    subgraph "Transformation & Codegen"
        REEXP --> CLO_SYNC["propagate_module_names_to_closures"]
        CLO_SYNC --> REWRITE["rewrite_dependency_maps_late"]
        REWRITE --> CG["Codegen::lookup_module_name"]
        CG --> JS["Final JavaScript"]
    end

    Sources["Sources: crates/hbc-decomp/src/analysis/metro/propagation/mod.rs, crates/hbc-decomp/src/analysis/metro/registry.rs"]
```

### Require Resolution Data Flow
This diagram bridges the Natural Language concept of "resolving a dependency" to the specific code entities involved in the process.

```mermaid
graph LR
    subgraph "Input IR"
        CALL["Expression::Call"]
        ARG["Expression::Member"]
    end

    subgraph "Resolution Logic"
        RES["resolve_require_module"]
        ROLES_CHECK["FactoryRoles::is_require_param"]
        DEP_CHECK["is_dep_array_param_idx"]
    end

    subgraph "Metadata Access"
        MOD["MetroModule"]
        DEPS["module.dependencies: Vec<u32>"]
    end

    CALL --> RES
    ARG --> RES
    RES --> ROLES_CHECK
    RES --> DEP_CHECK
    DEP_CHECK -- "if index matches" --> MOD
    MOD --> DEPS
    DEPS -- "returns absolute ID" --> RES

    Sources["Sources: crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs, crates/hbc-decomp/src/analysis/metro/registry.rs"]
```

## ESM and Interop Handling

In bundles using ES Modules, Metro often generates boilerplate for `__esModule` flags and interop wrappers.

*   **Boilerplate Detection**: `Codegen` identifies `Object.defineProperty(exports, "__esModule", ...)` and skips it during generation [crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs:134-145]().
*   **Interop Wrappers**: Functions like `_interopRequireDefault` are detected and simplified. In ESM mode, the decompiler can often bypass these wrappers entirely, as the imports handle the default unwrapping [crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs:167-173]().

Sources:
- `crates/hbc-decomp/src/analysis/metro/mod.rs`
- `crates/hbc-decomp/src/analysis/metro/registry.rs`
- `crates/hbc-decomp/src/analysis/metro/detection.rs`
- `crates/hbc-decomp/src/analysis/metro/propagation/mod.rs`
- `crates/hbc-decomp/src/analysis/metro/propagation/phases.rs`
- `crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs`
- `crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs`

---

# Page: Transformation Passes

# Transformation Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/pipeline/ir_gen.rs](crates/hbc-decomp/src/pipeline/ir_gen.rs)
- [crates/hbc-decomp/src/transforms/mod.rs](crates/hbc-decomp/src/transforms/mod.rs)
- [crates/hbc-decomp/src/transforms/objects.rs](crates/hbc-decomp/src/transforms/objects.rs)
- [crates/hbc-decomp/src/transforms/propagate.rs](crates/hbc-decomp/src/transforms/propagate.rs)
- [crates/hbc-decomp/src/transforms/ssa.rs](crates/hbc-decomp/src/transforms/ssa.rs)

</details>



The transformation pipeline is a 26-stage sequence that converts raw, stack-based Intermediate Representation (IR) into idiomatic, high-level JavaScript. This process moves from low-level register manipulation to complex structure recovery, pattern matching, and finally, code generation.

The pipeline is orchestrated within `generate_ir` in [crates/hbc-decomp/src/pipeline/ir_gen.rs:22-29](). It follows a logical progression: simplifying data flow, recovering control structures, reconstructing high-level JS features (like JSX or Classes), and cleaning up the resulting code for human readability.

### Pipeline Overview

The transformation process is divided into several major functional areas, each handled by specialized modules in the `transforms` namespace [crates/hbc-decomp/src/transforms/mod.rs:1-25]().

#### 1. SSA and Data Flow Simplification
Before high-level structures can be identified, the decompiler must resolve the register-heavy nature of Hermes bytecode. Hermes >=97 aggressively reuses registers for unrelated values, which can lead to "corrupt" output if not handled.

*   **Global Read Resolution**: Identifies registers that always hold `globalThis` and replaces them with the invariant value [crates/hbc-decomp/src/transforms/propagate.rs:67-153]().
*   **Live Range Splitting (SSA)**: Instead of full SSA with Phi nodes, the decompiler uses Union-Find on reaching definitions to split independent uses of the same physical register into distinct virtual variables [crates/hbc-decomp/src/transforms/ssa.rs:5-46]().
*   **Propagation**: Constant and copy propagation (both intra-block and cross-block) eliminate redundant assignments like `a = b; c = a + 1` into `c = b + 1` [crates/hbc-decomp/src/transforms/propagate.rs:155-184]().

For details, see [SSA, Propagation, and Simplification](#2.4.1).

#### 2. Structure and Pattern Recovery
This phase converts the flat Control Flow Graph (CFG) into nested JavaScript statements (`if`, `while`, `switch`, `try/catch`).

*   **Structure Analysis**: Analyzes the CFG to find dominance relationships and loop headers, converting jumps into nested blocks [crates/hbc-decomp/src/pipeline/ir_gen.rs:64-68]().
*   **Loop Refinement**: Detects specific loop patterns such as `for-in`, `for-of` (using the iterator protocol), and `do-while` [crates/hbc-decomp/src/pipeline/ir_gen.rs:115-126]().
*   **Idiomatic Patterns**: Reconstructs JSX elements, nullish coalescing, optional chaining, and short-circuit logic (`&&`, `||`) [crates/hbc-decomp/src/transforms/patterns.rs:48-48]().

For details, see [Control Flow and Pattern Recovery](#2.4.2).

#### 3. High-Level Feature Reconstruction
Modern JavaScript features that are "lowered" by the Hermes compiler into complex bytecode sequences are reconstructed here.

*   **Object/Array Literals**: Recombines individual `PutById` or `PutOwnBySlotIdx` instructions back into single `{key: value}` definitions [crates/hbc-decomp/src/transforms/objects.rs:5-11]().
*   **Classes**: Identifies constructor functions and prototype assignments to recreate ES6 `class` syntax [crates/hbc-decomp/src/transforms/class_patterns.rs:28-28]().
*   **Generators and Async**: Reverses the state-machine transformation used by Hermes for `async` and `yield` functions [crates/hbc-decomp/src/transforms/generator.rs:34-37]().

For details, see [Generator and Async Reconstruction](#2.4.3).

#### 4. Final Cleanup and Codegen
The final stages focus on making the code "idiomatic" by removing decompiler-induced noise.

*   **Expression Inlining**: Folds single-use variables directly into their point of consumption [crates/hbc-decomp/src/transforms/inline.rs:140-140]().
*   **Variable Naming**: Infers meaningful names based on property access, function calls, and closure analysis [crates/hbc-decomp/src/transforms/var_naming.rs:56-56]().
*   **Codegen**: The final rendering of the IR tree into a string, handling operator precedence and indentation [crates/hbc-decomp/src/transforms/codegen.rs:31-31]().

For details, see [Code Generation (Codegen)](#2.4.4).

### Transformation Pipeline Architecture

The following diagram illustrates how the `generate_ir` function coordinates various transformation modules to move from Bytecode to high-level JS Statements.

**Pipeline Stage Mapping**
```mermaid
graph TD
    subgraph "IR Generation Pipeline [ir_gen.rs]"
        F1["IRBuilder::build_function"] --> F2["transform_to_ssa"]
        F2 --> F3["propagate_copies"]
        F3 --> F4["simplify_statements"]
        F4 --> F5["StructureAnalysis::analyze"]
        F5 --> F6["detect_for_of_loops"]
        F6 --> F7["optimize_statements"]
        F7 --> F8["inline_expressions"]
        F8 --> F9["detect_patterns (JSX/Logic)"]
        F9 --> F10["detect_class_patterns"]
        F10 --> F11["transform_object_literals"]
        F11 --> F12["reconstruct_generator_v98"]
    end

    subgraph "Code Entities"
        F1_code["IRBuilder"]
        F2_code["ssa.rs"]
        F3_code["propagate.rs"]
        F11_code["objects.rs"]
        F12_code["generator.rs"]
    end

    F1 -.-> F1_code
    F2 -.-> F2_code
    F3 -.-> F3_code
    F11 -.-> F11_code
    F12 -.-> F12_code
```
**Sources:** [crates/hbc-decomp/src/pipeline/ir_gen.rs:22-180](), [crates/hbc-decomp/src/transforms/mod.rs:27-57]()

### Logic and Data Flow Transformation

The decompiler bridges the gap between register-based operations and expression-based JavaScript by tracking value definitions and usage.

**Data Flow Transformation Flow**
```mermaid
graph LR
    subgraph "Natural Language"
        A["Variable Re-use"] --> B["Register Copying"]
        B --> C["Object Construction"]
    end

    subgraph "Code Entity Space"
        direction TB
        RE["resolve_global_reads"]
        LR["split_live_ranges"]
        PC["propagate_copies"]
        FOL["fold_slot_index_fills"]
        
        RE --> LR
        LR --> PC
        PC --> FOL
    end

    A --- RE
    B --- PC
    C --- FOL
```
**Sources:** [crates/hbc-decomp/src/transforms/ssa.rs:47-50](), [crates/hbc-decomp/src/transforms/propagate.rs:155-160](), [crates/hbc-decomp/src/transforms/objects.rs:84-89]()

### Summary of Stages

| Stage | Module | Primary Purpose |
| :--- | :--- | :--- |
| **SSA** | `ssa.rs` | Splits registers into distinct variables based on live ranges [crates/hbc-decomp/src/transforms/ssa.rs:29-31](). |
| **Propagation** | `propagate.rs` | Eliminates redundant intermediate registers [crates/hbc-decomp/src/transforms/propagate.rs:15-20](). |
| **Structuring** | `StructureAnalysis` | Converts Gotos/Branches into If/Loop blocks [crates/hbc-decomp/src/pipeline/ir_gen.rs:65-67](). |
| **Patterns** | `patterns.rs` | Detects JSX, `for-of`, and short-circuit logic [crates/hbc-decomp/src/transforms/patterns.rs:48-48](). |
| **Objects** | `objects.rs` | Folds property assignments into object literals [crates/hbc-decomp/src/transforms/objects.rs:5-11](). |
| **Generators** | `generator.rs` | Reconstructs `async`/`await` from state machines [crates/hbc-decomp/src/transforms/generator.rs:34-37](). |
| **Inlining** | `inline.rs` | Collapses single-use variables into expressions [crates/hbc-decomp/src/transforms/inline.rs:140-140](). |

**Sources:** [crates/hbc-decomp/src/pipeline/ir_gen.rs:1-180](), [crates/hbc-decomp/src/transforms/mod.rs:1-58]()

---

# Page: SSA, Propagation, and Simplification

# SSA, Propagation, and Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs](crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs)
- [crates/hbc-decomp/src/transforms/cleanup/mod.rs](crates/hbc-decomp/src/transforms/cleanup/mod.rs)
- [crates/hbc-decomp/src/transforms/inline/cleanup.rs](crates/hbc-decomp/src/transforms/inline/cleanup.rs)
- [crates/hbc-decomp/src/transforms/inline/strip_this.rs](crates/hbc-decomp/src/transforms/inline/strip_this.rs)
- [crates/hbc-decomp/src/transforms/objects.rs](crates/hbc-decomp/src/transforms/objects.rs)
- [crates/hbc-decomp/src/transforms/optimize/dead_assign.rs](crates/hbc-decomp/src/transforms/optimize/dead_assign.rs)
- [crates/hbc-decomp/src/transforms/propagate.rs](crates/hbc-decomp/src/transforms/propagate.rs)
- [crates/hbc-decomp/src/transforms/ssa.rs](crates/hbc-decomp/src/transforms/ssa.rs)

</details>



This section details the transformation passes responsible for converting raw, register-based Intermediate Representation (IR) into a clean, Static Single Assignment (SSA) form, followed by aggressive propagation and simplification. These passes are critical for recovering high-level variable structures from the heavily reused register sets typical of Hermes bytecode.

## SSA Conversion (Live Range Splitting)

The decompiler implements **Live Range Splitting** rather than a traditional SSA form with $\phi$ nodes. This approach is chosen for readability; since JavaScript lacks a native $\phi$ concept, avoiding them prevents the generation of "spaghetti code" or excessive temporary variables during a "De-SSA" phase [crates/hbc-decomp/src/transforms/ssa.rs:9-23]().

### Algorithm: Reaching Definitions + Union-Find
The conversion process in `transform_to_ssa` [crates/hbc-decomp/src/transforms/ssa.rs:29-31]() uses a two-pass algorithm:

1.  **Analysis and Unioning**: The system enumerates every register definition site in the CFG [crates/hbc-decomp/src/transforms/ssa.rs:51-69](). It then performs a pass where, for every register use, it unions all reaching definitions for that use [crates/hbc-decomp/src/transforms/ssa.rs:75-100](). Definitions are unified if they reconverge at a use (e.g., an `if/else` merge or a loop back-edge).
2.  **Renaming**: Every union-find class is assigned a fresh virtual register number (starting at 10000 to avoid collisions) [crates/hbc-decomp/src/transforms/ssa.rs:104-113](). All instructions are then rewritten to use these virtual names [crates/hbc-decomp/src/transforms/ssa.rs:122-175]().

This ensures that independent live ranges of the same physical register (e.g., `r0` used for a string, then later reused for an object) are split into distinct variables [crates/hbc-decomp/src/transforms/ssa.rs:42-46]().

**Sources:** [crates/hbc-decomp/src/transforms/ssa.rs:1-175]()

## Propagation Passes

Once the IR is in SSA form, propagation passes resolve data flow to eliminate redundant registers and reconstruct complex expressions.

### Global Invariant Resolution
Before SSA conversion, `resolve_global_reads` replaces register reads that only ever contain `globalThis` with the `globalThis` value itself [crates/hbc-decomp/src/transforms/propagate.rs:67-153](). This prevents the register allocator's aggressive reuse of the `globalThis` register from corrupting the SSA merge-freeze [crates/hbc-decomp/src/transforms/propagate.rs:60-66]().

### Constant and Copy Propagation
The `propagate` function iterates up to a configurable maximum (default 10) to reach a fixed point [crates/hbc-decomp/src/transforms/propagate.rs:15-53]().
*   **Global Invariants**: Substitutes registers defined exactly once as a Parameter, Global, or Constant across the entire CFG [crates/hbc-decomp/src/transforms/propagate.rs:22-38]().
*   **Cross-Block Copies**: `propagate_copies` handles register-to-register copies (`a = b`) where the source and use are in different blocks, such as loop latches [crates/hbc-decomp/src/transforms/propagate.rs:155-184]().

### Hermes "this" Stripping
In Hermes bytecode, every function call passes `this` as the first argument. The `strip_hermes_this` pass removes these ABI-mandated but semantically null arguments for non-method calls, allowing subsequent dead code elimination to clean up the registers [crates/hbc-decomp/src/transforms/inline/strip_this.rs:1-62]().

**Sources:** [crates/hbc-decomp/src/transforms/propagate.rs:1-184](), [crates/hbc-decomp/src/transforms/inline/strip_this.rs:1-62]()

## Object Literal Reconstruction

Hermes ≥97 emits object literals using a shape-table followed by `PutOwnBySlotIdx` instructions for non-serializable properties. The `transform_object_literals` pass reconstructs these into idiomatic JS literals [crates/hbc-decomp/src/transforms/objects.rs:5-11]().

| Step | Function | Description |
| :--- | :--- | :--- |
| 1 | `fold_slot_index_fills` | Folds `obj[N] = val` fills into the literal's Nth property placeholder [crates/hbc-decomp/src/transforms/objects.rs:89-143](). |
| 2 | Property Collection | Identifies `NewObject` calls and collects subsequent `PutProperty` calls [crates/hbc-decomp/src/transforms/objects.rs:24-53](). |
| 3 | Safety Check | Prevents folding if a register is assigned multiple times (unsafe to inline) [crates/hbc-decomp/src/transforms/objects.rs:20-43](). |
| 4 | Literal Inlining | `inline_single_use_literals` collapses nested objects like `{a: {b: 42}}` by inlining pure literals into their use sites [crates/hbc-decomp/src/transforms/objects.rs:76-82](). |

**Sources:** [crates/hbc-decomp/src/transforms/objects.rs:1-175]()

## Dead Code and Noise Elimination

The final stage of simplification removes artifacts generated by both the Hermes compiler and the decompiler's own recovery passes.

### Dead Assignment Elimination
`remove_dead_assignments` drops assignments to registers that are immediately overwritten without being read, provided the value being assigned has no side effects (e.g., is not a function call) [crates/hbc-decomp/src/transforms/optimize/dead_assign.rs:3-20]().

### Noise Cleanup
The `cleanup_noise` pass removes various artifacts [crates/hbc-decomp/src/transforms/inline/cleanup.rs:33-90]():
*   **Self-Assignments**: Removes `x = x` or `let Error = Error` (common in Babel global captures) [crates/hbc-decomp/src/transforms/inline/cleanup.rs:38-51]().
*   **NaN Checks**: Removes dead `while (x !== x)` loops generated by Hermes for NaN validation [crates/hbc-decomp/src/transforms/inline/cleanup.rs:69-73]().
*   **ESM Boilerplate**: Strips `if (!this) { ... }` interop guards where `this` is always undefined in ESM [crates/hbc-decomp/src/transforms/inline/cleanup.rs:82-87]().
*   **Empty Blocks**: `remove_empty_blocks` cleans up empty statement lists or `undefined` expressions left behind by other passes [crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs:5-21]().

**Sources:** [crates/hbc-decomp/src/transforms/optimize/dead_assign.rs:1-48](), [crates/hbc-decomp/src/transforms/inline/cleanup.rs:1-152](), [crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs:1-21]()

## Implementation Mapping

### Transformation Logic Flow
This diagram maps the high-level transformation goals to the specific implementation functions.

```mermaid
graph TD
    subgraph "SSA Conversion"
        SSA["transform_to_ssa"] --> Split["split_live_ranges"]
        Split --> RD["ReachingDefs::analyze"]
        Split --> UF["UnionFind"]
    end

    subgraph "Propagation Logic"
        Prop["propagate"] --> Global["global_invariant_copies"]
        Prop --> Block["propagate_block"]
        Prop --> Copies["propagate_copies"]
    end

    subgraph "Simplification"
        Clean["cleanup_noise"] --> ESM["remove_esm_boilerplate"]
        Clean --> Dead["remove_dead_assignments"]
        Clean --> Empty["remove_empty_blocks"]
    end

    SSA -- "Pre-SSA" --> GlobalRes["resolve_global_reads"]
    GlobalRes -- "SSA Form" --> Prop
    Prop -- "Clean IR" --> Clean
```
**Sources:** [crates/hbc-decomp/src/transforms/ssa.rs:29-48](), [crates/hbc-decomp/src/transforms/propagate.rs:15-67](), [crates/hbc-decomp/src/transforms/inline/cleanup.rs:33-93](), [crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs:5-11]()

### IR Entity Association
This diagram bridges the IR data structures with the transformation entities that manipulate them.

```mermaid
graph LR
    STMT["Statement"] -- "Target" --> AT["AssignTarget::Register"]
    STMT -- "Value" --> EXPR["Expression"]
    
    EXPR -- "Literal Reconstruct" --> OBJ["Expression::Object"]
    EXPR -- "Propagation" --> VAL["Value::Constant"]
    
    DS["DefSite"] -- "Tracks" --> AT
    RD_ANALYZE["ReachingDefs"] -- "Maps" --> DS
    
    subgraph "Code Entities"
        OBJ_TRANS["transform_object_literals"]
        SSA_TRANS["split_live_ranges"]
        PROP_TRANS["propagate"]
    end
    
    SSA_TRANS -- "Uses" --> RD_ANALYZE
    OBJ_TRANS -- "Produces" --> OBJ
    PROP_TRANS -- "Substitutes" --> VAL
```
**Sources:** [crates/hbc-decomp/src/ir/mod.rs:1-10](), [crates/hbc-decomp/src/transforms/ssa.rs:47-65](), [crates/hbc-decomp/src/transforms/objects.rs:5-62](), [crates/hbc-decomp/src/transforms/propagate.rs:1-38]()

---

# Page: Control Flow and Pattern Recovery

# Control Flow and Pattern Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/analysis/loops.rs](crates/hbc-decomp/src/analysis/loops.rs)
- [crates/hbc-decomp/src/analysis/structure/exceptions.rs](crates/hbc-decomp/src/analysis/structure/exceptions.rs)
- [crates/hbc-decomp/src/analysis/structure/loops.rs](crates/hbc-decomp/src/analysis/structure/loops.rs)
- [crates/hbc-decomp/src/analysis/structure/recovery.rs](crates/hbc-decomp/src/analysis/structure/recovery.rs)
- [crates/hbc-decomp/src/format.rs](crates/hbc-decomp/src/format.rs)
- [crates/hbc-decomp/src/transforms/codegen/esm_patterns.rs](crates/hbc-decomp/src/transforms/codegen/esm_patterns.rs)
- [crates/hbc-decomp/src/transforms/exports/rename.rs](crates/hbc-decomp/src/transforms/exports/rename.rs)
- [crates/hbc-decomp/src/transforms/inline/inline_named.rs](crates/hbc-decomp/src/transforms/inline/inline_named.rs)
- [crates/hbc-decomp/src/transforms/patterns/jsx.rs](crates/hbc-decomp/src/transforms/patterns/jsx.rs)
- [crates/hbc-decomp/src/transforms/patterns/loops/for_in.rs](crates/hbc-decomp/src/transforms/patterns/loops/for_in.rs)
- [crates/hbc-decomp/src/transforms/patterns/loops/for_of.rs](crates/hbc-decomp/src/transforms/patterns/loops/for_of.rs)
- [crates/hbc-decomp/src/transforms/patterns/loops/guarded_dowhile.rs](crates/hbc-decomp/src/transforms/patterns/loops/guarded_dowhile.rs)
- [crates/hbc-decomp/src/transforms/patterns/loops/mod.rs](crates/hbc-decomp/src/transforms/patterns/loops/mod.rs)
- [crates/hbc-decomp/src/transforms/patterns/loops/while_true.rs](crates/hbc-decomp/src/transforms/patterns/loops/while_true.rs)
- [crates/hbc-decomp/src/transforms/patterns/mod.rs](crates/hbc-decomp/src/transforms/patterns/mod.rs)

</details>



This subsystem is responsible for the "Structurization" phase of decompilation: transforming a flat Control Flow Graph (CFG) into nested high-level JavaScript constructs like `if/else` blocks, `while` and `for` loops, `try/catch` handlers, and idiomatic patterns such as JSX and short-circuit logic.

The recovery process occurs in two primary stages:
1.  **Structure Recovery**: Graph-based analysis to identify basic block nesting and terminators.
2.  **Pattern Recovery**: Transformation passes that match specific instruction sequences (often produced by Hermes' lowering of complex syntax) and rebuild them into high-level expressions.

## Structure Recovery

The structurization logic resides in `crates/hbc-decomp/src/analysis/structure/` and operates by recursively traversing the CFG starting from the entry block [crates/hbc-decomp/src/analysis/structure/recovery.rs:21-60]().

### Loop Detection and Reconstruction
The decompiler first identifies loop headers, bodies, and exit blocks using graph analysis [crates/hbc-decomp/src/analysis/structure/recovery.rs:22-22](). 

*   **While Loops**: Detected when a header block dominates its body and contains a conditional branch where one arm stays in the loop and the other exits [crates/hbc-decomp/src/analysis/structure/loops.rs:94-121]().
*   **Do-While Loops**: Specifically handled for single-block loops where the header branches back to itself [crates/hbc-decomp/src/analysis/structure/loops.rs:72-92]().
*   **Break/Continue**: Recovered by checking the `loop_stack` during traversal. If a jump targets a loop header already in the stack, it is emitted as a `Continue`; if it targets the loop's exit block, it is a `Break` [crates/hbc-decomp/src/analysis/structure/recovery.rs:67-86]().

### Exception Handling (Try/Catch)
Hermes compiles `try` blocks into handler ranges. The decompiler collapses these ranges to avoid redundant nesting and identifies the `catch` parameter by looking for the `__exception` assignment generated by the `Catch` opcode [crates/hbc-decomp/src/analysis/structure/exceptions.rs:6-20](), [crates/hbc-decomp/src/analysis/structure/exceptions.rs:24-41]().

### Structure Recovery Logic Flow
The following diagram illustrates how the `recover_structure` function dispatches based on block types.

Title: Structure Recovery Dispatch Logic
```mermaid
graph TD
    ENTRY["recover_structure(block_id)"] --> CHECK_VISITED{"Is block_id visited?"}
    
    CHECK_VISITED -- "Yes" --> LOOP_STACK{"Check loop_stack"}
    LOOP_STACK -- "Target == header" --> RET_CONT["Return Structure::Continue"]
    LOOP_STACK -- "Target == exit" --> RET_BREAK["Return Structure::Break"]
    
    CHECK_VISITED -- "No" --> TRY_CHECK{"Is try_block_start?"}
    TRY_CHECK -- "Yes" --> RECOVER_TRY["recover_catch_body()"]
    RECOVER_TRY --> RET_TRY["Return Structure::TryCatch"]
    
    TRY_CHECK -- "No" --> LOOP_CHECK{"Is loop header?"}
    LOOP_CHECK -- "Yes" --> RECOVER_LOOP["recover_loop()"]
    RECOVER_LOOP --> RET_LOOP["Return Structure::While/For/DoWhile"]
    
    LOOP_CHECK -- "No" --> INNER["recover_structure_inner()"]
    INNER --> TERM_MATCH{"Match Terminator"}
    TERM_MATCH -- "Return/Throw" --> RET_BLOCK["Return Structure::Block"]
    TERM_MATCH -- "Branch" --> RET_IF["Return Structure::If"]
```
Sources: [crates/hbc-decomp/src/analysis/structure/recovery.rs:62-114](), [crates/hbc-decomp/src/analysis/structure/loops.rs:6-51](), [crates/hbc-decomp/src/analysis/structure/exceptions.rs:6-20]().

## Loop Pattern Detection

Hermes often lowers high-level loops into a "guarded do-while" shape (loop inversion). Specialized passes in `crates/hbc-decomp/src/transforms/patterns/loops/` revert these.

### Guarded Loop Folding
The `fold_guarded_loops` pass matches the pattern where an `if (GUARD)` wraps a `do-while` loop [crates/hbc-decomp/src/transforms/patterns/loops/guarded_dowhile.rs:6-23]().
*   **While Recovery**: Reconstructs `while (T) { BODY }` from `if (T) { do { BODY } while (T) }` [crates/hbc-decomp/src/transforms/patterns/loops/guarded_dowhile.rs:154-166]().
*   **For Recovery**: Matches an initialization statement followed by the guarded loop, ensuring the loop variable update is at the end of the body [crates/hbc-decomp/src/transforms/patterns/loops/guarded_dowhile.rs:95-150]().

### Specialized Iterators
*   **For-In**: Detects property enumeration via `Object.keys()` (lowered from `GetPNameList`) and the `GetNextPName` loop structure [crates/hbc-decomp/src/transforms/patterns/loops/for_in.rs:7-21](). It strips the internal enumeration plumbing to emit a clean `for (key in object)` [crates/hbc-decomp/src/transforms/patterns/loops/for_in.rs:141-159]().
*   **While-True**: Converts bottom-tested loops (`while(true) { ... if(exit) break; }`) into `do { ... } while(!exit)` for readability [crates/hbc-decomp/src/transforms/patterns/loops/while_true.rs:3-15]().

Sources: [crates/hbc-decomp/src/transforms/patterns/loops/guarded_dowhile.rs:24-27](), [crates/hbc-decomp/src/transforms/patterns/loops/for_in.rs:22-38](), [crates/hbc-decomp/src/transforms/patterns/loops/while_true.rs:16-33]().

## JSX Reconstruction

The `JSXReconstructor` recovers `JSXElement` nodes from `React.createElement`, `_jsx`, and `_jsxs` calls [crates/hbc-decomp/src/transforms/patterns/jsx.rs:1-5]().

The reconstruction follows a two-phase approach:
1.  **Prop Resolution**: Inlines 1-hop object definitions used as props (e.g., `const p = {a:1}; jsx(Tag, p)` becomes `jsx(Tag, {a:1})`) [crates/hbc-decomp/src/transforms/patterns/jsx.rs:24-63]().
2.  **Factory Matching**: Uses a `MutVisitor` to replace `Expression::Call` nodes with `Expression::JSXElement` if the callee matches known factory names like `createElement`, `jsx`, or `jsxs` [crates/hbc-decomp/src/transforms/patterns/jsx.rs:154-173]().

Title: JSX Reconstruction Data Flow
```mermaid
graph LR
    subgraph "Phase 1: Prop Resolution"
        STMT_IN["Vec&lt;Statement&gt;"] --> RESOLVE_VARS["resolve_prop_object_vars"]
        RESOLVE_VARS --> OBJ_MAP["BTreeMap&lt;String, Expression&gt;"]
        OBJ_MAP --> SUBST["subst_jsx_props_in_expr"]
    end
    
    subgraph "Phase 2: Factory Match"
        SUBST --> VISITOR["JSXReconstructor::visit_expression"]
        VISITOR --> IS_JSX{"is_jsx_call()"}
        IS_JSX -- "Yes" --> BUILD["build_jsx_element()"]
        BUILD --> JSX_NODE["Expression::JSXElement"]
    end
    
    JSX_NODE --> STMT_OUT["Final IR"]
```
Sources: [crates/hbc-decomp/src/transforms/patterns/jsx.rs:14-18](), [crates/hbc-decomp/src/transforms/patterns/jsx.rs:65-81](), [crates/hbc-decomp/src/transforms/patterns/jsx.rs:189-200]().

## Transformation Pipeline Integration

The pattern recovery passes are orchestrated in the `detect_patterns` function, which runs late in the transformation pipeline [crates/hbc-decomp/src/transforms/patterns/mod.rs:17-34]().

| Pass | Description | File |
| :--- | :--- | :--- |
| `detect_short_circuit_logic` | Rebuilds `&&`, `||`, and `? :` from branch structures. | `logic_short_circuit.rs` |
| `detect_for_of_loops` | Recovers ES6 `for-of` iterators. | `loops/for_of.rs` |
| `detect_nullish_coalescing` | Reconstructs `??` patterns. | `expressions.rs` |
| `detect_optional_chaining` | Reconstructs `?.` patterns. | `expressions.rs` |
| `reconstruct_jsx` | Converts factory calls to JSX tags. | `jsx.rs` |

Sources: [crates/hbc-decomp/src/transforms/patterns/mod.rs:1-15](), [crates/hbc-decomp/src/transforms/patterns/mod.rs:17-34]().

## ESM and Export Patterns

The `Codegen` engine performs final pattern matching to emit idiomatic ESM syntax:
*   **Imports**: `try_import_from_expr` detects `require(N)` calls or `dependencyMap` lookups and converts them to `import` statements [crates/hbc-decomp/src/transforms/codegen/esm_patterns.rs:11-55]().
*   **Exports**: `try_define_property_export_with_descriptors` detects `Object.defineProperty(exports, ...)` patterns and converts them to `export const` or `export default` [crates/hbc-decomp/src/transforms/codegen/esm_patterns.rs:70-153]().

Sources: [crates/hbc-decomp/src/transforms/codegen/esm_patterns.rs:4-10](), [crates/hbc-decomp/src/transforms/codegen/esm_patterns.rs:59-64]().

---

# Page: Generator and Async Reconstruction

# Generator and Async Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/file/parser/parsing.rs](crates/hbc-decomp/src/file/parser/parsing.rs)
- [crates/hbc-decomp/src/ir/builder/generator_cfg.rs](crates/hbc-decomp/src/ir/builder/generator_cfg.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs](crates/hbc-decomp/src/ir/builder/opcodes_generator.rs)
- [crates/hbc-decomp/src/pipeline/context/async_detection.rs](crates/hbc-decomp/src/pipeline/context/async_detection.rs)
- [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs](crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs)

</details>



In Hermes bytecode, `async` functions and generators are not first-class entities with high-level opcodes. Instead, they are lowered into state machines that manage suspension and resumption. For bytecode versions prior to v97, this was handled via dedicated opcodes like `StartGenerator` and `SaveGenerator`. From v98 onwards, the Hermes frontend desugars these constructs into plain-opcode state machines involving switches over environment slots.

The `hermes-decomp` pipeline reconstructs these into idiomatic JavaScript `async function` and `function*` declarations through a multi-stage process involving CFG transformation, state machine pattern matching, and wrapper collapsing.

## Overview of Reconstruction Pipeline

The reconstruction of generators and async functions happens across three distinct layers of the decompiler:

1.  **IR Builder (v97 and below)**: Converts dedicated generator opcodes into `__yield_point__` comments and `Yield` expressions at the CFG level.
2.  **State Machine Recovery (v98+)**: Recognizes the switch-based pattern in the recovered IR and flattens it back into a sequential body.
3.  **Async Unwrapping**: Detects Babel-style and Hermes-native async wrappers to collapse the "wrapper function + generator body" pair into a single `async` function.

### System Mapping: Code to Concept

The following diagram maps the logical reconstruction steps to the specific code entities responsible for them.

| Logical Step | Code Entity | Role |
| :--- | :--- | :--- |
| **Opcode Handling** | `handle_save_generator` | Emits `__yield_point__` markers [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:85-100](). |
| **CFG Lifting** | `transform_generator_cfg` | Converts return-based suspension into `Yield` expressions [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:20-169](). |
| **Pattern Match** | `reconstruct_generator_v98` | Identifies and flattens v98+ environment-slot state machines [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:37-39](). |
| **Wrapper Removal** | `unwrap_async_wrappers` | Collapses async-to-generator patterns into `async` functions [crates/hbc-decomp/src/pipeline/context/async_detection.rs:143-176](). |

Sources: [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:1-101](), [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:1-172](), [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:1-33](), [crates/hbc-decomp/src/pipeline/context/async_detection.rs:1-176]().

## Legacy Generator Reconstruction (HBC < 97)

In older versions of Hermes, generators used explicit opcodes. The `IRBuilder` processes these as follows:

1.  `StartGenerator`: Emitted as a comment to signal the function type [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:8-12]().
2.  `SaveGenerator`: Records the resume address as a `__yield_point__` comment [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:97-99]().
3.  `ResumeGenerator`: Lifted into a call to `gen.resume()` [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:19-29]().

The `transform_generator_cfg` pass then scans the CFG for these patterns. It identifies blocks ending in a `Return` preceded by a `__yield_point__` and transforms them into a `Statement::Assign` where the value is an `Expression::Yield` [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:89-100](). It then redirects the block's terminator to the resume block, effectively "stitching" the state machine back into a linear flow [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:107-107]().

Sources: [crates/hbc-decomp/src/ir/builder/opcodes_generator.rs:7-101](), [crates/hbc-decomp/src/ir/builder/generator_cfg.rs:32-138]().

## Modern State Machine Reconstruction (v98+)

For HBC v98 and later, the generator logic is a complex nested structure of `if/else` or `switch` statements checking two environment slots: a `status` (executing, suspended, completed) and a `label` (the resume point) [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:5-22]().

### v98 Reconstruction Logic

The `reconstruct_generator_v98` pass performs the following:

1.  **State Variable Identification**: Uses a `Visitor` to find variables compared against integer literals (the status/label slots) [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:109-131]().
2.  **Case Parsing**: Extracts each "label" block. Each case contains "pre-code" (logic before a yield) and the "yield value" (the object `{value: V, done: false}`) [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:44-49]().
3.  **Thread Resume Protocol**: Iterates through parsed cases. If case $i$ suspends with value $V$, it emits `yield V`. If case $i+1$ begins by binding the resume parameter, it assigns the result of that `yield` to the binding [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:78-94]().

### Data Flow: v98 State Machine to Flattened IR

```mermaid
graph TD
    subgraph "Raw IR (v98 Pattern)"
        A["if (slot_0 === 2) throw"] --> B["if (slot_1 === 0) { Case 0 }"]
        B --> C["else if (slot_1 === 1) { Case 1 }"]
        C --> D["else { Done }"]
        
        subgraph "Case Body"
            C1["x = resume_param"]
            C2["pre_logic()"]
            C3["slot_1 = 2; return {value: V, done: false}"]
        end
    end

    subgraph "Reconstruction Process"
        P1["find_label_dispatch()"] --> P2["collect_label_cases()"]
        P2 --> P3["parse_case()"]
        P3 --> P4["strip_arg_protocol()"]
    end

    subgraph "Flattened Output"
        F1["pre_logic()"]
        F2["x = yield V"]
    end

    B -.-> P1
    C1 -.-> P3
    C3 -.-> P3
    P4 --> F1
    P4 --> F2
```

Sources: [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:51-105](), [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:134-151]().

## Async Function Unwrapping

Hermes (and Babel) often implement `async` functions by wrapping a generator function in a helper like `_asyncToGenerator`. The decompiler identifies these wrappers to restore the `async` keyword and remove the boilerplate.

### Detection Patterns
The `detect_async_generator_wrappers` function searches for `Expression::Call` where the first argument is a generator function [crates/hbc-decomp/src/pipeline/context/async_detection.rs:68-74](). It specifically looks for:
1.  `asyncGeneratorStep.default(function*() { ... })`
2.  `_asyncToGenerator(function*() { ... })`

### Unwrapping Process
1.  **Wrapper Identification**: `detect_async_wrapper_pattern` finds functions that do nothing but return the result of an async-to-generator call [crates/hbc-decomp/src/pipeline/context/async_detection.rs:154-159]().
2.  **Body Migration**: The IR of the inner generator body is moved into the outer wrapper function [crates/hbc-decomp/src/pipeline/context/async_detection.rs:168-170]().
3.  **Metadata Update**: The wrapper function is marked as `async` in the `ClosureContext` [crates/hbc-decomp/src/pipeline/context/async_detection.rs:173]().
4.  **Yield-to-Await**: A subsequent transformation pass converts all `yield` expressions within functions marked as `async` into `await` expressions.

Sources: [crates/hbc-decomp/src/pipeline/context/async_detection.rs:11-24](), [crates/hbc-decomp/src/pipeline/context/async_detection.rs:143-176]().

---

# Page: Code Generation (Codegen)

# Code Generation (Codegen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/analysis/closure/mod.rs](crates/hbc-decomp/src/analysis/closure/mod.rs)
- [crates/hbc-decomp/src/ir/expr/display.rs](crates/hbc-decomp/src/ir/expr/display.rs)
- [crates/hbc-decomp/src/ir/stmt/display.rs](crates/hbc-decomp/src/ir/stmt/display.rs)
- [crates/hbc-decomp/src/transforms/codegen/control_flow.rs](crates/hbc-decomp/src/transforms/codegen/control_flow.rs)
- [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs](crates/hbc-decomp/src/transforms/codegen/esm_gen.rs)
- [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs](crates/hbc-decomp/src/transforms/codegen/expr_gen.rs)
- [crates/hbc-decomp/src/transforms/codegen/format.rs](crates/hbc-decomp/src/transforms/codegen/format.rs)
- [crates/hbc-decomp/src/transforms/codegen/mod.rs](crates/hbc-decomp/src/transforms/codegen/mod.rs)
- [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs](crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs)
- [crates/hbc-decomp/src/transforms/exports/mod.rs](crates/hbc-decomp/src/transforms/exports/mod.rs)

</details>



The Code Generation (Codegen) engine is the final stage of the `hbc-decomp` pipeline. It converts the transformed Intermediate Representation (IR) into a formatted JavaScript string. This engine handles expression rendering with operator precedence, control flow reconstruction, ESM module transformation, and simplification of Hermes-specific built-ins.

## Codegen Engine Architecture

The core of the system is the `Codegen` struct, which maintains the state necessary for rendering, including indentation levels, module dependency maps, and pre-rendered inline function bodies.

### System Overview Diagram

```mermaid
graph TD
    subgraph "Codegen Entry Points"
        "PipelineContext" --> |"generate_function_body"| "Codegen::generate_statements"
        "PipelineContext" --> |"generate_esm_module"| "Codegen::generate_esm_module"
    end

    subgraph "Rendering Logic [crates/hbc-decomp/src/transforms/codegen/]"
        "Codegen::generate_statements" --> "stmt_gen.rs"
        "Codegen::generate_expr" --> "expr_gen.rs"
        "Codegen::generate_esm_module" --> "esm_gen.rs"
        "Codegen" --> "format.rs"
        "Codegen" --> "control_flow.rs"
    end

    subgraph "Simplification Rules"
        "expr_gen.rs" --> |"strip_interop"| "Interop Removal"
        "expr_gen.rs" --> |"is_builtin_global"| "Builtin Simplification"
        "stmt_gen.rs" --> |"is_global_alias_def"| "Alias Removal"
    end

    "Codegen::generate_expr" --> |"precedence"| "Parentheses Logic"
    "esm_gen.rs" --> |"DescriptorInfo"| "Object.defineProperty Reconstruction"
```
**Sources:** [crates/hbc-decomp/src/transforms/codegen/mod.rs:192-202](), [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:6-9](), [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:5-7]()

## Expression Rendering and Precedence

Expression generation is handled by `generate_expr`, which recursively traverses the IR tree. To ensure correct JavaScript syntax without excessive parentheses, the engine uses a precedence-based thresholding system.

### Precedence Handling
The engine calculates whether parentheses are needed by comparing the operator precedence of the current expression against its parent [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:11-22]().
*   **Associativity:** Special logic handles right-associative operators like Exponentiation (`**`), where the left operand requires a higher threshold for parentheses [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:13-19]().
*   **Unary Negation:** The engine optimizes `!comparison` patterns (e.g., `!(x < y)`) into negated comparisons (e.g., `x >= y`) [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:25-44]().

### Builtin and Interop Simplification
The Codegen engine performs several "last-mile" simplifications to remove Hermes artifacts:
*   **Interop Wrappers:** Simplifies `_interopDefault(X).default` to just `X` [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:70-91]().
*   **Global Builtins:** Simplifies `globalThis.Array` or `global.Promise` to `Array` and `Promise` using `is_builtin_global` checks [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:92-104]().
*   **Async Wrappers:** Detects and simplifies `X.apply(this, arguments)` patterns used in Babel/Hermes async-to-generator lowering [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:126-128]().

**Sources:** [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs:6-128](), [crates/hbc-decomp/src/ir/expr/display.rs:172-180]()

## Statement Generation

The `generate_stmt` function converts `Statement` IR nodes into indented strings. It includes logic to prune redundant code produced during earlier analysis phases.

| Feature | Implementation Detail |
| :--- | :--- |
| **Identifier Sanitization** | Ensures variables start with valid characters; skips numeric or string-literal "variables" [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:10-15](). |
| **Alias Pruning** | Skips global aliases like `const Object = globalThis.Object` [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:17-19](). |
| **Self-Assignment Removal** | Prunes `x = x` or `const x = x` [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:20-25](). |
| **Function Redundancy** | Converts `const name = function name(){}` into a standard function declaration [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:32-37](). |
| **Metro Metadata Removal** | Prunes `module.exports.__esModule` assignments commonly found in React Native bundles [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:72-85](). |

**Sources:** [crates/hbc-decomp/src/transforms/codegen/stmt_gen.rs:5-86]()

## ESM Module Reconstruction

For bundles identified as Metro/CommonJS modules, `generate_esm_module` attempts to reconstruct modern `import`/`export` syntax.

### Reconstruction Logic Flow

```mermaid
graph TD
    "Input IR Statements" --> "Pre-pass 0: Re-export Detection"
    "Pre-pass 0: Re-export Detection" --> |"Object.keys(src).forEach"| "export * from 'mod'"
    "Input IR Statements" --> "Pass 1 & 2: Descriptor Extraction"
    "Pass 1 & 2: Descriptor Extraction" --> |"Object.defineProperty"| "DescriptorInfo Map"
    "Input IR Statements" --> "Pass 3: Import Resolution"
    "Pass 3: Import Resolution" --> |"require(N)"| "import_var_to_module Map"
    
    "DescriptorInfo Map" --> "Final Generation"
    "import_var_to_module Map" --> "Final Generation"
    
    "Final Generation" --> |"Classification"| "EsmClassification::Import"
    "Final Generation" --> |"Classification"| "EsmClassification::Export"
    "Final Generation" --> |"Classification"| "EsmClassification::Body"
```

### Key ESM Transformations
*   **Re-exports:** Detects the `Object.keys(X).forEach(...)` pattern and replaces it with `export * from "module"` [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs:62-134]().
*   **Property Descriptors:** Collapses `Object.defineProperty(exports, "key", { get: ... })` into named `export` statements by extracting getter return values [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs:30-60]().
*   **Import Sanitization:** Converts module paths (e.g., `@babel/runtime/helpers/interop`) into valid camelCase JS identifiers (e.g., `interop`) for use in the decompiled code [crates/hbc-decomp/src/transforms/codegen/mod.rs:50-97]().

**Sources:** [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs:8-150](), [crates/hbc-decomp/src/transforms/codegen/mod.rs:50-97]()

## Control Flow Formatting

The `control_flow.rs` module handles the indentation and structural formatting of recovered control flow blocks.

*   **Else-If Collapsing:** Automatically collapses `else { if (...) { ... } }` into `else if (...) { ... }` for readability [crates/hbc-decomp/src/transforms/codegen/control_flow.rs:27-37]().
*   **Loop Formatting:** Handles `while`, `do-while`, and `for` loops, including special logic to sanitize loop variables that might have been named after SSA registers (e.g., `r102` -> `i`) [crates/hbc-decomp/src/transforms/codegen/control_flow.rs:56-130]().
*   **Try-Catch-Finally:** Corrects variable naming in catch blocks where the catch parameter might conflict with internal decompiler register names [crates/hbc-decomp/src/transforms/codegen/control_flow.rs:132-169]().

**Sources:** [crates/hbc-decomp/src/transforms/codegen/control_flow.rs:5-169]()

## Property and Member Formatting

The engine utilizes shared formatting logic in `ir/expr/display.rs` and `format.rs` to handle JavaScript-specific property access rules.

*   **Dot vs. Bracket:** Property access uses dot notation (`obj.prop`) if the key is a valid identifier, otherwise it falls back to bracket notation (`obj["prop"]`) [crates/hbc-decomp/src/ir/expr/display.rs:33-41]().
*   **Shorthand Notation:** Reconstructs object shorthands `{ x }` instead of `{ x: x }` [crates/hbc-decomp/src/transforms/codegen/format.rs:17-24]().
*   **Method Shorthand:** Converts `{ foo: function foo() {} }` into the ES6 method shorthand `{ foo() {} }` [crates/hbc-decomp/src/transforms/codegen/format.rs:26-56]().
*   **Symbol Handling:** Detects Hermes internal symbol prefixes (e.g., `@@iterator`) and renders them as `[Symbol.iterator]` [crates/hbc-decomp/src/ir/expr/display.rs:46-48]().

**Sources:** [crates/hbc-decomp/src/transforms/codegen/format.rs:4-59](), [crates/hbc-decomp/src/ir/expr/display.rs:33-92]()

---

# Page: Decompilation Pipeline and Caching

# Decompilation Pipeline and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/resources/bytecode/Bytecode98.json](crates/hbc-decomp/resources/bytecode/Bytecode98.json)
- [crates/hbc-decomp/src/pipeline/batch.rs](crates/hbc-decomp/src/pipeline/batch.rs)
- [crates/hbc-decomp/src/pipeline/cache.rs](crates/hbc-decomp/src/pipeline/cache.rs)
- [crates/hbc-decomp/src/pipeline/context/mod.rs](crates/hbc-decomp/src/pipeline/context/mod.rs)
- [crates/hbc-decomp/src/pipeline/context/rendering.rs](crates/hbc-decomp/src/pipeline/context/rendering.rs)
- [crates/hbc-decomp/src/pipeline/mod.rs](crates/hbc-decomp/src/pipeline/mod.rs)
- [crates/hbc-decomp/src/pipeline/progress.rs](crates/hbc-decomp/src/pipeline/progress.rs)
- [crates/hbc-decomp/src/pipeline/stages.rs](crates/hbc-decomp/src/pipeline/stages.rs)

</details>



The decompilation of Hermes bytecode is an intensive multi-stage process orchestrated by the `PipelineContext`. Because whole-bundle analysis (including inter-procedural analysis and Metro module resolution) can be computationally expensive, the system employs a parallelized execution model and an on-disk caching layer to ensure subsequent runs are near-instant.

## Pipeline Orchestration

The `PipelineContext` struct is the central coordinator for the decompilation process [crates/hbc-decomp/src/pipeline/context/mod.rs:24-39](). It manages the transition from raw bytecode to a fully analyzed and transformed Intermediate Representation (IR) across 17 major whole-program stages.

### Whole-Program Analysis Stages
The pipeline execution is divided into sequential stages, many of which utilize internal parallelism via `rayon` [crates/hbc-decomp/src/pipeline/context/mod.rs:49]().

| Stage | Name | Responsibility | Source |
|:---|:---|:---|:---|
| **W1** | Closure Context | Builds parent/child function relationships and async/generator markers. | [crates/hbc-decomp/src/pipeline/stages.rs:10-15]() |
| **W2** | Metro Detection | Scans the global function for `__d()` calls to populate the `MetroRegistry`. | [crates/hbc-decomp/src/pipeline/stages.rs:16-21]() |
| **W3** | Parallel IR Gen | Generates optimized IR for every function in the bundle using all CPU cores. | [crates/hbc-decomp/src/pipeline/stages.rs:22-27]() |
| **W5** | Naming | Propagates module names, re-exports, and dependency-chain names. | [crates/hbc-decomp/src/pipeline/stages.rs:34-44]() |
| **W8** | IPA | Inter-Procedural Analysis: infers parameter names across call boundaries. | [crates/hbc-decomp/src/pipeline/stages.rs:56-61]() |
| **W14** | Async Detection | Detects Babel async-to-generator patterns and converts `yield` to `await`. | [crates/hbc-decomp/src/pipeline/stages.rs:88-93]() |
| **W17** | Inline Rendering | Multi-pass pre-rendering of nested function bodies. | [crates/hbc-decomp/src/pipeline/stages.rs:104-109]() |

### Data Flow and Entity Mapping
The following diagram illustrates how the `PipelineContext` transforms bytecode into the final output through various code entities.

**Pipeline Data Flow**
```mermaid
graph TD
    HBC["BytecodeFile (HBC)"] --> W1["build_closure_context_from_file"]
    W1 --> CCTX["ClosureContext"]
    
    HBC --> W2["build_metro_registry"]
    W2 --> REG["MetroRegistry"]
    
    HBC & CCTX --> W3["generate_all_optimized_ir"]
    W3 --> IR["all_ir: BTreeMap<u32, Vec<Statement>>"]
    
    IR & REG & CCTX --> W5_11["run_naming_pipeline"]
    W5_11 --> GA["GlobalAnalysis (IPA)"]
    
    IR & GA --> W12_16["run_transform_pipeline"]
    W12_16 --> FinalIR["Optimized IR Statements"]
    
    FinalIR --> W17["build_all_inline_bodies"]
    W17 --> IB["inline_bodies: Arc<BTreeMap<u32, String>>"]
    
    IB --> Output["render_bundle"]
```
Sources: [crates/hbc-decomp/src/pipeline/context/mod.rs:48-134](), [crates/hbc-decomp/src/pipeline/batch.rs:173-220]()

## Parallel IR Generation and Rendering

To handle large bundles (100k+ functions), the pipeline fans out independent work across threads.

### Parallel IR Generation
`generate_all_optimized_ir` processes every function header in the `BytecodeFile` in parallel. Each function undergoes a 26-stage local transformation pipeline (F1-F26) [crates/hbc-decomp/src/pipeline/stages.rs:111-140]() before being stored in the `all_ir` map [crates/hbc-decomp/src/pipeline/context/mod.rs:79]().

### Inline Body Rendering
One of the most complex stages is **W17: Inline Body Rendering**. Since JavaScript functions can be nested, the decompiler must decide whether to render a function as a standalone entity or an inline expression.

1.  **Preparation**: Statements are cleaned and declarations are inserted using `prepare_render_bodies` [crates/hbc-decomp/src/pipeline/context/rendering.rs:97-128]().
2.  **Multi-Pass Rendering**: Because Function A might contain Function B, which contains Function C, the system uses a multi-pass approach (up to 5 iterations) [crates/hbc-decomp/src/pipeline/context/rendering.rs:5-8]().
3.  **Dirty Set Tracking**: To optimize subsequent passes, the system tracks which parents are "dirty" because a child they reference has changed its rendered string [crates/hbc-decomp/src/pipeline/context/rendering.rs:48-54]().

## On-Disk Caching (.hdcache)

The `.hdcache` system prevents redundant analysis of the same bytecode file. The cache is stored as a file named `<input>.hdcache` next to the source bytecode [crates/hbc-decomp/src/pipeline/cache.rs:37-41]().

### Cache Invalidation Logic
A cache entry is only considered valid if it passes a strict multi-point check [crates/hbc-decomp/src/pipeline/cache.rs:84-90]():
*   **Magic Bytes**: Must match `HDC1` [crates/hbc-decomp/src/pipeline/cache.rs:34]().
*   **Schema Version**: Matches `CACHE_VERSION` (currently 3) [crates/hbc-decomp/src/pipeline/cache.rs:33]().
*   **File Hash**: SHA-256 of the raw `.hbc` bytes [crates/hbc-decomp/src/pipeline/cache.rs:46-51]().
*   **Binary Fingerprint**: A compile-time hash generated by `build.rs` that covers the decompiler's source code and opcode tables. This ensures that if the decompiler logic changes, the cache is automatically invalidated [crates/hbc-decomp/src/pipeline/cache.rs:61-63]().
*   **Options Key**: Ensures the cache was built with compatible `DecompileOptionsV2` (e.g., assembly mode) [crates/hbc-decomp/src/pipeline/cache.rs:66-68]().

### Serialization Structure
The `PipelineSnapshot` struct defines what is persisted to disk [crates/hbc-decomp/src/pipeline/cache.rs:96-103]():
*   `all_ir`: The fully transformed IR statements.
*   `registry`: The Metro module mapping.
*   `closure_ctx`: The captured variable and parent/child function maps.
*   `global_analysis`: IPA results including parameter names.
*   `inline_bodies`: The pre-rendered strings for nested functions.

**Cache Operation Logic**
```mermaid
graph TD
    Start["PipelineContext::build_cached"] --> Hash["Compute file_hash & binary_fingerprint"]
    Hash --> Load["try_load(cache_path)"]
    Load -- "Match Found" --> Hit["Return PipelineContext (Sub-second)"]
    Load -- "Miss/Mismatch" --> Build["PipelineContext::build_with_options (Seconds)"]
    Build --> Save["try_save(cache_path)"]
    Save --> Return["Return PipelineContext"]
```
Sources: [crates/hbc-decomp/src/pipeline/cache.rs:110-151]()

## Batch and Filtered API

The `batch` module provides high-level entry points for decompiling entire bundles or specific subsets.

### Module Filtering
The `ModuleFilter` struct allows users to target specific parts of a Metro bundle [crates/hbc-decomp/src/pipeline/batch.rs:16-27]():
*   **ID Ranges**: Inclusive ranges of Metro module IDs (e.g., `100-200`).
*   **Name Globs**: Case-insensitive wildcards (e.g., `react*`) [crates/hbc-decomp/src/pipeline/batch.rs:96-124]().
*   **Dependency Subtree**: Using `--from-module`, the decompiler performs a Breadth-First Search (BFS) to include a module and all its dependencies up to a specific depth [crates/hbc-decomp/src/pipeline/batch.rs:70-92]().

### Rendering the Bundle
Once the `PipelineContext` is ready (either via build or cache), `render_bundle` performs the final string assembly [crates/hbc-decomp/src/pipeline/batch.rs:173-220](). It groups functions by their resolved Metro module, handles "orphan" functions (those not part of a module), and produces the final JavaScript source.

Sources:
- [crates/hbc-decomp/src/pipeline/context/mod.rs:1-156]()
- [crates/hbc-decomp/src/pipeline/cache.rs:1-170]()
- [crates/hbc-decomp/src/pipeline/batch.rs:1-220]()
- [crates/hbc-decomp/src/pipeline/stages.rs:1-140]()
- [crates/hbc-decomp/src/pipeline/context/rendering.rs:1-160]()

---

# Page: Write Path: Bytecode Modification

# Write Path: Bytecode Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs](crates/hbc-decomp-cli/src/commands/write_cmd.rs)
- [crates/hbc-decomp/src/write/encode.rs](crates/hbc-decomp/src/write/encode.rs)
- [crates/hbc-decomp/src/write/mod.rs](crates/hbc-decomp/src/write/mod.rs)

</details>



The write-path subsystem provides the capability to modify existing Hermes Bytecode (HBC) files or create new ones from scratch. Unlike the decompilation pipeline, which focuses on lifting bytecode to JavaScript, the write path operates at the bytecode level using **HASM** (Hermes Assembly) and direct binary patching.

This subsystem is designed for security research, instrumentation, and hot-patching of React Native bundles. It supports modifications ranging from simple string replacements to complex function body injections and stub insertion for tracing.

### System Architecture

The write path is organized into several layers, starting from textual assembly parsing down to binary serialization and SHA-1 footer recalculation.

#### Data Flow: Assembly to Binary
The following diagram illustrates how a textual representation of Hermes bytecode is transformed into a valid, executable HBC file.

**Bytecode Assembly Pipeline**
```mermaid
graph TD
    subgraph "Textual Space"
        HASM["HASM Source (.hasm)"]
    end

    subgraph "hbc-decomp::write"
        Parser["parse_hasm_with_context"]
        InsnVec["Vec&lt;Instruction&gt;"]
        Encoder["encode_function_body"]
        Patch["patch_function_body"]
    end

    subgraph "Binary Space"
        RawBytes["Raw Bytecode Image"]
        FinalHBC["Patched HBC File"]
    end

    HASM --> Parser
    Parser --> InsnVec
    InsnVec --> Encoder
    Encoder --> Patch
    Patch --> RawBytes
    RawBytes --> FinalHBC
```
**Sources:** [crates/hbc-decomp/src/write/mod.rs:1-27](), [crates/hbc-decomp/src/write/encode.rs:33-42]()

### Core Components

#### 1. HASM: Hermes Assembly Format
HASM is the textual dialect used by `hermes-decomp` to represent bytecode in a human-readable and editable format. The write path provides a round-trip mechanism: `emit_hasm_function` converts a binary function into HASM, and `parse_hasm_with_context` converts it back into an instruction stream.

For details, see [HASM: Hermes Assembly Format](#3.1).

#### 2. Instruction Encoding
The `encode` module is responsible for converting high-level `Instruction` objects back into the specific bit-patterns required by the Hermes VM. This process is version-aware, using the `BytecodeFormat` to determine operand widths and opcode values.

*   **`encode_instruction`**: Encodes a single opcode and its operands [crates/hbc-decomp/src/write/encode.rs:8-30]().
*   **`write_operand`**: Handles the low-level serialization of different operand types like `Reg8`, `UInt32`, and `Addr32` [crates/hbc-decomp/src/write/encode.rs:44-122]().

#### 3. Patching and Injection
The patching engine allows for surgical modifications of an existing HBC file. This includes:
*   **String Patching**: Replacing strings by ID or by value, with support for length-changing updates that trigger global offset relocation.
*   **Function Patching**: Replacing a function's bytecode with a new set of instructions.
*   **Stub Injection**: Automatically inserting common patterns like `NopPad` (for alignment) or `LogEntry` (for instrumentation).

For details, see [Patching, Injection, and File Creation](#3.2).

#### 4. Serialization and Integrity
Hermes files are not just raw bytecode; they include complex headers, offset tables, and a trailing SHA-1 hash for integrity verification. The `serialize` and `footer` modules ensure that any modification results in a valid file structure.

*   **`finalize_raw_image`**: Assembles the various sections (header, strings, instructions) into a contiguous buffer [crates/hbc-decomp/src/write/mod.rs:26-26]().
*   **`rehash_footer`**: Recalculates the SHA-1 checksum at the end of the file, which is mandatory for the Hermes VM to load the bundle [crates/hbc-decomp/src/write/footer.rs:16-16]().

### Code Entity Mapping

The following diagram maps the high-level write operations to the specific Rust functions and modules that implement them.

**Write Path Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Command (hbc-decomp-cli)"
        C1["run_asm"]
        C2["run_patch_string"]
        C3["run_inject_stub"]
    end

    subgraph "Library API (hbc-decomp)"
        L1["patch_function_body"]
        L2["patch_string_by_id"]
        L3["inject_stub"]
        L4["encode_function_body"]
        L5["rehash_footer"]
    end

    C1 --> L1
    C2 --> L2
    C3 --> L3
    L1 --> L4
    L1 --> L5
    L2 --> L5
    L3 --> L5
```
**Sources:** [crates/hbc-decomp-cli/src/commands/write_cmd.rs:107-220](), [crates/hbc-decomp/src/write/mod.rs:14-27]()

### Version Support and Constraints
The write path distinguishes between "Legacy" (pre-v97) and "Modern" (v97+) HBC formats. 
*   **Legacy**: Full support for creation, patching, and assembly.
*   **Modern**: Supports string patching, function body resizing, and stub injection. Creating a modern file from scratch is currently not supported [crates/hbc-decomp-cli/src/commands/write_cmd.rs:18-34]().

**Sources:**
- [crates/hbc-decomp/src/write/mod.rs:1-27]()
- [crates/hbc-decomp/src/write/encode.rs:1-122]()
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs:1-220]()
- [CONTRIBUTING.md:31-35]()

---

# Page: HASM: Hermes Assembly Format

# HASM: Hermes Assembly Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/write/encode.rs](crates/hbc-decomp/src/write/encode.rs)
- [crates/hbc-decomp/src/write/hasm/emit.rs](crates/hbc-decomp/src/write/hasm/emit.rs)
- [crates/hbc-decomp/src/write/hasm/mod.rs](crates/hbc-decomp/src/write/hasm/mod.rs)
- [crates/hbc-decomp/src/write/hasm/parse.rs](crates/hbc-decomp/src/write/hasm/parse.rs)

</details>



HASM is the textual assembly dialect used by `hermes-decomp` to represent Hermes bytecode in a human-readable and editable format. It serves as the bridge between the binary bytecode and the developer, enabling manual inspection, modification, and re-assembly of Hermes functions. The format is designed to mirror the output of the internal disassembler while providing enough context for the assembler to re-encode instructions back into a valid `.hbc` file.

### Sources:
- [crates/hbc-decomp/src/write/hasm/mod.rs:1-10]()
- [crates/hbc-decomp/src/write/hasm/emit.rs:1-27]()

---

## 1. Data Flow and Pipeline

The HASM subsystem operates through a three-stage pipeline: **Emit**, **Parse**, and **Encode**. This pipeline allows for a complete round-trip from binary to text and back to binary.

### Pipeline Internals
1.  **Emit**: The `emit_hasm_function` function utilizes the `disassemble_function` logic to produce a string representation of a function's bytecode [crates/hbc-decomp/src/write/hasm/emit.rs:11-27]().
2.  **Parse**: The `parse_hasm_function` function takes the textual input and converts it into a `Vec<Instruction>` [crates/hbc-decomp/src/write/hasm/parse.rs:22-26](). This involves resolving labels to relative offsets and looking up string literals in the host file's string table.
3.  **Encode**: The `encode_function_body` function converts the `Instruction` objects back into raw bytes according to the `BytecodeFormat` definitions [crates/hbc-decomp/src/write/encode.rs:33-42]().

### Diagram: HASM Assembly Pipeline
This diagram maps the natural language pipeline stages to the specific code entities responsible for the transformation.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Binary Bytecode"]
        B["HASM Text"]
        C["Patched Bytecode"]
    end

    subgraph "Code Entity Space"
        direction TB
        Emit["emit_hasm_function()"]
        Parse["parse_hasm_with_context()"]
        Patch["patch_function_body()"]
        Encode["encode_function_body()"]
        
        BytecodeFile["BytecodeFile (struct)"]
        HasmModule["HasmModule (struct)"]
        InsnVec["Vec<Instruction>"]
    end

    A --> BytecodeFile
    BytecodeFile -- "disassemble_function" --> Emit
    Emit --> B
    B --> Parse
    Parse -- "returns" --> InsnVec
    InsnVec --> Patch
    Patch -- "calls" --> Encode
    Encode --> C
```

### Sources:
- [crates/hbc-decomp/src/write/hasm/emit.rs:11-60]()
- [crates/hbc-decomp/src/write/hasm/parse.rs:22-127]()
- [crates/hbc-decomp/src/write/encode.rs:33-42]()

---

## 2. HASM Dialect Specification

The HASM dialect follows a specific syntax to ensure it can be parsed unambiguously.

### Instruction Syntax
Each line in a HASM function body typically follows this structure:
`[Offset]  Mnemonic  [Operands...]  [; Comment]`

*   **Offset**: Optional hex prefix (e.g., `0000`) used for readability; ignored by the parser [crates/hbc-decomp/src/write/hasm/parse.rs:62-65]().
*   **Mnemonic**: The opcode name as defined in the `BytecodeFormat` (e.g., `LoadConstString`, `JmpTrue`) [crates/hbc-decomp/src/write/hasm/parse.rs:88-92]().
*   **Operands**: Comma-separated values.
    *   **Registers**: Prefixed with `r` (e.g., `r0`, `r12`).
    *   **Strings**: Double-quoted literals (e.g., `"hello"`). The parser looks these up in the `BytecodeFile` string table [crates/hbc-decomp/src/write/hasm/parse.rs:21-26]().
    *   **Labels**: Prefixed with `L` followed by a numeric identifier (e.g., `L12`). Labels are resolved to relative jump offsets during Pass 2 of parsing [crates/hbc-decomp/src/write/hasm/parse.rs:53-59]().
    *   **Numbers**: Integers or floating-point values for immediate operands.

### Labels and Control Flow
Labels are defined on their own line ending with a colon:
```hasm
L12:
    Ret r0
```
The parser maintains a `label_offsets` map during Pass 1 to calculate the exact byte offset for every jump target in Pass 2 [crates/hbc-decomp/src/write/hasm/parse.rs:79-108]().

### Sources:
- [crates/hbc-decomp/src/write/hasm/parse.rs:12-26]()
- [crates/hbc-decomp/src/write/hasm/parse.rs:44-77]()
- [crates/hbc-decomp/src/write/hasm/parse.rs:80-108]()

---

## 3. Parsing and Encoding Implementation

### The Multi-Pass Parser
The `parse_hasm_function` implementation uses a three-pass approach to handle forward references and variable-length instructions:

| Pass | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Pass 1** | Tokenization and label collection. Strips comments and identifies mnemonics vs. operands. | [crates/hbc-decomp/src/write/hasm/parse.rs:35-77]() |
| **Pass 2** | Offset calculation. Determines the byte-length of each instruction based on its `OperandType` to build a label-to-offset map. | [crates/hbc-decomp/src/write/hasm/parse.rs:79-108]() |
| **Pass 3** | Operand resolution. Converts tokens like `L12` into relative jumps and `"str"` into string table indices. | [crates/hbc-decomp/src/write/hasm/parse.rs:110-126]() |

### The Encoder
The `encode_instruction` function is responsible for the final binary serialization. It matches `OperandValue` variants against the expected `OperandType` defined for the opcode.

```mermaid
graph TD
    subgraph "encode_instruction (encode.rs)"
        Start["Instruction + Format"] --> Def["Get Opcode Definition"]
        Def --> Loop["Iterate Operands"]
        Loop --> WriteOp["write_operand()"]
        
        subgraph "write_operand Logic"
            WriteOp --> TypeMatch{OperandType?}
            TypeMatch -- "Reg8/UInt8" --> U8["Push 1 byte"]
            TypeMatch -- "UInt16" --> U16["Push 2 bytes (LE)"]
            TypeMatch -- "Addr32/Imm32" --> U32["Push 4 bytes (LE)"]
            TypeMatch -- "Double" --> F64["Push 8 bytes (LE)"]
        end
        
        U8 --> Next["Next Operand"]
        U16 --> Next
        U32 --> Next
        F64 --> Next
        Next -- "Done" --> Result["Vec<u8>"]
    end
```

### Sources:
- [crates/hbc-decomp/src/write/hasm/parse.rs:35-126]()
- [crates/hbc-decomp/src/write/encode.rs:8-30]()
- [crates/hbc-decomp/src/write/encode.rs:44-122]()

---

## 4. Validation and Module Handling

### Module Structure
A `HasmModule` represents a collection of functions parsed from a single text file. It optionally includes a bytecode version header [crates/hbc-decomp/src/write/hasm/mod.rs:22-26]().

### The `asm-check` Command
The `asm-check` validation (exposed via CLI) performs a round-trip check:
1.  **Disassemble** a function to HASM.
2.  **Assemble** the HASM back to bytecode.
3.  **Compare** the resulting bytes against the original function body.

This ensures that the `emit` and `parse` logic are perfectly symmetrical for the specific Hermes version being processed. The `tests` module in `encode.rs` implements similar logic for automated regression testing [crates/hbc-decomp/src/write/encode.rs:137-162]().

### Sources:
- [crates/hbc-decomp/src/write/hasm/mod.rs:12-26]()
- [crates/hbc-decomp/src/write/hasm/emit.rs:67-85]()
- [crates/hbc-decomp/src/write/encode.rs:137-162]()

---

# Page: Patching, Injection, and File Creation

# Patching, Injection, and File Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/write/create.rs](crates/hbc-decomp/src/write/create.rs)
- [crates/hbc-decomp/src/write/footer.rs](crates/hbc-decomp/src/write/footer.rs)
- [crates/hbc-decomp/src/write/header_write.rs](crates/hbc-decomp/src/write/header_write.rs)
- [crates/hbc-decomp/src/write/patch/functions.rs](crates/hbc-decomp/src/write/patch/functions.rs)
- [crates/hbc-decomp/src/write/patch/inject.rs](crates/hbc-decomp/src/write/patch/inject.rs)
- [crates/hbc-decomp/src/write/patch/mod.rs](crates/hbc-decomp/src/write/patch/mod.rs)
- [crates/hbc-decomp/src/write/patch/strings.rs](crates/hbc-decomp/src/write/patch/strings.rs)
- [crates/hbc-decomp/src/write/reloc.rs](crates/hbc-decomp/src/write/reloc.rs)
- [crates/hbc-decomp/src/write/serialize.rs](crates/hbc-decomp/src/write/serialize.rs)

</details>



This section details the write-path capabilities of `hermes-decomp`, specifically the logic for modifying existing Hermes Bytecode (HBC) files and creating minimal valid images from scratch. These operations are handled primarily through the `write` module in the `hbc-decomp` crate.

The modification system is designed to be "surgical": it preserves as much of the original file structure as possible (including debug info and section packing) while allowing for string table edits, function body replacement, and stub injection.

## String Table Patching

String patching is handled by the `patch::strings` module. The implementation supports two modes of operation: same-length patching and length-changing patching.

### Same-length vs. Length-changing
*   **Same-length**: If the new string is the same length as the original, `patch_string_by_id` performs an in-place edit of the `string_storage` section. This is a low-risk operation that does not require shifting any subsequent data.
*   **Length-changing**: If the length differs, the system must rebuild the string table and storage. This involves:
    1.  Recalculating offsets for all subsequent strings in the `small_string_table` and `overflow_string_table` [crates/hbc-decomp/src/write/patch/strings.rs:107-158]().
    2.  Splicing the `string_storage` section.
    3.  Updating the `identifier_hash_table` if the modified string is an identifier [crates/hbc-decomp/src/write/patch/strings.rs:162-170]().
    4.  Shifting all subsequent sections (like `function_headers` and `bytecode`) by the resulting delta [crates/hbc-decomp/src/write/patch/strings.rs:253-300]().

### Identifier Hashing
When an identifier is patched, its hash must be recomputed using the Jenkins one-at-a-time algorithm to maintain the validity of the identifier table [crates/hbc-decomp/src/write/patch/strings.rs:162-170]().

**String Patching Data Flow**
| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Locator** | Finds absolute file offset of string bytes via tables | `locate_string_bytes` |
| **Hasher** | Computes Hermes-compatible Jenkins hash | `hermes_identifier_hash` |
| **Splicer** | Manages raw byte shifts and section relocation | `patch_string_by_id` |

Sources: [crates/hbc-decomp/src/write/patch/strings.rs:16-98](), [crates/hbc-decomp/src/write/patch/strings.rs:162-170](), [crates/hbc-decomp/src/write/patch/strings.rs:253-300]()

## Function Body Patching

The `patch_function_body` command allows replacing the entire instruction stream of a function.

### Implementation Details
1.  **Encoding**: The new `Instruction` stream is encoded into raw bytes using `encode_function_body` [crates/hbc-decomp/src/write/patch/functions.rs:30-30]().
2.  **Alignment**: Hermes requires `FunctionInfo` regions (which follow code) to be 4-byte aligned. If a size-changing patch breaks this alignment, the system automatically inserts `AsyncBreakCheck` (a runtime no-op) instructions as padding before the terminator [crates/hbc-decomp/src/write/patch/functions.rs:37-61]().
3.  **Header Updates**:
    *   **Legacy**: Updates the `bytecode_size` and `offset` fields in the 16-byte `Legacy16` header [crates/hbc-decomp/src/write/header_write.rs:10-34]().
    *   **Modern**: Updates the packed bitfields in the 12-byte `Modern12` header [crates/hbc-decomp/src/write/header_write.rs:111-125]().
    *   **Overflow**: If the function uses a large header, the system relocates the large header structure and updates the small header's pointer [crates/hbc-decomp/src/write/patch/functions.rs:142-150]().

### Patching Logic Flow
The following diagram illustrates how `patch_function_bytes` interacts with the file structure.

**Function Patching and Relocation**
```mermaid
graph TD
    A["patch_function_body"] --> B["encode_function_body"]
    B --> C["patch_function_bytes"]
    C --> D{"Size Change?"}
    D -- "No" --> E["In-place copy to raw_bytes"]
    D -- "Yes" --> F["Splice raw_bytes buffer"]
    F --> G["Shift subsequent function_headers"]
    G --> H["Update Header Offsets (shift_modern_small_header_offset)"]
    H --> I["finalize_raw_image"]
    I --> J["rehash_footer"]
```
Sources: [crates/hbc-decomp/src/write/patch/functions.rs:18-63](), [crates/hbc-decomp/src/write/patch/functions.rs:66-102](), [crates/hbc-decomp/src/write/header_write.rs:111-125](), [crates/hbc-decomp/src/write/serialize.rs:66-79]()

## Stub Injection

Stub injection provides higher-level modification templates via `InjectStubKind` [crates/hbc-decomp/src/write/patch/inject.rs:74-81]().

### Injection Types
*   **NopPad**: Inserts `AsyncBreakCheck` instructions. Useful for creating space or testing patch stability [crates/hbc-decomp/src/write/patch/inject.rs:76-76]().
*   **LogEntry**: Injects a `print(<function_name>)` call at the function prologue.
    *   This requires bumping the function's `frame_size` and `highest_read_cache_index` to ensure the VM allocates enough registers and cache slots for the injected call [crates/hbc-decomp/src/write/patch/inject.rs:19-22]().
    *   The system automatically constructs the `GetGlobalObject`, `TryGetById`, and `Call2` instruction sequence [crates/hbc-decomp/src/write/patch/inject.rs:90-115]().

Sources: [crates/hbc-decomp/src/write/patch/inject.rs:19-22](), [crates/hbc-decomp/src/write/patch/inject.rs:74-81](), [crates/hbc-decomp/src/write/patch/inject.rs:105-115]()

## File Creation and Serialization

The `create` command builds a minimal, loadable HBC file from scratch.

### Minimal File Structure
The `create_minimal` function generates a valid file containing a single global function [crates/hbc-decomp/src/write/create.rs:30-79]().
*   **Global Body**: If no body is provided, it defaults to `LoadConstUndefined; Ret` [crates/hbc-decomp/src/write/create.rs:31-64]().
*   **Layout Support**:
    *   `build_minimal_legacy`: Handles versions up to v96 (Legacy16 headers) [crates/hbc-decomp/src/write/serialize.rs:85-89]().
    *   `build_minimal_modern`: Handles v97+ (Modern12 headers) [crates/hbc-decomp/src/write/create.rs:74-75]().

### Footer and Integrity
Every HBC file ends with a 20-byte SHA-1 hash of all preceding bytes [crates/hbc-decomp/src/write/footer.rs:1-6]().
*   **Rehashing**: After any modification, `rehash_footer` is called to update the trailing hash [crates/hbc-decomp/src/write/footer.rs:26-31]().
*   **Header Patching**: The `file_length` field in the main header is updated to match the final buffer size after hashing [crates/hbc-decomp/src/write/serialize.rs:38-43]().

**File Creation Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Create minimal HBC"
        "Calculate Checksum"
        "Set Version"
    end

    subgraph "Code Entity Space"
        "Create minimal HBC" --- create_minimal["create_minimal()"]
        "Calculate Checksum" --- compute_file_hash["compute_file_hash()"]
        "Set Version" --- CreateOptions["CreateOptions.version"]
    end

    create_minimal --> build_minimal_legacy["build_minimal_legacy()"]
    create_minimal --> build_minimal_modern["build_minimal_modern()"]
    build_minimal_legacy --> append_footer["append_footer()"]
    append_footer --> compute_file_hash
```

Sources: [crates/hbc-decomp/src/write/create.rs:30-79](), [crates/hbc-decomp/src/write/footer.rs:10-15](), [crates/hbc-decomp/src/write/serialize.rs:85-89](), [crates/hbc-decomp/src/write/serialize.rs:38-43]()

---

# Page: CLI: hbc-decomp-cli

# CLI: hbc-decomp-cli

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/cli_args.rs](crates/hbc-decomp-cli/src/cli_args.rs)
- [crates/hbc-decomp-cli/src/commands/mod.rs](crates/hbc-decomp-cli/src/commands/mod.rs)
- [crates/hbc-decomp-cli/src/helpers.rs](crates/hbc-decomp-cli/src/helpers.rs)
- [crates/hbc-decomp-cli/src/main.rs](crates/hbc-decomp-cli/src/main.rs)
- [docs/USAGE.md](docs/USAGE.md)

</details>



The `hbc-decomp-cli` crate provides the primary user-facing binary, `hermes-decomp`. It serves as the orchestration layer for the `hbc_decomp` library, providing a rich set of commands for bytecode inspection, disassembly, decompilation, and binary modification. The CLI is designed to handle large-scale React Native bundles, offering both a traditional command-line interface and an interactive Terminal User Interface (TUI).

## Command Structure and Argument Parsing

The CLI uses `clap` for declarative argument parsing [crates/hbc-decomp-cli/src/cli_args.rs:1-10](). The entry point in `main.rs` initializes the environment logger and configures the Rayon thread pool with an increased stack size to prevent overflows during deep recursive decompilation of large bundles [crates/hbc-decomp-cli/src/main.rs:13-19]().

### Main Command Dispatcher
The `main` function matches the parsed `Command` enum to specific handler logic, often delegating to modules within the `commands/` directory [crates/hbc-decomp-cli/src/main.rs:23-130]().

| Command | Purpose | Code Entity |
| :--- | :--- | :--- |
| `info` | Displays bytecode header and section metadata. | `Command::Info` |
| `versions` | Lists supported HBC opcode versions (40-99). | `Command::Versions` |
| `tui` | Launches the interactive terminal interface. | `Command::Tui` |
| `disasm` | Converts bytecode to Hermes Assembly (HASM). | `Command::Disasm` |
| `decompile` | High-level JS reconstruction from bytecode. | `Command::Decompile` |
| `update` | Manages binary self-updates via GitHub. | `Command::Update` |

### System Architecture: CLI to Library Bridge

The following diagram illustrates how the CLI translates user input into library calls and manages the file lifecycle.

**CLI Execution Flow**
```mermaid
graph TD
    subgraph "CLI Entry (main.rs)"
        A["main()"] --> B["Cli::parse()"]
        B --> C["configure_thread_pool()"]
        C --> D{"Match Command"}
    end

    subgraph "Helpers (helpers.rs)"
        E["load_file_with_bytes()"]
        F["load_format()"]
        G["write_output()"]
    end

    subgraph "Command Handlers (commands/)"
        D -- "decompile" --> H["Decompile Logic"]
        D -- "tui" --> I["tui::run_tui()"]
        D -- "update" --> J["update_cmd"]
    end

    H --> E
    H --> F
    H --> K["hbc_decomp::PipelineContext"]
    I --> E
    
    K --> G
```
Sources: [crates/hbc-decomp-cli/src/main.rs:13-23](), [crates/hbc-decomp-cli/src/helpers.rs:6-13](), [crates/hbc-decomp-cli/src/cli_args.rs:13-149]()

## File Loading and Format Resolution

The CLI includes specialized helpers to handle the nuances of Hermes bytecode versions and file layouts.

*   **Layout Detection**: The `load_file_with_bytes` helper manages the initial parsing. It supports `Auto`, `Legacy` (pre-v97), and `Modern` (v97+) header layouts [crates/hbc-decomp-cli/src/helpers.rs:15-33]().
*   **Format Mapping**: Since HBC opcode tables can change between versions, `load_format` maps the file's version to the nearest supported opcode table in the library [crates/hbc-decomp-cli/src/helpers.rs:50-62]().
*   **Input Parsing**: Helpers like `parse_id_ranges` and `parse_globs` allow users to target specific Metro modules or functions using syntax like `--modules 100-150,200` or `--module-name "Auth*"` [crates/hbc-decomp-cli/src/helpers.rs:86-118]().

**Entity Mapping: Argument to Internal Type**
```mermaid
graph LR
    subgraph "User Input (cli_args.rs)"
        L_ARG["LayoutArg"]
        FL_ARG["FunctionLayoutArg"]
        FV_ARG["format_version (u32)"]
    end

    subgraph "Core Types (hbc-decomp library)"
        HL["HeaderLayout"]
        FHL["FunctionHeaderLayout"]
        BF["BytecodeFormat"]
    end

    L_ARG -- "resolve_function_layout" --> HL
    FL_ARG -- "resolve_function_layout" --> FHL
    FV_ARG -- "load_format" --> BF
```
Sources: [crates/hbc-decomp-cli/src/helpers.rs:35-48](), [crates/hbc-decomp-cli/src/helpers.rs:50-55]()

## Feature Areas

### Decompilation and Analysis
The `decompile` command is the most complex, supporting numerous flags to control the transformation pipeline. It handles progress reporting on `stderr` for long-running batch jobs and manages the `.hdcache` analysis cache to speed up subsequent runs [crates/hbc-decomp-cli/src/main.rs:158-186](). For details, see [CLI Commands Reference](#4.1).

### Interactive Exploration
The `tui` command provides a multi-pane interface for browsing functions, viewing cross-references, and comparing different bytecode versions side-by-side [crates/hbc-decomp-cli/src/main.rs:41-88](). For details, see [Interactive TUI](#4.2).

### Binary Patching (Write Path)
Commands such as `patch-string`, `patch-function`, and `inject-stub` allow for direct modification of the HBC binary. These commands operate on the raw bytecode level rather than recompiling JavaScript [docs/USAGE.md:92-106](). For details, see [CLI Commands Reference](#4.1).

### Maintenance
The `update` command integrates with the GitHub Releases API to allow the binary to update itself [crates/hbc-decomp-cli/src/main.rs:21](). For details, see [Self-Update Mechanism](#4.3).

## Child Pages

*   **[CLI Commands Reference](#4.1)**: Exhaustive list of all commands, flags, and their specific behaviors.
*   **[Interactive TUI](#4.2)**: Guide to the terminal interface, keyboard shortcuts, and navigation.
*   **[Self-Update Mechanism](#4.3)**: Technical details on how the CLI verifies and installs updates.

Sources: [crates/hbc-decomp-cli/src/main.rs:1-130](), [crates/hbc-decomp-cli/src/cli_args.rs:1-166](), [crates/hbc-decomp-cli/src/helpers.rs:1-119](), [docs/USAGE.md:1-155]()

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [crates/hbc-decomp-cli/src/cli_args.rs](crates/hbc-decomp-cli/src/cli_args.rs)
- [crates/hbc-decomp-cli/src/commands/callgraph_cmd.rs](crates/hbc-decomp-cli/src/commands/callgraph_cmd.rs)
- [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs](crates/hbc-decomp-cli/src/commands/decompile_cmd.rs)
- [crates/hbc-decomp-cli/src/commands/dump_cmd.rs](crates/hbc-decomp-cli/src/commands/dump_cmd.rs)
- [crates/hbc-decomp-cli/src/commands/extract_cmd.rs](crates/hbc-decomp-cli/src/commands/extract_cmd.rs)
- [crates/hbc-decomp-cli/src/commands/mod.rs](crates/hbc-decomp-cli/src/commands/mod.rs)
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs](crates/hbc-decomp-cli/src/commands/write_cmd.rs)
- [crates/hbc-decomp-cli/src/main.rs](crates/hbc-decomp-cli/src/main.rs)
- [crates/hbc-decomp-mcp/src/main.rs](crates/hbc-decomp-mcp/src/main.rs)
- [crates/hbc-decomp/src/analysis/closure/context.rs](crates/hbc-decomp/src/analysis/closure/context.rs)
- [crates/hbc-decomp/src/analysis/closure/info.rs](crates/hbc-decomp/src/analysis/closure/info.rs)
- [crates/hbc-decomp/src/frida_hooks.rs](crates/hbc-decomp/src/frida_hooks.rs)
- [crates/hbc-decomp/src/inspect.rs](crates/hbc-decomp/src/inspect.rs)
- [docs/USAGE.md](docs/USAGE.md)

</details>



The `hbc-decomp-cli` binary provides a comprehensive suite of commands for analyzing, disassembling, decompiling, and patching Hermes Bytecode (HBC) files. This reference details the implementation and technical behavior of each command.

## Command Dispatch Architecture

The CLI uses `clap` for argument parsing, defined in `crates/hbc-decomp-cli/src/cli_args.rs`. The main entry point in `crates/hbc-decomp-cli/src/main.rs` initializes the environment, including a large stack for Rayon workers to prevent overflows during deep decompilation recursion [crates/hbc-decomp-cli/src/main.rs:13-20]().

### Data Flow Diagram: Command Execution
This diagram shows how a CLI command moves from user input to the core library and back.

```mermaid
graph TD
    User["User Input"] --> CLI_Main["main() [main.rs]"]
    CLI_Main --> Args["Cli::parse() [cli_args.rs]"]
    Args --> Dispatcher{"Match Command"}
    
    Dispatcher -- "decompile" --> DecompCmd["decompile_function_v2 [hbc-decomp]"]
    Dispatcher -- "disasm" --> DisasmCmd["disassemble_function [hbc-decomp]"]
    Dispatcher -- "tui" --> TUIRun["run_tui [tui/mod.rs]"]
    Dispatcher -- "info" --> InfoCmd["print_info [debug_cmd.rs]"]
    
    DecompCmd --> Pipeline["PipelineContext [hbc-decomp]"]
    Pipeline --> Output["write_output [helpers.rs]"]
```
Sources: [crates/hbc-decomp-cli/src/main.rs:13-130](), [crates/hbc-decomp-cli/src/cli_args.rs:7-10]()

---

## Analysis & Inspection Commands

### info
Prints high-level metadata about the HBC file, including the bytecode version, function count, and string count [crates/hbc-decomp-cli/src/cli_args.rs:15-24](). It uses `print_info` to display the file header layout (Legacy vs Modern) and the source hash [crates/hbc-decomp-cli/src/commands/debug_cmd.rs:1-31]().

### disasm
Converts binary bytecode into human-readable Hermes assembly (HASM).
*   **Implementation**: Calls `hbc_decomp::disassemble_function` or `disassemble_all` [crates/hbc-decomp-cli/src/main.rs:89-130]().
*   **Options**: Supports `--show-offsets` for binary offsets and `--info` for per-function metadata banners [crates/hbc-decomp-cli/src/cli_args.rs:48-78]().

### decompile
The primary command for generating JavaScript from HBC.
*   **Expansion**: Supports `--expand` to recursively decompile referenced closures up to a specific depth [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs:11-66]().
*   **Metro Integration**: Can filter output by Metro module ID (`--modules`) or glob patterns (`--module-name`) [crates/hbc-decomp-cli/src/cli_args.rs:131-145]().
*   **Caching**: Uses `.hdcache` files to store analysis results (IPA, Metro registry) to speed up subsequent runs [crates/hbc-decomp-cli/src/main.rs:177-186]().

### tui
Launches an interactive Terminal User Interface for browsing the bundle. It supports a dual-input mode (`--input2`) for binary and decompilation diffing [crates/hbc-decomp-cli/src/main.rs:41-88]().

### closures
Inspects the environment slot mappings for a specific function.
*   **Technical Detail**: It executes an `IRBuilder` pass to generate the CFG, performs `StructureAnalysis` to get statements, and then runs `ClosureInfo::analyze` to map `closure_N` variables to their source (Function, Constant, or Variable) [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs:68-115]().

### callgraph
Generates a call graph for the bundle or a specific function.
*   **Implementation**: Calls `hbc_decomp::render_call_graph`, which can output either a plain text tree or a Graphviz DOT format [crates/hbc-decomp-cli/src/commands/callgraph_cmd.rs:5-15]().

### xref
Searches for cross-references to a specific string or function ID across the entire bytecode file.

Sources: [crates/hbc-decomp-cli/src/cli_args.rs:15-166](), [crates/hbc-decomp-cli/src/main.rs:24-155](), [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs:11-115]()

---

## Metro & Module Commands

These commands rely on the `MetroRegistry` and the full `PipelineContext` to resolve module identities in React Native bundles.

| Command | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `modules` | Lists all detected Metro modules. | Uses `PipelineContext::build_cached` to resolve names/exports [crates/hbc-decomp-cli/src/commands/extract_cmd.rs:84-139](). |
| `deps` | Shows a module's dependency tree. | Calls `registry.get_dependency_tree` and `registry.get_dependents` [crates/hbc-decomp-cli/src/commands/extract_cmd.rs:141-197](). |
| `extract` | Dumps all modules to separate files. | Iterates `ctx.registry.modules` and writes `.js` files with metadata headers [crates/hbc-decomp-cli/src/commands/extract_cmd.rs:22-82](). |

Sources: [crates/hbc-decomp-cli/src/commands/extract_cmd.rs:1-197]()

---

## Low-Level & Utility Commands

### dump
Dumps internal structural tables from the HBC file. Supported tables include `cjs-modules`, `regexp`, `obj-shapes`, `string-kinds`, and `sections` [crates/hbc-decomp/src/inspect.rs:17-27]().
*   **JSON Support**: Use `--json` to get machine-readable output for integration with other tools [crates/hbc-decomp-cli/src/commands/dump_cmd.rs:18-51]().

### bin-diff
Performs a structural binary comparison between two HBC files, identifying added, removed, or modified functions.

### frida-hooks
Generates Frida snippets for hooking specific functions or string accesses based on the analysis of the provided HBC file.

### debug
Provides internal diagnostic information, such as the `SourceHash` and detailed section offsets [crates/hbc-decomp-cli/src/commands/debug_cmd.rs:1-31]().

### update
Checks for and installs updates from GitHub Releases [crates/hbc-decomp-cli/src/main.rs:21-21]().

Sources: [crates/hbc-decomp/src/inspect.rs:17-57](), [crates/hbc-decomp-cli/src/commands/dump_cmd.rs:1-51](), [crates/hbc-decomp-cli/src/main.rs:21-21]()

---

## Write & Patch Commands

These commands modify the HBC file or create new ones. They are primarily implemented in `crates/hbc-decomp-cli/src/commands/write_cmd.rs`.

### Code Mapping: Patching Operations
This diagram maps the CLI commands to the underlying modification logic.

```mermaid
graph LR
    subgraph "CLI Command"
        PS["patch-string"]
        PF["patch-function"]
        IS["inject-stub"]
        CR["create"]
    end

    subgraph "Code Entity [hbc-decomp]"
        StringTable["BytecodeFile::string_table"]
        FuncHeaders["BytecodeFile::function_headers"]
        HASM["HASM Parser/Encoder"]
    end

    PS --> StringTable
    PF --> HASM
    PF --> FuncHeaders
    IS --> FuncHeaders
    CR --> HASM
```
Sources: [crates/hbc-decomp-cli/src/commands/write_cmd.rs:1-50](), [crates/hbc-decomp-cli/src/cli_args.rs:250-320]()

*   **patch-string**: Replaces a string in the string table. If the new string is longer, it may require rebuilding the string storage section.
*   **patch-function**: Replaces the bytecode of a function. Usually paired with `emit-hasm` to modify the assembly and then re-encode it.
*   **emit-hasm**: Emits the textual assembly (HASM) for a specific function, suitable for editing and re-insertion.
*   **asm-check**: Validates a HASM file by attempting to parse and encode it, reporting syntax or opcode errors.
*   **inject-stub**: Injects a small code stub (like a logger or a `nop` pad) into an existing function.
*   **create**: Creates a minimal HBC file from a HASM assembly file, useful for testing or creating small standalone bytecode payloads.

Sources: [crates/hbc-decomp-cli/src/cli_args.rs:250-350](), [crates/hbc-decomp-cli/src/commands/mod.rs:1-9]()

---

# Page: Interactive TUI

# Interactive TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/hbc-decomp-cli/src/tui/app.rs](crates/hbc-decomp-cli/src/tui/app.rs)
- [crates/hbc-decomp-cli/src/tui/background.rs](crates/hbc-decomp-cli/src/tui/background.rs)
- [crates/hbc-decomp-cli/src/tui/content.rs](crates/hbc-decomp-cli/src/tui/content.rs)
- [crates/hbc-decomp-cli/src/tui/diff.rs](crates/hbc-decomp-cli/src/tui/diff.rs)
- [crates/hbc-decomp-cli/src/tui/events.rs](crates/hbc-decomp-cli/src/tui/events.rs)
- [crates/hbc-decomp-cli/src/tui/gitdiff.rs](crates/hbc-decomp-cli/src/tui/gitdiff.rs)
- [crates/hbc-decomp-cli/src/tui/mod.rs](crates/hbc-decomp-cli/src/tui/mod.rs)
- [crates/hbc-decomp-cli/src/tui/ui.rs](crates/hbc-decomp-cli/src/tui/ui.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs](crates/hbc-decomp/src/analysis/metro/propagation/mod.rs)
- [crates/hbc-decomp/src/transforms/class_patterns/analyzer/emit.rs](crates/hbc-decomp/src/transforms/class_patterns/analyzer/emit.rs)
- [mcp-config.example.json](mcp-config.example.json)
- [readme_banner.png](readme_banner.png)

</details>



The Interactive Terminal User Interface (TUI) provides a high-level orchestration layer for inspecting, analyzing, and diffing Hermes bytecode files. It is built using the `ratatui` framework and manages a complex state machine that coordinates background analysis threads, content caching, and multi-view navigation.

## System Architecture

The TUI is centered around the `App` struct [crates/hbc-decomp-cli/src/tui/app.rs:82-200](), which acts as the central state container. The interface operates on a "main loop" that handles event polling, UI redrawing, and background task synchronization.

### TUI Lifecycle and Loop
The entry point is `run_tui`, which initializes the terminal environment (alternate screen, raw mode, mouse capture) and starts the event loop [crates/hbc-decomp-cli/src/tui/mod.rs:74-116](). The loop dynamically adjusts its tick rate based on background activity to maintain responsiveness while minimizing CPU usage during idle states [crates/hbc-decomp-cli/src/tui/events.rs:13-59]().

### App State Machine
The `App` manages several concurrent processes:
*   **Pipeline Building**: Background threads construct the `PipelineContext` (IPA, Metro analysis) for one or two files [crates/hbc-decomp-cli/src/tui/app.rs:173-181]().
*   **Diff Analysis**: A worker thread computes similarities between functions in two HBC files [crates/hbc-decomp-cli/src/tui/app.rs:115-120]().
*   **Git-Diff Generation**: A specialized thread aligns entire files line-by-line for the side-by-side view [crates/hbc-decomp-cli/src/tui/app.rs:131-136]().

### Component Interaction Diagram

```mermaid
graph TD
    subgraph "Main Thread (TUI Loop)"
        A["run_loop (events.rs)"] --> B["draw_ui (ui.rs)"]
        A --> C["App::poll_background_tasks (background.rs)"]
        A --> D["handle_key / handle_mouse (events.rs)"]
    end

    subgraph "Background Threads"
        E["Pipeline Builder (app.rs)"]
        F["Diff Worker (diff.rs)"]
        G["GitDiff Worker (gitdiff.rs)"]
    end

    C -- "try_recv()" --> E
    C -- "try_recv()" --> F
    C -- "try_recv()" --> G
    
    D -- "State Change" --> B
    D -- "Trigger Job" --> E
    D -- "Trigger Job" --> G
```
*Sources: [crates/hbc-decomp-cli/src/tui/events.rs:13-59](), [crates/hbc-decomp-cli/src/tui/background.rs:13-138](), [crates/hbc-decomp-cli/src/tui/app.rs:82-200]()*

---

## View Modes

The TUI supports several `ViewMode` variants [crates/hbc-decomp-cli/src/tui/app.rs:38-48](). Switching modes triggers different content generation logic in `App::content()` [crates/hbc-decomp-cli/src/tui/content.rs:16-160]().

| Mode | Description | Key Code |
| :--- | :--- | :--- |
| `Disasm` | Shows colored assembly for the selected function. | `1` |
| `Decompile` | Shows high-level JS reconstructed by the transformation pipeline. | `2` |
| `Info` | Displays function metadata (params, registers, offsets). | `3` |
| `Modules` | Metro module browser with factory-to-ESM resolution. | `m` |
| `Cfg` | Interactive Control Flow Graph block navigation. | `5` |
| `Diff` | Split-view comparison between two files. | `4` |

### Data Flow: View to Code Entity

This diagram maps the TUI View Modes to the specific code entities they consume from the `hbc-decomp` library.

```mermaid
graph LR
    subgraph "TUI ViewMode"
        VM_DIS["ViewMode::Disasm"]
        VM_DEC["ViewMode::Decompile"]
        VM_MOD["ViewMode::Modules"]
        VM_CFG["ViewMode::Cfg"]
    end

    subgraph "Code Entities (hbc-decomp)"
        LIB_DIS["disassemble_function"]
        LIB_DEC["decompile_function_v2"]
        LIB_METRO["MetroRegistry / PipelineContext"]
        LIB_IR["IRBuilder / CFGBuilder"]
    end

    VM_DIS --> LIB_DIS
    VM_DEC --> LIB_DEC
    VM_MOD --> LIB_METRO
    VM_CFG --> LIB_IR
```
*Sources: [crates/hbc-decomp-cli/src/tui/app.rs:38-48](), [crates/hbc-decomp-cli/src/tui/mod.rs:47-72](), [crates/hbc-decomp-cli/src/tui/content.rs:34-51]()*

---

## Interactive Features

### Search and Filtering
*   **Function Search**: Pressing `/` enters search mode, filtering the `all_function_names` list into `function_names` [crates/hbc-decomp-cli/src/tui/app.rs:95-100]().
*   **Content Search**: Pressing `s` allows searching for strings within the current function's code or assembly [crates/hbc-decomp-cli/src/tui/app.rs:167-171](). Matches are tracked as `(line_idx, char_idx)` pairs for highlighting [crates/hbc-decomp-cli/src/tui/events.rs:87-115]().

### Cross-References (Xrefs)
The `g` key opens the Xref picker [crates/hbc-decomp-cli/src/tui/app.rs:189-194](). It identifies callers of the current function or users of specific strings, allowing for rapid navigation through the bundle.

### Binary Diffing and Git-Diff Mode
The TUI provides two ways to compare files:
1.  **Split View (`ViewMode::Diff`)**: Compares the same function across two files side-by-side [crates/hbc-decomp-cli/src/tui/content.rs:52-160](). It uses the `similar` crate to compute line-level diffs with background colors (Red for deletions, Green for additions).
2.  **Git-Diff Mode**: A full-program view entered via `u` [crates/hbc-decomp-cli/src/tui/app.rs:131-155](). It aligns all functions in the bundle and supports **normalization**.

#### Identifier Normalization
To reduce noise in Metro/React Native bundles, the `normalize` function replaces volatile build IDs (e.g., `module_955` vs `module_769`) with a generic placeholder `#` [crates/hbc-decomp-cli/src/tui/gitdiff.rs:22-32](). This allows the diff engine to focus on logic changes rather than module ID reassignments.

### Mouse Interaction
The TUI supports mouse events for:
*   **Scrolling**: Trackpad and wheel events are drained in batches to prevent lag [crates/hbc-decomp-cli/src/tui/events.rs:25-49]().
*   **Selection**: Clicking on the function list or module list selects the item.
*   **Folding**: In Git-Diff mode, clicking on function headers toggles the `git_folded` set, hiding or showing function bodies [crates/hbc-decomp-cli/src/tui/app.rs:151-158]().

---

## Implementation Details

### Background Task Polling
The `poll_background_tasks` function [crates/hbc-decomp-cli/src/tui/background.rs:13-138]() is called every loop iteration. It uses `try_recv()` on various `mpsc::Receiver` channels:
*   `diff_rx`: Updates the `diff_status` map as functions are analyzed [crates/hbc-decomp-cli/src/tui/background.rs:31-58]().
*   `pipeline_rx`: Ingests the completed `PipelineContext` and clears the decompile cache to show updated names/IPA results [crates/hbc-decomp-cli/src/tui/background.rs:66-83]().
*   `git_rx`: Receives chunks of `GitRow` data to incrementally render the full-program diff [crates/hbc-decomp-cli/src/tui/background.rs:104-133]().

### Caching Strategy
To maintain 60 FPS UI performance, the TUI caches rendered `Text` objects:
*   `disasm_cache`: Stores colored `ratatui::text::Text` for disassembly [crates/hbc-decomp-cli/src/tui/app.rs:108]().
*   `decompile_cache`: Stores raw strings for decompilation [crates/hbc-decomp-cli/src/tui/app.rs:109]().
Caches are invalidated when the view mode changes, search queries are updated, or a background pipeline build completes [crates/hbc-decomp-cli/src/tui/background.rs:75]().

### Sources:
- [crates/hbc-decomp-cli/src/tui/app.rs:38-200]()
- [crates/hbc-decomp-cli/src/tui/mod.rs:47-116]()
- [crates/hbc-decomp-cli/src/tui/ui.rs:11-158]()
- [crates/hbc-decomp-cli/src/tui/events.rs:13-205]()
- [crates/hbc-decomp-cli/src/tui/background.rs:13-138]()
- [crates/hbc-decomp-cli/src/tui/content.rs:16-160]()
- [crates/hbc-decomp-cli/src/tui/gitdiff.rs:22-108]()

---

# Page: Self-Update Mechanism

# Self-Update Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [crates/hbc-decomp-cli/Cargo.toml](crates/hbc-decomp-cli/Cargo.toml)
- [crates/hbc-decomp-cli/src/commands/update_cmd.rs](crates/hbc-decomp-cli/src/commands/update_cmd.rs)

</details>



The self-update mechanism provides a robust, secure, and cross-platform way to update the `hermes-decomp` binary directly from the command line. It integrates with the GitHub Releases API to discover new versions, verifies the integrity of downloaded artifacts using SHA-256 checksums, and performs an atomic replacement of the running executable.

### Design Principles
*   **Lightweight Stack**: The update system uses a synchronous networking stack (`ureq`) to avoid the overhead of a heavy async runtime like `tokio` in the CLI crate [crates/hbc-decomp-cli/Cargo.toml:24-26]().
*   **Security First**: Downloads are capped at 256 MiB [crates/hbc-decomp-cli/src/commands/update_cmd.rs:14](). Every downloaded archive is hashed, and its SHA-256 sum is verified against the official `SHA256SUMS` file provided in the GitHub release [crates/hbc-decomp-cli/src/commands/update_cmd.rs:4-5]().
*   **Atomic Replacement**: To prevent binary corruption or partial writes, the system stages the new binary in a temporary location and uses the `self-replace` crate to atomically swap it with the running executable [crates/hbc-decomp-cli/src/commands/update_cmd.rs:189-213]().

---

### Update Workflow and Data Flow

The update process follows a linear pipeline from discovery to installation.

#### 1. Version Discovery
The mechanism queries the GitHub API for the latest release information [crates/hbc-decomp-cli/src/commands/update_cmd.rs:72-80](). It compares the `tag_name` from the JSON response with the current `CARGO_PKG_VERSION` using the `semver` crate [crates/hbc-decomp-cli/src/commands/update_cmd.rs:60-62]().

#### 2. Platform Mapping
Because release assets are named according to the target triple, the system maps the current OS and Architecture to a platform suffix.

| OS | Architecture | Suffix | Archive Format |
| :--- | :--- | :--- | :--- |
| Linux | x86_64 | `linux-x86_64` | `.tar.gz` |
| Linux | aarch64 | `linux-arm64` | `.tar.gz` |
| macOS | aarch64 | `macos-arm64` | `.tar.gz` |
| macOS | x86_64 | `macos-x86_64` | `.tar.gz` |
| Windows | x86_64 | `windows-x86_64` | `.zip` |

Sources: [crates/hbc-decomp-cli/src/commands/update_cmd.rs:19-36]()

#### 3. Verification and Extraction
The system downloads two files: the platform-specific archive and the `SHA256SUMS` manifest [crates/hbc-decomp-cli/src/commands/update_cmd.rs:111-118]().
1.  **Checksum Check**: The archive's SHA-256 is computed [crates/hbc-decomp-cli/src/commands/update_cmd.rs:120-129]() and compared to the entry in `SHA256SUMS` [crates/hbc-decomp-cli/src/commands/update_cmd.rs:134-144]().
2.  **Extraction**: On Unix, `flate2` and `tar` are used to extract the binary [crates/hbc-decomp-cli/src/commands/update_cmd.rs:148-161](). On Windows, the `zip` crate is used [crates/hbc-decomp-cli/src/commands/update_cmd.rs:164-178]().

#### 4. Installation
The new binary is written to a temporary "staged" file with a unique nonce [crates/hbc-decomp-cli/src/commands/update_cmd.rs:192-202](). Permissions are set to `0o755` on Unix [crates/hbc-decomp-cli/src/commands/update_cmd.rs:207-211](). Finally, `self_replace::self_replace` is called to perform the swap [crates/hbc-decomp-cli/src/commands/update_cmd.rs:213]().

**Update Process Logic**
```mermaid
graph TD
    Start["run_update()"] --> CheckLatest["get_release(None)"]
    CheckLatest --> ParseJSON["parse_release()"]
    ParseJSON --> CompareVer{"version > PKG_VERSION?"}
    
    CompareVer -- No --> UpToDate["Exit: Already up to date"]
    CompareVer -- Yes --> GetAssets["Identify Asset & SHA256SUMS URLs"]
    
    GetAssets --> DownloadArchive["download_bytes(asset_url)"]
    GetAssets --> DownloadSums["download_bytes(sha256sums_url)"]
    
    DownloadArchive --> Verify["Verify SHA-256"]
    DownloadSums --> Verify
    
    Verify -- Failure --> ErrSum["Exit: Checksum mismatch"]
    Verify -- Success --> Extract["extract_binary()"]
    
    Extract --> Stage["replace_running_binary()"]
    Stage --> Replace["self_replace::self_replace()"]
    Replace --> Success["Update Complete"]

    subgraph "Code Entities"
        CheckLatest
        ParseJSON
        Extract
        Stage
    end
```
Sources: [crates/hbc-decomp-cli/src/commands/update_cmd.rs:19-213]()

---

### Implementation Details

#### Key Functions and Structs

| Entity | Role |
| :--- | :--- |
| `Release` | Struct representing GitHub release metadata (tag, version, assets) [crates/hbc-decomp-cli/src/commands/update_cmd.rs:44-49](). |
| `platform_suffix()` | Determines the platform string (e.g., `macos-arm64`) based on build-time constants [crates/hbc-decomp-cli/src/commands/update_cmd.rs:19-28](). |
| `expected_sha256()` | Parses the `SHA256SUMS` file to find the hash for a specific filename [crates/hbc-decomp-cli/src/commands/update_cmd.rs:134-144](). |
| `extract_binary()` | Platform-specific logic to pull `hermes-decomp` from `.tar.gz` or `.zip` [crates/hbc-decomp-cli/src/commands/update_cmd.rs:147-178](). |
| `replace_running_binary()` | Handles staging and atomic replacement of the current executable [crates/hbc-decomp-cli/src/commands/update_cmd.rs:189-213](). |

#### Security and Robustness
The implementation avoids using the running executable's path directly for security reasons (to prevent following malicious symlinks or being misled by mount namespaces). Instead, it delegates the path resolution and replacement to the `self-replace` crate, which implements platform-specific safe replacement strategies [crates/hbc-decomp-cli/src/commands/update_cmd.rs:182-188]().

**Binary Extraction and Replacement Entity Map**
```mermaid
graph LR
    subgraph "Archive Processing"
        A["Archive Bytes"] -- "flate2 / tar (Unix)" --> B["extract_binary"]
        A -- "zip (Windows)" --> B
    end

    subgraph "File System Operations"
        B -- "Vec<u8>" --> C["replace_running_binary"]
        C -- "std::fs::OpenOptions (O_EXCL)" --> D["Staged Path"]
        D -- "self_replace::self_replace" --> E["Current Executable"]
    end

    subgraph "Security Controls"
        F["MAX_DOWNLOAD (256MB)"] -.-> A
        G["sha256_hex"] -.-> B
        H["0o755 Permissions"] -.-> D
    end
```
Sources: [crates/hbc-decomp-cli/src/commands/update_cmd.rs:14-15](), [crates/hbc-decomp-cli/src/commands/update_cmd.rs:120-129](), [crates/hbc-decomp-cli/src/commands/update_cmd.rs:148-178](), [crates/hbc-decomp-cli/src/commands/update_cmd.rs:189-213]()

---

### Background Update Checks
When the CLI starts, it may perform a non-blocking check for updates. If a newer version is found, a notification is displayed to the user, suggesting they run the `update` command. This ensures users remain aware of security patches and new features without interrupting the primary decompilation workflow.

Sources: [crates/hbc-decomp-cli/src/commands/update_cmd.rs:1-13]()

---

# Page: MCP Server: hermes-mcp

# MCP Server: hermes-mcp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-mcp/Cargo.toml](crates/hbc-decomp-mcp/Cargo.toml)
- [crates/hbc-decomp-mcp/src/server/mod.rs](crates/hbc-decomp-mcp/src/server/mod.rs)
- [crates/hbc-decomp/Cargo.toml](crates/hbc-decomp/Cargo.toml)
- [docs/MCP.md](docs/MCP.md)

</details>



The `hermes-mcp` crate provides a Model Context Protocol (MCP) server implementation that exposes the Hermes decompiler's capabilities to AI assistants such as Claude, Cursor, and ChatGPT. By providing a structured interface for loading bytecode files, performing cross-reference searches, and generating high-level JavaScript, it enables AI agents to perform deep reverse engineering tasks on React Native applications.

The server is built on top of the `rmcp` framework and wraps the core `hbc-decomp` library [crates/hbc-decomp-mcp/Cargo.toml:14-15]().

## System Architecture Overview

The server operates by managing a session state that tracks a `LoadedFile`. It utilizes a composition pattern where different tool groups (analysis vs. write-path) are merged into a single `ToolRouter` [crates/hbc-decomp-mcp/src/server/mod.rs:1-7]().

### Connection and Transport
The server supports two primary transport mechanisms:
*   **Stdio**: The default mode for local integration with desktop AI clients [docs/MCP.md:30-30]().
*   **HTTP**: A streamable HTTP server (Axum-based) where each connection receives an isolated session [docs/MCP.md:31-39]().

### Session State
State is managed via the `HermesService` struct, which uses a `Mutex` to synchronize access to the currently loaded bytecode file [crates/hbc-decomp-mcp/src/server/mod.rs:28-31]().

```mermaid
graph TD
    subgraph "Natural Language Space (AI Assistant)"
        A["AI Prompt: 'Decompile the entry point'"]
    end

    subgraph "Code Entity Space (hermes-mcp)"
        B["rmcp::ServerHandler"]
        C["HermesService"]
        D["ToolRouter"]
        E["LoadedFile"]
        F["hbc_decomp::PipelineContext"]
    end

    A -->|MCP Request| B
    B --> C
    C --> D
    D -->|Tool Execution| E
    E -->|Lazy Init| F
    F -->|Result| A
```
Sources: [crates/hbc-decomp-mcp/src/server/mod.rs:20-39](), [docs/MCP.md:43-65]()

## Build and Configuration

The MCP server is a standalone binary within the workspace.

### Compilation
To build the server binary:
```bash
cargo build --release -p hbc-decomp-mcp
```
The resulting binary is located at `target/release/hermes-mcp` [docs/MCP.md:9-11]().

### Configuration (Stdio)
For AI clients like Claude Desktop, the server is configured in the `mcpServers` section of the client configuration file [docs/MCP.md:13-25]().

| Transport | Command / Configuration |
| :--- | :--- |
| **Stdio** | `hermes-mcp` |
| **HTTP (Default)** | `hermes-mcp --transport http` (127.0.0.1:8744) |
| **HTTP (Custom)** | `hermes-mcp --transport http --host 0.0.0.0 --port 9000` |

Sources: [docs/MCP.md:27-37](), [crates/hbc-decomp-mcp/Cargo.toml:9-11]()

## Core Capabilities

The server exposes a wide array of tools categorized into analysis, structural inspection, and bytecode modification.

### Tool Categories
1.  **File Management**: Tools like `load_file` and `file_info` initialize the session and provide metadata about the HBC version and header [docs/MCP.md:45-46]().
2.  **Decompilation**: Ranging from `decompile_function` (fast) to `decompile_module` (full quality with IPA and ESM reconstruction) [docs/MCP.md:47-50]().
3.  **Structural Analysis**: Tools for inspecting the `callgraph`, `xref_search`, and `list_modules` to understand the bundle architecture [docs/MCP.md:53-57]().
4.  **Low-level Inspection**: Access to raw `disassemble` output, `get_ir_json`, and internal tables via `dump_table` [docs/MCP.md:51-63]().

### Lazy Initialization and Caching
The server employs lazy initialization for the `PipelineContext`. The full analysis pipeline is only triggered when a tool requiring high-level IR (like `decompile_function_full`) is invoked [crates/hbc-decomp-mcp/src/server/mod.rs:71-87](). To improve performance across restarts, it utilizes `.hdcache` files to store analysis results on disk [crates/hbc-decomp-mcp/src/server/mod.rs:75-82]().

```mermaid
sequenceDiagram
    participant AI as AI Assistant
    participant S as HermesService
    participant L as LoadedFile
    participant P as PipelineContext

    AI->>S: load_file(path)
    S->>L: Initialize (No Pipeline)
    L-->>AI: Success
    AI->>S: decompile_function_full(id)
    S->>L: ensure_pipeline()
    L->>P: build_cached(bytecode, .hdcache)
    P-->>L: Context Ready
    L->>AI: JavaScript Output
```
Sources: [crates/hbc-decomp-mcp/src/server/mod.rs:41-87](), [docs/MCP.md:45-48]()

## Detailed Documentation

For deeper technical details on the server's internal mechanics and a full reference of available tools, see the following child pages:

*   **[MCP Server Architecture and Session Management](#5.1)**: Details the `HermesService` implementation, `Mutex` concurrency, and the lazy pipeline lifecycle.
*   **[MCP Tools Reference](#5.2)**: A complete list of all tools, their parameters, and their specific roles in the reverse engineering workflow.

---

# Page: MCP Server Architecture and Session Management

# MCP Server Architecture and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-mcp/src/server/mod.rs](crates/hbc-decomp-mcp/src/server/mod.rs)
- [crates/hbc-decomp-mcp/src/server/params.rs](crates/hbc-decomp-mcp/src/server/params.rs)
- [crates/hbc-decomp/src/pipeline/cache.rs](crates/hbc-decomp/src/pipeline/cache.rs)

</details>



The `hermes-mcp` crate implements a Model Context Protocol (MCP) server that exposes the Hermes decompiler's capabilities to AI assistants and LLMs. It uses a session-based model where a single bytecode file is loaded into memory, analyzed lazily, and then queried via a suite of tools.

## HermesService and Concurrency Model

The core of the MCP server is the `HermesService` struct [crates/hbc-decomp-mcp/src/server/mod.rs:28-31](). It manages the lifecycle of a decompilation session and routes incoming tool calls.

### Concurrency and Locking
Because MCP requests (via `rmcp`) can arrive concurrently, the `HermesService` uses a `Mutex` to protect the `LoadedFile` state [crates/hbc-decomp-mcp/src/server/mod.rs:29-29](). Access to the loaded file is mediated by two helper methods:
*   `with_file`: Provides read-only access to the session state [crates/hbc-decomp-mcp/src/server/mod.rs:41-53]().
*   `with_file_mut`: Provides mutable access, primarily used for lazy initialization of the analysis pipeline [crates/hbc-decomp-mcp/src/server/mod.rs:55-67]().

### Tool Routing
The server employs a composition pattern for its tool definitions. The `tool_router` is constructed by merging specialized routers for analysis and write-path operations using the `+` operator [crates/hbc-decomp-mcp/src/server/mod.rs:37-37]().

**Service Composition Diagram**
```mermaid
graph TD
    subgraph "HermesService [crates/hbc-decomp-mcp/src/server/mod.rs]"
        HS["HermesService Struct"]
        L["loaded: Mutex&lt;Option&lt;LoadedFile&gt;&gt;"]
        TR["tool_router: ToolRouter"]
    end

    HS --> L
    HS --> TR

    subgraph "Router Composition [crates/hbc-decomp-mcp/src/server/mod.rs:37]"
        TR --> AR["analyze_router()"]
        TR --> WR["write_router()"]
    end

    subgraph "Session State [crates/hbc-decomp-mcp/src/server/mod.rs:20]"
        L --> LF["LoadedFile"]
        LF --> BF["BytecodeFile"]
        LF --> PC["Option&lt;PipelineContext&gt;"]
    end
```
Sources: [crates/hbc-decomp-mcp/src/server/mod.rs:20-39](), [crates/hbc-decomp-mcp/src/server/mod.rs:41-67]()

## Session State: LoadedFile

The `LoadedFile` struct represents the active session [crates/hbc-decomp-mcp/src/server/mod.rs:20-26](). It caches the raw bytes, the parsed `BytecodeFile`, and the `PipelineContext`.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `file` | `BytecodeFile` | Parsed HBC structure (headers, tables). |
| `format` | `BytecodeFormat` | Opcode table and version-specific metadata. |
| `path` | `String` | Original filesystem path of the loaded file. |
| `bytes` | `Vec<u8>` | Raw bytecode used for hashing and patching. |
| `pipeline_ctx` | `Option<PipelineContext>` | The expensive whole-program analysis state. |

Sources: [crates/hbc-decomp-mcp/src/server/mod.rs:20-26]()

## Lazy Pipeline Initialization and Caching

The `PipelineContext` is not created immediately upon loading a file because whole-program analysis (IPA, closure tracking, Metro registry building) is computationally expensive. Instead, it is initialized lazily via `ensure_pipeline` [crates/hbc-decomp-mcp/src/server/mod.rs:71-88]().

### .hdcache Integration
To avoid re-analyzing the same file across different MCP sessions, the server utilizes the `.hdcache` system [crates/hbc-decomp/src/pipeline/cache.rs:1-14]().
1.  **Cache Keying**: The cache is keyed by a SHA-256 hash of the bytecode [crates/hbc-decomp/src/pipeline/cache.rs:46-51]() and a compile-time `binary_fingerprint` [crates/hbc-decomp/src/pipeline/cache.rs:61-63]().
2.  **Validation**: A `CacheHeader` ensures that the cached analysis was produced by the exact same decompiler build and with compatible options [crates/hbc-decomp/src/pipeline/cache.rs:80-91]().
3.  **Persistence**: If a valid cache exists at `<filename>.hdcache`, it is deserialized (sub-second); otherwise, a full analysis is performed and saved [crates/hbc-decomp/src/pipeline/cache.rs:110-151]().

**Data Flow: Loading and Analysis**
```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as HermesService
    participant LF as LoadedFile
    participant PC as PipelineContext [crates/hbc-decomp]
    participant CH as Cache [crates/hbc-decomp/src/pipeline/cache.rs]

    C->>S: load_file(path)
    S->>LF: Create(bytes, BytecodeFile)
    Note over LF: pipeline_ctx is None

    C->>S: decompile_module(id)
    S->>LF: ensure_pipeline()
    LF->>CH: build_cached(bytes, fingerprint)
    alt Cache Hit
        CH-->>LF: Deserialized PipelineContext
    else Cache Miss
        LF->>PC: build_with_options()
        PC-->>LF: New PipelineContext
        LF->>CH: try_save()
    end
    LF-->>S: Context Ready
    S->>C: Decompiled Source
```
Sources: [crates/hbc-decomp-mcp/src/server/mod.rs:71-88](), [crates/hbc-decomp/src/pipeline/cache.rs:110-151]()

## Tool Parameter Schema

The MCP server uses `schemars` to derive JSON schemas for tool parameters, ensuring that AI clients receive accurate descriptions of the available arguments [crates/hbc-decomp-mcp/src/server/params.rs:8-12]().

Key parameter structures include:
*   **LoadFileParams**: Requires an absolute path to the `.hbc` file [crates/hbc-decomp-mcp/src/server/params.rs:8-12]().
*   **DecompileFunctionParams**: Controls the decompilation pipeline, including structural recovery and closure resolution [crates/hbc-decomp-mcp/src/server/params.rs:21-42]().
*   **PatchStringParams**: Facilitates write-path operations by specifying IDs or old values to replace [crates/hbc-decomp-mcp/src/server/params.rs:108-117]().

Sources: [crates/hbc-decomp-mcp/src/server/params.rs:1-192]()

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-mcp/src/server/tools_analyze.rs](crates/hbc-decomp-mcp/src/server/tools_analyze.rs)
- [crates/hbc-decomp-mcp/src/server/tools_write.rs](crates/hbc-decomp-mcp/src/server/tools_write.rs)
- [docs/MCP.md](docs/MCP.md)

</details>



The `hermes-mcp` server exposes the core capabilities of the Hermes decompiler to AI assistants through the Model Context Protocol (MCP). This allows LLMs to interactively explore, decompile, and modify Hermes bytecode files using a standardized tool interface.

## Overview
The MCP implementation is split into two primary routers:
1.  **Analyze Router**: Handles read-only operations such as decompilation, disassembly, and structural analysis [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:15-16]().
2.  **Write Router**: Handles modification operations, including string patching, HASM assembly, and stub injection [crates/hbc-decomp-mcp/src/server/tools_write.rs:17-18]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language tool requests are routed to specific implementation functions within the `HermesService`.

**Tool Routing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Decompile function 5'"]
        B["'Patch string 'admin' to 'user''"]
        C["'Show file info'"]
    end

    subgraph "Code Entity Space (hbc-decomp-mcp)"
        direction LR
        D["HermesService::load_file"]
        E["HermesService::decompile_function_full"]
        F["HermesService::patch_string"]
        G["HermesService::file_info"]
    end

    A --> E
    B --> F
    C --> G
    
    E -.-> H["pipeline.generate_function_code"]
    F -.-> I["patch_string_by_id / patch_string_replace"]
    G -.-> J["BytecodeFile.header"]
```
Sources: [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:109-119](), [crates/hbc-decomp-mcp/src/server/tools_write.rs:51-74](), [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:50-63]()

---

## File Loading and Session Management

Before any analysis tools can be used, a file must be loaded into the current session. The `load_file` tool initializes the `LoadedFile` struct, which caches the `BytecodeFile`, the `BytecodeFormat` (opcode table), and the raw bytes [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:20-48]().

| Tool | Implementation | Description |
| :--- | :--- | :--- |
| `load_file` | `HermesService::load_file` | Parses HBC, identifies version, and populates the `LoadedFile` state. |
| `file_info` | `HermesService::file_info` | Returns basic metadata: version, function count, and string count. |
| `list_versions` | `HermesService::list_versions` | Returns a list of all Hermes bytecode versions supported by the decompiler (40-99). |

Sources: [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:20-63](), [docs/MCP.md:43-64]()

---

## Decompilation and IR Tools

The decompiler provides three tiers of output: fast "light" decompilation, high-quality "full" decompilation, and raw Intermediate Representation (IR).

### Tiered Decompilation Flow
```mermaid
graph TD
    subgraph "Request Type"
        R1["Fast/Single"]
        R2["Full Quality"]
        R3["Programmatic"]
    end

    subgraph "Implementation (hbc-decomp)"
        T1["decompile_function_v2"]
        T2["PipelineContext.generate_function_code"]
        T3["generate_ir"]
    end

    subgraph "Tool (hbc-decomp-mcp)"
        M1["decompile_function"]
        M2["decompile_function_full"]
        M3["get_ir_json"]
    end

    R1 --> M1 --> T1
    R2 --> M2 --> T2
    R3 --> M3 --> T3
```
Sources: [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:68-157]()

*   **`decompile_function`**: Uses `DecompileOptionsV2` for rapid output. It can optionally resolve closures but does not perform full-bundle IPA [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:68-104]().
*   **`decompile_function_full`**: Triggers `ensure_pipeline()`, which builds the `PipelineContext` (performing IPA, Metro registry building, and closure propagation) [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:109-119]().
*   **`get_ir_json`**: Generates a structured JSON representation of the function's IR, including basic blocks, instructions, and metadata [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:138-157]().

---

## Structural and Metro Analysis

For large React Native bundles, the MCP server exposes tools to navigate the Metro module system and function relationships.

| Tool | Implementation | Purpose |
| :--- | :--- | :--- |
| `list_modules` | `HermesService::list_modules` | Lists all detected Metro modules and their export counts. |
| `module_deps` | `HermesService::module_deps` | Returns the dependency tree for a specific Metro module. |
| `module_exports` | `HermesService::module_exports` | Maps export names to internal Function IDs. |
| `xref_search` | `HermesService::xref_search` | Finds all call sites and references to a specific Function ID. |
| `callgraph` | `HermesService::callgraph` | Generates a text-based or DOT-format call graph. |
| `graphviz` | `HermesService::graphviz` | Generates a DOT-format Control Flow Graph (CFG) for a function. |

Sources: [docs/MCP.md:53-62](), [crates/hbc-decomp-mcp/src/server/tools_analyze.rs:1-10]()

---

## Write Path and Patching Tools

The write tools allow for binary modification and the creation of new HBC files. These tools generally output a new `.hbc` file to a specified path rather than modifying the loaded session in memory.

### HASM Round-trip
The `emit_hasm` and `patch_function` tools facilitate a round-trip workflow:
1.  **Emit**: Convert a binary function to HASM text using `emit_hasm_function` [crates/hbc-decomp-mcp/src/server/tools_write.rs:37-46]().
2.  **Edit**: The AI or user modifies the HASM text.
3.  **Patch**: The modified HASM is parsed via `parse_hasm_with_context` and re-encoded into the binary using `patch_function_body` [crates/hbc-decomp-mcp/src/server/tools_write.rs:115-140]().

### Other Modification Tools
*   **`patch_string`**: Supports both in-place (same length) and table-rebuilding (different length) string replacement [crates/hbc-decomp-mcp/src/server/tools_write.rs:51-74]().
*   **`inject_stub`**: Injects `NopPad` (for instrumentation) or `LogEntry` (for tracing) at function entry points [crates/hbc-decomp-mcp/src/server/tools_write.rs:79-110]().
*   **`create_hbc`**: Uses `create_minimal` to generate a valid, empty HBC file for a target version [crates/hbc-decomp-mcp/src/server/tools_write.rs:145-163]().
*   **`secrets`**: Scans the string table using `scan_secrets` and returns a report of high-entropy strings like AWS keys or JWTs [crates/hbc-decomp-mcp/src/server/tools_write.rs:23-32]().

Sources: [crates/hbc-decomp-mcp/src/server/tools_write.rs:7-12](), [crates/hbc-decomp-mcp/src/server/tools_write.rs:23-163]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [crates/hbc-decomp/build.rs](crates/hbc-decomp/build.rs)
- [crates/hbc-decomp/src/secrets.rs](crates/hbc-decomp/src/secrets.rs)

</details>



This page provides a high-level overview of the `hermes-decomp` build process and the continuous integration pipeline. The project utilizes a sophisticated build-time code generation system to handle various Hermes bytecode versions and a multi-platform GitHub Actions workflow to ensure compatibility across Linux, macOS, and Windows.

## Build-Time Code Generation

The `hbc-decomp` core library relies on `build.rs` to prepare the environment for cross-version bytecode support. Instead of hardcoding opcode tables for every Hermes version, the build system dynamically scans JSON resource files and generates Rust code that is embedded directly into the final binary.

Key responsibilities of the build script include:
*   **Opcode Table Embedding**: Scanning `resources/bytecode/*.json` to generate `bytecode_formats.rs`, which maps bytecode versions to their respective instruction sets [[crates/hbc-decomp/build.rs:7-65]]().
*   **Builtin Table Generation**: Processing `resources/builtins/*.json` to create version-specific `CallBuiltin` index tables, ensuring the decompiler correctly identifies Hermes internal functions [[crates/hbc-decomp/build.rs:69-111]]().
*   **Build Fingerprinting**: Computing a unique FNV-1a 64-bit hash of the entire source tree and resource files [[crates/hbc-decomp/build.rs:121-140]](). This fingerprint is embedded as the `DECOMP_BUILD_FINGERPRINT` environment variable and is used by the analysis engine to invalidate `.hdcache` files if the decompiler logic has changed.

For details, see [Build-Time Code Generation](#6.1).

### Build System Entity Mapping

The following diagram illustrates how the `build.rs` script transforms raw resource definitions into compiled Rust code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        R1["Bytecode Definitions"]
        R2["Builtin Definitions"]
        F1["Build Identity"]
    end

    subgraph "Code Entity Space (build.rs)"
        B["build.rs main()"]
        V["parse_version()"]
        H["fnv_update()"]
        G["emit_build_fingerprint()"]
        
        B -- "scans" --> R1
        B -- "scans" --> R2
        B -- "calls" --> G
        G -- "calls" --> H
        
        OUT1["bytecode_formats.rs"]
        ENV1["DECOMP_BUILD_FINGERPRINT"]
        
        B -- "generates" --> OUT1
        G -- "exports" --> ENV1
    end

    R1 --> V
    R2 --> B
    F1 --> G
```
**Sources:** [[crates/hbc-decomp/build.rs:6-140]]()

## CI/CD and Release Pipeline

The project uses GitHub Actions to automate the build, testing, and distribution process. The workflow is designed to produce optimized release binaries for all major architectures and operating systems.

### GitHub Actions Workflow
The `Build` workflow is triggered on every push and pull request [[.github/workflows/build.yml:1-6]](). It utilizes a build matrix to target:
*   **Linux**: `x86_64-unknown-linux-gnu` [[.github/workflows/build.yml:16-17]]()
*   **macOS**: `aarch64-apple-darwin` [[.github/workflows/build.yml:18-19]]()
*   **Windows**: `x86_64-pc-windows-msvc` [[.github/workflows/build.yml:20-21]]()

### Release Artifacts
The pipeline produces two primary binaries for every platform:
1.  `hermes-decomp`: The main CLI and TUI tool [[.github/workflows/build.yml:41]]().
2.  `hermes-mcp`: The Model Context Protocol server for AI integration [[.github/workflows/build.yml:42]]().

For details, see [CI/CD and Release Pipeline](#6.2).

### CI/CD Pipeline Flow

This diagram bridges the CI configuration to the physical artifact generation process.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Cross-Platform Matrix"]
        P2["Artifact Collection"]
        P3["Security Verification"]
    end

    subgraph "Code Entity Space (GitHub Actions)"
        W["build.yml"]
        M["matrix.target"]
        CB["cargo build --release"]
        UA["upload-artifact@v4"]
        
        W -- "defines" --> M
        M -- "triggers" --> CB
        CB -- "outputs to" --> DIST["dist/"]
        DIST -- "consumed by" --> UA
    end

    P1 --> M
    P2 --> UA
    P3 --> CB
```
**Sources:** [[.github/workflows/build.yml:9-58]]()

## Summary Table

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Opcode Mapping** | JSON resources to `include_str!` | [[crates/hbc-decomp/build.rs:56-60]]() |
| **Cache Invalidation** | FNV-1a Build Fingerprint | [[crates/hbc-decomp/build.rs:126-140]]() |
| **Target Platforms** | Linux, macOS, Windows | [[.github/workflows/build.yml:14-21]]() |
| **Workspace Build** | `cargo build --release --workspace` | [[.github/workflows/build.yml:34]]() |
| **Artifacts** | CLI (`hermes-decomp`) and MCP (`hermes-mcp`) | [[.github/workflows/build.yml:40-51]]() |

**Sources:** [[crates/hbc-decomp/build.rs:1-169]](), [[.github/workflows/build.yml:1-58]]()

---

# Page: Build-Time Code Generation

# Build-Time Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [crates/hbc-decomp/build.rs](crates/hbc-decomp/build.rs)
- [crates/hbc-decomp/resources/bytecode/Bytecode98.json](crates/hbc-decomp/resources/bytecode/Bytecode98.json)
- [crates/hbc-decomp/src/pipeline/batch.rs](crates/hbc-decomp/src/pipeline/batch.rs)
- [crates/hbc-decomp/src/pipeline/mod.rs](crates/hbc-decomp/src/pipeline/mod.rs)
- [crates/hbc-decomp/src/secrets.rs](crates/hbc-decomp/src/secrets.rs)

</details>



The `hbc-decomp` build process utilizes a custom `build.rs` script to automate the generation of Hermes bytecode specifications and to compute a unique build fingerprint. This ensures that the decompiler is always synchronized with its resource files and that the analysis cache remains valid across different versions of the tool.

## Opcode and Builtin Table Generation

The decompiler supports multiple versions of the Hermes bytecode format (e.g., v84, v96, v98). Rather than hardcoding these tables in the source, `build.rs` scans the `resources/` directory and generates a Rust source file, `bytecode_formats.rs`, which is then included in the crate during compilation.

### Data Flow: Resource to Rust
The build script performs the following steps:
1.  **Version Scanning**: It iterates through `resources/bytecode/*.json` to identify supported bytecode versions [crates/hbc-decomp/build.rs:12-23]().
2.  **Code Generation**: It generates `bytecode_formats.rs` in the `OUT_DIR` [crates/hbc-decomp/build.rs:28-30]().
3.  **Static Embedding**: It uses `include_str!` to embed the contents of the JSON files directly into the binary [crates/hbc-decomp/build.rs:59]().
4.  **Builtin Mapping**: It similarly scans `resources/builtins/*.json` to generate mapping tables for Hermes builtins, which vary by version [crates/hbc-decomp/build.rs:69-86]().

### Generated API
The generated `bytecode_formats.rs` provides the following public functions used by the library:
*   `available_versions() -> &'static [u32]`: Returns a slice of all supported bytecode version numbers [crates/hbc-decomp/build.rs:33-44]().
*   `format_json_for_version(version: u32) -> Option<&'static str>`: Returns the JSON string for a specific bytecode version [crates/hbc-decomp/build.rs:48-65]().
*   `builtins_json_for_version(version: u32) -> Option<&'static str>`: Returns the JSON string for the builtin table of a specific version [crates/hbc-decomp/build.rs:90-104]().

**Sources:**
*   [crates/hbc-decomp/build.rs:6-114]()
*   [crates/hbc-decomp/resources/bytecode/Bytecode98.json:1-387]()

## Build Fingerprinting and Cache Invalidation

To prevent the `PipelineContext` from loading stale analysis data from the `.hdcache` directory, `hbc-decomp` implements a build-time fingerprinting mechanism. This fingerprint is a 64-bit FNV-1a hash that represents the exact state of the source code and resources at the time of compilation.

### Fingerprint Calculation
The function `emit_build_fingerprint` computes the hash based on:
1.  **Crate Version**: The `CARGO_PKG_VERSION` environment variable [crates/hbc-decomp/build.rs:127]().
2.  **Source Files**: Every `.rs` file in the `src/` directory [crates/hbc-decomp/build.rs:130]().
3.  **Resource Files**: Every `.json` file in the `resources/` directory [crates/hbc-decomp/build.rs:131]().

The resulting hash is passed to the compiler as an environment variable `DECOMP_BUILD_FINGERPRINT` using the `cargo:rustc-env` instruction [crates/hbc-decomp/build.rs:139]().

### Runtime Usage
At runtime, the decompiler compares this embedded fingerprint against the metadata stored in the cache. If the fingerprints do not match—indicating the decompiler binary has been updated or the resources have changed—the cache is invalidated, and a full analysis is performed [crates/hbc-decomp/src/pipeline/cache.rs:13]().

### Fingerprint Generation Logic
```mermaid
graph TD
    subgraph "Build Time (build.rs)"
        A["CARGO_PKG_VERSION"] --> H["fnv_update()"]
        B["src/**/*.rs"] --> H
        C["resources/**/*.json"] --> H
        H --> D["DECOMP_BUILD_FINGERPRINT (u64)"]
        D --> E["cargo:rustc-env"]
    end

    subgraph "Runtime (hbc-decomp)"
        E --> F["env!('DECOMP_BUILD_FINGERPRINT')"]
        F --> G["PipelineContext::build_cached"]
        G --> I{Fingerprint Match?}
        I -- "No" --> J["Re-run Analysis Pipeline"]
        I -- "Yes" --> K["Load .hdcache"]
    end
```
**Sources:**
*   [crates/hbc-decomp/build.rs:121-160]()
*   [crates/hbc-decomp/src/pipeline/cache.rs:1-13]()

## Build System Architecture

The build system bridges the gap between static JSON resources and the strongly-typed `BytecodeFormat` and `BytecodeFile` entities used in the decompilation pipeline.

### Entity Mapping Diagram
This diagram illustrates how build-time entities are transformed into runtime code structures.

```mermaid
classDiagram
    class "build.rs" {
        +emit_build_fingerprint()
        +parse_version()
        +fnv_update()
    }
    class "bytecode_formats.rs (Generated)" {
        +available_versions()
        +format_json_for_version()
        +builtins_json_for_version()
    }
    class "BytecodeFormat" {
        +version: u32
        +opcodes: Vec~OpcodeDefinition~
    }
    class "PipelineContext" {
        +fingerprint: u64
        +build_cached()
    }

    "build.rs" ..> "bytecode_formats.rs (Generated)" : writes
    "bytecode_formats.rs (Generated)" --|> "BytecodeFormat" : provides JSON for
    "build.rs" --|> "PipelineContext" : injects DECOMP_BUILD_FINGERPRINT
```

**Sources:**
*   [crates/hbc-decomp/build.rs:6-114]()
*   [crates/hbc-decomp/src/pipeline/mod.rs:23-24]()
*   [crates/hbc-decomp/src/pipeline/context.rs:1-155]()

## CI/CD Integration

The build-time generation is integrated into the GitHub Actions workflow to ensure cross-platform compatibility. The workflow builds release binaries for Linux (x86_64), macOS (ARM64), and Windows (x86_64) [.github/workflows/build.yml:15-21]().

The workflow follows these steps:
1.  **Environment Setup**: Installs the stable Rust toolchain [.github/workflows/build.yml:27-28]().
2.  **Compilation**: Runs `cargo build --release --workspace`, which triggers the `build.rs` script in the `hbc-decomp` crate [.github/workflows/build.yml:34]().
3.  **Artifact Collection**: Collects the resulting `hermes-decomp` and `hermes-mcp` binaries for upload [.github/workflows/build.yml:36-51]().

**Sources:**
*   [.github/workflows/build.yml:1-58]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Cargo.lock](Cargo.lock)
- [crates/hbc-decomp-cli/Cargo.toml](crates/hbc-decomp-cli/Cargo.toml)
- [crates/hbc-decomp-cli/src/commands/update_cmd.rs](crates/hbc-decomp-cli/src/commands/update_cmd.rs)
- [crates/hbc-decomp/build.rs](crates/hbc-decomp/build.rs)
- [crates/hbc-decomp/src/secrets.rs](crates/hbc-decomp/src/secrets.rs)

</details>



The `hermes-decomp` project utilizes a robust CI/CD pipeline built on GitHub Actions to ensure cross-platform compatibility and secure distribution. The pipeline handles automated builds for multiple architectures, generates verifiable release artifacts, and supports a built-in self-update mechanism for the CLI tool.

## Build-Time Code Generation

Before the compilation of the Rust crates begins, `hbc-decomp` executes a `build.rs` script to prepare static resources and ensure cache integrity.

### Opcode and Builtin Tables
The decompiler supports multiple Hermes bytecode versions. Rather than parsing JSON tables at runtime, the `build.rs` script scans the `resources/bytecode/` and `resources/builtins/` directories to generate `bytecode_formats.rs` in the `OUT_DIR` [crates/hbc-decomp/build.rs:28-30](). 

This script:
1.  **Version Detection**: Parses version numbers from filenames like `Bytecode96.json` [crates/hbc-decomp/build.rs:162-168]().
2.  **Code Embedding**: Uses `include_str!` to embed the JSON content directly into the binary, indexed by version number [crates/hbc-decomp/build.rs:59-60]().
3.  **Builtin Mapping**: Generates mapping tables for `CallBuiltin` instructions, which vary between Hermes releases [crates/hbc-decomp/build.rs:94-101]().

### Build Fingerprinting
To prevent the `.hdcache` (analysis cache) from using stale data after a decompiler update, `build.rs` computes a **FNV-1a 64-bit fingerprint** [crates/hbc-decomp/build.rs:121-126](). This hash includes:
*   The `CARGO_PKG_VERSION` [crates/hbc-decomp/build.rs:127]().
*   The contents of all `.rs` source files in `src/` [crates/hbc-decomp/build.rs:130-137]().
*   The contents of all embedded `.json` resource files [crates/hbc-decomp/build.rs:131-137]().

This fingerprint is injected as the environment variable `DECOMP_BUILD_FINGERPRINT` [crates/hbc-decomp/build.rs:139]().

### Build-Time Data Flow
The following diagram illustrates how `build.rs` transforms raw resources into compiled code entities.

**Diagram: Build-Time Resource Orchestration**
```mermaid
graph TD
    subgraph "Filesystem Space"
        JSON_B["Bytecode*.json"]
        JSON_I["Builtins*.json"]
        RS_SRC["*.rs Source Files"]
    end

    subgraph "Code Entity Space (build.rs)"
        main["main()"]
        fingerprint["emit_build_fingerprint()"]
        fnv["fnv_update()"]
        parse["parse_version()"]
    end

    subgraph "Generated Artifacts"
        BCF["bytecode_formats.rs"]
        ENV_FP["DECOMP_BUILD_FINGERPRINT"]
    end

    JSON_B --> parse
    parse --> main
    main --> BCF
    JSON_I --> main
    
    RS_SRC --> fingerprint
    JSON_B --> fingerprint
    fingerprint --> fnv
    fnv --> ENV_FP
```
Sources: [crates/hbc-decomp/build.rs:6-114](), [crates/hbc-decomp/build.rs:121-140]().

## GitHub Actions Workflow

The project uses a matrix build strategy in `.github/workflows/build.yml` to support Linux, macOS, and Windows.

### Build Matrix
The workflow targets the following environments:
*   **Linux**: `x86_64-unknown-linux-gnu` on `ubuntu-latest` [.github/workflows/build.yml:16-17]().
*   **macOS**: `aarch64-apple-darwin` on `macos-latest` [.github/workflows/build.yml:18-19]().
*   **Windows**: `x86_64-pc-windows-msvc` on `windows-latest` [.github/workflows/build.yml:20-21]().

### Release Artifacts
For every successful build, the workflow collects two primary binaries:
1.  `hermes-decomp`: The main CLI and TUI tool [.github/workflows/build.yml:41]().
2.  `hermes-mcp`: The Model Context Protocol server [.github/workflows/build.yml:42]().

These are uploaded as GitHub Action artifacts named `hermes-decomp-${{ matrix.target }}` [.github/workflows/build.yml:53-56]().

Sources: [.github/workflows/build.yml:9-58]().

## Release Pipeline and Self-Update

The release process involves generating a `SHA256SUMS` file that the `hbc-decomp-cli` uses to verify updates.

### Self-Update Implementation
The `update_cmd.rs` module implements a lightweight, synchronous update stack using `ureq` [crates/hbc-decomp-cli/Cargo.toml:24-26]().

**Verification Process:**
1.  **Platform Mapping**: The tool detects the local OS and Architecture to select the correct asset suffix (e.g., `macos-arm64`) [crates/hbc-decomp-cli/src/commands/update_cmd.rs:19-28]().
2.  **Manifest Retrieval**: Downloads the `SHA256SUMS` file from the latest GitHub Release.
3.  **Checksum Validation**: Computes the SHA-256 hash of the downloaded archive and compares it against the entry in the manifest [crates/hbc-decomp-cli/src/commands/update_cmd.rs:134-144]().
4.  **Atomic Replacement**: Uses the `self-replace` crate to swap the running binary with the new version safely [crates/hbc-decomp-cli/src/commands/update_cmd.rs:215-217]().

### Update Data Flow
The following diagram bridges the CLI command to the network and filesystem entities.

**Diagram: Self-Update Verification Pipeline**
```mermaid
graph LR
    subgraph "hbc-decomp-cli (Code)"
        UC["update_cmd.rs"]
        PS["platform_suffix()"]
        GH["get_release()"]
        EV["expected_sha256()"]
        RB["replace_running_binary()"]
    end

    subgraph "External Resources"
        API["GitHub Releases API"]
        SUMS["SHA256SUMS Asset"]
        BIN["Binary Archive (.tar.gz/.zip)"]
    end

    subgraph "Local Filesystem"
        STAGED["Temporary Staging File"]
        CUR_BIN["Running Executable"]
    end

    UC --> PS
    PS --> GH
    GH --> API
    API --> SUMS
    SUMS --> EV
    EV --> BIN
    BIN --> RB
    RB --> STAGED
    STAGED -- "self_replace" --> CUR_BIN
```
Sources: [crates/hbc-decomp-cli/src/commands/update_cmd.rs:19-58](), [crates/hbc-decomp-cli/src/commands/update_cmd.rs:134-161](), [crates/hbc-decomp-cli/src/commands/update_cmd.rs:189-217]().

## Verification Toolchain
The repository includes a utility script, `build_hermes_v98_toolchain.sh`, designed to facilitate the verification of modern HBC files (Version 98+). This script automates the compilation of the specific Hermes compiler and VM versions required to produce reference bytecode for testing the decompiler's accuracy against the latest React Native releases.

### Summary of Release Components
| Component | Responsibility | Relevant Files |
| :--- | :--- | :--- |
| **Build Matrix** | Cross-platform binary generation | `.github/workflows/build.yml` |
| **Fingerprinter** | Cache invalidation logic | `crates/hbc-decomp/build.rs` |
| **Self-Updater** | Secure binary replacement | `crates/hbc-decomp-cli/src/commands/update_cmd.rs` |
| **Checksums** | Integrity verification | `SHA256SUMS` (Generated) |

Sources: [.github/workflows/build.yml:12-21](), [crates/hbc-decomp/build.rs:121-140](), [crates/hbc-decomp-cli/src/commands/update_cmd.rs:1-6]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs](crates/hbc-decomp-cli/src/commands/decompile_cmd.rs)
- [crates/hbc-decomp-cli/src/commands/write_cmd.rs](crates/hbc-decomp-cli/src/commands/write_cmd.rs)
- [crates/hbc-decomp-cli/src/tui/app.rs](crates/hbc-decomp-cli/src/tui/app.rs)
- [crates/hbc-decomp-cli/src/tui/ui.rs](crates/hbc-decomp-cli/src/tui/ui.rs)
- [crates/hbc-decomp/build.rs](crates/hbc-decomp/build.rs)
- [crates/hbc-decomp/resources/bytecode/Bytecode98.json](crates/hbc-decomp/resources/bytecode/Bytecode98.json)
- [crates/hbc-decomp/src/analysis/closure/context.rs](crates/hbc-decomp/src/analysis/closure/context.rs)
- [crates/hbc-decomp/src/analysis/closure/info.rs](crates/hbc-decomp/src/analysis/closure/info.rs)
- [crates/hbc-decomp/src/analysis/ipa/mod.rs](crates/hbc-decomp/src/analysis/ipa/mod.rs)
- [crates/hbc-decomp/src/ir/builder/dispatch.rs](crates/hbc-decomp/src/ir/builder/dispatch.rs)
- [crates/hbc-decomp/src/ir/builder/ir_builder.rs](crates/hbc-decomp/src/ir/builder/ir_builder.rs)
- [crates/hbc-decomp/src/ir/builder/mod.rs](crates/hbc-decomp/src/ir/builder/mod.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_flow.rs](crates/hbc-decomp/src/ir/builder/opcodes_flow.rs)
- [crates/hbc-decomp/src/ir/builder/opcodes_prop.rs](crates/hbc-decomp/src/ir/builder/opcodes_prop.rs)
- [crates/hbc-decomp/src/ir/expr/display.rs](crates/hbc-decomp/src/ir/expr/display.rs)
- [crates/hbc-decomp/src/pipeline/batch.rs](crates/hbc-decomp/src/pipeline/batch.rs)
- [crates/hbc-decomp/src/pipeline/cache.rs](crates/hbc-decomp/src/pipeline/cache.rs)
- [crates/hbc-decomp/src/pipeline/context/mod.rs](crates/hbc-decomp/src/pipeline/context/mod.rs)
- [crates/hbc-decomp/src/pipeline/context/rendering.rs](crates/hbc-decomp/src/pipeline/context/rendering.rs)
- [crates/hbc-decomp/src/pipeline/mod.rs](crates/hbc-decomp/src/pipeline/mod.rs)
- [crates/hbc-decomp/src/secrets.rs](crates/hbc-decomp/src/secrets.rs)
- [crates/hbc-decomp/src/transforms/codegen/esm_gen.rs](crates/hbc-decomp/src/transforms/codegen/esm_gen.rs)
- [crates/hbc-decomp/src/transforms/codegen/expr_gen.rs](crates/hbc-decomp/src/transforms/codegen/expr_gen.rs)
- [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs](crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs)
- [crates/hbc-decomp/src/transforms/objects.rs](crates/hbc-decomp/src/transforms/objects.rs)
- [crates/hbc-decomp/src/transforms/propagate.rs](crates/hbc-decomp/src/transforms/propagate.rs)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural components used throughout the `hermes-decomp` project.

## Core Architectural Concepts

### PipelineContext
The central data structure that orchestrates the whole-program analysis. It is constructed once per bytecode file and holds the results of all analysis phases (IR, Metro registry, Closure context, etc.). Building the `PipelineContext` is computationally expensive but allows for near-instantaneous code generation of individual functions thereafter [crates/hbc-decomp/src/pipeline/context/mod.rs:24-39]().

### .hdcache
An on-disk caching mechanism used to store the serialized `PipelineContext`. It uses a cryptographic hash of the input bytecode and a **Build Fingerprint** to ensure cache validity. If the decompiler binary is rebuilt, the cache is automatically invalidated to prevent stale analysis results [crates/hbc-decomp/src/pipeline/cache.rs:1-14]().

### Build Fingerprint
A 64-bit FNV-1a hash computed at compile-time by `build.rs`. It covers the crate version, every `.rs` source file, and all embedded JSON resources (opcodes and builtins). This ensures that any change to the decompiler's logic results in a new fingerprint, forcing a cache miss [crates/hbc-decomp/build.rs:121-140]().

### IR (Intermediate Representation)
The decompiler lifts raw Hermes bytecode into a high-level IR consisting of `Statement` and `Expression` nodes. Unlike the original bytecode, which is register-based and flat, the IR supports nested expressions and structured control flow [crates/hbc-decomp/src/pipeline/mod.rs:77-87]().

---

## Analysis & Transformation Terms

### Closure Context (`ClosureContext`)
A global map tracking parent-child relationships between functions and the state of environment slots. It is used to resolve variable names for captured variables (closures) across function boundaries [crates/hbc-decomp/src/analysis/closure/context.rs:42-51]().

### Metro Registry (`MetroRegistry`)
A specialized analysis subsystem that detects React Native / Metro bundler structures. It identifies the "Module Factory" functions and maps them to their original module IDs and file paths by analyzing the global initialization logic [crates/hbc-decomp/src/pipeline/context/mod.rs:138-155]().

### IPA (Inter-Procedural Analysis)
An analysis phase that operates across function boundaries. It is primarily used to recover parameter names by looking at call sites and to resolve property names that are passed through variables [crates/hbc-decomp/src/pipeline/context/mod.rs:82-87]().

### SSA (Static Single Assignment)
A transformation pass where every register is assigned exactly once. In `hermes-decomp`, this is used to disambiguate register reuse by the Hermes compiler, allowing the decompiler to give distinct names to the same register when it holds different logical variables [crates/hbc-decomp/src/transforms/propagate.rs:60-66]().

### Global Invariant Copies
Registers that are defined exactly once as a constant, parameter, or global object (like `globalThis`). The `propagate` pass substitutes these everywhere to simplify the IR [crates/hbc-decomp/src/transforms/propagate.rs:22-28]().

---

## Domain Concepts (Hermes/JS)

### Environment Slot
A memory location in a Hermes `Environment` object used to store variables captured by nested functions. Hermes reuses these slots aggressively, and the decompiler must track their lifecycle to avoid misnaming [crates/hbc-decomp/src/analysis/closure/info.rs:41-50]().

### Generator State Machine (v98)
In Hermes bytecode version 97 and later, dedicated generator opcodes were removed. Generators are now implemented as a state machine using a `switch` over environment slots. The `reconstruct_generator_v98` pass identifies this pattern to rebuild idiomatic `yield` statements [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:1-33]().

### Worklet
A specialized JavaScript function used in libraries like `react-native-reanimated`. The decompiler can sometimes recover the original source code for these if it was embedded in the bundle's string table as part of `__initData` [crates/hbc-decomp/src/pipeline/context/rendering.rs:81-92]().

---

## Data Flow: Natural Language to Code Entity

The following diagram maps high-level user actions to the internal code entities that handle them.

**System Entry Point Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'decompile --file bundle.hbc'"]
        UserTUI["'Open TUI and search function'"]
    end

    subgraph "Code Entity Space"
        CLI["hbc-decomp-cli::commands::decompile_cmd"]
        TUI["hbc-decomp-cli::tui::app::App"]
        PCtx["hbc-decomp::pipeline::context::PipelineContext"]
        Cache["hbc-decomp::pipeline::cache::PipelineContext::build_cached"]
        IRGen["hbc-decomp::pipeline::ir_gen::generate_ir"]
    end

    UserCmd --> CLI
    UserTUI --> TUI
    CLI --> Cache
    TUI --> Cache
    Cache --> PCtx
    PCtx --> IRGen
```
*Sources: [crates/hbc-decomp-cli/src/tui/app.rs:18-36](), [crates/hbc-decomp/src/pipeline/cache.rs:110-116](), [crates/hbc-decomp/src/pipeline/context/mod.rs:48-62]()*

**Decompilation Pipeline Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Phase 1: Structure Discovery"]
        P2["Phase 2: Dataflow Analysis"]
        P3["Phase 3: JS Reconstruction"]
    end

    subgraph "Code Entity Space"
        C1["ClosureContext::add_child"]
        C2["transforms::propagate::propagate"]
        C3["transforms::generator::state_machine_v98"]
        C4["transforms::Codegen::generate_statements"]
    end

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P3 --> C4
```
*Sources: [crates/hbc-decomp/src/pipeline/context/mod.rs:64-94](), [crates/hbc-decomp/src/transforms/propagate.rs:15-28](), [crates/hbc-decomp/src/transforms/generator/state_machine_v98.rs:37-39]()*

---

## Summary Table of Key Types

| Type | File | Description |
| :--- | :--- | :--- |
| `PipelineContext` | `crates/hbc-decomp/src/pipeline/context/mod.rs` | The master container for all program analysis results. |
| `BytecodeFile` | `crates/hbc-decomp/src/file/mod.rs` | The parsed representation of the raw `.hbc` file. |
| `ClosureInfo` | `crates/hbc-decomp/src/analysis/closure/info.rs` | Per-function tracking of environment slots and captures. |
| `Statement` | `crates/hbc-decomp/src/ir/mod.rs` | The fundamental unit of the lifted IR (e.g., `If`, `While`, `Assign`). |
| `Codegen` | `crates/hbc-decomp/src/transforms/codegen/mod.rs` | The engine that converts IR back into JavaScript text. |
| `App` | `crates/hbc-decomp-cli/src/tui/app.rs` | The state machine for the interactive Terminal UI. |

*Sources: [crates/hbc-decomp/src/pipeline/context/mod.rs:24-39](), [crates/hbc-decomp/src/analysis/closure/info.rs:24-26](), [crates/hbc-decomp-cli/src/tui/app.rs:82-200]()*