<!-- source: DeepWiki mcp.deepwiki.com · repo theopolis/uefi-firmware-parser · page 6 Tools and Scripts · fetched 2026-11-16 -->

# Tools and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/uefi-firmware-parser](bin/uefi-firmware-parser)
- [scripts/fv_parser.py](scripts/fv_parser.py)

</details>



## Purpose and Scope
The `uefi-firmware-parser` package provides a command-line interface and specialized helper scripts designed to ingest, parse, inspect, modify, and generate UEFI-related firmware images. These tools act as the primary operational layer above the core object model and parsing pipeline. 

This is a parent page providing a high-level overview of the tooling ecosystem. For detailed technical information, refer to the child pages:
- [uefi-firmware-parser CLI](#6.1)
- [Injection and GUID Tooling](#6.2)
- [FDF Generation](#6.3)

---

## 6.1 uefi-firmware-parser CLI
The core user-facing command-line utility is implemented via `bin/uefi-firmware-parser` and `scripts/fv_parser.py` [bin/uefi-firmware-parser:1-202](). It accepts multiple input files [bin/uefi-firmware-parser:130-131]() and exposes configuration flags for verbose logging [bin/uefi-firmware-parser:127-128](), colorized output control [bin/uefi-firmware-parser:101-105](), and JSON serialization [bin/uefi-firmware-parser:122-123]().

Execution branches based on command-line switches to support standard detection via `AutoParser` [bin/uefi-firmware-parser:182](), dependency expression bytecode parsing via `parse_depex` [bin/uefi-firmware-parser:161-171](), heuristic volume discovery via `brute_search_volumes` [bin/uefi-firmware-parser:178-180](), and exhaustive object scanning via `superbrute_search` [bin/uefi-firmware-parser:173-176]().

For detailed information on command-line flags (`--brute`, `--superbrute`, `--depex`, `-e`, `-O`, `-g`, `--test`, `-o JSON`) and output formatting rules, see [uefi-firmware-parser CLI](#6.1).

Sources: `bin/uefi-firmware-parser:1-203`, `scripts/fv_parser.py:1-193`

---

## 6.2 Injection and GUID Tooling
In addition to analysis, the repository contains helper scripts aimed at binary modification and reverse-engineering integration. `scripts/fv_injector.py` provides workflows for injecting and replacing GUID-identified files within existing firmware volumes. Concurrently, `scripts/uefi_guids.py` parses vendor and generic GUID repositories to generate dictionary structures consumable by IDA Pro and other reverse-engineering environments via IDAPython.

For the complete implementation details on GUID replacement routines and IDA dictionary generation, see [Injection and GUID Tooling](#6.2).

---

## 6.3 FDF Generation
The generation subsystem, located in `uefi_firmware/generator`, bridges parsed Python object models back into plaintext definitions. During firmware volume inspection, users can specify the generation flag to output EDK2 `GenFds`-compatible Flash Description Files (`.fdf`) [bin/uefi-firmware-parser:76-82](). 

The module relies on structured generators (`FirmwareVolumeGenerator`, `FirmwareFileGenerator`, and `SectionGenerator`) to translate hierarchical object trees into valid build targets.

For detailed information on the generator classes and output formatting rules, see [FDF Generation](#6.3).

Sources: `bin/uefi-firmware-parser:76-82`, `scripts/fv_parser.py:76-82`

---

## Tooling and Script Architecture

```mermaid
graph TD
    CLI["bin/uefi-firmware-parser"] -->|Invokes| Parser["scripts/fv_parser.py"]
    Parser -->|AutoParser| Core["uefi_firmware.uefi"]
    Parser -->|Generate FDF| Gen["uefi_firmware.generator.uefi"]
    Gen -->|Uses| FVG["FirmwareVolumeGenerator"]
    Gen -->|Uses| FFG["FirmwareFileGenerator"]
    Gen -->|Uses| SG["SectionGenerator"]
    Injector["scripts/fv_injector.py"] -->|Modifies| Core
    Guids["scripts/uefi_guids.py"] -->|Generates IDA Dictionaries| Output["IDAPython Output"]

    subgraph "CLI Entrypoint"
        CLI
        Parser
    end

    subgraph "Generator Subsystem"
        Gen
        FVG
        FFG
        SG
    end
```
*Figure 1: High-level architectural relationships between CLI entrypoints, parsing backends, and generators.*

Sources: `bin/uefi-firmware-parser:1-203`, `scripts/fv_parser.py:1-193`

---

