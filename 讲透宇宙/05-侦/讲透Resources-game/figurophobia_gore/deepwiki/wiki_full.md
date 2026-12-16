# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



`gore` is a Godot Reverse Engineering toolkit designed to turn any Godot game into an openable Godot project [README.md:5]. It handles locating packed assets within standalone `.pck` files or self-contained executables, automatically recovering encryption keys, extracting contents, running project recovery via GDRE Tools, and restoring native plugins and editor environments [README.md:11-15].

For instructions on installation and building from source, see [Getting Started](#1.1). For comprehensive command details and option flags, see [CLI Reference](#1.2). For version changes and branding assets, see [Release History and Branding](#1.3).

---

## 1. High-Level Architecture and Module Map

The library components of `gore` are organized into discrete modules exposed by `src/lib.rs`. These modules handle binary format parsing, container inspection, cryptography, parallel key searching, asset extraction, GDRE Tools integration, plugin restoration, and Godot editor management [src/lib.rs:6-14].

### Module Architecture

```mermaid
graph TD
    subgraph CoreLibrary["src/lib.rs"]
        Binfmt["binfmt.rs"]
        Pck["pck.rs"]
        Crypto["crypto.rs"]
        Keyfind["keyfind.rs"]
        Extract["extract.rs"]
        Gdre["gdre.rs"]
        Plugins["plugins.rs"]
        Godot["godot.rs"]
        Download["download.rs"]
    end
    Binfmt --> Pck
    Pck --> Crypto
    Crypto --> Keyfind
    Pck --> Extract
    Extract --> Gdre
    Gdre --> Plugins
    Gdre --> Godot
    Download --> Gdre
```
Sources: `src/lib.rs:1-15`

---

## 2. The Godot Reverse Engineering Pipeline

The standard workflow transforms an opaque game distribution into a functional development environment through a multi-stage pipeline.

### Pipeline Flow

```mermaid
graph LR
    Game["Game Binary or PCK"] --> Locator["binfmt::locate()"]
    Locator --> Parser["pck::parse_header()"]
    Parser --> Encrypted{"Encrypted?"}
    Encrypted -- "Yes" --> KeyFinder["keyfind::search_key()"]
    Encrypted -- "No" --> Extractor["extract::extract_pack()"]
    KeyFinder --> Extractor
    Extractor --> GDRE["gdre::run_gdre()"]
    GDRE --> Plugins["plugins::restore_plugins()"]
    Plugins --> Editor["godot::open_editor()"]
```
Sources: `README.md:11-17`, `CHANGELOG.md:13-24`, `src/lib.rs:6-14`

1. **Binary Location (`binfmt.rs`)**: Locates the pack inside standalone `.pck` files or appended self-contained PE/ELF executables [README.md:11-12, CHANGELOG.md:38-40].
2. **Container Parsing (`pck.rs`)**: Reads headers, validates file tables, and handles Godot pack versions `v0` through `v4` [README.md:30-47, CHANGELOG.md:110-116].
3. **Key Recovery (`crypto.rs`, `keyfind.rs`)**: Acts as an oracle using the file table MD5 checksum to automatically brute-force AES-256-CFB encryption keys across multi-core chunks [README.md:12, CHANGELOG.md:41-55, 145-146].
4. **Extraction (`extract.rs`)**: Decrypts and extracts file entries to disk while verifying checksums [README.md:13, 49-54].
5. **Project Recovery (`gdre.rs`)**: Executes GDRE Tools in headless mode to decompile scripts and convert imported resources [README.md:13-14, 57-67].
6. **Plugin & Editor Provisioning (`plugins.rs`, `godot.rs`, `download.rs`)**: Restores native GDExtension libraries (FMOD, Spine, Sentry) and provisions the required Godot editor/mono build [README.md:159-164, CHANGELOG.md:13-24].

---

## 3. Child Pages Navigation

- **[Getting Started](#1.1)** — Covers installation from pre-built binaries, building from source via Cargo, profile configurations, and initial setup of GDRE Tools.
- **[CLI Reference](#1.2)** — Details all CLI subcommands (`info`, `key`, `extract`, `recover`, `plugins`, `editor`, `setup`), flags, and argument handlers defined in `src/main.rs`.
- **[Release History and Branding](#1.3)** — Summarizes changelog highlights, semantic versioning rules, licensing terms, and logo assets.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the initial setup, installation methods, compilation configurations, and dependency management for `gore`. It details building the toolkit from source using Cargo, understanding the optimization profiles in `Cargo.toml`, and performing the first-run provisioning of **GDRE Tools** (`gdsdecomp`), which serves as the downstream recovery engine for full project reconstruction.

Sources: [README.md:1-191](), [Cargo.toml:1-43]()

---

## Installation Methods

`gore` is distributed as precompiled release binaries for major platforms or can be built directly from the source repository.

### Binary Releases
Precompiled binaries for Linux and macOS (x86_64, arm64) and Windows (x86_64) are available on the project releases page. Users place the executable (`gore` on Unix systems, `gore.exe` on Windows) within their system `PATH` to run CLI operations.

### Building from Source
Building from source requires **Rust 1.74 or newer** [README.md:113](). Compilation is handled via Cargo:

```bash
cargo install --path .          # Install locally into cargo bin path
cargo build --release           # Build optimized binary in target/release/gore
```

Sources: [README.md:97-114]()

---

## Cargo Configuration and Profiles

The build process, compiler optimizations, and dependencies are governed by `Cargo.toml` [Cargo.toml:1-43](). The package targets Rust edition `2021` with a minimum supported rust version (MSRV) of `1.74` [Cargo.toml:4-5]().

### Dependencies
The workspace relies on several key crates for cryptographic operations, parallelization, parsing, and networking:
* **`aes`** (`0.8`): Provides AES block cipher primitives used in pack decryption [Cargo.toml:22]().
* **`anyhow`** (`1`): Ergonomic error handling across CLI execution paths [Cargo.toml:23]().
* **`clap`** (`4` with `derive` feature): CLI argument parsing and command-line routing [Cargo.toml:24]().
* **`md-5`** (`0.10`): Checksum validation for extracted pack files [Cargo.toml:25]().
* **`memmap2`** (`0.9`): Memory-mapped file I/O for high-performance scanning and binary searching [Cargo.toml:26]().
* **`rayon`** (`1`): Data parallelism for multi-threaded key search and file extraction [Cargo.toml:27]().
* **`serde_json`** (`1`): JSON serialization/deserialization where required [Cargo.toml:28]().
* **`ureq`** (`2` with `tls` feature): Minimal HTTP client used for downloading GDRE Tools releases and editor runtimes [Cargo.toml:29]().
* **`zip`** (`2`): Archive extraction support for downloaded assets [Cargo.toml:30]().
* **`libc`** (`0.2`, Unix target only): Platform-specific bindings [Cargo.toml:32-34]().
* **`tempfile`** (`3`, Dev-dependency): Temporary files for integration testing [Cargo.toml:35-36]().

### Release Profile Optimization
To minimize binary size and maximize parsing throughput during key recovery and file extraction, `Cargo.toml` defines a highly optimized release profile [Cargo.toml:38-43]():

```toml
[profile.release]
opt-level = 3
lto = true
codegen-units = 1
panic = "abort"
strip = true
```

* `opt-level = 3`: Maximum performance optimizations.
* `lto = true`: Link-Time Optimization across the entire crate graph.
* `codegen-units = 1`: Single codegen unit to allow aggressive interprocedural optimizations.
* `panic = "abort"`: Disables unwinding code generation to shrink binary footprint.
* `strip = true`: Strips debug symbols from the final executable.

```mermaid
graph TD
    A["Cargo.toml"] --> B["Dependencies Group"]
    A --> C["Profile Release Config"]
    
    B --> B1["aes v0.8"]
    B --> B2["memmap2 v0.9"]
    B --> B3["rayon v1"]
    B --> B4["ureq v2 (tls)"]

    C --> C1["opt-level = 3"]
    C --> C2["lto = true"]
    C --> C3["strip = true"]
    C --> C4["panic = abort"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
*Sources: [Cargo.toml:1-43]()*

---

## First-Run Setup of GDRE Tools

Project recovery relies on **GDRE Tools** (`gdsdecomp`), which performs GDScript decompilation and binary resource conversion. Because GDRE is external, `gore` provides an integrated provisioning command:

```bash
gore setup
```

### Setup Implementation & Discovery Flow
When `gore setup` executes, it contacts upstream GitHub releases via `ureq`, downloads the appropriate package bundle for the host platform, and extracts it into a designated local data directory (defaulting to `~/.local/share/gore`, which can be overridden via the `--dir` flag) [README.md:117-124](). It ensures that the accompanying native library files (`.so` / `.dylib` / `.dll`) are placed alongside the binary [README.md:123-124]().

If GDRE Tools is already present on the host system, `gore` automatically discovers it without requiring re-downloading by checking locations in a strict precedence order:
1. Environment variable `GORE_GDRE` [README.md:125]()
2. Explicit CLI flags (`--gdre`) [README.md:148]()
3. System `PATH` [README.md:125]()
4. Common fallback directories (`~/.local/share/gdre_tools`, `~/bin`, `/usr/local/bin`) [README.md:125-126]()

```mermaid
graph TD
    Start["User invokes gore recover or setup"] --> CheckEnv{"Check GORE_GDRE env var?"}
    CheckEnv -- Yes --> UseEnv["Use path from GORE_GDRE"]
    CheckEnv -- No --> CheckPath{"Check system PATH?"}
    CheckPath -- Found --> UsePath["Use binary from PATH"]
    CheckPath -- Not Found --> CheckDir{"Check ~/.local/share/gdre_tools?"}
    CheckDir -- Found --> UseLocal["Use local installation"]
    CheckDir -- Not Found --> RunSetup["Prompt or execute gore setup to download via ureq"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style RunSetup fill:none,stroke:#000,stroke-width:2px
    style UseEnv fill:none,stroke:#000,stroke-width:2px
    style UsePath fill:none,stroke:#000,stroke-width:2px
    style UseLocal fill:none,stroke:#000,stroke-width:2px
```
*Sources: [README.md:115-126]*

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



The purpose of this page is to document the complete command-line interface of `gore` as defined in `src/main.rs`. It covers all global options, subcommands (`info`, `key`, `extract`, `recover`, `plugins`, `editor`, and `setup`), their specific flags, and how `src/main.rs` dispatches execution through `run()` and `Game::open()`.

---

## Global CLI Options

The `gore` executable is powered by `clap` using a derive-based parser [src/main.rs:20-24] configured via the `Cli` struct [src/main.rs:27-36]. All global options can be specified before or after subcommands and are accessible across all operations.

| Option | Flag / Short | Value Name | Description |
| :--- | :--- | :--- | :--- |
| **Key** | `-k`, `--long` | `HEX` | Encryption key as 64 hex characters. When omitted, `gore` recovers it automatically [src/main.rs:37-40]. |
| **Output** | `-o`, `--out` | `DIR` | Output directory for extraction or recovery results [src/main.rs:42-44]. |
| **GDRE Tool** | `--gdre` | `PATH` | Custom file path to the GDRE Tools executable [src/main.rs:46-48]. |
| **Scan Files** | `--scan` | `PATH` | Extra files or memory dumps to scan for the encryption key [src/main.rs:50-52]. |
| **Wordlist** | `--wordlist` | `FILE` | Wordlist file used for password-based key recovery [src/main.rs:54-56]. |
| **Verbose** | `-v`, `--verbose` | *none* | Print more diagnostic details during execution [src/main.rs:58-60]. |

Sources: `[src/main.rs:20-64]()`

---

## Subcommand Reference

The `Command` enum defines all supported operations [src/main.rs:66-134]. Each subcommand maps to a dedicated handler function inside `src/main.rs` [src/main.rs:152-177].

```mermaid
graph TD
    A["Cli"] --> B["Command::Info"]
    A --> C["Command::Key"]
    A --> D["Command::Extract"]
    A --> E["Command::Recover"]
    A --> F["Command::Plugins"]
    A --> G["Command::Editor"]
    A --> H["Command::Setup"]
    
    B --> I["cmd_info"]
    C --> J["cmd_key"]
    D --> K["cmd_extract"]
    E --> L["cmd_recover"]
    F --> M["cmd_plugins"]
    G --> N["cmd_editor"]
    H --> O["cmd_setup"]
```
Sources: `[src/main.rs:66-134]`, `[src/main.rs:152-177]()`

### 1. `info`
Displays structural metadata about the Godot pack inside a game binary or standalone `.pck` file without unpacking it [README.md:30-47, src/main.rs:68-75].
* **Arguments:**
  * `file`: Path to the game binary or pack (`.pck`, `.exe`, `.x86_64`) [src/main.rs:70-71].
* **Flags:**
  * `--no-key`: Skip automatic encryption key recovery attempts [src/main.rs:72-74].
* **Handler:** `cmd_info(&cli, file, *no_key)` [src/main.rs:153]

Sources: `[src/main.rs:68-75]`, `[src/main.rs:153]()`

### 2. `key`
Isolates and prints the pack encryption key [README.md:137, src/main.rs:76-80].
* **Arguments:**
  * `file`: Path to the encrypted game file [src/main.rs:78-79].
* **Handler:** `cmd_key(&cli, file)` [src/main.rs:154]

Sources: `[src/main.rs:76-80]`, `[src/main.rs:154]()`

### 3. `extract`
Unpacks the container, automatically decrypts contents if encrypted, and writes raw files to disk [README.md:49-55, src/main.rs:81-85].
* **Arguments:**
  * `file`: Path to the game file or pack [src/main.rs:83-84].
* **Handler:** `cmd_extract(&cli, file)` [src/main.rs:155]

Sources: `[src/main.rs:81-85]`, `[src/main.rs:155]()`

### 4. `recover`
Runs the complete project recovery pipeline, invoking GDRE Tools on either a game binary/pack or an already-extracted pack directory (useful for merging DLCs) [README.md:57-67, src/main.rs:86-97].
* **Arguments:**
  * `file`: Path to the game file or an extracted pack directory [src/main.rs:88-90].
* **Flags:**
  * `--dry-run`: Only print the recovery command that would be executed [src/main.rs:91-93].
  * `--no-plugins`: Skip fetching native GDExtension libraries (FMOD, Spine, etc.) [src/main.rs:94-96].
* **Handler:** `cmd_recover(&cli, file, *dry_run, *no_plugins)` [src/main.rs:156-160]

Sources: `[src/main.rs:86-97]`, `[src/main.rs:156-160]()`

### 5. `plugins`
Restores native GDExtension libraries for the host platform on a previously recovered project [README.md:140, src/main.rs:98-105].
* **Arguments:**
  * `project`: Path to the recovered Godot project directory [src/main.rs:100-101].
* **Flags:**
  * `--game <DIR>`: Original game directory to search for pre-existing libraries before downloading [src/main.rs:102-104].
* **Handler:** `cmd_plugins(project, game.as_deref())` [src/main.rs:161]

Sources: `[src/main.rs:98-105]`, `[src/main.rs:161]()`

### 6. `editor`
Locates or downloads the required Godot editor build (automatically selecting the .NET/Mono build for C# games) and launches the project [README.md:141-142, src/main.rs:106-127].
* **Arguments:**
  * `project`: Path to the project directory (defaults to current directory `"."`) [src/main.rs:109-111].
* **Flags:**
  * `--godot <VERSION>`: Override auto-detected version with a specific release (e.g., `4.5.1`) [src/main.rs:112-114].
  * `--mono`: Force usage of the .NET build [src/main.rs:115-117].
  * `--no-mono`: Force usage of the standard non-Mono build [src/main.rs:118-120].
  * `--templates`: Also download corresponding export templates [src/main.rs:121-123].
  * `--no-launch`: Perform installation only; print the editor executable path instead of running it [src/main.rs:124-126].
* **Handler:** `cmd_editor(...)` [src/main.rs:162-175]

Sources: `[src/main.rs:106-127]`, `[src/main.rs:162-175]()`

### 7. `setup`
Downloads and provisions GDRE Tools backend binaries into the local data directory [README.md:143, src/main.rs:128-134].
* **Arguments:**
  * `--dir <DIR>`: Custom target installation directory [src/main.rs:130-132].
* **Handler:** `cmd_setup(&cli, dir.clone())` [src/main.rs:176]

Sources: `[src/main.rs:128-134]`, `[src/main.rs:176]()`

---

## Execution Flow and Game Initialization

The main entry point `main()` initializes platform signal handlers (`SIGPIPE` safety on Unix) and delegates to `run()` [src/main.rs:136-148]. `run()` matches on `cli.command` and invokes the matching subcommand handler [src/main.rs:150-178].

```mermaid
graph TD
    A["main()"] --> B["run()"]
    B --> C["Cli::parse()"]
    C --> D{"Match Command"}
    D -->|"Info/Key/Extract/Recover"| E["Game::open(file)"]
    D -->|"Plugins/Editor/Setup"| F["Direct Command Handler"]
    
    E --> G["File::open()"]
    G --> H["Mmap::map()"]
    H --> I["pck::locate()"]
    I --> J["PckHeader::parse()"]
    J --> K["Return Game struct"]
```
Sources: `[src/main.rs:136-204]()`

### The `Game` Helper Structure

For commands requiring pack parsing, `src/main.rs` defines a helper `Game` struct representing a memory-mapped binary file and its parsed pack header [src/main.rs:180-185]:

* `Game::open(path: &Path) -> Result<Game>`: Validates that the target path is not a directory, opens a read-only file handle, maps the file into memory using `memmap2::Mmap`, locates the Godot pack offset via `pck::locate()`, and parses the header using `PckHeader::parse()` [src/main.rs:187-204].

Sources: `[src/main.rs:180-204]()`

---

# Page: Release History and Branding

# Release History and Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [assets/logo.svg](assets/logo.svg)

</details>



## Purpose and Scope
This page details the release evolution, versioning mechanics, open-source licensing, and visual branding assets of `gore`. It tracks technical milestones from initial parsing logic to multi-threaded key search and project recovery features, mapping natural language release milestones directly to internal codebase entities.

Sources: `CHANGELOG.md:1-156`, `LICENSE:1-22`, `assets/logo.svg:1-3`

---

## Versioning Conventions and Release Lifecycle
`gore` adheres to Semantic Versioning (`MAJOR.MINOR.PATCH`). Release pipelines enforce strict validation: workflows verify that git tags match the crate version declared in `Cargo.toml` before publishing cross-platform artifacts (`CHANGELOG.md:96`).

| Version | Date | Key Architectural Milestone |
| :--- | :--- | :--- |
| **0.5.0** | 2026-11-05 | Native GDExtension plugin restoration (`gore plugins`) and automated Godot editor provisioning (`gore editor`) [`CHANGELOG.md:13-24`] |
| **0.4.0** | 2026-11-03 | Multi-threaded binary scanning (`src/crypto.rs`), UTF-8 key search tier, renamed `GDPC` magic parsing [`CHANGELOG.md:38-58`] |
| **0.3.0** | 2026-10-21 | Directory-based recovery for multi-pack/DLC patching and strict version-tag validation [`CHANGELOG.md:88-96`] |
| **0.2.0** | 2026-10-21 | Godot 2.x (`v0`) support, pack `v2` offset correction relative to `file_base`, bounds validation [`CHANGELOG.md:110-122`] |
| **0.1.0** | 2026-10-21 | Initial foundation: PCK parsing (`v2`-`v4`), AES-256-CFB decryption, binary oracle key recovery [`CHANGELOG.md:138-148`] |

Sources: `CHANGELOG.md:1-156`

---

### Diagram: Version Evolution to Code Entity Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space
        V05["Release v0.5.0: GDExtension & Editor"]
        V04["Release v0.4.0: Multi-core Key Search"]
        V01["Release v0.1.0: Core PCK Extraction"]
    end

    subgraph Code_Entity_Space
        PluginsMod["src/main.rs: handle_plugins()"]
        EditorMod["src/main.rs: handle_editor()"]
        CryptoScan["src/crypto.rs: parallel_scan_chunks()"]
        ExtractPipe["src/main.rs: extract()"]
        BinfmtParser["src/binfmt.rs: locate()"]
    end

    V05 --> PluginsMod
    V05 --> EditorMod
    V04 --> CryptoScan
    V01 --> ExtractPipe
    V01 --> BinfmtParser
```
Sources: `CHANGELOG.md:7-58,138-149`, `src/main.rs:1-1`

---

## Changelog Highlights & Technical Evolution

### Major Additions Across Releases
* **Native GDExtension Restoration (`v0.5.0`)**: Parses `.gdextension` configurations, copies local binaries, and downloads missing plugins (FMOD, Spine, Sentry) mapped to specific Godot runtimes [`CHANGELOG.md:13-18`].
* **Automated Editor Provisioning (`v0.5.0`)**: Spawns recovered projects with correct runtime specifications (`godot-mono` for C# targets or official downloads into `~/.local/share/gore/godot`) [`CHANGELOG.md:19-24`].
* **Obfuscation & Hardened Engines (`v0.4.0`)**: Handles renamed `GDPC` magic identifiers and provides diagnostic guidance for Godot Secure runtimes relying on runtime-derived keys [`CHANGELOG.md:38-48`].
* **Parallel Chunked Scanning (`v0.4.0`)**: Splits game binaries into overlapping 1 MiB chunks evaluated across all available CPU cores with low-entropy pre-filters [`CHANGELOG.md:53-55`].

Sources: `CHANGELOG.md:7-156`

---

### Diagram: Asset Pipeline and Branding Mapping
```mermaid
graph LR
    subgraph Branding_Assets
        LogoSvg["assets/logo.svg"]
        LicenseFile["LICENSE"]
    end

    subgraph Build_System
        CargoManifest["Cargo.toml"]
        ReleaseWorkflow[".github/workflows/release.yml"]
    end

    subgraph Codebase
        CrateRoot["src/main.rs"]
    end

    LogoSvg --> ReleaseWorkflow
    LicenseFile --> ReleaseWorkflow
    CargoManifest --> CrateRoot
    ReleaseWorkflow --> CrateRoot
```
Sources: `CHANGELOG.md:96`, `assets/logo.svg:1-3`, `LICENSE:1-22`

---

## Licensing Terms
`gore` is open-source software licensed under the MIT License (`LICENSE:1-21`).

```text
MIT License

Copyright (c) 2026 gore contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
...
```
Sources: `LICENSE:1-21`

---

## Visual Branding and Logo Assets
The project branding asset is defined in `assets/logo.svg` [assets/logo.svg:1-3]. 

* **Dimensions**: 1428 × 1785 viewBox units [assets/logo.svg:1-1].
* **Color Palette**: Utilizes distinct vector styling fills including `#9f1726` [assets/logo.svg:5] and `#bc2a44` [assets/logo.svg:90] to render visual branding elements.

Sources: `assets/logo.svg:1-96`

---

# Page: Pack Format and Parsing

# Pack Format and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pck.rs](src/pck.rs)

</details>



The purpose of this section is to outline how `gore` interacts with Godot PCK archive containers. The engine packs game assets, scripts, and resources into `.pck` or `.zip` files, or appends them directly onto the end of executable binaries. The `gore` codebase handles locating, validating, and parsing these structures across multiple format iterations (v0 through v4) via `src/pck.rs`.

As a PARENT page, this document provides a high-level overview of container parsing. For granular low-level details, refer to the child pages:
- [PCK Header and File Table](#2.1)
- [Pack Location in Binaries](#2.2)

## PCK Parsing Pipeline Architecture

The following diagram illustrates the high-level architecture of the container parsing pipeline, mapping logical concepts to concrete code entities in `src/pck.rs`.

```mermaid
graph TD
    File["Binary or PCK File"] -->|Bytes| MagicCheck["src/pck.rs:PACK_MAGIC"]
    MagicCheck -->|Header Parsing| Header["src/pck.rs:PckHeader"]
    Header -->|Plausibility Check| Validate["src/pck.rs:PckHeader::looks_valid()"]
    Validate -->|Directory Offset| FileTable["src/pck.rs:PckEntry"]
```

Sources: `src/pck.rs:9-46`, `src/pck.rs:143-160`

## PCK Header and File Table Overview

Godot archive headers specify major and minor engine versions, global flags, file base offsets, and directory offsets. `gore` encapsulates these fields inside the `PckHeader` struct [src/pck.rs:32-46]. Individual resources within the archive are represented as `PckEntry` items [src/pck.rs:163-171], storing relative file paths, uncompressed sizes, cryptographic checksums (`md5`), and file-specific flags.

Different format versions (v0 to v4) modify how offsets and flags are interpreted. For instance, v0 and v1 lack flags and explicit file base descriptors [src/pck.rs:86-103], whereas newer versions support encrypted directories (`PACK_DIR_ENCRYPTED`) and relative file bases (`PACK_REL_FILEBASE`) [src/pck.rs:18-23].

For deep technical details on header byte layouts, flag bitmasks, and version differences, see [PCK Header and File Table](#2.1).

Sources: `src/pck.rs:32-183`

## Pack Location and Relaxation Flow

When dealing with standalone `.pck` files or self-contained game executables, `gore` must locate where the pack container begins. This involves scanning binaries for the little-endian magic bytes `GDPC` (`0x4350_4447`) [src/pck.rs:9-10]. To support games with obfuscated or renamed signatures, `gore` provides a relaxed parsing mode (`parse_relaxed`) that bypasses the magic check [src/pck.rs:63-69].

```mermaid
graph TD
    Input["Raw Byte Slice"] --> Decision{"Check Magic?"}
    Decision -->|Standard| Strict["src/pck.rs:PckHeader::parse()"]
    Decision -->|Renamed Magic| Relaxed["src/pck.rs:PckHeader::parse_relaxed()"]
    Strict --> Inner["src/pck.rs:PckHeader::parse_inner()"]
    Relaxed --> Inner
    Inner --> Accept["src/pck.rs:accept()"]
```

Sources: `src/pck.rs:57-70`, `src/pck.rs:186-194`

For full details on locating heuristics, PE/ELF section parsing, and handling appended packs in binaries, see [Pack Location in Binaries](#2.2).

Sources: `src/pck.rs:57-140`

---

# Page: PCK Header and File Table

# PCK Header and File Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pck.rs](src/pck.rs)

</details>



## Purpose and Scope

This page details the implementation of Godot PCK container parsing in `gore`, focusing on `PckHeader`, `PckEntry`, format versions v0 through v4, bitfield flags, and the semantic calculations for `file_base` and `dir_offset`. The implementation mirrors Godot's internal loader found in `core/io/file_access_pack.cpp`.

Sources: `[src/pck.rs:1-4]`()

---

## PCK Header Layout and Constants

Godot PCK files begin with a magic number (`GDPC` stored in little-endian as `0x4350_4447`) followed by version metadata, engine version specifiers, configuration flags, base pointers, and directory offsets. 

The core constants and header structures are defined as follows:

- `PACK_MAGIC`: Identifies standard PCK files (`0x4350_4447`).
- Format versions: `PACK_FORMAT_V0` through `PACK_FORMAT_V4`.
- `PckHeader`: Struct capturing the parsed header state.

```
+-------------------------------------------------------------------+
| PckHeader Binary Structure Layout                                 |
+-------------------------------------------------------------------+
| Offset 0..4   : PACK_MAGIC ("GDPC" -> 0x4350_4447)                |
| Offset 4..8   : format_version (u32)                              |
| Offset 8..12  : engine_major (u32)                                |
| Offset 12..16 : engine_minor (u32)                                |
| Offset 16..20 : engine_patch (u32)                                |
| Offset 20..24 : flags (u32) [v2+]                                 |
| Offset 24..32 : file_base (u64) [v2+]                             |
| Offset 32..40 : dir_offset (u64) [v3+]                            |
+-------------------------------------------------------------------+
```

Sources: `[src/pck.rs:9-46]`, `[src/pck.rs:71-140]()`

---

## Format Versions v0 to v4 Semantics

The parser handles structural discrepancies across Godot format generations via conditional parsing branches in `PckHeader::parse_inner`:

1. **v0 (Godot 2.x) and v1 (Godot 3.x)**: These versions lack flags and explicit base fields. The header is immediately followed by 16 reserved `u32` words (64 bytes) before the file count and file table. `file_base` defaults to `0`, and `dir_offset` is calculated as `start + 20 + 64`.
2. **v2 (Godot 3.x)**: Introduces flags and an optional relative file base (`PACK_REL_FILEBASE`). The directory follows the header plus 64 reserved bytes unless configured otherwise.
3. **v3 and v4 (Godot 4.x)**: Introduce explicit 64-bit fields for `file_base` and `dir_offset`, shifting away from fixed-offset structures.

```mermaid
graph TD
    A["PckHeader::parse_inner"] --> B{"format_version <= 1"}
    B -- Yes --> C["Assign v0/v1 fixed offsets: dir_offset = start + 84"]
    B -- No --> D["Read flags and raw_file_base"]
    D --> E{"format_version >= 3 or REL_FILEBASE"}
    E -- Yes --> F["file_base = raw_file_base + start"]
    E -- No --> G["file_base = raw_file_base"]
    D --> H{"format_version >= 3"}
    H -- Yes --> I["dir_offset = explicit_dir + start"]
    H -- No --> J["dir_offset = start + 32 + 64"]
```

Title: Format Version Branching Logic in Code Space
Sources: `[src/pck.rs:86-121]()`

---

## Flags and Offsets (`file_base` and `dir_offset`)

PCK headers contain bitfield flags that alter how file entries and directories are read:

- **Directory Flags (`PACK_*`)**:
  - `PACK_DIR_ENCRYPTED` (`1 << 0`): Indicates that the file table directory is encrypted and requires decryption keys. Checked via `PckHeader::dir_encrypted`.
  - `PACK_REL_FILEBASE` (`1 << 1`): Specifies that `file_base` is relative to the start of the pack file. Checked via `PckHeader::rel_filebase`.
  - `PACK_SPARSE_BUNDLE` (`1 << 2`): Used for Android/iOS sparse pack variants.
- **File Flags (`PACK_FILE_*`)**:
  - `PACK_FILE_ENCRYPTED` (`1 << 0`): Individual file data is encrypted.
  - `PACK_FILE_REMOVAL` (`1 << 1`): File marked as removed by a patch/delta pack.
  - `PACK_FILE_DELTA` (`1 << 2`): File represents a delta patch.

`file_base` establishes the absolute starting offset where actual file assets reside within the container or outer binary, whereas `dir_offset` points to the file table index.

Sources: `[src/pck.rs:18-31]`, `[src/pck.rs:48-56]`, `[src/pck.rs:173-183]()`

---

## File Table Entries (`PckEntry`)

Following the directory offset, the PCK file table stores a sequence of file descriptors (`PckEntry`). Each entry contains path strings, data offsets relative to `file_base`, sizes, MD5 checksums, and entry flags.

```mermaid
classDiagram
    class PckHeader {
        +u64 start
        +u32 format_version
        +u32 flags
        +u64 file_base
        +u64 dir_offset
        +dir_encrypted() bool
        +rel_filebase() bool
        +looks_valid(u64 file_len) bool
    }

    class PckEntry {
        +String path
        +u64 offset
        +u64 size
        +md5 [u8; 16]
        +u32 flags
        +encrypted() bool
        +removed() bool
        +delta() bool
    }

    PckHeader --> PckEntry : "Indexes file table at dir_offset"
```

Title: Core PCK Parser Entities in Code Space
Sources: `[src/pck.rs:33-46]`, `[src/pck.rs:162-183]()`

---

## Validation and Relaxed Parsing

To support binary files where the `GDPC` magic signature has been obfuscated or renamed, `gore` provides `PckHeader::parse_relaxed`. 

- `PckHeader::parse`: Requires strict adherence to `PACK_MAGIC`.
- `PckHeader::parse_relaxed`: Skips magic validation, allowing structural heuristics in `PckHeader::looks_valid` and `accept` to confirm validity based on version bounds, engine major ranges (`1..=6`), and boundary checks against `file_len`.

Sources: `[src/pck.rs:57-69]`, `[src/pck.rs:143-194]()`

---

# Page: Pack Location in Binaries

# Pack Location in Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binfmt.rs](src/binfmt.rs)
- [src/pck.rs](src/pck.rs)

</details>



## Purpose and Scope

This page documents how `gore` locates and parses Godot PCK pack containers (`.pck`) when embedded within compiled game executables (self-contained binaries) or distributed as standalone files. It covers binary container identification, PE and ELF section parsing implemented in `src/binfmt.rs`, and pack header parsing heuristics and relaxed signature matching (handling renamed `GDPC` magic) implemented in `src/pck.rs`.

Sources: `src/binfmt.rs:1-125`, `src/pck.rs:1-160`

---

## Container Identification

Godot games are distributed either as standalone `.pck` files or as self-contained executables where the pack is appended to the end of a PE (Windows), ELF (Linux), or Mach-O (macOS) binary. The function `container_kind` inspects the initial magic bytes of a binary buffer to determine its format.

```mermaid
graph TD
    InputData["Input Data Buffer"] --> CheckMZ{"data[0..2] == 'MZ'?"}
    CheckMZ -- Yes --> RetPE["PE (Windows)\nsrc/binfmt.rs:148"]
    CheckMZ -- No --> CheckELF{"data[0..4] == 0x7fELF?"}
    CheckELF -- Yes --> RetELF["ELF (Linux/macOS)\nsrc/binfmt.rs:150"]
    CheckELF -- No --> CheckMachO{"Mach-O Magics?"}
    CheckMachO -- Yes --> RetMachO["Mach-O (macOS)\nsrc/binfmt.rs:152"]
    CheckMachO -- No --> CheckPCK{"PACK_MAGIC matches?"}
    CheckPCK -- Yes --> RetPCK["PCK (standalone pack)\nsrc/pck.rs:10"]
    CheckPCK -- No --> RetUnk["unknown\nsrc/binfmt.rs:161"]
```

Sources: `src/binfmt.rs:146-163`, `src/pck.rs:10`

---

## PE and ELF Section Parsing

To narrow down searches for encryption keys and embedded data structures within compiled binaries, `gore` parses executable section headers. This allows the scanner to target initialized data segments (`.data`, `.rdata`, `.rodata`) where Godot exporters typically store key blobs.

### PE (Windows) Section Reader

The `pe_sections` function verifies the `MZ` dos header, locates the PE signature offset at index `0x3c`, reads the COFF header to determine the number of sections, and extracts section names and file ranges [src/binfmt.rs:17-54]().

### ELF (Linux/macOS) Section Reader

The `elf_sections` function checks for the `\x7fELF` magic, verifies 64-bit architecture and endianness, reads section header table offsets (`shoff`, `shentsize`, `shnum`, `shstrndx`), and iterates through section headers while skipping empty or `NOBITS` sections [src/binfmt.rs:57-123]().

### Candidate Ranges

The `candidate_ranges` function combines PE and ELF section parsers to filter out code sections, retaining only segments containing `.data`, `.rdata`, `.rodata`, or `data` in their names. If no sections match, it falls back to scanning the entire file buffer [src/binfmt.rs:126-144]().

```mermaid
graph TD
    DataIn["Binary Buffer"] --> PECheck["pe_sections() / elf_sections()\nsrc/binfmt.rs:127"]
    PECheck --> FilterSections{"Sections Found?"}
    FilterSections -- Yes --> CheckNames["Filter by Name\n.data / .rdata / .rodata\nsrc/binfmt.rs:131"]
    CheckNames --> ReturnRanges["Return Filtered Ranges\nsrc/binfmt.rs:136"]
    FilterSections -- No --> Fallback["Fallback to ..data.len()\nsrc/binfmt.rs:141"]
```

Sources: `src/binfmt.rs:1-144`

---

## PCK Header Parsing and Heuristics

Once a potential offset for a PCK container is identified, `PckHeader::parse` or `PckHeader::parse_relaxed` reads the 40-byte header structure. 

```mermaid
graph TD
    ParseStart["PckHeader::parse() / parse_inner()\nsrc/pck.rs:57"] --> CheckMagic{"check_magic == true?"}
    CheckMagic -- Yes --> VerifyMagic["Verify PACK_MAGIC 'GDPC'\nsrc/pck.rs:78"]
    CheckMagic -- No --> ReadVersion["Read format_version\nsrc/pck.rs:81"]
    VerifyMagic --> ReadVersion
    ReadVersion --> CheckVer{"format_version <= V1?"}
    CheckVer -- Yes --> V0V1Path["Handle v0/v1 Header Layout\nsrc/pck.rs:88"]
    CheckVer -- No --> V2V3V4Path["Handle v2/v3/v4 Flags, file_base, dir_offset\nsrc/pck.rs:105"]
    V0V1Path --> Validate["looks_valid()\nsrc/pck.rs:143"]
    V2V3V4Path --> Validate
```

### Format Versions and Offsets

- **v0 & v1 (Godot 2.x / 3.x)**: Do not contain flags or explicit file bases. The header is followed by 16 reserved `u32` fields before the file count [src/pck.rs:86-102]().
- **v2, v3 & v4**: Include a flags bitmask (`PACK_DIR_ENCRYPTED`, `PACK_REL_FILEBASE`, `PACK_SPARSE_BUNDLE`) and `file_base` offsets. `file_base` can be absolute or relative to the pack start depending on the format version and `PACK_REL_FILEBASE` flag [src/binfmt.rs:105-139]().

### Relaxed Parsing and Obfuscation Handling

To support binaries where developers have obfuscated the engine by renaming the `GDPC` magic (`0x4350_4447`), `PckHeader::parse_relaxed` skips magic verification (`check_magic = false`) [src/pck.rs:63-69](). Structural correctness is subsequently enforced by `looks_valid`, which ensures that engine version fields are non-zero, format versions do not exceed `PACK_FORMAT_V4`, and directory and file base offsets reside within the bounds of the file [src/pck.rs:143-160]().

Sources: `src/pck.rs:1-194`

---

# Page: Cryptography and Key Recovery

# Cryptography and Key Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto.rs](src/crypto.rs)
- [src/keyfind.rs](src/keyfind.rs)

</details>



## Purpose and Scope

The cryptography and key recovery subsystem in `gore` handles encrypted Godot project packs (`.pck`) and recovers embedded export keys from compiled game binaries. It mirrors the Godot engine's cryptographic implementation, specifically matching `core/io/file_access_encrypted.cpp` and `core/crypto/crypto_core.cpp` [src/crypto.rs:1-3](). 

This parent page provides a high-level summary of how cryptographic primitives and the parallel key search engine operate together. For deep technical specifications, structure layouts, and algorithm mechanics, refer to the child pages.

---

## 3.1 Crypto Primitives

Godot utilizes AES-256 in Cipher Feedback (CFB) mode alongside MD5 hashing for encrypted file access and pack headers. The `src/crypto.rs` module defines core operations including block encryption, CFB stream transformation, and the `EncryptedBlob` framing structure [src/crypto.rs:1-166](). It also provides utility routines to parse 64-character hexadecimal keys or derive keys from password strings using engine-compatible MD5 transformations [src/crypto.rs:168-192]().

For details, see [Crypto Primitives](#3.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["AES-256-CFB Cipher"]
      B["Encrypted Blob Framing"]
      C["Key Derivation"]
    end
    subgraph "Code Entity Space"
      D["src/crypto.rs::cfb_decrypt"]
      E["src/crypto.rs::EncryptedBlob"]
      F["src/crypto.rs::key_from_password"]
    end
    A --> D
    B --> E
    C --> F
```
*Diagram: Bridging cryptographic concepts to code structures in `src/crypto.rs`.*

**Sources:** [src/crypto.rs:1-192]()

---

## 3.2 Key Search Engine

When a Godot exporter compiles a project with encryption, the 32-byte AES key (`KEY_LEN`) is embedded somewhere within the target executable binary. Recovering this key involves scanning millions of candidate windows and validating them against the encrypted file table [src/keyfind.rs:1-11](). 

The `src/keyfind.rs` module treats the encrypted file table as an oracle, testing candidates using multiple structural strictness tiers (`Strict`, `Loose`, `Weak`, `Utf8`) [src/keyfind.rs:19-33](). It leverages Rayon for parallel chunked scanning, employs prefilters to discard low-entropy byte sequences, and supports brute-force password evaluation [src/keyfind.rs:13-156]().

For details, see [Key Search Engine](#3.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Oracle Verification"]
      B["Scan Tiers"]
      C["Parallel Chunked Sweep"]
    end
    subgraph "Code Entity Space"
      D["src/keyfind.rs::Oracle"]
      E["src/keyfind.rs::Tier"]
      F["src/keyfind.rs::sweep_chunk"]
    end
    A --> D
    B --> E
    C --> F
```
*Diagram: Bridging key search concepts to code structures in `src/keyfind.rs`.*

**Sources:** [src/keyfind.rs:1-186](), [src/crypto.rs:1-9]()

---

# Page: Crypto Primitives

# Crypto Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto.rs](src/crypto.rs)

</details>



## Purpose and Scope
This page details the implementation of cryptographic primitives in `gore`, located in `[src/crypto.rs]()`. The module mirrors Godot's `core/io/file_access_encrypted.cpp` and `core/crypto/crypto_core.cpp`, supplying the necessary cryptographic operations to handle encrypted PCK files, packs, and script blocks. Specifically, it covers AES-256 block operations, CFB mode stream encryption/decryption, the `EncryptedBlob` serialization layout, MD5 hashing, and hex-encoded key utilities.

Sources: `[src/crypto.rs:1-3]()`

---

## AES Block Operations and CFB Mode

Godot uses AES-256-CFB (with a segment size of 128 bits) for file-level encryption. `[src/crypto.rs]()` implements efficient keystream generation and block ciphers using the `aes` crate.

### Core Operations
- **`aes_encrypt_block`**: Encrypts a single 16-byte block using AES-256 in ECB mode. Because it builds a fresh key schedule on every invocation, it is optimized for one-shot probes during key recovery (`[src/crypto.rs:23-33]()`).
- **`block_keystream`**: Performs block encryption using an already-scheduled `Aes256` cipher instance. This serves as the inner hot-path helper for bulk stream processing (`[src/crypto.rs:35-41]()`).
- **`cfb_decrypt` / `cfb_encrypt`**: Implements 128-bit CFB mode decryption and encryption. The cipher is scheduled once per stream. The feedback mechanism relies on the previous *ciphertext* block, maintaining exact compatibility with Godot's `CryptoCore::decrypt_cfb` (`[src/crypto.rs:43-84]()`).

```table
Function Name        | Input Parameters                 | Return Type     | Description
----------------     | -------------------------------- | --------------- | ------------------------------------------------
`md5`                | `data: &[u8]`                    | `[u8; 16]`      | Computes MD5 digest
`aes_encrypt_block`  | `key: &[u8; 32], block: &[u8; 16]`| `[u8; 16]`      | Single-block AES-256 ECB encryption (schedule per call)
`cfb_decrypt`        | `data: &[u8], key: &[u8; 32], iv: &[u8; 16]` | `Vec<u8>`  | AES-256-CFB stream decryption
`cfb_encrypt`        | `data: &[u8], key: &[u8; 32], iv: &[u8; 16]` | `Vec<u8>`  | AES-256-CFB stream encryption
```

Sources: `[src/crypto.rs:1-84]()`

---

## EncryptedBlob Layout and Parsing

Godot's `FileAccessEncrypted` format without a magic header structures encrypted payloads into a strict binary layout. The `EncryptedBlob` struct represents this framing.

### Binary Layout Specification
```text
[16 bytes] MD5 of the plaintext
[ 8 bytes] Plaintext length (u64, little endian)
[16 bytes] Initialization Vector (IV)
[   n    ] AES-256-CFB ciphertext (padded to a multiple of 16 bytes)
```

### Struct Representation & Methods
The `EncryptedBlob` struct captures these fields along with helpers for parsing and validation:

```rust
pub struct EncryptedBlob {
    pub plaintext_md5: [u8; 16],
    pub plaintext_len: u64,
    pub iv: [u8; IV_LEN],
    pub ciphertext: Vec<u8>,
}
```

- **`EncryptedBlob::HEADER_SIZE`**: Defined as `40` bytes (`16 + 8 + 16`) [src/crypto.rs:104].
- **`EncryptedBlob::parse_header`**: Reads the MD5, length, and IV from a byte slice without consuming ciphertext [src/crypto.rs:111-126].
- **`EncryptedBlob::ciphertext_len`**: Computes the required ciphertext length, aligning the plaintext length up to the nearest 16-byte boundary [src/crypto.rs:128-136].
- **`EncryptedBlob::decrypt`**: Decrypts `ciphertext` using `cfb_decrypt`, truncates padding to match `plaintext_len`, and verifies the resulting plaintext's MD5 sum [src/crypto.rs:143-154].
- **`EncryptedBlob::parse`**: Parses both header and ciphertext payload from a byte buffer [src/crypto.rs:156-165].

### Diagram: EncryptedBlob Processing Flow

```mermaid
graph TD
    InputBuf["Raw Buffer"] --> ParseFunc["EncryptedBlob::parse()"]
    ParseFunc --> ParseHeader["EncryptedBlob::parse_header()"]
    ParseHeader --> ExtractMeta["Extract MD5, Length, IV"]
    ExtractMeta --> CalcLen["EncryptedBlob::total_len() & ciphertext_len()"]
    CalcLen --> SliceCipher["Slice Ciphertext Payload"]
    SliceCipher --> StructInstance["EncryptedBlob Struct"]
    StructInstance --> DecryptMethod["EncryptedBlob::decrypt()"]
    DecryptMethod --> CFB["cfb_decrypt()"]
    CFB --> Truncate["Truncate to plaintext_len"]
    Truncate --> VerifyMD5["md5() Check"]
    VerifyMD5 -->|Match| OutputPlain["Plaintext Data"]
    VerifyMD5 -->|Mismatch| ReturnNone["None"]

    style InputBuf fill:#f9f,stroke:#333,stroke-width:2px
    style StructInstance fill:#f9f,stroke:#333,stroke-width:2px
    style OutputPlain fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `[src/crypto.rs:86-166]()`

---

## Key Utilities and Hashing

Godot allows specifying keys either as direct 64-character hexadecimal strings or derived via passwords using `FileAccessEncrypted::open_and_parse_password`.

### Key Derivation Functions
- **`md5`**: Wrapper around the `md5` crate to compute a 16-byte digest (`[src/crypto.rs:14-21]`).
- **`key_from_password`**: Derives a 32-byte AES key from a password string by computing the MD5 sum of the password bytes and encoding it as its 32-character lowercase hexadecimal text representation (`[src/crypto.rs:170-178]`).
- **`parse_hex_key`**: Validates and parses 64-character hex strings (with optional `0x` prefixes) into a 32-byte binary key array (`[src/crypto.rs:187-193]`).

### Diagram: Key Utilities & Derivation Flow

```mermaid
graph TD
    InputPass["Password String"] --> PassBytes["password.as_bytes()"]
    PassBytes --> MD5Func["md5()"]
    MD5Func --> HexEncode["Hex Digit Conversion: key_from_password()"]
    HexEncode --> KeyOutput["[u8; 32] Key"]

    InputHex["Hex Key String"] --> Trim["Trim whitespace & 0x prefix"]
    Trim --> LenCheck{"Length == 64?"}
    LenCheck -->|Yes| ParseBytes["Parse Hex Pairs"]
    LenCheck -->|No| Err["Return None"]
    ParseBytes --> KeyOutput

    style InputPass fill:#f9f,stroke:#333,stroke-width:2px
    style InputHex fill:#f9f,stroke:#333,stroke-width:2px
    style KeyOutput fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `[src/crypto.rs:13-21]`, `[src/crypto.rs:168-193]()`

---

# Page: Key Search Engine

# Key Search Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/keyfind.rs](src/keyfind.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

The Key Search Engine (`src/keyfind.rs`) is responsible for recovering the 256-bit AES pack encryption key embedded within Godot game binaries or standalone package files [src/keyfind.rs:3-6](). Because the Godot exporter obfuscates or embeds the key inside compiled binaries alongside millions of windows of random bytes, the search engine utilizes the pack's encrypted file table as a cryptographic oracle [src/keyfind.rs:7-11](). This section details oracle verification, strictness scan tiers, parallel chunked scanning, sliding-window prefilters, and wordlist-based brute-forcing.

Sources: `src/keyfind.rs:1-12`

---

## Oracle Verification and Decryption Testing

The Godot pack's file table begins with a length field specifying the size of the first file path [src/keyfind.rs:7-9](). The engine defines an `Oracle` struct that captures the initialization vector (`iv`) and the ciphertext blocks (`ct`) of the encrypted directory section [src/keyfind.rs:35-51]().

When testing a 32-byte candidate key (`KEY_LEN`), the `Oracle::test` function performs a partial AES-CFB decryption of the first block and checks structural invariants [src/keyfind.rs:57-70](). 

```mermaid
graph TD
    subcode["Code Entity Space"]
    direction TB
    InputKey["[key: &[u8; KEY_LEN]]"] --> EncryptBlock["[crypto::aes_encrypt_block()]"]
    OracleData["[Oracle::ct & iv]"] --> XorOp["[XOR with Keystream Block]"]
    EncryptBlock --> XorOp
    XorOp --> ParseLen["[u32::from_le_bytes(pt0[0..4])]"]
    ParseLen --> ValidateLength{["4 <= len <= 1MB && len % 4 == 0"]}
    ValidateLength -- Yes --> ValidatePath["[Check Path Bytes against Tier]"]
    ValidateLength -- No --> Reject["[Return None]"]
    ValidatePath -- Valid --> Accept["[Return Some(score)]"]
    ValidatePath -- Invalid --> Reject

    style subcode fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Oracle verification data flow mapping natural language evaluation to `Oracle::test`.*

Sources: `src/keyfind.rs:35-104`, `src/crypto.rs:1-25`

---

## Scan Tiers

To balance false positives against valid non-standard file paths, `gore` implements four distinct structural validation tiers (`Tier`) [src/keyfind.rs:19-33](). Each tier progressively relaxes constraints on the decrypted path bytes:

| Tier | Description | Validation Rule (`byte_ok` / post-checks) | Source Reference |
| :--- | :--- | :--- | :--- |
| `Strict` | Standard pack paths | Requires path characters (`is_path_byte`), and the path must *not* start with a separator or control character (`is_path_start`). | `[src/keyfind.rs:20-24]`, `[src/keyfind.rs:85-91]()` |
| `Loose` | Permissive path characters | First path must use path characters only (`is_path_byte`). | `[src/keyfind.rs:25-26]`, `[src/keyfind.rs:92]()` |
| `Weak` | Printable ASCII | First path must consist entirely of printable ASCII bytes (`0x20..=0x7e`). | `[src/keyfind.rs:27-28]`, `[src/keyfind.rs:93-100]()` |
| `Utf8` | UTF-8 and non-Latin paths | Allows high bytes and any non-control bytes (`b >= 0x20`), leaning heavily on the length field and MD5 verification. | `[src/keyfind.rs:29-32]`, `[src/keyfind.rs:75-78]`, `[src/keyfind.rs:101]()` |

Sources: `src/keyfind.rs:19-104`

---

## Parallel Chunked Scanning and Prefilters

Scanning multi-megabyte or gigabyte game binaries sequentially would leave multi-core processors idle [src/keyfind.rs:125-130](). The engine divides scan targets into fixed-size chunks using Rayon for data-parallel execution [src/keyfind.rs:15-17](), `[src/keyfind.rs:125-130]()`.

```mermaid
graph LR
    subcode2["Code Entity Space"]
    direction LR
    Binary["[Binary Data Mmap]"] --> SplitChunks["[chunks(ranges, data_len)]"]
    SplitChunks --> Chunk1["[Chunk 1: 1MiB + Overlap]"]
    SplitChunks --> Chunk2["[Chunk 2: 1MiB + Overlap]"]
    Chunk1 --> Rayon["[rayon::prelude::*]"]
    Chunk2 --> Rayon
    Rayon --> Sweep["[sweep_chunk()]"]
    Sweep --> Prefilter["[passes_prefilter()]"]
    Prefilter --> OracleTest["[Oracle::test()]"]
    OracleTest --> Hit["[KeyHit]"]

    style subcode2 fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Parallel chunked scanning pipeline showing overlap handling and prefilter stages.*

### Key Characteristics of Chunking and Prefiltering:
* **Chunk Sizing and Overlap:** Chunks are sliced into `CHUNK` (1 MiB) blocks with a `KEY_LEN - 1` overlap [src/keyfind.rs:131](), `[src/keyfind.rs:157-179]()`. This guarantees that keys straddling chunk boundaries are evaluated correctly.
* **Distinct Byte Prefilter:** Before invoking the expensive AES key schedule, `passes_prefilter` inspects 32-byte windows to verify they contain at least `MIN_DISTINCT_BYTES` (12) unique values [src/keyfind.rs:135-155](). This immediately discards padding, zero-filled segments, and uniform blocks in `.rodata`. Exhaustive final passes bypass this optimization to recover degenerate keys.

Sources: `src/keyfind.rs:116-186`

---

## Wordlist and Password Brute Force

When explicit key extraction via raw byte scanning fails or when dealing with password-protected packs, `gore` supports derivation-based key recovery via command-line wordlists [src/main.rs:54-56](). Candidate strings from the wordlist are transformed into cryptographic keys through key-derivation or hashing functions before being passed through the oracle validation loop.

Sources: `src/main.rs:54-56`, `src/keyfind.rs:35-104`

---

# Page: Extraction and Project Recovery

# Extraction and Project Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extract.rs](src/extract.rs)
- [src/gdre.rs](src/gdre.rs)

</details>



The fourth phase of the Godot RE workflow focuses on transforming raw, parsed PCK container payloads into usable filesystem structures and complete, openable Godot projects. Once a game binary or encrypted package has been located and decrypted, `gore` provides the mechanics to pull raw assets out safely, invoke reference tools like GDRE Tools (`gdsdecomp`) for script decompilation and project recovery, and provision the necessary Godot editors and GDExtension plugins.

For a comprehensive breakdown of the child components, refer to the following pages:
- [File Extraction Pipeline](#4.1)
- [GDRE Tools Integration](#4.2)
- [Plugins and Editor Provisioning](#4.3)

---

## 4.1 File Extraction Pipeline

The file extraction pipeline is responsible for mapping internal virtual paths (`res://` and `user://`) to secure relative file system paths, handling optional file-level decryption (`FileAccessEncrypted`), and writing assets to disk in parallel using thread pools [src/extract.rs:1-173]().

Path sanitization ensures that malicious or malformed asset paths cannot escape the target output directory via path traversal patterns like `../` [src/extract.rs:23-60](). Concurrently, individual file payloads are decoded, verified against embedded MD5 checksums where applicable, and flushed to disk concurrently with Rayon [src/extract.rs:113-173]().

For deep technical details, implementation mechanics, and error statistics handling, see [File Extraction Pipeline](#4.1).

Sources: `src/extract.rs:1-173`

---

## 4.2 GDRE Tools Integration

While basic asset extraction recovers raw textures, audio, and scenes, full project recovery—particularly the decompilation of compiled `.gdc`/`.gde` bytecode scripts back into readable GDScript—requires integration with GDRE Tools (`gdsdecomp`) [src/gdre.rs:1-112]().

`gore` locates the `gdre_tools` binary across standard installation directories, environment variables, and the system `PATH`, executing it with customized arguments [src/gdre.rs:15-72](). To handle concurrent terminal streams and prevent progress bar flickering caused by multiple background tasks (`gdsdecomp` running parallel export and cache generation routines), an asynchronous output pumping mechanism and custom terminal `Renderer` normalize the child process's stderr and stdout [src/gdre.rs:74-147]().

For full information on discovery heuristics, stream pumps, and progress rendering, see [GDRE Tools Integration](#4.2).

Sources: `src/gdre.rs:1-112`

---

## 4.3 Plugins and Editor Provisioning

Restoring a functional Godot project often requires more than just assets and scripts. Games frequently rely on native GDExtension plugins (such as FMOD, Spine, or Sentry) to provide audio, animation, or telemetry subsystems. Furthermore, opening or rebuilding the project demands compatible Godot editor binaries and export templates.

The provisioning layer handles the discovery, remote fetching via HTTP with caching layers, and placement of required GDExtension binaries and editor versions to match the target game's engine release version.

For details on extension restoration algorithms and editor downloading, see [Plugins and Editor Provisioning](#4.3).

---

## Architecture Overview

The following diagram bridges the natural language concepts of the recovery pipeline to their corresponding code entities within the codebase.

Diagram: Recovery Subsystems to Code Entities
```mermaid
graph TD
    subsystem1["File Extraction Pipeline"] --> code1["src/extract.rs"]
    code1 --> fn1["extract()"]
    code1 --> fn2["safe_relative_path()"]
    code1 --> fn3["decode_entry()"]

    subsystem2["GDRE Tools Integration"] --> code2["src/gdre.rs"]
    code2 --> fn4["locate()"]
    code2 --> fn5["run()"]
    code2 --> fn6["Renderer"]

    subsystem3["Plugins & Editor Provisioning"] --> code3["src/main.rs"]
    
    classDef default stroke:#000,fill:none;
```

Sources: `src/extract.rs:1-173`, `src/gdre.rs:1-112`

---

# Page: File Extraction Pipeline

# File Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extract.rs](src/extract.rs)

</details>



## Purpose and Scope

The File Extraction Pipeline is responsible for transforming parsed Godot PCK container entries into actual files on disk. Implemented primarily in `src/extract.rs`, it handles path sanitization for `res://` and `user://` roots, conditional decryption of `FileAccessEncrypted` assets, parallel decoding and writing via Rayon, and integrity validation via MD5 checksums.

Sources: `[src/extract.rs:1-191]()`

---

## Path Sanitization and Security

To prevent path traversal vulnerabilities (e.g., malicious entries containing `../../etc/passwd`), `gore` processes every PCK entry path through `safe_relative_path`. 

The function handles three URI schemes:
- `res://`: Strips the prefix and pushes normal path components.
- `user://`: Maps the prefix into a distinct local folder name (`@@user@@`) before pushing components.
- Raw paths: Splits and pushes components directly.

It then iterates over all components of the resulting `PathBuf`, rejecting any path that contains non-normal components (such as parent directory traversals like `..`).

```rust
pub fn safe_relative_path(raw: &str) -> Option<PathBuf> {
    // ...
}
```

Sources: `[src/extract.rs:23-60]()`

---

## Entry Decoding and Decryption

For each file to be extracted, `decode_entry` retrieves the raw byte slice from the PCK data buffer. If the entry is marked as encrypted (`entry.encrypted()`), it parses the `FileAccessEncrypted` blob header, extracts the padded ciphertext, and decrypts it using the provided AES-256-CFB key. Unencrypted entries are sliced directly from the container buffer based on their offset and size.

```rust
fn decode_entry(
    data: &[u8],
    pck: &Pck,
    entry: &PckEntry,
    key: Option<&[u8; KEY_LEN]>,
) -> Result<(Vec<u8>, bool)> {
    // ...
}
```

Sources: `[src/extract.rs:65-107]()`

---

## Parallel Extraction Pipeline

The main entry point for the pipeline is `extract`. It operates in distinct phases to ensure performance and thread safety:

1. **Job Filtering**: Iterates through all entries in `pck.entries`, dropping removed entries or those failing `safe_relative_path`, and mapping survivors to absolute output paths (`[src/extract.rs:120-127]()`).
2. **Directory Creation**: Collects unique parent directories and creates them sequentially up front to prevent race conditions during parallel execution (`[src/extract.rs:129-140]()`).
3. **Parallel Processing**: Uses Rayon's `par_iter()` to decode/decrypt, verify MD5 checksums (if provided by the pack), and write files to disk concurrently (`[src/extract.rs:143-156]()`).
4. **Statistics Aggregation**: Collects execution metrics into an `ExtractStats` struct (`[src/extract.rs:13-20]`, `[src/extract.rs:158-172]()`).

```mermaid
graph TD
    A["Pck"] --> B["extract()"]
    B --> C["safe_relative_path()"]
    B --> D["fs::create_dir_all()"]
    B --> E["Rayon par_iter()"]
    E --> F["decode_entry()"]
    F --> G{"entry.encrypted()?"}
    G -->|Yes| H["EncryptedBlob::decrypt()"]
    G -->|No| I["Slice Plaintext"]
    H --> J["MD5 / Size Check"]
    I --> J
    J --> K["fs::write()"]
    K --> L["ExtractStats"]
```
Sources: `[src/extract.rs:1-173]()`

---

## Code Entity Architecture Mapping

The following diagram bridges the high-level concepts of the extraction pipeline to the exact code symbols and functions defined in the codebase.

```mermaid
graph TD
    subgraph "Extraction Orchestration"
        A["Extract Function" -->|"calls"| B["extract()"]
        C["Extraction Statistics" -->|"returns"| D["ExtractStats"]
    end

    subgraph "Security & Path Handling"
        E["Path Sanitizer" -->|"defines"| F["safe_relative_path()"]
    end

    subgraph "Decoding & Cryptography"
        G["Entry Decoder" -->|"defines"| H["decode_entry()"]
        I["Encrypted Blob" -->|"uses"| J["EncryptedBlob"]
    end

    B --> F
    B --> H
    H --> J
```
Sources: `[src/extract.rs:1-173]()`, `[src/crypto.rs:1-100]()`

---

# Page: GDRE Tools Integration

# GDRE Tools Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gdre.rs](src/gdre.rs)

</details>



## Purpose and Scope

This section documents the integration layer between `gore` and GDRE Tools (`gdsdecomp`), which serves as the reference implementation for full Godot project recovery and asset decompilation [src/gdre.rs:1-2](). The core module (`src/gdre.rs`) handles binary discovery across standard system paths and environment configurations, manages subprocess execution with isolated I/O streams, and implements a specialized terminal progress renderer to normalize interlaced output from concurrent GDRE tasks.

Sources: `[src/gdre.rs:1-11]()`

## Binary Location Strategy (`locate`)

The `gore` utility attempts to find the GDRE Tools executable (`gdre_tools`) via a hierarchical search strategy implemented in `locate()` [src/gdre.rs:15-72](). 

The resolution order is structured as follows:
1. **Explicit Path**: If an explicit path parameter is supplied to `locate()`, it is validated for existence and returned immediately [src/gdre.rs:16-20]().
2. **Environment Override**: The environment variable `GORE_GDRE` is checked for a custom path [src/gdre.rs:21-26]().
3. **System `PATH`**: The system `PATH` environment variable is scanned using platform-specific binary naming conventions (`gdre_tools.exe` on Windows; `gdre_tools`, `gdre_tools.arm64`, `gdre_tools.x86_64` on macOS; `gdre_tools`, `gdre_tools.x86_64`, `gdre_tools.aarch64` on Linux) [src/gdre.rs:28-47]().
4. **Common Directories**: Standard user and system installation directories are inspected, including `.local/share/gdre_tools`, `.local/share/gore`, `bin`, `Applications`, `/usr/local/bin`, and `/usr/bin` relative to user home folders (`HOME`, `USERPROFILE`, `LOCALAPPDATA`, `APPDATA`) [src/gdre.rs:49-70]().

```mermaid
graph TD
    A["Start locate()"] --> B{{"explicit Path Provided?"}}
    B -- "Yes" --> C{{"Exists?"}}
    C -- "Yes" --> D["Return explicit Path"]
    C -- "No" --> E
    B -- "No" --> E{{"GORE_GDRE env set?"}}
    E -- "Yes" --> F{{"Exists?"}}
    F -- "Yes" --> G["Return GORE_GDRE Path"]
    F -- "No" --> H
    E -- "No" --> H["Scan system PATH"]
    H --> I{{"Found candidate?"}}
    I -- "Yes" --> J["Return candidate Path"]
    I -- "No" --> K["Scan common installation dirs"]
    K --> L{{"Found in HOME/bin/usr?"}}
    L -- "Yes" --> M["Return candidate Path"]
    L -- "No" --> N["Return None"]

    sub-class-mapping
    class locate code-entity;
```
*Figure 1: Binary Location Control Flow in `locate()`.*

Sources: `[src/gdre.rs:15-72]()`

## Process Execution and Stream Pumps (`run`, `pump`)

Once the binary is located, `run()` spawns GDRE Tools as a child process with standard input suppressed (`Stdio::null()`) and output/error streams captured via pipes (`Stdio::piped()`) [src/gdre.rs:80-87](). 

Because GDRE Tools often runs multiple sub-tasks concurrently (such as resource export, C# compilation, and filesystem cache generation), its output interleaves carriage returns (`\r`) and newlines (`\n`) with external tool outputs (like `dotnet`). To prevent corruption of the terminal interface, `gore` creates background threads running `pump()` for both `stdout` and `stderr` [src/gdre.rs:90-98]().

The `pump()` function reads data chunks from the stream buffer and splits content on carriage return (`\r`) or newline (`\n`) boundaries before feeding individual segments into a thread-safe `Renderer` instance [src/gdre.rs:121-147]().

```mermaid
graph TD
    subgraph "Process Boundary"
        GP["gdre_tools Process"] -->|stdout/stderr pipe| P1["pump() thread stdout"]
        GP -->|stdout/stderr pipe| P2["pump() thread stderr"]
    end
    
    P1 -->|Segment chunks \r/\n| R["Arc<Mutex<Renderer>>"]
    P2 -->|Segment chunks \r/\n| R
    
    subgraph "gore Main"
        R --> RendererSegment["Renderer::segment()"]
        RendererSegment --> TTY["Console Output / TTY"]
    end

    classDef codeEntity fill:#f9f,stroke:#333,stroke-width:2px;
    class P1,P2,R,RendererSegment pump;
```
*Figure 2: Stream pumping architecture mapping threads to `pump()` and `Renderer`.*

Sources: `[src/gdre.rs:80-147]()`

## Terminal Progress Rendering (`Renderer`, `Task`)

GDRE Tools outputs dynamic progress updates by repeatedly overwriting lines using `\r`. The `Renderer` struct maintains an internal representation of active operations to clean up output presentation [src/gdre.rs:165-174]().

Key components of the progress engine:
* **`Task`**: Tracks an individual running operation by its `name`, completion `percent`, and last seen timestamp `seen` [src/gdre.rs:150-154]().
* **`TASK_STALE`**: A duration threshold set to `2500` milliseconds; tasks that have not reported progress within this window are considered finished or stale [src/gdre.rs:157-157]().
* **ANSI Stripping and Segment Parsing**: Segments passed to `Renderer::segment()` are scrubbed of ANSI escape codes via `strip_ansi()`, trimmed, and evaluated to detect single-line progress redraws versus diagnostic logging [src/gdre.rs:187-190]().

Sources: `[src/gdre.rs:150-200]()`

---

# Page: Plugins and Editor Provisioning

# Plugins and Editor Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/download.rs](src/download.rs)
- [src/godot.rs](src/godot.rs)
- [src/plugins.rs](src/plugins.rs)

</details>



## Purpose and Scope
This page covers the technical architecture and implementation details of `gore`'s provisioning subsystems. Specifically, it details how `gore` manages an HTTP caching layer (`src/download.rs`), detects required Godot editor versions and templates while provisioning them for recovered projects (`src/godot.rs`), and restores native binaries for GDExtension plugins like FMOD, Spine, and Sentry (`src/plugins.rs`).

---

## 1. HTTP Download and Caching Layer

The download and caching layer provides robust HTTP transport utilities, path resolution for local application data, and streaming downloads with terminal progress rendering.

### Path Resolution and Data Directory
`gore` isolates its downloaded tools, editor binaries, and cached archives inside a designated data directory. The root data path is resolved via `data_dir()` [src/download.rs:10-24] using the following precedence:
1. The `GORE_HOME` environment variable.
2. On Windows, `LOCALAPPDATA` joined with `gore`.
3. The user's `HOME` or `USERPROFILE` directory joined with `.local/share/gore`.
4. The current directory (`.`) as a final fallback.

The cache directory is always a subdirectory named `cache` within the data root [src/download.rs:27-29].

### Streaming and Caching Mechanics
Remote files are fetched via helper functions built on top of `ureq`:
- `get_text(url)` and `get_json(url)` perform standard GET requests with a custom `"gore"` User-Agent header [src/download.rs:31-44].
- `exists(url)` queries headers via HTTP HEAD [src/download.rs:47-49].
- `fetch_cached(url, name)` checks whether a file already exists in the cache directory with a non-zero length before triggering a download [src/download.rs:51-61].

The `download(url, target)` function [src/download.rs:64-118] writes incoming streams to a temporary `.part` file. If standard error is connected to a TTY (`crate::gdre::stderr_is_tty()`), it prints live terminal progress updates showing downloaded megabytes, total size, and percentage. Upon successful completion, it verifies the content length and atomically renames the `.part` file to the final `target`.

```mermaid
graph TD
    A["fetch_cached(url, name)"] --> B{"cache_dir/name exists?"}
    B -- Yes --> C["Return cached PathBuf"]
    B -- No --> D["download(url, target)"]
    D --> E["Create .part file"]
    E --> F["Stream response into 64KiB buffer"]
    F --> G{"TTY detected?"}
    G -- Yes --> H["Print progress bar via eprint!"]
    G -- No --> I["Silent buffer write"]
    H --> J["Flush and rename .part to target"]
    I --> J
    J --> C

    sub5["Sources: src/download.rs:10-118"]
    style sub5 fill:none,stroke:none
```
Sources: [src/download.rs:10-118]()

---

## 2. Godot Editor and Template Provisioning

Recovered Godot projects require the precise version of the Godot editor they were exported with. Furthermore, C# projects require the .NET ("mono") build [src/godot.rs:1-6].

### Editor Specification (`EditorSpec`)
An `EditorSpec` struct represents the exact engine requirements of a project [src/godot.rs:14-20]:
```rust
pub struct EditorSpec {
    pub version: String,
    pub mono: bool,
}
```
Helper methods on `EditorSpec` compute standard release tags (e.g., appending `-stable` if no pre-release hyphen exists) and display labels [src/godot.rs:22-39].

### Detection Heuristics
The `detect(project)` function [src/godot.rs:46-80] inspects a recovered project directory using a cascading set of heuristics ordered by precision:
1. **C# SDK Version**: Scans for `.csproj` files and extracts the version string following `Godot.NET.Sdk/` [src/godot.rs:49-54, 95-115].
2. **GDRE Log Inspection**: Parses `gdre_export.log` for lines matching `Use Godot editor version ` or `Detected Engine Version:` [src/godot.rs:55-78].

### URL Construction and Binary Discovery
`gore` constructs download URLs targeting official GitHub releases in `godotengine/godot-builds` [src/godot.rs:144-170]. Platform suffixes (`linux.x86_64`, `win64.exe`, `macos.universal`) are resolved dynamically via `platform()` [src/godot.rs:128-141].

Once downloaded and extracted, `find_editor(dir)` traverses the installation folder recursively, handling macOS `.app` bundle hierarchies (`Contents/MacOS/Godot`) and filtering out console binaries and archive files to locate the executable [src/godot.rs:173-197].

```mermaid
graph TD
    A["detect(project: &Path)"] --> B{"is_mono(project)?"}
    B --> C{"csproj_sdk_version() found?"}
    C -- Yes --> D["Return EditorSpec { version, mono: true }"]
    C -- No --> E{"gdre_export.log exists?"}
    E -- Yes --> F["Parse 'Use Godot editor version' or 'Detected Engine Version'"]
    F --> G["Return EditorSpec"]
    E -- No --> H["Return None"]

    sub5["Sources: src/godot.rs:46-115"]
    style sub5 fill:none,stroke:none
```
Sources: [src/godot.rs:46-115]()

---

## 3. GDExtension Plugin Restoration

Games compiled for release only include native binaries (such as `.so`, `.dll`, or `.dylib` files) for the specific platform they were exported for. When a project is recovered on a different host platform, its GDExtension plugins lack the required local libraries [src/plugins.rs:1-11].

### Extension Discovery and Parsing
The restoration pipeline starts by locating all `.gdextension` files using `find_extensions(project)`, which recursively traverses directories up to a depth of 6 while skipping hidden files, `.bin`, and `.obj` folders [src/plugins.rs:95-124].

`parse_extension(project, file)` reads each `.gdextension` file to extract:
- Plugin name and configuration entries (`entry_symbol`) [src/plugins.rs:169-209].
- Host-specific dependency paths. It evaluates host feature tags against the running OS and architecture (`host_tags()`, `key_matches_host()`) [src/plugins.rs:127-166] to determine which native libraries the local editor needs (`needed` field in `Extension`) [src/plugins.rs:20-30].

### Restoration Flow
The `restore(project, game_dir, engine)` function [src/plugins.rs:55-91] iterates over discovered extensions that have missing files (`ext.missing()`):
1. **Local Game Folder Check**: Searches the original game directory (`game_dir`) for matching binaries via `copy_from_folder()` [src/plugins.rs:64-70].
2. **Upstream Fetching**: If libraries remain missing, `fetch_upstream()` attempts to download precompiled builds from known upstream sources [src/plugins.rs:72-81].

```mermaid
graph TD
    A["restore(project, game_dir, engine)"] --> B["find_extensions(project)"]
    B --> C["parse_extension() for each .gdextension"]
    C --> D{"ext.missing().is_empty()?"}
    D -- Yes --> E["Skip extension"]
    D -- No --> F{"game_dir provided?"}
    F -- Yes --> G["copy_from_folder(&ext, dir)"]
    G --> H{"Still missing libraries?"}
    F -- No --> H
    H -- Yes --> I["fetch_upstream(&ext, project, game_dir, engine)"]
    I --> J["Populate Outcome struct"]
    H -- No --> J

    sub5["Sources: src/plugins.rs:55-91, 95-124, 169-209"]
    style sub5 fill:none,stroke:none
```
Sources: [src/plugins.rs:55-91](), [src/plugins.rs:95-124](), [src/plugins.rs:169-209]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/pck_roundtrip.rs](tests/pck_roundtrip.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of the quality gates, automated testing infrastructure, and continuous integration (CI) pipelines established for `gore`. The validation framework ensures that PCK parsing, cryptographic decryption, oracle key recovery, and project file extraction operate correctly across multiple platforms and Godot format versions.

As a parent page, this section introduces the primary testing architectures and continuous integration pipelines. For deep technical details, refer to the child pages:
- [Integration Tests](#5.1) — Synthetic pack builder, `encrypt_blob`, roundtrip and CLI tests.
- [CI and Release Workflows](#5.2) — `ci.yml` checks and release.yml cross-platform matrix build, version validation, artifact publishing.

---

## Quality Gate Architecture

The quality assurance pipeline combines automated static analysis, strict code formatting enforcement, and comprehensive integration test suites executed on every push and pull request.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CodeFormatting"] --> B["StaticAnalysis"]
        B --> C["IntegrationTesting"]
        C --> D["CrossPlatformMatrix"]
    end
    subgraph "CodeEntitySpace"
        A --> E["cargo_fmt [.github/workflows/ci.yml:22]()"]
        B --> F["cargo_clippy [.github/workflows/ci.yml:23]()"]
        C --> G["pck_roundtrip_tests [tests/pck_roundtrip.rs:86]()"]
        D --> H["ci_workflow [.github/workflows/ci.yml:10]()"]
    end
```
Sources: `[.github/workflows/ci.yml:10-25]`, `[tests/pck_roundtrip.rs:86-169]()`

---

## 5.1. Integration Tests

Integration testing in `gore` centers around verifying end-to-end functionality—from crafting synthetic Godot pack containers to recovering encryption keys and extracting project files [tests/pck_roundtrip.rs:1-84](). 

The test suite constructs plain and encrypted PCK archives dynamically, verifying header parsing, table decryption via AES-256-CFB routines, and file extraction matching original payloads [tests/pck_roundtrip.rs:86-169]().

```mermaid
graph LR
    subgraph "TestExecution"
        I["SyntheticPackBuilder [tests/pck_roundtrip.rs:31]()"] --> J["EncryptionBlock [tests/pck_roundtrip.rs:9]()"]
        J --> K["PckOpenValidation [tests/pck_roundtrip.rs:97]()"]
        K --> L["OracleKeyScan [tests/pck_roundtrip.rs:151]()"]
        L --> M["FileExtractionCheck [tests/pck_roundtrip.rs:128]()"]
    end
```
Sources: `[tests/pck_roundtrip.rs:9-169]()`

For full details on synthetic pack construction, cryptographic blob generation, and CLI test harnesses, see [Integration Tests](#5.1).

---

## 5.2. CI and Release Workflows

The continuous integration architecture uses GitHub Actions to automate linting, formatting checks, and multi-platform compilation matrix tests [.github/workflows/ci.yml:1-24](). 

The main test workflow runs across Linux (`ubuntu-latest`), Windows (`windows-latest`), and macOS (`macos-latest`), ensuring platform-independent correctness of file path handling and binary parsing logic [.github/workflows/ci.yml:10-15]().

```mermaid
graph TD
    subgraph "PipelineSteps"
        N["CheckoutCode [.github/workflows/ci.yml:17]()"] --> O["SetupRustToolchain [.github/workflows/ci.yml:18]()"]
        O --> P["CacheDependencies [.github/workflows/ci.yml:21]()"]
        P --> Q["FormatCheck [.github/workflows/ci.yml:22]()"]
        Q --> R["ClippyAnalysis [.github/workflows/ci.yml:23]()"]
        R --> S["ReleaseTests [.github/workflows/ci.yml:24]()"]
    end
```
Sources: `[.github/workflows/ci.yml:17-24]()`

For details on workflow jobs, matrix definitions, version validation checks, and artifact publishing scripts, see [CI and Release Workflows](#5.2).

---

# Page: Integration Tests

# Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli.rs](tests/cli.rs)
- [tests/pck_roundtrip.rs](tests/pck_roundtrip.rs)

</details>



This leaf page details the integration test suite for `gore`, covering synthetic pack generation, encryption simulation, roundtrip file extraction, key recovery verification, and CLI behavior testing.

## 1. Synthetic Pack Building and Encryption

The test suite includes a standalone synthetic pack builder implemented in `tests/pck_roundtrip.rs`. This allows `gore` to test parsing, decryption, and extraction workflows without relying on external Godot project fixtures.

The `encrypt_blob` function [tests/pck_roundtrip.rs:9-28]() replicates Godot's `FileAccessEncrypted` serialization format. It computes an MD5 checksum of the raw data, stores the unpadded length as a 64-bit little-endian integer, appends a 16-byte initialization vector (`iv`), and performs CBC-like AES encryption on zero-padded 16-byte blocks using `crypto::aes_encrypt_block` [tests/pck_roundtrip.rs:20]().

```mermaid
graph TD
    A["RawData"] --> B["crypto::md5"]
    A --> C["DataLength64"]
    A --> D["ZeroPadding"]
    B --> E["encrypt_blob"]
    C --> E
    D --> E
    E --> F["AES-CFB / CBC Blocks"]
    F --> G["EncryptedBlobOutput"]

    subgraph "Code Entities"
    E["encrypt_blob"]
    B["crypto::md5"]
    F["crypto::aes_encrypt_block"]
    end
```
Sources: [tests/pck_roundtrip.rs:9-28]()

The `build_pack` function [tests/pck_roundtrip.rs:31-84]() assembles a complete Godot PCK container (version 3 or 4). It serializes file paths (padded to 4-byte boundaries), offsets, sizes, MD5 hashes, and flags. Depending on whether an AES key is provided, the data section and file table are either written in plaintext or encrypted via `encrypt_blob` [tests/pck_roundtrip.rs:44,80]().

```mermaid
graph TD
    H["build_pack"] --> I["DataSection"]
    H --> J["FileTable"]
    H --> K["PckHeader"]
    I --> L["OptionalEncryptBlob"]
    J --> M["OptionalEncryptTable"]
    K --> N["PackContainerOutput"]

    subgraph "Code Entities"
    H["build_pack"]
    L["encrypt_blob"]
    M["encrypt_blob"]
    K["PckHeader::parse"]
    end
```
Sources: [tests/pck_roundtrip.rs:31-84]()

## 2. Roundtrip and Extraction Test Cases

End-to-end extraction tests validate the complete pipeline from binary stream to disk artifacts.

*   `extracts_a_plain_pack` [tests/pck_roundtrip.rs:86-101]() builds an unencrypted PCK with dummy files (`res://icon.svg`, `res://levels/one.tscn`), locates the pack header using `locate` [tests/pck_roundtrip.rs:93](), parses headers via `PckHeader::parse` [tests/pck_roundtrip.rs:95](), and opens the index using `Pck::open` [tests/pck_roundtrip.rs:97]().
*   `extracts_an_encrypted_pack` [tests/pck_roundtrip.rs:103-140]() exercises encrypted file table extraction. It verifies that opening without a key or with an incorrect key fails [tests/pck_roundtrip.rs:119-121](), decrypts successfully with the correct key [tests/pck_roundtrip.rs:123](), and writes out validated files to a temporary directory using `gore::extract::extract` [tests/pck_roundtrip.rs:128]().
*   `extracts_a_godot_3_pack` [tests/pck_roundtrip.rs:171-178]() constructs and parses a legacy v1/v2 pack format corresponding to Godot 3.x engines.

Sources: [tests/pck_roundtrip.rs:86-178]()

## 3. Key Recovery and Oracle Integration Tests

The key recovery integration test `finds_the_key_hidden_in_a_binary` [tests/pck_roundtrip.rs:142-168]() ensures that the key search engine can locate AES keys embedded inside compiled binaries.

The test generates an encrypted pack, initializes an `Oracle` using the encrypted file table offset [tests/pck_roundtrip.rs:150-151](), embeds the raw key inside a synthetic 8KB binary buffer at a fixed offset [tests/pck_roundtrip.rs:154-155](), and invokes `scan` under `Tier::Strict` [tests/pck_roundtrip.rs:158-164]() to verify correct offset and key recovery.

```mermaid
graph TD
    P["SyntheticPack"] --> Q["PckHeader::parse"]
    Q --> R["Oracle::new"]
    S["SyntheticBinaryBuffer"] --> T["scan"]
    R --> T
    T --> U["KeyHitResult"]

    subgraph "Code Entities"
    Q["PckHeader::parse"]
    R["Oracle::new"]
    T["scan"]
    end
```
Sources: [tests/pck_roundtrip.rs:142-168]()

## 4. CLI Subcommand Integration Tests

CLI-level integration tests in `tests/cli.rs` invoke the compiled binary directly via `std::process::Command` to verify top-level error handling and argument validation.

The test helper `gore` resolves `CARGO_BIN_EXE_gore` to execute the built binary [tests/cli.rs:3-8](). Specific integration tests include:
*   `info_rejects_a_directory_with_a_clear_message` [tests/cli.rs:10-23](): Asserts that passing a directory path to the `info` subcommand fails with a non-zero exit status and prints an error message guiding the user toward `gore recover`.
*   `info_reports_a_missing_file` [tests/cli.rs:25-31](): Verifies graceful error reporting when inspecting non-existent file paths.

Sources: [tests/cli.rs:1-31]()

---

# Page: CI and Release Workflows

# CI and Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

The `gore` continuous integration and deployment architecture relies on GitHub Actions to enforce code quality standards, run cross-platform test suites, validate semantic versioning, and build/publish binary distributions for Linux, macOS, and Windows. This page details the configuration, execution flow, and packaging strategies defined within `.github/workflows/ci.yml` and `.github/workflows/release.yml`.

Sources: `[.github/workflows/ci.yml:1-24](), [.github/workflows/release.yml:1-105]()`

---

## Continuous Integration (`ci.yml`)

The Continuous Integration pipeline is defined in `[.github/workflows/ci.yml:1-24]()`. It is triggered automatically on every push to the `main` branch and on all pull requests. 

The workflow runs a single job named `test` across a multi-operating system matrix (`ubuntu-latest`, `windows-latest`, and `macos-latest`) to guarantee platform compatibility [.github/workflows/ci.yml:9-16](). 

### Pipeline Steps and Quality Gates

For each runner environment, the job executes the following sequence:
1. **Checkout**: Retrieves the repository source using `actions/checkout@v4` `[.github/workflows/ci.yml:17]()`.
2. **Toolchain Setup**: Installs the stable Rust toolchain via `dtolnay/rust-toolchain@stable`, explicitly including the `rustfmt` and `clippy` components `[.github/workflows/ci.yml:18-20]()`.
3. **Dependency Caching**: Configures incremental build caching via `Swatinem/rust-cache@v2` `[.github/workflows/ci.yml:21]()`.
4. **Formatting Check**: Validates source code formatting using `cargo fmt --check` `[.github/workflows/ci.yml:22]()`.
5. **Static Analysis**: Runs lints with strict warnings enforced via `cargo clippy --all-targets -- -D warnings` `[.github/workflows/ci.yml:23]()`.
6. **Test Execution**: Compiles and executes the test suite in release mode via `cargo test --release` `[.github/workflows/ci.yml:24]()`.

```mermaid
graph TD
    Trigger["Push to main / PR"] -->|Triggers| CI[.github/workflows/ci.yml]
    CI --> Job[Job: test]
    
    subgraph Matrix ["OS Matrix"]
        Job --> Ubuntu[ubuntu-latest]
        Job --> Windows[windows-latest]
        Job --> MacOS[macos-latest]
    end
    
    Ubuntu --> Steps
    Windows --> Steps
    MacOS --> Steps
    
    subgraph Steps ["Execution Steps"]
        Checkout["actions/checkout@v4"] --> Toolchain["dtolnay/rust-toolchain@stable"]
        Toolchain --> Cache["Swatinem/rust-cache@v2"]
        Cache --> Fmt["cargo fmt --check"]
        Fmt --> Clippy["cargo clippy -- -D warnings"]
        Clippy --> Test["cargo test --release"]
    end

    Sources: [.github/workflows/ci.yml:1-25]
```

Sources: `[.github/workflows/ci.yml:1-24]()`

---

## Release Workflow (`release.yml`) and Matrix Build

The release pipeline (`[.github/workflows/release.yml:1-105]()`) is triggered by pushing a git tag matching the pattern `v*` or through manual workflow dispatch `[.github/workflows/release.yml:3-7]()`. It executes with elevated `contents: write` permissions to enable automated GitHub Release publishing `[.github/workflows/release.yml:8-10]`.

### Build Matrix Strategy

The `build` job utilizes an explicit matrix configuration supporting five target environments `[.github/workflows/release.yml:12-34]()`:

| Operating System | Target Triple | Archive Format |
| :--- | :--- | :--- |
| `ubuntu-latest` | `x86_64-unknown-linux-gnu` | `linux-x86_64.tar.gz` |
| `ubuntu-latest` | `aarch64-unknown-linux-gnu` | `linux-aarch64.tar.gz` |
| `macos-latest` | `aarch64-apple-darwin` | `macos-arm64.tar.gz` |
| `macos-latest` | `x86_64-apple-darwin` | `macos-x86_64.tar.gz` |
| `windows-latest` | `x86_64-pc-windows-msvc` | `windows-x86_64.zip` |

For the `aarch64-unknown-linux-gnu` target, the workflow automatically installs `gcc-aarch64-linux-gnu` and sets the `CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER` environment variable to support cross-compilation on the Ubuntu runner `[.github/workflows/release.yml:39-44]()`.

Sources: `[.github/workflows/release.yml:1-80]()`

---

## Version Validation and Artifact Publishing

Before executing the compilation step on Linux, the workflow verifies that the pushed Git tag name matches the crate version declared in `Cargo.toml` `[.github/workflows/release.yml:48-55]()`. It extracts the version string using `sed`:

```bash
version=$(sed -n 's/^version = "\(.*\)"/\1/p' Cargo.toml | head -1)
if [ "v$version" != "$GITHUB_REF_NAME" ]; then
  echo "tag $GITHUB_REF_NAME does not match Cargo.toml version $version"
  exit 1
fi
```

### Packaging and Asset Upload

Once compiled via `cargo build --release --target ${{ matrix.target }}` `[.github/workflows/release.yml:56-57]()`, binaries are packaged differently based on the host OS:
* **Unix-based Systems**: Compresses the binary into a `.tar.gz` archive using `tar czf` `[.github/workflows/release.yml:58-64]()`.
* **Windows Systems**: Compresses the binary into a `.zip` archive using PowerShell's `Compress-Archive` `[.github/workflows/release.yml:65-72]()`.

Artifacts are then uploaded using `actions/upload-artifact@v4` under names prefixed with `gore-` `[.github/workflows/release.yml:73-79]()`.

### Release Job

The secondary `release` job runs on `ubuntu-latest`, depends on the completion of the `build` job, and executes only when triggered by a version tag `[.github/workflows/release.yml:81-85]()`. It aggregates all packaged binaries via `actions/download-artifact@v4` and publishes them to GitHub Releases using `softprops/action-gh-release@v2` with a standardized release body `[.github/workflows/release.yml:86-105]()`.

```mermaid
graph TD
    Tag["Push Tag v*"] -->|Triggers| ReleaseWorkflow[.github/workflows/release.yml]
    ReleaseWorkflow --> BuildJob[Job: build]
    
    subgraph MatrixBuild ["Build Matrix Strategy"]
        BuildJob --> TargetLinux["x86_64 / aarch64 Linux"]
        BuildJob --> TargetMac["x86_64 / aarch64 macOS"]
        BuildJob --> TargetWin["x86_64 Windows"]
    end
    
    TargetLinux --> VerCheck["Version Validation (Cargo.toml)"]
    TargetMac --> CargoBuild["cargo build --release"]
    TargetWin --> CargoBuild
    
    CargoBuild --> Package["Archive Packaging (tar.gz / zip)"]
    Package --> Upload["actions/upload-artifact@v4"]
    
    Upload --> ReleaseJob[Job: release]
    ReleaseJob --> Download["actions/download-artifact@v4"]
    Download --> Publish["softprops/action-gh-release@v2"]

    Sources: [.github/workflows/release.yml:1-106]
```

Sources: `[.github/workflows/release.yml:48-105]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/keyfind.rs](src/keyfind.rs)
- [src/pck.rs](src/pck.rs)

</details>



## Purpose and Scope

This page defines the core terminology, container flags, cryptographic mechanisms, and recovery structures used throughout the `gore` codebase and the Godot reverse engineering pipeline. Each definition includes technical specifications, contextual implementation notes, and code pointers to facilitate navigation of the source tree.

Sources: [`README.md:1-22()`, `src/pck.rs:1-4()`, `src/keyfind.rs:1-12()`]

---

## Container and Format Definitions

### PCK
Godot's standard distribution container format (.pck) used to bundle game assets, scripts, and resource tables into a single archive or append them directly to an executable binary.

Sources: [`README.md:11-15()`, `src/pck.rs:1-4()`]

### GDPC
The 4-byte little-endian magic signature (`0x4350_4447`, spelling "GDPC" in ASCII) that marks the beginning of a Godot pack header [src/pck.rs:9-10()]. Parsers look for this sequence to locate embedded or standalone packs [src/pck.rs:57-61()].

Sources: [`src/pck.rs:9-11()`, `src/pck.rs:57-61()`]

### file_base
A header field (`file_base`) representing the base offset used to calculate absolute file data positions [src/pck.rs:42-43()]. Depending on the format version and flags, it can be an absolute offset or relative to the start of the pack container [src/pck.rs:108-113()].

Sources: [`src/pck.rs:42-43()`, `src/pck.rs:108-113()`]

### dir_offset
An absolute offset (`dir_offset`) pointing directly to the file table (directory) within the containing file [src/pck.rs:44-45()]. It allows direct indexing of entries without sequential scanning [src/pck.rs:115-121()].

Sources: [`src/pck.rs:44-45()`, `src/pck.rs:115-121()`]

### PACK_* flags
Bitmask flags defined in pack and file headers. Pack-level flags include `PACK_DIR_ENTCRYPTED` (`1 << 0`), `PACK_REL_FILEBASE` (`1 << 1`), and `PACK_SPARSE_BUNDLE` (`1 << 2`) [src/pck.rs:18-23()]. File-level flags include `PACK_FILE_ENCRYPTED` (`1 << 0`), `PACK_FILE_REMOVAL` (`1 << 1`), and `PACK_FILE_DELTA` (`1 << 2`) [src/pck.rs:25-30()].

Sources: [`src/pck.rs:18-30()`]

### Sparse Bundle
A pack format flag (`PACK_SPARSE_BUNDLE`) typically encountered in mobile (Android/iOS) or segmented exports, indicating that file chunks or entries may be non-contiguous or lazily mapped [src/pck.rs:23()].

Sources: [`src/pck.rs:22-24()`]

```mermaid
graph TD
    A["ContainerBinary"] --> B["PckHeader"]
    B -->|Contains| C["PACK_DIR_ENCRYPTED"]
    B -->|Contains| D["PACK_REL_FILEBASE"]
    B -->|Contains| E["PACK_SPARSE_BUNDLE"]
    B -->|PointsTo| F["file_base"]
    B -->|PointsTo| G["dir_offset"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Pack Header Flag Layout and Code Entities.*

Sources: [`src/pck.rs:18-46()`]

---

## Cryptography and Key Recovery

### FileAccessEncrypted
Godot engine's internal subsystem responsible for reading and writing encrypted files and directories using AES-256-CFB. `gore` mimics this decryption scheme during pack inspection and extraction.

Sources: [`src/crypto.rs:1-10()`, `src/keyfind.rs:7-11()`]

### Oracle
A structural validation mechanism (`Oracle`) that evaluates candidate cryptographic keys against encrypted file table headers [src/pck.rs:35-42()]. Because the first decrypted blocks must yield a valid path length and path string, the pack itself acts as a zero-false-positive oracle during parallel brute-force searches [src/keyfind.rs:7-11(), `src/keyfind.rs:45-51()`].

Sources: [`src/keyfind.rs:7-12()`, `src/keyfind.rs:35-51()`]

### Tiers
Strictness levels (`Tier`) applied by the `Oracle` when inspecting decrypted plaintexts (`Strict`, `Loose`, `Weak`, `Utf8`) [src/keyfind.rs:20-33()]. They govern allowed byte ranges and path start conditions during key recovery scans [src/keyfind.rs:75-103()].

Sources: [`src/keyfind.rs:20-33()`, `src/keyfind.rs:75-103()`]

```mermaid
graph TD
    A["EncryptedBlob"] --> B["Oracle::new"]
    B --> C["Oracle::test"]
    C --> D["Tier::Strict"]
    C --> E["Tier::Loose"]
    C --> F["Tier::Weak"]
    C --> G["Tier::Utf8"]
    D --> H["KeyHitValidation"]
    E --> H
    F --> H
    G --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Oracle and Tier Evaluation Flow.*

Sources: [`src/keyfind.rs:35-104()`]

---

## Tooling and Project Recovery

### GDRE Tools
The upstream backend project (`gdsdecomp`) integrated via CLI invocation to handle full Godot project recovery, including script decompilation and texture conversion [README.md:14-15(), `README.md:117-126()`].

Sources: [`README.md:11-15()`, `README.md:117-126()`]

### GDExtension
Godot's native plugin architecture. Games often ship compiled dynamic libraries (`.dll`, `.so`, `.dylib`) for specific plugins like FMOD, Spine, or Sentry [README.md:138-141()]. `gore plugins` restores or downloads missing platform libraries [README.md:138-140()].

Sources: [`README.md:138-141()`]

### Hardened Engines
Binaries that have undergone symbol stripping, section obfuscation, or custom packing. `gore` addresses these via relaxed header parsing (`parse_relaxed`) and multi-pass parallel chunk scanning [src/pck.rs:67-69(), `src/keyfind.rs:125-139()`].

Sources: [`src/pck.rs:67-69()`, `src/keyfind.rs:125-139()`]

### EditorSpec
The target specification ensuring that recovered projects are opened with the correct Godot editor version and runtime variant (such as the .NET build for C# games) [README.md:141-144()].

Sources: [`README.md:141-144()`]

### DLC Merge
A multi-pack combination workflow where expansion packs or patches (`dlc.pck`) are extracted first, followed by the base pack (`game.pck`), ensuring authoritative project settings (`project.binary`) take precedence [README.md:181-189()].

Sources: [`README.md:181-189()`]