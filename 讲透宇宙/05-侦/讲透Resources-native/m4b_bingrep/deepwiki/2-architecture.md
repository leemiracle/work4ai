<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/bingrep · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/format.rs](src/format.rs)
- [src/main.rs](src/main.rs)

</details>



This page describes the three-layer structure of the `bingrep` codebase, the data flow from file ingestion to terminal output, and the relationships between internal modules and external crates. For details on individual format modules, see [Format Modules](#3). For the exact dispatch logic in `main.rs`, see [Binary Format Detection and Dispatch](#2.1). For the shared rendering utilities, see [Shared Formatting Utilities](#2.2).

---

## Three-Layer Structure

The codebase is organized into three distinct layers with well-defined responsibilities.

| Layer | Location | Responsibility |
|---|---|---|
| **CLI Entry Point** | `src/main.rs` | Argument parsing, file reading, format detection, dispatch |
| **Format Modules** | `src/format_*.rs` | Format-specific parsing wrappers, `print()`, `search()` |
| **Shared Utilities** | `src/format.rs` | Cell factories, table helpers, color output, demangling |

External crates are consumed exclusively by these layers — `clap` and `anyhow` are used only by `main.rs`; `metagoblin` is used by all format modules; `prettytable-rs` and `termcolor` are used only through `format.rs`.

Sources: [src/main.rs:1-21](), [Cargo.toml:16-30]()

---

## Module Inventory

**Figure 1 — Module Map with Code Entities**

```mermaid
graph TD
    subgraph "src/main.rs"
        Opt["Opt (clap::Parser)"]
        run["run()"]
        dispatchers["parse_elf_file()\nparse_pe_file()\nparse_mac_file()\nparse_archive_file()\nparse_pe_coff_object_file()"]
    end

    subgraph "Format Modules"
        fe["format_elf.rs\nElf"]
        fm["format_mach.rs\nMach"]
        fp["format_pe.rs\nPortableExecutable / PEObjectFile"]
        fa["format_archive.rs\nArchive"]
        fmeta["format_meta.rs\nMeta"]
    end

    subgraph "src/format.rs"
        cells["Cell factories\naddr_cell, sz_cell, bool_cell\nstring_cell, idx_cell, x_cell"]
        tables["Table helpers\nnew_table, flush\nprint_table_to_stdout"]
        bufwriters["Buffer writers\nfmt_addr, fmt_str, fmt_bool\nfmt_lib, fmt_sz, fmt_idx"]
        demangle["union_demangle()\ntruncate()"]
    end

    Opt --> run
    run --> dispatchers
    dispatchers --> fe & fm & fp & fa & fmeta
    fe & fm & fp & fa & fmeta --> cells & tables & bufwriters & demangle
```

Sources: [src/main.rs:1-21](), [src/format.rs:1-312]()

---

## Data Flow: File to Terminal

**Figure 2 — End-to-End Data Flow with Function Names**

```mermaid
flowchart TD
    A["User invokes bingrep"] --> B["Opt::parse() via clap"]
    B --> C["run(opt)"]
    C --> D["std::fs::read(opt.input)\n→ bytes: Vec<u8>"]
    D --> E["metagoblin::peek_bytes(&prefix_bytes)\n→ Hint"]

    E -->|"Hint::Unknown + is_pe_object_file_header()"| F["parse_pe_coff_object_file()\n→ PEObjectFile"]
    E -->|"Hint::Unknown (no COFF match)"| ERR["Error: Unknown magic"]

    E -->|"known Hint"| G["Object::parse(&bytes)\n→ metagoblin::Object"]

    G -->|"opt.hex || opt.ranges"| META["Meta::new()\nMeta::print_hex() or Meta::print_ranges()"]

    G -->|"Object::Elf"| ELF["parse_elf_file()\n→ Elf::print() or Elf::search()"]
    G -->|"Object::PE"| PE["parse_pe_file()\n→ PortableExecutable::print() or ::search()"]
    G -->|"Object::Mach"| MACH["parse_mac_file()\n→ Mach::print()"]
    G -->|"Object::Archive"| ARC["parse_archive_file()\n→ Archive::print() or extract to disk"]
    G -->|"Object::COFF"| COFF["println!({coff:?}) (debug only)"]

    ELF & PE & MACH & ARC --> OUT["format.rs\ncell/table/color rendering\n→ stdout"]
    META --> OUT
```

Sources: [src/main.rs:171-221]()

---

## Format Module Capabilities

Each format module wraps a `metagoblin` parsed object together with the `Opt` struct. The table below summarizes which operations each module exposes.

| Module | Struct(s) | `print()` | `search()` | Extra |
|---|---|:---:|:---:|---|
| `format_elf.rs` | `Elf` | ✓ | ✓ | — |
| `format_mach.rs` | `Mach` | ✓ | — | Fat binary iteration |
| `format_pe.rs` | `PortableExecutable`, `PEObjectFile` | ✓ | ✓ | COFF detection via `is_pe_object_file_header()` |
| `format_archive.rs` | `Archive` | ✓ | — | `--extract` writes member to disk |
| `format_meta.rs` | `Meta` | — | — | `print_hex()`, `print_ranges()` |

Sources: [src/main.rs:75-169]()

---

## External Crate Responsibilities

**Figure 3 — External Crate Dependency by Layer**

```mermaid
graph LR
    subgraph "src/main.rs"
        main["run() / main()"]
    end

    subgraph "src/format.rs"
        format["format.rs"]
    end

    subgraph "Format Modules"
        fmods["format_elf.rs\nformat_mach.rs\nformat_pe.rs\nformat_archive.rs\nformat_meta.rs"]
    end

    main --> clap["clap\nOpt::parse()"]
    main --> anyhow["anyhow\nError propagation"]
    main --> metagoblin_peek["metagoblin\npeek_bytes / Object::parse"]

    fmods --> metagoblin_parse["metagoblin\nElf / Mach / PE / Archive types"]
    fmods --> format

    format --> prettytable["prettytable-rs\nTable / Cell / Row"]
    format --> termcolor["termcolor\nBuffer / BufferWriter"]
    format --> rustc_demangle["rustc-demangle\ntry_demangle()"]
    format --> cpp_demangle["cpp_demangle\nSymbol::new()"]

    fmods_meta["format_meta.rs"] --> hexplay["hexplay\nHexViewBuilder"]
    fmods_meta --> scroll["scroll (transitive via metagoblin)"]
```

Sources: [Cargo.toml:16-30](), [src/main.rs:8-14](), [src/format.rs:1-6]()

---

## Two Output Pipelines in `format.rs`

`format.rs` provides two independent rendering pipelines. Format modules use them in combination — typically writing a header via the Buffer pipeline, then flushing a table via the Cell pipeline.

| Pipeline | Key Types | Output Path | Used For |
|---|---|---|---|
| **Cell / Table** | `prettytable::Cell`, `prettytable::Table` | `print_table_to_stdout()` | Structured multi-column tabular data |
| **Buffer / Writer** | `termcolor::Buffer`, `termcolor::BufferWriter` | `writer.print(fmt)` | Inline labeled headers, annotated lines |

The `flush()` function [src/format.rs:288-297]() bridges them: it prints the current `Buffer` to stdout, clears it, then calls `print_table_to_stdout()` for the pending table.

Color output is gated on whether stdout is a terminal (`stdout().is_terminal()`) or the `--color` / `force_colorize` flag is set [src/format.rs:302-311]().

Sources: [src/format.rs:56-70](), [src/format.rs:288-311]()

---

## `Opt` Propagation

The `Opt` struct [src/main.rs:22-73]() is the single configuration object threaded through the entire system. It is cloned where needed (e.g., when iterating Fat Mach-O slices [src/main.rs:138]()) and passed by value into each format module constructor (`Elf::new`, `PortableExecutable::new`, etc.). `format.rs` functions that depend on user preferences — `truncate()`, `string_cell()`, `fmt_string()` — all accept `&Opt` directly to read `opt.demangle` and `opt.truncate`.

Sources: [src/main.rs:22-73](), [src/format.rs:72-95](), [src/format.rs:197-207]()

---

