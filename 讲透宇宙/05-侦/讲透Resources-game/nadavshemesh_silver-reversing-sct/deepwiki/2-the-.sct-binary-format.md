<!-- source: DeepWiki mcp.deepwiki.com · repo nadavshemesh/silver-reversing-sct · page 2 The .sct Binary Format · fetched 2026-11-16 -->

# The .sct Binary Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/veranda_img.png](docs/img/veranda_img.png)
- [docs/sct/code.md](docs/sct/code.md)
- [docs/sct/data.md](docs/sct/data.md)
- [docs/sct/format.md](docs/sct/format.md)
- [docs/sct/link.md](docs/sct/link.md)
- [docs/sct/script.md](docs/sct/script.md)
- [docs/sct/veranda.sct](docs/sct/veranda.sct)
- [file/fileutils.c](file/fileutils.c)
- [file/fileutils.h](file/fileutils.h)

</details>



## Purpose and Scope
This page provides a high-level overview of the binary file structure and execution semantics used by Silver's `.sct` level scripting files [docs/sct/format.md:3-7](). These files define game events, character interactions, item states, and script logic that are interpreted in real-time by the game engine [docs/sct/format.md:4-7](). For deep technical specifications, consult the child pages linked below.

Sources: `docs/sct/format.md:3-7`

---

## Binary File Structure Overview
A binary `.sct` file is organized into five sequential sections, parsed using little-endian byte ordering [docs/sct/format.md:28-32](). 

```mermaid
graph TD
    title ["Figure 1: SCT Binary Layout to Documentation Mapping"]
    BinaryFile["".sct Binary File [docs/sct/format.md:28-39]()""] --> Header[""1. Header [docs/sct/format.md:34]()""]
    BinaryFile --> CodeSec[""2. Code Section [docs/sct/format.md:35]()""]
    BinaryFile --> ScriptTable[""3. Script Offset Table [docs/sct/format.md:36]()""]
    BinaryFile --> DataSec[""4. Data Section [docs/sct/format.md:37]()""]
    BinaryFile --> LinkTable[""5. Link Table [docs/sct/format.md:38]()""]

    Header --> HDetails[""File metadata & offsets [docs/sct/format.md:34]()""]
    CodeSec --> CDetails[""Bytecode streams, code blocks, control flow [docs/sct/code.md:4-25]()""]
    ScriptTable --> SDetails[""Script index pointers calculated from code section offset [docs/sct/script.md:4-7]()""]
    DataSec --> DDetails[""Integers, arrays, null-terminated strings [docs/sct/data.md:4-11]()""]
    LinkTable --> LDetails[""DATA_CODE / DATA_DS runtime address resolution [docs/sct/link.md:14-23]()""]
```
Sources: `docs/sct/format.md:28-39`, `docs/sct/code.md:4-25`, `docs/sct/script.md:4-7`, `docs/sct/data.md:4-11`, `docs/sct/link.md:14-23`

---

## Predefined Script Execution Rules
Level scripts adhere to strict runtime execution conventions based on their ordering within the script table [docs/sct/format.md:41-45]().

```mermaid
graph TD
    title ["Figure 2: Execution Rules to Script Entity Mapping"]
    ExecutionRules[""Predefined Execution Rules [docs/sct/format.md:41-45]()""] --> Rule1[""First Script: Main Entry / on_load [docs/sct/format.md:43]()""]
    ExecutionRules --> Rule2[""Second Script: Infinite Loop [docs/sct/format.md:44]()""]
    ExecutionRules --> Rule3[""Third Script: Room Exit [docs/sct/format.md:45]()""]

    Rule1 --> ScriptStruct1[""script / code_obj structure [docs/sct/code.md:9-27]()""]
    Rule2 --> ScriptStruct2[""script / code_obj structure [docs/sct/code.md:9-27]()""]
    Rule3 --> ScriptStruct3[""script / code_obj structure [docs/sct/code.md:9-27]()""]
```
Sources: `docs/sct/format.md:41-45`, `docs/sct/code.md:9-27`

---

## Sub-Topics and Child Pages

### 2.1 Header, Script Table and Code Section
For details, see [Header, Script Table and Code Section](#2.1).

The header and script table define the entry points and layout boundaries of the script file [docs/sct/format.md:34-36](), [docs/sct/script.md:4-7](). The script table contains 4-byte offsets relative to the start of the code section [docs/sct/script.md:5-6](). The code section itself houses bytecode instructions grouped into sized code blocks [docs/sct/code.md:31-34](), along with control-flow structures such as `if`, `else`, `switch`, and `while` loops [docs/sct/code.md:40-125]().

Sources: `docs/sct/format.md:34-36`, `docs/sct/code.md:31-125`, `docs/sct/script.md:4-7`

### 2.2 Data Section and Link Table
For details, see [Data Section and Link Table](#2.2).

The data section stores raw values including integer literals, integer arrays, and ASCII strings [docs/sct/data.md:4-11](). Because data items require proper alignment and variable references point into this section [docs/sct/data.md:15-18](), [docs/sct/link.md:5-7](), the link table maps code and data references to absolute runtime addresses using `DATA_CODE` (`0x40`) and `DATA_DS` (`0xC0`) marker bytes [docs/sct/link.md:14-23]().

Sources: `docs/sct/data.md:4-18`, `docs/sct/link.md:5-23`

### 2.3 The .tsct Language
For details, see [The .tsct Language](#2.3).

To enable human editing and reverse engineering, the toolchain translates binary sections into `.tsct`, a clean assembly-like representation [docs/sct/format.md:10](). This dialect introduces explicit data sections (`._DATA`), predefined execution blocks (`._on_load`, `._infinite_loop`, `._on_exit`), and high-level expressions, comments, and function calls.

Sources: `docs/sct/format.md:10`, `docs/sct/code.md:4-25`

---

