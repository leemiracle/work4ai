# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)
- [src/mcp.rs](src/mcp.rs)
- [src/model.rs](src/model.rs)

</details>



`knife` (also referred to as `reknife` in its `crates.io` package name [README.md:52]()) is a static-only reverse engineering toolkit designed for analyzing PE, ELF, and Mach-O binary formats. It provides capabilities for parsing, triage, disassembly, and security auditing of these binaries without ever executing the target [README.md:7-8](). The toolkit aims to consolidate multiple reverse engineering tasks into a single, cohesive binary, focusing on identifying vulnerabilities and providing detailed insights into binary behavior.

The high-level architecture of `knife` involves several key components:
1.  **Binary Format Layer**: This layer is responsible for parsing raw binary files (PE, ELF, Mach-O) into a format-neutral `Binary` model [src/model.rs:1-2]().
2.  **Analysis Engine**: This core component performs recursive-descent disassembly, function recovery, control-flow and call graph construction, decompilation into a typed intermediate representation (IR), and various security analyses.
3.  **API Facade**: A presentation-neutral API provides a consistent interface for querying and interacting with the analysis results.
4.  **Front Ends**: These are the user-facing interfaces, including a Command-Line Interface (CLI), a Terminal User Interface (TUI) workstation, and a Model Context Protocol (MCP) server for programmatic access.

The repository is organized into several modules, each handling a specific aspect of the toolkit [src/lib.rs:6-20]().

## Getting Started and Build Configuration

To begin using `knife`, you can install it via `cargo install reknife` from `crates.io`, `cargo binstall reknife` for a prebuilt binary, or directly from the Git repository [README.md:51-59](). The project leverages several key dependencies for its functionality, including `goblin` for binary parsing, `iced-x86` for disassembly, `ratatui` for the TUI, and `clap` for command-line argument parsing.

For detailed installation instructions, information on `Cargo.toml` packages, binaries, features, and basic usage examples, see [Getting Started and Build Configuration](#1.1).

Sources:
- [README.md:51-59]()

## Release History and Roadmap

The `CHANGELOG.md` file documents the release history of `knife`, detailing new features, improvements, and bug fixes across different versions. Notable milestones include enhanced ELF structure inspection, improved pseudocode generation for x86/x64 arithmetic, PDB symbol loading for PE binaries, and advanced TUI features like split comparison and file exploration [CHANGELOG.md:3-111]().

The project's roadmap and design documents, such as the "terminal workstation plan" and "eqnedt32 case study," are located in the `docs/` directory. These documents outline future development plans and provide in-depth analysis of specific reverse engineering challenges.

For a comprehensive overview of the release history, how the `CHANGELOG` is organized, and details on the project's roadmap, see [Release History and Roadmap](#1.2).

Sources:
- [CHANGELOG.md:3-111]()

## High-Level Architecture

`knife` processes binary files through a pipeline that transforms raw bytes into actionable insights. This process can be visualized as a series of layers, starting from binary format parsing and culminating in various user-facing interfaces.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Binary Formats"
        PE[PE]
        ELF[ELF]
        MachO[MachO]
        Archive[Archive]
    end

    subgraph "Binary Format Layer (src/formats)"
        RawFiles[Raw Files] --> Parser[PE/ELF/Mach-O Parsers]
        Parser --> Model[src/model::Binary]
    end

    subgraph "Analysis Engine (src/analysis)"
        Model --> Disassembly[Disassembly & Function Recovery]
        Disassembly --> Graphs[CFG & Call Graphs]
        Graphs --> Decompiler[Decompiler (Typed IR)]
        Decompiler --> SecurityAnalysis[Security Analysis]
    end

    subgraph "API Facade (src/api)"
        SecurityAnalysis --> API[src/api Facade Modules]
        Decompiler --> API
        Graphs --> API
        Disassembly --> API
        Model --> API
    end

    subgraph "Front Ends"
        API --> CLI[src/main.rs::Cli]
        API --> TUI[src/tui::App (ratatui)]
        API --> MCP[src/mcp.rs::Server (JSON-RPC)]
    end

    style PE fill:#f9f,stroke:#333,stroke-width:2px
    style ELF fill:#f9f,stroke:#333,stroke-width:2px
    style MachO fill:#f9f,stroke:#333,stroke-width:2px
    style Archive fill:#f9f,stroke:#333,stroke-width:2px
    style RawFiles fill:#f9f,stroke:#333,stroke-width:2px
    style Parser fill:#f9f,stroke:#333,stroke-width:2px
    style Model fill:#f9f,stroke:#333,stroke-width:2px
    style Disassembly fill:#f9f,stroke:#333,stroke-width:2px
    style Graphs fill:#f9f,stroke:#333,stroke-width:2px
    style Decompiler fill:#f9f,stroke:#333,stroke-width:2px
    style SecurityAnalysis fill:#f9f,stroke:#333,stroke-width:2px
    style API fill:#f9f,stroke:#333,stroke-width:2px
    style CLI fill:#f9f,stroke:#333,stroke-width:2px
    style TUI fill:#f9f,stroke:#333,stroke-width:2px
    style MCP fill:#f9f,stroke:#333,stroke-width:2px
```
Title: Knife High-Level Architecture
Sources:
- [src/lib.rs:6-20]()
- [src/model.rs:1-2]()
- [src/mcp.rs:1-55]()
- [README.md:7-8]()

### Core Components and Their Roles

The `knife` codebase is structured into several modules, each contributing to the overall functionality:

*   **`formats`**: This module handles the parsing of different binary file formats (PE, ELF, Mach-O) and converts them into a unified `Binary` model [src/model.rs:175-208](). This model is format-neutral, allowing downstream analysis to operate consistently regardless of the original file type.
*   **`analysis`**: The heart of the reverse engineering process. It performs recursive-descent disassembly, constructs control-flow graphs (CFGs) and call graphs, and implements the decompiler and various security analyses.
*   **`api`**: This module provides a stable, presentation-neutral facade over the analysis engine. It defines query types and ensures a consistent contract for all front ends.
*   **`mcp`**: Implements the Model Context Protocol, a JSON-RPC 2.0 server over stdio, enabling programmatic interaction with the `knife` engine [src/mcp.rs:1-4](). This is particularly useful for integration with automated agents.
*   **`tui`**: Contains the logic for the Terminal User Interface, providing an interactive workstation for reverse engineering [README.md:69-111]().
*   **`tools`**: A shared catalog of tools that can be invoked by various front ends.
*   **`workspace`**: Manages the session state and persistent annotations, including the analysis cache and database [README.md:106-109]().

### Module-to-Component Mapping

```mermaid
graph TD
    subgraph "Codebase Modules (src/)"
        A[src/formats]
        B[src/analysis]
        C[src/api]
        D[src/mcp]
        E[src/tui]
        F[src/tools]
        G[src/workspace]
        H[src/model]
        I[src/db]
        J[src/output]
        K[src/address]
        L[src/listing]
        M[src/windows]
    end

    subgraph "High-Level Components"
        P1[Binary Format Layer]
        P2[Analysis Engine]
        P3[API Facade]
        P4[Front Ends]
        P5[Workspace & Database]
    end

    A --> P1
    H --> P1
    B --> P2
    C --> P3
    D --> P4
    E --> P4
    F --> P4
    G --> P5
    I --> P5
    J --> P3
    K --> P2
    L --> P2
    M --> P1
```
Title: Codebase Modules to High-Level Components
Sources:
- [src/lib.rs:6-20]()
- [src/model.rs:1-2]()
- [src/mcp.rs:1-4]()
- [README.md:69-111]()
- [README.md:106-109]()

## Repository Layout

The `knife` repository is structured to separate core logic from front-end implementations and documentation.

*   **`src/`**: Contains the main Rust source code, organized into modules as described above.
*   **`assets/`**: Holds demo assets, such as `demo.gif` and `demo.mp4`, used in the `README.md` [README.md:16-18]().
*   **`docs/`**: Contains design documents and other project-related documentation, such as the "terminal workstation plan" [README.md:110-111]().
*   **`tests/`**: Houses integration and unit tests for various components.
*   **`CHANGELOG.md`**: Details the release history and notable changes [CHANGELOG.md:1]().
*   **`README.md`**: Provides a general overview, installation instructions, and basic usage examples [README.md:1]().

## Child Pages

This page provides a high-level overview. For more detailed information on specific aspects of `knife`, please refer to the following child pages:

*   **[Getting Started and Build Configuration](#1.1)**: Covers installation, build process, dependencies, and basic usage.
*   **[Release History and Roadmap](#1.2)**: Details the project's evolution, significant features, and future plans.

---

# Page: Getting Started and Build Configuration

# Getting Started and Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



This page provides instructions for installing `knife` (published as `reknife` on crates.io), details its build configuration, lists its core dependencies, and offers basic usage examples. The goal is to get users up and running with the tool and understand its foundational components.

## Installation

The `knife` tool can be installed in several ways, catering to different user preferences and environments. The primary executable is named `knife`, even though the crate name on crates.io is `reknife` [Cargo.toml:2-4]().

### From crates.io (using `cargo install`)

The most common way to install `knife` is directly from crates.io using `cargo install`. This method compiles the tool from source.

```bash
cargo install reknife
```
This command installs the `knife` executable into your Cargo bin directory (typically `~/.cargo/bin`). If your shell cannot find `knife` after installation, ensure that `~/.cargo/bin` is included in your system's `PATH` environment variable [README.md:65-67]().

### Prebuilt Binary (using `cargo binstall`)

For users who prefer not to compile from source or lack a Rust toolchain, `knife` can be installed using `cargo binstall`. This utility fetches prebuilt binaries from GitHub Releases.

```bash
cargo binstall reknife
```
The `Cargo.toml` specifies the `binstall` metadata, including the URL template for fetching prebuilt archives [Cargo.toml:41-48](). For Windows targets (`x86_64-pc-windows-msvc`), the archive format is `zip` instead of `tgz` [Cargo.toml:46-48]().

### Latest from Git

To install the very latest development version directly from the GitHub repository:

```bash
cargo install --git https://github.com/bl4ckr0ss3/knife
```

### Manual Download

Alternatively, prebuilt archives are available on the [Releases page](https://github.com/bl4ckr0ss3/knife/releases) [README.md:61-62](). You can download the appropriate archive for your system and manually place the `knife` executable on your `PATH`.

Sources:
- [README.md:50-67]()
- [Cargo.toml:2-4]()
- [Cargo.toml:41-48]()

## Build Configuration

The `knife` project uses a standard Rust `Cargo.toml` for its build configuration.

### Package Metadata

The `reknife` package defines standard metadata such as version, description, license, authors, and repository information [Cargo.toml:1-16](). It is described as "A reverse engineer's binary Swiss-army knife: parse, triage, and disassemble PE/ELF/Mach-O" [Cargo.toml:8]().

### Binaries

The project defines two binaries:
*   `knife`: This is the main executable, located at `src/main.rs` [Cargo.toml:25-27]().
*   `knife-record`: This is a development-only binary used for generating the README animation. It is gated behind the `record` feature, meaning it's only compiled if that feature is enabled [Cargo.toml:31-34]().

### Features

The `knife` project defines a single feature:
*   `record`: An empty feature used to gate the `knife-record` binary [Cargo.toml:36-37]().

### Profiles

The `Cargo.toml` includes specific profiles for development and release builds:
*   **`profile.dev`**: Sets `debug = 1` for the main package but `debug = false` for all dependencies (`profile.dev.package."*"`). This ensures useful line tables for `knife`'s own code without bloating the build with full debug symbols from dependencies [Cargo.toml:70-75]().
*   **`profile.release`**: Configured for optimized performance and smaller binary size with `opt-level = 3`, `lto = "thin"`, `strip = true`, and `codegen-units = 1` [Cargo.toml:77-80](). Notably, `panic = "abort"` is explicitly avoided. This is because `knife` processes potentially malformed binaries, and its dependencies might panic. Allowing unwinding (`panic = "unwind"`, the default) enables the application to catch these panics and report clean errors instead of crashing the entire process [Cargo.toml:81-83]().

### Diagram: Build Configuration Overview

```mermaid
graph TD
    A["Cargo.toml"] --> B["Package Metadata"]
    A --> C["Binaries"]
    A --> D["Features"]
    A --> E["Profiles"]
    A --> F["Dependencies"]

    C --> C1["knife (src/main.rs)"]
    C --> C2["knife-record (src/bin/knife-record.rs)"]
    C2 -- "required-features = [record]" --> D1["record"]

    E --> E1["profile.dev"]
    E1 -- "debug = 1 (for reknife)" --> E1a["Faster iteration"]
    E1 -- "debug = false (for dependencies)" --> E1b["Smaller debug info"]

    E --> E2["profile.release"]
    E2 -- "opt-level = 3" --> E2a["Performance"]
    E2 -- "lto = thin" --> E2b["Smaller binary"]
    E2 -- "strip = true" --> E2c["Smaller binary"]
    E2 -- "codegen-units = 1" --> E2d["Performance"]
    E2 -- "panic = unwind (default)" --> E2e["Robust error handling for malformed inputs"]

    F --> F1["goblin"]
    F --> F2["iced-x86"]
    F --> F3["clap"]
    F --> F4["ratatui"]
    F --> F5["serde"]
    F --> F6["bincode"]
    F --> F7["pdb"]
    F --> F8["cpp_demangle"]
    F --> F9["msvc-demangler"]
    F --> F10["rustc-demangle"]
    F --> F11["sha2, sha1, md-5"]
    F --> F12["regex"]
    F --> F13["owo-colors"]
    F --> F14["anyhow"]
    F --> F15["clap_complete"]
```
Sources:
- [Cargo.toml:1-83]()

## Dependency Stack

`knife` relies on several key Rust crates to provide its functionality. These dependencies cover binary parsing, disassembly, command-line argument handling, terminal user interface, and serialization.

### Core Dependencies

*   **`goblin = "0.9"`**: This is a crucial dependency for parsing various binary formats. It handles PE (Portable Executable), ELF (Executable and Linkable Format), Mach-O, and archive parsing [Cargo.toml:50]().
*   **`iced-x86 = "1.21"`**: Provides x86 and x64 disassembly capabilities. It's a pure Rust implementation, avoiding external C toolchains [Cargo.toml:52]().
*   **`clap = { version = "4.5", features = ["derive"] }`**: Used for parsing command-line arguments and subcommands. The `derive` feature simplifies argument structure definition [Cargo.toml:53]().
*   **`ratatui = "0.30"`**: The foundation for the Terminal User Interface (TUI) workstation, enabling interactive console applications [Cargo.toml:64]().
*   **`serde = { version = "1", features = ["derive"] }`**: A serialization/deserialization framework, widely used for data structures. The `derive` feature allows automatic implementation of `Serialize` and `Deserialize` traits [Cargo.toml:57]().
*   **`bincode = { version = "2", features = ["serde"] }`**: A compact, efficient, and safe binary serialization format. It's used for caching analysis results [Cargo.toml:60]().
*   **`pdb = "0.8"`**: Specifically for parsing Microsoft PDB (Program Database) symbol files, also a pure Rust implementation [Cargo.toml:51]().
*   **Demangling Libraries**:
    *   `cpp_demangle = "0.5.1"` [Cargo.toml:65]()
    *   `msvc-demangler = "0.11.0"` [Cargo.toml:66]()
    *   `rustc-demangle = "0.1.28"` [Cargo.toml:67]()
    These crates are used for demangling symbols from C++, MSVC, and Rust compilers, respectively, to provide human-readable function names.

### Utility and Supporting Dependencies

*   **`sha2 = "0.10"`, `sha1 = "0.10"`, `md-5 = "0.10"`**: Cryptographic hash functions, likely used for file integrity checks, unique identification, or feature extraction [Cargo.toml:54-56]().
*   **`regex = "1"`**: For regular expression matching, useful in various parsing and search operations [Cargo.toml:61]().
*   **`owo-colors = "4"`**: Provides utilities for colored terminal output [Cargo.toml:62]().
*   **`anyhow = "1"`**: A flexible error handling library, simplifying error propagation [Cargo.toml:63]().
*   **`clap_complete = "4.5"`**: Extends `clap` to provide shell completion generation [Cargo.toml:54]().

### Diagram: Key Dependency Stack

```mermaid
graph TD
    A["knife (reknife)"] --> B["Binary Parsing"]
    A --> C["Disassembly"]
    A --> D["CLI Argument Parsing"]
    A --> E["Terminal UI"]
    A --> F["Serialization/Caching"]
    A --> G["Symbol Demangling"]
    A --> H["Hashing"]
    A --> I["Error Handling"]

    B --> B1["goblin"]
    C --> C1["iced-x86"]
    D --> D1["clap"]
    D --> D2["clap_complete"]
    E --> E1["ratatui"]
    F --> F1["serde"]
    F --> F2["bincode"]
    G --> G1["cpp_demangle"]
    G --> G2["msvc-demangler"]
    G --> G3["rustc-demangle"]
    G --> G4["pdb"]
    H --> H1["sha2"]
    H --> H2["sha1"]
    H --> H3["md-5"]
    I --> I1["anyhow"]

    style B1 fill:#ace,stroke:#333,stroke-width:2px
    style C1 fill:#ace,stroke:#333,stroke-width:2px
    style D1 fill:#ace,stroke:#333,stroke-width:2px
    style E1 fill:#ace,stroke:#333,stroke-width:2px
    style F1 fill:#ace,stroke:#333,stroke-width:2px
    style F2 fill:#ace,stroke:#333,stroke-width:2px
    style G1 fill:#ace,stroke:#333,stroke-width:2px
    style G2 fill:#ace,stroke:#333,stroke-width:2px
    style G3 fill:#ace,stroke:#333,stroke-width:2px
    style G4 fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [Cargo.toml:50-67]()

## Basic Usage Examples

`knife` offers both a command-line interface (CLI) and an interactive Terminal User Interface (TUI).

### Command-Line Interface (CLI)

The CLI provides various subcommands for specific analysis tasks.

*   **General Triage**: Running `knife` with just a file path provides a comprehensive triage report, including verdict, hashes, sections, mitigations, capabilities, IOCs, artifacts, and entry point disassembly [README.md:119]().

    ```bash
    knife <FILE>
    ```

*   **Security Mitigations**: To check exploit mitigations present in a binary:

    ```bash
    knife sec <FILE>
    ```
    Example output from `README.md`:
    ```text
    $ knife sec 7z.dll
      [-] stack cookies (/GS)  disabled   no __security_cookie in the load config
          linear stack overflows reach the saved return address unchecked
      [-] CFG                  disabled   GUARD_CF clear
      WEAK   exposure score 7 · 3 of 6 mitigations missing or weakened
    ```
    [README.md:30-35]()

*   **Audit for Vulnerabilities**: To audit for potentially exploitable call sites:

    ```bash
    knife audit <FILE>
    ```
    Example output from `README.md`:
    ```text
    $ knife audit 7z.dll
      § AUDIT (145 FINDINGS)
      [-] copy-underflow   memcpy  sub_1000a6b4     @ 0x1000a72a
          copy length computed by subtraction (integer underflow to a huge size?)
    ```
    [README.md:36-40]()

*   **Cross-References**: To find references to a specific target (function, import, address) or strings:

    ```bash
    knife xrefs <FILE> <TARGET>
    knife xrefs <FILE> --str <TEXT>
    ```
    [README.md:123-124]()

*   **Naming and Annotations**: `knife` allows persistent naming and annotation of addresses, which are saved to a SHA-256-keyed database [README.md:106-108]().

    ```bash
    knife name <FILE> <ADDR> <NAME>
    knife note <FILE> <ADDR> <TEXT>
    ```
    [README.md:130-131]()

### Terminal User Interface (TUI)

The TUI provides an interactive, debugger-style workspace.

*   **Open TUI with a file**:

    ```bash
    knife tui <FILE>
    ```
    This opens a workspace with a function list, listing, and cross-references [README.md:70]().

*   **Open TUI file explorer**: Running `knife` without a file, or `knife tui` without a file, opens a file explorer [README.md:72-75]().

    ```bash
    knife
    # or
    knife tui
    ```

*   **Basic TUI Navigation**:
    *   `?`: Shows help [README.md:77]().
    *   `:`: Opens command mode [README.md:77]().
    *   `↵` (Enter): Opens a function, follows a call, or jumps to an xref [README.md:80]().
    *   `⌫` (Backspace): Navigates back [README.md:81]().
    *   `Tab` / `Shift+Tab`: Focuses the next/previous pane [README.md:82]().
    *   `g`: Go to a symbol, static VA (`va:0x..`), or file offset (`off:0x..`) [README.md:85]().
    *   `d` / `f`: Switches between pseudocode and spatial CFG views [README.md:88]().

*   **TUI Commands (from command mode `:`):**
    *   `:split`: Clones the listing into a second column [README.md:93]().
    *   `:compare FUNC`: Pins a function to the second column [README.md:93]().
    *   `:reload`: Re-reads the target from disk in the background [README.md:96]().
    *   `:xrefs`, `:callers`, `:callees`, `:imports`, `:exports`, `:strings`, `:sections`, `:bookmarks`, `:history`: Open filterable catalogs [README.md:98-99]().

Sources:
- [README.md:29-40]()
- [README.md:70-109]()
- [README.md:119-131]()

---

# Page: Release History and Roadmap

# Release History and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/case-study-eqnedt32.md](docs/case-study-eqnedt32.md)
- [docs/terminal-workstation-plan.md](docs/terminal-workstation-plan.md)
- [src/mcp.rs](src/mcp.rs)
- [src/tui/explorer.rs](src/tui/explorer.rs)

</details>



This page details the release history of `knife` as reflected in its `CHANGELOG.md` [CHANGELOG.md:1-435]() and outlines key feature milestones. It also references design documents located in the `docs/` directory, specifically the "Terminal-first stabilization" plan [docs/terminal-workstation-plan.md:1-44]() and the "Case study: finding CVE-2017-11882 with knife" [docs/case-study-eqnedt32.md:1-132]().

## Changelog Organization

The `CHANGELOG.md` [CHANGELOG.md:1-435]() is organized chronologically by version number, with the most recent release at the top. Each version entry provides a bulleted list of changes, including new features, improvements, and bug fixes. Significant changes often include detailed explanations of their impact, such as performance improvements or expanded analysis capabilities.

## Notable Feature Milestones

`knife` has evolved through several significant feature milestones, focusing on enhancing its analysis capabilities, user interface, and overall robustness.

### v1.8.1: Enhanced TUI and ELF Inspection

This release focused on improving the Terminal User Interface (TUI) and expanding ELF file inspection.
Key features include:
*   **ELF Structure Inspection**: The `knife headers` command and TUI now provide comprehensive inspection of ELF file headers, program headers, and section headers [CHANGELOG.md:5-8](). This includes raw values, decoded meanings, file offsets, entry sizes, and mapped addresses.
*   **TUI Navigation and Panes**: New filterable TUI catalogs for `:headers`, `:segments`, and `:section-headers` were added [CHANGELOG.md:9-13](). Pane control was made keyboard-first, allowing navigation with `Tab`/`Shift+Tab`, resizing with `+`/`-`, and maximizing with `z` [CHANGELOG.md:14-16]().
*   **README Demo Update**: The `README` demo was updated to showcase the real ELF structure and adaptive-pane workflow [CHANGELOG.md:18-19]().

Sources:
*   [CHANGELOG.md:5-19]()

### v1.8.0: Decompiler Improvements and TUI Enhancements

This version brought significant improvements to the decompiler's accuracy and introduced several TUI usability features.
Key features include:
*   **YARA Removal**: The `yara` subcommand and dependency were removed, streamlining the build and focusing triage on core capabilities [CHANGELOG.md:23-26]().
*   **Improved Pseudocode Generation**: The decompiler now more accurately represents arithmetic operations from UCRT and MSVC, significantly reducing the amount of verbatim assembly in pseudocode [CHANGELOG.md:27-48](). This includes better handling of AVX instructions, `sbb reg, reg` for branchless comparisons, `bt`/`bts`/`btr` bit tests, and various other instruction patterns.
*   **Return Value Propagation**: The decompiler now propagates return values, showing `return 0x0` instead of explicit register assignments [CHANGELOG.md:49-50]().
*   **File Explorer**: Running `knife` without arguments now opens a file explorer, allowing easy navigation and selection of binaries. Directories sort first, and PE/ELF/Mach-O/archive files are badged [CHANGELOG.md:51-56](). The `Explorer` struct [src/tui/explorer.rs:27-40]() manages the state of this file explorer, including the current directory, entries, selection, and filter. The `sniff_format` function [src/tui/explorer.rs:43-69]() identifies the binary format based on magic bytes.
*   **Split Comparison in TUI**: The TUI gained a `:split` command to clone the active listing into a second column and `:compare FUNC` to pin a function for side-by-side analysis [CHANGELOG.md:57-62]().
*   **Background Reload**: The `:reload` command allows re-reading and re-analyzing the target from disk on a background worker, preserving session state where possible [CHANGELOG.md:63-68]().
*   **Explicit Address Modes**: `:goto` now accepts explicit address modes like `off:0xOFFSET` (or `file:`) and `va:0xADDRESS` [CHANGELOG.md:69-73]().

Sources:
*   [CHANGELOG.md:23-73]()
*   [src/tui/explorer.rs:27-40]()
*   [src/tui/explorer.rs:43-69]()

### v1.7.0: PDB Support and x64 Switch Recovery

This release introduced crucial improvements for Windows binaries and x64 analysis.
Key features include:
*   **PDB Symbol Loading**: `knife` now reads PE symbols from PDB files, significantly improving symbol resolution for stripped MSVC binaries [CHANGELOG.md:80-88](). The tool verifies GUID and age to prevent mislabeling.
*   **x64 Switch Statement Recovery**: The jump-table resolution was extended to understand x64 switch statement patterns, which involve loading a 32-bit displacement and jumping through a register [CHANGELOG.md:91-100](). This dramatically increased the number of recovered tables in 64-bit binaries.
*   **Improved Pseudocode for Switches**: The decompiler now renders x64 switches as structured `switch` statements, with accurate case labels based on guarding range checks [CHANGELOG.md:101-109]().
*   **Scalar Floating Point Decompilation**: Scalar floating-point operations are now decompiled, including moves, arithmetic, and comparisons [CHANGELOG.md:111-111]().

Sources:
*   [CHANGELOG.md:80-111]()

## Design Documents

The `docs/` directory contains design documents that provide deeper insights into specific aspects of `knife`'s development and capabilities.

### Terminal-first Stabilization

The `docs/terminal-workstation-plan.md` [docs/terminal-workstation-plan.md:1-44]() outlines the strategy for `knife`'s TUI as the primary interactive surface. It emphasizes the reuse of the core analysis engine across all frontends (CLI, TUI, MCP).

#### Current Checkpoint
The document lists several achievements under the "Current checkpoint" [docs/terminal-workstation-plan.md:7-25](), many of which correspond to features in recent changelog entries:
*   Removal of GUI-specific dependencies.
*   Shared typed addresses, navigation, references, and annotations.
*   Monochrome TUI with navigation and pane controls.
*   ELF header inspection in core and CLI.
*   Reproducible terminal animations for the `README`.
*   Background `:reload` functionality.
*   Explicit `goto` address modes (`off:`, `file:`, `va:`).
*   Inspection of binaries without recovered functions.
*   Split listing functionality in the TUI.
*   File explorer for bare `knife` invocation.

#### Next Work
Future work focuses on exposing ELF headers and segments through TUI views using the shared API and improving scrollable help and CLI/MCP query parity [docs/terminal-workstation-plan.md:27-29](). The document stresses that new capabilities should be small, independently testable changes.

#### Validation
The validation section [docs/terminal-workstation-plan.md:35-44]() specifies the commands used for code formatting, linting, testing (including TUI record tests), and release builds, emphasizing the use of synthetic fixtures and deterministic terminal render tests.

Sources:
*   [docs/terminal-workstation-plan.md:1-44]()

### Case Study: Finding CVE-2017-11882 with knife

The `docs/case-study-eqnedt32.md` [docs/case-study-eqnedt32.md:1-132]() provides a detailed walkthrough of how `knife` can be used to identify CVE-2017-11882, a stack buffer overflow in `EQNEDT32.EXE`. This case study demonstrates `knife`'s practical application on a real-world, stripped 32-bit binary.

The case study follows a four-step process:
1.  **Security Mitigations**: Using `knife sec EQNEDT32.EXE` [docs/case-study-eqnedt32.md:17-27]() to assess the binary's hardening status. For `EQNEDT32.EXE`, it reveals that most mitigations (ASLR, DEP/NX, stack cookies, CFG, SafeSEH, W^X) are disabled, making it vulnerable.
2.  **Audit for Dangerous Call Sites**: Running `knife audit EQNEDT32.EXE` [docs/case-study-eqnedt32.md:37-48]() to identify potential vulnerabilities. The tool flags several `lstrcpyA` calls as stack overflows, with `FMDFontListEnum` being a prime candidate due to its name.
3.  **Confirmation with Disassembly and Pseudocode**: Using `knife dis EQNEDT32.EXE --func FMDFontListEnum` [docs/case-study-eqnedt32.md:60-68]() to inspect the assembly and `knife pseudo EQNEDT32.EXE --func FMDFontListEnum` [docs/case-study-eqnedt32.md:80-96]() for decompiled pseudocode. Both confirm an unbounded copy into a 40-byte stack buffer, leading to the overflow.

#### What Made This Work
The document highlights key aspects of `knife` that enabled this analysis [docs/case-study-eqnedt32.md:108-122]():
*   **Coverage**: `knife` recovers code from PE structures even in stripped binaries, ensuring the vulnerable function is analyzed.
*   **Argument Provenance**: The tool traces argument provenance across the 32-bit ABI, identifying the source (attacker-controlled data) and destination (stack buffer) of the copy.
*   **Honest Ranking**: `audit` provides patterns and ranks findings, allowing a researcher to confirm the vulnerability with detailed disassembly.

Sources:
*   [docs/case-study-eqnedt32.md:1-132]()

## Roadmap

The roadmap for `knife` is implicitly guided by the "Next work" section in `docs/terminal-workstation-plan.md` [docs/terminal-workstation-plan.md:27-29]() and the continuous evolution reflected in the `CHANGELOG.md` [CHANGELOG.md:1-435]().

### Short-term Goals
*   **Expose ELF headers and segments through TUI views**: This involves integrating the detailed ELF structure inspection (already available in the core and CLI) into the TUI, providing a visual and interactive way to explore these components.
*   **Improve scrollable help and CLI/MCP query parity**: Enhancing the help system within the TUI and ensuring that all functionalities available via the CLI and MCP server are consistently exposed and documented. The `src/mcp.rs` [src/mcp.rs:27-55]() file already contains detailed `INSTRUCTIONS` for MCP clients, which could serve as a basis for improved help.

### Long-term Vision
The project aims for small, independently testable changes, avoiding large architectural rewrites [docs/terminal-workstation-plan.md:31-32](). The focus remains on stabilizing the existing features, particularly the decompiler and inferred-type views, which are currently experimental [docs/terminal-workstation-plan.md:30-30](). The `MCP` server [src/mcp.rs:1-14]() is a key component for programmatic interaction, and its `PROTOCOL` version [src/mcp.rs:21-21]() indicates ongoing development and potential for new tools and capabilities.

### Diagram: MCP Server Interaction Flow

```mermaid
graph TD
    A[Client] -->|JSON-RPC Request| B(MCP Server `src/mcp.rs::run`)
    B --> C{Parse Request `serde_json::from_str`}
    C -->|Invalid JSON/Frame| D[Parse Error `parse_error`]
    C -->|Valid Request| E{Handle Method `match method`}
    E -->|initialize| F[Initialize `initialize`]
    E -->|ping| G[Ping]
    E -->|tools/list| H[List Tools `tool_list`]
    E -->|tools/call| I[Call Tool `call_tool`]
    I --> J{Session Management `srv.cache`}
    J --> K[Analysis Engine `crate::analysis::engine`]
    K --> L[Tool Execution `crate::tools`]
    L --> M{Result/Error}
    M -->|Ok| N[OK Response `ok`]
    M -->|Err| O[Error Response `err`]
    E -->|Unknown Method| P[Method Not Found Error `err`]
    B -->|Panic| Q[Panic Handler `catch_unwind`]
    Q --> O
    N -->|JSON-RPC Response| R[Write to stdout `out.write_all`]
    O --> R
    P --> R
    D --> R
```
Sources:
*   [src/mcp.rs:1-14]()
*   [src/mcp.rs:21-21]()
*   [src/mcp.rs:93-144]()

### Diagram: File Explorer State Transitions

```mermaid
stateDiagram
    direction LR
    [*] --> Initialized: `Explorer::new`
    Initialized --> Browsing: `refresh`
    Browsing --> Filtering: Key '/' pressed
    Filtering --> Browsing: Enter/Escape
    Browsing --> Browsing: Arrow keys `step`
    Browsing --> Browsing: `refresh` (e.g., directory change)
    Browsing --> Browsing: `ascend` (go to parent directory)
    Browsing --> ChosenFile: Enter on file `activate`
    Browsing --> Browsing: Enter on directory `activate`
    ChosenFile --> [*]: File handed to workspace
    Browsing --> [*]: Quit `quit`
    Filtering --> Filtering: Typing filter text
```
Sources:
*   [src/tui/explorer.rs:84-99]()
*   [src/tui/explorer.rs:101-139]()
*   [src/tui/explorer.rs:166-172]()
*   [src/tui/explorer.rs:175-196]()
*   [src/tui/explorer.rs:198-198]()

---

# Page: Binary Format Layer

# Binary Format Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/mod.rs](src/formats/mod.rs)
- [src/model.rs](src/model.rs)

</details>



This page provides a high-level overview of how `knife` parses raw binary files into a neutral `Binary` model, which is then used by the analysis engine. It covers the initial detection of file formats, the parsing process, and the subsequent extraction of format-agnostic information. Detailed explanations for specific file formats and symbol handling are delegated to child pages.

## Parsing Raw Files into the Neutral Binary Model

The `knife` tool begins its analysis by taking a raw byte array of a binary file and identifying its format. This is handled by the `detect` function in `src/formats/mod.rs` [src/formats/mod.rs:18-25](), which uses the `goblin` crate to determine if the file is a PE, ELF, Mach-O, or Archive format. Once detected, the `analyze` function [src/formats/mod.rs:28-39]() orchestrates the parsing process, converting the format-specific structures into `knife`'s internal, format-neutral `Binary` model [src/model.rs:175-208]().

A crucial aspect of this process is robustness against malformed or hostile input. The `catch_parse` function [src/formats/mod.rs:41-55]() wraps the `goblin` parsing calls in a `catch_unwind` block to prevent panics from crashing the entire `knife` process. This ensures that even severely corrupted binaries can be handled gracefully, returning an error instead of terminating the application.

The `Binary` model [src/model.rs:175-208]() is a central data structure that encapsulates all relevant information about a binary, regardless of its original format. This includes basic metadata like file path, size, format, and architecture, as well as more detailed information such as sections [src/model.rs:63-88](), imports [src/model.rs:90-101](), exports, and symbols [src/model.rs:117-123](). It also calculates the overall entropy of the binary and detects any appended overlays [src/formats/mod.rs:67-95](), which can be indicative of packers or bundled payloads.

```mermaid
graph TD
    A["Raw Binary File (bytes)"] --> B{{"src/formats::detect()"}};
    B --> C{"goblin::Object::parse()"};
    C -- "Ok(Object::PE)" --> D["src/formats::pe::build()"];
    C -- "Ok(Object::Elf)" --> E["src/formats::elf::build()"];
    C -- "Ok(Object::Mach)" --> F["src/formats::macho::build()"];
    C -- "Ok(Object::Archive)" --> G["src/formats::list_archive()"];
    C -- "Err / Other" --> H["Error: Malformed / Unrecognized"];

    D --> I["src/model::Binary"];
    E --> I;
    F --> I;
    G --> J["Vec<(String, u64)>"];

    I --> K["src/formats::detect_overlay()"];
    K --> L["src/analysis::entropy::entropy()"];
    L --> I;

    subgraph "Error Handling"
        C -- "Panic" --> M["src/formats::catch_parse()"];
        M --> H;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#fcc,stroke:#333,stroke-width:2px
```
Title: Binary Format Parsing Flow
Sources:
- [src/formats/mod.rs:1-121]()
- [src/model.rs:1-208]()

## Format-Specific Parsers

The `knife` codebase includes dedicated modules for parsing the specifics of each supported binary format: PE (Portable Executable), ELF (Executable and Linkable Format), and Mach-O. These modules are responsible for extracting format-specific headers, sections, imports, exports, and other metadata, and then mapping this information to the generic `Binary` model.

For details on how PE, ELF, and Mach-O files are parsed, including header structures, import/export tables, and load commands, see [PE, ELF and Mach-O Parsers](#2.1). This child page will also cover the use of fixture-based synthetic binaries for testing and development.

Sources:
- [src/formats/mod.rs:4-10]()
- [src/formats/mod.rs:58-61]()

## Symbols and Demangling

Beyond the structural parsing of binary formats, `knife` also focuses on extracting and resolving symbolic information. This includes identifying functions, exports, and imports, and handling the complexities of symbol demangling for languages like C++ and Rust. The `Binary` model includes a `symbols` field [src/model.rs:192-192]() which stores `Symbol` structs [src/model.rs:117-123](), each containing an address, name, and kind (`Func`, `Export`, `Import`, `Thunk`) [src/model.rs:104-114]().

For a deep dive into how `knife` handles PDB symbol loading, symbol name resolution, C++/MSVC/Rust demangling, and the resolution of thunks and PLT entries, see [Symbols, PDB and Demangling](#2.2).

Sources:
- [src/model.rs:104-123]()
- [src/formats/mod.rs:9]()

## Hardening Facts

The `Binary` model also collects `HardeningFacts` [src/model.rs:142-172]() which are raw, format-specific indicators related to security mitigations. These facts are gathered directly from the binary's headers and metadata, such as DLL characteristics and load configuration for PE files, or `PT_GNU_STACK` and `GNU_RELRO` for ELF files. This approach ensures that the format modules only report what is explicitly stated in the binary, leaving the interpretation and assessment of exploitability to the `analysis::hardening` module.

```mermaid
graph TD
    A["Raw Binary File"] --> B{"src/formats::analyze()"};
    B --> C["src/model::Binary"];

    subgraph "Format-Specific Parsing"
        C1["PE Parser (src/formats/pe.rs)"] --> C;
        C2["ELF Parser (src/formats/elf.rs)"] --> C;
        C3["Mach-O Parser (src/formats/macho.rs)"] --> C;
    end

    subgraph "Data Extraction"
        C --> D["Sections (src/model::Section)"];
        C --> E["Imports (src/model::ImportedLib)"];
        C --> F["Exports (Vec<String>)"];
        C --> G["Symbols (src/model::Symbol)"];
        C --> H["HardeningFacts (src/model::HardeningFacts)"];
        C --> I["Func Hints (Vec<u64>)"];
        C --> J["Overlay Detection"];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
```
Title: Binary Model Population
Sources:
- [src/model.rs:1-208]()
- [src/formats/mod.rs:28-39]()

---

# Page: PE, ELF and Mach-O Parsers

# PE, ELF and Mach-O Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/MCP.md](docs/MCP.md)
- [src/analysis/thunks.rs](src/analysis/thunks.rs)
- [src/api/listing.rs](src/api/listing.rs)
- [src/formats/elf.rs](src/formats/elf.rs)
- [src/formats/elf_headers.rs](src/formats/elf_headers.rs)
- [src/formats/fixture.rs](src/formats/fixture.rs)
- [src/formats/macho.rs](src/formats/macho.rs)
- [src/formats/pe.rs](src/formats/pe.rs)
- [src/robustness.rs](src/robustness.rs)

</details>



This page details the format-specific parsing logic within `knife` for Portable Executable (PE), Executable and Linkable Format (ELF), and Mach-O binaries. It covers how `knife` extracts essential information such as headers, sections, imports, and exports, and how it constructs a neutral `Binary` model from these diverse formats. The page also touches upon the use of fixture-based synthetic binaries for robust testing of these parsers.

## PE Parser

The PE parser is responsible for interpreting the structure of Windows executables and DLLs. It uses the `goblin` crate to handle the low-level parsing of PE files.

### Key Structures and Data Flow

The `build` function in [src/formats/pe.rs:30-174]() is the primary entry point for parsing a PE file. It takes the raw bytes of the file and a `goblin::pe::PE` object, then constructs a `crate::model::Binary` representation.

1.  **Architecture Detection**: The `Arch` is determined from the `coff_header.machine` field [src/formats/pe.rs:31-36]().
2.  **Sections**: PE sections are iterated, and their names, virtual addresses, sizes, file offsets, and characteristics (read, write, execute permissions) are extracted to create `crate::model::Section` objects [src/formats/pe.rs:39-57]().
3.  **Imports**: Imports are grouped by DLL. The `resolve_name` function [src/formats/pe.rs:19-27]() is crucial here, as it attempts to resolve ordinal imports (e.g., "ORDINAL N") to their actual API names using an embedded native-API table, especially for kernel binaries. This ensures that analysis tools see meaningful API names instead of generic ordinals [src/formats/pe.rs:60-91]().
4.  **Exports**: Exported functions are extracted directly from the PE export directory [src/formats/pe.rs:93-97]().
5.  **Symbols**: The parser generates `crate::model::Symbol` entries for both exports and import address table (IAT) slots. For imports, the address recorded is the IAT slot RVA, as this is the address through which code calls the imported function [src/formats/pe.rs:101-122]().
6.  **PDB Information**: The parser attempts to load symbols from an associated PDB file if the PE file references one and it's available. This is handled by `crate::formats::pdbsym::load` [src/formats/pe.rs:140-144]().
7.  **Hardening Facts**: Various mitigation facts like ASLR, DEP, and Control Flow Guard (CFG) are extracted from the PE header's `dll_characteristics` and the load configuration directory [src/formats/pe.rs:170-174]().

### PE Parsing Data Flow

```mermaid
graph TD
    A[Raw PE Bytes] --> B{goblin::pe::PE};
    B --> C{build(path, bytes, pe)};
    C --> D[Arch Detection];
    C --> E[Section Parsing];
    C --> F[Import Parsing];
    F --> F1{resolve_name};
    C --> G[Export Parsing];
    C --> H[Symbol Generation];
    C --> I[PDB Symbol Loading];
    C --> J[Hardening Facts Extraction];
    D & E & F & G & H & I & J --> K[crate::model::Binary];
    K --> L[Analysis Engine];
```
Sources:
- [src/formats/pe.rs:19-174]()
- [src/formats/pe.rs:30-174]()
- [src/formats/pe.rs:31-36]()
- [src/formats/pe.rs:39-57]()
- [src/formats/pe.rs:60-91]()
- [src/formats/pe.rs:93-97]()
- [src/formats/pe.rs:101-122]()
- [src/formats/pe.rs:140-144]()
- [src/formats/pe.rs:170-174]()

## ELF Parser

The ELF parser handles Linux and other Unix-like executables and shared libraries. Similar to the PE parser, it leverages the `goblin` crate.

### Key Structures and Data Flow

The `build` function in [src/formats/elf.rs:19-186]() is the main function for processing ELF files.

1.  **Architecture Detection**: The `Arch` is determined from the `e_machine` field in the ELF header [src/formats/elf.rs:20-27]().
2.  **Sections**: Section headers are processed to create `crate::model::Section` objects, including handling `SHT_NOBITS` sections (like `.bss`) which occupy memory but have no file data [src/formats/elf.rs:30-53]().
3.  **Imports and Exports**: Dynamic symbols are analyzed to identify imports (undefined dynamic symbols) and exports (defined global dynamic symbols). Imports are grouped under a synthetic "(dynamic symbols)" library [src/formats/elf.rs:56-85]().
4.  **Symbols**: Defined function symbols (`STT_FUNC`) from both `.symtab` and `.dynsym` are collected. Additionally, import slots (PLT/GOT relocations) are identified and added as `SymKind::Import` symbols, allowing `knife` to resolve calls to imported functions [src/formats/elf.rs:88-135]().
5.  **Stripped Status**: The presence of the `SHT_SYMTAB` section determines if the binary is stripped [src/formats/elf.rs:137]().
6.  **Hardening Facts**: Mitigation facts like `PT_GNU_STACK` (executable stack), `PT_GNU_RELRO`, `DF_BIND_NOW` (full RELRO), and `__stack_chk` symbols (stack canary) are extracted from program headers and dynamic sections [src/formats/elf.rs:139-184]().

### ELF Header Inspection

The `src/formats/elf_headers.rs` module provides a lossless inspection of ELF headers, independent of the main function recovery. This is useful for detailed examination of the ELF file's raw structure.

-   `inspect(bytes: &[u8]) -> Result<ElfHeaders>`: Parses the ELF file to extract header, program header, and section header information into an `ElfHeaders` struct [src/formats/elf_headers.rs:117-123]().
-   `layout(bytes: &[u8]) -> Result<ElfLayout>`: Describes the byte provenance of decoded ELF structures, indicating their exact file offsets and sizes [src/formats/elf_headers.rs:129-131]().
-   `inspect_with_layout(bytes: &[u8]) -> Result<(ElfHeaders, ElfLayout)>`: Combines both value decoding and byte provenance in a single pass [src/formats/elf_headers.rs:134-137]().

These functions are particularly useful for tools like `knife mcp` which can expose this detailed ELF structure information [docs/MCP.md:103]().

### ELF Parsing Data Flow

```mermaid
graph TD
    A[Raw ELF Bytes] --> B{goblin::elf::Elf};
    B --> C{build(path, bytes, elf)};
    C --> D[Arch Detection];
    C --> E[Section Parsing];
    C --> F[Import/Export Parsing];
    C --> G[Symbol Generation];
    C --> H[Stripped Status];
    C --> I[Hardening Facts Extraction];
    D & E & F & G & H & I --> J[crate::model::Binary];
    J --> K[Analysis Engine];
```
Sources:
- [src/formats/elf.rs:19-186]()
- [src/formats/elf.rs:20-27]()
- [src/formats/elf.rs:30-53]()
- [src/formats/elf.rs:56-85]()
- [src/formats/elf.rs:88-135]()
- [src/formats/elf.rs:137]()
- [src/formats/elf.rs:139-184]()
- [src/formats/elf_headers.rs:117-123]()
- [src/formats/elf_headers.rs:129-131]()
- [src/formats/elf_headers.rs:134-137]()
- [docs/MCP.md:103]()

## Mach-O Parser

The Mach-O parser handles macOS and iOS executables. It also uses the `goblin` crate.

### Key Structures and Data Flow

The `build` function in [src/formats/macho.rs:28-70]() is the entry point for Mach-O parsing. It handles universal (fat) binaries by selecting the first usable architecture slice and noting other available architectures [src/formats/macho.rs:30-67](). The actual parsing of a single Mach-O image is done by `build_one` [src/formats/macho.rs:73-191]().

1.  **Architecture Detection**: The `Arch` is determined from the `cputype` field in the Mach-O header [src/formats/macho.rs:17-25]().
2.  **Sections**: Segments and their sections are iterated to create `crate::model::Section` objects, including their virtual addresses, sizes, file offsets, and permissions [src/formats/macho.rs:78-98]().
3.  **Imports**: Imports are extracted from the Mach-O image and grouped into a synthetic "(dyld imports)" library [src/formats/macho.rs:103-114]().
4.  **Exports**: Exported symbols are collected from the Mach-O export information [src/formats/macho.rs:116-119]().
5.  **Symbols**: Defined symbols with valid addresses and section associations are extracted from the Mach-O symbol table. Undefined symbols or those without addresses are ignored [src/formats/macho.rs:152-170]().
6.  **Hardening Facts**: Mitigation facts like code signatures, `__RESTRICT` segments, and stack canary (`stack_chk`) are extracted from load commands, segments, and imported functions [src/formats/macho.rs:124-138]().

### Mach-O Parsing Data Flow

```mermaid
graph TD
    A[Raw Mach-O Bytes] --> B{goblin::mach::Mach};
    B --> C{build(path, bytes, mach)};
    C --> C1{Handle Fat Binary};
    C1 --> D{build_one(path, bytes, macho)};
    D --> E[Arch Detection];
    D --> F[Section Parsing];
    D --> G[Import Parsing];
    D --> H[Export Parsing];
    D --> I[Symbol Generation];
    D --> J[Hardening Facts Extraction];
    E & F & G & H & I & J --> K[crate::model::Binary];
    K --> L[Analysis Engine];
```
Sources:
- [src/formats/macho.rs:17-25]()
- [src/formats/macho.rs:28-70]()
- [src/formats/macho.rs:30-67]()
- [src/formats/macho.rs:73-191]()
- [src/formats/macho.rs:78-98]()
- [src/formats/macho.rs:103-114]()
- [src/formats/macho.rs:116-119]()
- [src/formats/macho.rs:124-138]()
- [src/formats/macho.rs:152-170]()

## Thunk Resolution

After the initial parsing, `knife` performs thunk resolution to identify and name forwarding stubs that call imported functions. This is crucial for accurate call graph analysis and symbol naming. The `thunks::resolve` function [src/analysis/thunks.rs:31-63]() scans executable sections for known opcode patterns.

-   **x86/AMD64**: Looks for `jmp [mem]` patterns (`ff 25 ...`) and resolves the target memory address to a known import slot [src/analysis/thunks.rs:79-126]().
-   **AArch64**: Identifies three-instruction sequences (`adrp`, `ldr`, `br`) that load and jump to an address from a GOT slot [src/analysis/thunks.rs:140-179]().

This process ensures that calls to `strcpy@plt` or similar stubs are correctly resolved to `strcpy`, improving the readability and accuracy of the analysis.

Sources:
- [src/analysis/thunks.rs:31-63]()
- [src/analysis/thunks.rs:79-126]()
- [src/analysis/thunks.rs:140-179]()

## Fixture-Based Synthetic Binaries

To ensure the robustness and correctness of the parsers, `knife` uses synthetic binaries generated programmatically. The `src/formats/fixture.rs` module contains functions to create small, but realistic, PE, ELF, and Mach-O binaries.

For example, `elf_with_plt_call()` [src/formats/fixture.rs:37-131]() generates a 64-bit x86 ELF executable that calls `strcpy` through a PLT stub. This fixture includes:
-   ELF header [src/formats/fixture.rs:41-57]()
-   Program headers (PT_LOAD, PT_DYNAMIC, PT_GNU_STACK) [src/formats/fixture.rs:62-64]()
-   Dynamic string and symbol tables (`.dynstr`, `.dynsym`) [src/formats/fixture.rs:67-75]()
-   PLT relocation (`.rela.plt`) to bind the GOT slot to `strcpy` [src/formats/fixture.rs:77-80]()
-   Dynamic section (`.dynamic`) entries [src/formats/fixture.rs:82-96]()
-   PLT stub (`.plt`) with `jmp qword ptr [rip + disp]` [src/formats/fixture.rs:98-104]()
-   Text section (`.text`) with a call to the PLT stub and a return [src/formats/fixture.rs:106-111]()
-   Section headers (`.shstrtab`) [src/formats/fixture.rs:114-128]()

These synthetic binaries are critical for testing the entire parsing and analysis pipeline, especially for complex interactions like dynamic linking and thunk resolution, ensuring that `knife` behaves consistently across different platforms and inputs [src/formats/fixture.rs:1-10](). The `robustness` module [src/robustness.rs:1-13]() further uses these fixtures and other generated inputs to ensure the parsers never panic, even on malformed or hostile files.

Sources:
- [src/formats/fixture.rs:1-10]()
- [src/formats/fixture.rs:37-131]()
- [src/formats/fixture.rs:41-57]()
- [src/formats/fixture.rs:62-64]()
- [src/formats/fixture.rs:67-75]()
- [src/formats/fixture.rs:77-80]()
- [src/formats/fixture.rs:82-96]()
- [src/formats/fixture.rs:98-104]()
- [src/formats/fixture.rs:106-111]()
- [src/formats/fixture.rs:114-128]()
- [src/robustness.rs:1-13]()

---

# Page: Symbols, PDB and Demangling

# Symbols, PDB and Demangling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/demangle.rs](src/analysis/demangle.rs)
- [src/analysis/thunks.rs](src/analysis/thunks.rs)
- [src/formats/fixture.rs](src/formats/fixture.rs)
- [src/formats/pdbsym.rs](src/formats/pdbsym.rs)
- [src/robustness.rs](src/robustness.rs)

</details>



This page details how `knife` handles symbol information, including loading symbols from Program Database (PDB) files, resolving symbol names, demangling C++, MSVC, and Rust symbols, and identifying thunks and Procedure Linkage Table (PLT) entries. Accurate symbol information is crucial for providing meaningful analysis and human-readable output.

## PDB Symbol Loading and Overrides

For Windows binaries, `knife` can load symbols from PDB files. This is particularly important for stripped executables, which often lack internal symbol tables. A PDB file contains rich debugging information, including function names, types, and line numbers. `knife` specifically focuses on extracting function names to improve the readability of analysis results [src/formats/pdbsym.rs:1-13]().

The `Pdb` enum [src/formats/pdbsym.rs:27-39]() describes the outcome of attempting to load PDB symbols:
*   `NotReferenced`: The image does not reference a PDB.
*   `Missing`: A PDB was referenced but not found.
*   `Mismatch`: A PDB was found but belongs to a different build (GUID or age mismatch).
*   `Loaded`: Symbols were successfully loaded from the PDB.
*   `Failed`: The PDB was found but could not be read.

A critical aspect of PDB loading is ensuring the PDB matches the binary it's being applied to. `knife` checks the GUID and age embedded in the executable's debug directory against the PDB's information [src/formats/pdbsym.rs:14-19](). A mismatch will result in the PDB being rejected to prevent incorrect symbol application [src/formats/pdbsym.rs:160-162]().

### PDB Search Paths and Overrides

`knife` searches for PDBs in a specific order:
1.  An explicit path provided by the user (e.g., via a command-line flag).
2.  The directory where the binary is located.
3.  The PDB file name itself, without a path.

The `set_override` function [src/formats/pdbsym.rs:66-68]() allows specifying an explicit PDB path, which takes precedence over other search locations. This override is stored in a global `OVERRIDE` mutex [src/formats/pdbsym.rs:63-63]() to be accessible during the `formats::analyze` call, which is invoked from various parts of the codebase [src/formats/pdbsym.rs:58-62]().

The `load` function [src/formats/pdbsym.rs:105-136]() orchestrates the PDB loading process. It takes the binary path, the `Wanted` PDB information (GUID, age, name) from the executable, and an optional explicit path. It iterates through candidate paths using `candidates` [src/formats/pdbsym.rs:84-97]() and attempts to `read` the PDB [src/formats/pdbsym.rs:139-162]().

```mermaid
graph TD
    A[Start PDB Loading] --> B{Is explicit PDB path provided?};
    B -- Yes --> C[Use explicit path];
    B -- No --> D[Get PDB name from binary's debug directory];
    D --> E[Search in binary's directory];
    E --> F[Search using PDB name only];
    C --> G[Attempt to open PDB file];
    F --> G;
    G -- Success --> H{Read PDB header and info};
    H -- Success --> I{Check GUID and Age match?};
    I -- Yes --> J[Extract symbols];
    I -- No --> K[PDB Mismatch];
    J --> L[Return Loaded PDB with symbols];
    K --> L;
    G -- Failure --> M[PDB Failed to Open/Read];
    M --> L;
    A --> N[No PDB referenced by binary];
    N --> L[Return NotReferenced PDB];
    L --> O[End PDB Loading];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: PDB Loading Workflow**
Sources: [src/formats/pdbsym.rs:105-136](), [src/formats/pdbsym.rs:84-97](), [src/formats/pdbsym.rs:139-162]()

Sources: [src/formats/pdbsym.rs:1-19](), [src/formats/pdbsym.rs:27-39](), [src/formats/pdbsym.rs:58-62](), [src/formats/pdbsym.rs:63-63](), [src/formats/pdbsym.rs:66-68](), [src/formats/pdbsym.rs:84-97](), [src/formats/pdbsym.rs:105-136](), [src/formats/pdbsym.rs:139-162](), [src/formats/pdbsym.rs:160-162]()

## Symbol Name Resolution and Demangling

`knife` employs demangling techniques to convert compiler-generated mangled names into human-readable forms. This is handled by the `display_name` function [src/analysis/demangle.rs:5-34]().

The demangling process supports:
*   **MSVC C++**: Identified by names starting with `?` [src/analysis/demangle.rs:13-14](). Uses `msvc_demangler::demangle`.
*   **Rust**: Identified by `rustc_demangle::try_demangle` [src/analysis/demangle.rs:16-18]().
*   **Itanium C++**: Handled by `cpp_demangle::Symbol::new` [src/analysis/demangle.rs:19-26]().

The `display_name` function includes robustness checks to prevent crashes from malformed or excessively long symbol names [src/analysis/demangle.rs:6-9](), [src/analysis/demangle.rs:31-31](). It uses `std::panic::catch_unwind` to gracefully handle potential panics during demangling [src/analysis/demangle.rs:12-28]().

```mermaid
graph TD
    A[Mangled Symbol String] --> B{Starts with '?'?};
    B -- Yes --> C[MSVC Demangler];
    B -- No --> D{Is it a Rust mangled name?};
    D -- Yes --> E[Rust Demangler];
    D -- No --> F[Itanium C++ Demangler];
    C --> G[Demangled Name];
    E --> G;
    F --> G;
    G --> H[Return Demangled Name or Original if failed];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Symbol Demangling Process**
Sources: [src/analysis/demangle.rs:5-34]()

Sources: [src/analysis/demangle.rs:5-34](), [src/analysis/demangle.rs:6-9](), [src/analysis/demangle.rs:12-28](), [src/analysis/demangle.rs:13-14](), [src/analysis/demangle.rs:16-18](), [src/analysis/demangle.rs:19-26](), [src/analysis/demangle.rs:31-31]()

## Thunk and PLT Resolution

Imported functions are not called directly in binaries; instead, they are routed through intermediary stubs known as thunks or Procedure Linkage Table (PLT) entries. `knife` identifies these stubs and resolves them to their corresponding import names, making the call graph more understandable [src/analysis/thunks.rs:1-9]().

The `resolve` function [src/analysis/thunks.rs:31-64]() scans executable sections for these stub patterns. It takes the `Binary` model, raw bytes, and the image base as input.

### x86/AMD64 Thunks

On x86/AMD64 architectures, thunks typically follow a `jmp [slot]` pattern. This is a 6-byte instruction (`ff 25` followed by a 4-byte displacement) [src/analysis/thunks.rs:79-86](). The displacement is RIP-relative on x86-64 and absolute on x86 [src/analysis/thunks.rs:92-96]().

The `scan_x86` function [src/analysis/thunks.rs:69-127]() iterates through the executable section bytes, looking for this specific opcode sequence. Once a `jmp [slot]` is found, the target `slot` address is calculated. If this `slot` corresponds to a known import address (from the `slots` map), a `SymKind::Thunk` symbol is created [src/analysis/thunks.rs:98-124](). The scanner also accounts for optional prefixes like `bnd`, REX, and `endbr` guards to correctly identify the start of the thunk [src/analysis/thunks.rs:105-115]().

### AArch64 Thunks

AArch64 thunks are more complex, typically involving a three-instruction sequence to load the target address from a GOT slot: `adrp xN, page; ldr xM, [xN, #lo]; br xM` [src/analysis/thunks.rs:129-133]().

The `scan_aarch64` function [src/analysis/thunks.rs:134-181]() searches for this specific instruction pattern. It extracts the page and offset information from the `adrp` and `ldr` instructions to calculate the effective `slot` address [src/analysis/thunks.rs:156-159](). Similar to x86, if the calculated `slot` matches a known import, a `SymKind::Thunk` symbol is generated [src/analysis/thunks.rs:161-177](). An optional `bti c` guard instruction at the beginning of the stub is also handled [src/analysis/thunks.rs:166-170]().

```mermaid
graph TD
    A[Binary Sections] --> B{Iterate executable sections};
    B --> C{Check Architecture};
    C -- x86/AMD64 --> D[scan_x86];
    C -- AArch64 --> E[scan_aarch64];

    D --> F{Look for 'jmp [slot]' pattern};
    F -- Found --> G[Calculate target slot address];
    G --> H{Is slot a known import?};
    H -- Yes --> I[Create SymKind::Thunk symbol];
    H -- No --> J[Continue scan];
    I --> K[Add to Thunk Symbols];

    E --> L{Look for 'adrp; ldr; br' pattern};
    L -- Found --> M[Calculate target slot address];
    M --> N{Is slot a known import?};
    N -- Yes --> O[Create SymKind::Thunk symbol];
    N -- No --> P[Continue scan];
    O --> K;

    K --> Q[Return all Thunk Symbols];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Thunk and PLT Resolution Workflow**
Sources: [src/analysis/thunks.rs:31-64](), [src/analysis/thunks.rs:69-127](), [src/analysis/thunks.rs:134-181]()

Sources: [src/analysis/thunks.rs:1-9](), [src/analysis/thunks.rs:31-64](), [src/analysis/thunks.rs:69-127](), [src/analysis/thunks.rs:79-86](), [src/analysis/thunks.rs:92-96](), [src/analysis/thunks.rs:98-124](), [src/analysis/thunks.rs:105-115](), [src/analysis/thunks.rs:129-133](), [src/analysis/thunks.rs:134-181](), [src/analysis/thunks.rs:156-159](), [src/analysis/thunks.rs:161-177](), [src/analysis/thunks.rs:166-170]()

---

# Page: Analysis Engine

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/cache.rs](src/analysis/cache.rs)
- [src/analysis/engine.rs](src/analysis/engine.rs)
- [src/analysis/graphs.rs](src/analysis/graphs.rs)
- [src/analysis/mod.rs](src/analysis/mod.rs)

</details>



The **Analysis Engine** is the central component in `src/analysis` responsible for transforming parsed binary formats into meaningful, interactive representations of machine code. It performs recursive-descent disassembly to recover functions, basic blocks, control-flow graphs, cross-references, and sets the groundwork for advanced analyses such as decompilation and security assessments. All analysis operates in a consistent **virtual address space**, harmonizing PE (Relative Virtual Addresses with image base addition), ELF, and Mach-O addressing for coherent naming, navigation, and referencing.

This engine forms the backbone of the interactive disassembler experience, enabling efficient design-time queries, on-demand instruction formatting, and graph derivations underlying the toolkit's UI and APIs. For maintainability and performance, the engine uses caching mechanisms and supports incremental annotation over analysis data.

---

## Recursive Descent Disassembly and Function Recovery

At the heart of the analysis engine lies the recursive-descent disassembler implemented in `src/analysis/engine.rs`. It decodes instructions using the `iced_x86` crate for x86/x86-64 and an AArch64 decoder for ARM targets, organizing instructions into basic blocks. Each decoded instruction is stored efficiently with inline raw bytes (avoiding heap allocations per instruction), lazy text formatting for interactive responsiveness, and metadata about control flow and targets (calls, jumps, branches, data references).

Functions are identified as collections of basic blocks, tracking calls, incoming references, and jump tables to form a detailed, address-annotated hierarchy. A deterministic fingerprinting mechanism (`body_hash`) enables precise detection of function body changes, supporting differencing and incremental workflows.

Cross-references (`Xref`) and reverse references (`Ref`) annotate both control and data flows, providing essential navigation and analysis context.

```mermaid
flowchart TD
  subgraph Analysis Engine [src/analysis/engine.rs]
    INS[EngineInsn: Decoded Instructions]
    BB[BasicBlock: Collections of INS]
    FUNC[Function: Collections of BB, calls, jump tables]
    XREF[Xref / Ref: Cross-References]
    FUNC --> BB
    BB --> INS
    INS -.-> XREF
  end
```

Sources: [src/analysis/engine.rs:1-188]()

---

## Persistent Analysis Caching

Reanalyzing large binaries is expensive, so the engine employs a persistent **derived-analysis cache** (`src/analysis/cache.rs`) that stores reconstructible data such as functions, basic blocks, instructions, and cross-references in a compact binary format using `bincode`. The cache is keyed by the SHA-256 digest of the binary and invalidated when schema versions or user-defined names change to prevent stale analyses from causing confusion.

When loaded, the cache rebuilds fast-lookup indexes for efficient querying without full recomputation. This cache is automatically bypassed or refreshed when needed (e.g., manual invalidation or name changes).

```mermaid
flowchart LR
  Binary -->|hashed SHA-256| Cache[Derived-Analysis Cache]
  Cache -- load_or_analyze() --> Analysis[Analysis Data]
  Analysis -.-> Engine[Disassembly & Recovery]
  User->|name edits| Cache
  Cache -.->|invalidate/recompute| Engine
```

Sources: [src/analysis/cache.rs:1-191]()

---

## Graphs and Reachability

Building on disassembled data, the engine constructs *graph views* encapsulating control-flow and call relationships that enable visualization, path analysis, and reachability queries. This is implemented in `src/analysis/graphs.rs` where deterministic graphs are synthesized from the `Function` structures, their `BasicBlock`s, and call targets.

- **Control-Flow Graph (CFG):** Represents basic blocks as nodes, with edges denoting control transitions including conditional and unconditional branches.
- **Call Graph:** Represents functions as nodes and call sites as edges, optionally restricted to reachable subsets from given entry points.

The graph structures support export formats such as Graphviz DOT and JSON for integration with external tools and internal UI renderers.

```mermaid
graph LR
  subgraph CFG [Control-Flow Graph]
    BB1["BasicBlock start=addr1"]
    BB2["BasicBlock start=addr2"]
    BB3["BasicBlock start=addr3"]
    BB1 -->|true branch| BB2
    BB1 -->|false branch| BB3
  end

  subgraph CallGraph [Function Call Graph]
    FUNC1["Function addr=fn1"]
    FUNC2["Function addr=fn2"]
    FUNC3["External Import"]
    FUNC1 -->|calls| FUNC2
    FUNC2 -->|calls| FUNC3
  end
```

Sources: [src/analysis/graphs.rs:1-211]()

---

## Decompilation Pipeline

The analysis engine also encompasses a typed intermediate representation (IR) and decompilation pipeline in `src/analysis/ir.rs` (covered on the child page). This pipeline lifts machine instructions into higher-level expression and statement trees, performs dataflow analysis, type recovery, control-structure reconstruction (if/while/switch), and emits pseudocode output.

The IR phase relies on the disassembly engine's output as input for lifting and fixpoint dataflow computations, enabling precise type inference from register and stack usage patterns.

---

## Security and Program Analysis

Security-relevant triage and analysis are layered atop the disassembled and decompiled data within the `src/analysis/security` subsystem (split among modules like audit, hardening, sinks, entropy, and signatures). It leverages function boundaries, call graphs, and IR semantics to identify potential vulnerabilities, risky API usages (sinks), exploit mitigation states, and extract indicators of compromise (IOCs) like crypto signatures or suspicious strings.

Capabilities, provenance tracking (e.g., arguments' origin), and specialized audits are integrated to serve both automated triage and human audit workflows.

---

## How These Components Interrelate

The Analysis Engine forms a foundational core connecting raw binary parsing to interactive tools and higher-level features:

```mermaid
graph TD
  FormatLayer[Binary Format Parsers]
  Engine[Analysis Engine: Disassembly & Recovery]
  Cache[Persistent Analysis Cache]
  Graphs[Graph Construction & Reachability]
  IR[Decompiler & Typed IR Pipeline]
  Security[Security Analysis & Triage]
  API[API Facade Layer]
  Frontends[CLI, TUI, MCP Interfaces]

  FormatLayer --> Engine
  Engine --> Cache
  Cache --> Engine
  Engine --> Graphs
  Engine --> IR
  IR --> Security
  Graphs --> API
  IR --> API
  Security --> API
  API --> Frontends
```

This layered architecture allows Knife to offer efficient, incremental analyses with robust user experience consistency across command-line, terminal UI, and MCP JSON-RPC server front ends.

---

## Navigation to Child Pages

- For detailed mechanisms of recursive-descent disassembly, function recovery, jump tables, FLIRT-lite signature naming, and the AArch64 decoder, see **[Disassembly, Function Recovery and Caching](#3.1)**.
- For how the engine builds CFGs, call graphs, and performs reachability queries, plus graph export formats, see **[Graphs and Reachability](#3.2)**.
- For an in-depth look at the decompiler’s typed IR pipeline including lifting, dataflow, control-flow structuring, and rendering pseudocode, consult **[Decompiler (Typed IR / pseudo)](#3.3)**.
- To understand the collection of security analyses such as audit, hardening, signature detection, provenance tracking, and IOC extraction, refer to **[Security Analysis](#3.4)**.

---

# Summary

The Analysis Engine is the core workspace where raw binary data becomes a richly annotated model of machine code: functions, blocks, instructions, cross-references, and graphs. This model supports user-oriented features like graph visualization and decompilation while providing a foundation for automated security analyses. Persistent caching optimizes performance, while modular decomposition into sub-areas ensures maintainability and extensibility.

---

# Sources

- `src/analysis/engine.rs` [1-188]()
- `src/analysis/cache.rs` [1-191]()
- `src/analysis/graphs.rs` [1-211]()
- `src/analysis/mod.rs` [1-26]()

---

# Page: Disassembly, Function Recovery and Caching

# Disassembly, Function Recovery and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/aarch64.rs](src/analysis/aarch64.rs)
- [src/analysis/audit.rs](src/analysis/audit.rs)
- [src/analysis/cache.rs](src/analysis/cache.rs)
- [src/analysis/disasm.rs](src/analysis/disasm.rs)
- [src/analysis/driver.rs](src/analysis/driver.rs)
- [src/analysis/engine.rs](src/analysis/engine.rs)
- [src/analysis/flirt.rs](src/analysis/flirt.rs)
- [src/analysis/graphs.rs](src/analysis/graphs.rs)
- [src/listing.rs](src/listing.rs)

</details>



This page details the core analysis engine of `knife`, focusing on how it performs recursive-descent disassembly, recovers functions and basic blocks, identifies jump tables and cross-references, applies FLIRT-lite signatures for naming, and utilizes a `bincode` disk cache for persistence. The engine operates in virtual-address space, ensuring consistency across different binary formats.

## Recursive-Descent Disassembly

The `knife` analysis engine performs recursive-descent disassembly to identify code and data. It starts from known entry points (e.g., the binary's entry point, exported functions) and follows control flow to discover new code.

The `engine::analyze` function [src/analysis/engine.rs:1700-1700]() is the primary entry point for this process. It takes a `Binary` model, raw bytes, an analysis budget, and a `Db` (database) as input.

### Instruction Decoding

For x86/x64 architectures, `knife` leverages the `iced_x86` crate for instruction decoding. [src/analysis/disasm.rs:7-7]() For AArch64, a hand-rolled, lite decoder is used. [src/analysis/aarch64.rs:1-10]() This custom decoder focuses on essential instruction types like branches, calls, returns, and common data operations, rendering anything else as its raw word. [src/analysis/aarch64.rs:1-10]()

Each decoded instruction is represented by an `EngineInsn` struct. [src/analysis/engine.rs:24-45]() This struct stores:
*   `addr`: The virtual address of the instruction.
*   `target`: The branch/call target address, if any. [src/analysis/engine.rs:29-29]()
*   `target_name`: A resolved symbolic target (function name/import). [src/analysis/engine.rs:31-34]()
*   `raw`: The raw bytes of the instruction, stored inline to avoid heap allocations for millions of instructions. [src/analysis/engine.rs:35-38]()
*   `len`: The length of the instruction in bytes. [src/analysis/engine.rs:41-41]()
*   `flow`: The `FlowControl` type (e.g., `Call`, `ConditionalBranch`, `Return`). [src/analysis/engine.rs:44-44]()

The `EngineInsn::text` method [src/analysis/engine.rs:77-96]() is responsible for rendering the instruction into a human-readable string, using `IntelFormatter` for x86/x64 and `aarch64::text` for AArch64. [src/analysis/engine.rs:77-96]()

Sources:
*   [src/analysis/engine.rs:1-1715]()
*   [src/analysis/disasm.rs:1-134]()
*   [src/analysis/aarch64.rs:1-378]()

## Function and Basic Block Recovery

The analysis engine identifies functions and their constituent basic blocks. A `Function` struct [src/analysis/engine.rs:109-119]() contains:
*   `addr`: The entry point address of the function. [src/analysis/engine.rs:110-110]()
*   `name`: The function's name. [src/analysis/engine.rs:111-111]()
*   `blocks`: A vector of `BasicBlock`s. [src/analysis/engine.rs:112-112]()
*   `size`: The total size of the function in bytes. [src/analysis/engine.rs:113-113]()
*   `incoming`: The number of incoming cross-references. [src/analysis/engine.rs:114-114]()
*   `calls`: A list of addresses of functions called by this function. [src/analysis/engine.rs:115-115]()
*   `named`: A boolean indicating if the function has a user-defined or FLIRT-lite derived name. [src/analysis/engine.rs:116-116]()
*   `tables`: Virtual addresses of jump tables used by the function. [src/analysis/engine.rs:118-118]()

A `BasicBlock` [src/analysis/engine.rs:100-105]() represents a sequence of instructions with a single entry point and a single exit point. It stores:
*   `start`: The starting address of the block. [src/analysis/engine.rs:101-101]()
*   `end`: The ending address of the block. [src/analysis/engine.rs:102-102]()
*   `insns`: A vector of `EngineInsn`s within the block. [src/analysis/engine.rs:103-103]()
*   `succ`: A list of successor block addresses. [src/analysis/engine.rs:104-104]()

The `Function::body_hash` method [src/analysis/engine.rs:122-140]() provides a deterministic fingerprint of the function's raw instruction bytes, used for detecting changes in function bodies.

### Control Flow Graph (CFG) Construction

The `engine::analyze` function builds the Control Flow Graph (CFG) by identifying basic blocks and their successors. This involves:
1.  **Identifying branch targets**: Instructions with `FlowControl::ConditionalBranch`, `FlowControl::UnconditionalBranch`, or `FlowControl::Call` are analyzed to determine their targets. [src/analysis/engine.rs:1700-1700]()
2.  **Recursive descent**: The disassembler recursively explores new code paths from branch targets and function calls. [src/analysis/engine.rs:1700-1700]()
3.  **Basic block boundaries**: Basic blocks are delimited by branch instructions, call instructions, and the targets of branches. [src/analysis/engine.rs:1700-1700]()

The `graphs::cfg` function [src/analysis/graphs.rs:49-110]() can generate a `Graph` representation of a function's CFG, including nodes for basic blocks and edges for control flow.

### Jump Table Resolution

The engine includes logic for resolving x64 jump tables. [src/analysis/engine.rs:1700-1700]() This is crucial for accurately mapping control flow in switch statements and similar constructs. When a jump table is identified, its target addresses are added to the function's `tables` field. [src/analysis/engine.rs:118-118]()

Sources:
*   [src/analysis/engine.rs:1-1715]()
*   [src/analysis/graphs.rs:1-398]()

## Cross-References (Xrefs)

Cross-references track where code or data is referenced. `knife` distinguishes between references *to* an address (`xrefs_to`) and references *from* an instruction (`xrefs_from`).

*   `Xref`: Represents a reference *to* an address. [src/analysis/engine.rs:145-148]() It includes the `from` address and the `XrefKind`.
*   `Ref`: Represents a reference *from* an instruction. [src/analysis/engine.rs:163-166]() It includes the `to` address and the `XrefKind`.

The `XrefKind` enum [src/analysis/engine.rs:150-158]() categorizes references as:
*   `Call`: A function call.
*   `Jump`: An unconditional jump.
*   `Branch`: A conditional branch.
*   `Data`: An instruction that names an address without transferring control (e.g., `lea`, global load, function pointer).

These xrefs are stored in `BTreeMap`s within the `Analysis` struct:
*   `xrefs_to`: Maps a target address to a list of `Xref`s pointing to it. [src/analysis/engine.rs:181-181]()
*   `xrefs_from`: Maps an instruction address to a list of `Ref`s it makes. [src/analysis/engine.rs:183-183]()

Sources:
*   [src/analysis/engine.rs:1-1715]()

## FLIRT-lite Signature Naming

`knife` implements a "FLIRT-lite" mechanism for identifying and naming common library functions based on their machine-code shape. [src/analysis/flirt.rs:1-10]() This is a simplified version of IDA Pro's FLIRT (Fast Library Identification and Recognition Technology).

A `Sig` struct [src/analysis/flirt.rs:14-19]() defines a function signature with:
*   `name`: The name to assign (e.g., `__security_check_cookie`). [src/analysis/flirt.rs:15-15]()
*   `min_size`: The minimum size of the function in bytes for a match. [src/analysis/flirt.rs:17-17]()
*   `mask`: A byte mask where `0x00` means "any byte" (wildcard) and `0xFF` means "must equal the pattern byte". [src/analysis/flirt.rs:18-18]()

The `flirt::identify` function [src/analysis/flirt.rs:23-38]() attempts to match a function's prologue bytes against a predefined set of signatures (`SIGS`). [src/analysis/flirt.rs:51-115]() If a match is found, the function is named accordingly, overriding the default `sub_xxxx` name.

Sources:
*   [src/analysis/flirt.rs:1-178]()

## AArch64 Lite Decoder

While x86/x64 disassembly relies on `iced_x86`, `knife` includes a custom, hand-rolled AArch64 decoder for basic functionality. [src/analysis/aarch64.rs:1-10]() This decoder is designed to extract essential information for the analysis engine: instruction length, flow control type, and direct branch targets.

The `aarch64::decode` function [src/analysis/aarch64.rs:54-54]() parses 4-byte AArch64 instructions and returns an `Insn` struct [src/analysis/aarch64.rs:16-22]() containing:
*   `addr`: Instruction address.
*   `len`: Instruction length (always 4 for AArch64).
*   `flow`: `iced_x86::FlowControl` equivalent.
*   `target`: Direct branch/call target.
*   `text`: Human-readable instruction text.

It supports:
*   Direct branches (`B`, `BL`). [src/analysis/aarch64.rs:60-84]()
*   Conditional branches (`B.cond`, `CBZ`/`CBNZ`, `TBZ`/`TBNZ`). [src/analysis/aarch64.rs:87-128]()
*   Register branches (`BR`, `BLR`, `RET`). [src/analysis/aarch64.rs:131-162]()
*   System instructions (`SVC`, `HVC`, `SMC`). [src/analysis/aarch64.rs:165-175]()
*   Address literals (`ADR`, `ADRP`). [src/analysis/aarch64.rs:178-195]()
*   Move instructions (`MOVZ`, `MOVN`, `MOVK`). [src/analysis/aarch64.rs:198-205]()

This lite decoder is sufficient for basic disassembly and control flow analysis, but does not provide the full instruction semantics available for x86/x64.

Sources:
*   [src/analysis/aarch64.rs:1-378]()

## Bincode Disk Cache

To improve performance and avoid re-analyzing binaries, `knife` uses a persistent disk cache for analysis results. [src/analysis/cache.rs:1-6]() This cache stores facts that `knife` can reproduce from the binary itself, such as functions, CFGs, instructions, and xrefs. User-defined names and notes are stored separately in the `Db`. [src/analysis/cache.rs:1-6]()

### Cache Structure

The cache stores `Analysis` data in a `CacheFile` struct [src/analysis/cache.rs:25-34]() which includes:
*   `magic`: A constant byte sequence `KNFANLYS` for identification. [src/analysis/cache.rs:23-23]()
*   `schema`: A version number to invalidate caches when the analysis engine's internal representation changes. [src/analysis/cache.rs:22-22]()
*   `knife_version`: The `knife` version that created the cache. [src/analysis/cache.rs:29-29]()
*   `binary_sha256`: The SHA-256 hash of the analyzed binary, ensuring the cache corresponds to the correct file. [src/analysis/cache.rs:30-30]()
*   `budget`: The analysis budget used. [src/analysis/cache.rs:31-31]()
*   `names_digest`: A SHA-256 digest of user-defined names from the `Db`. This ensures the cache is invalidated if user annotations change, as they can influence analysis (e.g., by providing entry points). [src/analysis/cache.rs:32-32]()
*   `analysis`: The serialized `Analysis` struct. [src/analysis/cache.rs:33-33]()

### Cache Workflow

The `cache::load_or_analyze` function [src/analysis/cache.rs:48-69]() orchestrates the caching process:
1.  **Check `KNIFE_NO_CACHE`**: If the environment variable is set, caching is bypassed, and analysis is performed directly. [src/analysis/cache.rs:55-57]()
2.  **Determine cache path**: The cache file path is derived from the `Db` path or a default store directory, and includes the binary's SHA-256 and the schema version. [src/analysis/cache.rs:128-134]()
3.  **Load from cache**: `cache::load` [src/analysis/cache.rs:71-93]() attempts to deserialize a `CacheFile` from disk. It validates the `magic`, `schema`, `knife_version`, `binary_sha256`, `budget`, and `names_digest`. If any mismatch occurs, the cache is considered invalid.
4.  **Perform analysis**: If loading fails or the cache is invalid, `engine::analyze` is called to perform a fresh analysis.
5.  **Save to cache**: The newly generated `Analysis` is then atomically saved to disk using `cache::save`. [src/analysis/cache.rs:95-126]() `bincode` is used for efficient serialization. [src/analysis/cache.rs:111-112]()

### Cache Invalidation

The cache is invalidated and recomputed if:
*   The `SCHEMA` version changes. [src/analysis/cache.rs:22-22]()
*   The `knife` version changes. [src/analysis/cache.rs:85-85]()
*   The SHA-256 hash of the binary changes. [src/analysis/cache.rs:86-86]()
*   The analysis `budget` changes. [src/analysis/cache.rs:87-87]()
*   The `names_digest` (hash of user-defined names) changes, indicating user annotations that might affect analysis. [src/analysis/cache.rs:88-88]()

This robust invalidation strategy ensures that the cached analysis always reflects the current state of the binary and user input.

### Diagram: Analysis Engine and Cache Data Flow

```mermaid
graph TD
    subgraph "User Interaction"
        A[CLI/TUI/MCP] --> B{Request Analysis for Binary X};
    end

    subgraph "Analysis Engine (src/analysis)"
        B --> C{Check KNIFE_NO_CACHE env var?};
        C -- Yes --> D[Call engine::analyze];
        C -- No --> E[Compute binary_sha256];
        E --> F[Compute names_digest from Db];
        F --> G{Attempt cache::load(path, sha256, budget, names_digest)};
        G -- Cache Hit (Valid) --> H[Return cached Analysis];
        G -- Cache Miss/Invalid --> D;
        D --> I[Perform engine::analyze(Binary, bytes, budget, Db)];
        I --> J[Return fresh Analysis];
        J --> K[Call cache::save(path, sha256, budget, names_digest, &Analysis)];
        K --> L[Analysis saved to disk];
    end

    subgraph "Persistent Storage"
        M[Binary File]
        N[Db (annotations.json)]
        O[Cache File (.analysis-vX.bin)]
    end

    M -- Read bytes --> I;
    N -- Read names --> F;
    H -- Read Analysis --> O;
    K -- Write Analysis --> O;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Analysis Engine and Cache Data Flow**

Sources:
*   [src/analysis/cache.rs:1-143]()
*   [src/analysis/engine.rs:1700-1700]()

### Diagram: Core Analysis Data Structures

```mermaid
graph TD
    subgraph "Binary Model (src/model)"
        Binary[Binary]
        Format[Format]
        Arch[Arch]
    end

    subgraph "Analysis Engine (src/analysis/engine)"
        Analysis[Analysis]
        Function[Function]
        BasicBlock[BasicBlock]
        EngineInsn[EngineInsn]
        Xref[Xref]
        Ref[Ref]
        XrefKind[XrefKind]
    end

    subgraph "Disassemblers"
        IcedX86[iced_x86::Decoder]
        AArch64Decoder[aarch64::decode]
    end

    subgraph "Naming"
        FlirtLite[flirt::identify]
    end

    subgraph "Cache (src/analysis/cache)"
        CacheFile[CacheFile]
        Bincode[bincode]
    end

    Binary -- contains --> Format;
    Binary -- contains --> Arch;

    Analysis -- contains --> functions: Vec<Function>;
    Analysis -- contains --> function_names: BTreeMap<String, usize>;
    Analysis -- contains --> xrefs_to: BTreeMap<u64, Vec<Xref>>;
    Analysis -- contains --> xrefs_from: BTreeMap<u64, Vec<Ref>>;
    Analysis -- uses --> Binary;

    Function -- contains --> blocks: Vec<BasicBlock>;
    Function -- contains --> calls: Vec<u64>;
    Function -- contains --> tables: Vec<u64>;

    BasicBlock -- contains --> insns: Vec<EngineInsn>;
    BasicBlock -- contains --> succ: Vec<u64>;

    EngineInsn -- has --> addr: u64;
    EngineInsn -- has --> target: Option<u64>;
    EngineInsn -- has --> target_name: Option<Box<str>>;
    EngineInsn -- has --> raw: [u8; MAX_INSN_BYTES];
    EngineInsn -- has --> flow: FlowControl;

    Xref -- has --> from: u64;
    Xref -- has --> kind: XrefKind;

    Ref -- has --> to: u64;
    Ref -- has --> kind: XrefKind;

    EngineInsn -- decoded by --> IcedX86;
    EngineInsn -- decoded by --> AArch64Decoder;

    Function -- named by --> FlirtLite;

    Analysis -- serialized by --> Bincode;
    CacheFile -- stores --> Analysis;

    style Binary fill:#f9f,stroke:#333,stroke-width:2px
    style Format fill:#f9f,stroke:#333,stroke-width:2px
    style Arch fill:#f9f,stroke:#333,stroke-width:2px
    style Analysis fill:#bbf,stroke:#333,stroke-width:2px
    style Function fill:#bbf,stroke:#333,stroke-width:2px
    style BasicBlock fill:#bbf,stroke:#333,stroke-width:2px
    style EngineInsn fill:#bbf,stroke:#333,stroke-width:2px
    style Xref fill:#bbf,stroke:#333,stroke-width:2px
    style Ref fill:#bbf,stroke:#333,stroke-width:2px
    style XrefKind fill:#bbf,stroke:#333,stroke-width:2px
    style IcedX86 fill:#ccf,stroke:#333,stroke-width:2px
    style AArch64Decoder fill:#ccf,stroke:#333,stroke-width:2px
    style FlirtLite fill:#ccf,stroke:#333,stroke-width:2px
    style CacheFile fill:#fff,stroke:#333,stroke-width:2px
    style Bincode fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Core Analysis Data Structures**

Sources:
*   [src/analysis/engine.rs:1-1715]()
*   [src/analysis/disasm.rs:1-134]()
*   [src/analysis/aarch64.rs:1-378]()
*   [src/analysis/flirt.rs:1-178]()
*   [src/analysis/cache.rs:1-143]()

---

# Page: Graphs and Reachability

# Graphs and Reachability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/cache.rs](src/analysis/cache.rs)
- [src/analysis/engine.rs](src/analysis/engine.rs)
- [src/analysis/graphs.rs](src/analysis/graphs.rs)
- [src/analysis/mod.rs](src/analysis/mod.rs)

</details>



This page details the construction of Control Flow Graphs (CFGs) and call graphs within the `knife` analysis engine. It covers how these graphs are generated, their internal representation, and how they can be exported to formats like DOT and JSON. Additionally, it explains how path queries and reachability analysis are performed from specified entry points.

## Control Flow Graph (CFG) Construction

The Control Flow Graph (CFG) represents the flow of execution within a single function. It is composed of basic blocks as nodes and edges representing transfers of control between these blocks.

### Basic Blocks and Instructions

The fundamental unit of a CFG is the `BasicBlock` [src/analysis/engine.rs:100-106](). A `BasicBlock` contains a sequence of `EngineInsn` [src/analysis/engine.rs:25-45]() objects, which represent individual instructions. Each `EngineInsn` stores its virtual address (`addr`), raw bytes (`raw`), length (`len`), flow control type (`flow`), and optionally a branch/call target address (`target`) and its symbolic name (`target_name`).

The `EngineInsn::new` function [src/analysis/engine.rs:51-69]() constructs an instruction, handling the storage of its raw bytes. The `EngineInsn::text` method [src/analysis/engine.rs:77-96]() is responsible for rendering the instruction into a human-readable string, using `iced_x86` for x86 architectures and a custom AArch64 formatter.

A `BasicBlock` also maintains a list of successor block addresses (`succ`) [src/analysis/engine.rs:105](), which are crucial for defining the edges of the CFG.

### Function Representation

A `Function` [src/analysis/engine.rs:109-119]() object encapsulates a collection of `BasicBlock`s, along with its entry address (`addr`), name (`name`), total size (`size`), and a list of addresses it calls (`calls`). The `Function::body_hash` method [src/analysis/engine.rs:127-140]() provides a deterministic fingerprint of the function's instruction bytes, useful for detecting changes.

### CFG Generation

The `graphs::cfg` function [src/analysis/graphs.rs:49-110]() constructs a `Graph` [src/analysis/graphs.rs:12-16]() representing the CFG for a given `Function`.

1.  **Node Creation**: Each `BasicBlock` in the function becomes a `Node` [src/analysis/graphs.rs:18-26]() in the graph. The node's `id` is derived from the block's starting address using `block_id` [src/analysis/graphs.rs:55](), its `address` is the block's start, and its `label` indicates if it's the function's entry point or a regular block. `detail` provides statistics like instruction count and byte size.
2.  **Edge Creation**: For each `BasicBlock`, the function iterates through its successors (`block.succ`). An `Edge` [src/analysis/graphs.rs:29-35]() is created from the current block to each successor. The `kind` of the edge is determined by the `FlowControl` [src/analysis/engine.rs:44]() of the last instruction in the block. If it's a conditional branch, edges are labeled "true" or "false" based on the target. Otherwise, they are labeled "flow". The `back` field indicates if it's a back-edge (loop).

#### CFG Data Flow
```mermaid
graph TD
    A[Function] --> B{Iterate BasicBlocks};
    B --> C{Create Node for each BasicBlock};
    C --> D[Node: id, address, label, kind, detail];
    B --> E{Iterate BasicBlock successors};
    E --> F{Determine Edge kind (flow, true, false)};
    F --> G[Edge: from, to, kind, back];
    D & G --> H[Graph: kind="cfg", nodes, edges];
```
Sources: [src/analysis/engine.rs:25-45](), [src/analysis/engine.rs:51-69](), [src/analysis/engine.rs:77-96](), [src/analysis/engine.rs:100-106](), [src/analysis/engine.rs:109-119](), [src/analysis/engine.rs:127-140](), [src/analysis/graphs.rs:12-16](), [src/analysis/graphs.rs:18-26](), [src/analysis/graphs.rs:29-35](), [src/analysis/graphs.rs:49-110](), [src/analysis/graphs.rs:55]()

## Call Graph Construction

The call graph represents the relationships between functions, specifically which functions call other functions.

### Call Graph Generation

The `graphs::call_graph` function [src/analysis/graphs.rs:112-180]() constructs a `Graph` representing the call graph for a set of functions.

1.  **Function Mapping**: It first creates a map of function addresses to `Function` objects for efficient lookup.
2.  **Reachability Filtering**: If `roots` are provided, it uses `reachable_functions` [src/analysis/graphs.rs:183-206]() to determine which functions are reachable from these roots. Only reachable functions are included in the graph.
3.  **Node Creation**: For each included function, a `Node` is created. The `id` is derived from the function's address using `function_id` [src/analysis/graphs.rs:134](), the `label` is the function's name, and `kind` is "function". `detail` includes size and block count.
    *   Imported functions or external targets are also added as nodes, with `kind` "import" or "external" respectively, and their names resolved from the `imports` map or formatted as `sub_ADDRESS`.
4.  **Edge Creation**: For each function, it iterates through its `calls` list. An `Edge` is created from the calling function to the target function, with `kind` "call".

#### Call Graph Data Flow
```mermaid
graph TD
    A[Set of Functions] --> B{Map functions by address};
    B --> C{Optional: Filter for reachable functions from roots};
    C --> D{Iterate included functions};
    D --> E{Create Node for each function};
    E --> F[Node: id, address, label, kind, detail];
    D --> G{Iterate function.calls};
    G --> H{Resolve target (internal, import, external)};
    H --> I{Create Node for target if new};
    H --> J[Edge: from, to, kind="call", back=false];
    F & I & J --> K[Graph: kind="callgraph", nodes, edges];
```
Sources: [src/analysis/graphs.rs:112-180](), [src/analysis/graphs.rs:134](), [src/analysis/graphs.rs:183-206]()

## Reachability Analysis

The `reachable_functions` function [src/analysis/graphs.rs:183-206]() performs a breadth-first search (BFS) to find all functions reachable from a given set of root functions.

1.  It initializes a `BTreeSet` called `reached` to store visited functions and a `VecDeque` as a queue for the BFS.
2.  It populates the queue with the initial `roots` that are present in the `functions` map.
3.  While the queue is not empty, it dequeues an `address`. If this address has not been `reached` yet, it marks it as reached.
4.  It then retrieves the `Function` associated with the `address` and enqueues all its `calls` that are also present in the `functions` map and have not been `reached` yet.

This process ensures that all functions directly or indirectly called from the specified roots are identified.

Sources: [src/analysis/graphs.rs:183-206]()

## Graph Export

The `knife` tool supports exporting graphs in various formats, including DOT (Graphviz) and JSON.

### DOT Export

The `graphs::dot` function [src/analysis/graphs.rs:208-211]() (and subsequent lines not shown in the provided snippet) is responsible for generating a Graphviz DOT representation of a `Graph`. This allows visualization of the CFG or call graph using external tools like Graphviz.

The DOT format typically involves defining nodes and edges with attributes like labels, shapes, and colors (though colors are avoided in `knife` for readability).

### JSON Export

The `Graph`, `Node`, and `Edge` structs are all `#[derive(Serialize)]` [src/analysis/graphs.rs:11](), [src/analysis/graphs.rs:18](), [src/analysis/graphs.rs:28](), meaning they can be easily serialized into JSON format. This provides a programmatic way to consume the graph data.

The `Graph` struct contains:
*   `kind`: A string indicating the type of graph (e.g., "cfg", "callgraph").
*   `nodes`: A vector of `Node` objects.
*   `edges`: A vector of `Edge` objects.

The `Node` struct contains:
*   `id`: A unique identifier for the node.
*   `address`: The virtual address associated with the node.
*   `label`: A human-readable label for the node.
*   `kind`: The type of node (e.g., "entry", "block", "function", "import", "external").
*   `detail`: Optional additional information about the node.

The `Edge` struct contains:
*   `from`: The ID of the source node.
*   `to`: The ID of the destination node.
*   `kind`: The type of edge (e.g., "flow", "true", "false", "call").
*   `back`: A boolean indicating if it's a back-edge.

Sources: [src/analysis/graphs.rs:11](), [src/analysis/graphs.rs:12-16](), [src/analysis/graphs.rs:18](), [src/analysis/graphs.rs:18-26](), [src/analysis/graphs.rs:28](), [src/analysis/graphs.rs:29-35](), [src/analysis/graphs.rs:208-211]()

## Analysis Caching

Graph construction and other analysis results are cached to improve performance. The `src/analysis/cache.rs` module handles this persistence.

The `cache::load_or_analyze` function [src/analysis/cache.rs:48-69]() attempts to load a compatible `Analysis` from disk. If a valid cached analysis is found, it's used. Otherwise, `engine::analyze` [src/analysis/cache.rs:56]() is called to perform a fresh analysis, and the result is then saved to the cache using `cache::save` [src/analysis/cache.rs:67]().

The cache entry includes metadata such as `magic`, `schema`, `knife_version`, `binary_sha256`, `budget`, and a `names_digest` [src/analysis/cache.rs:30-33](). This metadata is used to determine if a cached analysis is still valid. If any of these parameters change, the cache is invalidated and recomputed. For example, a change in user-defined names (tracked by `names_digest` [src/analysis/cache.rs:136-144]()) will invalidate the cache.

The `Analysis` struct itself contains the `functions` vector and `xrefs_to` map [src/analysis/engine.rs:181-188](). After loading from cache, `rebuild_indexes` is called to reconstruct internal lookup structures like `function_names` [src/analysis/engine.rs:185-186]().

Sources: [src/analysis/cache.rs:30-33](), [src/analysis/cache.rs:48-69](), [src/analysis/cache.rs:56](), [src/analysis/cache.rs:67](), [src/analysis/cache.rs:136-144](), [src/analysis/engine.rs:181-188](), [src/analysis/engine.rs:185-186]()

---

# Page: Decompiler (Typed IR / pseudo)

# Decompiler (Typed IR / pseudo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/ir.rs](src/analysis/ir.rs)

</details>



This page provides a high-level overview of the decompilation pipeline within `src/analysis/ir.rs` [src/analysis/ir.rs:1-6](). The decompiler transforms raw instruction streams into a more human-readable, C-like pseudocode. This process involves several stages: lifting instructions into an Intermediate Representation (IR), applying various dataflow analyses and optimizations, structuring the control flow, and finally rendering the pseudocode.

The core idea is to move from low-level machine instructions to a higher-level, typed representation that reflects the program's intent. While it aims for C-like output, the decompiler prioritizes accuracy over guesswork, explicitly marking unmodelled instructions as `asm(...)` statements [src/analysis/ir.rs:20-21]().

## Decompiler Pipeline Overview

The decompilation process can be visualized as a series of transformations applied to the function's instruction stream.

```mermaid
graph TD
    subgraph "Input"
        A[Function Instruction Stream]
    end

    subgraph "IR Lifting and Dataflow"
        B[Lift Instructions to IR] --> C{Dataflow Analysis & Optimization}
        C --> D[Expression Propagation]
        C --> E[Dead-Store Elimination]
        C --> F[Constant Folding]
    end

    subgraph "Control-Flow Structuring"
        G[Control-Flow Graph (CFG)] --> H[Dominator/Post-Dominator Analysis]
        H --> I[If/While/Switch Recovery]
        I --> J[Goto Fallback]
    end

    subgraph "Type Recovery"
        K[CType Lattice] --> L[Prototype-Driven Type Inference]
    end

    subgraph "Output"
        M[Render Pseudocode]
    end

    A --> B
    D --> G
    E --> G
    F --> G
    J --> K
    L --> M
```
**Decompiler Pipeline**
Sources: [src/analysis/ir.rs:4-10]()

The `decompile` function [src/analysis/ir.rs:148-154]() serves as the entry point for this entire process, taking an `Analysis` object, the `Binary` model, the `Function` to decompile, string literals, and the `Db` for context.

Sources: [src/analysis/ir.rs:148-154]()

## IR Lifting and Dataflow

The initial phase involves lifting individual machine instructions into a structured Intermediate Representation (IR). This IR consists of `Expr` (expressions) and `Stmt` (statements) enums [src/analysis/ir.rs:64-128](). `Expr` types represent values and computations, such as `Const` (constants), `Reg` (registers), `Mem` (memory accesses), `Stack` (stack variables), `Global` (global variables), and various binary/unary operations. `Stmt` types represent actions, including `Set` (assignments), `CallVoid` (calls with unused return values), `Ret` (returns), `Branch` (conditional branches), `Goto` (unconditional jumps), and `Switch` (jump tables).

After lifting, several dataflow analyses and optimizations are applied to simplify and clarify the IR. These include expression propagation, which folds sequences of operations into single expressions; dead-store elimination, which removes assignments to variables that are never subsequently read; and constant folding, which evaluates constant expressions at compile time. The goal is to reduce the number of intermediate statements and make the IR more concise.

For details, see [IR Lifting and Dataflow](#3.3.1).

Sources: [src/analysis/ir.rs:64-128](), [src/analysis/ir.rs:4-10]()

## Control-Flow Structuring and Type Recovery

Once the IR is optimized, the next step is to reconstruct high-level control flow constructs like `if`/`else` statements, `while` loops, and `switch` statements from the flat control-flow graph (CFG). This is primarily driven by dominator and post-dominator analysis. Edges that break structured nesting, such as jumps into shared `switch` tails or common handlers, are represented as explicit `goto` statements to preserve the exact flow.

Simultaneously, type recovery attempts to infer data types for variables and expressions. This process is deliberately conservative, focusing on ABI parameters, return values, literals, and known library prototypes. The `CType` lattice is used for type inference, and prototype-driven analysis helps in assigning types based on function signatures.

For details, see [Control-Flow Structuring and Type Recovery](#3.3.2).

Sources: [src/analysis/ir.rs:12-19]()

## Rendering Pseudocode

The final stage involves rendering the structured and optimized IR into human-readable pseudocode lines. The `Line` struct [src/analysis/ir.rs:138-142]() represents a single output line, indicating whether it's a label and containing the pseudocode text. The `Rx` struct [src/analysis/ir.rs:37-43]() provides context for rendering, including access to analysis results, string literals, and the database, allowing for meaningful names and quoted text in the output.

Sources: [src/analysis/ir.rs:138-142](), [src/analysis/ir.rs:37-43]()

---

# Page: IR Lifting and Dataflow

# IR Lifting and Dataflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/ir.rs](src/analysis/ir.rs)

</details>



This page details the Intermediate Representation (IR) used by the decompiler in `knife`, focusing on how machine instructions are lifted into this IR, how dataflow analysis tracks register and stack state, and the optimization passes applied. It covers the `Expr` and `Stmt` types, the role of meet functions and phi nodes, expression propagation, dead-store elimination, and constant folding.

The decompiler engine, located in [src/analysis/ir.rs](), transforms a stream of disassembled instructions into a more abstract, C-like representation. The process begins by lifting each instruction into a typed IR. Subsequent passes optimize this IR, including expression propagation, dead-store elimination, and constant folding, to produce a concise set of statements representing the program's actions [src/analysis/ir.rs:1-10]().

## Intermediate Representation (IR) Types

The core of the IR consists of two primary enum types: `Expr` for expressions and `Stmt` for statements. These types allow for a structured representation of program logic, abstracting away from the low-level details of machine instructions.

### Expressions (`Expr`)

The `Expr` enum represents values and computations. It includes constants, register values, memory accesses, stack variables, global addresses, binary and unary operations, and special constructs for control flow and function calls.

```rust
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Expr {
    Const(u64),
    Reg(Register, Register),
    Mem(Box<Expr>),
    Addr(Box<Expr>),
    Stack(i64),
    Global(u64),
    Bin(&'static str, Box<Expr>, Box<Expr>),
    Un(&'static str, Box<Expr>),
    Phi(Register, Vec<Expr>),
    Ternary(Box<Expr>, Box<Expr>, Box<Expr>),
    Call(String, Vec<Expr>),
    Opaque(String),
}
```

[src/analysis/ir.rs:63-98]()

*   `Const(u64)`: Represents a 64-bit constant value.
*   `Reg(Register, Register)`: Represents a register. The first `Register` indicates the 64-bit root register (e.g., `RAX`), and the second indicates the specific register used (e.g., `EAX`) to preserve width information for rendering [src/analysis/ir.rs:67-69]().
*   `Mem(Box<Expr>)`: Represents a memory access, where the inner `Expr` is the address being dereferenced (e.g., `*(addr)`).
*   `Addr(Box<Expr>)`: Represents the address of a memory operand, typically derived from `lea` instructions (e.g., `&(operand)`).
*   `Stack(i64)`: Represents a stack slot, identified by its signed offset from the frame pointer. Negative offsets indicate local variables, while positive offsets indicate arguments [src/analysis/ir.rs:74-77]().
*   `Global(u64)`: Represents a global variable at a fixed address. It can be rendered by its symbol name or as `g_<addr>` [src/analysis/ir.rs:78-80]().
*   `Bin(&'static str, Box<Expr>, Box<Expr>)`: Represents a binary operation (e.g., `+`, `-`, `*`).
*   `Un(&'static str, Box<Expr>)`: Represents a unary operation (e.g., `-`, `~`).
*   `Phi(Register, Vec<Expr>)`: Represents a value selected by control flow at a Control Flow Graph (CFG) join point. This is crucial for dataflow analysis, as it merges values from different predecessor paths [src/analysis/ir.rs:87-91]().
*   `Ternary(Box<Expr>, Box<Expr>, Box<Expr>)`: Represents a conditional expression (e.g., `cond ? a : b`), typically from `cmov` instructions.
*   `Call(String, Vec<Expr>)`: Represents a function call with its resolved name and recovered arguments.
*   `Opaque(String)`: Represents an expression that the lifter chose not to model, rendered as an opaque string [src/analysis/ir.rs:97-98]().

### Statements (`Stmt`)

The `Stmt` enum represents actions or operations that modify program state or control flow.

```rust
#[derive(Debug, Clone)]
pub enum Stmt {
    Set(Expr, Expr),
    CallVoid(Expr),
    Ret(Option<Expr>),
    Branch(Expr, u64),
    Goto(u64),
    Switch(Expr),
    Asm {
        text: String,
        defs: Vec<Register>,
        uses: Vec<Register>,
    },
}
```

[src/analysis/ir.rs:100-128]()

*   `Set(Expr, Expr)`: Represents an assignment, where the first `Expr` is the destination (a `Reg` or `Mem`) and the second is the source value [src/analysis/ir.rs:102-102]().
*   `CallVoid(Expr)`: Represents a function call whose return value is not used.
*   `Ret(Option<Expr>)`: Represents a function return, optionally with a return value.
*   `Branch(Expr, u64)`: Represents a conditional branch to a target address.
*   `Goto(u64)`: Represents an unconditional jump to a target address.
*   `Switch(Expr)`: Represents an indexed indirect jump (jump table), where the `Expr` is the selector. The case targets are resolved by the engine as the block's successors [src/analysis/ir.rs:111-112]().
*   `Asm { text: String, defs: Vec<Register>, uses: Vec<Register> }`: Represents verbatim assembly for an unmodelled instruction. It explicitly lists the registers defined (`defs`) and used (`uses`) by the instruction, which is critical for dataflow analysis to maintain correctness even for unmodelled operations [src/analysis/ir.rs:113-127]().

Sources:
- [src/analysis/ir.rs:63-98]()
- [src/analysis/ir.rs:100-128]()

## IR Lifting Process

The lifting process transforms machine instructions into the `Expr` and `Stmt` IR types. This involves decoding instructions and mapping their operands and operations to the IR. The `decompile` function [src/analysis/ir.rs:148-154]() is the entry point for this process.

The `Lifter` struct [src/analysis/ir.rs:200-200]() is responsible for this transformation. It maintains the current register and stack state, which is crucial for tracking dataflow.

### Lifter State

The `Lifter` uses a `BTreeMap` to track the state of registers and stack slots.
*   `reg_state: BTreeMap<Register, Expr>`: Maps `Register` (e.g., `RAX`) to its current `Expr` value.
*   `stack_state: BTreeMap<i64, Expr>`: Maps stack offsets (relative to `RBP`) to their current `Expr` values.

These maps are essential for propagating expressions and identifying dead stores.

```mermaid
graph TD
    subgraph "IR Lifting Process"
        A[Instruction Stream] --> B{Decode Instruction};
        B --> C{Identify Operands and Operation};
        C --> D{Map to IR Expr/Stmt};
        D -- Updates --> E[Lifter State (reg_state, stack_state)];
        E -- Reads --> D;
        D --> F[Lifted IR Statements];
    end
```
Sources:
- [src/analysis/ir.rs:148-154]()
- [src/analysis/ir.rs:200-200]()

## Dataflow Analysis: Register/Stack State Tracking, Meet Functions, and Phi Nodes

Dataflow analysis is central to optimizing the IR. It tracks the values of registers and stack slots across basic blocks and merges these values at control flow joins.

### Register and Stack State Tracking

The `Lifter`'s `reg_state` and `stack_state` are continuously updated as instructions are processed. When an instruction writes to a register or memory location, the corresponding entry in the state map is updated with the new `Expr`. When an instruction reads from a register or memory, the `Expr` from the state map is used.

### Meet Functions and Phi Nodes

At control flow join points (where multiple basic blocks converge), the `Lifter` needs to reconcile the different states that could arrive from each predecessor path. This is where meet functions and phi nodes come into play.

A "meet function" conceptually merges the states from incoming paths. In `knife`'s IR, this is explicitly represented by the `Phi` expression [src/analysis/ir.rs:87-91]().

```rust
pub enum Expr {
    // ...
    /// A value selected by control flow at a CFG join. Inputs are deduplicated
    /// and ordered by predecessor block, making the IR deterministic.
    ///
    /// The register carries which value this is, so a join that cannot be turned
    /// into a conditional still has something true to say. `phi` is a word about
    /// how the analysis works, not about the program; printing it puts a term
    /// from the middle of the compiler in front of someone reading C.
    Phi(Register, Vec<Expr>),
    // ...
}
```

[src/analysis/ir.rs:63-91]()

When the `Lifter` encounters a basic block that has multiple predecessors, it needs to determine the state of registers and stack variables at the beginning of that block. For each register or stack slot that might have different values from different predecessors, a `Phi` node is introduced. The `Phi` node takes a `Register` (indicating which register's value is being merged) and a `Vec<Expr>` containing the possible values from each predecessor path.

The `Phi` node ensures that the IR accurately reflects the fact that a variable's value depends on the path taken to reach that point. These `Phi` nodes are later resolved or simplified during optimization passes.

```mermaid
graph TD
    subgraph "Dataflow Analysis with Phi Nodes"
        A[Block A] --> C;
        B[Block B] --> C;
        C{Block C (Join Point)};
        C --> D[Phi Node for RAX];
        C --> E[Phi Node for Stack[0x8]];
        D -- Merges values from A, B --> F[RAX = Phi(RAX, [RAX_A, RAX_B])];
        E -- Merges values from A, B --> G[Stack[0x8] = Phi(Stack[0x8], [Stack_A, Stack_B])];
        F --> H[Subsequent Statements in C];
        G --> H;
    end
```
Sources:
- [src/analysis/ir.rs:63-91]()

## Optimization Passes

After initial lifting, several optimization passes are applied to simplify and improve the readability of the IR. These passes include expression propagation, dead-store elimination, and constant folding.

### Expression Propagation

Expression propagation aims to replace uses of variables with the expressions that define them. This folds a sequence of operations (like `mov`, `lea`, `add`) into a single, more complex expression, making the IR more concise and closer to high-level code [src/analysis/ir.rs:6-7]().

The `propagate` function [src/analysis/ir.rs:300-300]() is responsible for this pass. It iterates through the statements, and for each `Set` statement, it attempts to substitute the source expression into subsequent uses of the destination.

```mermaid
graph TD
    subgraph "Expression Propagation"
        A["Original IR:
        1. RAX = 5
        2. RBX = RAX + 2
        3. RCX = RBX * 3"] --> B["Propagate RAX into RBX:
        1. RAX = 5
        2. RBX = (5) + 2
        3. RCX = RBX * 3"];
        B --> C["Propagate RBX into RCX:
        1. RAX = 5
        2. RBX = (5) + 2
        3. RCX = ((5) + 2) * 3"];
        C --> D["Simplified IR:
        1. RAX = 5
        2. RBX = 7
        3. RCX = 21"];
    end
```
Sources:
- [src/analysis/ir.rs:6-7]()
- [src/analysis/ir.rs:300-300]()

### Dead-Store Elimination

Dead-store elimination removes assignments to variables or memory locations whose values are never subsequently read. This pass is particularly effective after expression propagation, which can make intermediate assignments redundant [src/analysis/ir.rs:7-8]().

The `eliminate_dead_stores` function [src/analysis/ir.rs:300-300]() identifies and removes these unnecessary `Set` statements. It typically works by performing a liveness analysis, determining which variables are "live" (their values might be used in the future) at each point in the code. Any store to a variable that is not live is considered dead and can be removed.

```mermaid
graph TD
    subgraph "Dead-Store Elimination"
        A["Original IR:
        1. RAX = 5
        2. RBX = RAX + 2
        3. RAX = 10
        4. RCX = RBX * 3"] --> B["After Propagation:
        1. RAX = 5
        2. RBX = (5) + 2
        3. RAX = 10
        4. RCX = ((5) + 2) * 3"];
        B --> C["Identify Dead Store (RAX=5 is overwritten by RAX=10 before use):
        1. RBX = (5) + 2
        2. RAX = 10
        3. RCX = ((5) + 2) * 3"];
        C --> D["Eliminate Dead Store:
        1. RBX = 7
        2. RAX = 10
        3. RCX = 21"];
    end
```
Sources:
- [src/analysis/ir.rs:7-8]()
- [src/analysis/ir.rs:300-300]()

### Constant Folding

Constant folding evaluates expressions whose operands are all constants at compile time. This simplifies the IR by replacing constant expressions with their computed results [src/analysis/ir.rs:8-9]().

The `fold_constants` function [src/analysis/ir.rs:300-300]() recursively traverses the `Expr` tree, identifying binary and unary operations with constant operands and replacing them with a single `Const` expression.

```mermaid
graph TD
    subgraph "Constant Folding"
        A["Original IR:
        1. RAX = 10 + 5
        2. RBX = RAX * 2
        3. RCX = RBX - (3 * 2)"] --> B["Fold 10 + 5:
        1. RAX = 15
        2. RBX = RAX * 2
        3. RCX = RBX - (3 * 2)"];
        B --> C["Fold 3 * 2:
        1. RAX = 15
        2. RBX = RAX * 2
        3. RCX = RBX - 6"];
        C --> D["Fold 15 * 2 (after propagation):
        1. RAX = 15
        2. RBX = 30
        3. RCX = 30 - 6"];
        D --> E["Fold 30 - 6:
        1. RAX = 15
        2. RBX = 30
        3. RCX = 24"];
    end
```
Sources:
- [src/analysis/ir.rs:8-9]()
- [src/analysis/ir.rs:300-300]()

These optimization passes work together to transform the low-level instruction stream into a more readable and semantically rich intermediate representation, which is then used for control-flow structuring and eventual pseudocode generation.

Sources:
- [src/analysis/ir.rs:1-10]()
- [src/analysis/ir.rs:63-98]()
- [src/analysis/ir.rs:100-128]()
- [src/analysis/ir.rs:148-154]()
- [src/analysis/ir.rs:200-200]()
- [src/analysis/ir.rs:300-300]()

---

# Page: Control-Flow Structuring and Type Recovery

# Control-Flow Structuring and Type Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/ir.rs](src/analysis/ir.rs)

</details>



This page details the control-flow structuring and type recovery mechanisms within the decompiler. The primary goal is to transform the lifted intermediate representation (IR) into a more human-readable pseudocode, resembling C. This involves reconstructing high-level control structures like `if`/`else`, `while`, and `switch` statements based on dominator and post-dominator analysis. For irreducible control flow, a `goto` fallback is provided. Additionally, the page covers the `CType` lattice and prototype-driven type inference, which aim to assign meaningful types to variables and expressions.

Sources:
* [src/analysis/ir.rs:1-20]()

## Control-Flow Structuring

The decompiler employs dominator and post-dominator analysis to reconstruct structured control flow. This process aims to identify and represent common programming constructs like `if`/`else` and `while` loops from the raw control-flow graph (CFG).

The core idea is to recursively emit structured code. For reducible control flow, nested C-like structures are generated. In cases where the control flow is irreducible (e.g., shared `switch` tails or jumps into common handlers), an explicit `goto` statement to a labelled block is used to preserve the exact flow. This ensures that the decompiled output accurately reflects the original program's logic without making approximations.

The `decompile` function [src/analysis/ir.rs:148-155]() serves as the entry point for the decompilation process, which includes control-flow structuring.

### Intermediate Representation (IR) for Control Flow

The IR defines several statement types (`Stmt`) that are crucial for representing control flow:

*   `Branch(Expr, u64)`: Represents a conditional branch to a target address.
*   `Goto(u64)`: Represents an unconditional jump to a target address.
*   `Switch(Expr)`: Represents an indexed indirect jump, typically a jump table. The `Expr` is the selector, and the case targets are the block's successors.

These `Stmt` variants are used during the lifting phase and then manipulated by the structuring passes to form higher-level constructs.

Sources:
* [src/analysis/ir.rs:100-128]()
* [src/analysis/ir.rs:148-155]()

### Control Flow Structuring Process

The control flow structuring process can be visualized as follows:

```mermaid
graph TD
    A[CFG from Disassembly] --> B{Dominator/Post-Dominator Analysis};
    B --> C{Identify Structured Regions};
    C --> D{Recursive Emission};
    D -- "Reducible Flow" --> E[If/Else/While Statements];
    D -- "Irreducible Flow" --> F[Goto Statements];
    E --> G[Structured Pseudocode];
    F --> G;
```
**Diagram 1: Control Flow Structuring Process**

Sources:
* [src/analysis/ir.rs:12-15]()

## Type Recovery

Type recovery in the decompiler is deliberately conservative. It focuses on inferring types for ABI parameters, return values, literal constants, and known library prototypes. The system uses a `CType` lattice and prototype-driven inference to achieve this.

The `Rx` struct [src/analysis/ir.rs:36-43]() provides context for rendering, including access to the `Analysis` (for symbols and imports) and `Db` (for type bindings). The `function` field within `Rx` is used to scope type bindings to the current function.

Sources:
* [src/analysis/ir.rs:17-19]()
* [src/analysis/ir.rs:36-43]()

### `CType` Lattice

The `CType` lattice is a fundamental component of type recovery. It defines a hierarchy of types and rules for combining them (e.g., through meet operations) to infer more precise types. While the specific implementation details of the `CType` lattice are not fully visible in the provided snippet, its role is to provide a structured way to represent and refine type information.

### Prototype-Driven Type Inference

Prototype-driven type inference leverages known function signatures (prototypes) from libraries or user-defined annotations to infer types for function arguments and return values. When a `Call` expression [src/analysis/ir.rs:95-95]() is encountered, the decompiler attempts to match the called function against known prototypes. If a match is found, the types specified in the prototype are used to type the arguments and the return value.

The `Call` expression in the IR includes a `String` for the function name and a `Vec<Expr>` for its recovered arguments. This structure facilitates the application of prototypes.

```mermaid
graph TD
    A[Call(FunctionName, Args)] --> B{Lookup FunctionName in Prototypes};
    B -- "Prototype Found" --> C[Apply Prototype to Args and Return Value];
    B -- "No Prototype" --> D[Default Type Inference / Opaque];
    C --> E[Typed IR];
    D --> E;
```
**Diagram 2: Prototype-Driven Type Inference**

Sources:
* [src/analysis/ir.rs:95-95]()

### `Expr` and `Stmt` for Type Information

The `Expr` and `Stmt` enums in the IR carry type-relevant information:

*   `Expr::Const(u64)`: Represents a constant value, implicitly typed by its size.
*   `Expr::Reg(Register, Register)`: Represents a register, where the second `Register` indicates the width, which is type-relevant.
*   `Expr::Mem(Box<Expr>)`: Represents a memory access, implying a dereference operation.
*   `Expr::Stack(i64)`: Represents a stack slot, which can hold various types.
*   `Expr::Global(u64)`: Represents a global variable at a fixed address.
*   `Expr::Bin(&'static str, Box<Expr>, Box<Expr>)`: Binary operations, where operand types influence the result type.
*   `Expr::Un(&'static str, Box<Expr>)`: Unary operations.
*   `Expr::Call(String, Vec<Expr>)`: Function calls, where prototypes are applied.
*   `Stmt::Set(Expr, Expr)`: Assignment statements, where the type of the source `Expr` can propagate to the destination `Expr`.

The type recovery process analyzes these IR elements to propagate and infer types throughout the function.

Sources:
* [src/analysis/ir.rs:64-98]()
* [src/analysis/ir.rs:102-102]()

---

# Page: Security Analysis

# Security Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/hardening.rs](src/analysis/hardening.rs)
- [src/analysis/sinks.rs](src/analysis/sinks.rs)
- [src/analysis/triage.rs](src/analysis/triage.rs)

</details>



This page provides a high-level overview of the security analysis capabilities within the `knife` toolkit. These analyses help in understanding a binary's potential maliciousness, its resilience against exploits, and its interaction with the operating system, particularly for kernel drivers. The focus is on triage, exploit mitigation, identifying dangerous API calls, and extracting indicators of compromise.

## Triage, Hardening, Capabilities and Signatures

The `knife` toolkit offers a comprehensive triage system to assess the potential risk of a binary. This involves calculating a "verdict score" based on various signals, including the presence of packing, high-entropy sections, and specific API calls. The `triage::run` function [src/analysis/triage.rs:42-42]() aggregates these signals to produce a `Verdict` [src/analysis/triage.rs:10-15]() (Clean, LowRisk, Suspicious, Malicious) and a detailed list of `Signal`s [src/analysis/triage.rs:29-33]().

Hardening analysis evaluates the exploit mitigations compiled into a binary. This includes checks for ASLR, DEP/NX, Control Flow Guard (CFG), and Safe Structured Exception Handling (SafeSEH). The `hardening::run` function [src/analysis/hardening.rs:111-111]() generates a `Report` [src/analysis/hardening.rs:79-86]() detailing the `State` [src/analysis/hardening.rs:14-25]() of each mitigation (On, Partial, Off, NotApplicable) and its potential `impact` [src/analysis/hardening.rs:54-54](). This analysis goes beyond simply checking header flags, verifying if the claimed mitigations are actually backed by real data in the binary.

The toolkit also identifies "capabilities" by cataloging dangerous API calls. These capabilities are clustered into categories like "injection," "anti-debug," "theft," and "surveillance" [src/analysis/triage.rs:136-173](). The presence and combination of these capabilities, especially when paired with signs of packing or network activity, contribute to the overall risk assessment. Furthermore, the analysis extracts various signatures and indicators of compromise (IOCs), such as Authenticode signing information [src/analysis/triage.rs:51-61](), entropy heuristics for packed sections [src/analysis/triage.rs:65-79](), and common packer names [src/analysis/triage.rs:88-103]().

For details, see [Triage, Hardening, Capabilities and Signatures](#3.4.2).

### Triage Verdict Scoring Process

```mermaid
graph TD
    A[Binary Input] --> B{triage::run(bin, matches)};
    B --> C{Check Authenticode Signature};
    B --> D{Analyze Section Entropy};
    B --> E{Identify Packer Signatures};
    B --> F{Check for Limited Imports with Packing};
    B --> G{Analyze Overlay Entropy};
    B --> H{Cluster Capabilities (e.g., injection, anti-debug, theft)};
    B --> I{Combine Capabilities with Packing/Networking};
    C --> J[Add Signal: Signature Info];
    D --> K[Add Signal: High-Entropy Sections];
    E --> L[Add Signal: Packer Names];
    F --> M[Add Signal: Limited Imports];
    G --> N[Add Signal: Overlay Info];
    H --> O[Add Signal: Capability Clusters];
    I --> P[Add Signal: Combined Risk];
    J & K & L & M & N & O & P --> Q{Calculate Total Score};
    Q --> R{Determine Verdict (Clean, LowRisk, Suspicious, Malicious)};
    Q --> S[Sort Signals by Weight];
    R & S --> T[TriageResult Output];
```
Sources: `src/analysis/triage.rs`

### Hardening Analysis Workflow

```mermaid
graph TD
    A[Binary Input] --> B{hardening::run(bin)};
    B --> C{Determine Format (PE, ELF, Mach-O)};
    C -- PE --> D{pe_findings(bin, h)};
    C -- ELF --> E{elf_findings(bin, h)};
    C -- Mach-O --> F{macho_findings(bin, h)};
    D & E & F --> G[Collect Findings];
    G --> H{Calculate Exposure Score};
    H --> I{Determine Exposure Level (Hardened, Moderate, Weak, Bare)};
    G & H & I --> J[Report Output];

    subgraph PE Findings
        D --> D1[ASLR Check (DYNAMIC_BASE, .reloc)];
        D --> D2[High-Entropy ASLR Check (HIGH_ENTROPY_VA)];
        D --> D3[DEP/NX Check (NX_COMPAT)];
        D --> D4[SafeSEH Check (NO_SEH, SafeSEH Table)];
        D --> D5[CFG Check (GUARD_CF, GUARD_CF_FUNCTION_TABLE_PRESENT)];
        D --> D6[Stack Canary Check (GS)];
        D --> D7[Authenticode Check (FORCE_INTEGRITY)];
    end
```
Sources: `src/analysis/hardening.rs`

## Audit: Argument Provenance Bug Finder

The `audit` module focuses on identifying potential vulnerabilities by tracing the provenance of arguments to sensitive functions, often referred to as "sinks." The core idea is to determine if an argument to a dangerous function originates from an untrusted source, such as user input or network data.

The `sinks::CATALOG` [src/analysis/sinks.rs:42-42]() defines a comprehensive list of functions that are prone to misuse, categorized by their potential vulnerability class (e.g., "memory," "stack," "format," "exec"). Each sink definition includes a `note` explaining what can go wrong and a `severity` level [src/analysis/sinks.rs:20-27]().

The `audit::run` function (not shown in provided snippets, but implied by the description) would likely perform a backward provenance walk from calls to these sink functions. This walk would classify the `Origin` of the arguments, such as whether they are constant, derived from other program data, or potentially attacker-controlled. By combining the sink's severity with the origin's trustworthiness, the system can identify `Finding` patterns and assign a severity and reachability score to potential bugs.

For details, see [Audit: Argument Provenance Bug Finder](#3.4.1).

## Kernel Driver and BYOVD Analysis

The `driver` module is dedicated to analyzing kernel drivers, a critical component for security analysis due to their privileged access. This analysis focuses on identifying common vulnerabilities and understanding the driver's interaction with the operating system.

Key aspects of kernel driver analysis include:
*   **Device Names:** Identifying the names of devices the driver registers, which can expose attack surfaces.
*   **IRP Dispatch Tables:** Analyzing the I/O Request Packet (IRP) dispatch routines to understand how the driver handles various I/O operations.
*   **IOCTL Decoding:** Decoding Input/Output Control (IOCTL) codes to understand the specific commands and data structures that can be sent to the driver from user-mode.
*   **Kernel Types and NTAPI/NT Ordinals:** Resolving kernel-specific data types and functions (NTAPI) to accurately interpret driver logic.
*   **loldrivers.io Dataset Integration:** Leveraging the `loldrivers.io` dataset, which catalogs known vulnerable drivers, to identify if the analyzed driver or its components are associated with known exploits. The toolkit includes a generator script for this dataset.

The `driver::report` function (not shown in provided snippets, but implied by the description) would consolidate these findings into a comprehensive report, highlighting potential vulnerabilities and misconfigurations specific to kernel drivers.

For details, see [Kernel Driver and BYOVD Analysis](#3.4.3).

---

# Page: Audit: Argument Provenance Bug Finder

# Audit: Argument Provenance Bug Finder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/aarch64.rs](src/analysis/aarch64.rs)
- [src/analysis/audit.rs](src/analysis/audit.rs)
- [src/analysis/flirt.rs](src/analysis/flirt.rs)
- [src/listing.rs](src/listing.rs)

</details>


This page details the implementation of the argument provenance bug finder, a security analysis feature within the `knife` codebase. Its purpose is to identify potentially exploitable patterns in how arguments are passed to sensitive API calls, going beyond simply listing all call sites. The analysis focuses on tracing the origin of arguments to determine if they are attacker-controlled, derived from suspicious computations, or otherwise indicative of a vulnerability. This feature is implemented in the `src/analysis/audit.rs` module [src/analysis/audit.rs:1-16]().

## Overview of `audit::run`
The primary entry point for the argument provenance bug finder is the `audit::run` function [src/analysis/audit.rs:147-147](). This function orchestrates the entire analysis process. It first checks if the architecture is x86 or x86-64, as the provenance walk is currently x86-specific [src/analysis/audit.rs:149-152](). If not, it returns an empty list of findings.

The `run` function then identifies reachable functions within the binary [src/analysis/audit.rs:154-154](). This is crucial for scoring findings, as a bug in an unreachable function is less severe. It iterates through all functions and their basic blocks, examining each instruction. For instructions that are calls, it attempts to resolve the call target to a bare API name [src/analysis/audit.rs:160-162]().

The core logic involves:
1. **Identifying interesting API calls**: Using the `checks` function [src/analysis/audit.rs:41-64](), it determines which arguments of a given API call are relevant for security analysis (e.g., format string arguments, allocation sizes, copy lengths).
2. **Backward Provenance Walk**: For each interesting argument, a backward data-flow walk is performed to trace its origin.
3. **Origin Classification**: The origin of the argument is classified into categories like `Fixed`, `Dynamic`, `Argument`, `External`, `Multiply`, `Subtract`, `Constant`, `Stack`, or `Unknown` [src/analysis/audit.rs:100-124]().
4. **Finding Patterns**: Based on the argument's origin and the type of check, specific bug patterns are identified.
5. **Severity and Reachability Scoring**: Each identified `Finding` [src/analysis/audit.rs:79-98]() is assigned a severity score and marked as reachable or not.

### `audit::run` Data Flow
The following diagram illustrates the high-level data flow within the `audit::run` function.

```mermaid
graph TD
    A[Start audit::run] --> B{Is Arch X86/X86_64?};
    B -- No --> C[Return Empty Findings];
    B -- Yes --> D[Get Reachable Functions];
    D --> E[Iterate Functions];
    E --> F[Iterate Basic Blocks];
    F --> G[Iterate Instructions];
    G --> H{Is Instruction a Call?};
    H -- No --> G;
    H -- Yes --> I[Resolve Call Target to API Name];
    I --> J[Get Checks for API (checks())];
    J --> K[For each Check];
    K --> L[Perform Backward Provenance Walk];
    L --> M[Classify Argument Origin];
    M --> N[Identify Finding Pattern];
    N --> O[Create Finding (severity, reachability, trail)];
    O --> P[Add Finding to Results];
    P --> K;
    K --> G;
    G --> F;
    F --> E;
    E --> Q[Return Findings];
```
Sources:
- [src/analysis/audit.rs:147-162]()

## Check Rules
The `Check` enum [src/analysis/audit.rs:29-39]() defines the types of arguments to inspect for potential vulnerabilities. These include:
*   `Format(u8)`: A format-string argument, where the `u8` is the 1-based C argument index. Suspicious if not a fixed constant.
*   `AllocSize(u8)`: An allocation size argument, suspicious if computed by multiplication.
*   `CopySize(u8)`: A copy length argument, suspicious if computed by subtraction or multiplication.
*   `Unbounded`: Indicates a copy operation with no length argument, implying a potential buffer overflow.

The `checks` function [src/analysis/audit.rs:41-64]() maps API names to a slice of `Check` rules. For example, `printf` is checked for `Format(1)`, `malloc` for `AllocSize(1)`, and `strcpy` for `Unbounded`. Some APIs, like `sprintf`, can have multiple checks associated with them.

The `source_arg` function [src/analysis/audit.rs:71-77]() is used for specific string copy functions to identify the source argument, which helps in determining if the source is a constant or attacker-controlled.

## Backward Provenance Walk
The backward provenance walk is a data-flow analysis that traces the origin of a register's value. It is bounded, meaning it stops at certain points (like calls) and follows specific instruction types.

The walk is implemented by the `walk_provenance` function [src/analysis/audit.rs:200-200](). It takes the current instruction, the register to trace, the current function, and the analysis context as input. It uses a `VecDeque` to manage the instructions to visit and a `BTreeSet` to keep track of visited instructions to prevent infinite loops.

The core of the walk involves:
1.  **Decoding Instructions**: It uses `iced_x86::Decoder` to decode instructions [src/analysis/audit.rs:209-210]().
2.  **Register Tracking**: It identifies instructions that write to the target register (`OpAccess::Write`) [src/analysis/audit.rs:217-217]().
3.  **Following Data Flow**:
    *   **Copies**: If a `MOV` instruction copies a value from another register, the walk continues with the source register [src/analysis/audit.rs:226-230]().
    *   **Arithmetic Operations**: Instructions like `IMUL` (multiply) or `SUB` (subtract) are noted as specific `Origin` types [src/analysis/audit.rs:231-238]().
    *   **Loads**: `MOV` instructions that load from memory are classified as `Dynamic` [src/analysis/audit.rs:239-241]().
    *   **LEA**: `LEA` instructions are analyzed to determine if they point to fixed addresses (`Fixed`) or stack locations (`Stack`) [src/analysis/audit.rs:242-250]().
    *   **Constants**: `MOV` instructions with immediate operands are classified as `Constant` [src/analysis/audit.rs:251-253]().
4.  **Control Flow**: The walk follows predecessor basic blocks to trace values across control flow paths [src/analysis/audit.rs:260-264]().
5.  **Call Boundaries**: The walk stops at call instructions, as values passed across calls are considered `Argument` or `External` [src/analysis/audit.rs:265-267]().

The `walk_provenance` function returns a `BTreeSet<Origin>` representing the set of possible origins for the register's value, along with a `Vec<u64>` trail of addresses visited during the walk.

## Origin Classification
The `Origin` enum [src/analysis/audit.rs:100-124]() categorizes where a register's value might have come from. This classification is central to identifying bug patterns.

*   `Fixed`: A fixed address, typically from `lea reg, [rip+k]` or `mov reg, imm`. Not attacker-controlled.
*   `Dynamic`: Loaded from memory or copied from another register; a runtime value.
*   `Argument`: Inherited from the function's calling convention arguments.
*   `External`: A return value from an API that introduces process-external input (e.g., `getenv`, `read`). The `external_return` function [src/analysis/audit.rs:128-145]() lists such APIs.
*   `Multiply`: Produced by a multiplication or left shift.
*   `Subtract`: Produced by a subtraction.
*   `Constant`: A small constant immediate.
*   `Stack`: A pointer into the stack frame (`lea reg, [rsp+k]` / `[rbp-k]`).
*   `Unknown`: No defining instruction was found in the block before the call.

## Finding Patterns and Severity/Reachability Scoring
After the provenance walk, the identified `Origin`s are used to match against known bug patterns. Each pattern results in a `Finding` struct [src/analysis/audit.rs:79-98](), which includes:
*   `addr`: Address of the calling instruction.
*   `func`: Name of the function containing the call.
*   `api`: The API being called.
*   `pattern`: A kebab-case ID for the bug pattern (e.g., `format-string-dynamic`, `alloc-size-multiply`).
*   `severity`: An integer score (3 = exploitable, 2 = worth a close look, 1 = context worth knowing).
*   `detail`: A human-readable explanation of the finding.
*   `reachable`: A boolean indicating if the call site is reachable from an entry point or export.
*   `trail`: A list of instruction addresses that formed the provenance path.

The `reachable_functions` function [src/analysis/audit.rs:154-154]() (not shown in provided code, but implied by usage) determines which functions are reachable. This information is used to set the `reachable` field in the `Finding`.

The `audit::run` function contains the logic for matching `Origin`s to `Finding` patterns. For example:
*   **Format String Vulnerabilities**: If a `Format` argument has a `Dynamic` or `External` origin, it's flagged as `format-string-dynamic` with high severity [src/analysis/audit.rs:300-306](). If it's `Argument`, it's `format-string-argument` with medium severity [src/analysis/audit.rs:307-312]().
*   **Allocation Size Issues**: If an `AllocSize` argument has a `Multiply` origin, it's `alloc-size-multiply` [src/analysis/audit.rs:314-319]().
*   **Copy Size Issues**: A `CopySize` argument with `Subtract` or `Multiply` origin is `copy-size-arithmetic` [src/analysis/audit.rs:321-326]().
*   **Unbounded Copies**: For `Unbounded` checks, if the destination is `Stack` and the source is `Dynamic` or `External`, it's a `stack-overflow` [src/analysis/audit.rs:330-336](). If the source is `Fixed` (e.g., a constant string), it's `unbounded-copy-fixed-source` [src/analysis/audit.rs:337-342]().

### Finding Pattern and Severity Logic
```mermaid
graph TD
    A[Check Type] --> B{Origin Classification};

    subgraph Format String Checks
        B -- Format(arg_idx) --> FSD[Origin: Dynamic/External];
        FSD --> FSDP["Pattern: format-string-dynamic"];
        FSDP --> FSDS[Severity: 3];

        B -- Format(arg_idx) --> FSA[Origin: Argument];
        FSA --> FSAP["Pattern: format-string-argument"];
        FSAP --> FSAS[Severity: 2];
    end

    subgraph Allocation Size Checks
        B -- AllocSize(arg_idx) --> ASM[Origin: Multiply];
        ASM --> ASMP["Pattern: alloc-size-multiply"];
        ASMP --> ASMS[Severity: 2];
    end

    subgraph Copy Size Checks
        B -- CopySize(arg_idx) --> CSA[Origin: Subtract/Multiply];
        CSA --> CSAP["Pattern: copy-size-arithmetic"];
        CSAP --> CSAS[Severity: 2];
    end

    subgraph Unbounded Copy Checks
        B -- Unbounded --> UCD[Dest: Stack, Source: Dynamic/External];
        UCD --> UCDP["Pattern: stack-overflow"];
        UCDP --> UCDS[Severity: 3];

        B -- Unbounded --> UCF[Dest: Stack, Source: Fixed];
        UCF --> UCFP["Pattern: unbounded-copy-fixed-source"];
        UCFP --> UCFS[Severity: 1];
    end

    style FSD fill:#f9f,stroke:#333,stroke-width:2px
    style FSA fill:#f9f,stroke:#333,stroke-width:2px
    style ASM fill:#f9f,stroke:#333,stroke-width:2px
    style CSA fill:#f9f,stroke:#333,stroke-width:2px
    style UCD fill:#f9f,stroke:#333,stroke-width:2px
    style UCF fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [src/analysis/audit.rs:29-39]()
- [src/analysis/audit.rs:41-64]()
- [src/analysis/audit.rs:79-98]()
- [src/analysis/audit.rs:100-124]()
- [src/analysis/audit.rs:128-145]()
- [src/analysis/audit.rs:300-342]()

---

# Page: Triage, Hardening, Capabilities and Signatures

# Triage, Hardening, Capabilities and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/analysis/capabilities.rs](src/analysis/capabilities.rs)
- [src/analysis/entropy.rs](src/analysis/entropy.rs)
- [src/analysis/hardening.rs](src/analysis/hardening.rs)
- [src/analysis/hashes.rs](src/analysis/hashes.rs)
- [src/analysis/signatures.rs](src/analysis/signatures.rs)
- [src/analysis/signing.rs](src/analysis/signing.rs)
- [src/analysis/strings.rs](src/analysis/strings.rs)
- [src/analysis/triage.rs](src/analysis/triage.rs)

</details>



This page details the implementation of various security analysis features within the `knife` codebase. It covers how the system performs triage verdict scoring, evaluates exploit mitigations, catalogs capabilities, identifies packer and cryptographic signatures, analyzes entropy, extracts strings and Indicators of Compromise (IOCs), computes file hashes and imphash, and gathers Authenticode signing information.

## Triage Verdict Scoring

The triage verdict scoring system, implemented in `src/analysis/triage.rs` [src/analysis/triage.rs:1-218](), assigns a `Verdict` [src/analysis/triage.rs:9-15]() (Clean, LowRisk, Suspicious, Malicious) to a binary based on a cumulative score derived from various `Signal`s [src/analysis/triage.rs:29-33](). Each signal represents a detected characteristic or anomaly, contributing a specific `weight` [src/analysis/triage.rs:30]() to the overall score.

The `triage::run` function [src/analysis/triage.rs:42-218]() orchestrates this process. It initializes a score and a list of signals, then iteratively adds signals based on different analysis results:

*   **Authenticode Signature**: Checks for the presence of an embedded Authenticode signature in PE files. Its absence adds a `warn` signal [src/analysis/triage.rs:51-61]().
*   **Packing/Entropy**: Identifies sections with high Shannon entropy (above `PACK_THRESHOLD` [src/analysis/triage.rs:7]()), indicating packed or encrypted data. RWX sections are also flagged [src/analysis/triage.rs:65-86](). Known packer section names like "UPX" or "ASPACK" trigger `bad` signals [src/analysis/triage.rs:88-103]().
*   **Limited Imports with Packing**: If a binary has few imports but also packed sections, it suggests runtime import resolution, a common packer technique [src/analysis/triage.rs:105-113]().
*   **Overlay Data**: Detects overlay data appended to the binary. High entropy in the overlay also contributes to the score [src/analysis/triage.rs:116-131]().
*   **Capability Clusters**: Analyzes clusters of detected API capabilities. For example, multiple "injection" APIs or a combination of "injection" and "network" capabilities significantly increase the score [src/analysis/triage.rs:136-202]().

The final `score` [src/analysis/triage.rs:204]() is then mapped to a `Verdict` [src/analysis/triage.rs:205-210]().

```mermaid
graph TD
    A[Binary Input] --> B{triage::run(bin, matches)};
    B --> C{Check Authenticode Signature};
    C -- No Signature --> C1[Add "No embedded signature" Signal (weight 1)];
    C -- Signature Present --> C2[Add "Embedded Authenticode signature present" Signal (weight 0)];
    B --> D{Check Section Entropy};
    D -- High Entropy Section --> D1[Add "High-entropy section" Signal (weight 2)];
    D -- RWX Section --> D2[Add "RWX section" Signal (weight 2)];
    D -- Packer Section Name --> D3[Add "UPX/ASPack section name" Signal (weight 2)];
    B --> E{Check Limited Imports + Packing};
    E -- Few Imports & Packed Sections --> E1[Add "Only X imports with packed sections" Signal (weight 2)];
    B --> F{Check Overlay Data};
    F -- Overlay Present & High Entropy --> F1[Add "Overlay: X past end of image" Signal (weight 2)];
    B --> G{Analyze Capability Clusters};
    G -- "injection" >= 2 --> G1[Add "Process-injection API cluster" Signal (weight 2)];
    G -- "anti-debug" --> G2[Add "Anti-debug APIs" Signal (weight 1)];
    G -- "theft" --> G3[Add "Credential / data-theft APIs" Signal (weight 2)];
    G -- "surveillance" --> G4[Add "Keylogging / screen-capture APIs" Signal (weight 1)];
    G -- "dynamic" + "evasion" --> G5[Add "Dynamic API resolution + RWX changes" Signal (weight 1)];
    G -- ("injection" or "theft") + "network" --> G6[Add "Networking with injection/theft" Signal (weight 2)];
    G -- ("injection" or "theft") + Packed --> G7[Add "Injection/theft capability in a packed binary" Signal (weight 2)];
    B --> H[Calculate Total Score];
    H --> I{Map Score to Verdict};
    I --> J[TriageResult (score, verdict, signals)];
```
Sources: `src/analysis/triage.rs` [src/analysis/triage.rs:1-218]()

## Exploit Mitigation Evaluation (Hardening)

The hardening analysis, implemented in `src/analysis/hardening.rs` [src/analysis/hardening.rs:1-153](), assesses the exploit mitigations present in a binary. It generates a `Report` [src/analysis/hardening.rs:78-86]() containing a list of `Finding`s [src/analysis/hardening.rs:48-57](), each describing the `State` [src/analysis/hardening.rs:15-25]() of a particular mitigation (On, Partial, Off, NotApplicable).

The `hardening::run` function [src/analysis/hardening.rs:111-153]() dispatches to format-specific functions like `pe_findings` [src/analysis/hardening.rs:114]() to evaluate mitigations. For PE files, it examines `DLL characteristics` [src/analysis/hardening.rs:89-96]() and `load config guard flags` [src/analysis/hardening.rs:99-104]().

Key mitigations evaluated for PE files include:

*   **ASLR (Address Space Layout Randomization)**: Checks the `DYNAMIC_BASE` flag and the presence of a `.reloc` section. If `DYNAMIC_BASE` is set but no relocation table exists, ASLR is considered `Partial` [src/analysis/hardening.rs:179-202]().
*   **High-entropy ASLR**: Applicable only to 64-bit images, it checks the `HIGH_ENTROPY_VA` flag [src/analysis/hardening.rs:204-215]().
*   **DEP (Data Execution Prevention)**: Evaluates the `NX_COMPAT` flag [src/analysis/hardening.rs:217-227]().
*   **SafeSEH (Safe Structured Exception Handling)**: Checks the `NO_SEH` flag and the presence of a `SafeSEH` table [src/analysis/hardening.rs:229-249]().
*   **CFG (Control Flow Guard)**: Examines `GUARD_CF` and `GUARD_CF_FUNCTION_TABLE_PRESENT` flags, along with the actual presence of a guard function table [src/analysis/hardening.rs:251-279]().
*   **GS (Stack Canary)**: Checks for the `SecurityCookie` in the load config [src/analysis/hardening.rs:281-291]().
*   **Authenticode Signing**: Verifies the `FORCE_INTEGRITY` flag [src/analysis/hardening.rs:293-303]().

Each finding contributes a `weight` [src/analysis/hardening.rs:57]() to an overall `exposure score` [src/analysis/hardening.rs:120-127](), which is then mapped to an `Exposure` level (Hardened, Moderate, Weak, Bare) [src/analysis/hardening.rs:60-74]().

```mermaid
graph TD
    A[Binary Input] --> B{hardening::run(bin)};
    B -- PE Format --> C{pe_findings(bin, hardening_facts)};
    C --> C1{Check ASLR (DYNAMIC_BASE & .reloc)};
    C1 -- DYNAMIC_BASE & .reloc --> C1a[State: On];
    C1 -- DYNAMIC_BASE, no .reloc --> C1b[State: Partial];
    C1 -- No DYNAMIC_BASE --> C1c[State: Off];
    C --> C2{Check High-entropy ASLR (64-bit & HIGH_ENTROPY_VA)};
    C2 -- 32-bit --> C2a[State: NotApplicable];
    C2 -- 64-bit & HIGH_ENTROPY_VA --> C2b[State: On];
    C2 -- 64-bit, no HIGH_ENTROPY_VA --> C2c[State: Off];
    C --> C3{Check DEP (NX_COMPAT)};
    C3 -- NX_COMPAT --> C3a[State: On];
    C3 -- No NX_COMPAT --> C3b[State: Off];
    C --> C4{Check SafeSEH (NO_SEH & SafeSEH table)};
    C4 -- NO_SEH & SafeSEH table --> C4a[State: On];
    C4 -- NO_SEH, no SafeSEH table --> C4b[State: Partial];
    C4 -- No NO_SEH --> C4c[State: Off];
    C --> C5{Check CFG (GUARD_CF & GUARD_CF_FUNCTION_TABLE_PRESENT)};
    C5 -- GUARD_CF & GUARD_CF_FUNCTION_TABLE_PRESENT --> C5a[State: On];
    C5 -- GUARD_CF, no table --> C5b[State: Partial];
    C5 -- No GUARD_CF --> C5c[State: Off];
    C --> C6{Check GS (SecurityCookie)};
    C6 -- SecurityCookie --> C6a[State: On];
    C6 -- No SecurityCookie --> C6b[State: Off];
    C --> C7{Check Authenticode Signing (FORCE_INTEGRITY)};
    C7 -- FORCE_INTEGRITY --> C7a[State: On];
    C7 -- No FORCE_INTEGRITY --> C7b[State: Off];
    B -- ELF Format --> D{elf_findings(bin, hardening_facts)};
    B -- Mach-O Format --> E{macho_findings(bin, hardening_facts)};
    C,D,E --> F[Collect Findings];
    F --> G[Calculate Total Score];
    G --> H{Map Score to Exposure};
    H --> I[Report (findings, score, exposure, missing, applicable)];
```
Sources: `src/analysis/hardening.rs` [src/analysis/hardening.rs:1-153]()

## Capability Catalog

The capability catalog, defined in `src/analysis/capabilities.rs` [src/analysis/capabilities.rs:1-162](), identifies potential functionalities of a binary by matching imported or dynamic symbol names against a predefined list of `ApiFlag`s [src/analysis/capabilities.rs:7-12](). Each `ApiFlag` has an `api` name, a `category` (e.g., "injection", "network", "theft"), a `why` explanation, and a `weight` [src/analysis/capabilities.rs:8-11]().

The `capabilities::CATALOG` [src/analysis/capabilities.rs:25-162]() is a static array of these flags, covering a wide range of suspicious or interesting APIs across Windows and POSIX environments.

The `capabilities::matches` function [src/analysis/capabilities.rs:172-192]() takes an iterator of symbol names, strips leading underscores (common in Mach-O and some ABIs), and checks if each symbol exists in the `CATALOG`. It returns a deduped list of `Match`es [src/analysis/capabilities.rs:164-169](), sorted by weight.

The `capabilities::cluster` function [src/analysis/capabilities.rs:194-195]() aggregates these matches by category, returning a `BTreeMap` where keys are categories and values are the count of matched APIs within that category. This clustering helps in understanding the overall "attack surface" or intent of the binary.

```mermaid
graph TD
    A[Symbol Names Iterator] --> B{capabilities::matches(symbols)};
    B --> C{Iterate through symbols};
    C --> D{Strip leading underscore (if any)};
    D --> E{Lookup symbol in CATALOG};
    E -- Match Found --> F{Create Match object};
    F --> G{Add to output if not seen};
    G --> H[List of Match objects];
    H --> I{Sort Matches by weight};
    I --> J[Sorted, Deduped Matches];
    J --> K{capabilities::cluster(matches)};
    K --> L{Aggregate Matches by Category};
    L --> M[BTreeMap<Category, Count>];
```
Sources: `src/analysis/capabilities.rs` [src/analysis/capabilities.rs:1-195]()

## Packer/Crypto Signature and Entropy Heuristics

### Signatures

The `src/analysis/signatures.rs` [src/analysis/signatures.rs:1-200]() module is responsible for scanning binary data for known byte sequences that indicate the presence of packers, cryptographic primitives, or embedded file formats.

The `signatures::scan` function [src/analysis/signatures.rs:19-64]() iterates through a list of `fixed_signatures` [src/analysis/signatures.rs:97-100]() and searches for their `needle` byte sequences within the input binary. For each match, a `Hit` [src/analysis/signatures.rs:9-15]() is recorded, including the signature's `name`, `category` (e.g., "crypto", "packer", "embedded"), `offset`, and `section` [src/analysis/signatures.rs:27-33]().

The `fixed_signatures` [src/analysis/signatures.rs:97-100]() are initialized once using an `OnceLock` [src/analysis/signatures.rs:98]() and include:
*   **AES S-boxes and T-tables** [src/analysis/signatures.rs:103-120]()
*   **SHA-1, SHA-256, MD5, CRC32 initialization constants** [src/analysis/signatures.rs:122-164]()
*   **Base64 alphabets** [src/analysis/signatures.rs:167-179]()
*   **Packer markers** like "UPX!" and "MPRESS" [src/analysis/signatures.rs:182-183]()
*   **Embedded format magic bytes** such as ".NET metadata (BSJB)", "PK zip", and "7-Zip" [src/analysis/signatures.rs:186-200]()

Additionally, `signatures::scan` [src/analysis/signatures.rs:19-64]() includes logic to specifically detect embedded PE files by looking for the "MZ" magic bytes and then validating the DOS header's `e_lfanew` field points to a "PE\0\0" signature [src/analysis/signatures.rs:44-60](). The `is_pe_at` function [src/analysis/signatures.rs:68-81]() performs this validation.

### Entropy Heuristics

The `src/analysis/entropy.rs` [src/analysis/entropy.rs:1-21]() module calculates the Shannon entropy of byte sequences. High entropy (close to 8.0 bits per byte) is a strong indicator of compressed, encrypted, or packed data.

The `entropy::entropy` function [src/analysis/entropy.rs:3-21]() computes the Shannon entropy for a given byte slice. It counts byte frequencies, calculates probabilities, and applies the entropy formula.

This entropy calculation is used in `triage::run` [src/analysis/triage.rs:65-79]() to identify high-entropy sections and overlays, contributing to the overall triage score.

```mermaid
graph TD
    A[Binary Bytes] --> B{signatures::scan(bin, bytes)};
    B --> C{Iterate fixed_signatures};
    C --> D{Search for needle in bytes};
    D -- Match Found --> D1[Create Hit (name, category, offset, section, note)];
    D1 --> E[Collect Hits];
    B --> F{Search for "MZ" magic};
    F -- "MZ" Found --> G{is_pe_at(bytes, offset)};
    G -- Valid PE Header --> G1[Create Hit ("embedded PE", "embedded", offset, section, note)];
    G1 --> E;
    E --> H[Sort Hits by offset];
    H --> I[List of Signature Hits];

    J[Binary Data] --> K{entropy::entropy(data)};
    K --> L[Calculate byte frequencies];
    L --> M[Compute Shannon entropy];
    M --> N[Entropy Value (0-8)];
```
Sources: `src/analysis/signatures.rs` [src/analysis/signatures.rs:1-200](), `src/analysis/entropy.rs` [src/analysis/entropy.rs:1-21](), `src/analysis/triage.rs` [src/analysis/triage.rs:65-79]()

## Strings and IOCs

The `src/analysis/strings.rs` [src/analysis/strings.rs:1-221]() module extracts printable strings and identifies Indicators of Compromise (IOCs) within them.

The `strings::extract_located` function [src/analysis/strings.rs:27-31]() extracts both ASCII and UTF-16LE strings from the binary data. It identifies contiguous sequences of printable characters (0x20-0x7f for ASCII, and `lo` byte in 0x20-0x7f with `hi` byte 0 for UTF-16LE) that meet a minimum length requirement. Each extracted string is returned as a `Located` struct [src/analysis/strings.rs:9-17](), which includes its `offset`, `text`, `wide` flag, and raw byte `len`.

The `strings::find_iocs` function [src/analysis/strings.rs:115-168]() takes a list of extracted strings and applies a set of regular expressions to identify various IOC types:
*   URLs [src/analysis/strings.rs:103]()
*   IPv4 addresses [src/analysis/strings.rs:104]()
*   Domains [src/analysis/strings.rs:105]()
*   Email addresses [src/analysis/strings.rs:106]()
*   Windows Registry keys [src/analysis/strings.rs:107]()
*   Windows and Unix file paths [src/analysis/strings.rs:108-109]()
*   GUIDs [src/analysis/strings.rs:110]()
*   Bitcoin addresses [src/analysis/strings.rs:111]()

Each identified IOC is stored as an `Ioc` struct [src/analysis/strings.rs:82-86]() with its `kind` and `value`. The `pats` function [src/analysis/strings.rs:100-112]() initializes these regular expressions using an `OnceLock` [src/analysis/strings.rs:102](). Duplicate IOCs are prevented using a `HashSet` [src/analysis/strings.rs:118](). The `plausible_ip` function [src/analysis/strings.rs:189-206]() filters out unlikely IPv4 addresses (e.g., `0.0.0.0`, `127.x.x.x`, `255.x.x.x`, or those with too many zeros).

The `strings::defang` function [src/analysis/strings.rs:218-221]() provides a mechanism to "defang" IOCs for safe sharing, for example, by replacing "https://" with "hxxps://".

```mermaid
graph TD
    A[Binary Data] --> B{strings::extract_located(data, min_len)};
    B --> C{ascii_run(data, min_len, out)};
    C --> C1[Extract ASCII strings];
    B --> D{utf16_run(data, min_len, out)};
    D --> D1[Extract UTF-16LE strings];
    C1,D1 --> E[List of Located Strings];
    E --> F{strings::find_iocs(strings)};
    F --> G{Initialize Regex Patterns (pats())};
    G --> H{Iterate through Located Strings};
    H --> I{Apply Regex for URL, IP, Domain, Email, RegKey, Path, GUID, BTC};
    I -- Match Found --> J{Create Ioc (kind, value)};
    J --> K{Add to output if not seen (HashSet)};
    K --> L[List of Ioc objects];
    L --> M{Sort IOCs by rank};
    M --> N[Sorted IOCs];
```
Sources: `src/analysis/strings.rs` [src/analysis/strings.rs:1-221]()

## Hashes and Imphash

The `src/analysis/hashes.rs` [src/analysis/hashes.rs:1-68]() module provides functionality to compute various cryptographic hashes of a binary and its PE import hash (imphash).

The `hashes::file_hashes` function [src/analysis/hashes.rs:20-25]() calculates the MD5, SHA-1, and SHA-256 hashes of the entire binary content. These are returned in a `FileHashes` struct [src/analysis/hashes.9-13](). The `sha256_hex` function [src/analysis/hashes.rs:16-18]() provides a convenient way to get just the SHA-256 hash.

The `hashes::imphash` function [src/analysis/hashes.rs:31-60]() computes the PE import hash, a common fingerprint for malware family clustering. This is done by:
1.  Checking if the binary is a PE file and has imports [src/analysis/hashes.rs:32]().
2.  Iterating through each imported DLL (`lib` in `bin.imports`) [src/analysis/hashes.rs:36]().
3.  Stripping common extensions (DLL, SYS, OCX, DRV) from the module name and converting it to lowercase [src/analysis/hashes.rs:37-51]().
4.  For each function imported from that DLL, concatenating the lowercase module name and function name with a dot (e.g., "kernel32.createfilea") [src/analysis/hashes.rs:52-53]().
5.  Joining all these `module.function` strings with commas [src/analysis/hashes.rs:59]().
6.  Calculating the MD5 hash of the resulting string [src/analysis/hashes.rs:59]().

The `hex` helper function [src/analysis/hashes.rs:62-67]() converts byte arrays to hexadecimal strings.

```mermaid
graph TD
    A[Binary Bytes] --> B{hashes::file_hashes(bytes)};
    B --> B1[Calculate MD5];
    B --> B2[Calculate SHA-1];
    B --> B3[Calculate SHA-256];
    B1,B2,B3 --> C[FileHashes (md5, sha1, sha256)];

    D[Binary Object] --> E{hashes::imphash(bin)};
    E -- Not PE or No Imports --> F[Return None];
    E -- PE with Imports --> G{Iterate bin.imports};
    G --> H{Process each imported DLL};
    H --> I{Strip extension, lowercase module name};
    H --> J{Iterate functions in DLL};
    J --> K{Format "module.function" (lowercase)};
    K --> L[Collect formatted strings];
    L --> M{Join strings with ","};
    M --> N{Calculate MD5 of joined string};
    N --> O[Imphash (hex string)];
```
Sources: `src/analysis/hashes.rs` [src/analysis/hashes.rs:1-68]()

## Authenticode Signing Info

The `src/analysis/signing.rs` [src/analysis/signing.rs:1-186]() module extracts summary information from the Authenticode signature block of a PE file without requiring a full ASN.1 parser. It focuses on identifying common names (subjects) and SHA-1 thumbprints of certificates.

The `signing::summarize` function [src/analysis/signing.rs:134-186]() is the entry point. It first checks if a signature region (`bin.sig_region`) exists [src/analysis/signing.rs:135](). If present, it parses the `WIN_CERTIFICATE` entries within this region [src/analysis/signing.rs:146-166](). For each valid certificate blob, it:
1.  Collects all certificate blobs [src/analysis/signing.rs:147]().
2.  Extracts Common Names (CNs) from the DER-encoded certificate data using `common_names` [src/analysis/signing.rs:76-95](). This function specifically looks for the `2.5.4.3` OID attribute and its string value.
3.  Identifies plausible X.509 certificates within the collected blobs using `certificates` [src/analysis/signing.rs:100-121](), which looks for `SEQUENCE`s containing other `SEQUENCE`s (TBSCertificate).
4.  Computes the SHA-1 thumbprint for each identified certificate using `sha1_hex` [src/analysis/signing.rs:123-131]().

The results are aggregated into a `SigningSummary` struct [src/analysis/signing.rs:23-32](), which includes whether the file is `signed`, the number of `entries`, a deduped list of `subjects` (Common Names), and a deduped list of `thumbprints`.

Helper functions `der_len` [src/analysis/signing.rs:35-49]() and `der_content` [src/analysis/signing.rs:51-71]() are used for basic DER length and content parsing.

```mermaid
graph TD
    A[Binary Object] --> B{signing::summarize(bin, bytes)};
    B -- No sig_region --> C[Return Default SigningSummary];
    B -- sig_region Present --> D{Extract raw signature bytes};
    D --> E{Parse WIN_CERTIFICATE entries};
    E --> F[Collect all certificate blobs];
    F --> G{common_names(all_blobs)};
    G --> G1[Extract Common Names (2.5.4.3 OID)];
    G1 --> H[Deduped Subjects];
    F --> I{certificates(all_blobs)};
    I --> I1[Identify X.509 certificate structures];
    I1 --> J{For each certificate, sha1_hex(cert)};
    J --> J1[Compute SHA-1 thumbprint];
    J1 --> K[Deduped Thumbprints];
    H,K,E --> L[SigningSummary (signed, entries, subjects, thumbprints)];
```
Sources: `src/analysis/signing.rs` [src/analysis/signing.rs:1-186]()

---

# Page: Kernel Driver and BYOVD Analysis

# Kernel Driver and BYOVD Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/loldrivers.json](data/loldrivers.json)
- [scripts/gen-loldrivers.mjs](scripts/gen-loldrivers.mjs)
- [scripts/gen-ntordinals.mjs](scripts/gen-ntordinals.mjs)
- [src/analysis/disasm.rs](src/analysis/disasm.rs)
- [src/analysis/driver.rs](src/analysis/driver.rs)
- [src/analysis/ktypes.rs](src/analysis/ktypes.rs)
- [src/analysis/loldrivers.rs](src/analysis/loldrivers.rs)
- [src/analysis/nt_ordinals.rs](src/analysis/nt_ordinals.rs)
- [src/analysis/ntapi.rs](src/analysis/ntapi.rs)

</details>



This page details the kernel driver analysis capabilities within `knife`, focusing on identifying potential Bring-Your-Own-Vulnerable-Driver (BYOVD) primitives. The analysis pipeline transforms generic binary analysis outputs into actionable insights for driver auditing. This includes identifying exposed device names, IRP dispatch tables, decoding IOCTLs, leveraging kernel type information and NT API ordinals, and matching against a dataset of known vulnerable drivers.

## Driver Analysis Overview

The `driver` module in `knife` is designed to answer specific questions relevant to kernel driver security audits. It identifies:
*   Whether a binary is a native-subsystem kernel module and its imports.
*   The devices and symbolic links it exposes, and their accessibility.
*   Which IRP major functions it dispatches and their corresponding handlers.
*   The IOCTL codes handled by dispatch routines, including buffering methods (`METHOD_BUFFERED`, `DIRECT`, `NEITHER`).
*   The usage of kernel primitives (e.g., physical memory mapping, arbitrary read/write, driver loaders, callbacks) and their call sites.

The analysis reuses existing `sinks` functionality for symbolic parts, ensuring consistency between general security audits and driver-specific checks. IRP/IOCTL recovery involves a linear scan of entry/handler functions, as these often manifest as store/compare patterns rather than complex control flow.

Sources: [src/analysis/driver.rs:1-15]()

## Device Names and Symbolic Links

The analysis identifies device objects and symbolic links created by the driver. This is crucial for understanding the attack surface exposed to user-mode applications. A `Device` struct captures the name, address, width, number of cross-references (`xrefs`), and whether the device was explicitly created via an API call like `IoCreateDevice` or `IoCreateSymbolicLink`.

Sources: [src/analysis/driver.rs:126-136]()

## IRP Dispatch Tables

Windows drivers handle I/O requests through IRP (I/O Request Packet) dispatch routines. The `knife` analysis identifies these dispatch tables, specifically the `MajorFunction` array within the `_DRIVER_OBJECT` structure. It extracts the major function code, the handler's address, and the instruction that loads the handler pointer into the `MajorFunction` table.

The `irp_name` function [src/analysis/driver.rs:56-57]() maps IRP major function codes to their symbolic names (e.g., `IRP_MJ_CREATE`, `IRP_MJ_DEVICE_CONTROL`). The `dispatch_name` function [src/analysis/driver.rs:60-73]() provides a transport-protocol display name for common dispatch handlers.

The `_DRIVER_OBJECT` structure layout, including the `MajorFunction` array at offset `0x70`, is defined in `src/analysis/ktypes.rs`.

Sources: [src/analysis/driver.rs:139-150](), [src/analysis/driver.rs:56-57](), [src/analysis/driver.rs:60-73](), [src/analysis/ktypes.rs:46-62]()

### IRP Dispatch Table Recovery Flow

The process of recovering IRP dispatch handlers involves:
1.  Identifying writes to the `MajorFunction` array within a `_DRIVER_OBJECT`.
2.  Extracting the major function index and the address of the handler function.
3.  Annotating the instruction that performs the assignment.

```mermaid
graph TD
    A[Start Driver Analysis] --> B{Identify _DRIVER_OBJECT};
    B --> C{Scan for writes to DRIVER_OBJECT.MajorFunction};
    C --> D{Extract MajorFunction Index};
    C --> E{Extract Handler Address};
    C --> F{Record Loader Instruction Address};
    D --> G[Map Index to IRP_MJ_* Name];
    E --> H[Create IrpHandler Object];
    G --> H;
    F --> H;
    H --> I[Add IrpHandler to Report];
    I --> J[End];
```
**Diagram: IRP Dispatch Table Recovery Flow**

Sources: [src/analysis/driver.rs:139-150](), [src/analysis/ktypes.rs:46-62]()

## IOCTL Decoding

IOCTL (I/O Control) codes are used by user-mode applications to communicate with kernel drivers. The analysis decodes these codes, breaking them down into `DeviceType`, `Function`, `Method`, and `Access` components using the `decode_ctl` function [src/analysis/driver.rs:37-45](). The `method_name` function [src/analysis/driver.rs:47-54]() provides a human-readable name for the buffering method.

The `_IO_STACK_LOCATION` structure, particularly its `Parameters.DeviceIoControl` member, is critical for understanding how IOCTL handlers access input and output buffers. The `ioctl_param_hints` function [src/analysis/driver.rs:82-100]() identifies which fields of this structure are accessed within an IOCTL handler, providing valuable context for vulnerability analysis.

Sources: [src/analysis/driver.rs:173-181](), [src/analysis/driver.rs:37-45](), [src/analysis/driver.rs:47-54](), [src/analysis/driver.rs:82-100](), [src/analysis/ktypes.rs:64-75]()

## Kernel Types, NTAPI, and NT Ordinals

`knife` incorporates knowledge of Windows kernel-mode types and APIs to enrich the analysis.

### Kernel Types (`ktypes.rs`)

The `src/analysis/ktypes.rs` module defines layouts for critical Windows kernel structures like `_UNICODE_STRING`, `_LIST_ENTRY`, `_DRIVER_OBJECT`, and `_IO_STACK_LOCATION`. These definitions allow `knife` to interpret raw memory offsets as named fields, improving readability and analysis accuracy. For example, an access to `rbx + 0xE0` might be identified as `DriverObject->MajorFunction[14]`.

Sources: [src/analysis/ktypes.rs:1-11](), [src/analysis/ktypes.rs:31-75]()

### NTAPI Catalog (`ntapi.rs`)

The `src/analysis/ntapi.rs` module contains a catalog of kernel-mode APIs, categorized by the primitive they expose (e.g., "physical-mem", "kernel-rw", "loader", "callback", "device"). Each entry includes the API name, its class, a descriptive note, and a severity score. This catalog is used to identify potential BYOVD primitives and other interesting kernel capabilities.

```mermaid
graph TD
    subgraph "Kernel API Catalog (src/analysis/ntapi.rs)"
        A[MmMapIoSpace] --> B{Class: physical-mem};
        B --> C{Severity: 3};
        A --> D[MmCopyVirtualMemory];
        D --> E{Class: kernel-rw};
        E --> F{Severity: 3};
        A --> G[IoCreateDevice];
        G --> H{Class: device};
        H --> I{Severity: 2};
        A --> J[NtLoadDriver];
        J --> K{Class: loader};
        K --> L{Severity: 3};
    end
    subgraph "Driver Analysis (src/analysis/driver.rs)"
        M[Scan Driver for API Calls] --> N{Match against KERNEL_CATALOG};
        N --> O[Report Primitive Usage];
    end
    B -- "Identifies" --> N;
    E -- "Identifies" --> N;
    H -- "Identifies" --> N;
    K -- "Identifies" --> N;
```
**Diagram: Kernel API Catalog and Driver Analysis Integration**

Sources: [src/analysis/ntapi.rs:1-99]()

### NT Ordinals (`nt_ordinals.rs`)

Some kernel modules, particularly stripped drivers, may import functions by ordinal rather than by name. The `src/analysis/nt_ordinals.rs` module provides a mapping from module name and ordinal to API name. This data is generated by `scripts/gen-ntordinals.mjs` by parsing the export directories of system DLLs like `ntoskrnl.exe` and `ndis.sys` on the development machine. This ensures that even ordinally imported functions are correctly identified and analyzed.

Sources: [src/analysis/nt_ordinals.rs:1-117](), [scripts/gen-ntordinals.mjs:1-147]()

## loldrivers.io Dataset and Generator Script

`knife` includes a bundled snapshot of the Living-Off-the-Land Drivers (loldrivers.io) project, which lists known vulnerable and malicious drivers. This dataset allows `knife` to identify if a scanned driver matches a known bad sample by its SHA-256 hash.

The `data/loldrivers.json` file contains a compact, offline representation of this dataset. Each entry in the JSON includes the SHA-256 hash, original filename, vendor, product, category (e.g., "vulnerable driver", "malicious"), and signer information.

Sources: [data/loldrivers.json:1-170]()

### Dataset Generation (`gen-loldrivers.mjs`)

The `scripts/gen-loldrivers.mjs` script is responsible for generating the `data/loldrivers.json` snapshot. It fetches data from the loldrivers.io public JSON API, processes it, and outputs a filtered, sorted list of vulnerable/malicious driver entries. The script extracts relevant fields such as SHA-256, filename, vendor, product, category, and signer information, ensuring that only unique SHA-256 entries are included.

```mermaid
graph TD
    A[loldrivers.io Public JSON API] --> B{scripts/gen-loldrivers.mjs};
    B -- "Fetches and Parses" --> C[Raw JSON Data];
    C --> D{Filter by SHA256 and Uniqueness};
    D --> E{Extract: sha256, file, vendor, product, category, signer};
    E --> F[Sort by SHA256];
    F --> G[data/loldrivers.json];
    G -- "Bundled into knife" --> H[src/analysis/loldrivers.rs];
    H --> I[Lookup by SHA-256];
```
**Diagram: loldrivers.io Dataset Generation and Integration**

Sources: [scripts/gen-loldrivers.mjs:1-50](), [src/analysis/loldrivers.rs:1-48]()

---

# Page: Workspace, Database and Stable API

# Workspace, Database and Stable API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/api.rs](src/api.rs)
- [src/api/binary_summary.rs](src/api/binary_summary.rs)
- [src/workspace.rs](src/workspace.rs)

</details>



This section provides a high-level overview of how `knife` manages session state, persists user annotations, and exposes its analysis capabilities through a stable API facade. The core idea is to provide a consistent environment for analysis across different front-ends, while allowing users to save and load their work.

The `Session` object [src/workspace.rs:9-14]() encapsulates the current state of an analysis, including the loaded binary, its raw bytes, the associated database for annotations, and the results of the analysis engine. This session is central to all operations within `knife`.

User-generated data, such as notes, renamed symbols, or even binary patches, are stored persistently in a database. This ensures that analysis progress is not lost between sessions.

Finally, a stable API facade, located in `src/api/` [src/api.rs:10-24](), provides a presentation-neutral interface for querying analysis results. This allows various front-ends (CLI, TUI, MCP server) to interact with the analysis engine consistently without depending on internal implementation details.

## Session and Annotation Database

The `workspace::Session` [src/workspace.rs:9-14]() is the central object representing an analyzed binary and its associated state. When a binary is opened, `Session::open` [src/workspace.rs:19-44]() reads the file, parses it, and loads or creates a `db::Db` [src/workspace.rs:13]() instance. This database stores persistent annotations and staged patches.

The `db::Db` [src/workspace.rs:13]() uses the SHA-256 hash of the original binary as a key to ensure that annotations are tied to a specific version of the file. Before analysis, any staged patches from the database are applied to the binary's bytes [src/workspace.rs:24](), allowing users to modify the binary's content persistently. The analysis engine then operates on this potentially patched version of the binary. The `ANALYSIS_BUDGET` parameter, passed to `Session::open` [src/workspace.rs:19](), controls the computational resources allocated for the analysis, preventing unbounded execution.

For details, see [Session and Annotation Database](#4.1).

### Session Lifecycle Diagram
```mermaid
graph TD
    A[User opens file "foo.exe"] --> B{Session::open("foo.exe", ...)}
    B --> C[Read "foo.exe" bytes]
    C --> D[Calculate SHA256 of original bytes]
    D --> E[db::Db::load(sha256, ...)]
    E --> F{Are there staged patches?}
    F -- Yes --> G[Apply patches to original bytes]
    F -- No --> H[Use original bytes]
    G --> I[formats::analyze(patched bytes)]
    H --> I
    I --> J[cache::load_or_analyze(binary, bytes, budget, db, workspace_sha256)]
    J --> K[Return Session { bin, bytes, db, an }]
    K --> L[Front-end (CLI/TUI/MCP) uses Session]
```
Sources:
- [src/workspace.rs:9-44]()
- [src/workspace.rs:52-76]()

## src/api Facade Modules

The `src/api` directory [src/api.rs:10-24]() contains a collection of modules that define the stable, presentation-neutral query types for `knife` front-ends. This facade acts as a contract, ensuring that front-ends can interact with the analysis engine without being tightly coupled to its internal implementation details.

Each module within `src/api` corresponds to a specific domain of information or functionality, such as `binary_summary` [src/api/binary_summary.rs:1-2]() for high-level binary information, `listing` for disassembly views, `references` for cross-references, and `patches` for managing binary modifications. These modules expose data structures (e.g., `BinarySummary` [src/api/binary_summary.rs:127-148]()) and functions (e.g., `BinarySummary::from_session` [src/api/binary_summary.rs:151-208]()) that serialize and deserialize cleanly, making them suitable for various communication protocols (e.g., JSON-RPC for the MCP server). The `api_boundary` contract tests [CONTRIBUTING.md:13]() ensure the stability and correctness of this interface.

For details, see [src/api Facade Modules](#4.2).

### API Facade Structure
```mermaid
graph TD
    A[Front-End (CLI/TUI/MCP)] --> B[src/api Facade]
    B --> B1[binary_summary.rs]
    B --> B2[listing.rs]
    B --> B3[references.rs]
    B --> B4[graphs.rs]
    B --> B5[symbols.rs]
    B --> B6[edits.rs]
    B --> B7[patches.rs]
    B --> B8[persistence.rs]
    B --> B9[navigation.rs]
    B --> B10[risk_signals.rs]
    B --> B11[driver_surface.rs]
    B --> B12[kernel_types.rs]
    B --> B13[facts.rs]
    B --> B14[bookmarks.rs]
    B1 -- "BinarySummary" --> C[workspace::Session]
    B2 -- "ListingEntry" --> C
    B3 -- "Reference" --> C
    C --> D[analysis::Engine]
    C --> E[db::Db]

    subgraph "src/api Modules"
        B1
        B2
        B3
        B4
        B5
        B6
        B7
        B8
        B9
        B10
        B11
        B12
        B13
        B14
    end
```
Sources:
- [src/api.rs:1-24]()
- [src/api/binary_summary.rs:127-148]()
- [src/api/binary_summary.rs:151-208]()
- [CONTRIBUTING.md:13]()

---

# Page: Session and Annotation Database

# Session and Annotation Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/db.rs](src/db.rs)
- [src/workspace.rs](src/workspace.rs)

</details>



This page details the `workspace::Session` lifecycle and the `db::Db` annotation database. The `Session` struct encapsulates the loaded binary, its raw bytes, the analysis results, and the persistent annotation database. The `db::Db` acts as a SHA-256-keyed store for user-defined annotations such as names, notes, prototypes, types, variables, bookmarks, and staged patches. These annotations are crucial for maintaining analyst work across different sessions and even different builds of the same binary.

## Session Lifecycle

The `workspace::Session` struct [src/workspace.rs:9-14]() represents a loaded and analyzed binary with all its associated data. It holds the parsed `Binary` model, the raw `bytes` of the file (potentially modified by staged patches), the `db::Db` containing user annotations, and the `engine::Analysis` results.

The primary entry point for creating a session is the `Session::open` function [src/workspace.rs:19-44](). This function performs the following steps:
1.  **Read Original File**: Reads the target file from disk [src/workspace.rs:20]().
2.  **Initial Binary Analysis**: Parses the original bytes into a `formats::Binary` model [src/workspace.rs:21]().
3.  **Calculate SHA-256**: Computes the SHA-256 hash of the original file. This hash is used to key the annotation database, ensuring that annotations are associated with the specific content of the binary, not just its path [src/workspace.rs:22]().
4.  **Load Annotation Database**: Loads the `db::Db` associated with the binary's SHA-256 hash. If a `db_path` is provided, it will attempt to load from there; otherwise, it will use a default location [src/workspace.rs:23]().
5.  **Apply Staged Patches**: Applies any `PatchEntry` records stored in the `db::Db` to the original binary bytes. This creates a modified version of the binary that will be used for analysis [src/workspace.rs:24]().
6.  **Re-analyze if Patched**: If patches were applied, the modified bytes are re-parsed into a `formats::Binary` model to reflect the changes [src/workspace.rs:25-29]().
7.  **Architecture Check**: Verifies that the binary's architecture is supported for disassembly (x86, x64, or AArch64) [src/workspace.rs:30-35]().
8.  **Compute Workspace SHA-256**: Calculates the SHA-256 hash of the *patched* bytes. This hash is used for caching analysis results [src/workspace.rs:36]().
9.  **Load or Analyze**: Either loads cached analysis results or performs a fresh analysis using `cache::load_or_analyze`. This step respects the `budget` parameter, which limits the computational resources spent on analysis [src/workspace.rs:37]().
10. **Return Session**: Constructs and returns the `Session` object [src/workspace.rs:38-43]().

```mermaid
graph TD
    A[Session::open(file, db_path, budget, need)] --> B{Read file `file`}
    B --> C[formats::analyze(original_bytes)]
    C --> D[hashes::sha256_hex(original_bytes)]
    D --> E[db::Db::load(original_sha256, file, db_path)]
    E --> F{db.apply_patches(original_bytes)}
    F --> G{Patches applied?}
    G -- Yes --> H[formats::analyze(patched_bytes)]
    G -- No --> I[bin = original_bin]
    H --> J[Check disasm::supported(bin.arch)]
    I --> J
    J -- Supported --> K[hashes::sha256_hex(patched_bytes)]
    J -- Not Supported --> L[Error: Unsupported Architecture]
    K --> M[cache::load_or_analyze(bin, patched_bytes, budget, db, workspace_sha256)]
    M --> N[Return Session { bin, bytes, db, an }]
```
Title: `workspace::Session::open` Data Flow
Sources: [src/workspace.rs:19-44]()

The `ANALYSIS_BUDGET` is a crucial concept here, controlling the depth and breadth of the analysis performed by the `engine::Analysis`. It prevents unbounded computation, especially for large or complex binaries.

A test case `shared_session_applies_persistent_patch_before_analysis` [src/workspace.rs:51-77]() demonstrates this lifecycle, showing how a staged patch is applied before analysis, and the resulting `session.bytes` reflect the modification.

Sources:
- [src/workspace.rs:9-14]()
- [src/workspace.rs:19-44]()
- [src/workspace.rs:51-77]()

## Annotation Database (`db::Db`)

The `db::Db` struct [src/db.rs:190-207]() is the core component for persisting analyst-supplied facts and annotations. It is designed with three key principles [src/db.rs:8-20]():
1.  **Content-keyed**: The database is identified by the SHA-256 hash of the *original* binary content. This ensures that annotations remain relevant even if the file is moved or renamed, and prevents applying incorrect annotations to different builds of the same file.
2.  **Base-relative addresses**: All addresses stored in the database are offsets from the image base. This makes the annotations robust against rebasing of the binary.
3.  **Human-readable format**: The database file is designed to be easily readable and editable by hand, facilitating diffing, sharing, and manual adjustments.

The `db::Db` struct holds various collections of annotations:
*   `sha256`: The SHA-256 hash of the original binary [src/db.rs:191]().
*   `file`: The last known path of the target binary (informational) [src/db.rs:192]().
*   `names`: A `BTreeMap` mapping base-relative addresses to user-defined names [src/db.rs:194]().
*   `notes`: A `BTreeMap` mapping base-relative addresses to user-defined notes [src/db.rs:196]().
*   `bookmarks`: A `BTreeSet` of base-relative addresses marked as bookmarks [src/db.rs:198]().
*   `fields`: A `BTreeMap` storing user-defined structure fields, keyed by type name and then by signed byte offset [src/db.rs:200]().
*   `bindings`: A `BTreeMap` mapping `(function_entry_address, IR_base_identity)` to a user-defined type [src/db.rs:202]().
*   `variables`: A `BTreeMap` mapping `(function_entry_address, stable_IR_identity)` to an analyst-facing source-style name [src/db.rs:204]().
*   `prototypes`: A `BTreeMap` mapping base-relative function entry addresses to `UserPrototype` definitions [src/db.rs:206]().
*   `patches`: A collection of `PatchRun` objects representing staged modifications to the binary [src/db.rs:207]().

### On-Disk Representation

The `db::Db` is serialized to disk using `serde` into an `OnDisk` struct [src/db.rs:166-187](). This `OnDisk` struct contains vectors of specific entry types, each designed for human readability and easy parsing.

*   `Entry`: Stores `at` (base-relative address as hex string), `name`, and `note` [src/db.rs:38-46]().
*   `FieldEntry`: Stores `type_name`, `offset` (signed byte offset as hex string), `name`, and optional `data_type` [src/db.rs:49-57]().
*   `BindingEntry`: Stores `function` (base-relative function entry address), `base` (IR base identity), and `type_name` [src/db.rs:60-67]().
*   `VariableEntry`: Stores `function` (base-relative function entry address), `base` (stable IR identity), and `name` (analyst-facing name) [src/db.rs:70-77]().
*   `PrototypeEntry`: Stores `function` (base-relative function entry address), `returns` type, and `params` (list of parameter types) [src/db.rs:80-86]().
*   `PatchEntry`: Stores `offset` (file offset as hex string), `original` bytes (hex string), and `bytes` (replacement bytes as hex string) [src/db.rs:89-96]().
*   `TypeLibrary`: A container for `LibraryType` definitions, used for importing types [src/db.rs:99-103]().
*   `LibraryType`: Defines a type with a `name` and a list of `LibraryField`s [src/db.rs:106-110]().
*   `LibraryField`: Defines a field within a `LibraryType`, including `offset`, `name`, and optional `data_type` [src/db.rs:113-118]().

```mermaid
classDiagram
    direction LR
    class Db {
        +String sha256
        +String file
        +BTreeMap~u64, String~ names
        +BTreeMap~u64, String~ notes
        +BTreeSet~u64~ bookmarks
        +BTreeMap~String, BTreeMap~i64, UserField~~ fields
        +BTreeMap~(u64, String), String~ bindings
        +BTreeMap~(u64, String), String~ variables
        +BTreeMap~u64, UserPrototype~ prototypes
        +Vec~PatchRun~ patches
    }

    class OnDisk {
        +String sha256
        +String file
        +Vec~Entry~ entries
        +Vec~String~ bookmarks
        +Vec~FieldEntry~ fields
        +Vec~BindingEntry~ bindings
        +Vec~VariableEntry~ variables
        +Vec~PrototypeEntry~ prototypes
        +Vec~PatchEntry~ patches
    }

    class Entry {
        +String at
        +String name
        +String note
    }

    class FieldEntry {
        +String type_name
        +String offset
        +String name
        +Option~String~ data_type
    }

    class BindingEntry {
        +String function
        +String base
        +String type_name
    }

    class VariableEntry {
        +String function
        +String base
        +String name
    }

    class PrototypeEntry {
        +String function
        +String returns
        +Vec~String~ params
    }

    class PatchEntry {
        +String offset
        +String original
        +String bytes
    }

    class UserPrototype {
        +String returns
        +Vec~String~ params
    }

    class UserField {
        +String name
        +Option~String~ data_type
    }

    class PatchRun {
        +u64 offset
        +Vec~u8~ original
        +Vec~u8~ bytes
    }

    Db "1" -- "1" OnDisk : serializes/deserializes
    OnDisk "1" -- "*" Entry : contains
    OnDisk "1" -- "*" FieldEntry : contains
    OnDisk "1" -- "*" BindingEntry : contains
    OnDisk "1" -- "*" VariableEntry : contains
    OnDisk "1" -- "*" PrototypeEntry : contains
    OnDisk "1" -- "*" PatchEntry : contains
    Db "1" -- "*" UserPrototype : uses
    Db "1" -- "*" UserField : uses
    Db "1" -- "*" PatchRun : uses
```
Title: `db::Db` and `OnDisk` Structure
Sources:
- [src/db.rs:38-46]()
- [src/db.rs:49-57]()
- [src/db.rs:60-67]()
- [src/db.rs:70-77]()
- [src/db.rs:80-86]()
- [src/db.rs:89-96]()
- [src/db.rs:99-103]()
- [src/db.rs:106-110]()
- [src/db.rs:113-118]()
- [src/db.rs:166-187]()
- [src/db.rs:190-207]()

Sources:
- [src/db.rs:8-20]()
- [src/db.rs:38-46]()
- [src/db.rs:49-57]()
- [src/db.rs:60-67]()
- [src/db.rs:70-77]()
- [src/db.rs:80-86]()
- [src/db.rs:89-96]()
- [src/db.rs:99-103]()
- [src/db.rs:106-110]()
- [src/db.rs:113-118]()
- [src/db.rs:166-187]()
- [src/db.rs:190-207]()

---

# Page: src/api Facade Modules

# src/api Facade Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/MCP.md](docs/MCP.md)
- [src/api.rs](src/api.rs)
- [src/api/binary_summary.rs](src/api/binary_summary.rs)
- [src/api/listing.rs](src/api/listing.rs)
- [src/formats/elf_headers.rs](src/formats/elf_headers.rs)
- [src/tools.rs](src/tools.rs)
- [tests/api_boundary.rs](tests/api_boundary.rs)

</details>



The `src/api` directory contains a set of stable, presentation-neutral query types that act as a facade over the core analysis engine. This design allows front-ends (like the CLI, TUI, and MCP server) to interact with the analysis results without needing to understand the internal complexities of the `knife` codebase. Each module within `src/api` corresponds to a specific type of query or data representation, ensuring a clear contract between the analysis engine and its consumers.

This page details the purpose and scope of each module within `src/api`, explaining their implementation, data flow, and key structures. It also touches upon the `api_boundary` contract tests, which validate the stability and correctness of this API layer.

## API Facade Overview

The `src/api` facade provides a structured way to access various analysis results. This approach ensures that changes in the internal analysis engine do not directly break front-end applications, as long as the API contract remains stable. The modules are designed to return structured JSON, making them suitable for machine-readable consumption by external tools or other components.

```mermaid
graph TD
    subgraph "Analysis Engine (src/analysis)"
        A[Disassembly]
        B[Function Recovery]
        C[Graph Construction]
        D[Decompilation]
        E[Security Analysis]
    end

    subgraph "API Facade (src/api)"
        F[binary_summary]
        G[listing]
        H[references]
        I[graphs]
        J[symbols]
        K[edits]
        L[patches]
        M[persistence]
        N[navigation]
        O[risk_signals]
        P[driver_surface]
        Q[kernel_types]
        R[facts]
        S[bookmarks]
        T[elf_headers]
    end

    subgraph "Front Ends"
        U[CLI]
        V[TUI]
        W[MCP Server]
    end

    A --> F
    B --> F
    C --> I
    D --> G
    E --> O
    P --> F
    Q --> P
    R --> K
    S --> K
    T --> F

    F --> U
    G --> U
    H --> U
    I --> U
    J --> U
    K --> U
    L --> U
    M --> U
    N --> U
    O --> U
    P --> U
    Q --> U
    R --> U
    S --> U
    T --> U

    F --> V
    G --> V
    H --> V
    I --> V
    J --> V
    K --> V
    L --> V
    M --> V
    N --> V
    O --> V
    P --> V
    Q --> V
    R --> V
    S --> V
    T --> V

    F --> W
    G --> W
    H --> W
    I --> W
    J --> W
    K --> W
    L --> W
    M --> W
    N --> W
    O --> W
    P --> W
    Q --> W
    R --> W
    S --> W
    T --> W
```
Sources: [src/api.rs:10-24](), [src/tools.rs:8-14]()

The `src/api` module itself defines `TargetIdentity` [src/api.rs:27-43](), which provides a high-level summary of the loaded binary, including its path, SHA256 hash, format, architecture, and function recovery statistics. This structure is populated from a `Session` object [src/api.rs:46-61]().

## `binary_summary` Module

The `binary_summary` module provides a comprehensive overview of the analyzed binary. This includes basic file information, security mitigations, malware triage verdicts, code signing details, and inferred capabilities.

Key structures and functions:
*   `BinarySummary`: The main structure encapsulating all summary information [src/api/binary_summary.rs:127-148](). It includes fields like `path`, `format`, `architecture`, `bits`, `size`, `image_base`, `entry`, `subsystem`, `is_library`, `is_stripped`, `functions_recovered`, `functions_named`, `recovery_truncated`, `sections`, `hashes`, `mitigations`, `triage`, `signing`, and `capabilities`.
*   `ImageAddress`: An enum representing either an `Rva` (Relative Virtual Address) or `StaticVa` (Static Virtual Address), depending on the binary format [src/api/binary_summary.rs:10-15](). This abstraction handles the differences between PE (RVA-based) and ELF/Mach-O (StaticVA-based) addressing.
*   `SectionSummary`: Details about each section in the binary, including its name, address, virtual size, flags, entropy, and file offsets [src/api/binary_summary.rs:39-48]().
*   `BinaryHashes`: Contains MD5, SHA1, SHA256, and imphash values for the binary [src/api/binary_summary.rs:70-75]().
*   `MitigationSummary` and `MitigationsSummary`: Describe the exploit mitigation posture of the binary, such as ASLR, DEP/NX, stack canary, etc. [src/api/binary_summary.rs:78-93]().
*   `TriageSummary`: Provides a malware triage verdict and the signals that contributed to it [src/api/binary_summary.rs:102-107]().
*   `SigningSummary`: Summarizes code signing information, including whether the binary is signed, the number of entries, subjects, thumbprints, and the location of the signature region [src/api/binary_summary.rs:110-118]().
*   `CapabilitySummary`: Lists behavioral capabilities inferred from imports and exports, grouped by category [src/api/binary_summary.rs:121-124]().
*   `BinarySummary::from_session(session: &Session)`: This constructor populates a `BinarySummary` from a `Session` object, performing various analysis steps like hash calculation, hardening checks, capability matching, and triage [src/api/binary_summary.rs:151-208]().

Data Flow:
The `BinarySummary` is constructed by aggregating results from several analysis modules:
1.  `hashes::file_hashes` for `BinaryHashes`.
2.  `hardening::run` for `MitigationsSummary`.
3.  `capabilities::matches` for `CapabilitySummary`.
4.  `triage::run` for `TriageSummary`.
5.  `signing::summarize` for `SigningSummary`.
6.  `sections` function for `SectionSummary` [src/api/binary_summary.rs:50-67]().

```mermaid
graph TD
    subgraph "Analysis Engine"
        A[hashes::file_hashes]
        B[hardening::run]
        C[capabilities::matches]
        D[triage::run]
        E[signing::summarize]
        F[sections (internal)]
    end

    subgraph "API Facade (binary_summary)"
        G[BinarySummary::from_session]
        H[BinarySummary]
        I[BinaryHashes]
        J[MitigationsSummary]
        K[CapabilitySummary]
        L[TriageSummary]
        M[SigningSummary]
        N[SectionSummary]
    end

    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G

    G --> H
    H --> I
    H --> J
    H --> K
    H --> L
    H --> M
    H --> N
```
Sources: [src/api/binary_summary.rs:1-291]()

## `listing` Module

The `listing` module provides functionality for generating various forms of linear listings of the binary's content, including disassembly, pseudocode, strings, and raw hex dumps. It's designed for interactive front-ends that need to display the binary's contents in a structured way.

Key structures and functions:
*   `ListingLine`: An enum representing a single line in a disassembly or data listing. It can be a `Label`, `Instruction`, or `Data` line [src/api/listing.rs:77-93]().
*   `ListingAnnotation` and `ListingAnnotationKind`: Used to attach additional context (notes, symbols, locals, hints) to listing lines [src/api/listing.rs:60-73]().
*   `PseudocodeLine`: Represents a line of decompiled pseudocode [src/api/listing.rs:54-57]().
*   `StringSummary`: Details about a discovered string literal, including its address, file offset, text, length, and number of references [src/api/listing.rs:146-156]().
*   `StringQuery`: Parameters for filtering string searches (e.g., `text_contains`, `referenced_only`, `limit`) [src/api/listing.rs:159-163]().
*   `string_summaries`: Function to query and filter string literals from the session [src/api/listing.rs:4-38]().
*   `LinearLocation`: An enum to specify a location either by `FileOffset` or `StaticVa` [src/api/listing.rs:166-170]().
*   `LinearRow`: An enum representing a row in a linear view, which can be a `Region`, `Label`, `Function`, `Instruction`, or `Data` [src/api/listing.rs:183-215]().
*   `LinearQuery`: Parameters for querying linear views, specifying a starting `file_offset` or `address` and a `maximum_rows` [src/api/listing.rs:218-222]().
*   `ListingIndex`: A central structure for querying various listing types. It provides methods like `disassemble`, `decompile`, `strings`, `linear_view`, and `file_hex_window` [tests/api_boundary.rs:147]().

Data Flow:
The `listing` module primarily interacts with the `analysis::engine` and `analysis::strings` modules to retrieve raw data, which it then formats into presentation-ready structures. For example, `string_summaries` uses `analysis.xrefs_to` and `engine::va_to_off` to enrich string data [src/api/listing.rs:17-30]().

```mermaid
graph TD
    subgraph "Analysis Engine"
        A[engine::Analysis]
        B[engine::Function]
        C[analysis::strings::Located]
        D[disasm::disassemble_function]
        E[ir::decompile_function]
    end

    subgraph "API Facade (listing)"
        F[ListingIndex]
        G[string_summaries]
        H[ListingLine]
        I[PseudocodeLine]
        J[StringSummary]
        K[LinearRow]
    end

    A --> G
    C --> G
    F -- "disassemble" --> D
    F -- "decompile" --> E
    F -- "strings" --> G

    G --> J
    D --> H
    E --> I
    F -- "linear_view" --> K
```
Sources: [src/api/listing.rs:1-223](), [tests/api_boundary.rs:147-194]()

## `references` Module

The `references` module is responsible for querying cross-references (xrefs) within the binary. Xrefs indicate where a particular address or function is referenced from (callers) or where it references to (callees).

Key structures and functions:
*   `XrefDirection`: An enum to specify the direction of the cross-reference query: `From` (callees) or `To` (callers) [tests/api_boundary.rs:111]().
*   `navigation::xrefs(session: &Session, address: StaticVa, direction: XrefDirection)`: This function retrieves cross-references for a given address and direction. It's part of the `navigation` module but directly relates to reference queries [tests/api_boundary.rs:111-112]().

Data Flow:
The `xrefs` function directly queries the `session.an.xrefs_to` and `session.an.xrefs_from` maps, which are populated during the analysis phase.

```mermaid
graph TD
    subgraph "Analysis Engine"
        A[session.an.xrefs_to]
        B[session.an.xrefs_from]
    end

    subgraph "API Facade (references/navigation)"
        C[navigation::xrefs]
        D[XrefDirection]
    end

    C -- "direction: To" --> A
    C -- "direction: From" --> B
```
Sources: [tests/api_boundary.rs:111-126]()

## `graphs` Module

The `graphs` module provides functionality to extract graph-based representations of the binary, such as Control Flow Graphs (CFGs) and Call Graphs. These graphs are crucial for understanding program structure and control flow.

Key structures and functions:
*   `GraphKind`: An enum to specify the type of graph, e.g., `CallGraph` or `ControlFlowGraph` [tests/api_boundary.rs:6]().
*   `GraphQuery`: Parameters for querying graphs, typically including a `selector` (function name or address) and the `GraphKind` [tests/api_boundary.rs:6]().
*   `graph_api::call_graph(session: &Session, selector: &str)`: This function retrieves the call graph rooted at a specific function [src/tools.rs:88]().

Data Flow:
Graph generation relies on the `analysis::graphs` module, which builds these structures during the analysis phase. The API facade then provides a structured way to query and serialize these graphs.

```mermaid
graph TD
    subgraph "Analysis Engine"
        A[analysis::graphs::CallGraph]
        B[analysis::graphs::ControlFlowGraph]
    end

    subgraph "API Facade (graphs)"
        C[graph_api::call_graph]
        D[GraphQuery]
        E[GraphKind]
    end

    C --> A
```
Sources: [tests/api_boundary.rs:6](), [src/tools.rs:88]()

## `symbols` Module

The `symbols` module provides access to the binary's symbol information, including imports, exports, and recovered function names.

Key structures and functions:
*   `SymbolQuery`: Parameters for querying symbols [tests/api_boundary.rs:14]().
*   `symbol_api::imports(session: &Session)`: Retrieves a list of imported functions [src/tools.rs:73]().
*   `symbol_api::exports(session: &Session)`: Retrieves a list of exported functions [src/tools.rs:74]().
*   `list_functions(sess: &Session, args: &Value)`: A tool function that lists recovered functions, optionally filtered by name or limited in count [src/tools.rs:54]().

Data Flow:
Symbol information is primarily sourced from `session.bin.imports`, `session.bin.exports`, and `session.an.functions`, which are populated during the initial binary parsing and analysis.

```mermaid
graph TD
    subgraph "Analysis Engine"
        A[session.bin.imports]
        B[session.bin.exports]
        C[session.an.functions]
    end

    subgraph "API Facade (symbols)"
        D[symbol_api::imports]
        E[symbol_api::exports]
        F[list_functions]
        G[SymbolQuery]
    end

    D --> A
    E --> B
    F --> C
```
Sources: [tests/api_boundary.rs:14](), [src/tools.rs:54](), [src/tools.rs:73-74]()

## `edits` Module

The `edits` module provides functionality for applying analyst-driven modifications to the session's metadata, such as renaming functions, adding notes, or setting function prototypes. These edits are persisted in the session database.

Key structures and functions:
*   `AnalystEdit`: An enum representing a type of edit, such as `Rename`, `Note`, `SetPrototype`, or `SetVariable` [tests/api_boundary.rs:4]().
*   `AnalystEditKind`: Specifies the kind of analyst edit [tests/api_boundary.rs:4]().
*   `apply_analyst_edit(session: &mut Session, edit: AnalystEdit)`: Applies a given `AnalystEdit` to the session. This function modifies the session's internal state and persists changes to the database [tests/api_boundary.rs:4]().
*   `set_name`, `set_note`, `set_prototype`: These are MCP server tools that wrap `apply_analyst_edit` for specific types of edits [docs/MCP.md:107-109]().

Data Flow:
Analyst edits are applied to the `Session` object, which then updates the underlying `Db` (database) to persist these changes.

```mermaid
graph TD
    subgraph "API Facade (edits)"
        A[AnalystEdit]
        B[AnalystEditKind]
        C[apply_analyst_edit]
    end

    subgraph "Session Management"
        D[workspace::Session]
        E[db::Db]
    end

    C -- "modifies" --> D
    D -- "persists" --> E
    A --> C
    B --> C
```
Sources: [tests/api_boundary.rs:4](), [docs/MCP.md:107-109]()

## `patches` Module

The `patches` module handles the staging of byte-level patches to the binary. These patches are not immediately applied to the original file but are stored in the session database, allowing for later export.

Key structures and functions:
*   `patches::stage_patch(session: &mut Session, file_offset: FileOffset, bytes: Vec<u8>)`: Stages a byte patch at a specific file offset [docs/MCP.md:110]().

Data Flow:
Staged patches are stored within the `Session`'s database (`session.db`), awaiting a separate export operation (e.g., `knife patch --export`).

```mermaid
graph TD
    subgraph "API Facade (patches)"
        A[patches::stage_patch]
    end

    subgraph "Session Management"
        B[workspace::Session]
        C[db::Db]
    end

    A -- "stores in" --> B
    B -- "persists to" --> C
```
Sources: [docs/MCP.md:110]()

## `persistence` Module

The `persistence` module likely deals with the loading and saving of session data, including analysis results and analyst annotations. While not explicitly detailed in the provided snippets, its presence in `src/api.rs` suggests it provides a structured interface for session management.

Sources: [src/api.rs:20]()

## `navigation` Module

The `navigation` module provides functions for navigating the binary's control flow and call graphs, such as finding callers, callees, and paths between functions.

Key structures and functions:
*   `FunctionQuery`: Parameters for querying functions, including `name_contains`, `named_only`, and `limit` [tests/api_boundary.rs:97]().
*   `DirectPathQuery`: Parameters for querying direct paths between functions, including a `selector` and `maximum_paths` [tests/api_boundary.rs:129]().
*   `navigation::functions(session: &Session, query: &FunctionQuery)`: Retrieves a list of functions based on the provided query [tests/api_boundary.rs:97]().
*   `navigation::xrefs(session: &Session, address: StaticVa, direction: XrefDirection)`: As mentioned in `references`, this function is also key for navigation [tests/api_boundary.rs:111]().
*   `navigation::direct_paths(session: &Session, query: &DirectPathQuery)`: Finds call chains that reach a target function from entry points or exports [tests/api_boundary.rs:127]().

Data Flow:
Navigation functions primarily query the `session.an` (analysis) data, which contains the recovered functions, basic blocks, and cross-reference information.

```mermaid
graph TD
    subgraph "Analysis Engine"
        A[session.an.functions]
        B[session.an.xrefs_to]
        C[session.an.xrefs_from]
        D[analysis::graphs::CallGraph]
    end

    subgraph "API Facade (navigation)"
        E[navigation::functions]
        F[navigation::xrefs]
        G[navigation::direct_paths]
        H[FunctionQuery]
        I[DirectPathQuery]
        J[XrefDirection]
    end

    E --> A
    F --> B
    F --> C
    G --> D
    H --> E
    I --> G
    J --> F
```
Sources: [tests/api_boundary.rs:11](), [tests/api_boundary.rs:97-145]()

## `risk_signals` Module

The `risk_signals` module provides an interface to security-related findings and indicators of compromise (IOCs).

Key structures and functions:
*   `risk_signals::iocs(session: &Session)`: Extracts indicators of compromise (URLs, hosts, IPs, paths, registry keys) from strings in the binary [src/tools.rs:72]().
*   `risk_signals::sinks(session: &Session)`: Lists dangerous-API call sites, representing the raw attack surface [src/tools.rs:90]().
*   `risk_signals::audit(session: &Session, args: &Value)`: Ranks dangerous call sites by how exploitable their arguments appear, with reachability information [src/tools.rs:60]().
*   `risk_signals::trace_taint(session: &Session, selector: &str)`: For a given function, identifies exploitable sinks, their argument provenance, and the call chains leading to the function [src/tools.rs:68]().
*   `risk_signals::signatures(session: &Session)`: Reports hits from byte signatures, such as crypto constants, packers, and embedded formats [src/tools.rs:91]().
*   `risk_signals::loldrivers(session: &Session)`: Checks if the binary's SHA256 hash matches a known vulnerable/malicious driver from the LOLDrivers dataset [src/tools.rs:92]().

Data Flow:
These functions leverage various `analysis` modules: `analysis::strings` for IOCs, `analysis::sinks` for dangerous API calls, `analysis::audit` for argument provenance, `analysis::signatures` for byte signatures, and `analysis::loldrivers` for known vulnerable drivers.

```mermaid
graph TD
    subgraph "Analysis Engine"
        A[analysis::strings]
        B[analysis::sinks]
        C[analysis::audit]
        D[analysis::signatures]
        E[analysis::loldrivers]
    end

    subgraph "API Facade (risk_signals)"
        F[risk_signals::iocs]
        G[risk_signals::sinks]
        H[risk_signals::audit]
        I[risk_signals::trace_taint]
        J[risk_signals::signatures]
        K[risk_signals::loldrivers]
    end

    F --> A
    G --> B
    H --> C
    I --> C
    J --> D
    K --> E
```
Sources: [tests/api_boundary.rs:13](), [src/tools.rs:60](), [src/tools.rs:68](), [src/tools.rs:72](), [src/tools.rs:90-92]()

## `driver_surface` Module

The `driver_surface` module is specifically designed for analyzing Windows kernel drivers, providing insights into their attack surface.

Key structures and functions:
*   `DriverSurfaceQuery`: Parameters for querying driver surface information [tests/api_boundary.rs:3]().
*   `driver_surface::driver_report(session: &Session)`: Generates a report on the driver's surface, including devices, IRP dispatch tables, decoded IOCTLs, and kernel primitives [src/tools.rs:87]().

Data Flow:
This module relies heavily on the `analysis::driver` module, which performs driver-specific analysis.

```mermaid
graph TD
    subgraph "Analysis Engine"
        A[analysis::driver::report]
    end

    subgraph "API Facade (driver_surface)"
        B[driver_surface::driver_report]
        C[DriverSurfaceQuery]
    end

    B --> A
    C --> B
```
Sources: [tests/api_boundary.rs:3](), [src/tools.rs:87]()

## `kernel_types` Module

The `kernel_types` module likely provides access to information about Windows kernel data structures and function prototypes, which is essential for driver analysis. While not explicitly detailed in the provided snippets, its presence suggests a structured way to query this domain-specific knowledge.

Sources: [src/api.rs:16]()

## `facts` Module

The `facts` module provides a way to query and manage "facts" about the binary, which can include type library information or other derived knowledge.

Key structures and functions:
*   `FactKind`: An enum representing the kind of fact, e.g., `TypeLibrary` [tests/api_boundary.rs:5]().
*   `FactQuery`: Parameters for querying facts [tests/api_boundary.rs:5]().
*   `TypeLibraryOperation`: An enum for operations related to type libraries [tests/api_boundary.rs:5]().

Sources: [tests/api_boundary.rs:5]()

## `bookmarks` Module

The `bookmarks` module provides an interface for managing user-defined bookmarks within the binary.

Sources: [src/api.rs:11]()

## `elf_headers` Module

The `elf_headers` module, though defined in `src/formats/elf_headers.rs`, is re-exported through `src/api.rs` [src/api.rs:65](), making it part of the stable API facade. It provides lossless inspection of ELF headers, program headers, and section headers, including their on-disk byte ranges.

Key structures and functions:
*   `FileRange`: Represents an on-disk byte range [src/formats/elf_headers.rs:8-12]().
*   `HeaderField`: Describes a field within an ELF header, including its name, file range, raw bytes, and decoded value [src/formats/elf_headers.rs:15-22]().
*   `ProgramLayout` and `SectionLayout`: Describe the layout of program headers and section headers, respectively, including their record and content file ranges [src/formats/elf_headers.rs:25-38]().
*   `ElfLayout`: Aggregates `HeaderField`, `ProgramLayout`, and `SectionLayout` to provide a complete byte provenance map of the ELF structure [src/formats/elf_headers.rs:41-45]().
*   `FileHeader`, `ProgramHeader`, `SectionHeader`, `ElfHeaders`: Structures representing the decoded ELF header components [src/formats/elf_headers.rs:47-113]().
*   `elf_headers::inspect(bytes: &[u8])`: Parses raw bytes to produce a structured `ElfHeaders` report [src/formats/elf_headers.rs:117-122]().
*   `elf_headers::layout(bytes: &[u8])`: Returns only the `ElfLayout` (byte provenance) [src/formats/elf_headers.rs:129-130]().
*   `elf_headers::inspect_with_layout(bytes: &[u8])`: Returns both the `ElfHeaders` and `ElfLayout` in a single pass [src/formats/elf_headers.rs:133-137]().

Data Flow:
The `elf_headers` functions directly parse the raw binary bytes using the `goblin` library to extract and interpret ELF structures.

```mermaid
graph TD
    subgraph "Raw Binary Data"
        A[bytes: &[u8]]
    end

    subgraph "ELF Parsing (src/formats/elf_headers)"
        B[elf_headers::inspect]
        C[elf_headers::layout]
        D[elf_headers::inspect_with_layout]
    end

    subgraph "API Facade (elf_headers)"
        E[ElfHeaders]
        F[ElfLayout]
        G[HeaderField]
        H[ProgramLayout]
        I[SectionLayout]
    end

    A --> B
    A --> C
    A --> D

    B --> E
    C --> F
    D --> E
    D --> F
    F --> G
    F --> H
    F --> I
```
Sources: [src/api.rs:65](), [src/formats/elf_headers.rs:1-207]()

## `api_boundary` Contract Tests

The `tests/api_boundary.rs` file contains a suite of tests specifically designed to validate the contract of the `src/api` facade. These tests ensure that the API functions behave as expected and return correctly structured data. They act as a crucial safeguard against accidental breaking changes to the public API.

Examples of tests include:
*   `raw_file_windows_preserve_overlapping_image_mappings`: Verifies how file hex windows handle overlapping image mappings [tests/api_boundary.rs:19-59]().
*   `target_identity_matches_the_existing_session_contract`: Checks that the `TargetIdentity` structure correctly reflects the session's binary information [tests/api_boundary.rs:61-95]().
*   Tests for `navigation::functions`, `navigation::xrefs`, and `navigation::direct_paths` to ensure correct function listing, cross-reference retrieval, and pathfinding [tests/api_boundary.rs:97-145]().
*   Tests for `ListingIndex::disassemble` and `ListingIndex::strings` to validate disassembly and string listing functionality [tests/api_boundary.rs:147-194]().

These tests are vital for maintaining the stability and reliability of the `knife` API, especially for external consumers like the MCP server.

Sources: [tests/api_boundary.rs:1-194]()

---

# Page: Front Ends

# Front Ends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/main.rs](src/main.rs)
- [src/mcp.rs](src/mcp.rs)
- [src/tui/mod.rs](src/tui/mod.rs)

</details>



This page provides a high-level overview of the three primary interfaces available for interacting with the `knife` analysis engine: the Command-Line Interface (CLI), the Terminal Workstation (TUI), and the Model Context Protocol (MCP) server. Each front end offers a distinct way to access and utilize the powerful analysis capabilities of `knife`, catering to different user needs and integration scenarios.

For detailed information on each front end, please refer to their respective child pages.

## Command-Line Interface (CLI)

The Command-Line Interface (`knife`) is the most direct way to interact with the `knife` engine. It provides a rich set of subcommands for performing various analyses and operations on binary files. Users can specify global flags to control output format (e.g., `--json`), specify an annotation database (`--db`), or provide a PDB file for symbol resolution (`--pdb`). The CLI is designed for scripting, quick lookups, and integrating `knife` into automated workflows.

For details, see [Command-Line Interface](#5.1).

```mermaid
graph TD
    A[User/Script] -->|Invokes `knife` command| B(src/main.rs::Cli)
    B --> C{Global Flags?}
    C -- "--json" --> D[JSON Output]
    C -- "--db PATH" --> E[Load Annotation DB]
    C -- "--pdb PATH" --> F[Load PDB Symbols]
    B --> G{Subcommand?}
    G -- "info" --> H[Triage Report]
    G -- "dis" --> I[Disassembly]
    G -- "pseudo" --> J[Pseudocode]
    G -- "name" --> K[Annotate Address]
    G -- "tui" --> L[Launch TUI]
    H,I,J,K --> M[Analysis Engine]
    M --> N[Output Results]
    D,N --> O[Terminal/Pipe]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#cfc,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#cfc,stroke:#333,stroke-width:2px
    style I fill:#cfc,stroke:#333,stroke-width:2px
    style J fill:#cfc,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
    style L fill:#cfc,stroke:#333,stroke-width:2px
    style M fill:#ffc,stroke:#333,stroke-width:2px
    style N fill:#cfc,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/main.rs:21-44](), [src/main.rs:46-206]()

## Terminal Workstation (TUI)

The Terminal User Interface (TUI) provides an interactive, full-screen workstation experience within the terminal. It is built using `ratatui` and offers a dynamic environment for exploring binary files, navigating code, and applying annotations. The TUI features multiple panes for functions, listings, cross-references, and more, allowing users to fluidly switch between different views and analysis results. It supports an event loop for user input and can run background analysis threads for a responsive experience.

For details, see [Terminal Workstation (TUI)](#5.2).

```mermaid
graph TD
    A[User Input] --> B(ratatui::crossterm::event)
    B --> C(src/tui/mod.rs::App)
    C --> D{Event Loop}
    D -- "Key/Mouse Event" --> E[Command Dispatch]
    E --> F[Navigation/Filtering]
    E --> G[Annotation/Edit]
    F,G --> H[Analysis Engine]
    H --> I[Session State (db::Db)]
    I --> J[Background Analysis Threads]
    J --> K[Updated Analysis Results]
    K --> L(src/tui/render.rs)
    L --> M[Terminal Display]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#cfc,stroke:#333,stroke-width:2px
    style H fill:#ffc,stroke:#333,stroke-width:2px
    style I fill:#ffc,stroke:#333,stroke-width:2px
    style J fill:#ffc,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/tui/mod.rs:156-159](), [src/tui/mod.rs:165-169]()

## MCP Server and Tool Catalog

The Model Context Protocol (MCP) server (`knife mcp`) provides a JSON-RPC 2.0 interface over standard I/O (stdio). This allows external agents or clients to programmatically interact with the `knife` analysis engine. The server maintains a session cache for the currently analyzed binary, enabling efficient repeated calls without re-analyzing the entire file. It also includes a shared tool catalog (`src/tools.rs`) that defines the available analysis operations, categorized as read-only or write operations. The MCP server is designed for integration into larger systems, such as automated analysis platforms or custom reverse engineering tools.

For details, see [MCP Server and Tool Catalog](#5.3).

```mermaid
graph TD
    A[MCP Client (e.g., ARGUS)] -->|JSON-RPC 2.0 over stdio| B(src/mcp.rs::run)
    B --> C{Request Parsing}
    C --> D{Method Dispatch}
    D -- "initialize" --> E[Handshake/Protocol Info]
    D -- "tools/list" --> F[Tool Catalog (src/tools.rs)]
    D -- "tools/call" --> G{Tool Execution}
    G --> H[Session Cache (src/mcp.rs::Server::cache)]
    H --> I[Analysis Engine]
    I --> J[Annotation DB (db::Db)]
    J --> K[Updated Session State]
    G --> L[JSON-RPC Response]
    L --> M[MCP Client]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#cfc,stroke:#333,stroke-width:2px
    style H fill:#ffc,stroke:#333,stroke-width:2px
    style I fill:#ffc,stroke:#333,stroke-width:2px
    style J fill:#ffc,stroke:#333,stroke-width:2px
    style K fill:#cfc,stroke:#333,stroke-width:2px
    style L fill:#cfc,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [src/mcp.rs:1-14](), [src/mcp.rs:84-100]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/aarch64.rs](src/analysis/aarch64.rs)
- [src/analysis/audit.rs](src/analysis/audit.rs)
- [src/analysis/flirt.rs](src/analysis/flirt.rs)
- [src/listing.rs](src/listing.rs)
- [src/main.rs](src/main.rs)
- [src/output.rs](src/output.rs)

</details>



This page details the command-line interface (CLI) for `knife`, covering its structure, available subcommands, global flags, shorthand invocations, and output rendering. The CLI is the primary way users interact with the `knife` analysis engine for various binary analysis tasks.

## CLI Structure and Command Dispatch

The `knife` CLI is built using the `clap` crate [src/main.rs:6](). The main entry point for the CLI is the `Cli` struct, which defines the global flags and the `Command` enum for subcommands [src/main.rs:28-44]().

The `main` function in `src/main.rs` parses the command-line arguments and dispatches to the appropriate handler function based on the subcommand provided. If no subcommand is given, `knife` defaults to opening the file explorer (TUI mode) [src/main.rs:41-44]().

### Global Flags

The `Cli` struct defines several global flags that can be applied to any subcommand:

*   `--json`: Emits machine-readable JSON output instead of the default human-readable terminal report [src/main.rs:30-31](). This is useful for scripting and integration with other tools.
*   `--db <PATH>`: Specifies an annotation database to use. If not provided, `knife` uses a database keyed by the file hash [src/main.rs:33-35](). This allows users to persist and load analysis results and annotations.
*   `--pdb <PATH>`: Provides a path to a PDB file for reading function names, overriding the default behavior of looking for a PDB beside the binary [src/main.rs:37-39]().

### Subcommands

The `Command` enum [src/main.rs:46-206]() defines all available subcommands. Each subcommand corresponds to a specific analysis or reporting task.

#### `info`
Provides a full triage report of the binary. This is the default behavior if no other subcommand is specified.
Sources: [src/main.rs:48-49]()

#### `sections`
Lists sections and segments of the binary, including entropy information. The `--details` flag provides more verbose output.
Sources: [src/main.rs:51-55]()

#### `headers`
Displays the ELF file header (no function analysis).
Sources: [src/main.rs:57-58]()

#### `segments`
Displays ELF program headers.
Sources: [src/main.rs:60-61]()

#### `imports`
Lists imported libraries and functions.
Sources: [src/main.rs:63-64]()

#### `exports`
Lists exported symbols.
Sources: [src/main.rs:66-67]()

#### `caps`
Reports capabilities derived from imports and symbols.
Sources: [src/main.rs:69-70]()

#### `sec`
Evaluates exploit mitigations such as ASLR, NX, and canaries.
Sources: [src/main.rs:72-73]()

#### `sinks`
Identifies dangerous-API call sites, representing the attack surface.
*   `--class <CLASS>`: Filters sinks by a specific class (e.g., `memory`, `format`, `exec`).
*   `--all`: Shows every call site instead of the default behavior of showing only the first few per API.
Sources: [src/main.rs:75-78](), [src/main.rs:79-82](), [src/main.rs:83-85]()

#### `audit`
Finds sink call sites whose arguments appear exploitable based on their provenance.
*   `--reachable`: Only shows findings reachable from an entry point or export. The `audit` module [src/analysis/audit.rs:1-162]() performs a bounded backward data-flow walk to determine the origin of arguments.
Sources: [src/main.rs:87-90](), [src/main.rs:91-93](), [src/analysis/audit.rs:1-162]()

#### `strings`
Extracts printable strings from the binary.
*   `--min <LENGTH>`: Sets the minimum length of strings to extract (default: 5).
Sources: [src/main.rs:95-98]()

#### `iocs`
Extracts indicators of compromise (defanged).
Sources: [src/main.rs:100-101]()

#### `hashes`
Computes file hashes and imphash.
Sources: [src/main.rs:103-104]()

#### `drv`
Performs kernel-driver and BYOVD (Bring Your Own Vulnerable Driver) analysis.
*   `--reachable`: Only shows primitives reachable from the entry point or an IRP dispatch handler.
Sources: [src/main.rs:106-109](), [src/main.rs:110-113]()

#### `dis`
Disassembles code from a specified address or function.
*   `--count <COUNT>`: Number of instructions to disassemble (default: 40).
*   `--vaddr <ADDRESS>`: Virtual address to start disassembly (default: entry point).
*   `--off <OFFSET>`: File offset to start disassembly.
*   `--func <NAME_OR_ADDR>`: Disassembles a whole recovered function by name or address.
Sources: [src/main.rs:115-118](), [src/main.rs:119-121](), [src/main.rs:122-124](), [src/main.rs:125-127]()

#### `pseudo`
Generates pseudocode for a single function.
*   `func <NAME_OR_ADDR>`: The function to lift, by name or address.
Sources: [src/main.rs:129-132]()

#### `xrefs`
Finds references to a function, import, address, or string.
*   `target <NAME_OR_ADDR>`: Function name, imported API, or address to look up.
*   `--str <TEXT>`: Finds references to strings containing this text instead of a symbol.
Sources: [src/main.rs:134-137](), [src/main.rs:138-140]()

#### `callers`
Lists incoming call sites of a function.
*   `--function <NAME_OR_ADDR>`: The target function.
Sources: [src/main.rs:142-145]()

#### `callees`
Lists outgoing call sites of a function.
*   `--function <NAME_OR_ADDR>`: The target function.
Sources: [src/main.rs:147-150]()

#### `paths`
Traces call chains from entry points to a specified target (e.g., a sink).
*   `target <NAME_OR_ADDR>`: Function, imported API, or address to reach.
*   `--from <FUNCTION>`: Starts the path search only from this function instead of every entry point/export.
*   `--max <COUNT>`: Maximum number of chains to print (default: 10).
Sources: [src/main.rs:152-155](), [src/main.rs:156-158](), [src/main.rs:159-161]()

#### `graph`
Exports a function's control-flow graph (CFG) or the whole-program call graph.
*   `--func <FUNCTION>`: Exports the CFG of this function instead of the call graph.
*   `--from <FUNCTION>`: Roots the call graph at this function. Can be repeated for multiple roots.
*   `--reachable`: Roots the call graph at the program entry point and exports.
*   `--dot`: Emits Graphviz DOT format instead of the terminal report.
Sources: [src/main.rs:163-166](), [src/main.rs:167-169](), [src/main.rs:170-172](), [src/main.rs:173-175]()

#### `name`
Names an address, making it refer to that name in subsequent commands.
*   `addr <ADDRESS>`: Address to name.
*   `name <NAME>`: The name. Omit with `--clear` to remove it.
*   `--clear`: Forgets the name and note stored at this address.
Sources: [src/main.rs:177-180](), [src/main.rs:181-183](), [src/main.rs:184-186]()

#### `note`
Annotates an address with a text note.
*   `addr <ADDRESS>`: Address to annotate.
*   `text <TEXT>`: The note text. Omit with `--clear` to remove it.
*   `--clear`: Forgets the name and note stored at this address.
Sources: [src/main.rs:188-191](), [src/main.rs:192-194](), [src/main.rs:195-197]()

#### `field`
Defines or renames a field within a reusable user-defined type.
*   `--type <TYPE_NAME>`: The user type whose layout owns the field.
*   `offset <OFFSET>`: Signed byte offset (e.g., `0x18` or `-0x8`).
*   `name <NAME>`: C-style field name. Omit with `--clear` to remove.
*   `--data-type <TYPE>`: Optional C data type for this member (e.g., `u32`, `IRP *`).
Sources: [src/main.rs:199-202](), [src/main.rs:203-204](), [src/main.rs:205-206]()

### Command Dispatch Flow

The following diagram illustrates the high-level flow of command dispatch in `src/main.rs`.

```mermaid
graph TD
    A[User executes `knife` command] --> B{Parse CLI Arguments};
    B --> C{`clap::Parser::parse()`};
    C --> D{`Cli` struct};
    D -- `cmd` field is `None` --> E[Open TUI File Explorer];
    D -- `cmd` field is `Some(Command)` --> F{Match `Command` variant};

    F -- `Command::Info` --> G[`run_info()`];
    F -- `Command::Sections` --> H[`run_sections()`];
    F -- `Command::Headers` --> I[`run_headers()`];
    F -- `Command::Segments` --> J[`run_segments()`];
    F -- `Command::Imports` --> K[`run_imports()`];
    F -- `Command::Exports` --> L[`run_exports()`];
    F -- `Command::Caps` --> M[`run_caps()`];
    F -- `Command::Sec` --> N[`run_sec()`];
    F -- `Command::Sinks` --> O[`run_sinks()`];
    F -- `Command::Audit` --> P[`run_audit()`];
    F -- `Command::Strings` --> Q[`run_strings()`];
    F -- `Command::Iocs` --> R[`run_iocs()`];
    F -- `Command::Hashes` --> S[`run_hashes()`];
    F -- `Command::Drv` --> T[`run_drv()`];
    F -- `Command::Dis` --> U[`run_dis()`];
    F -- `Command::Pseudo` --> V[`run_pseudo()`];
    F -- `Command::Xrefs` --> W[`run_xrefs()`];
    F -- `Command::Callers` --> X[`run_callers()`];
    F -- `Command::Callees` --> Y[`run_callees()`];
    F -- `Command::Paths` --> Z[`run_paths()`];
    F -- `Command::Graph` --> AA[`run_graph()`];
    F -- `Command::Name` --> BB[`run_name()`];
    F -- `Command::Note` --> CC[`run_note()`];
    F -- `Command::Field` --> DD[`run_field()`];

    G --> Z_END[Output Result];
    H --> Z_END;
    I --> Z_END;
    J --> Z_END;
    K --> Z_END;
    L --> Z_END;
    M --> Z_END;
    N --> Z_END;
    O --> Z_END;
    P --> Z_END;
    Q --> Z_END;
    R --> Z_END;
    S --> Z_END;
    T --> Z_END;
    U --> Z_END;
    V --> Z_END;
    W --> Z_END;
    X --> Z_END;
    Y --> Z_END;
    Z --> Z_END;
    AA --> Z_END;
    BB --> Z_END;
    CC --> Z_END;
    DD --> Z_END;
```
Sources: [src/main.rs:28-44](), [src/main.rs:46-206]()

## Shorthand Invocation

`knife` supports shorthand invocation for common commands. For example, `knife <file>` is equivalent to `knife info <file>`. If no subcommand is provided, `knife` launches the TUI file explorer.

## Output Rendering

`knife` supports two primary output formats: human-readable terminal reports and machine-readable JSON.

### Terminal Reports

By default, `knife` outputs human-readable reports to the terminal. The `src/output.rs` module [src/output.rs:1-145]() provides utilities for styled terminal output using `owo_colors` [src/main.rs:7](). This includes:

*   **Color Palette**: Defines styles for accent, muted, faint, mint, amber, and red colors [src/output.rs:49-66]().
*   **Kind Styles**: Applies specific styles based on the "kind" of information (e.g., "bad", "warn", "good") [src/output.rs:68-73]().
*   **Markers**: Provides bracketed status markers like `[-]`, `[=]`, `[+]` for quick visual cues [src/output.rs:77-85]().
*   **Verdict Styles**: Colors output based on triage verdicts (Clean, LowRisk, Suspicious, Malicious) [src/output.rs:87-94]().
*   **Entropy Bar**: Renders a fixed-width ASCII art entropy bar [src/output.rs:107-117]().
*   **Section Headers**: Formats prominent section headers [src/output.rs:120-126]().
*   **Key-Value Pairs**: Standardized formatting for key-value information [src/output.rs:129-135]().
*   **Verdict Banner**: Displays a summary banner for triage results [src/output.rs:137-145]().

For commands that produce a large amount of output (e.g., `strings`), `src/output.rs` provides a `bulk()` function that returns a `BufWriter` to `stdout`. This buffers output to reduce the number of write syscalls, significantly improving performance for large reports [src/output.rs:13-15](). The `finish()` function handles flushing the buffer and gracefully manages broken pipe errors [src/output.rs:23-28]().

### JSON Output

When the `--json` global flag is used, `knife` serializes the output of the command into JSON format using `serde_json::json` [src/main.rs:17](). This provides a structured, machine-readable output suitable for programmatic consumption.

### Listing and Disassembly Rendering

The `src/listing.rs` module [src/listing.rs:1-176]() is responsible for rendering disassembled code and data views. It provides a shared model (`Line` enum) for both the terminal and TUI interfaces, ensuring consistency.

The `Line` enum can represent:
*   `Label`: A branch target within a function [src/listing.rs:35-36]().
*   `Insn`: A disassembled instruction, including address, mnemonic, operands, and an optional annotation [src/listing.rs:37-44]().
*   `Data`: A raw hex dump row for data views [src/listing.rs:46-47]().

The `listing::function` function [src/listing.rs:67-125]() renders a recovered function into a vector of `Line`s. It incorporates various annotations:
*   **User Notes**: Overrides all other annotations if present [src/listing.rs:92-94]().
*   **Symbol Names**: For resolved call/branch targets [src/listing.rs:95-96]().
*   **Local Labels**: For intra-function branch targets [src/listing.rs:97-103]().
*   **String Literals**: If an operand points to a string [src/listing.rs:104-105](), determined by `data_annot` [src/listing.rs:138-157]().
*   **Type Hints**: The weakest annotation, displayed only if no other annotation applies [src/listing.rs:108-113]().

The `listing::data_view` function [src/listing.rs:173-176]() provides a hex dump of bytes at a given address, formatted similarly to the function listing.

The `listing::string_map` function [src/listing.rs:161-169]() extracts and maps string literals from the binary, keyed by their virtual address, which is used for annotations and interactive navigation.

### AArch64 Disassembly (Lite)

For AArch64 binaries, `knife` includes a hand-rolled, "lite" disassembler in `src/analysis/aarch64.rs` [src/analysis/aarch64.rs:1-378](). This decoder focuses on essential instruction types (prologues, calls, branches, data instructions) to provide basic disassembly information (length, flow control, branch target, text rendering) when `iced-x86` (which is x86-only) is not applicable.

### FLIRT-lite Signatures

The `src/analysis/flirt.rs` module [src/analysis/flirt.rs:1-178]() implements a "FLIRT-lite" signature matching mechanism. This is used to identify common library functions (like `__security_check_cookie` or `_chkstk`) by their machine-code shape, even if they are unnamed in the symbol table. This helps in providing more meaningful names in the disassembly output.

```mermaid
graph TD
    subgraph "CLI Execution"
        A[User Input: `knife <command> <file> [flags]`] --> B{`clap::Parser::parse()`};
        B --> C{`Cli` struct};
        C -- Global Flags (`--json`, `--db`, `--pdb`) --> D[Configure Session/Output];
        C -- Subcommand (`Command` enum) --> E{Dispatch to `run_<command>()`};
    end

    subgraph "Analysis & Data Retrieval"
        E --> F[Load Binary (`formats` module)];
        F --> G[Initialize `Session` (`workspace::Session`)];
        G --> H[Perform Analysis (`analysis::engine`)];
        H --> I[Access `Db` (`db::Db`) for annotations];
        H --> J[Retrieve Analysis Results (e.g., functions, xrefs, strings)];
    end

    subgraph "Output Rendering"
        D -- `--json` enabled --> K[Serialize Results to JSON (`serde_json::json`)];
        D -- `--json` disabled --> L[Format Results for Terminal (`src/output.rs`)];
        J -- Disassembly/Listing --> M[Generate `listing::Line`s (`src/listing.rs`)];
        M -- AArch64 --> N[Decode AArch64 instructions (`analysis::aarch64.rs`)];
        M -- x86/x64 --> O[Decode x86/x64 instructions (`iced-x86`)];
        J -- Function Naming --> P[Apply FLIRT-lite signatures (`analysis::flirt.rs`)];
        L --> Q[Apply `owo_colors` styling];
        K --> R[Print JSON to stdout];
        Q --> S[Print styled text to stdout];
    end

    E -- No subcommand --> T[Launch TUI (`tui::run_tui`)];
    R --> U[End];
    S --> U;
    T --> U;
```
Sources: [src/main.rs:6](), [src/main.rs:28-44](), [src/main.rs:46-206](), [src/main.rs:17](), [src/main.rs:7](), [src/output.rs:1-145](), [src/output.rs:49-66](), [src/output.rs:68-73](), [src/output.rs:77-85](), [src/output.rs:87-94](), [src/output.rs:107-117](), [src/output.rs:120-126](), [src/output.rs:129-135](), [src/output.rs:137-145](), [src/output.rs:13-15](), [src/output.rs:23-28](), [src/listing.rs:1-176](), [src/listing.rs:35-36](), [src/listing.rs:37-44](), [src/listing.rs:46-47](), [src/listing.rs:67-125](), [src/listing.rs:92-94](), [src/listing.rs:95-96](), [src/listing.rs:97-103](), [src/listing.rs:104-105](), [src/listing.rs:138-157](), [src/listing.rs:108-113](), [src/listing.rs:173-176](), [src/listing.rs:161-169](), [src/analysis/aarch64.rs:1-378](), [src/analysis/flirt.rs:1-178]()

---

# Page: Terminal Workstation (TUI)

# Terminal Workstation (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/terminal-workstation-plan.md](docs/terminal-workstation-plan.md)
- [src/tui/explorer.rs](src/tui/explorer.rs)
- [src/tui/mod.rs](src/tui/mod.rs)

</details>



The Terminal User Interface (TUI) in `knife` provides an interactive workstation for reverse engineering. It is built using `ratatui` and offers a rich set of features for exploring binaries, analyzing functions, and managing annotations. The TUI is designed to be the primary interactive surface for `knife`, providing a responsive and efficient environment for static analysis.

This page provides a high-level overview of the TUI's architecture, focusing on its application state, event loop, and background analysis threads. Detailed explanations of rendering, layout, commands, and navigation are covered in child pages.

## TUI Architecture Overview

The TUI separates application state from rendering logic, allowing for robust testing of navigation, filtering, and other complex interactions without requiring a terminal environment [src/tui/mod.rs:4-7](). The core logic resides within the `App` struct, which manages the overall state and responds to user input. Rendering components primarily read from this state to draw the interface.

The TUI supports various views and panes, including a function list, a disassembly listing, and cross-references. It also integrates with the underlying analysis engine and database to display and persist analyst annotations.

### Application State

The TUI's state is encapsulated within the `App` struct, which holds information about the currently loaded binary, analysis results, user selections, and UI configurations. Key aspects of the application state include:

*   **Focus Management**: The `Focus` enum tracks which pane currently has user input focus, such as `Functions`, `Listing`, or `Xrefs` [src/tui/mod.rs:164-169]().
*   **View Modes**: `LeftView` determines what content is displayed in the left pane (e.g., `Functions`, `Sinks`, `Driver`, `Types`) [src/tui/mod.rs:170-178](). Similarly, `RefView` controls the direction of the reference pane (e.g., `To`, `Callers`, `From`) [src/tui/mod.rs:179-184]().
*   **Graph Layout**: The TUI includes functionality to lay out control flow graphs (CFGs) for functions, calculating node positions and dimensions for rendering [src/tui/mod.rs:41-129](). This layout is deterministic and aims to present a clear, layered view of basic blocks.

### Event Loop

The TUI operates on an event loop that continuously monitors for user input (keyboard, mouse) and updates the application state accordingly. This loop is responsible for:

*   **Input Handling**: Capturing `crossterm` events such as `KeyEvent` and `MouseEvent` [src/tui/mod.rs:156-159]().
*   **State Updates**: Modifying the `App` state based on user commands and navigation actions.
*   **Redrawing**: Triggering a re-render of the UI when the state changes.

### Background Analysis Threads

While the TUI provides an interactive front-end, computationally intensive analysis tasks are often performed in background threads. This ensures that the user interface remains responsive even during long-running operations like recursive-descent disassembly or complex graph computations. The TUI interacts with the `analysis::engine` to retrieve and display results [src/tui/mod.rs:150]().

### File Explorer

When `knife` is launched without a specific file, or with a directory, it opens a file explorer. This explorer allows users to navigate the filesystem, identify PE/ELF/Mach-O binaries by their magic bytes, and select a target for analysis. Quitting the analysis workspace returns to the explorer, enabling efficient triage of multiple samples [src/tui/explorer.rs:1-7]().

The `Explorer` struct manages the state of the file browser, including the current directory, listed entries, selection, and filtering [src/tui/explorer.rs:27-40](). It can sniff the format of files based on their magic bytes to display badges [src/tui/explorer.rs:44-69]().

#### Diagram: TUI High-Level Component Interaction

```mermaid
graph TD
    User["User Input (Keyboard/Mouse)"] --> EventLoop
    EventLoop -- "Updates App State" --> AppState["App State (src/tui/mod.rs::App)"]
    AppState -- "Queries Analysis Engine" --> AnalysisEngine["Analysis Engine (src/analysis/engine)"]
    AnalysisEngine -- "Provides Results" --> AppState
    AppState -- "Reads Data" --> Renderer["Renderer (src/tui/render.rs)"]
    Renderer -- "Draws UI" --> Terminal["Terminal Display"]

    subgraph Background
        AnalysisEngine -- "Performs Heavy Computations" --> BackgroundThreads
    end

    subgraph FileExplorer
        User -- "Navigates Files" --> Explorer["Explorer (src/tui/explorer.rs)"]
        Explorer -- "Selects Binary" --> AppState
    end

    click AppState "src/tui/mod.rs"
    click AnalysisEngine "src/analysis/engine/mod.rs"
    click Renderer "src/tui/render.rs"
    click Explorer "src/tui/explorer.rs"
```
Sources: [src/tui/mod.rs:4-7](), [src/tui/mod.rs:150](), [src/tui/explorer.rs:1-7]()

#### Diagram: TUI State and Views

```mermaid
graph TD
    App["src/tui/mod.rs::App"] --> Focus["src/tui/mod.rs::Focus"]
    App --> LeftView["src/tui/mod.rs::LeftView"]
    App --> RefView["src/tui/mod.rs::RefView"]
    App --> GraphLayout["src/tui/mod.rs::GraphLayout"]
    App --> NavigationLocation["src/tui/navigation.rs::NavigationLocation"]
    App --> CommandPrompt["src/tui/command.rs"]
    App --> Explorer["src/tui/explorer.rs::Explorer"]

    Focus -- "Controls active pane" --> FunctionsPane["Functions Pane"]
    Focus -- "Controls active pane" --> ListingPane["Listing Pane"]
    Focus -- "Controls active pane" --> XrefsPane["Xrefs Pane"]

    LeftView -- "Determines content" --> FunctionsPane
    LeftView -- "Determines content" --> SinksPane["Sinks Pane"]
    LeftView -- "Determines content" --> DriverPane["Driver Pane"]
    LeftView -- "Determines content" --> TypesPane["Types Pane"]

    RefView -- "Determines content" --> XrefsPane

    GraphLayout -- "Visualizes CFG" --> GraphPane["Graph Pane"]

    CommandPrompt -- "Handles user input" --> App

    Explorer -- "Manages file browsing" --> App

    style App fill:#f9f,stroke:#333,stroke-width:2px
    style Focus fill:#ccf,stroke:#333,stroke-width:1px
    style LeftView fill:#ccf,stroke:#333,stroke-width:1px
    style RefView fill:#ccf,stroke:#333,stroke-width:1px
    style GraphLayout fill:#ccf,stroke:#333,stroke-width:1px
    style NavigationLocation fill:#ccf,stroke:#333,stroke-width:1px
    style CommandPrompt fill:#ccf,stroke:#333,stroke-width:1px
    style Explorer fill:#ccf,stroke:#333,stroke-width:1px
```
Sources: [src/tui/mod.rs:164-169](), [src/tui/mod.rs:170-178](), [src/tui/mod.rs:179-184](), [src/tui/mod.rs:41-129](), [src/tui/navigation.rs](), [src/tui/command.rs](), [src/tui/explorer.rs]()

## TUI Rendering and Layout

The TUI's visual presentation is handled by the `render` module [src/tui/mod.rs:18](). It defines how various panes, such as the function list, disassembly listing, cross-references, and specialized views (sinks, driver, types), are drawn on the terminal. Layout computation dynamically adjusts pane sizes and positions based on terminal dimensions. A splash screen is displayed during initial loading.

For details, see [TUI Rendering and Layout](#5.2.1).

Sources: [src/tui/mod.rs:18]()

## TUI Commands, Navigation and Explorer

User interaction with the TUI is primarily through commands and navigation. The command prompt allows users to enter specific instructions, supporting various "Ask modes" for different types of input. Keybindings provide shortcuts for common actions. The TUI maintains a navigation history, enabling users to easily move back and forth between different views. The file explorer, as mentioned, facilitates browsing and selecting binaries. A demo recording mode is also available for generating reproducible terminal animations [src/tui/mod.rs:14-17]().

For details, see [TUI Commands, Navigation and Explorer](#5.2.2).

Sources: [src/tui/mod.rs:14-17]()

---

# Page: TUI Rendering and Layout

# TUI Rendering and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/layout.rs](src/tui/layout.rs)
- [src/tui/render.rs](src/tui/render.rs)
- [src/tui/splash.rs](src/tui/splash.rs)

</details>



This page details the rendering and layout mechanisms for the Terminal User Interface (TUI) in Knife. It covers how different panes (functions, sinks, driver, types, listing, pseudo, graph, xrefs, footer/help) are drawn, how their layout is computed dynamically based on terminal size and application state, and the implementation of the splash screen. The TUI rendering is handled by the `src/tui/render.rs` module, which reads the application state (`App`) and translates it into `ratatui` widgets.

## TUI Panes and Their Rendering

The TUI is composed of several distinct panes, each responsible for displaying specific information. The `draw` function in `src/tui/render.rs` orchestrates the rendering of these panes based on the current application state and available screen real estate.

```mermaid
graph TD
    A[App State] --> B{render.rs::draw(f, app)};
    B -- "app.splash == true" --> C[splash.rs::draw];
    B -- "app.splash == false" --> D{Terminal Size Check};
    D -- "Too Small" --> E[Display "terminal too small" message];
    D -- "Adequate Size" --> F[layout.rs::App::panes(f.area())];
    F --> G[header(f, panes.header, app)];
    F --> H{Left Pane Content};
    H -- "app.browser" --> H1[catalog(f, panes.functions, app, browser)];
    H -- "app.left == LeftView::Sinks" --> H2[sinks(f, panes.functions, app)];
    H -- "app.left == LeftView::Driver" --> H3[driver_view(f, panes.functions, app)];
    H -- "app.left == LeftView::Types" --> H4[type_browser(f, panes.functions, app)];
    H -- "Default (Functions)" --> H5[functions(f, panes.functions, app)];
    F --> I{Listing Pane Content};
    I -- "app.split == true" --> I1[listing(f, panes.listing, app, &left_view)];
    I1 --> I2[listing(f, panes.listing_right, app, &right_view)];
    I -- "app.split == false" --> I3[listing(f, panes.listing, app, &app.active_view())];
    I3 --> J{References Pane};
    J -- "panes.references.width > 0 && panes.references.height > 0" --> J1[xrefs(f, panes.references, app)];
    F --> K{Detail Pane Content};
    K -- "app.left == LeftView::Types" --> K1[type_detail(f, panes.detail, app)];
    K -- "Default" --> K2[evidence(f, panes.detail, app)];
    F --> L[footer(f, panes.footer, app)];
    L --> M{Help Screen};
    M -- "app.help == true" --> M1[help(f, f.area())];
```
**Diagram 1: TUI Rendering Flow**
Sources: [src/tui/render.rs:89-143]()

### Pane Types

*   **Header**: Displays general information about the loaded binary, including its format, architecture, total functions, named functions, and high-risk findings. [src/tui/render.rs:146-171]()
*   **Functions Pane**: Lists discovered functions. This pane can also display the `catalog`, `sinks`, `driver_view`, or `type_browser` depending on the `app.left` state. [src/tui/render.rs:173-190]()
    *   `FIXED_FUNCTION_COLUMNS` [src/tui/render.rs:71]() defines the fixed width for address and call count, allowing the function name to take the remaining space.
*   **Sinks Pane**: Shows security-relevant "sinks" or findings. [src/tui/render.rs:178-180]()
    *   `FIXED_SINK_COLUMNS` [src/tui/render.rs:75]() defines the fixed width for severity and address.
*   **Driver View Pane**: Displays information specific to kernel drivers. [src/tui/render.rs:181-183]()
*   **Types Pane**: Allows browsing of recovered types. [src/tui/render.rs:184-186]()
*   **Listing Pane**: The primary disassembly view. It can operate in a single column or split mode (`listing_right`) for side-by-side comparison. [src/tui/render.rs:124-127]()
*   **Pseudo Pane**: Displays decompiled pseudocode. (Implicitly part of the listing view, not a separate pane in `render.rs`'s top-level `draw` function, but rather a rendering mode for the listing).
*   **Graph Pane**: Visualizes control flow or call graphs. (Not explicitly a top-level pane in `render.rs`'s `draw` function, but `graph_layout` and `graph_view_offset` are used for graph rendering within a pane).
*   **Xrefs Pane**: Shows cross-references to the currently selected instruction or data. [src/tui/render.rs:128-131]()
*   **Detail Pane**: Provides additional details, such as type information (`type_detail`) or evidence for findings (`evidence`). [src/tui/render.rs:132-138]()
*   **Footer/Help**: Displays status messages, command prompts, and a help screen. [src/tui/render.rs:139-143]()

### Monochrome Palette

The TUI uses a carefully chosen monochrome palette to emphasize hierarchy and focus rather than decorative syntax. Key colors include `accent()`, `critical()`, `muted()`, `faint()`, `mint()`, `amber()`, `canvas()`, and `panel()`. [src/tui/render.rs:19-42]() The `selected()` style is used for highlighted items. [src/tui/render.rs:43-47]()

The `pane()` function [src/tui/render.rs:50-67]() creates a `ratatui::widgets::Block` with borders and a title, dynamically adjusting its style based on whether the pane is currently focused.

Sources: [src/tui/render.rs:19-67]()

## Layout Computation

The layout of the TUI panes is dynamically calculated by the `App::panes` method in `src/tui/layout.rs`. This function takes the total available `Rect` (terminal area) and the current `App` state to determine the size and position of each pane.

```mermaid
graph TD
    A[App::panes(area)] --> B{Is Zoomed?};
    B -- "Yes (self.pane_settings.zoom.is_some())" --> B1[Determine active pane based on self.focus];
    B1 --> B2[Return Panes with active pane filling content area, others default Rect];
    B -- "No" --> C[Calculate header and footer rows];
    C --> D{Calculate detail_height};
    D -- "LeftView::Sinks & !sinks.is_empty()" --> D1[detail_height = 6];
    D -- "LeftView::Types" --> D2[detail_height = 7];
    D -- "Else" --> D3[detail_height = 0];
    D --> E[Calculate left_width];
    E -- "left pane enabled or focused" --> E1[left_width = self.pane_settings.left_width.min(area.width / 2)];
    E -- "Else" --> E2[left_width = 0];
    E --> F{Is Split Mode?};
    F -- "Yes (self.split)" --> F1[Layout columns: left_width, min(1), min(1)];
    F1 --> F2[Layout center rows: min(1), detail_height];
    F2 --> F3[Return Panes with listing and listing_right];
    F -- "No" --> G{Calculate references pane visibility};
    G -- "references enabled & !xref_rows.is_empty() OR Focus::Xrefs" --> G1[refs = true];
    G -- "Else" --> G2[refs = false];
    G --> H[Check if terminal is wide (area.width >= 132)];
    H --> I[Layout columns: left_width, min(1), reference_width (if refs and wide)];
    I --> J[Layout center rows: min(1), detail_height, references_height (if refs and not wide)];
    J --> K[Return Panes with references in cols[2] if wide, else center[2]];
```
**Diagram 2: Pane Layout Computation**
Sources: [src/tui/layout.rs:37-143]()

The `PaneSettings` struct [src/tui/layout.rs:6-12]() holds user-configurable preferences for pane visibility and width, such as `functions`, `references`, `left_width`, and `reference_width`.

The layout process involves:
1.  **Initial Row Split**: The total area is split vertically into three rows: header (1 line), content (remaining), and footer (1 line). [src/tui/layout.rs:39-46]()
2.  **Zoom Mode**: If a pane is "zoomed" (`self.pane_settings.zoom` is `Some`), that pane takes up the entire content area, and other panes are rendered as `Rect::default()` (zero-sized). [src/tui/layout.rs:47-72]()
3.  **Detail Pane Height**: The height of the `detail` pane is determined by the `LeftView` state and whether there's content to display (e.g., sinks or types). [src/tui/layout.rs:74-79]()
4.  **Left Pane Width**: The width of the left pane (functions, sinks, etc.) is either `self.pane_settings.left_width` or 0 if it's not visible. [src/tui/layout.rs:80-84]()
5.  **Split Mode**: If `self.split` is true, the content area is split horizontally into three columns: left pane, main listing, and right listing. The references pane is effectively replaced by the right listing. [src/tui/layout.rs:87-108]()
6.  **Normal Mode**: If not in split mode, the layout considers the visibility of the references pane.
    *   The references pane is only shown if `self.pane_settings.references` is true and there are `xref_rows`, or if it's currently focused. [src/tui/layout.rs:111-113]()
    *   If the terminal is `wide` (width >= 132), the references pane is placed as a right-hand column. Otherwise, it's placed below the main listing. [src/tui/layout.rs:114-143]()

### Pane Management

*   `App::close_pane()`: Closes the currently focused pane by setting its visibility flag in `pane_settings` to `false` or handling split mode closure. [src/tui/layout.rs:146-162]()
*   `App::resize_pane()`: Adjusts the width of the focused pane (left or references) or the center listing pane. Resizing the center listing pane inversely affects the side panes. [src/tui/layout.rs:164-189]()

Sources: [src/tui/layout.rs:1-223]()

## Splash Screen

The TUI features an animated splash screen that is displayed for the first `SPLASH_FRAMES` (80 frames) or until any key is pressed. [src/tui/splash.rs:16]()

```mermaid
graph TD
    A[render.rs::draw] -- "app.splash == true" --> B[splash.rs::draw(f, area, app.frame, false)];
    B --> C[Block with "knife" title and borders];
    C --> D[frame_lines(frame, analysing)];
    D -- "Calculates knife orientation (rot90)" --> D1[BITMAP];
    D -- "Calculates sparkle position" --> D2[canvas];
    D -- "Generates progress bar and hints" --> D3[lines];
    C --> E[Layout for vertical centering];
    E --> F[Layout for horizontal centering];
    F --> G[Render Paragraph with generated lines];
```
**Diagram 3: Splash Screen Rendering**
Sources: [src/tui/render.rs:90-93](), [src/tui/splash.rs:1-198]()

The splash screen animation is generated programmatically:
*   A 10x10 ASCII art knife (`BITMAP`) [src/tui/splash.rs:23-34]() rotates through four 90-degree orientations using the `rot90` function. [src/tui/splash.rs:53-62]()
*   A sparkle orbits the blade, its position synchronized with the knife's rotation. [src/tui/splash.rs:90-98]()
*   A progress bar and hints ("parsing bytes...", "analysing | press q to quit") are displayed. The progress bar sweeps if analysis is ongoing or fills if the splash is just waiting for user input. [src/tui/splash.rs:125-158]()
*   The `frame_lines` function [src/tui/splash.rs:89-160]() generates the `ratatui::text::Line` objects for each frame.
*   The `draw` function [src/tui/splash.rs:166-198]() centers the splash content within a bordered block.

Sources: [src/tui/splash.rs:1-208]()

---

# Page: TUI Commands, Navigation and Explorer

# TUI Commands, Navigation and Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/terminal-workstation-plan.md](docs/terminal-workstation-plan.md)
- [src/tui/browser.rs](src/tui/browser.rs)
- [src/tui/command.rs](src/tui/command.rs)
- [src/tui/explorer.rs](src/tui/explorer.rs)
- [src/tui/navigation.rs](src/tui/navigation.rs)
- [src/tui/record.rs](src/tui/record.rs)

</details>



This page details the interactive elements of the Terminal User Interface (TUI) for `knife`. It covers how users interact with the TUI through commands and keybindings, navigate through analysis results, explore files and types, and the special demo recording mode.

## Command Prompt (Ask Modes)

The TUI provides a command prompt for direct interaction, allowing users to issue commands to control the application and navigate the loaded binary. These commands are parsed from user input and dispatched to the appropriate `App` methods. The available commands are defined by the `Command` enum [src/tui/command.rs:4-35]() and their string representations in `NAMES` [src/tui/command.rs:37-76]().

When a command is entered, the `execute_command` method [src/tui/command.rs:78-79]() in the `App` struct is called. This method first parses the input string into a `Command` enum variant. If parsing fails, an error message is displayed in the status bar. Otherwise, the command is matched, and the corresponding logic is executed.

For example, the `Goto` command [src/tui/command.rs:89-92]() allows navigation to a specific address or symbol. The `Function` command [src/tui/command.rs:93-106]() resolves a function by name and navigates to its address. Commands like `Rename` [src/tui/command.rs:158-163]() and `Comment` [src/tui/command.rs:165-176]() interact with the session database to apply annotations.

### Command Examples

| Command        | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
|---|---|
| `Command::Goto(String)` | Navigates to a specified address or symbol. |
| `Command::Function(String)` | Navigates to a function by name. If multiple functions match, it requires a static VA. |
| `Command::Functions` | Displays a list of all recovered functions. |
| `Command::Types` | Displays a list of all known types. |
| `Command::Xrefs` | Displays cross-references to the current address. If in split mode, it will display a warning. |
| `Command::Callers` | Displays functions that call the current function. |
| `Command::Callees` | Displays functions called by the current function. |
| `Command::Cfg` | Toggles the Control Flow Graph (CFG) view. |
| `Command::Decompile` | Toggles the pseudocode decompiler view. |
| `Command::Disasm` | Toggles the disassembly view, disabling CFG and pseudocode. |
| `Command::Rename(String)` | Renames the current function. Requires an open, recovered function. |
| `Command::Comment(String)` | Adds a comment to the current address. Not available for raw file offsets. |
| `Command::Bookmark` | Toggles a bookmark at the current address. Not available for raw file offsets. |
| `Command::Search(String)` | Searches the current listing for the specified text. |
| `Command::Back` | Navigates to the previous location in the navigation history. |
| `Command::Forward` | Navigates to the next location in the navigation history. |
| `Command::NextFunction` | Navigates to the next function. |
| `Command::PreviousFunction` | Navigates to the previous function. |
| `Command::Focus(super::Focus)` | Sets the focus to a specific pane. |
| `Command::Close` | Closes the currently focused pane. |
| `Command::Widen` | Widens the current pane. |
| `Command::Narrow` | Narrows the current pane. |
| `Command::Zoom` | Zooms the current pane. |
| `Command::Reload` | Reloads the target from disk, preserving session annotations. |
| `Command::Split` | Splits the main listing view into two columns. |
| `Command::Only` | Collapses split views back to a single column. |
| `Command::Compare(Option<String>)` | Pins a function to one of the split columns for comparison. |
| `Command::Help` | Displays help information. |
| `Command::Quit` | Exits the TUI. |

Sources: [src/tui/command.rs:4-35](), [src/tui/command.rs:37-76](), [src/tui/command.rs:78-79](), [src/tui/command.rs:89-92](), [src/tui/command.rs:93-106](), [src/tui/command.rs:158-163](), [src/tui/command.rs:165-176]()

## Keybindings

The TUI uses `ratatui` for rendering and `crossterm` for event handling. Key presses are captured and processed by the `App`'s event loop. While specific keybinding mappings are not explicitly listed in the provided `command.rs` file, the `execute_command` method implies that many commands can be triggered by key presses that translate into these commands. For instance, `Back` and `Forward` commands are likely bound to common navigation keys.

The `docs/terminal-workstation-plan.md` mentions "forward/back navigation" [docs/terminal-workstation-plan.md:11]() and "pane controls" [docs/terminal-workstation-plan.md:11](), indicating that keybindings are a primary mode of interaction.

Sources: [docs/terminal-workstation-plan.md:11]()

## Navigation History

The TUI maintains a navigation history, allowing users to move `Back` [src/tui/command.rs:20]() and `Forward` [src/tui/command.rs:21]() through previously visited locations. This history is managed by the `history` and `future` fields within the `App` struct. Each entry in the history is a `NavigationLocation` struct [src/tui/navigation.rs:12-26](), which captures the state of the view at a particular point in time.

### `NavigationLocation` Structure

The `NavigationLocation` struct stores comprehensive information about a navigated state:
- `address`: The primary address of the location.
- `file_offset`: A boolean indicating if `address` is a file offset or a static virtual address.
- `cursor`: The cursor position within the current view.
- `positions`: `ViewPositions` [src/tui/navigation.rs:6-9]() stores cursor positions for disassembly and pseudocode views.
- `pseudo`: Boolean indicating if the pseudocode view was active.
- `graph`: Boolean indicating if the CFG view was active.
- `focus`: The `Focus` pane that was active.
- `reference_view`: The `RefView` type (e.g., callers, callees, xrefs).
- `reference_cursor`: Cursor position within the reference view.
- `reference_anchor`: The address around which references were anchored.

The `show_catalog` method [src/tui/browser.rs:147-187]() can display the navigation history as a `Catalog::History` [src/tui/browser.rs:16](), presenting past and future locations with details about their view modes.

### Navigation History Data Flow

The following diagram illustrates how navigation history is managed:

```mermaid
graph TD
    A[User Action: Navigate] --> B{App::open / App::back / App::forward};
    B -- New Location --> C{App::push_history};
    C -- Current State --> D[NavigationLocation];
    D --> E[App::history (Vec<NavigationLocation>)];
    E -- Pop --> F[App::future (Vec<NavigationLocation>)];
    B -- Back --> G{App::pop_history};
    G -- From History --> D;
    B -- Forward --> H{App::pop_future};
    H -- From Future --> D;
    I[Command::Back] --> B;
    J[Command::Forward] --> B;
    K[Catalog::History] --> L[Browser::rows];
    L --> D;
```
**Diagram: Navigation History Management**

Sources: [src/tui/navigation.rs:12-26](), [src/tui/browser.rs:16](), [src/tui/browser.rs:147-187](), [src/tui/command.rs:20](), [src/tui/command.rs:21]()

## File Explorer and Type Browser

### File Explorer

The file explorer is a dedicated TUI component, `Explorer` [src/tui/explorer.rs:27-40](), used when `knife` is launched without a specific file or with a directory path (`knife <dir>`). It allows users to browse the file system, identify binary formats, and select a target for analysis.

The `Explorer` struct manages:
- `dir`: The current directory being explored [src/tui/explorer.rs:28]().
- `entries`: A list of `Entry` structs [src/tui/explorer.rs:29](), representing files and directories.
- `visible`: Indices of `entries` that match the current filter [src/tui/explorer.rs:30]().
- `selection`: The currently highlighted entry [src/tui/explorer.rs:31]().
- `filter`: The current search string [src/tui/explorer.rs:32]().
- `chosen`: The `PathBuf` of the file selected to be opened in the main workspace [src/tui/explorer.rs:39]().

The `Explorer::new` function [src/tui/explorer.rs:84-99]() initializes the explorer for a given directory. The `refresh` method [src/tui/explorer.rs:103-139]() reads the directory contents, populates `entries`, and sorts them (directories first, then alphabetically). It also attempts to `sniff_format` [src/tui/explorer.rs:44-69]() for each file to display PE/ELF/Mach-O badges. The `apply_filter` method [src/tui/explorer.rs:141-158]() updates the `visible` entries based on the `filter` string.

When a user `activate`s [src/tui/explorer.rs:175-196]() an entry (e.g., by pressing Enter):
- If it's a directory, the explorer navigates into it, updating `dir` and refreshing the view.
- If it's a file, its path is stored in `chosen`, signaling to the caller (the main `App`) to open it for analysis.

```mermaid
graph TD
    A[User starts knife] --> B{Is file specified?};
    B -- No --> C[Explorer::new(current_dir)];
    B -- Yes --> D[App::new(specified_file)];
    C --> E[Explorer::refresh];
    E -- Reads Dir --> F[Entry (name, is_dir, size, format)];
    F -- Sniff Format --> G[sniff_format];
    G -- PE/ELF/Mach-O --> F;
    E -- Sorts & Filters --> H[Explorer::entries];
    H --> I[Explorer::visible];
    I --> J[User navigates/filters];
    J -- Key Press --> K{Explorer::step / Explorer::apply_filter};
    J -- Enter --> L{Explorer::activate};
    L -- Is Dir --> C;
    L -- Is File --> M[Explorer::chosen (PathBuf)];
    M --> D;
```
**Diagram: File Explorer Workflow**

Sources: [src/tui/explorer.rs:27-40](), [src/tui/explorer.rs:28](), [src/tui/explorer.rs:29](), [src/tui/explorer.rs:30](), [src/tui/explorer.rs:31](), [src/tui/explorer.rs:32](), [src/tui/explorer.rs:39](), [src/tui/explorer.rs:84-99](), [src/tui/explorer.rs:103-139](), [src/tui/explorer.rs:44-69](), [src/tui/explorer.rs:141-158](), [src/tui/explorer.rs:175-196]()

### Type Browser

The type browser is part of the general `Browser` mechanism [src/tui/browser.rs:71-77]() in the TUI, which is used to display various "catalogs" of information. When the `Types` command [src/tui/command.rs:9]() is executed, the `App` sets its `left` view to `LeftView::Types` [src/tui/command.rs:115]() and its `focus` to `Focus::Functions` (which is a general focus for the left pane) [src/tui/command.rs:116]().

The `Browser` struct holds:
- `catalog`: The type of catalog being displayed (e.g., `Catalog::Types`) [src/tui/browser.rs:72]().
- `rows`: A vector of `Row` structs [src/tui/browser.rs:73](), each representing an item in the catalog.
- `visible`: Indices of `rows` that match the current filter [src/tui/browser.rs:74]().
- `selection`: The currently selected row [src/tui/browser.rs:75]().
- `filter`: The current filter string [src/tui/browser.rs:76]().

The `show_catalog` method [src/tui/browser.rs:147-187]() is responsible for populating the `rows` based on the selected `Catalog`. For `Catalog::Types`, it would query the analysis engine for available types and format them into `Row` objects. The `filter` method [src/tui/browser.rs:86-100]() allows users to search within the displayed types.

Sources: [src/tui/browser.rs:71-77](), [src/tui/browser.rs:72](), [src/tui/browser.rs:73](), [src/tui/browser.rs:74](), [src/tui/browser.rs:75](), [src/tui/browser.rs:76](), [src/tui/browser.rs:86-100](), [src/tui/browser.rs:147-187](), [src/tui/command.rs:9](), [src/tui/command.rs:115](), [src/tui/command.rs:116]()

## Demo Recording Mode

The `knife` TUI includes a deterministic demo recording mode, enabled by the `record` feature [src/tui/record.rs:12](). This mode is used to generate high-quality, artifact-free animations for documentation, such as the README's animation [src/tui/record.rs:3-9]().

Instead of screen capturing, the `knife-record` binary [src/tui/record.rs:16]() drives the `App` through a scripted session. It renders each step into an off-screen `TestBackend` [src/tui/record.rs:22]() and then writes the cell data to JSON [src/tui/record.rs:166-177](). An offline rasterizer then converts these JSON frames into an animation.

The demo script is parsed by `parse_script` [src/tui/record.rs:59-108]() from a text file, with commands like `size`, `splash`, `hold`, `key`, and `type` [src/tui/record.rs:35-46](). The `parse_key` function [src/tui/record.rs:111-155]() translates human-readable key descriptions (e.g., "shift+p", "enter") into `KeyEvent` objects.

This recording mechanism ensures that the generated visuals are consistent across different environments and accurately reflect the TUI's rendering logic.

Sources: [src/tui/record.rs:3-9](), [src/tui/record.rs:12](), [src/tui/record.rs:16](), [src/tui/record.rs:22](), [src/tui/record.rs:35-46](), [src/tui/record.rs:59-108](), [src/tui/record.rs:111-155](), [src/tui/record.rs:166-177]()

---

# Page: MCP Server and Tool Catalog

# MCP Server and Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/MCP.md](docs/MCP.md)
- [src/api/listing.rs](src/api/listing.rs)
- [src/formats/elf_headers.rs](src/formats/elf_headers.rs)
- [src/mcp.rs](src/mcp.rs)
- [src/tools.rs](src/tools.rs)
- [tests/api_boundary.rs](tests/api_boundary.rs)

</details>



The Model Context Protocol (MCP) server in `knife` provides a JSON-RPC 2.0 interface over standard I/O (stdio) [src/mcp.rs:1-2](). This allows external agents to drive `knife`'s analysis engine and access its various tools. The server reuses the same core analysis, listing, decompilation, and audit functionalities available in the command-line interface (CLI) and Text User Interface (TUI) [src/mcp.rs:3-4](). This ensures consistency in findings and behavior across all frontends.

The communication protocol is newline-delimited JSON, with one message per line [src/mcp.rs:6-7](). Logs are directed to stderr to keep the stdout stream clean [src/mcp.rs:7](). The server operates on one binary at a time, which can be specified at startup via `knife mcp --file PATH` or dynamically changed mid-session using the `open` tool [src/mcp.rs:9-11](). This design optimizes for agent interaction by reducing redundant path specifications and leveraging a session cache [src/mcp.rs:11-13]().

## Server Architecture and Data Flow

The MCP server is implemented in `src/mcp.rs`. It manages the lifecycle of a `Server` struct [src/mcp.rs:84-90]() which holds the currently targeted binary path and a session cache.

### Server Initialization and Request Handling

The `run` function [src/mcp.rs:93-100]() initializes the server, locking stdin and stdout for communication. It then enters a loop, reading newline-delimited frames [src/mcp.rs:102]() and processing them as JSON-RPC 2.0 messages.

```mermaid
graph TD
    A[Client] -->|JSON-RPC Request (stdin)| B(MCP Server `src/mcp.rs::run`)
    B --> C{Read Frame `src/mcp.rs::read_frame`}
    C -->|Frame too large| D[Parse Error `src/mcp.rs::parse_error`]
    C -->|Invalid JSON| D
    C -->|Valid JSON Message| E{Extract `id` and `method`}
    E -->|No `id` (Notification)| F[Process Notification (no reply)]
    E -->|Has `id` (Request)| G{Catch Panic `std::panic::catch_unwind`}
    G -->|Panic Occurs| H[Report Panic Error `src/mcp.rs::err_panic`]
    G -->|No Panic| I{Match `method`}
    I -->|`initialize`| J[Call `initialize` `src/mcp.rs::initialize`]
    I -->|`ping`| K[Return empty JSON]
    I -->|`tools/list`| L[Call `tool_list` `src/mcp.rs::tool_list`]
    I -->|`tools/call`| M[Call `call_tool` `src/mcp.rs::call_tool`]
    I -->|Unknown Method| N[Method Not Found Error `src/mcp.rs::err`]
    J -->|JSON-RPC Response (stdout)| A
    K -->|JSON-RPC Response (stdout)| A
    L -->|JSON-RPC Response (stdout)| A
    M -->|JSON-RPC Response (stdout)| A
    N -->|JSON-RPC Response (stdout)| A
    D -->|JSON-RPC Error Response (stdout)| A
```
**Diagram: MCP Server Request Processing Flow**
Sources: [src/mcp.rs:93-144]()

### Session Cache and Panic Isolation

The `Server` struct maintains a `cache` field, which stores the `(String, Session)` tuple of the last analyzed file [src/mcp.rs:88-89](). This prevents re-running the entire analysis engine for repeated tool calls on the same target [src/mcp.rs:88-89]().

A critical aspect of the server's robustness is its panic isolation mechanism. Each incoming request is wrapped in `std::panic::catch_unwind` [src/mcp.rs:133](). If an analysis operation panics (e.g., due to malformed or adversarial input), the panic is caught, reported as an error reply to the client, and the poisoned session is dropped [src/mcp.rs:131-133](). This ensures that subsequent calls re-analyze the target cleanly, preventing a single bad input from crashing the entire server.

```mermaid
graph TD
    A[Client Request] --> B{MCP Server `src/mcp.rs`}
    B --> C{Check `Server::cache` `src/mcp.rs::Server::cache`}
    C -->|Cache Hit| D[Use Cached `Session`]
    C -->|Cache Miss or New Target| E[Create New `Session` `crate::workspace::Session::open`]
    E --> F[Perform Analysis `crate::analysis::engine`]
    F --> G[Update `Server::cache`]
    G --> H{Execute Tool `src/mcp.rs::call_tool`}
    H -->|Tool Panics| I[Catch Panic `std::panic::catch_unwind`]
    I --> J[Report Error to Client `src/mcp.rs::err_panic`]
    I --> K[Drop Poisoned `Session` from `Server::cache`]
    H -->|Tool Succeeds| L[Return Result to Client]
```
**Diagram: Session Caching and Panic Handling**
Sources: [src/mcp.rs:84-90](), [src/mcp.rs:131-133](), [src/mcp.rs:133-144]()

## Tool Catalog

The `knife` MCP server exposes a comprehensive set of tools, categorized into read-only and write-enabled operations. These tools are defined in `src/tools.rs` and `src/mcp.rs`.

### Read-Only Tools

The `src/tools.rs` module defines the `ReadTool` struct [src/tools.rs:25-30]() and the `catalog()` function [src/tools.rs:51-96]() which provides a stable, ordered list of all read-only tools. Each tool has a `name`, `description`, and JSON-Schema `params` [src/tools.rs:25-30]().

The `dispatch` function in `src/tools.rs` [src/tools.rs:101-124]() is responsible for executing a tool by its name against a given `Session` and arguments.

```mermaid
graph TD
    A[Client Request `tools/call`] --> B{`src/mcp.rs::call_tool`}
    B --> C{Get `Session` from `Server::cache` or `open` new one}
    C --> D{Parse Tool Name and Arguments}
    D --> E{`src/tools.rs::dispatch(session, name, args)`}
    E --> F{Match Tool Name}
    F -->|`info`| G[`src/tools.rs::info`]
    F -->|`list_functions`| H[`src/tools.rs::list_functions`]
    F -->|`disassemble`| I[`src/tools.rs::disassemble`]
    F -->|`decompile`| J[`src/tools.rs::decompile`]
    F -->|`audit`| K[`src/tools.rs::run_audit`]
    F -->|`xrefs`| L[`src/tools.rs::callers`]
    F -->|`callees`| M[`src/tools.rs::callees`]
    F -->|`paths_to`| N[`src/tools.rs::paths_to`]
    F -->|`trace_taint`| O[`src/tools.rs::trace_taint`]
    F -->|`strings`| P[`src/tools.rs::strings_tool`]
    F -->|`iocs`| Q[`src/tools.rs::iocs`]
    F -->|`imports`| R[`src/tools.rs::imports`]
    F -->|`exports`| S[`src/tools.rs::exports`]
    F -->|`elf_structure`| T[`src/tools.rs::elf_structure`]
    F -->|`capabilities`| U[`src/tools.rs::capabilities_tool`]
    F -->|`hardening`| V[`crate::analysis::hardening::run`]
    F -->|`triage`| W[`src/tools.rs::triage_tool`]
    F -->|`signing`| X[`crate::analysis::signing::summarize`]
    F -->|`hashes`| Y[`src/tools.rs::hashes_tool`]
    F -->|`entropy`| Z[`src/tools.rs::entropy_tool`]
    F -->|`driver_report`| AA[`src/tools.rs::driver_report_tool`]
    F -->|`call_graph`| BB[`src/tools.rs::call_graph`]
    F -->|`sinks`| CC[`src/tools.rs::sinks_tool`]
    F -->|`signatures`| DD[`src/tools.rs::signatures_tool`]
    F -->|`loldrivers`| EE[`src/tools.rs::loldrivers_tool`]
    F -->|`read_bytes`| FF[`src/tools.rs::read_bytes`]
    F -->|Unknown| GG[Error: "method not found"]
    G,H,I,J,K,L,M,N,O,P,Q,R,S,T,U,V,W,X,Y,Z,AA,BB,CC,DD,EE,FF,GG --> HH[Return JSON Result]
    HH --> B
```
**Diagram: Read-Only Tool Dispatch**
Sources: [src/tools.rs:101-124]()

Examples of read-only tools include:
*   `info`: Provides basic binary information like format, architecture, entry point, sections, and function/import counts [src/tools.rs:53]().
*   `list_functions`: Lists recovered functions with their address, name, and incoming call count [src/tools.rs:54-55]().
*   `disassemble`: Returns the disassembly of a specified function [src/tools.rs:56-57]().
*   `decompile`: Provides pseudocode for a given function [src/tools.rs:58-59]().
*   `audit`: Ranks dangerous call sites based on argument exploitability [src/tools.rs:60-61]().
*   `elf_structure`: Provides detailed information about ELF headers, program headers, and section headers [src/tools.rs:76-80](). This tool was enhanced in v1.8.1 to cover file header, program header, and section header details, including raw values, decoded meanings, file offsets, entry sizes, and mapped addresses [CHANGELOG.md:5-8]().

### Write-Enabled Tools

The MCP server also supports tools that modify the session's persistent database, such as setting names, notes, prototypes, and staging patches [docs/MCP.md:107-110](). These operations are handled by the `src/mcp.rs` module directly, as they interact with the `Session`'s mutable state.

```mermaid
graph TD
    A[Client Request `tools/call`] --> B{`src/mcp.rs::call_tool`}
    B --> C{Get `Session` (mutable) from `Server::cache`}
    C --> D{Parse Tool Name and Arguments}
    D --> E{Match Tool Name}
    E -->|`open`| F[`src/mcp.rs::open_tool`]
    E -->|`set_name`| G[`src/mcp.rs::set_name_tool`]
    E -->|`set_note`| H[`src/mcp.rs::set_note_tool`]
    E -->|`set_prototype`| I[`src/mcp.rs::set_prototype_tool`]
    E -->|`stage_patch`| J[`src/mcp.rs::stage_patch_tool`]
    F,G,H,I,J --> K[Update `Session` and Database]
    K --> L[Return JSON Result]
    L --> B
```
**Diagram: Write-Enabled Tool Dispatch**
Sources: [src/mcp.rs:138-141]()

These tools include:
*   `open`: Binds or replaces the current target binary, returning a summary similar to `info` [docs/MCP.md:81]().
*   `set_name`: Persists an analyst-defined name for code at a specific address [docs/MCP.md:107]().
*   `set_note`: Attaches an analyst note to an address [docs/MCP.md:108]().
*   `set_prototype`: Sets a function's return and parameter C types [docs/MCP.md:109]().
*   `stage_patch`: Stages a byte patch at a file offset. These patches are staged in the database and can be written to the binary using `knife patch --export` [docs/MCP.md:110]().

### Limits and Considerations

The MCP server has several built-in limits to ensure stability and prevent resource exhaustion:
*   **Single Target per Process**: Each MCP server process handles one binary at a time [docs/MCP.md:144]().
*   **Architecture Support**: Decompilation, audit, taint tracing, and driver reports are x86/x64 only [docs/MCP.md:145-147](). Disassembly also supports AArch64 [docs/MCP.md:147]().
*   **Result Row Limit**: Results are capped at 400 rows to prevent unbounded output from pathological binaries [src/tools.rs:21](), [docs/MCP.md:148-149]().
*   **Analysis Budget**: Analysis is bounded by an instruction budget, truncating very large binaries rather than allowing them to consume excessive resources [docs/MCP.md:150-151]().

Sources: [src/mcp.rs:1-14](), [src/mcp.rs:21-55](), [src/mcp.rs:61-81](), [src/mcp.rs:84-100](), [src/mcp.rs:102-144](), [src/tools.rs:1-7](), [src/tools.rs:19-22](), [src/tools.rs:25-30](), [src/tools.rs:32-46](), [src/tools.rs:51-96](), [src/tools.rs:98-101](), [src/tools.rs:101-124](), [docs/MCP.md:1-17](), [docs/MCP.md:60-75](), [docs/MCP.md:77-114](), [docs/MCP.md:143-151](), [CHANGELOG.md:5-8]()

---

# Page: Development, Testing and Release

# Development, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/api.rs](src/api.rs)
- [src/api/binary_summary.rs](src/api/binary_summary.rs)

</details>



This page provides a high-level overview of the development workflow, testing infrastructure, continuous integration/delivery (CI/CD) pipelines, and demo tooling for the `knife` codebase. It outlines how contributors can engage with the project, how code quality is maintained, and how releases and demonstrations are managed. Deeper technical details for each topic are covered in dedicated child pages.

## Contributor Workflow

Contributors are encouraged to submit bug reports, feature ideas, and pull requests. Before submitting a pull request, contributors should ensure their changes pass local checks for formatting, linting, and testing. The project maintains a clear layout for its source code, with `src/main.rs` handling CLI and TUI rendering, `src/model.rs` defining the format-neutral `Binary` model, `src/formats/` containing format-specific parsers, and `src/analysis/` housing the core analysis engine [CONTRIBUTING.md:19-26](). `knife` is designed as a static analyzer and must never execute the files it analyzes [CONTRIBUTING.md:30-31]().

## Testing

The `knife` project employs a comprehensive test suite to ensure correctness and robustness. This includes unit tests for new analysis logic, which are typically found within `#[cfg(test)]` modules in the `src/analysis/` directory [CONTRIBUTING.md:16-17](). The test suite covers various aspects of the application, from API boundaries to format-specific parsing and CLI interactions.

For details, see [Testing and Robustness](#6.1).

## CI/CD and Release Management

The project utilizes GitHub Actions for its continuous integration and delivery pipeline. This automates the process of testing, linting, and building releases across multiple operating systems. The CI workflow ensures that all pushed code and pull requests adhere to quality standards before being merged. Release builds are triggered by specific Git tags and artifacts are uploaded for distribution.

For details, see [CI, Release and Demo Assets](#6.2).

## Demo Tooling

To facilitate demonstrations and showcase `knife`'s capabilities, a set of specialized tools and scripts are provided. These tools enable recording interactive TUI sessions, rasterizing frames into visual assets, and managing demo-specific configurations.

For details, see [CI, Release and Demo Assets](#6.2).

### Development Workflow Diagram

```mermaid
graph TD
    A[Contributor] --> B{Code Changes};
    B --> C[Run Local Checks];
    C --> D{cargo fmt --check};
    C --> E{cargo clippy -- -D warnings};
    C --> F{cargo test};
    D & E & F -- Pass --> G[Create Pull Request];
    G --> H[GitHub Actions CI];
    H -- Test & Lint --> I{Build Release};
    I -- If Tagged --> J[Publish Release Artifacts];
    I -- Else --> K[Merge to main];

    subgraph Local Development
        C
        D
        E
        F
    end

    subgraph CI/CD Pipeline
        H
        I
        J
        K
    end
```
Sources:
- [CONTRIBUTING.md:10-14]()
- [.github/workflows/ci.yml:1-54]()

### Core Codebase Layout

```mermaid
graph TD
    A[src/main.rs] --> B[CLI and TUI Rendering];
    A --> C[src/model.rs];
    C --> D[Format-Neutral Binary Model];
    A --> E[src/formats/];
    E --> F[PE / ELF / Mach-O Parsing];
    A --> G[src/analysis/];
    G --> H[Analysis Engine];

    subgraph Core Components
        B
        D
        F
        H
    end
```
Sources:
- [CONTRIBUTING.md:21-26]()
- [src/api.rs:1-65]()
- [src/api/binary_summary.rs:1-208]()

---

# Page: Testing and Robustness

# Testing and Robustness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/thunks.rs](src/analysis/thunks.rs)
- [src/formats/fixture.rs](src/formats/fixture.rs)
- [src/robustness.rs](src/robustness.rs)
- [src/tools.rs](src/tools.rs)
- [tests/api_boundary.rs](tests/api_boundary.rs)
- [tests/zz_dump_fixture.rs](tests/zz_dump_fixture.rs)

</details>



This page details the testing infrastructure and robustness mechanisms within the `knife` codebase. It covers the various test suites, including API boundary tests, CLI tests, and the comprehensive robustness tests designed to prevent crashes on malformed inputs. It also describes the use of synthetic fixtures and the analysis budget that ensures predictable performance.

## Test Suites

The `knife` project employs several test suites to ensure correctness and stability. These tests are located primarily in the `tests/` directory and cover different aspects of the application.

### API Boundary Tests

The `api_boundary.rs` test suite [tests/api_boundary.rs:1-934]() focuses on validating the public API facade (`src/api`). These tests ensure that the API functions behave as expected and that the data structures returned are consistent. They cover a wide range of functionalities, including:

*   **Binary Summary**: Verifying that `TargetIdentity` [tests/api_boundary.rs:61-96]() correctly reflects the session's binary properties like path, SHA256, format, architecture, image base, entry point, and function counts.
*   **Function Navigation**: Testing `navigation::functions` [tests/api_boundary.rs:97-108]() for listing all functions and filtered functions (e.g., `named_only`).
*   **Cross-References (Xrefs)**: Validating `navigation::xrefs` [tests/api_boundary.rs:109-119]() for both incoming (`XrefDirection::To`) and outgoing (`XrefDirection::From`) references.
*   **Call Paths**: Ensuring `navigation::direct_paths` [tests/api_boundary.rs:128-145]() correctly identifies call chains to a target function.
*   **Disassembly and Listing**: Testing `ListingIndex::disassemble` [tests/api_boundary.rs:147-168]() for retrieving disassembly by function name or address.
*   **Strings**: Verifying `listing.strings` [tests/api_boundary.rs:169-194]() correctly extracts strings and their associated metadata.
*   **Driver Surface Analysis**: Testing `DriverSurfaceQuery` [tests/api_boundary.rs:3-3]() for kernel driver-specific analysis.
*   **Analyst Edits**: Validating `apply_analyst_edit` [tests/api_boundary.rs:4-4]() for applying modifications to the analysis session.

These tests often use synthetic binaries generated by `src/formats/fixture.rs` to create controlled scenarios. For example, `pe_with_iat_call()` [tests/api_boundary.rs:71-71]() is used to test import address table (IAT) resolution.

Sources:
* [tests/api_boundary.rs:1-934]()
* [tests/api_boundary.rs:3-3]()
* [tests/api_boundary.rs:4-4]()
* [tests/api_boundary.rs:61-96]()
* [tests/api_boundary.rs:71-71]()
* [tests/api_boundary.rs:97-108]()
* [tests/api_boundary.rs:109-119]()
* [tests/api_boundary.rs:128-145]()
* [tests/api_boundary.rs:147-168]()
* [tests/api_boundary.rs:169-194]()

### CLI Tests

The `knife` CLI is tested through various integration tests, such as `elf_headers_cli` and `reference_cli`. These tests typically involve invoking the `knife` executable with specific arguments and asserting on the output. While the specific test files for these were not provided, the `src/tools.rs` [src/tools.rs:1-671]() module defines the catalog of read-only tools that the CLI (and other frontends) dispatch to. This catalog ensures consistency across interfaces.

The `dispatch` function [src/tools.rs:101-124]() in `src/tools.rs` is central to how CLI commands are executed, mapping tool names to their corresponding analysis functions.

```mermaid
graph TD
    A[CLI Command] --> B{Dispatch Tool};
    B --> C{Tool Name};
    C -- "e.g., 'info'" --> D[tools::info(Session)];
    C -- "e.g., 'list_functions'" --> E[tools::list_functions(Session, Args)];
    C -- "e.g., 'disassemble'" --> F[tools::disassemble(Session, Selector)];
    D -- "Returns JSON" --> G[CLI Output];
    E -- "Returns JSON" --> G;
    F -- "Returns JSON" --> G;
```
**Diagram: CLI Tool Dispatch Flow**

Sources:
* [src/tools.rs:1-671]()
* [src/tools.rs:101-124]()

### Fixture Dump

The `tests/zz_dump_fixture.rs` [tests/zz_dump_fixture.rs:1-6]() test is a utility for dumping synthetic binaries to disk. This is useful for debugging and for generating test cases that can be inspected with external tools. For example, `zz_dump_fixture_again` [tests/zz_dump_fixture.rs:2-6]() writes a PE file with driver characteristics to a temporary directory.

Sources:
* [tests/zz_dump_fixture.rs:1-6]()
* [tests/zz_dump_fixture.rs:2-6]()

## Synthetic Fixtures

Synthetic binaries are crucial for testing the parsing and analysis logic without relying on external files or specific system configurations. These fixtures are generated programmatically in `src/formats/fixture.rs` [src/formats/fixture.rs:1-1016]().

The `fixture.rs` module provides functions to create various binary formats, including:

*   `elf_with_plt_call()` [src/formats/fixture.rs:37-131](): A 64-bit x86 ELF executable that calls `strcpy` through a PLT stub. This tests the resolution of dynamic symbols through the PLT/GOT mechanism.
*   `elf_aarch64_call()` [src/formats/fixture.rs:160-172](): A 64-bit AArch64 ELF with an internal function call, used to test AArch64 disassembly and function recovery.

These fixtures are designed to be small but representative, exercising specific features of the binary formats and the analysis engine. They are used extensively in the `api_boundary` tests and robustness tests.

```mermaid
graph TD
    A[src/formats/fixture.rs] --> B{elf_with_plt_call()};
    A --> C{elf_aarch64_call()};
    A --> D{pe_with_iat_call()};
    B -- "Generates ELF binary bytes" --> E[tests/api_boundary.rs];
    C -- "Generates AArch64 ELF bytes" --> E;
    D -- "Generates PE binary bytes" --> E;
    E -- "Uses generated bytes" --> F[Session::open];
    F -- "Analyzes binary" --> G[API Calls];
    G -- "Asserts on results" --> H[Test Pass/Fail];
```
**Diagram: Synthetic Fixture Usage**

Sources:
* [src/formats/fixture.rs:1-1016]()
* [src/formats/fixture.rs:37-131]()
* [src/formats/fixture.rs:160-172]()

## Robustness Guards and Analysis Budgets

The `src/robustness.rs` [src/robustness.rs:1-253]() module is dedicated to ensuring that `knife` never crashes, even when presented with hostile or malformed input files. This is critical for a tool that processes untrusted binaries. The core principle is that the analysis pipeline should always return, either with a successful result or an error, but never panic.

Key aspects of the robustness testing include:

*   **Deterministic PRNG**: A custom `Lcg` [src/robustness.rs:23-43]() (Linear Congruential Generator) is used to generate reproducible random data for fuzzing, ensuring that any discovered crash can be reliably reproduced.
*   **`exercise` function**: This function [src/robustness.rs:47-52]() takes a byte slice and runs the entire analysis pipeline (`crate::formats::analyze`, `run_analyzers`) on it. The only assertion is that it does not panic.
*   **`run_analyzers` function**: This function [src/robustness.rs:56-87]() executes various analysis components like hardening, sinks, engine analysis, string extraction, function listing, decompilation, and driver reporting.
*   **Analysis Budget**: A small `ANALYSIS_BUDGET` (e.g., `4_000` in `engine::analyze`) [src/robustness.rs:64-64]() is used during robustness tests. This budget limits the computational resources spent on any single analysis pass, preventing pathological inputs from causing infinite loops or excessive memory consumption, while still ensuring that all analysis paths are entered.
*   **Random Buffers**: Tests like `random_buffers_never_panic` [src/robustness.rs:89-97]() feed randomly generated byte sequences of varying lengths to the `exercise` function.
*   **Tiny Buffers**: `tiny_buffers_never_panic` [src/robustness.rs:99-106]() specifically tests edge cases with very small buffers (0 to 80 bytes), which are common sources of off-by-one errors.
*   **Plausible Headers over Garbage**: `plausible_headers_over_garbage_never_panic` [src/robustness.rs:108-130]() constructs buffers with valid magic bytes (e.g., `MZ`, `ELF`) followed by random garbage. This forces format parsers to delve deep into their structure-walking logic before encountering malformed data, exposing potential vulnerabilities.
*   **Truncations**: The `truncations` function [src/robustness.rs:156-163]() tests every prefix of a known good file, ensuring that parsers handle incomplete files gracefully.
*   **Bit Flips**: The `bit_flips` function [src/robustness.rs:168-185]() introduces single-byte corruptions at every offset of a good file, simulating subtle data corruption that might bypass initial header checks.

The `STRUCTURED_PREFIX` [src/robustness.rs:146-146]() and `TAIL_STRIDE` [src/robustness.rs:149-149]() constants are used to optimize robustness testing by performing a full analysis pipeline more frequently on the initial, structured parts of a file and less frequently on the tail.

```mermaid
graph TD
    A[Input Bytes] --> B{crate::formats::analyze};
    B -- "Ok(Binary)" --> C{run_analyzers(Binary, Bytes)};
    B -- "Err" --> D[Return];
    C --> E[hardening::run];
    C --> F[sinks::cluster];
    C --> G[engine::analyze(..., ANALYSIS_BUDGET)];
    C --> H[sinks::find];
    C --> I[audit::run];
    C --> J[listing::string_map];
    C --> K[listing::function (for first 6 functions)];
    C --> L[ir::decompile (for first 6 functions)];
    C --> M[driver::report];
    C --> N[listing::data_view (for various addresses)];
    E & F & G & H & I & J & K & L & M & N --> D;
    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Robustness Test Pipeline (`exercise` and `run_analyzers`)**

Sources:
* [src/robustness.rs:1-253]()
* [src/robustness.rs:23-43]()
* [src/robustness.rs:47-52]()
* [src/robustness.rs:56-87]()
* [src/robustness.rs:64-64]()
* [src/robustness.rs:89-97]()
* [src/robustness.rs:99-106]()
* [src/robustness.rs:108-130]()
* [src/robustness.rs:146-146]()
* [src/robustness.rs:149-149]()
* [src/robustness.rs:156-163]()
* [src/robustness.rs:168-185]()

### Thunk Resolution Robustness

The `src/analysis/thunks.rs` [src/analysis/thunks.rs:1-425]() module, responsible for resolving forwarding stubs (PLT/GOT entries, IAT thunks) to their imported function names, is also designed with robustness in mind. It explicitly handles different architectures (x86/AMD64, AArch64) and their specific instruction patterns for thunks. The `resolve` function [src/analysis/thunks.rs:31-64]() iterates through executable sections, scanning for known opcode patterns rather than relying on full disassembly, which is more resilient to malformed code. False positives are filtered by ensuring that the displacement in the thunk instruction points to a known import slot.

Sources:
* [src/analysis/thunks.rs:1-425]()
* [src/analysis/thunks.rs:31-64]()

---

# Page: CI, Release and Demo Assets

# CI, Release and Demo Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitignore](.gitignore)
- [assets/demo.gif](assets/demo.gif)
- [assets/demo.mp4](assets/demo.mp4)
- [assets/hero.png](assets/hero.png)
- [scripts/demo.knife](scripts/demo.knife)
- [scripts/rasterize-frames.py](scripts/rasterize-frames.py)
- [scripts/record-demo.sh](scripts/record-demo.sh)
- [scripts/release-notes.sh](scripts/release-notes.sh)
- [src/bin/knife-record.rs](src/bin/knife-record.rs)

</details>



This page details the continuous integration (CI) and release workflows for the `knife` project, as well as the tooling and assets used to generate the project's demo recordings. It covers GitHub Actions workflows for CI and publishing, the `release-notes.sh` script, and the `knife-record` binary and associated scripts (`record-demo.sh`, `rasterize-frames.py`, `demo.knife`) used for creating animated demos.

## GitHub Actions Workflows

The `knife` project uses GitHub Actions for its CI/CD pipeline, defined in the `.github/workflows/` directory.

### CI Workflow (`ci.yml`)

The `ci.yml` workflow [`.github/workflows/ci.yml`:1-55]() is triggered on pushes to the `main` branch and on pull requests [`.github/workflows/ci.yml`:3-7](). It consists of three main jobs: `test`, `lint`, and `release`.

#### Test Job

The `test` job [`.github/workflows/ci.yml`:12-24]() runs on `ubuntu-latest`, `windows-latest`, and `macos-latest` operating systems. It checks out the repository, sets up a stable Rust toolchain, caches Rust dependencies, and then builds and tests the project using `cargo build --verbose` [`.github/workflows/ci.yml`:23]() and `cargo test --verbose` [`.github/workflows/ci.yml`:24]().

#### Lint Job

The `lint` job [`.github/workflows/ci.yml`:26-36]() runs on `ubuntu-latest`. It checks out the repository, sets up a stable Rust toolchain with `clippy` and `rustfmt` components [`.github/workflows/ci.yml`:31-32](), caches Rust dependencies, and then runs `cargo fmt --check` [`.github/workflows/ci.yml`:35]() to enforce code formatting and `cargo clippy -- -D warnings` [`.github/workflows/ci.yml`:36]() to catch common code issues and enforce best practices.

#### Release Build Job

The `release` job [`.github/workflows/ci.yml`:38-55]() is conditional, running only if the `test` and `lint` jobs succeed and the push is a tag starting with `v` (e.g., `v1.0.0`) [`.github/workflows/ci.yml`:40-41](). This job also runs on `ubuntu-latest`, `windows-latest`, and `macos-latest`. It checks out the repository, sets up a stable Rust toolchain, builds the project in release mode using `cargo build --release` [`.github/workflows/ci.yml`:48](), and then uploads the compiled `knife` binary as an artifact [`.github/workflows/ci.yml`:49-53]().

### Publish Workflow (`publish.yml`)

The `publish.yml` workflow [`.github/workflows/publish.yml`:1-55]() is responsible for creating GitHub releases and attaching compiled binaries. It is triggered on pushes of tags matching `v*` (e.g., `v1.0.0`) [`.github/workflows/publish.yml`:3-5]() or can be manually dispatched via `workflow_dispatch` [`.github/workflows/publish.yml`:6-8]().

#### Build Job

The `build` job [`.github/workflows/publish.yml`:13-55]() runs for multiple targets and operating systems defined in a matrix [`.github/workflows/publish.yml`:19-23](). For each target, it performs the following steps:
1.  **Checkout**: Checks out the repository with `fetch-depth: 0` to ensure full Git history for `git describe` [`.github/workflows/publish.yml`:26-28]().
2.  **Rust Toolchain**: Installs the stable Rust toolchain for the specific target [`.github/workflows/publish.yml`:28-31]().
3.  **Build**: Compiles the `knife` binary in release mode for the target [`.github/workflows/publish.yml`:31]().
4.  **Package**: This step [`.github/workflows/publish.yml`:32-43]() creates a distributable archive (either `.zip` for Windows or `.tgz` for others) containing the `knife` binary, `LICENSE`, and `README.md`. The `dist` and `staging` directories are used for this process.
5.  **Release Notes**: Executes `scripts/release-notes.sh` [`.github/workflows/publish.yml`:48-51]() to extract the relevant section from `CHANGELOG.md` for the current version tag and appends a "Full Changelog" link. The output is saved to `notes.md`.
6.  **GitHub Release**: Uses `softprops/action-gh-release@v2` [`.github/workflows/publish.yml`:52-55]() to create or update a GitHub release, attaching the packaged binaries from the `dist` directory and using `notes.md` as the release body.

```mermaid
graph TD
    A[Push to main / Pull Request] --> B{ci.yml Workflow}
    B --> C[Test Job (Linux, Windows, macOS)]
    B --> D[Lint Job (Linux)]
    C --> E{All Jobs Pass?}
    D --> E
    E -- Yes --> F[Release Build Job (Linux, Windows, macOS)]
    F --> G[Upload knife binaries as artifacts]

    H[Push Tag v* / Manual Dispatch] --> I{publish.yml Workflow}
    I --> J[Build Job (Matrix of OS/Target)]
    J --> K[Checkout Repository]
    J --> L[Install Rust Toolchain]
    J --> M[Build knife --release]
    M --> N[Package Binary (zip/tgz)]
    N --> O[Generate Release Notes (scripts/release-notes.sh)]
    O --> P[Create GitHub Release (softprops/action-gh-release)]
    P --> Q[Attach Packaged Binaries]
```
**Diagram: GitHub Actions CI/CD Workflow**

Sources:
- [`.github/workflows/ci.yml`:1-55]()
- [`.github/workflows/publish.yml`:1-55]()
- [`scripts/release-notes.sh`:1-17]()

## Release Notes Generation (`release-notes.sh`)

The `release-notes.sh` script [`.github/workflows/publish.yml`:50]() is a bash script used by the `publish.yml` workflow to extract the relevant release notes for a given version from the `CHANGELOG.md` file.

The script takes one argument: the version number (e.g., `1.8.0`) [`.scripts/release-notes.sh`:5](). It uses `awk` to find the section in `CHANGELOG.md` corresponding to the provided version (identified by `## v<version>`) and prints all lines until the next version header [`.scripts/release-notes.sh`:6-10](). This extracted content is saved to `notes.md` [`.scripts/release-notes.sh`:10]().

If no section is found, the script exits with an error [`.scripts/release-notes.sh`:11-14](). Finally, it appends a "Full Changelog" link to `notes.md`, constructing the URL using the `GITHUB_REPOSITORY` environment variable and the previous Git tag [`.scripts/release-notes.sh`:15-17]().

```mermaid
graph TD
    A[Start] --> B{Input: Version (e.g., "1.8.0")}
    B --> C[Read CHANGELOG.md]
    C --> D{Find section "## v<Version>"}
    D -- Found --> E[Extract content until next "## v"]
    D -- Not Found --> F[Error: No CHANGELOG section]
    E --> G[Save extracted content to notes.md]
    G --> H[Get previous Git tag]
    H --> I[Construct "Full Changelog" link]
    I --> J[Append link to notes.md]
    J --> K[End]
    F --> K
```
**Diagram: `release-notes.sh` Logic**

Sources:
- [`scripts/release-notes.sh`:1-17]()

## Demo Assets and Recording

The `knife` project includes a set of tools and scripts to generate animated demos of its TUI interface, such as the `demo.gif` [assets/demo.gif]() and `demo.mp4` [assets/demo.mp4]() files found in the `assets/` directory. This process ensures reproducible, high-quality animations without screen capture artifacts.

### `knife-record` Binary

The `knife-record` binary [src/bin/knife-record.rs:1-20]() is a development-only tool, enabled by the `record` feature [src/bin/knife-record.rs:2](). Its purpose is to drive the `knife` TUI interface off-screen and record its state frame by frame.

It takes three command-line arguments: `TARGET`, `SCRIPT`, and `OUTDIR` [src/bin/knife-record.rs:16-18]().
-   `TARGET`: The binary to analyze (e.g., an ELF file).
-   `SCRIPT`: A path to a `.knife` script file (e.g., `scripts/demo.knife`).
-   `OUTDIR`: The directory where JSON files representing each frame will be saved.

The core logic is handled by `reknife::tui::record::record` [src/bin/knife-record.rs:19](), which simulates user input based on the script and captures the TUI's rendered state as JSON. Each JSON file contains a list of rows, where each row is a list of styled runs, including text, foreground color, background color, and bold status [scripts/rasterize-frames.py:4]().

### `demo.knife` Script

The `demo.knife` script [scripts/demo.knife:1-60]() is a sequence of commands and delays that `knife-record` executes to generate the demo frames. It defines the size of the terminal window (`size 110 30`) [scripts/demo.knife:4]() and then a series of `hold`, `key`, and `type` commands.

-   `size <cols> <rows>`: Sets the initial terminal dimensions.
-   `hold <milliseconds>`: Pauses for a specified duration.
-   `key <key_name> [count]`: Simulates pressing a key (e.g., `down`, `enter`, `backspace`, `tab`).
-   `type <text>`: Simulates typing text into the command prompt.

The `demo.knife` script [scripts/demo.knife:1-60]() demonstrates navigating through different views in the `knife` TUI, such as `functions`, `headers`, `segments`, `section-headers`, `strings`, and `compare`.

### `rasterize-frames.py` Script

The `rasterize-frames.py` script [scripts/rasterize-frames.py:1-222]() converts the JSON frame data generated by `knife-record` into PNG images. This script uses the Pillow library for image manipulation and optionally `fontTools` for advanced font metric analysis.

Key aspects of `rasterize-frames.py`:
-   **Font Handling**: It attempts to find suitable monospace fonts (e.g., Cascadia Mono, JetBrains Mono) and fallback fonts (e.g., Segoe UI Symbol) to ensure all characters, including box-drawing characters and special symbols, are rendered correctly [scripts/rasterize-frames.py:37-54](). It also handles bold variants of fonts [scripts/rasterize-frames.py:56-64]().
-   **Cell Grid Rendering**: The script calculates cell width and height based on the chosen font [scripts/rasterize-frames.py:122-131]() and renders each character within its grid cell. This ensures consistent spacing and alignment, regardless of the underlying terminal emulator [scripts/rasterize-frames.py:134-171]().
-   **Styling**: It applies foreground and background colors as specified in the JSON frame data [scripts/rasterize-frames.py:149-150]().
-   **Glyph Fallback**: If the primary font lacks a glyph for a character, it attempts to use a fallback font from a predefined chain [scripts/rasterize-frames.py:160-162]().

### `record-demo.sh` Script

The `record-demo.sh` script [scripts/record-demo.sh:1-41]() orchestrates the entire demo generation process.

1.  **Recording**: It first invokes `cargo run --release --quiet --features record --bin knife-record` [scripts/record-demo.sh:25-26]() to execute the `knife-record` binary, passing the target binary, the `demo.knife` script, and an output directory for JSON frames (defaulting to `target/demo-frames`) [scripts/record-demo.sh:20]().
2.  **Rasterizing**: Next, it calls `python scripts/rasterize-frames.py` [scripts/record-demo.sh:29]() to convert the JSON frames into individual PNG images.
3.  **Encoding**: Finally, it uses `ffmpeg` to combine the PNG images into an animated GIF (`assets/demo.gif`) [scripts/record-demo.sh:34-39](). A two-pass encoding process is used: first, a global palette is generated from all frames to ensure consistent colors and prevent banding, and then the GIF is encoded using this palette [scripts/record-demo.sh:34-39]().

```mermaid
graph TD
    A[record-demo.sh] --> B{knife-record binary}
    B -- "Input: TARGET, scripts/demo.knife" --> C[TUI Simulation]
    C -- "Output: frame-NNNN.json files in target/demo-frames" --> D{rasterize-frames.py script}
    D -- "Input: JSON frames" --> E[Render PNG images (frame-NNNN.png)]
    E -- "Output: PNG images in target/demo-frames" --> F{ffmpeg}
    F -- "Input: PNG images" --> G[Generate global palette]
    F -- "Input: PNG images, palette" --> H[Encode GIF (assets/demo.gif)]
    H --> I[End]

    subgraph "knife-record.rs"
        C
    end

    subgraph "scripts/demo.knife"
        C_sub[TUI Commands: size, hold, key, type]
        C --> C_sub
    end

    subgraph "rasterize-frames.py"
        D_sub[Pillow, FontTools]
        D --> D_sub
    end
```
**Diagram: Demo Generation Pipeline**

Sources:
- [`assets/demo.gif`:1-48]()
- [`assets/demo.mp4`:1-5]()
- [`scripts/demo.knife`:1-61]()
- [`scripts/rasterize-frames.py`:1-223]()
- [`scripts/record-demo.sh`:1-42]()
- [`src/bin/knife-record.rs`:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/analysis/aarch64.rs](src/analysis/aarch64.rs)
- [src/analysis/audit.rs](src/analysis/audit.rs)
- [src/analysis/flirt.rs](src/analysis/flirt.rs)
- [src/analysis/ir.rs](src/analysis/ir.rs)
- [src/analysis/mod.rs](src/analysis/mod.rs)
- [src/listing.rs](src/listing.rs)

</details>


This page provides definitions for key domain terms and jargon used within the `knife` codebase. It aims to clarify concepts related to binary analysis, reverse engineering, and the internal architecture of `knife`.

## Sink
A "sink" refers to a function call site that is considered potentially dangerous or interesting from a security perspective. These are typically API calls that can lead to vulnerabilities if their arguments are not properly controlled. Examples include `memcpy`, `malloc`, `printf`, or `strcpy`. `knife` identifies these sinks and can then perform further analysis on their arguments.

Sources:
* [src/analysis/audit.rs:1-10]()
* [README.md:36-39]()

## Provenance / Origin
"Provenance" in `knife` refers to the origin or source of a value, particularly an argument passed to a sink function. The `audit` module performs a backward data-flow walk to trace where an argument's value came from. An `Origin` is an enumeration that classifies this source.

### Origin Types
| Origin Type | Description |
| :---------- | :---------- |
| `Fixed` | A fixed address, like `lea reg, [rip+k]` or `mov reg, imm`. Not attacker-controlled. |
| `Dynamic` | Loaded from memory or copied from another register; a runtime value. |
| `Argument` | A value inherited from the function's calling convention arguments. |
| `External` | A return value from an API that introduces process-external input (e.g., `getenv`, `fgets`). |
| `Multiply` | Produced by a multiplication or a left shift. |
| `Subtract` | Produced by a subtraction. |
| `Constant` | A small constant immediate (a length known at compile time). |
| `Stack` | A pointer into the stack frame (`lea reg, [rsp+k]`). As a copy destination, this is a fixed-size stack buffer. |
| `Unknown` | No defining instruction was found in the block before the call. |

Sources:
* [src/analysis/audit.rs:1-15]()
* [src/analysis/audit.rs:102-124]()
* [src/analysis/audit.rs:128-145]()

## Finding
A "Finding" is a structured report generated by the `audit` module when a potentially exploitable pattern is detected at a sink call site. It includes details such as the address of the calling instruction, the API involved, a pattern identifier, severity, a detailed description, and a `trail` of instructions that led to the finding.

Sources:
* [src/analysis/audit.rs:80-98]()
* [README.md:36-40]()

## FLIRT-lite
"FLIRT-lite" is `knife`'s lightweight implementation of the Fast Library Identification and Recognition Technology (FLIRT) concept. It identifies known library functions by matching their machine-code prologues against a set of predefined signatures. Unlike full FLIRT, it does not use CRC of the function body, relying only on instruction byte patterns with wildcards for displacements. This is used to name common CRT/compiler-rt helpers that would otherwise appear as `sub_xxxx`.

### FLIRT-lite Signature Matching
```mermaid
graph TD
    A[Function Entry Point] --> B{Check Function Size};
    B -- Too Small --> C[No Match];
    B -- Sufficient Size --> D{Compare Bytes with Signature Mask};
    D -- All Masked Bytes Match --> E[Function Identified];
    D -- Mismatch --> C;
    E --> F[Assign Known Name];
    C --> G[Keep Original Name (sub_xxxx)];
```
**Diagram: FLIRT-lite Signature Matching Process**

Sources:
* [src/analysis/flirt.rs:1-10]()
* [src/analysis/flirt.rs:11-20]()
* [src/analysis/flirt.rs:23-38]()

## BYOVD
"BYOVD" stands for "Bring Your Own Vulnerable Driver." In the context of `knife`, it refers to the analysis capabilities specifically designed for kernel drivers, which are often exploited in BYOVD attacks. `knife` can report on device names, IRP dispatch tables, and IOCTL decoding, which are crucial for understanding driver vulnerabilities.

Sources:
* [src/analysis/mod.rs:7]() (driver module)
* [src/analysis/driver.rs]() (implied by module name)
* [README.md:119]() (driver summary in TUI)

## IRP / IOCTL
*   **IRP (I/O Request Packet)**: A data structure used by the Windows operating system to represent an I/O request. When a user-mode application requests an I/O operation (e.g., reading from a file, communicating with a device), the I/O Manager creates an IRP and sends it to the appropriate device driver. Drivers process IRPs to perform the requested operations.
*   **IOCTL (I/O Control)**: A specific type of IRP that allows user-mode applications to send arbitrary control codes directly to a device driver. These codes can trigger specific driver-defined functions, often used for configuration or specialized operations. `knife` can decode IOCTLs to understand the functionality exposed by a driver.

Sources:
* [src/analysis/driver.rs]() (implied by module name)
* [src/analysis/ktypes.rs]() (kernel types related to IRP/IOCTL)
* [src/analysis/ntapi.rs]() (NT API definitions)

## imphash
"imphash" (import hash) is a hash of a Portable Executable (PE) file's import table. It's a common method for identifying related malware samples, as malware families often share similar import patterns even if other parts of the binary change. `knife` computes and displays the imphash as part of its triage process.

Sources:
* [src/analysis/hashes.rs]() (implied by module name)
* [README.md:119]() (hashes in triage)

## xref
An "xref" (cross-reference) indicates a relationship between different parts of the code or data. In `knife`, xrefs track where a particular address is referenced. This can include calls to a function, data accesses, or jumps. `knife` distinguishes between different `XrefKind`s.

### XrefKind
```rust
pub enum XrefKind {
    Call,
    Jump,
    Data,
    Read,
    Write,
}
```
Sources:
* [src/listing.rs:140]()
* [src/analysis/engine.rs]() (where XrefKind is likely defined and used)
* [README.md:71]() (xrefs in TUI)
* [README.md:123-124]() (xrefs command)

## RVA / VA
*   **RVA (Relative Virtual Address)**: An address relative to the base address of the module (e.g., a DLL or EXE). It's the offset from where the module is loaded in memory. RVAs are commonly used in PE and ELF file formats.
*   **VA (Virtual Address)**: An absolute memory address within the virtual address space of a process. When a module is loaded, its base address is added to all RVAs to produce VAs. `knife` often works with VAs for consistency during analysis, but also handles RVAs and file offsets.

Sources:
* [src/listing.rs:65-66]() (addr field in Line enum)
* [src/listing.rs:164]() (va_to_off function)
* [src/analysis/engine.rs]() (off_to_va function)
* [README.md:86]() (va:0x.. in TUI goto command)

## CFG
**CFG (Control-Flow Graph)**: A directed graph representation of all paths that might be traversed through a program during its execution. Each node in the CFG represents a basic block (a sequence of instructions with a single entry and exit point), and edges represent possible transfers of control between basic blocks (e.g., jumps, calls, conditional branches). `knife` constructs CFGs for functions to enable various analyses like reachability and decompilation.

```mermaid
graph TD
    A[Entry Block] --> B{Conditional Branch};
    B -- True --> C[True Block];
    B -- False --> D[False Block];
    C --> E[Join Block];
    D --> E;
    E --> F[Exit Block];
```
**Diagram: Simple Control-Flow Graph**

Sources:
* [src/analysis/graphs.rs]() (implied by module name)
* [src/analysis/ir.rs:12]() (mentions CFG)
* [README.md:88]() (spatial CFG view in TUI)
* [README.md:126]() (graph command for CFG)

## phi
A "phi" node (or φ-function) is a concept from Static Single Assignment (SSA) form, used in `knife`'s intermediate representation (IR). It represents a value that could have come from multiple different control-flow paths merging at a basic block boundary. In `knife`'s `Expr` enum, `Phi` captures this by listing the possible input expressions from predecessor blocks.

Sources:
* [src/analysis/ir.rs:84-91]()

## Dominator
In a control-flow graph, a node A **dominates** node B if every path from the entry node to B must pass through A. Similarly, a node A **post-dominates** node B if every path from B to the exit node must pass through A. Dominator and post-dominator trees are fundamental structures used in `knife`'s decompiler for control-flow structuring (e.g., recovering `if`/`else` and `while` constructs).

Sources:
* [src/analysis/ir.rs:12-13]() (mentions dominators and post-dominators for structuring)
* [src/analysis/graphs.rs]() (where dominator analysis is likely implemented)

## CType
"CType" refers to a C-like type representation used within `knife`'s decompiler and type recovery system. It's part of the type lattice and is used for prototype-driven type inference. `knife` aims for conservative type recovery, initially limited to ABI parameters, returns, literals, and known library prototypes.

Sources:
* [src/analysis/ir.rs:17]() (mentions CType lattice and prototype-driven type inference)
* [src/analysis/ktypes.rs]() (kernel types)
* [README.md:132]() (type command)

## Session
A "Session" in `knife` represents the state of an ongoing analysis or interactive workspace. It encapsulates the loaded binary, the analysis results, and any user-defined annotations (names, notes, bookmarks, types, patches). Sessions are persistent and can be reloaded.

Sources:
* [src/api/mod.rs]() (implied by API facade)
* [src/workspace.rs]() (where Session lifecycle is managed)
* [README.md:106]() (session state in TUI)

## Db
The "Db" (database) is `knife`'s persistent storage mechanism for user annotations and analysis results. It uses a SHA-256 hash of the binary as a key, ensuring that annotations follow the binary regardless of its path. It stores names, notes, prototypes, types, variables, bookmarks, and staged patches.

Sources:
* [src/db.rs]() (Db definition)
* [src/analysis/ir.rs:25]() (Db import)
* [src/listing.rs:11]() (Db import)
* [README.md:106-108]() (Db persistence)

## ANALYSIS_BUDGET
`ANALYSIS_BUDGET` is a robustness guard in `knife` that limits the computational resources (e.g., time, instruction count) spent on analyzing a single function or binary. This prevents `knife` from getting stuck in infinite loops or spending excessive time on malformed or extremely complex code, ensuring responsiveness and preventing denial-of-service in automated analysis scenarios.

Sources:
* [src/analysis/engine.rs]() (where ANALYSIS_BUDGET is likely defined and enforced)
* [src/workspace.rs]() (where ANALYSIS_BUDGET is likely configured for sessions)
* [src/testing.rs]() (mentions analysis budgets for robustness)

## MCP
"MCP" stands for "Model Context Protocol." It's a JSON-RPC 2.0 server that `knife` can run over standard I/O. The MCP allows external tools or agents to interact with `knife` programmatically, querying analysis results and submitting commands. It provides a stable API for integration into larger security analysis pipelines.

Sources:
* [src/mcp.rs]() (MCP server implementation)
* [README.md:129]() (MCP command)
* [docs/MCP.md]() (usage documentation)

## Thunk
A "thunk" is a small piece of code that acts as an adapter or trampoline. In the context of binary analysis, thunks are often used for:
*   **Import Thunks**: In PE files, these are small code snippets that jump to the actual imported function's address, which is resolved at load time.
*   **PLT/GOT (Procedure Linkage Table/Global Offset Table)**: In ELF files, these tables and associated thunks handle dynamic linking, allowing functions in shared libraries to be called.
*   **Compiler-generated Thunks**: Used for various purposes like adjusting `this` pointers in C++ inheritance or implementing virtual calls.

`knife` resolves thunks to identify the ultimate target of a call, providing a clearer view of the program's control flow.

Sources:
* [src/analysis/thunks.rs]() (thunk resolution logic)
* [src/analysis/mod.rs:24]() (thunks module)

## PLT / IAT
*   **PLT (Procedure Linkage Table)**: Used in ELF binaries for dynamic linking. When a function from a shared library is called for the first time, the PLT entry for that function directs execution to a dynamic linker stub, which resolves the actual address of the function and updates the GOT. Subsequent calls then jump directly to the resolved address via the GOT.
*   **IAT (Import Address Table)**: Used in PE binaries for dynamic linking. It's a table of pointers to imported functions. When a PE file is loaded, the loader fills these entries with the actual memory addresses of the functions from loaded DLLs.

Both PLT and IAT serve similar purposes: enabling a binary to call functions located in external shared libraries or DLLs. `knife` parses these tables to identify imported functions and their call sites.

Sources:
* [src/formats/pe.rs]() (PE parsing, including IAT)
* [src/formats/elf.rs]() (ELF parsing, including PLT/GOT)
* [src/analysis/thunks.rs]() (thunk resolution, often involving PLT/IAT)

## Entropy
"Entropy" in binary analysis refers to a measure of randomness in a section of a binary. High entropy (close to 8 bits per byte) often indicates compressed, encrypted, or packed data, as these transformations aim to maximize randomness. Low entropy suggests structured data or executable code. `knife` can calculate entropy for sections or regions of a binary as a heuristic for identifying packed executables or encrypted payloads.

Sources:
* [src/analysis/entropy.rs]() (entropy calculation logic)
* [src/analysis/mod.rs:9]() (entropy module)
* [README.md:24]() (entropy in triage)

## Typelib
"Typelib" (Type Library) is a Windows-specific concept, typically found in COM (Component Object Model) objects. A typelib describes the interfaces, classes, and data types exposed by a component, allowing other applications to understand and interact with it. While `knife`'s primary focus is on raw binary analysis, understanding typelibs can be relevant for comprehensive Windows binary analysis.

Sources:
* [src/analysis/ktypes.rs]() (kernel types, potentially related to typelibs for Windows analysis)
* [src/analysis/ntapi.rs]() (NT API definitions, which might interact with typelibs)

## Staged Patch
A "staged patch" in `knife` refers to a binary modification that has been defined but not yet applied to the original file. `knife` allows users to define byte-level edits at specific virtual addresses or file offsets. These patches are stored in the `Db` and can be exported to a new, modified binary file. This non-destructive approach allows for experimentation and version control of binary modifications.

Sources:
* [src/db.rs]() (Db stores staged patches)
* [README.md:136-138]() (patch commands)

## Triage Verdict
A "triage verdict" is a high-level summary or score assigned to a binary by `knife`'s triage module. It evaluates various security-relevant characteristics, such as exploit mitigations, capabilities, and identified IOCs (Indicators of Compromise), to provide an overall assessment of the binary's risk or interestingness.

Sources:
* [src/analysis/triage.rs]() (triage module)
* [src/analysis/mod.rs:25]() (triage module)
* [README.md:119]() (triage command)

## Hardening State
"Hardening state" refers to the status of various exploit mitigation techniques applied to a binary. `knife` evaluates these mitigations (e.g., ASLR, DEP, CFG, stack cookies) and reports on their presence and effectiveness. A weak or missing hardening state can indicate a binary that is easier to exploit.

Sources:
* [src/analysis/hardening.rs]() (hardening module)
* [src/analysis/mod.rs:12]() (hardening module)
* [README.md:31-34]() (hardening state example)
* [README.md:120]() (sec command for exploit mitigations)