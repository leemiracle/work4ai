<!-- source: DeepWiki mcp.deepwiki.com · repo ald3ns/copy-as-yara · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [plugin.json](plugin.json)

</details>



The "Copy as YARA" plugin for Binary Ninja allows users to extract selected disassembly and format it into YARA rule patterns. This facilitates the creation of YARA rules directly from reverse engineering workflows, offering options for plain byte sequences, wildcarded patterns, compact formats, and complete YARA rule structures.

The plugin operates through a pipeline:
1.  **Selection**: The user selects a range of instructions in Binary Ninja.
2.  **Instruction Extraction**: The plugin extracts the raw instruction bytes and metadata for the selected range.
3.  **Wildcarding (Optional)**: Based on user choice, specific parts of instructions (like addresses in calls or branches) are replaced with YARA wildcards (`??`).
4.  **Formatting**: The processed instructions are formatted into one of several YARA-compatible output styles.
5.  **Clipboard**: The final formatted string is copied to the system clipboard.

For details on installation and usage, see [Installation and Plugin Manifest](#1.1) and [Usage and Output Formats](#1.2).

## Features

The plugin provides four distinct output formats, accessible via the Binary Ninja Plugins menu:

*   **Normal**: Copies instruction bytes with comments, without any wildcarding [README.md:49-59]().
*   **Address Wildcards**: Attempts to replace address-related tokens within instructions with `??` wildcards to make rules more robust [README.md:15-39](). This includes specific strategies for x86, ARM, and MIPS architectures.
*   **Compact Format**: Copies only the raw hexadecimal bytes of the selected instructions, without comments or wildcards [README.md:41-47]().
*   **Complete Rule**: Generates a full YARA rule structure, including `meta`, `strings`, and `condition` sections, with wildcarded bytes by default [README.md:61-77]().

These options are exposed through `PluginCommand.register` calls in `__init__.py` [__init__.py:35-51]().

Sources: [README.md:8-77](), [__init__.py:35-51]()

## Plugin Architecture Overview

The "Copy as YARA" plugin integrates with Binary Ninja's UI to capture user selections and then processes this data through a series of modular components to generate the final YARA output.

### Plugin Command Registration and Export Flow

The plugin registers four commands in Binary Ninja's "Plugins > Copy for YARA" menu [__init__.py:35-51](). Each command maps to a specific handler function (e.g., `export_normal`, `export_with_wildcards`) [__init__.py:9-30](). These handlers instantiate a `YaraExporter` object and call its `export_to_clipboard` method, passing parameters that control wildcarding and output format [__init__.py:11-12, 17-18, 23-24, 29-30]().

For a detailed explanation of how commands are registered and how an export request flows through the system, see [Plugin Entry Point and Export Flow](#2).

Sources: [__init__.py:9-30](), [__init__.py:35-51]()

### Diagram: Plugin Command to Exporter Flow

```mermaid
graph TD
    A["Binary Ninja UI"] --> B["PluginCommand.register()"];
    B --> C["'Copy for YARA\\Normal'"];
    B --> D["'Copy for YARA\\Address Wildcards'"];
    B --> E["'Copy for YARA\\Complete Rule'"];
    B --> F["'Copy for YARA\\Compact Format'"];

    C -- "Calls export_normal(bv)" --> G["YaraExporter.export_to_clipboard(wildcarding=False)"];
    D -- "Calls export_with_wildcards(bv)" --> H["YaraExporter.export_to_clipboard(wildcarding=True)"];
    E -- "Calls export_as_rule(bv)" --> I["YaraExporter.export_to_clipboard(wildcarding=True, format_type='rule')"];
    F -- "Calls export_compact(bv)" --> J["YaraExporter.export_to_clipboard(wildcarding=False, format_type='compact')"];

    G --> K["YaraGenerator"];
    H --> K;
    I --> K;
    J --> K;

    K --> L["Clipboard"];

    subgraph "Plugin Entry Point (__init__.py)"
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end
```
Sources: [__init__.py:9-30](), [__init__.py:35-51]()

### Core Generation Engine

The `YaraExporter` orchestrates the export process, but the core logic for extracting, processing, and formatting instructions resides within the `YaraGenerator`. This generator follows a pipeline: `extract_instructions`, `apply_wildcards`, and `format_as_yara`. It uses an `InstructionInfo` data model to represent each instruction with its address, bytes, mnemonic, and tokens.

For an in-depth look at the `YaraGenerator` pipeline and the `InstructionInfo` data model, refer to [Core Generation Engine](#3).

Sources: None (high-level overview)

### Architecture-Specific Wildcarding

The plugin supports architecture-specific wildcarding strategies to accurately mask addresses in different instruction sets. This is managed by a `WildcardHandler` factory that dispatches to specific handlers (e.g., for x86, ARM, MIPS) based on the current binary's architecture.

Details on the `WildcardHandler` base class, factory, and specific implementations for x86, ARM, and MIPS can be found in [Architecture-Specific Wildcarding](#4).

Sources: [README.md:19-39]()

### Output Formatters

After instructions are extracted and optionally wildcarded, they are passed to an output formatter. The plugin uses a `BaseFormatter` interface and a factory to select the appropriate formatter based on the `format_type` requested (e.g., "default", "compact", "rule").

To understand the `BaseFormatter` contract, the formatter factory, and the concrete implementations for default, compact, and complete rule formats, see [Output Formatters](#5).

Sources: None (high-level overview)

### Diagram: Core Generation Pipeline

```mermaid
graph TD
    A["SelectionContext.get_selection_context()"] --> B["YaraExporter.export_to_clipboard()"];
    B --> C["YaraGenerator.generate_yara_pattern()"];

    subgraph "YaraGenerator Pipeline"
        C --> D["YaraGenerator.extract_instructions()"];
        D --> E["YaraGenerator.apply_wildcards()"];
        E --> F["YaraGenerator.format_as_yara()"];
    end

    D -- "Reads bytes from BinaryView" --> G["InstructionInfo[]"];
    E -- "Mutates InstructionInfo.hex_str" --> H["WildcardHandler.wildcard_instruction()"];
    F -- "Uses InstructionInfo[]" --> I["BaseFormatter.format()"];

    I --> J["Formatted YARA String"];
    J --> K["Clipboard"];

    subgraph "Data Flow"
        G
        H
        I
        J
    end
```
Sources: None (high-level overview)

---

