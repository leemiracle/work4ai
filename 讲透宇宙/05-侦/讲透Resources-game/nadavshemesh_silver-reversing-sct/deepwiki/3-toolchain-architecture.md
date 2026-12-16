<!-- source: DeepWiki mcp.deepwiki.com · repo nadavshemesh/silver-reversing-sct · page 3 Toolchain Architecture · fetched 2026-11-16 -->

# Toolchain Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd.txt](cmd.txt)
- [sct.exe](sct.exe)
- [sct/convert/asm/sctasm.c](sct/convert/asm/sctasm.c)
- [sct/convert/bin/sctbin.c](sct/convert/bin/sctbin.c)
- [sct/convert/convert.c](sct/convert/convert.c)
- [sct/sct.c](sct/sct.c)
- [sct/structure/object.c](sct/structure/object.c)
- [sct/structure/object.h](sct/structure/object.h)

</details>



## Purpose and Scope

The `silver-reversing-sct` toolchain coordinates bi-directional translation between Silver's binary script format (`.sct`) and the human-readable assembly dialect (`.tsct`). The central dispatcher manages execution flow based on command-line parameters, routing requests between the decompiler pipeline and the compiler pipeline while utilizing a shared memory object model and a pattern matching engine. 

For deep technical details on individual phases, refer to the child pages:
- Decompiler Pipeline: [Decompiler Pipeline (sctbin.c)](#3.1)
- Compiler Pipeline: [Compiler Pipeline (sctasm.c)](#3.2)
- Pattern Matching Engine: [Pattern Matching Engine](#3.3)
- Object Model and Utilities: [Object Model and Utilities](#3.4)
- Output and Printing: [Output / Printing Subsystem](#3.5)

Sources: [sct/convert/convert.c:82-171](), [sct/convert/bin/sctbin.c:9-41]()

---

## High-Level Dispatch and Pipeline Integration

The command-line interface and main entry points dispatch control to either `disasm_file()` or `asm_file()` located in `sct/convert/convert.c`. The decompiler reads raw byte streams, parses file headers and script tables, maps data references via the link table, and converts bytecode tokens into abstract syntax trees using pattern matching. Conversely, the compiler tokenizes human-readable text blocks, resolves symbolic names, reconstructs data sections, and serializes structures back into binary `.sct` files.

```mermaid
graph TD
    sub5["Main Dispatch"]
    sub5 -->|Mode 0: Decompile| A["disasm_file(char* filepath)<br/>sct/convert/convert.c"]
    sub5 -->|Mode 1: Compile| B["asm_file(char* filepath)<br/>sct/convert/convert.c"]
    
    A --> C["build_scripts_order<br/>sct/convert/bin/sctbin.c"]
    A --> D["build_data_from_link_table<br/>sct/convert/bin/sctbin.c"]
    A --> E["disasm_script<br/>sct/convert/convert.c"]
    
    B --> F["count_file_sections<br/>sct/convert/asm/sctasm.c"]
    B --> G["build_data_section<br/>sct/convert/asm/sctasm.c"]
    B --> H["asm_read_code_block<br/>sct/convert/asm/sctasm.c"]

    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Figure 3.1: Top-level dispatch architecture from `main` to decompiler and compiler pipelines.*

Sources: [sct/convert/convert.c:82-171]()

---

## 3.1 Decompiler Pipeline (sctbin.c)

The decompiler pipeline processes binary `.sct` inputs by reading script boundaries (`build_scripts_order`), parsing the link table to reconstruct data objects (`build_data_from_link_table`), and identifying bytecode patterns (`bin_identify_cp`) to produce hierarchical control-flow nodes. 

For full technical specifications on binary token parsing and hint generation, see [Decompiler Pipeline (sctbin.c)](#3.1).

Sources: [sct/convert/bin/sctbin.c:9-177](), [sct/convert/convert.c:18-80]()

---

## 3.2 Compiler Pipeline (sctasm.c)

The compiler pipeline parses text-based `.tsct` files by reading tokens, joining keywords and symbols according to custom layout rules, building data and symbol tables, and assembling control-flow structures back into valid binary bytecode streams.

For full technical specifications on tokenization, section counting, and symbol linking, see [Compiler Pipeline (sctasm.c)](#3.2).

Sources: [sct/convert/asm/sctasm.c:3-127](), [sct/convert/convert.c:109-171]()

---

## 3.3 Pattern Matching Engine

The pattern matching engine matches sequences of binary opcodes or text tokens against pre-defined `code_pattern` and `expr_pattern` definitions. It uses `VAR` placeholders and mode flags (`MODE_BIN` vs `MODE_ASM`) to bind concrete values or variable names during conversion.

For full technical specifications on pattern structures, type enums, and comparison results, see [Pattern Matching Engine](#3.3).

Sources: [sct/structure/pattern.h]()

---

## 3.4 Object Model and Utilities

The toolchain relies on a shared in-memory object hierarchy defined in `sct/structure/object.h`. Core structures include `sct_f` (file context), `sct_s` (header structure), `script`, `code_obj`, `data_obj`, and `expression`. Auxiliary utilities provide linked list management, custom allocators (`w_malloc`), and string processing heuristics.

```mermaid
graph TD
    sub6["Core Object Model"]
    sub6 -->|File Container| A["sct_f<br/>sct/sct.h"]
    A -->|Header Structure| B["sct_s<br/>sct/sct.h"]
    A -->|Array of Scripts| C["script<br/>sct/convert/convert.c"]
    A -->|Data Section Objects| D["data_obj<br/>sct/structure/object.h"]
    
    C -->|Code Nodes List| E["code_obj<br/>sct/structure/object.h"]
    E -->|Expression Nodes| F["expression<br/>sct/structure/object.h"]
    F -->|Expression Objects| G["expr_obj<br/>sct/structure/object.h"]
    
    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Figure 3.2: Shared object model relationship hierarchy.*

For full technical specifications on structures and memory management utilities, see [Object Model and Utilities](#3.4).

Sources: [sct/structure/object.h:9-68](), [sct/structure/object.c:3-177]()

---

## 3.5 Output / Printing Subsystem

The output subsystem formats and serializes internal decompiler and compiler data structures into console logs or persistent files. It provides dedicated file and console printers (`write_asm_file`, `write_sct_bin_file`) for both assembly text representations and binary archives.

For full technical specifications on serialization routines and debug dumps, see [Output / Printing Subsystem](#3.5).

Sources: [sct/print/asm/file.c](), [sct/print/bin/file.c]()

---

