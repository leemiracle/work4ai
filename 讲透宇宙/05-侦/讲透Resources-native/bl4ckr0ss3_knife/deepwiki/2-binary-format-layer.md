<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · page 2 Binary Format Layer · fetched 2026-11-16 -->

# Binary Format Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/formats/mod.rs](src/formats/mod.rs)
- [src/model.rs](src/model.rs)

</details>



This page provides a high-level overview of how `knife` parses raw binary files into a neutral `Binary` model, which is then used by the analysis engine. It covers the initial detection of file formats, the parsing process, and the subsequent extraction of format-agnostic information. Detailed explanations for specific file formats and symbol handling are delegated to child pages.

## Parsing Raw Files into the Neutral Binary Model

The `knife` tool begins its analysis by taking a raw byte array of a binary file and identifying its format. This is handled by the `detect` function in `src/formats/mod.rs` [src/formats/mod.rs:18-25](), which uses the `goblin` crate to determine if the file is a PE, ELF, Mach-O, or Archive format. Once detected, the `analyze` function [src/formats/mod.rs:28-39]() orchestrates the parsing process, converting the format-specific structures into `knife`'s internal, format-neutral `Binary` model [src/model.rs:175-208]().

A crucial aspect of this process is robustness against malformed or hostile input. The `catch_parse` function [src/formats/mod.rs:41-55]() wraps the `goblin` parsing calls in a `catch_unwind` block to prevent panics from crashing the entire `knife` process. This ensures that even severely corrupted binaries can be handled gracefully, returning an error instead of terminating the application.

The `Binary` model [src/model.rs:175-208]() is a central data structure that encapsulates all relevant information about a binary, regardless of its original format. This includes basic metadata like file path, size, format, and architecture, as well as more detailed information such as sections [src/model.rs:63-88](), imports [src/model.rs:90-101](), exports, and symbols [src/model.rs:117-123](). It also calculates the overall entropy of the binary and detects any appended overlays [src/formats/mod.rs:67-95](), which can be indicative of packers or bundled payloads.

```mermaid
graph TD
    A["Raw Binary File (bytes)"] --> B{{"src/formats::detect()"}};
    B --> C{"goblin::Object::parse()"};
    C -- "Ok(Object::PE)" --> D["src/formats::pe::build()"];
    C -- "Ok(Object::Elf)" --> E["src/formats::elf::build()"];
    C -- "Ok(Object::Mach)" --> F["src/formats::macho::build()"];
    C -- "Ok(Object::Archive)" --> G["src/formats::list_archive()"];
    C -- "Err / Other" --> H["Error: Malformed / Unrecognized"];

    D --> I["src/model::Binary"];
    E --> I;
    F --> I;
    G --> J["Vec<(String, u64)>"];

    I --> K["src/formats::detect_overlay()"];
    K --> L["src/analysis::entropy::entropy()"];
    L --> I;

    subgraph "Error Handling"
        C -- "Panic" --> M["src/formats::catch_parse()"];
        M --> H;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#fcc,stroke:#333,stroke-width:2px
```
Title: Binary Format Parsing Flow
Sources:
- [src/formats/mod.rs:1-121]()
- [src/model.rs:1-208]()

## Format-Specific Parsers

The `knife` codebase includes dedicated modules for parsing the specifics of each supported binary format: PE (Portable Executable), ELF (Executable and Linkable Format), and Mach-O. These modules are responsible for extracting format-specific headers, sections, imports, exports, and other metadata, and then mapping this information to the generic `Binary` model.

For details on how PE, ELF, and Mach-O files are parsed, including header structures, import/export tables, and load commands, see [PE, ELF and Mach-O Parsers](#2.1). This child page will also cover the use of fixture-based synthetic binaries for testing and development.

Sources:
- [src/formats/mod.rs:4-10]()
- [src/formats/mod.rs:58-61]()

## Symbols and Demangling

Beyond the structural parsing of binary formats, `knife` also focuses on extracting and resolving symbolic information. This includes identifying functions, exports, and imports, and handling the complexities of symbol demangling for languages like C++ and Rust. The `Binary` model includes a `symbols` field [src/model.rs:192-192]() which stores `Symbol` structs [src/model.rs:117-123](), each containing an address, name, and kind (`Func`, `Export`, `Import`, `Thunk`) [src/model.rs:104-114]().

For a deep dive into how `knife` handles PDB symbol loading, symbol name resolution, C++/MSVC/Rust demangling, and the resolution of thunks and PLT entries, see [Symbols, PDB and Demangling](#2.2).

Sources:
- [src/model.rs:104-123]()
- [src/formats/mod.rs:9]()

## Hardening Facts

The `Binary` model also collects `HardeningFacts` [src/model.rs:142-172]() which are raw, format-specific indicators related to security mitigations. These facts are gathered directly from the binary's headers and metadata, such as DLL characteristics and load configuration for PE files, or `PT_GNU_STACK` and `GNU_RELRO` for ELF files. This approach ensures that the format modules only report what is explicitly stated in the binary, leaving the interpretation and assessment of exploitability to the `analysis::hardening` module.

```mermaid
graph TD
    A["Raw Binary File"] --> B{"src/formats::analyze()"};
    B --> C["src/model::Binary"];

    subgraph "Format-Specific Parsing"
        C1["PE Parser (src/formats/pe.rs)"] --> C;
        C2["ELF Parser (src/formats/elf.rs)"] --> C;
        C3["Mach-O Parser (src/formats/macho.rs)"] --> C;
    end

    subgraph "Data Extraction"
        C --> D["Sections (src/model::Section)"];
        C --> E["Imports (src/model::ImportedLib)"];
        C --> F["Exports (Vec<String>)"];
        C --> G["Symbols (src/model::Symbol)"];
        C --> H["HardeningFacts (src/model::HardeningFacts)"];
        C --> I["Func Hints (Vec<u64>)"];
        C --> J["Overlay Detection"];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
```
Title: Binary Model Population
Sources:
- [src/model.rs:1-208]()
- [src/formats/mod.rs:28-39]()

---

