<!-- source: DeepWiki mcp.deepwiki.com · repo sgayou/rbasefind · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose & Scope
`rbasefind` is a multithreaded command-line utility written in Rust designed to locate the base address of flat 32-bit binary files [README.md:1-5](). It implements a heuristic approach by comparing ASCII string offsets against potential 32-bit pointer words extracted from the binary image [README.md:5](). 

This page provides a high-level summary of the codebase organization and core workflows. Detailed instructions and conceptual breakdowns are available in the child pages:
- For installation, CLI flags, options (`-b`, `-p`, `-n`, `-m`, `-o`, `-t`), and output interpretation, see [Getting Started & CLI Usage](#1.1).
- For the underlying heuristic explaining string offsets versus 32-bit pointer words, set intersections, and candidate ranking, see [How Base Address Detection Works](#1.2).

Sources: `README.md:1-5`, `src/lib.rs:24-98`

---

## High-Level Architecture
The tool initializes by parsing command-line parameters into a `Config` instance [src/lib.rs:34-98](). It then reads the target binary into memory, extracts features via `get_strings` and `get_pointers`, partitions the 32-bit address space using `Interval::get_range`, and dispatches worker threads running `find_matches` to score candidate base addresses [src/lib.rs:100-193]().

### Diagram: System Component Mapping
```mermaid
graph TD
  CLI["CLI Input Arguments"] --> ConfigStruct["Config struct [src/lib.rs:24-32]"]
  ConfigStruct --> FeatureExtraction["Feature Extraction"]
  FeatureExtraction --> GetStrings["get_strings [src/lib.rs:141-150]"]
  FeatureExtraction --> GetPointers["get_pointers [src/lib.rs:152-168]"]
  ConfigStruct --> Partitioning["Address Space Partitioning"]
  Partitioning --> GetRange["Interval::get_range [src/lib.rs:100-139]"]
  GetRange --> WorkerScan["find_matches [src/lib.rs:170-193]"]
  GetStrings --> WorkerScan
  GetPointers --> WorkerScan
```
Sources: `src/lib.rs:24-193`

### Diagram: Scan Pipeline Flow
```mermaid
graph TD
  Input["Binary Input File"] --> Buffer["In-memory Buffer"]
  Buffer --> ParseStr["Regex ASCII Match [src/lib.rs:141-150]"]
  Buffer --> ParsePtr["Endianness-aware Word Read [src/lib.rs:152-168]"]
  ParseStr --> ScanEngine["Parallel Scan Engine [src/lib.rs:170-193]"]
  ParsePtr --> ScanEngine
  ScanEngine --> Heap["BinaryHeap Intersection Aggregation [src/lib.rs:179-192]"]
```
Sources: `src/lib.rs:141-193`

---

## Child Pages
- [Getting Started & CLI Usage](#1.1) — Details cargo build commands, all supported CLI arguments (`-b`, `-p`, `-n`, `-m`, `-o`, `-t`), and provides usage examples with output interpretation [README.md:10-79](), [src/lib.rs:36-94]().
- [How Base Address Detection Works](#1.2) — Explains the heuristic logic, set intersection scoring using `FnvHashSet`, address space intervals, and performance characteristics [src/lib.rs:100-193](), [README.md:5]().

Sources: `src/lib.rs:36-193`, `README.md:5-79`

---

