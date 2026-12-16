<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · page 3 Script (SCD) Subsystem · fetched 2026-11-16 -->

# Script (SCD) Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [extra/Makefile.am](extra/Makefile.am)
- [extra/xml2scd.c](extra/xml2scd.c)
- [src/g_re2/rdt_msg.c](src/g_re2/rdt_msg.c)
- [src/g_re2/rdt_msg.h](src/g_re2/rdt_msg.h)
- [src/g_re2/rdt_scd.c](src/g_re2/rdt_scd.c)
- [src/g_re2/rdt_scd.h](src/g_re2/rdt_scd.h)
- [src/g_re2/rdt_scd_dump.c](src/g_re2/rdt_scd_dump.c)
- [src/g_re2/rdt_scd_dump.h](src/g_re2/rdt_scd_dump.h)
- [src/g_re2/scd2.xml](src/g_re2/scd2.xml)
- [vs2005/Makefile.am](vs2005/Makefile.am)

</details>



## Purpose and Scope

The Script (SCD) subsystem manages the room bytecode and event logic for Resident Evil titles within `reevengi`. SCD scripts handle room initialization, door transitions, item placement, AOT (Area Of Trigger) logic, and runtime cutscene execution. This page provides a high-level overview of how SCD specifications are parsed from XML definitions, compiled into C code structures, and executed by per-game parsers.

For detailed technical implementations, refer to the child pages:
- [xml2scd Code Generator](#3.1)
- [Per-Game SCD Parsers and Disassemblers](#3.2)

Sources: `src/g_re2/scd2.xml:1-17`, `src/g_re2/rdt_scd.c:1-40`

---

## 3.1 xml2scd Code Generator

The SCD subsystem relies on XML schema definitions (such as `src/g_re2/scd2.xml`) that formally describe opcode identifiers, parameter types, enums, and structural layouts for each game variant. The build tooling utilizes a dedicated generator utility, `extra/xml2scd.c`, compiled with libxml2 via `extra/Makefile.am`, to translate these XML definitions into C headers and source files (`.gen.h` and `.gen.c`).

These generated artifacts supply opcode constant macros (e.g., `INST_DOOR_AOT_SET`), union type definitions (`script_inst_t`), length lookup tables, and disassembly structures used directly by the engine during runtime parsing and script dumps.

Title: SCD Code Generation Pipeline
```mermaid
graph TD
  XML[""src/g_re2/scd2.xml""] --> GEN[""extra/xml2scd.c""]
  GEN --> HEADERS[""rdt_scd_defs.gen.h""]
  GEN --> TYPES[""rdt_scd_types.gen.h""]
  GEN --> LENGTHS[""rdt_scd_lengths.gen.c""]
  HEADERS --> ENGINE[""src/g_re2/rdt_scd.c""]
  TYPES --> ENGINE
  LENGTHS --> ENGINE
```

For details, see [xml2scd Code Generator](#3.1).

Sources: `extra/xml2scd.c:1-108`, `extra/Makefile.am:1-12`, `src/g_re2/rdt_scd.c:36-54`

---

## 3.2 Per-Game SCD Parsers and Disassemblers

Each game module implements routines to initialize, decode, execute, and disassemble the bytecode embedded within room description (`RDT`) files. Initialization functions like `rdt2_scd_scriptInit` locate room script offsets from the RDT header and establish instruction pointers, while `rdt2_scd_scriptGetInstLen` references generated instruction-length tables to advance through the bytecode stream.

Instruction execution dispatches opcodes such as `INST_DOOR_AOT_SET` and `INST_ITEM_AOT_SET` to instantiate interactive room entities like doors and items (`[src/g_re2/rdt_scd.c:121-186]()`). Furthermore, text and message blocks are decoded via modules like `rdt2_msg_getText` to map custom character encodings and escape sequences to readable strings (`[src/g_re2/rdt_msg.c:57-158]()`).

Title: SCD Script Execution and Parsing Flow
```mermaid
graph TD
  RDT[""rdt2_header_t in room_t""] --> INIT[""rdt2_scd_scriptInit""]
  INIT --> GETLEN[""rdt2_scd_scriptGetInstLen""]
  GETLEN --> EXEC[""rdt2_scd_scriptExecInst""]
  EXEC --> DOOR[""addDoor / room_door_t""]
  EXEC --> ITEM[""addItem / room_item_t""]
  RDT --> DUMP[""rdt2_scd_scriptDump""]
  RDT --> MSG[""rdt2_msg_getText""]
```

For details, see [Per-Game SCD Parsers and Disassemblers](#3.2).

Sources: `src/g_re2/rdt_scd.c:56-186`, `src/g_re2/rdt_scd_dump.c:39-140`, `src/g_re2/rdt_msg.c:57-158`

---

