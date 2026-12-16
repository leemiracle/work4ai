<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 10 Search, Flags, and Signatures · fetched 2026-11-16 -->

# Search, Flags, and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/intro.md](doc/intro.md)
- [libr/anal/flirt.c](libr/anal/flirt.c)
- [libr/anal/global.c](libr/anal/global.c)
- [libr/anal/sign.c](libr/anal/sign.c)
- [libr/arch/p/mips/plugin_cs.c](libr/arch/p/mips/plugin_cs.c)
- [libr/arch/p/mips_gnu/plugin.c](libr/arch/p/mips_gnu/plugin.c)
- [libr/core/cmd_flag.inc.c](libr/core/cmd_flag.inc.c)
- [libr/core/cmd_search.inc.c](libr/core/cmd_search.inc.c)
- [libr/core/cmd_search_gadget.inc.c](libr/core/cmd_search_gadget.inc.c)
- [libr/core/cmd_zign.inc.c](libr/core/cmd_zign.inc.c)
- [libr/core/panels.inc.c](libr/core/panels.inc.c)
- [libr/flag/flag.c](libr/flag/flag.c)
- [libr/flag/zones.c](libr/flag/zones.c)
- [libr/include/r_flag.h](libr/include/r_flag.h)
- [libr/include/r_sign.h](libr/include/r_sign.h)
- [libr/main/rasign2.c](libr/main/rasign2.c)
- [test/db/anal/avr](test/db/anal/avr)
- [test/db/anal/mips](test/db/anal/mips)
- [test/db/cmd/cmd_flirt](test/db/cmd/cmd_flirt)
- [test/db/cmd/cmd_rop](test/db/cmd/cmd_rop)
- [test/db/cmd/cmd_search](test/db/cmd/cmd_search)
- [test/db/cmd/cmd_search_asm](test/db/cmd/cmd_search_asm)
- [test/db/cmd/cmd_zignature](test/db/cmd/cmd_zignature)
- [test/db/cmd/flags](test/db/cmd/flags)
- [test/db/esil/mips_32](test/db/esil/mips_32)
- [test/db/esil/mips_64](test/db/esil/mips_64)
- [test/db/formats/pe/imports_tinyW7](test/db/formats/pe/imports_tinyW7)
- [test/db/tools/rasign2](test/db/tools/rasign2)
- [test/unit/test_sign.c](test/unit/test_sign.c)

</details>



This page documents the subsystems responsible for finding, labeling, and identifying code and data within radare2. These systems bridge the gap between raw bytes and high-level semantics by providing robust pattern matching, a flexible bookmarking system, and advanced function identification via signatures and types.

## Search Engine (RSearch)

The search engine is implemented in the `RSearch` subsystem and exposed primarily via the `/` command family. It supports a wide variety of algorithms and search targets, ranging from simple strings and hex patterns to complex ESIL-based semantic searches.

Key features include:
*   **Pattern Matching:** Implements Boyer-Moore and other efficient algorithms for searching strings, wide strings, and hexadecimal patterns [libr/core/cmd_search.inc.c:19-26]().
*   **Specialized Search:** Built-in support for detecting cryptographic materials like AES keys, SM4 keys, and private keys [libr/core/cmd_search.inc.c:11-15]().
*   **ESIL Search:** Allows searching for offsets where a specific ESIL expression evaluates to true (e.g., finding where a register is set to a specific value) [libr/core/cmd_search.inc.c:28-35]().
*   **ROP Gadgets:** Integrated ROP/COP/JOP gadget search engine (`/g`) for finding instruction sequences matching specific opcodes [libr/core/cmd_search.inc.c:108]().
*   **Instruction Search:** The `/a` and `/at` families allow searching for instructions by assembly text, mnemonic, or opcode type (e.g., all `jmp` instructions) [libr/core/cmd_search.inc.c:139-156]().

For details, see [Search Engine (RSearch)](#10.1).

### Search Subsystem Overview
Title: Search Subsystem Architecture
```mermaid
graph TD
    subgraph "Search Engine Architecture"
        RC["RCore (cmd_search)"] --> B["RSearch Subsystem"]
        B --> C["Boyer-Moore / Regex"]
        B --> D["AES/SM4/ECC Key Detect"]
        B --> E["ESIL VM (Semantic Search)"]
        B --> F["RMagic (Magic Files)"]
    end
    
    subgraph "Code Entities"
        RC -- "implements" --> G["libr/core/cmd_search.inc.c"]
        B -- "uses" --> H["libr/util/r_search.c"]
        E -- "executes" --> I["libr/anal/esil.c"]
    end
```
Sources: [libr/core/cmd_search.inc.c:7-156](), [libr/core/cmd_search_gadget.inc.c:1-20]()

---

## Flags and Bookmarks (RFlag)

The `RFlag` system is radare2's primary mechanism for associating names with specific addresses. Flags are more than simple bookmarks; they form the basis for symbols, function names, and entry points.

*   **Flag Management:** Flags are stored in an `RFlag` structure, which uses an `RSkipList` (`by_addr`) for fast address-based lookups and a hash table (`ht_name`) for name-based lookups [libr/include/r_flag.h:61-62]().
*   **Flag Spaces:** Flags can be organized into "spaces" (e.g., `sym`, `fcn`, `strings`), allowing users to filter or hide specific categories of labels [libr/include/r_flag.h:55]().
*   **Metadata:** Each flag can have associated metadata such as colors, comments, and aliases (mathematical expressions defining an address) [libr/include/r_flag.h:30-38]().
*   **Zones:** Supports defining address ranges or "zones" for grouping flags spatially [libr/include/r_flag.h:17-21]().
*   **Memory Efficiency:** Uses an `RArena` bump pool for efficient management of flag name strings [libr/include/r_flag.h:69]().

For details, see [Flags and Bookmarks (RFlag)](#10.2).

### Flag System Data Model
Title: RFlag Internal Data Structures
```mermaid
graph LR
    subgraph "RFlag Internal Structures"
        RF["RFlag"] --> SL["RSkipList (by_addr)"]
        RF --> HT["HtPP (ht_name)"]
        RF --> SP["RSpaces (spaces)"]
        SL --> FO["RFlagsAtOffset"]
        FO --> FI["RFlagItem"]
        HT --> FI
    end

    subgraph "Code Entities"
        RF -- "defined in" --> H["libr/include/r_flag.h"]
        FI -- "managed by" --> C["libr/flag/flag.c"]
        FO -- "wraps RList in" --> C
    end
```
Sources: [libr/include/r_flag.h:25-70](), [libr/flag/flag.c:107-138](), [libr/flag/flag.c:255-267]()

---

## Signatures and Type System

Radare2 uses signatures (zignatures) and a C-like type system to identify known functions and manage data structures. This is critical for analyzing stripped binaries or libraries.

*   **Zignatures:** Function signatures that can include byte patterns (with masking), graph metrics (cyclomatic complexity, number of basic blocks), and reference tracking [libr/anal/sign.c:278-317]().
*   **FLIRT Support:** Compatibility with IDA Pro's Fast Library Identification and Recognition Technology (FLIRT) signatures via the `zf` command family [libr/core/cmd_zign.inc.c:55-64]().
*   **Type System:** An SDB-backed system for managing C types, function prototypes, and calling conventions. This allows r2 to "understand" function arguments and local variables [libr/anal/sign.c:180-216]().
*   **Collision Detection:** The `zac` command computes collisions between signatures to ensure identification uniqueness [libr/core/cmd_zign.inc.c:47]().

For details, see [Signatures and Type System](#10.3).

### Signature Components
| Component | Description | Code Reference |
| :--- | :--- | :--- |
| **Bytes/Mask** | Hex pattern of the function with wildcards for relocations. | [libr/anal/sign.c:112-133]() |
| **Graph Metrics** | Cyclomatic complexity (cc), edges, and basic blocks (nbbs). | [libr/anal/sign.c:96-115]() |
| **Refs/XRefs** | List of symbols referenced by or referencing the function. | [libr/anal/sign.c:44-68]() |
| **Types** | Function prototypes and variable types used for identification. | [libr/anal/sign.c:180-216]() |

Sources: [libr/anal/sign.c:44-300](), [libr/core/cmd_zign.inc.c:44-53]()

---

## Subsystem Interaction

The following diagram illustrates how these three systems interact within the `RCore` orchestrator to facilitate binary analysis.

Title: Analysis Interaction Flow
```mermaid
graph TD
    subgraph "RCore Orchestration"
        RC["RCore"]
    end

    subgraph "Analysis Flow"
        RC --> Search["RSearch: Find Pattern (/)"]
        Search -- "Hit" --> Flag["RFlag: Mark Address (f)"]
        RC --> Sign["RSign: Identify Function (z)"]
        Sign -- "Match" --> Flag
        Flag -- "Name/Type" --> Anal["RAnal: Apply Types (t)"]
    end
    
    subgraph "Data Storage"
        Flag -- "persists in" --> SDB["SDB (Metadata)"]
        Sign -- "loads from" --> SIG["Signature Files (.sig/.sdb)"]
    end
```
Sources: [libr/core/cmd_search.inc.c:90-137](), [libr/core/cmd_flag.inc.c:22-75](), [libr/core/cmd_zign.inc.c:5-27]()

---

