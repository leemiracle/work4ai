<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/darter · page 4 Disassembly and Code Analysis (darter.asm) · fetched 2026-11-16 -->

# Disassembly and Code Analysis (darter.asm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/asm/base.py](darter/asm/base.py)

</details>



The `darter.asm` module provides utilities for disassembling native compiled instructions inside Dart AOT snapshots (specifically targeting `Code` objects) and analyzing native references (`nref`). By utilizing the Capstone disassembly engine alongside architecture-specific backends, `darter` extracts instruction streams, identifies function calls, and traces object loads from global object pools.

For detailed information on the specific APIs and backend implementations, refer to the child pages:
- [Common ASM API](#4.1)
- [Architecture Backends](#4.2)

---

## Overview of Disassembly and Native References

The disassembly subsystem bridges raw binary instruction streams found in Dart AOT compiled binaries (such as `libapp.so`) with the high-level VM heap graph. It resolves architectural differences, iterates over instructions using Capstone, and extracts pattern-matched references back to global object pools or code targets [darter/asm/base.py:43-80]().

The analysis pipeline processes `Code` objects, disassembles their instruction blocks, and populates bidirectional links (`nrefs` on code objects and `nsrc` on target heap objects) [darter/asm/base.py:82-137]().

```mermaid
graph TD
    Snapshot["Snapshot Object"] -->|getrefs('Code')| CodeObj["Code Objects"]
    CodeObj -->|darter/asm/base.py:disasm_code| CapstoneEngine["Capstone Engine (make_engine)"]
    CapstoneEngine -->|Instruction Ops| PatternMatching["Pattern Matching (match_nref)"]
    PatternMatching -->|analyze_native_references| RawResults["Raw Native References"]
    RawResults -->|populate_native_references| BidirectionalLinks["Bidirectional Links (nrefs / nsrc)"]

    subcode1["darter/asm/base.py"]
    subcode2["darter/asm/_arm.py / _arm64.py"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [darter/asm/base.py:43-137]() [darter/asm/base.py:6-9]() *

---

## 4.1 Common ASM API

The common ASM API layer (`darter/asm/base.py`) defines architecture-agnostic entry points for engine creation, instruction disassembly, and native reference population. It dispatches architecture queries to the appropriate backend module based on the target snapshot's settings [darter/asm/base.py:11-21]().

For a complete breakdown of `make_engine`, `disasm_code`, `analyze_native_references`, and `populate_native_references`, see [Common ASM API](#4.1).

```mermaid
graph TD
    BaseAPI["darter/asm/base.py"] --> FindArch["_find_arch_module()"]
    BaseAPI --> MakeEngine["make_engine()"]
    BaseAPI --> DisasmCode["disasm_code()"]
    BaseAPI --> AnalyzeNRef["analyze_native_references()"]
    BaseAPI --> PopulateNRef["populate_native_references()"]

    FindArch --> ArchMods["_arm, _arm64, _ia32, _x64"]
    AnalyzeNRef --> MatchNRef["match_nref()"]
```
*Sources: [darter/asm/base.py:1-137]() *

---

## 4.2 Architecture Backends

Architecture-specific modules under `darter/asm/` handle the low-level details of CPU instruction decoding and pattern matching. Each backend implements support checks, Capstone engine initialization parameters (such as thumb mode configuration), and instruction pattern matching rules (`match_nref`) to detect registry loads and function calls [darter/asm/base.py:61-79]().

For detailed information on individual architecture implementations (`_arm`, `_arm64`, `_ia32`, and `_x64`), see [Architecture Backends](#4.2).

```mermaid
graph TD
    ArchDispatcher["darter/asm/base.py:_find_arch_module"] --> ARM["darter/asm/_arm.py"]
    ArchDispatcher --> ARM64["darter/asm/_arm64.py"]
    ArchDispatcher --> IA32["darter/asm/_ia32.py"]
    ArchDispatcher --> X64["darter/asm/_x64.py"]

    ARM --> SupportsARM["supports() & make_engine() & match_nref()"]
    ARM64 --> SupportsARM64["supports() & make_engine() & match_nref()"]
    IA32 --> SupportsIA32["supports() & make_engine()"]
    X64 --> SupportsX64["supports() & make_engine()"]
```
*Sources: [darter/asm/base.py:9-27]() [darter/asm/base.py:61-72]()*

---

