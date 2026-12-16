<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/bingrep · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



This page introduces `bingrep`: its purpose, supported binary formats, and the high-level organization of the codebase. It is intended to orient both new users and contributors before they dive into specific subsystems.

- For installation and usage examples, see [Getting Started](#1.1).
- For CLI flag reference, see [CLI Reference](#1.2).
- For a detailed description of the internal architecture, see [Architecture](#2).

---

## What Is bingrep?

`bingrep` is a cross-platform command-line tool that parses binary files (ELF, Mach-O, PE, and Unix/BSD archives) and renders their internal structures — headers, sections, symbols, relocations, imports, exports — as colored, tabular terminal output. It also supports byte-level search within binaries and experimental hex/range analysis views.

The project is written in Rust and published on crates.io as `bingrep`. Its binary parsing backend is the [`metagoblin`](https://github.com/m4b/goblin) crate.

---

## Supported Binary Formats

| Format | Notes |
|---|---|
| ELF 32/64 | arm, x86, OpenRISC; relocations fully decoded for these architectures |
| Mach-O 32/64 | arm, x86; includes Fat/Universal binary support |
| PE | Windows Portable Executable; print and search supported |
| COFF Object File | Windows COFF `.obj` files; detected via `is_pe_object_file_header` |
| Unix/BSD Archive | `.a` files; member listing, symbol table, and `--extract` |

Sources: [README.md:14-19](), [Cargo.toml:1-13]()

---

## Codebase Organization

The repository contains a single Rust binary crate. All source files live under `src/`. There are three logical layers:

| Layer | Files | Role |
|---|---|---|
| CLI entry point | `src/main.rs` | Argument parsing (`Opt`), file reading, format detection, dispatch |
| Format modules | `src/format_elf.rs`, `src/format_mach.rs`, `src/format_pe.rs`, `src/format_archive.rs`, `src/format_meta.rs` | Per-format parsing wrappers and renderers |
| Shared utilities | `src/format.rs` | Cell factories, table helpers, color output, symbol demangling |

Sources: [src/main.rs:1-6]()

---

## Top-Level Component Map

**Diagram: bingrep component layers and external crate relationships**

```mermaid
graph TD
    User["User (Terminal)"]

    subgraph bingrep_binary ["bingrep binary"]
        main["src/main.rs\nOpt · run()"]

        subgraph format_modules ["Format Modules"]
            fe["src/format_elf.rs\nElf"]
            fm["src/format_mach.rs\nMach"]
            fp["src/format_pe.rs\nPortableExecutable · PEObjectFile"]
            fa["src/format_archive.rs\nArchive"]
            fmeta["src/format_meta.rs\nMeta"]
            fshared["src/format.rs\ncell/table/color helpers"]
        end
    end

    subgraph external ["External Crates"]
        metagoblin["metagoblin\nbinary parsing"]
        prettytable["prettytable-rs\ntabular output"]
        termcolor["termcolor\ncolored terminal output"]
        hexplay["hexplay\nhex dump view"]
        clap["clap\nCLI arg parsing"]
        demangle["rustc-demangle · cpp_demangle\nsymbol demangling"]
        anyhow["anyhow\nerror handling"]
    end

    User -->|"bingrep [flags] file"| main
    main --> fe & fm & fp & fa & fmeta
    fe & fm & fp & fa & fmeta --> fshared

    main --> clap
    fe & fm & fp & fa & fmeta --> metagoblin
    fmeta --> hexplay
    fshared --> prettytable
    fshared --> termcolor
    fshared --> demangle
    main --> anyhow
```

Sources: [src/main.rs:1-20](), [Cargo.toml:16-30]()

---

## Runtime Data Flow

When the user runs `bingrep <file>`, execution follows this sequence:

1. `main()` in `src/main.rs` parses CLI arguments into `Opt` via `clap`.
2. `run(opt)` reads the entire file into a byte buffer.
3. `metagoblin::peek_bytes` inspects the first 16 bytes to get a `Hint`.
4. If `--hex` or `--ranges` is set, a `Meta` object is constructed immediately and the relevant view is printed; execution stops there.
5. Otherwise, `Object::parse` fully parses the file and dispatches to a format-specific `parse_*` function.
6. The format module constructs its wrapper struct (`Elf`, `Mach`, `PortableExecutable`, etc.) and calls `.print()` or `.search()`.

**Diagram: run() dispatch flow mapping to source functions**

```mermaid
flowchart TD
    A["opt.input (file path)"] --> B["std::fs::read()"]
    B --> C["metagoblin::peek_bytes()"]
    C --> D{"Hint result"}

    D -->|"Hint::Unknown + is_pe_object_file_header()"| E["parse_pe_coff_object_file()\n→ PEObjectFile"]
    D -->|"known format"| F["Object::parse()"]

    C -->|"opt.hex == true"| G["Meta::print_hex()\nsrc/format_meta.rs"]
    C -->|"opt.ranges == true"| H["Meta::print_ranges()\nsrc/format_meta.rs"]

    F -->|"Object::Elf"| I["parse_elf_file()\n→ Elf::print() or Elf::search()"]
    F -->|"Object::PE"| J["parse_pe_file()\n→ PortableExecutable::print() or search()"]
    F -->|"Object::Mach"| K["parse_mac_file()\n→ Mach::print()"]
    F -->|"Object::Archive"| L["parse_archive_file()\n→ Archive::print() or extract"]
```

Sources: [src/main.rs:171-221]()

---

## Format Module Capabilities

Each format module wraps a `metagoblin` parsed object alongside the `Opt` struct. The capabilities exposed vary by module:

| Module | Struct(s) | `print()` | `search()` | `--extract` | `print_hex()` / `print_ranges()` |
|---|---|---|---|---|---|
| `format_elf.rs` | `Elf` | ✓ | ✓ | — | — |
| `format_mach.rs` | `Mach` | ✓ | — | — | — |
| `format_pe.rs` | `PortableExecutable`, `PEObjectFile` | ✓ | ✓ | — | — |
| `format_archive.rs` | `Archive` | ✓ | — | ✓ | — |
| `format_meta.rs` | `Meta` | — | — | — | ✓ / ✓ |

Sources: [src/main.rs:75-169]()

---

## Shared Formatting Layer (`format.rs`)

All format modules delegate rendering to `src/format.rs`. This module provides two parallel output pipelines:

- **Cell pipeline** — functions like `addr_cell`, `sz_cell`, `bool_cell`, `string_cell` produce `prettytable` `Cell` values with color attributes attached. Tables are printed via `print_table_to_stdout`.
- **Buffer pipeline** — functions like `fmt_addr`, `fmt_str`, `fmt_bool`, `fmt_sz` write directly to a `termcolor` `Buffer` for inline colored text output.

Symbol demangling is handled by `union_demangle()`, which tries `rustc-demangle` first, then `cpp_demangle`, then falls back to the raw symbol name. String truncation (controlled by `Opt.truncate`) is applied via `truncate()`.

For a full description of `format.rs`, see [Shared Formatting Utilities](#2.2).

---

## Key Source Files at a Glance

| File | Primary Type / Function | Purpose |
|---|---|---|
| `src/main.rs` | `Opt`, `run()` | CLI entry point, dispatch |
| `src/format.rs` | cell/table/color helpers | Shared rendering utilities |
| `src/format_elf.rs` | `Elf` | ELF rendering and search |
| `src/format_mach.rs` | `Mach` | Mach-O rendering |
| `src/format_pe.rs` | `PortableExecutable`, `PEObjectFile` | PE/COFF rendering and search |
| `src/format_archive.rs` | `Archive` | Archive rendering and extraction |
| `src/format_meta.rs` | `Meta` | Hex dump and file offset range views |
| `Cargo.toml` | — | Dependencies, build profiles |

Sources: [src/main.rs:1-6](), [Cargo.toml:1-43]()

---

## Build Profiles

`Cargo.toml` defines a `product` profile for packagers in addition to the standard `debug` and `release` profiles:

| Profile | `opt-level` | `lto` | `codegen-units` | Use case |
|---|---|---|---|---|
| `debug` | 0 | off | default | Development |
| `release` | 3 (default) | off | default | Standard install |
| `product` | 3 | true | 1 | Distribution packages |

The `product` profile is activated with `cargo build --profile product`.

Sources: [Cargo.toml:34-38](), [README.md:44-52]()

---

