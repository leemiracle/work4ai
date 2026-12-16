<!-- source: DeepWiki mcp.deepwiki.com · repo ATRAPSLLC/dotscope · page 8 CLI and Tooling · fetched 2026-11-16 -->

# CLI and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope-cli/src/output.rs](dotscope-cli/src/output.rs)

</details>



## Purpose and Scope

The CLI and tooling layer of `dotscope` centers around `dotscope-cli`, a command-line interface application designed to inspect, analyze, disassemble, validate, and deobfuscate .NET PE assemblies. It acts as the primary user-facing tool for interacting with the core parsing, analysis, and deobfuscation engines. 

This page serves as a high-level overview of the CLI command structure and the underlying formatting infrastructure. For granular details, refer to the following child pages:
- For command arguments, subcommands, and execution flows, see [dotscope-cli Commands](#8.1).
- For terminal rendering, tabular layouts, and entity formatting rules, see [Formatting and Display Layer](#8.2).

```mermaid
graph TD
    User["UserCommandInput"] --> CLI["dotscope-cli Entrypoint"]
    CLI --> OutputLayer["dotscope-cli/src/output.rs"]
    OutputLayer --> TabWriter["TabWriter"]
    OutputLayer --> FormatHex["format_hex_dump"]

    subgraph "CLI Layer"
    CLI
    OutputLayer
    TabWriter
    FormatHex
    end
```
Sources: [dotscope-cli/src/output.rs:7-128]()

---

## 8.1. dotscope-cli Commands

The `dotscope-cli` crate exposes a comprehensive suite of subcommands for querying assembly metadata and executing heavy analysis passes. These include basic inspection commands (`info`, `tables`, `heaps`, `types`, `methods`, `imports/exports`), deep analysis commands (`disasm`, `cfg`, `ssa`, `callgraph`), and transformation pipelines (`validate`, `detect`, `deobfuscate`). 

Command outputs support dual formats: human-readable terminal output and structured JSON payloads enabled via global configuration flags [dotscope-cli/src/output.rs:7-19](). For details on individual command flags, error handling, and invocation patterns, see [dotscope-cli Commands](#8.1).

```mermaid
graph TD
    CLI_Main["dotscope-cli Main"] --> InspectionCmds["Inspection Commands (info, tables, types)"]
    CLI_Main --> AnalysisCmds["Analysis Commands (disasm, cfg, ssa)"]
    CLI_Main --> DeobfCmds["Transformation Commands (detect, deobfuscate)"]
    InspectionCmds --> OutputHandler["print_output (dotscope-cli/src/output.rs)"]
    AnalysisCmds --> OutputHandler
    DeobfCmds --> OutputHandler
```
Sources: [dotscope-cli/src/output.rs:7-19]()

---

## 8.2. Formatting and Display Layer

To present complex .NET constructs clearly in the terminal, `dotscope-cli` utilizes a dedicated formatting and display module. This layer handles token rendering, type signatures, method bodies, attributes, exception clauses, and raw binary views.

Tabular data is formatted dynamically using `comfy-table` wrappers implemented by `TabWriter` [dotscope-cli/src/output.rs:64-128](), ensuring column alignment and clean terminal presentation without unnecessary borders. Binary structures can similarly be inspected using hex dump utilities like `format_hex_dump` [dotscope-cli/src/output.rs:29-58](). For complete details on how tokens, signatures, and types are styled, see [Formatting and Display Layer](#8.2).

```mermaid
graph TD
    DataModel["DotNet Entity Model"] --> DisplayLayer["Formatting Layer"]
    DisplayLayer --> TabWriterStruct["TabWriter (dotscope-cli/src/output.rs)"]
    DisplayLayer --> HexDump["format_hex_dump (dotscope-cli/src/output.rs)"]
    TabWriterStruct --> Stdout["Terminal Output"]
    HexDump --> Stdout
```
Sources: [dotscope-cli/src/output.rs:29-128]()

---

