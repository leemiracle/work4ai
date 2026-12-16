<!-- source: DeepWiki mcp.deepwiki.com · repo miunasu/IDA-Skill · page 5 IDAPython API Reference · fetched 2026-11-16 -->

# IDAPython API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the IDAPython API used throughout the IDA-Skill toolkit. IDAPython is the Python scripting interface to IDA Pro's internal functions, enabling programmatic access to disassembly, decompilation, cross-references, and all other reverse engineering capabilities.

This page covers the API architecture, module organization, and usage patterns. For detailed documentation of specific core modules, see [Core Modules](#5.1). For an organized function index by category, see [API Function Index](#5.2).

**Sources:** [API.md:1-170](), [SKILL.md:83-136]()

---

## IDAPython Overview

IDAPython is the bridge between Python scripts and IDA Pro's C++ core engine. It provides:

- **Database Access**: Read/write to the IDB (IDA Database) file containing analysis results
- **Analysis APIs**: Control disassembly, decompilation, type inference, and cross-reference analysis
- **Manipulation APIs**: Rename functions, add comments, patch bytes, and modify structures
- **Utility Functions**: Iterate over functions, strings, instructions, and other program elements

All IDA-Skill tools ([init_analysis.py:1-200](), [exec_ida.py:1-150](), and integrated tools in [tools/]()) rely on IDAPython to interact with binaries loaded in IDA Pro.

```mermaid
graph TB
    subgraph "Tool Layer"
        InitAnalysis["init_analysis.py"]
        ExecIDA["exec_ida.py"]
        REAI["tools/reai.py"]
        FindCrypt["tools/findcrypt.py"]
        mkYARA["tools/mkyara.py"]
        Dump["tools/dump.py"]
        ExportCheck["tools/export_check.py"]
    end
    
    subgraph "IDAPython API Layer"
        HighLevel["High-Level APIs<br/>idc, idautils, ida_hexrays"]
        MidLevel["Mid-Level APIs<br/>ida_funcs, ida_bytes, ida_xref"]
        LowLevel["Core APIs<br/>ida_idaapi, ida_netnode, ida_ida"]
    end
    
    subgraph "IDA Pro Core"
        IDBDatabase[("IDB Database<br/>.i64 / .idb")]
        IDAEngine["IDA Analysis Engine<br/>idat64.exe"]
    end
    
    InitAnalysis --> HighLevel
    ExecIDA --> HighLevel
    REAI --> HighLevel
    FindCrypt --> MidLevel
    mkYARA --> MidLevel
    Dump --> MidLevel
    ExportCheck --> MidLevel
    
    HighLevel --> MidLevel
    MidLevel --> LowLevel
    
    LowLevel --> IDBDatabase
    IDBDatabase --> IDAEngine
    
    style HighLevel fill:#f9f9f9
    style MidLevel fill:#f0f0f0
    style LowLevel fill:#e8e8e8
```

**Diagram: IDAPython API Layered Architecture in IDA-Skill Context**

**Sources:** [API.md:1-170](), [SKILL.md:69-113](), Diagram 4 from high-level system architecture

---

## API Architecture

The IDAPython API is organized into three conceptual layers:

### Layer 1: Core Infrastructure (`ida_idaapi`, `ida_netnode`, `ida_ida`)

Provides fundamental types and database access:
- `ea_t`: Effective address type (64-bit or 32-bit depending on architecture)
- `BADADDR`: Invalid address constant
- `netnode`: Low-level key-value storage in IDB
- `inf_structure`: Global IDA configuration

### Layer 2: Analysis Modules (`ida_funcs`, `ida_bytes`, `ida_ua`, `ida_xref`)

Domain-specific analysis capabilities:
- Function identification and boundaries (`func_t`)
- Instruction decoding (`insn_t`, `op_t`)
- Byte-level operations (read, patch, create data)
- Cross-reference tracking (code and data references)

### Layer 3: High-Level Abstractions (`ida_hexrays`, `idc`, `idautils`)

Convenient interfaces for common tasks:
- Decompiler access (`cfunc_t`, pseudo-code AST)
- IDC-compatible wrapper functions
- Python iterators (`Functions()`, `Strings()`, `Heads()`)

**Sources:** [API.md:20-35](), [API.md:98-104](), [API.md:160-169]()

---

## Module Categories

IDAPython organizes its API into 14 functional categories:

| Category | Module Count | Primary Modules | Purpose |
|----------|--------------|-----------------|---------|
| **01_core** | 7 | `ida_idaapi`, `ida_netnode`, `ida_ida` | Database core and basic types |
| **02_disasm** | 4 | `ida_ua`, `ida_allins` | Instruction analysis and decoding |
| **03_bytes_data** | 5 | `ida_bytes`, `ida_nalt` | Byte-level operations and attributes |
| **04_names_xrefs** | 3 | `ida_name`, `ida_xref` | Symbol naming and cross-references |
| **05_functions** | 3 | `ida_funcs`, `ida_frame` | Function and stack frame analysis |
| **06_segments** | 3 | `ida_segment`, `ida_range` | Memory segment management |
| **07_types** | 2 | `ida_typeinf` | Type system (structs, enums, typedefs) |
| **08_decompiler** | 1 | `ida_hexrays` | Hex-Rays decompiler API |
| **09_debugger** | 3 | `ida_dbg`, `ida_idd` | Debugging capabilities |
| **10_ui** | 4 | `ida_kernwin`, `ida_graph` | User interface interaction |
| **11_loader** | 3 | `ida_loader`, `ida_diskio` | File loading and I/O |
| **12_analysis** | 3 | `ida_auto`, `ida_search` | Automated analysis control |
| **13_misc** | 6 | `ida_strlist`, `ida_expr` | Auxiliary utilities |
| **14_scripting** | 4 | `idc`, `idautils` | Scripting convenience layer |

**Sources:** [API.md:5-170]()

---

## Common Usage Patterns

The following diagram maps typical reverse engineering tasks to the IDAPython functions used to accomplish them, based on the quick reference provided in [SKILL.md:83-105]():

```mermaid
graph LR
    subgraph "Tasks"
        T1["Iterate all functions"]
        T2["Get function name"]
        T3["Rename symbol"]
        T4["Decompile function"]
        T5["List all strings"]
        T6["Get string content"]
        T7["Find references to address"]
        T8["Find references from address"]
        T9["Read memory bytes"]
        T10["Patch memory"]
    end
    
    subgraph "IDAPython Functions"
        F1["idautils.Functions()"]
        F2["idc.get_func_name(ea)"]
        F3["idc.set_name(ea, name)"]
        F4["ida_hexrays.decompile(ea)"]
        F5["idautils.Strings()"]
        F6["idc.get_strlit_contents(ea)"]
        F7["idautils.XrefsTo(ea)"]
        F8["idautils.XrefsFrom(ea)"]
        F9["ida_bytes.get_bytes(ea, size)"]
        F10["ida_bytes.patch_bytes(ea, data)"]
    end
    
    subgraph "Underlying Modules"
        M1["ida_funcs"]
        M2["ida_name"]
        M3["ida_hexrays"]
        M4["ida_strlist"]
        M5["ida_xref"]
        M6["ida_bytes"]
    end
    
    T1 --> F1
    T2 --> F2
    T3 --> F3
    T4 --> F4
    T5 --> F5
    T6 --> F6
    T7 --> F7
    T8 --> F8
    T9 --> F9
    T10 --> F10
    
    F1 --> M1
    F2 --> M1
    F3 --> M2
    F4 --> M3
    F5 --> M4
    F6 --> M4
    F7 --> M5
    F8 --> M5
    F9 --> M6
    F10 --> M6
```

**Diagram: Task-to-API Function Mapping**

**Sources:** [SKILL.md:83-105]()

---

## API Usage by IDA-Skill Tools

Different tools in the IDA-Skill suite leverage different API modules based on their functionality:

```mermaid
graph TB
    subgraph "Tools"
        InitAnalysis["init_analysis.py<br/>Initial Database Setup"]
        REAI["reai.py<br/>AI Semantic Analysis"]
        FindCrypt["findcrypt.py<br/>Crypto Detection"]
        mkYARA["mkyara.py<br/>Signature Generation"]
        Dump["dump.py<br/>Memory Export"]
        ExportCheck["export_check.py<br/>Export Analysis"]
    end
    
    subgraph "API Modules Used"
        idautils["idautils<br/>Functions(), Strings()"]
        idc["idc<br/>get_func_name(), get_inf_attr()"]
        ida_hexrays["ida_hexrays<br/>decompile()"]
        ida_funcs["ida_funcs<br/>get_func()"]
        ida_bytes["ida_bytes<br/>get_bytes()"]
        ida_segment["ida_segment<br/>get_first_seg()"]
        ida_xref["ida_xref<br/>XrefsTo()"]
        ida_name["ida_name<br/>set_name()"]
        ida_nalt["ida_nalt<br/>get_import_module_qty()"]
        ida_entry["ida_entry<br/>get_entry_ordinal()"]
        ida_search["ida_search<br/>find_binary()"]
    end
    
    InitAnalysis --> idautils
    InitAnalysis --> idc
    InitAnalysis --> ida_entry
    InitAnalysis --> ida_nalt
    InitAnalysis --> ida_hexrays
    
    REAI --> ida_hexrays
    REAI --> ida_funcs
    REAI --> ida_xref
    REAI --> ida_name
    REAI --> idautils
    
    FindCrypt --> ida_search
    FindCrypt --> ida_segment
    FindCrypt --> ida_bytes
    
    mkYARA --> ida_bytes
    mkYARA --> ida_funcs
    mkYARA --> ida_segment
    
    Dump --> ida_bytes
    Dump --> ida_segment
    Dump --> ida_funcs
    
    ExportCheck --> ida_entry
    ExportCheck --> ida_funcs
    ExportCheck --> idautils
    
    style InitAnalysis fill:#f9f9f9
    style REAI fill:#f9f9f9
    style FindCrypt fill:#f9f9f9
    style mkYARA fill:#f9f9f9
    style Dump fill:#f9f9f9
    style ExportCheck fill:#f9f9f9
```

**Diagram: API Module Usage by IDA-Skill Tools**

**Sources:** [tools/reai.py:1-500](), [tools/findcrypt.py:1-200](), [tools/mkyara.py:1-150](), [tools/dump.py:1-150](), [tools/export_check.py:1-150](), [tools/init_analysis.py:1-200]()

---

## Module Dependencies

The IDAPython modules have internal dependencies forming a hierarchical structure:

```mermaid
graph TB
    subgraph "High-Level Layer"
        ida_hexrays["ida_hexrays"]
        idautils["idautils"]
        idc["idc"]
    end
    
    subgraph "Mid-Level Layer"
        ida_funcs["ida_funcs"]
        ida_bytes["ida_bytes"]
        ida_xref["ida_xref"]
        ida_name["ida_name"]
        ida_strlist["ida_strlist"]
        ida_segment["ida_segment"]
        ida_typeinf["ida_typeinf"]
    end
    
    subgraph "Low-Level Layer"
        ida_ua["ida_ua"]
        ida_nalt["ida_nalt"]
        ida_entry["ida_entry"]
    end
    
    subgraph "Core Layer"
        ida_idaapi["ida_idaapi"]
        ida_netnode["ida_netnode"]
        ida_ida["ida_ida"]
        ida_pro["ida_pro"]
    end
    
    ida_hexrays --> ida_funcs
    ida_hexrays --> ida_typeinf
    idautils --> ida_funcs
    idautils --> ida_bytes
    idautils --> ida_segment
    idc --> ida_funcs
    idc --> ida_bytes
    
    ida_funcs --> ida_ua
    ida_funcs --> ida_name
    ida_bytes --> ida_nalt
    ida_bytes --> ida_netnode
    ida_segment --> ida_bytes
    ida_typeinf --> ida_idaapi
    
    ida_ua --> ida_idaapi
    ida_nalt --> ida_netnode
    ida_entry --> ida_netnode
    
    ida_netnode --> ida_idaapi
    ida_ida --> ida_idaapi
    ida_idaapi --> ida_pro
```

**Diagram: IDAPython Module Dependency Graph**

**Sources:** [API.md:22-104]()

---

## Key Concepts

### Effective Address (`ea_t`)

The fundamental address type in IDA, defined in `ida_idaapi`. All addresses in the analyzed binary are represented as `ea_t` values. The special constant `BADADDR` (typically `0xFFFFFFFFFFFFFFFF`) indicates an invalid address.

```python
ea = idc.get_inf_attr(idc.INF_START_EA)  # Get entry point
if ea != ida_idaapi.BADADDR:
    print(f"Entry point: {hex(ea)}")
```

### Netnode Storage (`ida_netnode`)

The IDB database uses a netnode system for persistent storage. Each netnode is a key-value store that can hold:
- **altval**: Alternative values (numeric data indexed by ea_t)
- **supval**: Supplementary values (binary data indexed by ea_t)
- **charval**: Character values (strings indexed by keys)
- **hashval**: Hash values (arbitrary key-value pairs)

This storage mechanism underpins all database operations.

### Structure Types

Key structures used throughout the API:

| Structure | Module | Purpose |
|-----------|--------|---------|
| `func_t` | `ida_funcs` | Function boundaries, attributes, and frame pointer |
| `insn_t` | `ida_ua` | Decoded instruction with operands |
| `op_t` | `ida_ua` | Instruction operand (register, immediate, memory) |
| `segment_t` | `ida_segment` | Memory segment with base, size, and permissions |
| `xref` | `ida_xref` | Cross-reference with source, target, and type |
| `cfunc_t` | `ida_hexrays` | Decompiled function with pseudo-code AST |
| `tinfo_t` | `ida_typeinf` | Type information (structure, function signature) |

**Sources:** [API.md:28-30](), [API.md:42-77](), [API.md:94-96](), [API.md:98-104]()

---

## Quick Reference by Use Case

### Function Analysis

| Task | API Call | Module |
|------|----------|--------|
| Iterate all functions | `idautils.Functions()` | idautils |
| Get function at address | `ida_funcs.get_func(ea)` | ida_funcs |
| Get function name | `idc.get_func_name(ea)` | idc |
| Get function bounds | `func.start_ea`, `func.end_ea` | ida_funcs |
| Decompile function | `ida_hexrays.decompile(ea)` | ida_hexrays |
| Rename function | `idc.set_name(ea, "new_name")` | idc |

### Cross-Reference Analysis

| Task | API Call | Module |
|------|----------|--------|
| Find who calls this | `idautils.XrefsTo(ea)` | idautils |
| Find what this calls | `idautils.XrefsFrom(ea)` | idautils |
| Get xref type | `xref.type` (e.g., `fl_CN` for call) | ida_xref |

### String Operations

| Task | API Call | Module |
|------|----------|--------|
| Iterate all strings | `idautils.Strings()` | idautils |
| Get string at address | `idc.get_strlit_contents(ea)` | idc |
| Get string type | `ida_nalt.get_str_type(ea)` | ida_nalt |

### Byte Operations

| Task | API Call | Module |
|------|----------|--------|
| Read bytes | `ida_bytes.get_bytes(ea, size)` | ida_bytes |
| Write/patch bytes | `ida_bytes.patch_bytes(ea, data)` | ida_bytes |
| Get byte value | `ida_bytes.get_byte(ea)` | ida_bytes |
| Get data type | `ida_bytes.get_flags(ea)` | ida_bytes |

### Segment Operations

| Task | API Call | Module |
|------|----------|--------|
| Get first segment | `ida_segment.get_first_seg()` | ida_segment |
| Get next segment | `ida_segment.get_next_seg(ea)` | ida_segment |
| Get segment by address | `ida_segment.getseg(ea)` | ida_segment |
| Iterate segment addresses | `idautils.Heads(seg.start_ea, seg.end_ea)` | idautils |

### Import/Export Analysis

| Task | API Call | Module |
|------|----------|--------|
| Get import count | `ida_nalt.get_import_module_qty()` | ida_nalt |
| Get import name | `ida_nalt.get_import_module_name(idx)` | ida_nalt |
| Get entry point count | `ida_entry.get_entry_qty()` | ida_entry |
| Get entry point | `ida_entry.get_entry(ordinal)` | ida_entry |

**Sources:** [SKILL.md:83-105](), [API.md:1-170]()

---

## API Documentation Structure

The complete IDAPython API documentation is organized in the `docs/` directory:

```
docs/
├── 01_core/          # Core infrastructure (ida_idaapi, ida_netnode, etc.)
├── 02_disasm/        # Disassembly engine (ida_ua, ida_allins)
├── 03_bytes_data/    # Byte operations (ida_bytes, ida_nalt)
├── 04_names_xrefs/   # Names and cross-references (ida_name, ida_xref)
├── 05_functions/     # Function analysis (ida_funcs, ida_frame)
├── 06_segments/      # Segment management (ida_segment)
├── 07_types/         # Type system (ida_typeinf)
├── 08_decompiler/    # Hex-Rays decompiler (ida_hexrays)
├── 09_debugger/      # Debugging APIs (ida_dbg)
├── 10_ui/            # User interface (ida_kernwin)
├── 11_loader/        # File loading (ida_loader)
├── 12_analysis/      # Auto-analysis (ida_auto, ida_search)
├── 13_misc/          # Miscellaneous (ida_strlist, ida_expr)
└── 14_scripting/     # Scripting layer (idc, idautils)
```

Each module has detailed documentation including:
- Function signatures and parameters
- Return value descriptions
- Usage examples
- Common patterns and best practices

For detailed module documentation, see:
- [Core Modules](#5.1) - Essential infrastructure modules
- [API Function Index](#5.2) - Searchable function reference organized by category

**Sources:** [API.md:1-170](), [docs/]()

---

## Integration with IDA-Skill Workflow

The typical IDA-Skill analysis workflow leverages IDAPython in these stages:

1. **Initialization** ([init_analysis.py]()): 
   - Uses `ida_nalt` for imports, `ida_entry` for exports, `idautils.Strings()` for strings
   - Uses `ida_hexrays.decompile()` for entry point pseudo-code

2. **Custom Analysis** ([exec_ida.py]()):
   - Executes arbitrary IDAPython code against the IDB
   - Provides full API access for custom queries

3. **Tool-Specific Operations**:
   - **REAI**: Uses `ida_hexrays` for decompilation, `ida_xref` for call graphs, `ida_name` for renaming
   - **FindCrypt**: Uses `ida_search` for pattern matching, `ida_bytes` for constant extraction
   - **mkYARA**: Uses `ida_bytes` for byte extraction, `ida_funcs` for function boundaries
   - **Dump**: Uses `ida_bytes` for memory dumps, `ida_segment` for segment iteration
   - **Export Check**: Uses `ida_entry` for export enumeration, `ida_funcs` for size analysis

All tools operate on the same IDB database through the unified IDAPython API, ensuring consistent analysis results.

**Sources:** [SKILL.md:12-113](), [tools/init_analysis.py:1-200](), [tools/exec_ida.py:1-150]()

---

