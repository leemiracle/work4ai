<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 10 IDE Plugins · fetched 2026-11-16 -->

# IDE Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/src/DWARF/editor/pyStructType.cpp](api/python/src/DWARF/editor/pyStructType.cpp)
- [api/rust/include/LIEF/rust/DWARF/editor/StructType.hpp](api/rust/include/LIEF/rust/DWARF/editor/StructType.hpp)
- [include/LIEF/DWARF/editor/StructType.hpp](include/LIEF/DWARF/editor/StructType.hpp)
- [plugins/binaryninja/.clang-tidy-core.yaml](plugins/binaryninja/.clang-tidy-core.yaml)
- [plugins/binaryninja/CMakeLists.txt](plugins/binaryninja/CMakeLists.txt)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/AnalyzerBase.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/AnalyzerBase.hpp)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/PE/analyzers/LoadConfiguration.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/PE/analyzers/LoadConfiguration.hpp)
- [plugins/binaryninja/analysis/include/binaryninja/analysis/TypeBuilder.hpp](plugins/binaryninja/analysis/include/binaryninja/analysis/TypeBuilder.hpp)
- [plugins/binaryninja/analysis/src/AnalyzerBase.cpp](plugins/binaryninja/analysis/src/AnalyzerBase.cpp)
- [plugins/binaryninja/analysis/src/DSC/Analyzer.cpp](plugins/binaryninja/analysis/src/DSC/Analyzer.cpp)
- [plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp](plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidJNI.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/AndroidJNI.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/RelativeRelocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/RelativeRelocations.cpp)
- [plugins/binaryninja/analysis/src/ELF/analyzers/Relocations.cpp](plugins/binaryninja/analysis/src/ELF/analyzers/Relocations.cpp)
- [plugins/binaryninja/analysis/src/MachO/Analyzer.cpp](plugins/binaryninja/analysis/src/MachO/Analyzer.cpp)
- [plugins/binaryninja/analysis/src/PE/TypeBuilder.cpp](plugins/binaryninja/analysis/src/PE/TypeBuilder.cpp)
- [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp](plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp)
- [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp](plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp)
- [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp](plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp)
- [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp](plugins/binaryninja/dwarf-export/src/TypeEngine.cpp)
- [plugins/binaryninja/dwarf-export/src/VarEngine.cpp](plugins/binaryninja/dwarf-export/src/VarEngine.cpp)
- [plugins/binaryninja/include/binaryninja/api_compat.hpp](plugins/binaryninja/include/binaryninja/api_compat.hpp)

</details>



LIEF provides integration plugins for industry-standard reverse engineering platforms, specifically **BinaryNinja** and **Ghidra**. These plugins bridge the gap between the static analysis performed by these tools and LIEF's binary manipulation and metadata extraction capabilities.

A primary feature of these plugins is the **DWARF Export** functionality, which leverages LIEF's DWARF Editor API to generate debug information from the analysis results of the IDE. This allows users to export types, functions, and variables discovered during manual or automated reversing into a format that can be consumed by debuggers or other binary analysis tools.

### Plugin Architecture Overview

The plugins are designed to map the internal data models of the IDEs (like BinaryNinja's `BinaryView` or Ghidra's `Program`) into LIEF's `DebugInfo` and `Binary` abstractions.

#### Code-to-System Mapping
The following diagram illustrates how IDE-specific entities are transformed into LIEF DWARF entities via the "Engine" pattern.

```mermaid
graph TD
    subgraph "IDE Space"
        BN_BV["BinaryNinja::BinaryView"]
        BN_FUNC["BinaryNinja::Function"]
        BN_TYPE["BinaryNinja::Type"]
        GH_PROG["ghidra.program.model.listing.Program"]
    end

    subgraph "LIEF Engine Layer"
        TE["dwarf_plugin::TypeEngine"]
        FE["dwarf_plugin::FunctionEngine"]
        VE["dwarf_plugin::VarEngine"]
    end

    subgraph "LIEF DWARF Space"
        DW_ED["LIEF::dwarf::Editor"]
        DW_CU["LIEF::dwarf::editor::CompilationUnit"]
        DW_T["LIEF::dwarf::editor::Type"]
        DW_F["LIEF::dwarf::editor::Function"]
    end

    BN_BV --> DW_ED
    BN_FUNC --> FE
    BN_TYPE --> TE
    GH_PROG --> DW_ED

    TE --> DW_T
    FE --> DW_F
    DW_ED --> DW_CU
    DW_CU --> DW_T
    DW_CU --> DW_F
```
**Sources:** [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:21-60](), [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/FunctionEngine.hpp:24-52](), [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65-187]()

---

### BinaryNinja Plugin

The BinaryNinja plugin integrates LIEF directly into the `binaryninjaapi`. It features a sophisticated analysis engine and a DWARF exporter that translates BinaryNinja's High-Level IL (HLIL) and type system into DWARF attributes.

*   **Analysis Engine**: Includes specific analyzers for ELF, PE, Mach-O, COFF, and Dyld Shared Cache (DSC). For example, the ELF analyzer handles complex relocations like Android packed relocations [plugins/binaryninja/analysis/src/ELF/analyzers/AndroidPackedRelocations.cpp:44-188]() and relative relocations [plugins/binaryninja/analysis/src/ELF/analyzers/RelativeRelocations.cpp:39-57]().
*   **DWARF Export**: Uses `dwarf_plugin::FunctionEngine` to convert `bn::Function` objects into `LIEF::dwarf::editor::Function`. It handles address ranges, return types, and parameter locations, including register assignments [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-91]().
*   **Type Mapping**: The `dwarf_plugin::TypeEngine` maps BinaryNinja's type classes (e.g., `IntegerTypeClass`, `StructureTypeClass`, `EnumerationTypeClass`) to DWARF base types and structures [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:74-200]().
*   **Variable Tracking**: `dwarf_plugin::VarEngine` extracts data variables and maps them to DWARF global or static variables [plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31-68]().

For details, see [BinaryNinja Plugin](#10.1).

**Sources:** [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45-195](), [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65-187](), [plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31-68](), [plugins/binaryninja/analysis/src/ELF/AnalyzerBase.cpp:79-111]()

---

### Ghidra Plugin

The Ghidra plugin provides LIEF capabilities to the Java-based Ghidra environment. It utilizes a JNI (Java Native Interface) bridge to allow Ghidra scripts and extensions to call into the C++ LIEF library.

*   **JNI Bridge**: Java classes mirror the C++ LIEF classes, providing a native interface for DWARF creation and binary inspection.
*   **DWARF Export**: Similar to the BinaryNinja implementation, it allows exporting Ghidra's program analysis into a DWARF file, leveraging the `LIEF::dwarf::Editor` core.
*   **Analysis Integration**: Facilitates using LIEF's advanced format parsing (like Objective-C metadata or Dyld Shared Cache) within Ghidra's analysis pipeline.

For details, see [Ghidra Plugin](#10.2).

---

### Shared DWARF Editor Core

Both plugins rely on the `LIEF::dwarf::editor` components to perform the actual DWARF generation. This core component abstracts the complexities of the DWARF format.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Type Creation** | APIs for creating base types, structs, and enums | `LIEF::dwarf::editor::Type` [plugins/binaryninja/dwarf-export/src/TypeEngine.cpp:65]() |
| **Function Definition** | APIs for defining subprograms and lexical blocks | `LIEF::dwarf::editor::Function` [plugins/binaryninja/dwarf-export/src/FunctionEngine.cpp:45]() |
| **Variable Definition** | APIs for defining stack and global variables | `LIEF::dwarf::editor::Variable` [plugins/binaryninja/dwarf-export/src/VarEngine.cpp:31]() |
| **Compilation Unit** | Represents a source file/unit in DWARF | `LIEF::dwarf::editor::CompilationUnit` [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:32]() |

#### DWARF Editor Integration Flow
This diagram shows the cross-language availability of the Editor API used by the plugins.

```mermaid
graph LR
    subgraph "C++ Core"
        CPP_ED["LIEF::dwarf::Editor"]
        CPP_CU["LIEF::dwarf::editor::CompilationUnit"]
    end

    subgraph "Python Binding"
        PY_ED["lief.dwarf.Editor"]
    end

    subgraph "Rust Binding"
        RS_ED["lief::dwarf::Editor"]
    end

    subgraph "Java (Ghidra) Binding"
        JV_ED["lief.dwarf.Editor"]
    end

    CPP_ED -- "nanobind" --> PY_ED
    CPP_ED -- "cxx/ffi" --> RS_ED
    CPP_ED -- "JNI" --> JV_ED
```
**Sources:** [plugins/binaryninja/dwarf-export/include/binaryninja/dwarf-export/TypeEngine.hpp:21-60](), [plugins/binaryninja/CMakeLists.txt:39-46]()

---

