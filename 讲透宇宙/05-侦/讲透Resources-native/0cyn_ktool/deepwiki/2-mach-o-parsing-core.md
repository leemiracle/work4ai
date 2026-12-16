<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · page 2 Mach-O Parsing Core · fetched 2026-11-16 -->

# Mach-O Parsing Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/ktool/image.py](src/ktool/image.py)
- [src/ktool/loader.py](src/ktool/loader.py)
- [src/ktool/macho.py](src/ktool/macho.py)

</details>



The Mach-O Parsing Core is responsible for taking raw binary streams on disk or in memory and transforming them into structured, queryable programmatic representations within `ktool`. This pipeline handles container dispatch (FAT vs. THIN binaries), container slicing, structural header parsing, virtual address mapping, and load command processing. 

The overall transformation pipeline is illustrated below:

```mermaid
graph TD
    subgraph "Binary Ingestion"
        Bytes["Raw File Bytes"] --> MachOFileNode["MachOFile [src/ktool/macho.py:109]"]
        MachOFileNode --> Check{"Header Magic"}
        Check -->|FAT| FatBranch["fat_header & fat_arch"]
        Check -->|THIN| ThinBranch["Thin Slice"]
        FatBranch --> SliceNode["SlicedBackingFile [src/ktool/macho.py:91]"]
        ThinBranch --> SliceNode
    end
    subgraph "Loading & Model Construction"
        SliceNode --> LoaderNode["MachOImageLoader.load [src/ktool/loader.py:32]"]
        LoaderNode --> Dispatch["Load Command Dispatcher"]
        Dispatch --> VMNode["VM / MisalignedVM [src/ktool/image.py:17]"]
        Dispatch --> Syms["SymbolTable & ExportTrie"]
        VMNode --> ImageModel["Image Object [src/ktool/image.py]"]
        Syms --> ImageModel
    end
```
Sources: `src/ktool/macho.py:109-149`, `src/ktool/loader.py:32-69`, `src/ktool/image.py:17-114`

---

## 2.1. File Format Primitives (macho.py)

At the lowest level of the parsing stack, `BackingFile` [src/ktool/macho.py:36-90] wraps standard binary streams or memory maps (`mmap`), offering safe slicing, endian-aware integer reading, and byte-level writes. When dealing with multi-architecture FAT binaries, `MachOFile` [src/ktool/macho.py:109-149] inspects magic numbers to instantiate `SlicedBackingFile` [src/ktool/macho.py:91-108] instances for each target architecture slice.

Containers are further parsed into logical components such as `MachOImageHeader`, `Segment`, and `Section` [src/ktool/macho.py:164-210], which expose bounds and attributes of load commands. This layer also provides utilities for load command mutation and structural serialization.

For detailed information on binary primitives, slicing helpers, and low-level struct reading, see [File Format Primitives (macho.py)](#2.1).

Sources: `src/ktool/macho.py:36-210`

---

## 2.2. Image Loader (loader.py)

Once a binary slice is isolated, `MachOImageLoader.load()` [src/ktool/loader.py:32-69] acts as the primary orchestration engine, mimicking parts of the dynamic linker (`dyld`). It iterates through the loaded image's command stream via `_parse_load_commands()` [src/ktool/loader.py:72-169], dispatching handlers for segments, binding info, export tries, chained fixups, and symbol tables.

The loader constructs `SymbolTable` instances, parses compressed binding opcodes, traverses export tries, and resolves function start addresses.

For detailed documentation on the loading pipeline, symbol table parsing, and fixup processing, see [Image Loader (loader.py)](#2.2).

Sources: `src/ktool/loader.py:32-169`

---

## 2.3. Image Model & VM Translation

The end-product of the parsing pipeline is an `Image` object. Because Mach-O binaries use virtual memory addresses (`vmaddr`) that do not directly map to file offsets without accounting for segment layouts, `ktool` implements a page-table based virtual memory translation engine (`VM` and `MisalignedVM`) [src/ktool/image.py:17-189].

This subsystem bridges virtual memory coordinates to physical file locations, manages imports and exports via `LinkedImage`, and supports binary patching and reload semantics.

```mermaid
graph LR
    subgraph "Translation Subsystem"
        ImageObj["Image [src/ktool/image.py]"] --> VMSub["VM Class [src/ktool/image.py:17]"]
        VMSub --> MapPages["map_pages() [src/ktool/image.py:103]"]
        MapPages --> Translate["translate(address) [src/ktool/image.py:62]"]
        Translate --> Fallback["MisalignedVM [src/ktool/image.py:118]"]
    end
```
Sources: `src/ktool/image.py:17-189`

For comprehensive details on virtual memory mapping, translation fallback mechanisms, and the high-level `Image` structure, see [Image Model & VM Translation](#2.3).

Sources: `src/ktool/image.py:1-507`

---

