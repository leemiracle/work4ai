<!-- source: DeepWiki mcp.deepwiki.com · repo cellebrite-labs/ghidra-rpc · page 4 RPC Tool Modules · fetched 2026-11-16 -->

# RPC Tool Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [ghidra_rpc/server/tools/__init__.py](ghidra_rpc/server/tools/__init__.py)
- [ghidra_rpc/server/tools/search.py](ghidra_rpc/server/tools/search.py)

</details>



The `ghidra_rpc/server/tools/` package contains the domain-specific handler families that expose Ghidra's programmatic APIs over the JSON-RPC wire protocol. Each tool module registers its command handlers during daemon startup via `ghidra_rpc/server/tools/__init__.py:9-26` (`register_all_tools`), mapping RPC method names directly to internal Python handler functions backed by PyGhidra and Ghidra's Flat API.

```mermaid
graph TD
    sub5[""Server Initialization""]
    sub5 -->|Calls| reg[""register_all_tools()""]
    reg -->|Imports| mod1[""ghidra_rpc/server/tools/analysis.py""]
    reg -->|Imports| mod2[""ghidra_rpc/server/tools/decompiler.py""]
    reg -->|Imports| mod3[""ghidra_rpc/server/tools/search.py""]
    reg -->|Imports| mod4[""ghidra_rpc/server/tools/xrefs.py""]
    reg -->|Imports| mod5[""ghidra_rpc/server/tools/modifications.py""]
    reg -->|Imports| mod6[""ghidra_rpc/server/tools/memory.py""]
    reg -->|Imports| mod7[""ghidra_rpc/server/tools/disassembly.py""]
    reg -->|Imports| mod8[""ghidra_rpc/server/tools/version_tracking.py""]
    mod1 -->|Registers| h1[""register_handler()""]
    mod2 -->|Registers| h2[""register_handler()""]
    mod3 -->|Registers| h3[""register_handler()""]
    mod4 -->|Registers| h4[""register_handler()""]
    mod5 -->|Registers| h5[""register_handler()""]
    mod6 -->|Registers| h6[""register_handler()""]
    mod7 -->|Registers| h7[""register_handler()""]
    mod8 -->|Registers| h8[""register_handler()""]
```
*Figure 4.1: Tool Module Registration Architecture bridging system initialization to individual handler modules.*

Sources: `ghidra_rpc/server/tools/__init__.py:9-26`

---

## 4.1 Analysis & Program Queries

The analysis module (`analysis.py`) handles foundational program inspection tasks. It implements loading binaries into active projects, querying binary metadata (architecture, bitness, executable format), listing functions with address boundaries, scanning import and export tables, listing relocation entries, and inspecting valid calling conventions for the target architecture.

For details, see [Analysis & Program Queries](#4.1).

Sources: `ghidra_rpc/server/tools/__init__.py:9-12`

---

## 4.2 Decompilation & Search

The decompiler module (`decompiler.py`) wraps Ghidra's DecompInterface to translate machine instructions into pseudo-C code, supporting advanced options such as timeout bounding, class filters, pagination, and regex scanning across multiple functions (`_handle_search_decompiled`). Complementing it, the search module (`search.py`) implements pattern-matching utilities for memory bytes (`_handle_find_bytes` in `ghidra_rpc/server/tools/search.py:87-170`), string literals, and symbol normalization (`_normalize_symbol_query` in `ghidra_rpc/server/tools/search.py:13-24`).

```mermaid
graph TD
    sub6[""Client Search Request""] -->|Payload| dispatcher[""server/main.py Dispatcher""]
    dispatcher -->|Routes to| searchMod[""ghidra_rpc/server/tools/search.py""]
    searchMod -->|Normalizes Pattern| norm[""_normalize_byte_pattern()""]
    norm -->|Executes Regex| findBytes[""FlatProgramAPI.findBytes()""]
    findBytes -->|Reads Context| getBytes[""FlatProgramAPI.getBytes()""]
    getBytes -->|Returns Matches| clientResp[""JSON Response Envelope""]
```
*Figure 4.2: Byte Search Execution Path showing how search requests route through the dispatcher to `search.py` helper routines.*

Sources: `ghidra_rpc/server/tools/search.py:87-170`, `ghidra_rpc/server/tools/__init__.py:12-13`

For details, see [Decompilation & Search](#4.2).

---

## 4.3 Disassembly, CFG & Memory

Modules in this group give direct insight into raw machine code and program memory structures. The `disassembly.py` module queries instruction listings, `cfg.py` constructs basic block graphs and extracts high/low P-code representations, `memory.py` enables reading and writing raw byte buffers and inspecting the program memory map, and `cpp.py` targets C++ object layouts by parsing virtual function tables (vtables).

For details, see [Disassembly, CFG & Memory](#4.3).

Sources: `ghidra_rpc/server/tools/__init__.py:17-19`, `ghidra_rpc/server/tools/__init__.py:21`, `ghidra_rpc/server/tools/__init__.py:25`

---

## 4.4 Cross-References & Navigation

The cross-reference subsystem (`xrefs.py`) tracks data and code references (`xrefs_to`, `xrefs_from`), including multi-binary cross-program resolution via the `--all-binaries` flag. The navigation module (`navigation.py`) manages program counter location and cursor redirection (`goto`).

For details, see [Cross-References & Navigation](#4.4).

Sources: `ghidra_rpc/server/tools/__init__.py:14-15`

---

## 4.5 Program Modifications & Data Types

The modifications module (`modifications.py`) provides write operations for reversing workflows: symbol renaming, function signature updates, label assignment, comment modification, variable retyping, and batch editing. The data types module (`data_types.py`) manages complex composite types including structures, unions, enumerations, and equates.

For details, see [Program Modifications & Data Types](#4.5).

Sources: `ghidra_rpc/server/tools/__init__.py:16`, `ghidra_rpc/server/tools/__init__.py:19`

---

## 4.6 Annotations: Bookmarks, Tags, Processor Context

This family deals with analyst metadata and processor-specific states. `bookmarks.py` handles setting, listing, and removing analyst bookmarks; `tags.py` organizes functions via custom tags; and `processor_context.py` manages execution state context flags like ARM/Thumb (`TMode`) switches and register-context modifications.

For details, see [Annotations: Bookmarks, Tags, Processor Context](#4.6).

Sources: `ghidra_rpc/server/tools/__init__.py:20`, `ghidra_rpc/server/tools/__init__.py:22`, `ghidra_rpc/server/tools/__init__.py:24`

---

## 4.7 Version Tracking & Diffing

The version tracking module (`version_tracking.py`) exposes Ghidra's Version Tracking and BSim capabilities. It uses `VTSessionDB` to manage matching sessions, apply built-in correlators, match individual functions, decompile binary pairs, and compute granular function diffs.

For details, see [Version Tracking & Diffing](#4.7).

Sources: `ghidra_rpc/server/tools/__init__.py:23`

---

