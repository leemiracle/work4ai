<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 5 Binary Loading and Format Parsing · fetched 2026-11-16 -->

# Binary Loading and Format Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/utility/ElfFileLoader.py](src/smda/utility/ElfFileLoader.py)
- [src/smda/utility/FileLoader.py](src/smda/utility/FileLoader.py)
- [src/smda/utility/MachoFileLoader.py](src/smda/utility/MachoFileLoader.py)
- [src/smda/utility/PeFileLoader.py](src/smda/utility/PeFileLoader.py)
- [tests/elf_header_segment_aarch64_xored](tests/elf_header_segment_aarch64_xored)
- [tests/testElfFileLoader.py](tests/testElfFileLoader.py)
- [tests/testFileFormatParsers.py](tests/testFileFormatParsers.py)
- [tests/testMachoFileLoader.py](tests/testMachoFileLoader.py)
- [tests/testPeFileLoader.py](tests/testPeFileLoader.py)

</details>



The binary loading subsystem is responsible for transforming raw input bytes into a structured memory representation suitable for disassembly. It handles format identification, virtual memory mapping (applying section/segment layouts), and metadata extraction (architecture, bitness, and base addresses).

### Overview of the Loading Pipeline

The loading process follows a standardized lifecycle orchestrated by the `FileLoader` class [src/smda/utility/FileLoader.py:13-35](). When a file or buffer is provided, SMDA attempts to identify the container format and map it into a virtual address space [src/smda/utility/FileLoader.py:58-88]().

1.  **Format Identification**: Each loader implements `isCompatible(data)` to check for magic bytes (e.g., `MZ`, `\x7fELF`) [src/smda/utility/ElfFileLoader.py:150-152](), [src/smda/utility/PeFileLoader.py:29-30]().
2.  **Shared Parsing**: For supported formats, a single `lief.parse()` call is performed to avoid redundant parsing across different metadata accessors [src/smda/utility/FileLoader.py:59-70]().
3.  **Virtual Mapping**: The `mapBinary()` method creates a `bytearray` representing the process memory, copying sections or segments from the raw file to their respective virtual offsets [src/smda/utility/PeFileLoader.py:39-129]().
4.  **Metadata Extraction**: The orchestrator extracts the `base_addr`, `architecture`, `bitness`, and `code_areas` to populate a `BinaryInfo` object [src/smda/utility/FileLoader.py:75-87](), [src/smda/common/BinaryInfo.py:25-75]().

Sources: [src/smda/utility/FileLoader.py:13-88](), [src/smda/common/BinaryInfo.py:25-75](), [src/smda/utility/ElfFileLoader.py:150-152](), [src/smda/utility/PeFileLoader.py:29-30](), [src/smda/utility/PeFileLoader.py:39-129]()

### Code Entity Map: Loading Orchestration

The following diagram illustrates how requests from natural language space interact with the binary loading subsystem and its code entities.

**Binary Loading Orchestration**
```mermaid
graph TD
    subgraph "Natural Language: Loading Request"
        Input["Raw Binary / File Path"]
    end

    subgraph "Code Entity Space: smda.utility"
        FL["FileLoader"]
        PE["PeFileLoader"]
        ELF["ElfFileLoader"]
        MACHO["MachoFileLoader"]
        DELPHI["DelphiKbFileLoader"]
        DEX["DexFileLoader"]
        BI["BinaryInfo"]
    end

    Input -->|"Initializes"| FL
    FL -->|"Calls isCompatible"| PE
    FL -->|"Calls isCompatible"| ELF
    FL -->|"Calls isCompatible"| MACHO
    FL -->|"Calls isCompatible"| DELPHI
    FL -->|"Calls isCompatible"| DEX
    
    PE -.->|"Returns mapped bytes"| FL
    ELF -.->|"Returns mapped bytes"| FL
    MACHO -.->|"Returns mapped bytes"| FL
    DELPHI -.->|"Returns mapped bytes"| FL
    DEX -.->|"Returns mapped bytes"| FL

    FL -->|"Populates"| BI
    
    style BI stroke-width:2px
```
Sources: [src/smda/utility/FileLoader.py:13-27](), [src/smda/utility/FileLoader.py:59-70]()

---

## Component Details

### FileLoader and BinaryInfo [5.1]
The `FileLoader` acts as collaborative entry point for file-based analysis, maintaining the `file_loaders` registry (`PeFileLoader`, `ElfFileLoader`, `MachoFileLoader`, `DelphiKbFileLoader`, `DexFileLoader`) [src/smda/utility/FileLoader.py:26](). The `FileLoader` orchestrates the parsing and mapping process, ensuring that a single `lief.parse()` call is shared across all accessors for efficiency [src/smda/utility/FileLoader.py:59-70](). The resulting `BinaryInfo` object functions as a Data Transfer Object (DTO) that carries the mapped buffer and metadata throughout the disassembly pipeline [src/smda/common/BinaryInfo.py:25-75]().

For details, see [FileLoader and BinaryInfo](#5.1).

Sources: [src/smda/utility/FileLoader.py:26](), [src/smda/utility/FileLoader.py:59-70](), [src/smda/common/BinaryInfo.py:25-75]()

### PE, ELF, and Mach-O Loaders [5.2]
These loaders handle standard executable formats using the LIEF library:
*   **PE**: Handles `e_lfanew` validation and section mapping, including clamping logic to prevent truncation issues [src/smda/utility/PeFileLoader.py:39-129](). It also identifies the architecture and bitness from the PE header [src/smda/utility/PeFileLoader.py:19-20]().
*   **ELF**: Supports various machine types and implements segment-first mapping to handle cases with bogus section headers [src/smda/utility/ElfFileLoader.py:123-157](). It resolves architecture and bitness from the ELF header, including handling width-ambiguous architectures [src/smda/utility/ElfFileLoader.py:57-81]().
*   **Mach-O**: Manages Fat/Universal binaries by selecting the appropriate architecture slice before mapping [src/smda/utility/MachoFileLoader.py:139-148](). It also identifies the CPU type, architecture, and bitness [src/smda/utility/MachoFileLoader.py:44-77]().

For details, see [PE, ELF, and Mach-O Loaders](#5.2).

Sources: [src/smda/utility/PeFileLoader.py:19-20](), [src/smda/utility/PeFileLoader.py:39-129](), [src/smda/utility/ElfFileLoader.py:57-81](), [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:44-77](), [src/smda/utility/MachoFileLoader.py:139-148]()

### EhFrame Decoder and DEX/Delphi Loaders [5.3]
Specialized parsing logic is encapsulated in dedicated modules:
*   **EhFrameDecoder**: Used by the ELF loader to parse `.eh_frame` and `.eh_frame_hdr` sections for function candidate discovery.
*   **DexFileLoader**: Integrates with LIEF to handle Android DEX files, identifying code items for Dalvik disassembly.
*   **DelphiKbFileLoader**: Parses IDR Knowledge Base files to recover symbols for Delphi binaries.

For details, see [EhFrame Decoder and DEX/Delphi Loaders](#5.3).

Sources: [src/smda/utility/FileLoader.py:26]()

---

## Memory Mapping Pipeline

The mapping pipeline ensures that the disassembler operates on a buffer mirroring the binary's runtime layout in memory. This is critical for resolving absolute references and jump targets.

### Code Entity Map: Virtual Memory Mapping Pipeline

The following diagram links abstract virtual mapping operations to their implementation classes.

**Virtual Memory Mapping Pipeline**
```mermaid
graph TD
    subgraph "Natural Language: Virtual Mapping Pipeline"
        NL_Step1["Calculate Base Address"]
        NL_Step2["Determine Boundaries"]
        NL_Step3["Allocate and Populate Mapped Buffer"]
    end

    subgraph "Code Entity Space: smda.utility"
        FL["FileLoader"]
        PE["PeFileLoader"]
        ELF["ElfFileLoader"]
        ML["MachoFileLoader"]
    end

    FL -->|"Calls getBaseAddress()"| PE
    FL -->|"Calls getBaseAddress()"| ELF
    FL -->|"Calls getBaseAddress()"| ML

    PE -->|"Calls getBaseAddress()"| PE_CALC_BASE[PeFileLoader.getBaseAddress]
    ELF -->|"Calls _calculate_base_address()"| ELF_CALC_BASE[ElfFileLoader._calculate_base_address]
    ML -->|"Calls _calculate_base_address()"| ML_CALC_BASE[MachoFileLoader._calculate_base_address]

    FL -->|"Calls mapBinary()"| PE
    FL -->|"Calls mapBinary()"| ELF
    FL -->|"Calls mapBinary()"| ML

    PE -->|"Performs section mapping"| PE_MAP[PeFileLoader.mapBinary]
    ELF -->|"Performs segment/section mapping"| ELF_MAP[ElfFileLoader.mapBinary]
    ML -->|"Performs segment/section mapping"| ML_MAP[MachoFileLoader.mapBinary]

    NL_Step1 --> FL
    NL_Step2 --> FL
    NL_Step3 --> FL
```
Sources: [src/smda/utility/FileLoader.py:58-88](), [src/smda/utility/PeFileLoader.py:39-129](), [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:96-111]()

### Key Mapping Constraints
| Feature | Implementation Detail |
|:---|:---|
| **Base Address** | Determined by finding the minimum virtual address across all sections/segments [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:96-111](). For PE files, it's extracted from the optional header [src/smda/utility/PeFileLoader.py:136-139](). |
| **Safety Clamping** | Loaders clamp copy operations to the actual length of the raw input to prevent out-of-bounds indexing on malformed files [src/smda/utility/PeFileLoader.py:102-114](). ELF loaders also handle cases where the raw file is truncated [src/smda/utility/ElfFileLoader.py:123-157](). |
| **Size Limits** | Images exceeding `SmdaConfig.MAX_IMAGE_SIZE` are rejected to prevent excessive memory consumption [src/smda/utility/PeFileLoader.py:96-97](). |
| **Code Areas** | Loaders identify executable regions to restrict the disassembler's search scope [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:114-136](). |

Sources: [src/smda/utility/PeFileLoader.py:96-114](), [src/smda/utility/PeFileLoader.py:136-139](), [src/smda/utility/ElfFileLoader.py:123-157](), [src/smda/utility/MachoFileLoader.py:96-111](), [src/smda/utility/MachoFileLoader.py:114-136]()

---

