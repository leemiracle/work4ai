<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/libpeconv · page 2 Core Library Architecture · fetched 2026-11-16 -->

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpeconv/CMakeLists.txt](libpeconv/CMakeLists.txt)
- [libpeconv/include/peconv.h](libpeconv/include/peconv.h)
- [libpeconv/include/peconv/pe_loader.h](libpeconv/include/peconv/pe_loader.h)
- [libpeconv/include/peconv/unicode.h](libpeconv/include/peconv/unicode.h)
- [libpeconv/src/pe_loader.cpp](libpeconv/src/pe_loader.cpp)

</details>



This document provides a comprehensive overview of the libpeconv library's internal architecture, component organization, and subsystem relationships. The library is structured as a collection of specialized modules that work together to provide comprehensive PE (Portable Executable) file manipulation capabilities.

For specific implementation details of individual subsystems, see [PE Loading and Format Conversion](#2.1), [Remote PE Operations](#2.2), [Import Management System](#2.3), [Export Resolution System](#2.4), [PE Header Manipulation](#2.5), [Memory and Process Operations](#2.6), and [Utilities and Support Systems](#2.7).

## Library Structure Overview

The libpeconv library is organized into seven major subsystems, each responsible for distinct aspects of PE file manipulation. The library follows a layered architecture where higher-level operations depend on lower-level utilities and core PE manipulation functions.

### Core Library Components

```mermaid
graph TB
    subgraph "PE Format Operations"
        A[pe_loader] --> B[pe_raw_to_virtual]
        A --> C[pe_virtual_to_raw]
        A --> D[pe_mode_detector]
        E[pe_dumper] --> B
        E --> C
    end
    
    subgraph "Remote Process Operations"  
        F[remote_pe_reader]
        G[peb_lookup]
        H[find_base]
    end
    
    subgraph "Import/Export Management"
        I[imports_loader] --> J[delayed_imports_loader]
        K[fix_imports] --> L[imports_uneraser]
        M[exports_lookup] --> N[exports_mapper]
        O[exported_func] --> N
        P[function_resolver] --> I
        P --> K
    end
    
    subgraph "PE Structure Manipulation"
        Q[pe_hdrs_helper]
        R[relocate]
        S[exceptions_parser]
        T[tls_parser]
    end
    
    subgraph "Memory & Process Control"
        U[hooks]
        V[buffer_util]
        W[caves]
    end
    
    subgraph "Utilities & Parsers"
        X[file_util]
        Y[util]
        Z[resource_parser]
        AA[load_config_util]
    end
    
    A --> Q
    A --> R
    F --> Q
    F --> V
    I --> M
    K --> M
    U --> P
    V --> A
    V --> E
    X --> A
    X --> E
```

Sources: [libpeconv/CMakeLists.txt:10-40](), [libpeconv/include/peconv.h:8-32]()

## Primary Data Flow Pipeline

The library implements a comprehensive PE processing pipeline that handles loading, manipulation, and output of PE files in various formats and contexts.

### PE Processing Workflow

```mermaid
flowchart LR
    subgraph "Input Sources"
        A1[Raw_PE_File]
        A2[Remote_Process_Memory]
        A3[PE_Buffer]
    end
    
    subgraph "Core Processing"
        B1[pe_hdrs_helper] --> B2[pe_raw_to_virtual]
        B2 --> B3[relocate]
        B3 --> B4[imports_loader]
        B4 --> B5[fix_imports]
        B5 --> B6[load_pe_executable]
    end
    
    subgraph "Support Services"
        C1[exports_mapper]
        C2[function_resolver] 
        C3[remote_pe_reader]
        C4[buffer_util]
    end
    
    subgraph "Output Destinations"
        D1[Executable_Memory]
        D2[Dumped_PE_File]
        D3[Injected_Process]
    end
    
    A1 --> B1
    A2 --> C3
    A3 --> B1
    C3 --> B1
    
    C1 --> B4
    C2 --> B4
    C2 --> B5
    C4 --> B2
    C4 --> B6
    
    B6 --> D1
    B6 --> D2
    B6 --> D3
```

Sources: [libpeconv/src/pe_loader.cpp:34-62](), [libpeconv/src/pe_loader.cpp:79-100]()

## Subsystem Interdependencies

The library's modular design allows for flexible composition of functionality while maintaining clear separation of concerns between different PE manipulation aspects.

### Component Dependency Graph

```mermaid
graph TD
    subgraph "Foundation Layer"
        A[buffer_util]
        B[file_util]
        C[util]
        D[pe_hdrs_helper]
    end
    
    subgraph "Core PE Operations"
        E[pe_raw_to_virtual] --> A
        F[pe_virtual_to_raw] --> A
        G[pe_loader] --> E
        G --> F
        G --> D
        H[pe_dumper] --> F
        H --> D
    end
    
    subgraph "Advanced Features"
        I[remote_pe_reader] --> D
        I --> A
        J[imports_loader] --> K[function_resolver]
        L[fix_imports] --> K
        L --> M[exports_mapper]
        N[hooks] --> K
        O[relocate] --> D
    end
    
    subgraph "Specialized Parsers"
        P[exceptions_parser] --> D
        Q[tls_parser] --> D
        R[resource_parser] --> D
        S[load_config_util] --> D
    end
    
    G --> J
    G --> O
    I --> G
    N --> J
```

Sources: [libpeconv/CMakeLists.txt:10-40](), [libpeconv/include/peconv/pe_loader.h:8-9]()

## Key Interface Classes

The library exposes its functionality through several key interface classes and function groups that provide different levels of abstraction for PE manipulation tasks.

### Primary API Surface

| Component | Header File | Primary Functions | Purpose |
|-----------|-------------|------------------|---------|
| `pe_loader` | pe_loader.h | `load_pe_module()`, `load_pe_executable()` | High-level PE loading with format conversion |
| `remote_pe_reader` | remote_pe_reader.h | `read_remote_pe_header()`, `dump_remote_pe()` | Remote process PE extraction |
| `imports_loader` | imports_loader.h | `load_imports()`, `has_valid_import_table()` | Import table processing |
| `fix_imports` | fix_imports.h | `fix_imports_uneraser()`, `fix_imports()` | Import reconstruction |
| `exports_mapper` | exports_mapper.h | `exports_mapper class` | Export address resolution |
| `function_resolver` | function_resolver.h | `t_function_resolver interface` | Custom import resolution |
| `pe_hdrs_helper` | pe_hdrs_helper.h | `get_nt_hdrs()`, `get_image_base()` | PE header manipulation |

Sources: [libpeconv/include/peconv.h:8-32](), [libpeconv/include/peconv/pe_loader.h:19-40]()

## Memory Management Architecture

The library implements a comprehensive memory management system that handles PE buffer allocation, protection settings, and cleanup across different execution contexts.

### Memory Buffer Management

```mermaid
graph LR
    subgraph "Buffer Operations"
        A[alloc_pe_buffer] --> B[set_buffer_protection]
        B --> C[free_pe_buffer]
        D[load_file] --> E[alloc_aligned]
        E --> F[free_file]
    end
    
    subgraph "Protection Modes"
        G[PAGE_EXECUTE_READWRITE]
        H[PAGE_READWRITE]
        I[PAGE_READONLY]
    end
    
    subgraph "Memory Types"
        J[Virtual_PE_Memory]
        K[Raw_PE_Buffer]
        L[Remote_Process_Memory]
    end
    
    A --> G
    A --> H
    A --> I
    
    B --> J
    D --> K
    A --> L
```

The `buffer_util` module manages all memory allocation and deallocation operations, providing consistent interfaces for different memory protection requirements based on whether the PE will be executed directly or used for analysis.

Sources: [libpeconv/src/pe_loader.cpp:15-31](), [libpeconv/src/pe_loader.cpp:49-61]()

## Static Library Configuration

The library is built as a static library with carefully managed dependencies and modular compilation units that can be selectively included based on application requirements.

### Build System Structure

The CMake configuration defines the complete library structure with 39 source files and corresponding header files organized into logical groupings. The build system supports both debug and release configurations with appropriate compiler flags and memory management settings.

Key build characteristics:
- **Static Library Target**: `libpeconv` compiled as `.lib`/`.a` 
- **Multi-Threading**: `/MT` flag for static runtime linking
- **Header Organization**: Public API headers in `include/peconv/`
- **Modular Compilation**: Each subsystem as separate compilation unit
- **Optional Installation**: Configurable via `PECONV_LIB_INSTALL`

Sources: [libpeconv/CMakeLists.txt:1-89]()

---

