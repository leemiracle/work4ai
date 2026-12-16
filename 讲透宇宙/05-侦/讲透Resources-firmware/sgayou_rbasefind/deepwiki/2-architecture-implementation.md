<!-- source: DeepWiki mcp.deepwiki.com · repo sgayou/rbasefind · page 2 Architecture & Implementation · fetched 2026-11-16 -->

# Architecture & Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This page provides an architectural overview of `rbasefind`, detailing how the binary entrypoint, configuration validation, feature extraction, and parallel scanning pipeline interact. As a parent page, it summarizes the core subsystems and defers fine-grained technical specifics to the dedicated child pages.

```mermaid
graph TD
    A["User CLI Input"] --> B["Binary Entrypoint<br/>src/main.rs"]
    B --> C["Configuration & Parsing<br/>src/lib.rs Config::new"]
    C --> D["Feature Extraction<br/>get_strings & get_pointers"]
    D --> E["Parallel Scanning Engine<br/>find_matches & Interval::get_range"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [src/main.rs:10-20](), [src/lib.rs:24-98]()

---

## 2.1. Binary Entrypoint (`src/main.rs`)

The binary entrypoint acts as a thin wrapper around the core library logic. It initiates execution by invoking argument parsing and delegates the primary execution flow to the library's `run` function, enforcing fail-fast error handling by terminating the process with non-zero exit codes upon encountering errors.

For details, see [Binary Entrypoint (src/main.rs)](#2.1).

```mermaid
graph LR
    subD["Code Entity Space"]
    M["fn main()"] --> C["Config::new()"]
    M --> R["rbasefind::run()"]
    R --> E["process::exit(1)"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [src/main.rs:10-20]()

---

## 2.2. Configuration & Argument Parsing

Configuration management relies on the `clap` crate to define command-line parameters such as input files, minimum string lengths, max matches, progress reporting flags, offsets, and thread counts. The `Config` struct validates inputs—ensuring, for example, that the scan offset is a valid power of two and resolving CPU core counts via `num_cpus` when thread options are defaulted.

For details, see [Configuration & Argument Parsing](#2.2).

```mermaid
graph TD
    subC["Code Entity Space"]
    CFG["Config struct"] --> APP["clap::App"]
    CFG --> OVAL["Offset u32 validation"]
    CFG --> TVAL["Thread count resolution num_cpus"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [src/lib.rs:24-98]()

---

## 2.3. Feature Extraction: Strings and Pointers

To determine potential base addresses, the engine extracts two sets of features from the binary buffer: ASCII strings via regular expressions (`get_strings`), and 32-bit words parsed with explicit endianness via `byteorder` (`get_pointers`). Both feature sets are stored inside highly efficient `FnvHashSet` collections to optimize subsequent lookup and intersection operations.

For details, see [Feature Extraction: Strings and Pointers](#2.3).

```mermaid
graph TD
    subF["Code Entity Space"]
    BUF["Binary Buffer &[u8]"] --> GS["get_strings() -> FnvHashSet<u32>"]
    BUF --> GP["get_pointers() -> FnvHashSet<u32>"]
    GS --> RX["regex::bytes::Regex"]
    GP --> BO["byteorder ReadBytesExt"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [src/lib.rs:141-168]()

---

## 2.4. Parallel Scanning Engine

The parallel scanning pipeline partitions the 32-bit address space into distinct chunks using `Interval::get_range`. Worker threads execute `find_matches` across these address intervals, shifting string offsets by candidate base addresses and computing set intersections against the pointer set. Results are aggregated using a `BinaryHeap` and optionally displayed using `pbr::MultiBar` progress reporting.

For details, see [Parallel Scanning Engine](#2.4).

```mermaid
graph TD
    subS["Code Entity Space"]
    INT["Interval::get_range()"] --> FM["find_matches()"]
    FM --> HEAP["BinaryHeap<(usize, u32)>"]
    FM --> MB["pbr::MultiBar / ProgressBar"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [src/lib.rs:106-138](), [src/lib.rs:170-193]()

---

