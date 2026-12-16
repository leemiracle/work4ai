<!-- source: DeepWiki mcp.deepwiki.com · repo ald3ns/copy-as-yara · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [formatters/base.py](formatters/base.py)
- [generator.py](generator.py)
- [instruction.py](instruction.py)
- [wildcarding/base.py](wildcarding/base.py)

</details>



This page provides definitions for key terms used within the `copy-as-yara` plugin, Binary Ninja, and YARA, along with references to their implementation in the codebase. The goal is to bridge the gap between conceptual understanding and the actual code.

## Binary Ninja Core Concepts

### `BinaryView`
The `BinaryView` is a core Binary Ninja object representing the loaded binary file. It provides access to the binary's architecture, sections, functions, and raw bytes. In `copy-as-yara`, it's primarily used to read instruction bytes and determine the architecture.
Sources: [generator.py:2-3](), [generator.py:14-17]()

### `UIActionContext`
A Binary Ninja object that provides context about the current UI state when an action is triggered. It contains information such as the active `BinaryView`, the current function, and selection details. The `copy-as-yara` plugin uses it indirectly via `SelectionContext` to get the user's selection.
Sources: [context.py:1-2]()

### `PluginCommand`
A Binary Ninja class used to register new commands that appear in the UI (e.g., in the "Plugins" menu). Each `PluginCommand` is associated with a handler function that is executed when the command is invoked. The `copy-as-yara` plugin registers four `PluginCommand` instances for its different export options.
Sources: [__init__.py:1-2](), [__init__.py:10-13]()

### `arch_name`
A string representing the name of the current architecture (e.g., "x86", "x86_64", "armv7", "aarch64"). This is crucial for dispatching to architecture-specific wildcarding handlers and for including in the YARA rule metadata.
Sources: [generator.py:17](), [wildcarding/base.py:10](), [formatters/rule.py:20]()

## `copy-as-yara` Plugin Components

### `SelectionContext`
A custom class that encapsulates and validates the user's selection within Binary Ninja. It extracts the active function and the start/end addresses of the selected range from the `UIActionContext`. This ensures that the plugin operates on a valid and meaningful selection.
Sources: [context.py:4-27]()

```mermaid
graph TD
    A[UIActionContext] --> B{SelectionContext.from_context()};
    B --> C{Validate Selection};
    C -- Valid --> D[SelectionContext Object];
    C -- Invalid --> E[Error Log];
    D --> F[YaraGenerator.extract_instructions()];
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Selection Context Data Flow**
Sources: [context.py:4-27](), [generator.py:22-25]()

### `YaraGenerator`
The central class responsible for orchestrating the YARA signature generation process. It takes a `BinaryView` and a `SelectionContext`, then performs instruction extraction, wildcard application, and formatting.
Sources: [generator.py:11-13]()

```mermaid
graph TD
    A[SelectionContext] --> B[YaraGenerator.extract_instructions()];
    B --> C[InstructionInfo List];
    C --> D[YaraGenerator.apply_wildcards(wildcarding)];
    D --> E[InstructionInfo List (wildcarded)];
    E --> F[YaraGenerator.format_as_yara(format_type)];
    F --> G[Formatted YARA String];
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: YaraGenerator Pipeline**
Sources: [generator.py:21-72]()

### `InstructionInfo`
A data model class representing a single disassembled instruction. It stores the instruction's address, raw bytes, mnemonic, tokens, and a formatted hexadecimal string (`hex_str`). This object is passed through the generation pipeline, and its `hex_str` field is modified during wildcarding.
Sources: [instruction.py:4-20]()

### `hex_str`
A string field within the `InstructionInfo` class that stores the hexadecimal representation of an instruction's bytes. This string is initially derived from `bytes_data.hex()` and is subsequently modified by `WildcardHandler` implementations to insert `??` for wildcarded bytes.
Sources: [instruction.py:14](), [wildcarding/x86.py:30-31]()

### `YaraExporter`
(Implicitly, this refers to the overall export mechanism, not a specific class named `YaraExporter` in the provided code. The `export_to_clipboard` function in `__init__.py` serves this role.)
The function responsible for taking the generated YARA string and placing it onto the system clipboard. It also handles error logging if the generation fails.
Sources: [__init__.py:30-42]()

## Wildcarding Concepts

### `wildcarding` (package)
The Python package containing the logic for applying architecture-specific wildcards to instruction bytes. It includes a base `WildcardHandler` and concrete implementations for different architectures.
Sources: [generator.py:7](), [wildcarding/base.py:1-3]()

### `WildcardHandler`
An abstract base class defining the interface for architecture-specific wildcarding. Subclasses must implement the `apply_wildcards` method, which modifies the `hex_str` of an `InstructionInfo` object. The `get_wildcard_handler` function dispatches to the correct handler based on the `arch_name`.
Sources: [wildcarding/base.py:5-14]()

### `PossibleAddressToken`
A `namedtuple` used in the x86 wildcarding handler to represent a potential address within an instruction's tokens. It stores the token's value, start index, and length, helping to identify and wildcard address-related bytes.
Sources: [wildcarding/x86.py:10-11]()

## Formatting Concepts

### `format_type`
A string parameter passed to the `YaraGenerator.format_as_yara` method and `get_formatter` function, which determines the desired output format for the YARA signature. Possible values include "default", "compact", and "rule".
Sources: [generator.py:66](), [formatters/__init__.py:10]()

### `RuleFormatter`
A concrete implementation of `BaseFormatter` that generates a complete YARA rule, including `meta`, `strings`, and `condition` sections. It constructs a rule name and includes architecture information.
Sources: [formatters/rule.py:1-3](), [formatters/rule.py:10-30]()

### `compact format`
An output format that presents the YARA bytes as a single, space-separated string without any comments or mnemonics. This is useful for concise YARA patterns.
Sources: [README.md:41-47](), [formatters/compact.py:1-12]()

### `full rule`
An output format that generates a complete YARA rule structure, including `rule`, `meta`, `strings`, and `condition` blocks. This provides a ready-to-use YARA rule.
Sources: [README.md:61-77](), [formatters/rule.py:10-30]()

## YARA Specific Terms

### `wildcarding`
In the context of YARA, this refers to replacing specific bytes in a signature with `??` to match any byte value. This makes rules more robust against minor variations, especially for addresses or immediate values that might change between compilations or environments. The plugin implements this for addresses in call instructions and other address-related tokens.
Sources: [README.md:15-39]()

```mermaid
graph TD
    A[InstructionInfo.hex_str] --> B{WildcardHandler.apply_wildcards()};
    B -- Identify Address Tokens --> C[PossibleAddressToken];
    C --> D{Replace Bytes with '??'};
    D --> E[InstructionInfo.hex_str (wildcarded)];
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Wildcarding Process**
Sources: [instruction.py:14](), [wildcarding/base.py:12](), [wildcarding/x86.py:10-11](), [wildcarding/x86.py:30-31]()

Sources:
* [README.md:1-85]()
* [__init__.py:1-42]()
* [context.py:1-27]()
* [formatters/__init__.py:10]()
* [formatters/base.py:1-10]()
* [formatters/compact.py:1-12]()
* [formatters/rule.py:1-30]()
* [generator.py:1-72]()
* [instruction.py:1-20]()
* [wildcarding/base.py:1-14]()
* [wildcarding/x86.py:10-11]()
* [wildcarding/x86.py:30-31]()