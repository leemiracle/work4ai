<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rizin · page 3 Binary Analysis · fetched 2026-11-16 -->

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/bfile.c](librz/bin/bfile.c)
- [librz/bin/bin.c](librz/bin/bin.c)
- [librz/bin/bobj.c](librz/bin/bobj.c)
- [librz/bin/bobj_process.c](librz/bin/bobj_process.c)
- [librz/bin/format/elf/elf.c](librz/bin/format/elf/elf.c)
- [librz/bin/format/elf/elf.h](librz/bin/format/elf/elf.h)
- [librz/bin/format/elf/elf_dynamic.c](librz/bin/format/elf/elf_dynamic.c)
- [librz/bin/format/elf/elf_info.c](librz/bin/format/elf/elf_info.c)
- [librz/bin/format/elf/elf_misc.c](librz/bin/format/elf/elf_misc.c)
- [librz/bin/format/elf/elf_notes.c](librz/bin/format/elf/elf_notes.c)
- [librz/bin/format/elf/elf_relocs.c](librz/bin/format/elf/elf_relocs.c)
- [librz/bin/format/elf/elf_sections.c](librz/bin/format/elf/elf_sections.c)
- [librz/bin/format/elf/elf_segments.c](librz/bin/format/elf/elf_segments.c)
- [librz/bin/format/elf/elf_strtab.c](librz/bin/format/elf/elf_strtab.c)
- [librz/bin/format/elf/elf_symbols.c](librz/bin/format/elf/elf_symbols.c)
- [librz/bin/i/private.h](librz/bin/i/private.h)
- [librz/bin/meson.build](librz/bin/meson.build)
- [librz/bin/p/bin_elf.inc](librz/bin/p/bin_elf.inc)
- [librz/core/cbin.c](librz/core/cbin.c)
- [librz/core/cfile.c](librz/core/cfile.c)
- [librz/core/cmd/cmd_open.c](librz/core/cmd/cmd_open.c)
- [librz/core/cmd_descs/cmd_open.yaml](librz/core/cmd_descs/cmd_open.yaml)
- [librz/include/rz_bin.h](librz/include/rz_bin.h)
- [librz/main/rz-bin.c](librz/main/rz-bin.c)
- [test/db/cmd/cmd_i](test/db/cmd/cmd_i)
- [test/db/formats/elf/elf-relarm](test/db/formats/elf/elf-relarm)
- [test/db/formats/elf/elf-relro](test/db/formats/elf/elf-relro)
- [test/db/formats/elf/reloc](test/db/formats/elf/reloc)
- [test/db/tools/rz_bin](test/db/tools/rz_bin)

</details>



## Purpose and Scope

This document provides an overview of Rizin's binary analysis capabilities, which allow the tool to understand, parse, and extract meaningful information from a variety of binary file formats. Binary analysis serves as the foundation for most other features in Rizin, as it provides the necessary context about the target binary including its architecture, symbols, sections, imports, and more.

For information about specific code analysis algorithms, see [Code Analysis](#3.2).

## Architecture of Binary Analysis

The binary analysis subsystem in Rizin is built around several key components that work together to load, parse, and make sense of binary files in various formats.

```mermaid
graph TD
    subgraph "Binary Analysis Components"
        RzBin["RzBin"] --> RzBinPlugin["RzBinPlugin\n(Format Handlers)"]
        RzBin --> RzBinFile["RzBinFile\n(File Container)"]
        RzBin --> RzBinXtrPlugin["RzBinXtrPlugin\n(Extractors)"]
        RzBinFile --> RzBinObject["RzBinObject\n(Parsed Binary)"]
        RzBinObject --> BinaryInfo["Binary Info\n(Arch, OS, etc.)"]
        RzBinObject --> Maps["Maps"]
        RzBinObject --> Sections["Sections"]
        RzBinObject --> Symbols["Symbols"]
        RzBinObject --> Imports["Imports"]
        RzBinObject --> Exports["Exports"] 
        RzBinObject --> Relocs["Relocations"]
        RzBinObject --> Strings["Strings"]
        RzBinObject --> Classes["Classes"]
        RzBinObject --> Resources["Resources"]
        RzBinObject --> Entries["Entry Points"]
        RzBinPlugin --> ELF["ELF Plugin"]
        RzBinPlugin --> PE["PE Plugin"]
        RzBinPlugin --> MachO["Mach-O Plugin"]
        RzBinPlugin --> Others["..."]
    end
```

Sources: [librz/include/rz_bin.h:295-333](), [librz/include/rz_bin.h:368-405](), [librz/bin/bin.c:368-405]()

### Key Components

1. **RzBin**: The main container for binary analysis, managing plugins and providing the API for binary information access.

2. **RzBinFile**: Represents a loaded binary file, maintaining the file descriptor, buffer, and other file-specific information.

3. **RzBinObject**: Contains the parsed binary data and extracted information including sections, symbols, imports, etc.

4. **RzBinPlugin**: Interface implemented by format-specific plugins (ELF, PE, Mach-O, etc.) that handle the parsing of different binary formats.

5. **RzBinXtrPlugin**: Interface for plugins that can extract files from archives or compound formats (like fatmach0).

## Binary Loading Process

When Rizin loads a binary file, it goes through several steps to identify the format, parse the file, and extract useful information.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Core as "RzCore"
    participant Bin as "RzBin"
    participant IO as "RzIO"
    participant Plugin as "RzBinPlugin"
    
    User->>Core: rz_core_file_open_load()
    Core->>IO: Open file
    IO-->>Core: File descriptor
    Core->>Bin: rz_core_bin_load()
    Bin->>Bin: rz_bin_open()
    Bin->>IO: Read file content
    IO-->>Bin: File content
    Bin->>Bin: Detect format
    alt Format detected
        Bin->>Plugin: load_buffer()
        Plugin->>Plugin: Parse binary
        Plugin-->>Bin: Parsed information
    else Format not detected
        Bin->>Bin: Use "any" plugin
    end
    Bin->>Bin: Create RzBinObject
    Bin->>Core: Apply binary info
    Core->>Core: rz_core_bin_apply_all_info()
    Core-->>User: Binary loaded
```

Sources: [librz/core/cfile.c:192-226](), [librz/bin/bin.c:221-234](), [librz/bin/bin.c:258-303]()

### Binary Loading Steps

1. **File Opening**: The file is opened using `rz_core_file_open_load()`, which creates an `RzCoreFile` and prepares for loading.

2. **Format Detection**: Rizin tries to detect the file format by examining its content through various `check_buffer()` methods from available plugins.

3. **Plugin Selection**: Based on the detected format, the appropriate `RzBinPlugin` is selected to handle the parsing.

4. **Information Extraction**: The plugin extracts information from the binary, including architecture, OS, sections, symbols, etc.

5. **Information Application**: The extracted information is applied to the analysis context through functions like `rz_core_bin_apply_all_info()`.

## Binary Information Extraction

Rizin extracts a wide variety of information from binary files, which is then used for analysis, debugging, and visualization.

```mermaid
graph TD
    subgraph "Binary Information Types"
        RzBinObject["RzBinObject"] --- BinaryInfo["RzBinInfo\n(Basic Information)"]
        RzBinObject --- Sections["RzBinSection\n(Code/Data Segments)"]
        RzBinObject --- Symbols["RzBinSymbol\n(Functions/Variables)"]
        RzBinObject --- Imports["RzBinImport\n(External Functions)"]
        RzBinObject --- Exports["Exports"]
        RzBinObject --- Relocs["RzBinReloc\n(Address Relocations)"]
        RzBinObject --- Strings["RzBinString\n(String Constants)"]
        RzBinObject --- Classes["RzBinClass\n(OOP Classes)"]
        RzBinObject --- EntryPoints["RzBinAddr\n(Entry Points)"]
        RzBinObject --- Libraries["Libraries"]
        RzBinObject --- Resources["Resources"]
        RzBinObject --- DwarfInfo["Debug Information"]
    end
    
    subgraph "Information Details"
        BinaryInfo --> Architecture["Architecture"]
        BinaryInfo --> OperatingSystem["Operating System"]
        BinaryInfo --> Bits["Bits (32/64)"]
        BinaryInfo --> Endianness["Endianness"]
        BinaryInfo --> BaseAddress["Base Address"]
        BinaryInfo --> CompilerInfo["Compiler"]
        
        Sections --> SectionName["Name"]
        Sections --> SectionVirtualAddress["Virtual Address"]
        Sections --> SectionPhysicalAddress["Physical Address"]
        Sections --> SectionSize["Size"]
        Sections --> SectionPermissions["Permissions (rwx)"]
        
        Symbols --> SymbolName["Name"]
        Symbols --> SymbolAddress["Address"]
        Symbols --> SymbolType["Type (Function/Object)"]
        Symbols --> SymbolBinding["Binding (Local/Global)"]
        Symbols --> SymbolSize["Size"]
    end
```

Sources: [librz/include/rz_bin.h:245-282](), [librz/include/rz_bin.h:650-679](), [librz/include/rz_bin.h:580-615]()

### Types of Binary Information

1. **Basic Information (RzBinInfo)**: General information about the binary, including architecture, OS, bits, endianness, base address, etc.

2. **Sections (RzBinSection)**: Information about code and data sections in the binary, including address, size, and permissions.

3. **Symbols (RzBinSymbol)**: Function and variable symbols, including name, address, type, and size.

4. **Imports (RzBinImport)**: External functions and libraries imported by the binary.

5. **Relocations (RzBinReloc)**: Address relocations for position-independent code or dynamic linking.

6. **Strings (RzBinString)**: String constants found in the binary.

7. **Classes (RzBinClass)**: Object-oriented classes found in the binary (for languages like C++, Java, etc.).

8. **Entry Points (RzBinAddr)**: Entry points in the binary, including main, init, and fini.

9. **Debug Information**: DWARF or other debug information if available.

## Plugin System

Rizin's binary analysis system is highly extensible through a plugin architecture that allows support for many different binary formats.

```mermaid
graph TD
    subgraph "Binary Plugin System"
        RzBin["RzBin"] --> PluginRegistry["Plugin Registry\n(HtSP *plugins)"]
        PluginRegistry --> PluginInterfaces["Plugin Interfaces"]
        PluginInterfaces --> BinPlugin["RzBinPlugin\n(Binary Formats)"]
        PluginInterfaces --> XtrPlugin["RzBinXtrPlugin\n(Extractors)"]
        
        BinPlugin --> FormatPlugins["Format Plugins"]
        FormatPlugins --> ELF["ELF Plugin"]
        FormatPlugins --> PE["PE Plugin"]
        FormatPlugins --> MachO["Mach-O Plugin"]
        FormatPlugins --> Java["Java Plugin"]
        FormatPlugins --> COFF["COFF Plugin"]
        FormatPlugins --> Dex["DEX Plugin"]
        FormatPlugins --> Wasm["WebAssembly Plugin"]
        FormatPlugins --> Others["...Other Formats"]
        
        XtrPlugin --> ExtractorPlugins["Extractor Plugins"]
        ExtractorPlugins --> FatMachO["Fat Mach-O Extractor"]
        ExtractorPlugins --> OtherExtractors["Other Extractors"]
        
        RzBin --> PluginLifecycle["Plugin Lifecycle"]
        PluginLifecycle --> Registration["Registration\nrz_bin_plugin_add()"]
        PluginLifecycle --> Selection["Selection\nrz_bin_get_binplugin_by_buffer()"]
        PluginLifecycle --> Usage["Usage\nplugin->load_buffer()"]
        PluginLifecycle --> Cleanup["Cleanup\nplugin->destroy()"]
    end
```

Sources: [librz/bin/bin.c:418-471](), [librz/bin/meson.build:1-55](), [librz/include/rz_bin.h:469-518]()

### Plugin Architecture

1. **Plugin Registration**: Plugins are registered with `rz_bin_plugin_add()` during initialization.

2. **Plugin Selection**: When a binary is loaded, Rizin selects the appropriate plugin based on file format detection.

3. **Plugin Interface**: Each plugin implements a standard interface (`RzBinPlugin`) with methods for extracting information from its supported format.

4. **Plugin Methods**: Key methods include:
   - `check_buffer()`: Check if a buffer contains data in the supported format
   - `load_buffer()`: Load and parse a buffer containing binary data
   - `symbols()`, `sections()`, `imports()`, etc.: Extract specific information from the binary

### Supported Formats

Rizin supports a wide range of binary formats through its plugin system, including:

| Format | Description | Plugin |
|--------|-------------|--------|
| ELF | Executable and Linkable Format (Linux/Unix) | bin_elf.c |
| PE | Portable Executable (Windows) | bin_pe.c |
| Mach-O | Mach Object (macOS/iOS) | bin_mach0.c |
| Java Class | Java Bytecode | bin_java.c |
| DEX | Dalvik Executable (Android) | bin_dex.c |
| WebAssembly | WebAssembly Binary Format | bin_wasm.c |
| COFF | Common Object File Format | bin_coff.c |
| TE | Terse Executable (UEFI) | bin_te.c |
| NE | New Executable (16-bit Windows) | bin_ne.c |
| MZ | DOS MZ executable | bin_mz.c |

Sources: [librz/bin/meson.build:1-55]()

## Binary Information Application

Once the binary information is extracted, it's applied to the analysis to provide context for disassembly, debugging, and other operations.

```mermaid
graph TD
    subgraph "Binary Information Application"
        RzCore["RzCore"] --> BinApply["rz_core_bin_apply_all_info()"]
        BinApply --> ApplyConfig["rz_core_bin_apply_config()\n(Architecture, OS, etc.)"]
        BinApply --> ApplyMain["rz_core_bin_apply_main()\n(Entry point)"]
        BinApply --> ApplyDwarf["rz_core_bin_apply_dwarf()\n(Debug info)"]
        BinApply --> ApplyEntries["rz_core_bin_apply_entry()\n(Entries)"]
        BinApply --> ApplyMaps["rz_core_bin_apply_maps()\n(Memory maps)"]
        BinApply --> ApplySections["rz_core_bin_apply_sections()\n(Sections)"]
        BinApply --> ApplyRelocs["rz_core_bin_apply_relocs()\n(Relocations)"]
        BinApply --> ApplyImports["rz_core_bin_apply_imports()\n(Imports)"]
        BinApply --> ApplySymbols["rz_core_bin_apply_symbols()\n(Symbols)"]
        BinApply --> ApplyClasses["rz_core_bin_apply_classes()\n(Classes)"]
        BinApply --> ApplyStrings["rz_core_bin_apply_strings()\n(Strings)"]
        BinApply --> ApplyResources["rz_core_bin_apply_resources()\n(Resources)"]
    end

    subgraph "Analysis Impact"
        ApplyConfig --> SetArch["Set architecture"]
        ApplyConfig --> SetBits["Set bits"]
        ApplyConfig --> SetOS["Set OS"]
        ApplyConfig --> SetEndian["Set endianness"]
        
        ApplySections --> CreateFlags["Create section flags"]
        ApplySections --> SetMetadata["Set section metadata"]
        
        ApplySymbols --> CreateFunctionFlags["Create function flags"]
        ApplySymbols --> AddToAnalysis["Add to analysis"]
        
        ApplyImports --> CreateXrefs["Create cross-references"]
        
        ApplyStrings --> CreateStringFlags["Create string flags"]
        ApplyStrings --> SetStringMetadata["Set string metadata"]
    end
```

Sources: [librz/core/cbin.c:241-318](), [librz/core/cbin.c:511-554](), [librz/core/cbin.c:618-633]()

### Information Application Process

1. **Configuration Application**: Basic information like architecture, bits, and OS is applied to configure the analysis environment.

2. **Section Application**: Sections are mapped into memory and flags are created to mark their boundaries.

3. **Symbol Application**: Symbols are converted to flags and added to the analysis database as functions, variables, etc.

4. **Relocation Application**: Relocations are applied to adjust addresses in position-independent code.

5. **String Application**: Strings are identified and flagged for easy reference.

6. **Entry Point Application**: Entry points are identified and marked, including main, init, and fini functions.

### Integration with Analysis

The binary information feeds directly into the analysis subsystem, providing critical context:

1. **Architecture**: Determines which disassembly plugin to use
2. **Sections**: Defines code and data boundaries
3. **Symbols**: Provides function names and boundaries
4. **Imports**: Shows external dependencies
5. **Relocations**: Adjusts addresses for position-independent code
6. **Strings**: Enhances function analysis with string references

## Command Interface

Rizin provides several commands to interact with the binary analysis system and extract information.

```mermaid
graph LR
    subgraph "Binary Analysis Commands"
        iGroup["i Commands\n(Info)"] --> iBase["i\n(Basic Info)"]
        iGroup --> iE["ie\n(Entry Points)"]
        iGroup --> iI["iI\n(Binary Info)"]
        iGroup --> iS["iS\n(Sections)"]
        iGroup --> is["is\n(Symbols)"]
        iGroup --> ii["ii\n(Imports)"]
        iGroup --> iE["iE\n(Exports)"]
        iGroup --> ir["ir\n(Relocations)"]
        iGroup --> iz["iz\n(Strings)"]
        iGroup --> ic["ic\n(Classes)"]
        iGroup --> iM["iM\n(Main Address)"]
        iGroup --> iL["iL\n(Libraries)"]
        
        oGroup["o Commands\n(Open)"] --> o["o\n(Open File)"]
        oGroup --> ob["ob\n(List Open Files)"]
        oGroup --> oL["oL\n(List Supported Formats)"]
        oGroup --> om["om\n(Memory Maps)"]
    end
```

Sources: [test/db/cmd/cmd_i]()

### Key Commands

| Command | Description | Examples |
|---------|-------------|----------|
| `i` | Show basic information about the loaded binary | `i` |
| `iI` | Show detailed binary information | `iI` |
| `iS` | List sections in the binary | `iS`, `iSj` (JSON format) |
| `is` | List symbols in the binary | `is`, `isj` (JSON format) |
| `ii` | List imports in the binary | `ii`, `iij` (JSON format) |
| `ir` | List relocations in the binary | `ir`, `irj` (JSON format) |
| `iz` | List strings in the binary | `iz`, `izj` (JSON format) |
| `ic` | List classes in the binary (if applicable) | `ic`, `icj` (JSON format) |
| `ie` | List entry points in the binary | `ie`, `iej` (JSON format) |
| `iL` | List libraries in the binary | `iL`, `iLj` (JSON format) |
| `o` | Open a binary file | `o /path/to/binary` |
| `oL` | List supported file formats | `oL` |

## Binary Formats Support

Rizin supports a wide range of binary formats through its plugin system. Each format has a dedicated plugin that implements the `RzBinPlugin` interface.

```mermaid
graph TD
    subgraph "Binary Format Categories"
        Formats["Supported Formats"] --> ExecutableFormats["Executable Formats"]
        Formats --> LibraryFormats["Library Formats"]
        Formats --> ObjectFormats["Object File Formats"]
        Formats --> ArchiveFormats["Archive Formats"]
        Formats --> BytecodeFormats["Bytecode Formats"]
        Formats --> OtherFormats["Other Formats"]
        
        ExecutableFormats --> ELF["ELF\n(Linux/Unix)"]
        ExecutableFormats --> PE["PE\n(Windows)"]
        ExecutableFormats --> MachO["Mach-O\n(macOS/iOS)"]
        ExecutableFormats --> COFF["COFF"]
        ExecutableFormats --> MZ["MZ\n(DOS)"]
        ExecutableFormats --> NE["NE\n(16-bit Windows)"]
        
        LibraryFormats --> DLL["DLL\n(Windows)"]
        LibraryFormats --> SO["SO\n(Linux/Unix)"]
        LibraryFormats --> DYLIB["DYLIB\n(macOS)"]
        
        ObjectFormats --> ELFObject["ELF Object"]
        ObjectFormats --> COFF_OBJ["COFF Object"]
        ObjectFormats --> MachOObject["Mach-O Object"]
        
        BytecodeFormats --> Java["Java Class"]
        BytecodeFormats --> Dex["DEX\n(Android)"]
        BytecodeFormats --> Wasm["WebAssembly"]
        BytecodeFormats --> PYC["Python Bytecode"]
        BytecodeFormats --> LUAC["Lua Bytecode"]
    end
```

Sources: [librz/bin/meson.build:1-55]()

## Binary Analysis Process Flow

The following diagram illustrates the overall process flow of binary analysis in Rizin, from opening a file to applying the extracted information.

```mermaid
flowchart TD
    Start["Start"] --> OpenFile["Open File with RzIO"]
    OpenFile --> CreateBinFile["Create RzBinFile"]
    CreateBinFile --> DetectFormat["Detect Binary Format"]
    DetectFormat --> SelectPlugin["Select RzBinPlugin"]
    SelectPlugin --> LoadBinary["Load Binary with Plugin"]
    LoadBinary --> CreateBinObject["Create RzBinObject"]
    CreateBinObject --> ExtractInfo["Extract Binary Information"]
    
    subgraph "Information Extraction"
        ExtractInfo --> GetBasicInfo["Get Basic Info\n(Arch, OS, Bits)"]
        ExtractInfo --> GetSections["Get Sections"]
        ExtractInfo --> GetSymbols["Get Symbols"]
        ExtractInfo --> GetImports["Get Imports"]
        ExtractInfo --> GetRelocs["Get Relocations"]
        ExtractInfo --> GetStrings["Get Strings"]
        ExtractInfo --> GetEntries["Get Entry Points"]
        ExtractInfo --> GetClasses["Get Classes"]
    end
    
    ExtractInfo --> ApplyInfo["Apply Information to Analysis"]
    
    subgraph "Information Application"
        ApplyInfo --> SetArchBits["Set Architecture and Bits"]
        ApplyInfo --> MapSections["Map Sections to Memory"]
        ApplyInfo --> CreateFlags["Create Flags for Symbols"]
        ApplyInfo --> CreateXrefs["Create Cross-References"]
        ApplyInfo --> ApplyRelocs["Apply Relocations"]
        ApplyInfo --> FlagStrings["Flag Strings"]
    end
    
    ApplyInfo --> ReadyForAnalysis["Ready for Analysis"]
    ReadyForAnalysis --> End["End"]
```

Sources: [librz/core/cfile.c:192-226](), [librz/bin/bin.c:221-234](), [librz/core/cbin.c:241-318]()

## Conclusion

The binary analysis system in Rizin forms the foundation for reverse engineering and analysis operations. By extracting detailed information from binary files of various formats, it provides the necessary context for disassembly, debugging, and other analysis tasks. The plugin-based architecture allows for extensibility and support for a wide range of binary formats, making Rizin a versatile tool for reverse engineering.

---

