<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · extra page PE Parser (Windows Portable Executable) · fetched 2026-11-16 -->

# PE Parser (Windows Portable Executable)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PE/__init__.py](PE/__init__.py)
- [PE/tests/test_repr.py](PE/tests/test_repr.py)
- [envi/archs/amd64/vmcslookup.py](envi/archs/amd64/vmcslookup.py)
- [vivisect/analysis/generic/strconst.py](vivisect/analysis/generic/strconst.py)
- [vivisect/analysis/pe.py](vivisect/analysis/pe.py)
- [vivisect/parsers/__init__.py](vivisect/parsers/__init__.py)
- [vivisect/parsers/blob.py](vivisect/parsers/blob.py)
- [vivisect/parsers/ihex.py](vivisect/parsers/ihex.py)
- [vivisect/parsers/macho.py](vivisect/parsers/macho.py)
- [vivisect/parsers/pe.py](vivisect/parsers/pe.py)
- [vivisect/storage/mpfile.py](vivisect/storage/mpfile.py)
- [vivisect/tests/testmalware.py](vivisect/tests/testmalware.py)
- [vivisect/tests/testpe.py](vivisect/tests/testpe.py)
- [vivisect/tests/utils.py](vivisect/tests/utils.py)
- [vstruct/defs/pe.py](vstruct/defs/pe.py)

</details>



The PE Parser subsystem in Vivisect provides comprehensive support for the Windows Portable Executable format. It is responsible for parsing DOS and NT headers, mapping sections into the workspace memory model, and extracting metadata such as import/export tables, relocations, and exception handling structures.

## Core Parsing Logic

The entry points for PE parsing are located in `vivisect/parsers/pe.py`. These functions initialize a `PE.PE` object and transition into the workspace loading phase.

*   `parseFile(vw, filename, baseaddr=None)`: Opens a file on disk and initializes the PE object [vivisect/parsers/pe.py:36-38]().
*   `parseBytes(vw, bytes, baseaddr=None)`: Parses PE data from a byte string using `io.BytesIO` [vivisect/parsers/pe.py:41-45]().
*   `parseMemory(vw, memobj, base)`: Used when a PE is already loaded in a memory object (e.g., during a debugger attach or memory forensics) [vivisect/parsers/pe.py:48-52]().

### Architecture and Platform Mapping
The parser maps PE Machine field values to Vivisect architecture names and default calling conventions:

| PE Machine Constant | Vivisect Arch | Default Calling Convention |
| --- | --- | --- |
| `IMAGE_FILE_MACHINE_I386` | `i386` | `cdecl` |
| `IMAGE_FILE_MACHINE_AMD64` | `amd64` | `msx64call` |
| `IMAGE_FILE_MACHINE_ARM` | `arm` | `armcall` |
| `IMAGE_FILE_MACHINE_ARMNT` | `thumb` | `armcall` |

Sources: [vivisect/parsers/pe.py:60-76](), [PE/__init__.py:62-80]()

## PE Loading Data Flow

The function `loadPeIntoWorkspace` performs the heavy lifting of transforming the raw PE structures into a Vivisect workspace.

### Workspace Initialization Flow
1.  **Base Address Determination**: Calculates the base address and size using `getMemBaseAndSize`. It attempts to honor the `ImageBase` in the `OptionalHeader` but will find a free block if a collision occurs [vivisect/parsers/pe.py:87-93]().
2.  **Metadata Assignment**: Sets `Architecture`, `Format` (pe), and `Platform` (windows or winkern for native drivers) [vivisect/parsers/pe.py:101-115]().
3.  **Hashing**: Generates MD5 and SHA256 hashes of the file bytes for file identification [vivisect/parsers/pe.py:137-139]().
4.  **Header Mapping**: Maps the PE headers (DOS, NT, and Section Headers) as the first page in the workspace [vivisect/parsers/pe.py:186-202]().

### Code Entity Space Mapping
The following diagram illustrates how the `loadPeIntoWorkspace` function interacts with the `PE` module and `VivWorkspace` entities.

```mermaid
graph TD
    subgraph "PE Module (PE/__init__.py)"
        PE_OBJ["class PE"]
        NT_HDR["IMAGE_NT_HEADERS"]
        SEC_HDR["IMAGE_SECTION_HEADER"]
    end

    subgraph "PE Parser (vivisect/parsers/pe.py)"
        LOAD_PE["loadPeIntoWorkspace()"]
        GET_MEM["getMemBaseAndSize()"]
    end

    subgraph "Workspace (vivisect/__init__.py)"
        VW["VivWorkspace"]
        VW_ADD_FILE["vw.addFile()"]
        VW_ADD_MAP["vw.addMemoryMap()"]
        VW_SET_META["vw.setMeta()"]
    end

    PE_OBJ --> LOAD_PE
    LOAD_PE --> GET_MEM
    LOAD_PE --> VW_SET_META
    LOAD_PE --> VW_ADD_FILE
    LOAD_PE --> VW_ADD_MAP
    NT_HDR --> LOAD_PE
    SEC_HDR --> LOAD_PE
```
Sources: [vivisect/parsers/pe.py:85-155](), [PE/__init__.py:1-100]()

## Section and Memory Mapping

Sections are parsed from the `IMAGE_SECTION_HEADER` array. Each section is mapped into the workspace using `vw.addMemoryMap`.

*   **Permissions**: Section characteristics (e.g., `IMAGE_SCN_MEM_READ`, `WRITE`, `EXECUTE`) are translated into Vivisect memory permissions [PE/__init__.py:121-155]().
*   **Alignment**: The parser respects `SectionAlignment` and `FileAlignment` defined in the `OptionalHeader` [vivisect/parsers/pe.py:203-204]().
*   **Overlapping Sections**: The loader handles cases where sections might overlap or have spoofed sizes [vivisect/parsers/pe.py:185-196]().

## Import and Export Tables

### Imports
Vivisect parses the Import Directory to identify external dependencies.
*   **IAT/INT**: The parser traverses the Import Address Table and Import Name Table to resolve function names and ordinals [vstruct/defs/pe.py:92-100]().
*   **Delay Imports**: Delay-loaded imports are stored in a specific `VaSet` named `DelayImports` [vivisect/parsers/pe.py:182-183]().

### Exports
The Export Directory is parsed to identify entry points and named functions provided by the binary.
*   **Forwarders**: The parser identifies forwarded exports (e.g., `NTDLL.RtlAllocateHeap` pointing to another DLL) [vstruct/defs/pe.py:41-54]().
*   **Ordinals**: Supports lookup for exports that do not have names via `PE.ordlookup` [PE/__init__.py:11]().

## Relocations and SafeSEH

### Base Relocations
Relocations are processed to identify memory locations that require adjustment if the binary is loaded at a non-preferred base address.
*   **Reloc Mapping**: PE relocation types like `IMAGE_REL_BASED_HIGHLOW` (4 bytes) and `IMAGE_REL_BASED_DIR64` (8 bytes) are mapped to Vivisect's `RTYPE_BASEOFF` [vivisect/parsers/pe.py:79-82]().
*   **Reloc Analysis**: The `vivisect/analysis/pe.py` module iterates through `.reloc` sections to create `LOC_NUMBER` locations and name them `reloc_chunk_<addr>` [vivisect/analysis/pe.py:12-45]().

### Exception Handling (SafeSEH)
For x86 binaries, Vivisect parses the `IMAGE_LOAD_CONFIG_DIRECTORY` to identify the SafeSEH handler table.
*   **SEHandlerTable**: Identifies the list of valid exception handlers, which is critical for distinguishing legitimate code from data [vstruct/defs/pe.py:120-143]().

## PE Carving
The parser includes a carving utility (`PE.carve`) used to find embedded PE files within other data blobs or buffers. This is frequently used in malware analysis to identify dropped or injected payloads.

*   **Implementation**: Scans for the `MZ` signature and validates the `e_lfanew` pointer to the `PE` signature [vivisect/parsers/__init__.py:58-59]().
*   **Workspace Integration**: Carved PEs are often marked as "Dead Data" in the parent workspace to prevent the disassembler from treating the embedded headers as instructions [vivisect/tests/testmalware.py:46-52]().

## Data Structures (vstruct)

The PE parser relies heavily on `vstruct` definitions located in `vstruct/defs/pe.py`.

| Class Name | PE Structure |
| --- | --- |
| `IMAGE_DOS_HEADER` | Standard MZ Header [vstruct/defs/pe.py:18-39]() |
| `IMAGE_NT_HEADERS` | PE Header (32-bit) [vstruct/defs/pe.py:144-150]() |
| `IMAGE_NT_HEADERS64` | PE Header (64-bit) [vstruct/defs/pe.py:151-157]() |
| `IMAGE_SECTION_HEADER` | Section metadata [vstruct/defs/pe.py:180-192]() |
| `IMAGE_IMPORT_DIRECTORY` | Import descriptor [vstruct/defs/pe.py:92-100]() |

### Structure Parsing Flow
The relationship between raw bytes and `vstruct` entities is managed through `vsParse`.

```mermaid
graph LR
    subgraph "Raw Input"
        BYTS["File Bytes / Memory"]
    end

    subgraph "vstruct Engine"
        VSPARSE["vsParse()"]
        VSTRUCT_BASE["class VStruct"]
    end

    subgraph "PE Definitions"
        DOS_H["IMAGE_DOS_HEADER"]
        NT_H["IMAGE_NT_HEADERS"]
        DATA_D["IMAGE_DATA_DIRECTORY"]
    end

    BYTS --> VSPARSE
    VSPARSE --> VSTRUCT_BASE
    VSTRUCT_BASE --> DOS_H
    VSTRUCT_BASE --> NT_H
    VSTRUCT_BASE --> DATA_D
```
Sources: [vstruct/defs/pe.py:6-160](), [vivisect/parsers/pe.py:186-196]()

## Analysis Modules
Beyond the initial parse, the `vivisect/analysis/pe.py` module provides extended analysis:
*   **Relocation Table Labeling**: Labels the structures within the relocation section [vivisect/analysis/pe.py:8-47]().
*   **String Constant Discovery**: The `strconst.py` module identifies string references in the PE sections and creates `LOC_STRING` or `LOC_UNI` locations [vivisect/analysis/generic/strconst.py:9-57]().

Sources:
- `vivisect/parsers/pe.py`
- `PE/__init__.py`
- `vstruct/defs/pe.py`
- `vivisect/analysis/pe.py`
- `vivisect/analysis/generic/strconst.py`
- `vivisect/tests/testpe.py`

---

