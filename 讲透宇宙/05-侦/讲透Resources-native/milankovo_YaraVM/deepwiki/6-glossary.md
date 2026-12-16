<!-- source: DeepWiki mcp.deepwiki.com · repo milankovo/YaraVM · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compiled_rules/test.yar](compiled_rules/test.yar)
- [compiled_rules/test.yar.bin](compiled_rules/test.yar.bin)
- [src/libyara.til](src/libyara.til)
- [src/yara_loader.py](src/yara_loader.py)
- [src/yara_proc.py](src/yara_proc.py)

</details>



This page provides a comprehensive glossary of terms, concepts, and code entities used within the YaraVM project. It covers the intersection of YARA internals, IDA Pro SDK development, and the specific implementation details of the YaraVM loader and processor.

## YARA Domain Concepts

Definitions related to the YARA engine's internal representation of rules and compiled binaries.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Arena** | A contiguous memory block in a compiled YARA file containing specific data types (e.g., rules, strings, or bytecode). | [src/yara_loader.py:29-41]() |
| **Bytecode** | The custom instruction set executed by the YARA VM to evaluate rule conditions. | [src/yara_proc.py:63-217]() |
| **Condition** | The logic part of a YARA rule, compiled into `YR_CODE_SECTION` bytecode. | [compiled_rules/test.yar:4-5]() |
| **Regex Bytecode** | A specialized instruction set used by YARA's internal regular expression engine, stored in `YR_RE_CODE_SECTION`. | [src/yara_proc.py:191-217]() |
| **Rule Index** | A unique identifier for a rule within the `YR_RULES_TABLE`. | [src/yara_proc.py:37-37]() |

### Code Entity Mapping: YARA Internals
The following diagram maps YARA's logical components to the `ARENAS` enumeration used by the loader to organize the IDA database.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rule Logic"]
        B["Regular Expressions"]
        C["Rule Metadata"]
        D["String Patterns"]
    end

    subgraph "Code Entity Space (yara_loader.py)"
        A --> E["ARENAS.YR_CODE_SECTION"]
        B --> F["ARENAS.YR_RE_CODE_SECTION"]
        C --> G["ARENAS.YR_METAS_TABLE"]
        D --> H["ARENAS.YR_STRINGS_TABLE"]
    end

    E --- I["YR_CODE_SECTION (6)"]
    F --- J["YR_RE_CODE_SECTION (7)"]
    G --- K["YR_METAS_TABLE (2)"]
    H --- L["YR_STRINGS_TABLE (3)"]
```
Sources: [src/yara_loader.py:29-41](), [src/yara_loader.py:44-54]()

---

## YaraVM Implementation Terms

Terms specific to how YaraVM bridges YARA binaries into IDA Pro.

### Arena Relocation
The process of converting relative offsets within the compiled file into absolute Effective Addresses (EAs) in the IDA database.
*   **REL_to_ea**: A helper function that takes an arena index and a relative offset to calculate a physical address. [src/yara_loader.py:93-96]()
*   **relocate**: The core logic that reads YARA relocation entries and patches the IDA database to ensure pointers between segments are valid. [src/yara_loader.py:105-114]()

### Instruction Flags (FL)
An enumeration used in `yara_proc.py` to define the operand types and flow control characteristics of YARA opcodes.
*   **OP1_REL_32**: Indicates the first operand is a 32-bit relative offset (typically for jumps). [src/yara_proc.py:33-33]()
*   **OP1_RULE_IDX_64**: Indicates the first operand is a 64-bit index into the rules table. [src/yara_proc.py:37-37]()
*   **RE_CLASS**: A special flag for regex character classes (e.g., `[a-z]`), which occupy 32 bytes of bitfield data. [src/yara_proc.py:59-59]()

### Type Mapping
The association between a YARA Arena and a C structure defined in `libyara.til`.
*   **arena_data_type_mapping**: A dictionary mapping `ARENAS` values to string names of C structures like `YR_RULE` or `YR_NAMESPACE`. [src/yara_loader.py:44-54]()

---

## IDA Pro SDK Terminology

Terms from the IDA Pro API utilized by the plugin.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **EA (Effective Address)** | A unique linear address representing a byte in the IDA database. | [src/yara_loader.py:105-105]() |
| **TIL (Type Information Library)** | A binary file containing C-style type definitions (structs, enums, function signatures). | [src/libyara.til:1-1]() |
| **Processor Module** | A plugin that implements the `processor_t` class to provide disassembly for a specific architecture. | [src/yara_proc.py:231-231]() |
| **Loader** | A plugin that identifies file formats and maps them into IDA segments via `load_file`. | [src/yara_loader.py:151-151]() |
| **Segment** | A range of EAs in IDA with specific permissions and names (e.g., "CODE", "DATA"). | [src/yara_loader.py:64-90]() |

### Code Entity Mapping: Instruction Lifecycle
This diagram illustrates how the `yara_processor_t` class interacts with the IDA SDK to process YARA bytecode.

```mermaid
graph LR
    subgraph "IDA SDK Callbacks"
        EV_ANA["ev_ana_insn"]
        EV_EMU["ev_emu_insn"]
        EV_OUT["ev_out_insn"]
    end

    subgraph "YaraVM Logic (yara_proc.py)"
        EV_ANA --> ANA["ana_insn()"]
        EV_EMU --> EMU["emu_insn()"]
        EV_OUT --> OUT["out_insn()"]
    end

    ANA --> OP["OPCODES Table"]
    EMU --> XREF["add_cref / add_dref"]
    OUT --> MNEM["out_mnem"]
```
Sources: [src/yara_proc.py:231-270](), [src/yara_proc.py:63-217]()

---

## Abbreviations

*   **AC**: Aho-Corasick. Used in `YR_AC_TRANSITION_TABLE` for string matching state machines. [src/yara_loader.py:38-38]()
*   **RE**: Regular Expression. Used in `YR_RE_CODE_SECTION`. [src/yara_loader.py:37-37]()
*   **OP**: Opcode. The first byte of an instruction. [src/yara_proc.py:63-63]()
*   **SZ**: Size (specifically the string size pool). [src/yara_loader.py:35-35]()
*   **TIL**: Type Information Library. [README.md:11-11]()

---
**Sources:**
*   [src/yara_loader.py:29-54]()
*   [src/yara_loader.py:64-114]()
*   [src/yara_proc.py:27-61]()
*   [src/yara_proc.py:63-217]()
*   [src/yara_proc.py:231-270]()
*   [README.md:1-24]()
*   [compiled_rules/test.yar:1-41]()