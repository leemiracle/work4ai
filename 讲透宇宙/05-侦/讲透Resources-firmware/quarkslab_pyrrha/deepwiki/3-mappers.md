<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/pyrrha · page 3 Mappers · fetched 2026-11-16 -->

# Mappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/mappers/__init__.py](src/pyrrha_mapper/mappers/__init__.py)
- [src/pyrrha_mapper/mappers/decomp_mapper.py](src/pyrrha_mapper/mappers/decomp_mapper.py)
- [src/pyrrha_mapper/mappers/decomp_objects.py](src/pyrrha_mapper/mappers/decomp_objects.py)
- [src/pyrrha_mapper/mappers/imports_mapper.py](src/pyrrha_mapper/mappers/imports_mapper.py)
- [src/pyrrha_mapper/mappers/intercg_mapper.py](src/pyrrha_mapper/mappers/intercg_mapper.py)

</details>



## Purpose and Scope

The mapper subsystem, located in `src/pyrrha_mapper/mappers/`, is responsible for analyzing firmware filesystems, binaries, symlinks, cross-binary calls, and decompiled functions to construct a cartography database via Numbat (`SourcetrailDB`). This page provides a high-level architectural overview of the shared mapper pipeline (`discover -> parse -> resolve -> record`), dry-run execution modes, and parallel processing strategies. 

For detailed technical specifications, consult the child pages:
- [Filesystem Imports Mapper (fs)](#3.1)
- [Inter-Image Call Graph Mapper (fs-cg)](#3.2)
- [Decompilation Mapper (decomp)](#3.3)
- [Data Models](#3.4)

Sources: [src/pyrrha_mapper/mappers/__init__.py:1-34]()

---

## The Shared Mapping Pipeline

Pyrrha mappers operate on a uniform four-phase pipeline: discovery, parsing, resolution, and recording. While individual mappers focus on different levels of granularity (from structural filesystem metadata to deep decompilation call graphs), they share this common lifecycle managed by classes such as `FileSystemImportsMapper`, `InterImageCGMapper`, and `DecompilMapper`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FileSystemDiscovery"] --> B["BinaryParsing"]
        B --> C["CrossBinaryResolution"]
        C --> D["DatabaseRecording"]
    end
    subgraph "CodeEntitySpace"
        A --> E["FileSystemImportsMapper.is_binary_supported"]
        B --> F["IDABinaryParser.load_binary"]
        C --> G["InterImageCGMapper.load_binary"]
        D --> H["FileSystemImportsMapper.record_binary_in_db"]
    end
```
*Figure 1: Mapping pipeline bridging natural language phases to code entities.*

Sources: [src/pyrrha_mapper/mappers/imports_mapper.py:63-109](), [src/pyrrha_mapper/mappers/intercg_mapper.py:146-206](), [src/pyrrha_mapper/mappers/intercg_bin_loader.py:1-50]()

1. **Discover**: Traverse the target root directory to isolate valid ELF and PE binaries, tracking symlinks and structural directories into a `FileSystem` data model [src/pyrrha_mapper/mappers/imports_mapper.py:84-86]().
2. **Parse**: Extract symbols, exported functions, sections, and import dependencies using LIEF or disassembler backend interfaces (`IDA` / `Ghidra`) [src/pyrrha_mapper/mappers/imports_mapper.py:16-17]().
3. **Resolve**: Apply heuristics for SONAME handling, symlink chain resolution, symbol demangling, and cross-binary import matching (`ResolveDuplicateOption`) [src/pyrrha_mapper/mappers/imports_mapper.py:40]()].
4. **Record**: Persist the resolved entities and references into the Numbat database using typed nodes (`class`, `typedef`, `method`, `field`) [src/pyrrha_mapper/mappers/imports_mapper.py:90-94]().

---

## Dry-Run Mode and Parallelism

### Dry-Run Mode
Mappers support a dry-run execution mode (`dry_run_mode`) which is automatically activated if no `SourcetrailDB` instance is supplied to the mapper constructor [src/pyrrha_mapper/mappers/imports_mapper.py:87-88](). In dry-run mode:
- Database recording calls are safely bypassed [src/pyrrha_mapper/mappers/imports_mapper.py:130-131]().
- Intermediate data models (`FileSystem`, `Binary`, `Symbol`, `Symlink`) are fully constructed and returned or serialized (e.g., to `.fs.json` files) [src/pyrrha_mapper/mappers/intercg_mapper.py:149]()].

### Parallelism
To handle large firmware images efficiently, map and load operations across multiple binaries leverage Python's `multiprocessing` primitives, utilizing worker processes and managed queues (`Queue`, `get_context`) to parse binaries concurrently [src/pyrrha_mapper/mappers/imports_mapper.py:25]().

Sources: [src/pyrrha_mapper/mappers/imports_mapper.py:87-123](), [src/pyrrha_mapper/mappers/intercg_mapper.py:146-150]()

---

## Subsystem Architecture

```mermaid
graph TD
    subgraph "MapperHierarchy"
        FS["FileSystemImportsMapper"] -->|inherits| InterCG["InterImageCGMapper"]
        Decomp["DecompilMapper"] -->|backend subclass| IdaDecomp["IdaDecompilMapper"]
        Decomp -->|backend subclass| GhidraDecomp["GhidraDecompilMapper"]
    end
    subgraph "DataLayer"
        FS --> Objects["objects.py (Binary, Symbol, Symlink, FileSystem)"]
        Decomp --> DecompObjects["decomp_objects.py (ExportedDecompilation, ExportedFunction)"]
    end
```
*Figure 2: Inheritance and object relationships within the mapper subsystem.*

Sources: [src/pyrrha_mapper/mappers/__init__.py:17-21](), [src/pyrrha_mapper/mappers/imports_mapper.py:63](), [src/pyrrha_mapper/mappers/intercg_mapper.py:146](), [src/pyrrha_mapper/mappers/decomp_mapper.py:109]()

---

## Child Pages Reference

For detailed documentation on specific mappers and data structures, refer to the following child pages:
- **[Filesystem Imports Mapper (fs)](#3.1)**: Covers `FileSystemImportsMapper`, LIEF parsing, symlink/SONAME resolution, and import heuristics.
- **[Inter-Image Call Graph Mapper (fs-cg)](#3.2)**: Covers `InterImageCGMapper`, cross-binary callee resolution, ignore lists, template-arg stripping, and binary loaders (`intercg_bin_loader.py`).
- **[Decompilation Mapper (decomp)](#3.3)**: Covers `DecompilMapper`, IDA/Ghidra subclasses, function/source indexing, and thunk collapsing.
- **[Data Models](#3.4)**: Covers Pydantic serialization models in `objects.py` and `decomp_objects.py`.

Sources: [src/pyrrha_mapper/mappers/__init__.py:1-34]()

---

