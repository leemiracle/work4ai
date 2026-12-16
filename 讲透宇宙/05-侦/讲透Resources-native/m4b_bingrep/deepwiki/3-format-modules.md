<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/bingrep · page 3 Format Modules · fetched 2026-11-16 -->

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

