<!-- source: DeepWiki mcp.deepwiki.com · repo xorpse/parascope · page 2 Core Scanning Engine · fetched 2026-11-16 -->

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

