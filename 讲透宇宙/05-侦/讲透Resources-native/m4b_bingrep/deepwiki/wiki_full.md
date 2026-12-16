# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



This page covers installing `bingrep`, building it from source, and the most common command-line invocations. It is scoped to getting the tool running and seeing basic output. For a full description of every flag, see the [CLI Reference](#1.2). For how `bingrep` detects and dispatches binary formats internally, see [Binary Format Detection and Dispatch](#2.1).

---

## Requirements

| Requirement | Minimum version |
|---|---|
| Rust toolchain | 1.74.0 (MSRV) |
| OS | Linux, macOS, Windows (x86 and x86-64) |

The minimum Rust version is declared in [Cargo.toml:6]() as `rust-version = "1.74.0"`. If you are using a distribution-packaged Rust compiler that is older than this, use [rustup.rs](https://rustup.rs) to obtain a current toolchain.

Sources: [Cargo.toml:1-14](), [README.md:21]()

---

## Installation

### From crates.io

The simplest way to install `bingrep` is via Cargo's package registry:

```
cargo install bingrep
```

This downloads, compiles, and places the `bingrep` binary in `~/.cargo/bin/` (or the equivalent on Windows).

### From Source

Clone the repository and build with the standard release profile:

```
git clone https://github.com/m4b/bingrep
cd bingrep
cargo build --release
```

The compiled binary is written to `target/release/bingrep`. Copy it to any location on your `PATH`.

Sources: [README.md:31-41](), [Cargo.toml:31-32]()

---

## Build Profiles

`bingrep` ships with three Cargo profiles relevant to builders:

| Profile | Command | Output path | Notes |
|---|---|---|---|
| `dev` (default) | `cargo build` | `target/debug/bingrep` | Unoptimized, fast compile |
| `release` | `cargo build --release` | `target/release/bingrep` | Standard optimized build |
| `product` | `cargo build --profile product` | `target/product/bingrep` | LTO + single codegen unit; for packagers |

### The `product` Profile

The `product` profile is defined in [Cargo.toml:34-39]():

```
[profile.product]
inherits = "release"
opt-level = 3
lto = true
codegen-units = 1
```

It inherits from `release` and adds link-time optimization (`lto = true`) and serialized code generation (`codegen-units = 1`). This produces the smallest and most performant binary at the cost of a longer compile time. After building, strip the binary before packaging:

```
cargo build --profile product
strip target/product/bingrep
```

Sources: [Cargo.toml:34-39](), [README.md:44-52]()

---

## Usage Examples

The following diagram maps common user goals to the corresponding invocation and the internal code path that handles it.

**Diagram: Common Invocations and Their Internal Dispatch**

```mermaid
flowchart TD
    A["bingrep /bin/ls"] --> B["run() in src/main.rs"]
    B --> C["metagoblin::Object::parse()"]
    C -->|"ELF binary"| D["parse_elf_file()\nformat_elf::Elf::print()"]
    C -->|"Mach-O binary"| E["parse_mac_file()\nformat_mach::Mach::print()"]
    C -->|"PE binary"| F["parse_pe_file()\nformat_pe::PortableExecutable::print()"]
    C -->|"Archive"| G["parse_archive_file()\nformat_archive::Archive::print()"]

    H["bingrep --search str /bin/ls"] --> B
    C -->|"ELF + --search"| I["format_elf::Elf::search()"]

    J["bingrep --hex /bin/ls"] --> B
    B -->|"--hex flag"| K["format_meta::Meta::print_hex()"]

    L["bingrep --ranges /bin/ls"] --> B
    B -->|"--ranges flag"| M["format_meta::Meta::print_ranges()"]
```

Sources: [README.md:55-84](), [Cargo.toml:1-14]()

---

### Print a Structured Summary

```
bingrep /bin/ls
```

Reads the binary, detects its format (ELF, Mach-O, PE, or Archive), and prints color-coded tables for headers, sections, symbols, and other structures. The exact output depends on the binary format and which format module handles it (see [Format Modules](#3)).

---

### Print Debug Representation

```
bingrep -d /bin/ls
```

The `-d` / `--debug` flag bypasses the formatted table output and calls Rust's `{:?}` formatter on the parsed `metagoblin::Object`, printing the raw debug representation.

---

### Demangle Symbols

```
bingrep -D /bin/ls
bingrep --demangle /bin/ls
```

The `-D` / `--demangle` flag enables symbol demangling. `bingrep` tries `rustc-demangle` first, then `cpp_demangle`, then falls back to the raw symbol name. This is implemented in `format.rs` via the `union_demangle()` function (see [Shared Formatting Utilities](#2.2)).

---

### Search for a String

```
bingrep --search "main" /bin/ls
bingrep -s "main" /bin/ls
```

Searches the binary for the given byte string and correlates matches with known file regions. Currently works for ELF targets (dispatches to `format_elf::Elf::search()`). See [ELF Format Module](#3.1) for details.

---

### View File Offset Ranges

```
bingrep --ranges /bin/ls
```

Runs before normal format dispatch. `format_meta::Meta::print_ranges()` prints a table of file offset ranges for each parsed region, along with a visual scale bar. Experimental feature.

---

### View a Hex Dump

```
bingrep --hex /bin/ls
```

Runs before normal format dispatch. `format_meta::Meta::print_hex()` renders a color-coded hex dump using the `hexplay` crate. Experimental feature.

---

## Supported Binary Formats

The table below summarizes supported formats and the module responsible for each.

| Format | Module | Capabilities |
|---|---|---|
| ELF 32/64 (x86, ARM, OpenRISC, …) | `format_elf.rs` | `print()`, `search()` |
| Mach-O 32/64 (x86, ARM) | `format_mach.rs` | `print()` |
| PE (Windows Portable Executable) | `format_pe.rs` | `print()`, `search()` |
| COFF Object File | `format_pe.rs` | `print()` |
| Unix/BSD Archive (`.a`) | `format_archive.rs` | `print()`, `--extract` |

The `--hex` and `--ranges` meta-analysis features apply to any of the above formats via `format_meta.rs`.

Sources: [README.md:14-19](), [Cargo.toml:28-30]()

---

## Quick Reference

**Diagram: Flag-to-Module Mapping**

```mermaid
flowchart LR
    subgraph "src/main.rs — Opt struct"
        input["input\n(positional file path)"]
        debug["--debug / -d"]
        demangle["--demangle / -D"]
        search["--search / -s"]
        hex["--hex"]
        ranges["--ranges"]
        extract["--extract"]
        color["--color"]
        truncate["--truncate"]
    end

    subgraph "Format Modules"
        felf["format_elf::Elf"]
        fmach["format_mach::Mach"]
        fpe["format_pe::PortableExecutable"]
        farch["format_archive::Archive"]
        fmeta["format_meta::Meta"]
        fshared["format.rs — union_demangle()\ntruncate()"]
    end

    input --> felf & fmach & fpe & farch
    debug -->|"println!({:?})"| felf & fmach & fpe & farch
    search --> felf & fpe
    hex --> fmeta
    ranges --> fmeta
    extract --> farch
    demangle --> fshared
    truncate --> fshared
    color -->|"ColorChoice"| fshared
```

Sources: [README.md:55-84](), [Cargo.toml:25]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



This page documents every command-line argument and flag exposed by the `Opt` struct in [src/main.rs:28-73](). It covers types, defaults, short names, and behavioural notes for each option.

For background on how flags are dispatched to format modules at runtime, see [Architecture](#2) and [Binary Format Detection and Dispatch](#2.1). For installation and example invocations, see [Getting Started](#1.1).

---

## Synopsis

```
bingrep [OPTIONS] <INPUT>
```

All flags are parsed by [clap](https://docs.rs/clap) via the `Opt` struct declared at [src/main.rs:22-73]().

---

## Flag Summary

| Flag | Short | Type | Default | Description |
|------|-------|------|---------|-------------|
| `--extract <SYMBOL>` | — | `Option<String>` | none | Extract object file containing symbol from an archive |
| `--ranges` | — | `bool` | `false` | Print file offset range overview |
| `--hex` | — | `bool` | `false` | Print color-tagged hex dump |
| `--debug` | `-d` | `bool` | `false` | Print raw debug representation of parsed object |
| `--truncate <N>` | `-t` | `usize` | `2048` | Truncate string output to N characters |
| `--color` | — | `bool` | `false` | Force color output even when writing to a pipe or file |
| `--search <STRING>` | `-s` | `Option<String>` | none | Search for string in binary |
| `--demangle` | `-D` | `bool` | `false` | Apply Rust/C++ symbol demangling |
| `<INPUT>` | — | `String` | required | Path to the binary file to inspect |

Sources: [src/main.rs:28-73]()

---

## Positional Argument: `INPUT`

```
bingrep /bin/ls
```

- **Field**: `input: String` ([src/main.rs:72]())
- **Required**: yes
- The path is read in full into memory by `std::fs::read` inside the `run()` function ([src/main.rs:172-173]()).
- An error is returned if the file cannot be read or is smaller than 16 bytes (the minimum needed for magic-byte detection).

Sources: [src/main.rs:171-173]()

---

## `--debug` / `-d`

```
bingrep -d /bin/ls
bingrep --debug /bin/ls
```

- **Field**: `debug: bool` ([src/main.rs:52]())
- Bypasses all structured formatting. When set, each `parse_*_file` function prints the raw `{:#?}` debug representation of the parsed metagoblin object and returns immediately — no tables, no color, no search.
- Supported by all format dispatch paths: ELF, PE, COFF object, Mach-O, and Archive.
- The `--debug` flag is checked **before** the format structs (`Elf`, `PortableExecutable`, `Mach`, `Archive`) are constructed, so none of the `format_*.rs` modules are invoked when it is set.

Sources: [src/main.rs:77-79](), [src/main.rs:91-96](), [src/main.rs:106-110](), [src/main.rs:121-128](), [src/main.rs:161-163]()

---

## `--search` / `-s`

```
bingrep -s "my_function" /bin/ls
bingrep --search "init" ./libfoo.so
```

- **Field**: `search: Option<String>` ([src/main.rs:66]())
- When set, calls the `.search()` method on the format struct instead of `.print()`.
- Currently implemented for `Elf` ([src/main.rs:99-101]()) and `PortableExecutable` ([src/main.rs:113-116]()) and `PEObjectFile` ([src/main.rs:84-86]()).
- The search string is cloned from `opt.search` before `opt` is moved into the format struct constructor ([src/main.rs:97](), [src/main.rs:112]()).
- Mach-O and Archive do not expose a `.search()` path; passing `--search` while inspecting those formats has no effect beyond normal `print()`.

Sources: [src/main.rs:65-67](), [src/main.rs:82-88](), [src/main.rs:97-103](), [src/main.rs:112-118]()

---

## `--demangle` / `-D`

```
bingrep -D /bin/ls
bingrep --demangle ./libstdc++.a
```

- **Field**: `demangle: bool` ([src/main.rs:69]())
- When set, symbol names are passed through `format::union_demangle()` during output, which attempts Rust demangling via `rustc-demangle` first, then C++ demangling via `cpp_demangle`, then falls back to the raw string.
- The flag is read from `Opt` inside `format.rs` helper functions; it is not acted upon inside `main.rs` itself.
- Has no effect when combined with `--debug` (debug output bypasses all format helpers).

Sources: [src/main.rs:68-70]()

---

## `--truncate` / `-t`

```
bingrep -t 80 /bin/ls
bingrep --truncate 120 ./binary
```

- **Field**: `truncate: usize` ([src/main.rs:60]())
- **Default**: `2048`
- Limits the displayed length of string fields (symbol names, section names, etc.) to the given number of characters.
- The value is consumed by `format::truncate()`, which applies demangling before trimming.
- Setting it to a small value (e.g., `20`) is useful when symbol names are very long and would break table layout.

Sources: [src/main.rs:54-61]()

---

## `--color`

```
bingrep --color /bin/ls | less -R
```

- **Field**: `color: bool` ([src/main.rs:63]())
- By default, `termcolor` detects whether stdout is a terminal and disables ANSI escape codes if it is not. `--color` overrides that detection and forces color output regardless.
- Useful when piping to a pager that understands ANSI codes (e.g., `less -R`) or when redirecting to a file for later viewing.
- Also has a direct effect on the `--hex` path: `Meta::print_hex` checks `opt.color` to force `HexViewBuilder` color output ([src/main.rs:196-204]()).

Sources: [src/main.rs:62-64](), [src/main.rs:196-205]()

---

## `--hex`

```
bingrep --hex /bin/ls
bingrep --hex --color /bin/ls | less -R
```

- **Field**: `hex: bool` ([src/main.rs:45]())
- Triggers the `Meta` code path **before** format-specific dispatch ([src/main.rs:196-205]()).
- Constructs a `Meta` object and calls `Meta::print_hex()`, which renders a color-coded hex dump via the `hexplay` crate with semantic region tags.
- When `--hex` is set, the ELF/Mach/PE/Archive dispatch does **not** run.
- `--hex` takes priority over `--ranges` if both are passed (the `if hex` branch runs first at [src/main.rs:199-203]()).

Sources: [src/main.rs:41-46](), [src/main.rs:196-205]()

---

## `--ranges`

```
bingrep --ranges /bin/ls
```

- **Field**: `ranges: bool` ([src/main.rs:39]())
- Also triggers the `Meta` code path ([src/main.rs:196-205]()), but calls `Meta::print_ranges()` instead of `Meta::print_hex()`.
- Outputs a prettytable showing each named byte-range region in the file (e.g., section headers, program headers), sorted by file offset, with a visual ASCII scale bar.
- When `--hex` is also set, `--hex` takes precedence.

Sources: [src/main.rs:35-40](), [src/main.rs:196-205]()

---

## `--extract`

```
bingrep --extract my_symbol libfoo.a
```

- **Field**: `extract: Option<String>` ([src/main.rs:33]())
- **Only meaningful for archive (`.a`) files.**
- When set, `parse_archive_file` calls `archive.member_of_symbol(&symbol)` and writes the matching object file to disk, creating a file named after the archive member ([src/main.rs:153-168]()).
- Returns an error if no archive member exports the requested symbol.
- Bypasses all print/search logic; no table output is produced.

Sources: [src/main.rs:29-34](), [src/main.rs:153-168]()

---

## Behaviour Diagram: Flag Dispatch Priority

The following diagram shows how `run()` evaluates flags in order, which flags short-circuit the main dispatch, and which flags are forwarded into format structs.

**Diagram: `Opt` flag evaluation order inside `run()`**

```mermaid
flowchart TD
    A["run(opt)"] --> B["Read file bytes\nstd::fs::read(opt.input)"]
    B --> C["metagoblin::peek_bytes()"]
    C --> D{"opt.hex\nor opt.ranges?"}
    D -->|"yes"| E["Meta::new(object, bytes, opt)"]
    E --> F{"opt.hex?"}
    F -->|"yes"| G["Meta::print_hex()"]
    F -->|"no"| H["Meta::print_ranges()"]
    G --> Z["return Ok(())"]
    H --> Z

    D -->|"no"| I["Object::parse(bytes)"]
    I --> J{"Object variant"}

    J -->|"Elf"| K["parse_elf_file(opt, bytes, elf)"]
    J -->|"PE"| L["parse_pe_file(opt, bytes, pe)"]
    J -->|"Mach"| M["parse_mac_file(opt, bytes, mach)"]
    J -->|"Archive"| N["parse_archive_file(opt, bytes, archive)"]

    K --> O{"opt.debug?"}
    O -->|"yes"| P["println!(:#?, elf)  return"]
    O -->|"no"| Q{"opt.search?"}
    Q -->|"Some(s)"| R["Elf::search(s)"]
    Q -->|"None"| S["Elf::print()"]

    N --> T{"opt.extract?"}
    T -->|"Some(sym)"| U["archive.member_of_symbol()\nwrite file to disk"]
    T -->|"None"| V{"opt.debug?"}
    V -->|"yes"| W["println!(:#?, archive)"]
    V -->|"no"| X["Archive::print()"]
```

Sources: [src/main.rs:171-221]()

---

## Struct-to-Flag Mapping

The following diagram maps each field of `Opt` to the code location that consumes it, and to the format module or helper that acts on it.

**Diagram: `Opt` fields and their consumers**

```mermaid
graph LR
    subgraph Opt ["Opt struct (src/main.rs:28-73)"]
        extract["extract: Option&lt;String&gt;"]
        ranges["ranges: bool"]
        hex["hex: bool"]
        debug["debug: bool"]
        truncate["truncate: usize"]
        color["color: bool"]
        search["search: Option&lt;String&gt;"]
        demangle["demangle: bool"]
        input["input: String"]
    end

    subgraph main_rs ["src/main.rs — run()"]
        run_fn["run()"]
        parse_archive["parse_archive_file()"]
        parse_elf["parse_elf_file()"]
        parse_pe["parse_pe_file()"]
        parse_mac["parse_mac_file()"]
    end

    subgraph format_modules ["Format modules"]
        Elf["format_elf::Elf"]
        PE["format_pe::PortableExecutable"]
        PEObj["format_pe::PEObjectFile"]
        MetaM["format_meta::Meta"]
        ArchiveM["format_archive::Archive"]
    end

    subgraph format_rs ["src/format.rs"]
        truncate_fn["truncate()"]
        union_demangle["union_demangle()"]
        colorfns["fmt_* buffer writers"]
    end

    input --> run_fn
    hex --> run_fn
    ranges --> run_fn
    hex --> MetaM
    ranges --> MetaM
    color --> MetaM
    color --> colorfns

    debug --> parse_elf
    debug --> parse_pe
    debug --> parse_mac
    debug --> parse_archive

    search --> parse_elf
    search --> parse_pe

    extract --> parse_archive

    truncate --> Elf
    truncate --> PE
    truncate --> PEObj
    truncate --> ArchiveM
    truncate --> truncate_fn

    demangle --> Elf
    demangle --> PE
    demangle --> truncate_fn
    truncate_fn --> union_demangle
```

Sources: [src/main.rs:28-73](), [src/main.rs:171-221]()

---

## Mutual Exclusion and Precedence Notes

| Situation | Behaviour |
|-----------|-----------|
| `--hex` and `--ranges` both set | `--hex` takes precedence; `print_hex()` runs, `print_ranges()` is skipped ([src/main.rs:199-203]()) |
| `--debug` and `--search` both set | `--debug` takes precedence; search is never evaluated ([src/main.rs:77-80](), [src/main.rs:91-96]()) |
| `--extract` on a non-archive file | `--extract` is only checked inside `parse_archive_file()`; it is silently ignored for ELF, PE, and Mach-O files |
| `--hex` or `--ranges` with `--search` | `--hex`/`--ranges` short-circuit before format dispatch, so `--search` is never reached |
| `--demangle` with `--debug` | `--debug` bypasses all format helpers, so demangling does not apply |

Sources: [src/main.rs:153-168](), [src/main.rs:196-205]()

---

# Page: Architecture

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

# Page: Binary Format Detection and Dispatch

# Binary Format Detection and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/main.rs](src/main.rs)

</details>



This page describes the mechanics of how `bingrep` identifies an input binary's format and routes it to the correct format module. The logic is entirely contained in `src/main.rs`.

For documentation of what each format module does after receiving control, see [Format Modules](#3). For the shared rendering utilities used by those modules, see [Shared Formatting Utilities](#2.2).

---

## Overview

When the user invokes `bingrep`, the binary's format is unknown ahead of time. `src/main.rs` performs three sequential steps before handing off to a format module:

1. **Read** the file into memory.
2. **Peek** at the first 16 bytes to determine format via `metagoblin::peek_bytes()`.
3. **Dispatch** to the appropriate `parse_*` function based on the detected `Object` variant.

Two special cases interrupt the normal dispatch flow:
- **COFF object files** are detected out-of-band via `is_pe_object_file_header()` when `peek_bytes()` returns `Hint::Unknown`.
- **`--hex` and `--ranges` flags** cause an early branch to `format_meta::Meta` before any format-specific logic runs.

---

## The `run()` Function

`run()` [src/main.rs:171-221]() is the single entry point for all dispatching. `main()` [src/main.rs:223-244]() simply parses CLI arguments via `Opt::parse()`, initializes logging, and calls `run()`, handling the returned `Result`.

**Step 1 — File read:**

```
bytes = std::fs::read(&opt.input)
```

The entire file is read into a `Vec<u8>` [src/main.rs:172-173](). If the file is smaller than 16 bytes, `run()` returns an error immediately [src/main.rs:175-181]().

**Step 2 — Format detection:**

The first 16 bytes are extracted as a fixed-size array `&[u8; 16]` and passed to `metagoblin::peek_bytes()` [src/main.rs:182-184](). This function returns a `metagoblin::Hint`, which is an enum indicating what format the magic bytes suggest.

**Step 3 — Dispatch:**

The result of `Object::parse(&bytes)` [src/main.rs:193]() is matched against `Object` variants to determine the final dispatch target.

---

## Detection Flow Diagram

**Diagram: `run()` dispatch logic in `src/main.rs`**

```mermaid
flowchart TD
    A["run(opt)"] --> B["std::fs::read(&opt.input)"]
    B --> C["metagoblin::peek_bytes(&prefix_bytes)"]
    C --> D{"Hint variant?"}

    D -->|"Hint::Unknown(magic)"| E{"is_pe_object_file_header(&bytes)"}
    E -->|"true"| F["parse_pe_coff_object_file(opt, &bytes)"]
    E -->|"false"| G["Err: Unknown magic"]

    D -->|"any other Hint"| H["Object::parse(&bytes)"]
    H --> I{"opt.hex || opt.ranges?"}

    I -->|"true"| J["Meta::new(&object, &bytes, opt)"]
    J -->|"opt.hex"| K["meta.print_hex()"]
    J -->|"opt.ranges"| L["meta.print_ranges()"]
    K --> M["return Ok(())"]
    L --> M

    I -->|"false"| N{"Object variant"}
    N -->|"Object::Elf(elf)"| O["parse_elf_file(opt, &bytes, elf)"]
    N -->|"Object::PE(pe)"| P["parse_pe_file(opt, &bytes, pe)"]
    N -->|"Object::Mach(mach)"| Q["parse_mac_file(opt, &bytes, mach)"]
    N -->|"Object::Archive(archive)"| R["parse_archive_file(opt, &bytes, archive)"]
    N -->|"Object::COFF(coff)"| S["println!({coff:?}) [TODO]"]
    N -->|"Object::Unknown(magic)"| T["Err: Unknown magic"]
```

Sources: [src/main.rs:171-221]()

---

## The COFF Special Case

Windows COFF object files (`.obj`) do not have a universally distinct magic number that `metagoblin::peek_bytes()` can recognize via its standard hint mechanism. When `peek_bytes()` returns `Hint::Unknown`, the code falls through to a secondary check [src/main.rs:185-191]():

```
if is_pe_object_file_header(&bytes) {
    return parse_pe_coff_object_file(opt, &bytes);
}
```

`is_pe_object_file_header` is defined in `src/format_pe.rs` and is imported at the top of `main.rs` [src/main.rs:20](). If this check also fails, `run()` returns an error reporting the unknown magic number.

---

## The Meta Pre-Dispatch Path

The `--hex` and `--ranges` flags both use `format_meta::Meta`, which operates on the raw bytes and the generic `metagoblin::Object` rather than on a format-specific struct. This means `Meta` is constructed and used **before** the per-format dispatch match [src/main.rs:196-205]():

```
if opt.hex || opt.ranges {
    let hex = opt.hex;
    let meta = Meta::new(&object, &bytes, opt);
    if hex {
        meta.print_hex()?;
    } else {
        meta.print_ranges()?;
    }
    return Ok(());
}
```

`Object::parse()` still runs to completion so that `Meta::new()` can receive a fully parsed `&Object` for the range/annotation data. After `Meta` runs, the function returns early — the per-format modules are not invoked at all.

---

## Per-Format `parse_*` Functions

Each `parse_*` function follows the same three-step pattern: check `--debug`, resolve `--search`, then delegate to the format struct.

### Common Pattern

**Diagram: Internal structure shared by all `parse_*` functions**

```mermaid
flowchart TD
    start["parse_*_file(opt, bytes, parsed_object)"] --> dbg{"opt.debug?"}
    dbg -->|"true"| dbgout["println!({:#?}, parsed_object)\nreturn Ok(())"]
    dbg -->|"false"| wrap["Wrap in format struct\n(Elf / PortableExecutable / Mach / Archive)"]
    wrap --> srch{"opt.search.clone()"}
    srch -->|"Some(query)"| searchfn["struct.search(&query)"]
    srch -->|"None"| printfn["struct.print()"]
```

Sources: [src/main.rs:75-169]()

### Function Reference Table

| Function | Signature location | Format struct constructed | Supports `search()` |
|---|---|---|---|
| `parse_elf_file` | [src/main.rs:91-104]() | `format_elf::Elf` | Yes |
| `parse_pe_file` | [src/main.rs:106-119]() | `format_pe::PortableExecutable` | Yes |
| `parse_pe_coff_object_file` | [src/main.rs:75-89]() | `format_pe::PEObjectFile` | Yes |
| `parse_mac_file` | [src/main.rs:131-151]() | `format_mach::Mach` | No |
| `parse_mac_binary_file` | [src/main.rs:121-129]() | `format_mach::Mach` | No |
| `parse_archive_file` | [src/main.rs:153-169]() | `format_archive::Archive` | No (uses `--extract`) |

---

## Mach-O Fat Binary Handling

Mach-O supports fat (universal) binaries that embed multiple architecture slices. `parse_mac_file()` handles this by matching on `mach::Mach` [src/main.rs:131-151]():

- `mach::Mach::Binary(binary)` → delegates directly to `parse_mac_binary_file()`
- `mach::Mach::Fat(multi)` → iterates over slices; each slice is either:
  - `mach::SingleArch::MachO(binary)` → `parse_mac_binary_file()`
  - `mach::SingleArch::Archive(archive)` → `parse_archive_file()`

Each slice is processed with a cloned `Opt` [src/main.rs:138]() so that flags are preserved across iterations.

**Diagram: Mach-O variant routing in `parse_mac_file`**

```mermaid
flowchart TD
    A["parse_mac_file(opt, bytes, mach)"] --> B{"mach::Mach variant"}
    B -->|"mach::Mach::Binary(binary)"| C["parse_mac_binary_file(opt, binary)"]
    B -->|"mach::Mach::Fat(multi)"| D["iterate over &multi"]
    D --> E{"mach::SingleArch variant"}
    E -->|"SingleArch::MachO(binary)"| F["parse_mac_binary_file(opt.clone(), binary)"]
    E -->|"SingleArch::Archive(archive)"| G["parse_archive_file(opt.clone(), bytes, archive)"]
    E -->|"Err(err)"| H["println!({}, err)"]
```

Sources: [src/main.rs:131-151]()

---

## Archive `--extract` Handling

`parse_archive_file()` has a special code path that fires before debug or print [src/main.rs:153-169](). If `opt.extract` contains a symbol name, the function:

1. Calls `archive.member_of_symbol(&symbol)` to find which archive member owns the symbol.
2. Calls `archive.extract(member, bytes)` to retrieve the raw bytes of that member.
3. Writes those bytes to a file named after the member on disk.

If no member contains the symbol, an error is returned. This path never constructs `format_archive::Archive` or calls `print()`.

---

## Opt Struct and Flag Interaction Summary

The `Opt` struct [src/main.rs:22-73]() carries all parsed CLI flags. The table below maps flags to their dispatch-time effect.

| Flag | Type | Effect in `run()` / `parse_*` |
|---|---|---|
| `--hex` | `bool` | Routes to `Meta::print_hex()` before format dispatch |
| `--ranges` | `bool` | Routes to `Meta::print_ranges()` before format dispatch |
| `--debug` | `bool` | Short-circuits `parse_*` with a raw `{:#?}` print |
| `--search <str>` | `Option<String>` | Calls `struct.search()` instead of `struct.print()` |
| `--extract <sym>` | `Option<String>` | In archive path only: extracts member by symbol, writes to disk |
| `--color` | `bool` | Passed into format structs; forces color output |
| `--truncate <n>` | `usize` | Passed into format structs; limits string display length |
| `--demangle` | `bool` | Passed into format structs; enables symbol demangling |
| `input` | `String` | The file path read in `run()` |

Sources: [src/main.rs:22-73](), [src/main.rs:171-221]()

---

# Page: Shared Formatting Utilities

# Shared Formatting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/format.rs](src/format.rs)

</details>



`src/format.rs` is the single shared presentation layer for the entire `bingrep` tool. Every format module — ELF, Mach-O, PE, archive, and meta — imports from it directly to produce colored, tabular terminal output. This page documents what `format.rs` provides: its two output pipelines, all cell factory functions, all buffer-writer functions, the table helpers, and the symbol-demangling chain.

For how those format modules consume these utilities, see [Format Modules](#3). For the `--demangle` and `--truncate` CLI flags that feed into `truncate()`, see [CLI Reference](#1.2).

---

## Overview: Two Output Pipelines

`format.rs` provides two distinct pipelines that are often used together in the same section of output.

**Pipeline 1 — `prettytable` Cell pipeline.** Cell factory functions return `prettytable::Cell` objects that are assembled into `prettytable::Table` instances and printed as aligned tabular output.

**Pipeline 2 — `termcolor` Buffer pipeline.** `fmt_*` functions write directly into a `termcolor::Buffer`, producing color-escaped text that is flushed to the terminal before or after the table.

The `flush()` function bridges both: it prints the buffer first, then prints the table.

**Diagram: Two Pipelines in `format.rs`**

```mermaid
graph TD
    subgraph "Pipeline 1 — prettytable Cell pipeline"
        CF["Cell factory functions\naddr_cell / sz_cell / bool_cell\nstring_cell / idx_cell / x_cell / …"]
        NT["new_table(title: Row) -> Table"]
        PT["print_table_to_stdout(table, force_colorize)"]
        CF -->|"assembled into rows"| NT
        NT -->|"printed via"| PT
    end

    subgraph "Pipeline 2 — termcolor Buffer pipeline"
        BW["termcolor::BufferWriter"]
        BUF["termcolor::Buffer"]
        FMT["fmt_* functions\nfmt_addr / fmt_str / fmt_bool\nfmt_lib / fmt_sz / fmt_idx / …"]
        BW -->|"creates"| BUF
        FMT -->|"writes into"| BUF
        BW -->|"print(buf)"| TERM["terminal"]
    end

    FLUSH["flush(fmt, writer, table, color)"]
    BUF -->|"writer.print(fmt)"| FLUSH
    NT -->|"print_table_to_stdout"| FLUSH
```

Sources: [src/format.rs:1-7](), [src/format.rs:288-311]()

---

## Internal Color Macros

Three private macros are the building blocks for all `fmt_*` functions. They are not exported but are called throughout `format.rs`.

| Macro | Effect |
|---|---|
| `color_bold!($fmt, $color, $str)` | Bold + foreground `$color`, writes `$str`, resets |
| `color!($fmt, $color, $str)` | Foreground `$color` only, writes `$str`, resets |
| `color_dim!($fmt, $color, $str)` | Foreground `$color` with `intense = false`, writes `$str`, resets |

All three call `$fmt.set_color(...)`, `write!(...)`, then `$fmt.reset()`, each returning `std::io::Result<()>`.

Sources: [src/format.rs:9-39]()

---

## Symbol Demangling

### `union_demangle`

[src/format.rs:41-54]()

`union_demangle(s: &str) -> String` is a private function that attempts to produce a human-readable symbol name from a raw symbol string. It tries three options in order:

**Diagram: `union_demangle` Fallback Chain**

```mermaid
flowchart TD
    IN["raw symbol: &str"]
    R["rustc_demangle::try_demangle(s)"]
    C["cpp_demangle::Symbol::new(s)\n.demangle()"]
    RAW["return s.to_owned()\n(raw string unchanged)"]

    IN --> R
    R -->|"Ok(v)"| RET1["return v.to_string()"]
    R -->|"Err"| C
    C -->|"Some(sym)"| RET2["return sym"]
    C -->|"None"| RAW
```

Sources: [src/format.rs:41-54]()

### `truncate`

[src/format.rs:72-86]()

`truncate(opt: &Opt, string: &str) -> String` is a public function that:

1. Returns the string unchanged if it is empty.
2. If `opt.demangle` is `true`, passes the string through `union_demangle` first.
3. If the resulting string's byte length exceeds `opt.truncate`, truncates it and appends `"…"`.

It is called by `string_cell` and `fmt_string`. The `opt.truncate` threshold is set by the `--truncate` CLI flag.

Sources: [src/format.rs:72-86]()

---

## Cell Factory Functions

These functions return `prettytable::Cell` values. Most accept a raw value (address, size, index, boolean, or string) and apply a fixed `style_spec` string. The `style_spec` format used by `prettytable-rs` encodes foreground color (`F`+letter), background color (`B`+letter), and bold (`b`).

**Diagram: Cell Factory Functions and Their Roles**

```mermaid
graph LR
    subgraph "Address / Offset cells"
        addr_cell["addr_cell(addr: u64)\nFrr — red, right-aligned 16-wide hex"]
        addrx_cell["addrx_cell(addr: u64)\nFr — red, #x hex"]
        offsetx_cell["offsetx_cell(offset: u64)\nFy — yellow, #x hex"]
        memx_cell["memx_cell(maddr: u64)\nbFr — bold red, left-aligned #x"]
    end

    subgraph "Size cells"
        sz_cell["sz_cell(size: u64)\nFg — green, #x hex"]
        memsz_cell["memsz_cell(memsz: u64)\nbFg — bold green, #x hex"]
    end

    subgraph "Name / String cells"
        string_cell["string_cell(opt, s)\nFYb — bold yellow, runs truncate()"]
        str_cell["str_cell(s)\nFYb — bold yellow, no truncate"]
        name_even_odd_cell["name_even_odd_cell(opt, i, name)\neven_odd_cell wrapping string_cell"]
    end

    subgraph "Index / Bool / Generic cells"
        idx_cell["idx_cell(i: usize)\neven rows: FdBw, odd: FwBd"]
        bool_cell["bool_cell(b: bool)\ntrue: bFg (bold green)\nfalse: bFr (bold red)"]
        x_cell["x_cell(num: u64)\nno style — plain #x"]
        cell_fn["cell(n: T) -> Cell\nno style — plain text"]
    end
```

Sources: [src/format.rs:88-161]()

### Even/Odd Row Alternation

`even_odd_cell(i: usize, cell: Cell) -> Cell` is a private helper called by both `idx_cell` and `name_even_odd_cell`. It applies `"FdBw"` (dark text on white background) for even indices and `"FwBd"` (white text on dark background) for odd indices, producing a zebra-stripe effect in index and name columns.

Sources: [src/format.rs:105-120]()

### Cell Color Summary Table

| Function | Color | Bold | Format |
|---|---|---|---|
| `addr_cell` | Red | No | `{:>16x}` right-aligned |
| `addrx_cell` | Red | No | `{:#x}` |
| `offsetx_cell` | Yellow | No | `{:#x}` |
| `memx_cell` | Red | Yes | `{:<#x}` left-aligned |
| `sz_cell` | Green | No | `{:<#x}` left-aligned |
| `memsz_cell` | Green | Yes | `{:<#x}` left-aligned |
| `string_cell` | Yellow | Yes | truncated/demangled string |
| `str_cell` | Yellow | Yes | raw string |
| `idx_cell` | White/Dark | No | even/odd alternating |
| `bool_cell` | Green (true) / Red (false) | Yes | `"{} "` |
| `x_cell` | None | No | `{:#x}` |
| `cell` | None | No | raw `AsRef<str>` |

Sources: [src/format.rs:88-161]()

---

## Buffer Writer Functions

These functions write directly into a `termcolor::Buffer` reference. All return `std::io::Result<()>`. They use the three internal macros (`color!`, `color_bold!`, `color_dim!`) internally.

**Diagram: Buffer Writer Functions**

```mermaid
graph TD
    subgraph "Header writers"
        fmt_hdr["fmt_hdr(fmt, name)\nwhite — section header label"]
        fmt_hdr_size["fmt_hdr_size(fmt, name, size)\ndim white — name(size)"]
        fmt_header["fmt_header(fmt, name, size)\nfmt_hdr_size + newline"]
    end

    subgraph "Address / Offset writers"
        fmt_addr["fmt_addr(fmt, addr)\nred — {:x}"]
        fmt_addr_right["fmt_addr_right(fmt, addr)\nred — {:>16x}"]
        fmt_addrx["fmt_addrx(fmt, addr)\nred — {:#x}"]
        fmt_isize["fmt_isize(fmt, i)\nred — {} decimal"]
        fmt_off["fmt_off(fmt, off)\nyellow — {:#x}"]
    end

    subgraph "String writers"
        fmt_string["fmt_string(fmt, opt, s)\nbold yellow — with union_demangle if opt.demangle"]
        fmt_str["fmt_str(fmt, s)\nbold yellow — raw"]
        fmt_str_option["fmt_str_option(fmt, s)\nSome → fmt_str / None → fmt_name_dim(None)"]
        fmt_name_bold["fmt_name_bold(fmt, s)\nbold white"]
        fmt_name_dim["fmt_name_dim(fmt, s)\ndim white"]
        fmt_name_color["fmt_name_color(fmt, s, color)\narbitrary termcolor::Color"]
    end

    subgraph "Semantic writers"
        fmt_bool["fmt_bool(fmt, b)\nbold intense green/red"]
        fmt_lib["fmt_lib(fmt, s)\nbold blue — library name"]
        fmt_lib_right["fmt_lib_right(fmt, s)\nbold blue — right-aligned 16-wide"]
        fmt_cyan["fmt_cyan(fmt, s)\ncyan — general use"]
        fmt_sz["fmt_sz(fmt, sz)\ngreen — {:#x}"]
        fmt_idx["fmt_idx(fmt, i)\nalternating white / black-on-white"]
    end
```

Sources: [src/format.rs:163-286]()

### Buffer Writer Color Summary Table

| Function | Color | Style | Value Format |
|---|---|---|---|
| `fmt_hdr` | White | Normal | raw string |
| `fmt_hdr_size` | White | Dim | `name(size)` |
| `fmt_header` | White | Dim | `name(size)\n` |
| `fmt_addr` | Red | Normal | `{:x}` |
| `fmt_addr_right` | Red | Normal | `{:>16x}` |
| `fmt_addrx` | Red | Normal | `{:#x}` |
| `fmt_isize` | Red | Normal | `{}` decimal |
| `fmt_off` | Yellow | Normal | `{:#x}` |
| `fmt_string` | Yellow | Bold | demangled if `opt.demangle` |
| `fmt_str` | Yellow | Bold | raw string |
| `fmt_str_option` | Yellow / White | Bold / Dim | `Some(s)` or `"None"` |
| `fmt_name_bold` | White | Bold | raw string |
| `fmt_name_dim` | White | Dim | raw string |
| `fmt_name_color` | Caller-supplied | Normal | raw string |
| `fmt_bool` | Green / Red | Bold + Intense | `true` or `false` |
| `fmt_lib` | Blue | Bold | raw string |
| `fmt_lib_right` | Blue | Bold | `{:>16}` right-aligned |
| `fmt_cyan` | Cyan | Normal | raw string |
| `fmt_sz` | Green | Normal | `{:#x}` |
| `fmt_idx` | White / Black-on-White | Normal | `{:>4}` alternating |

Sources: [src/format.rs:163-286]()

---

## Table Helpers

### `new_table`

[src/format.rs:56-70]()

`new_table(title: Row) -> Table` constructs a `prettytable::Table` with a consistent style used throughout `bingrep`:

- Column separator: single space (`' '`)
- Borders: single space (`' '`)
- Row separators: dashes (`'-'`) with `'|'` intersections and space corners
- Padding: 1 character on left and right of each cell

The title row is set via `phdr_table.set_titles(title)`.

### `flush`

[src/format.rs:288-297]()

`flush(fmt: &mut Buffer, writer: &BufferWriter, table: &Table, color: bool) -> io::Result<()>` is the bridge between the two pipelines:

1. Calls `writer.print(fmt)` to flush the `termcolor::Buffer` to the terminal.
2. Calls `fmt.clear()` to reset the buffer.
3. Calls `print_table_to_stdout(table, color)` to print the `prettytable::Table`.

This ordering means header text (from `fmt_header`) appears above its associated table.

### `print_table_to_stdout`

[src/format.rs:299-311]()

`print_table_to_stdout(table: &prettytable::Table, force_colorize: bool) -> Result<(), io::Error>` is a reimplementation of `TableSlice::print_tty()` that returns `io::Error` instead of panicking. Its logic:

- If `term::stdout()` returns a terminal handle **and** either stdout is a terminal or `force_colorize` is `true`, calls `table.print_term(...)` for color output.
- Otherwise, calls `table.print(...)` for plain output.

The comment in the source explicitly notes this avoids the panic behaviour of the `prettytable-rs` built-in method.

**Diagram: `flush` and `print_table_to_stdout` Interaction**

```mermaid
flowchart TD
    CALLER["Format module\ne.g. format_elf.rs"]
    WBUF["termcolor::Buffer (fmt)"]
    WWRITER["termcolor::BufferWriter (writer)"]
    TABLE["prettytable::Table"]

    CALLER -->|"fmt_* calls write into"| WBUF
    CALLER -->|"row! macro adds rows to"| TABLE
    CALLER -->|"calls flush(fmt, writer, table, color)"| FLUSH

    subgraph "flush()"
        FLUSH_P["writer.print(fmt)"]
        FLUSH_C["fmt.clear()"]
        FLUSH_T["print_table_to_stdout(table, color)"]
        FLUSH_P --> FLUSH_C --> FLUSH_T
    end

    subgraph "print_table_to_stdout()"
        IS_TERM{"term::stdout() is Some\nAND (is_terminal OR force_colorize)"}
        COLOR_PATH["table.print_term(o)"]
        PLAIN_PATH["table.print(stdout)"]
        IS_TERM -->|"true"| COLOR_PATH
        IS_TERM -->|"false"| PLAIN_PATH
    end

    FLUSH_T --> IS_TERM
```

Sources: [src/format.rs:288-311]()

---

## How Format Modules Use `format.rs`

All format modules import specific symbols from `format.rs`. The typical pattern within a `print()` method is:

1. Create a `BufferWriter` from `termcolor`.
2. Create a `Buffer` from the writer.
3. Call `fmt_header(...)` to write a section heading into the buffer.
4. Create a table via `new_table(row![...])`.
5. Add rows using cell factory functions.
6. Call `flush(&mut fmt, &writer, &table, opt.color)` to emit both the heading and the table.

For the specifics of how each format module applies these utilities — which columns it creates, which cell types it uses, and how many tables it renders — see [Format Modules](#3) and the individual module pages [3.1](#3.1) through [3.5](#3.5).

Sources: [src/format.rs:1-311]()

---

# Page: Format Modules

# Format Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/format.rs](src/format.rs)
- [src/format_archive.rs](src/format_archive.rs)
- [src/format_elf.rs](src/format_elf.rs)
- [src/format_mach.rs](src/format_mach.rs)
- [src/format_meta.rs](src/format_meta.rs)
- [src/format_pe.rs](src/format_pe.rs)
- [src/main.rs](src/main.rs)

</details>



This page describes the design pattern shared across all format modules and provides a capability summary for each one. Each module is responsible for taking a parsed binary object from `metagoblin` and rendering it to the terminal in a human-readable form.

For detail on the shared cell factories, color helpers, and symbol demangling that all format modules call into, see [Shared Formatting Utilities](#2.2). For the dispatch logic in `main.rs` that decides which module to invoke, see [Binary Format Detection and Dispatch](#2.1).

---

## Common Module Pattern

Every format module follows the same structural contract:

1. **A wrapper struct** that holds a `metagoblin` parsed object, the raw `&[u8]` bytes, and an `Opt` (CLI args).
2. **A `new()` constructor** (or tuple struct literal) that takes those same three values.
3. **A `print()` method** that renders a full structured view to stdout.
4. **Optionally, a `search()` method** that scans the raw bytes for a string and correlates matches back to named sections or segments.
5. **A `use crate::format::*` import** at the top of every module, bringing in all shared cell and buffer utilities from `src/format.rs`.

Color output behavior is controlled uniformly: every `print()` and `search()` method checks `self.args.color || stdout().is_terminal()` to decide between `ColorChoice::Auto` and `ColorChoice::Never`.

**Struct layout across modules:**

| Module | Struct(s) | `print()` | `search()` |
|---|---|---|---|
| `format_elf.rs` | `Elf<'bytes>` | ✓ | ✓ |
| `format_mach.rs` | `Mach<'macho>` | ✓ | — |
| `format_pe.rs` | `PortableExecutable<'bytes>`, `PEObjectFile<'bytes>` | ✓ | ✓ |
| `format_archive.rs` | `Archive<'archive>` | ✓ | — |
| `format_meta.rs` | `Meta<'bytes>` | — | — |

`Meta` is the exception to the pattern: it exposes `print_ranges()` and `print_hex()` instead of `print()`, and it is invoked before the main dispatch when `--hex` or `--ranges` is passed. See [Meta and Hex Analysis](#3.5).

Sources: [src/format_elf.rs:43-52](), [src/format_mach.rs:15-17](), [src/format_pe.rs:56-60](), [src/format_pe.rs:926-935](), [src/format_archive.rs:8-16](), [src/format_meta.rs:17-31]()

---

## Struct Definitions and Constructors

**Module struct definitions (code-level):**

```
Diagram: Struct Shapes for All Format Modules
```

```mermaid
classDiagram
    class Elf {
        +elf: elf_Elf
        +bytes: u8_slice
        +args: Opt
        +new(elf, bytes, args) Elf
        +print() Result
        +search(str) Result
    }

    class Mach {
        +0: mach_MachO
        +1: Opt
        +print() Result
    }

    class PortableExecutable {
        +pe: pe_PE
        +bytes: u8_slice
        +args: Opt
        +new(pe, bytes, args) Self
        +print() Result
        +search(str) Result
    }

    class PEObjectFile {
        +coff: pe_Coff
        +bytes: u8_slice
        +args: Opt
        +new(coff, bytes, args) Self
        +print() Result
        +search(str) Result
    }

    class Archive {
        +archive: archive_Archive
        +args: Opt
        +new(archive, args) Self
        +print() Result
    }

    class Meta {
        +analysis: metagoblin_Analysis
        +bytes: u8_slice
        +args: Opt
        +new(object, bytes, args) Self
        +print_ranges() Result
        +print_hex() Result
    }
```

Sources: [src/format_elf.rs:43-52](), [src/format_mach.rs:15-16](), [src/format_pe.rs:56-60](), [src/format_pe.rs:926-935](), [src/format_archive.rs:8-16](), [src/format_meta.rs:17-31]()

---

## How `main.rs` Instantiates Each Module

The `run()` function in `src/main.rs` constructs the wrapper structs and calls into them. The pattern for ELF is representative of all modules:

```
parse_elf_file(opt, bytes, elf)  →  Elf::new(elf, bytes, opt)  →  elf.print() or elf.search(&s)
```

`Mach` is slightly different — it is a public tuple struct constructed directly as `Mach(binary, opt)` rather than through a `new()` method.

`Meta` is constructed before the main dispatch block when `--hex` or `--ranges` is detected:

```
Meta::new(&object, &bytes, opt)  →  meta.print_hex() or meta.print_ranges()
```

Sources: [src/main.rs:91-104](), [src/main.rs:121-129](), [src/main.rs:153-169](), [src/main.rs:196-205]()

---

## Capability Map (Code Entity Level)

```
Diagram: Format Module Methods and Their Metagoblin Inputs
```

```mermaid
graph TD
    subgraph "src/main.rs"
        parse_elf_file["parse_elf_file()"]
        parse_pe_file["parse_pe_file()"]
        parse_pe_coff_object_file["parse_pe_coff_object_file()"]
        parse_mac_file["parse_mac_file()"]
        parse_archive_file["parse_archive_file()"]
        run["run() — Meta path"]
    end

    subgraph "src/format_elf.rs"
        Elf_new["Elf::new()"]
        Elf_print["Elf::print()"]
        Elf_search["Elf::search()"]
    end

    subgraph "src/format_mach.rs"
        Mach_tuple["Mach(binary, opt)"]
        Mach_print["Mach::print()"]
    end

    subgraph "src/format_pe.rs"
        PE_new["PortableExecutable::new()"]
        PE_print["PortableExecutable::print()"]
        PE_search["PortableExecutable::search()"]
        COFF_new["PEObjectFile::new()"]
        COFF_print["PEObjectFile::print()"]
        COFF_search["PEObjectFile::search()"]
    end

    subgraph "src/format_archive.rs"
        Archive_new["Archive::new()"]
        Archive_print["Archive::print()"]
    end

    subgraph "src/format_meta.rs"
        Meta_new["Meta::new()"]
        Meta_ranges["Meta::print_ranges()"]
        Meta_hex["Meta::print_hex()"]
    end

    parse_elf_file --> Elf_new --> Elf_print
    parse_elf_file --> Elf_new --> Elf_search
    parse_mac_file --> Mach_tuple --> Mach_print
    parse_pe_file --> PE_new --> PE_print
    parse_pe_file --> PE_new --> PE_search
    parse_pe_coff_object_file --> COFF_new --> COFF_print
    parse_pe_coff_object_file --> COFF_new --> COFF_search
    parse_archive_file --> Archive_new --> Archive_print
    run --> Meta_new --> Meta_ranges
    run --> Meta_new --> Meta_hex
```

Sources: [src/main.rs:75-169](), [src/main.rs:196-220]()

---

## Output Sections by Module

Each module's `print()` renders a sequence of labelled sections separated by `fmt_header()` calls. The table below lists the logical sections output by each module's `print()`.

| Module | Sections printed |
|---|---|
| `Elf::print()` | ELF header, `ProgramHeaders`, Notes (optional), `SectionHeaders`, `Syms`, `Dyn Syms`, `Dynamic Relas`, `Dynamic Rel`, `Plt Relocations`, `Shdr Relocations`, `Dynamic`, `Libraries`, soname, interpreter, flags |
| `Mach::print()` | Mach-o header, `LoadCommands`, `Segments` (each with section sub-table), `Relocations`, `Symbols`, `Exports`, `Imports`, `Libraries`, name/flags |
| `PortableExecutable::print()` | PE header, COFF fields, optional header fields, debug GUID, `Characteristics`, `SectionsSummary`, `DataDirectory`, `Exports`, `Imports`, `Relocations` |
| `PEObjectFile::print()` | COFF header, `Characteristics`, `SectionsSummary`, `Relocations` |
| `Archive::print()` | Member summary table (Size, # Symbols, Name), symbol-to-member table |
| `Meta::print_ranges()` | Sorted file-offset range table with visual scale bar |
| `Meta::print_hex()` | Color-tagged hex dump via `hexplay::HexViewBuilder` |

Sources: [src/format_elf.rs:466-579](), [src/format_mach.rs:272-387](), [src/format_pe.rs:685-795](), [src/format_pe.rs:937-982](), [src/format_archive.rs:18-43](), [src/format_meta.rs:32-119]()

---

## `search()` Behavior

Both `Elf` and `PortableExecutable` (and `PEObjectFile`) implement `search()`. The algorithm is identical in structure:

1. Scan `self.bytes` byte-by-byte using `scroll::Pread` with a `StrCtx::Length(search.len())` context.
2. Collect all matching offsets.
3. For each offset, walk the parsed structure (program headers + section headers for ELF; data directories + sections for PE) and print which region contains the match, along with the translated virtual address.

`Mach` and `Archive` do not implement `search()`. The `--search` flag for those types is silently ignored at the dispatch level in `main.rs` (the flag is checked before the module is constructed; if the module has no `search()`, the default `print()` runs).

Sources: [src/format_elf.rs:59-112](), [src/format_pe.rs:797-885](), [src/format_pe.rs:984-1036](), [src/main.rs:91-169]()

---

## Delegation to `format.rs`

Every format module imports `use crate::format::*` and calls shared helpers for all cell construction and buffer output. No module writes its own color logic from scratch.

```
Diagram: format.rs Call Sites per Module
```

```mermaid
graph LR
    subgraph "src/format.rs"
        new_table["new_table()"]
        flush["flush()"]
        print_table_to_stdout["print_table_to_stdout()"]
        string_cell["string_cell()"]
        addr_cell["addr_cell()"]
        addrx_cell["addrx_cell()"]
        sz_cell["sz_cell()"]
        bool_cell["bool_cell()"]
        idx_cell["idx_cell()"]
        fmt_header["fmt_header()"]
        fmt_string["fmt_string()"]
        fmt_lib["fmt_lib()"]
        fmt_addrx["fmt_addrx()"]
        fmt_bool["fmt_bool()"]
        truncate["truncate()"]
    end

    format_elf["format_elf.rs"] --> new_table & flush & string_cell & addr_cell & addrx_cell & sz_cell & idx_cell & fmt_header & fmt_string & fmt_addrx & fmt_bool
    format_mach["format_mach.rs"] --> new_table & flush & string_cell & addrx_cell & sz_cell & bool_cell & fmt_header & fmt_string & fmt_lib & fmt_addrx & fmt_bool
    format_pe["format_pe.rs"] --> new_table & flush & string_cell & addrx_cell & sz_cell & fmt_header & fmt_addrx
    format_archive["format_archive.rs"] --> new_table & print_table_to_stdout & string_cell & sz_cell
    format_meta["format_meta.rs"] --> new_table & print_table_to_stdout & string_cell
```

`string_cell()` and `fmt_string()` both call `truncate()`, which in turn calls `union_demangle()` when `--demangle` is active. This means symbol names are demangled automatically anywhere those two helpers are used.

Sources: [src/format.rs:1-311](), [src/format_elf.rs:15-16](), [src/format_mach.rs:12-13](), [src/format_pe.rs:19-20](), [src/format_archive.rs:5-6](), [src/format_meta.rs:6-7]()

---

## Module File Index

| File | Primary structs | Lines |
|---|---|---|
| `src/format_elf.rs` | `Elf<'bytes>` | [src/format_elf.rs:1-581]() |
| `src/format_mach.rs` | `Mach<'macho>` | [src/format_mach.rs:1-388]() |
| `src/format_pe.rs` | `PortableExecutable<'bytes>`, `PEObjectFile<'bytes>`, `is_pe_object_file_header` | [src/format_pe.rs:1-1038]() |
| `src/format_archive.rs` | `Archive<'archive>` | [src/format_archive.rs:1-45]() |
| `src/format_meta.rs` | `Meta<'bytes>` | [src/format_meta.rs:1-121]() |
| `src/format.rs` | shared helpers | [src/format.rs:1-312]() |

Each module is documented in detail in its own sub-page: [ELF Format Module](#3.1), [Mach-O Format Module](#3.2), [PE and COFF Format Module](#3.3), [Archive Format Module](#3.4), and [Meta and Hex Analysis](#3.5).

---

# Page: ELF Format Module

# ELF Format Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/elf_table1.png](etc/elf_table1.png)
- [etc/elf_table2.png](etc/elf_table2.png)
- [src/format.rs](src/format.rs)
- [src/format_elf.rs](src/format_elf.rs)

</details>



This page covers `src/format_elf.rs` in detail: the `Elf` struct, its public interface (`print` and `search`), and every private helper method involved in rendering ELF binary data to the terminal. It does not cover binary format detection or dispatch — for that, see [Binary Format Detection and Dispatch](#2.1). For shared cell/table/color utilities consumed by this module, see [Shared Formatting Utilities](#2.2).

---

## Purpose and Scope

`format_elf.rs` wraps a `metagoblin::elf::Elf` object and exposes two operations:

- **`print`** — renders the complete ELF structure as colored, tabular output to stdout.
- **`search`** — scans the raw bytes for a string literal and reports which program headers and section headers contain each match.

All cell creation and color output is delegated to `format.rs`. The module imports metagoblin's ELF sub-modules (`dynamic`, `header`, `program_header`, `reloc`, `section_header`, `sym`) directly for string conversion and flag constants.

---

## The `Elf` Struct

[src/format_elf.rs:43-52]()

```
pub struct Elf<'bytes> {
    elf: elf::Elf<'bytes>,
    bytes: &'bytes [u8],
    args: Opt,
}
```

| Field | Type | Role |
|---|---|---|
| `elf` | `metagoblin::elf::Elf<'bytes>` | Parsed ELF object from metagoblin |
| `bytes` | `&'bytes [u8]` | Raw file bytes (needed for note iteration and byte search) |
| `args` | `Opt` | CLI flags (color, truncate, demangle, search string, etc.) |

`Elf::new` is a plain constructor that stores these three values. It is called from `main.rs` inside `parse_elf_file`.

Sources: [src/format_elf.rs:43-52]()

---

## Public Methods

### `Elf::print`

[src/format_elf.rs:466-579]()

`print` renders the entire ELF structure in a fixed sequence of sections. It creates a single `BufferWriter` and `Buffer` at the top and reuses them throughout. Color output is enabled when `self.args.color` is set or stdout is a terminal.

**Diagram: `Elf::print` Output Sequence**

```mermaid
flowchart TD
    A["Elf::print()"] --> B["ELF header line\n(kind, machine, endianness, entry)"]
    B --> C["e_phoff / e_shoff / flags one-liner"]
    C --> D["ProgramHeaders table\n(print_program_header per phdr)"]
    D --> E{"iter_note_headers?"}
    E -->|"Some"| F["Notes section\n(print_note_header per note)"]
    E -->|"None"| G["SectionHeaders table"]
    F --> G["SectionHeaders table\n(print_section_header per shdr)"]
    G --> H["print_relocations()\nSyms + Dyn Syms + reloc sections"]
    H --> I{"dynamic.is_some?"}
    I -->|"Some"| J["Dynamic entries\n(print_dynamic_symbol per Dyn)"]
    I -->|"None"| K["Dynamic: None"]
    J --> L["Libraries list"]
    K --> L
    L --> M["Soname / Interpreter / is_64 / is_lib\nlittle_endian / entry footer"]
```

Sources: [src/format_elf.rs:466-579]()

---

### `Elf::search`

[src/format_elf.rs:59-112]()

`search` performs a linear scan over `self.bytes` using `scroll::Pread` with a `StrCtx::Length` context. For each byte offset where the target string matches:

1. The file offset is printed in hex.
2. Every program header whose `[p_offset, p_offset + p_filesz)` range contains the offset is listed, with the virtual address computed via `normalize`.
3. Every section header whose `[sh_offset, sh_offset + sh_size)` range contains the offset is listed, with the section virtual address computed via `normalize`.

`normalize` converts a file offset inside a segment/section back into the corresponding virtual address:

```
normalize(offset, base_offset, base) = base + (offset - base_offset)
```

[src/format_elf.rs:54-57]()

Sources: [src/format_elf.rs:54-57](), [src/format_elf.rs:59-112]()

---

## Private Helper Methods

**Diagram: Helper Method Call Graph for `Elf::print`**

```mermaid
graph TD
    print["Elf::print()"]
    search["Elf::search()"]

    print --> kind["kind(fmt, header)"]
    print --> print_program_header["print_program_header(phdr_table, i, phdr)"]
    print --> print_note_header["print_note_header(fmt, i, note)"]
    print --> print_section_header["print_section_header(i, shdr, shdr_table)"]
    print --> print_relocations["print_relocations(fmt, writer, machine)"]
    print --> print_dynamic_symbol["print_dynamic_symbol(fmt, dyn_sym)"]

    print_program_header --> ph_name_table["ph_name_table(phdr) -> Cell"]
    print_program_header --> ph_flag["ph_flag(phdr) -> String"]

    print_section_header --> flags_cell["flags_cell(shdr) -> Cell"]
    print_section_header --> shndx_cell["shndx_cell(opt, idx, shdrs, strtab) -> Cell"]

    print_relocations --> fmt_syms["fmt_syms(fmt, writer, name, syms, strtab)"]
    print_relocations --> fmt_relocations["fmt_relocations(fmt, writer, relocs, syms, strtab, machine)"]

    fmt_syms --> fmt_symbol["fmt_symbol(sym, strtab, table)"]
    fmt_symbol --> shndx_cell
    fmt_relocations --> fmt_relocation["fmt_relocation(fmt, strtab, sym, reloc)"]

    kind --> color_spec["color_spec(bg, fg) -> ColorSpec"]
    search --> normalize["normalize(offset, base_offset, base) -> u64"]
```

Sources: [src/format_elf.rs:1-580]()

---

### `kind`

[src/format_elf.rs:120-133]()

Writes the ELF type string (`ET_REL`, `ET_EXEC`, `ET_DYN`, `ET_CORE`) to the buffer with a background color:

| ELF type | Background | Foreground |
|---|---|---|
| `ET_REL` | Yellow | Black |
| `ET_EXEC` | Red | Black |
| `ET_DYN` | Blue | Black |
| `ET_CORE` | Black | Black |
| Other | (none) | (none) |

Uses `color_spec` to build a `ColorSpec` with `set_intense(true)`.

Sources: [src/format_elf.rs:114-133]()

---

### `ph_name_table`

[src/format_elf.rs:157-167]()

Returns a styled `prettytable::Cell` for a program header type string. Coloring by segment type:

| Segment type | Style spec |
|---|---|
| `PT_LOAD` | `"Fr"` (bold red foreground) |
| `PT_INTERP` | `"Fy"` (bold yellow foreground) |
| `PT_DYNAMIC` | `"Fc"` (bold cyan foreground) |
| Other | unstyled |

Sources: [src/format_elf.rs:157-167]()

---

### `ph_flag`

[src/format_elf.rs:135-155]()

Converts a program header's `p_flags` bitmask into a readable string using the `PF_R`, `PF_W`, `PF_X` constants from `program_header`. Returns strings like `"RW+X"`, `"R+X"`, `"RW"`, `"R"`, etc. Falls back to `{:#x}` for unknown combinations.

Sources: [src/format_elf.rs:135-155]()

---

### `flags_cell`

[src/format_elf.rs:282-296]()

Converts a section header's `sh_flags` bitmask into a `Cell` containing space-separated flag abbreviations. Iterates `section_header::SHF_FLAGS`, and for each set flag, appends the string returned by `shf_to_str` with the first 4 characters (`"SHF_"`) stripped. Returns an empty cell for `sh_flags == 0`. The result cell is styled `"lbW"` (left-aligned, bold, white).

Sources: [src/format_elf.rs:282-296]()

---

### `shndx_cell`

[src/format_elf.rs:20-41]()

Converts a symbol's section header index into a `Cell` showing the section name and index. Cases:

| Condition | Output |
|---|---|
| `idx == 0` | empty cell |
| `shdrs.get(idx)` succeeds and name resolves | `"name(idx)"` |
| Name resolution fails | `"BAD_IDX=sh_name"` styled `"irFw"` |
| `idx == 0xfff1` (`SHN_ABS`) | `"ABS"` styled `"iFw"` |
| Index out of range | `"BAD_IDX=idx"` styled `"irFw"` |

Sources: [src/format_elf.rs:20-41]()

---

### `fmt_symbol`

[src/format_elf.rs:169-203]()

Adds a single row to a symbol table. Columns in order:

| Column | Cell factory / logic |
|---|---|
| Address | `addr_cell(sym.st_value)` |
| Bind | `sym::bind_to_str`, styled by bind type |
| Type | `sym::type_to_str`, styled by type |
| Name | `string_cell(&self.args, name)` (demangled if `--demangle`) |
| Size | `sz_cell(sym.st_size)` |
| Section | `shndx_cell(...)` |
| Other | `{:#x}` of `sym.st_other` |

Bind styling:

| Bind | Style |
|---|---|
| `STB_LOCAL` | `"bBCFD"` (bold, cyan bg, dark fg) |
| `STB_GLOBAL` | `"bBRFD"` (bold, red bg, dark fg) |
| `STB_WEAK` | `"bBMFD"` (bold, magenta bg, dark fg) |

Type styling:

| Type | Style |
|---|---|
| `STT_OBJECT` | `"bFY"` (bold yellow) |
| `STT_FUNC` | `"bFR"` (bold red) |
| `STT_GNU_IFUNC` | `"bFC"` (bold cyan) |

Sources: [src/format_elf.rs:169-203]()

---

### `fmt_syms`

[src/format_elf.rs:205-225]()

A driver for rendering a named list of symbols. It:

1. Calls `fmt_header(fmt, name, syms.len())` to print a count header.
2. Returns early if the list is empty.
3. Creates a table with columns: `Addr`, `Bind`, `Type`, `Symbol`, `Size`, `Section`, `Other`.
4. Calls `fmt_symbol` for each entry.
5. Calls `flush(fmt, writer, &table, self.args.color)` to print and clear the buffer.

This function is called twice from `print_relocations`: once for static symbols (`"Syms"`) and once for dynamic symbols (`"Dyn Syms"`).

Sources: [src/format_elf.rs:205-225]()

---

### `fmt_relocation`

[src/format_elf.rs:227-256]()

Writes the symbolic target of a single relocation entry to the buffer:

- If `sym.st_name == 0` and `sym.st_type() == STT_SECTION`: looks up the section name via `st_shndx` and calls `fmt_string`.
- If `sym.st_name == 0` otherwise: writes `"ABS"` via `fmt_name_dim`.
- Otherwise: resolves name from `strtab` and calls `fmt_string`.

If `reloc.r_addend` is `Some`, appends `+<addend>` via `fmt_isize`.

Sources: [src/format_elf.rs:227-256]()

---

### `fmt_relocations`

[src/format_elf.rs:258-280]()

Iterates a `RelocSection` and for each relocation writes:
1. `r_offset` via `fmt_addr_right`
2. The relocation type string via `reloc::r_to_str(r_type, machine)`
3. The symbolic target via `fmt_relocation`

After writing all entries, flushes the buffer to the writer and clears it. This method is responsible for producing the per-relocation-section output.

Sources: [src/format_elf.rs:258-280]()

---

### `print_relocations`

[src/format_elf.rs:365-429]()

The top-level coordinator for all relocation output. It calls `fmt_syms` and `fmt_relocations` in the following sequence:

| Section | Symbol table | String table |
|---|---|---|
| `Syms` | `self.elf.syms` | `self.elf.strtab` |
| `Dyn Syms` | `self.elf.dynsyms` | `self.elf.dynstrtab` |
| `Dynamic Relas` (`dynrelas`) | `dynsyms` | `dynstrtab` |
| `Dynamic Rel` (`dynrels`) | `dynsyms` | `dynstrtab` |
| `Plt Relocations` (`pltrelocs`) | `dynsyms` | `dynstrtab` |
| `Shdr Relocations` (per section) | `syms` | `strtab` |

For section-header-based relocations, it resolves the name of the target section via `shdr.sh_info` and the `shdr_strtab`.

Sources: [src/format_elf.rs:365-429]()

---

### `print_program_header`

[src/format_elf.rs:298-312]()

Appends a row to the program header table. Columns:

| Column | Value |
|---|---|
| `Idx` | index |
| `Type` | `ph_name_table(phdr)` |
| `Flags` | `ph_flag(phdr)` |
| `Offset` | `offsetx_cell(p_offset)` |
| `Vaddr` | `addrx_cell(p_vaddr)` |
| `Paddr` | `memx_cell(p_paddr)` |
| `Filesz` | `sz_cell(p_filesz)` |
| `Memsz` | `memsz_cell(p_memsz)` |
| `Align` | `x_cell(p_align)` |

Sources: [src/format_elf.rs:298-312]()

---

### `print_note_header`

[src/format_elf.rs:314-327]()

Writes one line per ELF note: index (via `fmt_idx`), note name (trimming trailing null bytes), type string (via `note.type_to_str()`), and the descriptor bytes in hex.

Sources: [src/format_elf.rs:314-327]()

---

### `print_section_header`

[src/format_elf.rs:329-363]()

Appends a row to the section header table. Columns:

| Column | Value |
|---|---|
| `Idx` | `idx_cell(index)` |
| `Name` | `name_even_odd_cell(&self.args, index, name)` |
| `Type` | `section_header::sht_to_str(sh_type)` styled `"r"` |
| `Flags` | `flags_cell(shdr)` |
| `Offset` | `offsetx_cell(sh_offset)` |
| `Addr` | `memx_cell(sh_addr)` |
| `Size` | `memsz_cell(sh_size)` |
| `Link` | `shndx_cell(...)` using `sh_link` as index |
| `Entsize` | `x_cell(sh_entsize)` |
| `Align` | `x_cell(sh_addralign)` |

Sources: [src/format_elf.rs:329-363]()

---

### `print_dynamic_symbol`

[src/format_elf.rs:431-464]()

Writes one line per entry in the ELF dynamic section. The tag name is written via `fmt_cyan`. The value rendering depends on the tag:

| Tag(s) | Rendering |
|---|---|
| `DT_RPATH`, `DT_RUNPATH` | string lookup in `dynstrtab`, `fmt_string` |
| `DT_NEEDED` | string lookup in `dynstrtab`, `fmt_lib` (bold blue) |
| `DT_INIT`, `DT_FINI`, `DT_INIT_ARRAY`, `DT_FINI_ARRAY`, `DT_GNU_HASH`, `DT_STRTAB`, `DT_SYMTAB`, `DT_PLTGOT`, `DT_JMPREL`, `DT_RELA`, `DT_VERNEED`, `DT_VERSYM` | `fmt_addrx` (address hex) |
| `DT_INIT_ARRAYSZ`, `DT_FINI_ARRAYSZ`, `DT_STRSZ`, `DT_PLTRELSZ`, `DT_RELASZ` | `fmt_sz` (size hex, green) |
| Other | raw `{:#x}` |

Sources: [src/format_elf.rs:431-464]()

---

## Data Flow Summary

**Diagram: Data Flow Through `format_elf.rs`**

```mermaid
flowchart LR
    bytes["&bytes[u8]\nraw file"]
    elf["metagoblin::elf::Elf"]
    args["Opt\n(CLI flags)"]

    bytes --> ElfStruct["Elf { elf, bytes, args }"]
    elf --> ElfStruct
    args --> ElfStruct

    ElfStruct -->|"print()"| BW["BufferWriter\n(termcolor)"]
    ElfStruct -->|"search()"| BW

    BW --> buf["Buffer\n(fmt)"]

    buf --> hdr_line["header line\nkind / machine / entry"]
    buf --> phdr_table["phdr_table\n(prettytable Table)"]
    buf --> notes_buf["note lines"]
    buf --> shdr_table["shdr_table\n(prettytable Table)"]
    buf --> reloc_output["reloc lines\n+ sym tables"]
    buf --> dyn_output["dynamic section lines"]
    buf --> footer["footer fields"]

    phdr_table --> flush_fn["flush(fmt, writer, table, color)"]
    shdr_table --> flush_fn
    reloc_output --> flush_fn

    flush_fn --> stdout["stdout"]
    BW -->|"writer.print(fmt)"| stdout
```

Sources: [src/format_elf.rs:466-579](), [src/format.rs:288-311]()

---

## Relationship to `format.rs`

The ELF module imports all of `format.rs` via `use crate::format::*`. The following table maps each helper used in `format_elf.rs` to its origin:

| Used in `format_elf.rs` | Defined in `format.rs` | Purpose |
|---|---|---|
| `new_table` | `format.rs:56` | Create a styled `prettytable::Table` |
| `flush` | `format.rs:288` | Print buffer + table then clear |
| `fmt_header` | `format.rs:171` | Print `Name(count):` line |
| `fmt_hdr` | `format.rs:163` | Print plain white label |
| `addr_cell` | `format.rs:122` | Right-aligned hex address cell |
| `addrx_cell` | `format.rs:130` | `0x`-prefixed address cell |
| `offsetx_cell` | `format.rs:126` | Yellow offset cell |
| `memx_cell` | `format.rs:134` | Bold address cell |
| `sz_cell` | `format.rs:138` | Green size cell |
| `memsz_cell` | `format.rs:142` | Bold green size cell |
| `x_cell` | `format.rs:146` | Plain hex cell |
| `idx_cell` | `format.rs:113` | Alternating even/odd index cell |
| `string_cell` | `format.rs:88` | Yellow bold name cell (with demangle/truncate) |
| `name_even_odd_cell` | `format.rs:118` | Even/odd styled name cell |
| `fmt_addrx` | `format.rs:185` | Write `0x`-prefixed address to buffer |
| `fmt_addr_right` | `format.rs:181` | Write right-aligned address to buffer |
| `fmt_addr` | `format.rs:177` | Write plain hex address |
| `fmt_isize` | `format.rs:189` | Write signed integer |
| `fmt_off` | `format.rs:193` | Write yellow offset |
| `fmt_string` | `format.rs:197` | Write bold yellow string (with demangle) |
| `fmt_str` | `format.rs:217` | Write bold yellow literal string |
| `fmt_str_option` | `format.rs:209` | Write string or `"None"` |
| `fmt_bool` | `format.rs:221` | Write green/red boolean |
| `fmt_name_bold` | `format.rs:241` | Write bold white name |
| `fmt_name_dim` | `format.rs:245` | Write dim white name |
| `fmt_lib` | `format.rs:257` | Write bold blue library name |
| `fmt_cyan` | `format.rs:265` | Write cyan string |
| `fmt_sz` | `format.rs:269` | Write green size |
| `fmt_idx` | `format.rs:273` | Write alternating-style index |
| `truncate` | `format.rs:72` | Demangle + length-limit a string |

Sources: [src/format_elf.rs:1-16](), [src/format.rs:1-311]()

---

# Page: Mach-O Format Module

# Mach-O Format Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/mach.png](etc/mach.png)
- [src/format.rs](src/format.rs)
- [src/format_mach.rs](src/format_mach.rs)

</details>



This page documents `src/format_mach.rs`: the data structure, public method, and all private helpers that render a parsed Mach-O binary to the terminal. It covers the `Mach` struct, the single public entry point `Mach::print`, and every internal helper it delegates to.

For the shared cell/table/color utilities used here, see [Shared Formatting Utilities](#2.2). For the dispatch code that constructs a `Mach` value and calls `print`, see [Binary Format Detection and Dispatch](#2.1). For the ELF equivalent of this module, see [ELF Format Module](#3.1).

---

## The `Mach` Struct

[src/format_mach.rs:15]()

```
pub struct Mach<'macho>(pub mach::MachO<'macho>, pub Opt);
```

`Mach` is a transparent tuple struct. Its two public fields are accessed positionally throughout the implementation:

| Field | Type | Role |
|---|---|---|
| `self.0` | `mach::MachO<'macho>` | Parsed Mach-O object from `metagoblin` |
| `self.1` | `Opt` | CLI options (color, truncate, demangle, etc.) |

The lifetime `'macho` ties the struct to the byte buffer that `metagoblin` parsed from.

The module exposes **no** `search` method; only `print` is public. This contrasts with the ELF and PE modules, which also implement search. See [Format Modules](#3) for the cross-module capability summary.

Sources: [src/format_mach.rs:15]()

---

## Output Produced by `print`

`Mach::print` writes a fixed sequence of sections to stdout. The sections always appear in this order:

**Output section order in `Mach::print`**

```mermaid
flowchart TD
    A["Header line\n(filetype · arch · endianness · entry)"]
    B["LoadCommands list\n(indexed, color-coded by variant)"]
    C["Segments\n(per-segment summary + section detail table)"]
    D["Relocations\n(per-section group + reloc detail table)"]
    E["Symbols table\n(Offset · Name · Section · Global · Undefined)"]
    F["Exports list\n(offset · name · size)"]
    G["Imports list\n(offset · name · size · dylib)"]
    H["Libraries list"]
    I["Footer fields\n(Name · is_64 · is_lib · little_endian · entry)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
```

Sources: [src/format_mach.rs:272-386]()

---

## Color Initialization

[src/format_mach.rs:275-281]()

At the top of `print`, a single `BufferWriter` is created for stdout. Color mode is chosen as follows:

| Condition | `ColorChoice` |
|---|---|
| `self.1.color == true` **or** stdout is a terminal | `ColorChoice::Auto` |
| otherwise | `ColorChoice::Never` |

The `fmt` buffer is borrowed from this writer and threaded through all helpers. Final output is flushed by `writer.print(fmt)` at the end of `print`.

**Exception:** `print_segment` always passes `true` for color when calling `flush` on the section detail sub-table [src/format_mach.rs:114](), regardless of `self.1.color`.

Sources: [src/format_mach.rs:275-281](), [src/format_mach.rs:88](), [src/format_mach.rs:114]()

---

## Helper Reference

**Helper call graph inside `Mach::print`**

```mermaid
graph TD
    print["Mach::print()"]

    kind["kind(fmt, &header)\nwrites colored filetype string"]
    plc["print_load_command(fmt, i, lc)\ncolored command name by variant"]
    ps["print_segment(fmt, writer, segment)\nsegment + section tables"]
    cr["collect_relocations(mach)\ngrouped Vec of RelocationInfo"]
    pr["print_relocation(symbols, sections,\nmachine, reloc, table)\nadds one row to reloc_table"]
    psyms["print_symbols(fmt, writer,\nsymbols, sections)"]
    psym["print_symbol(name, symbol,\nsections, symbol_table)\nadds one row"]
    fe["fmt_exports(fmt, name, syms)\nfree-form export lines"]
    pi["print_imports(fmt, imports)\nfree-form import lines"]

    print --> kind
    print --> plc
    print --> ps
    print --> cr
    print --> pr
    print --> psyms
    psyms --> psym
    print --> fe
    print --> pi
```

Sources: [src/format_mach.rs:272-386]()

---

### `color_spec`

[src/format_mach.rs:18-22]()

Static helper. Builds a `termcolor::ColorSpec` with `intense = true`, a background color, and a foreground color. Used only by `kind`.

---

### `kind`

[src/format_mach.rs:24-40]()

Writes the human-readable filetype string to the buffer with a color chosen by `header.filetype`:

| `header.filetype` constant | Background | Foreground |
|---|---|---|
| `MH_EXECUTE` | Red | Black |
| `MH_OBJECT`, `MH_DYLIB`, `MH_DYLINKER` | Yellow | Black |
| `MH_DYLIB_STUB` | Blue | Black |
| `MH_DSYM` | Green | Black |
| `MH_CORE` | White | Black |
| anything else | *(no color)* | *(no color)* |

The string itself comes from `metagoblin`'s `header::filetype_to_str`.

Sources: [src/format_mach.rs:24-40]()

---

### `print_load_command`

[src/format_mach.rs:42-73]()

Writes one load command line: an index (via `fmt_idx`) followed by the command name (truncated to 27 chars) rendered in a color that depends on the `CommandVariant` enum:

| `CommandVariant` | Color |
|---|---|
| `Segment32`, `Segment64`, `Unixthread`, `Main` | Red |
| `Symtab`, `LoadDylinker` | Yellow |
| `Dysymtab` | Green |
| `LoadDylib`, `LoadUpwardDylib`, `ReexportDylib`, `LazyLoadDylib` | Blue |
| `DyldInfo`, `DyldInfoOnly` | Cyan |
| all others | bold white (`fmt_name_bold`) |

Sources: [src/format_mach.rs:42-73]()

---

### `print_segment`

[src/format_mach.rs:75-116]()

Outputs **two tables** per segment, flushed independently.

**Table 1 – Segment summary**

| Column | Source |
|---|---|
| Segment | `segment.name()` |
| \# Sections | `sections.len()` |

**Table 2 – Section detail**

| Column | Source |
|---|---|
| Idx | enumeration index |
| Name | `section.name()` → styled `"Fyb"` (bold yellow) |
| Addr | `addrx_cell(section.addr)` |
| Size | `sz_cell(section.size)` |
| Offset | `offsetx_cell(section.offset)` |
| Align | `section.align` |
| Reloff | `offsetx_cell(section.reloff)` |
| Nrelocs | `section.nreloc` |
| Flags | `{:#x}` of `section.flags` |

If `section.name()` returns an error, the row shows `"BAD SECTION NAME"` instead.

Sources: [src/format_mach.rs:75-116]()

---

### `collect_relocations`

[src/format_mach.rs:247-270]()

Static method. Iterates `mach.relocations()` and groups results by section. Returns a tuple:

```
(Vec<(String, String, Vec<RelocationInfo>)>, usize)
 ↑ (segment_name, section_name, relocs)   ↑ total count
```

Empty sections (no relocations) are omitted from the output Vec.

Sources: [src/format_mach.rs:247-270]()

---

### `print_relocation`

[src/format_mach.rs:118-164]()

Adds one row to a `reloc_table`. The `Symbol` cell is resolved differently depending on `reloc.is_extern()`:

**Relocation symbol name resolution**

```mermaid
flowchart TD
    start["RelocationInfo"]
    is_extern{"reloc.is_extern()?"}
    extern_path["scan symbols slice\nfor index == reloc.r_symbolnum()\nif found → string_cell(name)\nif not → bold cell('None')"]
    section_path["sections[idx - 1]\n(1-based ordinal)\nsegname.secname → italic bold cell"]

    start --> is_extern
    is_extern -->|"true"| extern_path
    is_extern -->|"false"| section_path
```

Full row columns:

| Column | Value |
|---|---|
| *(indent)* | 4-space filler |
| Type | `reloc.to_str(machine)` |
| Offset | `addrx_cell(reloc.r_address)` |
| Length | `reloc.r_length()` |
| PIC | `bool_cell(reloc.is_pic())` |
| Extern | `bool_cell(reloc.is_extern())` |
| SymbolNum | `offsetx_cell(idx)` |
| Symbol | resolved cell (see above) |

Sources: [src/format_mach.rs:118-164]()

---

### `print_symbol` and `print_symbols`

[src/format_mach.rs:166-216]()

`print_symbol` adds one row to `symbol_table`. The `Section` cell depends on the symbol type:

| Condition | Cell content |
|---|---|
| `symbol.get_type() == N_SECT` | `"segname.secname"` bold, via `sections[symbol.n_sect - 1]` |
| otherwise | `"None"` italic |

Full row columns: `Offset` (`n_value`), `Name` (`string_cell`), `Section`, `Global` (`is_global()`), `Undefined` (`is_undefined()`).

`print_symbols` wraps iteration over the full symbols slice, calling `print_symbol` for each `Ok` entry and printing the error inline for each `Err` entry.

Sources: [src/format_mach.rs:166-216]()

---

### `fmt_exports`

[src/format_mach.rs:218-229]()

Writes exports in free-form (not a table). Each `Export` in `syms` produces one line:

```
<right-aligned offset>  <name> (<size in hex>)
```

Uses `fmt_addr_right`, `fmt_string` (respects `Opt.demangle`), and `fmt_sz`.

Sources: [src/format_mach.rs:218-229]()

---

### `print_imports`

[src/format_mach.rs:231-245]()

Similar to `fmt_exports` but adds a dylib reference. Each `Import` produces:

```
<right-aligned offset>  <name> (<size in hex>) -> <dylib>
```

Uses `fmt_lib` for the dylib name (bold blue).

Sources: [src/format_mach.rs:231-245]()

---

## Data Flow Through `print`

**Data flow: metagoblin fields → output sections**

```mermaid
flowchart LR
    subgraph "mach::MachO (self.0)"
        header["header\n(filetype, cputype,\ncpusubtype, ...)"]
        lcs["load_commands\nVec<LoadCommand>"]
        segs["segments\nSegments"]
        syms_src["symbols()\nIterator<Nlist>"]
        exports_src["exports()"]
        imports_src["imports()"]
        libs_src["libs\n&[&str]"]
        relocs_src["relocations()"]
    end

    subgraph "Output"
        hdr_out["Header line"]
        lc_out["LoadCommands list"]
        seg_out["Segments + Sections tables"]
        reloc_out["Relocations tables"]
        sym_out["Symbols table"]
        exp_out["Exports lines"]
        imp_out["Imports lines"]
        lib_out["Libraries list"]
        footer["Footer fields"]
    end

    header --> hdr_out
    lcs --> lc_out
    segs --> seg_out
    relocs_src --> reloc_out
    syms_src --> sym_out
    syms_src --> reloc_out
    segs --> reloc_out
    exports_src --> exp_out
    imports_src --> imp_out
    libs_src --> lib_out
    header --> footer
```

Note: the symbols slice and the flattened sections slice are both collected into `Vec` before the relocation loop, because both are needed for cross-referencing inside `print_relocation` and `print_symbol`.

Sources: [src/format_mach.rs:272-386]()

---

## Relationship to `format.rs`

`format_mach.rs` imports everything from `crate::format` via `use crate::format::*`. The following table maps each helper from `format.rs` to where it is used in `format_mach.rs`:

| `format.rs` function | Used in `format_mach.rs` |
|---|---|
| `fmt_hdr` | `print` – "Mach-o " prefix |
| `fmt_name_bold` | `print` – arch name; `print_load_command` – fallback |
| `fmt_addrx` | `print` – entry point |
| `fmt_header` | `print` – section headers |
| `fmt_name_color` | `print_load_command` – colored variants |
| `fmt_idx` | `print_load_command` – index prefix |
| `new_table` | `print_segment`, `print`, `print_symbols` |
| `flush` | `print_segment`, `print` |
| `str_cell` | `print_segment`, `print` |
| `addrx_cell` | `print_segment`, `print_relocation`, `print_symbol` |
| `sz_cell` | `print_segment` |
| `offsetx_cell` | `print_segment`, `print_relocation` |
| `bool_cell` | `print_relocation`, `print_symbol` |
| `string_cell` | `print_relocation`, `print_symbol` |
| `cell` | `print_relocation` |
| `fmt_addr_right` | `fmt_exports`, `print_imports` |
| `fmt_string` | `fmt_exports`, `print_imports` |
| `fmt_sz` | `fmt_exports`, `print_imports` |
| `fmt_lib` | `print_imports` |
| `fmt_lib_right` | `print` – libraries list |
| `fmt_str_option` | `print` – Name field |
| `fmt_bool` | `print` – is_64, is_lib, little_endian |
| `fmt_addr` | `print` – entry footer field |

Sources: [src/format_mach.rs:1-14](), [src/format.rs:1-312]()

---

# Page: PE and COFF Format Module

# PE and COFF Format Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/format.rs](src/format.rs)
- [src/format_pe.rs](src/format_pe.rs)
- [src/main.rs](src/main.rs)

</details>



This page documents `src/format_pe.rs`, which handles display and search for both Portable Executable (PE) files and standalone COFF object files. It covers both public structs (`PortableExecutable`, `PEObjectFile`), the COFF detection function `is_pe_object_file_header`, the characteristic flag tables, and all internal helper functions.

For information about how `main.rs` routes a file to this module, see [Binary Format Detection and Dispatch](#2.1). For the shared cell/table/color utilities consumed here, see [Shared Formatting Utilities](#2.2).

---

## Overview

The module handles two related but distinct binary types:

| Binary Type | Struct | Dispatcher in `main.rs` |
|---|---|---|
| Full PE executable (`.exe`, `.dll`) | `PortableExecutable` | `parse_pe_file()` |
| Bare COFF object file (`.obj`) | `PEObjectFile` | `parse_pe_coff_object_file()` |

`metagoblin` recognizes a full PE file via its DOS stub magic bytes and returns `Object::PE`. Bare COFF object files have no DOS stub and are not recognized by `metagoblin::peek_bytes`, so `main.rs` falls back to the custom `is_pe_object_file_header` function before dispatch.

**Dispatch flow diagram:**

*Diagram: Dispatch path for PE and COFF files*

```mermaid
flowchart TD
    B["bytes read from file"]
    B --> C["metagoblin::peek_bytes()"]
    C -->|"Hint::Unknown(magic)"| D["is_pe_object_file_header(bytes)"]
    D -->|"true"| E["parse_pe_coff_object_file()\nmetagoblin::pe::Coff::parse()"]
    E --> F["PEObjectFile::new(coff, bytes, opt)"]
    F -->|"--search"| G["PEObjectFile::search()"]
    F -->|"default"| H["PEObjectFile::print()"]
    C -->|"Object::PE"| I["parse_pe_file()\nmetagoblin::pe::PE"]
    I --> J["PortableExecutable::new(pe, bytes, opt)"]
    J -->|"--search"| K["PortableExecutable::search()"]
    J -->|"default"| L["PortableExecutable::print()"]
    D -->|"false"| M["Err: Unknown magic"]
```

Sources: [src/main.rs:75-119](), [src/main.rs:184-191](), [src/format_pe.rs:888-924]()

---

## COFF Object File Detection

### `is_pe_object_file_header`

[src/format_pe.rs:888-924]()

This `pub(crate)` function determines whether raw bytes look like a bare COFF object file. It is called from `main.rs` only when `metagoblin::peek_bytes` returns `Hint::Unknown`, meaning the file has no DOS or ELF magic.

The detection logic:
1. Attempts to parse a `CoffHeader` from the start of the buffer using `CoffHeader::parse`.
2. Verifies the parse consumed exactly `SIZEOF_COFF_HEADER` bytes.
3. Verifies `size_of_optional_header == 0` (object files have no optional header).
4. Verifies `header.machine` is one of the known `COFF_MACHINE_*` constants.

If all three conditions hold, the file is treated as a COFF object. This check is deliberately conservative: all known machine type constants are enumerated in the `matches!` macro, and any unrecognized `machine` value causes the function to return `false`.

Sources: [src/format_pe.rs:888-924](), [src/main.rs:184-191]()

---

## Data Structures

### `PortableExecutable`

[src/format_pe.rs:56-60]()

```
pub struct PortableExecutable<'bytes> {
    pe: pe::PE<'bytes>,
    bytes: &'bytes [u8],
    args: Opt,
}
```

Wraps a `metagoblin::pe::PE` object, the raw file bytes, and the parsed CLI options `Opt`. The lifetime `'bytes` ties the struct to the underlying byte slice, which metagoblin's parser borrows from.

### `PEObjectFile`

[src/format_pe.rs:926-930]()

```
pub struct PEObjectFile<'bytes> {
    coff: pe::Coff<'bytes>,
    bytes: &'bytes [u8],
    args: Opt,
}
```

Analogous to `PortableExecutable` but wraps a `metagoblin::pe::Coff` object. Both structs expose identical `new`, `print`, and `search` method signatures.

*Diagram: Public API of the two structs*

```mermaid
classDiagram
    class PortableExecutable {
        +pe: pe_PE
        +bytes: bytes_slice
        +args: Opt
        +new(pe, bytes, args) PortableExecutable
        +print() Result
        +search(search_str) Result
    }
    class PEObjectFile {
        +coff: pe_Coff
        +bytes: bytes_slice
        +args: Opt
        +new(coff, bytes, args) PEObjectFile
        +print() Result
        +search(search_str) Result
    }
```

Sources: [src/format_pe.rs:56-60](), [src/format_pe.rs:926-930](), [src/format_pe.rs:597-600](), [src/format_pe.rs:932-935]()

---

## Characteristic Flag Tables

Three static arrays encode the human-readable names for PE/COFF bit-flag fields. They are all consumed by `print_flags`, a shared rendering helper.

### `print_flags`

[src/format_pe.rs:136-148]()

Iterates over a `descriptions: &[(&str, &str)]` slice, testing each bit position `1 << index` against `flags`. Each tuple is `(off_label, on_label)`: if the bit is clear, `off_label` is printed; if set, `on_label` is printed. Empty strings suppress output for that bit.

---

### `CHARACTERISTICS`

[src/format_pe.rs:150-167]()

A 16-entry array describing the `IMAGE_FILE_*` flags in the COFF file header's `characteristics` field. Each entry is `(label_when_bit_clear, label_when_bit_set)`.

| Bit | Clear | Set |
|---|---|---|
| 0 | `has-relocations` | `no-relocations` |
| 1 | `cannot-run` | `can-run` |
| 2 | `has-line-numbers` | `no-line-numbers` |
| 3 | `has-local-symbols` | `no-local-symbols` |
| 4 | _(silent)_ | `trim-working-set` |
| 5 | `only-addresses<2GiB` | `supports-addresses>=2GiB` |
| 7 | _(silent)_ | `little-endian` |
| 8 | _(silent)_ | `32-bits` |
| 9 | `has-debug-info` | `no-debug-info` |
| 10 | _(silent)_ | `run-from-swap-if-in-removable-media` |
| 11 | _(silent)_ | `run-from-swap-if-in-network` |
| 12 | _(silent)_ | `is-file-system` |
| 13 | _(silent)_ | `is-dynamic-link-library` |
| 14 | _(silent)_ | `only-uniprocessor` |
| 15 | _(silent)_ | `big-endian` |

Called via `print_characteristics` [src/format_pe.rs:169-171]().

---

### `DLL_CHARACTERISTICS`

[src/format_pe.rs:173-196]()

A 16-entry array describing the `dll_characteristics` field in the optional header's `windows_fields`. Bits 0–4 are all `(unknown)` and suppressed when clear.

Selected notable entries:

| Bit | Clear | Set |
|---|---|---|
| 5 | `do-not-use-high-entropy-64bit-virtual-address-space` | `supports-high-entropy-64bit-virtual-address-space` |
| 6 | `not-relocatable` | `relocatable` |
| 7 | `do-not-enforce-code-integrity` | `enforce-code-integrity` |
| 8 | `do-not-use-no-execute-memory` | `supports-no-execute-memory` |
| 10 | `has-structured-exception-handlers` | `no-structured-exception-handling` |
| 14 | `no-control-flow-guard` | `supports-control-flow-guard` |
| 15 | `no-terminal-server` | `supports-terminal-server` |

Called via `print_dll_characteristics` [src/format_pe.rs:198-200]().

---

### `SECTION_CHARACTERISTICS`

[src/format_pe.rs:202-235]()

A 32-entry array of label strings (one per bit), used only for the "set" case — there are no "clear" labels for sections. Alignment bits (the `IMAGE_SCN_ALIGN_MASK` nibble) are stripped before lookup by `section_characteristic_name` [src/format_pe.rs:237-251]().

Selected notable labels:

| Bit | Label |
|---|---|
| 5 | `code` |
| 6 | `initialized-data` |
| 7 | `uninitialized-data` |
| 12 | `comdat` |
| 24 | `extended-relocations` |
| 25 | `discardable` |
| 29 | `executable` |
| 30 | `readable` |
| 31 | `writeable` |

`section_alignment` [src/format_pe.rs:253-260]() extracts the alignment nibble separately from the mask and returns it as a `NonZeroUsize` power-of-two.

Sources: [src/format_pe.rs:150-260]()

---

## `DATA_DIRECTORY_KNOWN_NAME`

[src/format_pe.rs:262-278]()

A 15-entry static string array mapping data directory indices to their standard names. Index 4 has a special semantic: its `virtual_address` field is actually a file offset, not an RVA. This is handled explicitly in `print_data_directory`.

| Index | Name |
|---|---|
| 0 | Export table |
| 1 | Import table |
| 2 | Resource table |
| 3 | Exception table |
| 4 | Certificate table *(file offset, not RVA)* |
| 5 | Base relocation table |
| 6 | Debug data |
| 7 | Architecture |
| 8 | Global pointer value |
| 9 | Thread-local storage table |
| 10 | Load configuration table |
| 11 | Bound import table |
| 12 | Import address table |
| 13 | Delay-load import table |
| 14 | Common language runtime header |

Any index ≥ 15 falls back to the string `"(unknown)"`.

Sources: [src/format_pe.rs:262-278](), [src/format_pe.rs:280-338]()

---

## Helper Functions

### Name Resolution

| Function | Input | Output |
|---|---|---|
| `subsystem_name` | `Option<u16>` | `(&'static str, Color)` |
| `machine_name` | `u16` | `&'static str` |
| `pe_kind_name` | `Option<&OptionalHeader>` | `&'static str` |

`subsystem_name` [src/format_pe.rs:62-91]() maps the `IMAGE_SUBSYSTEM_*` constants defined at the top of the file to a display name and a `termcolor::Color`. A `None` subsystem (no optional header) is rendered as `"MS-DOS Application"`. `machine_name` [src/format_pe.rs:93-121]() maps `COFF_MACHINE_*` constants from `metagoblin::pe::header` to architecture strings.

### Section Helpers

- `section_characteristic_name` [src/format_pe.rs:237-251]() — masks out alignment bits and joins all set `SECTION_CHARACTERISTICS` labels with commas.
- `section_alignment` [src/format_pe.rs:253-260]() — extracts the alignment nibble and returns `1 << (nibble - 1)` as `NonZeroUsize`, or `None` if not set or `0xF`.

### Print Helpers

These are free functions that accept a `&mut Buffer`, a `&BufferWriter`, and a `color: bool` flag, following the same pattern as every other format module's internal helpers.

| Function | Output Table Columns |
|---|---|
| `print_data_directory` | Idx, Name, RVA, Offset, Size |
| `print_sections_summary` | Name, VirtualAddress, VirtualSize, RawDataPtr, RawDataSize, Align, Characteristics |
| `print_sections_relocations_summary` | Name, RelocationPtr, RelocationCount |
| `print_sections_line_numbers_summary` | Name, LineNumbersPtr, LineNumbersCount |
| `print_relocations` | VirtualAddress, SymbolTableIndex, Type |
| `print_exports` | Offset, RVA, Size, Name |
| `print_imports` | Offset, RVA, Size, Ordinal, Name |

`print_sections_summary` [src/format_pe.rs:340-391]() conditionally calls `print_sections_relocations_summary` and `print_sections_line_numbers_summary` only if the section data contains non-zero relocation or line-number pointers respectively.

`print_exports` [src/format_pe.rs:480-558]() also handles re-exported symbols: it groups `Reexport::DLLName` and `Reexport::DLLOrdinal` entries by library name using a `BTreeSet`, then emits a separate table per re-export library with an extra `ReexportIfDifferent` column.

`print_imports` [src/format_pe.rs:561-591]() iterates over the `libraries: &[&str]` slice and emits one table per DLL, filtering `imports` by `entry.dll == library`.

### `offset_to_rva`

[src/format_pe.rs:593-595]()

A simple arithmetic helper: given a file `offset`, a `base_offset` (start of the section's raw data in the file), and a `base_rva` (the section's virtual address), computes the RVA as `base_rva + (offset - base_offset)`. Used by both `PortableExecutable::search` and `PEObjectFile::search`.

Sources: [src/format_pe.rs:62-121](), [src/format_pe.rs:237-260](), [src/format_pe.rs:280-591](), [src/format_pe.rs:593-595]()

---

## `PortableExecutable::print`

[src/format_pe.rs:685-795]()

Emits the full PE file analysis in a fixed sequence of sections. Each section flushes its buffer to stdout before moving to the next.

*Diagram: Output sequence of `PortableExecutable::print`*

```mermaid
flowchart TD
    A["print() entry"]
    A --> B["ColorChoice from args.color / is_terminal()"]
    B --> C["Header line: pe_kind_name + subsystem_name + machine_name + entry RVA"]
    C --> D["pe-pointer, optional-header-size, headers-size, file-alignment, time-date-stamp"]
    D --> E["sections count + alignment"]
    E --> F["symbol-table pointer + entries-count"]
    F --> G{"optional_header present?"}
    G -->|"yes"| H["print_optional_header()\ncode/data base+size, image base+size, stack/heap, versions"]
    G -->|"no"| I["optional-header: absent"]
    H --> J["debug-guid if present"]
    I --> J
    J --> K["Characteristics: print_characteristics + print_dll_characteristics"]
    K --> L["print_sections_summary()"]
    L --> M["print_data_directory()"]
    M --> N["print_exports()"]
    N --> O["print_imports()"]
    O --> P["print_relocations()"]
    P --> Q["writer.print(fmt)"]
```

`print_optional_header` [src/format_pe.rs:610-683]() is a private associated method on `PortableExecutable`. It formats code base address, data base address, image version, OS version, subsystem version, linker version, image base, image size, stack/heap reserve and commit sizes — all as inline colored key-value pairs using `fmt_addrx`, `fmt_sz`, etc. from `format.rs`.

Sources: [src/format_pe.rs:597-795]()

---

## `PortableExecutable::search`

[src/format_pe.rs:797-885]()

Scans the raw byte slice for all occurrences of the search string using `scroll::Pread` with `StrCtx::Length`. For each matching file offset:

1. Prints the hex offset.
2. Iterates all data directory entries in `optional_header.data_directories`, resolving each entry's RVA to a file offset via `pe::utils::find_offset`. If the match offset falls within `[data_directory_offset, data_directory_offset + size)`, prints `├──<name>(<index>) ∈ <rva>`.
3. Iterates all `pe.sections`, checking if the match falls within `[pointer_to_raw_data, pointer_to_raw_data + size_of_raw_data)`. If so, prints `├──Section <name>(<index>) ∈ <rva>` using `offset_to_rva`.

The output is tree-structured with `├──` prefixes indicating which containing region each match belongs to.

Sources: [src/format_pe.rs:797-885]()

---

## `PEObjectFile::print`

[src/format_pe.rs:937-982]()

Emits a reduced set of sections compared to `PortableExecutable::print`, because a bare COFF object has no optional header, no imports, no exports, and no data directories:

1. Header line: `ObjectFile(PE/COFF) <machine>-<endianness>`
2. `time-date-stamp`
3. Symbol table pointer and count
4. `Characteristics:` block via `print_characteristics`
5. `print_sections_summary` for `coff.sections`
6. `print_relocations` for `coff.sections`

Sources: [src/format_pe.rs:937-982]()

---

## `PEObjectFile::search`

[src/format_pe.rs:984-1036]()

Identical search scan logic to `PortableExecutable::search`, but without the data directory correlation step. For each match, it only correlates against `coff.sections` using `pointer_to_raw_data` and `size_of_raw_data`.

Sources: [src/format_pe.rs:984-1036]()

---

## Module-Level Constant Summary

*Diagram: Constants and static tables and their consumers*

```mermaid
graph LR
    subgraph "Subsystem constants (IMAGE_SUBSYSTEM_*)"
        SS1["IMAGE_SUBSYSTEM_NATIVE = 1"]
        SS2["IMAGE_SUBSYSTEM_WINDOWS_GUI = 2"]
        SS3["IMAGE_SUBSYSTEM_WINDOWS_CUI = 3"]
        SS4["IMAGE_SUBSYSTEM_EFI_APPLICATION = 10"]
        SS5["IMAGE_SUBSYSTEM_XBOX = 14"]
    end
    subgraph "Magic constants"
        M1["IMAGE_NT_OPTIONAL_HDR32_MAGIC = 0x10b"]
        M2["IMAGE_NT_OPTIONAL_HDR64_MAGIC = 0x20b"]
        M3["IMAGE_ROM_OPTIONAL_HDR_MAGIC = 0x107"]
    end
    subgraph "Static flag tables"
        F1["CHARACTERISTICS[16]"]
        F2["DLL_CHARACTERISTICS[16]"]
        F3["SECTION_CHARACTERISTICS[32]"]
        F4["DATA_DIRECTORY_KNOWN_NAME[15]"]
    end

    SS1 & SS2 & SS3 & SS4 & SS5 --> SN["subsystem_name()"]
    M1 & M2 & M3 --> PKN["pe_kind_name()"]
    F1 --> PC["print_characteristics()"]
    F2 --> PDC["print_dll_characteristics()"]
    F3 --> SCN["section_characteristic_name()"]
    F4 --> PDD["print_data_directory()"]
    F4 --> PES["PortableExecutable::search()"]

    PC --> PE_print["PortableExecutable::print()"]
    PDC --> PE_print
    SCN --> PSS["print_sections_summary()"]
    PDD --> PE_print
    SN --> PE_print
    PKN --> PE_print
    PSS --> PE_print
    PSS --> POF_print["PEObjectFile::print()"]
    PC --> POF_print
```

Sources: [src/format_pe.rs:22-55](), [src/format_pe.rs:150-278](), [src/format_pe.rs:685-795](), [src/format_pe.rs:937-982]()

---

# Page: Archive Format Module

# Archive Format Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/archive.png](etc/archive.png)
- [src/format.rs](src/format.rs)
- [src/format_archive.rs](src/format_archive.rs)

</details>



This page covers `src/format_archive.rs`, which implements display logic for Unix archive (`.a`) files. It wraps a metagoblin-parsed archive object and renders two summary tables to stdout. For details on the shared cell and table helpers this module calls, see [Shared Formatting Utilities](#2.2). For the CLI flag reference including `--extract`, see [CLI Reference](#1.2).

---

## Overview

The Archive format module is the thinnest of all format modules in bingrep. It has no `search()` method and its `print()` implementation drives two distinct prettytable outputs:

1. **Member table** — one row per archive member, showing size, symbol count, and member name.
2. **Symbol table** — one row per exported symbol, showing the symbol name and its owning member.

The `--extract` flag is handled upstream in `main.rs` before `Archive::print` is called; `format_archive.rs` itself only implements printing.

---

## Struct Definition

[src/format_archive.rs:8-11]()

```
pub struct Archive<'archive> {
    archive: archive::Archive<'archive>,
    args: Opt,
}
```

| Field | Type | Description |
|-------|------|-------------|
| `archive` | `metagoblin::archive::Archive<'archive>` | Parsed archive, borrowed from the caller's byte buffer |
| `args` | `Opt` | CLI options, used to control color output and string formatting |

The lifetime `'archive` is tied to the byte slice backing the parsed archive; the struct cannot outlive it.

Sources: [src/format_archive.rs:8-11]()

---

## Constructor

[src/format_archive.rs:13-16]()

`Archive::new` is a plain constructor. It takes a `metagoblin::archive::Archive` and an `Opt` by value and returns an `Archive`.

No parsing happens here; the metagoblin object is already fully parsed when it arrives. Parsing and dispatch are handled in `main.rs` via `Object::parse()` and the `Object::Archive` arm.

Sources: [src/format_archive.rs:13-16]()

---

## `print()` Method

[src/format_archive.rs:18-43]()

`print()` is the only public behavior besides construction. It returns `Result<(), anyhow::Error>`.

**Structural diagram: `Archive::print` data flow**

```mermaid
flowchart TD
    A["Archive::print()"]
    B["new_table(Size, # Symbols, Name)"]
    C["new_table(Symbol, Owner)"]
    D["archive.summarize()"]
    E["iterate (membername, member, symbols)"]
    F["sz_cell(member.size())"]
    G["Cell::new(symbols.len())"]
    H["str_cell(membername) .style_spec('brFr')"]
    I["table.add_row(...)"]
    J["for symbol in symbols"]
    K["string_cell(args, symbol)"]
    L["str_cell(membername) .style_spec('brFr')"]
    M["symbol_table.add_row(...)"]
    N["print_table_to_stdout(&table, color)"]
    O["println!()"]
    P["print_table_to_stdout(&symbol_table, color)"]

    A --> B
    A --> C
    A --> D
    D --> E
    E --> F
    E --> G
    E --> H
    F & G & H --> I
    I --> B
    E --> J
    J --> K
    J --> L
    K & L --> M
    M --> C
    B --> N
    N --> O
    O --> P
```

Sources: [src/format_archive.rs:18-43]()

### Member Summary Table

[src/format_archive.rs:23](), [src/format_archive.rs:26-30]()

Columns:

| Column | Cell Factory | Style | Description |
|--------|-------------|-------|-------------|
| `Size` | `sz_cell(member.size())` | Green, hex, left-aligned | Member byte size in hex |
| `# Symbols` | `Cell::new(&format!("{}", symbols.len()))` | Plain | Count of exported symbols |
| `Name` | `str_cell(membername).style_spec("brFr")` | Bold, right-aligned, red | Archive member filename |

`member.size()` returns a `usize`; it is cast to `u64` via `u64::try_from()`, propagating an error if the conversion fails on unusual platforms.

### Symbol Table

[src/format_archive.rs:24](), [src/format_archive.rs:32-37]()

Columns:

| Column | Cell Factory | Description |
|--------|-------------|-------------|
| `Symbol` | `string_cell(args, symbol)` | Symbol name, with optional demangle and truncation |
| `Owner` | `str_cell(membername).style_spec("brFr")` | Archive member that owns the symbol |

`string_cell` (unlike `str_cell`) calls `truncate()` internally, which in turn calls `union_demangle()` when `args.demangle` is true. This means archive symbols obey `--demangle` and `--truncate` flags identically to symbols in ELF and Mach-O output.

Sources: [src/format_archive.rs:32-37](), [src/format.rs:88-95](), [src/format.rs:72-86]()

### Output Order

The two tables are printed sequentially, separated by a blank line:

```
print_table_to_stdout(&table, color)
println!()
print_table_to_stdout(&symbol_table, color)
```

[src/format_archive.rs:40-42]()

`print_table_to_stdout` checks whether stdout is a TTY (or whether `color` is forced) and selects between `table.print_term()` and `table.print()` accordingly.

Sources: [src/format_archive.rs:40-42](), [src/format.rs:302-311]()

---

## metagoblin `summarize()`

[src/format_archive.rs:25]()

The call `archive.summarize()` is the sole metagoblin API used by this module. It returns an iterator of tuples:

```
(membername: &str, member: &archive::Member, symbols: Vec<&str>)
```

| Value | Type | Description |
|-------|------|-------------|
| `membername` | `&str` | Filename of the archive member (e.g., `"foo.o"`) |
| `member` | `&archive::Member` | Metagoblin member metadata; provides `.size()` |
| `symbols` | `Vec<&str>` | All symbol names exported by this member |

`summarize()` correlates the archive's symbol index with its member table, doing the join work that would otherwise require separate calls to `archive.members()` and `archive.get_symbol_member_map()`.

Sources: [src/format_archive.rs:25]()

---

## `--extract` Flag

The `--extract <symbol>` flag is handled in `main.rs` before dispatching to `Archive::print`. When set, `main.rs` calls metagoblin's archive API directly to locate the member owning the requested symbol and writes its raw bytes to stdout. `format_archive.rs` has no code path for extraction; `Archive::print` is only called when `--extract` is absent.

This separation means the `Archive` struct is exclusively a display wrapper. The extract path bypasses the struct entirely.

Sources: [src/format_archive.rs:1-44]()

---

## Format Utilities Used

**Diagram: `Archive::print` → `format.rs` call sites**

```mermaid
graph LR
    print["Archive::print()"]

    subgraph format_rs["src/format.rs"]
        new_table["new_table(title: Row) → Table"]
        sz_cell["sz_cell(size: u64) → Cell"]
        str_cell["str_cell(s: &str) → Cell"]
        string_cell["string_cell(opt, s) → Cell"]
        print_table["print_table_to_stdout(table, color)"]
        truncate_fn["truncate(opt, string)"]
        union_demangle_fn["union_demangle(s)"]
    end

    print --> new_table
    print --> sz_cell
    print --> str_cell
    print --> string_cell
    print --> print_table

    string_cell --> truncate_fn
    truncate_fn --> union_demangle_fn
```

Sources: [src/format_archive.rs:5](), [src/format.rs:56-70](), [src/format.rs:88-103](), [src/format.rs:138-140](), [src/format.rs:302-311]()

| Function | Source | Behavior |
|----------|--------|----------|
| `new_table` | `format.rs:56` | Creates a `prettytable::Table` with dash separators, space borders, 1-char padding |
| `sz_cell` | `format.rs:138` | Formats `u64` as `{:#x}`, applies green foreground style |
| `str_cell` | `format.rs:97` | Yellow bold cell; no demangle or truncate |
| `string_cell` | `format.rs:88` | Yellow bold cell; applies `truncate()` which may demangle |
| `print_table_to_stdout` | `format.rs:302` | TTY-aware table printer; uses `term::stdout()` when colorized |

Sources: [src/format.rs:56-70](), [src/format.rs:88-103](), [src/format.rs:138-140](), [src/format.rs:302-311]()

---

## Capability Summary

| Capability | Supported | Notes |
|-----------|-----------|-------|
| `print()` | ✅ | Member table + symbol table |
| `search()` | ❌ | Not implemented |
| `extract()` | ✅ (via `main.rs`) | Handled before struct construction |
| `--demangle` | ✅ | Applied to symbol names via `string_cell` |
| `--truncate` | ✅ | Applied to symbol names via `string_cell` |
| `--color` | ✅ | Passed as `args.color` to `print_table_to_stdout` |

---

# Page: Meta and Hex Analysis

# Meta and Hex Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [etc/ranges.png](etc/ranges.png)
- [src/format.rs](src/format.rs)
- [src/format_meta.rs](src/format_meta.rs)
- [src/hex.rs](src/hex.rs)

</details>



This page documents `src/format_meta.rs`, the module responsible for two cross-format analysis modes: file-offset range visualization (`--ranges`) and color-coded hex dump (`--hex`). Unlike the other format modules (see [Format Modules](#3)), `Meta` does not produce a structured textual description of a binary's sections or symbols. Instead it operates on the raw byte buffer and a `metagoblin::Analysis` object to produce layout-level views that are independent of the specific binary format (ELF, Mach-O, PE, etc.).

For documentation of the shared cell/table/color helpers that `Meta` delegates to, see [Shared Formatting Utilities](#2.2). For how `main.rs` dispatches to `Meta` before the per-format parse, see [Binary Format Detection and Dispatch](#2.1).

---

## The `Meta` Struct

[src/format_meta.rs:17-21]()

```
pub struct Meta<'bytes> {
    analysis: metagoblin::Analysis,
    bytes: &'bytes [u8],
    args: Opt,
}
```

| Field | Type | Role |
|---|---|---|
| `analysis` | `metagoblin::Analysis` | Pre-computed file-range metadata from metagoblin |
| `bytes` | `&'bytes [u8]` | Raw file bytes, used for hex rendering |
| `args` | `Opt` | CLI flags (`--color`, `--truncate`, etc.) |

**Sources:** [src/format_meta.rs:17-21]()

---

## Construction: `Meta::new`

[src/format_meta.rs:24-31]()

`Meta::new` accepts the already-parsed `metagoblin::Object`, the raw byte slice, and the `Opt` struct. The only computation it performs is calling `metagoblin::Analysis::new(object)`, which populates the `analysis.franges` map — a collection of file-offset ranges annotated with semantic `Tag` values (e.g. `Code`, `ASCII`, `SymbolTable`).

**Sources:** [src/format_meta.rs:23-31]()

---

## Range Visualization: `print_ranges`

[src/format_meta.rs:32-81]()

`print_ranges` renders a prettytable where each row represents one annotated file region.

### Processing Pipeline

**Diagram: `print_ranges` Processing Pipeline**

```mermaid
flowchart TD
    A["self.analysis.franges.iter()"] --> B["collect into Vec of &(Range, RangeMetadata)"]
    B --> C["sort_by: descending range.len()"]
    C --> D["for each (range, data)"]
    D --> E{"data.tag == Tag::Zero?"}
    E -->|"yes"| F["skip row"]
    E -->|"no"| G{"size == 0?"}
    G -->|"yes"| F
    G -->|"no"| H["min_max_scale(range.min, 0, buffer_len)"]
    H --> I["min_max_scale(range.max, 0, buffer_len)"]
    I --> J["fill SCALE char array with - from scaled_min..scaled_max"]
    J --> K["place | at scaled_min and scaled_max-1"]
    K --> L["add Row to prettytable"]
    L --> M["print_table_to_stdout (force_colorize=true)"]
```

**Sources:** [src/format_meta.rs:32-81]()

### Scale Bar Construction

[src/format_meta.rs:9](), [src/format_meta.rs:11-15]()

`SCALE` is a 100-element `char` array initialized to spaces. For each range:

1. `min_max_scale` maps a raw byte offset into the 0–99 index space using linear interpolation:

   ```
   index = floor(100 * (n - min) / (max - min))
   ```

2. Characters in `SCALE[scaled_min..scaled_max]` are filled with `'-'`.
3. The boundary positions are replaced with `'|'`.

The resulting string becomes the visual bar column in the output table.

**Sources:** [src/format_meta.rs:9](), [src/format_meta.rs:11-15](), [src/format_meta.rs:54-66]()

### Output Table Columns

| Column | Content |
|---|---|
| `Name` | `data.name()` via `string_cell` (truncation/demangling applied) |
| `Tag` | `{:?}` debug formatting of `metagoblin::Tag` |
| `Range` | `{:#x}..{:#x}` hex start and end offsets |
| `Percent` | Scaled size as `N%` of total file |
| `Size` | Raw byte count of the range |
| *(spaces)* | 100-character visual bar (`|------|`) |

The spaces header is generated as an alternating `"010101..."` string so prettytable can compute column width correctly.

**Sources:** [src/format_meta.rs:36-40](), [src/format_meta.rs:67-77]()

---

## Hex Dump: `print_hex`

[src/format_meta.rs:83-119]()

`print_hex` renders the entire raw byte buffer with color annotations derived from the `franges` `Tag` values, using the `hexplay` crate.

### HexViewBuilder Configuration

[src/format_meta.rs:85-87]()

| Setting | Value |
|---|---|
| Row width | 16 bytes |
| Codepage | `CODEPAGE_ASCII` |

**Sources:** [src/format_meta.rs:85-87]()

### Tag-to-Color Mapping

[src/format_meta.rs:93-102]()

| `metagoblin::Tag` | `hexplay` color |
|---|---|
| `Tag::Code` | `red()` |
| `Tag::ASCII` | `yellow_bold()` |
| `Tag::SymbolTable` | `blue_bold()` |
| `Tag::Relocation` | `green()` |
| `Tag::Zero` | `white_bold()` |
| `Tag::Meta` | `magenta()` |
| `Tag::Unknown` | `black()` |
| *(any other)* | `white()` |

Each range is converted to a `usize` range and pushed into the `colors` vector with its corresponding color. The `HexViewBuilder::add_colors` method receives this vector.

**Sources:** [src/format_meta.rs:89-108]()

### `force_color` Behavior

[src/format_meta.rs:110-114]()

If `self.args.color` is `true`, the builder calls `.force_color().finish()` before printing. This bypasses `hexplay`'s TTY detection and forces ANSI color codes even when stdout is not a terminal (e.g. when piping output). Without this flag, `hexplay` defaults to its own terminal detection.

**Sources:** [src/format_meta.rs:110-114]()

---

## Module Dependency Map

**Diagram: `format_meta.rs` Imports and Calls**

```mermaid
graph TD
    fmeta["format_meta.rs\nMeta"]
    metagoblin["metagoblin\nObject · Analysis · Tag"]
    hexplay["hexplay\nHexViewBuilder · CODEPAGE_ASCII\nhexplay::color::*"]
    prettytable["prettytable\nRow · Cell · Table"]
    format_rs["format.rs\nnew_table · print_table_to_stdout\nstring_cell"]
    Opt["main.rs / Opt\n--color · --truncate"]

    fmeta -->|"Analysis::new(object)"| metagoblin
    fmeta -->|"HexViewBuilder::new(bytes)"| hexplay
    fmeta -->|"Row · Cell construction"| prettytable
    fmeta -->|"new_table · print_table_to_stdout · string_cell"| format_rs
    fmeta -->|"self.args.color"| Opt
```

**Sources:** [src/format_meta.rs:1-8]()

---

## Control Flow: `--ranges` vs `--hex` Dispatch

In `main.rs`, `Meta` is constructed before the per-format dispatch and its methods are called directly when the matching CLI flag is present. The two methods are independent; both can be called on the same `Meta` instance.

**Diagram: CLI Flag to `Meta` Method Dispatch**

```mermaid
flowchart LR
    main["main.rs run()"]
    peek["metagoblin::peek_bytes()"]
    meta_new["Meta::new(object, bytes, args)"]
    ranges_flag{"args.ranges"}
    hex_flag{"args.hex"}
    print_ranges["Meta::print_ranges()"]
    print_hex["Meta::print_hex()"]
    format_dispatch["per-format dispatch\n(Elf / Mach / PE / Archive)"]

    main --> peek
    peek --> meta_new
    meta_new --> ranges_flag
    ranges_flag -->|"true"| print_ranges
    meta_new --> hex_flag
    hex_flag -->|"true"| print_hex
    main --> format_dispatch
```

**Sources:** [src/format_meta.rs:17-119]()

---

## Helper Reference

| Symbol | Location | Purpose |
|---|---|---|
| `SCALE` | [src/format_meta.rs:9]() | 100-element space-filled `char` array used as a mutable template for the visual bar |
| `min_max_scale` | [src/format_meta.rs:11-15]() | Maps a `u64` offset into a 0–99 index via linear interpolation |
| `Meta::new` | [src/format_meta.rs:24-31]() | Constructs `Meta`, initializes `metagoblin::Analysis` |
| `Meta::print_ranges` | [src/format_meta.rs:32-81]() | Sorts `franges` and renders a prettytable with visual scale bars |
| `Meta::print_hex` | [src/format_meta.rs:83-119]() | Builds a color-annotated hex dump via `HexViewBuilder` |

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This page enumerates and describes every direct dependency declared in [Cargo.toml:16-30](), explains the role each crate plays in bingrep, and documents the `product` build profile. For details on how these crates are used in the format dispatch pipeline, see the Architecture page ([#2](#2)). For how `prettytable-rs`, `termcolor`, `rustc-demangle`, and `cpp_demangle` are used inside the shared formatting layer, see the Shared Formatting Utilities page ([#2.2](#2.2)).

---

## Direct Dependencies

The following table lists every dependency as declared in [Cargo.toml:16-30](), with the resolved version from [Cargo.lock](), active feature flags, and its role in bingrep.

| Crate | Declared Version | Resolved Version | Features | Role |
|---|---|---|---|---|
| `metagoblin` | `0.10` | `0.10.0` | _(default)_ | Binary format parsing: ELF, Mach-O, PE, Archive. Provides `Object`, `peek_bytes`, and `Analysis`. |
| `clap` | `4` | `4.5.54` | `derive`, `wrap_help` | CLI argument parsing via the `Opt` struct in `src/main.rs`. |
| `prettytable-rs` | `0.10` | `0.10.0` | _(default)_ | Tabular output used by all format modules via `src/format.rs`. |
| `termcolor` | `1` | `1.4.1` | _(default)_ | Colored terminal buffer output used in `src/format.rs` and `src/format_meta.rs`. |
| `hexplay` | `0.3` | `0.3.0` | _(default)_ | Color-coded hex dump rendering used in `src/format_meta.rs`. |
| `rustc-demangle` | `0.1` | `0.1.26` | _(default)_ | First-pass symbol demangling for Rust symbols in `src/format.rs`. |
| `cpp_demangle` | `0.5` | `0.5.1` | _(default)_ | Second-pass symbol demangling for C++ symbols in `src/format.rs`. |
| `scroll` | `0.12` | `0.12.0` | _(default)_ | Low-level byte reading primitives. Used by `metagoblin` (via `goblin`) and available directly for binary slicing. |
| `anyhow` | `1` | `1.0.100` | _(default)_ | `Result`/`Error` propagation used in `src/main.rs`. |
| `env_logger` | `0.11` | `0.11.8` | `color` | Initializes the logging backend (`env_logger::init()`) in `src/main.rs`. |
| `term` | `0.7` | `0.7.0` | _(default)_ | Terminal attribute control; pulled in transitively by `prettytable-rs` and also declared directly to ensure a consistent version. |

Sources: [Cargo.toml:16-30](), [Cargo.lock:84-96]()

---

## Dependency-to-Module Mapping

The following diagram maps each external crate to the source file(s) that directly import or invoke it.

**Diagram: Crate-to-Source-File Usage Map**

```mermaid
graph TD
    subgraph "src/"
        main["main.rs"]
        format["format.rs"]
        format_elf["format_elf.rs"]
        format_mach["format_mach.rs"]
        format_pe["format_pe.rs"]
        format_archive["format_archive.rs"]
        format_meta["format_meta.rs"]
    end

    subgraph "External Crates"
        metagoblin["metagoblin"]
        clap["clap"]
        prettytable["prettytable-rs"]
        termcolor["termcolor"]
        hexplay["hexplay"]
        rustc_demangle["rustc-demangle"]
        cpp_demangle["cpp_demangle"]
        scroll["scroll"]
        anyhow["anyhow"]
        env_logger["env_logger"]
        term["term"]
    end

    main --> clap
    main --> metagoblin
    main --> anyhow
    main --> env_logger

    format --> prettytable
    format --> termcolor
    format --> rustc_demangle
    format --> cpp_demangle
    format --> term

    format_elf --> metagoblin
    format_mach --> metagoblin
    format_pe --> metagoblin
    format_archive --> metagoblin

    format_meta --> metagoblin
    format_meta --> hexplay
    format_meta --> termcolor

    format_elf --> format
    format_mach --> format
    format_pe --> format
    format_archive --> format
    format_meta --> format

    format_pe --> scroll
```

Sources: [Cargo.toml:16-30](), [Cargo.lock:84-96]()

---

## Individual Crate Details

### `metagoblin`

Declared at [Cargo.toml:28-30]() as a separate `[dependencies.metagoblin]` block (no inline features). Resolves to version `0.10.0` via [Cargo.lock:388-395]().

`metagoblin` wraps `goblin` (which resolves to `0.8.2`) and adds a higher-level `Analysis` struct used by `format_meta::Meta`. Key APIs used by bingrep:

| Symbol | Used In | Purpose |
|---|---|---|
| `metagoblin::Object` | `src/main.rs` | Parsed binary container (ELF, Mach, PE, Archive variants) |
| `metagoblin::peek_bytes` | `src/main.rs` | Sniffs first bytes to determine format hint |
| `metagoblin::Analysis` | `src/format_meta.rs` | Provides file range and section metadata |
| `goblin::elf::Elf` | `src/format_elf.rs` | Inner ELF structure |
| `goblin::mach::Mach` | `src/format_mach.rs` | Inner Mach-O structure |
| `goblin::pe::PE` | `src/format_pe.rs` | Inner PE structure |
| `goblin::archive::Archive` | `src/format_archive.rs` | Inner archive structure |

Sources: [Cargo.lock:388-395](), [Cargo.lock:259-267]()

---

### `clap`

Version `4` with features `derive` and `wrap_help` [Cargo.toml:25]().

- `derive` — enables `#[derive(Parser)]` on the `Opt` struct in `src/main.rs`, which generates argument parsing from struct field annotations.
- `wrap_help` — enables automatic word-wrapping of `--help` output to terminal width.

Sources: [Cargo.toml:25](), [Cargo.lock:112-118]()

---

### `prettytable-rs`

Version `0.10` [Cargo.toml:22](). Used in `src/format.rs` through helpers like `new_table`, `flush`, and `print_table_to_stdout`. Every format module builds tables using cell factory functions (`addr_cell`, `sz_cell`, `bool_cell`, etc.) that return `prettytable::Cell` values.

`prettytable-rs` itself depends on `term` for terminal attribute handling, which is why `term` is also declared as a direct dependency to pin its version.

Sources: [Cargo.toml:22](), [Cargo.lock:425-436]()

---

### `termcolor`

Version `1` [Cargo.toml:18](). Provides `BufferWriter`, `Buffer`, and `ColorSpec` types. Used in `src/format.rs` to write color-annotated strings to stdout, and in `src/format_meta.rs` to apply `Tag`-to-color mappings during hex dump rendering.

Sources: [Cargo.toml:18](), [Cargo.lock:596-602]()

---

### `hexplay`

Version `0.3` [Cargo.toml:17](). Provides `HexViewBuilder`, which is used in `src/format_meta.rs` (`Meta::print_hex`) to render a color-coded hex dump of binary content. `hexplay` itself depends on `termcolor` for color output.

Sources: [Cargo.toml:17](), [Cargo.lock:292-298]()

---

### `rustc-demangle` and `cpp_demangle`

Versions `0.1` and `0.5` respectively [Cargo.toml:19-20](). Both are used exclusively in `src/format.rs` inside the `union_demangle` function, which implements a three-stage fallback chain:

1. Try `rustc_demangle::try_demangle` (Rust mangling scheme).
2. Fall back to `cpp_demangle::Symbol::new` (Itanium C++ ABI mangling).
3. Return the raw symbol string unchanged.

This chain is then called from `truncate` and `fmt_string`, which are used across all format modules whenever a symbol name is rendered.

Sources: [Cargo.toml:19-20](), [Cargo.lock:496-500](), [Cargo.lock:158-164]()

---

### `scroll`

Version `0.12` [Cargo.toml:21](). Provides endian-aware byte reading traits (`Pread`, `LE`, `BE`). It is shared between bingrep and its transitive dependency `goblin` (which also uses `scroll 0.12.0`). Direct usage in bingrep is found in `src/format_pe.rs` for reading COFF object file header bytes when detecting PE object files.

Sources: [Cargo.toml:21](), [Cargo.lock:528-534](), [Cargo.lock:259-267]()

---

### `anyhow`

Version `1` [Cargo.toml:24](). Used in `src/main.rs` to define the `run()` function return type as `anyhow::Result<()>` and to propagate errors across the format dispatch boundary without defining custom error types.

Sources: [Cargo.toml:24](), [Cargo.lock:64-68]()

---

### `env_logger`

Version `0.11` with feature `color` [Cargo.toml:23](). Initialized once at the start of `main()` via `env_logger::init()`. The `color` feature enables ANSI color in log output. Log level is controlled at runtime with the `RUST_LOG` environment variable.

Sources: [Cargo.toml:23](), [Cargo.lock:225-235]()

---

### `term`

Version `0.7` [Cargo.toml:26](). Provides cross-platform terminal attribute manipulation (bold, underline, colors). Declared directly to pin the version used by `prettytable-rs`, which also depends on it.

Sources: [Cargo.toml:26](), [Cargo.lock:584-593]()

---

## Transitive Dependency Overview

The diagram below shows the notable transitive dependency chains rooted at bingrep's direct dependencies.

**Diagram: Notable Transitive Dependency Chains**

```mermaid
graph LR
    bingrep["bingrep"]

    bingrep --> metagoblin["metagoblin 0.10"]
    bingrep --> clap["clap 4"]
    bingrep --> prettytable["prettytable-rs 0.10"]
    bingrep --> termcolor["termcolor 1"]
    bingrep --> hexplay["hexplay 0.3"]
    bingrep --> scroll["scroll 0.12"]
    bingrep --> env_logger["env_logger 0.11"]

    metagoblin --> goblin["goblin 0.8"]
    goblin --> scroll
    goblin --> plain["plain 0.2"]
    goblin --> log["log 0.4"]

    prettytable --> term["term 0.7"]
    prettytable --> encode_unicode["encode_unicode 1.0"]
    prettytable --> is_terminal["is-terminal 0.4"]

    hexplay --> termcolor

    clap --> clap_builder["clap_builder 4"]
    clap --> clap_derive["clap_derive 4"]
    clap_builder --> anstream["anstream 0.6"]
    clap_builder --> terminal_size["terminal_size 0.4"]

    env_logger --> env_filter["env_filter 0.1"]
    env_logger --> anstream
```

Sources: [Cargo.lock:82-96](), [Cargo.lock:259-267](), [Cargo.lock:292-298](), [Cargo.lock:425-436]()

---

## The `product` Build Profile

[Cargo.toml:34-38]() defines a custom `product` profile intended for packagers and distribution builds:

```toml
[profile.product]
inherits = "release"
opt-level = 3
lto = true
codegen-units = 1
```

| Setting | Value | Effect |
|---|---|---|
| `inherits` | `release` | Starts from the standard `release` profile defaults. |
| `opt-level` | `3` | Maximum LLVM optimization level (same as `release` default, made explicit). |
| `lto` | `true` | Enables full link-time optimization across all crates in the dependency graph. Reduces binary size and enables cross-crate inlining. |
| `codegen-units` | `1` | Restricts to a single code generation unit, allowing maximum inlining opportunities at the cost of longer compile times. |

To build using this profile:

```
cargo build --profile product
```

The resulting binary is placed in `target/product/bingrep`. The standard `--release` profile remains available for faster distribution builds where LTO compile time is a concern.

Sources: [Cargo.toml:34-38]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [src/hex.rs](src/hex.rs)

</details>



This page covers the local build workflow, CI pipeline, and build matrix for `bingrep`. It focuses on toolchain requirements, build commands, and the automated checks run on every push. For information about runtime dependencies and their roles in the codebase, see the Dependencies page ([4](#4)). For information about the project's overall structure, see the Architecture page ([2](#2)).

---

## Prerequisites

`bingrep` is a standard Cargo binary crate. You need:

- **Rust toolchain** at or above the MSRV (Minimum Supported Rust Version)
- **Cargo** (installed with the Rust toolchain via `rustup`)

The MSRV is declared in [`Cargo.toml:6`]() as `rust-version = "1.74.0"`. Any toolchain at 1.74.0 or newer is supported.

---

## Local Build

### Standard Debug Build

```sh
cargo build
```

Produces a debug binary at `target/debug/bingrep`.

### Release Build

```sh
cargo build --release
```

Produces an optimized binary at `target/release/bingrep`.

### Product Build (Packagers)

The `product` profile is defined in [`Cargo.toml:34-38`]() and is intended for distribution packaging. It inherits from `release` and adds maximum optimization settings:

| Setting | Value |
|---|---|
| `inherits` | `release` |
| `opt-level` | `3` |
| `lto` | `true` (link-time optimization) |
| `codegen-units` | `1` |

To use it:

```sh
cargo build --profile product
```

Output is placed at `target/product/bingrep`.

### Build All Targets

To compile all targets (including any tests or examples):

```sh
cargo build --all-targets
```

This is the same command run in CI on every matrix runner.

Sources: [`Cargo.toml:34-38`](), [`.github/workflows/main.yml:57-58`]()

---

## Code Formatting

`bingrep` enforces formatting via `rustfmt`. Before submitting a change, verify formatting locally:

```sh
rustup component add rustfmt
cargo fmt -- --check
```

`cargo fmt -- --check` exits non-zero if any file would be reformatted. To apply formatting in-place, run `cargo fmt` without `--check`.

This gate runs in CI only on the `ubuntu-latest` / `stable` runner ([`.github/workflows/main.yml:51-56`]()).

Sources: [`.github/workflows/main.yml:51-56`]()

---

## CI Pipeline

CI is configured in [`.github/workflows/main.yml`](). It triggers on:

- Every `push` to any branch
- Every `pull_request` targeting the `master` branch

[`.github/workflows/main.yml:1-6`]()

### Build Matrix

The `test` job runs across six configurations:

| Matrix ID | OS | Rust Toolchain |
|---|---|---|
| `MSRV` | `ubuntu-latest` | `1.74.0` |
| `stable` | `ubuntu-latest` | `stable` |
| `nightly` | `ubuntu-latest` | `nightly` |
| `macos` | `macos-latest` | `stable` |
| `win32` | `windows-latest` | `stable-i686-msvc` |
| `win64` | `windows-latest` | `stable-x86_64-msvc` |

[`.github/workflows/main.yml:13-33`]()

### Step Sequence per Runner

**CI Step Flow**

```mermaid
flowchart TD
    push["push or pull_request"] --> matrix["strategy.matrix\n6 configurations"]
    matrix --> checkout["actions/checkout@master"]
    checkout --> cache["actions/cache@v4\npath: ~/.cargo\nkey: OS + hash(Cargo.toml)"]
    cache --> install["rustup install\n--profile=minimal --default-toolchain=none\nrustup override set matrix.rust"]
    install --> fmt_gate{"runner.os == Linux\nAND matrix.rust == stable?"}
    fmt_gate -->|"yes"| fmt["rustup component add rustfmt\ncargo fmt -- --check"]
    fmt_gate -->|"no"| build
    fmt --> build["cargo build --verbose"]
    build --> all_targets["cargo build --all-targets"]
```

Sources: [`.github/workflows/main.yml:36-58`]()

### Cargo Cache Strategy

Each runner caches `~/.cargo` (the registry, git sources, and downloaded crates). The cache key is:

```
${{ runner.os }}-cargo-home-${{ hashFiles('**/Cargo.toml') }}
```

A restore key of `${{ runner.os }}-cargo-home` is used as a fallback if no exact match exists. This means a `Cargo.toml` change will produce a fresh cache entry while still falling back to the prior OS-specific cache.

The build output directory is not cached — only the downloaded source and registry are.

[`.github/workflows/main.yml:38-43`]()

---

## Workflow and File Relationships

The following diagram maps CI workflow steps to the repository files and toolchain commands they exercise:

**CI Workflow to Codebase File Mapping**

```mermaid
graph LR
    subgraph "main.yml (CI)"
        step_cache["actions/cache@v4\n~/.cargo"]
        step_rustup["rustup override set"]
        step_fmt["cargo fmt --check\nLinux stable only"]
        step_build["cargo build --verbose"]
        step_all["cargo build --all-targets"]
    end

    subgraph "Repository Files"
        cargo_toml["Cargo.toml\nrust-version = 1.74.0\nprofile.product\ndependencies"]
        cargo_lock["Cargo.lock\nreproducible dependency tree"]
        src["src/**/*.rs\nall source files"]
    end

    step_cache -->|"keyed on hash"| cargo_toml
    step_rustup -->|"reads"| cargo_toml
    step_fmt -->|"checks all"| src
    step_build -->|"compiles using"| cargo_toml
    step_build -->|"compiles using"| cargo_lock
    step_build -->|"compiles"| src
    step_all -->|"compiles"| src
```

Sources: [`.github/workflows/main.yml`](), [`Cargo.toml`]()

---

## Package Metadata Summary

Key fields from [`Cargo.toml:1-13`]() relevant to contributors:

| Field | Value |
|---|---|
| `name` | `bingrep` |
| `version` | `0.12.1` |
| `edition` | `2021` |
| `rust-version` (MSRV) | `1.74.0` |
| `license` | `MIT` |
| `repository` | `https://github.com/m4b/bingrep` |

The `include` field ([`Cargo.toml:14`]()) restricts what is published to crates.io:

```
src/**/*  Cargo.toml  Cargo.lock  LICENSE  README.md  etc/*
```

Sources: [`Cargo.toml:1-14`]()