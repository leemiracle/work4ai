# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the Ghidra Ninja scripts repository, a collection of specialized reverse engineering utilities that extend Ghidra's analysis capabilities. The repository contains Python scripts that integrate external tools with Ghidra to perform automated binary analysis, pattern detection, symbol recovery, and data export operations.

For installation and configuration details, see [Installation and Setup](#2). For detailed documentation of individual scripts, see [Core Scripts](#3).

## System Architecture

The Ghidra Ninja scripts operate as a modular extension system within Ghidra's scripting framework. Each script addresses specific analysis domains while sharing common integration patterns with the Ghidra API.

### Core System Components

```mermaid
graph TB
    subgraph "Ghidra Environment"
        GSM["Ghidra Script Manager"]
        GN["Ghidra Ninja Category"]
        GPA["Ghidra Program API"]
        GDB["currentProgram"]
    end
    
    subgraph "Script Collection"
        BW["binwalk.py"]
        YR["yara.py"]
        YS["YaraSearch.py"]
        SD["swift_demangler.py"]
        GR["golang_renamer.py"]
        EGR["export_gameboy_rom.py"]
    end
    
    subgraph "External Dependencies"
        BINWALK_CLI["binwalk command"]
        YARA_CLI["yara command"]
        SWIFT_CLI["swift command"]
    end
    
    subgraph "Supporting Files"
        GNH["ghidra_ninja_helpers.py"]
        YCR["yara-crypto.yar"]
    end
    
    GSM --> GN
    GN --> BW
    GN --> YR
    GN --> YS
    GN --> SD
    GN --> GR
    GN --> EGR
    
    BW --> BINWALK_CLI
    YR --> YARA_CLI
    YS --> YARA_CLI
    SD --> SWIFT_CLI
    
    YR --> GNH
    YS --> GNH
    YR --> YCR
    
    BW --> GPA
    YR --> GPA
    YS --> GPA
    SD --> GPA
    GR --> GPA
    EGR --> GPA
    
    GPA --> GDB
```

**Ghidra Ninja System Architecture**

The architecture demonstrates a hybrid approach where scripts leverage both Ghidra's internal APIs and external specialized tools. The `currentProgram` object serves as the primary interface for accessing loaded binary data, while external tools provide domain-specific analysis capabilities.

Sources: [README.md:1-38]()

### Functional Categories

The scripts are organized into three primary functional categories based on their analysis objectives:

```mermaid
graph TD
    subgraph "Pattern Detection"
        BW["binwalk.py<br/>Embedded File Detection"]
        YR["yara.py<br/>Crypto Pattern Matching"]
        YS["YaraSearch.py<br/>Custom Pattern Search"]
    end
    
    subgraph "Symbol Recovery"
        SD["swift_demangler.py<br/>Swift Symbol Demangling"]
        GR["golang_renamer.py<br/>Go Function Recovery"]
    end
    
    subgraph "Data Export"
        EGR["export_gameboy_rom.py<br/>ROM Export"]
    end
    
    subgraph "Ghidra Integration Points"
        BM["createBookmark()"]
        CM["setComment()"]
        RN["setName()"]
        DT["createData()"]
    end
    
    BW --> BM
    YR --> BM
    YS --> BM
    SD --> CM
    SD --> RN
    GR --> RN
    EGR --> DT
```

**Script Functional Categories and Ghidra Integration**

Each category employs specific Ghidra API methods to annotate analysis results within the program database. Pattern detection scripts primarily use `createBookmark()`, symbol recovery scripts use `setName()` and `setComment()`, while data export scripts interact with `createData()`.

Sources: [README.md:8-38]()

## External Tool Integration

The scripts implement a consistent pattern for integrating external command-line tools with Ghidra's analysis workflow:

| Script | External Tool | Integration Method | Output Processing |
|--------|---------------|-------------------|------------------|
| `binwalk.py` | `binwalk` | Command execution via `$PATH` | Parse results to create bookmarks |
| `yara.py` | `yara` | Command execution with rule file | Match results to program addresses |
| `YaraSearch.py` | `yara` | Command execution with custom rules | Interactive search interface |
| `swift_demangler.py` | `swift` | Demangle command invocation | Function name replacement |

### External Tool Dependencies

```mermaid
graph LR
    subgraph "System PATH Requirements"
        PATH["System PATH"]
        BINWALK_TOOL["binwalk executable"]
        YARA_TOOL["yara executable"]
        SWIFT_TOOL["swift executable"]
    end
    
    subgraph "Script Execution"
        BW_SCRIPT["binwalk.py"]
        YR_SCRIPT["yara.py"]
        YS_SCRIPT["YaraSearch.py"]
        SD_SCRIPT["swift_demangler.py"]
    end
    
    subgraph "Analysis Results"
        BOOKMARKS["Program Bookmarks"]
        COMMENTS["Function Comments"]
        NAMES["Function Names"]
    end
    
    PATH --> BINWALK_TOOL
    PATH --> YARA_TOOL
    PATH --> SWIFT_TOOL
    
    BW_SCRIPT --> BINWALK_TOOL
    YR_SCRIPT --> YARA_TOOL
    YS_SCRIPT --> YARA_TOOL
    SD_SCRIPT --> SWIFT_TOOL
    
    BW_SCRIPT --> BOOKMARKS
    YR_SCRIPT --> BOOKMARKS
    YS_SCRIPT --> BOOKMARKS
    SD_SCRIPT --> COMMENTS
    SD_SCRIPT --> NAMES
```

**External Tool Integration Pattern**

The integration pattern requires external tools to be available in the system `$PATH`. Scripts execute these tools as subprocesses and parse their output to create appropriate annotations in the Ghidra program database.

Sources: [README.md:10-22](), [README.md:30-30]()

## Repository Structure

The repository follows a flat structure with scripts and supporting files organized for direct integration with Ghidra's script manager:

| Component Type | Files | Purpose |
|----------------|-------|---------|
| Core Scripts | `binwalk.py`, `yara.py`, `YaraSearch.py`, `swift_demangler.py`, `golang_renamer.py`, `export_gameboy_rom.py` | Primary analysis functionality |
| Helper Modules | `ghidra_ninja_helpers.py` | Shared utility functions |
| Rule Files | `yara-crypto.yar` | Cryptographic pattern definitions |
| Documentation | `README.md` | Installation and usage instructions |
| Project Files | `LICENSE`, `.gitignore` | Project metadata and configuration |

The scripts appear in Ghidra's Script Manager under the "Ghidra Ninja" category when the repository is added as a script directory.

Sources: [README.md:6-6]()

## Analysis Workflow Integration

The scripts integrate with Ghidra's analysis workflow by operating on the `currentProgram` object and enhancing the program database with automated annotations. This approach allows analysts to:

1. Load a binary into Ghidra
2. Run appropriate Ghidra Ninja scripts based on the binary type
3. Review automatically generated bookmarks, comments, and renamed functions
4. Continue manual analysis with enhanced context

The scripts complement Ghidra's built-in analysis capabilities by providing specialized detection and recovery techniques for specific binary types and patterns.

Sources: [README.md:1-38]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document covers the installation and configuration of the Ghidra Ninja scripts collection, including setup of external tool dependencies and integration with Ghidra's Script Manager. For information about specific script functionality, see [Core Scripts](#3). For development environment setup, see [Development Environment](#5.1).

## Prerequisites and System Requirements

Before installing Ghidra Ninja scripts, ensure you have the following components available:

| Component | Purpose | Required By |
|-----------|---------|-------------|
| Ghidra Software Reverse Engineering Suite | Host platform for script execution | All scripts |
| System PATH access | External tool execution | Scripts requiring CLI tools |
| Write permissions | Script directory configuration | Installation process |

**Installation Workflow**

```mermaid
flowchart TD
    START["Start Installation"] --> CLONE["Clone Repository"]
    CLONE --> GHIDRA_CONFIG["Configure Ghidra Script Manager"]
    GHIDRA_CONFIG --> ADD_PATH["Add Repository Path to Script Directories"]
    ADD_PATH --> VERIFY_CATEGORY["Verify 'Ghidra Ninja' Category Appears"]
    VERIFY_CATEGORY --> INSTALL_DEPS["Install External Tool Dependencies"]
    INSTALL_DEPS --> VERIFY_TOOLS["Verify Tools in System PATH"]
    VERIFY_TOOLS --> COMPLETE["Installation Complete"]
    
    INSTALL_DEPS --> BINWALK_INSTALL["Install binwalk"]
    INSTALL_DEPS --> YARA_INSTALL["Install yara"]
    INSTALL_DEPS --> SWIFT_INSTALL["Install swift toolchain"]
    
    BINWALK_INSTALL --> VERIFY_TOOLS
    YARA_INSTALL --> VERIFY_TOOLS
    SWIFT_INSTALL --> VERIFY_TOOLS
```

Sources: [README.md:4-6]()

## Ghidra Script Manager Configuration

The Ghidra Ninja scripts integrate with Ghidra's built-in Script Manager through directory registration. This process makes the scripts available in Ghidra's user interface under a dedicated category.

### Adding Script Directory

1. Open Ghidra Script Manager
2. Click the "Script Directories" icon in the toolbar
3. Add the checked out repository path to the script directories list
4. Scripts will appear in the "Ghidra Ninja" category

**Script Manager Integration**

```mermaid
flowchart LR
    REPO["Repository Path"] --> SCRIPT_MGR["Ghidra Script Manager"]
    SCRIPT_MGR --> SCRIPT_DIRS["Script Directories Configuration"]
    SCRIPT_DIRS --> GHIDRA_NINJA["Ghidra Ninja Category"]
    
    GHIDRA_NINJA --> BINWALK_PY["binwalk.py"]
    GHIDRA_NINJA --> YARA_PY["yara.py"]
    GHIDRA_NINJA --> SWIFT_DEMANGLER_PY["swift_demangler.py"]
    GHIDRA_NINJA --> GOLANG_RENAMER_PY["golang_renamer.py"]
    GHIDRA_NINJA --> EXPORT_GAMEBOY_ROM_PY["export_gameboy_rom.py"]
    GHIDRA_NINJA --> YARASEARCH_PY["YaraSearch.py"]
```

Sources: [README.md:4-6]()

## External Tool Dependencies

Several scripts require external command-line tools to be available in the system PATH. These dependencies enable integration with specialized analysis tools that complement Ghidra's capabilities.

### Required External Tools

| Tool | Script Dependencies | Installation Requirement |
|------|-------------------|-------------------------|
| `binwalk` | `binwalk.py` | Must be in `$PATH` |
| `yara` | `yara.py`, `YaraSearch.py` | Must be in `$PATH` |
| `swift` | `swift_demangler.py` | Must be in `$PATH` |

### Tool-Specific Requirements

**binwalk Integration**
- Required for firmware analysis functionality
- Used by `binwalk.py` for embedded file detection
- Results integrated as Ghidra bookmarks

**YARA Integration**  
- Required for cryptographic pattern detection
- Used by `yara.py` with bundled `yara-crypto.yar` rules
- Used by `YaraSearch.py` for custom pattern searches

**Swift Toolchain Integration**
- Required for Swift symbol demangling
- Used by `swift_demangler.py` for function name recovery
- Integrates demangled names as function comments and names

**External Tool Dependency Tree**

```mermaid
graph TD
    SYSTEM_PATH["System PATH Environment"] --> BINWALK_CMD["binwalk command"]
    SYSTEM_PATH --> YARA_CMD["yara command"] 
    SYSTEM_PATH --> SWIFT_CMD["swift command"]
    
    BINWALK_CMD --> BINWALK_PY["binwalk.py"]
    YARA_CMD --> YARA_PY["yara.py"]
    YARA_CMD --> YARASEARCH_PY["YaraSearch.py"]
    SWIFT_CMD --> SWIFT_DEMANGLER_PY["swift_demangler.py"]
    
    YARA_CRYPTO_YAR["yara-crypto.yar"] --> YARA_PY
    GHIDRA_NINJA_HELPERS["ghidra_ninja_helpers.py"] --> YARASEARCH_PY
    
    BINWALK_PY --> GHIDRA_BOOKMARKS["Ghidra Bookmarks"]
    YARA_PY --> GHIDRA_BOOKMARKS
    YARASEARCH_PY --> GHIDRA_BOOKMARKS
    SWIFT_DEMANGLER_PY --> GHIDRA_FUNCTIONS["Ghidra Function Names"]
    SWIFT_DEMANGLER_PY --> GHIDRA_COMMENTS["Ghidra Comments"]
```

Sources: [README.md:10](), [README.md:22](), [README.md:30]()

## Installation Verification

After completing the installation and dependency setup, verify the installation by checking the following:

### Script Availability Verification

1. Open Ghidra Script Manager
2. Confirm "Ghidra Ninja" category is visible
3. Verify expected scripts are listed in the category

### External Tool Verification

Test external tool availability by running these commands in your system terminal:

```bash
# Test binwalk availability
binwalk --help

# Test yara availability  
yara --help

# Test swift availability (if using swift_demangler.py)
swift --help
```

### Functional Testing

Run a simple test with one of the scripts:
1. Load a binary file in Ghidra
2. Execute `yara.py` from the Ghidra Ninja category
3. Verify the script executes without PATH-related errors
4. Check for expected output (bookmarks or comments depending on the script)

Sources: [README.md:4-6](), [README.md:10](), [README.md:22](), [README.md:30]()

---

# Page: Core Scripts

# Core Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section documents the primary analysis scripts that comprise the Ghidra Ninja toolkit. These scripts extend Ghidra's reverse engineering capabilities by integrating specialized external tools and implementing custom analysis algorithms. Each script targets specific analysis domains including firmware analysis, cryptographic pattern detection, symbol recovery, and data extraction.

The core scripts are organized into functional categories detailed in sections [3.1](#3.1), [3.2](#3.2), and [3.3](#3.3). For information about helper modules and supporting infrastructure, see [Supporting Infrastructure](#4).

## Script Categories and Architecture

The core scripts are organized into three primary functional categories, each addressing distinct reverse engineering challenges:

### Core Script Classification

```mermaid
graph TB
    subgraph "Ghidra Ninja Core Scripts"
        subgraph "Binary Analysis & Pattern Detection"
            binwalk_py["binwalk.py"]
            yara_py["yara.py"] 
            YaraSearch_py["YaraSearch.py"]
        end
        
        subgraph "Symbol Recovery & Demangling"
            swift_demangler_py["swift_demangler.py"]
            golang_renamer_py["golang_renamer.py"]
        end
        
        subgraph "Data Export Utilities"
            export_gameboy_rom_py["export_gameboy_rom.py"]
        end
    end
    
    subgraph "Ghidra Integration Points"
        BookmarkManager["BookmarkManager"]
        FunctionManager["FunctionManager"] 
        CommentManager["CommentManager"]
        ProgramDatabase["Program Database"]
    end
    
    subgraph "External Tool Dependencies"
        binwalk_tool["binwalk CLI"]
        yara_tool["yara CLI"]
        swift_tool["swift demangle"]
        yara_crypto_yar["yara-crypto.yar"]
    end
    
    binwalk_py --> binwalk_tool
    binwalk_py --> BookmarkManager
    
    yara_py --> yara_tool
    yara_py --> yara_crypto_yar
    yara_py --> BookmarkManager
    
    YaraSearch_py --> yara_tool
    YaraSearch_py --> BookmarkManager
    
    swift_demangler_py --> swift_tool
    swift_demangler_py --> FunctionManager
    swift_demangler_py --> CommentManager
    
    golang_renamer_py --> FunctionManager
    golang_renamer_py --> ProgramDatabase
    
    export_gameboy_rom_py --> ProgramDatabase
```

Sources: [README.md:8-38]()

## External Tool Integration Architecture

The scripts leverage a hybrid architecture that combines Ghidra's internal APIs with external command-line tools to provide specialized analysis capabilities:

### Tool Integration and Data Flow

```mermaid
flowchart TD
    subgraph "System PATH Requirements"
        PATH_binwalk["binwalk in PATH"]
        PATH_yara["yara in PATH"] 
        PATH_swift["swift in PATH"]
    end
    
    subgraph "Ghidra Program Context"
        currentProgram["currentProgram"]
        currentAddress["currentAddress"]
        programMemory["Program Memory"]
        functionManager["FunctionManager"]
    end
    
    subgraph "Script Execution Layer"
        binwalk_py_exec["binwalk.py execution"]
        yara_py_exec["yara.py execution"]
        swift_demangler_py_exec["swift_demangler.py execution"]
        golang_renamer_py_exec["golang_renamer.py execution"]
        export_gameboy_rom_py_exec["export_gameboy_rom.py execution"]
    end
    
    subgraph "External Process Invocation"
        subprocess_binwalk["subprocess.call(binwalk)"]
        subprocess_yara["subprocess.call(yara)"]
        subprocess_swift["subprocess.call(swift demangle)"]
    end
    
    subgraph "Result Integration"
        bookmark_creation["Bookmark Creation"]
        comment_addition["Comment Addition"] 
        function_renaming["Function Renaming"]
        file_export["File Export"]
    end
    
    PATH_binwalk --> binwalk_py_exec
    PATH_yara --> yara_py_exec
    PATH_swift --> swift_demangler_py_exec
    
    currentProgram --> binwalk_py_exec & yara_py_exec & export_gameboy_rom_py_exec
    functionManager --> swift_demangler_py_exec & golang_renamer_py_exec
    programMemory --> yara_py_exec & golang_renamer_py_exec
    
    binwalk_py_exec --> subprocess_binwalk
    yara_py_exec --> subprocess_yara
    swift_demangler_py_exec --> subprocess_swift
    
    subprocess_binwalk --> bookmark_creation
    subprocess_yara --> bookmark_creation
    subprocess_swift --> comment_addition & function_renaming
    golang_renamer_py_exec --> function_renaming
    export_gameboy_rom_py_exec --> file_export
```

Sources: [README.md:10](), [README.md:22](), [README.md:30]()

## Script Processing Pipeline

Each script category implements a distinct processing pipeline that transforms raw binary data into actionable intelligence within Ghidra:

### Analysis Pipeline Overview

| Script | Input Source | External Tool | Processing Method | Ghidra Integration |
|--------|-------------|---------------|-------------------|-------------------|
| `binwalk.py` | Current program binary | `binwalk` CLI | Pattern matching for embedded files | Bookmark creation at identified offsets |
| `yara.py` | Program memory regions | `yara` CLI + `yara-crypto.yar` | Cryptographic constant detection | Bookmarks with crypto algorithm labels |
| `swift_demangler.py` | Function symbols | `swift demangle` | Symbol demangling | Function renaming + comment addition |
| `golang_renamer.py` | `.gopclntab` section | Internal parsing | Go runtime metadata extraction | Function renaming with recovered names |
| `export_gameboy_rom.py` | Program memory blocks | Internal processing | Sequential ROM block assembly | File export to filesystem |

### Cross-Script Integration Pattern

```mermaid
sequenceDiagram
    participant User
    participant GhidraScriptManager as "Ghidra Script Manager"
    participant CoreScript as "Core Script Instance"
    participant ExternalTool as "External CLI Tool"
    participant GhidraDB as "Ghidra Program Database"
    
    User->>GhidraScriptManager: Execute script from "Ghidra Ninja" category
    GhidraScriptManager->>CoreScript: Instantiate script with currentProgram
    CoreScript->>CoreScript: Validate external tool availability in PATH
    CoreScript->>GhidraDB: Extract relevant program data
    CoreScript->>ExternalTool: Invoke with program data
    ExternalTool-->>CoreScript: Return analysis results
    CoreScript->>CoreScript: Parse and filter results
    CoreScript->>GhidraDB: Create bookmarks/comments/rename functions
    CoreScript-->>User: Display completion status
```

Sources: [README.md:6](), [README.md:10](), [README.md:16](), [README.md:30](), [README.md:34]()

## Script Execution Requirements

Each core script has specific system requirements and dependencies that must be satisfied for proper operation:

### System Dependencies Matrix

| Script | External Tool | PATH Requirement | Additional Dependencies | Target Analysis Domain |
|--------|---------------|------------------|------------------------|------------------------|
| `binwalk.py` | `binwalk` | ✓ | None | Firmware images, embedded files |
| `yara.py` | `yara` | ✓ | `yara-crypto.yar` rules file | Cryptographic algorithms |
| `swift_demangler.py` | `swift` | ✓ | Swift toolchain | Swift compiled binaries |
| `golang_renamer.py` | None | ✗ | Internal `.gopclntab` parsing | Go compiled binaries |
| `export_gameboy_rom.py` | None | ✗ | GhidraBoy import compatibility | Game Boy ROM files |

The scripts are designed to fail gracefully when external dependencies are not available, providing clear error messages to guide users in resolving configuration issues.

Sources: [README.md:10](), [README.md:22](), [README.md:30](), [README.md:26](), [README.md:36]()

---

# Page: Binary Analysis and Pattern Detection

# Binary Analysis and Pattern Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [YaraSearch.py](YaraSearch.py)
- [binwalk.py](binwalk.py)
- [images/binwalk.png](images/binwalk.png)
- [yara.py](yara.py)

</details>



## Purpose and Scope

This document covers the binary analysis and pattern detection capabilities provided by the Ghidra Ninja scripts. These scripts extend Ghidra's native analysis by integrating external pattern matching tools to identify cryptographic components, embedded files, and custom signatures within analyzed programs.

The pattern detection system consists of three primary scripts that leverage external tools while seamlessly integrating results into Ghidra's annotation system. For symbol recovery and demangling functionality, see [Symbol Recovery and Demangling](#3.2). For data export capabilities, see [Data Export Utilities](#3.3).

## Pattern Detection Architecture

The pattern detection system follows a hybrid architecture that combines external command-line tools with Ghidra's internal annotation capabilities. All scripts follow a common pattern of extracting program data, processing it through specialized tools, and annotating results back into the Ghidra database.

### Core Pattern Detection Flow

```mermaid
flowchart TD
    ProgramMemory["currentProgram.getMemory()"] --> MemoryExtraction["Memory/File Extraction"]
    MemoryExtraction --> TempFile["tempfile.NamedTemporaryFile()"]
    TempFile --> ExternalTool["External Tool Processing"]
    
    subgraph ExternalTool["External Tool Processing"]
        YaraEngine["yara command"]
        BinwalkEngine["binwalk command"]
        CustomRules["yara-crypto.yar"]
    end
    
    ExternalTool --> ResultParsing["Result Parsing"]
    ResultParsing --> GhidraAnnotation["Ghidra Annotation"]
    
    subgraph GhidraAnnotation["Ghidra Annotation"]
        CreateBookmark["createBookmark()"]
        SetComment["cu.setComment()"]
        AddressConversion["convert_phys_addr()"]
    end
    
    GhidraAnnotation --> ProgramDatabase["Updated Program Database"]
```

Sources: [YaraSearch.py:26-54](), [yara.py:33-57](), [binwalk.py:20-39]()

## YARA-Based Analysis Scripts

The YARA integration provides two complementary approaches to pattern detection: custom rule-based searching and built-in cryptographic pattern detection.

### YaraSearch.py - Custom Rule Search

The `YaraSearch.py` script enables users to apply custom YARA rules against program memory ranges. It processes each memory block individually to handle large programs efficiently.

#### Memory Range Processing Workflow

```mermaid
flowchart TD
    UserInput["askFile(SCRIPT_NAME, 'Search with YARA rule')"] --> RuleFile["rule_file"]
    
    MemoryRanges["currentProgram.getMemory().getAddressRanges()"] --> RangeIteration["for r in ranges:"]
    RangeIteration --> ExtractBytes["getBytes(begin,length)"]
    
    ExtractBytes --> TempFileCreation["tempfile.NamedTemporaryFile()"]
    TempFileCreation --> YaraExecution["yara rule_file -gs tmp.name"]
    
    YaraExecution --> OutputParsing["Parse stdout.splitlines()"]
    
    subgraph OutputParsing["Output Parsing Logic"]
        LineCheck["line.startswith('0x')"]
        AddressExtraction["addr = int(l[0],16)"]
        BookmarkCreation["createBookmark(begin.add(addr), SCRIPT_NAME, rule + ' ' + tag)"]
        CommentAddition["cu.setComment(COMMENT_STYLE, comment)"]
    end
    
    OutputParsing --> CleanupTemp["os.unlink(tmp.name)"]
```

Key implementation details:
- Uses `PIPE_BUFFER_SIZE=10*1024*1024` for large output handling
- Applies `COMMENT_STYLE = CodeUnit.PRE_COMMENT` for annotations
- Implements address calculation with `begin.add(addr)` for memory mapping

Sources: [YaraSearch.py:16-90]()

### yara.py - Cryptographic Pattern Detection

The `yara.py` script provides automated cryptographic component detection using built-in rules, with sophisticated physical-to-logical address conversion.

#### Address Conversion System

```mermaid
flowchart TD
    PhysicalAddr["Physical Address from YARA"] --> ConvertFunction["convert_phys_addr(addr)"]
    
    ConvertFunction --> MemoryBlocks["currentProgram.getMemory().getBlocks()"]
    MemoryBlocks --> BlockIteration["for section in memory blocks:"]
    
    subgraph AddressMapping["Address Mapping Logic"]
        GetFileOffset["pointer_to_rawdata = section.getSourceInfos()[0].fileBytesOffset"]
        GetRawSize["rawdata_size = section.getSourceInfos()[0].length"]
        AddressCheck["addr >= pointer_to_rawdata and addr <= pointer_to_rawdata + rawdata_size"]
        LogicalAddr["section.start.offset + addr - pointer_to_rawdata"]
    end
    
    BlockIteration --> AddressMapping
    AddressMapping --> BookmarkComment["add_bookmark_comment(vaddr, current_rule)"]
    
    subgraph BookmarkComment["Bookmark and Comment Creation"]
        GetAddressSpace["currentProgram.getAddressFactory().getDefaultAddressSpace()"]
        CreateGhidraBookmark["createBookmark(gaddr, 'yara', text)"]
        SetEOLComment["cu.setComment(CodeUnit.EOL_COMMENT, text)"]
    end
```

The script uses `ghidra_ninja_helpers` for path resolution and `yara-crypto.yar` for predefined cryptographic patterns. The `convert_phys_addr()` function maps file offsets to program virtual addresses using section information.

Sources: [yara.py:15-57](), [yara.py:8]()

## Firmware Analysis

### binwalk.py - Embedded File Detection

The `binwalk.py` script identifies embedded files and signatures within firmware images using the binwalk tool's signature database.

#### Binwalk Integration Pattern

```mermaid
flowchart TD
    ExecutableLocation["currentProgram.getDomainFile().getMetadata()['Executable Location']"] --> FileLocation["file_location"]
    TempResult["tempfile.mkstemp()"] --> ResultFile["result_file"]
    
    BinwalkExecution["subprocess.call(['binwalk', '-c', '-f', result_file, file_location])"] --> CSVOutput["CSV Results"]
    
    subgraph CSVProcessing["CSV Processing"]
        CSVReader["csv.reader(csvfile, delimiter=',', quotechar='\"')"]
        RowIteration["for row in reader:"]
        AddressCalc["currentProgram.minAddress.add(int(row[0]))"]
        TextExtraction["text = row[2]"]
    end
    
    CSVOutput --> CSVProcessing
    CSVProcessing --> AnnotationFunction["add_bookmark_comment(addr, text)"]
    
    subgraph AnnotationFunction["Annotation Function"]
        GetCodeUnit["currentProgram.getListing().getCodeUnitAt(addr)"]
        CreateBinwalkBookmark["createBookmark(addr, 'binwalk', text)"]
        SetBinwalkComment["cu.setComment(CodeUnit.EOL_COMMENT, text)"]
    end
    
    AnnotationFunction --> Cleanup["os.unlink(result_file)"]
```

The script uses binwalk's `-c` (CSV output) and `-f` (output file) options to generate structured results that can be parsed and integrated into Ghidra's annotation system.

Sources: [binwalk.py:15-39]()

## Integration Patterns

All pattern detection scripts follow consistent integration patterns with Ghidra's annotation system, ensuring uniform user experience across different analysis tools.

### Common Annotation Pattern

| Component | YaraSearch.py | yara.py | binwalk.py |
|-----------|---------------|---------|------------|
| Bookmark Category | `SCRIPT_NAME` | `"yara"` | `"binwalk"` |
| Comment Style | `CodeUnit.PRE_COMMENT` | `CodeUnit.EOL_COMMENT` | `CodeUnit.EOL_COMMENT` |
| Address Calculation | `begin.add(addr)` | `convert_phys_addr()` | `currentProgram.minAddress.add()` |
| External Tool | Custom YARA rules | Built-in crypto rules | binwalk signatures |

### Error Handling and Cleanup

```mermaid
flowchart TD
    ScriptExecution["Script Execution"] --> ExceptionHandling["Exception Handling"]
    
    subgraph ExceptionHandling["Exception Handling Patterns"]
        CancelledExceptionYS["CancelledException in YaraSearch"]
        MemoryAccessException["MemoryAccessException in YaraSearch"]  
        GeneralException["General Exception in binwalk"]
        SubprocessError["Subprocess return code check"]
    end
    
    ExceptionHandling --> CleanupOperations["Cleanup Operations"]
    
    subgraph CleanupOperations["Cleanup Operations"]
        TempFileCleanup["os.unlink(tmp.name)"]
        FinallyBlock["try/finally blocks"]
        ResourceManagement["File handle management"]
    end
```

Sources: [YaraSearch.py:20-24](), [YaraSearch.py:39-41](), [YaraSearch.py:52-53](), [binwalk.py:35-37]()

## Memory Processing Workflow

The pattern detection system handles various memory access patterns and address space conversions to ensure accurate results across different binary formats.

### Memory Range Handling

```mermaid
flowchart TD
    MemoryManager["currentProgram.getMemory()"] --> AddressRanges["getAddressRanges()"]
    AddressRanges --> RangeProperties["Range Properties"]
    
    subgraph RangeProperties["Range Properties"]
        MinAddress["r.getMinAddress()"]
        MaxAddress["r.getMaxAddress()"] 
        Length["r.getLength()"]
    end
    
    RangeProperties --> ByteExtraction["getBytes(begin,length)"]
    ByteExtraction --> MemoryAccessException["MemoryAccessException handling"]
    
    MemoryAccessException --> ContinueProcessing["Continue to next range"] 
    ByteExtraction --> SuccessfulExtraction["Successful byte extraction"]
    
    SuccessfulExtraction --> ExternalProcessing["External tool processing"]
```

The system gracefully handles memory access failures and continues processing remaining ranges, ensuring partial results are still available when some memory regions are inaccessible.

Sources: [YaraSearch.py:26-41]()

---

# Page: Symbol Recovery and Demangling

# Symbol Recovery and Demangling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [golang_renamer.py](golang_renamer.py)
- [images/golang_renamer.png](images/golang_renamer.png)
- [images/swift_demangler.png](images/swift_demangler.png)
- [swift_demangler.py](swift_demangler.py)

</details>



This section covers scripts that restore human-readable function names and symbols in stripped binaries. The Ghidra Ninja collection includes specialized tools for recovering symbols from Go binaries and demangling Swift function names.

For information about pattern detection and cryptographic analysis, see [Binary Analysis and Pattern Detection](#3.1). For data extraction utilities, see [Data Export Utilities](#3.3).

## Overview

Symbol recovery and demangling are critical reverse engineering tasks that restore meaningful function names in stripped binaries. Different programming languages use various symbol storage mechanisms and name mangling schemes, requiring specialized recovery approaches.

### Symbol Recovery Architecture

```mermaid
graph TB
    subgraph "Input Binaries"
        GoBin["Go Binary"]
        SwiftBin["Swift Binary"]
    end
    
    subgraph "Detection Layer"
        GoDetect["Go Binary Detection<br/>(.gopclntab search)"]
        SwiftDetect["Swift Symbol Detection<br/>(_$ prefix matching)"]
    end
    
    subgraph "Recovery Engines"
        GopclntabParser["golang_renamer.py<br/>Gopclntab Parser"]
        SwiftDemangler["swift_demangler.py<br/>Swift Demangler"]
    end
    
    subgraph "External Tools"
        SwiftTool["swift demangle CLI"]
    end
    
    subgraph "Ghidra Integration"
        FunctionManager["functionManager"]
        SymbolTable["Symbol Table"]
        Comments["Function Comments"]
    end
    
    GoBin --> GoDetect
    SwiftBin --> SwiftDetect
    
    GoDetect --> GopclntabParser
    SwiftDetect --> SwiftDemangler
    
    SwiftDemangler --> SwiftTool
    
    GopclntabParser --> FunctionManager
    SwiftDemangler --> FunctionManager
    
    FunctionManager --> SymbolTable
    FunctionManager --> Comments
    
    style GopclntabParser fill:#f3e5f5
    style SwiftDemangler fill:#fff3e0
```

Sources: [golang_renamer.py:1-153](), [swift_demangler.py:1-53]()

## Go Symbol Recovery

The `golang_renamer.py` script recovers function names from stripped Go binaries by parsing the Go program counter line table (`.gopclntab`) section. This section contains metadata mapping program counters to source file locations and function names.

### Go Symbol Recovery Data Flow

```mermaid
flowchart TD
    subgraph "Binary Analysis"
        GoBinary["Go Binary"]
        MemoryBlocks["memory.getBlocks()"]
        GopclntabSearch["tryLocateGopcltab()"]
    end
    
    subgraph "Gopclntab Processing"
        HeaderParse["Header Parsing<br/>(skip 8 bytes)"]
        SizeExtract["Size Extraction<br/>ptr.ptr(pos)"]
        EntryLoop["Entry Processing Loop"]
    end
    
    subgraph "Function Recovery"
        OffsetCalc["Offset Calculation<br/>ptr.ptr(pos + ptr.size)"]
        FuncAddrRead["Function Address<br/>ptr.ptr(base+offset)"]
        NameOffsetRead["Name Offset<br/>MakeDword(base+offset+ptr.size)"]
        NameExtract["Name Extraction<br/>MakeString(base + name_offset)"]
    end
    
    subgraph "Ghidra Integration"
        FuncCreate["createFunction() or<br/>func.setName()"]
        SymbolUpdate["Symbol Table Update"]
    end
    
    GoBinary --> MemoryBlocks
    MemoryBlocks --> GopclntabSearch
    GopclntabSearch -->|".gopclntab found"| HeaderParse
    GopclntabSearch -->|"Pattern search"| HeaderParse
    
    HeaderParse --> SizeExtract
    SizeExtract --> EntryLoop
    EntryLoop --> OffsetCalc
    OffsetCalc --> FuncAddrRead
    FuncAddrRead --> NameOffsetRead
    NameOffsetRead --> NameExtract
    NameExtract --> FuncCreate
    FuncCreate --> SymbolUpdate
    
    EntryLoop -->|"Next entry"| EntryLoop
```

Sources: [golang_renamer.py:69-82](), [golang_renamer.py:83-115](), [golang_renamer.py:116-151]()

### Architecture-Specific Handling

The script handles both 32-bit and 64-bit Go binaries through the `bitZ` class abstraction:

| Architecture | Pointer Size | Maker Function | Size Field |
|--------------|--------------|----------------|------------|
| 32-bit | 4 bytes | `MakeDword` | 4 |
| 64-bit | 8 bytes | `MakeQword` | 8 |

The `get_bitness()` function [golang_renamer.py:63-67]() determines the architecture by checking `currentProgram.defaultPointerSize` and returns the appropriate `bitZ` configuration [golang_renamer.py:60-61]().

### Gopclntab Structure Processing

The gopclntab parsing logic implements a structured approach to extracting function metadata:

1. **Header Validation**: Searches for the magic bytes `\xFB\xFF\xFF\xFF\x00\x00` [golang_renamer.py:119]()
2. **Structure Verification**: Validates gopclntab structure using `check_is_gopclntab()` [golang_renamer.py:130-138]()
3. **Entry Iteration**: Processes function entries in the format `[offset][name_offset]` pairs [golang_renamer.py:90-104]()
4. **Name Sanitization**: Cleans function names by replacing invalid characters [golang_renamer.py:103-104]()

Sources: [golang_renamer.py:116-151](), [golang_renamer.py:83-115]()

## Swift Symbol Demangling

The `swift_demangler.py` script processes mangled Swift function names using Apple's `swift demangle` command-line tool. Swift uses a complex name mangling scheme to encode type information and generic parameters.

### Swift Demangling Process

```mermaid
sequenceDiagram
    participant Script as "swift_demangler.py"
    participant FM as "functionManager"
    participant SwiftTool as "swift demangle CLI"
    participant Ghidra as "Ghidra APIs"
    
    Script->>FM: getFunctions(True)
    FM-->>Script: Function list
    
    loop For each function
        Script->>Script: Check f_name.startswith("_$")
        alt Is mangled Swift name
            Script->>SwiftTool: ["swift", "demangle", "-compact", f_name]
            SwiftTool-->>Script: Demangled signature
            
            alt Complex signature detected
                Script->>SwiftTool: ["swift", "demangle", "-compact", "-simplified", f_name]
                SwiftTool-->>Script: Simplified signature
            end
            
            Script->>Script: sanitize_name(signature)
            Script->>Script: format_comment(signature_full)
            
            Script->>Ghidra: f.setComment(formatted_comment)
            Script->>Ghidra: f.setName(clean_name, SourceType.ANALYSIS)
        end
    end
```

Sources: [swift_demangler.py:13-53]()

### Swift Name Processing

The script implements a two-stage demangling approach:

1. **Initial Demangling**: Uses `-compact` flag for standard demangling [swift_demangler.py:28]()
2. **Complex Name Handling**: Detects verbose generic specializations and applies `-simplified` flag [swift_demangler.py:38-40]()
3. **Name Sanitization**: Removes invalid characters and extracts function name portion [swift_demangler.py:43-44]()
4. **Comment Formatting**: Wraps long signatures with newlines at 58-character boundaries [swift_demangler.py:47-49]()

### Swift Symbol Detection

The script identifies Swift mangled symbols by checking for the `_$` prefix [swift_demangler.py:20-21](), which is the standard Swift mangling prefix. This filtering ensures only Swift symbols are processed, avoiding interference with other symbol types.

Sources: [swift_demangler.py:17-22](), [swift_demangler.py:28-44]()

## Integration Patterns

Both scripts follow consistent Ghidra integration patterns for symbol manipulation:

### Ghidra API Usage Pattern

```mermaid
graph LR
    subgraph "Common APIs"
        FM["functionManager"]
        CurrentProg["currentProgram"]
        Listing["listing"]
        Memory["memory"]
    end
    
    subgraph "Go-Specific"
        AddressFactory["addressFactory"]
        DataTypes["DWORD/QWORD/CSTRING"]
        CreateFunc["createFunction()"]
    end
    
    subgraph "Swift-Specific"
        GetFunctions["getFunctions(True)"]
        SourceType["SourceType.ANALYSIS"]
    end
    
    subgraph "Symbol Updates"
        SetName["func.setName()"]
        SetComment["func.setComment()"]
    end
    
    CurrentProg --> FM
    CurrentProg --> Listing
    CurrentProg --> Memory
    CurrentProg --> AddressFactory
    
    FM --> GetFunctions
    FM --> CreateFunc
    
    GetFunctions --> SetName
    GetFunctions --> SetComment
    CreateFunc --> SetName
    
    SetName --> SourceType
```

Sources: [golang_renamer.py:19-22](), [swift_demangler.py:10-13]()

### Error Handling and Fallbacks

Both scripts implement robust error handling:

- **Go Script**: Falls back to pattern-based search when `.gopclntab` section is not found [golang_renamer.py:77-78]()
- **Swift Script**: Gracefully handles subprocess errors and malformed symbols through conditional processing [swift_demangler.py:20-21]()

The Go script includes validation logic in `check_is_gopclntab()` [golang_renamer.py:130-138]() to verify that discovered patterns actually represent valid gopclntab structures before processing.

Sources: [golang_renamer.py:143-151](), [swift_demangler.py:24-26]()

---

# Page: Data Export Utilities

# Data Export Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [export_gameboy_rom.py](export_gameboy_rom.py)

</details>



## Purpose and Scope

This section documents scripts that extract and export data from analyzed programs in Ghidra, converting internal program representations back to external file formats. These utilities enable users to reconstruct working files from imported and analyzed binary data.

For pattern detection and analysis capabilities, see [Binary Analysis and Pattern Detection](#3.1). For symbol manipulation tools, see [Symbol Recovery and Demangling](#3.2).

## Game Boy ROM Export

The `export_gameboy_rom.py` script provides functionality to reconstruct working Game Boy ROM files from programs imported using Gekkio's GhidraBoy loader. This utility is specifically designed to work with the memory block structure created by the GhidraBoy import process.

### Core Functionality

The script operates by sequentially dumping memory blocks that contain ROM data back to a binary file. It identifies ROM blocks by name prefix and sorts them numerically to maintain proper ROM bank ordering.

#### Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Ghidra Program Memory"
        GB["GhidraBoy Imported Program"]
        MB1["rom0 Memory Block"]
        MB2["rom1 Memory Block"] 
        MB3["romN Memory Block"]
        GB --> MB1
        GB --> MB2
        GB --> MB3
    end
    
    subgraph "Export Process"
        BF["Block Filtering<br/>startswith('rom')"]
        BS["Block Sorting<br/>rom_sorter()"]
        BD["Block Dumping<br/>dump_block()"]
        
        MB1 --> BF
        MB2 --> BF
        MB3 --> BF
        BF --> BS
        BS --> BD
    end
    
    subgraph "Output"
        RF["Reconstructed ROM File"]
        BD --> RF
    end
    
    subgraph "User Interaction"
        FD["File Dialog<br/>askFile()"]
        FD --> BD
    end
```

Sources: [export_gameboy_rom.py:1-24]()

### Technical Implementation

The export process consists of three main components:

| Component | Function | Purpose |
|-----------|----------|---------|
| `dump_block()` | Memory block extraction | Reads all bytes from a named memory block and writes to file |
| `rom_sorter()` | Block ordering | Sorts ROM blocks numerically by extracting bank numbers |
| Main loop | Export orchestration | Coordinates block identification, sorting, and sequential dumping |

#### Block Identification and Sorting

The script uses a prefix-based filtering approach to identify ROM blocks:

```mermaid
flowchart LR
    subgraph "Block Detection"
        AM["All Memory Blocks<br/>currentProgram.memory.getBlocks()"]
        FLT["Filter Condition<br/>block.getName().startswith('rom')"]
        RL["ROM Block List"]
        
        AM --> FLT
        FLT --> RL
    end
    
    subgraph "Sorting Logic"
        RS["rom_sorter Function<br/>int(e[3:])"]
        SL["Sorted List<br/>sorted(names, key=rom_sorter)"]
        
        RL --> RS
        RS --> SL
    end
    
    subgraph "Sequential Export"
        DB["dump_block Calls"]
        SL --> DB
    end
```

Sources: [export_gameboy_rom.py:12-18]()

The `rom_sorter` function extracts the numeric portion of ROM block names by taking characters from position 3 onwards ([export_gameboy_rom.py:9-10]()), ensuring blocks are exported in correct bank order (rom0, rom1, rom2, etc.).

#### Memory Block Access Pattern

The `dump_block` function demonstrates direct access to Ghidra's memory management system:

```mermaid
graph TB
    subgraph "Ghidra Memory API"
        CPM["currentProgram.memory"]
        GB["getBlock(name)"]
        GD["block.getData()"]
        RAB["readAllBytes()"]
        
        CPM --> GB
        GB --> GD
        GD --> RAB
    end
    
    subgraph "File I/O"
        FW["file.write()"]
        RAB --> FW
    end
```

Sources: [export_gameboy_rom.py:5-7]()

### Integration with GhidraBoy Ecosystem

This export utility is specifically designed for Game Boy ROM analysis workflows that begin with GhidraBoy's import capabilities. The script assumes a particular memory block naming convention established by the GhidraBoy loader.

#### Workflow Integration

```mermaid
sequenceDiagram
    participant U as "User"
    participant GB as "GhidraBoy Loader"  
    participant G as "Ghidra Analysis"
    participant EX as "export_gameboy_rom.py"
    participant FS as "File System"
    
    U->>GB: Import Game Boy ROM
    GB->>G: Create memory blocks (rom0, rom1, ...)
    U->>G: Perform analysis
    U->>EX: Execute export script
    EX->>G: Query memory blocks
    EX->>U: Request output file path
    U->>EX: Provide file path
    EX->>FS: Write reconstructed ROM
```

Sources: [export_gameboy_rom.py:1-24]()

The script's placement in the "Ghidra Ninja.Game Boy" category ([export_gameboy_rom.py:3]()) indicates its specialized role within the broader Ghidra Ninja toolkit for Game Boy reverse engineering workflows.

---

# Page: Supporting Infrastructure

# Supporting Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_ninja_helpers.py](ghidra_ninja_helpers.py)

</details>



This document covers the helper modules, utility components, and supporting files that enable the core Ghidra Ninja scripts to function effectively. The supporting infrastructure provides path resolution, external tool integration, pattern definitions, and development environment configuration.

For information about the main analysis scripts that utilize this infrastructure, see [Core Scripts](#3). For development setup and contribution guidelines, see [Development Environment](#5.1).

## Helper Module Architecture

The Ghidra Ninja scripts rely on a centralized helper module that provides common functionality across all analysis scripts. The primary component is the `ghidra_ninja_helpers.py` module, which addresses fundamental limitations in Ghidra's scripting environment.

### Path Resolution System

The core challenge addressed by the helper infrastructure is path resolution within Ghidra's scripting context. Ghidra scripts cannot reliably access the `__file__` variable that Python normally provides, making it difficult to locate external resources like YARA rules files.

```mermaid
graph TB
    subgraph "Ghidra Script Environment"
        GS["Ghidra Script Instance"]
        FILE_VAR["__file__ (unavailable)"]
        GS -.-> FILE_VAR
    end
    
    subgraph "Helper Module Solution"
        GNH["ghidra_ninja_helpers.py"]
        PATH_VAR["PATH variable"]
        OS_DIRNAME["os.path.dirname()"]
        
        GNH --> PATH_VAR
        PATH_VAR --> OS_DIRNAME
    end
    
    subgraph "External Resources"
        YARA_RULES["yara-crypto.yar"]
        OTHER_FILES["Other rule files"]
    end
    
    subgraph "Core Scripts"
        YARA_PY["yara.py"]
        YARA_SEARCH["YaraSearch.py"]
    end
    
    PATH_VAR --> YARA_RULES
    PATH_VAR --> OTHER_FILES
    
    YARA_PY --> GNH
    YARA_SEARCH --> GNH
    
    GNH --> YARA_RULES
```

The `PATH` variable in `ghidra_ninja_helpers.py` serves as the foundation for resource location throughout the script collection.

Sources: [ghidra_ninja_helpers.py:10-12]()

### Module Integration Pattern

The helper module follows a simple but effective integration pattern that allows core scripts to import and utilize its functionality:

```mermaid
graph LR
    subgraph "Import Chain"
        CORE_SCRIPT["Core Analysis Script"]
        IMPORT_STMT["import ghidra_ninja_helpers"]
        PATH_ACCESS["ghidra_ninja_helpers.PATH"]
        RESOURCE_PATH["Resource file path"]
        
        CORE_SCRIPT --> IMPORT_STMT
        IMPORT_STMT --> PATH_ACCESS
        PATH_ACCESS --> RESOURCE_PATH
    end
    
    subgraph "File System"
        SCRIPT_DIR["Script Directory"]
        HELPER_FILE["ghidra_ninja_helpers.py"]
        RULE_FILE["External rule file"]
        
        SCRIPT_DIR --> HELPER_FILE
        SCRIPT_DIR --> RULE_FILE
    end
    
    PATH_ACCESS --> SCRIPT_DIR
```

This pattern ensures that all scripts can locate external resources relative to the script directory, regardless of how Ghidra loads and executes them.

Sources: [ghidra_ninja_helpers.py:1-13]()

## File System Organization

The supporting infrastructure maintains a specific directory structure that enables proper resource location and script organization:

| Component | Purpose | Integration Method |
|-----------|---------|-------------------|
| `ghidra_ninja_helpers.py` | Path resolution and common utilities | Direct import by core scripts |
| `yara-crypto.yar` | Cryptographic pattern definitions | Path resolution via helper module |
| `.gitignore` | Version control configuration | Development environment setup |
| `LICENSE` | GPL v3 legal framework | Legal compliance and distribution |

### Resource Location Strategy

The infrastructure implements a centralized resource location strategy that eliminates hardcoded paths and enables portable script deployment:

```mermaid
flowchart TD
    subgraph "Script Execution Context"
        GHIDRA_EXEC["Ghidra Script Execution"]
        CURRENT_DIR["Current Working Directory"]
        GHIDRA_EXEC --> CURRENT_DIR
    end
    
    subgraph "Path Resolution Logic"
        HELPER_INIT["ghidra_ninja_helpers initialization"]
        OS_DIRNAME["os.path.dirname(__file__)"]
        PATH_VARIABLE["PATH global variable"]
        
        HELPER_INIT --> OS_DIRNAME
        OS_DIRNAME --> PATH_VARIABLE
    end
    
    subgraph "Resource Access"
        YARA_SCRIPT["yara.py execution"]
        PATH_JOIN["os.path.join(PATH, 'yara-crypto.yar')"]
        RULE_FILE["Rule file access"]
        
        YARA_SCRIPT --> PATH_JOIN
        PATH_JOIN --> RULE_FILE
    end
    
    PATH_VARIABLE --> PATH_JOIN
    CURRENT_DIR -.-> HELPER_INIT
```

This approach ensures that scripts can locate their dependencies regardless of Ghidra's installation directory or user configuration.

Sources: [ghidra_ninja_helpers.py:10-12]()

## External Tool Integration Support

The supporting infrastructure facilitates integration with external command-line tools that the core scripts depend on. This includes providing a consistent framework for tool detection, execution, and error handling.

### Tool Dependency Management

The helper infrastructure supports the integration pattern used by scripts that depend on external tools:

```mermaid
graph TB
    subgraph "External Tools"
        BINWALK_TOOL["binwalk CLI"]
        YARA_TOOL["yara CLI"]
        SWIFT_TOOL["swift demangle CLI"]
    end
    
    subgraph "Integration Layer"
        SUBPROCESS_CALLS["subprocess.Popen() calls"]
        PATH_RESOLUTION["System PATH resolution"]
        ERROR_HANDLING["Tool availability checks"]
    end
    
    subgraph "Helper Infrastructure"
        PATH_UTILS["Path utilities"]
        COMMON_PATTERNS["Common integration patterns"]
    end
    
    subgraph "Core Scripts"
        BINWALK_PY["binwalk.py"]
        YARA_PY["yara.py"]
        SWIFT_DEMANGLE["swift_demangler.py"]
    end
    
    BINWALK_TOOL --> SUBPROCESS_CALLS
    YARA_TOOL --> SUBPROCESS_CALLS
    SWIFT_TOOL --> SUBPROCESS_CALLS
    
    SUBPROCESS_CALLS --> PATH_RESOLUTION
    PATH_RESOLUTION --> ERROR_HANDLING
    
    ERROR_HANDLING --> PATH_UTILS
    PATH_UTILS --> COMMON_PATTERNS
    
    BINWALK_PY --> COMMON_PATTERNS
    YARA_PY --> COMMON_PATTERNS
    SWIFT_DEMANGLE --> COMMON_PATTERNS
```

The infrastructure provides the foundation for consistent external tool integration across all scripts in the collection.

Sources: [ghidra_ninja_helpers.py:8-12]()

## Development Environment Configuration

The supporting infrastructure includes configuration files that establish the development environment and project standards:

### Version Control Configuration

The `.gitignore` file defines which files should be excluded from version control, ensuring that build artifacts, temporary files, and environment-specific configurations do not interfere with collaborative development.

### Legal Framework

The `LICENSE` file establishes the GPL v3 legal framework that governs the use and distribution of all scripts in the collection. This provides legal clarity for both users and contributors.

```mermaid
graph LR
    subgraph "Project Infrastructure"
        GITIGNORE[".gitignore"]
        LICENSE_FILE["LICENSE"]
        README["README documentation"]
    end
    
    subgraph "Development Workflow"
        VERSION_CONTROL["Git repository"]
        CONTRIBUTOR_SETUP["Developer setup"]
        LEGAL_COMPLIANCE["Legal compliance"]
    end
    
    subgraph "Distribution"
        SCRIPT_PACKAGE["Script collection"]
        USER_DEPLOYMENT["User deployment"]
    end
    
    GITIGNORE --> VERSION_CONTROL
    LICENSE_FILE --> LEGAL_COMPLIANCE
    README --> CONTRIBUTOR_SETUP
    
    VERSION_CONTROL --> SCRIPT_PACKAGE
    LEGAL_COMPLIANCE --> SCRIPT_PACKAGE
    CONTRIBUTOR_SETUP --> SCRIPT_PACKAGE
    
    SCRIPT_PACKAGE --> USER_DEPLOYMENT
```

This configuration ensures consistent project management and legal compliance across the entire script collection.

Sources: [ghidra_ninja_helpers.py:1-7]()

---

# Page: Helper Modules

# Helper Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_ninja_helpers.py](ghidra_ninja_helpers.py)

</details>



This document covers the utility modules that provide common functionality across the Ghidra Ninja script collection. These helper modules abstract common operations and workarounds needed when working with Ghidra's scripting environment, particularly for external tool integration and resource path resolution.

For information about the YARA rules and patterns that these helpers support, see [YARA Rules and Patterns](#4.2). For details about the core scripts that utilize these helpers, see [Core Scripts](#3).

## Overview

The Ghidra Ninja helper infrastructure consists of utility modules that solve common challenges encountered when developing Ghidra scripts that integrate with external tools. The primary helper module addresses path resolution issues specific to Ghidra's scripting environment.

## Core Helper Module

### ghidra_ninja_helpers.py

The `ghidra_ninja_helpers` module provides essential utilities for script execution within Ghidra's environment. This module primarily addresses the limitation where the standard Python `__file__` variable is not available in Ghidra scripts, which creates challenges for scripts that need to locate external resources.

```mermaid
graph TD
    subgraph "Ghidra Script Environment"
        GS["Ghidra Script Context"]
        NF["__file__ Not Available"]
        GS --> NF
    end
    
    subgraph "ghidra_ninja_helpers.py"
        PATH_VAR["PATH Variable"]
        OS_DIRNAME["os.path.dirname()"]
        WORKAROUND["Path Resolution Workaround"]
        
        OS_DIRNAME --> PATH_VAR
        WORKAROUND --> PATH_VAR
    end
    
    subgraph "Resource Dependencies"
        YARA_RULES["yara-crypto.yar"]
        EXT_TOOLS["External Tool Executables"]
        CONFIG_FILES["Configuration Files"]
    end
    
    subgraph "Consumer Scripts"
        YARA_PY["yara.py"]
        YARA_SEARCH["YaraSearch.py"]
        OTHER_SCRIPTS["Other Ninja Scripts"]
    end
    
    NF --> WORKAROUND
    PATH_VAR --> YARA_RULES
    PATH_VAR --> EXT_TOOLS
    PATH_VAR --> CONFIG_FILES
    
    YARA_PY --> PATH_VAR
    YARA_SEARCH --> PATH_VAR
    OTHER_SCRIPTS --> PATH_VAR
```

**Path Resolution Architecture**

Sources: [ghidra_ninja_helpers.py:1-13]()

### Technical Implementation

The helper module implements a straightforward workaround for Ghidra's scripting limitations:

| Component | Implementation | Purpose |
|-----------|---------------|----------|
| `PATH` Variable | `os.path.dirname(__file__)` | Resolves script directory path |
| Import Structure | Standard Python `os` module | Provides file system operations |
| Global Scope | Module-level variable | Makes path accessible to importing scripts |

The implementation leverages the fact that while `__file__` may not be reliably available in all Ghidra script contexts, the `os.path.dirname()` function can still extract the directory component when it is available.

```mermaid
flowchart LR
    subgraph "Runtime Environment"
        GHIDRA_EXEC["Ghidra Script Execution"]
        FILE_VAR["__file__ Variable"]
        GHIDRA_EXEC --> FILE_VAR
    end
    
    subgraph "ghidra_ninja_helpers.py:12"
        OS_DIRNAME["os.path.dirname(__file__)"]
        PATH_ASSIGN["PATH = "]
        OS_DIRNAME --> PATH_ASSIGN
    end
    
    subgraph "Consuming Scripts"
        IMPORT_HELPERS["import ghidra_ninja_helpers"]
        ACCESS_PATH["ghidra_ninja_helpers.PATH"]
        RESOURCE_LOCATION["Resource File Resolution"]
        
        IMPORT_HELPERS --> ACCESS_PATH
        ACCESS_PATH --> RESOURCE_LOCATION
    end
    
    FILE_VAR --> OS_DIRNAME
    PATH_ASSIGN --> ACCESS_PATH
```

**Path Resolution Flow**

Sources: [ghidra_ninja_helpers.py:10-12]()

## Usage Patterns

### Resource Path Construction

Scripts that need to locate external resources use the `PATH` variable to construct absolute paths to files in the same directory as the script collection:

- YARA rule files (`.yar` files)
- External tool executables
- Configuration files
- Template files

### Import Pattern

Consumer scripts typically import the helper module and access the `PATH` variable directly:

```python
import ghidra_ninja_helpers
resource_path = os.path.join(ghidra_ninja_helpers.PATH, "resource_file.ext")
```

This pattern ensures that scripts can locate their dependencies regardless of the current working directory when the script is executed.

## Integration Points

### YARA Script Integration

The helper module is particularly critical for YARA-based scripts that need to locate rule files:

```mermaid
graph TB
    subgraph "YARA Script Dependencies"
        YARA_PY["yara.py Script"]
        YARA_SEARCH["YaraSearch.py Script"]
        CRYPTO_RULES["yara-crypto.yar"]
    end
    
    subgraph "Path Resolution Chain"
        HELPERS_IMPORT["import ghidra_ninja_helpers"]
        PATH_ACCESS["ghidra_ninja_helpers.PATH"]
        RULE_PATH["os.path.join(PATH, 'yara-crypto.yar')"]
        
        HELPERS_IMPORT --> PATH_ACCESS
        PATH_ACCESS --> RULE_PATH
    end
    
    subgraph "YARA Engine Integration"
        YARA_COMPILE["yara.compile()"]
        RULE_EXECUTION["Pattern Matching"]
        
        RULE_PATH --> YARA_COMPILE
        YARA_COMPILE --> RULE_EXECUTION
    end
    
    YARA_PY --> HELPERS_IMPORT
    YARA_SEARCH --> HELPERS_IMPORT
    RULE_PATH --> CRYPTO_RULES
```

**YARA Integration Architecture**

Sources: [ghidra_ninja_helpers.py:11-12]()

## Design Rationale

### Ghidra Scripting Constraints

The helper module addresses specific limitations in Ghidra's Python scripting environment:

| Constraint | Impact | Helper Solution |
|------------|--------|-----------------|
| `__file__` Availability | Scripts cannot determine their location | Provides reliable path resolution |
| Working Directory Variance | Resources may not be found | Absolute path construction |
| Cross-Platform Compatibility | Path separators vary | Uses `os.path` functions |

### Minimal Footprint Design

The module maintains a minimal implementation to avoid introducing dependencies or complexity:

- Single module file
- No external dependencies beyond standard library
- Global variable approach for simplicity
- Compatible with Ghidra's Jython environment

Sources: [ghidra_ninja_helpers.py:1-13]()

## Future Extensibility

The current helper module provides a foundation that can be extended with additional common utilities:

- Configuration management
- Logging standardization
- Error handling patterns
- External tool validation
- Cross-platform path handling

The modular design allows for incremental enhancement without breaking existing script integrations.

Sources: [ghidra_ninja_helpers.py:1-13]()

---

# Page: YARA Rules and Patterns

# YARA Rules and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/yara.png](images/yara.png)
- [yara-crypto.yar](yara-crypto.yar)

</details>



This document covers the cryptographic detection rule set used by the YARA-based analysis scripts in the Ghidra Ninja toolkit. These rules enable automated identification of cryptographic implementations, algorithms, and related APIs within binary files during reverse engineering analysis.

For information about the scripts that utilize these rules, see [Binary Analysis and Pattern Detection](#3.1).

## Overview

The YARA rules database provides comprehensive pattern matching capabilities for identifying cryptographic code implementations in binary files. The rule set focuses on detecting common cryptographic algorithms, mathematical constants, API calls, and library-specific implementations across various programming languages and cryptographic libraries.

**Rule Database Location**: [yara-crypto.yar:1-1456]()

**Primary Integration Points**:
- `yara.py` - Core cryptographic detection script
- `YaraSearch.py` - Custom pattern search functionality

Sources: [yara-crypto.yar:1-1456]()

## Rule Architecture and Organization

### Detection Methodology Flow

```mermaid
flowchart TD
    BinaryFile["Binary File Input"]
    YaraEngine["YARA Pattern Engine"]
    RuleDB["yara-crypto.yar Rule Database"]
    
    subgraph "Rule Categories"
        BigNums["Big Numbers Detection"]
        Algorithms["Algorithm Constants"]
        APIs["Crypto API Calls"]
        Libraries["Library Signatures"]
    end
    
    subgraph "Detection Results"
        Matches["Pattern Matches"]
        Bookmarks["Ghidra Bookmarks"]
        Comments["Analysis Comments"]
    end
    
    BinaryFile --> YaraEngine
    RuleDB --> YaraEngine
    BigNums --> YaraEngine
    Algorithms --> YaraEngine
    APIs --> YaraEngine
    Libraries --> YaraEngine
    
    YaraEngine --> Matches
    Matches --> Bookmarks
    Matches --> Comments
```

Sources: [yara-crypto.yar:1-1456]()

### Rule Classification Structure

```mermaid
graph TB
    subgraph "Pattern Detection Rules"
        subgraph "Numeric Patterns"
            BigNumbers0["Big_Numbers0 (20-bit)"]
            BigNumbers1["Big_Numbers1 (32-bit)"]
            BigNumbers2["Big_Numbers2 (48-bit)"]
            BigNumbers3["Big_Numbers3 (64-bit)"]
            BigNumbers4["Big_Numbers4 (128-bit)"]
            BigNumbers5["Big_Numbers5 (256-bit)"]
        end
        
        subgraph "Cryptographic Constants"
            PrimeChar["Prime_Constants_char"]
            PrimeLong["Prime_Constants_long"]
            MD5Const["MD5_Constants"]
            SHA1Const["SHA1_Constants"]
            SHA256Const["SHA256_Constants"]
            SHA512Const["SHA512_Constants"]
            BlowfishConst["BLOWFISH_Constants"]
        end
        
        subgraph "API Detection"
            AdvApiHash["Advapi_Hash_API"]
            Crypt32API["Crypt32_CryptBinaryToString_API"]
            MD5API["MD5_API"]
            OpenSSLDSA["OpenSSL_DSA"]
        end
        
        subgraph "Implementation Signatures"
            FGintRSA["FGint_RSAEncrypt"]
            MiraclPowmod["Miracl_powmod"]
            CryptoPPRsa["CryptoPP_RsaFunction"]
            DelphiRandom["Delphi_Random"]
        end
    end
```

Sources: [yara-crypto.yar:4-74](), [yara-crypto.yar:76-96](), [yara-crypto.yar:99-123](), [yara-crypto.yar:261-282](), [yara-crypto.yar:337-358]()

## Algorithm Coverage

### Hash Function Detection

The rule set provides comprehensive detection for major cryptographic hash functions through their initialization constants and implementation patterns:

| Algorithm | Rules | Detection Method |
|-----------|-------|------------------|
| MD5 | `MD5_Constants`, `MD5_API` | Init constants + API calls |
| SHA-1 | `SHA1_Constants` | Magic constants |
| SHA-256 | `SHA256_Constants` | Round constants |
| SHA-512 | `SHA512_Constants` | Algorithm constants |
| RIPEMD-160 | `RIPEMD160_Constants` | Init vectors |
| Whirlpool | `WHIRLPOOL_Constants` | S-box patterns |

**Hash Constants Examples**:
- MD5 initialization: [yara-crypto.yar:268-276]()
- SHA-1 constants: [yara-crypto.yar:344-353]()
- SHA-256 round constants: [yara-crypto.yar:1442-1449]()

Sources: [yara-crypto.yar:261-297](), [yara-crypto.yar:337-358](), [yara-crypto.yar:1435-1455]()

### Symmetric Encryption Detection

```mermaid
graph LR
    subgraph "Block Ciphers"
        AES["RijnDael_AES Rules"]
        DES["DES Implementation Rules"]
        Blowfish["BLOWFISH_Constants"]
        RC6["RC6_Constants"]
        TEA["TEAN"]
    end
    
    subgraph "Detection Patterns"
        SBox["S-Box Tables"]
        RoundKeys["Round Constants"]
        KeySchedule["Key Schedule Code"]
    end
    
    AES --> SBox
    DES --> SBox
    Blowfish --> RoundKeys
    RC6 --> RoundKeys
    TEA --> RoundKeys
```

**Key Algorithm Rules**:
- AES/Rijndael S-box: [yara-crypto.yar:1035-1037]()
- Blowfish constants: [yara-crypto.yar:245-258]()
- DES implementation: [yara-crypto.yar:754-757]()

Sources: [yara-crypto.yar:238-259](), [yara-crypto.yar:299-314](), [yara-crypto.yar:748-779](), [yara-crypto.yar:1018-1061]()

### Public Key Cryptography Detection

The rule set includes extensive coverage of RSA, DSA, and elliptic curve implementations across multiple cryptographic libraries:

**Library Coverage**:
- **FGint Library**: [yara-crypto.yar:474-648]() - RSA encrypt/decrypt, modular exponentiation
- **Miracl Library**: [yara-crypto.yar:429-447](), [yara-crypto.yar:1153-1183]() - Big integer operations
- **Crypto++ Library**: [yara-crypto.yar:449-472](), [yara-crypto.yar:982-1016]() - RSA functions and integer arithmetic
- **OpenSSL Library**: [yara-crypto.yar:781-829](), [yara-crypto.yar:831-849]() - Modular exponentiation and DSA
- **RSA Reference**: [yara-crypto.yar:1063-1131]() - Standard RSA implementations

Sources: [yara-crypto.yar:429-648](), [yara-crypto.yar:781-849](), [yara-crypto.yar:982-1016]()

## Windows Cryptographic API Detection

### API Function Detection Rules

```mermaid
flowchart LR
    subgraph "Windows Crypto APIs"
        Advapi32["advapi32.dll"]
        Crypt32["crypt32.dll"]
        Cryptdll["cryptdll.dll"]
    end
    
    subgraph "Hash APIs"
        CryptCreateHash["CryptCreateHash"]
        CryptHashData["CryptHashData"]
        CryptAcquireContext["CryptAcquireContext"]
    end
    
    subgraph "Encoding APIs"
        CryptBinaryToString["CryptBinaryToStringA"]
    end
    
    subgraph "MD5 APIs"
        MD5Init["MD5Init"]
        MD5Update["MD5Update"]
        MD5Final["MD5Final"]
    end
    
    Advapi32 --> CryptCreateHash
    Advapi32 --> CryptHashData
    Advapi32 --> CryptAcquireContext
    Crypt32 --> CryptBinaryToString
    Cryptdll --> MD5Init
    Cryptdll --> MD5Update
    Cryptdll --> MD5Final
```

**API Detection Rules**:
- Generic hash API: [yara-crypto.yar:105-110]()
- Binary encoding API: [yara-crypto.yar:119-122]()
- MD5 specific API: [yara-crypto.yar:290-296]()

Sources: [yara-crypto.yar:99-123](), [yara-crypto.yar:284-297]()

## Development Framework Detection

### Programming Language Specific Patterns

The rule set includes detection for cryptographic implementations in specific development frameworks:

**Delphi Cryptography Package (DCP)**:
- `DCP_RIJNDAEL_Init`: [yara-crypto.yar:1372-1374]()
- `DCP_BLOWFISH_Init`: [yara-crypto.yar:1394-1396]()
- `DCP_DES_Init`: [yara-crypto.yar:1417-1420]()

**Delphi Runtime Functions**:
- String manipulation: [yara-crypto.yar:1259-1315]()
- Random number generation: [yara-crypto.yar:1219-1243]()
- Date/time functions: [yara-crypto.yar:1317-1329]()

**Visual C++ Runtime**:
- Random functions: [yara-crypto.yar:1343-1364]()

Sources: [yara-crypto.yar:1219-1329](), [yara-crypto.yar:1343-1375](), [yara-crypto.yar:1366-1433]()

## Utility and Encoding Detection

### Base64 and Encoding Patterns

```mermaid
graph TD
    subgraph "Encoding Detection"
        Base64Table["BASE64_table"]
        HexStrings["Big_Numbers (Hex Patterns)"]
    end
    
    subgraph "Utility Functions"
        RandomGen["Random Generators"]
        StringFuncs["String Functions"]
        MathFuncs["Mathematical Functions"]
    end
    
    Base64Table --> |"Standard alphabet"| EncodingOps["Encoding Operations"]
    HexStrings --> |"Pattern matching"| CryptoKeys["Cryptographic Keys"]
    RandomGen --> |"PRNG detection"| KeyGen["Key Generation"]
```

**Base64 Detection**: [yara-crypto.yar:1214-1216]() - Standard Base64 alphabet table
**Hex Pattern Detection**: [yara-crypto.yar:11-13](), [yara-crypto.yar:23-25]() - Large hexadecimal constants

Sources: [yara-crypto.yar:4-74](), [yara-crypto.yar:1207-1217]()

## Rule Integration with Ghidra Scripts

### Script Integration Flow

```mermaid
sequenceDiagram
    participant GhidraScript as "yara.py / YaraSearch.py"
    participant YaraEngine as "YARA Engine"
    participant RuleFile as "yara-crypto.yar"
    participant GhidraDB as "Ghidra Program Database"
    
    GhidraScript->>YaraEngine: Load rules from file
    YaraEngine->>RuleFile: Parse rule definitions
    RuleFile->>YaraEngine: Return compiled rules
    GhidraScript->>YaraEngine: Scan binary with rules
    YaraEngine->>GhidraScript: Return matches with offsets
    GhidraScript->>GhidraDB: Create bookmarks at matches
    GhidraScript->>GhidraDB: Add analysis comments
```

**Rule Loading Process**:
1. YARA engine loads and compiles rules from `yara-crypto.yar`
2. Binary memory is scanned against all rule patterns
3. Matches are returned with memory offsets and rule metadata
4. Ghidra integration creates bookmarks and comments at match locations

Sources: [yara-crypto.yar:1-10]()

## Rule Metadata and Attribution

Each rule includes standardized metadata for tracking and attribution:

```yaml
meta:
    author: "Rule author identification"
    description: "Detailed description of detection target"
    date: "Creation/modification date"
    version: "Rule version number"
```

**Example Rule Structure**: [yara-crypto.yar:6-13]()
- Author attribution for rule maintenance
- Descriptive text explaining detection purpose  
- Date tracking for rule versioning
- Version control for rule updates

Sources: [yara-crypto.yar:6-9](), [yara-crypto.yar:18-21](), [yara-crypto.yar:77-80]()

---

# Page: Development and Legal

# Development and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This page covers development practices, contribution guidelines, and legal considerations for the Ghidra Ninja scripts repository. It provides information necessary for contributors to understand the project structure, development workflow, and legal obligations under the GPL v3 license.

For specific development environment setup instructions, see [Development Environment](#5.1). For detailed license terms and obligations, see [License](#5.2).

## Repository Structure and Organization

The Ghidra Ninja repository follows a flat structure optimized for Ghidra script integration, with supporting infrastructure organized alongside the core analysis scripts.

### Repository Structure Overview

```mermaid
graph TB
    subgraph "Repository Root"
        subgraph "Core Analysis Scripts"
            BW["binwalk.py"]
            YR["yara.py"] 
            YS["YaraSearch.py"]
            SD["swift_demangler.py"]
            GR["golang_renamer.py"]
            EGR["export_gameboy_rom.py"]
        end
        
        subgraph "Supporting Infrastructure"
            GNH["ghidra_ninja_helpers.py"]
            YCR["yara-crypto.yar"]
        end
        
        subgraph "Development Artifacts"
            GI[".gitignore"]
            LIC["LICENSE"]
            README["README.md"]
        end
        
        subgraph "Version Control Configuration"
            PYCLASS["*py.class exclusion"]
            DSSTORE[".DS_Store exclusion"]
            
            GI --> PYCLASS
            GI --> DSSTORE
        end
    end
    
    style BW fill:#f9f9f9
    style YR fill:#f9f9f9
    style YS fill:#f9f9f9
    style SD fill:#f9f9f9
    style GR fill:#f9f9f9
    style EGR fill:#f9f9f9
```

**Sources:** [.gitignore:1-3]()

### Development File Categories

The repository organizes files into distinct categories based on their role in the development and deployment process:

| Category | Files | Purpose |
|----------|-------|---------|
| Core Scripts | `binwalk.py`, `yara.py`, `YaraSearch.py`, `swift_demangler.py`, `golang_renamer.py`, `export_gameboy_rom.py` | Primary analysis functionality |
| Support Modules | `ghidra_ninja_helpers.py` | Shared utilities and helper functions |
| Rule Definitions | `yara-crypto.yar` | Pattern matching rules for cryptographic detection |
| Version Control | `.gitignore` | Excludes build artifacts and system files |
| Legal Documentation | `LICENSE` | GPL v3 license terms |
| Project Documentation | `README.md` | User-facing documentation |

**Sources:** [.gitignore:1-3]()

## Development Practices and Quality Assurance

The project follows established practices for Python development within the Ghidra ecosystem, with particular attention to maintaining compatibility across different platforms and Ghidra versions.

### Version Control and Build Artifact Management

```mermaid
graph LR
    subgraph "Development Workflow"
        DEV["Developer Environment"]
        VC["Version Control"]
        CLEAN["Clean Repository"]
    end
    
    subgraph "Excluded Artifacts"
        PYCLASS["Python Bytecode Files<br/>(*py.class)"]
        DSSTORE["macOS System Files<br/>(.DS_Store)"]
    end
    
    subgraph "Repository State"
        TRACKED["Tracked Source Files"]
        IGNORED["Ignored Build Artifacts"]
    end
    
    DEV --> VC
    VC --> CLEAN
    
    PYCLASS --> IGNORED
    DSSTORE --> IGNORED
    
    CLEAN --> TRACKED
    CLEAN --> IGNORED
    
    style IGNORED fill:#ffebee
    style TRACKED fill:#e8f5e8
```

The `.gitignore` configuration ensures clean repository state by excluding:

- **Python bytecode files**: Pattern `*py.class` prevents compiled Python bytecode from being tracked
- **macOS system files**: Pattern `.DS_Store` excludes macOS directory metadata files

**Sources:** [.gitignore:1-3]()

### Code Organization Principles

The codebase adheres to several organizational principles that facilitate maintenance and contribution:

1. **Flat Structure**: All scripts reside in the repository root for direct Ghidra Script Manager integration
2. **Functional Separation**: Each script addresses a specific analysis domain (firmware, cryptography, symbol recovery)
3. **Shared Infrastructure**: Common functionality is centralized in `ghidra_ninja_helpers.py`
4. **External Integration**: Scripts interface with system-installed tools rather than bundling dependencies

## Legal Framework and Compliance

The Ghidra Ninja scripts are distributed under the GNU General Public License version 3 (GPL v3), which establishes specific rights and obligations for users and contributors.

### License Compliance Flow

```mermaid
graph TD
    subgraph "GPL v3 License Framework"
        LICENSE_FILE["LICENSE file<br/>(GPL v3 terms)"]
    end
    
    subgraph "User Rights"
        USE["Use the software"]
        MODIFY["Modify the source"]
        DISTRIBUTE["Distribute copies"]
        STUDY["Study the code"]
    end
    
    subgraph "User Obligations"
        COPYLEFT["Preserve GPL licensing<br/>in derivatives"]
        SOURCE_AVAIL["Make source available<br/>for distributions"]
        ATTR["Maintain attribution<br/>and license notices"]
    end
    
    subgraph "Contribution Requirements"
        GPL_COMPAT["GPL-compatible<br/>contributions only"]
        UPSTREAM["Upstream contributions<br/>under GPL v3"]
    end
    
    LICENSE_FILE --> USE
    LICENSE_FILE --> MODIFY
    LICENSE_FILE --> DISTRIBUTE  
    LICENSE_FILE --> STUDY
    
    MODIFY --> COPYLEFT
    DISTRIBUTE --> SOURCE_AVAIL
    DISTRIBUTE --> ATTR
    MODIFY --> GPL_COMPAT
    
    GPL_COMPAT --> UPSTREAM
```

**Sources:** Repository structure analysis (LICENSE file presence)

### Development Legal Considerations

Contributors and users must understand the GPL v3 implications:

**For Contributors:**
- All contributions must be compatible with GPL v3 licensing
- Contributed code becomes part of the GPL v3 licensed work
- Contributors retain copyright but grant GPL v3 usage rights

**For Users:**
- Free to use, modify, and distribute the scripts
- Must preserve GPL v3 licensing in any redistributed versions
- Must make source code available when distributing modified versions
- Cannot incorporate the code into proprietary software without GPL compliance

**For Derivative Works:**
- Any scripts based on Ghidra Ninja code must be GPL v3 licensed
- Integration with proprietary tools requires careful licensing consideration
- External tool dependencies must have compatible licensing

## Integration with External Tools

The legal framework must accommodate the project's integration with various external tools and their respective licenses:

| Tool | Integration Method | License Consideration |
|------|-------------------|----------------------|
| `binwalk` | System command execution | Separate MIT-licensed tool |
| `yara` | System command execution | Separate BSD-licensed tool |
| `swift demangle` | System command execution | Apache 2.0 licensed (Swift toolchain) |
| Ghidra API | Direct Python integration | Apache 2.0 licensed |

The GPL v3 license of Ghidra Ninja scripts does not extend to these external tools, as they are accessed through system interfaces rather than direct code integration.

**Sources:** System architecture analysis from provided diagrams

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document provides guidelines for setting up a development environment and contributing to the Ghidra Ninja scripts project. It covers the prerequisites, development setup, project structure, and workflow for extending the collection of specialized reverse engineering utilities.

For information about the project's licensing requirements, see [License](#5.2). For installation instructions for end users, see [Installation and Setup](#2).

## Prerequisites

The Ghidra Ninja development environment requires several components to be properly configured:

### Core Requirements

| Component | Purpose | Validation |
|-----------|---------|------------|
| **Ghidra** | Host platform for script execution | Must support Python scripting |
| **Python** | Script runtime environment | Compatible with Ghidra's Jython version |
| **Git** | Version control | For cloning and contributing to repository |

### External Tool Dependencies

The development environment must include the external analysis tools that the scripts integrate with:

| Tool | Required By | Installation Method |
|------|-------------|-------------------|
| **binwalk** | `binwalk.py` | System package manager or pip |
| **yara** | `yara.py`, `YaraSearch.py` | System package manager or source |
| **swift demangle** | `swift_demangler.py` | Swift toolchain installation |

Sources: System architecture diagrams, external tool integration patterns

## Environment Setup

### Development Directory Structure

The development environment should mirror the runtime structure expected by Ghidra's Script Manager:

```mermaid
graph TB
    subgraph "ghidra_scripts_dev"
        subgraph "Core_Scripts"
            binwalk["binwalk.py"]
            yara["yara.py"]
            yarasearch["YaraSearch.py"] 
            swift["swift_demangler.py"]
            golang["golang_renamer.py"]
            gameboy["export_gameboy_rom.py"]
        end
        
        subgraph "Support_Files"
            helpers["ghidra_ninja_helpers.py"]
            rules["yara-crypto.yar"]
            gitignore[".gitignore"]
        end
        
        subgraph "Development_Artifacts"
            pyclass["*.py.class"]
            dsstore[".DS_Store"]
        end
    end
    
    gitignore -.->|"excludes"| pyclass
    gitignore -.->|"excludes"| dsstore
    
    helpers -->|"imported by"| yara
    helpers -->|"imported by"| yarasearch
    rules -->|"used by"| yara
```

**Development Directory Structure**

Sources: [.gitignore:1-3](), system architecture patterns

### Path Configuration

The development environment must ensure external tools are accessible via system PATH:

```mermaid
flowchart TD
    subgraph "System_PATH"
        binwalk_path["/usr/local/bin/binwalk"]
        yara_path["/usr/local/bin/yara"]
        swift_path["/usr/bin/swift"]
    end
    
    subgraph "ghidra_ninja_helpers_py"
        path_resolution["path resolution functions"]
    end
    
    subgraph "Script_Runtime"
        binwalk_py["binwalk.py"]
        yara_py["yara.py"] 
        yarasearch_py["YaraSearch.py"]
        swift_py["swift_demangler.py"]
    end
    
    path_resolution -->|"locates"| binwalk_path
    path_resolution -->|"locates"| yara_path
    path_resolution -->|"locates"| swift_path
    
    binwalk_py -->|"imports"| path_resolution
    yara_py -->|"imports"| path_resolution
    yarasearch_py -->|"imports"| path_resolution
    swift_py -->|"calls"| swift_path
```

**External Tool Path Resolution**

Sources: System architecture external dependencies, helper module patterns

## Development Workflow

### Script Development Lifecycle

The development process follows a pattern optimized for Ghidra script development:

| Phase | Activities | Validation |
|-------|------------|------------|
| **Setup** | Clone repository, configure tools | Tool availability checks |
| **Development** | Implement script logic, test with sample binaries | Manual testing in Ghidra |
| **Integration** | Add to script collection, update helpers | Cross-script compatibility |
| **Documentation** | Update wiki, add inline comments | Documentation completeness |

### Testing and Validation

Development testing requires access to appropriate binary samples:

```mermaid
graph TB
    subgraph "Test_Binaries"
        firmware["Firmware samples"]
        swift_bin["Swift binaries"]
        go_bin["Go binaries"]
        gameboy_rom["Game Boy ROMs"]
        crypto_samples["Crypto-enabled samples"]
    end
    
    subgraph "Script_Testing"
        binwalk_test["binwalk.py testing"]
        yara_test["yara.py testing"]
        swift_test["swift_demangler.py testing"]
        golang_test["golang_renamer.py testing"]
        gameboy_test["export_gameboy_rom.py testing"]
    end
    
    subgraph "Ghidra_Integration"
        bookmarks["Bookmark creation"]
        comments["Comment addition"]
        renaming["Function renaming"]
        export["File export"]
    end
    
    firmware --> binwalk_test
    crypto_samples --> yara_test
    swift_bin --> swift_test
    go_bin --> golang_test
    gameboy_rom --> gameboy_test
    
    binwalk_test --> bookmarks
    yara_test --> comments
    swift_test --> renaming
    golang_test --> renaming
    gameboy_test --> export
```

**Script Testing Integration Flow**

Sources: System architecture analysis patterns, Ghidra integration layer

## Code Organization Patterns

### Script Structure Standards

All scripts follow consistent patterns for Ghidra integration:

| Component | Purpose | Implementation Pattern |
|-----------|---------|----------------------|
| **Imports** | External tool integration | `from ghidra_ninja_helpers import` |
| **Tool Detection** | Validate external dependencies | PATH resolution and version checks |
| **Analysis Logic** | Core functionality | Tool-specific processing routines |
| **Ghidra Integration** | Result annotation | Bookmark/comment/rename operations |

### Helper Module Usage

The `ghidra_ninja_helpers.py` module provides shared functionality:

- Path resolution for external tools
- Common error handling patterns  
- Ghidra API integration utilities
- Standardized output formatting

Sources: Helper module architectural patterns, script integration analysis

## Contributing Guidelines

### Development Environment Verification

Before contributing, verify the development environment meets requirements:

1. **Tool Availability**: Confirm all external tools are accessible via PATH
2. **Ghidra Compatibility**: Test scripts in target Ghidra version
3. **Sample Testing**: Validate functionality with appropriate binary samples
4. **Code Consistency**: Follow existing patterns in script structure

### Repository Maintenance

The project maintains development artifacts through version control exclusions:

- Python compiled files (`*.py.class`) are excluded via `.gitignore`
- System-specific files (`.DS_Store`) are excluded via `.gitignore`
- External tool outputs should not be committed to repository

Sources: [.gitignore:1-3](), repository maintenance patterns

### Code Quality Standards

Development contributions should maintain consistency with existing codebase:

- Follow established import patterns for helper modules
- Implement consistent error handling for external tool failures
- Maintain standardized Ghidra annotation patterns
- Include appropriate inline documentation for complex analysis logic

Sources: Code organization patterns, script integration standards

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document describes the licensing terms that govern the use, modification, and distribution of the Ghidra Ninja scripts collection. It explains the legal obligations and permissions that apply to users and contributors of this codebase.

For information about setting up a development environment and contributing code, see [Development Environment](#5.1).

## License Overview

The Ghidra Ninja scripts repository is licensed under the GNU General Public License version 3 (GPL v3), as specified in [LICENSE:1-675](). This is a copyleft free software license that ensures the code remains free and open source while requiring derivative works to maintain the same licensing terms.

### License Compatibility with Ghidra Environment

```mermaid
graph TB
    subgraph "Ghidra Platform"
        GhidraCore["Ghidra Core<br/>(Apache 2.0)"]
        GhidraAPI["Ghidra Script API<br/>(Apache 2.0)"]
        ScriptManager["Script Manager<br/>(Apache 2.0)"]
    end
    
    subgraph "Ghidra Ninja Scripts"
        GNScripts["ghidra_scripts/*.py<br/>(GPL v3)"]
        LICENSE_FILE["LICENSE<br/>(GPL v3 Full Text)"]
        Helpers["ghidra_ninja_helpers.py<br/>(GPL v3)"]
        YaraRules["yara-crypto.yar<br/>(GPL v3)"]
    end
    
    subgraph "External Tools"
        ExternalBin["binwalk, yara, swift<br/>(Various Licenses)"]
    end
    
    GhidraAPI --> GNScripts
    ScriptManager --> GNScripts
    GNScripts --> Helpers
    GNScripts --> YaraRules
    GNScripts -.->|"subprocess calls"| ExternalBin
    
    LICENSE_FILE -.->|"governs"| GNScripts
    LICENSE_FILE -.->|"governs"| Helpers  
    LICENSE_FILE -.->|"governs"| YaraRules
```

**Sources:** [LICENSE:1-675]()

## Key License Terms and Obligations

### Permissions Granted

The GPL v3 license grants users several fundamental freedoms as outlined in [LICENSE:22-27]():

| Permission | Description | Code Impact |
|------------|-------------|-------------|
| **Use** | Run the scripts for any purpose | Execute any `.py` file in the repository |
| **Study** | Examine and understand the code | Access to all source files |
| **Modify** | Change the scripts to suit your needs | Edit any script or helper module |
| **Distribute** | Share copies with others | Redistribute original or modified versions |

### Distribution Requirements

When distributing the Ghidra Ninja scripts, either in original or modified form, the GPL v3 imposes specific obligations as detailed in [LICENSE:196-207]():

```mermaid
flowchart TD
    DistributionEvent["Distribution Event<br/>(Sharing Scripts)"]
    
    subgraph "Required Actions"
        CopyrightNotice["Include Copyright Notice<br/>(LICENSE file)"]
        SourceCode["Provide Source Code<br/>(All .py files)"]
        LicenseTerms["Include License Terms<br/>(GPL v3 text)"]
        ModificationNotice["Mark Modifications<br/>(if changed)"]
    end
    
    subgraph "Permitted Methods"
        PhysicalMedia["Physical Distribution<br/>(USB, CD, etc.)"]
        NetworkAccess["Network Server<br/>(HTTP, FTP, etc.)"]
        WrittenOffer["Written Source Offer<br/>(3+ year commitment)"]
    end
    
    DistributionEvent --> CopyrightNotice
    DistributionEvent --> SourceCode
    DistributionEvent --> LicenseTerms
    DistributionEvent --> ModificationNotice
    
    SourceCode --> PhysicalMedia
    SourceCode --> NetworkAccess
    SourceCode --> WrittenOffer
```

**Sources:** [LICENSE:196-207](), [LICENSE:208-243](), [LICENSE:245-295]()

### Modification and Derivative Works

The GPL v3 defines specific requirements for modified versions as specified in [LICENSE:208-234]():

#### Required Modifications Notices

When modifying any script file (e.g., `binwalk.py`, `yara.py`, `swift_demangler.py`), you must:

1. **Add prominent modification notices** indicating changes and dates [LICENSE:214-216]()
2. **Maintain GPL v3 license statements** in modified files [LICENSE:217-221]()
3. **License the entire work under GPL v3** including any new components [LICENSE:222-228]()

#### Interactive User Interface Requirements

If modified scripts include interactive user interfaces, they must display appropriate legal notices as required by [LICENSE:230-233]():

```mermaid
graph LR
    subgraph "Script Execution Context"
        InteractiveMode["Interactive Mode<br/>(user input prompts)"]
        UIElements["User Interface Elements<br/>(dialogs, menus)"]
    end
    
    subgraph "Required Legal Notices"
        CopyrightDisplay["Copyright Notice Display"]
        WarrantyDisclaimer["No Warranty Statement"]
        LicenseReference["GPL v3 License Reference"]
    end
    
    InteractiveMode --> CopyrightDisplay
    UIElements --> WarrantyDisclaimer
    UIElements --> LicenseReference
```

**Sources:** [LICENSE:230-233]()

## Warranty and Liability Disclaimers

The GPL v3 includes explicit warranty disclaimers and liability limitations in [LICENSE:589-620]():

### No Warranty Provision

The license states that the Ghidra Ninja scripts are provided "AS IS" without warranty [LICENSE:591-598]():

- **No guarantee of functionality** for any specific purpose
- **No warranty of merchantability** or fitness
- **User assumes all risks** related to script quality and performance
- **User responsible for costs** of any necessary servicing or correction

### Limitation of Liability

Contributors and distributors have limited liability as specified in [LICENSE:600-610]():

- **No liability for damages** from script use or inability to use
- **No responsibility for data loss** or corruption
- **No liability for third-party losses** or program failures
- **Protection applies even with** advance notice of potential damages

**Sources:** [LICENSE:589-620]()

## Patent and Legal Protections

### Patent License Grant

The GPL v3 includes patent protections as outlined in [LICENSE:471-538]():

```mermaid
graph TB
    subgraph "Patent Protection Mechanism"
        Contributor["Code Contributor"]
        PatentClaims["Essential Patent Claims<br/>(related to contribution)"]
        AutomaticGrant["Automatic Patent License<br/>(non-exclusive, worldwide)"]
        Recipients["All Script Recipients"]
    end
    
    subgraph "License Scope"
        MakeUse["Make and Use Rights"]
        Modify["Modification Rights"] 
        Distribute["Distribution Rights"]
        Propagate["Propagation Rights"]
    end
    
    Contributor --> PatentClaims
    PatentClaims --> AutomaticGrant
    AutomaticGrant --> Recipients
    
    Recipients --> MakeUse
    Recipients --> Modify
    Recipients --> Distribute
    Recipients --> Propagate
```

**Sources:** [LICENSE:471-538]()

### Anti-Circumvention Protections

The license includes protections against technological measures restrictions [LICENSE:179-193]():

- Scripts cannot be part of **effective technological measures**
- Contributors **waive legal power** to forbid circumvention
- **No restrictions on modification** as means of enforcement
- Protection applies to **WIPO copyright treaty** compliance

**Sources:** [LICENSE:179-193]()

## License Compliance in Practice

### For Script Users

When using the Ghidra Ninja scripts in your reverse engineering workflow:

- **No additional obligations** for private use and modification
- **Must include license** when sharing scripts with others
- **Cannot impose additional restrictions** on recipients
- **Must provide source code** with any distributed copies

### For Contributors

When contributing code to the repository:

- **All contributions** automatically licensed under GPL v3
- **Must have rights** to license contributed code
- **Cannot add incompatible license terms** to contributions
- **Responsible for patent licensing** of essential claims

### For Commercial Use

The GPL v3 permits commercial use with specific requirements:

- **Can charge fees** for distribution and support services
- **Must provide source code** to commercial recipients  
- **Cannot restrict recipient rights** through additional agreements
- **Must maintain GPL v3 licensing** for all distributed copies

**Sources:** [LICENSE:34-38](), [LICENSE:205-207](), [LICENSE:463-469]()