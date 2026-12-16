<!-- source: DeepWiki mcp.deepwiki.com · repo ald3ns/copy-as-yara · page 3 Core Generation Engine · fetched 2026-11-16 -->

# Core Generation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generator.py](generator.py)
- [instruction.py](instruction.py)

</details>



This page provides a high-level overview of the core components responsible for generating YARA signatures within the `copy-as-yara` plugin. It focuses on the `YaraGenerator` class, which orchestrates the entire process from extracting instructions to applying wildcards and formatting the final output. We will also introduce the `InstructionInfo` data model, which represents individual instructions and their associated metadata.

For detailed information on each stage of the generation process, please refer to the child pages linked below.

## YaraGenerator Pipeline

The `YaraGenerator` class [generator.py:11-14]() is the central orchestrator for creating YARA signatures. It takes a `BinaryView` object upon initialization [generator.py:14-20]() and manages the sequence of operations required to transform selected instructions into a YARA rule. The pipeline consists of three main stages: instruction extraction, wildcard application, and YARA formatting.

### Diagram: YaraGenerator Pipeline Overview

```mermaid
graph TD
    A[SelectionContext] --> B{YaraGenerator.extract_instructions};
    B -- "List of InstructionInfo" --> C{YaraGenerator.apply_wildcards};
    C -- "Mutated InstructionInfo.hex_str" --> D{YaraGenerator.format_as_yara};
    D -- "Formatted YARA String" --> E[YaraExporter.export_to_clipboard];

    subgraph "YaraGenerator Class"
        B; C; D;
    end
```
Sources: [generator.py:11-72]()

The `extract_instructions` method [generator.py:21-56]() is responsible for reading the raw instruction bytes from the `BinaryView` based on the user's selection. These raw bytes are then encapsulated into `InstructionInfo` objects. Following extraction, `apply_wildcards` [generator.py:58-65]() selectively modifies the hexadecimal representation of these instructions to introduce wildcards, depending on the user's preference and the instruction's architecture. Finally, `format_as_yara` [generator.py:67-72]() takes the processed `InstructionInfo` objects and converts them into a human-readable YARA rule string using a specialized formatter.

For a detailed breakdown of each step, including instruction size computation and byte reads from `BinaryView`, see [YaraGenerator Pipeline](#3.1).

Sources: [generator.py:21-72]()

## InstructionInfo Data Model

The `InstructionInfo` class [instruction.py:4-5]() serves as the data model for representing a single instruction within the `copy-as-yara` plugin. Each instance stores crucial information about an instruction, including its memory address, raw bytes, mnemonic, and tokenized representation.

### Diagram: InstructionInfo Data Model

```mermaid
classDiagram
    class InstructionInfo {
        +int address
        +bytes bytes_data
        +str mnemonic
        +List~Any~ tokens
        +str hex_str
        +str formatted_hex()
    }
```
Sources: [instruction.py:4-20]()

The `hex_str` field [instruction.py:14]() is particularly important as it holds the hexadecimal string representation of the instruction's bytes. This field is directly manipulated by the wildcarding process. The `formatted_hex()` method [instruction.py:16-20]() provides a convenient way to retrieve a space-separated hexadecimal string, which is often used in the final YARA output.

For a comprehensive understanding of the `InstructionInfo` fields and how wildcards mutate the `hex_str`, refer to [InstructionInfo Data Model](#3.2).

Sources: [instruction.py:4-20]()

---

