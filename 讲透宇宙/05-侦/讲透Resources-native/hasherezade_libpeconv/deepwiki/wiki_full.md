# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libpeconv/CMakeLists.txt](libpeconv/CMakeLists.txt)
- [libpeconv/include/peconv.h](libpeconv/include/peconv.h)
- [libpeconv/include/peconv/unicode.h](libpeconv/include/peconv/unicode.h)
- [tests/test_case2/README.md](tests/test_case2/README.md)
- [tests/test_case2/payload.dll](tests/test_case2/payload.dll)

</details>



This document provides a comprehensive overview of libpeconv, a specialized library for Portable Executable (PE) file manipulation and analysis. It covers the library's core architecture, primary use cases, and key components that enable advanced PE file operations including loading, dumping, import reconstruction, and remote process analysis.

For specific implementation details of individual subsystems, see [Core Library Architecture](#2). For information about the tools built using libpeconv, see [Tools and Applications](#3). For development and testing procedures, see [Development and Testing](#4).

## What is libpeconv

libpeconv is a comprehensive C++ library designed as a "swiss army knife" for custom PE file loading and manipulation. Unlike traditional PE loaders that simply map executables into memory, libpeconv provides fine-grained control over every aspect of the PE loading process, enabling advanced scenarios such as manual import resolution, function hooking, and reconstruction of damaged PE files.

The library serves three primary use cases:

| Use Case | Description | Key Components |
|----------|-------------|----------------|
| **Custom PE Loading** | Load and execute PE files with custom IAT resolution and hooking capabilities | `pe_loader`, `imports_loader`, `hooks` |
| **PE Analysis & Reconstruction** | Analyze, dump, and reconstruct PE files from memory, particularly for malware analysis | `remote_pe_reader`, `fix_imports`, `pe_dumper` |
| **PE File Manipulation** | Convert between raw and virtual formats, apply relocations, and modify PE structures | `pe_raw_to_virtual`, `pe_virtual_to_raw`, `relocate` |

**Sources:** [README.md:10-22](), [README.md:24-79]()

## Core Architecture

The libpeconv library follows a layered architecture with specialized subsystems that can operate independently or in coordination to provide comprehensive PE manipulation capabilities.

### Primary System Components

```mermaid
graph TB
    subgraph "PE_File_Operations"
        pe_loader["pe_loader<br/>Load PE to Memory"]
        pe_dumper["pe_dumper<br/>Dump PE from Memory"]
        pe_virtual_to_raw["pe_virtual_to_raw<br/>Virtual→Raw Conversion"]
        pe_raw_to_virtual["pe_raw_to_virtual<br/>Raw→Virtual Conversion"]
    end
    
    subgraph "Import_Export_Management"
        imports_loader["imports_loader<br/>Import Resolution"]
        delayed_imports_loader["delayed_imports_loader<br/>Delayed Import Handling"]
        fix_imports["fix_imports<br/>Import Table Recovery"]
        exports_lookup["exports_lookup<br/>Export Function Lookup"]
        exports_mapper["exports_mapper<br/>Export Database Management"]
    end
    
    subgraph "Memory_Process_Operations"
        remote_pe_reader["remote_pe_reader<br/>Remote Process PE Access"]
        hooks["hooks<br/>Function Interception"]
        peb_lookup["peb_lookup<br/>Process Environment Block"]
        function_resolver["function_resolver<br/>Address Resolution Interface"]
    end
    
    subgraph "PE_Structure_Analysis"
        pe_hdrs_helper["pe_hdrs_helper<br/>Header Manipulation"]
        relocate["relocate<br/>Address Relocation"]
        exceptions_parser["exceptions_parser<br/>Exception Table Processing"]
        tls_parser["tls_parser<br/>TLS Callback Handling"]
    end
    
    subgraph "Core_Utilities"
        buffer_util["buffer_util<br/>Memory Management"]
        file_util["file_util<br/>File I/O Operations"]
        util["util<br/>System Utilities"]
    end
    
    pe_loader --> pe_raw_to_virtual
    pe_loader --> imports_loader
    pe_dumper --> pe_virtual_to_raw
    imports_loader --> function_resolver
    fix_imports --> exports_mapper
    remote_pe_reader --> pe_hdrs_helper
    hooks --> function_resolver
    
    pe_loader --> relocate
    pe_loader --> exceptions_parser
    imports_loader --> delayed_imports_loader
```

**Sources:** [libpeconv/CMakeLists.txt:10-40](), [libpeconv/include/peconv.h:8-32]()

### Code Entity Mapping

The following diagram maps the natural language system descriptions to their concrete implementations in the codebase:

```mermaid
graph LR
    subgraph "Header_Files"
        peconv_h["peconv.h<br/>Master Include"]
        pe_hdrs_helper_h["pe_hdrs_helper.h"]
        remote_pe_reader_h["remote_pe_reader.h"]
        imports_loader_h["imports_loader.h"]
        fix_imports_h["fix_imports.h"]
        exports_mapper_h["exports_mapper.h"]
    end
    
    subgraph "Implementation_Files"
        pe_hdrs_helper_cpp["pe_hdrs_helper.cpp"]
        remote_pe_reader_cpp["remote_pe_reader.cpp"]  
        imports_loader_cpp["imports_loader.cpp"]
        fix_imports_cpp["fix_imports.cpp"]
        exports_mapper_cpp["exports_mapper.cpp"]
        pe_loader_cpp["pe_loader.cpp"]
        pe_dumper_cpp["pe_dumper.cpp"]
    end
    
    subgraph "Key_Functions"
        load_pe_executable["load_pe_executable()"]
        dump_pe["dump_pe()"]
        fix_iat["fix_iat()"]
        load_imports["load_imports()"]
        get_exported_func["get_exported_func()"]
    end
    
    peconv_h --> pe_hdrs_helper_h
    peconv_h --> remote_pe_reader_h
    peconv_h --> imports_loader_h
    
    pe_hdrs_helper_h --> pe_hdrs_helper_cpp
    remote_pe_reader_h --> remote_pe_reader_cpp
    imports_loader_h --> imports_loader_cpp
    
    pe_loader_cpp --> load_pe_executable
    pe_dumper_cpp --> dump_pe
    fix_imports_cpp --> fix_iat
    imports_loader_cpp --> load_imports
    exports_mapper_cpp --> get_exported_func
```

**Sources:** [libpeconv/include/peconv.h:1-33](), [libpeconv/CMakeLists.txt:42-75]()

## Core Capabilities

libpeconv provides four fundamental capability areas that distinguish it from standard PE loading mechanisms:

### PE Loading with Custom Control
The `pe_loader` subsystem enables loading PE files with complete control over the loading process, including custom import resolution and section mapping. This supports scenarios where standard Windows PE loading is insufficient or undesirable.

### Remote Process PE Analysis
The `remote_pe_reader` component provides the library's flagship capability - reading, analyzing, and reconstructing PE modules from remote process memory. This is essential for malware analysis, reverse engineering, and forensic investigation scenarios.

### Import Table Reconstruction
The `fix_imports` and `imports_loader` systems can reconstruct damaged or deliberately obfuscated import tables, making libpeconv valuable for analyzing packed or protected executables.

### Advanced Function Resolution
The `function_resolver`, `exports_mapper`, and `hooks` components provide sophisticated mechanisms for resolving function addresses and intercepting API calls during PE loading.

**Sources:** [README.md:12-21](), [libpeconv/CMakeLists.txt:10-40]()

## Integration Points

libpeconv integrates with the Windows system through several key interfaces:

| Integration Layer | Components | Purpose |
|-------------------|------------|---------|
| **Win32 API** | `util`, `file_util`, `peb_lookup` | System service access and file operations |
| **Process Memory** | `remote_pe_reader`, `buffer_util` | Remote process memory manipulation |
| **PE Format** | `pe_hdrs_helper`, `relocate`, `exceptions_parser` | Native PE structure manipulation |
| **Import/Export Tables** | `imports_loader`, `exports_lookup`, `fix_imports` | Dynamic linking system integration |

The library is designed to work both as a standalone PE manipulation toolkit and as a foundation for building specialized security tools. For information about applications built using libpeconv, see [Tools and Applications](#3).

**Sources:** [libpeconv/CMakeLists.txt:10-40](), [README.md:16-20]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [libpeconv/CMakeLists.txt](libpeconv/CMakeLists.txt)
- [libpeconv/include/peconv.h](libpeconv/include/peconv.h)
- [libpeconv/include/peconv/unicode.h](libpeconv/include/peconv/unicode.h)
- [run_pe/CMakeLists.txt](run_pe/CMakeLists.txt)

</details>



This document provides essential information for setting up, building, and beginning to use libpeconv in your projects. It covers basic installation, build configuration, and fundamental usage patterns to get you operational quickly.

For detailed information about specific library components, see [Core Library Architecture](#2). For information about the included tools and applications, see [Tools and Applications](#3).

## Overview

libpeconv is a C++ library designed for comprehensive PE (Portable Executable) file manipulation and analysis. The library excels at working with PE files in various states - whether loaded in memory, stored on disk, or running in remote processes. Its primary strengths include remote process PE reading, import table reconstruction, and sophisticated PE header manipulation.

The library consists of a core static library (`libpeconv`) and several demonstration tools including `run_pe` (PE injection tool) and `pe_unmapper` (alignment converter).

## Prerequisites

libpeconv requires:
- CMake 3.0 or later (3.12+ for library build)
- C++ compiler with Windows SDK support
- Visual Studio toolchain (recommended)

The library is Windows-specific due to its reliance on PE file format and Windows APIs for process manipulation.

## Build Configuration

### Basic Build Process

The project uses CMake with a modular structure. The build system supports several configuration options:

| Option | Default | Description |
|--------|---------|-------------|
| `PECONV_BUILD_TESTING` | ON | Enable compilation of test suite |
| `PECONV_LIB_INSTALL` | ON | Enable installation targets |
| `PECONV_UNICODE` | OFF | Enable Unicode support |

### Build System Architecture

```mermaid
graph TD
    A["CMakeLists.txt<br/>Root Build Configuration"] --> B["libpeconv/CMakeLists.txt<br/>Core Library Build"]
    A --> C["run_pe/CMakeLists.txt<br/>PE Injection Tool"]
    A --> D["tests/CMakeLists.txt<br/>Test Suite"]
    
    B --> E["libpeconv.lib<br/>Static Library"]
    C --> F["run_pe.exe<br/>PE Injection Executable"]
    D --> G["Test Executables"]
    
    E --> F
    E --> G
```

Sources: [CMakeLists.txt:1-43](), [libpeconv/CMakeLists.txt:1-89](), [run_pe/CMakeLists.txt:1-31]()

### Standard Build Commands

```bash
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

For Unicode support:
```bash
cmake -DPECONV_UNICODE=ON ..
```

To disable testing:
```bash
cmake -DPECONV_BUILD_TESTING=OFF ..
```

## Library Integration

### Header Structure

The library provides a master header that includes all core functionality:

```mermaid
graph LR
    A["peconv.h<br/>Master Header"] --> B["buffer_util.h<br/>Memory Management"]
    A --> C["pe_loader.h<br/>PE Loading Engine"] 
    A --> D["remote_pe_reader.h<br/>Process Memory Access"]
    A --> E["fix_imports.h<br/>Import Reconstruction"]
    A --> F["exports_mapper.h<br/>Export Resolution"]
    A --> G["hooks.h<br/>Function Hooking"]
    A --> H["pe_hdrs_helper.h<br/>Header Manipulation"]
```

Sources: [libpeconv/include/peconv.h:1-33]()

### Basic Integration Pattern

To use libpeconv in your project:

1. **Include the master header:**
   ```cpp
   #include "peconv.h"
   ```

2. **Link against the static library:**
   ```cmake
   target_link_libraries(your_project libpeconv)
   ```

3. **Set include directories:**
   ```cmake
   include_directories(path/to/libpeconv/include)
   ```

### Core Components Overview

The library architecture centers around several key functional areas:

```mermaid
graph TB
    subgraph "PE_Loading_System"
        A["pe_loader<br/>Load PE to Memory"]
        B["pe_raw_to_virtual<br/>Format Conversion"]
        C["relocate<br/>Address Adjustment"]
    end
    
    subgraph "Import_Management"
        D["imports_loader<br/>Standard Import Loading"]
        E["fix_imports<br/>Import Table Recovery"]
        F["delayed_imports_loader<br/>Delayed Import Handling"]
    end
    
    subgraph "Remote_Operations"
        G["remote_pe_reader<br/>Process Memory Reading"]
        H["pe_dumper<br/>Memory to File Dumping"]
    end
    
    subgraph "Export_Resolution"
        I["exports_lookup<br/>Function Address Resolution"]
        J["exports_mapper<br/>Export Database"]
    end
    
    A --> B
    A --> C
    A --> D
    D --> E
    G --> H
    I --> J
```

Sources: [libpeconv/CMakeLists.txt:10-40](), [libpeconv/CMakeLists.txt:42-75]()

## Simple Usage Examples

### Loading a PE File

```cpp
#include "peconv.h"

// Load PE file from disk
size_t pe_size = 0;
BYTE* pe_buffer = peconv::load_pe_executable("example.exe", pe_size);
if (pe_buffer) {
    // PE loaded successfully
    // ... process the PE ...
    peconv::free_pe_buffer(pe_buffer);
}
```

### Reading PE from Remote Process

```cpp
// Connect to remote process and read PE module
HANDLE process = OpenProcess(PROCESS_VM_READ, FALSE, target_pid);
BYTE* remote_pe = peconv::get_remote_pe_module(process, module_base, pe_size);
if (remote_pe) {
    // Successfully read PE from remote process
    // ... analyze the PE ...
    peconv::free_pe_buffer(remote_pe);
}
```

### Basic Import Fixing

```cpp
// Load PE and fix its imports
BYTE* pe_buffer = peconv::load_pe_executable("packed.exe", pe_size);
if (pe_buffer && peconv::fix_imports(pe_buffer)) {
    // Imports successfully reconstructed
    // PE is now ready for execution or analysis
}
```

## Unicode Configuration

When Unicode support is enabled via `PECONV_UNICODE`, the library provides unified string handling macros:

| Macro | Unicode | ANSI |
|-------|---------|------|
| `tcout` | `wcout` | `cout` |
| `tcerr` | `wcerr` | `cerr` |
| `tstring` | `wstring` | `string` |

Sources: [libpeconv/include/peconv/unicode.h:1-12]()

## Next Steps

Once you have libpeconv built and integrated:

1. **Explore Core Components:** See [Core Library Architecture](#2) for detailed information about individual modules
2. **Learn Remote Operations:** Review [Remote PE Operations](#2.2) for advanced process manipulation techniques  
3. **Understand Import Management:** Study [Import Management System](#2.3) for import reconstruction capabilities
4. **Try the Tools:** Experiment with [RunPE Injection Tool](#3.1) and [PE Unmapper Tool](#3.2)
5. **Run Tests:** Execute the test suite as described in [Testing Framework](#4.2)

The library is designed with a modular architecture - you can use individual components as needed rather than importing the entire functionality set.

Sources: [CMakeLists.txt:1-43](), [libpeconv/CMakeLists.txt:1-89](), [libpeconv/include/peconv.h:1-33]()

---

# Page: Core Library Architecture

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

# Page: PE Loading and Format Conversion

# PE Loading and Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpeconv/include/peconv/pe_dumper.h](libpeconv/include/peconv/pe_dumper.h)
- [libpeconv/include/peconv/pe_loader.h](libpeconv/include/peconv/pe_loader.h)
- [libpeconv/src/pe_dumper.cpp](libpeconv/src/pe_dumper.cpp)
- [libpeconv/src/pe_loader.cpp](libpeconv/src/pe_loader.cpp)
- [libpeconv/src/pe_raw_to_virtual.cpp](libpeconv/src/pe_raw_to_virtual.cpp)
- [libpeconv/src/pe_virtual_to_raw.cpp](libpeconv/src/pe_virtual_to_raw.cpp)

</details>



This document covers the core PE file loading and format conversion capabilities of libpeconv. It focuses on the fundamental operations of reading PE files from disk, converting between raw and virtual formats, and dumping PE images back to files.

For import table management during PE loading, see [Import Management System](#2.3). For remote process PE operations, see [Remote PE Operations](#2.2).

## Core Concepts

PE files exist in two primary formats within libpeconv:

- **Raw Format**: PE file as stored on disk, where sections are positioned according to `PointerToRawData` values with file alignment
- **Virtual Format**: PE file as loaded in memory, where sections are positioned according to `VirtualAddress` values with section alignment

The conversion between these formats is fundamental to PE manipulation, allowing files to be loaded for execution or analysis.

### PE Loading Pipeline

```mermaid
flowchart TD
    A["PE File on Disk"] --> B["load_pe_module()"]
    C["PE Buffer in Memory"] --> B
    B --> D["get_nt_hdrs()"]
    D --> E{"Has Sections?"}
    E -->|No| F["load_no_sec_pe()"]
    E -->|Yes| G["pe_raw_to_virtual()"]
    G --> H["sections_raw_to_virtual()"]
    H --> I{"Relocate Required?"}
    I -->|Yes| J["relocate_module()"]
    I -->|No| K["Virtual PE in Memory"]
    J --> K
    F --> K
    K --> L["load_pe_executable()"]
    L --> M["load_imports()"]
    M --> N["Executable PE"]
```

Sources: [libpeconv/src/pe_loader.cpp:34-77](), [libpeconv/src/pe_raw_to_virtual.cpp:102-144]()

## PE Loading Operations

### Core Loading Functions

The `pe_loader` module provides several loading functions with increasing levels of functionality:

| Function | Purpose | Imports | Relocations | Executable |
|----------|---------|---------|-------------|------------|
| `load_pe_module` | Basic PE loading | No | Optional | Optional |
| `load_pe_executable` | Full executable loading | Yes | Yes | Yes |
| `load_no_sec_pe` | Section-less PE handling | No | No | Optional |

### Loading Process

```mermaid
flowchart LR
    subgraph "Input Processing"
        A["Raw PE Data"]
        B["File Path"]
    end
    
    subgraph "Core Loading Engine"
        C["get_nt_hdrs()"]
        D["get_sections_count()"]
        E["alloc_pe_buffer()"]
        F["sections_raw_to_virtual()"]
        G["relocate_module()"]
    end
    
    subgraph "Output Formats"
        H["Virtual PE Buffer"]
        I["Executable PE Buffer"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [libpeconv/src/pe_loader.cpp:34-62](), [libpeconv/include/peconv/pe_loader.h:19-40]()

The loading process handles several critical steps:

1. **Header Validation**: Uses `get_nt_hdrs()` to validate PE structure
2. **Section Analysis**: Counts sections to determine loading strategy  
3. **Memory Allocation**: Allocates virtual memory using `alloc_pe_buffer()`
4. **Format Conversion**: Maps raw sections to virtual addresses
5. **Relocation**: Applies address relocations if required

## Format Conversion Operations

### Raw to Virtual Conversion

The `pe_raw_to_virtual()` function transforms disk-format PE files into memory-format images:

```mermaid
flowchart TD
    subgraph "Raw PE Structure"
        A["PE Headers"]
        B["Section 1<br/>PointerToRawData"]
        C["Section 2<br/>PointerToRawData"]
        D["Section N<br/>PointerToRawData"]
    end
    
    subgraph "Conversion Process"
        E["get_nt_hdrs()"]
        F["Calculate SizeOfImage"]
        G["alloc_pe_buffer()"]
        H["sections_raw_to_virtual()"]
    end
    
    subgraph "Virtual PE Structure"
        I["PE Headers"]
        J["Section 1<br/>VirtualAddress"]
        K["Section 2<br/>VirtualAddress"]
        L["Section N<br/>VirtualAddress"]
    end
    
    A --> E
    E --> F
    F --> G
    G --> H
    H --> I
    B --> H
    H --> J
    C --> H
    H --> K
    D --> H
    H --> L
```

Sources: [libpeconv/src/pe_raw_to_virtual.cpp:102-144](), [libpeconv/src/pe_raw_to_virtual.cpp:11-100]()

### Virtual to Raw Conversion

The `pe_virtual_to_raw()` function reverses the process, converting memory-format PE back to disk format:

Key operations include:
- **Relocation Handling**: Uses `relocate_module()` to revert to original base address
- **Section Mapping**: Maps virtual sections back to raw file positions  
- **Header Adjustment**: Updates headers for file format compatibility

Sources: [libpeconv/src/pe_virtual_to_raw.cpp:119-171](), [libpeconv/src/pe_virtual_to_raw.cpp:11-117]()

### Section Processing Details

The section conversion functions handle critical mapping operations:

```mermaid
flowchart LR
    subgraph "Section Header Analysis"
        A["IMAGE_SECTION_HEADER"]
        B["VirtualAddress"]
        C["PointerToRawData"] 
        D["SizeOfRawData"]
        E["VirtualSize"]
    end
    
    subgraph "Validation Checks"
        F["validate_ptr()"]
        G["Bounds Checking"]
        H["Size Validation"]
    end
    
    subgraph "Memory Operations"
        I["memcpy()"]
        J["Section Mapping"]
        K["Header Copying"]
    end
    
    A --> F
    B --> G
    C --> G
    D --> H
    E --> H
    F --> I
    G --> I
    H --> I
    I --> J
    I --> K
```

Sources: [libpeconv/src/pe_raw_to_virtual.cpp:40-86](), [libpeconv/src/pe_virtual_to_raw.cpp:44-99]()

## PE Dumping Operations

### Dump Modes

The `pe_dumper` module supports multiple dump modes for different use cases:

| Mode | Description | Use Case |
|------|-------------|----------|
| `PE_DUMP_AUTO` | Auto-detect appropriate mode | General purpose |
| `PE_DUMP_VIRTUAL` | Dump as-is in memory | Memory analysis |
| `PE_DUMP_UNMAP` | Convert to raw format | Standard file format |
| `PE_DUMP_REALIGN` | Realign sections | Unpacked binaries |

### Dump Process Flow

```mermaid
flowchart TD
    A["Virtual PE Buffer"] --> B["dump_pe()"]
    B --> C{"Fix Imports?"}
    C -->|Yes| D["fix_imports()"]
    C -->|No| E["detect_dump_mode()"]
    D --> E
    E --> F{"Dump Mode"}
    F -->|VIRTUAL| G["Direct File Write"]
    F -->|UNMAP| H["pe_virtual_to_raw()"]
    F -->|REALIGN| I["pe_realign_raw_to_virtual()"]
    H --> J["dump_to_file()"]
    I --> J
    G --> J
    J --> K["PE File on Disk"]
```

Sources: [libpeconv/src/pe_dumper.cpp:25-80](), [libpeconv/include/peconv/pe_dumper.h:16-47]()

### Mode Detection Logic

The `detect_dump_mode()` function automatically determines the optimal dump format:

- Uses `is_pe_raw()` to detect raw format PE (returns `PE_DUMP_VIRTUAL`)
- Uses `is_pe_expanded()` to detect expanded PE (returns `PE_DUMP_REALIGN`) 
- Defaults to `PE_DUMP_UNMAP` for standard virtual PE images

Sources: [libpeconv/src/pe_dumper.cpp:13-23]()

## Key Functions and Components

### Primary Loading Functions

- **`load_pe_module()`**: Core loading function with format conversion [libpeconv/src/pe_loader.cpp:34-62]()
- **`load_pe_executable()`**: Full executable preparation including imports [libpeconv/src/pe_loader.cpp:79-99]()
- **`load_no_sec_pe()`**: Handles PE files without standard sections [libpeconv/src/pe_loader.cpp:15-31]()

### Format Conversion Functions

- **`pe_raw_to_virtual()`**: Converts disk format to memory format [libpeconv/src/pe_raw_to_virtual.cpp:102-144]()
- **`pe_virtual_to_raw()`**: Converts memory format to disk format [libpeconv/src/pe_virtual_to_raw.cpp:119-171]()
- **`pe_realign_raw_to_virtual()`**: Creates aligned raw format [libpeconv/src/pe_virtual_to_raw.cpp:173-225]()

### Section Processing Functions

- **`sections_raw_to_virtual()`**: Maps sections from file to memory layout [libpeconv/src/pe_raw_to_virtual.cpp:11-100]()
- **`sections_virtual_to_raw()`**: Maps sections from memory to file layout [libpeconv/src/pe_virtual_to_raw.cpp:11-117]()

### Dumping Functions

- **`dump_pe()`**: Main dumping function with mode selection [libpeconv/src/pe_dumper.cpp:25-80]()
- **`detect_dump_mode()`**: Automatic dump mode detection [libpeconv/src/pe_dumper.cpp:13-23]()

Sources: [libpeconv/include/peconv/pe_loader.h:12-42](), [libpeconv/include/peconv/pe_dumper.h:11-49]()

---

# Page: Remote PE Operations

# Remote PE Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpeconv/include/peconv/remote_pe_reader.h](libpeconv/include/peconv/remote_pe_reader.h)
- [libpeconv/src/remote_pe_reader.cpp](libpeconv/src/remote_pe_reader.cpp)

</details>



## Purpose and Scope

The Remote PE Operations system provides comprehensive functionality for reading, analyzing, and dumping PE (Portable Executable) modules from remote processes. This is libpeconv's flagship capability, enabling security researchers and reverse engineers to extract PE files from running processes, even when those files have been modified, packed, or partially obfuscated in memory.

The system handles the complex task of reading PE structures across process boundaries, managing memory protection changes, and reconstructing complete PE files from their in-memory representations. For information about loading and manipulating PE files locally, see [PE Loading and Format Conversion](#2.1). For import table reconstruction capabilities used in conjunction with remote reading, see [Import Management System](#2.3).

## System Architecture

The Remote PE Operations system is built around a hierarchical set of functions that handle progressively complex memory reading tasks, from basic memory regions to complete PE file reconstruction.

### Core Component Relationships

```mermaid
graph TB
    subgraph "Memory Region Layer"
        A["fetch_region_info()"]
        B["fetch_region_size()"]
        C["fetch_alloc_base()"]
    end
    
    subgraph "Memory Reading Layer" 
        D["read_remote_memory()"]
        E["read_remote_region()"]
        F["read_remote_area()"]
    end
    
    subgraph "PE-Specific Layer"
        G["read_remote_pe_header()"]
        H["get_remote_pe_section()"]
        I["read_remote_pe()"]
    end
    
    subgraph "High-Level Operations"
        J["dump_remote_pe()"]
        K["get_remote_image_size()"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    H --> I
    I --> J
    G --> K
    K --> J
```

Sources: [libpeconv/include/peconv/remote_pe_reader.h:1-135](), [libpeconv/src/remote_pe_reader.cpp:1-426]()

## Memory Region Management

The foundation of remote PE operations is the ability to query and read memory regions from target processes. The system uses Windows memory management APIs to understand the layout and protection attributes of memory regions.

### Memory Region Information Retrieval

The `fetch_region_info` function serves as the primary interface for querying memory region properties:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `fetch_region_info` | Query memory region properties | `processHandle`, `moduleBase`, `page_info` |
| `fetch_region_size` | Calculate readable region size | `processHandle`, `moduleBase` |  
| `fetch_alloc_base` | Get allocation base address | `processHandle`, `moduleBase` |

The system handles memory region boundaries by calculating offsets and available space within regions [libpeconv/src/remote_pe_reader.cpp:20-31]().

Sources: [libpeconv/src/remote_pe_reader.cpp:10-53](), [libpeconv/include/peconv/remote_pe_reader.h:17-30]()

## Memory Reading Pipeline

The remote memory reading system implements a robust, multi-layered approach to handle various memory access scenarios and error conditions.

### Reading Strategy Flow

```mermaid
flowchart TD
    A["HANDLE processHandle"] --> B["read_remote_memory()"]
    B --> C{"ReadProcessMemory() Success?"}
    C -->|Yes| D["Return read_size"]
    C -->|No| E{"ERROR_PARTIAL_COPY?"}
    E -->|Yes| F["_search_readable_size()"]
    E -->|No| G["Return 0"]
    F --> H["Binary search for max readable size"]
    H --> I["ReadProcessMemory() with found size"]
    I --> D
    
    J["read_remote_region()"] --> K{"Force Access Needed?"}
    K -->|Yes| L["VirtualProtectEx() to PAGE_READONLY"]
    K -->|No| M["read_remote_memory()"]
    L --> M
    M --> N{"PAGE_GUARD detected?"}
    N -->|Yes| O["Retry read_remote_memory()"]
    N -->|No| P["Restore original protection"]
    O --> P
    P --> Q["Return bytes read"]
    
    R["read_remote_area()"] --> S["Loop through memory regions"]
    S --> T["read_remote_region() per region"]
    T --> U{"Read successful?"}
    U -->|No| V["Skip region, continue"]
    U -->|Yes| W["Add to total read"]
    V --> S
    W --> S
```

Sources: [libpeconv/src/remote_pe_reader.cpp:106-248](), [libpeconv/include/peconv/remote_pe_reader.h:32-78]()

### Error Handling and Robustness

The `_search_readable_size` function implements a binary search algorithm to find the maximum readable memory size when partial reads occur [libpeconv/src/remote_pe_reader.cpp:61-104](). This handles hardware-corrupted pages and memory protection issues gracefully.

The `force_access` parameter enables temporary permission changes via `VirtualProtectEx`, though this should only be used on suspended processes [libpeconv/src/remote_pe_reader.cpp:174-184]().

Sources: [libpeconv/src/remote_pe_reader.cpp:61-104](), [libpeconv/src/remote_pe_reader.cpp:150-201]()

## PE-Specific Reading Operations

The system provides specialized functions for reading PE structures, handling the complexities of PE file format validation and section-by-section reading.

### PE Header Reading

The `read_remote_pe_header` function validates PE headers during the reading process:

1. Reads memory area using `read_remote_area`
2. Validates NT headers using `get_nt_hdrs`  
3. Calculates minimum required size based on architecture (32/64-bit)
4. Ensures sufficient data was read for complete headers

Sources: [libpeconv/src/remote_pe_reader.cpp:250-277](), [libpeconv/include/peconv/remote_pe_reader.h:80-89]()

### Section-by-Section Reading

The `get_remote_pe_section` function enables reading individual PE sections with optional alignment rounding:

```mermaid
graph LR
    A["get_remote_pe_section()"] --> B["read_remote_pe_header()"]
    B --> C["get_section_hdr()"]
    C --> D{"section_hdr->VirtualSize > 0?"}
    D -->|No| E["Return NULL"]
    D -->|Yes| F{"roundup flag set?"}
    F -->|Yes| G["roundup_to_unit() with section alignment"]
    F -->|No| H["Use VirtualSize directly"]
    G --> I["alloc_unaligned()"]
    H --> I
    I --> J["read_remote_memory() at VirtualAddress"]
    J --> K{"Read failed?"}
    K -->|Yes| L["read_remote_area() fallback"]
    K -->|No| M["Return buffer"]
    L --> M
```

Sources: [libpeconv/src/remote_pe_reader.cpp:291-323](), [libpeconv/include/peconv/remote_pe_reader.h:91-104]()

## Complete PE File Reading

The `read_remote_pe` function orchestrates the reading of entire PE files by combining header reading with systematic section reading.

### PE Reading Process

The function performs these steps:
1. Validates output buffer size against module size
2. Reads PE headers using `read_remote_pe_header`
3. Validates section header alignment with `is_valid_sections_hdr_offset`
4. Iterates through all sections using `get_sections_count`
5. Reads each section at its virtual address offset
6. Updates total read size based on section boundaries

For each section, it calculates the virtual size using `get_virtual_sec_size` and ensures buffer bounds are respected [libpeconv/src/remote_pe_reader.cpp:358-372]().

Sources: [libpeconv/src/remote_pe_reader.cpp:325-377](), [libpeconv/include/peconv/remote_pe_reader.h:106-109]()

## PE Dumping Operations

The `dump_remote_pe` function provides high-level PE extraction capabilities, combining remote reading with file output and optional import reconstruction.

### Dumping Pipeline

| Stage | Function | Purpose |
|-------|----------|---------|
| Size Detection | `get_remote_image_size` | Determine PE image size from headers |
| Buffer Allocation | `alloc_pe_buffer` | Allocate appropriately-sized buffer |
| PE Reading | `read_remote_pe` | Extract complete PE from remote process |
| PE Dumping | `dump_pe` | Write PE to disk with format conversion |
| Cleanup | `free_pe_buffer` | Release allocated memory |

The dumping process supports various output modes via the `t_pe_dump_mode` parameter and can integrate with `ExportsMapper` for import table reconstruction [libpeconv/src/remote_pe_reader.cpp:416-419]().

Sources: [libpeconv/src/remote_pe_reader.cpp:388-424](), [libpeconv/include/peconv/remote_pe_reader.h:112-125]()

## Process Handle Requirements

The remote PE operations require specific Windows process handle privileges:

- **PROCESS_VM_READ**: Required for all memory reading operations
- **PROCESS_QUERY_INFORMATION**: Required for memory region queries
- **PROCESS_VM_OPERATION**: Required when using `force_access` parameter

The system integrates with other libpeconv components for complete functionality, particularly the PE dumping system ([PE Loading and Format Conversion](#2.1)) and import reconstruction ([Import Management System](#2.3)).

Sources: [libpeconv/include/peconv/remote_pe_reader.h:33-75]()

---

# Page: Import Management System

# Import Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpeconv/include/peconv/fix_imports.h](libpeconv/include/peconv/fix_imports.h)
- [libpeconv/include/peconv/imports_loader.h](libpeconv/include/peconv/imports_loader.h)
- [libpeconv/include/peconv/imports_uneraser.h](libpeconv/include/peconv/imports_uneraser.h)
- [libpeconv/src/fix_imports.cpp](libpeconv/src/fix_imports.cpp)
- [libpeconv/src/imports_loader.cpp](libpeconv/src/imports_loader.cpp)
- [libpeconv/src/imports_uneraser.cpp](libpeconv/src/imports_uneraser.cpp)

</details>



## Purpose and Scope

The Import Management System provides comprehensive functionality for loading, analyzing, recovering, and reconstructing PE import tables. This system handles both standard import loading from intact PE files and advanced recovery of damaged, obfuscated, or partially erased import tables commonly found in packed executables and malware samples.

For export-related functionality, see [Export Resolution System](#2.4). For PE header operations, see [PE Header Manipulation](#2.5).

## System Architecture

The Import Management System consists of three primary subsystems working together to handle all aspects of PE import processing:

```mermaid
graph TB
    subgraph "Import Management System"
        subgraph "Standard Import Loading"
            A["ImportThunksCallback"]
            B["process_import_table()"]
            C["load_imports()"]
            D["FillImportThunks"]
        end
        
        subgraph "Import Fixing & Recovery"
            E["fix_imports()"]
            F["ImportedDllCoverage"]
            G["find_covering_dll()"]
            H["ImpsNotCovered"]
        end
        
        subgraph "Import Unerasing"
            I["ImportsUneraser"]
            J["uneraseDllImports()"]
            K["uneraseDllName()"]
            L["findNameInBinaryAndFill()"]
        end
        
        subgraph "External Dependencies"
            M["ExportsMapper"]
            N["t_function_resolver"]
            O["ExportedFunc"]
        end
    end
    
    B --> A
    C --> D
    D --> A
    E --> F
    E --> I
    F --> G
    F --> H
    I --> J
    I --> K
    I --> L
    
    E --> M
    F --> M
    C --> N
    D --> N
    F --> O
    I --> O
```

Sources: [libpeconv/src/imports_loader.cpp:1-382](), [libpeconv/src/fix_imports.cpp:1-309](), [libpeconv/src/imports_uneraser.cpp:1-245]()

## Standard Import Loading

### Import Processing Pipeline

The standard import loading system processes intact import tables using a callback-based architecture:

```mermaid
flowchart LR
    subgraph "Import Table Processing"
        A["PE Module"] --> B["process_import_table()"]
        B --> C["process_dlls()"]
        C --> D["process_imp_functions_tpl<>()"]
        D --> E["ImportThunksCallback.processThunks()"]
    end
    
    subgraph "Callback Implementations"
        F["FillImportThunks"]
        G["CollectThunksCallback"]
        H["CollectImportsCallback"]
    end
    
    subgraph "Resolution Services"
        I["t_function_resolver"]
        J["default_func_resolver"]
    end
    
    E --> F
    E --> G
    E --> H
    F --> I
    F --> J
```

Sources: [libpeconv/src/imports_loader.cpp:269-286](), [libpeconv/src/imports_loader.cpp:222-267](), [libpeconv/src/imports_loader.cpp:178-219]()

### Core Import Loading Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ImportThunksCallback` | Abstract callback interface | `processThunks()` |
| `FillImportThunks` | Resolves and fills import addresses | `processThunks_tpl<>()` |
| `CollectThunksCallback` | Collects import thunk RVAs | `processThunks()` |
| `CollectImportsCallback` | Collects import metadata | `processThunks_tpl<>()` |
| `ImportsCollection` | Container for collected imports | `thunkToFunc` map |

Sources: [libpeconv/include/peconv/imports_loader.h:20-42](), [libpeconv/include/peconv/imports_loader.h:45-66](), [libpeconv/src/imports_loader.cpp:7-78]()

### Template-Based Architecture

The system uses template functions to handle both 32-bit and 64-bit PE formats:

- `process_imp_functions_tpl<T_FIELD, T_IMAGE_THUNK_DATA>()` - processes import functions generically
- `processThunks_tpl<T_FIELD, T_IMAGE_THUNK_DATA>()` - handles thunk processing for both architectures
- Template parameters: `DWORD`/`ULONGLONG` for field types, `IMAGE_THUNK_DATA32`/`IMAGE_THUNK_DATA64` for structures

Sources: [libpeconv/src/imports_loader.cpp:178-219](), [libpeconv/src/imports_loader.cpp:40-74](), [libpeconv/src/imports_loader.cpp:143-170]()

## Import Fixing and Recovery System

### Import Recovery Workflow

The import fixing system reconstructs damaged import tables by analyzing filled import addresses and matching them to available exports:

```mermaid
flowchart TD
    subgraph "Import Recovery Process"
        A["Damaged PE Module"] --> B["fix_imports()"]
        B --> C["find_addresses_to_fill<>()"]
        C --> D["ImportedDllCoverage.findCoveringDll()"]
        D --> E["find_covering_dll()"]
        E --> F["mapAddressesToFunctions()"]
        F --> G["ImportsUneraser.uneraseDllImports()"]
        G --> H["Recovered Import Table"]
    end
    
    subgraph "Analysis Components"
        I["get_all_dlls_exporting_function()"]
        J["get_dlls_intersection()"]
        K["map_addresses_to_functions()"]
    end
    
    subgraph "Data Structures"
        L["std::set<ULONGLONG> addresses"]
        M["std::map<ULONGLONG, std::set<ExportedFunc>> addrToFunc"]
        N["ImpsNotCovered notFound"]
    end
    
    E --> I
    E --> J
    F --> K
    C --> L
    F --> M
    G --> N
```

Sources: [libpeconv/src/fix_imports.cpp:216-308](), [libpeconv/src/fix_imports.cpp:76-123](), [libpeconv/src/fix_imports.cpp:125-139]()

### ImportedDllCoverage Class

The `ImportedDllCoverage` class is central to the recovery process, determining which DLL can cover the most imported functions:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `findCoveringDll()` | Finds DLL that covers most addresses | `bool` |
| `mapAddressesToFunctions()` | Maps addresses to specific exports | `size_t` |
| `isMappingComplete()` | Checks if all addresses are mapped | `bool` |

Key data members:
- `std::set<ULONGLONG> &addresses` - function addresses to cover
- `std::map<ULONGLONG, std::set<ExportedFunc>> addrToFunc` - mapping results  
- `std::set<ULONGLONG> notFound` - unmapped addresses
- `std::string dllName` - identified covering DLL

Sources: [libpeconv/include/peconv/fix_imports.h:52-118](), [libpeconv/src/fix_imports.cpp:125-205]()

### DLL Coverage Algorithm

The covering DLL algorithm implements intersection-based selection:

1. **Initial Collection**: `get_all_dlls_exporting_function()` finds all DLLs exporting each address
2. **Intersection Analysis**: `get_dlls_intersection()` finds common DLLs across functions  
3. **Priority Selection**: Earlier addresses have higher priority in DLL selection
4. **Fallback Handling**: Reserve sets handle cases where no complete intersection exists

Sources: [libpeconv/src/fix_imports.cpp:47-74](), [libpeconv/src/fix_imports.cpp:66-74](), [libpeconv/src/fix_imports.cpp:76-123]()

## Import Unerasing System

### ImportsUneraser Class Architecture

The `ImportsUneraser` class recovers partially erased import table information:

```mermaid
graph TB
    subgraph "ImportsUneraser Operations"
        A["uneraseDllImports()"] --> B["fillImportNames<>()"]
        B --> C["writeFoundFunction<>()"]
        B --> D["findNameInBinaryAndFill<>()"]
        
        E["uneraseDllName()"] --> F["writeFoundDllName()"]
        E --> G["find_ending_cave()"]
    end
    
    subgraph "Template Specializations"
        H["fillImportNames<DWORD, IMAGE_THUNK_DATA32>()"]
        I["fillImportNames<ULONGLONG, IMAGE_THUNK_DATA64>()"]
        J["writeFoundFunction<DWORD, IMAGE_THUNK_DATA32>()"]
        K["writeFoundFunction<ULONGLONG, IMAGE_THUNK_DATA64>()"]
    end
    
    subgraph "Data Recovery Methods"
        L["search_name()"] --> D
        M["Memory Cave Allocation"] --> G
        N["Ordinal Fallback"] --> C
    end
    
    B --> H
    B --> I
    C --> J
    C --> K
```

Sources: [libpeconv/src/imports_uneraser.cpp:230-244](), [libpeconv/src/imports_uneraser.cpp:40-62](), [libpeconv/src/imports_uneraser.cpp:165-228]()

### Name Recovery Mechanisms

The system employs multiple strategies for recovering function names:

| Strategy | Function | Success Condition |
|----------|----------|-------------------|
| Direct Name Write | `writeFoundFunction<>()` | Valid pointer to name location |
| Binary Name Search | `findNameInBinaryAndFill<>()` | Name found in binary via `search_name()` |
| Ordinal Fallback | Template functions | Function ordinal available when name fails |

Sources: [libpeconv/src/imports_uneraser.cpp:135-163](), [libpeconv/src/imports_uneraser.cpp:64-133](), [libpeconv/src/imports_uneraser.cpp:7-20]()

### DLL Name Recovery

For erased DLL names, the system:

1. **Validates Existing Pointer**: Checks if current name pointer is valid
2. **Allocates Memory Cave**: Uses `find_ending_cave()` for new name storage  
3. **Updates Import Descriptor**: Sets new RVA in `IMAGE_IMPORT_DESCRIPTOR.Name`
4. **Writes DLL Name**: Copies full DLL name with extension

Sources: [libpeconv/src/imports_uneraser.cpp:40-62](), [libpeconv/src/imports_uneraser.cpp:22-38]()

## Integration with External Systems

### ExportsMapper Integration

The Import Management System relies heavily on the `ExportsMapper` for function resolution:

- `ExportsMapper.find_export_by_va()` - locates export by virtual address
- `ExportsMapper.find_exports_by_va()` - finds all exports at address (forwarded functions)
- `ExportsMapper.get_dll_fullname()` - retrieves DLL name with extension

Sources: [libpeconv/src/fix_imports.cpp:35-38](), [libpeconv/src/fix_imports.cpp:51-55](), [libpeconv/src/fix_imports.cpp:300-301]()

### Function Resolver Integration

Standard import loading integrates with the function resolver system:

- `t_function_resolver` - abstract interface for function resolution
- `default_func_resolver` - default implementation using system APIs
- `resolve_func()` - resolves function by name or ordinal

Sources: [libpeconv/src/imports_loader.cpp:43-45](), [libpeconv/src/imports_loader.cpp:303-306](), [libpeconv/src/imports_loader.cpp:55-64]()

### Error Handling and Diagnostics

The system provides comprehensive error tracking:

- `ImpsNotCovered` - tracks functions that couldn't be recovered
- `validate_ptr()` - ensures memory safety throughout processing
- Debug output conditionally compiled with `_DEBUG` macro

Sources: [libpeconv/include/peconv/fix_imports.h:28-42](), [libpeconv/src/fix_imports.cpp:207-213](), [libpeconv/src/imports_uneraser.cpp:209-210]()

---

# Page: Export Resolution System

# Export Resolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpeconv/include/peconv/exported_func.h](libpeconv/include/peconv/exported_func.h)
- [libpeconv/include/peconv/exports_lookup.h](libpeconv/include/peconv/exports_lookup.h)
- [libpeconv/include/peconv/exports_mapper.h](libpeconv/include/peconv/exports_mapper.h)
- [libpeconv/include/peconv/file_util.h](libpeconv/include/peconv/file_util.h)
- [libpeconv/src/exported_func.cpp](libpeconv/src/exported_func.cpp)
- [libpeconv/src/exports_lookup.cpp](libpeconv/src/exports_lookup.cpp)
- [libpeconv/src/exports_mapper.cpp](libpeconv/src/exports_mapper.cpp)
- [libpeconv/src/file_util.cpp](libpeconv/src/file_util.cpp)

</details>



The Export Resolution System provides comprehensive services for parsing, mapping, and resolving exported functions from PE modules. This system builds and maintains lookup tables that associate function addresses with their corresponding exported function metadata, supporting both named functions and ordinal-based exports. It handles complex scenarios including function forwarders, multiple DLL versions, and provides bidirectional mapping between virtual addresses and function identifiers.

For information about import table processing and reconstruction, see [Import Management System](#2.3). For details about PE header parsing and validation, see [PE Header Manipulation](#2.5).

## Core Architecture

The Export Resolution System is built around three primary components that work together to provide comprehensive export mapping and resolution capabilities.

```mermaid
graph TB
    subgraph "Export Resolution System"
        subgraph "Core Classes"
            EM["ExportsMapper<br/>Central Export Database"]
            EF["ExportedFunc<br/>Function Metadata"]
            DR["DllInfo<br/>Module Information"]
        end
        
        subgraph "Lookup Functions"
            GEF["get_exported_func()<br/>Direct Function Lookup"]
            GEN["get_exported_names()<br/>Name Enumeration"]
            RDN["read_dll_name()<br/>Module Name Reader"]
        end
        
        subgraph "Resolution Services"
            EBR["export_based_resolver<br/>Function Address Resolution"]
            DFR["default_func_resolver<br/>Fallback Resolution"]
        end
        
        subgraph "Internal Mappings"
            VTF["va_to_func<br/>Address → Function Set"]
            FTV["func_to_va<br/>Function → Address"]
            FL["forwarders_lookup<br/>Forwarder Resolution"]
            DTB["dll_shortname_to_base<br/>Name → Base Mapping"]
        end
    end
    
    subgraph "PE Module Input"
        PM["PE Module<br/>Export Directory"]
        ED["IMAGE_EXPORT_DIRECTORY<br/>Export Table Structure"]
    end
    
    subgraph "Integration Points"
        IMS["Import Management System"]
        PHL["PE Header Manipulation"]
    end
    
    PM --> EM
    ED --> GEF
    EM --> VTF
    EM --> FTV  
    EM --> FL
    EM --> DTB
    EM --> DR
    GEF --> EF
    EBR --> DFR
    EBR --> GEF
    EM --> IMS
    EM --> PHL
    
    style EM fill:#e1f5fe
    style EF fill:#e8f5e8
    style VTF fill:#fff3e0
```

**Core Export Resolution Architecture**

Sources: [libpeconv/include/peconv/exports_mapper.h:61-224](), [libpeconv/include/peconv/exported_func.h:53-129](), [libpeconv/include/peconv/exports_lookup.h:17-50]()

## ExportsMapper Class

The `ExportsMapper` class serves as the central database for all exported functions, maintaining comprehensive lookup tables and providing bidirectional mapping between function addresses and function metadata.

### Primary Data Structures

The `ExportsMapper` maintains several critical mapping structures:

| Mapping | Purpose | Key Type | Value Type |
|---------|---------|----------|------------|
| `va_to_func` | Address to function lookup | `ULONGLONG` | `std::set<ExportedFunc>` |
| `func_to_va` | Function to address lookup | `ExportedFunc` | `ULONGLONG` |
| `forwarders_lookup` | Forwarder resolution | `ExportedFunc` | `std::set<ExportedFunc>` |
| `dll_shortname_to_base` | Name to base mapping | `std::string` | `std::set<ULONGLONG>` |
| `dll_base_to_info` | Base to module info | `ULONGLONG` | `DllInfo` |

### Core Operations

```mermaid
graph LR
    subgraph "ExportsMapper Operations"
        ATL["add_to_lookup()<br/>Module Registration"]
        FEBRVA["find_exports_by_va()<br/>Address Resolution"]
        FEBVA["find_export_by_va()<br/>Single Function Lookup"]
        FDBFVA["find_dll_base_by_func_va()<br/>Base Address Location"]
        GDP["get_dll_path()<br/>Path Resolution"]
    end
    
    subgraph "Internal Processing"
        AFTL["add_function_to_lookup()<br/>Individual Function Processing"]
        AF["add_forwarded()<br/>Forwarder Detection"]
        RF["resolve_forwarders()<br/>Forwarder Resolution"]
        MOLT["make_ord_lookup_tables()<br/>Ordinal Table Generation"]
    end
    
    subgraph "Data Association"
        AVAF["associateVaAndFunc()<br/>Bidirectional Mapping"]
        ATM["add_to_maps()<br/>Mapping Integration"]
    end
    
    ATL --> MOLT
    ATL --> AFTL
    AFTL --> AF
    AFTL --> ATM
    ATM --> AVAF
    ATM --> RF
    FEBRVA --> AVAF
    FEBVA --> FEBRVA
    
    style ATL fill:#e1f5fe
    style AVAF fill:#fff3e0
```

**ExportsMapper Operation Flow**

Sources: [libpeconv/src/exports_mapper.cpp:200-273](), [libpeconv/include/peconv/exports_mapper.h:65-96](), [libpeconv/include/peconv/exports_mapper.h:194-199]()

### Module Registration Process

The `add_to_lookup` method processes PE modules to extract and register their exported functions:

1. **Export Directory Validation**: Validates the export table structure using `is_valid_export_table()` [libpeconv/src/exports_mapper.cpp:141-174]()
2. **DLL Information Creation**: Creates `DllInfo` structures containing module metadata [libpeconv/src/exports_mapper.cpp:213-218]()
3. **Ordinal Table Generation**: Builds ordinal-to-function mappings via `make_ord_lookup_tables()` [libpeconv/src/exports_mapper.cpp:43-73]()
4. **Named Function Processing**: Iterates through named exports and processes each function [libpeconv/src/exports_mapper.cpp:234-256]()
5. **Ordinal-Only Function Processing**: Handles functions exported only by ordinal [libpeconv/src/exports_mapper.cpp:257-268]()

Sources: [libpeconv/src/exports_mapper.cpp:200-273]()

## ExportedFunc Class

The `ExportedFunc` class encapsulates metadata about individual exported functions, supporting both named and ordinal-based exports with comprehensive comparison and formatting capabilities.

### Function Representation

```mermaid
graph TB
    subgraph "ExportedFunc Structure"
        subgraph "Core Fields"
            LN["libName<br/>std::string<br/>Normalized DLL Name"]
            FN["funcName<br/>std::string<br/>Function Name"]
            FO["funcOrdinal<br/>DWORD<br/>Export Ordinal"]
            IBO["isByOrdinal<br/>bool<br/>Ordinal-Only Export"]
        end
        
        subgraph "Constructors"
            C1["ExportedFunc(libName, funcName, ordinal)<br/>Named Function Constructor"]
            C2["ExportedFunc(libName, ordinal)<br/>Ordinal-Only Constructor"]
            C3["ExportedFunc(forwarderName)<br/>Forwarder String Constructor"]
            CC["ExportedFunc(other)<br/>Copy Constructor"]
        end
        
        subgraph "Operations"
            TS["toString()<br/>Full Function Description"]
            NTS["nameToString()<br/>Function Name/Ordinal"]
            IV["isValid()<br/>Validity Check"]
            FN2["formatName()<br/>Name Normalization"]
        end
        
        subgraph "Comparison Methods"
            ITSFN["isTheSameFuncName()<br/>Function Name Comparison"]
            ITSDN["isTheSameDllName()<br/>DLL Name Comparison"]
            ITSF["isTheSameFunc()<br/>Complete Function Comparison"]
            OP["operator<<br/>Ordering Comparison"]
        end
    end
    
    C1 --> LN
    C2 --> LN
    C3 --> LN
    LN --> FN2
    TS --> LN
    TS --> FN
    TS --> FO
    ITSFN --> FN
    ITSFN --> FO
    ITSDN --> LN
    
    style LN fill:#e8f5e8
    style C3 fill:#fff3e0
```

**ExportedFunc Class Structure and Operations**

Sources: [libpeconv/include/peconv/exported_func.h:53-129](), [libpeconv/src/exported_func.cpp:106-154]()

### Forwarder String Processing

The system handles forwarder strings (format: `DLL.FunctionName`) through specialized parsing:

1. **DLL Name Extraction**: Uses `get_dll_shortname()` to extract and normalize the DLL name [libpeconv/src/exported_func.cpp:131]()
2. **Function Name Parsing**: Extracts function name using `get_func_name()` [libpeconv/src/exported_func.cpp:132]()
3. **Ordinal String Handling**: Processes ordinal strings in format `#123` using `is_ordinal_string()` and `ordinal_string_to_val()` [libpeconv/src/exported_func.cpp:142-146]()

Sources: [libpeconv/src/exported_func.cpp:129-154](), [libpeconv/src/exported_func.cpp:64-93]()

## Export Lookup Functions

The export lookup functions provide direct access to exported functions from PE modules without requiring the full `ExportsMapper` infrastructure.

### Function Resolution Process

```mermaid
sequenceDiagram
    participant Client
    participant get_exported_func
    participant get_export_directory
    participant Export_Table
    participant get_export_by_ord
    participant is_wanted_func
    
    Client->>get_exported_func: modulePtr, function_name
    get_exported_func->>get_export_directory: modulePtr
    get_export_directory-->>get_exported_func: IMAGE_EXPORT_DIRECTORY*
    
    alt Function is ordinal
        get_exported_func->>get_export_by_ord: modulePtr, exp, ordinal
        get_export_by_ord->>Export_Table: Iterate functions by ordinal
        Export_Table-->>get_export_by_ord: Function RVA
        get_export_by_ord-->>get_exported_func: FARPROC
    else Function is named
        get_exported_func->>Export_Table: Iterate named exports
        Export_Table->>is_wanted_func: Compare names
        is_wanted_func-->>Export_Table: Match result
        Export_Table-->>get_exported_func: Function RVA
    end
    
    alt Function is forwarder
        get_exported_func->>get_exported_func: Return NULL (forwarded)
    else Normal function
        get_exported_func-->>Client: FARPROC
    end
```

**Export Function Resolution Sequence**

Sources: [libpeconv/src/exports_lookup.cpp:100-146](), [libpeconv/src/exports_lookup.cpp:56-76]()

### Export-Based Resolver

The `export_based_resolver` class provides a function resolver implementation that uses export table lookup as the primary resolution method:

- **Primary Resolution**: Uses `get_exported_func()` for direct export table lookup [libpeconv/src/exports_lookup.cpp:156]()
- **Fallback Resolution**: Falls back to `default_func_resolver` if export lookup fails [libpeconv/src/exports_lookup.cpp:167]()
- **Library Loading**: Automatically loads required DLLs using `LoadLibraryA()` [libpeconv/src/exports_lookup.cpp:150]()

Sources: [libpeconv/src/exports_lookup.cpp:148-179](), [libpeconv/include/peconv/exports_lookup.h:33-43]()

## Address Resolution and Forwarder Handling

The Export Resolution System handles complex scenarios including function forwarders and provides robust address-to-function mapping capabilities.

### Forwarder Resolution Architecture

```mermaid
graph TB
    subgraph "Forwarder Processing Pipeline"
        subgraph "Detection Phase"
            FNL["forwarder_name_len()<br/>Forwarder Validation"]
            AF["add_forwarded()<br/>Forwarder Registration"]
        end
        
        subgraph "Resolution Phase"
            RF["resolve_forwarders()<br/>Forwarder Resolution"]
            FL["forwarders_lookup<br/>std::map<ExportedFunc, std::set<ExportedFunc>>"]
            AVAF["associateVaAndFunc()<br/>Address Association"]
        end
        
        subgraph "Address Mapping"
            VTF["va_to_func<br/>std::map<ULONGLONG, std::set<ExportedFunc>>"]
            FTV["func_to_va<br/>std::map<ExportedFunc, ULONGLONG>"]
        end
        
        subgraph "String Processing"
            FDF["format_dll_func()<br/>DLL.Function Formatting"]
            GDSFN["get_dll_shortname()<br/>DLL Name Extraction"]
            GFN["get_func_name()<br/>Function Name Extraction"]
        end
    end
    
    FNL --> AF
    AF --> FDF
    FDF --> GDSFN
    FDF --> GFN
    AF --> FL
    FL --> RF
    RF --> AVAF
    AVAF --> VTF
    AVAF --> FTV
    
    style FL fill:#fff3e0
    style RF fill:#e1f5fe
```

**Forwarder Resolution System Architecture**

The forwarder resolution process handles functions that redirect to other DLLs:

1. **Forwarder Detection**: `forwarder_name_len()` validates forwarder strings by checking for valid DLL.Function format [libpeconv/src/exported_func.cpp:36-62]()
2. **Forwarder Registration**: `add_forwarded()` processes forwarder strings and adds them to the forwarders lookup table [libpeconv/src/exports_mapper.cpp:92-120]()
3. **Resolution**: `resolve_forwarders()` maps forwarded functions to their actual addresses when available [libpeconv/src/exports_mapper.cpp:75-90]()

Sources: [libpeconv/src/exports_mapper.cpp:75-120](), [libpeconv/src/exported_func.cpp:36-62](), [libpeconv/src/exported_func.cpp:95-104]()

### Virtual Address Resolution

The system provides multiple methods for resolving function addresses:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `find_exports_by_va()` | `const std::set<ExportedFunc>*` | Returns all functions at a given VA (includes aliases) |
| `find_export_by_va()` | `const ExportedFunc*` | Returns primary function at a given VA |
| `find_dll_base_by_func_va()` | `ULONGLONG` | Finds the base address of the DLL containing a function |

The address resolution process uses efficient lookup structures and range checking to locate functions within loaded modules [libpeconv/include/peconv/exports_mapper.h:100-128]().

Sources: [libpeconv/include/peconv/exports_mapper.h:100-128](), [libpeconv/include/peconv/exports_mapper.h:113-128]()

## Integration with Import System

The Export Resolution System provides critical services to the Import Management System for resolving import table entries and recovering damaged import information.

### Export-Import Integration Points

The ExportsMapper integrates with import resolution through several key interfaces:

- **Function Address Provision**: Supplies resolved function addresses for import table reconstruction
- **DLL Path Resolution**: Provides `get_dll_path()` and `get_dll_paths()` for locating required modules [libpeconv/include/peconv/exports_mapper.h:133-151]()
- **Forwarder Chain Resolution**: Resolves complex forwarder chains that span multiple DLLs
- **Name-to-Address Mapping**: Enables recovery of import addresses from function names

The system maintains comprehensive mappings between DLL short names and their full paths, supporting scenarios where multiple versions of the same DLL may be loaded at different base addresses [libpeconv/src/exports_mapper.cpp:275-309]().

Sources: [libpeconv/include/peconv/exports_mapper.h:133-151](), [libpeconv/src/exports_mapper.cpp:275-309]()

---

# Page: PE Header Manipulation

# PE Header Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpeconv/include/peconv/pe_hdrs_helper.h](libpeconv/include/peconv/pe_hdrs_helper.h)
- [libpeconv/src/pe_hdrs_helper.cpp](libpeconv/src/pe_hdrs_helper.cpp)

</details>



The PE Header Manipulation system provides comprehensive utilities for reading, parsing, validating, and modifying PE (Portable Executable) file headers. This system serves as the foundation for all header-related operations throughout libpeconv, enabling safe access to PE structures with proper validation and cross-architecture support.

For information about loading PE files into memory, see [PE Loading and Format Conversion](#2.1). For working with imports and exports referenced in headers, see [Import Management System](#2.3) and [Export Resolution System](#2.4).

## Core Header Access Functions

The system provides safe, validated access to PE header structures through a hierarchy of accessor functions. All functions include bounds checking and architecture detection to prevent memory access violations.

### Header Structure Access

```mermaid
graph TD
    A[get_nt_hdrs] --> B[get_nt_hdrs32]
    A --> C[get_nt_hdrs64]
    A --> D[get_file_hdr]
    A --> E[get_optional_hdr]
    
    B --> F["IMAGE_NT_HEADERS32*"]
    C --> G["IMAGE_NT_HEADERS64*"]
    D --> H["IMAGE_FILE_HEADER*"]
    E --> I["Optional Header Access"]
    
    J[is64bit] --> B
    J --> C
    
    K[get_nt_hdr_architecture] --> J
    A --> K
```

The `get_nt_hdrs()` function at [libpeconv/src/pe_hdrs_helper.cpp:10-49]() serves as the primary entry point for header access. It performs DOS header validation, checks the PE signature, and returns a pointer to the NT headers with proper bounds validation.

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:10-75](), [libpeconv/include/peconv/pe_hdrs_helper.h:55-86]()

### Architecture Detection and Handling

The system automatically detects PE architecture through the `is64bit()` function at [libpeconv/src/pe_hdrs_helper.cpp:121-128](), which examines the Optional Header Magic field. This enables transparent handling of both 32-bit and 64-bit PE files throughout the library.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_nt_hdr_architecture()` | Extract architecture magic from headers | `WORD` |
| `is64bit()` | Check if PE is 64-bit | `bool` |
| `get_nt_hdrs32()` | Get 32-bit NT headers | `IMAGE_NT_HEADERS32*` |
| `get_nt_hdrs64()` | Get 64-bit NT headers | `IMAGE_NT_HEADERS64*` |

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:109-128](), [libpeconv/include/peconv/pe_hdrs_helper.h:44-72]()

## Header Field Manipulation Operations

The system provides both read and write access to critical PE header fields, with automatic architecture handling for fields that differ between 32-bit and 64-bit formats.

### Core Header Field Operations

```mermaid
graph LR
    subgraph "Read Operations"
        A[get_image_size]
        B[get_image_base] 
        C[get_entry_point_rva]
        D[get_hdrs_size]
    end
    
    subgraph "Write Operations"
        E[update_image_size]
        F[update_image_base]
        G[update_entry_point_rva]
        H[set_subsystem]
    end
    
    subgraph "PE Header Fields"
        I["OptionalHeader.SizeOfImage"]
        J["OptionalHeader.ImageBase"]
        K["OptionalHeader.AddressOfEntryPoint"]
        L["OptionalHeader.Subsystem"]
    end
    
    A --> I
    E --> I
    B --> J
    F --> J
    C --> K
    G --> K
    H --> L
```

The manipulation functions handle architecture differences transparently. For example, `update_image_base()` at [libpeconv/src/pe_hdrs_helper.cpp:226-242]() casts the image base to `DWORD` for 32-bit PEs and `ULONGLONG` for 64-bit PEs.

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:77-242](), [libpeconv/include/peconv/pe_hdrs_helper.h:36-133]()

### Data Directory Access

The `get_directory_entry()` function at [libpeconv/src/pe_hdrs_helper.cpp:130-150]() provides access to PE Data Directory entries, supporting all standard directory types defined in `IMAGE_NUMBEROF_DIRECTORY_ENTRIES`. The `get_type_directory()` template function enables type-safe access to specific directory structures.

```cpp
// Template for type-safe directory access
IMAGE_TYPE_DIRECTORY* get_type_directory<IMAGE_TYPE_DIRECTORY>(
    HMODULE modulePtr, 
    DWORD dir_id
)
```

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:130-150](), [libpeconv/include/peconv/pe_hdrs_helper.h:92-115]()

## Section Management

The system provides comprehensive section header access and validation capabilities, supporting both raw (file-based) and virtual (memory-based) section layouts.

### Section Header Operations

```mermaid
graph TB
    subgraph "Section Access"
        A[get_sections_count]
        B[get_section_hdr]
        C[get_last_section]
    end
    
    subgraph "Section Analysis"
        D[get_virtual_sec_size]
        E[calc_pe_size]
        F[get_sec_alignment]
    end
    
    subgraph "Section Validation"
        G[is_valid_sections_hdr_offset]
        H[is_valid_sectons_alignment]
    end
    
    subgraph "Section Configuration"
        I[set_sec_alignment]
        J["FileAlignment/SectionAlignment"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    F --> H
    F --> I
    I --> J
```

The `get_section_hdr()` function at [libpeconv/src/pe_hdrs_helper.cpp:343-372]() retrieves section headers by index with full bounds validation. Section operations support both raw file alignment and virtual memory alignment through boolean flags.

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:319-647](), [libpeconv/include/peconv/pe_hdrs_helper.h:136-246]()

### Section Size and Alignment Calculations

The `calc_pe_size()` function at [libpeconv/src/pe_hdrs_helper.cpp:587-603]() computes the total PE size by walking through all sections and finding the maximum extent. The `get_virtual_sec_size()` function handles section size calculations with optional alignment rounding.

| Function | Purpose | Parameters |
|----------|---------|------------|
| `calc_pe_size()` | Calculate total PE size | `pe_buffer`, `pe_size`, `is_raw` |
| `get_virtual_sec_size()` | Get section virtual size | `pe_hdr`, `sec_hdr`, `rounded` |
| `get_sec_alignment()` | Get section alignment | `modulePtr`, `is_raw` |
| `set_sec_alignment()` | Set section alignment | `pe_buffer`, `is_raw`, `new_alignment` |

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:519-603](), [libpeconv/include/peconv/pe_hdrs_helper.h:202-238]()

## Validation and Utility Functions

The system includes comprehensive validation functions to ensure PE header integrity and detect various PE characteristics.

### PE Type and Characteristic Detection

```mermaid
graph LR
    subgraph "PE Type Detection"
        A[is_module_dll]
        B[is_dot_net]
        C[is64bit]
    end
    
    subgraph "Characteristic Access"
        D[get_file_characteristics]
        E[get_dll_characteristics] 
        F[get_subsystem]
    end
    
    subgraph "Validation Functions"
        G[is_valid_sections_hdr_offset]
        H[is_valid_sectons_alignment]
        I[has_relocations]
    end
    
    subgraph "Header Fields"
        J["FileHeader.Characteristics"]
        K["OptionalHeader.DllCharacteristics"]
        L["OptionalHeader.Subsystem"]
    end
    
    A --> J
    D --> J
    E --> K
    F --> L
```

The validation functions perform structural checks on PE headers. `is_valid_sectons_alignment()` at [libpeconv/src/pe_hdrs_helper.cpp:605-646]() walks through all sections verifying proper alignment according to the specified alignment value.

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:374-480](), [libpeconv/include/peconv/pe_hdrs_helper.h:158-190]()

### .NET and Special Format Support

The system includes specialized support for .NET executables through `is_dot_net()` at [libpeconv/src/pe_hdrs_helper.cpp:402-413]() and `get_dotnet_hdr()` at [libpeconv/src/pe_hdrs_helper.cpp:488-506](). These functions validate the COM+ Runtime Header and metadata signature to detect managed executables.

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:402-506](), [libpeconv/include/peconv/pe_hdrs_helper.h:167-199]()

## Architecture Handling and Template Usage

The system uses C++ templates to handle architecture differences efficiently while maintaining type safety. Template functions like `fetch_file_hdr()` and `fetch_opt_hdr()` at [libpeconv/src/pe_hdrs_helper.cpp:244-301]() provide unified access patterns for both 32-bit and 64-bit PE formats.

### Template-Based Architecture Abstraction

The `_get_sec_alignment_ptr()` template at [libpeconv/src/pe_hdrs_helper.cpp:508-517]() demonstrates the pattern used throughout the system to abstract architecture differences while maintaining performance and type safety.

```cpp
template <typename IMAGE_NT_HEADERS_T>
DWORD* _get_sec_alignment_ptr(const BYTE* modulePtr, bool is_raw)
```

**Sources:** [libpeconv/src/pe_hdrs_helper.cpp:244-544](), [libpeconv/include/peconv/pe_hdrs_helper.h:21-33]()

---

# Page: Memory and Process Operations

# Memory and Process Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [libpeconv/include/peconv/exceptions_parser.h](libpeconv/include/peconv/exceptions_parser.h)
- [libpeconv/include/peconv/function_resolver.h](libpeconv/include/peconv/function_resolver.h)
- [libpeconv/include/peconv/hooks.h](libpeconv/include/peconv/hooks.h)
- [libpeconv/include/peconv/peb_lookup.h](libpeconv/include/peconv/peb_lookup.h)
- [libpeconv/include/peconv/relocate.h](libpeconv/include/peconv/relocate.h)
- [libpeconv/src/exceptions_parser.cpp](libpeconv/src/exceptions_parser.cpp)
- [libpeconv/src/function_resolver.cpp](libpeconv/src/function_resolver.cpp)
- [libpeconv/src/hooks.cpp](libpeconv/src/hooks.cpp)
- [libpeconv/src/ntddk.h](libpeconv/src/ntddk.h)
- [libpeconv/src/peb_lookup.cpp](libpeconv/src/peb_lookup.cpp)
- [libpeconv/src/relocate.cpp](libpeconv/src/relocate.cpp)
- [tests/test_exceptions.cpp](tests/test_exceptions.cpp)
- [tests/test_hooking_local.cpp](tests/test_hooking_local.cpp)
- [tests/test_hooking_local.h](tests/test_hooking_local.h)

</details>



This document covers libpeconv's capabilities for manipulating PE files and processes at runtime, including address relocation, function hooking, process environment block (PEB) manipulation, and exception handling. These operations enable advanced PE manipulation scenarios such as process hollowing, function interception, and runtime code modification.

For PE file loading and format conversion operations, see [PE Loading and Format Conversion](#2.1). For import table reconstruction and management, see [Import Management System](#2.3).

## Core Memory Operations Architecture

The memory and process operations system provides several interconnected subsystems for runtime PE manipulation:

```mermaid
graph TB
    subgraph "Memory Operations Core"
        A["relocate"]
        B["hooks"]
        C["peb_lookup"]
        D["exceptions_parser"]
        E["function_resolver"]
    end
    
    subgraph "Runtime Operations"
        F["PatchBackup"]
        G["hooking_func_resolver"]
        H["RelocBlockCallback"]
    end
    
    subgraph "Process Integration"
        I["get_module_via_peb"]
        J["redirect_to_local"]
        K["setup_exceptions"]
        L["relocate_module"]
    end
    
    A --> H
    A --> L
    B --> F
    B --> G
    B --> J
    C --> I
    D --> K
    E --> G
    
    F --> J
    G --> E
    H --> A
    I --> C
    J --> B
    K --> D
    L --> A
```

**Sources:** [libpeconv/src/relocate.cpp](), [libpeconv/src/hooks.cpp](), [libpeconv/src/peb_lookup.cpp](), [libpeconv/src/exceptions_parser.cpp](), [libpeconv/src/function_resolver.cpp]()

## Address Relocation System

The relocation system handles the adjustment of absolute addresses in PE files when they are loaded at different base addresses than originally intended. This is essential for ASLR-enabled systems and when loading PEs into arbitrary memory locations.

### Core Relocation Components

| Component | Purpose | Key Functions |
|-----------|---------|--------------|
| `RelocBlockCallback` | Abstract callback for processing relocation entries | `processRelocField()` |
| `ApplyRelocCallback` | Concrete implementation for applying relocations | Internal relocation logic |
| `relocate_module()` | Main relocation function | Relocates entire PE module |
| `process_relocation_table()` | Table processing engine | Iterates through relocation blocks |

### Relocation Processing Flow

```mermaid
flowchart TD
    A["relocate_module()"] --> B["get_image_base()"]
    B --> C["apply_relocations()"]
    C --> D["ApplyRelocCallback"]
    D --> E["process_relocation_table()"]
    E --> F["get_directory_entry(IMAGE_DIRECTORY_ENTRY_BASERELOC)"]
    F --> G["process_reloc_block()"]
    G --> H["BASE_RELOCATION_ENTRY"]
    H --> I["processRelocField()"]
    I --> J["Update memory addresses"]
```

The system supports both 32-bit (`RELOC_32BIT_FIELD`) and 64-bit (`RELOC_64BIT_FIELD`) relocations, automatically detecting the PE format and applying appropriate address adjustments.

**Sources:** [libpeconv/src/relocate.cpp:151-183](), [libpeconv/include/peconv/relocate.h:17-29]()

## Function Hooking System

The hooking system provides runtime function interception and redirection capabilities, essential for behavior modification and API monitoring.

### Hook Types and Implementation

```mermaid
graph TB
    subgraph "Hook Implementation"
        A["redirect_to_local()"]
        B["redirect_to_local32()"]
        C["redirect_to_local64()"]
    end
    
    subgraph "Hook Management" 
        D["PatchBackup"]
        E["hooking_func_resolver"]
        F["replace_target()"]
    end
    
    subgraph "Memory Protection"
        G["nt_protect()"]
        H["is_pointer_in_ntdll()"]
        I["FlushInstructionCache()"]
    end
    
    A --> B
    A --> C
    B --> G
    C --> G
    D --> A
    E --> A
    F --> A
    G --> I
    H --> A
```

### Hook Installation Process

The hooking system uses inline patching to redirect function calls:

1. **32-bit Hook Pattern**: `mov eax, address; jmp eax` (7 bytes)
2. **64-bit Hook Pattern**: `movabs rax, address; jmp rax` (12 bytes)
3. **Memory Protection**: Uses `NtProtectVirtualMemory` to modify code pages
4. **Cache Invalidation**: Flushes instruction cache after patching

The `PatchBackup` class provides restoration capabilities by storing original bytes before modification.

**Sources:** [libpeconv/src/hooks.cpp:107-184](), [libpeconv/include/peconv/hooks.h:76-109]()

## Process Environment Block Operations

The PEB operations provide low-level access to process information without relying on standard Windows APIs, useful in scenarios where API hooking or detection evasion is required.

### PEB Access Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `get_module_via_peb()` | Retrieve module handle by name | Equivalent to `GetModuleHandleW` |
| `get_module_size_via_peb()` | Get loaded module size | Direct PEB traversal |
| `set_main_module_in_peb()` | Modify PEB image base | Process hollowing support |
| `get_main_module_via_peb()` | Get current main module | PEB inspection |

### PEB Traversal Architecture

```mermaid
graph LR
    A["get_peb()"] --> B["PEB->Ldr"]
    B --> C["InLoadOrderModuleList"]
    C --> D["LDR_MODULE entries"]
    D --> E["BaseAddress"]
    D --> F["SizeOfImage"] 
    D --> G["BaseDllName"]
    E --> H["Module Handle"]
    F --> I["Module Size"]
    G --> J["Name Matching"]
```

The system uses platform-specific assembly to access the Thread Environment Block (TEB) and subsequently the PEB, supporting x64, x86, and ARM64 architectures.

**Sources:** [libpeconv/src/peb_lookup.cpp:43-68](), [libpeconv/src/peb_lookup.cpp:105-134]()

## Exception Handling System

The exception handling system enables proper structured exception handling (SEH) for manually loaded PE modules by registering them with the Windows exception dispatcher.

### Exception Table Registration

The `setup_exceptions()` function integrates manually loaded modules into Windows' exception handling infrastructure by:

1. **Locating Inverted Function Table**: Finds the global exception table in ntdll.dll
2. **Table Structure Detection**: Handles different Windows versions (Win7, Win8+, Win10+)
3. **Entry Registration**: Adds module exception information to the table
4. **Memory Protection**: Manages read/write permissions on exception tables

### Exception Table Structure

```mermaid
graph TB
    subgraph "RTL_INVERTED_FUNCTION_TABLE"
        A["Count"]
        B["MaxCount (0x200)"]
        C["Epoch/Overflow"]
        D["Entries[]"]
    end
    
    subgraph "Table Entry (64-bit)"
        E["ExceptionDirectory"]
        F["ImageBase"] 
        G["ImageSize"]
        H["ExceptionDirectorySize"]
    end
    
    subgraph "Table Entry (32-bit)"
        I["ImageBase"]
        J["ImageSize"]
        K["SEHandlerCount"]
        L["SEHandlerTable"]
    end
    
    D --> E
    D --> I
```

The system handles architecture-specific differences and Windows version variations in exception table layout and access patterns.

**Sources:** [libpeconv/src/exceptions_parser.cpp:632-642](), [libpeconv/src/exceptions_parser.cpp:503-594]()

## Function Resolution System

The function resolution system provides extensible mechanisms for resolving imported function addresses, supporting both standard resolution and custom hooking scenarios.

### Resolver Class Hierarchy

```mermaid
classDiagram
    class t_function_resolver {
        <<interface>>
        +resolve_func(lib_name, func_name) FARPROC
    }
    
    class default_func_resolver {
        +resolve_func(lib_name, func_name) FARPROC
    }
    
    class hooking_func_resolver {
        -hooks_map map~string,FARPROC~
        -dll_replacements_map map~string,string~
        +add_hook(name, function)
        +replace_dll(dll_name, new_dll)
        +resolve_func(lib_name, func_name) FARPROC
    }
    
    t_function_resolver <|-- default_func_resolver
    default_func_resolver <|-- hooking_func_resolver
```

The `hooking_func_resolver` extends basic resolution with:
- **Function Replacement**: Maps function names to replacement implementations
- **DLL Redirection**: Redirects entire libraries to alternative implementations  
- **Import Hooking**: Integrates with import table processing for transparent hooking

**Sources:** [libpeconv/src/function_resolver.cpp:5-28](), [libpeconv/src/hooks.cpp:81-105]()

## Integration Patterns

These memory and process operations integrate closely with other libpeconv subsystems:

- **PE Loading**: Relocation is automatically applied during `load_pe_executable()`
- **Import Resolution**: Function resolvers work with import table reconstruction
- **Remote Process Operations**: PEB manipulation supports process hollowing scenarios
- **Testing Framework**: Hook validation through controlled function replacement

The modular design allows selective use of capabilities based on specific use case requirements, from simple address relocation to comprehensive runtime behavior modification.

**Sources:** [tests/test_hooking_local.cpp:57-101](), [tests/test_exceptions.cpp:10-46]()

---

# Page: Utilities and Support Systems

# Utilities and Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpeconv/include/peconv/buffer_util.h](libpeconv/include/peconv/buffer_util.h)
- [libpeconv/include/peconv/exported_func.h](libpeconv/include/peconv/exported_func.h)
- [libpeconv/include/peconv/file_util.h](libpeconv/include/peconv/file_util.h)
- [libpeconv/include/peconv/util.h](libpeconv/include/peconv/util.h)
- [libpeconv/src/buffer_util.cpp](libpeconv/src/buffer_util.cpp)
- [libpeconv/src/exported_func.cpp](libpeconv/src/exported_func.cpp)
- [libpeconv/src/file_util.cpp](libpeconv/src/file_util.cpp)
- [libpeconv/src/util.cpp](libpeconv/src/util.cpp)

</details>



The utilities and support systems provide foundational services that underpin all PE manipulation operations in libpeconv. These systems handle low-level concerns such as memory management, file I/O, system interactions, and utility functions for PE metadata processing. They form the base layer of the library architecture, ensuring reliable resource management and cross-platform compatibility.

For PE-specific operations like header parsing and import resolution, see [PE Header Manipulation](#2.5) and [Import Management System](#2.3). For process-level operations, see [Memory and Process Operations](#2.6).

## Buffer Management System

The buffer management system provides two distinct allocation strategies for different use cases: aligned virtual memory allocation for PE modules and unaligned heap allocation for general data processing.

### Memory Allocation Architecture

```mermaid
flowchart TB
    subgraph "Client Components"
        A[PE_Loader]
        B[PE_Dumper] 
        C[File_Operations]
        D[Import_Resolver]
    end
    
    subgraph "Buffer Management Layer"
        E["alloc_pe_buffer()"]
        F["alloc_unaligned()"]
        G["validate_ptr()"]
        H["free_pe_buffer()"]
        I["free_unaligned()"]
    end
    
    subgraph "Low-Level Allocation"
        J["alloc_aligned()<br/>VirtualAlloc()"]
        K["alloc_unaligned()<br/>calloc()"]
        L["free_aligned()<br/>VirtualFree()"]
        M["free_unaligned()<br/>free()"]
    end
    
    A --> E
    B --> H
    C --> F
    D --> F
    
    E --> J
    F --> K
    H --> L
    I --> M
    
    G --> A
    G --> B
    G --> C
    G --> D
```

**Sources:** `libpeconv/include/peconv/buffer_util.h`, `libpeconv/src/buffer_util.cpp`

### Buffer Types and Usage

The system defines two primary buffer types optimized for different allocation patterns:

| Buffer Type | Allocation Method | Use Case | Memory Characteristics |
|-------------|-------------------|----------|----------------------|
| `ALIGNED_BUF` | `VirtualAlloc()` | PE module storage | Page-aligned, executable permissions |
| `UNALIGNED_BUF` | `calloc()` | General data processing | Heap-based, flexible sizing |

The `alloc_pe_buffer()` function [libpeconv/src/buffer_util.cpp:82-85]() serves as a specialized wrapper for PE module allocation, providing page-aligned memory suitable for code execution. Buffer validation is handled by `validate_ptr()` [libpeconv/src/buffer_util.cpp:9-31](), which performs bounds checking to prevent buffer overruns and integer overflow conditions.

**Sources:** `libpeconv/include/peconv/buffer_util.h:41-46`, `libpeconv/src/buffer_util.cpp:39-50`, `libpeconv/src/buffer_util.cpp:56-74`

## File Operations System

The file operations system provides two distinct file loading mechanisms: memory-mapped file access for performance and direct file reading for compatibility, along with comprehensive path manipulation utilities.

### File Loading Workflow

```mermaid
flowchart LR
    subgraph "Input Sources"
        A["File Path"]
        B["Size Limit"]
    end
    
    subgraph "Loading Methods"
        C["load_file()<br/>MapViewOfFile"]
        D["read_from_file()<br/>ReadFile"]
    end
    
    subgraph "Safety Checks"
        E["is_bad_read_ptr()"]
        F["Buffer Validation"]
    end
    
    subgraph "Memory Management"
        G["alloc_unaligned()"]
        H["Memory Copy"]
        I["Resource Cleanup"]
    end
    
    subgraph "Output"
        J["UNALIGNED_BUF"]
        K["Actual Size"]
    end
    
    A --> C
    A --> D
    B --> C
    B --> D
    
    C --> E
    D --> F
    
    E --> G
    F --> G
    
    G --> H
    H --> I
    
    I --> J
    I --> K
```

**Sources:** `libpeconv/src/file_util.cpp:11-62`, `libpeconv/src/file_util.cpp:65-98`

### File Path Utilities

The system includes comprehensive path manipulation functions that handle Windows-style path separators and file extensions:

- `get_file_name()` [libpeconv/src/file_util.cpp:132-139]() extracts filenames from full paths
- `get_directory_name()` [libpeconv/src/file_util.cpp:141-148]() isolates directory components  
- `find_extension_pos()` [libpeconv/src/file_util.cpp:150-163]() locates file extensions

The `load_file()` function uses memory mapping for efficient access to large files, while `read_from_file()` provides a traditional file reading approach. Both methods include automatic buffer allocation and comprehensive error handling.

**Sources:** `libpeconv/include/peconv/file_util.h:15-43`, `libpeconv/src/file_util.cpp:101-124`

## System Utilities

The system utilities provide platform abstraction and low-level system interaction capabilities, including process identification, memory access validation, and NTDLL function resolution.

### System Integration Architecture

```mermaid
flowchart TB
    subgraph "System APIs"
        A["kernel32.dll"]
        B["ntdll.dll"]
    end
    
    subgraph "Utility Functions"
        C["get_process_id()"]
        D["is_mem_accessible()"]
        E["is_bad_read_ptr()"]
        F["is_padding()"]
    end
    
    subgraph "Handle Management"
        G["get_kernel32_hndl()"]
        H["get_ntdll_hndl()"]
    end
    
    subgraph "Fallback Mechanisms"
        I["GetProcessId"]
        J["ntdll_get_process_id()"]
        K["IsBadReadPtr"]
        L["VirtualQuery"]
    end
    
    A --> G
    B --> H
    
    G --> C
    H --> C
    G --> D
    
    C --> I
    C --> J
    D --> K
    D --> L
    
    E --> K
    E --> L
```

**Sources:** `libpeconv/src/util.cpp:11-26`, `libpeconv/src/util.cpp:76-98`, `libpeconv/src/util.cpp:110-148`

### Memory Access Validation

The memory validation system provides multiple approaches to memory access checking. The `is_mem_accessible()` function [libpeconv/src/util.cpp:110-148]() uses `VirtualQuery()` for comprehensive memory region analysis, while `is_bad_read_ptr()` [libpeconv/src/util.cpp:150-163]() offers a choice between fast legacy checking and comprehensive validation.

Process identification is handled through `get_process_id()` [libpeconv/src/util.cpp:76-98]() with automatic fallback to NTDLL functions when standard APIs are unavailable.

**Sources:** `libpeconv/include/peconv/util.h:24-50`, `libpeconv/src/util.cpp:100-108`

## Export Function Utilities

The export function utilities provide comprehensive metadata handling for PE export information, including function name parsing, ordinal conversion, and forwarder detection.

### Export Function Processing

```mermaid
flowchart TB
    subgraph "Input Formats"
        A["DLL.Function"]
        B["Forwarder String"]
        C["Ordinal Value"]
    end
    
    subgraph "Parsing Functions"
        D["get_dll_shortname()"]
        E["get_func_name()"]
        F["forwarder_name_len()"]
        G["ordinal_to_string()"]
    end
    
    subgraph "ExportedFunc Class"
        H["libName"]
        I["funcName"]
        J["funcOrdinal"]
        K["isByOrdinal"]
    end
    
    subgraph "Comparison Methods"
        L["isTheSameFuncName()"]
        M["isTheSameDllName()"]
        N["isTheSameFunc()"]
    end
    
    A --> D
    A --> E
    B --> F
    C --> G
    
    D --> H
    E --> I
    G --> J
    
    H --> L
    I --> L
    H --> M
    
    L --> N
    M --> N
```

**Sources:** `libpeconv/src/exported_func.cpp:12-34`, `libpeconv/src/exported_func.cpp:64-72`, `libpeconv/src/exported_func.cpp:106-154`

### Function Name Processing

The `ExportedFunc` class [libpeconv/include/peconv/exported_func.h:53-129]() provides a comprehensive representation of exported function metadata. Key functionality includes:

- DLL name normalization through `get_dll_shortname()` [libpeconv/src/exported_func.cpp:12-34]()
- Function name extraction via `get_func_name()` [libpeconv/src/exported_func.cpp:64-72]()
- Ordinal handling with `ordinal_to_string()` and `ordinal_string_to_val()` [libpeconv/src/exported_func.cpp:74-93]()
- Forwarder validation using `forwarder_name_len()` [libpeconv/src/exported_func.cpp:36-62]()

The class supports comparison operations for function matching and provides string serialization methods for debugging and logging purposes.

**Sources:** `libpeconv/include/peconv/exported_func.h:15-48`, `libpeconv/src/exported_func.cpp:165-234`

## Integration with Core Library

The utilities integrate seamlessly with the core PE manipulation systems, providing essential services that enable reliable operation across the library's functionality.

### Utility Dependencies

```mermaid
flowchart TB
    subgraph "Core PE Systems"
        A["PE Loader"]
        B["Import Manager"] 
        C["Export Mapper"]
        D["Remote PE Reader"]
    end
    
    subgraph "Utility Layer"
        E["Buffer Management"]
        F["File Operations"]
        G["System Utilities"]
        H["Export Function Utils"]
    end
    
    subgraph "Platform APIs"
        I["Windows Memory APIs"]
        J["File System APIs"]
        K["Process APIs"]
    end
    
    A --> E
    A --> F
    B --> E
    B --> H
    C --> H
    C --> G
    D --> E
    D --> G
    
    E --> I
    F --> J
    G --> K
    H --> G
```

**Sources:** `libpeconv/include/peconv/util.h:8-9`, `libpeconv/src/exported_func.cpp:1-10`

The utility systems are designed for minimal overhead and maximum reliability. Buffer management ensures proper memory alignment for executable code, file operations provide robust I/O with comprehensive error handling, and system utilities offer platform abstraction with automatic fallback mechanisms.

These utilities form the stable foundation that enables libpeconv's advanced PE manipulation capabilities while maintaining portability and reliability across different Windows environments.

**Sources:** `libpeconv/include/peconv/buffer_util.h:1-4`, `libpeconv/include/peconv/file_util.h:1-4`, `libpeconv/include/peconv/util.h:1-4`

---

# Page: Tools and Applications

# Tools and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_unmapper/README.md](pe_unmapper/README.md)
- [run_pe/main.cpp](run_pe/main.cpp)
- [run_pe/patch_ntdll.cpp](run_pe/patch_ntdll.cpp)
- [run_pe/patch_ntdll.h](run_pe/patch_ntdll.h)
- [run_pe/run_pe.cpp](run_pe/run_pe.cpp)

</details>



This document covers the standalone applications built using libpeconv that demonstrate practical implementations of PE file manipulation techniques. These tools provide real-world examples of process injection, PE format conversion, and advanced Windows system interactions.

For information about the core library components that these tools are built upon, see [Core Library Architecture](#2).

## Overview

The libpeconv repository includes two primary applications that showcase the library's capabilities:

| Tool | Purpose | Status |
|------|---------|--------|
| `run_pe` | PE injection tool for loading executables into target processes | Active |
| `pe_unmapper` | PE alignment converter between raw and virtual formats | Moved to separate repository |

These applications serve as both practical utilities and reference implementations for advanced PE manipulation scenarios.

## RunPE Injection Tool

The `run_pe` application implements a sophisticated PE injection system that can load arbitrary executables into target processes while maintaining compatibility and handling modern Windows security features.

### Core Architecture

```mermaid
graph TB
    subgraph "Command Line Interface"
        A[main.cpp] --> B["_tmain()"]
        B --> C["OS Version Detection"]
        C --> D["Command Line Parsing"]
    end
    
    subgraph "Process Injection Engine"
        E[run_pe.cpp] --> F["run_pe()"]
        F --> G["create_suspended_process()"]
        F --> H["is_target_compatibile()"]
        F --> I["_run_pe()"]
        I --> J["redirect_to_payload()"]
    end
    
    subgraph "Memory Operations"
        K["VirtualAllocEx()"] --> L["WriteProcessMemory()"]
        L --> M["update_remote_entry_point()"]
        M --> N["get_remote_peb_addr()"]
    end
    
    subgraph "NTDLL Patching System"
        O[patch_ntdll.cpp] --> P["patch_NtManageHotPatch32()"]
        O --> Q["patch_NtManageHotPatch64()"]
        O --> R["patch_ZwQueryVirtualMemory()"]
    end
    
    subgraph "libpeconv Integration"
        S["load_pe_module()"] --> T["relocate_module()"]
        T --> U["update_image_base()"]
        U --> V["is64bit()"]
        V --> W["get_subsystem()"]
    end
    
    D --> F
    G --> I
    H --> I
    J --> K
    K --> O
    I --> S
    
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#fcf,stroke:#333,stroke-width:2px
```

Sources: [run_pe/main.cpp:36-71](), [run_pe/run_pe.cpp:272-331](), [run_pe/patch_ntdll.cpp:1-189]()

### Process Injection Workflow

The injection process follows a carefully orchestrated sequence to ensure proper payload execution:

```mermaid
flowchart TD
    subgraph "Phase 1: Preparation"
        A1["load_pe_module()"] --> A2["Architecture Check"]
        A2 --> A3["is_target_compatibile()"]
        A3 --> A4["create_suspended_process()"]
    end
    
    subgraph "Phase 2: Memory Allocation"
        B1["VirtualAllocEx()"] --> B2["relocate_module()"]
        B2 --> B3["update_image_base()"]
        B3 --> B4["WriteProcessMemory()"]
    end
    
    subgraph "Phase 3: Process State Modification"
        C1["get_remote_peb_addr()"] --> C2["update_remote_entry_point()"]
        C2 --> C3["PEB ImageBase Update"]
    end
    
    subgraph "Phase 4: Security Bypass"
        D1["OS Version Check"] --> D2["g_PatchRequired"]
        D2 --> D3["patch_NtManageHotPatch64()"]
        D3 --> D4["patch_ZwQueryVirtualMemory()"]
    end
    
    subgraph "Phase 5: Execution"
        E1["ResumeThread()"] --> E2["Payload Execution"]
    end
    
    A4 --> B1
    B4 --> C1
    C3 --> D1
    D4 --> E1
    
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style D3 fill:#fcf,stroke:#333,stroke-width:2px
```

Sources: [run_pe/run_pe.cpp:199-241](), [run_pe/run_pe.cpp:165-197](), [run_pe/main.cpp:40-43]()

### NTDLL Patching System

Modern Windows versions (Windows 11 24H2 and later) require runtime patching of NTDLL functions to bypass security mechanisms:

| Function | Architecture | Purpose |
|----------|-------------|---------|
| `NtManageHotPatch` | 32-bit/64-bit | Prevents hot patching detection |
| `ZwQueryVirtualMemory` | 64-bit only | Bypasses memory information queries |

The patching system implements architecture-specific assembly patches:

```mermaid
graph LR
    subgraph "32-bit Patching"
        A1["patch_NtManageHotPatch32()"] --> A2["mov eax, C00000BB"]
        A2 --> A3["ret 10h"]
    end
    
    subgraph "64-bit Patching"
        B1["patch_NtManageHotPatch64()"] --> B2["mov eax, C00000BB"]
        B2 --> B3["ret"]
        B4["patch_ZwQueryVirtualMemory()"] --> B5["Trampoline Creation"]
        B5 --> B6["Memory Protection Checks"]
    end
    
    subgraph "Patch Verification"
        C1["ReadProcessMemory()"] --> C2["Syscall Stub Validation"]
        C2 --> C3["WriteProcessMemory()"]
        C3 --> C4["VirtualProtectEx()"]
    end
    
    A1 --> C1
    B1 --> C1
    B4 --> C1
    
    style B4 fill:#fcf,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [run_pe/patch_ntdll.cpp:4-42](), [run_pe/patch_ntdll.cpp:44-91](), [run_pe/patch_ntdll.cpp:93-189]()

### Architecture Compatibility System

The tool includes comprehensive architecture and subsystem compatibility checking:

```mermaid
graph TB
    subgraph "Payload Analysis"
        A["load_pe_module()"] --> B["get_nt_hdr_architecture()"]
        B --> C["is64bit()"]
        C --> D["get_subsystem()"]
    end
    
    subgraph "Target Analysis"
        E["load_pe_module()"] --> F["is64bit()"]
        F --> G["get_subsystem()"]
    end
    
    subgraph "Compatibility Matrix"
        H["Architecture Match"] --> I["Subsystem Compatibility"]
        I --> J["IMAGE_SUBSYSTEM_WINDOWS_GUI"]
        I --> K["Subsystem Match Required"]
    end
    
    D --> H
    G --> H
    H --> L["is_target_compatibile()"]
    
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
```

Sources: [run_pe/run_pe.cpp:243-270](), [run_pe/run_pe.cpp:283-294]()

## PE Unmapper Tool

The `pe_unmapper` application was originally part of libpeconv but has been moved to a dedicated repository for specialized PE format conversion operations.

### Tool Migration

| Original Location | Current Location |
|-------------------|------------------|
| `pe_unmapper/` directory | https://github.com/hasherezade/pe_unmapper |
| Integrated build | Standalone repository |

The tool specializes in converting between PE file alignments:
- Raw alignment (file-based layout)
- Virtual alignment (memory-based layout)

Sources: [pe_unmapper/README.md:1-6]()

## Integration with libpeconv Core

These applications demonstrate extensive integration with libpeconv's core functionality:

```mermaid
graph TB
    subgraph "Application Layer"
        A["run_pe"] --> B["pe_unmapper"]
    end
    
    subgraph "libpeconv Core Functions"
        C["load_pe_module()"] --> D["relocate_module()"]
        D --> E["update_image_base()"]
        E --> F["is64bit()"]
        F --> G["get_subsystem()"]
        G --> H["get_entry_point_rva()"]
        H --> I["free_pe_buffer()"]
    end
    
    subgraph "System Integration"
        J["CreateProcess()"] --> K["VirtualAllocEx()"]
        K --> L["WriteProcessMemory()"]
        L --> M["GetThreadContext()"]
        M --> N["SetThreadContext()"]
    end
    
    A --> C
    A --> J
    B --> C
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#fcf,stroke:#333,stroke-width:2px
```

Sources: [run_pe/run_pe.cpp:277-281](), [run_pe/run_pe.cpp:213-218](), [run_pe/run_pe.cpp:88-104]()

The tools serve as practical examples of how to leverage libpeconv's capabilities for real-world PE manipulation scenarios, including process injection, format conversion, and advanced Windows security feature bypassing.

---

# Page: RunPE Injection Tool

# RunPE Injection Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_pe/main.cpp](run_pe/main.cpp)
- [run_pe/patch_ntdll.cpp](run_pe/patch_ntdll.cpp)
- [run_pe/patch_ntdll.h](run_pe/patch_ntdll.h)
- [run_pe/run_pe.cpp](run_pe/run_pe.cpp)

</details>



The RunPE Injection Tool is a process injection utility that demonstrates the classic "RunPE" technique using libpeconv. This tool loads a payload PE executable and injects it into a target process by replacing the target's memory image while preserving the original process structure. The tool handles architecture compatibility, memory relocation, and system-level bypasses required for modern Windows versions.

For information about the underlying PE loading and memory manipulation functionality, see [Core Library Architecture](#2). For details about import resolution during injection, see [Import Management System](#2.3).

## Architecture and Components

The RunPE tool consists of three main components working together to achieve process injection:

```mermaid
graph TB
    subgraph "RunPE Tool Components"
        A[main.cpp] --> B["run_pe()"]
        B --> C["_run_pe()"]
        B --> D["create_suspended_process()"]
        B --> E["is_target_compatibile()"]
        C --> F["redirect_to_payload()"]
        C --> G["patch_ZwQueryVirtualMemory()"]
        D --> H["Windows Process APIs"]
        F --> I["update_remote_entry_point()"]
        F --> J["get_remote_peb_addr()"]
        
        subgraph "NTDLL Patching System"
            K["patch_NtManageHotPatch32()"]
            L["patch_NtManageHotPatch64()"]
            G
        end
        
        subgraph "libpeconv Integration"
            M["load_pe_module()"]
            N["relocate_module()"]
            O["update_image_base()"]
        end
        
        B --> M
        C --> N
        C --> O
        B --> K
        B --> L
    end
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [run_pe/main.cpp:36-71](), [run_pe/run_pe.cpp:272-331](), [run_pe/patch_ntdll.cpp:4-189]()

## Injection Process Flow

The RunPE injection follows a multi-stage process to replace the target executable's memory image:

```mermaid
flowchart TD
    A["Load Payload PE"] --> B["Validate Architecture Compatibility"]
    B --> C["Create Suspended Target Process"]
    C --> D["Apply NTDLL Patches (if needed)"]
    D --> E["Allocate Memory in Target"]
    E --> F["Relocate Payload to Target Address"]
    F --> G["Update Payload Image Base"]
    G --> H["Write Payload to Target Memory"]
    H --> I["Redirect Entry Point in Thread Context"]
    I --> J["Update PEB ImageBaseAddress"]
    J --> K["Apply ZwQueryVirtualMemory Patch (Win11 24H2+)"]
    K --> L["Resume Target Thread"]
    
    subgraph "Validation Phase"
        B
        M["Check Bitness Match"]
        N["Check Subsystem Compatibility"]
        B --> M
        B --> N
    end
    
    subgraph "Memory Manipulation"
        E
        F
        G
        H
    end
    
    subgraph "Process Redirection"
        I
        J
        O["get_remote_peb_addr()"]
        P["update_remote_entry_point()"]
        I --> P
        J --> O
    end
```

Sources: [run_pe/run_pe.cpp:199-241](), [run_pe/run_pe.cpp:272-331]()

## Core Functions and Responsibilities

### Main Entry Point and Command Line Processing

| Function | File | Purpose |
|----------|------|---------|
| `_tmain()` | [run_pe/main.cpp:36-71]() | Parses command line arguments, detects Windows version requirements, initiates injection |
| `isWindows1124H2OrLater()` | [run_pe/main.cpp:10-34]() | Detects if NTDLL patching is required for newer Windows versions |

The main function handles command line validation and determines if special patches are needed:

```mermaid
graph LR
    A["Command Line Args"] --> B["isWindows1124H2OrLater()"]
    B --> C{"Windows 11 24H2+?"}
    C -->|Yes| D["Set g_PatchRequired = true"]
    C -->|No| E["Continue without patches"]
    D --> F["run_pe()"]
    E --> F
    F --> G["Exit with status code"]
```

Sources: [run_pe/main.cpp:36-71](), [run_pe/main.cpp:10-34]()

### Process Creation and Management

The tool creates target processes in a suspended state to allow memory manipulation before execution begins:

| Function | Location | Responsibility |
|----------|----------|---------------|
| `create_suspended_process()` | [run_pe/run_pe.cpp:10-35]() | Creates target process with `CREATE_SUSPENDED` flag |
| `terminate_process()` | [run_pe/run_pe.cpp:37-52]() | Terminates process if injection fails |
| `read_remote_mem()` | [run_pe/run_pe.cpp:54-62]() | Reads memory from remote process for validation |

### Architecture and Compatibility Validation

The `is_target_compatibile()` function ensures payload and target have matching characteristics:

```mermaid
graph TD
    A["Load Target PE"] --> B["Extract Target Subsystem"]
    A --> C["Extract Target Bitness"]
    D["Payload Subsystem"] --> E{"Bitness Match?"}
    C --> E
    E -->|No| F["Return Incompatible"]
    E -->|Yes| G{"Subsystem Compatible?"}
    B --> G
    D --> G
    G -->|GUI payload or exact match| H["Return Compatible"]
    G -->|Mismatch| I["Return Incompatible"]
```

Sources: [run_pe/run_pe.cpp:243-270]()

### Memory Injection Implementation

The core injection logic in `_run_pe()` performs the actual memory replacement:

| Step | Function Call | Purpose |
|------|---------------|---------|
| 1 | `VirtualAllocEx()` | Allocate executable memory in target process |
| 2 | `relocate_module()` | Adjust payload addresses for new base |
| 3 | `update_image_base()` | Update PE header with new base address |
| 4 | `WriteProcessMemory()` | Copy payload to target process memory |
| 5 | `redirect_to_payload()` | Modify execution flow to payload |

Sources: [run_pe/run_pe.cpp:199-241]()

## Process Environment Block (PEB) Manipulation

The tool modifies the target process's PEB to ensure the injected payload appears as the legitimate executable:

```mermaid
graph TB
    A["Get Thread Context"] --> B["Extract PEB Address from Context"]
    B --> C["Calculate ImageBase Offset in PEB"]
    C --> D["Write New ImageBase to PEB"]
    
    subgraph "Architecture-Specific Context Access"
        E["32-bit: context.Ebx"]
        F["64-bit: context.Rdx"] 
        G["ARM64: context.X23"]
        B --> E
        B --> F
        B --> G
    end
    
    subgraph "PEB Structure Offset Calculation"
        H["get_img_base_peb_offset()"]
        I["32-bit: 8 bytes offset"]
        J["64-bit: 16 bytes offset"]
        C --> H
        H --> I
        H --> J
    end
```

Sources: [run_pe/run_pe.cpp:107-138](), [run_pe/run_pe.cpp:139-163](), [run_pe/run_pe.cpp:165-197]()

### Entry Point Redirection

The `update_remote_entry_point()` function modifies the suspended thread's context to jump to the payload's entry point:

| Architecture | Register Modified | Implementation |
|--------------|-------------------|----------------|
| x86 (32-bit) | `EAX` | Direct assignment via `SetThreadContext()` |
| x64 (64-bit) | `RCX` | Direct assignment via `SetThreadContext()` |  
| ARM64 | `X23` | Direct assignment via `SetThreadContext()` |
| WOW64 (32-bit on 64-bit) | `EAX` | Uses `Wow64SetThreadContext()` |

Sources: [run_pe/run_pe.cpp:64-105]()

## NTDLL Patching for Modern Windows Compatibility

The tool includes sophisticated NTDLL patching to bypass security mitigations introduced in Windows 11 24H2 and later:

```mermaid
graph TB
    A["Windows Version Detection"] --> B{"Windows 11 24H2+?"}
    B -->|Yes| C["Apply NtManageHotPatch Patches"]
    B -->|Yes| D["Apply ZwQueryVirtualMemory Patch"]
    B -->|No| E["Skip Patching"]
    
    C --> F["patch_NtManageHotPatch32/64()"]
    D --> G["patch_ZwQueryVirtualMemory()"]
    
    subgraph "NtManageHotPatch Patching"
        H["Replace syscall stub with STATUS_NOT_SUPPORTED"]
        I["32-bit: ret 10h"]
        J["64-bit: ret"]
        F --> H
        H --> I
        H --> J
    end
    
    subgraph "ZwQueryVirtualMemory Patching"
        K["Create trampoline in allocated memory"]
        L["Hook MemoryImageExtensionInformation queries"]
        M["Return STATUS_NOT_SUPPORTED for injected module"]
        G --> K
        G --> L
        G --> M
    end
```

Sources: [run_pe/patch_ntdll.cpp:4-91](), [run_pe/patch_ntdll.cpp:93-189](), [run_pe/main.cpp:10-34]()

### NtManageHotPatch Patching

The `patch_NtManageHotPatch32()` and `patch_NtManageHotPatch64()` functions replace the syscall stub with a simple return of `STATUS_NOT_SUPPORTED`:

| Platform | Patch Bytes | Purpose |
|----------|-------------|---------|
| 32-bit | `0xB8, 0xBB, 0x00, 0x00, 0xC0, 0xC2, 0x10, 0x00` | `mov eax, 0xC00000BB; ret 10h` |
| 64-bit | `0xB8, 0xBB, 0x00, 0x00, 0xC0, 0xC3` | `mov eax, 0xC00000BB; ret` |

Sources: [run_pe/patch_ntdll.cpp:4-91]()

### ZwQueryVirtualMemory Trampoline

The most complex patch creates a trampoline that intercepts specific memory queries about the injected module:

```mermaid
graph TD
    A["ZwQueryVirtualMemory Call"] --> B{"r8 == MemoryImageExtensionInformation?"}
    B -->|No| C["Continue to original function"]
    B -->|Yes| D{"rdx == injected module base?"}
    D -->|No| C
    D -->|Yes| E["Return STATUS_NOT_SUPPORTED"]
    
    subgraph "Trampoline Structure"
        F["Comparison logic"]
        G["Original function bytes"]
        H["Jump back to continuation"]
        E --> F
        C --> G
        G --> H
    end
```

Sources: [run_pe/patch_ntdll.cpp:93-189]()

## Usage and Command Line Interface

The tool accepts two required parameters and forwards additional arguments to the target process:

```
run_pe.exe <payload_path> <target_path> [target_arguments...]
```

| Parameter | Description |
|-----------|-------------|
| `payload_path` | Path to PE executable to inject |
| `target_path` | Path to target process to inject into |
| `target_arguments...` | Optional arguments passed to target process |

The tool performs automatic compatibility checking and will fail if:
- Payload and target have different bitness (32-bit vs 64-bit)
- Subsystem incompatibility (except GUI payloads can run in any target)
- Target process creation fails
- Memory allocation or injection steps fail

Sources: [run_pe/main.cpp:44-71]()

## Error Handling and Process Cleanup

The tool implements comprehensive error handling with automatic cleanup:

```mermaid
graph TD
    A["Injection Attempt"] --> B{"Success?"}
    B -->|Yes| C["Clean Up Handles"]
    B -->|No| D["terminate_process()"]
    D --> E["Clean Up PE Buffer"]
    C --> E
    E --> F["Close Process/Thread Handles"]
    F --> G["Return Status"]
```

Sources: [run_pe/run_pe.cpp:321-331]()

---

# Page: PE Unmapper Tool

# PE Unmapper Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_unmapper/README.md](pe_unmapper/README.md)

</details>



## Purpose and Scope

The PE Unmapper Tool is a standalone utility for converting between PE (Portable Executable) file alignments, specifically between raw file alignment and virtual memory alignment. This tool addresses a common need in PE analysis and manipulation where executables need to be converted between their on-disk format (raw alignment) and their in-memory format (virtual alignment).

This document covers the tool's architecture, integration with libpeconv core components, and its migration to a standalone repository. For information about the underlying PE loading and format conversion systems that power this tool, see [PE Loading and Format Conversion](#2.1). For details about PE header manipulation capabilities, see [PE Header Manipulation](#2.5).

## PE Alignment Concepts

PE files use different alignment schemes depending on their context:

| Alignment Type | Context | Characteristics |
|---------------|---------|-----------------|
| Raw Alignment | On-disk storage | Sections aligned to `FileAlignment` (typically 512 bytes or 4KB) |
| Virtual Alignment | Memory mapping | Sections aligned to `SectionAlignment` (typically 4KB or 64KB) |

The conversion between these formats is essential for:
- Analyzing dumped PE files from memory
- Preparing PE files for injection
- Converting between analysis formats
- Normalizing PE file structures

Sources: [pe_unmapper/README.md:1-7]()

## Tool Architecture and Integration

### Core libpeconv Integration

The pe_unmapper tool leverages several core libpeconv components to perform alignment conversions:

```mermaid
graph TB
    subgraph "pe_unmapper Tool"
        A[pe_unmapper_main] --> B["Input PE File"]
        A --> C["Output PE File"] 
    end
    
    subgraph "libpeconv Core Components"
        D["pe_loader<br/>PE Loading Engine"]
        E["pe_virtual_to_raw<br/>Virtual to Raw Converter"]
        F["pe_raw_to_virtual<br/>Raw to Virtual Converter"]
        G["pe_hdrs_helper<br/>Header Manipulation"]
        H["pe_dumper<br/>PE Output Engine"]
    end
    
    subgraph "Conversion Pipeline"
        I["Load PE Headers"]
        J["Analyze Section Alignment"]
        K["Convert Section Data"]
        L["Update PE Headers"]
        M["Write Output File"]
    end
    
    A --> D
    D --> I
    I --> G
    G --> J
    J --> E
    J --> F
    E --> K
    F --> K
    K --> L
    L --> G
    G --> H
    H --> M
    M --> C
    
    style A fill:#f9f9f9
    style E fill:#e1f5fe
    style F fill:#e1f5fe
```

**PE Unmapper Tool Architecture**

Sources: [pe_unmapper/README.md:1-7]()

### Conversion Process Flow

The alignment conversion process follows a systematic approach:

```mermaid
flowchart LR
    subgraph "Input Analysis"
        A1["Parse PE Headers"]
        A2["Detect Current Alignment"]
        A3["Validate Section Structure"]
    end
    
    subgraph "Conversion Engine"
        B1["pe_virtual_to_raw"]
        B2["pe_raw_to_virtual"]
        B3["Header Updates"]
    end
    
    subgraph "Output Generation"
        C1["Reconstruct PE File"]
        C2["Update File Headers"]
        C3["Write Aligned Sections"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> B1
    A3 --> B2
    B1 --> B3
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> C3
    
    style B1 fill:#f0f0f0
    style B2 fill:#f0f0f0
```

**PE Alignment Conversion Flow**

Sources: [pe_unmapper/README.md:1-7]()

## Functionality and Use Cases

### Primary Operations

The pe_unmapper tool supports bidirectional conversion between alignment formats:

| Operation | Source Format | Target Format | Use Case |
|-----------|--------------|---------------|----------|
| Unmapping | Virtual Alignment | Raw Alignment | Converting memory dumps to disk format |
| Mapping | Raw Alignment | Virtual Alignment | Preparing files for memory analysis |
| Validation | Any Format | Same Format | Verifying PE structure integrity |

### Integration Points

The tool integrates with libpeconv through several key interfaces:

- **`pe_loader`** - Loads PE files into memory for processing
- **`pe_virtual_to_raw`** - Converts virtual-aligned sections to raw alignment
- **`pe_raw_to_virtual`** - Converts raw-aligned sections to virtual alignment  
- **`pe_hdrs_helper`** - Manipulates PE headers during conversion
- **`pe_dumper`** - Outputs the converted PE file to disk

Sources: [pe_unmapper/README.md:1-7]()

## Migration to Standalone Repository

### Repository Separation

The pe_unmapper tool has been migrated from the main libpeconv repository to its own dedicated repository at `https://github.com/hasherezade/pe_unmapper`. This separation provides:

**Benefits of Standalone Repository:**
- Independent development and release cycles
- Focused tool-specific documentation
- Reduced complexity in the main libpeconv repository
- Specialized build configurations for the tool

**Maintained Dependencies:**
- Still relies on libpeconv core components
- Shares the same PE manipulation foundation
- Compatible with libpeconv's API and data structures

### Development Workflow

```mermaid
graph LR
    subgraph "libpeconv Repository"
        A["Core Library Development"]
        B["pe_virtual_to_raw"]
        C["pe_raw_to_virtual"] 
        D["pe_hdrs_helper"]
    end
    
    subgraph "pe_unmapper Repository"
        E["Tool Development"]
        F["pe_unmapper Application"]
        G["Tool-Specific Tests"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> F
    C --> F
    D --> F
    E --> F
    F --> G
    
    style E fill:#f0f8ff
    style F fill:#f0f8ff
```

**Repository Separation Architecture**

The migration maintains the tool's integration with libpeconv while providing dedicated development space for tool-specific enhancements and optimizations.

Sources: [pe_unmapper/README.md:5-6]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [run_pe/CMakeLists.txt](run_pe/CMakeLists.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/main.cpp](tests/main.cpp)

</details>



This document covers the development workflow, build system configuration, and comprehensive testing infrastructure for libpeconv. It explains how to build the library, run tests, and contribute to development. For information about the core library functionality, see [Core Library Architecture](#2). For details about the applications built with libpeconv, see [Tools and Applications](#3).

## Build System Architecture

The libpeconv project uses a CMake-based build system with a modular structure that supports multiple compilation targets and testing configurations.

### Project Structure and Modules

```mermaid
graph TB
    subgraph "Root CMake Configuration"
        A[CMakeLists.txt]
    end
    
    subgraph "Core Library Module"
        B[libpeconv/CMakeLists.txt]
        C[libpeconv_static_lib]
    end
    
    subgraph "Application Modules"
        D[run_pe/CMakeLists.txt]
        E[run_pe_executable]
        F[pe_unmapper/CMakeLists.txt]
        G[pe_unmapper_executable]
    end
    
    subgraph "Testing Module"
        H[tests/CMakeLists.txt]
        I[tests_executable]
        J[test_case1/CMakeLists.txt]
        K[test_case3/CMakeLists.txt]
        L[test_case4/CMakeLists.txt]
        M[test_case5/CMakeLists.txt]
        N[test_case6/CMakeLists.txt]
        O[test_case7/CMakeLists.txt]
    end
    
    A --> B
    A --> D
    A --> F
    A --> H
    
    B --> C
    D --> E
    F --> G
    H --> I
    H --> J
    H --> K
    H --> L
    H --> M
    H --> N
    H --> O
    
    C --> E
    C --> G
    C --> I
```

**Sources:** [CMakeLists.txt:1-43](), [tests/CMakeLists.txt:1-175](), [run_pe/CMakeLists.txt:1-31]()

### Build Configuration Options

The main CMake configuration provides several build options:

| Option | Default | Purpose |
|--------|---------|---------|
| `PECONV_BUILD_TESTING` | `ON` | Enable test suite compilation and execution |
| `PECONV_LIB_INSTALL` | `ON` | Enable installation of library and tools |
| `PECONV_UNICODE` | `OFF` | Enable Unicode support throughout the codebase |

The build system defines key module constants and paths:

```mermaid
graph LR
    subgraph "Module Constants"
        A["M_PECONV_LIB = libpeconv"]
        B["M_PECONV_TEST = tests"]
        C["M_PE_UNMAPPER = pe_unmapper"]
        D["M_RUN_PE = run_pe"]
    end
    
    subgraph "Path Variables"
        E["PECONV_DIR"]
        F["UNMAPPER_DIR"]
        G["RUNPE_DIR"]
        H["PECONV_LIB"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> G
    E --> H
```

**Sources:** [CMakeLists.txt:8-28]()

## Testing Framework Architecture

The testing system provides comprehensive validation of libpeconv functionality through automated test execution and specialized test applications.

### Test Runner Implementation

```mermaid
graph TB
    subgraph "Test Execution Flow"
        A[main.cpp]
        B[make_test_function]
        C[test_id_switch_statement]
    end
    
    subgraph "Test Categories"
        D[load_self]
        E[deploy_self]
        F[brutforce_crackme_f4_3]
        G[hook_testcase]
        H[decode_crackme_f4_6]
        I[replace_func_testcase]
        J[replace_delayed_imps]
        K[hook_self_local]
        L[check_modules]
        M[imports_mix]
        N[test_load_with_tls_callbacks]
        O[test_load_with_exception_table]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    C --> N
    C --> O
```

**Sources:** [tests/main.cpp:23-52]()

The test runner accepts command-line arguments in the format: `tests.exe <test_id> [test_argument]`

### Test Case Applications

The testing framework includes specialized applications that serve as targets for various testing scenarios:

```mermaid
graph TB
    subgraph "Test Applications Built"
        A[test_case1_exe]
        B[test_case3_32_exe]
        C[test_case3_64_exe]
        D[test_case4_exe]
        E[test_case5_exe_exe]
        F[test_case6_exe]
        G[test_case7_exe]
        H[payload_dll]
    end
    
    subgraph "Test Categories Using Applications"
        I["TestHookMessageBox (test_id: 5)"]
        J["TestReplaceFunc32/64 (test_id: 8)"]
        K["TestDelayedImps (test_id: 9)"]
        L["TestMixImp (test_id: 13)"]
        M["TestFindBase (test_id: 14)"]
        N["TestTLSCallbacks (test_id: 17)"]
        O["TestExceptionTbl (test_id: 18)"]
    end
    
    A --> I
    B --> J
    C --> J
    D --> K
    E --> L
    E --> M
    F --> N
    G --> O
    H --> |64-bit only| O
```

**Sources:** [tests/CMakeLists.txt:65-70](), [tests/CMakeLists.txt:101-174]()

## Test Execution and Categories

### Automated Test Suite Configuration

The CMake testing configuration defines 18 distinct test categories with specific pass/fail criteria:

| Test ID | Test Name | Architecture | Purpose |
|---------|-----------|-------------|---------|
| 1 | `TestLoadSelf` | Both | Compare relocations with Windows Loader |
| 2 | `TestDeploySelf` | Both | Load and deploy current process image |
| 3 | `TestCrackmeF4_3` | 32-bit only | FlareOn4 Crackme 3 bruteforcer |
| 4 | `TestDeploySelfExpResolver` | Both | Deploy with export-based resolver |
| 5 | `TestHookMessageBox` | Both | Hook test_case1 application |
| 6 | `TestCrackmeF4_6` | 64-bit only | FlareOn2017 Challenge6 solver |
| 8 | `TestReplaceFunc32/64` | Arch-specific | Function replacement testing |
| 9 | `TestDelayedImps` | Both | Delay-load import hooking |
| 11 | `TestLocalRedirect` | Both | Local function redirection |
| 12 | `TestPEBLookup` | Both | Process Environment Block lookup |
| 13 | `TestMixImp` | Both | Mixed import testing |
| 14 | `TestFindBase` | Both | Base address detection |
| 15 | `TestFindJumpToDotNet` | Both | .NET jump detection |
| 16 | `TestDetectMode32/64` | Arch-specific | Virtual/raw format detection |
| 17 | `TestTLSCallbacks` | Both | TLS callback execution |
| 18 | `TestExceptionTbl` | 64-bit only | Exception table handling |

**Sources:** [tests/CMakeLists.txt:78-174]()

### Test Source Organization

```mermaid
graph LR
    subgraph "Test Implementation Files"
        A[test_loading.cpp]
        B[test_loading_imps.cpp] 
        C[test_crackme_f4_3.cpp]
        D[test_hooking_imps.cpp]
        E[test_crackme_f4_6.cpp]
        F[test_load_ntdll.cpp]
        G[test_replacing_func.cpp]
        H[test_delayed_imps.cpp]
        I[test_imp_list.cpp]
        J[test_hooking_local.cpp]
        K[test_peb_lookup.cpp]
        L[test_imports_mix.cpp]
        M[test_found_base.cpp]
        N[test_fix_dotnet.cpp]
        O[test_format_detect.cpp]
        P[test_tls_callbacks.cpp]
        Q[test_exceptions.cpp]
    end
    
    subgraph "Test Headers"
        AA[test_loading.h]
        BB[test_loading_imps.h]
        CC[test_crackme_f4_3.h]
        DD[test_hooking_imps.h]
        EE[test_crackme_f4_6.h]
        FF[test_load_ntdll.h]
        GG[test_replacing_func.h]
        HH[test_delayed_imps.h]
        II[test_imp_list.h]
        JJ[test_hooking_local.h]
        KK[test_peb_lookup.h]
        LL[test_imports_mix.h]
        MM[test_found_base.h]
        NN[test_fix_dotnet.h]
        OO[test_format_detect.h]
        PP[test_tls_callbacks.h]
        QQ[test_exceptions.h]
    end
    
    A --> AA
    B --> BB
    C --> CC
    D --> DD
    E --> EE
    F --> FF
    G --> GG
    H --> HH
    I --> II
    J --> JJ
    K --> KK
    L --> LL
    M --> MM
    N --> NN
    O --> OO
    P --> PP
    Q --> QQ
```

**Sources:** [tests/CMakeLists.txt:11-54]()

### Architecture-Specific Testing

The framework handles architecture-specific tests through conditional compilation:

- **32-bit specific tests**: FlareOn4 Crackme 3 (`test_id: 3`) tests 32-bit PE manipulation
- **64-bit specific tests**: FlareOn2017 Challenge6 (`test_id: 6`) and exception table testing (`test_id: 18`) 
- **Architecture-aware tests**: Function replacement tests (`test_id: 8`) and format detection tests (`test_id: 16`) use different executables based on target architecture

**Sources:** [tests/CMakeLists.txt:88-93](), [tests/CMakeLists.txt:104-109](), [tests/CMakeLists.txt:112-121](), [tests/CMakeLists.txt:169-174]()

## Development Workflow

### Build Dependencies and Targets

The build system establishes clear dependency relationships ensuring proper compilation order:

```mermaid
graph TB
    subgraph "Library Dependencies"
        A[libpeconv_static_library]
    end
    
    subgraph "Application Dependencies"
        B[run_pe_executable]
        C[pe_unmapper_executable]
        D[tests_executable]
    end
    
    subgraph "Test Case Dependencies"
        E[test_case1]
        F[test_case3]
        G[test_case4]
        H[test_case5]
        I[test_case6]
        J[test_case7]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    E --> D
    F --> D
```

**Sources:** [CMakeLists.txt:33-41](), [tests/CMakeLists.txt:62](), [run_pe/CMakeLists.txt:24]()

### Test Execution Patterns

Test execution follows consistent patterns with standardized output validation:

- **Success Pattern**: Tests output `"Test passed"` for successful completion
- **Failure Detection**: Regular expressions match specific failure patterns like `"Failed"` or `"Loaded proc is not matching the default one!"`
- **Specialized Outputs**: Some tests expect specific strings like `"Hooking test passed"`, `"Password: NR7YcqGFUn0"`, or `"Exception handled:"`

**Sources:** [tests/CMakeLists.txt:82](), [tests/CMakeLists.txt:102](), [tests/CMakeLists.txt:124](), [tests/CMakeLists.txt:165](), [tests/CMakeLists.txt:172]()

### Installation and Packaging

The build system supports optional installation through the `PECONV_LIB_INSTALL` flag, installing executables to standard system directories using `GNUInstallDirs`.

**Sources:** [run_pe/CMakeLists.txt:26-30](), [tests/CMakeLists.txt:73]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [libpeconv/CMakeLists.txt](libpeconv/CMakeLists.txt)
- [libpeconv/include/peconv.h](libpeconv/include/peconv.h)
- [libpeconv/include/peconv/unicode.h](libpeconv/include/peconv/unicode.h)
- [run_pe/CMakeLists.txt](run_pe/CMakeLists.txt)

</details>



This document covers the CMake-based build system used to compile libpeconv and its associated tools. The build system manages library compilation, tool creation, test framework integration, and installation procedures. For information about the testing infrastructure itself, see [Testing Framework](#4.2).

## Build System Architecture

The libpeconv project uses a modular CMake build system with a hierarchical structure. The root configuration coordinates multiple sub-projects, each with specialized build requirements.

### Overall Build Structure

```mermaid
graph TD
    root["Root CMakeLists.txt<br/>(Project Coordinator)"]
    lib["libpeconv/CMakeLists.txt<br/>(Static Library)"]
    runpe["run_pe/CMakeLists.txt<br/>(PE Injection Tool)"]
    tests["tests/CMakeLists.txt<br/>(Test Suite)"]
    unmapper["pe_unmapper/CMakeLists.txt<br/>(Alignment Tool)"]
    
    root --> lib
    root --> runpe
    root --> tests
    root --> unmapper
    
    runpe --> lib
    tests --> lib
    unmapper --> lib
```

Sources: [CMakeLists.txt:1-43](), [libpeconv/CMakeLists.txt:1-89](), [run_pe/CMakeLists.txt:1-31]()

### Module Organization

The build system defines four primary modules through CMake variables:

| Module Variable | Directory | Purpose |
|---|---|---|
| `M_PECONV_LIB` | `libpeconv` | Core library compilation |
| `M_RUN_PE` | `run_pe` | PE injection tool |
| `M_PE_UNMAPPER` | `pe_unmapper` | Alignment conversion tool |
| `M_PECONV_TEST` | `tests` | Test framework |

Sources: [CMakeLists.txt:9-12]()

## Configuration Options

The root CMakeLists.txt provides three primary configuration options:

### Build Options

```mermaid
graph LR
    options["CMake Options"]
    testing["PECONV_BUILD_TESTING<br/>(Default: ON)"]
    install["PECONV_LIB_INSTALL<br/>(Default: ON)"]
    unicode["PECONV_UNICODE<br/>(Default: OFF)"]
    
    options --> testing
    options --> install  
    options --> unicode
    
    testing --> testdir["Enable tests/ subdirectory"]
    install --> installrules["Enable install() rules"]
    unicode --> unicodedef["Add -DUNICODE -D_UNICODE"]
```

Sources: [CMakeLists.txt:4-6](), [CMakeLists.txt:20-22]()

### Option Details

- **`PECONV_BUILD_TESTING`**: Controls whether the test framework is compiled and enabled via `enable_testing()`
- **`PECONV_LIB_INSTALL`**: Enables installation rules for both library and tools using `GNUInstallDirs`
- **`PECONV_UNICODE`**: Adds Unicode preprocessor definitions affecting string handling throughout the codebase

Sources: [CMakeLists.txt:36-42]()

## Library Build Configuration

The core `libpeconv` static library is built using a comprehensive source and header file specification.

### Source File Organization

```mermaid
graph TD
    libcmake["libpeconv/CMakeLists.txt"]
    srclist["Source Files (srcs)"]
    hdrlist["Header Files (hdrs)"]
    staticlib["libpeconv Static Library"]
    
    libcmake --> srclist
    libcmake --> hdrlist
    srclist --> staticlib
    hdrlist --> staticlib
    
    srclist --> core["Core PE Operations<br/>pe_loader.cpp<br/>pe_dumper.cpp<br/>pe_hdrs_helper.cpp"]
    srclist --> imports["Import Management<br/>imports_loader.cpp<br/>fix_imports.cpp<br/>delayed_imports_loader.cpp"]
    srclist --> remote["Remote Operations<br/>remote_pe_reader.cpp<br/>hooks.cpp<br/>peb_lookup.cpp"]
    srclist --> utils["Utilities<br/>buffer_util.cpp<br/>file_util.cpp<br/>util.cpp"]
```

Sources: [libpeconv/CMakeLists.txt:10-40](), [libpeconv/CMakeLists.txt:42-75]()

### Compiler Configuration

The library uses specific compiler settings optimized for static linking:

- **Release Mode**: `/MT` flag for static runtime linking [libpeconv/CMakeLists.txt:4]()
- **Include Directories**: Single `include` directory for all headers [libpeconv/CMakeLists.txt:6-8]()
- **Library Type**: `STATIC` library target [libpeconv/CMakeLists.txt:77]()

Sources: [libpeconv/CMakeLists.txt:4](), [libpeconv/CMakeLists.txt:77]()

## Tool Build Configurations

### RunPE Tool Build

The `run_pe` tool demonstrates a typical application build pattern:

```mermaid
graph TD
    runpecmake["run_pe/CMakeLists.txt"]
    runsrcs["Source Files<br/>main.cpp<br/>run_pe.cpp<br/>patch_ntdll.cpp"]
    runhdrs["Header Files<br/>run_pe.h<br/>patch_ntdll.h"]
    runexe["run_pe Executable"]
    libpeconv["libpeconv Static Library"]
    
    runpecmake --> runsrcs
    runpecmake --> runhdrs
    runsrcs --> runexe
    runhdrs --> runexe
    libpeconv --> runexe
```

Sources: [run_pe/CMakeLists.txt:11-20](), [run_pe/CMakeLists.txt:22-24]()

### Build Dependencies

Tools establish proper build order through CMake dependencies:

- **Library Linking**: `target_link_libraries(${PROJECT_NAME} ${PECONV_LIB})` [run_pe/CMakeLists.txt:23]()
- **Build Dependencies**: `add_dependencies(${PROJECT_NAME} libpeconv)` [run_pe/CMakeLists.txt:24]()
- **Include Paths**: `include_directories(${PECONV_DIR}/include)` [run_pe/CMakeLists.txt:9]()

Sources: [run_pe/CMakeLists.txt:23-24](), [run_pe/CMakeLists.txt:9]()

## Installation System

When `PECONV_LIB_INSTALL` is enabled, the build system provides standard installation rules using `GNUInstallDirs`:

### Installation Targets

| Component | Destination | Files |
|---|---|---|
| Static Library | `${CMAKE_INSTALL_LIBDIR}` | `libpeconv.lib` |
| Headers | `${CMAKE_INSTALL_INCLUDEDIR}` | All `include/` directory contents |
| Executables | `${CMAKE_INSTALL_BINDIR}` | `run_pe.exe` and other tools |

Sources: [libpeconv/CMakeLists.txt:79-88](), [run_pe/CMakeLists.txt:26-30]()

### Installation Configuration

```mermaid
graph LR
    install["PECONV_LIB_INSTALL=ON"]
    gnudirs["GNUInstallDirs"]
    libtarget["Library Target<br/>ARCHIVE → LIBDIR"]
    hdrtarget["Headers<br/>DIRECTORY → INCLUDEDIR"]
    exetarget["Executables<br/>RUNTIME → BINDIR"]
    
    install --> gnudirs
    gnudirs --> libtarget
    gnudirs --> hdrtarget
    gnudirs --> exetarget
```

Sources: [libpeconv/CMakeLists.txt:80-87]()

## Unicode Configuration System

The build system provides Unicode support through preprocessor definitions and a dedicated header file.

### Unicode Header Implementation

The `unicode.h` file provides platform-consistent string type definitions:

```cpp
// Conditional type definitions based on UNICODE preprocessor
#ifdef UNICODE
#define tcout wcout      // Wide character output
#define tcerr wcerr      // Wide character error output  
#define tstring wstring  // Wide string type
#else
#define tcout cout       // Standard character output
#define tcerr cerr       // Standard character error output
#define tstring string   // Standard string type
#endif
```

Sources: [libpeconv/include/peconv/unicode.h:1-12]()

### Unicode Build Configuration

When `PECONV_UNICODE=ON`, the build system adds compiler definitions that affect the entire codebase:

- **Preprocessor Definitions**: `-DUNICODE -D_UNICODE` [CMakeLists.txt:21]()
- **Impact**: Changes string handling behavior across all library components
- **Header Integration**: Included in master header [libpeconv/include/peconv.h:32]()

Sources: [CMakeLists.txt:20-22](), [libpeconv/include/peconv.h:32]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/main.cpp](tests/main.cpp)
- [tests/test_case4/main.cpp](tests/test_case4/main.cpp)
- [tests/test_delayed_imps.cpp](tests/test_delayed_imps.cpp)
- [tests/test_delayed_imps.h](tests/test_delayed_imps.h)

</details>



The libpeconv testing framework provides comprehensive validation of PE manipulation capabilities through automated test suites. This system validates core library functionality including PE loading, import resolution, function hooking, crackme solving, and advanced scenarios like TLS callbacks and exception handling.

For information about the build system configuration, see [4.1](#4.1). For details about advanced test scenarios and crackme challenges, see [4.3](#4.3).

## Framework Architecture

The testing framework consists of a command-line test runner, individual test modules, and helper test applications. The system uses CMake's testing infrastructure to execute and validate test results through pattern matching.

### Test Runner Architecture

```mermaid
graph TB
    subgraph "Test Execution System"
        A["`tests` executable<br/>Main Test Runner"]
        B["make_test()<br/>Test Dispatcher"]
        C["CMake Test Framework<br/>ctest Integration"]
    end
    
    subgraph "Individual Test Modules"
        D["test_loading<br/>PE Loading Tests"]
        E["test_hooking_imps<br/>Import Hooking Tests"]
        F["test_crackme_f4_3<br/>Crackme Challenge Tests"]
        G["test_delayed_imps<br/>Delayed Import Tests"]
        H["test_replacing_func<br/>Function Replacement Tests"]
        I["test_peb_lookup<br/>PEB Lookup Tests"]
        J["test_tls_callbacks<br/>TLS Callback Tests"]
        K["test_exceptions<br/>Exception Handling Tests"]
    end
    
    subgraph "Test Applications"
        L["test_case1.exe<br/>MessageBox Test App"]
        M["test_case3_32.exe<br/>32-bit Function Test"]
        N["test_case3_64.exe<br/>64-bit Function Test"]
        O["test_case4.exe<br/>Delayed Import App"]
        P["test_case6.exe<br/>TLS Callback App"]
        Q["test_case7.exe<br/>Exception Test App"]
    end
    
    A --> B
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    C --> A
    
    E --> L
    H --> M
    H --> N
    G --> O
    J --> P
    K --> Q
```

Sources: [tests/CMakeLists.txt:1-175](), [tests/main.cpp:23-52]()

### Test Execution Flow

```mermaid
flowchart LR
    A["ctest Command"]
    B["`tests` Executable"]
    C["Command Line Args<br/>test_id, test_arg"]
    D["`make_test()` Function"]
    E["Individual Test Function"]
    F["Test Result<br/>0=Pass, !0=Fail"]
    G["Pattern Matching<br/>PASS_REGULAR_EXPRESSION"]
    H["Test Status<br/>PASSED/FAILED"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    subgraph "Test Validation"
        I["Expected Output Patterns"]
        J["Failure Detection Patterns"]
    end
    
    G --> I
    G --> J
```

Sources: [tests/main.cpp:61-82](), [tests/CMakeLists.txt:77-175]()

## Test Categories and Coverage

The testing framework validates all major libpeconv components through targeted test scenarios. Each test category focuses on specific functionality areas.

### Core Functionality Tests

| Test ID | Test Name | Purpose | Target Components |
|---------|-----------|---------|-------------------|
| 1 | `TestLoadSelf` | PE self-loading validation | `pe_loader`, `pe_raw_to_virtual` |
| 2 | `TestDeploySelf` | PE deployment from disk | `pe_loader`, `relocate` |
| 4 | `TestDeploySelfExpResolver` | Export-based import resolution | `export_based_resolver`, `exports_mapper` |
| 14 | `TestFindBase` | Base address detection | `pe_hdrs_helper` |
| 15 | `TestFindJumpToDotNet` | .NET transition detection | `pe_hdrs_helper` |
| 16 | `TestDetectMode32/64` | PE format detection | `pe_hdrs_helper` |

Sources: [tests/CMakeLists.txt:81-161]()

### Import and Export Resolution Tests

| Test ID | Test Name | Purpose | Target Components |
|---------|-----------|---------|-------------------|
| 5 | `TestHookMessageBox` | Import function hooking | `hooking_func_resolver`, `imports_loader` |
| 9 | `TestDelayedImps` | Delayed import handling | `delayed_imports_loader` |
| 13 | `TestMixImp` | Mixed import scenarios | `imports_loader`, `fix_imports` |
| 12 | `TestPEBLookup` | Process environment block lookup | `peb_lookup` |

Sources: [tests/CMakeLists.txt:100-140]()

### Advanced Scenario Tests

| Test ID | Test Name | Purpose | Target Components |
|---------|-----------|---------|-------------------|
| 8 | `TestReplaceFunc32/64` | Function replacement | `hooks`, `function_resolver` |
| 11 | `TestLocalRedirect` | Local function redirection | `hooks` |
| 17 | `TestTLSCallbacks` | TLS callback execution | `pe_loader`, TLS handling |
| 18 | `TestExceptionTbl` | Exception table processing | `exceptions_parser` |

Sources: [tests/CMakeLists.txt:111-175]()

## Test Implementation Structure

### Command-Line Interface

The test runner uses a simple command-line interface where test cases are identified by numeric IDs:

```
tests.exe <test_id> [optional_argument]
```

The `make_test()` function dispatches to individual test implementations based on the test ID. Test functions return `0` for success and non-zero values for failure.

Sources: [tests/main.cpp:23-52](), [tests/main.cpp:61-82]()

### Test Module Structure

Individual test modules follow a consistent pattern:

1. **Header Declaration**: Test functions declared in corresponding `.h` files
2. **Implementation**: Test logic in `.cpp` files within the `tests` namespace
3. **Resource Integration**: Test applications and payloads built as dependencies
4. **Result Validation**: Return codes and output patterns for automated validation

Sources: [tests/CMakeLists.txt:32-54](), [tests/test_delayed_imps.cpp:37-64]()

### Test Application Dependencies

```mermaid
graph TB
    subgraph "Test Dependencies"
        A["`test_case1`<br/>MessageBox Hook Target"]
        B["`test_case3`<br/>Function Replacement Target"]  
        C["`test_case4`<br/>Delayed Import Target"]
        D["`test_case5`<br/>Mixed Import Target"]
        E["`test_case6`<br/>TLS Callback Target"]
        F["`test_case7`<br/>Exception Handling Target"]
    end
    
    subgraph "Test Scenarios"
        G["Import Hooking Tests"]
        H["Function Replacement Tests"]
        I["Delayed Import Tests"]
        J["Mixed Import Tests"]
        K["TLS Callback Tests"]
        L["Exception Tests"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```

Sources: [tests/CMakeLists.txt:62-71]()

## Continuous Integration

The testing framework integrates with AppVeyor CI to ensure cross-platform compatibility and regression detection.

### CI Configuration

The AppVeyor configuration builds and tests across multiple configurations:

- **Platforms**: x86, x64
- **Configurations**: Debug, Release  
- **Compilers**: Visual Studio 2015, 2019
- **Test Execution**: Full `ctest` suite with verbose output

Sources: [.appveyor.yml:1-56]()

### Architecture-Specific Tests

Some tests are conditionally executed based on target architecture:

- **32-bit Only**: FlareOn4 Crackme 3 (`TestCrackmeF4_3`)
- **64-bit Only**: FlareOn4 Crackme 6 (`TestCrackmeF4_6`), Exception tests (`TestExceptionTbl`)

This ensures platform-specific functionality is properly validated while maintaining compatibility across architectures.

Sources: [tests/CMakeLists.txt:88-109](), [tests/CMakeLists.txt:169-175]()

---

# Page: Advanced Test Cases

# Advanced Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [tests/test_case4/main.cpp](tests/test_case4/main.cpp)
- [tests/test_crackme_f4_6.cpp](tests/test_crackme_f4_6.cpp)
- [tests/test_crackme_f4_6.h](tests/test_crackme_f4_6.h)
- [tests/test_delayed_imps.cpp](tests/test_delayed_imps.cpp)
- [tests/test_delayed_imps.h](tests/test_delayed_imps.h)
- [tests/test_loading.cpp](tests/test_loading.cpp)
- [tests/test_loading.h](tests/test_loading.h)

</details>



This document covers the sophisticated test scenarios within libpeconv that validate complex PE manipulation capabilities, including crackme challenges, delayed import hooking, and self-reflection testing. These tests go beyond basic functionality validation to demonstrate real-world reverse engineering and security analysis use cases.

For information about the basic testing framework and test execution, see [Testing Framework](#4.2). For build system configuration, see [Build System and Configuration](#4.1).

## Purpose and Scope

The advanced test cases serve multiple critical functions:

- **Validation of Complex Scenarios**: Test libpeconv's ability to handle obfuscated, packed, or modified PE files commonly encountered in malware analysis
- **Function Hooking Verification**: Demonstrate the library's capability to intercept and replace function calls during PE loading and execution
- **Real-World Application Testing**: Provide concrete examples of how libpeconv can be used to solve reverse engineering challenges
- **Regression Prevention**: Ensure that advanced features continue to work correctly as the library evolves

## Crackme Challenge Tests

### FlagLoader Test Architecture

The most sophisticated test case implements a crackme solver that demonstrates advanced PE manipulation techniques. The test is structured around two different `FlagLoader` implementations that solve the same challenge using different approaches.

```mermaid
graph TB
    subgraph "Crackme Test System"
        A[test6::FlagLoader] --> B[test6::FlagLoader1]
        A --> C[test6::FlagLoader2]
        
        B --> D["load_pe_executable()"]
        C --> E["load_pe_executable()"]
        
        D --> F["hooking_func_resolver"]
        E --> G["hooking_func_resolver"]
        
        F --> H["my_MessageBoxA()"]
        G --> I["my_MessageBoxA()"]
        
        H --> J["g_flagBuf"]
        I --> J
        
        subgraph "Function Redirection"
            K["redirect_to_local64()"]
            L["srand/rand hooks"]
            M["my_index() hook"]
        end
        
        B --> K
        C --> K
        K --> L
        K --> M
        
        subgraph "Export Resolution"
            N["get_exported_names()"]
            O["get_exported_func()"]
            P["display_chunk()"]
        end
        
        D --> N
        E --> N
        N --> O
        O --> P
    end
```

### FlagLoader1 Implementation

The first implementation (`FlagLoader1`) demonstrates comprehensive function hooking and export resolution:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `hooking_func_resolver` | Intercepts MessageBoxA calls | Custom resolver with `my_MessageBoxA` hook |
| `redirect_to_local64` | Redirects internal functions | Hooks srand, rand, and index calculation |
| Export Resolution | Locates and calls exported functions | Uses `get_exported_names` and `get_exported_func` |
| Flag Extraction | Captures key parts from MessageBox calls | Parses format "key[%d] = %x;" from lpText |

### FlagLoader2 Implementation  

The second implementation (`FlagLoader2`) adds CRT initialization management:

| Component | Purpose | Key Difference |
|-----------|---------|----------------|
| CRT Management | Proper runtime initialization | Calls `_scrt_initialize_crt` and `_scrt_uninitialize_crt` |
| Simplified Hooking | Focused function replacement | Only hooks the index calculation function |
| Same Core Logic | Flag extraction and validation | Identical MessageBox hooking and export resolution |

Sources: [tests/test_crackme_f4_6.cpp:1-202](), [tests/test_crackme_f4_6.h:1-9]()

## Self-Reflection Testing

### PE Self-Loading Validation

The self-loading test validates libpeconv's ability to load and process the currently running executable, demonstrating format conversion capabilities.

```mermaid
graph LR
    subgraph "Self-Loading Test Flow"
        A["GetModuleFileName()"] --> B["load_pe_module()"]
        B --> C["pe_virtual_to_raw()"]
        C --> D["load_file()"]
        D --> E["memcmp()"]
        
        subgraph "Memory Management"
            F["free_pe_buffer()"]
            G["free_file()"]
        end
        
        C --> F
        D --> G
    end
    
    subgraph "Validation Process"
        H["Original File"] --> I["Loaded PE"]
        I --> J["Unmapped PE"]
        J --> K["Binary Comparison"]
        H --> K
    end
```

### Test Components

| Function | Purpose | Expected Result |
|----------|---------|-----------------|
| `load_pe_module` | Load current executable | Successful PE loading in memory |
| `pe_virtual_to_raw` | Convert to raw format | Unmapped PE matching file structure |
| Binary comparison | Validate conversion accuracy | Identical content between original and unmapped |

The test verifies that the virtual-to-raw conversion process preserves the original PE file structure, ensuring that libpeconv can accurately reconstruct PE files from memory.

Sources: [tests/test_loading.cpp:1-53](), [tests/test_loading.h:1-10]()

## Delayed Import Hooking Tests

### Custom Function Resolution

The delayed import test demonstrates libpeconv's ability to handle delayed imports with custom function resolvers, particularly useful for analyzing malware that uses delayed loading to evade detection.

```mermaid
graph TB
    subgraph "Delayed Import Test Architecture"
        A["tests::replace_delayed_imps()"] --> B["hooking_func_resolver"]
        B --> C["add_hook('MessageBoxA')"]
        B --> D["add_hook('MessageBoxW')"]
        
        C --> E["test9::my_MessageBoxA"]
        D --> F["test9::my_MessageBoxW"]
        
        subgraph "PE Loading Process"
            G["load_pe_executable()"]
            H["load_delayed_imports()"]
            I["get_entry_point_rva()"]
        end
        
        A --> G
        G --> H
        H --> I
        B --> H
        
        subgraph "Execution"
            J["Entry Point Function"]
            K["Hooked Function Calls"]
        end
        
        I --> J
        J --> K
        E --> K
        F --> K
    end
```

### Hook Implementation Details

The test implements two custom message box functions that capture and display the intercepted parameters:

| Function | Return Value | Behavior |
|----------|--------------|----------|
| `my_MessageBoxA` | 1337 | Prints ANSI strings to stdout |
| `my_MessageBoxW` | 1338 | Prints Unicode strings to stdout |

### Target Application Integration

The test works in conjunction with a target application (`test_case4`) that validates the hooking mechanism:

```mermaid
graph LR
    subgraph "Test Case 4 Validation Flow"
        A["popup_message1()"] --> B["MessageBoxA() call"]
        B --> C["Returns 1337"]
        C --> D["popup_message2()"]
        D --> E["MessageBoxW() call"]
        E --> F["Returns 1338"]
        F --> G["Success MessageBox"]
    end
```

The target application checks for the specific return values (1337, 1338) to confirm that the hooks are functioning correctly.

Sources: [tests/test_delayed_imps.cpp:1-65](), [tests/test_delayed_imps.h:1-10](), [tests/test_case4/main.cpp:1-30]()

## CI/CD Integration

### Automated Test Execution

The continuous integration system validates advanced test cases across multiple configurations:

```mermaid
graph TB
    subgraph "AppVeyor CI Pipeline"
        A["Build Matrix"] --> B["Visual Studio 2015"]
        A --> C["Visual Studio 2019"]
        
        B --> D["x64 Build"]
        B --> E["x86 Build"]
        C --> F["x64 Build"]
        C --> G["x86 Build"]
        
        subgraph "Test Asset Preparation"
            H["test_case3_32.exe"]
            I["test_case3_64.exe"]
            J["payload.dll"]
        end
        
        D --> H
        F --> I
        D --> J
        F --> J
        
        subgraph "Test Execution"
            K["ctest -V"]
        end
        
        H --> K
        I --> K
        J --> K
    end
```

### Test Asset Management

| Asset | Purpose | Architecture |
|-------|---------|--------------|
| `test_case3_32.exe` | 32-bit test executable | x86 |
| `test_case3_64.exe` | 64-bit test executable | x64 |
| `payload.dll` | Crackme challenge DLL | x64 only |

The CI system automatically copies these test assets to the build directory and executes the complete test suite using `ctest`, ensuring that advanced test cases run correctly across all supported configurations.

Sources: [.appveyor.yml:1-56]()

## Test Architecture Overview

### Advanced Test Integration

The advanced test cases integrate with libpeconv's core systems to validate end-to-end functionality:

```mermaid
graph TB
    subgraph "Advanced Test System Architecture"
        A["decode_crackme_f4_6"] --> B["hooking_func_resolver"]
        C["load_self"] --> D["pe_virtual_to_raw"]
        E["replace_delayed_imps"] --> F["load_delayed_imports"]
        
        subgraph "Core Library Integration"
            G["load_pe_executable"]
            H["get_exported_func"]
            I["redirect_to_local64"]
            J["free_pe_buffer"]
        end
        
        B --> G
        D --> G
        F --> G
        
        A --> H
        A --> I
        C --> J
        E --> J
        
        subgraph "Validation Components"
            K["Flag Validation"]
            L["Binary Comparison"]
            M["Hook Verification"]
        end
        
        A --> K
        C --> L
        E --> M
    end
```

These advanced test cases serve as comprehensive integration tests that validate libpeconv's most sophisticated capabilities, ensuring the library can handle complex real-world scenarios encountered in malware analysis, reverse engineering, and security research.

Sources: [tests/test_crackme_f4_6.cpp:179-201](), [tests/test_loading.cpp:7-52](), [tests/test_delayed_imps.cpp:37-64]()