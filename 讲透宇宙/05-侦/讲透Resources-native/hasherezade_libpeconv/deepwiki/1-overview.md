<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/libpeconv · page 1 Overview · fetched 2026-11-16 -->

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

