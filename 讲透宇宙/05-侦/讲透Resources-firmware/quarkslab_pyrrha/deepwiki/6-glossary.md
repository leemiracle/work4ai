<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/pyrrha · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/pyrrha_mapper/__init__.py](src/pyrrha_mapper/__init__.py)
- [src/pyrrha_mapper/backend/__init__.py](src/pyrrha_mapper/backend/__init__.py)
- [src/pyrrha_mapper/backend/base.py](src/pyrrha_mapper/backend/base.py)
- [src/pyrrha_mapper/backend/ida.py](src/pyrrha_mapper/backend/ida.py)
- [src/pyrrha_mapper/exceptions.py](src/pyrrha_mapper/exceptions.py)
- [src/pyrrha_mapper/mappers/decomp_mapper.py](src/pyrrha_mapper/mappers/decomp_mapper.py)
- [src/pyrrha_mapper/mappers/imports_mapper.py](src/pyrrha_mapper/mappers/imports_mapper.py)
- [src/pyrrha_mapper/mappers/intercg_bin_loader.py](src/pyrrha_mapper/mappers/intercg_bin_loader.py)
- [src/pyrrha_mapper/types.py](src/pyrrha_mapper/types.py)

</details>



## Purpose and Scope
This page defines Pyrrha-specific terminology, architectural abstractions, and domain jargon used across the codebase and documentation. Each entry links directly to its implementation or defining modules, bridging natural language concepts to concrete code entities.

---

## 1. Core Architecture and Subsystem Terms

### Mapper
A high-level pipeline controller responsible for discovering artifacts, analyzing them (via LIEF or disassemblers), resolving cross-references, and recording entities into a Numbat database or an in-memory data model.
- **Code Pointers:** `FileSystemImportsMapper` [src/pyrrha_mapper/mappers/imports_mapper.py:63-77](), `DecompilMapper` [src/pyrrha_mapper/mappers/decomp_mapper.py:109-119]().

### Backend
An abstraction layer that decouples mappers from specific disassembler implementations (such as IDA Pro or Ghidra). It provides a unified contract (`func_addrs`, `func_type`, `func_decompiled`, etc.) for querying functions, call graphs, and imports.
- **Code Pointers:** `Backend` base interface [src/pyrrha_mapper/backend/base.py:25-36](), `IDA` [src/pyrrha_mapper/backend/ida.py:28-48](), `Ghidra`.

### Dry-Run Mode
An execution mode triggered when no Numbat database (`.srctrldb`) is supplied. In this mode, mappers build internal Pydantic models (`FileSystem`, `Binary`) without writing to disk or database targets.
- **Code Pointers:** `FileSystemImportsMapper.dry_run_mode` [src/pyrrha_mapper/mappers/imports_mapper.py:110-123]().

### Numbat / Sourcetrail DB (`.srctrldb` / `.srctrlprj`)
The graph database backend used to store code navigation entities (classes, methods, files, global variables) and references (calls, imports, inheritances) for visualization in NumbatUI.
- **Code Pointers:** `SourcetrailDB` integration across `FileSystemImportsMapper` [src/pyrrha_mapper/mappers/imports_mapper.py:89-95]() and `DecompilMapper` [src/pyrrha_mapper/mappers/decomp_mapper.py:112-124]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    A["Mapper"]
    B["Backend"]
    C["Dry-Run Mode"]
    D["Numbat DB"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    E["FileSystemImportsMapper [src/pyrrha_mapper/mappers/imports_mapper.py:63-77]"]
    F["Backend [src/pyrrha_mapper/backend/base.py:25-36]"]
    G["_dry_run property [src/pyrrha_mapper/mappers/imports_mapper.py:110-123]"]
    H["SourcetrailDB [src/pyrrha_mapper/mappers/decomp_mapper.py:25-25]"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```

*Sources:* `src/pyrrha_mapper/mappers/imports_mapper.py:63-123`, `src/pyrrha_mapper/backend/base.py:25-36`, `src/pyrrha_mapper/mappers/decomp_mapper.py:25-124`.

---

## 2. Binary Analysis and Address Jargon

### Parser Space
The native address space used by the underlying disassembly engine (IDA Pro, Ghidra), which may differ from file offsets or LIEF virtual addresses (e.g., relative vs. absolute virtual addresses).
- **Code Pointers:** `FuncData` docstring [src/pyrrha_mapper/mappers/decomp_mapper.py:51-56]() and [src/pyrrha_mapper/mappers/intercg_bin_loader.py:31-36](), `BinaryParser` [src/pyrrha_mapper/mappers/intercg_bin_loader.py:93-110]().

### ET_REL
An ELF relocatable object file type (`ET_REL`) where addresses are section-relative rather than linked virtual addresses. LIEF export addresses require specialized handling during inter-image call graph parsing.
- **Code Pointers:** `BinaryParser` initialization checks [src/pyrrha_mapper/mappers/intercg_bin_loader.py:122-127]().

### Thunk / PLT Stub
A small, generated code stub (such as a Procedure Linkage Table entry) that performs an indirect jump to an external or internal target function. Thunks carry no independent source code and are typically collapsed or bypassed so callers point directly to the resolved target.
- **Code Pointers:** `forwarded_target_addr` [src/pyrrha_mapper/mappers/decomp_mapper.py:136-164](), `func_thunk_target` [src/pyrrha_mapper/backend/base.py:73-93]().

### SONAME
Shared Object Name (`DT_SONAME` dynamic tag in ELF binaries). Pyrrha indexes binaries by their `DT_SONAME` to ensure that cross-binary import resolution succeeds even when filesystem symlinks are absent or broken.
- **Code Pointers:** CHANGELOG v2.0.0 features [CHANGELOG.md:49-49]().

### Synthetic Name
Automated, tool-generated fallback names assigned by disassemblers when no symbol is present (e.g., `FUN_<HEX>`, `sub_<HEX>`, `_INIT_<N>`, `_FINI_<N>`). These are matched by regular expressions to prevent misinterpreting trampoline destinations.
- **Code Pointers:** `_SYNTHETIC_FUNC_NAME_RE` [src/pyrrha_mapper/mappers/intercg_bin_loader.py:88-90]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    A["Parser Space Address"]
    B["Relocatable File (ET_REL)"]
    C["Thunk / PLT Stub"]
    D["SONAME"]
    E["Synthetic Name"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    F["FuncData [src/pyrrha_mapper/mappers/decomp_mapper.py:51-56]"]
    G["_is_relocatable [src/pyrrha_mapper/mappers/intercg_bin_loader.py:103-105]"]
    H["forwarded_target_addr [src/pyrrha_mapper/mappers/decomp_mapper.py:136-164]"]
    I["DT_SONAME index [CHANGELOG.md:49-49]"]
    J["_SYNTHETIC_FUNC_NAME_RE [src/pyrrha_mapper/mappers/intercg_bin_loader.py:88-90]"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```

*Sources:* `src/pyrrha_mapper/mappers/decomp_mapper.py:51-164`, `src/pyrrha_mapper/mappers/intercg_bin_loader.py:31-105`, `CHANGELOG.md:49-49`.

---

## 3. Data Models and Type Enumerations

### FuncType
An enumeration categorizing functions into distinct operational types: `IMPORTED`, `LIBRARY`, `NORMAL`, and `THUNK`. This governs whether a function is decompiled or bypassed.
- **Code Pointers:** `FuncType` [src/pyrrha_mapper/types.py:39-45]().

### ResolveDuplicateOption
An enumeration defining the conflict-resolution strategy when symbol or library import collisions occur across the filesystem. Supports `IGNORE`, `ARBITRARY`, and `INTERACTIVE` modes.
- **Code Pointers:** `ResolveDuplicateOption` [src/pyrrha_mapper/types.py:31-37]().

### FileSystem / Binary / Symbol / Symlink
Core Pydantic data models representing structural filesystem elements and binary metadata parsed during the mapping phase.
- **Code Pointers:** `objects.py` exports [src/pyrrha_mapper/__init__.py:19-23](), `FileSystemImportsMapper` [src/pyrrha_mapper/mappers/imports_mapper.py:86-86]().

### ExportedDecompilation
A Pydantic serialization model for dumping and loading decompilation outputs and function call graphs as JSON artifacts.
- **Code Pointers:** `ExportedDecompilation` [src/pyrrha_mapper/mappers/decomp_objects.py] (referenced in CHANGELOG.md [CHANGELOG.md:51-51]()).

*Sources:* `src/pyrrha_mapper/types.py:31-45`, `src/pyrrha_mapper/__init__.py:19-23`, `CHANGELOG.md:51-51`.

---

## 4. Resolution and Filtering Controls

### IGNORE_LIST
A predefined set of boilerplate, compiler-generated, or runtime-support function names (such as initialization stubs or standard runtime hooks) that are filtered out during inter-image call graph resolution to reduce graph noise.
- **Code Pointers:** Inter-image call graph ignore list filtering logic.

### Unindexed Symbol
A symbol that is not recorded as a primary indexed definition in the main code navigation hierarchy, but is instead placed in a specialized category (such as the `Imports` category) so incoming cross-binary calls remain valid and visible in NumbatUI.
- **Code Pointers:** `record_function` import handling [src/pyrrha_mapper/mappers/decomp_mapper.py:168-173]().

*Sources:* `src/pyrrha_mapper/mappers/decomp_mapper.py:168-173`.