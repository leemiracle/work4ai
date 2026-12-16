<!-- source: DeepWiki mcp.deepwiki.com · repo xorpse/parascope · page 5 Glossary · fetched 2026-11-16 -->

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