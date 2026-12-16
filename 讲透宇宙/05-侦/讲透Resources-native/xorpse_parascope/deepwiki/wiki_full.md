# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



Parascope is a parallel `weggli`-ruleset scanner engineered to search for code patterns, vulnerabilities, and structural anomalies across C/C++ source code files and compiled binaries (via IDA Pro and `idalib`) [Cargo.toml:5, README.md:13-14]. By combining the declarative YAML rule structures of `weggli-ruleset` [README.md:116-118] with parallel task execution primitives (`fugue-mptp`) [Cargo.toml:24], parascope provides security researchers with a unified tool to audit both raw source trees and binary artifact collections at scale.

```mermaid
graph TD
    subgraph "CLI & Configuration"
    A["main() [src/main.rs:55-229]"] --> B["AnalysisMode [src/main.rs:14-22]"]
    A --> C["Configuration [src/main.rs:24-38]"]
    end

    subgraph "Scanning Backends"
    B -->|Binary| D["binary::scan() [src/main.rs:218]"]
    B -->|C / Cxx| E["source::scan() [src/main.rs:219-220]"]
    end

    subgraph "Engine & Libraries"
    D --> F["idalib [Cargo.toml:23]"]
    E --> G["fugue-mptp [Cargo.toml:24]"]
    C --> H["RuleSet [src/main.rs:25]"]
    end

    Sources: src/main.rs:14-22, src/main.rs:24-38, src/main.rs:55-229
```

## High-Level Architecture & Analysis Modes

The application initializes through a command-line interface defined in `src/main.rs`, parses configuration parameters [src/main.rs:24-38], and dispatches work based on the selected `AnalysisMode` [src/main.rs:14-22]. Parascope operates in three distinct modes:
- **`Binary`**: Evaluates compiled binaries and IDA databases (`.i64`) by leveraging `idalib` to decompile functions and execute pattern checks against pseudocode.
- **`C`**: Scans C source and header files using default extension filters or explicit path regex filters.
- **`Cxx`**: Scans C++ source, implementation, and header files similarly.

```mermaid
graph LR
    Input["INPUT Path [src/main.rs:119-122]"] --> ModeChk{{"AnalysisMode [src/main.rs:14-22]"}}
    ModeChk -->|Binary| BinProc["binary::scan [src/main.rs:218]"]
    ModeChk -->|C| SrcProcC["source::scan(..., false) [src/main.rs:219]"]
    ModeChk -->|Cxx| SrcProcCxx["source::scan(..., true) [src/main.rs:220]"]
    
    BinProc --> Pipeline["Parallel Pipeline (fugue-mptp)"]
    SrcProcC --> Pipeline
    SrcProcCxx --> Pipeline

    Pipeline --> Output["Writers / Display [src/main.rs:36-37]"]

    Sources: src/main.rs:14-22, src/main.rs:36-37, src/main.rs:119-122, src/main.rs:218-220
```

For details on command-line parameters, flag configurations, and environment installation requirements such as IDA Pro v9.2, see [Getting Started & CLI Usage](#1.1).

Sources: `src/main.rs:14-22`, `src/main.rs:36-37`, `src/main.rs:119-122`, `src/main.rs:218-220`

## Outputs and Reporting

Parascope supports versatile output mechanisms to accommodate both interactive triaging and automated pipelines. Results can be streamed as structured JSONL records to a file or standard output [Cargo.toml:26-27, README.md:46-49], rendered directly to stdout with context lines using `--display` [README.md:90-96], or summarized in tabular format via `tabled` using `--summary` [Cargo.toml:28, README.md:98-100].

For a complete breakdown of internal crate dependencies (such as `idalib`, `weggli-ruleset`, and `fugue-mptp`), manifest structures, and repository file organization, see [Dependencies & Project Layout](#1.2).

Sources: `Cargo.toml:26-28`, `README.md:46-49`, `README.md:90-100`

---

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/parascope-demo.gif](assets/parascope-demo.gif)
- [dist/pypi/README.md](dist/pypi/README.md)

</details>



## Purpose and Scope

This section covers the foundational prerequisites, installation workflows, and complete command-line interface (CLI) reference for `parascope`. Specifically, it details the requirements for IDA Pro v9.2 and its Software Development Kit (SDK), installation procedures via `cargo`, and every supported CLI flag (`--mode`, `--rules`, `--path-filter`, `--display`, `--summary`, `-o`) backed by real-world usage examples [README.md:20-112]().

Sources: [README.md:20-112]()

---

## Prerequisites & Installation

`parascope` interfaces natively with binary analysis backends via IDA Pro, requiring a specific toolchain version and optional environment configurations:

* **IDA Pro Version**: v9.2 [README.md:22]()
* **SDK Access**: Latest IDA SDK [README.md:22-23]() required for compilation against underlying IDALIB components.
* **Environment Variable**: `IDADIR` can be exported to point to the local installation path of IDA Pro [README.md:28]().

### Installation Methods

1. **Install from crates.io**:
   ```sh
   export IDADIR=/path/to/ida # optional
   cargo install parascope
   ```
   [README.md:25-30]()

2. **Build and install from source**:
   ```sh
   export IDADIR=/path/to/ida # optional
   cargo install --path .
   ```
   [README.md:32-37]()

Sources: [README.md:20-37]()

---

## CLI Options & Flag Reference

`parascope` uses `clap`-based parsing to expose a rich set of command-line switches controlling analysis modes, filtering, output channels, and rendering [README.md:56-112]().

```mermaid
graph TD
    CLI["parascope CLI Input"] --> ModeCheck["--mode (binary / c / cxx)"]
    CLI --> RuleCheck["--rules <path>"]
    CLI --> FilterCheck["--path-filter <regex>"]
    CLI --> OutputCheck["-o <output.jsonl>"]
    CLI --> RenderCheck["--display / --summary"]

    ModeCheck --> EngineDispatch["Backend Selection"]
    RuleCheck --> LoadRules["Load YAML Rules"]
    FilterCheck --> ApplyFilters["Restrict Files / IDBs"]
    OutputCheck --> JSONLStream["Stream MatchResult Records"]
    RenderCheck --> TabledOutput["Render to stdout"]

    subgraph CodeSpace
        EngineDispatch
        LoadRules
        ApplyFilters
        JSONLStream
        TabledOutput
    end
```

Sources: [README.md:56-112]()

### Complete Argument and Option Table

| Flag / Option | Description | Default |
|---------------|-------------|---------|
| `<INPUT>` | File or directory path to scan | *Required* [README.md:61-65]() |
| `-m, --mode <mode>` | Analysis mode (`binary`, `c`, `cxx`) | `binary` [README.md:68-76]() |
| `--path-filter [<path-filter>...]` | Restrict analysis via regex or default extensions | Extensions for C/C++ [README.md:78-89]() |
| `--display` | Render matches directly to stdout | `false` [README.md:90-91]() |
| `--display-context <context>` | Number of lines before/after match to render | `5` [README.md:93-96]() |
| `--summary` | Render a tabular summary to stdout | `false` [README.md:98-99]() |
| `-r, --rules <rules>` | File or directory containing `weggli` rules | *Required* [README.md:101-102]() |
| `-o, --output <OUTPUT>` | File path to write results as JSONL | None [README.md:104-105]() |

Sources: [README.md:58-112]()

---

## Practical Usage Examples

Below are standard invocation patterns demonstrating binary analysis, directory batching, and source code scanning.

### 1. Single Binary Scan with Display Output
Scan a single binary target, applying rules from a rules directory, and streaming human-readable matches to stdout:
```sh
parascope --display -r rules /path/of/binary
```
[README.md:41-44]()

### 2. Batch Binary Directory Scan with JSONL Output
Scan an entire directory of binaries recursively, streaming resulting structured match records into a JSONL file:
```sh
parascope -o results.jsonl -r rules /directory/of/binaries
```
[README.md:46-49]()

### 3. Source Code Analysis Mode
Scan C source code files within a target directory, leveraging C-specific path filters and writing structured matches to a JSONL log:
```sh
parascope -m c -o results.jsonl -r rules /directory/of/source-code
```
[README.md:51-54]()

Sources: [README.md:39-54]()

---

## Rule Model Integration

`parascope` relies on `weggli-ruleset` YAML definitions to structure query patterns, severity tracking, and CWE metadata tags [README.md:114-131](). 

```mermaid
graph TD
    YAML["YAML Rule File"] --> RuleStruct["Rule Definition"]
    RuleStruct --> Meta["id, description, severity, tags"]
    RuleStruct --> CheckPatterns["check-patterns Array"]
    
    CheckPatterns --> PatternItem["CheckPattern Entry"]
    PatternItem --> NameField["name"]
    PatternItem --> RegexField["regex (e.g. func=gets)"]
    PatternItem --> CodePattern["pattern (AST-like query)"]

    subgraph CodeSpace
        RuleStruct
        CheckPatterns
        PatternItem
    end
```

Sources: [README.md:114-152]()

An example rule definition targeting unbounded copy functions manifests as follows:
```yaml
id: call-to-unbounded-copy-functions
description: call to unbounded copy functions
severity: medium
tags:
- CWE-120
- CWE-242
- CWE-676
check-patterns:
- name: gets
  regex: func=^gets$
  pattern: |
    { $func(); }
```
[README.md:124-135]()

Sources: [README.md:114-153]()

---

# Page: Dependencies & Project Layout

# Dependencies & Project Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)

</details>



## Purpose and Scope

This page details the project manifest, external crate dependencies, build-time configurations, and repository structure for `parascope`. It outlines how the Rust workspace is organized, what external libraries drive binary analysis and parallel processing, and how build artifacts are isolated via version control conventions.

Sources: [Cargo.toml:1-33](), [.gitignore:1-2]()

---

## Cargo.toml Manifest & Key Crates

The package is configured as a Rust 2024 edition binary crate named `parascope` [Cargo.toml:2-12](). It relies on a set of specialized crates for command-line parsing, binary decompilation via IDA Pro, pattern matching, and parallel task execution [Cargo.toml:20-31]().

### Core Dependencies

*   **`idalib` (`0.7`)**: Provides Rust bindings to the IDA Pro SDK, enabling headless database (`.i64` / `.idb`) loading, function iteration, and pseudocode (hexrays) retrieval [Cargo.toml:23]().
*   **`wegglix` (`0.2`)**: Wraps and executes `weggli`-style AST/pseudocode pattern matching queries against functions and source files [Cargo.toml:30]().
*   **`weggli-ruleset` (`0.1.5`)**: Parses and models YAML-based rule definitions containing structured check-patterns, metadata, tags, and severity levels [Cargo.toml:29]().
*   **`fugue-mptp` (`0.3`)**: Supplies parallel processing primitives such as `DirectorySource`, `TaskProcessor`, and `TaskSink` to distribute scanning workloads across multiple threads [Cargo.toml:24]().
*   **`clap` (`4`)**: Handles command-line argument parsing utilizing the `derive` feature macro [Cargo.toml:22]().
*   **`tabled` (`0.16`)**: Formats structured match results into readable ASCII/Unicode tables for terminal output [Cargo.toml:28]().
*   **Support Crates**: `anyhow` (`1`) for error handling, `regex` (`1`) for path and pattern filtering, `serde` (`1`) and `serde_json` (`1`) for serialization of JSONL scan outputs [Cargo.toml:21,25-27]().

### Build Dependencies

*   **`idalib-build` (`0.7`)**: Manages compile-time and link-time configuration for binding against local IDA Pro SDK installations and shared libraries (`libida.so`, `libidalib.so`) [Cargo.toml:32-33]().

```mermaid
graph TD
    subgraph "Crate Dependency Architecture"
        CLI["clap (CLI Parser)"] --> Main["parascope::main"]
        Rules["weggli-ruleset (YAML Rules)"] --> Engine["parascope scanning core"]
        Engine --> Wegglix["wegglix (AST Matching)"]
        Engine --> Idalib["idalib (IDA Pro SDK Bindings)"]
        Engine --> Fugue["fugue-mptp (Parallel Pipeline)"]
        Engine --> Tabled["tabled & serde_json (Output)"]
        Build["idalib-build"] --> Link["build.rs Linkage"]
    end
```

Sources: [Cargo.toml:1-33]()

---

## Repository Directory Layout & .gitignore Conventions

The repository organizes source files, test suites, packaging configurations, and rule definitions into dedicated directories. Build artifacts and local testing files are strictly excluded from version control.

### Directory Structure Overview

*   `src/`: Contains the primary Rust source code modules (`main.rs`, `binary.rs`, `source.rs`, `common.rs`) [Cargo.toml:18]().
*   `rules/`: Houses bundled YAML vulnerability rulesets (e.g., `call-to-unbound-copy-functions.yml`).
*   `plugin/`: Contains the IDA Pro Python plugin stub and metadata (`ida-plugin.json`).
*   `dist/pypi/`: Stores Python wheel packaging manifests (`pyproject.toml`, `setup.py`, and launcher scripts).
*   `tests/`: Integration and functional test suites.
*   `assets/`: Documentation images and logos.

### Git Ignore Conventions

The `.gitignore` file explicitly excludes local compilation targets and test artifact directories to keep the working tree clean [.gitignore:1-2]().

```
/target
/tests
```

```mermaid
graph TD
    subgraph "Project Directory Layout"
        Root["/parascope"] --> Src["src/"]
        Root --> Rules["rules/"]
        Root --> Plugin["plugin/"]
        Root --> Dist["dist/pypi/"]
        Root --> GitIgnore[".gitignore"]
        Root --> Cargo[Cargo.toml]
        
        Src --> Main["main.rs"]
        Src --> Binary["binary.rs"]
        Src --> Source["source.rs"]
        Src --> Common["common.rs"]
        
        GitIgnore --> Target["Excludes /target and /tests"]
    end
```

Sources: [Cargo.toml:1-33](), [.gitignore:1-2]()

---

# Page: Core Scanning Engine

# Core Scanning Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binary.rs](src/binary.rs)
- [src/main.rs](src/main.rs)
- [src/source.rs](src/source.rs)

</details>



The Core Scanning Engine implements the primary execution logic of parascope within `src/` [src/main.rs:10-12](). It parses command-line flags, initializes rulesets, dispatches analysis across single files or directory trees, interfaces with IDA Pro via `idalib` [src/binary.rs:9](), performs AST/pseudocode/source pattern matching using `weggli-ruleset` [src/binary.rs:11](), and handles concurrent task execution and output formatting.

For a detailed breakdown of each subsystem, consult the respective child pages:
- [CLI Entrypoint & Configuration](#2.1)
- [Binary Analysis Backend](#2.2)
- [Source Code Analysis Backend](#2.3)
- [Parallel Task Pipeline](#2.4)
- [Results, Display & Serialization](#2.5)

```mermaid
graph TD
    subgraph "CLI & Configuration Space"
        A["main()"] -->|Parse Args| B["Configuration struct"]
        B --> C{"AnalysisMode"}
    end

    subgraph "Scanning Backends"
        C -->|Binary| D["binary::scan()"]
        C -->|C| E["source::scan(..., false)"]
        C -->|Cxx| F["source::scan(..., true)"]
    end

    subgraph "Execution Pipeline"
        D --> G["fugue-mptp::run()"]
        E --> G
        F --> G
        G --> H["TaskProcessor::process_task"]
        H --> I["RuleMatcher::matches_with"]
    end

    subgraph "Result Management"
        I --> J["MatchResultGroup"]
        J --> K["TaskSink::process_task_result"]
    end
```
*Sources: [src/main.rs:15-229](), [src/binary.rs:17-198](), [src/source.rs:24-172]()*

---

## 2.1 CLI Entrypoint & Configuration

The entrypoint initializes batch execution defaults [src/main.rs:57](), constructs the `clap` command-line interface [src/main.rs:59-130](), parses target files, rulesets [src/main.rs:180-203](), and output writers [src/main.rs:40-53](), and wraps them into a shared `Configuration` structure [src/main.rs:24-38](). It dispatches control based on the `AnalysisMode` enum (`Binary`, `C`, `Cxx`) [src/main.rs:14-22, 217-221]().

For detailed implementation specifics, see [CLI Entrypoint & Configuration](#2.1).

*Sources: [src/main.rs:1-229]()*

---

## 2.2 Binary Analysis Backend

The binary analysis backend (`src/binary.rs`) processes compiled binaries or existing IDA databases (`.i64`) [src/binary.rs:1-198](). It opens databases via `idalib::idb::IDB::open_with` [src/binary.rs:27](), verifies decompiler availability [src/binary.rs:29-31](), iterates over functions, extracts decompiled pseudocode [src/binary.rs:36-41](), and executes rule matching [src/binary.rs:43]().

For detailed implementation specifics, see [Binary Analysis Backend](#2.2).

*Sources: [src/binary.rs:1-198]()*

---

## 2.3 Source Code Analysis Backend

The source code analysis backend (`src/source.rs`) manages raw C and C++ source file scanning [src/source.rs:1-173](). It uses predefined regular expression sets (`C_RE`, `CXX_RE`) [src/source.rs:18-22](), reads source files into memory [src/source.rs:38](), and executes `weggli-ruleset` queries directly against the text buffer [src/source.rs:42-43]().

For detailed implementation specifics, see [Source Code Analysis Backend](#2.3).

*Sources: [src/source.rs:1-173]()*

---

## 2.4 Parallel Task Pipeline

Both scanning backends leverage the `fugue-mptp` crate to distribute file and database analysis across multiple CPU cores [src/binary.rs:6, 195](), [src/source.rs:8, 170](). Directory traversal is managed via `DirectorySource` [src/binary.rs:172](), tasks are executed by `TaskProcessor` implementations [src/binary.rs:103](), and matches are collected and serialized by `TaskSink` instances [src/binary.rs:129]().

For detailed implementation specifics, see [Parallel Task Pipeline](#2.4).

*Sources: [src/binary.rs:6-7, 103-170](), [src/source.rs:8-9, 84-144]()*

---

## 2.5 Results, Display & Serialization

Results are structured via `MatchResultGroup` and individual match records defined in `src/common.rs`. The engine supports terminal pretty-printing [src/binary.rs:78-81](), tabular summaries via `tabled` [src/binary.rs:83-87](), and newline-delimited JSON (JSONL) export [src/binary.rs:89-93]().

For detailed implementation specifics, see [Results, Display & Serialization](#2.5).

```mermaid
graph LR
    InputTarget["Input File / IDB"] --> ScanAux["scan_aux()"]
    ScanAux --> MatchGroup["MatchResultGroup::new_with()"]
    MatchGroup --> DisplayPretty["MatchResult::display_pretty()"]
    MatchGroup --> DisplayTable["MatchResult::display_table()"]
    MatchGroup --> WriteRecord["MatchResult::write_record()"]
    WriteRecord --> JSONL["JSONL OutputStream"]
```
*Sources: [src/binary.rs:25-60, 77-93](), [src/common.rs]()*

---

# Page: CLI Entrypoint & Configuration

# CLI Entrypoint & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.rs](src/main.rs)

</details>



### Purpose and Scope
This section covers the entrypoint and configuration initialization logic implemented in `src/main.rs`. It details the `clap`-based command-line interface definition, the `AnalysisMode` enumeration, the global `Configuration` struct, output writer management (`open_writer`), rule loading via `weggli_ruleset`, path filter compilation using `regex::RegexSet`, IDA batch-mode forcing, and execution dispatch to the respective scanning backends.

Sources: `[src/main.rs:1-229]()`

---

## Command-Line Interface Definition

The CLI interface is constructed using `clap` within `main()` [src/main.rs:55-130]. It defines positional arguments and optional flags to control analysis behavior, output rendering, and rule selection.

| Argument / Flag | Short | Type / Action | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--mode` | `-m` | `AnalysisMode` (`binary`, `c`, `cxx`) | `binary` | Selects the analysis backend mode [src/main.rs:62-69]. |
| `--rules` | `-r` | `String` (Required) | *None* | Path to a rule file or a directory containing YAML rules [src/main.rs:112-117]. |
| `INPUT` | *None* | `String` (Required) | *None* | File or directory to scan [src/main.rs:118-122]. |
| `--output` | `-o` | `String` | *None* | Optional path to write JSONL results, or `-` for stdout [src/main.rs:123-129, 40-44]. |
| `--path-filter` | *None* | Multi-valued `String` | *None* | Restricts analysis to paths matching regular expressions [src/main.rs:70-87]. |
| `--display` | *None* | Flag (`SetTrue`) | `false` | Renders human-readable matches directly to `stdout` [src/main.rs:88-94]. |
| `--display-context`| *None* | `usize` | `5` | Number of context lines before/after a match to render [src/main.rs:96-102]. |
| `--summary` | *None* | Flag (`SetTrue`) | `false` | Renders a tabular summary to `stdout` [src/main.rs:104-110]. |

Sources: `[src/main.rs:55-130]()`

---

## Configuration & Core Data Structures

Two central types define the runtime state and configuration profile in `src/main.rs`:

1. **`AnalysisMode`**: An enum deriving `Clone`, `Copy`, and `clap::ValueEnum` that specifies whether to run IDA binary analysis or C/C++ source code analysis [src/main.rs:14-22].
2. **`Configuration`**: A public struct that encapsulates the parsed rules, input targets, path filters, display parameters, and output stream writers [src/main.rs:24-38].

```rust
pub struct Configuration {
    pub rules: RuleSet,
    pub input: String,
    pub multi_input: bool,
    pub path_filters: Option<RegexSet>,
    pub display: bool,
    pub display_context: usize,
    pub summary: bool,
    pub output_is_stdout: bool,
    pub writer: Option<Box<dyn Write + Send + 'static>>,
}
```

Sources: `[src/main.rs:14-38]()`

---

## Initialization, Rule Loading & Path Filters

During startup, `main()` executes several setup steps before passing control to the analysis backends:

1. **Batch Mode Enforcement**: Calls `idalib::force_batch_mode()` to suppress interactive IDA Pro dialogs and noisy console output [src/main.rs:56-57].
2. **Input Validation**: Checks if the `INPUT` path exists on disk, terminating with an error if invalid [src/main.rs:132-141]. It determines `multi_input` status by evaluating whether `input_path.is_dir()` [src/main.rs:142].
3. **Writer Setup**: If an `OUTPUT` path is provided, `open_writer` configures either `stdout()` (if path is `-`) or a buffered file writer (`BufWriter<File>`) [src/main.rs:40-53, 144-149].
4. **Path Filter Compilation**: Parses multi-value `--path-filter` arguments into a `regex::RegexSet` [src/main.rs:168-178].
5. **Rule Loading**: Loads rules from a file or directory using `weggli_ruleset::RuleSet::from_file` or `weggli_ruleset::RuleSet::from_directory` [src/main.rs:180-203]. It validates that the resulting rule set is non-empty.

Sources: `[src/main.rs:40-53, 55-58, 132-203]()`

---

## Mode Dispatch & Execution Flow

Once the `Configuration` struct is assembled, `main()` matches on the selected `AnalysisMode` to delegate execution to the appropriate backend module [src/main.rs:217-221]:

* `AnalysisMode::Binary` $\rightarrow$ `binary::scan(config)` [src/main.rs:218]
* `AnalysisMode::C` $\rightarrow$ `source::scan(config, false)` [src/main.rs:219]
* `AnalysisMode::Cxx` $\rightarrow$ `source::scan(config, true)` [src/main.rs:220]

```mermaid
graph TD
    A["main"] --> B["Command::get_matches"]
    B --> C["idalib::force_batch_mode"]
    C --> D["open_writer"]
    C --> E["RegexSet::new"]
    C --> F["RuleSet::from_file_or_dir"]
    F --> G["Configuration"]
    G --> H["Match AnalysisMode"]
    H -->|Binary| I["binary::scan"]
    H -->|C| J["source::scan"]
    H -->|Cxx| J
    I --> K["TaskProcessor / Results"]
    J --> K
```
*Figure 1: CLI startup, configuration assembly, and mode dispatch architecture.*

Sources: `[src/main.rs:55-229]()`

---

# Page: Binary Analysis Backend

# Binary Analysis Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binary.rs](src/binary.rs)

</details>



The binary analysis backend (`src/binary.rs`) implements compiled binary and database scanning capabilities for `parascope` via the `idalib` crate. It opens IDA Pro databases (`.idb` or `.i64`), verifies decompiler availability, iterates through functions, extracts C-like pseudocode, and applies `weggli-ruleset` patterns using `RuleMatcher`. It supports both single-file analysis (`scan_one`) and multi-threaded parallel directory scanning (`scan_many`) utilizing the `fugue-mptp` task processing framework.

Sources: [src/binary.rs:1-198]()

## Entrypoint and Mode Dispatch (`scan`)

The binary scanning engine exposes a primary entry point function, `scan`, which inspects the `Configuration` object to determine whether to execute a single target scan or a parallel batch scan [src/binary.rs:17-23]().

```mermaid
graph TD
    A["Configuration"] --> B["scan"]
    B --> C{"config.multi_input"}
    C -- "false" --> D["scan_one"]
    C -- "true" --> E["scan_many"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```

*Diagram 1: Mode dispatch flow from `scan` to `scan_one` or `scan_many`.*
Sources: [src/binary.rs:17-23]()

## Core Analysis Logic (`scan_aux`)

The core analytical work is encapsulated in `scan_aux`, which processes an individual database path given a compiled `RuleSet` [src/binary.rs:25-60]().

1. **IDB Opening**: It invokes `IDB::open_with` from the `idalib` library, requesting read and analysis permissions [src/binary.rs:27]().
2. **Decompiler Check**: It verifies that the IDA Pro decompiler is functional for the target database using `idb.decompiler_available()` [src/binary.rs:29-31]().
3. **Function Iteration & Decompilation**: It iterates over all functions retrieved via `idb.functions()` [src/binary.rs:36](). For each function `f`, it attempts to decompile it via `idb.decompile(&f)` [src/binary.rs:37-39]() and obtains the pseudocode representation using `decomp.pseudocode()` [src/binary.rs:41]().
4. **Pattern Matching**: A `RuleMatcher` instance evaluates the pseudocode text [src/binary.rs:33, 43](). Non-empty matches are wrapped into `MatchResultGroup` entities containing function metadata, start addresses, source text, and query results [src/binary.rs:51-56]().

Sources: [src/binary.rs:25-60]()

## Single-Target Execution (`scan_one`)

The `scan_one` function handles processing a single binary or database path [src/binary.rs:62-96](). 

- **Path Filtering**: It validates the input path against optional `path_filters` specified in the configuration [src/binary.rs:66-73]().
- **Analysis & Output**: It invokes `scan_aux` and dispatches results to standard display formatters (`display_pretty`, `display_table`) or serialization writers (`write_record`) based on configuration flags [src/binary.rs:75-93]().

Sources: [src/binary.rs:62-96]()

## Parallel Multi-Target Execution (`scan_many`)

When scanning multiple inputs or a directory, `scan_many` sets up a parallel task pipeline using `fugue_mptp` primitives [src/binary.rs:98-198]().

### Task Processing Architecture

```mermaid
graph TD
    A["DirectorySource"] -->|PathBuf| B["IDAProcessor.process_task"]
    B -->|IDB.open_with & Decompile| C["MatchResultGroup"]
    C -->|TaskOutput| D["IDAResults.process_task_result"]
    D --> E["Display/Summary/Writer"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```

*Diagram 2: Parallel execution pipeline involving `DirectorySource`, `IDAProcessor`, and `IDAResults`.*
Sources: [src/binary.rs:98-198]()

### Key Components in `scan_many`:
- **`DirectorySource`**: Traverses the input directory, filtering files using path filters and handling `.i64` database extensions [src/binary.rs:172-180](). Specifically, it matches files with the `.i64` extension or ensures that targets without an explicit `.i64` extension do not conflict with an existing `.i64` counterpart [src/binary.rs:178-179]().
- **`IDAProcessor`**: Implements the `TaskProcessor` trait from `fugue_mptp` [src/binary.rs:99-118](). Its `process_task` method invokes `scan_aux` for each dispatched `PathBuf` task [src/binary.rs:108-117]().
- **`IDAResults`**: Implements the `TaskSink` trait to handle aggregate task outcomes [src/binary.rs:120-170](). It consumes `TaskOutput` tuples `(PathBuf, Vec<MatchResultGroup>)` or logs analysis errors, subsequently formatting and writing results [src/binary.rs:135-168]().

Sources: [src/binary.rs:98-198]()

---

# Page: Source Code Analysis Backend

# Source Code Analysis Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/source.rs](src/source.rs)

</details>



## Purpose and Scope

The source code analysis backend, implemented in `[src/source.rs]()`, handles the scanning of C and C++ source files using rule sets provided by `weggli-ruleset`. It manages file extension filtering, single-file processing, directory traversal, and parallel execution pipelines via `fugue-mptp`.

Sources: `[src/source.rs:1-173]()`

---

## Extension Regex Sets

The module defines two compile-time lazy regex sets (`C_RE` and `CXX_RE`) to filter input files when explicit path filters are omitted by the user.

- `C_RE`: Matches files ending with `.c` or `.h` [src/source.rs:18-20]().
- `CXX_RE`: Matches files ending with `.C`, `.cc`, `.cxx`, `.cpp`, `.H`, `.hh`, `.hxx`, `.hpp`, or `.h` [src/source.rs:21-23]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub5 --> CExtensionFilter["C_RE RegexSet .c, .h"]
    sub5 --> CXXExtensionFilter["CXX_RE RegexSet .C, .cc, .cpp, etc."]
    CExtensionFilter --> Code1["src/source.rs:18"]
    CXXExtensionFilter --> Code2["src/source.rs:21"]
```

Sources: `[src/source.rs:18-23]()`

---

## Entrypoint and Dispatch

The public entrypoint `scan` inspects `Configuration::multi_input` to decide whether to process a single target or coordinate a batch traversal [src/source.rs:24-30]().

```mermaid
graph TD
    Start["scan(Configuration, bool)"] --> CheckMulti{Config::multi_input}
    CheckMulti -- "true" --> ScanMany["scan_many(Configuration, bool)"]
    CheckMulti -- "false" --> ScanOne["scan_one(Configuration, bool)"]
```

Sources: `[src/source.rs:24-30]()`

---

## Auxiliary File Matching (`scan_aux`)

The core parsing and matching logic for an individual file is encapsulated in `scan_aux` [src/source.rs:32-47](). It reads the file into memory, builds a `RuleMatcher`, and executes pattern matching.

```mermaid
graph TD
    Sub["CodeEntitySpace"] --> A["scan_aux(Path, bool, RuleSet)"]
    A --> B["fs::read_to_string"]
    B --> C["RuleMatcher::new(RuleSet)"]
    C --> D["RuleMatcher::matches_with(source, cxx)"]
    D --> E["MatchResultGroup::new"]
```

Sources: `[src/source.rs:32-47]()`

---

## Single File Processing (`scan_one`)

`scan_one` validates the input path against the active path filter (either user-supplied or default `C_RE`/`CXX_RE`), calls `scan_aux`, and formats the outputs according to CLI display, table summary, or serialization configurations [src/source.rs:49-76]().

Sources: `[src/source.rs:49-76]()`

---

## Multi-Input and Parallel Processing (`scan_many`)

When scanning multiple files or directories, `scan_many` coordinates parallel execution using the `fugue-mptp` framework [src/source.rs:78-173]().

### Key Components

- `SourceCodeProcessor`: Implements `fugue_mptp::TaskProcessor` to execute `scan_aux` asynchronously across worker threads [src/source.rs:79-99]().
- `SourceCodeResults`: Implements `fugue_mptp::TaskSink` to handle results, aggregate errors, print summaries, and write serialization records [src/source.rs:101-144]().
- `DirectorySource`: Traverses input paths while applying extension filters [src/source.rs:146-154]().

```mermaid
graph TD
    Sub["CodeEntitySpace"] --> Dir["DirectorySource::new_with"]
    Dir --> Proc["SourceCodeProcessor::process_task"]
    Proc --> Aux["scan_aux"]
    Aux --> Sink["SourceCodeResults::process_task_result"]
    Sink --> Output["Display / Table / Writer"]
```

Sources: `[src/source.rs:78-173]()`

---

# Page: Parallel Task Pipeline

# Parallel Task Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binary.rs](src/binary.rs)
- [src/source.rs](src/source.rs)

</details>



This page details the implementation of parascope's parallel scanning infrastructure, driven by the `fugue-mptp` multi-threading framework. Both the binary analysis backend [src/binary.rs:1-198]() and the source code analysis backend [src/source.rs:1-173]() leverage `fugue-mptp`'s `DirectorySource`, `TaskProcessor`, and `TaskSink` abstractions to achieve efficient concurrent file traversal, rule matching, and result aggregation across multi-input paths.

Sources: [src/binary.rs:1-198](), [src/source.rs:1-173]()

---

## 1. Core Abstractions and Architecture

The `fugue-mptp` crate provides a producer-consumer task pipeline that orchestrates background worker threads. Parascope integrates into this framework via three core traits and structures:

*   `DirectorySource`: Recursively traverses an input directory or file path, filtering candidate files using a closure predicate before emitting them as tasks [src/binary.rs:172-180](), [src/source.rs:146-154]().
*   `TaskProcessor`: Implemented by backend-specific structs (`IDAProcessor` and `SourceCodeProcessor`) to consume tasks (`PathBuf`), execute analysis synchronously on worker threads, and return structured output [src/binary.rs:103-118](), [src/source.rs:84-99]().
*   `TaskSink`: Implemented by `IDAResults` and `SourceCodeResults` to aggregate task successes and failures, handle rendering (pretty-printing, tables), and stream records to disk or stdout [src/binary.rs:129-170](), [src/source.rs:110-144]().

Title: "Parallel Pipeline Architecture Bridge"
```mermaid
graph TD
    A["Configuration Input Path"] --> B["fugue_mptp::sources::DirectorySource"]
    B --> C["fugue_mptp::TaskProcessor (IDAProcessor / SourceCodeProcessor)"]
    C --> D["fugue_mptp::TaskSink (IDAResults / SourceCodeResults)"]
    D --> E["Output Writers & Display Sinks"]

    sub-class-mapping
    style A fill:none,stroke:#000
    style B fill:none,stroke:#000
    style C fill:none,stroke:#000
    style D fill:none,stroke:#000
    style E fill:none,stroke:#000
end
```

Sources: [src/binary.rs:103-195](), [src/source.rs:84-171]()

---

## 2. Binary Analysis Pipeline (`src/binary.rs`)

When `config.multi_input` is enabled for binary scanning, `scan_many` delegates execution to the parallel task pipeline [src/binary.rs:18-22](), [src/binary.rs:98-198]().

### Directory Source and Filtering
The `DirectorySource` is initialized with a filter closure that verifies path filters and handles IDA Pro database (`.i64`) logic. It ensures that if an `.i64` database exists alongside a binary, or if the file itself is an `.i64` database, it is selected for processing [src/binary.rs:172-180]().

### `IDAProcessor` Task Execution
The `IDAProcessor` struct implements `TaskProcessor` with `TaskInput = PathBuf`, `TaskOutput = (PathBuf, Vec<MatchResultGroup>)`, and `TaskError = (PathBuf, String)` [src/binary.rs:99-118](). Its `process_task` method invokes `scan_aux`, which opens the database via `IDB::open_with`, checks decompiler availability, decompiles functions, and runs the `RuleMatcher` [src/binary.rs:25-60](), [src/binary.rs:108-117]().

### `IDAResults` Task Sink
The `IDAResults` struct implements `TaskSink` to receive task completions [src/binary.rs:120-170](). In `process_task_result`, it logs analysis failures or dispatches successful match groups to pretty-printers, table formatters (`display_table`), and JSONL record writers (`write_record`) [src/binary.rs:135-169]().

Title: "Binary Task Pipeline Dataflow"
```mermaid
graph TD
    Input["PathBuf Input"] --> DirSrc["fugue_mptp::sources::DirectorySource"]
    DirSrc --> ProcTask["IDAProcessor::process_task"]
    ProcTask --> ScanAux["scan_aux(PathBuf, RuleSet)"]
    ScanAux -->|Success| TaskOut["Ok((PathBuf, Vec<MatchResultGroup>))"]
    ScanAux -->|Error| TaskErr["Err((PathBuf, String))"]
    TaskOut --> SinkRes["IDAResults::process_task_result"]
    TaskErr --> SinkRes
    SinkRes --> Output["Display / Table / JSONL Writer"]

    style Input fill:none,stroke:#000
    style DirSrc fill:none,stroke:#000
    style ProcTask fill:none,stroke:#000
    style ScanAux fill:none,stroke:#000
    style TaskOut fill:none,stroke:#000
    style TaskErr fill:none,stroke:#000
    style SinkRes fill:none,stroke:#000
    style Output fill:none,stroke:#000
end
```

Sources: [src/binary.rs:25-198]()

---

## 3. Source Code Analysis Pipeline (`src/source.rs`)

Similarly, source code scanning delegates multi-input directory scanning to `scan_many` in `src/source.rs` [src/source.rs:24-30](), [src/source.rs:78-173]().

### Extension Matching and `DirectorySource`
The source backend uses static `RegexSet` instances (`C_RE` and `CXX_RE`) to filter files during directory traversal [src/source.rs:18-23](), [src/source.rs:146-154](). The `DirectorySource` closure evaluates path filters against these regex sets or custom CLI-provided filters [src/source.rs:146-154]().

### `SourceCodeProcessor` and `SourceCodeResults`
*   `SourceCodeProcessor`: Implements `TaskProcessor` to read source files into memory and apply `RuleMatcher::matches_with` via `scan_aux` [src/source.rs:32-47](), [src/source.rs:84-99]().
*   `SourceCodeResults`: Implements `TaskSink` to handle aggregation, error reporting, and output serialization for source files [src/source.rs:101-144]().

Title: "Source Code Task Pipeline Dataflow"
```mermaid
graph TD
    SrcInput["PathBuf Input"] --> SourceDir["fugue_mptp::sources::DirectorySource"]
    SourceDir --> SrcProc["SourceCodeProcessor::process_task"]
    SrcProc --> SrcScanAux["scan_aux(PathBuf, cxx, RuleSet)"]
    SrcScanAux -->|Success| SrcOut["Ok((PathBuf, MatchResultGroup))"]
    SrcScanAux -->|Error| SrcErr["Err((PathBuf, String))"]
    SrcOut --> SrcSink["SourceCodeResults::process_task_result"]
    SrcErr --> SrcSink
    SrcSink --> FinalOutput["Display / Table / JSONL Writer"]

    style SrcInput fill:none,stroke:#000
    style SourceDir fill:none,stroke:#000
    style SrcProc fill:none,stroke:#000
    style SrcScanAux fill:none,stroke:#000
    style SrcOut fill:none,stroke:#000
    style SrcErr fill:none,stroke:#000
    style SrcSink fill:none,stroke:#000
    style FinalOutput fill:none,stroke:#000
end
```

Sources: [src/source.rs:18-173]()

---

## 4. Pipeline Execution Lifecycle

Both backends terminate their setup phase by passing their respective source, processor, and sink instances into `fugue_mptp::run` [src/binary.rs:195](), [src/source.rs:170](). 

| Pipeline Component | Binary Backend (`src/binary.rs`) | Source Backend (`src/source.rs`) |
| :--- | :--- | :--- |
| **Source Type** | `DirectorySource` with `.i64` awareness [src/binary.rs:172]() | `DirectorySource` with `C_RE` / `CXX_RE` [src/source.rs:146]() |
| **Task Processor** | `IDAProcessor` [src/binary.rs:99]() | `SourceCodeProcessor` [src/source.rs:79]() |
| **Task Sink** | `IDAResults` [src/binary.rs:120]() | `SourceCodeResults` [src/source.rs:101]() |
| **Runner** | `fugue_mptp::run` [src/binary.rs:195]() | `fugue_mptp::run` [src/source.rs:170]() |

Sources: [src/binary.rs:98-198](), [src/source.rs:78-173]()

---

# Page: Results, Display & Serialization

# Results, Purpose & Scope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.rs](src/common.rs)

</details>



The `src/common.rs` module serves as the central data representation, display, and serialization layer for `parascope`. It defines the core structures used to capture rule matching outcomes (`MatchResult` and `MatchResultGroup`), provides formatting helper types for tabular and pretty-printed output using crates like `tabled`, and implements serialization mechanisms for outputting findings in JSONL format.

Sources: [src/common.rs:1-15]()

---

# Core Data Structures

When the scanning engines process files or decompiled functions, individual matches (`RuleMatch`) are translated into internal data structures that retain context such as the matching rule, the specific checker, severity, and the enclosing function or file path.

## `MatchResult` and `MatchResultGroup`
- **`MatchResult`**: Wraps a matched rule index, checker index, and the underlying `QueryResult` provided by `wegglix`. [src/common.rs:16-21]()
- **`MatchResultGroup`**: Aggregates a collection of `MatchResult` instances associated with a specific source snippet or target file, optionally tracking the enclosing `function_name` and `function_address`. [src/common.rs:23-29]()

```rust
pub(crate) struct MatchResult {
    pub rule: usize,
    pub checker: usize,
    pub result: QueryResult,
}

pub struct MatchResultGroup {
    pub source: String,
    pub function_name: Option<String>,
    pub function_address: Option<u64>,
    pub results: Vec<MatchResult>,
}
```

## Serialization Records (`MatchResultRecord` & `MatchResultGroupRecord`)
For structured JSONL export, `parascope` defines borrowed equivalents using `std::borrow::Cow` to minimize allocations during serialization:
- **`MatchResultRecord`**: Holds borrowed string representations of the rule ID, checker name, severity, and result data. [src/common.rs:31-37]()
- **`MatchResultGroupRecord`**: Combines the file path (`path`), source text, function metadata, and a vector of `MatchResultRecord` items. [src/common.rs:39-46]()

Sources: [src/common.rs:16-46]()

---

# Formatting Helpers & Tabled Integration

To render summary tables cleanly via the `tabled` crate, `src/common.rs` defines wrapper types implementing `std::fmt::Display` and `tabled::Tabled`:

- **`Address`**: Wraps `Option<u64>` to format addresses in hexadecimal (`{addr:#x}`) or as a dash (`-`) when absent. [src/common.rs:50-61]()
- **`FunctionName`**: Wraps `&Option<String>` to render the function name or fallback to `-`. [src/common.rs:51-71]()
- **`PathWithFindingRow` & `FindingRow`**: Structs annotated with `#[derive(Tabled)]` that structure findings into tabular columns: `File`, `Function name`, `Function address`, `Rule`, `Checker`, and `Severity`. [src/common.rs:73-93]()

Sources: [src/common.rs:50-93]()

---

# Display & Serialization Methods

`MatchResultGroup` implements three primary methods for outputting scan results depending on the user's selected format:

1. **`display_pretty`**: Iterates through matching results, resolves rule and checker metadata from the active `RuleSet`, prints severity, rule ID, check name, file origin, function context (if available), and invokes `QueryResult::display` for code snippet rendering with context lines. [src/common.rs:124-161]()
2. **`display_table`**: Transforms results into `PathWithFindingRow` records and builds a sharp-styled ASCII table (`tabled::settings::Style::sharp()`) printed directly to standard output. [src/common.rs:163-188]()
3. **`write_record`**: Serializes the `MatchResultGroup` into a JSON Lines (JSONL) format by mapping internal indices to rule/checker names and passing the payload to `serde_json::to_writer`. [src/common.rs:190-217]()

Sources: [src/common.rs:124-217]()

---

# Data Flow Architecture

The diagram below illustrates how raw matcher outputs (`RuleMatch`) flow through conversion helpers, grouping structures, and finally into the formatting and serialization pipelines in `src/common.rs`.

```mermaid
graph TD
    A["RuleMatch"] -->|From::from| B["MatchResult"]
    B --> C["MatchResultGroup"]
    C -->|display_pretty| D["PrettyTerminalOutput"]
    C -->|display_table| E["TabledAsciiTable"]
    C -->|write_record| F["JsonlWriter"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [src/common.rs:95-217]()

---

# Code Entity Mapping

This diagram bridges natural language concepts to the concrete code entities defined in `src/common.rs`.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS1["SingleRuleMatch"]
        NS2["GroupOfFindings"]
        NS3["TableFormatter"]
        NS4["JsonlSerializer"]
    end

    subgraph "CodeEntitySpace"
        CE1["MatchResult"]
        CE2["MatchResultGroup"]
        CE3["PathWithFindingRow"]
        CE4["write_record"]
    end

    NS1 --> CE1
    NS2 --> CE2
    NS3 --> CE3
    NS4 --> CE4

    style NS1 fill:#fff,stroke:#333,stroke-width:1px
    style NS2 fill:#fff,stroke:#333,stroke-width:1px
    style NS3 fill:#fff,stroke:#333,stroke-width:1px
    style NS4 fill:#fff,stroke:#333,stroke-width:1px
    style CE1 fill:#fff,stroke:#333,stroke-width:1px
    style CE2 fill:#fff,stroke:#333,stroke-width:1px
    style CE3 fill:#fff,stroke:#333,stroke-width:1px
    style CE4 fill:#fff,stroke:#333,stroke-width:1px
```

Sources: [src/common.rs:16-21](), [src/common.rs:23-29](), [src/common.rs:73-79](), [src/common.rs:190-217]()

---

# Page: Rules & Ruleset Format

# Rules & Ruleset Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/call-to-unbound-copy-functions.yml](rules/call-to-unbound-copy-functions.yml)

</details>



This page provides a high-level overview of the `weggli-ruleset` YAML rule model used by `parascope` to structure, manage, and execute vulnerability patterns against both C/C++ source code and binary pseudocode [README.md:13-15, README.md:116-118](). 

As a parent page, this document outlines how rules encapsulate metadata, regex filters, and `weggli` pattern syntax. For deep technical specifications, see the child pages:
- [Rule YAML Schema](#3.1) — Detailed breakdown of rule fields (`id`, `description`, `severity`, `tags`/`CWE`) and `check-patterns` (`name`, `regex`, `pattern`), plus regex-weggli interaction mechanisms.
- [Bundled Rules & External Rule Sources](#3.2) — Comprehensive walkthrough of bundled rules such as `rules/call-to-unbound-copy-functions.yml` and curated external weggli pattern repositories.

---

## Rule Model Architecture & Overview

`parascope` leverages the `weggli-ruleset` ecosystem to abstract raw AST queries into maintainable YAML configurations [README.md:116-118](). Each ruleset bundles related vulnerability patterns under a unified identifier, associating them with severity levels and standard vulnerability classifications (such as CWE tags) [README.md:116-118]().

```mermaid
---
title: "Rule Model to Code Match Pipeline"
---
graph TD
    YAML[""rules/call-to-unbound-copy-functions.yml""] -->|ParsedBy| Loader[""RuleSetLoader""]
    Loader -->|Instantiates| Matcher[""RuleMatcher""]
    Matcher -->|Executes| Query[""weggli QueryPattern""]
    Query -->|Scans| Target[""BinaryDecompiler / SourceFile""]
    Target -->|Produces| Results[""MatchResultGroup""]
```
*Sources: [README.md:116-152](), [rules/call-to-unbound-copy-functions.yml:1-28]()*

The rule evaluation flow bridges abstract natural language descriptions and security categorizations (like CWE-120) down to concrete AST node matching via `weggli` pattern syntax.

```mermaid
---
title: "Rule Metadata Mapping to Target Functions"
---
graph LR
    CWE[""CWE-120 / CWE-242 / CWE-676""] -->|Tags| Rule[""call-to-unbound-copy-functions""]
    Rule -->|CheckPatterns| Pat[""regex: func=^gets$ or st(r|p)(cpy|cat)$""]
    Pat -->|WeggliAST| Code[""gets() / strcpy() / sprintf()""]
```
*Sources: [README.md:124-152](), [rules/call-to-unbound-copy-functions.yml:1-28]()*

---

## Bundled Rules & Rule Management

Rules are distributed as human-readable YAML files. A canonical example bundled within the codebase is `rules/call-to-unbound-copy-functions.yml`, which targets dangerous standard library functions prone to buffer overflows and memory corruption [README.md:123-152, rules/call-to-unbound-copy-functions.yml:1-29]():

```yaml
id: call-to-unbound-copy-functions
description: call to unbounded copy functions
severity: medium
tags:
- CWE-120
- CWE-242
- CWE-676
check-patterns:
- name: gets
  regex: func=^gets$
  pattern: |
    { $func(); }
- name: st(r|p)(cpy|cat)
  regex: func=st(r|p)(cpy|cat)$
  pattern: |
    { $func(); }
```
*Sources: [rules/call-to-unbound-copy-functions.yml:1-16]()*, [README.md:124-139]()*

By decoupling rule definitions from the core binary and source scanning engines (`src/binary.rs` and `src/source.rs`), security analysts can iteratively expand detection capabilities without modifying Rust source code.

For a complete walkthrough of bundled rules and external pattern collections, see [Bundled Rules & External Rule Sources](#3.2).

---

## Child Pages Navigation

- **[Rule YAML Schema](#3.1)**: Explores the schema fields (`id`, `description`, `severity`, `tags`), structure of `check-patterns`, and how regular expressions interact with `weggli` pattern queries during AST traversal.
- **[Bundled Rules & External Rule Sources](#3.2)**: Analyzes `rules/call-to-unbound-copy-functions.yml` [rules/call-to-unbound-copy-functions.yml:1-28]() in detail and catalogs external `weggli` pattern repositories referenced by the project [README.md:156-162]().

*Sources: [README.md:114-162](), [rules/call-to-unbound-copy-functions.yml:1-28]()*

---

# Page: Rule YAML Schema

# Rule YAML Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/common.rs](src/common.rs)

</details>



## Purpose and Scope

This page details the YAML rule schema utilized by `parascope`, powered by the `weggli-ruleset` crate. It defines how vulnerability detection rules are structured—including metadata fields (`id`, `description`, `severity`, `tags`) and structural matching logic (`check-patterns`, comprising `name`, `regex`, and `pattern`)—and explains how regular expressions interact with weggli AST search patterns during execution.

Sources: `README.md:114-152` [README.md:114-152]()

---

## Rule Fields & YAML Structure

A `parascope` ruleset file is a YAML document containing a set of rules used to scan source code or binary decompilations. Each rule encapsulates metadata for categorization and triaging, alongside one or more check patterns.

The primary fields of a rule are:
- `id`: A unique string identifier for the rule (e.g., `call-to-unbounded-copy-functions`).
- `description`: A human-readable summary of the vulnerability class being targeted.
- `severity`: The severity level of the finding (e.g., `medium`, `high`, `low`), mapped via `weggli_ruleset::rule::Severity` [src/common.rs:11]().
- `tags`: A list of classification tags, frequently used for Common Weakness Enumeration (CWE) identifiers like `CWE-120`, `CWE-242`, and `CWE-676`.
- `check-patterns`: A sequence of check objects containing individual search queries.

```yaml
id: call-to-unbounded-copy-functions
description: call to unbounded copy functions
severity: medium
tags:
- CWE-120
- CWE-242
- CWE-676
check-patterns:
- name: gets
  regex: func=^gets$
  pattern: |
    { $func(); }
```

Sources: `README.md:123-152` [README.md:123-152](), `src/common.rs:11` [src/common.rs:11]()

---

## Check-Patterns Mechanics

Each element under `check-patterns` defines a specific query executed against the target codebase or binary function pseudocode. 

```
+-------------------------------------------------------------+
|                      "Rule YAML Schema"                     |
+-------------------------------------------------------------+
                               |
       +-----------------------+-----------------------+
       |                       |                       |
       v                       v                       v
+--------------+     +-------------------+     +---------------+
|"id & metadata"|     |  "severity tags"  |     |"check-patterns"|
+--------------+     +-------------------+     +---------------+
       |                       |                       |
       v                       v                       v
[README.md:124-130]    [README.md:126-130]     [README.md:131-152]
```
*Diagram 1: YAML Schema Structure mapping to code concepts.*

Sources: `README.md:124-152` [README.md:124-152]()

The check-pattern block contains three sub-fields:
1. `name`: A descriptive label for the specific check (e.g., `gets`, `sprintf`).
2. `regex`: A regular expression constraint applied to metavariables in the query (e.g., `func=^gets$`).
3. `pattern`: A structural weggli query snippet using C/C++ syntax and metavariables (e.g., `{ $func(); }`).

Sources: `README.md:131-152` [README.md:131-152]()

---

## Interaction Between Regex and Weggli Patterns During Matching

During evaluation, `parascope` passes the rule definitions to the `weggli-ruleset` and `wegglix` engine. The matching engine evaluates the structural code pattern (`pattern`) first to locate matching AST nodes or syntax constructs (such as function calls or assignments). 

Once structural matches are located, the associated `regex` expression filters the metavariables (such as `$func`). For instance, a generalized pattern `{ $func(); }` matches any function call, but the regex `func=st(r|p)(cpy|cat)$` restricts results strictly to functions matching that naming convention (e.g., `strcpy`, `strcat`, `sprintf`).

```
+-----------------------------------------------------------------+
|                    "Natural Language Space"                     |
|         "YAML Rule Definition (name, regex, pattern)"           |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      "Code Entity Space"                        |
|   weggli_ruleset::RuleSet ----> weggli_ruleset::matcher::RuleMatch|
|   wegglix::result::QueryResult -> MatchResult                   |
+-----------------------------------------------------------------+
```
*Diagram 2: Bridging Natural Language YAML definitions to Code Entity Space during pattern evaluation.*

Sources: `README.md:131-152` [README.md:131-152](), `src/common.rs:10-21` [src/common.rs:10-21]()

---

## Rust Data Structures and Rule Indexing

When rules are loaded into memory, they are encapsulated within a `RuleSet` structure provided by `weggli-ruleset`. Individual matches (`RuleMatch`) generated by scanning map back to specific rules and check indices via `MatchResult` [src/common.rs:16-21]():

```rust
pub(crate) struct MatchResult {
    pub rule: usize,
    pub checker: usize,
    pub result: QueryResult,
}
```

When displaying or serializing findings (`MatchResultGroup::display_pretty` or `write_record`), `parascope` indexes into the `RuleSet` using `result.rule` and `result.checker` to retrieve the original rule `id()`, check `name()`, and `severity()` [src/common.rs:132-135](), [src/common.rs:197-216]().

Sources: `src/common.rs:16-21` [src/common.rs:16-21](), `src/common.rs:95-103` [src/common.rs:95-103](), `src/common.rs:132-135` [src/common.rs:132-135](), `src/common.rs:197-216` [src/common.rs:197-216]()

---

# Page: Bundled Rules & External Rule Sources

# Bundled Rules & External Rule Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/call-to-unbound-copy-functions.yml](rules/call-to-unbound-copy-functions.yml)

</details>



This page covers the implementation details of bundled rules within parascope, focusing on the YAML-based rule specification format via `weggli-ruleset`. Specifically, it provides a comprehensive walkthrough of the bundled `rules/call-to-unbound-copy-functions.yml` rule file, explains how check-patterns and regular expression filters interact, and catalogs curated external weggli pattern collections suitable for vulnerability research.

Sources: [README.md:114-162](), [rules/call-to-unbound-copy-functions.yml:1-28]()

---

## 1. Walkthrough of `rules/call-to-unbound-copy-functions.yml`

The `rules/call-to-unbound-copy-functions.yml` file serves as a canonical example of a multi-pattern security rule within parascope. It defines metadata, severity levels, Common Weakness Enumeration (CWE) tags, and an array of `check-patterns` targeting dangerous function calls prone to buffer overflows and string manipulation vulnerabilities [rules/call-to-unbound-copy-functions.yml:1-28]().

### Rule Structure and Metadata
The root structure of the YAML rule defines core identification and triage attributes:
- `id`: Unique rule identifier (`call-to-unbound-copy-functions`) [rules/call-to-unbound-copy-functions.yml:1-1]()
- `description`: Human-readable summary of the rule's objective (`call to unbounded copy functions`) [rules/call-to-unbound-copy-functions.yml:2-2]()
- `severity`: Assigned risk level (`medium`) [rules/call-to-unbound-copy-functions.yml:3-3]()
- `tags`: Associated CWE categories (`CWE-120`, `CWE-242`, `CWE-676`) [rules/call-to-unbound-copy-functions.yml:4-7]()

Sources: [rules/call-to-unbound-copy-functions.yml:1-7]()

### Check-Patterns and Regex Filtering
The `check-patterns` collection defines individual structural query patterns paired with regular expression constraints. Each pattern uses `weggli` query syntax combined with a `regex` filter to narrow down matched functions (`$func`) [rules/call-to-unbound-copy-functions.yml:8-28]():

```yaml
check-patterns:
- name: gets
  regex: func=^gets$
  pattern: |
    { $func(); }
- name: st(r|p)(cpy|cat)
  regex: func=st(r|p)(cpy|cat)$
  pattern: |
    { $func(); }
- name: wc(r|p)(cpy|cat)
  regex: func=wc(r|p)(cpy|cat)$
  pattern: |
    { $func(); }
- name: sprintf
  regex: func=sprintf$
  pattern: |
    { $func(); }
- name: scanf
  regex: func=scanf$
  pattern: |
    { $func(); }
```

Sources: [rules/call-to-unbound-copy-functions.yml:8-28]()

### Diagram: Rule Parsing and Pattern Evaluation Flow

```mermaid
graph TD
    YAMLFile["rules/call-to-unbound-copy-functions.yml"] --> RuleModel["WeggliRuleModel"]
    RuleModel --> CheckPatterns["CheckPatternsVec"]
    
    CheckPatterns --> PatternGets["Pattern: gets (CWE-120)"]
    CheckPatterns --> PatternCopy["Pattern: st(r|p)(cpy|cat) (CWE-120)"]
    CheckPatterns --> PatternWCopy["Pattern: wc(r|p)(cpy|cat) (CWE-120)"]
    CheckPatterns --> PatternSprintf["Pattern: sprintf (CWE-134)"]
    CheckPatterns --> PatternScanf["Pattern: scanf (CWE-242)"]

    PatternGets --> WeggliEngine["Weggli Query Engine"]
    PatternCopy --> WeggliEngine
    PatternWCopy --> WeggliEngine
    PatternSprintf --> WeggliEngine
    PatternScanf --> WeggliEngine

    WeggliEngine --> ASTMatch["AST Match Extraction"]
    ASTMatch --> MatchResultGroup["MatchResultGroup"]

    subsch Namespace
        YAMLFile
        RuleModel
        CheckPatterns
        PatternGets
        PatternCopy
        PatternWCopy
        PatternSprintf
        PatternScanf
        WeggliEngine
        ASTMatch
        MatchResultGroup
    end
```

Sources: [README.md:114-152](), [rules/call-to-unbound-copy-functions.yml:1-28]()

---

## 2. Curated External Rule Sources

To expand coverage beyond bundled definitions, parascope users can integrate external `weggli` pattern repositories. These external sources provide domain-specific queries targeting kernel drivers, deserialization flaws, format string bugs, and integer overflows.

### External Repositories and References

| Repository / Resource | Author / Maintainer | Focus Area | Integration Path |
| :--- | :--- | :--- | :--- |
| [`weggli-patterns`](https://github.com/0xdea/weggli-patterns) | raptor (`@0xdea`) | General C/C++ vulnerability patterns, classic memory corruption APIs | Convert to YAML `check-patterns` under `-r /path/to/rules` |
| [`weggli-patterns`](https://github.com/plowsec/weggli-patterns) | volodya (`@plowsec`) | API misuse, insecure cryptographic primitives | Convert to YAML `check-patterns` under `-r /path/to/rules` |
| [`Playing with Weggli`](https://dustri.org/b/playing-with-weggli.html) | Julien Voisin | Practical code auditing examples and query snippets | Adapt query syntax into `weggli-ruleset` YAML schema |
| [`Weggli rules (SSTIC 2023)`](https://github.com/synacktiv/Weggli_rules_SSTIC2023) | Synacktiv | Advanced binary and source auditing patterns | Map patterns into `check-patterns` arrays with custom CWE tags |

Sources: [README.md:154-162]()

### Diagram: External Rule Ingestion Architecture

```mermaid
graph TD
    ExtRepo0xdea["github.com/0xdea/weggli-patterns"] --> YamlConversion["YAML Adaptation Layer"]
    ExtRepoPlowsec["github.com/plowsec/weggli-patterns"] --> YamlConversion
    ExtRepoSynacktiv["github.com/synacktiv/Weggli_rules_SSTIC2023"] --> YamlConversion
    
    YamlConversion --> LocalRulesDir["Local Rules Directory (-r)"]
    LocalRulesDir --> ParascopeCLI["parascope CLI Entrypoint"]
    
    ParascopeCLI --> SourceBackend["SourceCodeProcessor"]
    ParascopeCLI --> BinaryBackend["BinaryAnalysisBackend"]

    subsch IntegrationSpace
        ExtRepo0xdea
        ExtRepoPlowsec
        ExtRepoSynacktiv
        YamlConversion
        LocalRulesDir
        ParascopeCLI
        SourceBackend
        BinaryBackend
    end
```

Sources: [README.md:39-55](), [README.md:114-162]()

---

# Page: Packaging & Distribution

# Packaging & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.rs](build.rs)
- [dist/pypi/setup.py](dist/pypi/setup.py)

</details>



## Purpose & Scope

This page provides a high-level overview of how `parascope` is built, linked against the IDA SDK, packaged into a Python wheel, integrated into CI/CD pipelines, and deployed as an IDA plugin stub. 

For deep technical details, refer to the child pages:
- Build Script & IDA SDK Linkage: See [#4.1]()
- Python Wheel Package: See [#4.2]()
- CI/CD Workflow: See [#4.3]()
- IDA Plugin Stub: See [#4.4]()

---

## Packaging Architecture Overview

The packaging and distribution pipeline transforms the Rust core binary and Python launcher components into a redistributable Python wheel that bundles the compiled binary as `rparascope` and installs an IDA plugin stub.

```mermaid
graph TD
    A["CargoManifest"] -->|Invokes| B["build.rs"]
    B -->|Configures| C["idalib_build::configure_idasdk_linkage"]
    D["CIWorkflow"] -->|Executes| E[".github/workflows/build.yml"]
    E -->|Builds Skeleton| F["dist/pypi/setup.py"]
    F -->|Packages| G["PythonWheel"]
    
    sub5["Code Entities"]
    B -.->|"builds with stub"| C
    E -.->|"runs auditwheel/lipo"| G
    F -.->|"defines BinaryDistribution"| H["setup.py"]
```
Sources: `build.rs:1-26`, `.github/workflows/build.yml:1-183`, `dist/pypi/setup.py:1-29`

---

## Sub-Topics

### 4.1 Build Script & IDA SDK Linkage
The build process utilizes `build.rs` to configure linkage against the IDA SDK or `idalib`. When `IDALIB_FORCE_STUB_LINKAGE` is set, it triggers stub-based linkage and injects appropriate `-rpath` and `-l` flags for `libida.so` and `libidalib.so` on Linux environments [build.rs:1-25](). 
For details, see [#4.1]().

Sources: `build.rs:1-26`

### 4.2 Python Wheel Package
Located under `dist/pypi/`, the package configuration is defined in `pyproject.toml` and `setup.py`. The setup script uses a custom `BinaryDistribution` class and `bdist_wheel` override to ensure platform compatibility and bundle compiled binaries without pure-Python constraints [dist/pypi/setup.py:1-28]().
For details, see [#4.2]().

Sources: `dist/pypi/setup.py:1-29`

### 4.3 CI/CD Workflow
The GitHub Actions workflow defined in `.github/workflows/build.yml` orchestrates automated builds for Linux (via `quay.io/pypa/manylinux_2_28_x86_64`) and macOS [ât .github/workflows/build.yml:1-183](). It computes package versions dynamically using `cargo metadata` and `jq`, injects the compiled Rust binary as `rparascope`, and processes the wheel using `auditwheel` or `lipo` retagging.
For details, see [#4.3]().

Sources: `.github/workflows/build.yml:1-183`

### 4.4 IDA Plugin Stub
The `plugin/` directory contains the metadata (`ida-plugin.json`) and the launcher script (`ida_plugin_stub.py`). The `ParascopeStub` class issues a `PLUGIN_SKIP` warning, directing users to execute the CLI tool directly.
For details, see [#4.4]().

---

# Page: Build Script & IDA SDK Linkage

# Build Script & IDA SDK Linkage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)

</details>



## Purpose and Scope

This section details the mechanics of `build.rs` [build.rs:1-26] within the `parascope` repository. The build script determines how the Rust crate interfaces with native IDA Pro libraries and the IDA SDK via the `idalib` ecosystem. Depending on environment configuration, `build.rs` toggles between standard dynamic linkage (`idalib_build::configure_linkage`) and forced stub/SDK linkage (`idalib_build::configure_idasdk_linkage`) accompanied by target-specific linker arguments (`-rpath`, `-L`, and `-l`) on Linux platforms.

Sources: `[build.rs:1-25]()`

---

## Build Script Execution & Configuration Flow

The build script acts as a conditional orchestrator during the Cargo compilation phase. It queries the build environment for specific override flags and instructs the rustc compiler on search directories and library requirements.

```mermaid
graph TD
    Start["main()"] --> CheckEnv{"env::var(IDALIB_FORCE_STUB_LINKAGE)"}
    CheckEnv -- "Ok (Set)" --> StubLink["idalib_build::configure_idasdk_linkage()"]
    CheckEnv -- "Err (Unset)" --> StdLink["idalib_build::configure_linkage()?"]
    StubLink --> TargetCheck{"#[cfg(target_os = linux)]"}
    TargetCheck -- "Match" --> GetPaths["idalib_build::idalib_sdk_paths()"]
    GetPaths --> EmitArgs["Emit cargo::rustc-link-arg"]
    TargetCheck -- "No Match" --> End["Ok(())"]
    EmitArgs --> End
    StdLink --> End
```
*Diagram 1: Linkage decision flow mapping environment state to `idalib_build` configuration functions and platform-specific link arguments.*

Sources: `[build.rs:1-25]()`

---

## Linkage Modes: Standard vs. Forced Stub Linkage

The build script evaluates the presence of the `IDALIB_FORCE_STUB_LINKAGE` environment variable to choose between two mutually exclusive linkage strategies [build.rs:4-23]:

1. **Standard Linkage (`idalib_build::configure_linkage`)**: Executed when `IDALIB_FORCE_STUB_LINKAGE` is absent [build.rs:21-23]. This path relies on `idalib_build` defaults to locate and bind against standard IDA library installations present on the host system.
2. **Forced Stub Linkage (`idalib_build::configure_idasdk_linkage`)**: Executed when `IDALIB_FORCE_STUB_LINKAGE` is present [build.rs:4-5]. This path forces configuration against the IDA SDK stubs rather than full binaries, typically required during cross-compilation, containerized builds (e.g., manylinux wheel construction), or when building stubs for environments lacking a full interactive IDA Pro installation.

Sources: `[build.rs:4-23]()`

---

## Linux Rpath and Library Linkage Emigration

When stub linkage is enforced on target operating systems running Linux (`#[cfg(target_os = "linux")]`), additional linker arguments must be emitted to ensure the dynamic linker resolves `libida.so` and `libidalib.so` correctly [build.rs:7-20].

```mermaid
graph TD
    LinuxTarget["target_os = linux"] --> SDKPaths["let (_, stub_path, _, _) = idalib_sdk_paths()"]
    SDKPaths --> RpathArg["println(cargo::rustc-link-arg=-Wl,-rpath,{}, -L{}, -l:libida.so)"]
    SDKPaths --> LibArg["println(cargo::rustc-link-arg=-Wl,-rpath,{}, -L{}, -l:libidalib.so)"]
    RpathArg --> Linker["Rustc Linker Phase"]
    LibArg --> Linker
```
*Diagram 2: Linux-specific linker argument pipeline showing how paths retrieved from `idalib_sdk_paths()` are injected into rustc link arguments.*

The script calls `idalib_build::idalib_sdk_paths()` to obtain the tuple containing SDK directories, extracting the stub path (`stub_path`) [build.rs:9]. It then prints two distinct `cargo::rustc-link-arg` instructions:
- Configures `-Wl,-rpath` and `-L` to point directly to `stub_path` [build.rs:11-13, 16-18].
- Specifies explicit library specifiers `-l:libida.so` [build.rs:11] and `-l:libidalib.so` [build.rs:16] using GNU linker colon syntax to force linkage against specific shared object filenames.

Sources: `[build.rs:7-20]()`

---

# Page: Python Wheel Package

# Python Wheel Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/pypi/README.md](dist/pypi/README.md)
- [dist/pypi/parascope/__init__.py](dist/pypi/parascope/__init__.py)
- [dist/pypi/parascope/_launcher.py](dist/pypi/parascope/_launcher.py)
- [dist/pypi/pyproject.toml](dist/pypi/pyproject.toml)
- [dist/pypi/setup.py](dist/pypi/setup.py)

</details>



This page details the implementation of the `parascope` Python wheel package located under `dist/pypi/`. It covers project metadata configuration in `pyproject.toml` [dist/pypi/pyproject.toml:1-24](), build options and binary distribution settings in `setup.py` [dist/pypi/setup.py:1-28](), and the launcher subsystem (`_launcher.py`) which performs runtime binary discovery, IDA Pro installation detection, loader path configuration, and process handoff via `os.execv` [dist/pypi/parascope/_launcher.py:1-70]().

Sources: [dist/pypi/pyproject.toml:1-24](), [dist/pypi/setup.py:1-28](), [dist/pypi/parascope/_launcher.py:1-70]()

---

## Project Metadata and Build System

The PyPI packaging configuration is defined via `pyproject.toml` and `setup.py`. The package is configured as a non-pure wheel containing compiled native components, specifically wrapping the precompiled Rust executable under the name `rparascope`.

* `pyproject.toml` specifies project metadata, dependencies on Python `>=3.9`, licensing, and maps the console script entry point `parascope` directly to the launcher's `main` function (`parascope = "parascope._launcher:main"`) [dist/pypi/pyproject.toml:1-24]().
* `setup.py` defines a custom `BinaryDistribution` class where `has_ext_modules()` returns `True` to indicate non-pure contents [dist/pypi/setup.py:6-9]().
* A custom `bdist_wheel` subclass disables pure-Python wheel generation (`root_is_pure = False`) and overrides `get_tag()` to output platform-compatible wheel tags (`('py3', 'none', plat)`) [dist/pypi/setup.py:11-20]().

```mermaid
graph TD
    A["pyproject.toml"] -->|"Defines Entry Point"| B["parascope = parascope._launcher:main"]
    C["setup.py"] -->|"BinaryDistribution"| D["has_ext_modules = True"]
    C -->|"bdist_wheel"| E["root_is_pure = False"]
    C -->|"get_tag"| F["py3-none-plat Tag"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Build configuration and packaging structure.*

Sources: [dist/pypi/pyproject.toml:1-24](), [dist/pypi/setup.py:1-28]()

---

## Launcher Architecture & Binary Discovery

When a user executes the installed `parascope` command line utility, execution begins at `parascope._launcher.main()` [dist/pypi/pyproject.toml:23-24](), [dist/pypi/parascope/_launcher.py:59-70](). The launcher bridges the Python wrapper environment with the underlying native Rust binary (`rparascope`) [dist/pypi/parascope/_launcher.py:6-17]().

The binary discovery process is handled by `find_binary()`, which resolves the parent directory of `sys.argv[0]` and searches for candidate binaries (`rparascope` on Unix-like systems or `rparascope.exe` on Windows) [dist/pypi/parascope/_launcher.py:6-17](). If neither binary is found, a `RuntimeError` is raised [dist/pypi/parascope/_launcher.py:17]().

```mermaid
graph TD
    Start([main]) --> FB[find_binary]
    FB --> CheckBin{"Candidate Exists?"}
    CheckBin -->|Yes| RetBin[Return Path]
    CheckBin -->|No| Err[Raise RuntimeError]
    RetBin --> DetIda[detect_ida_root]
    DetIda --> Exec[os.execv rparascope]

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Natural Language Space to Code Entity Space mapping for launcher binary discovery.*

Sources: [dist/pypi/parascope/_launcher.py:6-70]()

---

## IDA Pro SDK & Shared Library Configuration

Because `parascope` relies on `idalib` to interface with IDA Pro binaries, the runtime environment must be able to locate IDA Pro's shared libraries (`libida.so`, `libida64.so`, or equivalent platform binaries). The launcher automates this discovery and environment configuration before handing off execution [dist/pypi/parascope/_launcher.py:20-57]().

1. **`detect_ida_root()`**: Checks the `IDADIR` environment variable. If unset, falls back to platform-specific default installation paths (e.g., `/Applications/IDA Professional 9.2.app/Contents/MacOS` on macOS, `~/ida-pro-9.2` on Linux, and `C:\Program Files\IDA Professional 9.2` on Windows) [dist/pypi/parascope/_launcher.py:20-38]().
2. **`prepend_env_path()`**: Safely prepends a target directory to an existing environment variable using the platform path separator (`os.pathsep`) [dist/pypi/parascope/_launcher.py:40-46]().
3. **`configure_loader_paths()`**: Configures dynamic loader paths according to the operating system:
   * Linux: Prepends `ida_root` to `LD_LIBRARY_PATH` [dist/pypi/parascope/_launcher.py:49-50]().
   * macOS: Prepends `ida_root` to `DYLD_LIBRARY_PATH` [dist/pypi/parascope/_launcher.py:51-52]().
   * Windows: Prepends `ida_root` to `PATH` [dist/pypi/parascope/_launcher.py:53-54]().

```mermaid
graph TD
    A["detect_ida_root"] --> B{"IDADIR Set?"}
    B -->|Yes| C["Validate IDADIR Path"]
    B -->|No| D["Use Platform Default Path"]
    C --> E["configure_loader_paths"]
    D --> E
    E --> F{"Operating System"}
    F -->|Linux| G["LD_LIBRARY_PATH"]
    F -->|macOS| H["DYLD_LIBRARY_PATH"]
    F -->|Windows| I["PATH"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 3: IDA root detection and loader path configuration workflow.*

Sources: [dist/pypi/parascope/_launcher.py:20-57]()

---

## Process Handoff (`os.execv`)

Once the native binary path is resolved and dynamic linker environment variables are correctly populated, `main()` performs an in-place process handoff using `os.execv` [dist/pypi/parascope/_launcher.py:59-70](). 

This replaces the current Python interpreter process with the native `rparascope` process, passing along all original command-line arguments (`sys.argv[1:]`) directly to the underlying Rust core [dist/pypi/parascope/_launcher.py:70]().

Sources: [dist/pypi/parascope/_launcher.py:59-70]()

---

# Page: CI/CD Workflow

# CI/CD Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



## Purpose and Scope
This page details the continuous integration and delivery (CI/CD) workflow defined in `[.github/workflows/build.yml]()` [.github/workflows/build.yml:1-182](). The pipeline is responsible for building, packaging, and testing the `parascope` project across multiple operating systems (`manylinux` Linux environments and macOS). It extracts version information, compiles the core Rust scanner with stub linkage, packages a Python wheel, injects the compiled binary as `rparascope`, performs platform-specific wheel repairs (such as `auditwheel` tagging and `lipo` architecture detection), and publishes the resulting artifacts.

---

## 1. Workflow Architecture & Jobs

The CI/CD pipeline runs on pushes to the `master` branch as well as manual workflow triggers `[.github/workflows/build.yml:6-10]()`. It defines two primary parallel jobs: `build-linux` and `build-macos` `[.github/workflows/build.yml:15-182]()`.

### Pipeline Data Flow Diagram

```mermaid
graph TD
    sub-workflow-trigger["GitHub Actions Trigger\n[.github/workflows/build.yml:6-10]()"] --> linux-job["build-linux Job\n[.github/workflows/build.yml:15-99]()"]
    sub-workflow-trigger --> macos-job["build-macos Job\n[.github/workflows/build.yml:100-182]()"]

    subgraph "Linux Build Pipeline"
        linux-job --> L1["Checkout Code & Submodules\n[.github/workflows/build.yml:25-29]()"]
        L1 --> L2["Install Rust & Yum Dependencies\n[.github/workflows/build.yml:30-40]()"]
        L2 --> L3["Extract Version via cargo metadata & jq\n[.github/workflows/build.yml:51-56]()"]
        L3 --> L4["Build Release Binary with IDALIB_FORCE_STUB_LINKAGE=1\n[.github/workflows/build.yml:57-62]()"]
        L4 --> L5["Build Python Wheel Skeleton\n[.github/workflows/build.yml:63-68]()"]
        L5 --> L6["Unpack Wheel & Inject Binary as rparascope\n[.github/workflows/build.yml:69-83]()"]
        L6 --> L7["Repair Wheel with auditwheel\n[.github/workflows/build.yml:84-93]()"]
        L7 --> L8["Upload wheels-linux Artifact\n[.github/workflows/build.yml:94-99]()"]
    end

    subgraph "macOS Build Pipeline"
        macos-job --> M1["Checkout Code & Submodules\n[.github/workflows/build.yml:103-107]()"]
        M1 --> M2["Install Rust & Setup Python\n[.github/workflows/build.yml:108-118]()"]
        M2 --> M3["Extract Version via cargo metadata & jq\n[.github/workflows/build.yml:128-133]()"]
        M3 --> M4["Build Release Binary with IDALIB_FORCE_STUB_LINKAGE=1\n[.github/workflows/build.yml:134-138]()"]
        M4 --> M5["Detect Arch via lipo & Set PLATFORM_TAG\n[.github/workflows/build.yml:139-152]()"]
        M5 --> M6["Build Wheel Skeleton & Inject rparascope\n[.github/workflows/build.yml:153-167]()"]
        M6 --> M7["Retag Wheel with wheel tags --platform-tag\n[.github/workflows/build.yml:168-177]()"]
        M7 --> M8["Upload wheels-macos Artifact\n[.github/workflows/build.yml:178-182]()"]
    end

    Sources: [.github/workflows/build.yml:1-182]()
```

---

## 2. Linux Build Job (`build-linux`)

The Linux job executes inside a container using the official PyPA manylinux image `quay.io/pypa/manylinux_2_28_x86_64` `[.github/workflows/build.yml:17-18]()`. This ensures compatibility with broad Linux distributions.

### Steps and Operations
1. **Checkout & Environment Setup**: Checks out the repository with submodules initialized (`[.github/workflows/build.yml:25-29]()`), installs the stable Rust toolchain via `rustup` (`[.github/workflows/build.yml:30-35]()`), and installs system dependencies (`jq`, `llvm`, `clang`) via `yum` (`[.github/workflows/build.yml:36-40]()`).
2. **Version Extraction**: Queries Cargo for package metadata without evaluating dependencies, extracting the version string using `jq`:
   ```bash
   VERSION=$(cargo metadata --format-version=1 --no-deps | jq -r '.packages[0].version')
   echo "PACKAGE_VERSION=$VERSION" >> "$GITHUB_ENV"
   ```
   *Sources: `[.github/workflows/build.yml:51-56]()`*
3. **Rust Compilation**: Compiles the binary in release mode using stub linkage (`IDALIB_FORCE_STUB_LINKAGE="1"`), bypassing the requirement for a local IDA Pro SDK installation during CI build steps `[.github/workflows/build.yml:57-62]()`.
4. **Wheel Skeleton & Binary Injection**: 
   - Generates a base Python wheel from `./dist/pypi` using `pip wheel --no-deps` `[.github/workflows/build.yml:63-68]()`.
   - Unpacks the generated wheel using `wheel unpack` `[.github/workflows/build.yml:74-75]()`.
   - Copies the compiled `target/release/parascope` binary into the data scripts directory as `rparascope` (`[.github/workflows/build.yml:77-79]`).
   - Repacks the wheel using `wheel pack` `[.github/workflows/build.yml:81-82]()`.
5. **Repair and Bundling**: Executes `auditwheel repair` to examine shared library dependencies, bundle required external libraries, and retag the wheel for the `manylinux_2_28` platform standard `[.github/workflows/build.yml:84-93]()`.
6. **Artifact Upload**: Uploads the resulting wheel file to GitHub Actions artifacts under the name `wheels-linux` `[.github/workflows/build.yml:94-99]`.

```mermaid
flowchart TD
    subgraph "Linux Packaging Flow"
        cargo_meta["cargo metadata + jq"] -->|PACKAGE_VERSION| rust_build["cargo build --release\nIDALIB_FORCE_STUB_LINKAGE=1"]
        rust_build -->|target/release/parascope| wheel_pack["Python Wheel Packaging"]
        wheel_py["./dist/pypi source"] --> wheel_pack
        wheel_pack --> unpack["wheel unpack"]
        unpack --> inject["Copy to .data/scripts/rparascope"]
        inject --> repack["wheel pack"]
        repack --> audit["auditwheel repair"]
        audit --> artifact["Upload wheels-linux artifact"]
    end

    Sources: [.github/workflows/build.yml:15-99]()
```

---

## 3. macOS Build Job (`build-macos`)

The macOS job runs on `macOS-latest` runners `[.github/workflows/build.yml:100-101]()`.

### Steps and Operations
1. **Environment Initialization**: Checks out code (`[.github/workflows/build.yml:103-107]()`), installs Rust (`[.github/workflows/build.yml:108-112]()`), configures Python 3.11 (`[.github/workflows/build.yml:114-118]()`), and generates the Cargo lock file (`[.github/workflows/build.yml:124-126]()`).
2. **Version Extraction**: Extracts the package version identically to the Linux job via `cargo metadata` and `jq` `[.github/workflows/build.yml:128-133]`.
3. **Binary Compilation**: Builds the release binary with `IDALIB_FORCE_STUB_LINKAGE="1"` `[.github/workflows/build.yml:134-138]()`.
4. **Architecture Detection (`lipo`)**: Inspects the compiled binary architecture using `lipo` to assign the proper wheel platform tag (`macosx_10_9_x86_64` for Intel or `macosx_11_0_arm64` for Apple Silicon):
   ```bash
   ARCH=$(lipo -info target/release/parascope | grep -oE 'x86_64|arm64')
   if [ "$ARCH" = "x86_64" ]; then
     PLATFORM_TAG="macosx_10_9_x86_64"
   elif [ "$ARCH" = "arm64" ]; then
     PLATFORM_TAG="macosx_11_0_arm64"
   fi
   ```
   *Sources: `[.github/workflows/build.yml:139-152]()`*
5. **Wheel Skeleton & Binary Injection**: Unpacks the base wheel from `./dist/pypi`, places `parascope` into `.data/scripts/rparascope`, and repacks it (`[.github/workflows/build.yml:153-167]()`).
6. **Retagging & Artifact Upload**: Overrides the platform tag using `python -m wheel tags --platform-tag` and uploads the artifact as `wheels-macos` `[.github/workflows/build.yml:168-183]`.

```mermaid
flowchart TD
    subgraph "macOS Packaging Flow"
        mac_build["cargo build --release"] --> lipo_check["lipo -info binary check"]
        lipo_check -->|x86_64| tag_intel["macosx_10_9_x86_64"]
        lipo_check -->|arm64| tag_arm["macosx_11_0_arm64"]
        tag_intel --> retag["python -m wheel tags"]
        tag_arm --> retag
        retag --> mac_artifact["Upload wheels-macos artifact"]
    end

    Sources: [.github/workflows/build.yml:100-182]()
```

---

## Sources
- `[.github/workflows/build.yml]()`

---

# Page: IDA Plugin Stub

# IDA Plugin Stub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/README.md](plugin/README.md)
- [plugin/ida-plugin.json](plugin/ida-plugin.json)
- [plugin/ida_plugin_stub.py](plugin/ida_plugin_stub.py)
- [plugin/parascope-logo.svg](plugin/parascope-logo.svg)

</details>



## Purpose and Scope

The `plugin/` directory in `parascope` contains the metadata descriptors, Python plugin stubs, assets, and documentation required to package `parascope` as a recognized IDA Pro plugin package. Although `parascope` is fundamentally designed as a standalone command-line tool powered by `idalib`, providing an IDA plugin stub ensures compatibility with IDA Pro ecosystem package managers and guides users toward the correct CLI execution pathway.

This page documents the metadata schema (`plugin/ida-plugin.json`), the stub implementation (`plugin/ida_plugin_stub.py`), the accompanying documentation (`plugin/README.md`), and visual assets (`plugin/parascope-logo.svg`).

Sources: `plugin/ida-plugin.json:1-28` [plugin/ida-plugin.json:1-28](), `plugin/ida_plugin_stub.py:1-29` [plugin/ida_plugin_stub.py:1-28](), `plugin/README.md:1-130` [plugin/README.md:1-129](), `plugin/parascope-logo.svg:1-45` [plugin/parascope-logo.svg:1-45]()

---

## IDA Plugin Metadata Descriptor

The `plugin/ida-plugin.json` file declares the metadata contract for IDA Pro v9.2 compatibility. It outlines plugin identifiers, version constraints, authors, and required Python dependencies.

| Field | Value / Type | Description |
| :--- | :--- | :--- |
| `IDAMetadataDescriptorVersion` | `1` (Integer) | Schema version of the metadata descriptor. |
| `plugin.name` | `"parascope"` | Registered plugin name inside IDA Pro. |
| `plugin.entryPoint` | `"ida_plugin_stub.py"` | Python script invoked by the loader. |
| `plugin.idaVersions` | `["9.2"]` | Supported IDA Pro major versions. |
| `plugin.version` | `"0.3.0"` | Current release version matching Cargo manifest. |
| `plugin.pythonDependencies` | `["parascope==0.3.0"]` | Required Python wheel dependencies. |
| `plugin.platforms` | `["linux-x86_64", "macos-aarch64"]` | Target architectures. |

Sources: `plugin/ida-plugin.json:1-28` [plugin/ida-plugin.json:1-28]()

---

## Python Plugin Stub Implementation

The `plugin/ida_plugin_stub.py` module defines `ParascopeStub`, which inherits from `idaapi.plugin_t`. Because `parascope` executes batch scans across binaries and source files via the command line, the plugin stub intentionally declines interactive initialization by returning `idaapi.PLUGIN_SKIP`.

### Key Classes and Methods

* `ParascopeStub`: Class inheriting from `idaapi.plugin_t` [plugin/ida_plugin_stub.py:3-9]().
  * `init(self)`: Prints a warning message to the IDA console directing the analyst to use the `parascope` CLI utility, then returns `idaapi.PLUGIN_SKIP` [plugin/ida_plugin_stub.py:10-16]().
  * `run(self, arg)`: No-op execution handler [plugin/ida_plugin_stub.py:18-19]().
  * `term(self)`: No-op termination handler [plugin/ida_plugin_stub.py:21-22]().
* `PLUGIN_ENTRY()`: Singleton factory returning an instance of `ParascopeStub` [plugin/ida_plugin_stub.py:25-28]().

```python
class ParascopeStub(idaapi.plugin_t):
    flags = 0
    comment = "Stub for parascope"
    help = "This plugin is a stub and does not provide any functionality."
    wanted_name = "parascope"
    wanted_hotkey = ""

    def init(self):
        print(
            "[WARN] parascope should be used via the command line via "
            "`parascope`, not as a regular plugin. It has been installed in "
            "the same virtual environment used by hcli."
        )
        return idaapi.PLUGIN_SKIP
```

Sources: `plugin/ida_plugin_stub.py:1-29` [plugin/ida_plugin_stub.py:1-28]()

---

## Execution Flow and Stub Skip Mechanism

When IDA Pro loads plugins, it inspects `plugin/ida-plugin.json` [plugin/ida-plugin.json:1-28]() and executes `PLUGIN_ENTRY()` [plugin/ida_plugin_stub.py:25-28]() in `plugin/ida_plugin_stub.py` [plugin/ida_plugin_stub.py:1-28](). Instead of mounting GUI widgets or executing scans inside the interactive UI thread, `ParascopeStub.init` [plugin/ida_plugin_stub.py:10-16]() bypasses plugin loading by returning `idaapi.PLUGIN_SKIP`.

```mermaid
title "IDA Pro Plugin Loading and Stub Bypassing Flow"

graph TD
    IDAPro["IDAProPluginLoader"] -->|Reads| Meta["ida-plugin.json"]
    IDAPro -->|Executes| Entry["PLUGIN_ENTRY"]
    Entry -->|Instantiates| Stub["ParascopeStub"]
    Stub -->|Invokes| Init["ParascopeStub.init"]
    Init -->|Prints Warning| Console["IDALogConsole"]
    Init -->|Returns| Skip["idaapi.PLUGIN_SKIP"]
    Skip -->|Unloads Plugin| Terminate["PluginUnloaded"]
    
    subgraph "CLI Operation"
        User["UserOperator"] -->|Executes| CLI["parascope-binary"]
        CLI -->|Invokes| Idalib["idalib-rust-backend"]
    end
```

Sources: `plugin/ida-plugin.json:1-28` [plugin/ida-plugin.json:1-28](), `plugin/ida_plugin_stub.py:1-29` [plugin/ida_plugin_stub.py:1-28]()

---

## Documentation and Logo Assets

The `plugin/` directory also bundles supplementary packaging materials:
* `plugin/README.md`: Provides standalone documentation detailing installation, CLI usage examples, analysis modes (`binary`, `c`, `cxx`), option flags (`--rules`, `--output`, `--display`, `--summary`), and `weggli-ruleset` YAML schema examples [plugin/README.md:1-129]().
* `plugin/parascope-logo.svg`: An SVG vector graphic featuring a security shield, binary data streams, and scanning crosshair used by package registries and IDA plugin hubs [plugin/parascope-logo.svg:1-45]().

Sources: `plugin/README.md:1-130` [plugin/README.md:1-129](), `plugin/parascope-logo.svg:1-45` [plugin/parascope-logo.svg:1-45]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [build.rs](build.rs)
- [src/binary.rs](src/binary.rs)
- [src/common.rs](src/common.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions, implementation details, and codebase pointers for the domain-specific terminology, core data structures, third-party library integrations, and distribution mechanisms used across the `parascope` repository. It serves as a reference manual for developers navigating the Rust codebase, build scripts, and auxiliary tooling.

---

## Core Engine and Configuration

### AnalysisMode
An enumeration defining the target domain for scanning operations. It controls whether `parascope` performs binary analysis via IDA Pro or source code parsing for C/C++.
- **Code Pointer:** `[src/main.rs:14-22]()`
- **Values:** `Binary` (IDA-backed binary analysis), `C` (C source files), `Cxx` (C++ source files).

Sources: `[src/main.rs:14-22]()`

### Configuration
The central configuration struct passed from the CLI entrypoint down to scanning backends. It holds parsed rule sets, input targets, parallel directory flags, path filters, display options, and output writers.
- **Code Pointer:** `[src/main.rs:24-38]()`

Sources: `[src/main.rs:24-38]()`

### path filter
A set of regular expressions (`RegexSet`) used to include or exclude specific input paths during scanning. For source code analysis, default file extensions are applied if no filters are specified; for binary analysis, all files or explicit `.i64` database files are targeted.
- **Code Pointer:** `[src/main.rs:29](), [src/binary.rs:64](), [src/binary.rs:172-180]()`

Sources: `[src/main.rs:28-30]`, `[src/binary.rs:64]`, `[src/binary.rs:172-180]()`

### batch mode
A mode invoked via `idalib::force_batch_mode()` at the start of execution to suppress interactive dialogs and noisy console output from IDA Pro during automated analysis.
- **Code Pointer:** `[src/main.rs:56-57]()`

Sources: `[src/main.rs:56-57]()`

### IDB / .i64
IDA Pro database files (`.idb` or `.i64`). Parascope can open existing databases directly using `idalib::idb::IDB::open_with`, bypassing binary re-analysis if an `.i64` file is present.
- **Code Pointer:** `[src/binary.rs:9](), [src/binary.rs:27](), [src/binary.rs:178-179]()`

Sources: `[src/binary.rs:9]`, `[src/binary.rs:27]`, `[src/binary.rs:178-179]()`

### IDADIR
The environment variable or installation directory path pointing to the IDA Pro root directory, required by `idalib` to locate shared libraries and SDK assets at runtime.

Sources: `[Cargo.toml:23]`, `[build.rs:1-25]()`

---

## Rule and Matching Architecture

### weggli
A semantic code search engine for C/C++ based on tree-sitter, allowing pattern matching on Abstract Syntax Trees (ASTs). Parascope integrates weggli matching capabilities via the `wegglix` crate.
- **Code Pointer:** `[Cargo.toml:30]`, `[src/common.rs:14]()`

Sources: `[Cargo.toml:30]`, `[src/common.rs:14]()`

### weggli-ruleset
A Rust crate responsible for parsing YAML-based rule definitions, structuring rule collections, and managing individual checkers.
- **Code Pointer:** `[Cargo.toml:29]`, `[src/binary.rs:11-12]()`

Sources: `[Cargo.toml:29]`, `[src/binary.rs:11-12]()`

### check-pattern
An individual check within a rule YAML definition, combining a regular expression filter and a weggli structural code pattern to locate potential vulnerabilities.
- **Code Pointer:** `[src/common.rs:134-135]()`

Sources: `[src/common.rs:134-135]()`

### RuleMatcher
The stateful matching engine provided by `weggli-ruleset` that evaluates source code strings against a compiled `RuleSet`.
- **Code Pointer:** `[src/binary.rs:11](), [src/binary.rs:33]()`

Sources: `[src/binary.rs:11]`, `[src/binary.rs:33]()`

### RuleSet
A collection of parsed security rules loaded from a YAML file or directory of rule files.
- **Code Pointer:** `[src/binary.rs:12](), [src/main.rs:8](), [src/main.rs:186-190]()`

Sources: `[src/binary.rs:12]`, `[src/main.rs:8]`, `[src/main.rs:186-190]()`

### MatchResultGroup
A container grouping all vulnerability findings discovered within a single translation unit, source file, or decompiled function, including function metadata and a vector of `MatchResult` entries.
- **Code Pointer:** `[src/common.rs:24-29]()`

Sources: `[src/common.rs:24-29]()`

### QueryResult
The underlying match location and AST node binding data structure returned by the `wegglix` query engine, representing exact code coordinates.
- **Code Pointer:** `[src/common.rs:14](), [src/common.rs:20]()`

Sources: `[src/common.rs:14]`, `[src/common.rs:20]()`

### Severity
An enumeration defining the risk level associated with a matched rule (e.g., Info, Warning, Error, Critical), serialized into output records and display tables.
- **Code Pointer:** `[src/common.rs:11](), [src/common.rs:35]()`

Sources: `[src/common.rs:11]`, `[src/common.rs:35]()`

### CWE tags
Metadata tags attached to rules corresponding to Common Weakness Enumeration identifiers, enabling categorization of findings.

Sources: `[src/common.rs:11-12]()`

---

## Parallel Execution and Pipeline

### fugue-mptp
A parallel task processing framework used by parascope to distribute file and database scanning across multiple threads.
- **Code Pointer:** `[Cargo.toml:24]`, `[src/binary.rs:6-7]()`

Sources: `[Cargo.toml:24]`, `[src/binary.rs:6-7]()`

### TaskProcessor
A trait implementation responsible for executing the heavy scanning workload on individual inputs (such as decompiling IDA functions or parsing source files) inside worker threads.
- **Code Pointer:** `[src/binary.rs:103-118]()`

Sources: `[src/binary.rs:103-118]()`

### TaskSink
A trait implementation responsible for consuming the results produced by `TaskProcessor` workers, handling summary formatting, pretty-printing, and JSONL record serialization.
- **Code Pointer:** `[src/binary.rs:129-170]()`

Sources: `[src/binary.rs:129-170]()`

### DirectorySource
A concurrent directory traversal source provided by `fugue-mptp` that feeds file paths into the task pipeline based on path filters and extension rules.
- **Code Pointer:** `[src/binary.rs:6](), [src/binary.rs:172-180]()`

Sources: `[src/binary.rs:6]`, `[src/binary.rs:172-180]()`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Config["Configuration & CLI Args"]
        Mode["AnalysisMode::Binary"]
        Dir["Directory Input"]
    end

    subgraph "CodeEntitySpace"
        Main["src/main.rs:main"] --> BinaryScan["src/binary.rs:scan"]
        BinaryScan --> MultiScan["src/binary.rs:scan_many"]
        MultiScan --> Src["fugue_mptp::sources::DirectorySource"]
        MultiScan --> Proc["IDAProcessor : TaskProcessor"]
        MultiScan --> Sink["IDAResults : TaskSink"]
    end

    Config --> Main
    Mode --> Main
    Dir --> Src

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Bridging configuration concepts to parallel task pipeline entities.*
Sources: `[src/main.rs:14-38]`, `[src/main.rs:217-221]`, `[src/binary.rs:17-23]`, `[src/binary.rs:98-198]()`

---

## Build, Linkage, and Distribution

### idalib
A Rust crate that provides safe and idiomatic bindings to the IDA Pro SDK, allowing Rust binaries to interact with IDA databases, decompilers, and analysis APIs.
- **Code Pointer:** `[Cargo.toml:23]`

Sources: `[Cargo.toml:23]()`

### idalib-build
A build-dependency crate that configures native library search paths, header inclusion, and linker arguments for building applications against `idalib`.
- **Code Pointer:** `[Cargo.toml:33]`, `[build.rs:5-22]()`

Sources: `[Cargo.toml:33]`, `[build.rs:5-22]()`

### stub linkage
A fallback linkage mechanism used during compilation when full IDA SDK static libraries are unavailable, linking instead against dynamic stubs (`libida.so` and `libidalib.so`).
- **Code Pointer:** `[build.rs:4-20]()`

Sources: `[build.rs:4-20]()`

### IDALIB_FORCE_STUB_LINKAGE
An environment variable flag that forces the build script (`build.rs`) to configure stub linkage and add custom `rpath` and `-L` linker arguments.
- **Code Pointer:** `[build.rs:4]()`

Sources: `[build.rs:4]()`

### JSONL
JSON Lines format (`.jsonl`), where each matched vulnerability finding is serialized as a self-contained JSON object on a single line. Outputted via `write_record`.
- **Code Pointer:** `[src/common.rs:190-217]()`

Sources: `[src/common.rs:190-217]()`

### rparascope
The renamed internal binary name injected into Python wheel distributions, allowing the package to act as a standalone scanner executable alongside its Python launcher wrapper.

Sources: `[Cargo.toml:16-18]`

### manylinux
A standardized packaging specification and build environment for distributing Linux Python wheels with bundled native dependencies.

Sources: `.github/workflows/build.yml`

### auditwheel
A tool used in CI/CD pipelines to inspect and repair Python wheels on Linux, ensuring external shared library dependencies adhere to manylinux standards.

Sources: `.github/workflows/build.yml`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        YamlRules["YAML Rulesets"]
        SourceCode["Source Code / Decompiled Pseudocode"]
    end

    subgraph "CodeEntitySpace"
        RS["weggli_ruleset::RuleSet"] --> RM["weggli_ruleset::matcher::RuleMatcher"]
        SourceCode --> RM
        YamlRules --> RS
        RM --> Match["weggli_ruleset::matcher::RuleMatch"]
        Match --> MR["crate::common::MatchResult"]
        MR --> Group["crate::common::MatchResultGroup"]
        Group --> QR["wegglix::result::QueryResult"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Rule matching data flow from rule definitions to match result groups.*
Sources: `[src/binary.rs:11-33]`, `[src/common.rs:10-29]`, `[src/common.rs:95-103]()`