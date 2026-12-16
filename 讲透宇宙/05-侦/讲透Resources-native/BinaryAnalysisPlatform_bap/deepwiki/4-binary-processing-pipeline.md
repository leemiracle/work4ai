<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 4 Binary Processing Pipeline · fetched 2026-11-16 -->

# Binary Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap/bap.mli](lib/bap/bap.mli)
- [lib/bap/bap_project.ml](lib/bap/bap_project.ml)
- [lib/bap/bap_project.mli](lib/bap/bap_project.mli)
- [lib/bap_image/bap_image.ml](lib/bap_image/bap_image.ml)
- [lib/bap_image/bap_image.mli](lib/bap_image/bap_image.mli)
- [lib/bap_llvm/bap_llvm_loader.ml](lib/bap_llvm/bap_llvm_loader.ml)
- [lib/bap_llvm/llvm_coff_loader.hpp](lib/bap_llvm/llvm_coff_loader.hpp)
- [lib/bap_llvm/llvm_disasm.cpp](lib/bap_llvm/llvm_disasm.cpp)
- [lib/bap_llvm/llvm_elf_loader.hpp](lib/bap_llvm/llvm_elf_loader.hpp)
- [lib/bap_llvm/llvm_loader.hpp](lib/bap_llvm/llvm_loader.hpp)
- [lib/bap_llvm/llvm_macho_loader.hpp](lib/bap_llvm/llvm_macho_loader.hpp)
- [lib/bap_llvm/llvm_primitives.cpp](lib/bap_llvm/llvm_primitives.cpp)
- [lib/bap_llvm/llvm_primitives.hpp](lib/bap_llvm/llvm_primitives.hpp)
- [oasis/llvm.setup.ml.in](oasis/llvm.setup.ml.in)
- [plugins/x86/x86_mov_offset.ml](plugins/x86/x86_mov_offset.ml)

</details>



## Purpose and Scope

The binary processing pipeline is the core infrastructure that transforms raw binary files into structured, analyzable representations within BAP. This document covers the complete flow from initial file loading through memory modeling to the creation of structured project representations that can be analyzed. 

For information about the disassembly and control flow graph construction that occurs after binary processing, see [Disassembly and CFG Construction](#4.2). For details about memory region management and addressing, see [Memory Management](#4.3). For the higher-level project orchestration that uses this pipeline, see [Project Management](#3.1).

## Pipeline Overview

The binary processing pipeline transforms binary inputs through several key stages, each handled by specialized components within BAP's layered architecture. The pipeline follows a clear data flow from raw bytes to structured program representations.

```mermaid
flowchart LR
    subgraph "Input Layer"
        BINARY["Binary Files"]
        RAW["Raw Data"] 
        STRING["String Data"]
    end
    
    subgraph "Loading Layer"
        INPUT_MOD["Input Module"]
        LOADERS["Backend Loaders"]
        LLVM_LOADER["LLVM Loader"]
        IMAGE_CREATE["Image.create"]
    end
    
    subgraph "Processing Layer"
        IMAGE_PARSE["Image Parsing"]
        SPEC_GEN["Spec Generation"]
        MEMORY_MAP["Memory Mapping"]
        SEGMENT_PROC["Segment Processing"]
    end
    
    subgraph "Integration Layer"
        PROJECT_CREATE["Project.create"]
        STATE_MGMT["State Management"]
        FINAL_PROJ["Project.t"]
    end
    
    BINARY --> INPUT_MOD
    RAW --> INPUT_MOD
    STRING --> INPUT_MOD
    
    INPUT_MOD --> LOADERS
    LOADERS --> LLVM_LOADER
    LOADERS --> IMAGE_CREATE
    
    IMAGE_CREATE --> IMAGE_PARSE
    IMAGE_PARSE --> SPEC_GEN
    SPEC_GEN --> MEMORY_MAP
    MEMORY_MAP --> SEGMENT_PROC
    
    SEGMENT_PROC --> PROJECT_CREATE
    PROJECT_CREATE --> STATE_MGMT
    STATE_MGMT --> FINAL_PROJ
```

**Binary Processing Pipeline Flow**

The pipeline handles three main types of inputs and processes them through multiple layers before producing the final project representation that other BAP components can analyze.

Sources: [lib/bap/bap_project.ml:198-380](), [lib/bap_image/bap_image.ml:386-412](), [lib/bap/bap.mli:16-125]()

## Input Sources and Handling

BAP's `Input` module provides a unified interface for handling diverse binary input sources. Each input type follows a different path through the loading infrastructure but converges on a common internal representation.

```mermaid
graph TD
    subgraph "Input.t Constructors"
        LOAD["Input.load"]
        FILE["Input.file"] 
        RAW_FILE["Input.raw_file"]
        FROM_STRING["Input.from_string"]
        FROM_BIGSTRING["Input.from_bigstring"]
        BINARY["Input.binary"]
        CUSTOM["Input.custom"]
    end
    
    subgraph "Input Processing"
        INPUT_RESULT["Input.result"]
        ARCH_DETECT["Architecture Detection"]
        TARGET_COMPUTE["Target Computation"]
        SPEC_CREATE["Spec Creation"]
    end
    
    subgraph "Backend Selection"
        LOADER_REGISTRY["Loader Registry"]
        LLVM_BACKEND["LLVM Backend"]
        IMAGE_BACKEND["Image Backend"]  
        CUSTOM_BACKEND["Custom Backend"]
    end
    
    LOAD --> INPUT_RESULT
    FILE --> INPUT_RESULT
    RAW_FILE --> INPUT_RESULT
    FROM_STRING --> INPUT_RESULT
    FROM_BIGSTRING --> INPUT_RESULT
    BINARY --> INPUT_RESULT
    CUSTOM --> INPUT_RESULT
    
    INPUT_RESULT --> ARCH_DETECT
    ARCH_DETECT --> TARGET_COMPUTE
    TARGET_COMPUTE --> SPEC_CREATE
    
    SPEC_CREATE --> LOADER_REGISTRY
    LOADER_REGISTRY --> LLVM_BACKEND
    LOADER_REGISTRY --> IMAGE_BACKEND
    LOADER_REGISTRY --> CUSTOM_BACKEND
```

**Input Sources and Backend Selection**

The `Input` module manages different input sources and selects appropriate backends based on file format detection and user preferences. Each input type provides specific metadata that guides the processing pipeline.

### Input Types and Characteristics

| Input Constructor | Purpose | Key Parameters | Backend Selection |
|------------------|---------|----------------|-------------------|
| `Input.load` | General file loading | `?target`, `?loader`, `?libraries` | Auto-detect or explicit |
| `Input.file` | Simple file loading | `?loader`, `filename` | Based on file format |
| `Input.raw_file` | Raw binary data | `?base`, `target`, `filename` | Bypasses format detection |
| `Input.from_string` | String-based input | `?base`, `target`, `data` | Direct processing |
| `Input.custom` | User-defined input | `?finish`, `?code`, `?data`, `target` | Custom processing |

Sources: [lib/bap/bap_project.ml:330-376](), [lib/bap/bap_project.mli:87-119]()

## Image Loading and Backend Architecture

The image loading system uses a plugin-based architecture where different backends handle specific binary formats. The LLVM backend serves as the primary loader for most common formats, while custom backends can be registered for specialized formats.

```mermaid
graph TB
    subgraph "Image.create Interface"
        CREATE_CALL["Image.create filename"]
        BACKEND_PARAM["?backend parameter"]
        FORMAT_DETECT["Format Detection"]
    end
    
    subgraph "Backend Registry"
        AVAILABLE_BACKENDS["Image.available_backends"]
        FIND_LOADER["Image.find_loader"]
        REGISTER_LOADER["Image.register_loader"]
        LLVM_REGISTERED["LLVM Backend"]
    end
    
    subgraph "LLVM Loading Pipeline"
        LLVM_LOAD_STUB["bap_llvm_load_stub"]
        BINARY_ANALYSIS["Binary Format Analysis"]
        OGRE_SPEC_GEN["Ogre Specification Generation"]
        FORMAT_SPECIFIC["Format-Specific Processing"]
    end
    
    subgraph "Format Handlers"
        ELF_LOADER["llvm_elf_loader.hpp"]
        COFF_LOADER["llvm_coff_loader.hpp"] 
        MACHO_LOADER["llvm_macho_loader.hpp"]
        PRIMITIVES["llvm_primitives.hpp"]
    end
    
    CREATE_CALL --> BACKEND_PARAM
    BACKEND_PARAM --> FORMAT_DETECT
    FORMAT_DETECT --> AVAILABLE_BACKENDS
    
    AVAILABLE_BACKENDS --> FIND_LOADER
    FIND_LOADER --> LLVM_REGISTERED
    LLVM_REGISTERED --> LLVM_LOAD_STUB
    
    LLVM_LOAD_STUB --> BINARY_ANALYSIS
    BINARY_ANALYSIS --> FORMAT_SPECIFIC
    FORMAT_SPECIFIC --> ELF_LOADER
    FORMAT_SPECIFIC --> COFF_LOADER
    FORMAT_SPECIFIC --> MACHO_LOADER
    FORMAT_SPECIFIC --> PRIMITIVES
    
    FORMAT_SPECIFIC --> OGRE_SPEC_GEN
```

**Image Loading Backend Architecture**

The image loading system delegates to format-specific loaders that extract structural information and generate Ogre specifications describing the binary's layout and metadata.

### LLVM Backend Implementation

The LLVM backend, implemented in C++, provides comprehensive support for major binary formats through specialized loaders:

- **ELF Loader** [`lib/bap_llvm/llvm_elf_loader.hpp`](): Handles ELF executables and objects, extracting program headers, section headers, symbols, and relocations
- **COFF Loader** [`lib/bap_llvm/llvm_coff_loader.hpp`](): Processes Windows PE/COFF files, including import/export tables and debugging information
- **Mach-O Loader** [`lib/bap_llvm/llvm_macho_loader.hpp`](): Parses macOS executables, handling load commands, segments, and dynamic linking information

Each loader follows a common pattern of emitting structured data into an Ogre document that describes the binary's organization.

Sources: [lib/bap_llvm/bap_llvm_loader.ml:19-32](), [lib/bap_llvm/llvm_loader.hpp:126-137](), [lib/bap_image/bap_image.ml:373-376]()

## Memory Model and Representation

Once image data is loaded and parsed, BAP constructs a comprehensive memory model that represents the binary's layout in memory. This model forms the foundation for all subsequent analysis by providing structured access to code and data regions.

```mermaid
graph TB
    subgraph "Image Specification"
        OGRE_DOC["Ogre.doc"]
        SPEC_FIELDS["Spec Fields"]
        DERIVE_COMPONENTS["Derive Components"]
    end
    
    subgraph "Memory Construction"
        FROM_SPEC["from_spec"]
        MAKE_SEGTAB["make_segtab"]
        MAKE_SYMTAB["make_symtab"] 
        MEMORY_MAPPING["Memory Mapping"]
    end
    
    subgraph "Memory Structures"
        SEGMENTS["segment table"]
        SYMBOLS["symbol table"]
        MEMMAP["value memmap"]
        WORDS["words"]
    end
    
    subgraph "Access Functions"
        MEMORY_OF_SEGMENT["memory_of_segment"]
        MEMORY_OF_SYMBOL["memory_of_symbol"]
        SYMBOLS_OF_SEGMENT["symbols_of_segment"]
        SEGMENT_OF_SYMBOL["segment_of_symbol"]
    end
    
    OGRE_DOC --> SPEC_FIELDS
    SPEC_FIELDS --> DERIVE_COMPONENTS
    DERIVE_COMPONENTS --> FROM_SPEC
    
    FROM_SPEC --> MAKE_SEGTAB
    FROM_SPEC --> MAKE_SYMTAB
    FROM_SPEC --> MEMORY_MAPPING
    
    MAKE_SEGTAB --> SEGMENTS
    MAKE_SYMTAB --> SYMBOLS
    MEMORY_MAPPING --> MEMMAP
    MEMORY_MAPPING --> WORDS
    
    SEGMENTS --> MEMORY_OF_SEGMENT
    SYMBOLS --> MEMORY_OF_SYMBOL
    SEGMENTS --> SYMBOLS_OF_SEGMENT
    SYMBOLS --> SEGMENT_OF_SYMBOL
```

**Memory Model Construction and Access**

The memory model provides multiple views of the binary's content, allowing efficient access to different types of information through specialized data structures and access functions.

### Memory Structure Components

The memory model consists of several interconnected data structures:

- **`segment table`**: Maps memory regions to segment metadata including permissions and file offsets
- **`symbol table`**: Associates memory locations with symbolic names and type information  
- **`value memmap`**: Provides tagged memory regions with arbitrary metadata attachments
- **`words`**: Enables efficient access to word-sized data at different bit widths

The `from_spec` function [`lib/bap_image/bap_image.ml:386-411`]() orchestrates the construction of these structures from the parsed image specification.

Sources: [lib/bap_image/bap_image.ml:338-347](), [lib/bap_image/bap_image.ml:430-442](), [lib/bap_image/bap_image.ml:281-330]()

## Project Integration and State Management

The final stage of the binary processing pipeline integrates all processed components into a `Project.t` that serves as the central coordination point for analysis. This integration handles state management, library linking, and prepares the project for analysis passes.

```mermaid
graph LR
    subgraph "Project Construction"
        COMPUTE_UNITS["compute_units"]
        MAIN_UNIT["Main Unit"]
        LIB_UNITS["Library Units"]
        STATE_INIT["State Initialization"]
    end
    
    subgraph "State Management"
        STATE_SLOT["State.slot"]
        DISASSEMBLY_STATE["disassembly state"]
        SUBROUTINES_STATE["subroutines state"]
        KB_INTEGRATION["KB Integration"]
    end
    
    subgraph "Final Project"
        PROJECT_T["Project.t"]
        MAIN_INFO["main: unit_info"]
        LIBRARIES["libraries: library list"]
        STORAGE["storage: dict"]
        PROGRAM["program: program term"]
    end
    
    subgraph "Analysis Preparation"
        PASS_SYSTEM["Pass System"]
        MEMORY_ACCESS["Memory Access"]
        SYMBOL_ACCESS["Symbol Access"]
        PROGRAM_ACCESS["Program Access"]
    end
    
    COMPUTE_UNITS --> MAIN_UNIT
    COMPUTE_UNITS --> LIB_UNITS
    MAIN_UNIT --> STATE_INIT
    LIB_UNITS --> STATE_INIT
    
    STATE_INIT --> STATE_SLOT
    STATE_SLOT --> DISASSEMBLY_STATE
    STATE_SLOT --> SUBROUTINES_STATE
    STATE_SLOT --> KB_INTEGRATION
    
    KB_INTEGRATION --> PROJECT_T
    PROJECT_T --> MAIN_INFO
    PROJECT_T --> LIBRARIES
    PROJECT_T --> STORAGE
    PROJECT_T --> PROGRAM
    
    PROJECT_T --> PASS_SYSTEM
    PROJECT_T --> MEMORY_ACCESS
    PROJECT_T --> SYMBOL_ACCESS
    PROJECT_T --> PROGRAM_ACCESS
```

**Project Integration and Analysis Preparation**

The project integration phase combines all processed binary components into a unified analysis target while establishing the infrastructure needed for analysis passes and state management.

### Project Structure

The final `Project.t` structure contains:

- **`main`**: Primary unit information including architecture, memory layout, and symbols
- **`libraries`**: Additional linked libraries with their own unit information  
- **`storage`**: Extensible dictionary for pass-specific data
- **`program`**: Lifted program representation ready for analysis

The `compute_units` function [`lib/bap_project.ml:485-494`]() coordinates the creation of unit information for both the main binary and any linked libraries, while the Knowledge Base integration ensures consistent state management across analysis passes.

Sources: [lib/bap/bap_project.ml:485-534](), [lib/bap/bap_project.ml:157-163](), [lib/bap/bap_project.ml:118-138]()

---

