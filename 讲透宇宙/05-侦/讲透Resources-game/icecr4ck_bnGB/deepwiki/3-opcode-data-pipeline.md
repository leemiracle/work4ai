<!-- source: DeepWiki mcp.deepwiki.com · repo icecr4ck/bnGB · page 3 Opcode Data Pipeline · fetched 2026-11-16 -->

# Opcode Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opcodes.json](opcodes.json)
- [opcodes_fetcher.py](opcodes_fetcher.py)

</details>



## Purpose and Scope

The Opcode Data Pipeline is responsible for storing, locating, and loading the instruction set architecture definitions for the Sharp LR35902 processor implemented by the `bnGB` Binary Ninja plugin. Rather than hardcoding instruction tables within the architecture logic, instruction metadata—including mnemonics, instruction lengths, execution cycles, flag mutations, and operands—is decoupled and maintained in a static JSON data file. 

This parent page provides a high-level overview of how opcode data is organized on disk and loaded into memory for the architecture module. For deep technical details, refer to the child pages:
- [opcodes.json Format](#3.1)
- [opcodes_fetcher Loader](#3.2)

---

## Pipeline Architecture Overview

The opcode data pipeline bridges static storage assets with runtime architecture consumers. The system reads structured JSON data from `opcodes.json`, processes file path resolution and JSON parsing via `opcodes_fetcher.py`, and exposes the resulting dictionary to consumers like `gb.py`.

```mermaid
graph TD
  File["opcodes.json"] -->|Read binary stream| Fetcher["opcodes_fetcher.py"]
  Fetcher -->|Resolve path using resolve()| PathUtil["os.path.dirname"]
  PathUtil -->|Parse contents via json.loads()| DataDict["opcodes dict"]
  DataDict -->|Expose unprefixed table| GBModule["gb.py"]
```
Sources: [opcodes_fetcher.py:1-13](), [opcodes.json:1-16]()

---

## 3.1 opcodes.json Format

The underlying instruction database is stored in `opcodes.json`. This file organizes instructions into major categories, notably `"unprefixed"` and cb-prefixed instruction tables [opcodes_fetcher.py:12](), [opcodes.json:1-3](). Each opcode entry is mapped by its hexadecimal opcode identifier and provides complete metadata describing its disassembly and execution attributes.

For detailed documentation on the exact JSON schema, field definitions (such as `mnemonic`, `length`, `cycles`, `flags`, `addr`, `operand1`, and `operand2`), and flag encoding conventions, see [opcodes.json Format](#3.1).

```mermaid
graph TD
  Root["opcodes.json Root"] --> Unprefixed["unprefixed table"]
  Unprefixed --> OpCode["0x1 entry"]
  OpCode --> F1["mnemonic: LD"]
  OpCode --> F2["length: 3"]
  OpCode --> F3["cycles: [12]"]
  OpCode --> F4["flags: [- - - -]"]
  OpCode --> F5["operand1: BC"]
  OpCode --> F6["operand2: d16"]
```
Sources: [opcodes.json:1-32]()

---

## 3.2 opcodes_fetcher Loader

The `opcodes_fetcher.py` module acts as the ingestion mechanism for the instruction database. It determines its runtime directory context using `os.path.dirname(os.path.realpath(__file__))` [opcodes_fetcher.py:5-8](), constructs an absolute path to `opcodes.json` via `resolve()` [opcodes_fetcher.py:5-11](), and parses the raw byte stream into Python dictionaries using `json.loads()` [opcodes_fetcher.py:11-12]().

For detailed coverage of path resolution edge cases, file handle management, and how the unprefixed opcode table is exposed to `gb.py`, see [opcodes_fetcher Loader](#3.2).

Sources: [opcodes_fetcher.py:1-13]()

---

