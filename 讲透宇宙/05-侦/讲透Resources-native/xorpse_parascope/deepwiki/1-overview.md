<!-- source: DeepWiki mcp.deepwiki.com · repo xorpse/parascope · page 1 Overview · fetched 2026-11-16 -->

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

