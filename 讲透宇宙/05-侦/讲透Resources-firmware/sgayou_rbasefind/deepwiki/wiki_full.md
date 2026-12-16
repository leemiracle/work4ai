# Page: Overview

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

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This document provides complete instructions for building, installing, and executing `rbasefind` from the command line. It details every available command-line flag, option, and argument, outlines typical invocation patterns, and explains how to interpret the diagnostic and final output generated during a binary base address scan.

Sources: [README.md:1-82](), [src/main.rs:1-20]()

---

## Building and Installing with Cargo

`rbasefind` is managed via Cargo, the Rust package manager. To compile and install the binary from source, ensure you have Rust and Cargo installed, then clone the repository and build using release mode for maximum scanning performance.

```bash
git clone https://github.com/sgayou/rbasefind.git
cd rbasefind
cargo build --release
```

The compiled executable will be located at `target/release/rbasefind`.

Sources: [README.md:1-82](), [src/main.rs:1-20]()

---

## CLI Reference & Arguments

The application accepts a mandatory input path alongside several optional flags and parameters that control scanning granularity, concurrency, and output formatting. Argument parsing and fail-fast validation are handled when `Config::new()` is invoked from `src/main.rs` [src/main.rs:11-14]().

```
USAGE:
    rbasefind [FLAGS] [OPTIONS] <INPUT>
```

### Flags

| Flag / Long Option | Description |
|--------------------|-------------|
| `-b`, `--bigendian` | Interpret multi-byte 32-bit words as big-endian. The default configuration assumes little-endian [README.md:18](). |
| `-p`, `--progress` | Show real-time progress bars during the address-space iteration phase [README.md:20](). |
| `-h`, `--help` | Print help information and usage documentation [README.md:19](). |
| `-V`, `--version` | Print crate version metadata [README.md:21](). |

### Options

| Option / Long Option | Argument Type | Default | Description |
|----------------------|---------------|---------|-------------|
| `-n`, `--maxmatches` | `<LEN>` | `10` | Maximum number of candidate base address matches to display in the final report [README.md:24](). |
| `-m`, `--minstrlen` | `<LEN>` | `10` | Minimum ASCII string length required when extracting searchable text features from the binary [README.md:25](). |
| `-o`, `--offset` | `<LEN>` | `0x1000` | Scan step size. Must be a power of 2, determining the granularity of candidate base addresses evaluated [README.md:26](). |
| `-t`, `--threads` | `<NUM_THREADS>` | CPU Core Count | Number of worker threads spawned to parallelize the search space [README.md:27](). |

### Arguments

| Argument | Description |
|----------|-------------|
| `<INPUT>` | Path to the flat 32-bit target binary file to be scanned [README.md:30](). |

Sources: [README.md:9-31](), [src/main.rs:10-20]()

---

## CLI Argument Parsing & Execution Flow

The following diagram bridges the high-level user invocation to the code entities responsible for CLI configuration and execution within `rbasefind`.

```mermaid
graph TD
    User["User CLI Invocation"] --> Main["fn main() \n src/main.rs:10"]
    Main --> ConfigParse["Config::new() \n src/main.rs:11"]
    ConfigParse --> RunExec["rbasefind::run(config) \n src/main.rs:16"]
    
    subgraph "Error Handling"
        ConfigParse -.->|Err| ExitConfig["process::exit(1) \n src/main.rs:13"]
        RunExec -.->|Err| ExitRun["process::exit(1) \n src/main.rs:18"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level mapping from CLI invocation space to entrypoint code entities.*

Sources: [src/main.rs:1-20]()

---

## Example Invocations and Output Interpretation

### Standard Scan Example

Executing a default scan against a firmware binary parses all ASCII strings, extracts 32-bit potential pointers, and evaluates candidate base addresses across the default address stride:

```bash
time ./rbasefind fw.bin
```

**Sample Output:**
```
Located 2355 strings
Located 372822 pointers
Scanning with 8 threads...
0x00002000: 2195
0x00001000: 103
0x00000000: 102
0x00003000: 101
0x00004000: 90
0x45e95000: 74
0x45e93000: 73
0x00006000: 64
0x00005000: 59
0x45ec3000: 58

real	0m40.937s
user	5m20.908s
sys	0m0.035s
```

### High-Performance / Optimized Scan Example

For larger binaries where default spacing causes excessive compute time, raising the minimum string length (`-m`) drastically reduces candidate string extraction overhead and speeds up the intersection scoring phase [README.md:58-61]():

```bash
time ./target/release/rbasefind fw_all.bin -m 100
```

**Sample Output:**
```
Located 7 strings
Located 372822 pointers
Scanning with 8 threads...
0x00002000: 4
0x2ae7b000: 2
...
real	0m0.149s
user	0m0.751s
sys	0m0.012s
```

### Interpreting the Results

1. **Feature Extraction Metrics**: 
   - `Located N strings`: Indicates how many valid ASCII sequences of length $\ge$ `minstrlen` were found.
   - `Located M pointers`: Indicates how many 32-bit words were extracted from the binary for set intersection.
2. **Concurrency Notification**:
   - `Scanning with X threads...`: Confirms the thread pool size active during the scan.
3. **Candidate Base Address Table**:
   - Outputs tuples in the format `CANDIDATE_ADDRESS: INTERSECTION_SCORE`.
   - The candidate address with the highest intersection score (e.g., `0x00002000` with score `2195`) is typically the correct base address of the binary image [README.md:56]().

Sources: [README.md:33-79]()

---

## Configuration Processing Pipeline

```mermaid
graph TD
    CLIArgs["Command-Line Arguments"] --> ClapParser["clap::App::get_matches()"]
    ClapParser --> ExtractValues["Extract flag/option values"]
    ExtractValues --> ValCheck["Validate Power-of-Two Offset & Thread Count"]
    ValCheck --> ConfigStruct["rbasefind::Config Struct"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Configuration processing pipeline mapping CLI parameters to the `Config` data structure.*

Sources: [README.md:14-31](), [src/main.rs:10-14]()

---

# Page: How Base Address Detection Works

# How Base Address Detection Works

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope
This document provides a conceptual and architectural explanation of the base address detection heuristic implemented in `rbasefind`. It details how flat 32-bit binaries are analyzed without symbol tables or headers by correlating internal string byte offsets with 32-bit pointer word references, utilizing set intersection scoring and priority queue ranking.

Sources: `[README.md:5-7]`, `[src/lib.rs:141-192]()`

---

## 1. The Heuristic Core: String Offsets vs. 32-Bit Pointer Words
Flat binaries (such as raw firmware dumps or bootloaders) lack rich header metadata like ELF or PE section tables. `rbasefind` bypasses this limitation by exploiting an invariant of compiled code: strings stored within the binary are referenced elsewhere in the code or data segments by 32-bit pointers containing their absolute virtual addresses.

The detection engine executes two primary extraction passes over the raw binary buffer:
1. **String Extraction (`get_strings`)**: Scans the byte array using a regular expression to locate sequences of printable ASCII characters terminated by a null byte (`\x00`), bounded by `min_str_len` [src/lib.rs:141-150](). The file-relative byte offsets of these strings are stored in an `FnvHashSet<u32>` to provide $O(1)$ lookups.
2. **Pointer Extraction (`get_pointers`)**: Parses the entire binary as an array of 32-bit words using `byteorder` (supporting both little-endian and big-endian configurations) [src/lib.rs:152-168](). Every 32-bit value found in the binary is inserted into a separate `FnvHashSet<u32>`, treating all words as potential pointer candidates.

```mermaid
graph TD
    InputBinary["Input Binary Buffer"] --> GetStrings["get_strings (src/lib.rs)"]
    InputBinary --> GetPointers["get_pointers (src/lib.rs)"]
    GetStrings --> StringOffsets["FnvHashSet<u32> (String Offsets)"]
    GetPointers --> PointerSet["FnvHashSet<u32> (Pointer Words)"]

    sub: "Natural Language to Code Entity Space"
    style sub fill:none
```
Sources: `[src/lib.rs:141-168]()`

---

## 2. Set Intersection Scoring
To determine the correct base address ($A$), `rbasefind` shifts every extracted string offset by a candidate base address and tests how many of those hypothetical virtual addresses exist within the set of extracted pointer words.

For a given candidate base address `current_addr` tested at a specific offset stride:
1. Every string offset $S$ in the `strings` set is adjusted: $\text{Virtual Address} = S + A$ [src/lib.rs:183-188]().
2. The adjusted virtual addresses are collected into a temporary set (`news`) [src/lib.rs:182]().
3. An intersection is computed between `news` and the global `pointers` set [src/lib.rs:189]().
4. The score for candidate $A$ is defined as the cardinality of this intersection: $\text{Score} = |\text{news} \cap \text{pointers}|$ [src/lib.rs:190-191]().

```mermaid
graph TD
    CandidateAddr["Candidate Base Address (current_addr)"] --> OffsetShift["Add to String Offsets (checked_add)"]
    StringOffsets["String Offsets FnvHashSet"] --> OffsetShift
    OffsetShift --> HypVAs["Hypothetical Virtual Addresses (news)"]
    HypVAs --> Intersection["Set Intersection (news.intersection)"]
    PointerSet["Pointer Words FnvHashSet"] --> Intersection
    Intersection --> ScoreCheck["Score Calculation (intersection.len)"]

    sub: "Candidate Evaluation Pipeline"
    style sub fill:none
```
Sources: `[src/lib.rs:170-192]()`

---

## 3. Ranking Candidates and Address Space Partitioning
Because the 32-bit address space ($0x00000000$ to $0xFFFFFFFF$) is too large to evaluate sequentially in a single thread efficiently, `rbasefind` partitions the address range across multiple worker threads using `Interval::get_range` [src/lib.rs:100-138]() based on the configured stride offset (`config.offset`) [src/lib.rs:49]().

Each worker thread executes `find_matches` [src/lib.rs:170](), iterating through its assigned address chunk and pushing candidate scores into a thread-local max-heap (`BinaryHeap<(usize, u32)>`) [src/lib.rs:179]() ordered by intersection score:

```mermaid
graph TD
    ThreadSpawn["Worker Thread"] --> RangePartition["Interval::get_range"]
    RangePartition --> ScanLoop["Scan Loop (current_addr <= end_addr)"]
    ScanLoop --> ScoreEval["find_matches Intersection Evaluation"]
    ScoreEval -->|Score > 0| MaxHeap["BinaryHeap<(usize, u32)>"]
    MaxHeap --> TopCandidates["Ranked Base Address Candidates"]

    sub: "Parallel Scanning and Ranking"
    style sub fill:none
```

Sources: `[src/lib.rs:100-138]`, `[src/lib.rs:170-192]()`

---

# Page: Architecture & Implementation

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

# Page: Binary Entrypoint (src/main.rs)

# Binary Entrypoint (src/main.rs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope
This page details the binary entrypoint for `rbasefind`, located at `[src/main.rs:1-20]()`. The primary responsibility of `src/main.rs` is to serve as a thin wrapper that bootstraps the application, handles configuration parsing failures with a fail-fast mechanism, delegates core execution to the library interface, and manages process exit codes.

---

## Architecture & Implementation

The entrypoint orchestrates two primary phases: configuration instantiation via `Config::new` and execution delegation via `rbasefind::run`. If either phase encounters a failure, the error is printed to standard error (`eprintln!`), and the process terminates immediately with an exit code of `1`.

### Control Flow and Data Flow

The following diagram illustrates the execution flow within `main()`, bridging the natural language description of the entrypoint behavior to the concrete code entities (`Config::new`, `rbasefind::run`, and `process::exit`).

```mermaid
graph TD
    A[""Start main()""] --> B{"Config::new()"}
    B -- "Err(err)" --> C[""eprintln('Problem parsing arguments: {}', err)""]
    C --> D[""process::exit(1)""]
    B -- "Ok(config)" --> E{"rbasefind::run(config)"}
    E -- "Err(e)" --> F[""eprintln('Application error: {}', e)""]
    F --> G[""process::exit(1)""]
    E -- "Ok(())" --> H[""Normal Exit""]

    sub:CodeEntities["Code Entity Mapping"]
    style sub:CodeEntities fill:none,stroke:none
    sub:CodeEntities --- I[""src/main.rs:10 (fn main)""]
    sub:CodeEntities --- J[""src/main.rs:11 (Config::new)""]
    sub:CodeEntities --- K[""src/main.rs:16 (rbasefind::run)""]
    sub:CodeEntities --- L[""src/main.rs:13,18 (process::exit)""]
```
*Sources: [src/main.rs:10-20]()*

---

## Detailed Component Breakdown

### `fn main()`
The standard entrypoint for the Rust binary crate `[src/main.rs:10-20]()`. It performs no argument parsing or business logic directly, delegating all responsibilities to the `rbasefind` library crate.

### Fail-Fast Error Handling
1. **Argument Parsing Stage**: `Config::new()` is called to parse command-line arguments `[src/main.rs:11-14]()`. If validation fails (e.g., missing required input file or invalid option formats), an error message is written to `stderr` and the process exits with code `1`.
2. **Runtime Execution Stage**: `rbasefind::run(config)` is invoked with the validated configuration `[src/main.rs:16-19]()`. Any runtime errors encountered during file IO, parsing, or scanning are caught, printed to `stderr`, and also result in a process exit code of `1`.

---

## Component-to-Code Mapping

| System Concept | Code Symbol | File Path & Line Range |
| :--- | :--- | :--- |
| Binary Entrypoint | `fn main` | `[src/main.rs:10-20]()` |
| Configuration Constructor | `Config::new` | `[src/main.rs:11-14]()` |
| Library Execution Driver | `rbasefind::run` | `[src/main.rs:16-19]()` |
| Process Termination | `process::exit` | `[src/main.rs:13-18]()` |

*Sources: [src/main.rs:1-21]*

---

# Page: Configuration & Argument Parsing

# Configuration & Argument Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope
This document details the configuration management and command-line argument parsing implementation in `rbasefind`. It covers the layout of the `Config` struct, the integration with the `clap` crate for parsing arguments, and the validation routines applied to user inputs—specifically enforcing power-of-two requirements on scan offsets and resolving thread defaults through the `num_cpus` library.

Sources: [src/lib.rs:24-97]()

---

## The `Config` Data Structure
The runtime behavior and scanning parameters of `rbasefind` are governed by the `Config` struct defined in `src/lib.rs`. It encapsulates all flags and options accepted from the command line.

```rust
pub struct Config {
    big_endian: bool,
    filename: String,
    min_str_len: usize,
    max_matches: usize,
    offset: u32,
    progress: bool,
    threads: usize,
}
```

- `big_endian`: Determines whether 32-bit pointers are read as big-endian or little-endian.
- `filename`: Path to the input flat binary file.
- `min_str_len`: Minimum length for ASCII string extraction via regex.
- `max_matches`: Limit on the number of matching candidate base addresses displayed in the output.
- `offset`: Step size (stride) through the address space, enforced to be a power of two.
- `progress`: Flag indicating whether to render progress bars during execution.
- `threads`: Number of worker threads allocated for the parallel scan.

Sources: [src/lib.rs:24-32]()

---

## Argument Parsing and CLI Setup via `clap`
Command-line parsing is implemented inside `Config::new()`. It constructs a `clap::App` instance configured with version metadata, author details, usage descriptions, and specific flags/options (`-b`, `-m`, `-n`, `-p`, `-o`, `-t`, and `<INPUT>`).

```
+-------------------------------------------------------+
|                Natural Language Space                 |
|   "Interpret as big-endian", "Minimum string length"  |
+---------------------------+---------------------------+
                            | maps to
                            v
+---------------------------+---------------------------+
|                   Code Entity Space                   |
|  clap::App::args_from_usage() in src/lib.rs:43-51     |
|  Config struct instantiation in src/lib.rs:54-94      |
+-------------------------------------------------------+
```

*Figure 1: Bridging Natural Language CLI specifications to the `Config` struct representation.*

Sources: [src/lib.rs:35-52](), [src/lib.rs:54-94]()

---

## Validation Logic
Before returning a valid `Config` instance, `Config::new()` validates numeric parameters, string formats, and concurrency limits.

### Offset Validation
The `-o` / `--offset` option undergoes strict formatting and bitwise checks:
1. The string must be longer than 2 characters [src/lib.rs:67-69]().
2. The string must start with the `0x` hexadecimal prefix [src/lib.rs:70-72]().
3. The remaining characters are parsed as a base-16 `u32` value [src/lib.rs:73-76]().
4. The parsed value must have exactly one bit set (`offset_num.count_ones() == 1`), ensuring it is a non-zero power of two [src/lib.rs:77-80]().

### Thread Count and CPU Detection
The `-t` / `--threads` option defaults to `0` if omitted. If the parsed thread value is `0`, `rbasefind` queries the system via `num_cpus::get()` to determine the available core count, aligning worker allocation with hardware capabilities [src/lib.rs:84-93]().

```
+-------------------------------------------------------------+
|                     Validation Pipeline                     |
|           Config::new() validation in src/lib.rs            |
+------------------------------+------------------------------+
                               |
       +-----------------------+-----------------------+
       v                                               v
+-------------------------------+             +-------------------------------+
|       Offset Check            |             |        Thread Check           |
| u32::from_str_radix()         |             | num_cpus::get() if v == 0     |
| count_ones() == 1             |             | src/lib.rs:84-93              |
| src/lib.rs:65-82              |             |                               |
+-------------------------------+             +-------------------------------+
```

*Figure 2: Data flow and validation branches during configuration parsing.*

Sources: [src/lib.rs:65-93]()

---

# Page: Feature Extraction: Strings and Pointers

# Feature Extraction: Strings and Pointers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This page documents the feature extraction phase of `rbasefind`, which converts a raw flat 32-bit binary buffer into searchable sets of string offsets and 32-bit pointer words. Specifically, it covers the implementation of ASCII string extraction via regular expressions (`get_strings`) and endianness-aware integer parsing (`get_pointers`), both storing their results in Fast Fowler-Noll-Vo hash sets (`FnvHashSet`).

Sources: `[src/lib.rs:141-168]()`

---

## 1. ASCII String Extraction (`get_strings`)

The `get_strings` function scans the input binary byte slice to locate null-terminated ASCII string sequences that meet or exceed a minimum length configuration threshold (`min_str_len`) [src/lib.rs:27](), `[src/lib.rs:141-150]()`. 

### Implementation Details

1. **Regular Expression Generation**: A regex pattern is dynamically constructed using `config.min_str_len`. The pattern matches printable ASCII characters (ranging from space `[ ]` to tilde `[~]`, plus tab `\t`, carriage return `\r`, and newline `\n`) repeated at least `min_str_len` times, immediately followed by a null byte (`\x00`) [src/lib.rs:144]().
2. **Byte-Level Matching**: It compiles the pattern using `regex::bytes::Regex` [src/lib.rs:12]() and iterates over matches in the input buffer `&buffer[..]` [src/lib.rs:145]().
3. **Offset Collection**: For each matched string, the starting byte index (`mat.start()`) is cast to a `u32` and inserted into an `FnvHashSet<u32>` named `strings` [src/lib.rs:142-146](). Using `FnvHashSet` ensures fast $O(1)$ insertions and prevents duplicate offset entries.

```mermaid
graph TD
    A["Config Struct"] -->|"Config.min_str_len"| B["get_strings"]
    C["Input Buffer &[u8]"] --> B
    B -->|"regex::bytes::Regex"| D["Match Iterator"]
    D -->|"mat.start() as u32"| E["FnvHashSet<u32> strings"]

    sub5["Code Entity Space"]
    class B,E get_strings;
```
*Figure 1: Natural language to code entity mapping for ASCII string extraction.*

Sources: `[src/lib.rs:12]`, `[src/lib.rs:27]`, `[src/lib.rs:141-150]()`

---

## 2. Pointer Extraction (`get_pointers`)

The `get_pointers` function parses every 32-bit aligned or unaligned word within the binary buffer and inserts them into a hash set to facilitate candidate scoring during the brute-force scan phase [src/lib.rs:152-168]().

### Implementation Details

1. **Cursor Initialization**: A `std::io::Cursor` is wrapped around the binary buffer (`&buffer`) to allow sequential reading [src/lib.rs:154]().
2. **Endianness Handling**: Depending on `config.big_endian`, the reader uses either `BigEndian` or `LittleEndian` byte order rules via the `byteorder` crate's `ReadBytesExt::read_u32` trait method [src/lib.rs:8](), `[src/lib.rs:25]`, `[src/lib.rs:156-160]()`.
3. **Iteration and Insertion**: The function loops over the entire buffer until EOF is reached (`Err`), inserting each successfully parsed 32-bit unsigned integer (`u32`) into an `FnvHashSet<u32>` designated as `pointers` [src/lib.rs:155-165]().

```mermaid
graph TD
    A["Config Struct"] -->|"Config.big_endian"| B["get_pointers"]
    C["Input Buffer &[u8]"] -->|"std::io::Cursor"| B
    B -->|"read_u32::<BigEndian> or LittleEndian"| D["u32 Value Result"]
    D -->|"pointers.insert(v)"| E["FnvHashSet<u32> pointers"]

    sub6["Code Entity Space"]
    class B,E get_pointers;
```
*Figure 2: Data flow and code entity interactions during 32-bit pointer extraction.*

Sources: `[src/lib.rs:8]`, `[src/lib.rs:25]`, `[src/lib.rs:152-168]()`

---

# Page: Parallel Scanning Engine

# Parallel Scanning Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)

</details>



This section details the parallel scanning engine of `rbasefind`, which is responsible for partitioning the 32-bit address space across multiple worker threads, performing candidate base address matching via set intersection, aggregating top-scoring candidates using a binary heap, and coordinating multi-threaded progress reporting using the `pbr` crate.

Sources: [`src/lib.rs:100-193`]()

---

## Address Space Partitioning (`Interval::get_range`)

The 32-bit address space (`0x00000000` to `0xFFFFFFFF`) is divided evenly among the requested worker threads. The `Interval` struct defines the boundary for a single thread's scan range.

```rust
pub struct Interval {
    start_addr: u32,
    end_addr: u32,
}
```
Sources: [`src/lib.rs:100-103`]()

The `Interval::get_range` function calculates the chunk of address space assigned to a specific worker index based on total thread count and alignment offset requirements:

```rust
    fn get_range(
        index: usize,
        max_threads: usize,
        offset: u32,
    ) -> Result<Interval, Box<dyn Error + Send + Sync>>
```
Sources: [`src/lib.rs:105-110`]()

### Partitioning Algorithm Steps
1. **Validation**: Ensures `index < max_threads` and that `offset` is a valid power of two (`offset.count_ones() == 1`) [src/lib.rs:111-117]().
2. **Chunk Sizing**: Computes raw chunk boundaries using 64-bit arithmetic to prevent overflow when scaling over `u32::max_value()` [src/lib.rs:119-122]().
3. **Alignment Masking**: Applies a bitwise mask (`& !(u64::from(offset) - 1)`) to both `start_addr` and `end_addr` to align addresses to the requested power-of-two stride [src/lib.rs:125-130]().
4. **Clamping**: Caps `end_addr` at `u32::max_value()` [src/lib.rs:126-128]().

### Diagram: Address Partitioning Flow (`Interval::get_range`)

```mermaid
graph TD
    A["Config::new"] -->| "threads, offset" | B["Interval::get_range"]
    B --> C["Check index < max_threads"]
    C --> D["Check offset.count_ones() == 1"]
    D --> E["Compute Raw u64 Chunk Bounds"]
    E --> F["Apply Alignment Mask: start_addr &= !(offset - 1)"]
    F --> G["Clamp end_addr to u32::max_value()"]
    G --> H["Return Interval struct"]

    style B fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
Sources: [`src/lib.rs:105-139`]()

---

## Worker Thread Execution & Matching (`find_matches`)

Once intervals are established, worker threads execute `find_matches` to evaluate candidate base addresses within their assigned range.

```rust
fn find_matches(
    config: &Config,
    strings: &FnvHashSet<u32>,
    pointers: &FnvHashSet<u32>,
    scan_interval: usize,
    mut pb: pbr::ProgressBar<pbr::Pipe>,
) -> Result<BinaryHeap<(usize, u32)>, Box<dyn Error + Send + Sync>>
```
Sources: [`src/lib.rs:170-176`]()

### Matching Logic
1. **Interval Initialization**: Retrieves the thread's assigned `Interval` via `Interval::get_range` [src/lib.rs:177]().
2. **Progress Setup**: Configures the `pbr::ProgressBar` total count based on the number of steps (`(end_addr - start_addr) / offset`) [src/lib.rs:180]().
3. **Candidate Evaluation Loop**: For each `current_addr` from `start_addr` to `end_addr`:
   - Offsets every known string address in `strings` by `current_addr` to generate a temporary set of relocated string pointers (`news`) [src/lib.rs:182-188]().
   - Computes the set intersection between relocated strings (`news`) and extracted file pointers (`pointers`) [src/lib.rs:189]().
   - If the intersection is non-empty, pushes a tuple of `(intersection.len(), current_addr)` onto a `BinaryHeap` [src/lib.rs:190-192]().

### Diagram: Worker Scan Pipeline (`find_matches`)

```mermaid
graph TD
    A["find_matches"] --> B["Interval::get_range"]
    B --> C["Initialize BinaryHeap<(usize, u32)>"]
    C --> D["Loop: current_addr <= interval.end_addr"]
    D --> E["Offset strings by current_addr -> news"]
    E --> F["Compute intersection: news.intersection(pointers)"]
    F --> G{"intersection.is_empty()?"}
    G -- "No" --> H["heap.push((intersection.len(), current_addr))"]
    G -- "Yes" --> I["Advance current_addr by config.offset"]
    H --> I
    I --> D
    D -- "Done" --> J["Return BinaryHeap"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
Sources: [`src/lib.rs:170-193`]()

---

## BinaryHeap Aggregation and Scoring

Scores are stored in a standard library `BinaryHeap` holding `(usize, u32)` tuples, where the first element is the intersection score (number of matched pointer-string pairs) and the second element is the candidate base address [src/lib.rs:179](). Because Rust's `BinaryHeap` is a max-heap ordered by the first tuple element, highest-scoring candidate base addresses naturally bubble to the top for quick extraction and display.

Sources: [`src/lib.rs:13-179`]()

---

profile progress reporting relies on the `pbr` crate's `MultiBar` and `ProgressBar` abstractions [src/lib.rs:5-11](). When progress is enabled (`config.progress`), individual progress bars are spawned for each worker thread and updated incrementally during the address scanning loop inside `find_matches` [src/lib.rs:175-180]().

Sources: [`src/lib.rs:5-11](), [`src/lib.rs:170-180`]()

---

# Page: Project Infrastructure

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



## Purpose and Scope

This page provides a high-level overview of the project infrastructure for `rbasefind`, encompassing the build system configuration, third-party dependency management, repository hygiene, and licensing. `rbasefind` is built as a standard Rust crate managed via Cargo [Cargo.toml:1-12](). 

As a parent page, this document outlines the macro-level structure of the project setup and links to detailed child pages for specific sub-topics:
- For dependency specifications and cargo configuration, see [Cargo Manifest & Dependencies](#3.1).
- For version control rules, backups, and licensing terms, see [Repository Hygiene & License](#3.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        BuildSystem["Build System & Cargo"]
        Dependencies["External Crates"]
        Hygiene["Repo Hygiene & Git"]
        License["MIT License"]
    end

    subgraph "Code Entity Space"
        CargoToml["Cargo.toml:1-13"]
        ByteorderDep["byteorder:1-3.4"]
        ClapDep["clap:2.33.3"]
        FnvDep["fnv:1.0.7"]
        NumCpusDep["num_cpus:1.13.0"]
        RegexDep["regex:1.3.9"]
        PbrDep["pbr:1.0.3"]
    end

    BuildSystem --> CargoToml
    Dependencies --> ByteorderDep
    Dependencies --> ClapDep
    Dependencies --> FnvDep
    Dependencies --> NumCpusDep
    Dependencies --> RegexDep
    Dependencies --> PbrDep
```
*Figure 1: Mapping project infrastructure concepts to `Cargo.toml` declarations.*

Sources: [Cargo.toml:1-12]()

---

## Cargo Manifest & Dependencies

The project's build configuration and dependency graph are defined in `Cargo.toml` [Cargo.toml:1-12](). `rbasefind` relies on a curated set of external crates to handle command-line argument parsing, regular expression matching, progress reporting, CPU core detection, high-performance hashing, and endian-aware binary reading.

For detailed analysis of package metadata, version constraints, and the specific roles of `clap`, `regex`, `pbr`, `num_cpus`, `fnv`, and `byteorder`, see [Cargo Manifest & Dependencies](#3.1).

Sources: [Cargo.toml:1-12]()

---

## Repository Hygiene & License

Maintaining a clean repository state and establishing clear legal terms are critical components of `rbasefind`'s project infrastructure. The repository utilizes exclusion rules for build artifacts and temporary tool outputs, alongside the standard MIT license governing code distribution and usage.

For detailed coverage of exclusion patterns (such as `target/` directories and `rustfmt` backups) and the full text/terms of the MIT license, see [Repository Hygiene & License](#3.2).

---

# Page: Cargo Manifest & Dependencies

# Cargo Manifest & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



### Purpose and Scope
This page documents the package metadata, build configuration, and third-party crate dependencies specified in the project's manifest file (`Cargo.toml`). It details the role of each external library (`byteorder`, `clap`, `fnv`, `num_cpus`, `regex`, and `pbr`) within the architectural pipeline of `rbasefind`.

---

## Package Metadata

The `[package]` section of the manifest establishes the identity and versioning attributes for the crate [Cargo.toml:1-4](). 

* **Name**: `rbasefind` — A multithreaded command-line tool designed to calculate the base load address of flat 32-bit binary files [Cargo.toml:2-2]().
* **Version**: `0.1.3` — Conforms to Semantic Versioning, indicating a stable early-stage release [Cargo.toml:3-3]().
* **Authors**: Maintained by `github.scott@gmail.com` [Cargo.toml:4-4]().

Sources: [Cargo.toml:1-4]()

---

## External Dependencies

The `[dependencies]` table declares the external crates required for parsing inputs, executing parallel scans, and managing performance-critical data structures [Cargo.toml:6-12]().

```
+-------------------------------------------------------------+
|                     rbasefind Crate                         |
+-------------------------------------------------------------+
       |                  |                |            |
       v                  v                v            v
  [clap:2.33.3]     [regex:1.3.9]   [byteorder:1.3.4] [fnv:1.0.7]
  (CLI Parsing)    (String Extract) (Endian Reading) (Fast Hash)
       |                  |                |            |
       +------------------+--------+-------+------------+
                                   |
                                   v
                             [num_cpus:1.13.0] & [pbr:1.0.3]
                             (Parallel Scans & Progress)
```

### Dependency Breakdown

* **`byteorder` (v1.3.4)** [Cargo.toml:7-7]()
  * **Role**: Provides convenience methods for reading integers in big-endian or little-endian byte orders from binary streams. Essential during pointer extraction to correctly interpret 32-bit words regardless of target architecture endianness.
* **`clap` (v2.33.3)** [Cargo.toml:8-8]()
  * **Role**: Handles command-line option parsing, argument validation, and help text generation. Drives the definition of flags such as `-b`, `-p`, `-n`, `-m`, `-o`, and `-t`.
* **`fnv` (v1.0.7)** [Cargo.toml:9-9]()
  * **Role**: Implements Fowler–Noll–Vo hash algorithms. `rbasefind` utilizes `FnvHashSet` to store and intersect string offsets and pointer values with minimal hashing overhead.
* **`num_cpus` (v1.13.0)** [Cargo.toml:10-10]()
  * **Role**: Queries the host system to determine the number of available logical CPU cores. Used to establish default worker thread counts when the `-t` CLI flag is omitted.
* **`regex` (v1.3.9)** [Cargo.toml:11-11]()
  * **Role**: Supplies regular expression compilation and matching engines. Utilized to scan binary buffers for sequences of printable ASCII characters meeting minimum length criteria.
* **`pbr` (v1.0.7)** [Cargo.toml:12-12]()
  * **Role**: Parallel Bar library providing terminal progress bars. Used to render and update concurrent progress indicators (`MultiBar`) across multiple worker threads during binary interval scanning.

Sources: [Cargo.toml:6-12]()

---

## Dependency Integration Architecture

The following diagram maps high-level engine subsystems to their corresponding third-party dependencies as declared in the manifest:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CLI Configuration"]
        B["String Extraction"]
        C["Binary Endianness Reader"]
        D["Fast Set Intersections"]
        E["Thread Pool Sizing"]
        F["Terminal Progress Bars"]
    end

    subgraph "Code Entity Space"
        A -->|"Uses"| CLAP["clap = 2.33.3"]
        B -->|"Uses"| REGEX["regex = 1.3.9"]
        C -->|"Uses"| BYTEORDER["byteorder = 1.3.4"]
        D -->|"Uses"| FNV["fnv = 1.0.7"]
        E -->|"Uses"| NUMCPUS["num_cpus = 1.13.0"]
        F -->|"Uses"| PBR["pbr = 1.0.3"]
    end

    style CLAP fill:none,stroke:#000,stroke-width:2px
    style REGEX fill:none,stroke:#000,stroke-width:2px
    style BYTEORDER fill:none,stroke:#000,stroke-width:2px
    style FNV fill:none,stroke:#000,stroke-width:2px
    style NUMCPUS fill:none,stroke:#000,stroke-width:2px
    style PBR fill:none,stroke:#000,stroke-width:2px
```

Sources: [Cargo.toml:6-12]()

---

# Page: Repository Hygiene & License

# Repository Hygiene & License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



The purpose and scope of this page is to detail the repository hygiene policies enforced by `.gitignore` rules and the legal licensing terms established by the MIT License for the `rbasefind` codebase.

---

## 1. Repository Hygiene & Git Exclusions

The `.gitignore` file defines which build artifacts, dependency tracking files, and temporary compiler or tool outputs are excluded from version control tracking in the `rbasefind` repository. 

The exclusion rules target three primary categories of files:
1. **Build Artifacts (`/target/`)**: Excludes the local Cargo build and compilation output directory, preventing intermediate object files, incremental compilation data, and binary executables from being committed [/.gitignore:1-3]().
2. **Dependency Lockfile (`Cargo.lock`)**: Excludes the dependency lockfile [/.gitignore:5-7](). Although standard practice for executable binaries often involves tracking `Cargo.lock`, this repository explicitly ignores it, leaving dependency resolution up to Cargo's manifest definitions.
3. **Formatter Backups (`**/*.rs.bk`)**: Excludes temporary backup files generated automatically during code formatting operations via `rustfmt` [/.gitignore:9-10]().

```mermaid
graph TD
    GitRepo["Git Repository"] --> IgnoreFile[".gitignore"]
    IgnoreFile --> TargetDir["/target/ Build Artifacts"]
    IgnoreFile --> LockFile["Cargo.lock Exclusions"]
    IgnoreFile --> RustfmtBackups["**/*.rs.bk Formatting Backups"]
```

Sources: [/.gitignore:1-10]()

---

## 2. Licensing Terms

`rbasefind` is distributed under the terms of the MIT License [./LICENSE:1-2](). The license grants explicit permissions to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, subject to the inclusion of the original copyright notice and permission notice [./LICENSE:5-13]().

The software is provided "AS IS", without warranty of any kind, express or implied, disclaiming merchantability, fitness for a particular purpose, and noninfringement [./LICENSE:15-21](). The copyright is held by Scott Gayou (2017) [./LICENSE:3-3]().

```mermaid
graph TD
    Project["rbasefind Project"] --> LicenseFile["LICENSE"]
    LicenseFile --> MitTerms["MIT License Terms"]
    MitTerms --> Permission["Usage & Modification Rights"]
    MitTerms --> Attribution["Copyright & Notice Requirements"]
    MitTerms --> Disclaimer["AS-IS Warranty Disclaimer"]
```

Sources: [./LICENSE:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope
This page defines the domain terms and core data structures used across the `rbasefind` codebase. It links high-level reverse-engineering concepts and configuration options to their concrete Rust implementations and struct definitions.

Sources: `[src/lib.rs:24-193]()`, `[README.md:1-82]()`

---

## Domain Terms

### Base Address
The virtual memory address where a binary image is loaded for execution. In `rbasefind`, the base address is unknown for flat binaries and is brute-forced by calculating the intersection between shifted string offsets and 32-bit pointer values.
- **Code Reference:** `[src/lib.rs:170-193]()`, `[README.md:5-7]()`

### Flat Binary
A raw binary image containing machine code and data without standard container headers (such as ELF, PE, or Mach-O). Because metadata is absent, heuristics must be used to determine memory layout.
- **Code Reference:** `[src/lib.rs:40-41]()`, `[README.md:5-5]()`

### Endianness
The byte ordering used when reading 32-bit words from the binary buffer. `rbasefind` supports both little-endian (default) and big-endian modes via `Config::big_endian` and the `byteorder` crate.
- **Code Reference:** `[src/lib.rs:25-25]`, `[src/lib.rs:45-45]`, `[src/lib.rs:156-160]()`

### Offset / Stride
The step size (`Config::offset`) used when iterating through candidate base addresses during the scan phase. Must be a power of two, defaulting to `0x1000` (4 KB pages).
- **Code Reference:** `[src/lib.rs:29-29]`, `[src/lib.rs:49-49]`, `[src/lib.rs:78-81]()`

### Intersection Score
The quantitative metric used to rank base address candidates. It represents the size of the set intersection between string offsets shifted by a candidate base address (`news`) and extracted 32-bit pointer values (`pointers`).
- **Code Reference:** `[src/lib.rs:189-192]`, `[README.md:5-5]()`

### Min String Length
The lower bound (`Config::min_str_len`) for ASCII string extraction. Strings shorter than this threshold are ignored by the regex scanner, reducing noise and search space size.
- **Code Reference:** `[src/lib.rs:27-27]`, `[src/lib.rs:46-46]`, `[src/lib.rs:144-144]()`

### Max Matches
The display limit (`Config::max_matches`) specifying the maximum number of top-scoring base address candidates to output upon completion.
- **Code Reference:** `[src/lib.rs:28-28]`, `[src/lib.rs:47-47]()`

Sources: `[src/lib.rs:24-193]()`, `[README.md:1-80]()`

---

## Code Entities and Structures

### Config
The central configuration struct populated via `clap` command-line argument parsing. It encapsulates runtime parameters including `big_endian`, `filename`, `min_str_len`, `max_matches`, `offset`, `progress`, and `threads`.
- **Code Reference:** `[src/lib.rs:24-98]()`

### Interval
A struct representing a partitioned sub-range of the 32-bit address space (`start_addr` to `end_addr`) assigned to a specific worker thread during parallel scanning.
- **Code Reference:** `[src/lib.rs:100-139]()`

### FnvHashSets
A type alias or instantiation using `fnv::FnvHashSet`, a faster non-cryptographic hash set used to store extracted string offsets (`get_strings`) and pointer values (`get_pointers`).
- **Code Reference:** `[src/lib.rs:10-10]`, `[src/lib.rs:142-142]`, `[src/lib.rs:153-153]()`

### MultiBar
A progress bar management struct imported from the `pbr` crate, used to coordinate concurrent progress output when the `--progress` flag is enabled.
- **Code Reference:** `[src/lib.rs:11-11]`, `[src/lib.rs:175-175]()`

Sources: `[src/lib.rs:10-98]`, `[src/lib.rs:100-175]()`

---

## Architectural Mapping Diagrams

### Diagram 1: Domain Concept to Code Entity Mapping
```mermaid
graph TD
    A["NaturalLanguage:BaseAddressCandidate"] --> B["CodeEntity:current_addr"]
    C["NaturalLanguage:AddressStride"] --> D["CodeEntity:Config.offset"]
    E["NaturalLanguage:AddressPartition"] --> F["CodeEntity:Interval::get_range"]
    G["NaturalLanguage:PointerSet"] --> H["CodeEntity:get_pointers"]
    I["NaturalLanguage:StringOffsetSet"] --> J["CodeEntity:get_strings"]
    K["NaturalLanguage:IntersectionScore"] --> L["CodeEntity:BinaryHeap"]
```
Sources: `[src/lib.rs:24-192]`, `[README.md:5-7]`

### Diagram 2: Configuration and Execution Pipeline Entities
```mermaid
graph TD
    CLI["CLIArguments"] -->|parsed_by| Config["Config struct src/lib.rs:24"]
    Config -->|drives| Strings["get_strings src/lib.rs:141"]
    Config -->|drives| Pointers["get_pointers src/lib.rs:152"]
    Config -->|partitions| Interval["Interval::get_range src/lib.rs:106"]
    Strings -->|iterated_in| FindMatches["find_matches src/lib.rs:170"]
    Pointers -->|intersected_with| FindMatches
    Interval -->|bounds| FindMatches
    FindMatches -->|ranked_in| Heap["BinaryHeap src/lib.rs:179"]
```
Sources: `[src/lib.rs:24-192]`, `[src/lib.rs:106-139]`