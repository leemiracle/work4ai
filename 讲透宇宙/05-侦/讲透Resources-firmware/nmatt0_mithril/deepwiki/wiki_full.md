# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.cpp](src/main.cpp)

</details>



## Purpose and Scope

`mithril` is a static analysis scanner designed for IoT firmware and software packages [`README.md:1-5`](). It analyzes the contents of raw firmware images or unpacked root filesystems (`rootfs`) without executing code or making network requests [`README.md:5-7`](). 

`mithril` acts as the semantic counterpart to [`moria`](https://github.com/nmatt0/moria), an extraction utility [`README.md:9-10`](). While `moria` identifies firmware formats and unpacks container structures into filesystems, `mithril` inspects those extracted contents for security-relevant findings [`README.md:9-10`]().

```
+----------------+      moria -e       +-------------------------+      mithril      +------------------------+
| Firmware Image | ------------------> | Unpacked Rootfs Directory | --------------> | Structured JSON/Human  |
+----------------+  [README.md:11-14]  +-------------------------+  [README.md:13]   | Report & SBOM Outputs  |
                                                                                     +------------------------+
```
Sources: [`README.md:1-16`](), [`src/main.cpp:3-6`]()

---

## Analysis Passes

The scanner executes six discrete analysis passes over target files and directories [``src/main.cpp:52-58`](). By default, omitting explicit pass flags causes `mithril` to run all available passes [`src/main.cpp:61`]().

1. **Secrets Detection (`--secrets`)**: Scans file contents for API keys, cloud credentials, tokens, and cryptographic keys using a deterministic confidence ladder [`README.md:22`].
2. **SBOM Generation (`--sbom`)**: Inventories software components, package manager databases, ELF banners, and versioned library filenames, emitting data in CycloneDX and SPDX formats [`README.md:20`].
3. **CVE Matching (`--cve`)**: Matches identified software components against a local, memory-mapped vulnerability index enriched with CISA KEV and EPSS data [`README.md:21`].
4. **License Identification (`--licenses`)**: Identifies open-source software licenses across file contents [`README.md:49-50`].
5. **Boot Security Analysis (`--boot`)**: Analyzes U-Boot environment variables, Device Trees (FDT/FIT), Android Verified Boot (`avb`), and UEFI Secure Boot stores [`README.md:51-52`].
6. **Public-Key Weakness Analysis (`--keys`)**: Parses public keys (DER/PEM, SSH authorized keys) and evaluates them against known-bad key corpora, ROCA vulnerabilities, and mathematical factoring techniques [`README.md:23`].

```
+-------------------------------------------------------------------------------------------------+
|                                    mithril Entry Point                                          |
|                                     [src/main.cpp:88]                                           |
+-------------------------------------------------------------------------------------------------+
                                                 |
         +---------------------------------------+---------------------------------------+
         |                       |               |               |               |       |
         v                       v               v               v               v       v
 +---------------+       +---------------+   +-------+       +-------+       +-------+ +-------+
 | SecretsPass   |       | SbomPass      |   | CvePass       | LicensePass   | Boot  | | Keys  |
 | [src/main.cpp:|       | [src/main.cpp:|   | [src/main.cpp:|       | [src/main.cpp:| | [src/ | | [src/ |
 | 127-128]      |       | 129-130]      |   | 131-132]      |       | 133-134]      | | 135]  | | 136]  |
 +---------------+       +---------------+   +-------+       +-------+       +-------+ +-------+
```
Sources: [`README.md:18-26`](), [`src/main.cpp:52-59`](), [`src/main.cpp:127-138`]()

---

## Child Pages and Documentation Structure

This wiki is organized into several child pages covering specific subsystems:

- **Getting Started and CLI Usage**: For details, see [Getting Started and CLI Usage](#1.1) (covers building with CMake or Nix, environment variables such as `MITHRIL_DB` and `NVD_API_KEY`, and CLI flags) [`README.md:27-75`]().
- **Architecture and Execution Flow**: For details, see [Architecture and Execution Flow](#1.2) (covers orchestration in `src/main.cpp`, tree traversal, multi-threading, and report generation) [`src/main.cpp:88-151`]().

Sources: [`README.md:27-75`](), [`src/main.cpp:88-151`]()

---

# Page: Getting Started and CLI Usage

# Getting Started and CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [flake.nix](flake.nix)
- [mithril.1](mithril.1)
- [package.nix](package.nix)
- [scripts/bootstrap.sh](scripts/bootstrap.sh)
- [src/main.cpp](src/main.cpp)

</details>



## Purpose and Scope
This page covers the build infrastructure, installation procedures, command-line interface (CLI) flags, environment variables, and manual page configuration for `mithril`. It details how the build system references the version single source of truth, how CMake and Nix build targets are structured, how command-line arguments are parsed in `src/main.cpp`, and how offline vulnerability mirror databases are configured via environment variables.

Sources: [CMakeLists.txt:1-10](), [src/main.cpp:1-6]()

---

## Build Systems and Compilation
`mithril` requires a C++20 compliant compiler (such as GCC 13+ or Clang 16+) and uses CMake as its primary build system [scripts/bootstrap.sh:1-2](). 

### Version Management
The project uses a single source of truth for its version string: the top-level `VERSION` file [CMakeLists.txt:2-4](). Both CMake and the Nix derivation read this file directly to set the project version and package metadata [CMakeLists.txt:4](), [package.nix:9-10]().

### CMake Build and Optional Sanitizers
The top-level `CMakeLists.txt` defaults to `Release` build mode, enforces C++20 standard compliance with extensions disabled (`CMAKE_CXX_EXTENSIONS OFF`), and adds compiler warnings `-Wall -Wextra -Wpedantic` [CMakeLists.txt:7-15](). Developers can enable AddressSanitizer and UndefinedBehaviorSanitizer for debug builds by passing `-DMT_SANITIZE=ON` [CMakeLists.txt:17-22]().

The primary compilation pipeline can be invoked manually or via the bootstrap helper script:
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```
Sources: [CMakeLists.txt:1-64](), [scripts/bootstrap.sh:1-8]()

```mermaid
graph TD
    A["VERSION"] -->|Read by| B["CMakeLists.txt"]
    A -->|Read by| C["package.nix"]
    B -->|Defines| D["target mithril src/main.cpp ..."]
    B -->|Defines| E["target mithril_unit tests/unit/unit_tests.cpp ..."]
    B -->|Defines| F["target mkosvindex tests/mkosvindex.cpp ..."]
    C -->|Builds via| G["nix build"]
    
    sub: "Build Space"
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Build System and Version Propagation Architecture*

Sources: [CMakeLists.txt:1-115](), [package.nix:1-12]()

---

## Installation and Packaging
Installation rules are defined via CMake's `GNUInstallDirs`, placing the compiled binary into the configured binary directory and optionally installing the man page [CMakeLists.txt:159-161]().

### Nix Integration
For declarative package management, `mithril` provides both a standard Nix derivation (`package.nix`) and a flake interface (`flake.nix`) [package.nix:1-30](), [flake.nix:1-56](). The package uses `cmake` and `ninja` as native build inputs and exports a default package and development shell [package.nix:13-16](), [flake.nix:33-51]().

Sources: [CMakeLists.txt:159-161](), [package.nix:1-30](), [flake.nix:1-56]()

---

## CLI Interface and Options
The command-line interface is implemented in `src/main.cpp` [src/main.cpp:1-88](). It processes options, configures analysis passes (`Passes`), and coordinates execution over a target file or unpacked firmware rootfs [src/main.cpp:88-151]().

### Entry Point and Argument Parsing
When executed with no arguments, `src/main.cpp` detects whether stdout is a TTY and checks the `NO_COLOR` environment variable to print help information [src/main.cpp:108-112](). 

The CLI maps flag arguments to execution flags:
- Pass selection flags (`--secrets`, `--sbom`, `--cve`, `--licenses`, `--boot`, `--keys`) enable individual analysis modules [src/main.cpp:127-138]().
- `-A` / `--all` enables every analysis pass simultaneously (`passes.all()`) [src/main.cpp:139-140]().
- `-j` / `--json` switches output emission from human-readable formatting to structured JSON [src/main.cpp:125-126]().
- Database maintenance flags (`--fetch-db`, `--update-db`) trigger offline mirror acquisition and indexing [src/main.cpp:144-147]().

```mermaid
graph TD
    CLI["argc/argv"] -->|Parsed in| Main["main() src/main.cpp"]
    Main -->|Check flags| PassesConfig["Passes struct"]
    PassesConfig -->|"--secrets"| PassSec["secrets = true"]
    PassesConfig -->|"--sbom"| PassSbom["sbom = true"]
    PassesConfig -->|"--cve"| PassCve["cve = true"]
    PassesConfig -->|"-A / --all"| PassAll["passes.all()"]
    Main -->|"--fetch-db / --update-db"| DBUpdate["cveupdate.cpp / osvindex.cpp"]
    Main -->|"-C / --outdir"| OutDir["outdir_cli"]

    sub: "Code Execution Mapping"
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: CLI Option Parsing and Pass Routing*

Sources: [src/main.cpp:88-151](), [mithril.1:60-156]()

---

## Environment Variables and Database Configuration
The CVE matching pass relies on a local memory-mapped vulnerability mirror index (`osvindex .mdb`) [mithril.1:157-173](). Location and runtime behaviors are governed by environment variables [mithril.1:185-212]().

| Environment Variable | Description | Default Location / Behavior |
|---|---|---|
| `MITHRIL_DB` | Overrides the local CVE mirror path | `~/.local/share/mithril` [mithril.1:187-189]() |
| `MITHRIL_DB_URL` | Base URL used by `--fetch-db` to download prebuilt mirrors | Upstream release storage [mithril.1:191-194]() |
| `NVD_API_KEY` | Optional API key to raise upstream rate limits during `--update-db` | Unauthenticated (slower rate limit) [mithril.1:196-200]() |
| `XDG_DATA_HOME` | Base directory for data files if `MITHRIL_DB` is unset | `$XDG_DATA_HOME/mithril` [mithril.1:201-207]() |
| `NO_COLOR` | Disables ANSI escape codes in `--help` output | Enabled on TTY by default [mithril.1:209-212]() |

Sources: [mithril.1:157-212]()

---

## Man Page Documentation
The manual page `mithril.1` provides complete reference documentation for user commands, exit codes, and operational examples [mithril.1:1-239](). It is installed automatically via CMake if present [CMakeLists.txt:161]().

Exit statuses returned by the binary include:
- `0`: Successful analysis or database operation [mithril.1:174-177]().
- `1`: Runtime error (e.g., unreadable target or missing CVE database for `--cve`) [mithril.1:178-182]().
- `2`: CLI usage error (unknown option or missing argument) [mithril.1:183-184]().

Sources: [mithril.1:1-239](), [CMakeLists.txt:159-161]()

---

# Page: Architecture and Execution Flow

# Architecture and Experiment Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.cpp](src/main.cpp)
- [src/report.hpp](src/report.hpp)
- [src/walk.cpp](src/walk.cpp)
- [tests/run.sh](tests/run.sh)

</details>



## Purpose and Scope
This page details the execution lifecycle of `mithril`, tracing control flow from the command-line interface entry point in `src/main.cpp` through concurrent directory tree walking in `src/walk.cpp`, single-file scanning primitives, and final report aggregation (`src/report.hpp`). 

---

## 1. CLI Entry Point and Configuration (`main.cpp`)

The executable begins in `main()`, which records the start time using `std::chrono::steady_clock::now()` and parses command-line options [src/main.cpp:88-112()]. 

Options are mapped into a `Passes` configuration struct [src/report.hpp:22-31()] which controls which analytical passes are activated during the scan. If no specific pass is requested, `-A` / `--all` defaults to running every analysis pass [src/main.cpp:139-140()].

```mermaid
graph TD
    A["main"] --> B["parse_arguments"]
    B --> C["Passes Struct"]
    B --> D["Global Flags & Outdir"]
    C --> E["scan_path"]
    D --> E
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: CLI Option Parsing and Pass Configuration Routing*

### Key CLI Control Flags
| Flag / Option | Target Variable / Struct Field | Description |
| :--- | :--- | :--- |
| `--secrets` | `Passes::secrets` [src/report.hpp:23()] | Enables credential and secret detection [src/main.cpp:127-128()]. |
| `--sbom` | `Passes::sbom` [src/report.hpp:24()] | Enables component inventory and version scanning [src/main.cpp:129-130()]. |
| `--cve` | `Passes::cve` [src/report.hpp:25()] | Enables vulnerability matching against OSV/NVD indexes [src/main.cpp:131-132()]. |
| `--licenses` | `Passes::licenses` [src/report.hpp:26()] | Enables open-source license identification [src/main.cpp:133-134()]. |
| `--boot` | `Passes::boot` [src/report.hpp:27()] | Enables boot-security intelligence (U-Boot, DTB, FIT) [src/main.cpp:135-136()]. |
| `--keys` | `Passes::keys` [src/report.hpp:28()] | Enables public-key weakness analysis [src/main.cpp:137-138()]. |
| `-A, --all` | `Passes::all()` [src/report.hpp:30()] | Activates all analysis passes simultaneously [src/main.cpp:139-140()]. |
| `--threads <N>` | `unsigned threads` [src/main.cpp:94()] | Sets worker thread count for file traversal (0 = auto) [src/main.cpp:72(), 94()]. |

Sources: `src/main.cpp:88-151()`, `src/report.hpp:22-31()`

---

## 2. Concurrent Tree Walking (`scan_path`)

Once arguments are validated, `main()` invokes `scan_path()`, which handles traversal of single files or directory trees [src/report.hpp:89-91()]. 

The walker enforces determinism: files are sorted alphabetically by path before processing, and worker threads feed into a synchronized collection queue so that output findings remain deterministic regardless of thread completion order [src/report.hpp:85-86()].

Sources: `src/report.hpp:89-91()`, `src/walk.cpp`

---

## 3. Single-File Analysis Pipeline (`scan_one`)

Inside the tree walker, worker threads process individual regular files using `scan_one()` [src/walk.cpp:77-155()]. Special files and symlinks are ignored [src/report.hpp:84-85()]. 

```mermaid
graph TD
    A["scan_one"] --> B["fs::relative path computation"]
    B --> C["Engine::scan_paths"]
    C --> D["FileMap::open"]
    D --> E["Reader(fm.span())"]
    E --> F["Engine::scan_content"]
    E --> G["scan_credstores / scan_der_private_keys"]
    E --> H["scan_sbom / scan_binver / scan_langmanifest"]
    E --> I["extract_kconfig / infer_from_kconfig_text"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Single File Execution Pipeline (`scan_one` Data Flow)*

### Execution Steps within `scan_one`
1. **Path Rules Execution**: Evaluates path-based regex rules via `engine->scan_paths()` before touching file contents [src/walk.cpp:85()].
2. **Memory Mapping (`FileMap`)**: Opens the target file via `FileMap::open()`. If mapping fails, the error is captured in `FileHits::error` [src/walk.cpp:87-92()].
3. **Safe Reader Initialization**: Instantiates a bounds-checked `Reader` over the file span (`fm.span()`) [src/walk.cpp:97()].
4. **Content & Cryptographic Scanning**: Executes Aho-Corasick automaton rules (`engine->scan_content`), credential store checks (`scan_credstores`), and raw DER private key scans (`scan_der_private_keys`) [src/walk.cpp:98-108()].
5. **SBOM & Component Harvesting**: Extracts package databases (`scan_sbom`, `scan_rpm`), binary versions (`scan_binver`), language manifests (`scan_langmanifest`), and kernel banners (`scan_kernel_version`) [src/walk.cpp:110-129()].
6. **Kernel Config Recovery**: Checks for embedded or on-disk kernel `.config` files (`extract_kconfig`, `looks_like_kconfig`) to populate kernel configuration views (`KernelConfigView`) [src/walk.cpp:130-154()].

Sources: `src/walk.cpp:77-155()`

---

## 4. Report Assembly and Post-Processing

After all worker threads complete file traversals, `scan_path()` aggregates per-file `FileHits` records into a unified `Report` structure [src/report.hpp:39-81()]. 

Post-processing routines execute global checks that require cross-file visibility—such as the batch-GCD RSA shared-prime factorization pass operating across all collected `rsa_moduli` [src/report.hpp:70-77()]. Finally, the resulting `Report` is formatted and emitted either as human-readable terminal output or as JSON structures via `-C` / `--outdir` options [src/main.cpp:70()].

Sources: `src/report.hpp:39-81()`, `src/main.cpp:70()`

---

# Page: Scanning Core

# Scanning Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/engine.cpp](src/engine.cpp)
- [src/reader.hpp](src/reader.hpp)

</details>



## Purpose and Scope

The Scanning Core provides the foundational primitives and utilities utilized by all analysis passes within `mithril`. At its core, the architecture enforces strict bounds-checked memory access, fast multi-pattern matching via Aho-Corasick automata, and robust text and path evaluation rules. 

Because this is a parent page, it offers a high-level architectural overview of these primitives and how they interact. For deep technical details, implementation specifics, and data structures, please refer to the dedicated child pages:
- [Engine, Reader and Aho-Corasick Matching](#2.1)
- [Rules: Built-in and User-Defined](#2.2)
- [Utility Libraries](#2.3)

---

## Architectural Overview of Scanning Primitives

The scanning subsystem bridges raw byte streams (such as firmware images or extracted filesystem archives) with declarative vulnerability and secret rules. The primary driver of this process is the `Engine` class, which coordinates content analysis, decoding passes (like base64 or UTF-16LE), and path-based evaluations.

All access to underlying byte buffers is routed exclusively through the `Reader` class [src/reader.hpp:1-7]/[src/reader.hpp:41-76] to eliminate out-of-bounds access vulnerabilities when processing untrusted firmware binaries.

Diagram: Scanning Core Component Relationship
```mermaid
graph TD
    Data["Raw Firmware / File Buffer"] --> ReaderObj["ft::Reader [src/reader.hpp:41-76]"]
    ReaderObj --> EngineObj["ft::Engine [src/engine.cpp:69-79]"]
    EngineObj --> AC["Aho-Corasick Automaton ac_ [src/engine.cpp:71-78]"]
    EngineObj --> Rules["ContentRule / PathRule"]
    EngineObj --> Findings["std::vector<Finding> [src/engine.cpp:81-112]"]
    
    subclass EngineObj code_entity;
    subclass ReaderObj code_entity;
```
Sources: [src/reader.hpp:41-76](), [src/engine.cpp:69-112]()

---

## Sub-Topics and Child Pages

### 2.1. Engine, Reader and Aho-Corasick Matching

The scanning engine implements content and path rules using an optimized multi-pattern search strategy. Before executing regex or heavy string matching, the `Engine` samples blocks of data using a text-ish heuristic (`block_textish`) [src/engine.cpp:54-65] to bypass binary-heavy regions or encrypted blocks. 

Key architectural components covered in detail in the child page include:
- **`ft::Reader`**: A bounds-checked buffer reader ensuring safe parsing with `std::optional` return values [src/reader.hpp:1-78].
- **`ft::Engine`**: Manages `ContentRule` and `PathRule` sets, running raw scans, base64 decode-then-scan passes, and UTF-16LE collapse-then-scan passes [src/engine.cpp:69-183].
- **Aho-Corasick Automaton (`ac_`)**: Fast multi-string matching for rule anchors [src/engine.cpp:71-78].
- **Entropy Helpers**: Calculates Shannon entropy to reduce false positives on high-entropy random byte sequences [src/engine.cpp:89].

For details, see [Engine, Reader and Aho-Corasick Matching](#2.1).

Diagram: Content Scanning and Decoding Pipeline
```mermaid
graph TD
    ScanStart["Engine::scan_content [src/engine.cpp:114]"] --> CheckBlock["block_textish [src/engine.cpp:54]"]
    CheckBlock -->|Text-ish Block| RawScan["1. Raw scan_rules [src/engine.cpp:134]"]
    CheckBlock -->|Text-ish Block| B64Scan["2. Base64 Decode-then-scan [src/engine.cpp:137]"]
    CheckBlock -->|Text-ish Block| UTF16Scan["3. UTF-16LE Collapse-then-scan [src/engine.cpp:153]"]
    RawScan --> Dedup["Deduplicate Findings [src/engine.cpp:173]"]
    B64Scan --> Dedup
    UTF16Scan --> Dedup
```
Sources: [src/engine.cpp:54-183]()

### 2.2. Rules: Built-in and User-Defined

Mithril separates its detection logic from the scanning execution engine via declarative rules. Rules specify anchors, regex validation patterns, confidence tiers, and minimum entropy thresholds.

The child page covers:
- **Rule Model**: Structure of `ContentRule` and `PathRule`.
- **Built-in Secret Rules**: Pre-compiled signatures for API keys, private keys, passwords, and tokens.
- **User Rule JSON Loading**: Mechanism for loading custom scanning rules dynamically from user-supplied configuration files.

For details, see [Rules: Built-in and User-Defined](#2.2).

### 2.3. Utility Libraries

A collection of lightweight, dependency-free utility headers supports the scanning core and analysis passes. 

The child page covers:
- **JSON Parser/Emitter**: Lightweight structured data serialization.
- **String and I/O Utilities (`strutil`, `io_util`)**: Text manipulation and stream handling helpers.
- **Cryptographic Hash Functions**: CRC32 and SHA256 implementations.
- **Compression**: DEFLATE inflation helpers (`inflate`).
- **BigInt Bignum**: Arbitrary-precision integer arithmetic for cryptographic public-key analysis passes.

For details, see [Utility Libraries](#2.3).

---

# Page: Engine, Reader and Aho-Corasick Matching

# Engine, Reader and Aho-Corasick Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ahocorasick.cpp](src/ahocorasick.cpp)
- [src/engine.cpp](src/engine.cpp)
- [src/entropy.hpp](src/entropy.hpp)
- [src/file_map.hpp](src/file_map.hpp)
- [src/reader.hpp](src/reader.hpp)

</details>



## Purpose and Scope
This page documents the core scanning primitives of the `mithril` codebase. These components form the foundational infrastructure used by all analysis passes to read files from disk, enforce memory safety boundaries, perform rapid multi-pattern searching, execute pattern-matching rules, and compute entropy heuristics.

---

## 1. Zero-Copy File Mapping (`FileMap`)
The `FileMap` class provides an RAII wrapper around POSIX memory-mapped files (`mmap`), allowing zero-copy access to file contents with sequential access hints (`MADV_SEQUENTIAL`) [src/file_map.hpp:16-52](). Empty or short files are safely handled, yielding an empty span without failing [src/file_map.hpp:39-42]().

Data flow for file mapping involves invoking `FileMap::open()` with a target file path, which opens the file descriptor, retrieves file status via `fstat`, establishes a private memory mapping, and configures kernel readahead hints [src/file_map.hpp:26-51]().

Sources: `src/file_map.hpp:16-65`

---

## 2. Bounds-Checked Buffer Reader (`Reader`)
The `Reader` class is the sole architectural gatekeeper for byte-level access across parsers and scanners [src/reader.hpp:1-8](). All byte extraction from untrusted files passes through `Reader` to prevent out-of-bounds read vulnerabilities [src/reader.hpp:1-8](). 

Key methods provided by `Reader`:
- `Reader::at<T>(off, Endian)`: Safely reads a trivially-copyable integer of type `T` at offset `off` with byte-swapping support, returning `std::nullopt` on buffer overruns [src/reader.hpp:49-59]().
- `Reader::bytes(off, n)`: Borrows a subspan of `n` bytes at offset `off`, returning `std::nullopt` on overflow [src/reader.hpp:62-65]().
- `Reader::matches_at(off, pattern)`: Validates exact literal pattern occurrences at a specified offset [src/reader.hpp:67-72]().

### Diagram: Reader and FileMap Data Flow
```mermaid
graph TD
    A["FileMap::open"] -->|mmap| B["FileMap::span"]
    B -->|std::span<const uint8_t>| C["Reader::Reader"]
    C -->|Bounds Check| D["Reader::at<T>"]
    C -->|Bounds Check| E["Reader::bytes"]
    C -->|Pattern Check| F["Reader::matches_at"]
```
Sources: `src/file_map.hpp:16-65`, `src/reader.hpp:41-76`

---

## 3. Aho-Corasick Multi-Pattern Automaton (`AhoCorasick`)
The `AhoCorasick` class implements a multi-pattern string search automaton (`ft::AhoCorasick`) used to match anchor keywords from content rules concurrently [src/ahocorasick.cpp:5-64]().

- `AhoCorasick::add()`: Inserts a byte pattern into the trie and tracks its identifier [src/ahocorasick.cpp:7-19]().
- `AhoCorasick::build()`: Computes failure links and merged output states using a breadth-first queue pass over the transition table [src/ahocorasick.cpp:21-51]().
- `AhoCorasick::find()`: Scans a byte span starting from a given offset, invoking a callback function upon matching pattern IDs [src/ahocorasick.cpp:53-64]().

### Diagram: Aho-Corasick Automaton Construction and Search Space
```mermaid
graph TD
    A["ft::AhoCorasick::add"] -->|Insert Pattern| B["Trie Nodes"]
    B -->|Queue BFS| C["ft::AhoCorasick::build"]
    C -->|Compute Fail Links| D["Failure Transitions"]
    D -->|Scan Data Span| E["ft::AhoCorasick::find"]
    E -->|Trigger Callback| F["Match Offset and ID"]
```
Sources: `src/ahocorasick.cpp:5-64`

---

## 4. Scanning Engine and Rule Orchestration (`Engine`)
The `Engine` class coordinates path rules, glob pattern matching, and content rule scanning [src/engine.cpp:45-183](). 

- `glob_match()`: Evaluates shell-style glob patterns (`*`, `**`, `?`) anchored across path segments safely against adversarial inputs [src/engine.cpp:13-47]().
- `Engine::Engine()`: Constructs the engine by registering content rule anchor keywords into the internal `AhoCorasick` automaton [src/engine.cpp:69-79]().
- `Engine::scan_content()`: Evaluates content blocks by filtering out non-text regions using `block_textish()`, then scans raw bytes, base64-decoded regions, and UTF-16LE collapsed strings [src/engine.cpp:114-183](). Findings are sorted and deduplicated by offset and rule type [src/engine.cpp:172-182]().

Sources: `src/engine.cpp:1-183`

---

## 5. Entropy Helpers (`entropy.hpp`)
Entropy helpers provide Shannon entropy calculations over byte spans, normalized to bits/byte within the range `[0, 8]` [src/entropy.hpp:1-25]().

- `shannon_entropy()`: Computes a 256-bucket byte frequency histogram to measure entropy across a `std::span<const uint8_t>` [src/entropy.hpp:13-25](). This helps flag compressed or encrypted unidentified binary regions and gates low-entropy secret candidates [src/entropy.hpp:1-3]().
- `string_entropy()`: Evaluates string character distributions for short secret candidate gating [src/entropy.hpp:29-31]().

Sources: `src/entropy.hpp:1-33`

---

# Page: Rules: Built-in and User-Defined

# Rules: Built-in and User-Defined

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/cve-index-format.md](docs/cve-index-format.md)
- [docs/engine-design.md](docs/engine-design.md)
- [docs/user-rules.md](docs/user-rules.md)
- [examples/rules.example.json](examples/rules.example.json)
- [src/rule.hpp](src/rule.hpp)
- [src/rules_builtin.cpp](src/rules_builtin.cpp)
- [src/userrules.cpp](src/userrules.cpp)
- [tests/test_secrets.py](tests/test_secrets.py)

</details>



## Purpose and Scope
This page details the unified rule model that drives the `mithril` scanning engine [docs/engine-design.md:1-122](). It covers the underlying data structures (`ContentRule`, `PathRule`, `Match`) defined in `src/rule.hpp`, how built-in rules bind directly to compiled code validators in `src/rules_builtin.cpp`, and how user-defined JSON rules are loaded, parsed, and executed via `src/userrules.cpp` and `docs/user-rules.md` [src/rule.hpp:1-61]().

Sources: [docs/engine-design.md:1-122](), [src/rule.hpp:1-61]()

---

## The Unified Rule Model
The core architecture of `mithril` relies on a single declarative rule model split into two distinct shapes: path rules (M1 matchers) and content rules (M2/M3 matchers) [docs/engine-design.md:74-103](). Both built-in and user-defined rules deserialize into or instantiate these exact C++ structs, ensuring uniform processing [docs/engine-design.md:74-79]().

```
struct ContentRule {
    std::string type;
    std::string category;
    std::vector<std::string> anchors;
    std::function<std::optional<Match>(const Reader&, size_t)> matcher;
    double min_entropy = 0.0;
    std::string description;
};

struct PathRule {
    std::string glob;
    PathAction action = PathAction::FlagNotable;
    std::string category;
    std::string type;
    std::string description;
};
```

Sources: [docs/engine-design.md:74-103](), [src/rule.hpp:31-55]()

---

## Built-In Rules and Code-Level Validators
Built-in rules are implemented as native C++ code instances that leverage high-performance compiled matchers and cryptographic validation libraries. Unlike user rules, built-ins have access to complex code-level checks such as CRC32 checksum verification, JWT token parsing, and strict ASN.1/PEM block parsing [docs/engine-design.md:104-106]().

Key built-in matcher functions implemented in `src/rules_builtin.cpp`:
- `match_github_classic`: Verifies GitHub token shapes and validates the final 6 characters via CRC32 checksum [src/rules_builtin.cpp:35-49]().
- `match_jwt`: Decodes base64url segments, inspects algorithm headers, and evaluates expiration timestamps offline [src/rules_builtin.cpp:51-76]().
- `match_pem_private`: Parses PEM block markers (`-----BEGIN ...`), verifies that the key type is explicitly a private key (`PRIVATE KEY`), confirms the presence of a substantive base64 body, and asserts a matching `-----END ...` sequence [src/rules_builtin.cpp:80-147]().

```mermaid
graph TD
    A["FileContent"] --> B["AhoCorasickAutomaton"]
    B --> C["AnchorHit"]
    C --> D["BuiltinMatcherMatch"]
    D --> E["match_github_classic"]
    D --> F["match_jwt"]
    D --> G["match_pem_private"]
    E --> H["ConfidenceValidatedOrPattern"]
    F --> I["ConfidenceStructural"]
    G --> J["ConfidenceStructural"]

    sub-section-sources
```
*Diagram 1: Natural Language Space to Code Entity Space — Built-in Content Rule Execution Flow*

Sources: [docs/engine-design.md:104-106](), [src/rules_builtin.cpp:1-147]()

---

## User-Defined Rules and JSON Loading
Users can supply external rules via `--rules <file.json>` to scan for target-specific credentials, custom configuration patterns, or proprietary vendor tokens [docs/user-rules.md:1-13](). User rules map onto the same `ContentRule` and `PathRule` structures but operate within a safe declarative subset [docs/engine-design.md:104-106]().

User rules are loaded and parsed via `load_user_rules` and `parse_user_rules` in `src/userrules.cpp` [src/userrules.cpp:37-131](). Any structural formatting errors, invalid JSON objects, or malformed regular expressions trigger a fatal abort to prevent silent under-scanning [docs/user-rules.md:12-13]().

```mermaid
graph TD
    A["UserRuleJSONFile"] --> B["load_user_rules"]
    B --> C["parse_user_rules"]
    C --> D["JsonValueDoc"]
    D --> E["PathRulesParser"]
    D --> F["ContentRulesParser"]
    E --> G["PathRuleVector"]
    F --> H["regex_matcher"]
    H --> I["ContentRuleVector"]

    sub-section-sources
```
*Diagram 2: Natural Language Space to Code Entity Space — User Rule Loading and Parsing Pipeline*

Sources: [docs/user-rules.md:1-64](), [src/userrules.cpp:37-131](), [examples/rules.example.json:1-22]()

---

## Confidence Tiers and Validation Flow
Every finding produced by a rule evaluation is tagged with a confidence tier, reflecting the determinism and depth of offline validation [docs/engine-design.md:119-122](). The confidence ladder comprises:
- **`pattern`**: Keyword presence matched alongside structural shape and/or minimum entropy thresholds [docs/engine-design.md:121-121](), [docs/user-rules.md:60-62]().
- **`structural`**: Validated syntax layout (such as JWT segments or PEM block boundaries) [src/rules_builtin.cpp:66](), [src/rules_builtin.cpp:143]().
- **`validated`**: Cryptographically confirmed or checksum-verified entities (such as valid GitHub token CRC32 checksums) [src/rules_builtin.cpp:42]().

Sources: [docs/engine-design.md:119-122](), [docs/user-rules.md:60-62](), [src/rules_builtin.cpp:35-49](), [tests/test_secrets.py:94-99]()

---

# Page: Utility Libraries

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bigint.cpp](src/bigint.cpp)
- [src/crc32.hpp](src/crc32.hpp)
- [src/inflate.cpp](src/inflate.cpp)
- [src/json.cpp](src/json.cpp)
- [src/jsonparse.hpp](src/jsonparse.hpp)
- [src/sha256.cpp](src/sha256.cpp)
- [src/sha256.hpp](src/sha256.hpp)
- [src/strutil.hpp](src/strutil.hpp)

</details>



## Purpose and Scope

This section details the foundational utility libraries implemented within `mithril`. These libraries provide self-contained, standard-library-first primitives for JSON emission and parsing, string manipulation, checksum calculation, cryptographic hashing, DEFLATE inflation, and arbitrary-precision integer arithmetic (`bigint`). These components support the scanning core, rule engines, SBOM generators, vulnerability index loaders, and cryptographic analysis passes without external runtime dependencies.

---

## JSON Serialization and Parsing

`mithril` implements a dual strategy for JSON handling: a fast, hand-crafted emitter for reporting (`src/json.cpp`) [src/json.cpp:1-190] and a robust recursive-descent parser (`src/jsonparse.hpp`) for ingesting external configurations, language manifests, and vulnerability databases [src/jsonparse.hpp:1-84].

### JSON Emission (`src/json.cpp`)
The emitter marshals structured scan findings (`Report`, `Hit`, `Component`, `CveMatch`) into a strict schema (`MT_SCHEMA_VERSION = 1`) [src/json.cpp:12]. 
- **Key Functions**: 
  - `emit_report_json(const Report& rep, const Passes& passes)`: Assembles the root JSON object, tracking metadata like `file_count`, `bytes_scanned`, and summary text [src/json.cpp:165-177].
  - `emit_hit` [src/json.cpp:45-60], `emit_component` [src/json.cpp:62-78], and `emit_cve` [src/json.cpp:80-107]: Marshal specific subsystem findings.
  - `make_summary` [src/json.cpp:109-161]: Compiles human-readable summaries categorized by enabled analysis passes.

### JSON Parsing (`src/jsonparse.hpp`)
The header-only JSON reader parses untrusted inputs (e.g., package lockfiles, CVE records, or custom rule definitions) into a `JsonValue` DOM [src/jsonparse.hpp:1-56].
- **Data Structures**: `JsonValue` holds variants for `Null`, `Bool`, `Number`, `String`, `Array` (`std::vector<JsonValue>`), and `Object` (`std::vector<JsonMember>`) [src/jsonparse.hpp:22-32].
- **Stack Protection**: To prevent stack overflow from deeply nested or crafted malicious inputs (such as corrupted lockfiles or rule trees), the recursive-descent parser (`jsondetail::Parser`) enforces a maximum recursion depth of `kMaxDepth = 256` [src/jsonparse.hpp:72-83]. When depth exceeds this threshold, parsing aborts and returns `std::nullopt` [src/jsonparse.hpp:95].

```mermaid
graph TD
  A["External JSON Input"] --> B["ft::jsondetail::Parser"]
  B --> C{"Check Depth < kMaxDepth (256)"}
  C -- "Exceeded" --> D["Return std::nullopt (Malformed)"]
  C -- "Valid" --> E["Recursive Descent parse_value()"]
  E --> F["Construct ft::JsonValue DOM"]
  F --> G["Typed Getters: get_str(), get_bool(), get_num()"]
```
*Sources: `src/jsonparse.hpp`*

---

## String Utilities (`strutil.hpp`)

`src/strutil.hpp` consolidates common string helper functions used across disparate parsers, credential stores, and reporting emitters [src/strutil.hpp:1-8].

- **`basename_of(std::string_view p)`**: Extracts the final slash-separated component of a file path (e.g., `a/b/c.so` becomes `c.so`), or returns the whole string if no delimiter is present [src/strutil.hpp:16-21]. Used extensively across SBOM parsers and credential rule dispatchers.
- **`json_escape(std::string& out, const std::string& s)`**: Appends a string to an output buffer with JSON string-body escaping [src/strutil.hpp:23-27]. It handles control characters (`\n`, `\r`, `\t`), quotes, backslashes, and encodes any C0 control or non-ASCII byte into `\u00XX` format, guaranteeing valid UTF-8/JSON output even for raw binary evidence tokens [src/strutil.hpp:28-46].

```mermaid
graph LR
  A["Raw String / Binary Token"] --> B["ft::json_escape()"]
  B --> C{"Character Type"}
  C -- "Quote / Backslash / Control" --> D["Escape Sequences (\", \\, \n)"]
  C -- "Non-ASCII / C0 Byte" --> E["Unicode Hex Escape (\u00XX)"]
  C -- "Printable ASCII" --> F["Append Raw Character"]
  D --> G["Valid JSON Output"]
  E --> G
  F --> G
```
*Sources: `src/strutil.hpp`*

---

## Cryptographic and Checksum Primitives

To eliminate external dependencies on system tools like `sha256sum`, `mithril` includes standalone, optimized implementations for SHA-256 and various CRC-32 configurations.

### SHA-256 (`sha256.hpp`, `sha256.cpp`)
- **Purpose**: Computes lowercase hex SHA-256 digests (`sha256_hex`) to verify the integrity of prebuilt vulnerability indexes downloaded via `--fetch-db` against remote `SHA256SUMS` manifests [src/sha256.hpp:1-8, 16-20].
- **Implementation**: Operates on fixed 64-byte blocks (`process_block`) utilizing standard FIPS 180-4 constants (`K`) and right-rotation (`rotr`) operations [src/sha256.cpp:10-46]. Padding logic appends the `0x80` marker, zero-padding, and a 64-bit big-endian length payload [src/sha256.cpp:60-70].

### CRC-32 (`crc32.hpp`)
- **Purpose**: Provides table-driven CRC-32 calculations supporting various filesystem and boot image formats [src/crc32.hpp:1-8].
- **Variants**:
  - `crc32_ieee`: Standard IEEE/zlib checksum (polynomial `0xEDB88320`, initial value `0xFFFFFFFF`, final XOR inversion) used by `uImage` headers [src/crc32.hpp:11-30].
  - `crc32_raw`: Caller-chosen initialization with no final inversion [src/crc32.hpp:32-38].
  - `crc32_jffs2`: Initialized to `0` with no inversion, specific to JFFS2 filesystem structures [src/crc32.hpp:40-41].
  - `crc32_ubi`: Initialized to `0xFFFFFFFF` with no inversion for UBI/UBIFS images [src/crc32.hpp:43-44].

---

## DEFLATE Inflation (`inflate.hpp`, `inflate.cpp`)

`mithril` includes a standalone, dependency-free DEFLATE decompression engine (`inflate_raw`) to unpack compressed streams inside firmware containers, device trees, or archives [src/inflate.cpp:1-6, 183].

- **BitReader**: A custom LSB-first bitstream reader over input spans that performs strict overrun checking (`bad` flag) [src/inflate.cpp:12-37].
- **Canonical Huffman Tables (`Huff`)**: Implements puff-style canonical code construction, verifying over-subscription and incomplete code constraints before decoding literal, length, and distance trees [src/inflate.cpp:39-81].
- **Block Types**: Handles uncompressed (stored) blocks, fixed Huffman blocks (`fixed_lit`, `fixed_dist`), and dynamic Huffman blocks (`dynamic_tables`) containing dynamic code length specifiers [src/inflate.cpp:117-194].

---

## Arbitrary-Precision Arithmetic (`bigint.cpp`)

The public-key weakness analysis pass (`scan_keys`) requires multi-precision integer math to evaluate cryptographic keys, perform RSA factoring heuristics (Fermat/Wiener/batch-GCD), and parse DER/PEM structures. This is implemented via `BigUint` [src/bigint.cpp:1-8].

- **Data Representation**: Integers are stored as vectors of 32-bit limbs (`std::vector<uint32_t> limbs_`), with high-order zero limbs stripped via `normalize()` [src/bigint.cpp:9-18].
- **Operations**: Supports big-endian conversions (`from_be`, `to_be`) [src/bigint.cpp:20-49], bit-level inspection/setting (`test_bit`, `set_bit`, `shl_bits`, `shr_bits`) [src/bigint.cpp:51-75], and standard arithmetic operators (`+`, `-`, `*`, `%`, division-with-remainder `divmod`) [src/bigint.cpp:85-188].
- **Batch-GCD Optimization (`gcd`)**: Standard Euclidean algorithms relying on modulo division result in a cubic-per-gcd cost ($O(\text{bits}^3)$), which creates significant performance bottlenecks when processing large certificate bundles (e.g., hundreds of 2048-bit keys). To mitigate this, `BigUint::gcd` implements **Stein's Binary GCD algorithm**, which uses only bit shifts and subtractions rather than long division [src/bigint.cpp:190-202].

```mermaid
graph TD
  A["Batch Certificate Bundle (CA Store)"] --> B["ft::BigUint::gcd()"]
  B --> C{"Stein's Binary GCD Algorithm"}
  C --> D["Extract Common Powers of Two (shr_bits)"]
  D --> E["Iterative Subtraction & Bit Shifting"]
  E --> F["Avoids Costly Long Division (divmod)"]
  F --> G["Optimized O(n^2) Multi-Modulus Factoring"]
```
*Sources: `src/bigint.cpp`*

---

# Page: Analysis Passes

# Analysis Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.cpp](src/main.cpp)

</details>



mithril evaluates firmware and IoT software contents through six discrete analysis passes. Each pass targets a specific domain—from embedded credentials and software components to known vulnerabilities, boot postures, cryptographic key weaknesses, and open-source licenses. 

As a parent page, this section provides a high-level architectural overview of the six analysis passes. For detailed deep-dives into each pass's mechanics, detectors, algorithms, and data formats, refer to the respective child pages.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A[""Secrets Detection""]
        B[""SBOM Generation""]
        C[""CVE Matching""]
        D[""Boot Security Analysis""]
        E[""Public-Key Analysis""]
        F[""License Identification""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        G["src/main.cpp"]
        H["src/cve.hpp"]
        I["src/sbom_emit.hpp"]
        J["src/userrules.hpp"]
    end

    A --> G
    B --> I
    C --> H
    D --> G
    E --> G
    F --> G
    G --> J

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:41-59](), [src/main.cpp:127-138]()

---

## Secrets Detection

The secrets detection pass scans file content for credential and key material, including cloud keys, auth tokens, JWTs, private keys, and high-entropy assignments [README.md:77-77](). It executes a deterministic offline confidence ladder progressing from pattern matching to structural parsing and validation [README.md:22-22](). System files such as `/etc/shadow` and `htpasswd` files are evaluated for weak hashing algorithms and empty passwords [README.md:77-77]().

For details, see [Secrets Detection](#3.1).

Sources: [README.md:22-22](), [README.md:77-77]()

---

## SBOM Generation

The software bill of materials (SBOM) pass inventories software components, versions, and package databases (such as `dpkg`, `opkg`, `apk`, and `rpm`) [README.md:20-20](). Beyond standard package managers, it uses heuristics to recover components from ELF version banners, versioned `libc` filenames, and kernel banners [README.md:20-20](). Results can be emitted in CycloneDX and SPDX formats [README.md:20-20]().

For details, see [SBOM Generation](#3.2).

Sources: [README.md:20-20](), [src/main.cpp:27-27]()

---

## CVE Matching

The CVE matching pass evaluates recovered components against a local vulnerability mirror containing OSV and NVD data [README.md:21-21](). It enriches matches with CISA KEV (Known Exploited Vulnerabilities) and EPSS (Exploit Prediction Scoring System) metrics, utilizing version and kernel configuration gating to eliminate false positives [README.md:21-21]().

For details, see [CVE Matching](#3.3).

Sources: [README.md:21-21](), [src/main.cpp:18-23]()

---

## Boot Security Analysis

The boot security analysis pass (`scan_boot`) inspects firmware boot configurations and artifacts [README.md:51-51](). It parses U-Boot environments, device tree blobs (FDT/FIT), Android Verified Boot (`vbmeta` images), and UEFI Secure Boot variable stores (including detection of known vulnerabilities like PKFAIL) [README.md:51-51]().

For details, see [Boot Security Analysis](#3.4).

Sources: [README.md:51-51](), [src/main.cpp:57-57]()

---

## Public-Key Weakness Analysis

The public-key weakness analysis pass parses DER and PEM formatted public keys recovered from certificates, SSH authorized keys, and embedded stores [README.md:23-23](). It evaluates keys against a compiled-in corpus of known-bad or default keys, checks for the ROCA vulnerability (CVE-2017-15361), identifies undersized RSA keys, and attempts deterministic factor recoveries via Fermat, Wiener, and batch-GCD algorithms [README.md:23-23]().

For details, see [Public-Key Weakness Analysis](#3.5).

Sources: [README.md:23-23](), [src/main.cpp:58-58]()

---

## License Identification

The license identification pass scans codebases and text assets to identify open-source licenses based on SPDX identification rules [README.md:49-50](). When invoked with path tracking flags, it aggregates and lists the exact file locations associated with each discovered license [README.md:49-50]().

For details, see [License Identification](#3.6).

Sources: [README.md:49-50](), [src/main.cpp:56-60]()

---

```mermaid
graph TD
    CLI["cli_entry: main.cpp"] --> PassSecrets["Pass: --secrets"]
    CLI --> PassSBOM["Pass: --sbom"]
    CLI --> PassCVE["Pass: --cve"]
    CLI --> PassLicenses["Pass: --licenses"]
    CLI --> PassBoot["Pass: --boot"]
    CLI --> PassKeys["Pass: --keys"]

    PassCVE --> LocalDB["osvindex.cpp / dbpath.hpp"]
    PassSBOM --> SbomEmit["sbom_emit.hpp"]
    PassSecrets --> UserRules["userrules.hpp"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [src/main.cpp:88-151](), [src/cve.hpp:1-15]()

---

# Page: Secrets Detection

# Secrets Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/credstore.cpp](src/credstore.cpp)
- [src/finding.hpp](src/finding.hpp)
- [src/rules_builtin.cpp](src/rules_builtin.cpp)
- [tests/test_secrets.py](tests/test_secrets.py)

</details>



## Purpose and Scope
The secrets detection engine performs static, offline analysis of firmware filesystems, configuration files, and binary assets to identify leaked API tokens, private cryptographic keys, password hashes, and embedded credential stores. Operating entirely offline without network access, the engine relies on a strict offline **Confidence Ladder** (`ft::Confidence`) to categorize findings by verification depth—ranging from pattern-based keyword matches to structural parsing and embedded checksum validation.

Sources: `src/finding.hpp:1-12()`, `src/rules_builtin.cpp:1-23()`

---

## The Confidence Ladder
The analysis engine avoids unverified "live" claims, instead applying a deterministic scoring model defined by `ft::Confidence` in `src/finding.hpp:22-27()`. Every `ft::Finding` records its numeric confidence score (0–100), textual tier name, and descriptive evidence string via `ft::Finding::set_confidence` (`src/finding.hpp:55-59()`).

| Confidence Tier | Numeric Value | Description | Code Representation |
|-----------------|---------------|-------------|---------------------|
| `Pattern` | 60 | Keyword matched alongside regex/shape and entropy checks. | `ft::Confidence::Pattern` (`src/finding.hpp:24()`) |
| `Structural` | 80 | Token parses successfully according to its internal format (e.g., JWT decoding, PEM block boundaries). | `ft::Confidence::Structural` (`src/finding.hpp:25()`) |
| `Validated` | 95 | Embedded cryptographic checksum recomputes correctly (e.g., GitHub token CRC32, crypt hash analysis). | `ft::Confidence::Validated` (`src/finding.hpp:26()`) |

### Diagram: Confidence Tier Resolution (Code Entity Space)

```mermaid
graph TD
    sub5[""Reader & Matcher""] -->|"match_github_classic()"| nodeA[""ft::Confidence::Pattern""]
    sub5 -->|"github_token_crc_ok()"| nodeB[""ft::Confidence::Validated""]
    sub6[""JWT Inspector""] -->|"jwt_inspect()"| nodeC[""ft::Confidence::Structural""]
    sub7[""PEM Scanner""] -->|"match_pem_private()"| nodeD[""ft::Confidence::Structural""]
    sub8[""Credstore Parser""] -->|"parse_shadow()"| nodeE[""ft::Confidence::Validated""]
    
    nodeA -->|"set_confidence()"| emit[""ft::Finding""]
    nodeB -->|"set_confidence()"| emit
    nodeC -->|"set_confidence()"| emit
    nodeD -->|"set_confidence()"| emit
    nodeE -->|"set_confidence()"| emit
```
Sources: `src/finding.hpp:22-60()`, `src/rules_builtin.cpp:36-76()`, `src/credstore.cpp:80-112()`

---

## Built-in Detectors and Matcher Builders
Built-in secret rules are instantiated using helper builders (`fixed` and `variable`) in `src/rules_builtin.cpp:17-33()`, which evaluate tokens against character predicates like `c_alnum` or `c_base64url`.

### GitHub Token Validation
GitHub classic tokens are scanned via `match_github_classic` (`src/rules_builtin.cpp:36-49()`). The detector checks the standard 36-character base62 body following a 4-character prefix and evaluates an embedded CRC32 checksum (`github_token_crc_ok`). If the checksum matches, the tier escalates from `Confidence::Pattern` to `Confidence::Validated`.

### JSON Web Tokens (JWT)
JWTs are identified by `match_jwt` (`src/rules_builtin.cpp:52-76()`), which scans three base64url-encoded segments separated by dots (`.`). The structural parser calls `jwt_inspect` to extract algorithm parameters (`alg`) and expiration status (`exp`), assigning `Confidence::Structural`.

### PEM Private Keys
To prevent false positives from embedded library label strings (such as mbedTLS or OpenSSL `.rodata` fragments), `match_pem_private` (`src/rules_builtin.cpp:91-147()`):
1. Parses the header following `-----BEGIN ` to verify the key type ends with `PRIVATE KEY` (`src/rules_builtin.cpp:98-114()`).
2. Scans for a substantial base64 body (`MIN_BODY = 64` characters) (`src/rules_builtin.cpp:125-137()`).
3. Requires a matching `-----END <type>-----` terminator within a 64 KiB window (`src/rules_builtin.cpp:122-135()`).

Sources: `src/rules_builtin.cpp:1-147()`

---

## Credential Stores (`shadow` and `htpasswd`)
The credential store subsystem (`src/credstore.cpp`) parses system authentication databases encountered during filesystem walks.

### Shadow File Parsing (`parse_shadow`)
`parse_shadow` (`src/credstore.cpp:80-112()`) iterates line-by-line over `/etc/shadow` style files:
* Ignores comments (`#`) and locked/disabled accounts (`*`, `!`, `!!`) (`src/credstore.cpp:84-105()`).
* Flags empty password fields as validated findings (`src/credstore.cpp:93-102()`).
* Passes password hash fields to `classify` (`src/credstore.cpp:28-48()`).

### Hash Classification (`classify`)
`classify` identifies `crypt(3)` hash formats and flags weak or legacy algorithms (such as unsalted MD5 or traditional DES):
* **Weak / Cheaply Crackable:** `md5crypt` (`$1$`), `apr1-md5` (`$apr1$`), `sha1-base64` (`{SHA}`), `descrypt` (13-character alphanumeric / `.` / `/`) (`src/credstore.cpp:30-46()`).
* **Strong / Work-Factor Bound:** `bcrypt` (`$2a$`, `$2b$`, `$2y$`), `sha256crypt` (`$5$`), `sha512crypt` (`$6$`), `scrypt` (`$7$`), `yescrypt` (`$y$`) (`src/credstore.cpp:32-37()`).

Sources: `src/credstore.cpp:1-138()`

---

## Pipeline Integration and Execution Flow
The secrets scanning pipeline coordinates file matching, buffer reading, rule evaluation, and finding assembly.

### Diagram: Secrets Detection Pipeline (Code Entity Space)

```mermaid
graph TD
    file[""File/Reader""] -->|"scan_content()"| engine[""ft::Engine""]
    engine -->|"scan_credstores()"| credstore[""src/credstore.cpp""]
    engine -->|"match_github_classic()"| rules[""src/rules_builtin.cpp""]
    engine -->|"match_jwt()"| rules
    engine -->|"match_pem_private()"| rules
    
    credstore -->|"parse_shadow()"| makeFinding[""ft::Finding""]
    credstore -->|"parse_htpasswd()"| makeFinding
    rules -->|"Match struct"| makeFinding
    
    makeFinding -->|"set_confidence()"| json[""JSON/Human Output Emit""]
```
Sources: `src/credstore.cpp:131-136()`, `src/rules_builtin.cpp:36-147()`, `src/finding.hpp:39-60()`

---

# Page: SBOM Generation

# SBOM Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binver.cpp](src/binver.cpp)
- [src/component.hpp](src/component.hpp)
- [src/filever.cpp](src/filever.cpp)
- [src/langmanifest.cpp](src/langmanifest.cpp)
- [src/rpm.cpp](src/rpm.cpp)
- [src/sbom.cpp](src/sbom.cpp)
- [src/sbom_emit.cpp](src/sbom_emit.cpp)

</details>



The SBOM (Software Bill of Materials) Generation subsystem constitutes Phase 2 of `mithril`. Its responsibility is to ingest raw file systems, binary blobs, package manager databases, and language-specific dependency manifests, extracting software components into a format-neutral representation (`ft::Component`) [src/component.hpp:1-41](). These components are enriched with package URLs (`purl`), Common Platform Enumerations (`cpe`), provenance records, and confidence tiers before being serialized into standard CycloneDX 1.5 or SPDX 2.3 JSON documents [src/component.hpp:1-41](), [src/sbom_emit.cpp:30-117]().

Sources: `[src/component.hpp:1-41]()`, `[src/sbom_emit.cpp:30-117]()`

---

## 1. The Component Model and Provenance (`Component`)

At the core of the SBOM engine is `ft::Component`, defined in `src/component.hpp`. Every discovered package, library, or binary component maps to a single `Component` structure.

```
+-------------------------------------------------------------------------+
|                  ft::Component Data Structure                           |
+-------------------------------------------------------------------------+
| name        : std::string ("busybox", "openssl", "linux_kernel")        |
| version     : std::string ("1.30.1", "1.1.1l")                          |
| purl        : std::string ("pkg:deb/busybox@1.30.1?arch=armhf")         |
| cpe         : std::string ("cpe:2.3:o:linux:linux_kernel:...")          |
| type        : std::string ("library", "application", "os")              |
| arch        : std::string ("armhf", "x86_64")                           |
| license     : std::string ("GPL-2.0-only")                              |
| source      : std::string ("dpkg", "rpm", "kernel-banner", "npm")       |
| origin_path : std::string ("var/lib/dpkg/status")                       |
| confidence  : uint8_t   (0-100 honesty rating)                          |
| evidence    : std::string ("dpkg status: install ok installed")         |
| fork        : std::string ("Realtek SDK" or empty)                      |
+-------------------------------------------------------------------------+
```

### Provenance and the "Honesty Bar"
Mithril enforces strict provenance tracking via `confidence` ratings (0–100) and explicit `evidence` strings [src/component.hpp:28-34](). High-confidence sources (such as package manager status databases like `dpkg` or `apk`) receive confidence scores of `95`, whereas heuristic binary banner matches or filename scans receive lower scores (`80`) [src/sbom.cpp:88](), [src/binver.cpp:137](), [src/filever.cpp:60](). The `fork` field captures vendor SDK modifications (e.g., Realtek or AltoBeam forks of open-source projects) to assist downstream vulnerability correlation [src/component.hpp:35-41](), [src/binver.cpp:97-109]().

Sources: `[src/component.hpp:1-41]()`, `[src/sbom.cpp:80-91]`, `[src/binver.cpp:97-138]()`, `[src/filever.cpp:43-65]()`

---

## 2. Package Databases and Language Manifest Parsers

Mithril contains dedicated parsers for operating system package databases and language ecosystem lockfiles.

### Operating System Package Databases
* **`dpkg` and `opkg`**: `parse_deb822_status` processes RFC822-style control files (`var/lib/dpkg/status`), verifying that the install state ends with `installed` before emitting components with `pkg:deb` or `pkg:opkg` package URLs [src/sbom.cpp:64-115]().
* **`apk`**: `parse_apk_installed` parses Alpine Linux database files where entries are keyed by single-character prefixes (`P` for package, `V` for version, `A` for architecture, `L` for license) [src/sbom.cpp:117-160]().
* **RPM Databases**: `parse_rpm_db` parses Berkeley DB or SQLite-backed RPM package lists by scanning for the RPM header magic sequence (`0x8e, 0xad, 0xe8, 0x01`) and reading indexed metadata tags (`TAG_NAME`, `TAG_VERSION`, `TAG_RELEASE`, `TAG_ARCH`) [src/rpm.cpp:13-100]().

### Language Manifests
`src/langmanifest.cpp` dispatches parsers based on manifest file names:
* **npm**: `parse_package_lock` extracts dependencies from `package-lock.json` (supporting both v2/v3 `packages` maps and v1 recursive `dependencies`) [src/langmanifest.cpp:51-80]().
* **PyPI**: `parse_requirements` scans exact `==` pins in `requirements.txt`, and `parse_pkginfo` extracts metadata from Python `PKG-INFO` files [src/langmanifest.cpp:82-115]().
* **Go**: `parse_go_mod` parses `go.mod` `require` directives and blocks [src/langmanifest.cpp:117-140]().
* **Cargo**: `parse_cargo_lock` parses `[[package]]` stanzas in `Cargo.lock` [src/langmanifest.cpp:142-162]().

```
Title: "Package DB and Manifest Extraction Pipeline"
graph TD
    A["Raw File Tree"] --> B["scan_sbom()"]
    A --> C["scan_rpm()"]
    A --> D["parse_lang_manifests()"]
    
    B -->|"[src/sbom.cpp:64-160]()"| E["parse_deb822_status() / parse_apk_installed()"]
    C -->|"[src/rpm.cpp:64-100]()"| F["parse_rpm_db()"]
    D -->|"[src/langmanifest.cpp:51-162]()"| G["parse_package_lock() / parse_go_mod() / parse_cargo_lock()"]
    
    E --> H["vector<Component>"]
    F --> H
    G --> H
```

Sources: `[src/sbom.cpp:64-174]`, `[src/rpm.cpp:1-111]`, `[src/langmanifest.cpp:1-164]()`

---

## 3. Binary and File Version Heuristics

When package databases are absent (as is common in stripped or custom IoT firmware), Mithril falls back to binary version signatures and filename heuristics.

### Binary Banners (`src/binver.cpp`)
`scan_kernel_version` and the version signature table (`sigs()`) locate compiled-in version strings [src/binver.cpp:13-79]().
1. **Anchors**: A fast prefilter searches for static anchor strings (e.g., `"BusyBox v"`, `"OpenSSL "`, `"Linux version "`) [src/binver.cpp:15-24]().
2. **Regex Windowing**: On a match, a bounded window is evaluated against an ECMAScript regular expression containing capture groups for the version [src/binver.cpp:16-21]().
3. **CPE Co-derivation**: Matches automatically populate corresponding CPE vendor and product identifiers for vulnerability correlation [src/binver.cpp:17-23]().

### Filename Version Matching (`src/filever.cpp`)
`scan_filename_version` inspects library basenames against regular expressions designed for shared object versioning (e.g., `libc-2.31.so`, `libuClibc-0.9.33.2.so`) [src/filever.cpp:14-66]().

```
Title: "Binary and Filename Heuristic Flow"
graph TD
    A["Binary Blob / File Path"] --> B{{"Is ELF or Versioned Filename?"}}
    B -->|Binary Blob| C["scan_kernel_version() / sigs() [src/binver.cpp:13-79]()"]
    B -->|Filename| D["scan_filename_version() [src/filever.cpp:43-66]()"]
    
    C --> E["Match Anchors & Regex Windows"]
    D --> F["Match Shared Object Basename Patterns"]
    
    E --> G["Derive purl, CPE, Confidence (80) & Evidence"]
    F --> G
    G --> H["vector<Component>"]
```

Sources: `[src/binver.cpp:1-138]`, `[src/filever.cpp:1-75]()`

---

## 4. SBOM Emission (CycloneDX and SPDX)

Once all analysis passes have accumulated discovered components into a collection, `src/sbom_emit.cpp` serializes them into standard SBOM formats [src/sbom_emit.cpp:1-117]().

* **CycloneDX 1.5 (`emit_cyclonedx`)**: Outputs a JSON structure containing `metadata.tools` and a `components` array [src/sbom_emit.cpp:30-72](). Each component serializes standard fields (`type`, `name`, `version`, `purl`, `cpe`, `licenses`) alongside custom CycloneDX `properties` preserving Mithril's provenance data (`mithril:source`, `mithril:origin`, `mithril:confidence`) [src/sbom_emit.cpp:40-68]().
* **SPDX 2.3 (`emit_spdx`)**: Outputs an SPDX-2.3 compliant document complete with `SPDXRef-DOCUMENT`, creation info timestamps generated by `utc_now()`, package definitions with `externalRefs` for purls, and `documentDescribes` relationship mappings [src/sbom_emit.cpp:74-117]().

```
Title: "SBOM Emission Architecture"
graph TD
    A["std::vector<Component>"] --> B["emit_cyclonedx() [src/sbom_emit.cpp:30-72]()"]
    A --> C["emit_spdx() [src/sbom_emit.cpp:74-117]()"]
    
    B --> D["CycloneDX 1.5 JSON String"]
    C --> E["SPDX 2.3 JSON String"]
    
    D --> F["CLI Output / File Write (-C flag)"]
    E --> F
```

Sources: `[src/sbom_emit.cpp:1-117]()`

---

# Page: CVE Matching

# CVE Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cve-join.md](docs/cve-join.md)
- [src/cve.cpp](src/cve.cpp)
- [src/cve.hpp](src/cve.hpp)

</details>



## Purpose and Scope

The CVE matching subsystem (`cve` pass) correlates software Bill of Materials (SBOM) components and binary versions against a local, offline vulnerability mirror. Rather than performing dynamic web queries during scans, `mithril` executes a deterministic join between discovered package versions and pre-indexed vulnerability records (`[docs/cve-join.md:1-5]()`).

This parent page outlines the core join primitives, multi-source enrichment (KEV and EPSS), reconciliation between OSV and NVD data streams, and high-signal filtering. 

For detailed specifications on data formats, index building, and kernel-specific CVE matching, refer to the child pages:
- Vulnerability Index Format and Database Updates: See [Vulnerability Index Format and Database Updates](#3.3.1).
- Kernel CVEs and Config Recovery: See [Kernel CVEs and Config Recovery](#3.3.2).

---

## 1. Vulnerability Join Architecture

The CVE pass acts as a relational join and version comparator rather than a search engine (`[docs/cve-join.md:3-5]()`). The matching core (`[src/cve.cpp:89-127]()`) evaluates components against two distinct mirror datasets:

1. **OSV Path (`basis: exact-range (<eco>)`)**: Matches package manager metadata (`dpkg`, `apk`, `rpm`, and language manifests) against ecosystem-specific vulnerability ranges using dpkg-style version comparisons (`[src/cve.cpp:55-70]`, `[docs/cve-join.md:62-67]()`).
2. **NVD/CPE Path (`basis: nvd-cpe-range (<vendor>:<product>)`)**: Matches CPE-bearing binary versions extracted from ELF banners against NVD range criteria (`[docs/cve-join.md:68-70]()`).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        SBOM["SBOM Components"]
        OSVEco["OSV Ecosystems & NVD Feeds"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ComponentStruct["ft::Component"] --> JoinEngine["ft::cve_join"]
        EcoMapper["ft::source_to_eco / ft::rpm_eco"] --> JoinEngine
        OsvIndexMap["ft::OsvIndex / ft::OsvDb"] --> JoinEngine
        JoinEngine --> MatchOutput["std::vector<ft::CveMatch>"]
    end

    SBOM --> ComponentStruct
    OSVEco --> OsvIndexMap
    OSVEco --> EcoMapper

    classDef default stroke:#000,fill:none;
```

Sources: `[src/cve.cpp:44-127]()`, `[src/cve.hpp:20-91]`, `[docs/cve-join.md:62-74]()`

---

## 2. Enrichment and Reconciliation

Raw matches are enriched with exploitation telemetry and reconciled across disparate intelligence streams before being compiled into final reports (`[src/cve.hpp:95-134]()`).

- **Exploit Annotation**: Matches are cross-referenced with the CISA Known Exploited Vulnerabilities catalog (`[src/cve.hpp:131]()`) and EPSS probability metrics (`[src/cve.hpp:133]()`) to set `CveMatch::kev` and `CveMatch::epss` flags (`[src/cve.hpp:67-68]()`). These annotations provide context without altering finding generation.
- **Reconciliation**: When duplicate CVE/component pairs emerge from both OSV and NVD pathways, `ft::reconcile_cves()` merges the records, preserving the richest available CVSS vector (`CVSS:3.1 > CVSS:3.0 > CVSS v2 > none`) and noting both match bases (`[src/cve.hpp:93-96]()`, `[docs/cve-join.md:71-74]()`).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        RawMatches["Raw OSV and NVD Matches"]
        ExtAnnotations["CISA KEV & EPSS Feeds"]
    end

    subgraph CodeSpace["Code Entity Space"]
        RawVector["std::vector<ft::CveMatch>"] --> Reconcile["ft::reconcile_cves"]
        KevLoader["ft::load_kev"] --> KevSet["std::unordered_set<std::string>"]
        EpssLoader["ft::load_epss"] --> EpssMap["std::unordered_map<std::string, double>"]
        KevSet --> Annotate["Annotation Pass"]
        EpssMap --> Annotate
        Reconcile --> FinalMatches["Reconciled Findings"]
        FinalMatches --> Annotate
    end

    RawMatches --> RawVector
    ExtAnnotations --> KevLoader
    ExtAnnotations --> EpssLoader

    classDef default stroke:#000,fill:none;
```

Sources: `[src/cve.hpp:60-134]`, `[docs/cve-join.md:71-74]()`

---

## 3. Gating and High-Signal Filtering

To minimize noise for manual assessments, default human-readable outputs restrict findings to foothold-worthy vulnerabilities via `ft::cve_is_high_signal()` (`[src/cve.hpp:104-128]()`). JSON reports retain the complete, unfiltered vulnerability array (`[docs/cve-join.md:54-56]()`).

A vulnerability is classified as high-signal if it meets specific threshold criteria defined in `[src/cve.hpp:123-126]`:

| Condition Rule | Threshold Constants | Description |
| :--- | :--- | :--- |
| **Active Exploitation** | `kev == true` | Unconditional inclusion if present on CISA KEV (`[src/cve.hpp:106]()`). |
| **Critical Severity** | `cvss_base_score >= 9.0` | Always shown regardless of exploit traction (`[src/cve.hpp:109-112]`). |
| **High Severity Floor** | `cvss_base_score >= 7.0` AND `epss >= 0.10` | Requires low complexity (`AC:L`) and high-impact confidentiality/integrity vectors, or elevated remote DoS requirements (`epss >= 0.70`) (`[src/cve.hpp:111-118]()`). |

Sources: `[src/cve.hpp:104-128]()`

---

## 4. Child Pages

- **[Vulnerability Index Format and Database Updates](#3.3.1)**: Details the memory-mapped `osvindex .mdb` format, database layout under `$XDG_DATA_HOME/mithril`, execution of `--fetch-db`/`--update-db`, and the automated CI update pipeline.
- **[Kernel CVEs and Config Recovery](#3.3.2)**: Explains kernel version parsing, `kconfig` inference, `kallsyms` symbol decoding, `KernelConfigView`, the curated kernel CVE checklist, and integration with `kernel.org` feeds.

---

# Page: Vulnerability Index Format and Database Updates

# Vulnerability Index Format and Database Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-db.yml](.github/workflows/update-db.yml)
- [LICENSE](LICENSE)
- [docs/cve-index-format.md](docs/cve-index-format.md)
- [docs/engine-design.md](docs/engine-design.md)
- [docs/user-rules.md](docs/user-rules.md)
- [examples/rules.example.json](examples/rules.example.json)
- [src/cveupdate.cpp](src/cveupdate.cpp)
- [src/cveupdate.hpp](src/cveupdate.hpp)
- [src/dbpath.cpp](src/dbpath.cpp)
- [src/dbpath.hpp](src/dbpath.hpp)
- [src/osvindex.cpp](src/osvindex.cpp)

</details>



This page covers the technical architecture of `mithril`'s local vulnerability database. It details the directory layout managed by `src/dbpath.hpp`, the binary structure of the memory-mapped compact OSV index (`osv-index.mdb`), the mechanics of database synchronization via `--fetch-db` and `--update-db`, and the automated weekly update CI workflow.

---

## 1. Database Path Layout and Resolution

`mithril` operates entirely offline during scans, reading vulnerability metadata from a local directory cache [docs/engine-design.md:1-12](). Because this data is regenerable rather than user configuration, it resides under the XDG data hierarchy [src/dbpath.hpp:1-6]().

The base directory is resolved at runtime by `ft::mithril_data_dir()` according to the following precedence order:
1. The `MITHRIL_DB` environment variable (if set and non-empty).
2. The `XDG_DATA_HOME` environment variable combined with `/mithril`.
3. The user's home directory (`HOME`) combined with `/.local/share/mithril`.

`src/dbpath.hpp` and `src/dbpath.cpp` expose specific file path generators for each database asset:

| Asset Description | File Name | Getter Function | Purpose |
| :--- | :--- | :--- | :--- |
| **OSV Index** | `osv-index.mdb` | `ft::osv_index_path()` [src/dbpath.hpp:17()]() | Compact, memory-mapped database of all package-level OSV vulnerabilities. |
| **NVD Index** | `nvd-index.json` | `ft::nvd_index_path()` [src/dbpath.hpp:20()]() | CPE-mapped product vulnerability records. |
| **CISA KEV** | `kev.json` | `ft::kev_index_path()` [src/dbpath.hpp:23()]() | Known Exploited Vulnerabilities catalog (annotation only). |
| **EPSS Scores** | `epss.txt` | `ft::epss_index_path()` [src/dbpath.hpp:24()]() | Exploit Prediction Scoring System probabilities (annotation only). |
| **Kernel CVE Feed** | `kernel-cve-index.json` | `ft::kernel_feed_path()` [src/dbpath.hpp:29()]() | Optional full kernel.org Linux-CNA CVE feed for `--kernel-cves-all`. |

```mermaid
graph TD
    subgraph "Natural Language Space"
        EnvOverride["Environment Override"]
        XdgData["XDG Data Home"]
        UserHome["User Home Directory"]
    end

    subgraph "Code Entity Space"
        DirFunc["ft::mithril_data_dir()"]
        OsvPath["ft::osv_index_path()"]
        NvdPath["ft::nvd_index_path()"]
        KevPath["ft::kev_index_path()"]
        EpssPath["ft::epss_index_path()"]
        KernelPath["ft::kernel_feed_path()"]
    end

    EnvOverride -->|"$MITHRIL_DB"| DirFunc
    XdgData -->|"$XDG_DATA_HOME/mithril"| DirFunc
    UserHome -->|"~/.local/share/mithril"| DirFunc

    DirFunc --> OsvPath
    DirFunc --> NvdPath
    DirFunc --> KevPath
    DirFunc --> EpssPath
    DirFunc --> KernelPath

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Sources: [src/dbpath.cpp:1-22](), [src/dbpath.hpp:1-31]()*,

---

## 2. The Compact OSV Index Format (`osv-index.mdb`)

To achieve high-performance CVE joins across ~3.9M affected-range rows without excessive memory consumption or startup latency, `mithril` uses a custom little-endian binary format named `MOS1` [docs/cve-index-format.md:1-12](). 

### On-Disk Layout

The index file is structured into four main sections:

1. **Header (64 bytes)**: Contains magic bytes `MOS1`, version flags, generation epoch timestamps, record counts, and section byte offsets [docs/cve-index-format.md:19-23]().
2. **Key Directory (`KeyDir`)**: An array of `key_count` entries [docs/cve-index-format.md:24-25]() storing `{ u32 key_off, u32 rec_off, u32 rec_count }` [docs/cve-index-format.md:27-28](). Keys are sorted ascending by byte value, enabling `O(log N)` binary searches [docs/cve-index-format.md:24-25](). The composite lookup key format is `"<eco>\x1f<pkg>"` where `0x1f` acts as a delimiter [docs/cve-index-format.md:31-33]().
3. **Records (`Records`)**: A contiguous blob of variable-length vulnerability entries referenced by the key directory [docs/cve-index-format.md:26-28](). Each vulnerability record includes ID, severity, release, summary, and version event ranges (`type` as `'i'`, `'f'`, or `'l'`) [docs/cve-index-format.md:27-28]().
4. **String Pool (`StrPool`)**: A de-duplicated store of strings prefixed by a 32-bit length (`{ u32 len, bytes }`) [docs/cve-index-format.md:29](). All string references inside records and the key directory are stored as byte offsets relative to the string pool [docs/cve-index-format.md:15-17]().

```mermaid
graph TD
    subgraph "Code Entity Space: File Layout"
        Header["Header (64 bytes) <br/> ft::OsvIndex::open"]
        KeyDir["KeyDir (key_count x 12 bytes) <br/> Binary Search Directory"]
        Records["Records Blob <br/> ft::OsvIndexEntry storage"]
        StrPool["StrPool <br/> De-duplicated string table"]
    end

    Header -->|rd32/rd64 offsets| KeyDir
    KeyDir -->|rec_off / rec_count| Records
    Records -->|*_off references| StrPool

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Sources: [docs/cve-index-format.md:13-30](), [src/osvindex.cpp:151-195]()*,

### Reading and Writing Implementation

* **Reading (`ft::OsvIndex`)**: `OsvIndex::open()` mmaps the file, verifies the `MOS1` magic bytes and layout version, and checks structural boundaries [docs/cve-index-format.md:36-41](). `OsvIndex::lookup(eco, pkg)` constructs the composite key, performs a binary search over `KeyDir`, and resolves zero-copy `std::string_view` items directly from the memory map [docs/cve-index-format.md:36-41]().
* **Writing (`ft::write_osv_index`)**: Called during `--update-db` operations [docs/cve-index-format.md:43-48](). It collects normalized rows, sorts them by composite key, interns all string payloads into a `StringPool` structure, serializes the key directory and records blob, and writes atomically using a temporary file followed by `fs::rename()` [src/osvindex.cpp:64-149]() [docs/cve-index-format.md:43-48]().

*Sources: [docs/cve-index-format.md:1-57](), [src/osvindex.cpp:1-195]()*,

---

## 3. Database Synchronization (`--fetch-db` and `--update-db`)

`mithril` provides two distinct workflows for populating or refreshing its vulnerability database:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserUpdate["User runs --update-db"]
        UserFetch["User runs --fetch-db"]
    end

    subgraph "Code Entity Space"
        UpdateFunc["ft::cve_update() <br/> src/cveupdate.cpp"]
        FetchFunc["ft::cve_fetch() <br/> src/cveupdate.cpp"]
        
        SubUpdateOSV["ft::osv_update()"]
        SubUpdateNVD["ft::nvd_update()"]
        SubUpdateKEV["ft::kev_update()"]
        SubUpdateEPSS["ft::epss_update()"]
        SubUpdateKernel["ft::kernel_feed_update()"]

        VerifySHA["SHA256SUMS Verification"]
    end

    UserUpdate --> UpdateFunc
    UpdateFunc --> SubUpdateOSV
    UpdateFunc --> SubUpdateNVD
    UpdateFunc --> SubUpdateKEV
    UpdateFunc --> SubUpdateEPSS
    UpdateFunc --> SubUpdateKernel

    UserFetch --> FetchFunc
    FetchFunc --> VerifySHA
    VerifySHA -->|"Valid"| DataDir["MITHRIL_DB Storage"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
*Sources: [src/cveupdate.hpp:1-35](), [src/cveupdate.cpp:1-100]()*,

### `--update-db` (Authoritative Rebuild Path)
* **Implemented by**: `ft::cve_update(std::string& err, bool with_kernel_feed)` [src/cveupdate.hpp:19()]().
* **Behavior**: Connects to upstream mirrors (OSV storage buckets for ecosystems like Debian, Alpine, npm, PyPI, etc., plus NVD, CISA KEV, and EPSS) via external `curl` processes [src/cveupdate.cpp:39-44](). It parses raw JSON payloads in-process, normalizes the records, and writes out the compact `osv-index.mdb` and JSON indices [docs/cve-index-format.md:43-48]().
* **Optional Feeds**: Passing `with_kernel_feed` triggers `ft::kernel_feed_update()` to download the complete kernel.org CVE feed [src/cveupdate.hpp:18-33]().

### `--fetch-db` (Prebuilt Fast Path)
* **Implemented by**: `ft::cve_fetch(std::string& err, bool with_kernel_feed)` [src/cveupdate.hpp:26()]().
* **Behavior**: Downloads precompiled database assets (`osv-index.mdb.gz`, `nvd-index.json`, `kev.json`, `epss.txt.gz`, and optionally `kernel-cve-index.json.gz`) directly from the rolling GitHub Release (`db-latest`) [src/cveupdate.hpp:21-26]() [.github/workflows/update-db.yml:51-87](). Every downloaded asset is validated against a signed or retrieved `SHA256SUMS` manifest before installation [src/cveupdate.hpp:21-26]() [.github/workflows/update-db.yml:61-62]().

*Sources: [src/cveupdate.hpp:1-35](), [src/cveupdate.cpp:1-100]()*,

---

## 4. Continuous Integration: The `update-db` Workflow

To ensure that prebuilt database releases remain fresh without requiring every user to scrape upstream feeds, repository maintenance is automated via a scheduled GitHub Actions workflow defined in `.github/workflows/update-db.yml`.

### Workflow Execution Mechanics

1. **Schedule and Triggers**: Runs automatically every Monday at 05:17 UTC (`cron: "17 5 * * 1"`) and supports manual execution (`workflow_dispatch`) [namespaces .github/workflows/update-db.yml:10-12]().
2. **Environment Setup**: Provisions an Ubuntu runner, cleans disk space to accommodate large OSV uncompressed archives, and installs dependencies (`cmake`, `g++`, `curl`, `unzip`) [.github/workflows/update-db.yml:27-35]().
3. **Compilation**: Builds `mithril` in `Release` mode using CMake [.github/workflows/update-db.yml:36-40]().
4. **Rebuild Execution**: Executes `./build/mithril --update-db --with-kernel-feed` with `MITHRIL_DB` pointing to the runner's temporary directory and supplying an optional `NVD_API_KEY` secret to mitigate rate-limiting [.github/workflows/update-db.yml:41-50]().
5. **Packaging and Checksumming**: Compresses binary and large JSON artifacts using `gzip`, copies uncompressed static indexes, and generates a SHA-256 manifest (`SHA256SUMS`) along with a timestamped `BUILD_INFO.txt` [.github/workflows/update-db.yml:51-65]().
6. **Release Publication**: Publishes or updates the rolling `db-latest` GitHub Release asset list using `softprops/action-gh-release@v2`, leaving the release unflagged as "Latest" so versioned binary releases retain primary badging [.github/workflows/update-db.yml:66-87]().

*Sources: [.github/workflows/update-db.yml:1-87](), [src/cveupdate.hpp:1-35]()*,

---

# Page: Kernel CVEs and Config Recovery

# Kernel CVEs and Context Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/kernel-config-recovery.md](docs/kernel-config-recovery.md)
- [src/kallsyms.cpp](src/kallsyms.cpp)
- [src/kallsyms.hpp](src/kallsyms.hpp)
- [src/kconfig.cpp](src/kconfig.cpp)
- [src/kconfig_infer.cpp](src/kconfig_infer.cpp)
- [src/kconfig_infer.hpp](src/kconfig_infer.hpp)
- [src/kernelcve.cpp](src/kernelcve.cpp)
- [src/kernelcve.hpp](src/kernelcve.hpp)
- [src/kernelfeed.cpp](src/kernelfeed.cpp)
- [tests/test_kconfig_recovery.py](tests/test_kconfig_recovery.py)

</details>



## Purpose and Scope

This page covers the technical implementation of Mithril’s kernel security analysis sub-system. Standard vulnerability scanners suffer from high noise rates when matching Linux kernel versions because thousands of CVEs exist per release, and most vendor kernels modify backports or compile out vulnerable subsystems. Mithril solves this via **subsystem-gated triage**: it combines a hand-curated high-signal kernel CVE checklist with robust configuration recovery. When embedded configuration (`CONFIG_IKCONFIG`) is absent—as is typical in vendor IoT firmware—Mithril infers configuration state through descending layers of evidence: on-disk configuration files, `/lib/modules` inventories, self-anchored decoding of compressed `kallsyms` symbol tables, and binary string heuristics. 

Sources: `src/kernelcve.hpp` [src/kernelcve.hpp:1-83](), `src/kconfig_infer.hpp` [src/kconfig_infer.hpp:1-75](), `src/kallsyms.hpp` [src/kallsyms.hpp:1-40](), `tests/test_kconfig_recovery.py` [tests/test_kconfig_recovery.py:1-137]().

---

## 1. Curated Kernel CVE Checklist and Gating Model

The kernel CVE scanning logic avoids noisy version-only matches by evaluating vulnerabilities against required and mitigating `CONFIG` options [src/kernelcve.hpp:1-16](). Each entry in the curated table is represented by the internal `KCve` struct, specifying mainline introduction/fix versions, impact types (such as `LPE` or `RCE`), required CONFIG options, and mitigating CONFIG options [src/kernelcve.cpp:13-22]().

The evaluation produces a `KernelCveResult` containing a tri-state outcome (`KcveState::Applicable`, `KcveState::RuledOut`, or `KcveState::Unknown`) [src/kernelcve.hpp:27-44](). Unlike standard binary gating, config knowledge is non-binary: a subsystem can be proven present (`Applicable`), proven absent (`RuledOut`), or left undetermined when evidence is incomplete (`Unknown`) [src/kernelcve.hpp:27-30]().

Diagram: Subsystem Gating Concept to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Subsystem Enabled?"] --> B["Required CONFIG Options"]
        A --> C["Mitigating CONFIG Options"]
        D["Kernel Version Range"] --> E["Exploit Feasibility"]
    end

    subgraph CodeSpace["Code Entity Space"]
        F["ft::KCve"] --> G["ft::kernel_cve_scan"]
        H["ft::KernelConfigView"] --> G
        G --> I["ft::KernelCveResult"]
        I --> J["ft::KcveState::Applicable"]
        I --> K["ft::KcveState::RuledOut"]
        I --> L["ft::KcveState::Unknown"]
    end

    B -.-> F
    C -.-> F
    D -.-> F
    H -.-> G
```
Sources: `src/kernelcve.hpp` [src/kernelcve.hpp:1-83](), `src/kernelcve.cpp` [src/kernelcve.cpp:1-94]().

---

## 2. Kernel Config Recovery and Tri-State Evidence Model

When `CONFIG_IKCONFIG` is missing from the kernel binary, Mithril accumulates configuration knowledge into a `KernelConfigView` struct [src/kernelcve.hpp:51-64](). Sources are applied in descending order of trust [docs/kernel-config-recovery.md:12-21]():

1. **On-Disk `.config`**: Recovered via `IKCONFIG` extraction or from rootfs paths like `/boot/config-*` or `/proc/config.gz`. This is authoritative (`authoritative = true`), meaning any option not explicitly enabled is considered disabled [docs/kernel-config-recovery.md:16]().
2. **Module Inventories**: `/lib/modules/<ver>/modules.builtin` and loadable `.ko` files under `/lib/modules` prove specific subsystems are built-in (`=y`) or available as modules (`=m`) [docs/kernel-config-recovery.md:17-18]().
3. **Decoded `kallsyms` Table**: Built-in symbol presence proves compilation; on complete tables, missing built-in-only symbols rule out subsystems [docs/kernel-config-recovery.md:19]().
4. **Kernel Image Strings**: Low-trust heuristic strings indicating probable presence [docs/kernel-config-recovery.md:20]().

Diagram: Config Recovery Data Flow
```mermaid
graph TD
    subgraph Filesystem["Target Filesystem"]
        A["/boot/config-*"] --> B["ft::infer_from_kconfig_text"]
        C["modules.builtin"] --> D["ft::infer_from_modules_builtin"]
        E["/lib/modules/**/*.ko"] --> F["ft::infer_from_ko_path"]
        G["Kernel Binary"] --> H["ft::decode_kallsyms"]
    end

    subgraph Inference["Inference Engine"]
        B --> I["ft::KernelConfigView"]
        D --> I
        F --> I
        H --> J["ft::Kallsyms"]
        J --> K["ft::infer_from_kallsyms"]
        K --> I
    end

    subgraph Evaluation["Gating Engine"]
        I --> L["ft::config_option_state"]
        L --> M["ft::kernel_cve_scan"]
    end
```
Sources: `src/kconfig_infer.hpp` [src/kconfig_infer.hpp:1-75](), `src/kconfig_infer.cpp` [src/kconfig_infer.cpp:1-132](), `docs/kernel-config-recovery.md` [docs/kernel-config-recovery.md:1-57]().

Hardening features (such as stack protectors, fortify source, KASLR, and unprivileged BPF defaults) are evaluated across varying kernel version aliases via `kernel_hardening()`, reporting tri-state postures (`HardState::On`, `HardState::Off`, `HardState::Absent`) [src/kconfig_infer.hpp:63-74]().

Sources: `src/kconfig_infer.hpp` [src/kconfig_infer.hpp:1-75](), `src/kconfig.cpp` [src/kconfig.cpp:40-61]().

---

## 3. Symbol Table Decoders: `kallsyms` and Token Compression

Production kernels compiled with `CONFIG_KALLSYMS=y` embed a compressed symbol table [src/kallsyms.hpp:1-10](). Because symbols are token-compressed using a 256-entry token table and length-prefixed indices, plain string sweeps fail to recover complete data [docs/kernel-config-recovery.md:58-62](). 

The self-anchoring decoder implemented in `src/kallsyms.cpp` operates on raw kernel binaries across architectures without ELF headers:
1. **Token Table Location**: Scans for `kallsyms_token_index`, validating 256 little-endian `uint16` values that start at `0` and increase strictly by small step bounds [src/kallsyms.cpp:44-59]().
2. **Name Resolution via Address Arrays**: Leverages the monotonic run of `kallsyms_addresses` or `kallsyms_offsets`, where the word immediately following equals `num_syms` [src/kallsyms.cpp:160-166]().
3. **Marker Fallback**: Uses `kallsyms_markers` for base-relative kernels where offsets are not strictly monotonic [docs/kernel-config-recovery.md:73-75]().

Every read is bounds-checked; malformed structures return `std::nullopt` to guarantee the decoder never fabricates false symbols [src/kallsyms.hpp:11-15](), [docs/kernel-config-recovery.md:76-80]().

Sources: `src/kallsyms.hpp` [src/kallsyms.hpp:1-40](), `src/kallsyms.cpp` [src/kallsyms.cpp:1-166](), `docs/kernel-config-recovery.md` [docs/kernel-config-recovery.md:58-81]().

---

## 4. Kernel.org CNA Feed Integration

In addition to the curated high-signal checklist, Mithril supports parsing vulnerability feeds from the kernel.org Common Numbering Authority (CNA) JSON records via `kernel_feed_entry_from_cna()` [src/kernelfeed.cpp:64-131](). 

The parser processes two `affected` blocks from the CNA schema:
- Default-unaffected blocks detailing explicit `[version, lessThan)` intervals per stable branch [src/kernelfeed.cpp:52-60]().
- Default-affected blocks identifying mainline introduction points (`version: "0"`, `lessThan: M`) and branch fix points (`version: F`, `lessThanOrEqual: "S.*"`), reconstructing missing interval bounds for affected stable branches [src/kernelfeed.cpp:52-111]().

These parsed entries are serialized into an on-disk index format (`write_kernel_feed_index()`) schema `mithril-kernel-cve-1` for offline CVE correlation [src/kernelfeed.cpp:134-156]().

Sources: `src/kernelfeed.cpp` [src/kernelfeed.cpp:1-156]().

---

## 5. End-to-End Execution Flow and Integration Testing

Integration tests in `tests/test_kconfig_recovery.py` validate the walker wiring, configuration precedence, and JSON report generation [tests/test_kconfig_recovery.py:1-16]() without requiring external network mirrors [tests/test_kconfig_recovery.py:62-69](). 

The test suite asserts two primary operational modes:
1. **On-Disk Configuration Recovery**: Verifies that an authoritative `/etc/kernel.config` file successfully gates CVE applicability (e.g., confirming `CVE-2021-22600` is applicable due to `CONFIG_PACKET=y`, while ruling out `CVE-2024-1086` via `CONFIG_NF_TABLES` being unset) [tests/test_kconfig_recovery.py:71-114]().
2. **Module Subsystem Inference**: Asserts that a loadable `.ko` path under `/lib/modules` rules its respective subsystem in, while leaving unrelated modular subsystems in an honest tri-state `undetermined` state rather than falsely ruling them out [tests/test_kconfig_recovery.py:116-137]().

Sources: `tests/test_kconfig_recovery.py` [tests/test_kconfig_recovery.py:1-137]().

---

# Page: Boot Security Analysis

# Boot Security Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/bootkeys/README.md](data/bootkeys/README.md)
- [src/boot.cpp](src/boot.cpp)
- [src/bootkeys.cpp](src/bootkeys.cpp)
- [src/certid.cpp](src/certid.cpp)
- [src/fdt.cpp](src/fdt.cpp)
- [tests/test_boot.py](tests/test_boot.py)
- [tools/gen_bootkeys.py](tools/gen_bootkeys.py)

</details>



The Boot Security analysis pass (`scan_boot`) inspects firmware bootloader configurations, hardware description tables, verified boot metadata, and cryptographic credential stores. It evaluates boot artifacts for weak configurations, disabled access controls, unverified kernels, and the presence of known test keys or supply-chain compromises such as PKFAIL.

Sources: [src/boot.cpp:1-10]()

---

## 1. Boot Analysis Architecture and Execution Flow

The boot analysis pass coordinates multiple artifact parsers depending on the input file type or extracted image components. It processes U-Boot environments, Flattened Device Trees (FDT/FIT), Android Verified Boot (`vbmeta` images), and UEFI Secure Boot variable stores (`EFI_SIGNATURE_LIST` / PKCS#7).

The following diagram maps high-level boot security concepts to the underlying C++ code entities and functions responsible for parsing and validation:

```mermaid
graph TD
    subcode["Code Entity Space"]
    CLI[("--boot flag / Scan Engine")] -->|Calls| ScanBoot["scan_boot()"]
    ScanBoot -->|Dispatches| UBoot["parse_env_lines() / parse_env_raw()"]
    ScanBoot -->|Dispatches| FDT["parse_fdt() / fdt_is_fit()"]
    ScanBoot -->|Dispatches| AVB["vbmeta / cert_from_any()"]
    ScanBoot -->|Dispatches| UEFI["certs_in_efi_signature_list()"]
    UBoot -->|Analyzes| Cmdline["analyze_bootargs()"]
    FDT -->|Analyzes| Cmdline
    AVB -->|Matches| Corpus["known_signing_key() / known_cert()"]
    UEFI -->|Matches| Corpus
```
*Figure 1: Boot security analysis architecture mapping conceptual analysis tasks to code entities.*

Sources: [src/boot.cpp:1-10](), [src/fdt.cpp:46-113](), [src/certid.cpp:71-144]()

---

## 2. Kernel Command-Line Analysis

The shared kernel command-line analyzer (`analyze_bootargs`) evaluates boot arguments extracted either from U-Boot environment variables (`bootargs`) or from device tree `/chosen` nodes. It flags security risks such as interactive root shells spawned at boot, disabled security modules, and debug settings.

```mermaid
graph TD
    Input["std::string_view args"] --> CheckInit{"contains init=/bin/sh"}
    CheckInit -->|Yes| EmitInit["Emit cmdline-init-shell (high)"]
    Input --> CheckSingle{"contains single / S / 1"}
    CheckSingle -->|Yes| EmitSingle["Emit cmdline-single-user (high)"]
    Input --> CheckSELinux{"contains selinux=0 / enforcing=0"}
    CheckSELinux -->|Yes| EmitSELinux["Emit cmdline-selinux-off (medium)"]
    Input --> CheckAVBState{"contains verifiedbootstate=orange/red"}
    CheckAVBState -->|Yes| EmitAVB["Emit cmdline-avb-state (medium)"]
    Input --> CheckSerial{"contains console=ttyS / ttyUSB"}
    CheckSerial -->|Yes| EmitSerial["Emit cmdline-serial-console (info)"]
```
*Figure 2: Control flow of the `analyze_bootargs` function evaluating kernel command-line flags.*

Key checks performed within `analyze_bootargs`:
- **Interactive Shells**: Detects `init=/bin/sh`, `init=/bin/bash`, `init=/bin/busybox`, or `rdinit=/bin/sh`, emitting a `high` severity finding (`cmdline-init-shell`) [src/boot.cpp:52-56]().
- **Single-User Mode**: Detects ` single`, ` S `, or trailing ` S`, emitting `cmdline-single-user` (`high`) [src/boot.cpp:58-62]().
- **Mandatory Access Control**: Detects `selinux=0`, `enforcing=0`, or `androidboot.selinux=permissive`, emitting `medium` severity findings [src/boot.cpp:63-70]().
- **Verified Boot State**: Detects non-green Android Verified Boot states (`orange`, `red`, `yellow`) [src/boot.cpp:71-76]().
- **Debug and Serial Consoles**: Identifies verbose logging options (`earlyprintk`, `earlycon`, `debug`, `loglevel=8`) and serial console assignment (`console=ttyS`, `console=ttyUSB`, etc.) [src/boot.cpp:77-89]().

Sources: [src/boot.cpp:47-90]()

---

## 3. U-Boot Environment Analysis

U-Boot environments are parsed via two distinct pathways depending on whether they originate from decoded text exports (`moria`'s `uboot-env.txt`) or raw binary storage regions [src/boot.cpp:3-5]():

1. **`parse_env_lines`**: Processes newline-separated `key=value` streams. It splits each line at the first `=` character to populate key-value pairs [src/boot.cpp:95-109]().
2. **`parse_env_raw`**: Iterates through binary buffers, testing potential header layouts (no header, 4-byte CRC header, or 4-byte CRC plus redundancy byte) followed by NUL-separated `key=value` entries terminated by an empty entry [src/boot.cpp:114-141](). Variables are validated to ensure keys consist strictly of alphanumeric characters and underscores [src/boot.cpp:115-136]().

Variables containing passwords (`security_password`, `passwd`, `bootpw`) are inspected against `is_weak_password`, which performs case-insensitive matching against a compiled list of default or weak credentials (`root`, `admin`, `password`, `1234`, `uboot`, etc.) [src/bootkeys.cpp:14-35]().

Sources: [src/boot.cpp:92-141](), [src/bootkeys.cpp:14-35]()

---

## 4. Device Tree and FIT Verified Boot

Device trees (FDT/DTB) are parsed by `parse_fdt`, which validates the FDT magic number (`0xD00DFEED`), version constraints (versions 2 through 17), and token structures (`FDT_BEGIN_NODE`, `FDT_PROP`, `FDT_END`) [src/fdt.cpp:10-113]().

- **Hardware Fingerprinting**: Extracts root properties such as model and compatible strings to fingerprint target hardware [tests/test_boot.py:27-34]().
- **`/chosen` Node**: Extracts the `bootargs` property and passes it directly to `analyze_bootargs` [src/boot.cpp:47-90]().
- **FIT Image Verification**: `fdt_is_fit` inspects the FDT node tree for the presence of an `/images` path, indicating a Flattened Image Tree (FIT) container [src/fdt.cpp:115-120](). The analysis checks whether kernel and device tree components enforce signature verification via `/signature` nodes and `required` attributes [tests/test_boot.py:35-81]().

Sources: [src/fdt.cpp:1-120](), [src/boot.cpp:47-90]()

---

## 5. Android Verified Boot (AVB) and UEFI Secure Boot Stores

Cryptographic materials extracted from AVB `vbmeta` partitions, PKCS#7 structures, and UEFI Secure Boot variable stores (`EFI_SIGNATURE_LIST`) are processed by `certid.cpp` [src/certid.cpp:1-146]().

- **`cert_fingerprint`**: Computes the SHA-256 hash of DER-encoded certificates and truncates them to 32 hex characters for corpus lookup [src/certid.cpp:71-74]().
- **`certs_in_efi_signature_list`**: Iterates through UEFI signature database binary blobs (`db`, `dbx`, `PK`, `KEK`), verifying `EFI_CERT_X509_GUID` ownership headers and extracting embedded DER-encoded X.509 certificates [src/certid.cpp:76-101]().
- **`cert_from_pkcs7`**: Walks DER-encoded PKCS#7 `SignedData` structures to extract embedded signing certificates from attribute slots [src/certid.cpp:103-119]().
- **`cert_from_any`**: Automatically detects and parses PEM-encoded certificates, base64-encoded bundles, or bare DER sequences [src/certid.cpp:121-144]().

Extracted key fingerprints are queried against the built-in reference corpus using `known_signing_key` and `known_cert` to identify vulnerable test keys and supply-chain flaws [src/bootkeys.cpp:37-47]().

Sources: [src/certid.cpp:1-146](), [src/bootkeys.cpp:37-47]()

---

## 6. Boot-Key Reference Corpus

Mithril embeds a static reference corpus of known insecure boot keys, test certificates, and supply-chain compromise artifacts (such as the PKFAIL test Platform Key) [data/bootkeys/README.md:1-36](). 

- **Corpus Generation**: The Python script `tools/gen_bootkeys.py` processes raw assets stored in `data/bootkeys/` (subdirectories `aosp-avb`, `aosp-signing`, and `pkfail`) and generates `src/bootkeys_corpus.inc` [tools/gen_bootkeys.py:1-128]().
- **Compiled-in Tables**: The generated include file defines `kAvbKeys` (keyed by AVB public-key blob SHA-256 prefixes) and `kCerts` (keyed by DER certificate SHA-256 prefixes) as `constexpr` tables [src/bootkeys.cpp:20-27]().
- **Zero Runtime Dependencies**: Because the corpus is compiled directly into the binary, scans execute entirely offline without external lookup tables or network connections [data/bootkeys/README.md:3-5]().

Sources: [data/bootkeys/README.md:1-36](), [src/bootkeys.cpp:1-49](), [tools/gen_bootkeys.py:1-128]()

---

# Page: Public-Key Weakness Analysis

# Public-Key Weakness Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bigint.cpp](src/bigint.cpp)
- [src/derkey.cpp](src/derkey.cpp)
- [src/derkey.hpp](src/derkey.hpp)
- [src/pubkey.cpp](src/pubkey.cpp)
- [tests/test_der_keys.py](tests/test_der_keys.py)
- [tests/test_keys.py](tests/test_keys.py)

</details>



This page details section 3.5 of the `mithril` codebase, covering the subsystem responsible for detecting, parsing, and analyzing cryptographic public and private keys embedded within firmware images and file systems. This includes raw DER binary scans, PEM-encoded certificate and public key extraction, disclosure matching against a curated corpus of known-bad keys, Return of Coppersmith's Attack (ROCA) vulnerability checks, and advanced cryptographic factoring passes (Fermat, Wiener, and batch-GCD).

Sources: `[src/derkey.hpp:1-33]`, `[src/pubkey.cpp:1-8]`, `[src/bigint.cpp:1-12]`

---

## 1. Raw DER and PEM Key Parsing

Firmware analysis requires locating keys that lack surrounding text anchors or PEM headers. `mithril` implements a dual strategy: text-anchored PEM/SSH extraction [[src/pubkey.cpp:1-8]] and structural ASN.1 DER parsing for raw binary streams [[src/derkey.hpp:1-17]].

### Structural DER Parsing (`derkey.cpp`)
The scanner bypasses traditional keyword heuristics for raw binaries by searching for ASN.1 DER structures. It uses an Aho-Corasick automaton to identify key anchors, followed by a strict bounds-checked Tag-Length-Value (TLV) traversal [[src/derkey.cpp:1-12]]. 

The `Tlv` structure [[src/derkey.cpp:29-34]] tracks tags, body offsets, lengths, and end boundaries:
```cpp
struct Tlv {
    uint8_t tag = 0;
    size_t body = 0;  // offset of the content
    size_t len = 0;   // content length
    size_t end = 0;   // body + len (offset just past this TLV)
};
```
The helper function `tlv()` [[src/derkey.cpp:40-63]] parses definite-length DER encodings, explicitly rejecting indefinite forms and length fields exceeding 4 bytes to prevent integer overflows and out-of-bounds reads via the bounds-checked `Reader` abstraction.

Supported DER private key layouts include:
* **PKCS#8 (`PrivateKeyInfo`)**: `SEQ { INTEGER 0, AlgId SEQ { OID [, params] }, OCTET STRING }` [[src/derkey.cpp:4-7]]
* **PKCS#1 (`RSAPrivateKey`)**: `SEQ { INTEGER 0, INTEGER n, INTEGER e, ... }` containing exactly 9 integers [[src/derkey.cpp:4-7]]
* **SEC1 (`ECPrivateKey`)**: `SEQ { INTEGER 1, OCTET STRING d, [0] params, [1] pubkey }` [[src/derkey.cpp:4-7]]

### PEM and SubjectPublicKeyInfo Parsing (`pubkey.cpp`)
For text-anchored PEM blocks, certificates, and SSH keys, `pubkey.cpp` decodes base64 content and parses `SubjectPublicKeyInfo` (SPKI) structures [[src/pubkey.cpp:1-7]]. Functions such as `parse_spki()` [[src/pubkey.cpp:122-155]] and `parse_cert()` [[src/pubkey.cpp:160-179]] extract algorithm identifiers, curve OIDs (`OID_RSA`, `OID_EC`, `OID_ED25519`, etc.) [[src/pubkey.cpp:60-68]], and public modulus components `n` and `e` [[src/pubkey.cpp:106-118]].

```mermaid
graph TD
    A["FirmwareImage"] --> B["Reader::at"]
    B --> C["scan_der_private_keys"]
    C --> D["tlv"]
    D --> E{"Classify"}
    E -->|PKCS#8| F["pkcs8_label"]
    E -->|PKCS#1| G["RSAPrivateKey Parser"]
    E -->|SEC1| H["ECPrivateKey Parser"]
    F --> I["Finding: der-private-key"]
    G --> I
    H --> I

    subgraph "Code Entity Space"
    C
    D
    F
    end
```
*Figure 1: DER Parsing and Classification Data Flow.*

Sources: `[src/derkey.hpp:1-33]`, `[src/derkey.cpp:1-172]`, `[src/pubkey.cpp:1-179]`

---

## 2. Known-Bad Key Corpus and Disclosure Detection

`mithril` checks discovered public keys against a vendored corpus of known compromised, default, or weak keys (such as the Rapid7 `ssh-badkeys` dataset and insecure Vagrant keys) stored under `data/keycorpus/` [[tests/test_keys.py:38-44]].

When keys are discovered in firmware paths (e.g., `etc/ssh/ssh_host_rsa_key.pub` or `root/.ssh/authorized_keys`), they are classified as `leaked-key` findings [[tests/test_keys.py:140-152]]. The analysis categorizes these findings based on their deployment context—distinguishing between host keys and authorized user keys—to convey proper operational impact [[tests/test_keys.py:9-10]].

Sources: `[tests/test_keys.py:1-180]`

---

## 3. Algorithmic Weakness Analysis: ROCA and Factoring

Beyond credential disclosure, `mithril` performs structural and mathematical analysis on RSA moduli to detect cryptographic weaknesses [[tests/test_keys.py:11-17]].

### Big Unsigned Integer Arithmetic (`bigint.cpp`)
To support offline factorization and modular arithmetic without external heavy cryptographic dependencies, `mithril` implements a minimal in-tree big unsigned integer library, `BigUint` (`bigint.hpp` / `bigint.cpp`) [[src/bigint.cpp:1-11]]. 

A key performance optimization in `BigUint` is the implementation of Stein's binary GCD algorithm (`BigUint::gcd`) [[src/bigint.cpp:190-202]]:
```cpp
BigUint BigUint::gcd(BigUint a, BigUint b) {
    // Binary (Stein's) GCD: only shifts and subtraction, no division...
```
Standard Euclidean GCD requires repeated division (`divmod`), whose bit-by-bit long division costs $\mathcal{O}(\text{bits})$ per step, compounding into $\mathcal{O}(\text{bits}^3)$ per GCD invocation. When running batch-GCD checks across hundreds of 2048-bit moduli in a CA certificate bundle, naive Euclidean GCD caused multi-minute hangs [[src/bigint.cpp:190-202]]. Stein's binary GCD relies exclusively on bit shifts and subtractions, mitigating this bottleneck.

### Weakness Passes
1. **ROCA Detection (CVE-2017-15361)**: Checks if an RSA modulus $n$ lands in the vulnerable subgroup for ROCA small primes ($n \pmod p \equiv 0$ for specific residue structures) [[tests/test_keys.py:41-42, 106-118]].
2. **Fermat Factoring**: Attempts to factor moduli where prime factors $p$ and $q$ are closely spaced [[tests/test_keys.py:158-161]].
3. **Wiener's Attack**: Detects small private exponents $d$ via continued fraction expansions on public exponents $e$ [[tests/test_keys.py:163-173]].
4. **Batch-GCD**: Computes pairwise GCDs across all collected public moduli in a firmware image to identify shared prime factors caused by defective entropy sources [[tests/test_keys.py:174-180]].

```mermaid
graph TD
    A["PublicKey Collection"] --> B["BigUint::gcd"]
    B --> C{"Batch-GCD Match?"}
    C -->|Yes| D["Finding: shared-prime-modulus"]
    A --> E["ROCA Residue Check"]
    E -->|Matches Subgroup| F["Finding: roca-key"]
    A --> G["Fermat / Wiener Check"]
    G -->|Factors Found| H["Finding: weak-rsa-factorable"]

    subgraph "Code Entity Space"
    B
    BigUint["ft::BigUint"]
    end
```
*Figure 2: Algorithmic Weakness Analysis Pipeline.*

Sources: `[src/bigint.cpp:1-202]`, `[tests/test_keys.py:41-180]`

---

## 4. Integration, Testing, and Safety Guarantees

The public-key weakness analysis subsystem is validated by automated integration test suites:
* `tests/test_der_keys.py`: Validates raw DER private-key extraction across RSA (PKCS#1 & PKCS#8), EC (SEC1 & PKCS#8), Ed25519, Ed448, X25519, and X448 formats [[tests/test_der_keys.py:1-22]]. It includes false-positive assertions against valid X.509 v3 certificates (including serial number `0` edge cases) and random byte payloads, alongside truncation fuzzing for crash safety [[tests/test_der_keys.py:13-20]].
* `tests/test_keys.py`: Validates disclosure matching, ROCA modulus generation, Fermat/Wiener factoring triggers, and batch-GCD recovery [[tests/test_keys.py:1-24]].

Sources: `[tests/test_der_keys.py:1-142]`, `[tests/test_keys.py:1-180]`

---

# Page: License Identification

# License Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/human.hpp](src/human.hpp)
- [src/license.cpp](src/license.cpp)
- [tests/test_licenses.py](tests/test_licenses.py)

</details>



## Purpose and Scope
This page details the implementation of the license identification analysis pass within `mithril`. The license detection engine scans IoT/firmware filesystems for SPDX identifiers in source files, structural license files (`COPYING`, `LICENSE`, `NOTICE`), and decompressed archive blobs. It performs text-based heuristic matching, family disambiguation, confidence tier assignment, and report aggregation for both human-readable outputs and machine-readable JSON/SBOM formats.

Sources: [`src/license.cpp:1-141](), [`src/human.hpp:1-23](), [`tests/test_licenses.py:1-103]()

---

## Path Filtering and License Discovery
Before running heuristic text matching across an entire firmware tree, `mithril` filters files to identify potential license containers or source files carrying SPDX tags. The filtering logic is split into basename verification and ancestor directory traversal.

### Key Functions
- `ft::is_license_filename(std::string_view base)`: Evaluates whether a file basename matches known license naming conventions (`license`, `licence`, `copying`, `notice`, `copyright`, `unlicense`, `eula`), checking exact matches, prefixes, and `.license` extensions [src/license.cpp:23-35]().
- `ft::is_license_path(std::string_view relpath)`: Traverses all ancestor directory components of a relative path. This handles nested trees like `LICENSES/` or unpacked blobs generated by `moria` (e.g., `NOTICE.xml.gz.extracted/0x0-gzip/decompressed`), ensuring license text files nested under matching directories or suffixes are correctly matched [src/license.cpp:37-55]().

```mermaid
graph TD
    sub5["Path Filtering Space"]
    NodeRelPath["RelPathInput"] --> NodeIsLicPath["ft::is_license_path"]
    NodeIsLicPath --> NodeLoop["IteratePathComponents"]
    NodeLoop --> NodeComp["ExtractComponent"]
    NodeComp --> NodeIsLicFile["ft::is_license_filename"]
    NodeIsLicFile -->|Match| NodeTrue["ReturnTrue"]
    NodeIsLicFile -->|NoMatch| NodeLoop

    classDef default font-family:monospace;
    Sources: "src/license.cpp:23-55"
```

Sources: [`src/license.cpp:23-55]()

---

## License Text Identification and Disambiguation
Once a target file is selected, `ft::identify_license_text(std::span<const uint8_t> data)` extracts text up to a 16 MiB bounded prefix to protect against pathological large files (such as aggregated Android `NOTICE` blobs) [src/license.cpp:59-65]().

### Disambiguation Logic
The engine uses substring matching via `std::string_view::find` to detect specific license identifiers and handle complex family disambiguations:
- **GNU Family**: Disambiguates between `AGPL-3.0`, `LGPL-3.0`, `GPL-3.0`, `LGPL-2.1`, `LGPL-2.0`, `GPL-2.0`, and `GPL-1.0` using dated title lines [src/license.cpp:83-97](). Specifically, it distinguishes the all-caps title `GNU LIBRARY GENERAL PUBLIC LICENSE` (LGPL-2.0) from mixed-case preamble references to avoid false positives [src/license.cpp:78-85]().
- **Permissive and Proprietary Licenses**: Detects `Apache-2.0`, `MPL-2.0`, `MPL-1.1`, `EPL-2.0`/`EPL-1.1`, `CDDL-1.0`, `Artistic-2.0`/`1.0`, `Python-2.0`, `OpenSSL`, `BSL-1.0`, `OFL-1.1`, `Libpng`, `Sleepycat`, `X11`, `CC-BY-*`, `NCSA`, `curl`, `MIT`, `ISC`, `BSD-4-Clause`, `BSD-3-Clause`, `BSD-2-Clause`, `PostgreSQL`, `Zlib`, and `Unlicense` [src/license.cpp:98-141]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    NodeData["std::span<const uint8_t> data"] --> NodeAsSv["ft::as_sv"]
    NodeAsSv --> NodeCap["Slice 16MiB Prefix"]
    NodeCap --> NodeIdentify["ft::identify_license_text"]
    NodeIdentify --> NodeGnu["GNU Family Check"]
    NodeIdentify --> NodePermissive["Permissive & BSD Check"]
    NodeGnu --> NodeAdd["ft::vector<std::string> out"]
    NodePermissive --> NodeAdd

    classDef default font-family:monospace;
    Sources: "src/license.cpp:59-141"
```

Sources: [`src/license.cpp:59-141]()

---

## Confidence Tiers and Report Aggregation
Licenses identified during scanning are categorized into confidence tiers depending on their discovery mechanism:
- **Validated**: Explicit SPDX tags embedded directly in source files (e.g., `// SPDX-License-Identifier: MIT`) [tests/test_licenses.py:50-52]().
- **Structural**: Heuristic matches derived from whole-file analysis of license files like `COPYING` or `NOTICE` [tests/test_licenses.py:50-55]().

### JSON and Human-Readable Aggregation
In JSON reports (`-j --licenses`), the output includes a `licenses` array where each entry aggregates the license identifier, `count`, `confidence_tier`, and a complete `paths` array listing every file location associated with that license [tests/test_licenses.py:43-69]().

For human-readable terminal output (`ft::emit_report_human`), the summary defaults to license counts and hints at the `--license-paths` flag [tests/test_licenses.py:72-80](). When `--license-paths` is enabled, the renderer expands the view to display one row per (license, file) pair grouped by identifier [src/human.hpp:15-21](), [tests/test_licenses.py:82-92]().

| Output Mode | Flag | File Path Display | Aggregation Level |
| :--- | :--- | :--- | :--- |
| **JSON** | `-j` | Full `paths` array included | Aggregated by license ID |
| **Human (Default)** | `--licenses` | Omitted (shows hint) | Aggregated count summary |
| **Human (Verbose/Paths)** | `--license-paths` | Expanded per-file rows | One row per (license, file) |

Sources: [`src/human.hpp:15-21](), [`tests/test_licenses.py:40-92]()

---

## Integration and Testing
The license identification pass is verified by the integration test suite in `tests/test_licenses.py` [tests/test_licenses.py:1-102](). The test runner creates a temporary directory structure containing:
1. A `COPYING` file with GPL-2.0 text [tests/test_licenses.py:30-31]().
2. A `NOTICE` file with Apache-2.0 text [tests/test_licenses.py:32-33]().
3. Source files (`src/main.c`, `src/util.c`) embedding `// SPDX-License-Identifier: MIT` [tests/test_licenses.py:36-39]().

It then executes `mithril -j --licenses` and asserts that:
- All three licenses (`GPL-2.0`, `Apache-2.0`, `MIT`) are correctly identified [tests/test_licenses.py:46-49]().
- `MIT` is assigned the `validated` confidence tier, while `GPL-2.0` receives `structural` [tests/test_licenses.py:50-56]().
- The JSON `paths` array accurately lists both source files for `MIT` [tests/test_licenses.py:58-70]().
- Human output correctly toggles file path expansion when `--license-paths` is supplied [tests/test_licenses.py:72-92]().

Sources: [`tests/test_licenses.py:1-103]()

---

# Page: Reporting and Output

# Reporting and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/report.hpp](src/report.hpp)

</details>



## Purpose and Scope

This page provides a high-level overview of the report data model and output formatting architecture in `mithril`. The reporting layer is responsible for aggregating results from all enabled analysis passes (secrets, SBOM, CVEs, licenses, boot security, and cryptographic key weaknesses) into a unified, pass-agnostic data structure, and subsequently emitting them in human-readable or machine-parsable formats.

For deep technical details on specific output modalities, refer to the child pages:
- [Human-Readable Reports](#4.1) — covers `emit_report_human`, colorization, tabular layouts, high-signal gating, deduplication, and hardening state displays.
- [JSON and SBOM Output](#4.2) — covers JSON report emission and CycloneDX/SPDX file outputs enabled via `-C`.

Sources: `[src/report.hpp:1-93]()`

---

## The Report Data Model

The core reporting architecture centers around the `Report` struct defined in `[src/report.hpp:39-81]()`. When `scan_path` [src/report.hpp:89-91]() executes across a target file or directory tree, it populates this structure regardless of which analysis passes are active. 

```mermaid
graph TD
    sub5["Analysis Passes"]
    sub5 -->|"Populates"| n0["ft::Report [src/report.hpp:39]"]
    n0 -->|"Passes"| n1["ft::Passes [src/report.hpp:22]"]
    n0 -->|"Tracks Hits"| n2["ft::Hit [src/report.hpp:34]"]
    n2 -->|"Path & Finding"| n3["Finding [src/finding.hpp]"]
    n0 -->|"Result Vectors"| n4["Secrets / Notable / Licenses / Boot / Keys"]
    n0 -->|"Components & CVEs"| n5["Components & CveMatch"]

    classDef default font-family:monospace;
```
*Figure 1: Report Data Model Hierarchy and Pass Association.*

Sources: `[src/report.hpp:22-81]()`, `[src/report.hpp:89-91]()`

### Key Report Fields

The `Report` structure acts as a centralized sink for all scanner output data:
- **Scan Context**: `root`, `is_dir`, `file_count`, `bytes_scanned`, and environment context like `distro_id` and `distro_version` `[src/report.hpp:40-47]()`.
- **Kernel Context**: `kernel_version`, `has_kconfig`, `kcv`, and configuration metadata `[src/report.hpp:50-54]()`.
- **Finding Vectors**: Typed vectors containing `Hit` elements for content secrets, path-based notable files, licenses, boot findings, and weak keys `[src/report.hpp:56-65]()`.
- **Cryptographic Analysis**: `rsa_moduli` storing RSA public key details for cross-file batch-GCD shared-prime analysis `[src/report.hpp:67-77]()`.
- **Diagnostics**: `errors` tracking files that could not be read `[src/report.hpp:79-80]()`.

Sources: `[src/report.hpp:39-81]()`

---

## Execution Flow and Output Assembly

The execution pipeline transitions from raw file traversal and rule matching to structured aggregation, followed by rendering into the requested output destination.

```mermaid
graph TD
    sub6["CLI Entry & Main"]
    sub6 -->|"Invokes"| n6["ft::scan_path [src/report.hpp:89]"]
    n6 -->|"Walks Tree"| n7["Passes Evaluation"]
    n7 -->|"Aggregates"| n8["ft::Report [src/report.hpp:39]"]
    n8 -->|"Branch"| n9["emit_report_human [Child #4.1]"]
    n8 -->|"Branch"| n10["JSON & SBOM Output [Child #4.2]"]

    classDef default font-family:monospace;
```
*Figure 2: Execution and Report Emission Flow.*

Sources: `[src/report.hpp:22-93]()`

---

## Child Pages

For specific implementation details on how reports are formatted and surfaced to users or automated pipelines, consult the following child pages:

- **4.1 [Human-Readable Reports](#4.1)**: Details terminal emission (`emit_report_human`), color configurations, tabular presentations, high-signal filtering, deduplication mechanisms, and hardening state reporting.
- **4.2 [JSON and SBOM Output](#4.2)**: Details structured JSON serialization and CycloneDX/SPDX standard SBOM document generation triggered via CLI flags such as `-C`.

Sources: `[src/report.hpp:1-93]()`

---

# Page: Human-Readable Reports

# Human-Readable Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/human.cpp](src/human.cpp)
- [src/human.hpp](src/human.hpp)
- [tests/test_licenses.py](tests/test_licenses.py)

</details>



This page documents the implementation of human-readable report generation (`emit_report_human`) in `mithril`. While JSON remains the default machine-facing output format, `mithril` provides an optionally-colored, aligned text view designed for terminal inspection. This renderer produces a compact one-line summary, structured finding tables, and a run-statistics footer.

---

## Formatting Engine and ANSI Styling

The human-readable report subsystem is anchored in `src/human.hpp` [src/human.hpp:1-23]() and implemented in `src/human.cpp` [src/human.cpp:1-182](). It manages terminal capabilities through the `Ansi` internal struct, which conditionally emits escape sequences based on the `color` flag passed to `emit_report_human` [src/human.cpp:14-23]().

The styling system maps confidence tiers to specific ANSI colors via `tier_color()` [src/human.cpp:26-30]():
- **Validated** confidence (checksum-verified) uses green [src/human.cpp:27]().
- **Structural** confidence uses cyan [src/human.cpp:28]().
- Lower confidence tiers fall back to yellow [src/human.cpp:29]().

Text alignment and truncation are handled by `pad()` [src/human.cpp:32-35]() and `clip_to()` [src/human.cpp:37-41](). Long values (such as kernel command lines) are tail-truncated with `...` at a default width of `kValueWidth` (200 characters), unless overridden by the `-v`/`--verbose` flag which disables truncation entirely [src/human.cpp:43-45]().

```mermaid
graph TD
    "ReportInput" --> "emit_report_human"
    "emit_report_human" --> "AnsiStruct"
    "AnsiStruct" --> "tier_color"
    "tier_color" --> "Validated[Green]"
    "tier_color" --> "Structural[Cyan]"
    "tier_color" --> "Pattern[Yellow]"
    "emit_report_human" --> "clip_to"
    "clip_to" --> "VerboseCheck{verbose}"
    "VerboseCheck" -->|True| "FullValue"
    "VerboseCheck" -->|False| "Truncated[200chars]"
```
*Sources: [src/human.hpp:1-23](), [src/human.cpp:14-53]()*

---

## Report Sections and Pass Renderers

The report emission function sequences its output according to active analysis passes (`Passes`) stored in the `Report` structure [src/human.cpp:49-54](). Each pass contributes specific formatting blocks:

### Secrets Pass
When `passes.secrets` is enabled [src/human.cpp:57](), the renderer calculates total secrets and checksum-validated secrets [src/human.cpp:58-68](). If findings exist, it computes column widths (`wtype`, `wtier`, `wloc`) dynamically and prints an aligned table containing finding type, confidence tier, location (`path@offset`), and labels [src/human.cpp:70-98](). If no secrets are found, it emits a green `no secrets found` notice [src/human.cpp:99-104]().

### Notable Files and SBOM Components
Notable files (discovered via secret path rules or SBOM kernel configurations) are rendered under `passes.secrets || passes.sbom` with cyan type headers [src/human.cpp:108-127](). 
The SBOM component table (`passes.sbom`) lists components with name, version, source, and package URL (`purl`) [src/human.cpp:130-163]().

### CVE Matching and High-Signal Gating
The CVE pass (`passes.cve`) implements high-signal gating by default [src/human.cpp:170-181](). To prevent terminal fatigue from flat dumps of range matches, findings are filtered and scored upfront. Rows are evaluated via `cve_is_high_signal(m)` [src/human.cpp:179]()—retaining entries flagged as KEV (Known Exploited Vulnerabilities), high CVSS base score ($\ge 9.0$), or high EPSS ($\ge 0.10$), sorted worst-first. The complete list remains accessible via JSON output or specific CLI flags.

### License Pass and Path Expansion
The license report aggregates identifiers and counts. By default, human output shows summary counts and hints at the availability of `--license-paths` [tests/test_licenses.py:72-80](). When `--license_paths` (`license_paths = true`) is specified, the renderer expands the output to list every file location associated with each license on individual rows [src/human.hpp:15-17](), [tests/test_licenses.py:82-91]().

```mermaid
graph TD
    "PassesConfig" --> "SecretsPass[passes.secrets]"
    "PassesConfig" --> "SbomPass[passes.sbom]"
    "PassesConfig" --> "CvePass[passes.cve]"
    "PassesConfig" --> "LicensePass[passes.licenses]"
    
    "SecretsPass" --> "RenderSecretsTable"
    "SbomPass" --> "RenderComponentTable"
    "CvePass" --> "GateHighSignal[cve_is_high_signal]"
    "LicensePass" --> "LicensePathsCheck{license_paths}"
    
    "LicensePathsCheck" -->|True| "ExpandFileRows"
    "LicensePathsCheck" -->|False| "AggregateCountSummary"
```
*Sources: [src/human.cpp:57-182](), [tests/test_licenses.py:72-91]()*

---

# Page: JSON and SBOM Output

# JSON and SBOM Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/json.cpp](src/json.cpp)
- [src/sbom_emit.cpp](src/sbom_emit.cpp)

</details>



## Purpose and Scope
This page details the implementation of machine-readable reporting and Software Bill of Materials (SBOM) generation within `mithril`. It covers the JSON report structure schema (`src/json.cpp`), provenance encoding, and standard SBOM document emitters for CycloneDX 1.5 and SPDX 2.3 (`src/sbom_emit.cpp`).

Sources: `[src/json.cpp:1-190]()`, `[src/sbom_emit.cpp:1-119]()`

---

## JSON Report Architecture and Schema

The JSON report emission engine serializes the aggregate `Report` structure into a single structured JSON payload. Schema versioning is enforced via a compile-time constant `MT_SCHEMA_VERSION` which is incremented upon breaking alterations to field names or shapes.

### Key Serialization Primitives
Serialization utilizes lightweight key-value formatting helpers implemented in an anonymous namespace:
* `kv_str`: Appends an escaped string key-value pair `[src/json.cpp:16-24]()`.
* `kv_num`: Appends a numeric key-value pair `[src/json.cpp:26-33]()`.
* `kv_bool`: Appends a boolean key-value pair `[src/json.cpp:35-42]()`.

Complex types are handled by specialized visitor functions:
* `emit_hit`: Serializes a secret or file pattern match (`Hit`), including offset, size, confidence tier, and evidence `[src/json.cpp:45-60]()`.
* `emit_component`: Serializes SBOM components (`Component`), emitting names, version strings, purls, CPEs, and provenance metadata `[src/json.cpp:62-78]()`.
* `emit_cve`: Serializes vulnerability matches (`CveMatch`), incorporating CVSS scores, KEV status, and EPSS probabilities `[src/json.cpp:80-107]()`.

```
+-------------------------------------------------------+
|                 Natural Language Space                |
|  (Report JSON Serialization & Summary Generation)     |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                  Code Entity Space                    |
|  - emit_report_json() [src/json.cpp:165]              |
|  - make_summary()     [src/json.cpp:109]              |
|  - emit_hit()         [src/json.cpp:45]               |
|  - emit_component()   [src/json.cpp:62]               |
|  - emit_cve()         [src/json.cpp:80]               |
+-------------------------------------------------------+
```

*Figure 1: Natural Language to Code Entity Mapping for JSON Reports*

Sources: `[src/json.cpp:11-107](), [src/json.cpp:165-190]()`

---

## Report Summary Construction

The `make_summary` function aggregates scan metrics across all enabled passes (`secrets`, `sbom`, `cve`, `licenses`, `boot`, `keys`) to produce a high-level natural language summary string included in the root JSON object.

| Pass Condition | Metric Tracked | Code Reference |
|----------------|----------------|----------------|
| `passes.secrets` | Total secrets, validated secrets count, notable files | `[src/json.cpp:111-121]()` |
| `passes.sbom` | Discovered component count | `[src/json.cpp:122-126]()` |
| `passes.cve` | Matched CVEs, applicable kernel CVEs | `[src/json.cpp:127-137]()` |
| `passes.licenses` | Unique SPDX license identifiers | `[src/json.cpp:138-146]()` |
| `passes.boot` | Boot security findings count | `[src/json.cpp:147-151]()` |
| `passes.keys` | Public-key weakness findings count | `[src/json.cpp:152-156]()` |

Sources: `[src/json.cpp:109-161]()`

---

## CycloneDX and SPDX SBOM Emission

When invoked with SBOM export flags, `mithril` bypasses standard human-readable formatters to emit standards-compliant SBOM files using `src/sbom_emit.cpp`.

```
+-------------------------------------------------------+
|                 Natural Language Space                |
|       (CycloneDX and SPDX SBOM Document Generation)   |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                  Code Entity Space                    |
|  - emit_cyclonedx()   [src/sbom_emit.cpp:30]          |
|  - emit_spdx()        [src/sbom_emit.cpp:74]          |
|  - utc_now()          [src/sbom_emit.cpp:19]          |
|  - quoted()           [src/sbom_emit.cpp:12]          |
+-------------------------------------------------------+
```

*Figure 2: Natural Language to Code Entity Mapping for SBOM Emission*

### CycloneDX 1.5 Output (`emit_cyclonedx`)
The `emit_cyclonedx` function constructs a JSON-formatted CycloneDX 1.5 document. Components include standard fields alongside custom `properties` blocks embedding internal metadata such as source confidence, origin paths, and detection mechanisms.

```cpp
// Example schema layout produced by emit_cyclonedx
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.5",
  "version": 1,
  "metadata": {
    "tools": [{"vendor": "mithril", "name": "mithril", "version": "..."}]
  },
  "components": [...]
}
```

Sources: `[src/sbom_emit.cpp:30-72]()`

### SPDX 2.3 Output (`emit_spdx`)
The `emit_spdx` function generates an SPDX 2.3 document. It formats creation timestamps using `utc_now` `[src/sbom_emit.cpp:19-26]()`, establishes document relationships via `documentDescribes`, and serializes packages with package-manager external references (`purl`) and licensing assertions (`NOASSERTION` fallback handling).

Sources: `[src/sbom_emit.cpp:74-117]()`

---

## End-to-End Data Flow

```mermaid
graph TD
    A["Scan Engine Findings"] --> B["Report Object Rep"]
    B --> C{"Emission Target"}
    C -->|"--json"| D["emit_report_json src/json.cpp:165"]
    C -->|"--cyclonedx -C"| E["emit_cyclonedx src/sbom_emit.cpp:30"]
    C -->|"--spdx -C"| F["emit_spdx src/sbom_emit.cpp:74"]
    D --> G["Stdout / JSON File"]
    E --> H["CycloneDX 1.5 JSON File"]
    F --> I["SPDX 2.3 JSON File"]
```

*Figure 3: Serialization and Emission Data Flow*

Sources: `[src/json.cpp:165-190](), [src/sbom_emit.cpp:30-117]()`

---

# Page: Testing, CI and Packaging

# Testing, CI and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [mithril.1](mithril.1)

</details>



## Purpose and Scope

This page provides a high-level overview of the quality assurance, continuous integration (CI), testing infrastructure, and packaging pipelines used in the `mithril` codebase. The quality and distribution framework ensures reliable cross-platform builds, regression-free analysis passes, robust fuzzing, and consistent versioning across releases.

For deep technical details, refer to the child pages:
- [Test Suites](#5.1) — Covers `mithril_unit` C++ tests, Python regression drivers, fixture generation, `tests/run.sh`, and CTest configuration.
- [Fuzzing and CI Workflows](#5.2) — Covers fuzz harnesses, build scripts, GitHub Actions pipelines (`ci.yml`, `release.yml`), and version consistency validations.
- [Packaging and Distribution](#5.3) — Covers Debian packaging structures, Nix flakes/derivations, the `VERSION` single source of truth file, and the man page (`mithril.1`).

---

## 5.1 Test Suites Overview

The testing framework combines C++ unit tests, Python integration/regression scripts, and fixture generation tools to validate engine primitives, rule matchers, and analysis passes. Test integration is managed through CMake's CTest framework [CMakeLists.txt:116-157]().

```mermaid
graph TD
    A["Test Execution Runner"] --> B["mithril_unit C++ Suite"]
    A --> C["Python Regression Drivers"]
    A --> D["Fixture & Corpus Tools"]
    B --> E["Engine Primitives & Secrets [CMakeLists.txt:71-108]"]
    C --> F["Per-Detector Validation [CMakeLists.txt:139-156]"]
    D --> G["Corpus Consistency [CMakeLists.txt:129-134]"]

    sub:Sources[Sources: CMakeLists.txt:71-156]
```

For details, see [Test Suites](#5.1).

---

## 5.2 Fuzzing and CI Workflows

Continuous integration pipelines automate building, sanitizer verification, and release preparation. Version consistency is strictly enforced between the central `VERSION` file, CMake configurations, and packaging manifests. Fuzz harnesses target parser and decoder boundaries to maintain memory safety.

```mermaid
graph TD
    A["CI Pipelines"] --> B["ci.yml Build & Test"]
    A --> C["release.yml Artifacts"]
    B --> D["Sanitizer Checks [CMakeLists.txt:17-22]"]
    C --> E["Version Verification [CMakeLists.txt:2-5]"]

    sub:Sources[Sources: CMakeLists.txt:2-22]
```

For details, see [Fuzzing and CI Workflows](#5.2).

---

## 5.3 Packaging and Distribution

Distribution infrastructure relies on a single source of truth (`VERSION`) [CMakeLists.txt:2-5]() referenced by build targets, Nix derivations, and installation scripts. Artifacts include the core executable, manual pages (`mithril.1`) [CMakeLists.txt:161](), Debian package definitions, and Nix flakes.

```mermaid
graph TD
    A["Single Source of Truth"] --> B["VERSION [CMakeLists.txt:2-5]"]
    B --> C["CMake Project Version [CMakeLists.txt:5]"]
    B --> D["Nix Derivation"]
    B --> E["Debian Changelog"]
    C --> F["Installation Targets [CMakeLists.txt:159-161]"]

    sub:Sources[Sources: CMakeLists.txt:2-161]
```

For details, see [Packaging and Distribution](#5.3).

---

# Page: Test Suites

# Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [mithril.1](mithril.1)
- [src/walk.cpp](src/walk.cpp)
- [tests/run.sh](tests/run.sh)
- [tests/test_cve.py](tests/test_cve.py)
- [tests/test_kernelfeed.py](tests/test_kernelfeed.py)
- [tests/test_sbom.py](tests/test_sbom.py)
- [tests/unit/unit_tests.cpp](tests/unit/unit_tests.cpp)

</details>



## Purpose and Scope
This page details the quality and regression infrastructure of `mithril`, covering the C++ component test binary (`mithril_unit`), the Python integration and regression drivers, fixture compilation tools, the local execution harness (`tests/run.sh`), and the CTest wiring defined in CMake [CMakeLists.txt:1-161]().

---

## 1. C++ Unit Testing (`mithril_unit`)
The core engine primitives, validators, tokenizers, and parsers are tested directly via `mithril_unit`, an executable built without an external test framework [tests/unit/unit_tests.cpp:1-3](). 

Assertion failure logging is handled by a lightweight `CHECK` macro that increments global failure counters and prints source locations and failing conditions directly to `stderr` [tests/unit/unit_tests.cpp:53-61]().

Key components tested in `mithril_unit` include:
* **Aho-Corasick Automaton**: Multi-pattern matching correctness for rule engines [tests/unit/unit_tests.cpp:104-117]().
* **Entropy Calculations**: Shannon entropy bounds checking for secret detection [tests/unit/unit_tests.cpp:119-125]().
* **JSON Parser**: Grammar limits, RFC 8259 number formatting constraints, and recursion depth guards against stack exhaustion attacks [tests/unit/unit_tests.cpp:127-170]().

```mermaid
graph TD
    A["CMake Build"] --> B["mithril_unit Executable"]
    B --> C["test_ahocorasick()"]
    B --> D["test_entropy()"]
    B --> E["test_jsonparse()"]
    E --> F["Depth Guard & RFC 8259 Number Grammar"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [tests/unit/unit_tests.cpp:1-170](), [CMakeLists.txt:72-110]()*

---

## 2. Python Regression Drivers and Integration Suites
End-to-end functionality, format compliance, and specific detector behaviors are verified using Python 3 regression scripts located in `tests/` [tests/run.sh:1-49](). These drivers spin up temporary root directories containing synthetic files or package databases, invoke the compiled `mithril` binary [CMakeLists.txt:139-156](), and validate structured JSON reports [tests/test_cve.py:56-60]().

The integration suite includes:
* `test_secrets.py`: Verifies credential and key patterns across synthetic corpora.
* `test_sbom.py`: Validates SBOM component extractions, exclusion of uninstalled packages, and CycloneDX/SPDX emission [tests/test_sbom.py:1-158]().
* `test_cve.py`: Validates OSV/NVD vulnerability joining against offline index fixtures [tests/test_cve.py:1-115]().
* `test_kernelfeed.py`: Asserts branch-aware CVE matching using the full kernel.org feed [tests/test_kernelfeed.py:1-136]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    TS["tests/run.sh"] --> MU["mithril_unit"]
    TS --> TS_SEC["tests/test_secrets.py"]
    TS --> TS_SBOM["tests/test_sbom.py"]
    TS --> TS_CVE["tests/test_cve.py"]
    TS --> TS_KERNEL["tests/test_kernelfeed.py"]
    
    TS_CVE --> BIN["src/main.cpp"]
    TS_SBOM --> BIN
    TS_KERNEL --> BIN
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [tests/run.sh:1-49](), [tests/test_cve.py:1-60](), [tests/test_sbom.py:60-74](), [tests/test_kernelfeed.py:51-58]()*

---

## 3. Fixtures and Corpora Generation
To test vulnerability matching and cryptographic key identification without network dependencies, `mithril` relies on dedicated generator tools and fixtures:
* **`mkosvindex`**: A helper utility that converts normalized JSON vulnerability records into the compact binary memory-mapped `.mdb` index format expected by the CVE engine [CMakeLists.txt:111-114](). It is utilized by `tests/test_cve.py` to build test databases [tests/test_cve.py:75-89]().
* **`tools/gen_bootkeys.py` and `tools/gen_keycorpus.py`**: Generators that maintain cryptographic key corpora and verify integrity via `--check` flags during test runs [CMakeLists.txt:129-134]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    JSON["osv.json"] --> MK["mkosvindex"]
    MK --> MDB["osv-index.mdb"]
    MDB --> TCVE["tests/test_cve.py"]
    TCVE --> MITHRIL["src/main.cpp"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [CMakeLists.txt:111-114](), [tests/test_cve.py:75-89]() *

---

## 4. Test Execution Harness (`tests/run.sh`) and CTest Wiring
Local execution of the entire test pipeline is orchestrated by `tests/run.sh` [tests/run.sh:1-49](). It configures CMake, builds the binaries under a user-defined build directory, runs unit tests, and executes all Python integration test drivers sequentially [tests/run.sh:9-48]().

For CI and IDE integration, CMake registers these tests natively via `enable_testing()` and `add_test()` declarations [CMakeLists.txt:116-157](). Optional sanitizers can be engaged at configuration time using the `-DMT_SANITIZE=ON` flag to instrument binaries with AddressSanitizer and UndefinedBehaviorSanitizer [CMakeLists.txt:17-22]().

*Sources: [CMakeLists.txt:1-161](), [tests/run.sh:1-49]()*

---

# Page: Fuzzing and CI Workflows

# Fuzzing and CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/boot-security.md](docs/boot-security.md)
- [fuzz/build.sh](fuzz/build.sh)
- [fuzz/fuzz_secrets.cpp](fuzz/fuzz_secrets.cpp)

</details>



## Purpose and Scope

This page documents the quality assurance, fuzzing infrastructure, continuous integration (`ci.yml`), and release (`release.yml`) pipelines for `mithril`. Mithril maintains strict zero-dependency C++20 constraints and enforces rigorous automated validation across multiple compilers, architectures, sanitizers, and fuzzing harnesses to ensure safety against hostile input files.

Sources: [.github/workflows/ci.yml:1-12](), [.github/workflows/release.yml:1-15]()

---

## 1. Fuzzing Infrastructure (`fuzz/`)

Mithril employs `libFuzzer` to subject all parsing engines, bounds-checked readers, and format decoders to high-throughput randomized inputs. The fuzzing target is centralized in `fuzz/fuzz_secrets.cpp` and compiled using `fuzz/build.sh`.

### Compilation and Harness Build (`fuzz/build.sh`)
The build script dynamically discovers all translation units in `src/` (excluding `main.cpp`) to prevent drift when new modules or parsers are added. It configures `clang++` with `libFuzzer`, AddressSanitizer (`ASan`), and UndefinedBehaviorSanitizer (`UBSan`).

```bash
# Compilation command structure from fuzz/build.sh
mapfile -t SRCS < <(find src -name '*.cpp' ! -name 'main.cpp' | sort)
clang++ -std=c++20 -O1 -g \
    -fsanitize=fuzzer,address,undefined -fno-omit-frame-pointer \
    -I src \
    "${SRCS[@]}" fuzz/fuzz_secrets.cpp \
    -o fuzz/fuzz_secrets
```

Sources: [fuzz/build.sh:1-18]()

### Fuzz Entry Point (`fuzz/fuzz_secrets.cpp`)
The `LLVMFuzzerTestOneInput` function feeds raw byte buffers into the core detection engine, JSON parser, and every specialized package/artifact parser (`dpkg`, `apk`, `shadow`, `htpasswd`, `rpm`, `binver`, `licenses`, `langmanifest`, `gzip`, `inflate`, `kconfig`, `keys`, `boot`).

```mermaid
graph TD
    subgraph FuzzHarness ["fuzz/fuzz_secrets.cpp"]
        A["LLVMFuzzerTestOneInput"] --> B["ft::Engine::scan_content"]
        A --> C["ft::json_parse"]
        A --> D["ft::parse_deb822_status"]
        A --> E["ft::parse_apk_installed"]
        A --> F["ft::parse_shadow"]
        A --> G["ft::parse_htpasswd"]
        A --> H["ft::parse_rpm_db"]
        A --> I["ft::scan_binver"]
        A --> J["ft::scan_licenses"]
        A --> K["ft::scan_langmanifest"]
        A --> L["ft::gzip_inflate"]
        A --> M["ft::scan_kconfig"]
        A --> N["ft::scan_keys"]
        A --> O["ft::scan_boot"]
    end
    subgraph CoreEngine ["src/"]
        B --> P["ft::Reader"]
        O --> Q["UEFI NVAR / EFI_SIGNATURE_LIST"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Fuzzing data flow mapping raw test bytes to Mithril parsers.*

Sources: [fuzz/fuzz_secrets.cpp:32-74]()

---

## 2. Continuous Integration Pipelines (`.github/workflows/ci.yml`)

The CI workflow executes on every pull request and push to `master`. It runs three parallel/sequential jobs designed to catch compilation warnings, test regressions, memory corruption, and undefined behaviors.

### Job Breakdown
1. **`build-test`**: Compiles and executes the full test suite (`tests/run.sh`) using both `gcc` and `clang` under `Release` configuration.
2. **`sanitizers`**: Builds mithril with Clang under `-DMT_SANITIZE=ON` (enabling ASan and UBSan) with strict runtime abort flags (`abort_on_error=1`, `halt_on_error=1`).
3. **`fuzz-smoke`**: Executes a 60-second libFuzzer smoke run (`-max_total_time=60 -rss_limit_mb=4096`) on the secrets and parser targets.

```mermaid
graph TD
    subgraph CIWorkflows ["ci.yml Pipelines"]
        A["pull_request / push: master"] --> B["build-test (gcc & clang)"]
        A --> C["sanitizers (ASan + UBSan)"]
        A --> D["fuzz-smoke (60s libFuzzer)"]
        
        B --> E["tests/run.sh"]
        C --> F["cmake -DMT_SANITIZE=ON"]
        D --> G["fuzz/fuzz_secrets"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: CI workflow execution tree.*

Sources: [.github/workflows/ci.yml:1-76]()

---

## 3. Release and Packaging Pipelines (`.github/workflows/release.yml`)

Releases are triggered automatically upon pushing a git tag (`v*`) or via workflow dispatch. The release pipeline enforces strict version consistency across multiple sources of truth before compiling binary assets and Debian packages.

### Version Consistency Checks
To prevent mislabeled distribution artifacts, the release pipeline verifies that the tag matches `VERSION`, and that `debian/changelog` agrees with the version string:

```bash
ver="$(cat VERSION)"
if [ "v$ver" != "$GITHUB_REF_NAME" ]; then
  echo "::error::git tag $GITHUB_REF_NAME does not match VERSION (v$ver)"; exit 1
fi
deb="$(sed -n '1s/.*(\([^-)]*\).*/\1/p' debian/changelog)"
if [ "$deb" != "$ver" ]; then
  echo "::error::debian/changelog version $deb does not match VERSION $ver"; exit 1
fi
```
Sources: [.github/workflows/release.yml:46-55]()

### Build Matrix and Packaging
The `build` job targets three platforms (`linux-x86_64`, `linux-arm64`, and `macos-arm64`). After compiling the binary in Release mode, it executes the comprehensive test suite (`mithril_unit` plus Python regression drivers for secrets, SBOM, CVE, licenses, and kconfig recovery) before bundling self-contained tarballs with checksums and attaching them to GitHub Releases.

A separate `deb` job uses `dpkg-buildpackage` to build Debian packages (`.deb`) and generate accompanying SHA-256 checksum files.

Sources: [.github/workflows/release.yml:22-141]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/rules](debian/rules)
- [flake.nix](flake.nix)
- [mithril.1](mithril.1)
- [package.nix](package.nix)

</details>



## Purpose and Scope

This page details the packaging, distribution, and build installation infrastructure for `mithril`. It covers the single source of truth version management strategy, Nix package derivation and flake definitions, Debian packaging configurations (debhelper, hardening flags, and control dependencies), and the manual page installation rules. 

Sources: `VERSION:1-2`, `CMakeLists.txt:1-5`, `package.nix:1-30`, `debian/control:1-36`, `mithril.1:1-5` [VERSION:1]()

---

## Single Source of Truth (`VERSION`)

To prevent version drift across different packaging systems, `mithril` maintains its project version in a single file at the repository root: `VERSION`. Both the CMake build system and the Nix derivation read this file directly without hardcoding version strings elsewhere.

* **CMake Integration**: `CMakeLists.txt` reads the `VERSION` file into `VERSION_STRING` using `file(STRINGS ...)` and passes it to the project definition and compilation definitions [CMakeLists.txt:4-5](), [CMakeLists.txt:66-66]().
* **Nix Integration**: `package.nix` uses `lib.fileContents ./VERSION` to assign the version attribute dynamically [package.nix:9-10]().
* **CI & Release Checks**: Continuous integration pipelines validate that the version tag in git and `debian/changelog` match the contents of the `VERSION` file.

```mermaid
graph TD
    A["VERSION file"] -->|"Read by file(STRINGS)"| B["CMakeLists.txt"]
    A -->|"Read by lib.fileContents"| C["package.nix"]
    B -->|"Defines PROJECT_VERSION"| D["mithril binary"]
    C -->|"Defines version attribute"| E["Nix Package Derivation"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Version data flow from the single source of truth (`VERSION`) to build and packaging systems.*

Sources: `VERSION:1-2`, `CMakeLists.txt:4-66`, `package.nix:9-10` [VERSION:1]()

---

## Nix Flake and Derivation (`flake.nix`, `package.nix`)

The Nix infrastructure allows reproducible builds and development environments across all platforms supporting Nix.

### Package Derivation (`package.nix`)
The package derivation builds `mithril` using CMake and Ninja in a pure sandbox environment [package.nix:1-30]().
* **Native Build Inputs**: `cmake` and `ninja` [package.nix:13-16]().
* **CMake Flags**: Enforces `-DCMAKE_BUILD_TYPE=Release` [package.nix:18-20]().
* **Metadata**: Specifies homepage, MIT license, unix platforms, and designates `mithril` as the `mainProgram` [package.nix:22-29]().

### Flake Configuration (`flake.nix`)
The top-level `flake.nix` exposes multi-architecture package outputs via `nixpkgs` and defines a development shell (`devShells.default`) that includes Python 3 dependencies for regression testing [flake.nix:1-56](). It also binds an automated formatter (`nixfmt-tree`) [flake.nix:54-54]().

```mermaid
graph TD
    subgraph "Nix Environment Space"
        F["flake.nix"] -->|Calls package.nix| P["package.nix"]
        P -->|Reads VERSION| V["VERSION"]
        P -->|Invokes CMake/Ninja| B["stdenv.mkDerivation"]
        F -->|Exposes devShells| D["mkShell (python3)"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Nix Flake ecosystem architecture mapping to underlying packaging components.*

Sources: `package.nix:1-30`, `flake.nix:1-56`, `VERSION:1-2` [package.nix:1-30]()

---

## Debian Packaging (`debian/`)

Debian packaging assets enable the generation of `.deb` packages attached to GitHub releases.

### Control File (`debian/control`)
`debian/control` declares package dependencies, maintainer metadata, and description fields [debian/control:1-35]().
* **Build-Dependencies**: Requires `debhelper-compat (= 13)` and `cmake` [debian/control:5-7]().
* **Runtime Dependencies**: Relies on `${shlibs:Depends}` and `${misc:Depends}` [debian/control:16-18]().
* **Recommends/Suggests**: Recommends `curl` (needed for `--fetch-db`) and suggests `unzip` (needed for `--update-db`) [debian/control:19-22]().

### Build Rules (`debian/rules`)
`debian/rules` uses `debhelper` with the CMake buildsystem [debian/rules:1-11](). It enforces security hardening flags (`hardening=+all`) and configures a Release build [debian/rules:5-11]().

### Changelog (`debian/changelog`)
Maintains packaging iterations, upload notes, and release milestones corresponding to the upstream version [debian/changelog:1-5]().

Sources: `debian/control:1-36`, `debian/rules:1-12`, `debian/changelog:1-6` [debian/control:1-35]()

---

## Man Page and Installation Rules (`mithril.1`, `CMakeLists.txt`)

### Installation Targets (`CMakeLists.txt`)
CMake handles binary and man page installation using standard installation directories (`GNUInstallDirs`) [CMakeLists.txt:159-161]().
* **Binary Installation**: Installs the compiled `mithril` executable into `${CMAKE_INSTALL_BINDIR}` [CMakeLists.txt:160-160]().
* **Man Page Installation**: Optionally installs the man page `mithril.1` into `${CMAKE_INSTALL_MANDIR}/man1` [CMakeLists.txt:161-161]().

### Manual Page (`mithril.1`)
The man page is written in roff format (`.TH`, `.SH`, `.TP`) and provides comprehensive documentation for CLI flags, environment variables (`MITHRIL_DB`, `NVD_API_KEY`), exit statuses, and usage examples [mithril.1:1-238]().

Sources: `CMakeLists.txt:159-161`, `mithril.1:1-238` [CMakeLists.txt:159-161]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/binver.cpp](src/binver.cpp)
- [src/boot.cpp](src/boot.cpp)
- [src/component.hpp](src/component.hpp)
- [tests/test_boot.py](tests/test_boot.py)
- [tests/unit/unit_tests.cpp](tests/unit/unit_tests.cpp)

</details>



## Purpose and Scope
This page defines the domain-specific terminology, cryptographic concepts, file formats, and architectural primitives used throughout the `mithril` codebase. Each entry details the theoretical background of the term, how it applies to offline IoT and firmware static analysis, and provides explicit code pointers to its implementation within the repository.

---

## Vulnerability and Threat Intelligence Terms

### purl (Package URL)
A standardized specification for expressing the identity of a software package in a uniform, concise string format across various package managers and ecosystems. In `mithril`, `purl` serves as the primary unique identifier for matched SBOM components, enabling precise joins against vulnerability databases.
* **Code Implementation:** Defined as a string field in `ft::Component` at [src/component.hpp:17-41](). Constructed for package databases, language manifests, and heuristics across files like [src/binver.cpp:113-138]().

### CPE (Common Platform Enumeration)
A structured naming scheme for information technology systems, software, and packages. While `mithril` relies primarily on `purl` for modern component tracking, CPE strings are co-derived for curated C/C++ system libraries to bridge compatibility with legacy NVD vulnerability records.
* **Code Implementation:** Stored in `ft::Component::cpe` at [src/component.hpp:17-41]() and generated alongside components in [src/binver.cpp:113-138]().

### OSV (Open Source Vulnerabilities)
An open format and distribution schema for vulnerability data optimized for machine consumption and precise dependency matching. `mithril` uses OSV records as a core backing format for its local vulnerability mirror.
* **Code Implementation:** Indexed and queried via `osvindex` structures defined in [tests/unit/unit_tests.cpp:29-29]() and implemented across [src/osvindex.hpp]() and related files.

### NVD (National Vulnerability Database)
The U.S. government repository of standards-based vulnerability management data. `mithril` incorporates NVD data sources (via the local mirror update pipeline) to supplement CPE-based vulnerability matches.
* **Code Implementation:** Handled through database building routines referenced in [README.md:65-74]().

### KEV (CISA Known Exploited Vulnerabilities)
A catalog maintained by CISA tracking vulnerabilities that are actively exploited in the wild. `mithril` enriches CVE findings with KEV status flags to help prioritize remediation signals.
* **Code Implementation:** Integrated during CVE matching and reconciliation passes described in [README.md:21-21]().

### EPSS (Exploit Prediction Scoring System)
A data-driven effort estimating the probability that a software vulnerability will be exploited in the wild. `mithril` includes EPSS scoring metrics in vulnerability reports.
* **Code Implementation:** Enriched within the CVE matching module cited in [README.md:21-21]().

### mdb index
A compact, memory-mapped binary database index format used by `mithril` to store vulnerability records locally. This architecture allows constant-time lookups and prevents excessive memory overhead during scans.
* **Code Implementation:** Tested and initialized via [tests/unit/unit_tests.cpp:29-29]() and core index logic in [src/osvindex.hpp]().

```
Title: "Vulnerability Intel Pipeline to Code Entities"

graph TD
    subgraph "NaturalLanguageSpace"
        OSV["OSV / NVD Feeds"]
        KEV["CISA KEV Catalog"]
        EPSS["EPSS Scoring"]
    end

    subgraph "StorageSpace"
        MDB["mdb index / Local Mirror"]
    end

    subgraph "CodeEntitySpace"
        CveMatcher["ft::CveMatcher"]
        FindingGen["ft::Finding Assembly"]
    end

    OSV --> MDB
    KEV --> MDB
    EPSS --> MDB
    MDB --> CveMatcher
    CveMatcher --> FindingGen
```
**Sources:** [README.md:21-74](), [tests/unit/unit_tests.cpp:28-29]()

---

## SBOM and Component Modeling Terms

### SBOM (Software Bill of Materials)
A formal record containing the details and supply chain relationships of components associated with a software artifact. `mithril` generates comprehensive SBOMs from package managers, language lockfiles, and binary binary version signatures.
* **Code Implementation:** Managed by component structures in [src/component.hpp:1-43]() and emitted via routines in [tests/unit/unit_tests.cpp:47-48]().

### CycloneDX
An lightweight SBOM standard designed for security use cases and supply chain component analysis. `mithril` natively exports scan results into CycloneDX format.
* **Code Implementation:** Emitted via functions defined in [tests/unit/unit_tests.cpp:48-48]() (`sbom_emit.hpp`).

### SPDX (Software Package Data Exchange)
An open standard for communicating software bill of materials information, including licenses, copyrights, and security references. `mithril` supports SPDX output generation.
* **Code Implementation:** Supported alongside CycloneDX emitters referenced in [README.md:20-45]().

### Component (`ft::Component`)
The internal data representation of a single software package, library, or kernel detected within an unpacked firmware image or file tree.
* **Code Implementation:** Defined as the `ft::Component` struct in [src/component.hpp:17-41]().

### passes
The modular analysis subsystems executed by `mithril`. The engine divides analysis into six distinct functional areas: secrets, SBOM, CVEs, licenses, boot security, and public-key weaknesses.
* **Code Implementation:** Orchestrated across CLI flags and execution routines in [README.md:42-64]() and unit test harnesses [tests/unit/unit_tests.cpp:1-52]().

---

## Boot Security and Firmware Artifact Terms

### AVB (Android Verified Boot)
A sub-system providing cryptographic integrity verification for Android and embedded Linux boot chains, utilizing `vbmeta` descriptors. `mithril` parses AVB metadata to evaluate verification enforcement and inspect embedded public keys.
* **Code Implementation:** Exercised in regression drivers [tests/test_boot.py:8-124]() and evaluated in [src/boot.cpp:1-40]().

### FIT (Flattened Image Tree)
A u-boot image container format used to package kernels, device trees, and ramdisks with optional cryptographic signatures. `mithril` inspects FIT nodes for signature validation and requirement flags.
* **Code Implementation:** Tested in [tests/test_boot.py:35-82]() and parsed within [src/boot.cpp:1-140]().

### FDT (Flattened Device Tree)
A data structure describing hardware components (device tree blob, or `.dtb`), containing critical boot parameters such as `/chosen` command-line arguments (`bootargs`).
* **Code Implementation:** Parsed via helpers in [tests/unit/unit_tests.cpp:25-25]() (`fdt.hpp`) and analyzed in [src/boot.cpp:47-90]().

### PKFAIL
A widespread UEFI Secure Boot vulnerability class involving the inclusion of insecure, default, or leaked Platform Keys (PK) that allow arbitrary firmware modification. `mithril` scans key stores for known-compromised vendor test keys.
* **Code Implementation:** Referenced under key analysis modules in [src/keys.hpp]() and [tests/unit/unit_tests.cpp:18-22]().

### dbx
The UEFI Forbidden Signature Database, which stores hashes and certificates of revoked binaries, drivers, and keys that must be blocked from executing under Secure Boot.
* **Code Implementation:** Examined during boot security posture scans implemented in [src/boot.cpp:1-140]().

### NVAR
A non-volatile UEFI variable store storage format utilized in various firmware implementations to persist system configuration variables.
* **Code Implementation:** Handled within UEFI-related analytical routines in [src/boot.cpp]().

```
Title: "Boot Security Artifacts to Code Entity Mapping"

graph TD
    subgraph "NaturalLanguageSpace"
        AVB["AVB vbmeta"]
        FIT["FIT Image Tree"]
        FDT["Flattened Device Tree"]
        PKFAIL["PKFAIL Test Keys"]
    end

    subgraph "CodeEntitySpace"
        BootPass["ft::scan_boot"]
        Bootargs["ft::analyze_bootargs"]
        KeyCorpus["ft::check_bootkeys"]
    end

    AVB --> BootPass
    FIT --> BootPass
    FDT --> Bootargs
    PKFAIL --> KeyCorpus
```
**Sources:** [tests/test_boot.py:4-124](), [src/boot.cpp:1-90]()

---

## Cryptography and Key Weakness Terms

### ROCA (Return of Coppersmith's Attack)
A vulnerability (CVE-2017-15361) affecting RSA public keys generated by certain Infineon cryptoprocessors due to a structured prime generation flaw, allowing efficient private key derivation from the public key alone.
* **Code Implementation:** Detected via specialized modules in [tests/unit/unit_tests.cpp:22-22]() (`keyweak.hpp`).

### confidence tiers
A deterministic, three-tier grading system used by `mithril` to evaluate the reliability of findings: `Pattern` (textual shape match), `Structural` (syntactically valid object like a PEM block or JWT), and `Validated` (cryptographically or statefully verified, such as an active checksum or valid hash).
* **Code Implementation:** Assigned using the `Confidence` enum and helper methods in findings such as [src/boot.cpp:38-38]() and [tests/unit/unit_tests.cpp:34-34]().

### Finding (`ft::Finding`)
The core data structure representing an individual security issue, configuration flag, or metadata indicator discovered during any analysis pass.
* **Code Implementation:** Defined and instantiated across test utilities [tests/unit/unit_tests.cpp:34-34]() and [src/boot.cpp:31-40]().

---

## Kernel Analysis Terms

### kallsyms
The kernel symbol table mechanism mapping kernel memory addresses to function and variable names. `mithril` parses kernel symbol layouts to inspect internal kernel boundaries and configurations.
* **Code Implementation:** Decoded via utilities defined in [tests/unit/unit_tests.cpp:37-37]() (`kallsyms.hpp`).

### kconfig
The configuration compilation system of the Linux kernel (`.config`). `mithril` infers missing kernel configuration flags from binary features and symbol tables to assess kernel security hardening features.
* **Code Implementation:** Parsed and inferred via modules in [tests/unit/unit_tests.cpp:38-38]() (`kconfig_infer.hpp`).

---

## Ecosystem Companion

### moria
The companion open-source tool designed to identify, parse, and unpack firmware images into extract directories. While `moria` maps and unpacks the raw bytes, `mithril` performs the higher-level static semantic analysis on the resulting file tree.
* **Code Implementation:** Referenced as the structural prerequisite in documentation [README.md:9-16]().

**Sources:** [README.md:9-16](), [tests/unit/unit_tests.cpp:37-38]()