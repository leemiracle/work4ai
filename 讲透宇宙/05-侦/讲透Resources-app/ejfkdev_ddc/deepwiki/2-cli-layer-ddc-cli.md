<!-- source: DeepWiki mcp.deepwiki.com · repo ejfkdev/ddc · page 2 CLI Layer (ddc-cli) · fetched 2026-11-16 -->

# CLI Layer (ddc-cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/main.rs](crates/ddc-cli/src/main.rs)

</details>



The `ddc-cli` crate is the command-line interface and coordination layer for the `ddc` workspace [crates/ddc-cli/src/main.rs:1-8]. It acts as the primary driver for both batch de-compilation tasks and fast, database-like progressive queries over Android application artifacts. The crate handles argument routing, input file discovery, container extraction (APK, XAPK, APKS, APKM), resource/manifest decoding, multi-threaded worker pools, and localized message formatting.

```mermaid
graph TD
    A["User Command"] --> B["main()crates/ddc-cli/src/main.rs"]
    B --> C{"Command Type"}
    C -->|"--help / --version"| D["print_help() / print_version()"]
    C -->|"<SUBCOMMAND>"| E["browse::run_subcommand()crates/ddc-cli/src/browse.rs"]
    C -->|"<INPUT>... [OUTPUT]"| F["run_full_decompile()crates/ddc-cli/src/main.rs"]
    
    E --> G["info / listclasses / strings"]
    E --> H["findrefs / callers / members"]
    E --> I["hierarchy / largest / disasm"]
    E --> J["manifest / mainactivity / res"]

    F --> K["collect_images()crates/ddc-cli/src/inputs.rs"]
    F --> L["DexPool::from_files()ddc-dec"]
    F --> M["WriteQueue / Rayon Worker Pool"]
```
Sources: `crates/ddc-cli/src/main.rs`, `crates/ddc-cli/src/browse.rs`, `crates/ddc-cli/src/inputs.rs`

---

## 2.1. Entrypoint, Argument Routing and Decompile Pipeline

The application entrypoint [crates/ddc-cli/src/main.rs:1-35] initializes global resources—notably the `mimalloc` high-performance memory allocator to support intensive expression-tree allocations—and evaluates the invocation arguments. If a progressive query subcommand is detected, execution is delegated to the query handler. Otherwise, it triggers the full multi-threaded decompile pipeline.

For details, see [Entrypoint, Argument Routing and Decompile Pipeline](#2.1).

Sources: `crates/ddc-cli/src/main.rs`

---

## 2.2. Input Handling: APK/ZIP/Container Loading

Inputs can be raw DEX files, legacy multi-dex APKs, Java archives, or complex split-APK containers (`.xapk`, `.apks`, `.apkm`). The input discovery layer recursively scans directories, unpacks nested ZIP containers, orders split configurations with the base APK prioritized, and memory-maps the extracted DEX byte arrays for zero-copy parsing.

For details, see [Input Handling: APK/ZIP/Container Loading](#2.2).

Sources: `crates/ddc-cli/src/inputs.rs`

---

## 2.3. Progressive Query Subcommands

Rather than executing a full decompile, `ddc-cli` supports lightweight metadata queries that load structural indexes in under a second. Subcommands include package summary introspection (`info`), class listing (`listclasses`), string searches (`strings`), reference lookups (`findrefs`), caller analysis (`callers`), member exploration (`members`), type hierarchies (`hierarchy`), code-size ranking (`largest`), and raw bytecode disassembly (`disasm`).

```mermaid
graph TD
    A["ddc Subcommand"] --> B["browse.rs::run_subcommand()"]
    B --> C["findrefs.rs::run_findrefs()"]
    B --> D["arsc.rs::parse_arsc()"]
    B --> E["manifest.rs::parse_manifest()"]
    C --> F["Pipelined Producer/Consumer"]
    D --> G["App Label & Resources"]
    E --> H["Component Extraction"]
```
Sources: `crates/ddc-cli/src/browse.rs`, `crates/ddc-cli/src/findrefs.rs`, `crates/ddc-cli/src/arsc.rs`, `crates/ddc-cli/src/manifest.rs`

### 2.3.1. Cross-Reference Search (findrefs)

The `findrefs` subcommand provides pipelined producer-consumer scanning across DEX method bodies, string tables, type descriptors, and field references. It uses prefix deciders to filter search spaces efficiently across string, type, method, and field kinds.

For details, see [Progressive Query Subcommands](#2.3).

Sources: `crates/ddc-cli/src/browse.rs`, `crates/ddc-cli/src/findrefs.rs`

---

## 2.4. Android Resource and Manifest Decoding

To interpret package metadata without a full decompile, the CLI includes specialized parsers for Android packaging formats:
- `axml.rs`: A binary XML decoder for `AndroidManifest.xml` and compiled layout resources.
- `arsc.rs`: A resource table (`resources.arsc`) reader for application labels, themes, and string pools.
- `manifest.rs`: A component extraction module supporting the `manifest`, `mainactivity`, and `res` commands to surface activities, services, receivers, and providers.

For details, see [Android Resource and Manifest Decoding](#2.4).

Sources: `crates/ddc-cli/src/axml.rs`, `crates/ddc-cli/src/arsc.rs`, `crates/ddc-cli/src/manifest.rs`

---

## 2.5. Localization (lang.rs)

The `lang.rs` module manages user-facing string tables and dynamic language resolution. It inspects environment variables (`DDC_LANG`, `LC_ALL`, `LANG`) to determine whether to render output in Chinese (`zh`) or English (`en`), defaulting to English if no matching locale is found.

For details, see [Localization (lang.rs)](#2.5).

Sources: `crates/ddc-cli/src/lang.rs`

---

