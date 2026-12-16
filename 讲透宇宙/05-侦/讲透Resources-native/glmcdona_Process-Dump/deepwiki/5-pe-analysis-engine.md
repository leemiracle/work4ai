<!-- source: DeepWiki mcp.deepwiki.com · repo glmcdona/Process-Dump · page 5 PE Analysis Engine · fetched 2026-11-16 -->

# PE Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/pe_header.cpp](pd/pe_header.cpp)

</details>



## Purpose and Scope

The PE Analysis Engine provides comprehensive analysis and reconstruction capabilities for Portable Executable (PE) files, both from disk and from process memory. This engine handles parsing PE headers, extracting imports/exports, generating structural hashes, and reconstructing executable files from memory dumps. It serves as the foundation for malware analysis and process dumping operations.

For information about higher-level process dumping workflows, see [Process Dumping Engine](#4.2). For details about export function management, see [Export Analysis](#5.2). For module discovery capabilities, see [Module Enumeration](#5.3).

## Core PE Header Analysis

The `pe_header` class serves as the central component for all PE file analysis operations. It provides multiple initialization methods to handle different data sources and supports both 32-bit and 64-bit PE formats.

### PE Header Class Structure

```mermaid
classDiagram
    class pe_header {
        -stream_wrapper* _stream
        -IMAGE_DOS_HEADER* _header_dos
        -IMAGE_NT_HEADERS32* _header_pe32
        -IMAGE_NT_HEADERS64* _header_pe64
        -IMAGE_SECTION_HEADER* _header_sections
        -export_list* _export_list
        -unsigned char* _image
        -unsigned char* _disk_image
        +pe_header(filename, options)
        +pe_header(pid, base, modules, options)
        +process_pe_header()
        +process_sections()
        +process_hash()
        +process_hash_ep()
        +process_import_directory()
        +process_export_directory()
        +process_disk_image()
        +build_pe_header()
        +get_hash()
        +get_hash_ep()
        +is_dll()
        +is_exe()
        +is_sys()
    }
    
    class stream_wrapper {
        <<abstract>>
        +read()
        +block_size()
        +get_location()
    }
    
    class file_stream {
        +read()
        +block_size()
    }
    
    class process_stream {
        +read()
        +block_size()
    }
    
    pe_header --> stream_wrapper : uses
    stream_wrapper <|-- file_stream
    stream_wrapper <|-- process_stream
```

**Sources:** [pd/pe_header.cpp:1-180]()

### PE Processing Pipeline

The PE analysis follows a structured pipeline that processes different components of the PE file format in sequence:

```mermaid
flowchart TD
    A["pe_header constructor"] --> B["process_pe_header()"]
    B --> C["process_sections()"]
    C --> D["process_import_directory()"]
    D --> E["process_export_directory()"]
    E --> F["process_hash()"]
    F --> G["process_hash_ep()"]
    G --> H["process_disk_image()"]
    
    B --> I["Parse IMAGE_DOS_HEADER"]
    I --> J["Parse IMAGE_NT_HEADERS32/64"]
    J --> K["Set _parsed_pe_32 or _parsed_pe_64"]
    
    C --> L["Parse IMAGE_SECTION_HEADER array"]
    L --> M["Calculate _image_size"]
    M --> N["Load sections into _image buffer"]
    
    D --> O["Parse IMAGE_IMPORT_DESCRIPTOR array"]
    O --> P["Reconstruct Import Address Table"]
    
    E --> Q["Parse IMAGE_EXPORT_DIRECTORY"]
    Q --> R["Build export_list"]
    
    F --> S["Generate structural hash from IAT"]
    S --> T["Hash section information"]
    
    G --> U["Disassemble entry point code"]
    U --> V["Generate entry point hash"]
    
    H --> W["Reconstruct imports"]
    W --> X["Build disk-aligned PE file"]
```

**Sources:** [pd/pe_header.cpp:884-957](), [pd/pe_header.cpp:959-1309](), [pd/pe_header.cpp:1849-1987](), [pd/pe_header.cpp:1989-2014]()

## Hash Generation System

The PE Analysis Engine implements multiple hashing algorithms to uniquely identify and classify PE files based on their structure and code content.

### Structural Hash Generation

The `process_hash()` method generates a unique hash based on the PE file's Import Address Table (IAT) structure and section layout:

| Hash Component | Description | Method |
|---|---|---|
| **IAT Structure** | Hashes import table organization | Iterates through IAT entries, hashing transitions |
| **Section Names** | Incorporates section names | XOR with section name as 64-bit value |
| **Section Sizes** | Includes section raw data sizes | XOR with `SizeOfRawData` field |
| **Section Characteristics** | Includes section attributes | XOR with `Characteristics` field |

The hashing algorithm uses bit rotation and XOR operations with fixed constants:
- Module transitions: `0x8ADFA91F8ADFA91F` with 19-bit left rotation
- Import entries: `0x18F31A228FA9B17A` with 23-bit left rotation

**Sources:** [pd/pe_header.cpp:262-358]()

### Entry Point Hash Generation

The `process_hash_ep()` method creates hashes of executable code at the entry point for malware family identification:

```mermaid
flowchart TD
    A["process_hash_ep()"] --> B["Extract AddressOfEntryPoint"]
    B --> C["_hash_short_asm(offset)"]
    C --> D["Load 8 bytes at entry point"]
    D --> E["Validate byte diversity"]
    E --> F["_hash_asm(offset)"]
    F --> G["Disassemble instructions"]
    G --> H["Hash opcodes and prefixes"]
    H --> I["Continue until return or max instructions"]
    I --> J["Set _unique_hash_ep"]
    
    G --> K["nmd_x86_decode_buffer()"]
    K --> L["Hash opcode: result XOR 0x8ADFA91F8ADFA91F"]
    L --> M["Hash prefix: result XOR 0x18F31A228FA9B17A"]
    M --> N["Check for NMD_GROUP_RET"]
```

The entry point hashing processes between 30-100 assembly instructions, terminating early on function returns while ensuring minimum instruction coverage.

**Sources:** [pd/pe_header.cpp:485-531](), [pd/pe_header.cpp:386-483](), [pd/pe_header.cpp:360-384]()

## Import Analysis and Reconstruction

The PE Analysis Engine provides sophisticated import analysis capabilities, including statistical analysis and aggressive reconstruction for packed or obfuscated malware.

### Import Information Analysis

The `get_imports_information()` method analyzes import usage patterns throughout the PE image:

```mermaid
flowchart TD
    A["get_imports_information(exports, size_limit)"] --> B["Scan image for 4/8-byte values"]
    B --> C["Check if value matches export address"]
    C --> D["exports->contains(candidate)"]
    D --> E["Add to import_addresses set"]
    E --> F["Hash function name"]
    F --> G["Hash library name"]
    G --> H["Calculate generic and specific hashes"]
    
    F --> I["hash_generic XOR hasher(entry.name)"]
    G --> J["hash_generic XOR hasher(library_name) << 1"]
    H --> K["hash_specific XOR offset"]
    
    H --> L["Return IMPORT_SUMMARY"]
    L --> M["COUNT_UNIQUE_IMPORT_ADDRESSES"]
    L --> N["HASH_GENERIC"]
    L --> O["HASH_SPECIFIC"]
```

**Sources:** [pd/pe_header.cpp:550-674]()

### Import Reconstruction

During disk image processing, the engine can aggressively reconstruct import tables by scanning the entire memory image for references to known export addresses:

| Reconstruction Phase | Description | Implementation |
|---|---|---|
| **Export Scanning** | Find all references to known exports | Scan image in 4-byte increments |
| **Import Grouping** | Group imports by library | `pe_imports` class manages grouping |
| **Table Building** | Create new import section | `build_table()` creates IAT and ILT |
| **Header Updates** | Update PE data directories | Set `IMAGE_DIRECTORY_ENTRY_IMPORT` |

**Sources:** [pd/pe_header.cpp:1364-1434](), [pd/pe_header.cpp:1627-1697]()

## PE File Reconstruction

The PE Analysis Engine can reconstruct valid PE files from memory dumps, handling both 32-bit and 64-bit formats with complete import reconstruction.

### Reconstruction Process Flow

```mermaid
flowchart TD
    A["process_disk_image(exports, hash_database)"] --> B["Entry Point Reconstruction"]
    B --> C["Import Reconstruction"]
    C --> D["Section Alignment"]
    D --> E["Disk Image Creation"]
    
    B --> F["Check if AddressOfEntryPoint is valid"]
    F --> G["Search for entry point candidates"]
    G --> H["hash_database->contains_epshort(candidate)"]
    H --> I["Validate with full hash"]
    I --> J["Update AddressOfEntryPoint"]
    
    C --> K["Create pe_imports object"]
    K --> L["Scan image for export references"]
    L --> M["peimp->add_fixup(library, function, offset)"]
    M --> N["Expand image for new import section"]
    
    D --> O["Adjust FileAlignment to SectionAlignment"]
    O --> P["Update section PointerToRawData values"]
    P --> Q["Calculate required_space"]
    
    E --> R["Allocate _disk_image buffer"]
    R --> S["Copy header with corrections"]
    S --> T["Copy sections to file alignment"]
```

**Sources:** [pd/pe_header.cpp:1311-1847]()

### Header Building for Code Chunks

The `build_pe_header()` method creates valid PE headers for arbitrary code chunks discovered during process analysis:

```mermaid
flowchart TD
    A["build_pe_header(size, amd64, num_sections_limit)"] --> B["Allocate _raw_header buffer"]
    B --> C["Build IMAGE_DOS_HEADER"]
    C --> D["Build IMAGE_NT_HEADERS32/64"]
    D --> E["Configure section table"]
    E --> F["Create sections based on stream estimates"]
    
    C --> G["Set e_magic = 0x5a4d"]
    G --> H["Set e_lfanew = 0x000000e0"]
    
    D --> I["Set Machine = IMAGE_FILE_MACHINE_I386/AMD64"]
    I --> J["Set Characteristics for DLL/EXE"]
    J --> K["Set ImageBase = _original_base"]
    
    F --> L["stream->estimate_section_size(offset)"]
    L --> M["Create pd_rec0, pd_rec1, ... sections"]
    M --> N["Set section characteristics"]
    N --> O["Update NumberOfSections and SizeOfImage"]
```

**Sources:** [pd/pe_header.cpp:698-882]()

## Integration with Analysis Pipeline

The PE Analysis Engine integrates with other system components through well-defined interfaces:

### Stream Abstraction Layer

The engine uses the `stream_wrapper` abstraction to handle different data sources:
- `file_stream`: For analyzing PE files on disk
- `process_stream`: For analyzing PE files in process memory

### Export List Integration

The engine creates and manages `export_list` objects that catalog all exported functions, enabling import reconstruction and cross-referencing during analysis.

### Hash Database Integration

The engine works with `pe_hash_database` objects to:
- Filter known clean files during processing
- Reconstruct entry points using known good signatures
- Classify malware families based on code signatures

**Sources:** [pd/pe_header.cpp:49-56](), [pd/pe_header.cpp:2006-2007](), [pd/pe_header.cpp:1334-1353]()

---

