<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · extra page Mach-O, Blob, IHex, and SREC Parsers · fetched 2026-11-16 -->

# Mach-O, Blob, IHex, and SREC Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/parsers/blob.py](vivisect/parsers/blob.py)
- [vivisect/parsers/ihex.py](vivisect/parsers/ihex.py)
- [vivisect/parsers/macho.py](vivisect/parsers/macho.py)
- [vivisect/parsers/pe.py](vivisect/parsers/pe.py)
- [vivisect/parsers/srec.py](vivisect/parsers/srec.py)
- [vivisect/tests/helpers.py](vivisect/tests/helpers.py)
- [vivisect/tests/testmacho.py](vivisect/tests/testmacho.py)
- [vivisect/tests/testsrec.py](vivisect/tests/testsrec.py)
- [vstruct/defs/ihex.py](vstruct/defs/ihex.py)
- [vstruct/defs/macho/__init__.py](vstruct/defs/macho/__init__.py)
- [vstruct/defs/macho/const.py](vstruct/defs/macho/const.py)
- [vstruct/defs/macho/fat.py](vstruct/defs/macho/fat.py)
- [vstruct/defs/macho/loader.py](vstruct/defs/macho/loader.py)
- [vstruct/defs/macho/signing.py](vstruct/defs/macho/signing.py)
- [vstruct/defs/srec.py](vstruct/defs/srec.py)
- [vstruct/qt/__init__.py](vstruct/qt/__init__.py)

</details>



This page covers the specialized parsers within Vivisect for handling Apple Mach-O binaries (including Fat/Universal binaries), raw firmware "blobs", Intel HEX (IHex), and Motorola S-Record (SRec) formats. These parsers translate raw file structures into the unified Vivisect workspace model, mapping memory segments, identifying entry points, and configuring architecture-specific metadata.

## Mach-O Parser

The Mach-O parser handles Apple's executable format, supporting both single-architecture files and "Fat" (Universal) binaries. It utilizes `vstruct` definitions to navigate the complex load command structure.

### Fat Binary Handling
If a file contains the "Fat" magic bytes (`0xcafebabe` or `0xbebafeca`), the parser invokes `checkFatMagicAndTrunc` [vivisect/parsers/macho.py:50-83](). This function inspects the `fat_header` [vstruct/defs/macho/fat.py:6-11]() and iterates through available architectures. Users must specify the target architecture via the configuration `vw.config.viv.parsers.macho.fatarch` [vivisect/parsers/macho.py:52-79]().

### Load Commands and Segment Mapping
The core loading logic in `_loadMacho` [vivisect/parsers/macho.py:85-179]() performs the following:
1.  **Architecture Identification**: Maps Mach-O `cputype` to Vivisect architecture names using `mach_cpu_names` [vivisect/parsers/macho.py:123-130]().
2.  **Segment Mapping**: Calls `macho.getSegments()` [vstruct/defs/macho/__init__.py:84-106]() to extract segments defined by `LC_SEGMENT` or `LC_SEGMENT_64` load commands. It ignores `__PAGEZERO` and pads segments to their virtual size (`vmsize`) [vstruct/defs/macho/__init__.py:93-100]().
3.  **Structure Tagging**: Uses `getStructureInfo()` [vstruct/defs/macho/__init__.py:108-138]() to automatically apply `vstruct` types to the Mach-O headers and load commands in the workspace memory map [vivisect/parsers/macho.py:157-168]().
4.  **Entry Points**: Identifies entry points via `LC_MAIN` or `LC_UNIXTHREAD` commands [vstruct/defs/macho/__init__.py:50-71]().

### Mach-O Parser Data Flow

| Component | Entity | Role |
| --- | --- | --- |
| **Parser Entry** | `parseFile` | Entry point for file-based Mach-O loading [vivisect/parsers/macho.py:14-17](). |
| **Structure Def** | `mach_o` | The `vstruct` container for headers and load commands [vstruct/defs/macho/__init__.py:17-28](). |
| **Header Def** | `mach_header` | Defines the Mach-O magic, CPU type, and command count [vstruct/defs/macho/loader.py:11-26](). |
| **Command Def** | `segment_command` | Defines how a segment is mapped from file offset to `vmaddr` [vstruct/defs/macho/loader.py:51-81](). |

**Sources:** [vivisect/parsers/macho.py:1-180](), [vstruct/defs/macho/__init__.py:1-163](), [vstruct/defs/macho/loader.py:1-151](), [vstruct/defs/macho/fat.py:1-30]().

## Blob Parser

The Blob parser is used for raw binary files (e.g., flash dumps, shellcode) that lack a formal header. Because there is no metadata in the file, it relies entirely on workspace configuration.

### Implementation Details
The `parseFile` and `parseFd` functions [vivisect/parsers/blob.py:17-70]() retrieve parameters from the Vivisect configuration:
*   **Architecture**: `vw.config.viv.parsers.blob.arch` [vivisect/parsers/blob.py:19]().
*   **Endianness**: `vw.config.viv.parsers.blob.bigend` [vivisect/parsers/blob.py:20]().
*   **Base Address**: `vw.config.viv.parsers.blob.baseaddr` [vivisect/parsers/blob.py:22]().

The parser simply adds the entire file as a single memory map with Read/Write/Execute (7) permissions [vivisect/parsers/blob.py:40]().

**Sources:** [vivisect/parsers/blob.py:1-87]().

## Intel HEX (IHex) Parser

The IHex parser handles the Intel HEX ASCII format, commonly used for programming microcontrollers.

### Data Logic
1.  **Record Parsing**: `IHexFile.vsParse` splits the input into lines and creates `IHexChunk` objects [vstruct/defs/ihex.py:45-68]().
2.  **Memory Reconstruction**: `getMemoryMaps` [vstruct/defs/ihex.py:102-151]() processes different record types:
    *   `IHEX_REC_DATA` (0): Adds data to the current base address [vstruct/defs/ihex.py:117-120]().
    *   `IHEX_REC_EXSEG` (2) / `IHEX_REC_EXLINADDR` (4): Updates the `baseaddr` for subsequent data records [vstruct/defs/ihex.py:122-128]().
3.  **Entry Points**: `getEntryPoints` [vstruct/defs/ihex.py:82-100]() extracts start addresses from `IHEX_REC_STARTLINADDR` (5) or `IHEX_REC_STARTSEG` (3) records.

**Sources:** [vivisect/parsers/ihex.py:1-94](), [vstruct/defs/ihex.py:1-152]().

## Motorola S-Record (SRec) Parser

Similar to IHex, the SRec parser handles Motorola's ASCII format for firmware.

### Implementation Details
*   **Architecture Requirement**: Like IHex, SRec requires the architecture to be specified via `-O viv.parsers.srec.arch="<arch>"` [vivisect/parsers/srec.py:21-23]().
*   **Record Types**:
    *   `S1`, `S2`, `S3`: Data records with 16-bit, 24-bit, or 32-bit addresses [vstruct/defs/srec.py:53-60]().
    *   `S7`, `S8`, `S9`: Termination records containing the entry point [vstruct/defs/srec.py:111-123]().
*   **Comment Handling**: Lines not starting with "S" are treated as `SRecComment` objects [vstruct/defs/srec.py:84-88]().

**Sources:** [vivisect/parsers/srec.py:1-92](), [vstruct/defs/srec.py:1-172]().

## Parser Architecture and Entity Mapping

The following diagrams illustrate how the parser modules interact with the `vstruct` definitions and the `VivWorkspace`.

### Logic to Entity Mapping: Mach-O Loading
This diagram shows how `vivisect.parsers.macho` utilizes `vstruct.defs.macho` to populate the workspace.

Title: Mach-O Loading Process
```mermaid
graph TD
    subgraph "vivisect.parsers.macho"
        A["_loadMacho()"] --> B["getMemBaseAndSize()"]
        A --> C["macho.getSegments()"]
        A --> D["macho.getStructureInfo()"]
    end

    subgraph "vstruct.defs.macho"
        C --> E["mach_o.getSegments()"]
        E --> F["LC_SEGMENT / LC_SEGMENT_64"]
        D --> G["mach_o.getStructureInfo()"]
    end

    subgraph "VivWorkspace"
        H["vw.addMemoryMap()"]
        I["vw.addSegment()"]
        J["vw.makeStructure()"]
    end

    F --> H
    F --> I
    G --> J
```
**Sources:** [vivisect/parsers/macho.py:85-179](), [vstruct/defs/macho/__init__.py:84-138]().

### Logic to Entity Mapping: ASCII Parsers (IHex/SRec)
This diagram illustrates the common flow for ASCII-based firmware parsers.

Title: ASCII Firmware Parser Flow
```mermaid
graph TD
    subgraph "vivisect.parsers.ihex / srec"
        P["parseFile()"] --> Q["v_ihex.IHexFile() / v_srec.SRecFile()"]
        P --> R["getMemoryMaps()"]
        P --> S["getEntryPoints()"]
    end

    subgraph "vstruct.defs.ihex / srec"
        Q --> T["vsParse()"]
        T --> U["Chunk Parsing (pcb_bytecount)"]
        R --> V["Contiguous Map Reconstruction"]
    end

    subgraph "VivWorkspace"
        W["vw.addMemoryMap()"]
        X["vw.addEntryPoint()"]
    end

    V --> W
    S --> X
```
**Sources:** [vivisect/parsers/ihex.py:19-66](), [vstruct/defs/ihex.py:102-151](), [vstruct/defs/srec.py:125-170]().

## Summary Table of Parser Metadata

| Format | Meta: Format | Meta: Platform | Default Base Address Source |
| --- | --- | --- | --- |
| **Mach-O** | `macho` [vivisect/parsers/macho.py:132]() | `Darwin` [vivisect/parsers/macho.py:131]() | `LC_SEGMENT` vmaddr [vstruct/defs/macho/__init__.py:105]() |
| **Blob** | `blob` [vivisect/parsers/blob.py:33]() | `unknown` [vivisect/parsers/blob.py:32]() | Config: `viv.parsers.blob.baseaddr` [vivisect/parsers/blob.py:22]() |
| **IHex** | `ihex` [vivisect/parsers/ihex.py:29]() | `Unknown` [vivisect/parsers/ihex.py:28]() | Record Address + Base [vstruct/defs/ihex.py:118]() |
| **SRec** | `srec` [vivisect/parsers/srec.py:29]() | `Unknown` [vivisect/parsers/srec.py:28]() | Record Address [vstruct/defs/srec.py:140]() |

**Sources:** [vivisect/parsers/macho.py:1-180](), [vivisect/parsers/blob.py:1-87](), [vivisect/parsers/ihex.py:1-94](), [vivisect/parsers/srec.py:1-92]().

---

