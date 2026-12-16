<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/quokka · page 2 IDA Plugin (C++) · fetched 2026-11-16 -->

# IDA Plugin (C++)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bindings/python/quokka/version.py](bindings/python/quokka/version.py)
- [ci/build.dockerfile](ci/build.dockerfile)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [proto/CMakeLists.txt](proto/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



The IDA Plugin is the C++ component responsible for extracting binary analysis information from IDA Pro and serializing it into `.quokka` export files. This document covers the plugin's architecture, build system, source organization, and integration with IDA SDK.

For detailed information about specific export subsystems, see: [Function and Chunk Export](#2.2), [Data Type Export](#2.3), [Reference Resolution](#2.4), and [Protocol Buffer Serialization](#2.5). For information about the plugin's internal architecture and lifecycle, see [Plugin Architecture](#2.1).

## Overview

The IDA Plugin operates as a native IDA Pro extension that hooks into the IDA SDK to extract comprehensive binary analysis data. When executed, the plugin systematically traverses IDA's internal database to collect functions, basic blocks, instructions, data types, cross-references, and memory layout information, then serializes this data using Protocol Buffers into a standalone `.quokka` file.

```mermaid
graph TB
    IDA["IDA Pro<br/>7.3 - 9.2"]
    Plugin["quokka_plugin64.so/dll/dylib<br/>(or quokka_plugin.so/dll for IDA < 8.5)"]
    SDK["IDA SDK API<br/>Functions, Types, Cross-refs"]
    
    Export["Export Subsystems"]
    FuncExport["Function Export<br/>src/Function.cpp"]
    BlockExport["Block Export<br/>src/Block.cpp"]
    InstExport["Instruction Export<br/>src/Instruction.cpp"]
    DataExport["Data Export<br/>src/Data.cpp"]
    SegExport["Segment Export<br/>src/Segment.cpp"]
    RefExport["Reference Export<br/>src/Reference.cpp"]
    
    Proto["Protocol Buffers<br/>proto/quokka.proto"]
    Writer["Serialization<br/>src/Writer.cpp"]
    QuokkaFile[".quokka File<br/>Binary Output"]
    
    IDA -->|"loads"| Plugin
    Plugin -->|"calls"| SDK
    Plugin --> Export
    
    Export --> FuncExport
    Export --> BlockExport
    Export --> InstExport
    Export --> DataExport
    Export --> SegExport
    Export --> RefExport
    
    FuncExport --> Writer
    BlockExport --> Writer
    InstExport --> Writer
    DataExport --> Writer
    SegExport --> Writer
    RefExport --> Writer
    
    Writer -->|"uses"| Proto
    Writer -->|"writes"| QuokkaFile
```

**Plugin Execution Flow**

Sources: [CMakeLists.txt:1-199](), [src/CMakeLists.txt:1-87]()

## Build System Integration

The plugin is built using CMake with custom IDA SDK integration modules. The build system handles multiple IDA SDK versions (7.4 through 9.2) and platforms (Windows, Linux, macOS).

### CMake Configuration

The root CMakeLists.txt configures the project with C++17 standard and fetches external dependencies:

| Component | Version | Purpose |
|-----------|---------|---------|
| Abseil C++ | 20250127.0 | String utilities, hash maps |
| Protocol Buffers | v30.2 | Serialization framework |
| IDA SDK | 7.4 - 9.2 | Disassembler API |

```mermaid
graph TB
    Root["CMakeLists.txt<br/>Project Root"]
    
    FetchDeps["Dependency Fetching<br/>FetchContent"]
    Abseil["abseil-cpp<br/>GIT_TAG 20250127.0"]
    Protobuf["protobuf<br/>GIT_TAG v30.2"]
    
    FindIDA["FindIdaSdk.cmake<br/>cmake/FindIdaSdk.cmake"]
    IDASDK["IDA SDK<br/>third_party/ida-sdk"]
    
    ProtoDir["proto/CMakeLists.txt<br/>Protocol Buffer Generation"]
    ProtoDef["quokka.proto<br/>Schema Definition"]
    ProtoLib["quokka_proto<br/>Generated C++ Classes"]
    
    SrcDir["src/CMakeLists.txt<br/>Plugin Compilation"]
    SharedLib["quokka_shared<br/>Static Library"]
    Plugin["quokka_plugin64.so/dll/dylib<br/>Plugin Binary"]
    
    Root --> FetchDeps
    FetchDeps --> Abseil
    FetchDeps --> Protobuf
    
    Root --> FindIDA
    FindIDA --> IDASDK
    
    Root --> ProtoDir
    ProtoDir --> ProtoDef
    ProtoDir --> ProtoLib
    
    Root --> SrcDir
    SrcDir --> SharedLib
    SrcDir --> Plugin
    
    SharedLib -->|"links"| ProtoLib
    SharedLib -->|"links"| Abseil
    SharedLib -->|"links"| Protobuf
    
    Plugin -->|"links"| SharedLib
    Plugin -->|"links"| IDASDK
```

**Build System Dependencies**

The build configuration includes several key options:

- `IDA_VERSION`: Specify IDA SDK version (≥9.2 uses submodule)
- `BUILD_TEST`: Enable C++ unit tests with Google Test
- `NO_DEPRECATED`: Disable deprecated IDA SDK functions
- `ENABLE_SANITIZER`: Enable AddressSanitizer for debugging

Sources: [CMakeLists.txt:1-89](), [CMakeLists.txt:144-186]()

### IDA SDK Integration

The `FindIdaSdk.cmake` module provides custom CMake functions for building IDA plugins across versions and architectures:

| Function | Purpose |
|----------|---------|
| `add_ida_plugin()` | Creates plugin targets for 32/64-bit architectures |
| `add_ida_library()` | Creates static libraries for both architectures |
| `ida_target_link_libraries()` | Links libraries to both plugin variants |
| `ida_target_include_directories()` | Adds include paths to both variants |
| `ida_get_version()` | Extracts IDA SDK version from headers |

```mermaid
graph LR
    FindIDA["FindIdaSdk.cmake"]
    
    Platform{"Platform<br/>Detection"}
    
    Linux["Linux<br/>__LINUX__"]
    LinuxLib32["libida.so<br/>x64_linux_gcc_32"]
    LinuxLib64["libida64.so<br/>x64_linux_gcc_64"]
    
    macOS["macOS<br/>__MAC__"]
    macOSX64["libida64.dylib<br/>x64_mac_clang_64"]
    macOSARM["libida64.dylib<br/>arm64_mac_clang_64"]
    macOSUniversal["libida64_universal.dylib<br/>lipo combined"]
    
    Windows["Windows<br/>__NT__"]
    WinLib32["ida.lib<br/>x64_win_vc_32"]
    WinLib64["ida.lib<br/>x64_win_vc_64"]
    
    FindIDA --> Platform
    Platform --> Linux
    Platform --> macOS
    Platform --> Windows
    
    Linux --> LinuxLib32
    Linux --> LinuxLib64
    
    macOS --> macOSX64
    macOS --> macOSARM
    macOSX64 --> macOSUniversal
    macOSARM --> macOSUniversal
    
    Windows --> WinLib32
    Windows --> WinLib64
```

**IDA SDK Platform Resolution**

The module handles platform-specific library paths and creates universal binaries on macOS by combining x64 and ARM64 libraries using `lipo`.

Sources: [cmake/FindIdaSdk.cmake:1-511]()

### Plugin Compilation

The plugin is compiled in two stages: a shared static library containing core logic, and the plugin entry point that links against it.

**Build Targets:**

1. **quokka_version** - Version information [src/CMakeLists.txt:5-9]()
2. **quokka_shared** - Core export logic (STATIC) [src/CMakeLists.txt:20-47]()
3. **quokka_plugin64** - Plugin entry point (MODULE) [src/CMakeLists.txt:51-72]()
4. **quokka_plugin** - 32-bit variant (IDA < 8.5) [src/CMakeLists.txt:54-56]()

```mermaid
graph TB
    Sources["C++ Source Files"]
    
    Block["Block.cpp<br/>Basic block extraction"]
    Comment["Comment.cpp<br/>Comment handling"]
    Data["Data.cpp<br/>Data item export"]
    FileMetadata["FileMetadata.cpp<br/>Binary metadata"]
    Function["Function.cpp<br/>Function extraction"]
    Imports["Imports.cpp<br/>Import resolution"]
    Instruction["Instruction.cpp<br/>Instruction details"]
    Layout["Layout.cpp<br/>Memory layout"]
    Reference["Reference.cpp<br/>Cross-reference tracking"]
    Segment["Segment.cpp<br/>Segment export"]
    Util["Util.cpp<br/>Utility functions"]
    Writer["Writer.cpp<br/>Protobuf serialization"]
    
    Quokka["Quokka.cpp<br/>Plugin entry point"]
    
    SharedLib["quokka_shared<br/>Static Library"]
    PluginBin["quokka_plugin64.so/dll/dylib<br/>Plugin Binary"]
    
    Sources --> Block
    Sources --> Comment
    Sources --> Data
    Sources --> FileMetadata
    Sources --> Function
    Sources --> Imports
    Sources --> Instruction
    Sources --> Layout
    Sources --> Reference
    Sources --> Segment
    Sources --> Util
    Sources --> Writer
    
    Block --> SharedLib
    Comment --> SharedLib
    Data --> SharedLib
    FileMetadata --> SharedLib
    Function --> SharedLib
    Imports --> SharedLib
    Instruction --> SharedLib
    Layout --> SharedLib
    Reference --> SharedLib
    Segment --> SharedLib
    Util --> SharedLib
    Writer --> SharedLib
    
    Quokka --> PluginBin
    SharedLib --> PluginBin
```

**Source File to Library Mapping**

The `quokka_shared` library is linked with:
- `quokka_version` for version information
- `quokka_proto` for Protocol Buffer messages
- `protobuf::libprotobuf` for serialization
- Abseil libraries (`absl::strings`, `absl::str_format`, `absl::time`, `absl::flat_hash_map`, `absl::hash`)

Sources: [src/CMakeLists.txt:1-87]()

## Source File Organization

The plugin source code is organized by functional responsibility:

| File | Primary Classes/Functions | Purpose |
|------|---------------------------|---------|
| `Quokka.cpp` | `PLUGIN` structure, `plugin_init()`, `plugin_run()`, `plugin_term()` | Plugin entry point and lifecycle management |
| `Function.cpp` | Function extraction, chunk handling, CFG building | Exports function metadata, chunks, and control flow |
| `Block.cpp` | Basic block processing | Extracts basic blocks from control flow graphs |
| `Instruction.cpp` | Instruction decoding, operand extraction | Captures instruction details and operands |
| `Reference.cpp` | `ReferenceHolder` class | Tracks code/data/structure references |
| `Data.cpp` | Data item extraction | Exports data items and string literals |
| `Segment.cpp` | Segment enumeration | Captures memory segments and permissions |
| `Layout.cpp` | Structure/enum export | Exports type information from IDA's type system |
| `FileMetadata.cpp` | Binary metadata extraction | Captures hash, architecture, ISA information |
| `Writer.cpp` | Protocol Buffer serialization | Writes all exported data to `.quokka` file |
| `Util.cpp` | Helper functions | String conversion, address utilities |
| `Comment.cpp` | Comment extraction | Captures user comments and annotations |
| `Imports.cpp` | Import resolution | Tracks imported functions and libraries |

```mermaid
graph TB
    subgraph "Export Orchestration"
        Entry["Quokka.cpp<br/>plugin_run()"]
        MetadataExport["FileMetadata.cpp<br/>ExportMeta()"]
    end
    
    subgraph "Code Export"
        FunctionExport["Function.cpp<br/>ExportFunctions()"]
        BlockExport["Block.cpp<br/>ProcessBlock()"]
        InstructionExport["Instruction.cpp<br/>ExportInstruction()"]
    end
    
    subgraph "Data Export"
        DataExport["Data.cpp<br/>ExportData()"]
        SegmentExport["Segment.cpp<br/>ExportSegments()"]
        LayoutExport["Layout.cpp<br/>ExportStructures()<br/>ExportEnums()"]
    end
    
    subgraph "Cross-Reference System"
        RefHolder["Reference.cpp<br/>ReferenceHolder"]
        CommentExport["Comment.cpp<br/>ExportComments()"]
        ImportExport["Imports.cpp<br/>ExportImports()"]
    end
    
    subgraph "Serialization"
        WriterClass["Writer.cpp<br/>WriteToFile()"]
        ProtoMsg["quokka.proto<br/>Message Schema"]
    end
    
    Entry --> MetadataExport
    Entry --> FunctionExport
    Entry --> DataExport
    Entry --> SegmentExport
    Entry --> LayoutExport
    Entry --> CommentExport
    Entry --> ImportExport
    
    FunctionExport --> BlockExport
    BlockExport --> InstructionExport
    
    FunctionExport --> RefHolder
    DataExport --> RefHolder
    
    MetadataExport --> WriterClass
    FunctionExport --> WriterClass
    BlockExport --> WriterClass
    InstructionExport --> WriterClass
    DataExport --> WriterClass
    SegmentExport --> WriterClass
    LayoutExport --> WriterClass
    RefHolder --> WriterClass
    CommentExport --> WriterClass
    ImportExport --> WriterClass
    
    WriterClass --> ProtoMsg
```

**Export Subsystem Orchestration**

Each C++ source file encapsulates a specific aspect of binary analysis extraction. The `Quokka.cpp` entry point coordinates these subsystems and passes results to `Writer.cpp` for Protocol Buffer serialization.

Sources: [src/CMakeLists.txt:20-32]()

## Protocol Buffer Integration

The plugin uses Protocol Buffers for efficient, cross-language serialization. The schema is defined in `proto/quokka.proto` and compiled to C++ classes during build.

```mermaid
graph LR
    ProtoDef["quokka.proto<br/>Schema Definition"]
    
    ProtoGen["protobuf_generate()<br/>CMake Function"]
    
    CPPClasses["C++ Generated Classes<br/>quokka.pb.h<br/>quokka.pb.cc"]
    PyClasses["Python Generated Classes<br/>quokka_pb2.py"]
    
    QuokkaProto["quokka_proto<br/>CMake Object Library"]
    
    SharedLib["quokka_shared<br/>Links against quokka_proto"]
    
    ProtoDef --> ProtoGen
    ProtoGen -->|"LANGUAGE cpp"| CPPClasses
    ProtoGen -->|"LANGUAGE python"| PyClasses
    
    CPPClasses --> QuokkaProto
    QuokkaProto --> SharedLib
```

**Protocol Buffer Build Process**

The `proto/CMakeLists.txt` generates both C++ and Python bindings from the same schema, ensuring compatibility between the IDA plugin (C++) and analysis library (Python).

Key Protocol Buffer messages:
- `Quokka` - Root message container
- `Meta` - Binary metadata (hash, ISA, architecture)
- `ExporterMeta` - Plugin version and export mode
- `Function`, `Block`, `Instruction` - Code structures
- `Data`, `Structure`, `Segment` - Data structures
- `Reference` - Cross-reference information

Sources: [proto/CMakeLists.txt:1-16]()

## Platform Support and Compatibility

The plugin supports three operating systems with architecture-specific builds:

| Platform | Architectures | IDA Versions | Library Format |
|----------|--------------|--------------|----------------|
| Linux | x64 (32/64-bit) | 7.4 - 9.2 | `.so` |
| macOS | x64, ARM64 | 7.7 - 9.2 | `.dylib` (universal binary) |
| Windows | x64 (32/64-bit) | 7.4 - 9.2 | `.dll` |

**IDA SDK Version Management:**

- **IDA 7.4 - 8.4**: Supports both 32-bit (`quokka_plugin.so/dll/dylib`) and 64-bit (`quokka_plugin64.so/dll/dylib`) address space plugins
- **IDA 8.5+**: Only 64-bit plugins (`quokka_plugin64.so/dll/dylib`) are built

The plugin automatically detects the IDA SDK version at compile time and adjusts compilation flags:

```mermaid
graph TB
    SDKVersion{"IDA SDK Version<br/>ida_get_version()"}
    
    Pre85["< 8.5<br/>Both 32 and 64-bit"]
    Post85["≥ 8.5<br/>Only 64-bit"]
    
    Build32["Build quokka_plugin<br/>add_ida_plugin()"]
    Build64["Build quokka_plugin64<br/>add_ida_plugin(NOEA32)"]
    
    Install["ida_install()<br/>Copy to IDA plugins directory"]
    
    SDKVersion -->|"< 850"| Pre85
    SDKVersion -->|"≥ 850"| Post85
    
    Pre85 --> Build32
    Pre85 --> Build64
    Post85 --> Build64
    
    Build32 --> Install
    Build64 --> Install
```

**Version-Dependent Build Logic**

Platform-specific compiler flags and linker options are configured in [CMakeLists.txt:90-142](). macOS requires special handling for universal binaries and uses `lipo` to combine x64 and ARM64 builds.

Sources: [src/CMakeLists.txt:49-56](), [cmake/FindIdaSdk.cmake:106-282](), [CMakeLists.txt:90-142]()

## Installation

The plugin is installed to IDA's plugins directory using CMake install rules. Multiple installation destinations are supported:

1. **User plugins directory**: `$HOME/.idapro/plugins` [src/CMakeLists.txt:74-75]()
2. **IDA installation directory**: `${IDA_ROOT_DIR}/plugins` (if `IDA_ROOT_DIR` is set) [src/CMakeLists.txt:78-82]()
3. **Build output directory**: `quokka-install/` for packaging [src/CMakeLists.txt:84-87]()

The plugin binaries are named according to IDA's naming convention:
- `quokka_plugin.so/dll/dylib` - 32-bit address space (IDA < 8.5)
- `quokka_plugin64.so/dll/dylib` - 64-bit address space (all versions)

Once installed, the plugin appears in IDA's plugin menu and can be invoked via `Edit > Plugins > Quokka` or the `Ctrl+Shift+Q` hotkey (configured in the plugin source).

Sources: [src/CMakeLists.txt:74-87]()

---

