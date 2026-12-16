# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vipermonkey/core/__init__.py](vipermonkey/core/__init__.py)

</details>



This document provides a technical overview of ViperMonkey, a specialized VBA emulation engine for analyzing and deobfuscating malicious VBA macros in Microsoft Office documents. ViperMonkey parses VBA code, emulates its execution, and extracts indicators of compromise (IOCs) and malicious behaviors for malware analysis purposes.

For installation and basic usage instructions, see [Installation and Setup](#1.1) and [Basic Usage](#1.2). For detailed information about the core processing pipeline, see [Processing Pipeline](#2.1). For VBA language implementation details, see [VBA Language Implementation](#3).

## System Architecture

ViperMonkey follows a layered architecture with distinct processing phases and specialized components for different aspects of VBA analysis.

### High-Level Component Architecture

```mermaid
graph TB
    CLI[vmonkey.py<br/>"Command Line Interface"]
    VIPER[ViperMonkey<br/>"Main Engine Class"]
    
    subgraph "Data Extraction Layer"
        OLE[read_ole_fields.py<br/>"OLE Field Extraction"]
        EXCEL[excel.py<br/>"Excel Processing"]
        META[meta.py<br/>"Document Metadata"]
    end
    
    subgraph "Code Processing Layer"  
        STRIP[strip_lines.py<br/>"Code Preprocessing"]
        STMT[statements.py<br/>"VBA Statement Parser"]
        EXPR[expressions.py<br/>"Expression Evaluator"]
    end
    
    subgraph "Execution Engine"
        CONTEXT[vba_context.py<br/>"Context Manager"]
        VBAOBJ[vba_object.py<br/>"Core Evaluator"]
        LIB[vba_library.py<br/>"VBA Function Library"]
    end
    
    subgraph "Support Systems"
        MODULES[modules.py<br/>"Module Structure"]
        PROC[procedures.py<br/>"Sub/Function Handling"]
        UTILS[utils.py<br/>"Utilities"]
    end
    
    CLI --> VIPER
    VIPER --> OLE
    VIPER --> EXCEL
    VIPER --> META
    OLE --> STRIP
    EXCEL --> STRIP
    STRIP --> STMT
    STRIP --> EXPR
    STMT --> CONTEXT
    EXPR --> CONTEXT
    CONTEXT --> VBAOBJ
    VBAOBJ --> LIB
    MODULES --> VIPER
    PROC --> CONTEXT
    UTILS --> VIPER
```

**Sources:** [vipermonkey/core/__init__.py:1-798](), [README.md:1-324]()

### Main Processing Pipeline

```mermaid
flowchart TD
    INPUT[/"Office Document or VBA File"/]
    DETECT[filetype.is_office_file<br/>"File Type Detection"]
    
    subgraph "Data Extraction"
        OLEEXT[read_ole_fields.pull_urls_office97<br/>"OLE Field Extraction"]
        EXCELEXT[excel.pull_cells_workbook<br/>"Excel Cell Extraction"]  
        METAEXT[FakeMeta<br/>"Metadata Processing"]
    end
    
    subgraph "Code Processing"
        PREPROCESS[vba_collapse_long_lines<br/>"Line Normalization"]
        PARSE[module.parseString<br/>"VBA Grammar Parsing"]
        COMPILE[ViperMonkey.add_compiled_module<br/>"Module Compilation"]
    end
    
    subgraph "Execution"
        SETUPCTX[Context.__init__<br/>"Context Initialization"]
        TRACE[ViperMonkey.trace<br/>"Emulation Engine"]
        ENTRYPTS["Entry Point Detection<br/>AutoOpen, Document_Open, etc."]
    end
    
    subgraph "Output Generation"
        ACTIONS[/"Actions & IOCs"/]
        FILES[/"Dropped Files"/]  
        REPORTS[/"JSON Reports"/]
    end
    
    INPUT --> DETECT
    DETECT --> OLEEXT
    DETECT --> EXCELEXT
    DETECT --> METAEXT
    
    OLEEXT --> PREPROCESS
    EXCELEXT --> PREPROCESS
    METAEXT --> PREPROCESS
    
    PREPROCESS --> PARSE
    PARSE --> COMPILE
    COMPILE --> SETUPCTX
    SETUPCTX --> TRACE
    TRACE --> ENTRYPTS
    
    ENTRYPTS --> ACTIONS
    ENTRYPTS --> FILES
    ENTRYPTS --> REPORTS
```

**Sources:** [vipermonkey/core/__init__.py:218-379](), [vipermonkey/core/__init__.py:542-737]()

## Core Engine Components

### ViperMonkey Main Engine

The `ViperMonkey` class serves as the primary orchestrator, managing the complete analysis workflow from file input to result generation.

| Component | File | Primary Responsibilities |
|-----------|------|-------------------------|
| `ViperMonkey` | `vipermonkey/core/__init__.py` | Main engine coordination, module management, entry point detection |
| `trace()` | `vipermonkey/core/__init__.py:542-737` | Execution orchestration, context setup, entry point emulation |
| `add_module()` | `vipermonkey/core/__init__.py:362-379` | VBA code parsing and module compilation |
| `eval()` | `vipermonkey/core/__init__.py:738-755` | Single expression evaluation |

**Sources:** [vipermonkey/core/__init__.py:215-798]()

### Entry Point Detection System

ViperMonkey automatically identifies and executes VBA entry points through multiple detection mechanisms:

```mermaid
graph TD
    TRACE[ViperMonkey.trace]
    
    subgraph "Standard Entry Points"
        AUTO[/"autoopen, document_open<br/>autoclose, document_close<br/>auto_open, autoexec"/]
        WORK[/"workbook_open, workbook_activate<br/>workbook_close, main"/]
    end
    
    subgraph "Callback Entry Points" 
        CALLBACKS[/"_Activate, _Calculate, _Change<br/>_Click, _Initialize<br/>_BeforeNavigate2, etc."/]
    end
    
    subgraph "Heuristic Entry Points"
        ZEROSUB[/"Zero-argument Subroutines"/]
    end
    
    TRACE --> AUTO
    TRACE --> WORK  
    TRACE --> CALLBACKS
    TRACE --> ZEROSUB
    
    AUTO --> EXEC[Context.eval<br/>"Execute Entry Point"]
    WORK --> EXEC
    CALLBACKS --> EXEC
    ZEROSUB --> EXEC
```

**Sources:** [vipermonkey/core/__init__.py:262-268](), [vipermonkey/core/__init__.py:273-307](), [vipermonkey/core/__init__.py:677-737]()

### File Type and Data Extraction

ViperMonkey supports multiple input formats with specialized extraction mechanisms:

| File Type | Detection Method | Extraction Components |
|-----------|------------------|----------------------|
| Office Documents | `filetype.is_office_file()` | `read_ole_fields.py`, OLE processing |
| Excel Files | File extension + format detection | `excel.py`, cell data extraction |
| VBScript Files | Non-Office file detection | Direct VBA parsing |

The engine automatically configures line endings and library constants based on file type:
- Office files use `\n` (olevba standard)  
- VBScript files use `\r\n` and set `vba_library.VBA_LIBRARY['vbCrLf'] = '\r\n'`

**Sources:** [vipermonkey/core/__init__.py:232-249](), [vipermonkey/core/__init__.py:144-179](), [vipermonkey/core/__init__.py:181-211]()

### Module and Global Management

The engine maintains comprehensive state for VBA modules, functions, and variables:

```mermaid
graph LR
    MODULE[Module<br/>"Parsed VBA Module"]
    
    subgraph "Global Storage"
        GLOBALS[ViperMonkey.globals<br/>"Functions & Variables"]
        EXTERNALS[ViperMonkey.externals<br/>"External Functions"] 
        DOCVARS[ViperMonkey.doc_vars<br/>"Document Variables"]
    end
    
    MODULE --> SUBS[m.subs<br/>"Subroutines"]
    MODULE --> FUNCS[m.functions<br/>"Functions"]
    MODULE --> EXTFUNCS[m.external_functions<br/>"External Functions"]
    MODULE --> VARS[m.global_vars<br/>"Global Variables"]
    
    SUBS --> GLOBALS
    FUNCS --> GLOBALS
    EXTFUNCS --> EXTERNALS
    VARS --> GLOBALS
    DOCVARS --> GLOBALS
```

**Sources:** [vipermonkey/core/__init__.py:319-361](), [vipermonkey/core/__init__.py:224-257]()

## Analysis Capabilities

### IOC and Artifact Extraction

ViperMonkey extracts multiple categories of security-relevant information:

| Artifact Type | Extraction Method | Storage Location |
|---------------|-------------------|------------------|
| URLs | `read_ole_fields.pull_urls_office97()` | Intermediate IOCs |
| Excel URLs | `pull_urls_excel_sheets()` | Intermediate IOCs |
| Base64 Data | `pull_b64_excel_sheets()` | Intermediate IOCs |
| Dropped Files | Emulation file operations | `{filename}_artifacts/` |
| Shell Code | Process injection detection | Intermediate IOCs |

### Document Content Integration

The engine populates execution context with document content accessible to VBA code:

- Document text: `ActiveDocument.Content.Text`, `ThisDocument.Range.Text`
- Document structure: `ActiveDocument.Paragraphs`, `ActiveDocument.Words`  
- Document metadata: `ActiveDocument.Comments`, character counts
- Excel data: Cell values, worksheet integration

**Sources:** [vipermonkey/core/__init__.py:559-646](), [vipermonkey/core/__init__.py:648-660]()

### External Function Fingerprinting

ViperMonkey analyzes called external functions for malware classification through the `_get_external_funcs()` method, which:

1. Identifies all function calls via `function_call_visitor`
2. Catalogs local function definitions via `function_defn_visitor`
3. Tracks variable definitions via `var_defn_visitor`
4. Resolves function imports via `function_import_visitor`
5. Filters local functions/variables to isolate external calls

**Sources:** [vipermonkey/core/__init__.py:504-540]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/dockermonkey.sh](docker/dockermonkey.sh)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page covers the installation of ViperMonkey, including system requirements, dependencies, and multiple installation methods. ViperMonkey is a Python-based VBA emulation engine that can be installed via pip, from source, or using Docker containers.

For information about using ViperMonkey after installation, see [Basic Usage](#1.2). For advanced Docker deployment scenarios, see [Docker Deployment](#7.1). For development setup and API usage, see [Development and API Usage](#7.2).

## Installation Methods

ViperMonkey supports three primary installation methods, each suited for different use cases and environments.

### Installation Methods Overview

```mermaid
flowchart TD
    A["User Needs"] --> B{"Installation Method"}
    
    B --> C["pip install<br/>(Recommended)"]
    B --> D["Source Installation<br/>(Development)"]
    B --> E["Docker Container<br/>(Isolation)"]
    
    C --> F["pip install vipermonkey"]
    C --> G["pip install -e ."]
    
    D --> H["git clone repository"]
    D --> I["python setup.py install"]
    
    E --> J["dockermonkey.sh script"]
    E --> K["haroldogden/vipermonkey image"]
    
    F --> L["Console Scripts Available"]
    G --> L
    I --> L
    J --> M["Containerized Analysis"]
    
    L --> N["vmonkey command"]
    L --> O["vbashell command"]
    
    M --> P["Isolated VBA Analysis"]
```

Sources: [setup.py:5-12](), [docker/dockermonkey.sh:1-92]()

### Method 1: Installation via pip (Recommended)

The recommended installation method uses Python's package manager pip. This method automatically handles dependencies and creates console scripts.

#### Install from PyPI
```bash
pip install vipermonkey
```

#### Install from Source (Development Mode)
```bash
git clone https://github.com/decalage2/ViperMonkey.git
cd ViperMonkey
pip install -e .
```

The `-e` flag installs in "editable" mode, allowing you to modify the source code while keeping the package installed. This approach is recommended for development or when you need the latest features.

Sources: [setup.py:5-12]()

### Method 2: Traditional Source Installation

For environments where pip is not available or for manual installation:

```bash
git clone https://github.com/decalage2/ViperMonkey.git
cd ViperMonkey
python setup.py install
```

Sources: [setup.py:9-10]()

### Method 3: Docker Container

ViperMonkey provides a containerized solution for isolated malware analysis using the `dockermonkey.sh` script.

#### Docker Installation Flow

```mermaid
flowchart TD
    A["dockermonkey.sh FILE"] --> B["Check Docker Status"]
    B --> C["Pull haroldogden/vipermonkey:latest"]
    C --> D["Create Container Instance"]
    D --> E["Copy Analysis File"]
    E --> F["Disable Network Access"]
    F --> G["Start LibreOffice Listener"]
    G --> H["Execute vmonkey Analysis"]
    H --> I["Extract Results & Artifacts"]
    I --> J["Cleanup Container"]
    
    K["Optional: JSON Output"] --> H
    L["Optional: Entry Point"] --> H
```

Sources: [docker/dockermonkey.sh:29-91]()

#### Docker Usage Examples

Basic analysis:
```bash
./docker/dockermonkey.sh malicious_document.docm
```

With JSON output:
```bash
./docker/dockermonkey.sh malicious_document.docm analysis_report.json
```

With custom entry point:
```bash
./docker/dockermonkey.sh malicious_document.docm -i AutoOpen
```

Sources: [docker/dockermonkey.sh:3-8](), [docker/dockermonkey.sh:62-75]()

## Dependencies and Requirements

ViperMonkey has specific dependency requirements that are critical for proper operation.

### Core Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `oletools` | `>= 0.56.1` | OLE file processing |
| `olefile` | (latest) | Legacy OLE file support |
| `pyparsing` | `== 2.2.0` | VBA grammar parsing |
| `unidecode` | `== 1.2.0` | Unicode text processing |
| `xlrd` | (latest) | Excel file reading |
| `prettytable` | (latest) | Formatted output display |
| `colorlog` | (latest) | Colored logging output |
| `colorama` | (latest) | Cross-platform colored output |
| `regex` | (conditional) | Advanced regex operations |

Sources: [setup.py:51-64](), [requirements.txt:1-12]()

### Platform-Specific Dependencies

```mermaid
flowchart TD
    A["Platform Detection"] --> B{"PyPy + Windows?"}
    
    B -->|Yes| C["Skip regex package<br/>(Installation Issues)"]
    B -->|No| D["Install regex package<br/>(Full Functionality)"]
    
    E["Dependencies Resolution"] --> F["oletools >= 0.56.1<br/>(Antivirus Compatibility)"]
    E --> G["pyparsing == 2.2.0<br/>(Memory Error Prevention)"]
    E --> H["unidecode == 1.2.0<br/>(Stable Unicode Handling)"]
    
    F --> I["Installation Complete"]
    G --> I
    H --> I
    C --> I
    D --> I
```

Sources: [setup.py:62-63](), [requirements.txt:10-11](), [setup.py:52-53](), [setup.py:59]()

### Critical Version Constraints

Several dependencies have specific version constraints due to compatibility issues:

- **pyparsing 2.2.0**: Version 2.4.0+ triggers memory errors on certain samples
- **oletools >= 0.56.1**: Earlier versions required cryptography (PyPy incompatible) and triggered antivirus false positives
- **unidecode 1.2.0**: Ensures stable Unicode text processing
- **regex (conditional)**: Skipped on PyPy+Windows due to installation issues

Sources: [setup.py:59](), [setup.py:52-53](), [requirements.txt:6]()

## Console Scripts and Entry Points

After installation, ViperMonkey provides two console commands accessible from any directory.

### Entry Points Configuration

```mermaid
flowchart LR
    A["setup.py entry_points"] --> B["vmonkey command"]
    A --> C["vbashell command"]
    
    B --> D["vipermonkey.vmonkey:main"]
    C --> E["vipermonkey.vbashell:main"]
    
    D --> F["Primary Analysis Interface"]
    E --> G["Interactive VBA Shell"]
    
    H["Console Scripts Created"] --> B
    H --> C
```

Sources: [setup.py:35-40]()

### Available Commands

| Command | Module Path | Purpose |
|---------|-------------|---------|
| `vmonkey` | `vipermonkey.vmonkey:main` | Primary VBA analysis tool |
| `vbashell` | `vipermonkey.vbashell:main` | Interactive VBA emulation shell |

Sources: [setup.py:37-38]()

## Installation Verification

After installation, verify that ViperMonkey is properly configured:

### Command Availability Test
```bash
# Check if commands are available
which vmonkey
which vbashell

# Test basic functionality
vmonkey --help
vbashell --help
```

### Dependency Verification
```bash
# Check Python imports
python -c "import vipermonkey; print('ViperMonkey imported successfully')"
python -c "import vipermonkey.core; print('Core modules available')"
```

### Docker Environment Verification
```bash
# Test Docker setup
./docker/dockermonkey.sh -h

# Verify Docker daemon
docker ps
```

Sources: [docker/dockermonkey.sh:3-9](), [docker/dockermonkey.sh:21-27]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vipermonkey/vmonkey.py](vipermonkey/vmonkey.py)

</details>



This page covers how to use ViperMonkey from the command line to analyze VBA macros in Office documents. It focuses on the `vmonkey` command-line tool and its various options for controlling analysis behavior. For information about using ViperMonkey as a Python library, see [Development and API Usage](#7.2). For installation instructions, see [Installation and Setup](#1.1).

## Command-Line Interface Overview

ViperMonkey's primary interface is the `vmonkey` command-line tool, implemented in the `main()` function. The basic syntax follows this pattern:

```bash
vmonkey [options] <filename> [filename2 ...]
```

The tool processes Microsoft Office files containing VBA macros and outputs analysis results including extracted IOCs, executed actions, and dropped artifacts.

```mermaid
flowchart TD
    A["User Command Line"] --> B["main()"]
    B --> C["optparse.OptionParser"]
    C --> D["xglob.iter_files()"]
    D --> E{"scan_expressions?"}
    E -->|Yes| F["process_file_scanexpr()"]
    E -->|No| G["process_file()"]
    F --> H["Output Results"]
    G --> H
    
    G --> I["_process_file()"]
    I --> J["VBA_Parser()"]
    I --> K["parse_streams()"]
    I --> L["vm.trace()"]
    L --> M["_report_analysis_results()"]
```

Sources: [vipermonkey/vmonkey.py:1027-1157]()

## Core Analysis Function

The `process_file()` function serves as the main programmatic interface, accepting multiple parameters to control analysis behavior:

```mermaid
graph TB
    subgraph "process_file() Parameters"
        A["container"] --> B["File Path Resolution"]
        C["filename"] --> B
        D["data"] --> B
        E["strip_useless"] --> F["Code Preprocessing"]
        G["entry_points"] --> H["Emulation Control"]
        I["time_limit"] --> H
        J["verbose"] --> K["Logging Configuration"]
        L["display_int_iocs"] --> M["Output Control"]
        N["tee_log"] --> K
        O["artifact_dir"] --> P["File Dropping"]
        Q["out_file_name"] --> R["JSON Output"]
        S["do_jit"] --> T["Performance Optimization"]
    end
    
    B --> U["_process_file()"]
    F --> U
    H --> U
    K --> U
    M --> U
    P --> U
    R --> U
    T --> U
```

Sources: [vipermonkey/vmonkey.py:378-511]()

## Essential Command-Line Options

### Performance and Parsing Options

| Option | Function | Purpose |
|--------|----------|---------|
| `-s, --strip` | `strip_useless_code` | Remove unused VBA code before parsing |
| `-j, --jit` | `do_jit` | Enable JIT compilation of VB loops to Python |
| `-l, --loglevel` | Logging level | Control verbosity (debug/info/warning/error/critical) |

The `strip_useless_code` option calls `core.strip_lines.strip_useless_code()` to optimize VBA code before parsing, significantly improving performance on complex documents.

### Analysis Control Options

| Option | Function | Purpose |
|--------|----------|---------|
| `-i, --init` | `entry_points` | Specify custom entry point function names |
| `-t, --time-limit` | `time_limit` | Set emulation time limit in minutes |
| `-e` | `scan_expressions` | Extract and evaluate constant expressions only |

The `entry_points` parameter allows targeting specific VBA functions rather than standard auto-run functions like `AutoOpen` or `Document_Open`.

Sources: [vipermonkey/vmonkey.py:1058-1092]()

## Output and Reporting Options

### IOC and Artifact Extraction

```bash
# Display intermediate IOCs found during emulation
vmonkey --iocs sample.doc

# Save results to JSON file
vmonkey -o results.json sample.doc

# Enable log file output with size cap
vmonkey --tee-log --tee-bytes 1048576 sample.doc
```

The `display_int_iocs` flag controls whether `core.vba_context.intermediate_iocs` are reported in the final output.

```mermaid
flowchart TD
    A["Analysis Input"] --> B["vm.trace()"]
    B --> C["core.vba_context"]
    C --> D["intermediate_iocs"]
    C --> E["actions"]
    C --> F["external_funcs"]
    C --> G["shellcode_data"]
    
    D --> H["_remove_duplicate_iocs()"]
    E --> I["dump_actions()"]
    F --> J["VBA Builtins Called"]
    G --> K["Shell Code Bytes"]
    
    H --> L["Final Report"]
    I --> L
    J --> L
    K --> L
    
    L --> M{"out_file_name?"}
    M -->|Yes| N["JSON Output"]
    M -->|No| O["Console Output"]
```

Sources: [vipermonkey/vmonkey.py:639-742]()

## Typical Usage Patterns

### Basic Malware Analysis

```bash
# Recommended basic analysis with performance optimizations
pypy vmonkey.py -s --jit sample.doc

# Analysis with IOC extraction and reduced logging
vmonkey -s --jit --iocs -l warning suspicious_file.xlsm

# Time-limited analysis with JSON output
vmonkey -s --jit -t 5 -o analysis_results.json sample.pptm
```

### Advanced Analysis Scenarios

```bash
# Start emulation from custom function
vmonkey -s -i "CustomStartFunction" sample.doc

# Multiple entry points
vmonkey -s -i "Func1,Func2,Func3" sample.doc

# Expression scanning only (no emulation)
vmonkey -e sample.doc
```

The `process_file_scanexpr()` function handles expression-only analysis, using `core.scan_expressions()` to evaluate obfuscated expressions without full emulation.

Sources: [vipermonkey/vmonkey.py:939-1013]()

## File Processing Pipeline

The command-line interface processes files through several stages:

```mermaid
flowchart TD
    A["xglob.iter_files()"] --> B["File Discovery"]
    B --> C{"Container File?"}
    C -->|Yes| D["Extract from ZIP/Archive"]
    C -->|No| E["Direct File Access"]
    
    D --> F["process_file()"]
    E --> F
    
    F --> G["_get_vba_parser()"]
    G --> H["VBA_Parser creation"]
    H --> I["vba.detect_vba_macros()"]
    
    I --> J{"VBA Found?"}
    J -->|Yes| K["parse_streams()"]
    J -->|No| L["No VBA macros found"]
    
    K --> M["core.ViperMonkey()"]
    M --> N["vm.trace()"]
    N --> O["_report_analysis_results()"]
```

The `xglob.iter_files()` function handles file discovery with support for wildcards, recursive directory scanning, and password-protected ZIP archives through the `-z` and `-f` options.

Sources: [vipermonkey/vmonkey.py:1112-1137](), [vipermonkey/vmonkey.py:549-578]()

## Error Handling and Limitations

The tool includes several error handling mechanisms:

- **Memory Management**: `MemoryError` exceptions trigger exit code 137 for memory issues
- **Timeout Handling**: `core.vba_object.limits_exceeded()` enforces time limits
- **Parsing Errors**: `pyparsing.ParseException` errors are caught and reported
- **File Access**: `FileOpenError` exceptions handle unsupported file formats

The `core.vba_object.max_emulation_time` variable controls overall analysis timeouts when set via the `-t` option.

Sources: [vipermonkey/vmonkey.py:920-937](), [vipermonkey/vmonkey.py:797-799]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/__init__.py](vipermonkey/core/__init__.py)
- [vipermonkey/vmonkey.py](vipermonkey/vmonkey.py)

</details>



This document explains the high-level system design and core architectural components of ViperMonkey. It covers the main processing pipeline, core engine structure, and how the various subsystems interact to parse and emulate VBA macros. For detailed information about specific language parsing components, see [VBA Language Implementation](#3). For information about the function emulation subsystem, see [VBA Function Emulation](#4).

## System Overview

ViperMonkey follows a layered architecture that processes Office documents and VBScript files through distinct stages: file parsing, VBA code extraction, AST generation, and dynamic emulation. The system is designed around a central `ViperMonkey` engine class that orchestrates the analysis workflow.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["vmonkey.py<br/>process_file()"]
        API["Programmatic Interface"]
    end
    
    subgraph "File Processing Layer"  
        PARSER["VBA_Parser<br/>(oletools)"]
        EXTRACTOR["Code Extraction<br/>parse_streams()"]
        FILTER["VBA Filtering<br/>filter_vba()"]
    end
    
    subgraph "Core Analysis Engine"
        VM["ViperMonkey<br/>Core Engine"]
        CONTEXT["Context<br/>Execution State"]
        MODULES["Module Management<br/>add_compiled_module()"]
    end
    
    subgraph "Language Processing"
        GRAMMAR["VBA Grammar<br/>module.parseString()"]
        AST["AST Generation"]
        EMULATION["Dynamic Emulation<br/>trace()"]
    end
    
    subgraph "Output Generation"
        ACTIONS["Action Recording"]
        IOCS["IOC Extraction"] 
        REPORTS["JSON Reports"]
    end
    
    CLI --> PARSER
    API --> PARSER
    PARSER --> EXTRACTOR
    EXTRACTOR --> FILTER
    FILTER --> VM
    VM --> CONTEXT
    VM --> MODULES
    MODULES --> GRAMMAR
    GRAMMAR --> AST
    AST --> EMULATION
    EMULATION --> ACTIONS
    EMULATION --> IOCS
    VM --> REPORTS
```

Sources: [vipermonkey/vmonkey.py:379-511](), [vipermonkey/core/__init__.py:215-285]()

## Core Engine Architecture

The `ViperMonkey` class serves as the central orchestrator, managing VBA modules, execution context, and the emulation process. It maintains global state, handles entry point detection, and coordinates between the parsing and emulation subsystems.

```mermaid
graph TB
    subgraph "ViperMonkey Engine"
        VM["ViperMonkey<br/>Main Engine Class"]
        MODULES["modules[]<br/>Parsed VBA Modules"]
        GLOBALS["globals{}<br/>Functions & Variables"]
        EXTERNALS["externals{}<br/>External Function Calls"]
        ACTIONS["actions[]<br/>Recorded Behaviors"]
    end
    
    subgraph "Context Management"
        CTX["Context<br/>Execution Environment"]
        DOCVARS["doc_vars{}<br/>Document Variables"]
        EXCEL["loaded_excel<br/>Spreadsheet Data"]
        META["metadata<br/>Document Properties"]
    end
    
    subgraph "Entry Point Detection"
        AUTO["Auto Entry Points<br/>autoopen, document_open"]
        CALLBACK["Callback Functions<br/>_Activate, _Click, etc"]
        HEURISTIC["Heuristic Detection<br/>Zero-arg Subroutines"]
    end
    
    VM --> MODULES
    VM --> GLOBALS
    VM --> EXTERNALS  
    VM --> ACTIONS
    VM --> CTX
    CTX --> DOCVARS
    CTX --> EXCEL
    CTX --> META
    VM --> AUTO
    VM --> CALLBACK
    VM --> HEURISTIC
```

Sources: [vipermonkey/core/__init__.py:218-268](), [vipermonkey/core/__init__.py:542-737]()

## Processing Pipeline Flow

The analysis pipeline transforms raw Office documents through multiple processing stages, each handled by specialized components that maintain separation of concerns while passing structured data between layers.

```mermaid
flowchart LR
    INPUT["Office Document<br/>or VBScript File"]
    
    subgraph "File Analysis"
        DETECT["File Type Detection<br/>filetype.is_office_file()"]
        OLEPARSE["OLE Parsing<br/>VBA_Parser()"]
        EXTRACT["Macro Extraction<br/>extract_macros()"]
    end
    
    subgraph "Code Processing"
        COLLAPSE["Line Collapse<br/>vba_collapse_long_lines()"]
        FILTER["Code Filtering<br/>filter_vba()"]
        PARSE["Grammar Parsing<br/>module.parseString()"]
    end
    
    subgraph "Engine Setup"
        CREATE["Engine Creation<br/>ViperMonkey()"]
        ADDMOD["Module Addition<br/>add_compiled_module()"]
        SETUP["Context Setup<br/>Context()"]
    end
    
    subgraph "Emulation"
        ENTRY["Entry Point Detection<br/>entry_points[]"]
        TRACE["Dynamic Tracing<br/>trace()"]
        EVAL["Code Evaluation<br/>eval()"]
    end
    
    subgraph "Results"
        ACTIONS["Action Recording<br/>report_action()"]
        IOCS["IOC Collection<br/>intermediate_iocs"]
        OUTPUT["Report Generation<br/>dump_actions()"]
    end
    
    INPUT --> DETECT
    DETECT --> OLEPARSE
    OLEPARSE --> EXTRACT
    EXTRACT --> COLLAPSE
    COLLAPSE --> FILTER
    FILTER --> PARSE
    PARSE --> CREATE
    CREATE --> ADDMOD
    ADDMOD --> SETUP
    SETUP --> ENTRY
    ENTRY --> TRACE
    TRACE --> EVAL
    EVAL --> ACTIONS
    EVAL --> IOCS
    ACTIONS --> OUTPUT
    IOCS --> OUTPUT
```

Sources: [vipermonkey/vmonkey.py:746-937](), [vipermonkey/vmonkey.py:314-339]()

## Module and Context Management

The system manages VBA code organization through a module-based architecture where each parsed VBA module contains functions, subroutines, and global variables that are registered in the engine's global namespace.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Module` | Container for parsed VBA code | `subs{}`, `functions{}`, `global_vars{}` |
| `Context` | Runtime execution environment | `globals{}`, `locals{}`, `report_action()` |
| `ViperMonkey.globals` | Global symbol table | Function and variable resolution |
| `ViperMonkey.externals` | External function registry | DLL function tracking |

The `add_compiled_module()` method integrates parsed modules into the engine by:

1. Registering all subroutines in `globals` dictionary with both original and lowercase keys
2. Registering all functions similarly for case-insensitive lookup  
3. Storing global variables with type information when available
4. Managing external function aliases and true names

Sources: [vipermonkey/core/__init__.py:319-361](), [vipermonkey/core/__init__.py:549-667]()

## Entry Point Detection and Emulation

ViperMonkey uses a multi-tiered approach to identify and execute VBA code entry points, progressing from well-known entry points to heuristic detection when standard methods fail.

```mermaid
graph TD
    START["Start Emulation<br/>trace()"]
    
    subgraph "Tier 1: Loose Statements"
        LOOSE["Execute Module-level Code<br/>module.eval()"]
    end
    
    subgraph "Tier 2: Standard Entry Points"
        AUTO["Standard Auto Functions<br/>autoopen, document_open, etc."]
        CHECK1["Check globals[entry_point]"]
        EXEC1["Execute if Found"]
    end
    
    subgraph "Tier 3: Callback Functions" 
        CALLBACK["Scan for Callback Suffixes<br/>_Activate, _Click, _Change, etc."]
        CHECK2["Check Function Type<br/>isinstance(item, Function|Sub)"]
        EXEC2["Execute Callback"]
    end
    
    subgraph "Tier 4: Heuristic Detection"
        HEURISTIC["Find Zero-Argument Subs<br/>len(item.params) == 0"]
        EXEC3["Execute as Entry Point"]
    end
    
    START --> LOOSE
    LOOSE --> AUTO
    AUTO --> CHECK1
    CHECK1 --> EXEC1
    EXEC1 --> CALLBACK
    CALLBACK --> CHECK2
    CHECK2 --> EXEC2
    EXEC2 --> HEURISTIC
    HEURISTIC --> EXEC3
```

The engine maintains a predefined list of standard entry points in `self.entry_points` and callback suffixes in `self.callback_suffixes`, enabling comprehensive coverage of VBA execution triggers across different Office applications.

Sources: [vipermonkey/core/__init__.py:262-307](), [vipermonkey/core/__init__.py:676-737]()

---

# Page: Processing Pipeline

# Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/statements.py](vipermonkey/core/statements.py)
- [vipermonkey/core/strip_lines.py](vipermonkey/core/strip_lines.py)
- [vipermonkey/vmonkey.py](vipermonkey/vmonkey.py)

</details>



This page describes ViperMonkey's core processing pipeline that transforms Office documents containing VBA macros into actionable security analysis results. The pipeline encompasses the entire flow from initial file input through VBA code extraction, parsing, emulation, and final output generation.

For information about the VBA language implementation details, see [VBA Language Implementation](#3). For details about the emulation context and state management, see [Execution Context and State Management](#2.2).

## Pipeline Overview

ViperMonkey's processing pipeline follows a multi-stage architecture that systematically processes Office documents to extract and analyze malicious VBA behavior. The pipeline is orchestrated primarily through the `process_file()` function and consists of distinct phases for data extraction, code normalization, parsing, emulation, and result generation.

```mermaid
flowchart TD
    subgraph "Input Stage"
        A[Office_Document] --> B["File_Type_Detection"]
        B --> C["VBA_Parser_Creation"]
    end
    
    subgraph "Extraction Stage"
        C --> D["extract_macros()"]
        D --> E["read_ole_fields"]
        D --> F["excel.load_excel()"]
        D --> G["VBA_Code_Streams"]
    end
    
    subgraph "Preprocessing Stage"
        G --> H["strip_lines.strip_useless_code()"]
        H --> I["fix_vba_code()"]
        I --> J["Normalized_VBA_Code"]
    end
    
    subgraph "Parsing Stage"
        J --> K["parse_streams()"]
        K --> L["statements.py_parsing"]
        L --> M["Parsed_Modules"]
    end
    
    subgraph "Emulation Stage"
        M --> N["vm.add_compiled_module()"]
        N --> O["vm.trace()"]
        O --> P["Action_Recording"]
    end
    
    subgraph "Output Stage"
        P --> Q["_report_analysis_results()"]
        Q --> R["JSON_Output"]
        Q --> S["Console_Output"]
        Q --> T["Artifact_Files"]
    end
```

**Pipeline Flow Control and Error Handling**

The pipeline includes comprehensive error handling and flow control mechanisms. Each stage can trigger early termination or fallback behaviors based on analysis results or encountered errors.

Sources: [vipermonkey/vmonkey.py:379-511](), [vipermonkey/vmonkey.py:746-937]()

## Input Processing Stage

The input processing stage handles file type detection, VBA parser creation, and initial validation of Office documents. This stage determines the appropriate extraction strategy based on file format and creates the necessary parser objects.

```mermaid
flowchart LR
    subgraph "File_Input"
        A["process_file()"] --> B["File_Data_Validation"]
        B --> C["_get_vba_parser()"]
    end
    
    subgraph "Parser_Creation"
        C --> D["VBA_Parser()"]
        C --> E["HTA_Detection"]
        E --> F["get_vb_contents_from_hta()"]
    end
    
    subgraph "Content_Detection"
        D --> G["vba.detect_vba_macros()"]
        F --> G
        G --> H["Macro_Validation"]
    end
    
    subgraph "Metadata_Extraction"
        H --> I["olefile.OleFileIO()"]
        I --> J["vm.set_metadata()"]
        H --> K["excel.load_excel()"]
    end
```

**VBA Parser Creation**

The `_get_vba_parser()` function creates an `olevba.VBA_Parser` object that serves as the foundation for all subsequent VBA extraction operations. This function handles both standard Office files and specialized formats like HTA files containing VBScript.

**HTA File Processing**

For HTA files, the system uses `get_vb_contents_from_hta()` to extract VBScript content from HTML script elements using multiple regex patterns to handle various obfuscation techniques.

Sources: [vipermonkey/vmonkey.py:549-578](), [vipermonkey/vmonkey.py:130-188](), [vipermonkey/vmonkey.py:814-843]()

## Code Preprocessing Stage

The preprocessing stage normalizes and optimizes VBA code to improve parsing success rates. This critical stage handles malformed syntax, removes unnecessary code, and applies numerous transformations to make the code more parseable.

```mermaid
flowchart TD
    subgraph "Code_Normalization"
        A["Raw_VBA_Code"] --> B["strip_lines.strip_useless_code()"]
        B --> C["fix_vba_code()"]
    end
    
    subgraph "Syntax_Fixes"
        C --> D["fix_unbalanced_quotes()"]
        C --> E["fix_difficult_code()"]
        C --> F["convert_colons_to_linefeeds()"]
    end
    
    subgraph "Code_Optimization"
        D --> G["strip_comments()"]
        E --> H["collapse_macro_if_blocks()"]
        F --> I["fix_multiple_assignments()"]
    end
    
    subgraph "Final_Processing"
        G --> J["rename_constants()"]
        H --> K["replace_constant_int_inline()"]
        I --> L["Preprocessed_Code"]
        J --> L
        K --> L
    end
```

**Core Preprocessing Functions**

The `strip_useless_code()` function performs comprehensive code analysis to remove statements that don't affect program execution, including unused variable assignments and meaningless function calls. This optimization significantly improves parsing performance.

**Syntax Normalization**

Multiple specialized functions handle common VBA syntax issues:
- `fix_unbalanced_quotes()` repairs malformed string literals
- `convert_colons_to_linefeeds()` breaks multi-statement lines into separate lines
- `fix_difficult_code()` handles non-ASCII characters and complex constructs

**Macro Block Processing**

The `collapse_macro_if_blocks()` function selects the largest conditional compilation block from `#If` statements, since ViperMonkey emulation focuses on a single execution path rather than analyzing all possible compilation branches.

Sources: [vipermonkey/core/strip_lines.py:2159-2563](), [vipermonkey/core/strip_lines.py:1796-2089](), [vipermonkey/core/strip_lines.py:170-252]()

## Parsing Stage

The parsing stage transforms preprocessed VBA code into structured Abstract Syntax Tree (AST) representations using pyparsing grammars. This stage creates executable module objects that can be processed by the emulation engine.

```mermaid
flowchart LR
    subgraph "Stream_Processing"
        A["parse_streams()"] --> B["get_all_local_funcs()"]
        B --> C["parse_stream()"]
    end
    
    subgraph "Module_Parsing"
        C --> D["core.module.parseString()"]
        D --> E["statements.py_Grammar"]
        D --> F["expressions.py_Grammar"]
    end
    
    subgraph "AST_Generation"
        E --> G["Statement_Objects"]
        F --> H["Expression_Objects"]
        G --> I["Module_Object"]
        H --> I
    end
    
    subgraph "Context_Integration"
        I --> J["vm.add_compiled_module()"]
        J --> K["Compiled_Modules"]
    end
```

**Grammar-Based Parsing**

The parsing system uses pyparsing to define VBA language grammars in `statements.py` and `expressions.py`. These grammars create object hierarchies that mirror VBA language constructs, with each parsed element becoming a Python object with an `eval()` method.

**Statement Processing**

The `statements.py` module contains classes for all major VBA statements including `Let_Statement`, `For_Statement`, `If_Statement`, and others. Each statement class implements parsing logic and evaluation methods for emulation.

**Module Compilation**

Successfully parsed VBA streams become `Module` objects that are added to the ViperMonkey execution environment via `vm.add_compiled_module()`. These modules contain all functions, subroutines, and global variables discovered during parsing.

Sources: [vipermonkey/vmonkey.py:314-338](), [vipermonkey/vmonkey.py:190-284](), [vipermonkey/core/statements.py:269-284]()

## Emulation Stage

The emulation stage executes parsed VBA code within a controlled environment to observe malicious behavior and extract indicators of compromise. This stage uses the ViperMonkey execution engine to trace program flow and record significant actions.

```mermaid
flowchart TD
    subgraph "Execution_Setup"
        A["vm.trace()"] --> B["Entry_Point_Detection"]
        B --> C["Auto_Functions"]
        B --> D["Custom_Entry_Points"]
    end
    
    subgraph "Code_Execution"
        C --> E["vba_context.eval()"]
        D --> E
        E --> F["Statement.eval()"]
        F --> G["vba_library_calls"]
    end
    
    subgraph "Action_Recording"
        G --> H["context.report_action()"]
        H --> I["IOC_Collection"]
        I --> J["Artifact_Generation"]
    end
    
    subgraph "State_Management"
        F --> K["Variable_Updates"]
        K --> L["Context_Changes"]
        L --> M["Flow_Control"]
        M --> E
    end
```

**Entry Point Execution**

The emulation engine automatically identifies and executes VBA entry points including `Auto_Open`, `Document_Open`, `Workbook_Open`, and other auto-executing functions. Custom entry points can also be specified via the `-i` command line option.

**Context-Driven Evaluation**

Each VBA statement and expression implements an `eval()` method that executes within a `vba_context` object. This context maintains variable state, function definitions, and tracks program flow throughout execution.

**Action Monitoring**

The emulation process records significant actions through `context.report_action()` calls, capturing file operations, network requests, process creation, and other behaviors indicative of malicious activity.

Sources: [vipermonkey/vmonkey.py:895-904](), [vipermonkey/core/statements.py:380-408](), [vipermonkey/core/statements.py:1042-1340]()

## Output Generation Stage

The final stage processes emulation results to generate comprehensive analysis reports in multiple formats. This stage consolidates recorded actions, extracts IOCs, and produces both human-readable and machine-parseable output.

```mermaid
flowchart LR
    subgraph "Result_Processing"
        A["_report_analysis_results()"] --> B["vm.dump_actions()"]
        B --> C["IOC_Deduplication"]
        C --> D["_remove_duplicate_iocs()"]
    end
    
    subgraph "Output_Formats"
        D --> E["Console_Output"]
        D --> F["JSON_Results"]
        D --> G["Artifact_Files"]
    end
    
    subgraph "Artifact_Handling"
        G --> H["out_dir_creation"]
        H --> I["pull_embedded_pe_files()"]
        I --> J["Dropped_Files"]
    end
    
    subgraph "Analysis_Summary"
        E --> K["Action_Table"]
        F --> L["Structured_Data"]
        J --> M["File_Artifacts"]
    end
```

**Action Reporting**

The `vm.dump_actions()` method formats recorded actions into a human-readable table showing the sequence of malicious behaviors observed during emulation. Actions include function calls, file operations, and network activities.

**IOC Extraction and Deduplication**

The system collects intermediate IOCs (Indicators of Compromise) including base64 strings, URLs, and other suspicious artifacts discovered during analysis. The `_remove_duplicate_iocs()` function eliminates redundant or overlapping indicators.

**Artifact Management**

Dropped files and extracted content are saved to a dedicated artifacts directory. The `pull_embedded_pe_files()` function specifically extracts embedded PE executables for further analysis.

**JSON Output Format**

When requested via the `-o` option, results are serialized to JSON format containing structured data about actions, IOCs, VBA builtins called, and extracted artifacts suitable for automated processing.

Sources: [vipermonkey/vmonkey.py:639-742](), [vipermonkey/vmonkey.py:512-547](), [vipermonkey/vmonkey.py:580-637]()

## Error Handling and Flow Control

Throughout the processing pipeline, ViperMonkey implements comprehensive error handling and flow control mechanisms to ensure robust analysis even when encountering malformed or deliberately obfuscated code.

**Timeout Management**

The system enforces configurable time limits via `core.vba_object.limits_exceeded()` to prevent infinite loops or excessive processing time. When limits are reached, analysis terminates gracefully with partial results.

**Graceful Degradation**

If VBA parsing fails, the system can still extract static IOCs and perform basic analysis. The `display_int_iocs` option allows IOC extraction even without successful code emulation.

**Memory Management**

Out-of-memory conditions are detected and trigger process termination with specific error codes, allowing higher-level systems to handle resource constraints appropriately.

Sources: [vipermonkey/vmonkey.py:921-937](), [vipermonkey/vmonkey.py:218-219](), [vipermonkey/vmonkey.py:280-281]()

---

# Page: Execution Context and State Management

# Execution Context and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/vba_context.py](vipermonkey/core/vba_context.py)
- [vipermonkey/core/vba_object.py](vipermonkey/core/vba_object.py)

</details>



This document explains how ViperMonkey manages execution state and context during VBA macro emulation. The execution context system provides variable scoping, state tracking, resource management, and integration points for the emulation engine.

For information about the core evaluation framework and VBA object model, see [4.2](#4.2). For details about VBA function emulation, see [4.1](#4.1).

## Context Class Architecture

The `Context` class serves as the central state management system for VBA emulation, maintaining execution state, variable scopes, and resource tracking throughout the analysis process.

```mermaid
graph TB
    subgraph "Context Class Structure"
        Context["Context<br/>vipermonkey/core/vba_context.py"]
        
        subgraph "Variable Management"
            Globals["globals<br/>Global Variable Dict"]
            Locals["locals<br/>Local Variable Dict"]
            DocVars["doc_vars<br/>Document Variables"]
            Types["types<br/>Variable Type Mapping"]
        end
        
        subgraph "State Tracking"
            CallStack["call_stack<br/>Function Call Stack"]
            LoopStack["loop_stack<br/>Loop Execution Stack"]
            WithPrefix["with_prefix<br/>With Statement Context"]
            ErrorHandler["error_handler<br/>Error Handler Reference"]
        end
        
        subgraph "Resource Management"
            OpenFiles["open_files<br/>File Handle Dict"]
            ClosedFiles["closed_files<br/>File Content Dict"]
            FileIdMap["file_id_map<br/>File ID Mapping"]
            LoadedExcel["loaded_excel<br/>Excel Workbook"]
        end
        
        subgraph "Integration Points"
            Engine["engine<br/>ViperMonkey Engine Reference"]
            Metadata["metadata<br/>Document Metadata"]
            ExternalFuncs["external_funcs<br/>External Function Calls"]
        end
    end
    
    Context --> Globals
    Context --> Locals
    Context --> DocVars
    Context --> Types
    Context --> CallStack
    Context --> LoopStack
    Context --> WithPrefix
    Context --> ErrorHandler
    Context --> OpenFiles
    Context --> ClosedFiles
    Context --> FileIdMap
    Context --> LoadedExcel
    Context --> Engine
    Context --> Metadata
    Context --> ExternalFuncs
```

Sources: [vipermonkey/core/vba_context.py:161-449]()

## Variable Resolution and Scoping

ViperMonkey implements a hierarchical variable resolution system that mirrors VBA's scoping rules, with support for local variables, global variables, document variables, and VBA library functions.

```mermaid
graph TB
    subgraph "Variable Resolution Flow"
        VarLookup["Variable Lookup Request"]
        
        subgraph "Resolution Order"
            LocalCheck["1. Check locals<br/>context.locals"]
            GlobalCheck["2. Check globals<br/>context.globals"]
            LibCheck["3. Check VBA_LIBRARY<br/>Built-in Functions"]
            DocVarCheck["4. Check doc_vars<br/>Document Variables"]
            ConstCheck["5. Check vba_constants<br/>VBA Constants"]
        end
        
        subgraph "Special Cases"
            CacheCheck["name_cache<br/>Previous Lookups"]
            WithContext["with_prefix<br/>With Statement Context"]
            WildcardCheck["Wildcard Matching<br/>obj.*"]
            TypeSuffix["Variable Suffix<br/>var$, var%"]
        end
        
        VarLookup --> CacheCheck
        CacheCheck --> WithContext
        WithContext --> LocalCheck
        LocalCheck --> GlobalCheck
        GlobalCheck --> LibCheck
        LibCheck --> DocVarCheck
        DocVarCheck --> ConstCheck
        ConstCheck --> WildcardCheck
        WildcardCheck --> TypeSuffix
    end
    
    subgraph "Variable Setting"
        VarSet["Variable Set Request"]
        ScopeDecision["Determine Scope<br/>force_global, force_local, in_procedure"]
        LocalSet["Set in locals"]
        GlobalSet["Set in globals"]
        TypeTracking["Update types dict"]
        
        VarSet --> ScopeDecision
        ScopeDecision --> LocalSet
        ScopeDecision --> GlobalSet
        LocalSet --> TypeTracking
        GlobalSet --> TypeTracking
    end
```

The variable resolution process follows VBA scoping semantics:

| Method | Purpose | Location |
|--------|---------|-----------|
| `get()` | Primary variable lookup with full resolution chain | [vba_context.py:1045-1094]() |
| `_get()` | Core resolution logic with case sensitivity handling | [vba_context.py:897-1006]() |
| `__get()` | Low-level lookup in specific scopes | [vba_context.py:831-896]() |
| `set()` | Variable assignment with scoping rules | [vba_context.py:1335-1577]() |
| `contains()` | Check variable existence | [vba_context.py:1096-1103]() |

Sources: [vipermonkey/core/vba_context.py:831-1103](), [vipermonkey/core/vba_context.py:1335-1577]()

## State Tracking and Control Flow

The context maintains execution state to support VBA control flow constructs, error handling, and procedure calls.

```mermaid
stateDiagram-v2
    [*] --> NormalExecution
    
    NormalExecution --> InProcedure: Function/Sub Call
    NormalExecution --> InLoop: Loop Entry
    NormalExecution --> InWith: With Statement
    NormalExecution --> ErrorState: VBA Error
    
    InProcedure --> NormalExecution: Return/Exit
    InProcedure --> ErrorState: Error in Procedure
    
    InLoop --> InLoop: Loop Iteration
    InLoop --> NormalExecution: Loop Exit
    InLoop --> ErrorState: Error in Loop
    
    InWith --> NormalExecution: End With
    InWith --> InProcedure: Call in With Context
    
    ErrorState --> NormalExecution: Error Handler
    ErrorState --> [*]: Unhandled Error
    
    note right of InProcedure
        curr_func_name
        in_procedure = True
        call_stack tracking
    end note
    
    note right of InLoop
        loop_stack management
        loop_object_stack
        goto_executed tracking
    end note
    
    note right of InWith
        with_prefix
        with_prefix_raw
    end note
    
    note right of ErrorState
        got_error = True
        error_handler reference
        num_general_errors
    end note
```

Key state tracking attributes:

| Attribute | Purpose | Usage |
|-----------|---------|-------|
| `call_stack` | Track function call hierarchy | Recursion detection, debugging |
| `loop_stack` | Nested loop execution state | Loop control, break handling |
| `curr_func_name` | Current executing function | Context awareness |
| `with_prefix` | With statement object reference | Member access resolution |
| `got_error` | VBA error flag | Error handling flow |
| `exit_func` | Function exit flag | Early return handling |

Sources: [vipermonkey/core/vba_context.py:202-275](), [vipermonkey/core/vba_context.py:447-517]()

## File and Resource Management

ViperMonkey simulates VBA file operations by maintaining virtual file handles and tracking file content for dropped file analysis.

```mermaid
graph LR
    subgraph "File Operation Flow"
        OpenReq["open_file(fname, file_id)"]
        WriteReq["write_file(fname, data)"]
        CloseReq["close_file(fname)"]
        DumpReq["dump_file(fname)"]
        
        subgraph "File State Tracking"
            OpenFiles["open_files<br/>{filename: content}"]
            ClosedFiles["closed_files<br/>{filename: final_content}"]
            FileIdMap["file_id_map<br/>{id: filename}"]
        end
        
        subgraph "File Operations"
            ValidateOpen["Check if already open"]
            AppendData["Append data to content"]
            FinalizeContent["Move to closed_files"]
            SaveArtifact["Save to disk if out_dir set"]
        end
        
        OpenReq --> ValidateOpen
        ValidateOpen --> OpenFiles
        WriteReq --> AppendData
        AppendData --> OpenFiles
        CloseReq --> FinalizeContent
        FinalizeContent --> ClosedFiles
        ClosedFiles --> SaveArtifact
        DumpReq --> SaveArtifact
    end
    
    subgraph "Data Type Handling"
        StringData["String Data<br/>Direct append"]
        IntData["Integer Data<br/>Convert to bytes"]
        ListData["List Data<br/>Process each element"]
        HexData["Hex Strings<br/>&H## format"]
    end
```

File operation methods:

| Method | Purpose | Behavior |
|--------|---------|----------|
| `open_file()` | Simulate file opening | Creates entry in `open_files` dict | 
| `write_file()` | Write data to file | Appends to file content, handles various data types |
| `close_file()` | Close and finalize file | Moves content to `closed_files`, saves if `out_dir` set |
| `dump_file()` | Save file to disk | Creates actual file in output directory |

Sources: [vipermonkey/core/vba_context.py:609-812]()

## Error Handling and Recovery

The context implements VBA-style error handling with support for `On Error` statements and error recovery mechanisms.

```mermaid
graph TB
    subgraph "Error Handling System"
        ErrorOccurs["VBA Error Occurs"]
        SetError["set_error(reason)"]
        
        subgraph "Error State"
            GotError["got_error = True"]
            ErrorReason["Log error reason"]
            IncErrorCount["num_general_errors++"]
        end
        
        subgraph "Error Handler Check"
            HasHandler["error_handler exists?"]
            MustHandle["must_handle_error()"]
            RunHandler["error_handler.eval()"]
            ClearError["got_error = False"]
        end
        
        subgraph "Error Recovery"
            NextIteration["do_next_iter_on_error()"]
            ContinueExecution["Continue execution"]
            TerminateLoop["Terminate current operation"]
        end
        
        ErrorOccurs --> SetError
        SetError --> GotError
        SetError --> ErrorReason
        SetError --> IncErrorCount
        
        GotError --> HasHandler
        HasHandler --> MustHandle
        MustHandle --> RunHandler
        RunHandler --> ClearError
        ClearError --> NextIteration
        NextIteration --> ContinueExecution
        NextIteration --> TerminateLoop
    end
```

Error handling methods:

| Method | Purpose | Location |
|--------|---------|-----------|
| `set_error()` | Set VBA error state | [vba_context.py:510-517]() |
| `have_error()` | Check if error occurred | [vba_context.py:473-478]() |
| `must_handle_error()` | Check if handler should run | [vba_context.py:486-493]() |
| `handle_error()` | Execute error handler | [vba_context.py:495-508]() |
| `clear_error()` | Reset error state | [vba_context.py:480-484]() |

Sources: [vipermonkey/core/vba_context.py:473-543]()

## Integration with Evaluation Engine

The context integrates deeply with the VBA object evaluation system, providing variable resolution, state management, and execution coordination.

```mermaid
graph TB
    subgraph "Context Integration Flow"
        VBAObject["VBA_Object.eval()"]
        EvalArg["eval_arg(arg, context)"]
        
        subgraph "Variable Resolution"
            VarAccess["Variable Access"]
            ContextGet["context.get(name)"]
            ScopeResolution["Scope Resolution Chain"]
            ValueReturn["Return Variable Value"]
        end
        
        subgraph "State Updates"
            VarAssign["Variable Assignment"]
            ContextSet["context.set(name, value)"]
            ScopeDecision["Determine Target Scope"]
            StateUpdate["Update Context State"]
        end
        
        subgraph "Resource Operations"
            FileOps["File Operations"]
            MetadataAccess["Metadata Access"]
            ExcelAccess["Excel Data Access"]
            ActionReporting["report_action()"]
        end
        
        VBAObject --> EvalArg
        EvalArg --> VarAccess
        EvalArg --> VarAssign
        EvalArg --> FileOps
        
        VarAccess --> ContextGet
        ContextGet --> ScopeResolution
        ScopeResolution --> ValueReturn
        
        VarAssign --> ContextSet
        ContextSet --> ScopeDecision
        ScopeDecision --> StateUpdate
        
        FileOps --> MetadataAccess
        FileOps --> ExcelAccess
        FileOps --> ActionReporting
    end
```

Key integration points:

| Component | Integration Method | Purpose |
|-----------|-------------------|---------|
| `VBA_Object` | `eval(context)` method | All VBA objects receive context for evaluation |
| `eval_arg()` | Variable resolution | Resolves arguments during evaluation |
| `vba_library` | Function execution | Built-in functions access context state |
| Engine | `report_action()` | Action reporting and IOC tracking |

Sources: [vipermonkey/core/vba_object.py:1217-1534](), [vipermonkey/core/vba_context.py:1592-1617]()

---

# Page: VBA Language Implementation

# VBA Language Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/expressions.py](vipermonkey/core/expressions.py)
- [vipermonkey/core/statements.py](vipermonkey/core/statements.py)

</details>



This page provides an overview of how ViperMonkey implements VBA (Visual Basic for Applications) language features, including parsing, abstract syntax tree construction, and emulation capabilities. It covers the core language processing pipeline that transforms raw VBA source code into executable representations.

For information about the parsing details and grammar rules, see [Grammar and Parsing](#3.1). For preprocessing and code normalization, see [Code Preprocessing](#3.2). For procedure and module handling, see [Procedures and Modules](#3.3). For operator and literal implementation, see [Operators and Literals](#3.4).

## Architecture Overview

ViperMonkey's VBA language implementation follows a multi-stage pipeline that processes VBA source code through parsing, AST construction, and emulation phases. The implementation separates concerns between statement-level constructs and expression evaluation.

### Core Language Processing Pipeline

```mermaid
flowchart TD
    A["Raw VBA Code"] --> B["strip_lines.py"]
    B --> C["Code Preprocessing"]
    C --> D["Grammar Parsing"]
    
    subgraph "Parsing Layer"
        D --> E["statements.py"]
        D --> F["expressions.py"]
        E --> G["Statement AST Nodes"]
        F --> H["Expression AST Nodes"]
    end
    
    subgraph "Execution Layer"
        G --> I["vba_context.py"]
        H --> I
        I --> J["vba_object.py"]
        J --> K["vba_library.py"]
    end
    
    K --> L["Emulation Results"]
    
    style E fill:#e1f5fe
    style F fill:#f3e5f5
    style I fill:#fff3e0
```

**Sources:** [vipermonkey/core/statements.py:1-50](), [vipermonkey/core/expressions.py:1-50]()

## Statement vs Expression Processing

The VBA language implementation maintains a clear separation between statements and expressions, each handled by specialized parsers with distinct responsibilities.

### Statement Processing Architecture

```mermaid
graph TB
    subgraph "Statement Types"
        A["Dim_Statement"] --> B["Variable Declarations"]
        C["Let_Statement"] --> D["Assignments"]
        E["For_Statement"] --> F["Loop Constructs"]
        G["Call_Statement"] --> H["Procedure Calls"]
        I["UnknownStatement"] --> J["Fallback Handler"]
    end
    
    subgraph "Statement Evaluation"
        B --> K["vba_context.set()"]
        D --> K
        F --> L["Loop Execution"]
        H --> M["Function/Sub Invocation"]
        J --> N["Error Handling"]
    end
    
    K --> O["Context State Updates"]
    L --> O
    M --> O
    N --> O
```

**Sources:** [vipermonkey/core/statements.py:107-141](), [vipermonkey/core/statements.py:447-655](), [vipermonkey/core/statements.py:756-1340]()

### Expression Evaluation Framework

```mermaid
graph TB
    subgraph "Expression Types"
        A["SimpleNameExpression"] --> B["Variable References"]
        C["MemberAccessExpression"] --> D["Object Property Access"]
        E["Function_Call"] --> F["Function Invocations"]
        G["literal"] --> H["Constant Values"]
    end
    
    subgraph "Evaluation Context"
        B --> I["context.get()"]
        D --> J["Member Resolution"]
        F --> K["Function Dispatch"]
        H --> L["Literal Processing"]
    end
    
    I --> M["Resolved Values"]
    J --> M
    K --> M
    L --> M
```

**Sources:** [vipermonkey/core/expressions.py:121-227](), [vipermonkey/core/expressions.py:294-485](), [vipermonkey/core/expressions.py:785-856]()

## Core Language Components

### Statement Parsing Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Dim_Statement` | Variable declarations | `eval()`, `to_python()` |
| `Let_Statement` | Variable assignments | `eval()`, `_handle_string_mod()` |
| `For_Statement` | Loop constructs | `eval()`, `_get_loop_indices()` |
| `TaggedBlock` | Labeled statement groups | `eval()` with goto support |

**Sources:** [vipermonkey/core/statements.py:447-655](), [vipermonkey/core/statements.py:756-1340](), [vipermonkey/core/statements.py:1450-2068]()

### Expression Evaluation Classes

| Class | Purpose | Key Functionality |
|-------|---------|------------------|
| `SimpleNameExpression` | Variable/function references | Context lookup, function dispatch |
| `MemberAccessExpression` | Object member access | Property resolution, method calls |
| `Function_Call` | Function invocations | Parameter evaluation, library dispatch |
| `NamedArgument` | Named parameter passing | Argument binding |

**Sources:** [vipermonkey/core/expressions.py:121-227](), [vipermonkey/core/expressions.py:294-485](), [vipermonkey/core/expressions.py:785-856]()

## Integration with Execution Context

The language implementation components integrate closely with the execution context to maintain program state and enable proper VBA semantics.

### Context Integration Flow

```mermaid
sequenceDiagram
    participant P as "Parser"
    participant S as "Statement/Expression"
    participant C as "vba_context"
    participant O as "vba_object"
    participant L as "vba_library"
    
    P->>S: "Parse VBA construct"
    S->>C: "context.get(variable)"
    C-->>S: "Variable value"
    S->>O: "eval_arg(expression)"
    O->>L: "Library function call"
    L-->>O: "Function result"
    O-->>S: "Evaluated value"
    S->>C: "context.set(variable, value)"
    S-->>P: "Execution complete"
```

**Sources:** [vipermonkey/core/statements.py:595-655](), [vipermonkey/core/expressions.py:182-227]()

### Python Code Generation

The VBA language implementation includes sophisticated Python code generation capabilities for Just-In-Time (JIT) compilation and performance optimization.

```mermaid
graph LR
    A["VBA AST Node"] --> B["to_python()"]
    B --> C["Python Code String"]
    C --> D["exec()"]
    D --> E["Direct Execution"]
    
    F["Context Variables"] --> B
    G["Type Information"] --> B
    H["Loop Optimization"] --> B
```

**Sources:** [vipermonkey/core/statements.py:528-594](), [vipermonkey/core/statements.py:1535-1603](), [vipermonkey/core/expressions.py:139-180]()

## Error Handling and Edge Cases

The implementation includes comprehensive error handling for malformed VBA constructs and edge cases commonly found in malicious documents.

### Unknown Statement Handling

The `UnknownStatement` class provides a fallback mechanism for VBA constructs that don't match known patterns, ensuring the parser can continue processing even with incomplete grammar coverage.

**Sources:** [vipermonkey/core/statements.py:107-141]()

### Expression Evaluation Fallbacks

When expressions cannot be resolved through normal means, the system provides multiple fallback strategies including wildcard variable lookup and synthetic variable creation.

**Sources:** [vipermonkey/core/expressions.py:1785-1868]()

---

# Page: Grammar and Parsing

# Grammar and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/expressions.py](vipermonkey/core/expressions.py)
- [vipermonkey/core/identifiers.py](vipermonkey/core/identifiers.py)
- [vipermonkey/core/lib_functions.py](vipermonkey/core/lib_functions.py)
- [vipermonkey/core/reserved.py](vipermonkey/core/reserved.py)
- [vipermonkey/core/statements.py](vipermonkey/core/statements.py)

</details>



This document describes how ViperMonkey implements the VBA language grammar and parsing system to convert raw VBA macro code into an internal Abstract Syntax Tree (AST) representation. The parsing system transforms VBA source code into structured objects that can be evaluated during emulation.

For information about code preprocessing before parsing, see [Code Preprocessing](#3.2). For details about how parsed procedures and modules are structured, see [Procedures and Modules](#3.3).

## Grammar Architecture Overview

ViperMonkey's grammar implementation is built using PyParsing and follows a hierarchical structure that mirrors the VBA language specification. The system separates parsing concerns into distinct modules that handle different aspects of the VBA grammar.

```mermaid
graph TD
    subgraph "VBA Source Code"
        A[Raw VBA Text]
    end
    
    subgraph "Grammar Components"
        B[reserved.py]
        C[identifiers.py] 
        D[literals.py]
        E[operators.py]
        F[lib_functions.py]
    end
    
    subgraph "Core Parsers"
        G[expressions.py]
        H[statements.py]
    end
    
    subgraph "Parse Tree"
        I[VBA_Object Tree]
        J[Statement Objects]
        K[Expression Objects]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G
    G --> H
    G --> K
    H --> J
    J --> I
    K --> I
```

**Grammar Component Hierarchy**
The parsing system processes VBA code through several layers, with each component building upon lower-level grammar rules to construct increasingly complex language structures.

Sources: [vipermonkey/core/statements.py:1-82](), [vipermonkey/core/expressions.py:1-80](), [vipermonkey/core/reserved.py:1-50]()

## Statement Parsing System

The statement parsing system in [vipermonkey/core/statements.py]() handles the top-level VBA language constructs including variable declarations, assignments, control flow, and procedure calls. All statement classes inherit from the base `VBA_Object` class.

```mermaid
graph TD
    subgraph "Statement Class Base"
        A[VBA_Object]
    end
    
    subgraph "Declaration Statements"
        B[Dim_Statement]
        C[Global_Var_Statement] 
        D[Option_Statement]
        E[Attribute_Statement]
    end
    
    subgraph "Assignment Statements"
        F[Let_Statement]
        G[LSet_Statement]
        H[Prop_Assign_Statement]
    end
    
    subgraph "Control Flow"
        I[TaggedBlock]
        J[UnknownStatement]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> K[eval method]
    F --> K
    I --> K
```

**Core Statement Classes**

| Statement Type | Class Name | Purpose | Key Methods |
|---|---|---|---|
| Variable Declaration | `Dim_Statement` | Handles `Dim`, `Static`, `Const` declarations | `eval()`, `to_python()` |
| Assignment | `Let_Statement` | Handles variable assignments and array indexing | `eval()`, `to_python()` |
| Code Block | `TaggedBlock` | Groups statements with labels for GOTO targets | `eval()` |
| Parameter Definition | `Parameter` | Represents function/sub parameters | `to_python()` |

The `Dim_Statement` class demonstrates the parsing complexity:

```mermaid
graph LR
    A["Dim x As Integer = 5"] --> B[local_variable_declaration]
    B --> C[variable_declaration_list]
    C --> D[variable_dcl]
    D --> E[untyped_variable_dcl]
    E --> F[Dim_Statement object]
    F --> G["variables: [(x, False, Integer, None)]"]
    F --> H["init_val: 5"]
```

Sources: [vipermonkey/core/statements.py:447-655](), [vipermonkey/core/statements.py:754-873](), [vipermonkey/core/statements.py:362-428]()

## Expression Parsing System  

The expression parsing system in [vipermonkey/core/expressions.py]() handles VBA expressions, function calls, member access, and operator evaluation. Expressions form the right-hand side of assignments and provide computed values during emulation.

```mermaid
graph TD
    subgraph "Expression Base Classes"
        A[VBA_Object]
        B[SimpleNameExpression]
        C[MemberAccessExpression]
    end
    
    subgraph "Expression Types"
        D["Variable Reference"]
        E["Function Call"]
        F["Object.Method Access"]
        G["Array Indexing"]
    end
    
    subgraph "Special Handlers"
        H["_handle_application_run()"]
        I["_handle_docprops_read()"]
        J["_handle_control_read()"]
        K["_handle_regex()"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
```

**Expression Evaluation Pipeline**

The `MemberAccessExpression` class shows how complex VBA expressions are parsed and evaluated:

```mermaid
flowchart LR
    A["Application.Run(func)"] --> B["MemberAccessExpression"]
    B --> C["lhs: Application"]
    B --> D["rhs: [Run(func)]"]
    D --> E["_handle_application_run()"]
    E --> F["Function Lookup"]
    F --> G["Indirect Execution"]
```

**Key Expression Classes**

| Expression Type | Class | Grammar Rule | Handles |
|---|---|---|---|
| Simple Variable | `SimpleNameExpression` | `simple_name_expression` | Variable references, 0-arg functions |
| Member Access | `MemberAccessExpression` | `member_access_expression` | Object.method, Object.property |
| Instance Reference | `InstanceExpression` | `instance_expression` | `Me` keyword |

Sources: [vipermonkey/core/expressions.py:121-228](), [vipermonkey/core/expressions.py:294-1043](), [vipermonkey/core/expressions.py:245-278]()

## Identifier and Keyword Processing

The identifier system separates VBA reserved words from user-defined names and handles the various identifier forms supported by VBA syntax.

```mermaid
graph TD
    subgraph "Reserved Keywords (reserved.py)"
        A[statement_keyword]
        B[marker_keyword] 
        C[operator_identifier]
        D[reserved_name]
        E[literal_identifier]
    end
    
    subgraph "Identifier Types (identifiers.py)"
        F[lex_identifier]
        G[identifier]
        H[typed_name]
        I[entity_name]
        J[unrestricted_name]
    end
    
    subgraph "Grammar Rules"
        K["NotAny(reserved_identifier)"]
        L[general_identifier]
        M[type_suffix]
    end
    
    A --> K
    B --> K
    C --> K
    K --> G
    L --> F
    F --> G
    M --> H
    G --> I
    H --> I
    I --> J
```

**Keyword Categories**

| Category | Examples | Usage |
|---|---|---|
| Statement Keywords | `Dim`, `If`, `Sub`, `Function` | Start of statements/declarations |
| Marker Keywords | `As`, `ByRef`, `Then`, `Else` | Interior statement structure |
| Operator Identifiers | `And`, `Or`, `Not`, `Mod` | Expression operators |
| Reserved Names | `Int`, `String`, `CBool` | Built-in type/function names |

**Identifier Resolution Process**

```mermaid
flowchart TD
    A["Raw Token"] --> B{"Is Reserved?"}
    B -->|Yes| C[reserved_identifier]
    B -->|No| D[lex_identifier]
    D --> E{"Has Type Suffix?"}
    E -->|Yes| F[typed_name]
    E -->|No| G[identifier]
    F --> H[entity_name]
    G --> H
    H --> I[unrestricted_name]
```

Sources: [vipermonkey/core/reserved.py:67-158](), [vipermonkey/core/identifiers.py:76-145](), [vipermonkey/core/identifiers.py:133-170]()

## Parse Tree Construction

ViperMonkey constructs a hierarchical parse tree where each VBA language construct becomes a Python object that can evaluate itself within an execution context. The parsing process transforms linear VBA text into a tree of executable objects.

```mermaid
graph TD
    subgraph "Parse Tree Structure"
        A[Module]
        B[Statement Block]
        C[TaggedBlock]
        D[Statement Objects]
        E[Expression Objects]
    end
    
    subgraph "Object Methods"
        F["__init__(original_str, location, tokens)"]
        G["eval(context, params)"]
        H["to_python(context, params, indent)"]
        I["__repr__()"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
```

**VBA_Object Base Class Interface**

Every parsed VBA construct inherits from `VBA_Object` and implements these core methods:

| Method | Purpose | Parameters |
|---|---|---|
| `__init__()` | Parse token initialization | `original_str`, `location`, `tokens` |
| `eval()` | Execute/evaluate the object | `context`, `params=None` |
| `to_python()` | Generate Python equivalent code | `context`, `params`, `indent` |
| `__repr__()` | String representation for debugging | None |

**Statement Block Processing**

The `statement_block` grammar rule processes sequences of VBA statements:

```mermaid
flowchart LR
    A["statement_block"] --> B["ZeroOrMore(block_statement + EOS)"]
    B --> C["block_statement"]
    C --> D["rem_statement | external_function | statement"]
    D --> E["Tagged or Untagged Objects"]
```

**Constant Assignment Preprocessing**

The parser includes special handling for `Const` declarations through the `do_const_assignments()` function:

```mermaid
flowchart TD
    A["Code Block"] --> B["do_const_assignments()"]
    B --> C["Find Dim_Statement objects"]
    C --> D{"decl_type == 'const'?"}
    D -->|Yes| E["Pre-evaluate assignment"]
    D -->|No| F["Skip for later"]
    E --> G["Set in context"]
```

Sources: [vipermonkey/core/statements.py:430-444](), [vipermonkey/core/statements.py:422-428](), [vipermonkey/core/vba_object.py]()

---

# Page: Code Preprocessing

# Code Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/strip_lines.py](vipermonkey/core/strip_lines.py)

</details>



Code preprocessing is a critical step in ViperMonkey's VBA analysis pipeline that normalizes, cleans, and optimizes VBA code before parsing and emulation. This process handles malformed VBA constructs commonly found in malicious documents, removes unnecessary code that would slow down analysis, and transforms difficult-to-parse syntax into standardized forms that the parser can handle reliably.

For information about the actual VBA parsing that occurs after preprocessing, see [Grammar and Parsing](#3.1). For details on how the preprocessed code flows into the execution engine, see [Execution Context and State Management](#2.2).

## Preprocessing Pipeline Overview

The code preprocessing system in ViperMonkey follows a multi-stage pipeline that progressively cleans and optimizes VBA code:

```mermaid
flowchart TD
    A["Raw VBA Code"] --> B["fix_vba_code()"]
    B --> C["Code Normalization"]
    C --> D["Syntax Fixing"]
    D --> E["strip_useless_code()"]
    E --> F["Useless Code Elimination"]
    F --> G["collapse_macro_if_blocks()"]
    G --> H["Clean VBA Code"]
    
    subgraph "Code Normalization"
        C1["strip_comments()"]
        C2["strip_line_nums()"]
        C3["strip_attribute_lines()"]
        C --> C1
        C1 --> C2
        C2 --> C3
    end
    
    subgraph "Syntax Fixing"
        D1["fix_unbalanced_quotes()"]
        D2["fix_multiple_assignments()"]
        D3["fix_difficult_code()"]
        D4["convert_colons_to_linefeeds()"]
        D --> D1
        D1 --> D2
        D2 --> D3
        D3 --> D4
    end
    
    subgraph "Useless Code Elimination"
        F1["Variable Usage Analysis"]
        F2["is_interesting_call()"]
        F3["is_useless_call()"]
        F4["Comment Out Dead Code"]
        F --> F1
        F1 --> F2
        F2 --> F3
        F3 --> F4
    end
```

Sources: [vipermonkey/core/strip_lines.py:1796-2089](), [vipermonkey/core/strip_lines.py:2159-2563]()

## Code Normalization Functions

The first stage of preprocessing involves basic code normalization to create a consistent baseline for further processing:

| Function | Purpose | Line Range |
|----------|---------|------------|
| `strip_comments()` | Remove comment lines starting with `'` | [1714-1736]() |
| `strip_line_nums()` | Remove line numbers from start of lines | [2110-2125]() |
| `strip_attribute_lines()` | Remove `Attribute` statements | [2127-2139]() |
| `strip_difficult_tuple_lines()` | Remove hard-to-parse tuple expressions | [2141-2156]() |

```mermaid
graph LR
    A["VBA Code with Comments"] --> B["strip_comments()"]
    B --> C["Code without Comments"]
    C --> D["strip_line_nums()"]
    D --> E["Code without Line Numbers"]
    E --> F["strip_attribute_lines()"]
    F --> G["Normalized VBA Code"]
    
    B --> B1["Removes lines starting with '"]
    D --> D1["Removes numeric prefixes"]
    F --> F1["Removes Attribute statements"]
```

Sources: [vipermonkey/core/strip_lines.py:1714-1736](), [vipermonkey/core/strip_lines.py:2110-2125](), [vipermonkey/core/strip_lines.py:2127-2139]()

## Syntax Fixing and Transformation

The core of the preprocessing system handles various malformed VBA constructs commonly found in malicious documents:

### Quote and String Handling

```mermaid
graph TD
    A["Raw VBA with Syntax Issues"] --> B["fix_unbalanced_quotes()"]
    B --> C["fix_skipped_1st_arg1()"]
    C --> D["fix_skipped_1st_arg2()"]
    D --> E["Fixed String Handling"]
    
    B --> B1["Fixes missing double quotes"]
    B --> B2["Handles ambiguous EOL comments"]
    C --> C1["Replaces foo(, 1) with foo(SKIPPED_ARG, 1)"]
    D --> D1["Replaces newline foo, 1 with foo SKIPPED_ARG, 1"]
```

The `fix_unbalanced_quotes()` function addresses several common string-related issues:
- Missing closing quotes in string assignments
- Ambiguous end-of-line comments that could be parsed as strings
- Execute statements with no space between command and argument

Sources: [vipermonkey/core/strip_lines.py:294-413](), [vipermonkey/core/strip_lines.py:475-541](), [vipermonkey/core/strip_lines.py:543-647]()

### Statement Restructuring

The `convert_colons_to_linefeeds()` function transforms single-line multi-statement constructs into multi-line format for easier parsing:

```mermaid
graph LR
    A["a=1:b=2:c=3"] --> B["convert_colons_to_linefeeds()"]
    B --> C["a=1\nb=2\nc=3"]
    
    D["If x Then: y=1"] --> E["hide_colons_in_ifs()"]
    E --> F["If x Then__COLON__ y=1"]
    F --> B
    B --> G["If x Then: y=1\n(preserved)"]
```

Sources: [vipermonkey/core/strip_lines.py:991-1113](), [vipermonkey/core/strip_lines.py:969-989]()

### Complex Code Fixes

The `fix_difficult_code()` function handles the most challenging VBA constructs:

| Issue Type | Fix Applied | Function |
|------------|-------------|----------|
| Non-ASCII characters | Replace with `dNNN` format | Character replacement loop |
| Member access with `!` | Convert to `.` operator | Character-by-character processing |
| Bad exponents `2^2` | Add spaces `2 ^ 2` | `fix_bad_exponents()` |
| Multiple assignments | Split into separate lines | `fix_multiple_assignments()` |
| Malformed Next statements | `Next x,y` → `Next x\nNext y` | `fix_bad_next_statements()` |

Sources: [vipermonkey/core/strip_lines.py:1192-1712](), [vipermonkey/core/strip_lines.py:649-670](), [vipermonkey/core/strip_lines.py:704-750](), [vipermonkey/core/strip_lines.py:415-473]()

## Useless Code Elimination

The preprocessing system performs static analysis to identify and remove code that has no effect on program behavior:

```mermaid
flowchart TD
    A["VBA Code"] --> B["Variable Assignment Analysis"]
    B --> C["assign_re Pattern Matching"]
    C --> D["Track Assignments by Line"]
    D --> E["Variable Reference Analysis"]
    E --> F["is_interesting_call() Check"]
    F --> G["is_useless_call() Check"]
    G --> H["Mark Lines for Removal"]
    H --> I["Comment Out Dead Code"]
    
    subgraph "Assignment Tracking"
        C --> C1["Dim statements"]
        C --> C2["Variable = value"]
        C --> C3["Array assignments"]
    end
    
    subgraph "Interest Analysis"
        F --> F1["CreateProcessA/W calls"]
        F --> F2["CreateObject calls"]
        F --> F3["External function calls"]
        F --> F4["Local function calls"]
        G --> G1["Cos, Log, Sin calls"]
        G --> G2["DoEvents calls"]
    end
```

The system uses pattern matching to identify assignments and then performs usage analysis:

| Pattern | Purpose | Regex |
|---------|---------|-------|
| Variable assignments | Track variable modifications | `(?:\s*(\w+(?:\([^\)]*\))?(\.\w+)*)\s*=\s*)` |
| External functions | Preserve important API calls | Functions in `external_funcs` list |
| Useless functions | Remove do-nothing calls | `Cos`, `Log`, `Sin`, `DoEvents` |

Sources: [vipermonkey/core/strip_lines.py:2159-2563](), [vipermonkey/core/strip_lines.py:114-143](), [vipermonkey/core/strip_lines.py:145-168](), [vipermonkey/core/strip_lines.py:2188-2189]()

## Macro Block Optimization

The `collapse_macro_if_blocks()` function optimizes conditional compilation blocks by selecting the largest branch:

```mermaid
graph TD
    A["#If condition1"] --> B["Block 1 (5 lines)"]
    A --> C["#Else condition2"] 
    C --> D["Block 2 (12 lines)"]
    C --> E["#Else"]
    E --> F["Block 3 (3 lines)"]
    F --> G["#End If"]
    
    H["collapse_macro_if_blocks()"] --> I["Select Block 2"]
    I --> J["Output: Block 2 content only"]
    
    B --> H
    D --> H
    F --> H
```

This optimization assumes that malicious documents typically have one primary execution path with dummy alternatives, so selecting the largest block maximizes the chance of preserving the actual malicious code.

Sources: [vipermonkey/core/strip_lines.py:170-252]()

## Integration with VBA Processing

The preprocessing system integrates with ViperMonkey's core processing pipeline through well-defined entry points:

```mermaid
graph LR
    A["vmonkey.py"] --> B["strip_useless_code()"]
    B --> C["Preprocessed VBA"]
    C --> D["VBA Parser"]
    D --> E["vba_context.py"]
    
    B --> B1["fix_vba_code()"]
    B1 --> B2["collapse_macro_if_blocks()"]
    
    F["Local Functions List"] --> B
    G["External Functions List"] --> B
    
    H["aggressive_strip flag"] --> I["Stricter elimination"]
    I --> B
```

The preprocessing system maintains several global variables to coordinate with other components:
- `external_funcs`: List of declared external functions to preserve
- `defined_constants`: Set of constant names for renaming
- `aggressive_strip`: Flag for more aggressive code elimination

Sources: [vipermonkey/core/strip_lines.py:2158-2159](), [vipermonkey/core/strip_lines.py:1738-1739](), [vipermonkey/core/strip_lines.py:113]()

## Constant Handling and Optimization

The preprocessing system includes specialized handling for VBA constants to avoid naming conflicts and optimize performance:

```mermaid
graph TD
    A["find_defined_constants()"] --> B["Scan for Const declarations"]
    B --> C["defined_constants set"]
    C --> D["rename_constants()"]
    D --> E["Append _CONST suffix"]
    E --> F["replace_constant_int_inline()"]
    F --> G["Inline integer values"]
    
    H["Const PI = 3.14"] --> I["PI_CONST = 3.14"]
    J["Const MAX = 100"] --> K["Replace MAX with 100"]
```

The constant optimization performs two key transformations:
1. **Renaming**: Adds `_CONST` suffix to avoid conflicts with function names
2. **Inlining**: Replaces constant references with literal values for performance

Sources: [vipermonkey/core/strip_lines.py:1739-1794](), [vipermonkey/core/strip_lines.py:2091-2108]()

---

# Page: Procedures and Modules

# Procedures and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/modules.py](vipermonkey/core/modules.py)
- [vipermonkey/core/procedures.py](vipermonkey/core/procedures.py)

</details>



This document covers how ViperMonkey implements VBA procedures (Subs and Functions) and modules. It explains the parsing, structure, and execution of VBA code organization constructs including subroutines, functions, property handlers, and module-level code.

For information about VBA grammar parsing, see [Grammar and Parsing](#3.1). For details about the execution context and state management, see [Execution Context and State Management](#2.2).

## Overview

ViperMonkey models VBA code organization through several key classes that handle different types of procedures and code containers. The system distinguishes between executable procedures (`Sub`, `Function`, `PropertyLet`) and organizational containers (`Module`, `LooseLines`) that group and manage these procedures.

**VBA Procedure Types:**
- **Sub** - Subroutines that execute statements without returning values
- **Function** - Procedures that return values and can be used in expressions  
- **PropertyLet** - Property assignment handlers for object properties
- **Module** - Containers that hold procedures and module-level code
- **LooseLines** - Statements that exist outside of procedure definitions

Sources: [vipermonkey/core/procedures.py:60-83](), [vipermonkey/core/procedures.py:413-444](), [vipermonkey/core/modules.py:62-111]()

## VBA Procedure Classes

### Sub Class

The `Sub` class represents VBA subroutines and handles their parsing, execution, and Python transpilation. Subroutines are procedures that execute statements but do not return values.

```mermaid
graph TD
    Sub["Sub"] --> VBA_Object["VBA_Object"]
    Sub --> eval["eval(context, params)"]
    Sub --> to_python["to_python(context, params, indent)"]
    
    eval --> context_setup["Context Setup"]
    eval --> param_handling["Parameter Handling"] 
    eval --> statement_exec["Statement Execution"]
    eval --> byref_handling["ByRef Parameter Updates"]
    
    context_setup --> new_context["Context(context=caller_context)"]
    param_handling --> call_info["call_info dict"]
    statement_exec --> stmt_loop["for s in self.statements"]
    byref_handling --> byref_params["self.byref_params"]
```

**Key attributes:**
- `name` - Subroutine name
- `params` - Parameter list with type and passing mechanism info
- `statements` - List of statements in the subroutine body
- `tagged_blocks` - Mapping of labeled code blocks for GOTO handling
- `byref_params` - Tracking for ByRef parameter value updates

Sources: [vipermonkey/core/procedures.py:60-83](), [vipermonkey/core/procedures.py:142-296]()

### Function Class

The `Function` class extends subroutine functionality to handle return values and function-specific behaviors like array access on zero-parameter functions.

```mermaid
graph TD
    Function["Function"] --> VBA_Object["VBA_Object"]
    Function --> return_handling["Return Value Handling"]
    Function --> array_access["Array Access Support"]
    Function --> type_coercion["Type Coercion"]
    
    return_handling --> func_name_var["Function name as variable"]
    array_access --> zero_param_arrays["Zero-param function arrays"]
    type_coercion --> return_type["self.return_type conversion"]
    
    eval_method["eval(context, params)"] --> return_value["context.get(self.name, local_only=True)"]
    return_value --> array_indices_check["Handle array_indices if present"]
    array_indices_check --> final_return["Converted return value"]
```

**Function-specific features:**
- Return value stored in variable with same name as function
- Support for array access on zero-parameter function results
- Type coercion based on declared return type
- Recursive call detection and prevention

Sources: [vipermonkey/core/procedures.py:413-444](), [vipermonkey/core/procedures.py:506-733]()

### PropertyLet Class

The `PropertyLet` class handles VBA property assignment procedures, inheriting execution behavior from `Sub` since property assignments execute like subroutines.

Sources: [vipermonkey/core/procedures.py:774-810]()

## Module Structure

### Module Class

The `Module` class represents a complete VBA module, containing procedures, global variables, attributes, and loose code lines.

```mermaid
graph TD
    Module["Module"] --> collections["Procedure Collections"]
    Module --> loose_code["Loose Code Management"]
    Module --> context_loading["Context Loading"]
    
    collections --> subs["self.subs dict"]
    collections --> functions["self.functions dict"] 
    collections --> props["self.props dict"]
    collections --> external_functions["self.external_functions dict"]
    
    loose_code --> loose_lines["self.loose_lines list"]
    loose_code --> global_vars["self.global_vars dict"]
    
    context_loading --> load_context["load_context(context)"]
    load_context --> context_set["context.set() for each procedure"]
```

**Module components:**
- `subs` - Dictionary of Sub objects by name
- `functions` - Dictionary of Function objects by name  
- `props` - Dictionary of PropertyLet objects by name
- `external_functions` - Dictionary of external function declarations
- `loose_lines` - List of statements outside procedure definitions
- `attributes` - Module attributes like VB_Name

Sources: [vipermonkey/core/modules.py:97-159](), [vipermonkey/core/modules.py:209-242]()

### LooseLines Class

The `LooseLines` class handles VBA statements that appear outside of procedure definitions, commonly found in VBScript files or module initialization code.

```mermaid
graph TD
    LooseLines["LooseLines"] --> block["self.block statement list"]
    LooseLines --> eval_method["eval(context, params)"]
    
    eval_method --> const_assign["do_const_assignments()"]
    eval_method --> global_scope["context.global_scope = True"]
    eval_method --> stmt_loop["for curr_statement in self.block"]
    
    stmt_loop --> skip_procedures["Skip Sub/Function definitions"]
    stmt_loop --> eval_statement["curr_statement.eval(context)"]
    stmt_loop --> error_handling["Error handling and context.clear_error()"]
```

Sources: [vipermonkey/core/modules.py:287-342]()

## Execution Flow

### Procedure Execution Context

When procedures are executed, ViperMonkey creates isolated execution contexts while maintaining access to global state and managing parameter passing.

```mermaid
flowchart TD
    call_start["Procedure Call"] --> create_context["Context(context=caller_context)"]
    create_context --> setup_call_info["Build call_info dict"]
    setup_call_info --> recursion_check["Check for recursive loops"]
    
    recursion_check --> set_params["Set parameter values"]
    set_params --> const_assign["do_const_assignments()"]
    const_assign --> stmt_exec["Execute statements"]
    
    stmt_exec --> error_check["Check for errors/GOTO/Exit"]
    error_check --> next_stmt["Next statement"]
    error_check --> exit_proc["Exit procedure"]
    
    next_stmt --> stmt_exec
    exit_proc --> handle_byref["Update ByRef parameters"]
    handle_byref --> return_value["Return value (Functions only)"]
    return_value --> cleanup["Pop call stack & cleanup"]
```

**Context Management:**
- Each procedure call creates a new `Context` object
- Parameter values stored in `call_info` dictionary  
- ByRef parameters tracked for value updates after execution
- Call stack maintained for recursion detection
- GOTO statements handled through `tagged_blocks` mapping

Sources: [vipermonkey/core/procedures.py:142-296](), [vipermonkey/core/procedures.py:506-733]()

### Module Loading and Initialization

Modules load their contained procedures into the execution context and execute any loose lines for initialization.

```mermaid
graph LR
    module_parse["Module Parsing"] --> func_discovery["_handle_func_decls()"]
    func_discovery --> categorize["Categorize by type"]
    
    categorize --> subs_dict["Store in self.subs"]
    categorize --> funcs_dict["Store in self.functions"] 
    categorize --> props_dict["Store in self.props"]
    
    load_context["load_context()"] --> set_procedures["Set procedures in context"]
    set_procedures --> set_globals["Set global variables"]
    
    eval_module["Module.eval()"] --> const_first["Process const assignments"]
    const_first --> loose_lines_exec["Execute loose_lines blocks"]
```

Sources: [vipermonkey/core/modules.py:64-96](), [vipermonkey/core/modules.py:173-204](), [vipermonkey/core/modules.py:209-242]()

## Parsing Grammar

### Procedure Grammar Definitions

ViperMonkey defines comprehensive parsing grammar for VBA procedure declarations using pyparsing constructs.

**Sub Grammar:**
```
sub_start = Optional('Static') + public_private + Optional('Static') + 
           'Sub' + lex_identifier('sub_name') + Optional(params_list_paren) + EOS
```

**Function Grammar:**
```  
function_start = Optional('Static') + Optional(public_private) + Optional('Static') +
                'Function' + TODO_identifier_or_object_attrib('function_name') +
                Optional(params_list_paren) + Optional(function_type2) + EOS
```

**Property Let Grammar:**
```
property_let = Optional('Static') + public_private + Optional('Static') +
              'Property' + 'Let' + lex_identifier('property_name') + 
              params_list_paren + statements + 'End Property'
```

Sources: [vipermonkey/core/procedures.py:373-396](), [vipermonkey/core/procedures.py:736-768](), [vipermonkey/core/procedures.py:805-810]()

### Module Grammar Structure

The module grammar accommodates the flexible structure of VBA modules where procedures, declarations, and loose statements can be intermixed.

```mermaid
graph TD
    module_grammar["module grammar"] --> option_stmt["option_statement"]
    module_grammar --> procedures["sub | function | property_let"]
    module_grammar --> loose_lines_grammar["loose_lines"]
    module_grammar --> declarations["declaration_statements_line"]
    module_grammar --> headers["header_statements_line"]
    
    loose_lines_grammar --> block_stmt["block_statement + EOS"]
    loose_lines_grammar --> simple_calls["simple_call_list"] 
    loose_lines_grammar --> tagged_blocks["tagged_block"]
```

The `ZeroOrMore` wrapper allows modules to contain any combination of these elements in any order, reflecting the flexible nature of VBA module organization.

Sources: [vipermonkey/core/modules.py:361-373](), [vipermonkey/core/modules.py:343-356]()

---

# Page: Operators and Literals

# Operators and Literals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/literals.py](vipermonkey/core/literals.py)
- [vipermonkey/core/operators.py](vipermonkey/core/operators.py)

</details>



This document covers ViperMonkey's implementation of VBA operators and literal values, which form the foundation of expression evaluation in the VBA emulation engine. These components handle arithmetic, logical, bitwise, and string operations, as well as the parsing and representation of constant values like numbers, strings, booleans, and dates.

For information about how these operators and literals integrate into complete expressions, see [Grammar and Parsing](#3.1). For details on the broader expression evaluation framework, see [Object Model and Evaluation](#4.2).

## System Overview

The operators and literals system consists of two main components that work together to enable VBA expression evaluation:

```mermaid
graph TB
    subgraph "Expression Components"
        LITERALS[literals.py<br/>Constant Values]
        OPERATORS[operators.py<br/>Operations]
    end
    
    subgraph "Core Framework"
        VBAOBJ[vba_object.py<br/>Base Classes]
        CONTEXT[vba_context.py<br/>Evaluation Context]
    end
    
    subgraph "Literal Types"
        BOOL["boolean_literal<br/>True/False"]
        INT["integer<br/>decimal/octal/hex"]
        FLOAT["float_literal<br/>Scientific notation"]
        STR["String class<br/>Quoted strings"]
        DATE["date_string<br/>Date literals"]
    end
    
    subgraph "Operator Categories"
        ARITH["Arithmetic<br/>Sum, Subtraction, etc."]
        LOGIC["Logical<br/>And, Or, Not, Xor"]
        BITWISE["Bitwise<br/>Eqv, bitwise operations"]
        STRING["String<br/>Concatenation"]
        COMP["Comparison<br/>MultiOp framework"]
    end
    
    LITERALS --> BOOL
    LITERALS --> INT
    LITERALS --> FLOAT
    LITERALS --> STR
    LITERALS --> DATE
    
    OPERATORS --> ARITH
    OPERATORS --> LOGIC
    OPERATORS --> BITWISE
    OPERATORS --> STRING
    OPERATORS --> COMP
    
    VBAOBJ --> LITERALS
    VBAOBJ --> OPERATORS
    CONTEXT --> OPERATORS
```

**Sources:** [vipermonkey/core/operators.py:1-831](), [vipermonkey/core/literals.py:1-202]()

## Operator Implementation Architecture

ViperMonkey implements VBA operators as individual classes that inherit from `VBA_Object`, providing consistent evaluation and Python code generation capabilities:

```mermaid
graph TB
    subgraph "Base Framework"
        VBAOBJ["VBA_Object<br/>Base class"]
    end
    
    subgraph "Arithmetic Operators"
        SUM["Sum<br/>+ operator"]
        SUB["Subtraction<br/>- operator"]  
        MUL["Multiplication<br/>* operator"]
        DIV["Division<br/>/ operator"]
        FLOOR["FloorDivision<br/>\ operator"]
        POW["Power<br/>^ operator"]
        MOD["Mod<br/>Mod operator"]
    end
    
    subgraph "Logical/Bitwise Operators"
        AND["And<br/>And operator"]
        OR["Or<br/>Or operator"]
        XOR["Xor<br/>Xor operator"]
        NOT["Not<br/>Not operator"]
        EQV["Eqv<br/>Eqv operator"]
        NEG["Neg<br/>Unary negation"]
    end
    
    subgraph "String Operators"
        CONCAT["Concatenation<br/>& operator"]
    end
    
    subgraph "Multi-Operation Classes"
        MULTIOP["MultiOp<br/>Base for combined ops"]
        MULTIDIV["MultiDiv<br/>*/÷ operations"]
        ADDSUB["AddSub<br/>+/- operations"]
    end
    
    VBAOBJ --> SUM
    VBAOBJ --> SUB
    VBAOBJ --> MUL
    VBAOBJ --> DIV
    VBAOBJ --> FLOOR
    VBAOBJ --> POW
    VBAOBJ --> MOD
    VBAOBJ --> AND
    VBAOBJ --> OR
    VBAOBJ --> XOR
    VBAOBJ --> NOT
    VBAOBJ --> EQV
    VBAOBJ --> NEG
    VBAOBJ --> CONCAT
    VBAOBJ --> MULTIOP
    MULTIOP --> MULTIDIV
    MULTIOP --> ADDSUB
```

**Sources:** [vipermonkey/core/operators.py:68-831]()

## Operator Classes and Functionality

### Arithmetic Operators

| Class | Operator | Implementation Details |
|-------|----------|----------------------|
| `Sum` | `+` | Handles numeric addition and string concatenation with type coercion [vipermonkey/core/operators.py:68-127]() |
| `Subtraction` | `-` | Binary subtraction with character ordinal support [vipermonkey/core/operators.py:387-438]() |
| `Multiplication` | `*` | Numeric multiplication with string-to-int conversion [vipermonkey/core/operators.py:442-476]() |
| `Division` | `/` | Floating-point division with zero-division handling [vipermonkey/core/operators.py:522-561]() |
| `FloorDivision` | `\` | Integer division using `//` operator [vipermonkey/core/operators.py:684-732]() |
| `Power` | `^` | Exponentiation using `pow()` function [vipermonkey/core/operators.py:480-518]() |
| `Mod` | `Mod` | Modulo operation with type coercion [vipermonkey/core/operators.py:787-830]() |

### Logical and Bitwise Operators

| Class | Operator | Implementation Details |
|-------|----------|----------------------|
| `And` | `And` | Bitwise AND operation with integer coercion [vipermonkey/core/operators.py:213-257]() |
| `Or` | `Or` | Bitwise OR operation with integer coercion [vipermonkey/core/operators.py:261-305]() |
| `Xor` | `Xor` | Bitwise XOR operation [vipermonkey/core/operators.py:163-209]() |
| `Not` | `Not` | Bitwise NOT (complement) operation [vipermonkey/core/operators.py:309-344]() |
| `Eqv` | `Eqv` | Equivalence operation: `(a & b) \| ~(a \| b)` [vipermonkey/core/operators.py:130-159]() |
| `Neg` | `-` (unary) | Unary negation for numeric values [vipermonkey/core/operators.py:348-383]() |

### String Operations

The `Concatenation` class handles VBA's `&` operator for string concatenation, with automatic type coercion to strings:

```mermaid
graph LR
    INPUT["Mixed Arguments"] --> EVAL["eval_args()"]
    EVAL --> COERCE["coerce_args_to_str()"]
    COERCE --> JOIN["''.join()"]
    JOIN --> RESULT["Concatenated String"]
```

**Sources:** [vipermonkey/core/operators.py:736-783]()

## Multi-Operation Performance Classes

The `MultiOp` framework provides optimized handling of expressions with multiple operations at the same precedence level:

```mermaid
graph TB
    subgraph "MultiOp Base Class"
        MULTIOP["MultiOp<br/>Base implementation"]
        OPMAP["operator_map<br/>Operation mapping"]
    end
    
    subgraph "Specialized Classes"
        MULTIDIV["MultiDiv<br/>'*': operator.mul<br/>'/': operator.truediv"]
        ADDSUB["AddSub<br/>'+': operator.add<br/>'-': operator.sub"]
    end
    
    subgraph "Processing Flow"
        TOKENS["Parse tokens[0][::2]<br/>tokens[0][1::2]"]
        EVAL["Evaluate arguments"]
        REDUCE["Reduce with operators"]
    end
    
    MULTIOP --> MULTIDIV
    MULTIOP --> ADDSUB
    OPMAP --> MULTIDIV
    OPMAP --> ADDSUB
    
    TOKENS --> EVAL
    EVAL --> REDUCE
```

**Sources:** [vipermonkey/core/operators.py:564-679]()

## Literal Value Implementation

### Numeric Literals

ViperMonkey supports multiple numeric literal formats following VBA specifications:

| Type | Pattern | Parse Action | Example |
|------|---------|--------------|---------|
| Decimal | `[+\-]?\d+[%&^]?[!#@]?` | `int(t.value)` | `123`, `-456%` |
| Octal | `&o?[0-7]+[%&^]?` | `int(t.value, base=8)` | `&o777`, `&123` |
| Hexadecimal | `&h[0-9a-f]+[%&^]?` | `int(t.value, base=16)` | `&hFF`, `&H1A2B` |
| Float | `\d+\.\d*([eE][+\-]?\d+)?[!#@]?` | `float(t.value)` | `3.14`, `1.23E-4` |

**Sources:** [vipermonkey/core/literals.py:70-100]()

### String Literals

The `String` class handles quoted string literals with escape sequence processing:

```mermaid
graph TB
    subgraph "String Processing"
        INPUT["Quoted String Input"]
        PARSE["QuotedString parser<br/>escQuote='\"\"'"]
        STRINGOBJ["String class instance"]
        EVAL["eval() method"]
        PYTHON["to_python() method"]
    end
    
    subgraph "Escape Handling"
        CHARS["Control characters<br/>0-9, 11-13, 14-32, 127-255"]
        HEX["Convert to \\xNN format"]
        SPECIAL["Handle \\, \", \\n, \\t, \\r"]
    end
    
    INPUT --> PARSE
    PARSE --> STRINGOBJ
    STRINGOBJ --> EVAL
    STRINGOBJ --> PYTHON
    PYTHON --> CHARS
    CHARS --> HEX
    PYTHON --> SPECIAL
```

**Sources:** [vipermonkey/core/literals.py:109-166]()

### Boolean and Date Literals

| Literal Type | Implementation | Parse Action |
|--------------|----------------|--------------|
| Boolean | `Regex('(True\|False)', re.IGNORECASE)` | `bool(t[0].lower() == 'true')` |
| Date | `QuotedString('#')` | `str(t[0])` (basic handling) |

**Sources:** [vipermonkey/core/literals.py:54-194]()

## Type Coercion and Evaluation

Operators implement sophisticated type coercion to handle VBA's flexible type system:

```mermaid
graph TB
    subgraph "Evaluation Process"
        ARGS["eval_args(self.arg, context)"]
        WILDCARD["Check for '**MATCH ANY**'"]
        COERCE["coerce_args(evaluated_args)"]
        OPERATE["Apply operation"]
        FALLBACK["Type conversion fallback"]
        ERROR["Error handling"]
    end
    
    subgraph "Coercion Strategies"
        PREFERRED["preferred_type parameter"]
        INTCONV["String to int conversion"]
        STRCONV["coerce_args_to_str()"]
        NUMCONV["coerce_to_num()"]
    end
    
    ARGS --> WILDCARD
    WILDCARD --> COERCE
    COERCE --> OPERATE
    OPERATE --> FALLBACK
    FALLBACK --> ERROR
    
    COERCE --> PREFERRED
    FALLBACK --> INTCONV
    FALLBACK --> STRCONV
    FALLBACK --> NUMCONV
```

**Sources:** [vipermonkey/core/operators.py:79-108](), [vipermonkey/core/operators.py:182-193]()

## Python Code Generation

All operator and literal classes implement `to_python()` methods for generating equivalent Python code:

| Component | Python Generation Strategy |
|-----------|----------------------------|
| Arithmetic operators | Direct operator mapping with `coerce_to_num()` |
| Bitwise operators | Use `&`, `|`, `^`, `~` with `coerce_to_int()` |
| String concatenation | Use `+` with `coerce_to_str()` |
| String literals | Escape control characters and special sequences |
| Numeric literals | Direct value representation |

**Sources:** [vipermonkey/core/operators.py:113-122](), [vipermonkey/core/literals.py:126-158]()

## Integration with Expression System

The operators and literals integrate with ViperMonkey's broader expression evaluation through consistent interfaces:

- All classes inherit from `VBA_Object` with `eval()` and `to_python()` methods
- Wildcard matching (`**MATCH ANY**`) propagates through operations
- Context-aware evaluation supports bitwise vs. boolean expression modes
- Error handling with context error reporting for division by zero and type mismatches

**Sources:** [vipermonkey/core/operators.py:49-54](), [vipermonkey/core/operators.py:582-614]()

---

# Page: VBA Function Emulation

# VBA Function Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/vba_library.py](vipermonkey/core/vba_library.py)
- [vipermonkey/core/vba_object.py](vipermonkey/core/vba_object.py)

</details>



This page covers how ViperMonkey emulates VBA built-in functions and provides runtime behavior. The VBA function emulation system is one of the core components of ViperMonkey, responsible for implementing the extensive library of built-in functions available in Visual Basic for Applications. For information about the core evaluation framework and object model, see [Object Model and Evaluation](#4.2). For details about the built-in function catalog, see [Built-in Function Library](#4.1).

## Architecture Overview

The VBA function emulation system is built around a plugin-like architecture where individual VBA functions are implemented as Python classes that inherit from a common base class. This design allows for modular implementation of the hundreds of VBA built-in functions while maintaining consistent interfaces and behavior.

```mermaid
graph TB
    subgraph "Function Emulation Layer"
        VBA_LIBRARY["VBA_LIBRARY Registry<br/>vba_library.py"]
        VbaLibraryFunc["VbaLibraryFunc Base Class<br/>vba_object.py"]
        run_function["run_function()<br/>vba_library.py"]
    end
    
    subgraph "Function Categories"
        StringFuncs["String Functions<br/>Chr, Mid, Left, Right, Len"]
        MathFuncs["Math Functions<br/>Int, Abs, Hex, Round"]
        IOFuncs["I/O Functions<br/>Shell, MsgBox, FileCopy"]
        TypeFuncs["Type Functions<br/>CStr, CInt, TypeName"]
        ExternalFuncs["External Functions<br/>URLDownloadToFile, RegWrite"]
    end
    
    subgraph "Support Systems"
        eval_arg["eval_arg()<br/>vba_object.py"]
        coerce_funcs["Type Coercion<br/>coerce_to_int, coerce_to_str"]
        context["VBA Context<br/>vba_context.py"]
    end
    
    VBA_LIBRARY --> run_function
    VbaLibraryFunc --> StringFuncs
    VbaLibraryFunc --> MathFuncs
    VbaLibraryFunc --> IOFuncs
    VbaLibraryFunc --> TypeFuncs
    VbaLibraryFunc --> ExternalFuncs
    
    run_function --> eval_arg
    eval_arg --> coerce_funcs
    run_function --> context
    
    StringFuncs --> context
    MathFuncs --> context
    IOFuncs --> context
    TypeFuncs --> context
    ExternalFuncs --> context
```

**Function Emulation Architecture**

Sources: [vipermonkey/core/vba_library.py:1-200](), [vipermonkey/core/vba_object.py:80-98]()

## Base Function Framework

### VbaLibraryFunc Base Class

All VBA function implementations inherit from the `VbaLibraryFunc` class, which provides the common interface and metadata functions needed for function emulation.

```mermaid
classDiagram
    class VbaLibraryFunc {
        +eval(context, params)
        +num_args() int
        +return_type() string
    }
    
    class Chr {
        +eval(context, params)
        +num_args() 1
        +return_type() "STRING"
    }
    
    class Shell {
        +eval(context, params)
        +num_args() 1
        +return_type() "INTEGER"
    }
    
    class Mid {
        +eval(context, params)
        +num_args() 2
        +return_type() "STRING"
    }
    
    class Int {
        +eval(context, params)
        +num_args() 1
        +return_type() "INTEGER"
    }
    
    VbaLibraryFunc <|-- Chr
    VbaLibraryFunc <|-- Shell
    VbaLibraryFunc <|-- Mid
    VbaLibraryFunc <|-- Int
```

**VbaLibraryFunc Class Hierarchy**

The base class defines three key methods:

| Method | Purpose | Default Behavior |
|--------|---------|------------------|
| `eval(context, params)` | Execute the function logic | Must be implemented by subclass |
| `num_args()` | Return minimum required arguments | Returns 1 |
| `return_type()` | Return expected type ("INTEGER" or "STRING") | Returns "INTEGER" |

Sources: [vipermonkey/core/vba_object.py:80-98]()

### Function Registry System

The `VBA_LIBRARY` registry maps function names to their implementation classes, enabling dynamic function lookup and execution.

```mermaid
graph LR
    subgraph "Function Call Processing"
        FuncCall["Function Call<br/>Chr(65)"]
        run_function["run_function()<br/>vba_library.py:147-161"]
        VBA_LIBRARY["VBA_LIBRARY Registry<br/>vba_context.py"]
        FuncImpl["Chr Class Instance<br/>vba_library.py:583"]
        eval_method["eval() Method<br/>Returns 'A'"]
    end
    
    FuncCall --> run_function
    run_function --> VBA_LIBRARY
    VBA_LIBRARY --> FuncImpl
    FuncImpl --> eval_method
    eval_method --> FuncCall
```

**Function Resolution Flow**

The `run_function()` mechanism handles function name normalization and lookup:

```python
def run_function(func_name, context, params):
    # Rename python WScript.Shell.Run() calls
    func_name = func_name.lower()
    if (func_name == "run"):
        func_name = "runshell"
    
    # Create an object for emulating the function
    if (func_name not in VBA_LIBRARY):
        return None
    func_obj = VBA_LIBRARY[func_name]
    return func_obj.eval(context, params=params)
```

Sources: [vipermonkey/core/vba_library.py:147-161](), [vipermonkey/core/vba_context.py:65]()

## Function Categories

### String Manipulation Functions

ViperMonkey implements the complete set of VBA string functions, handling VBA-specific character encoding and indexing conventions.

| Function | Class | Purpose |
|----------|-------|---------|
| `Chr()` | `Chr` | Convert ASCII/Unicode code to character |
| `Mid()` | `Mid` | Extract substring by position |
| `Left()` | `Left` | Extract characters from left |
| `Right()` | `Right` | Extract characters from right |
| `Len()` | `Len` | Get string length with VBA encoding |
| `Replace()` | `Replace` | Replace substrings |
| `Split()` | `Split` | Split string into array |
| `Join()` | `Join` | Join array into string |

Key implementation details:

- **VBA vs VBScript Handling**: String functions check `context.is_vbscript` to handle different encoding behaviors
- **Wide Character Support**: Uses `vb_str.VbStr` class for mixed ASCII/wide character handling  
- **Index Conventions**: VBA uses 1-based indexing while Python uses 0-based

```mermaid
sequenceDiagram
    participant "VBA Code" as VBA
    participant "Mid Function" as Mid
    participant "vb_str.VbStr" as VbStr
    participant "Context" as Ctx
    
    VBA->>Mid: Mid("Hello", 2, 3)
    Mid->>Ctx: Check is_vbscript flag
    Mid->>VbStr: Create VbStr("Hello")
    VbStr-->>Mid: VbStr object
    Mid->>VbStr: get_chunk(1, 4)
    VbStr-->>Mid: "ell"
    Mid-->>VBA: "ell"
```

**String Function Processing Flow**

Sources: [vipermonkey/core/vba_library.py:915-1007](), [vipermonkey/core/vba_library.py:1011-1063]()

### External Function Calls

ViperMonkey emulates external function calls that are commonly used in malicious VBA, tracking these as potential IOCs (Indicators of Compromise).

```mermaid
graph TD
    subgraph "External Functions"
        URLDownload["URLDownloadToFile<br/>vba_library.py:392-405"]
        Shell["Shell/ShellExecute<br/>vba_library.py:1279-1337"]
        RegWrite["RegWrite<br/>vba_library.py:2156-2163"]
        FileCopy["FileCopy<br/>vba_library.py:714-725"]
    end
    
    subgraph "IOC Tracking"
        report_action["context.report_action()<br/>Track malicious activity"]
        Actions["IOCs & Actions<br/>Download URL, Execute Command, etc."]
    end
    
    URLDownload --> report_action
    Shell --> report_action
    RegWrite --> report_action
    FileCopy --> report_action
    report_action --> Actions
```

**External Function IOC Tracking**

External functions typically follow this pattern:
1. Extract and validate parameters
2. Report the action to the context as a potential IOC
3. Return a success value to continue emulation

Sources: [vipermonkey/core/vba_library.py:392-411](), [vipermonkey/core/vba_library.py:1279-1337]()

## Argument Processing and Type Coercion

### Argument Evaluation

The `eval_arg()` function in `vba_object.py` handles complex argument evaluation including variable lookup, expression evaluation, and type coercion.

```mermaid
graph TD
    eval_arg["eval_arg()<br/>vba_object.py:1217-1534"]
    
    subgraph "Evaluation Paths"
        VBA_Object["VBA_Object.eval()"]
        ConstantMath["Constant Math Expression<br/>Cached results"]
        ExcelCell["Excel Cell Access<br/>_read_from_excel()"]
        ObjectText["Object Text Access<br/>_read_from_object_text()"]
        Variable["Variable Lookup<br/>context.get()"]
        DocVariable["Document Variable<br/>context.get_doc_var()"]
    end
    
    eval_arg --> VBA_Object
    eval_arg --> ConstantMath
    eval_arg --> ExcelCell
    eval_arg --> ObjectText
    eval_arg --> Variable
    eval_arg --> DocVariable
```

**Argument Evaluation Decision Tree**

### Type Coercion System

ViperMonkey provides comprehensive type coercion to handle VBA's loose typing system:

| Function | Purpose | Handles |
|----------|---------|---------|
| `coerce_to_str()` | Convert to string | Unicode, byte arrays, Excel cells, NULL |
| `coerce_to_int()` | Convert to integer | Strings, floats, hex strings, NULL |
| `coerce_to_num()` | Convert to number | Strings with decimals, hex, NULL |
| `coerce_args()` | Bulk coercion | Mixed argument lists |

```python
def coerce_to_str(obj, zero_is_null=False):
    # Handle NULL/None as empty string
    if ((obj is None) or (obj == "NULL")):
        return ''
    
    # Handle byte arrays as character strings
    if (isinstance(obj, list)):
        r = ""
        for c in obj:
            if (c == 0): continue  # Skip null bytes
            try:
                r += chr(c)
            except:
                break
        return r
    
    # Handle Excel cell dictionaries
    if (isinstance(obj, dict) and ("value" in obj)):
        return coerce_to_str(obj["value"])
        
    return str(obj)
```

Sources: [vipermonkey/core/vba_object.py:1613-1676](), [vipermonkey/core/vba_object.py:1686-1738]()

## Context Integration

### Variable and State Management

VBA functions interact closely with the execution context for variable access, metadata reading, and action reporting.

```mermaid
graph TB
    subgraph "Function Execution Context"
        Function["VBA Function Instance"]
        Context["VBA Context<br/>Variable storage, metadata"]
        Actions["Action Reporter<br/>IOC tracking"]
        DocVars["Document Variables<br/>Form fields, properties"]
        Metadata["Document Metadata<br/>Built-in properties"]
    end
    
    Function --> Context
    Context --> Actions
    Context --> DocVars
    Context --> Metadata
    
    Function --> Actions
```

**Context Interaction Patterns**

Functions commonly use these context operations:

- `context.get(variable)` - Retrieve variable values
- `context.set(variable, value)` - Set variable values  
- `context.report_action(type, data, source)` - Report potential malicious activity
- `context.get_doc_var(name)` - Access document variables and form fields
- `context.read_metadata_item(property)` - Read document metadata

Sources: [vipermonkey/core/vba_library.py:1157-1178](), [vipermonkey/core/vba_library.py:1279-1316]()

## JIT Compilation Support

### Python Code Generation

For performance optimization, VBA functions can be converted to Python code for direct execution, bypassing the VBA interpretation layer.

```mermaid
graph LR
    subgraph "JIT Compilation"
        VBAFunc["VBA Function Call"]
        to_python["to_python() Method<br/>vba_object.py:862-947"]
        PythonCode["Generated Python Code"]
        exec_python["exec() Evaluation"]
        Result["Function Result"]
    end
    
    VBAFunc --> to_python
    to_python --> PythonCode
    PythonCode --> exec_python
    exec_python --> Result
```

**JIT Function Compilation Flow**

The JIT system generates Python equivalents of VBA function calls:

```python
def to_python(arg, context, params=None, indent=0):
    # VBA Object with to_python method?
    if (hasattr(arg, "to_python")):
        return arg.to_python(context, params=params, indent=indent)
    
    # String literal needs escaping
    elif (isinstance(arg, str)):
        escaped = arg.replace("\\", "\\\\").replace('"', '\\"')
        return '"' + escaped + '"'
    
    # Default string conversion
    else:
        return str(arg)
```

The generated Python code includes:
- Boilerplate imports for VBA library functions
- Variable initialization from context
- Function call translation to Python equivalents
- Result variable updates back to context

Sources: [vipermonkey/core/vba_object.py:862-947](), [vipermonkey/core/vba_object.py:1084-1215]()

---

# Page: Built-in Function Library

# Built-in Function Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/vba_library.py](vipermonkey/core/vba_library.py)

</details>



This page documents the VBA built-in function library that provides comprehensive emulation of Visual Basic for Applications functions during macro analysis. The library contains over 200 emulated VBA functions, methods, and constants that enable realistic execution of VBA code without requiring an actual Microsoft Office environment.

For information about the core evaluation framework that calls these functions, see [Object Model and Evaluation](#4.2). For details about VBA language parsing and emulation architecture, see [VBA Language Implementation](#3).

## Architecture Overview

The built-in function library serves as the runtime environment for VBA macro emulation, providing implementations for standard VBA functions that malware commonly uses.

```mermaid
graph TB
    subgraph "VBA Execution Context"
        A[vba_context.py] --> B["VBA_LIBRARY Dictionary"]
        B --> C["Function Lookup"]
    end
    
    subgraph "Function Library Core"
        D[VbaLibraryFunc] --> E["Function Classes"]
        E --> F["eval() Methods"]
        F --> G["Action Reporting"]
    end
    
    subgraph "Function Categories"
        H["String Functions<br/>Left, Right, Mid, Len"]
        I["Math Functions<br/>Abs, Sin, Cos, Sqr"]
        J["File I/O Functions<br/>Open, Close, WriteLine"]
        K["System Functions<br/>Shell, Environ, Execute"]
        L["Excel Functions<br/>Cells, Range, Worksheets"]
    end
    
    C --> D
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    
    G --> M["IOC Generation"]
    G --> N["Malware Behavior Tracking"]
```

**Function Registration and Execution Flow**

```mermaid
graph LR
    A["VBA Code:<br/>Chr(65)"] --> B["Function Call"]
    B --> C["run_function()"]
    C --> D["VBA_LIBRARY Lookup"]
    D --> E["Chr Class Instance"]
    E --> F["Chr.eval()"]
    F --> G["Return 'A'"]
    
    H["Library Registration"] --> I["_class.__name__.lower()"]
    I --> J["VBA_LIBRARY[name] = _class()"]
```

Sources: [vipermonkey/core/vba_library.py:147-161](), [vipermonkey/core/vba_library.py:5519-5552]()

## Function Implementation Framework

All VBA functions inherit from the `VbaLibraryFunc` base class and implement standardized evaluation methods.

### Core Function Structure

| Component | Purpose | Example |
|-----------|---------|---------|
| `eval(context, params)` | Main function execution | Returns processed result |
| `num_args()` | Specify expected parameter count | Optional validation |
| `return_type()` | Indicate return data type | Used for type checking |

### Function Registration Process

Functions are automatically registered in the `VBA_LIBRARY` dictionary using their class names:

```mermaid
graph TD
    A["Function Class Definition"] --> B["Class Name Extraction"]
    B --> C["Convert to Lowercase"]
    C --> D["Create Instance"]
    D --> E["Register in VBA_LIBRARY"]
    
    F["MsgBox Class"] --> G["'msgbox'"]
    H["Chr Class"] --> I["'chr'"]
    J["Shell Class"] --> K["'shell'"]
    
    G --> L["VBA_LIBRARY['msgbox']"]
    I --> M["VBA_LIBRARY['chr']"]
    K --> N["VBA_LIBRARY['shell']"]
```

Sources: [vipermonkey/core/vba_library.py:5519-5552]()

## Function Categories

The library organizes functions into logical categories based on their primary purpose and VBA functional domains.

### String Manipulation Functions

| Function | Purpose | Implementation Class |
|----------|---------|---------------------|
| `Left` | Extract leftmost characters | `Left` |
| `Right` | Extract rightmost characters | `Right` |
| `Mid` | Extract substring | `Mid` |
| `Len` | String length calculation | `Len` |
| `Trim` | Remove whitespace | `Trim` |
| `Replace` | String replacement | `Replace` |
| `Split` | String splitting | `Split` |
| `StrConv` | String conversion | `StrConv` |

### Mathematical Functions

| Function | Purpose | Implementation Class |
|----------|---------|---------------------|
| `Abs` | Absolute value | `Abs` |
| `Sin` | Sine calculation | `Sin` |
| `Cos` | Cosine calculation | `Cos` |
| `Sqr` | Square root | `Sqr` |
| `Int` | Integer conversion | `Int` |
| `Hex` | Hexadecimal conversion | `Hex` |
| `Rnd` | Random number generation | `Rnd` |

### File and I/O Operations

| Function | Purpose | Implementation Class |
|----------|---------|---------------------|
| `Open` | File opening | `Open` |
| `Close` | File closing | `Close` |
| `WriteLine` | File writing | `WriteLine` |
| `ReadText` | File reading | `ReadText` |
| `CreateTextFile` | File creation | `CreateTextFile` |

Sources: [vipermonkey/core/vba_library.py:1011-1156](), [vipermonkey/core/vba_library.py:2075-2132](), [vipermonkey/core/vba_library.py:5213-5280]()

## Critical Security Functions

The library includes special handling for functions commonly used in malware to track malicious behavior.

### Command Execution Functions

```mermaid
graph TD
    A["Command Execution Detection"] --> B["Shell()"]
    A --> C["WScript.Shell.Run()"]
    A --> D["Execute()"]
    A --> E["CallByName()"]
    
    B --> F["context.report_action()"]
    C --> F
    D --> F
    E --> F
    
    F --> G["'Execute Command' Action"]
    F --> H["Command String Capture"]
    F --> I["IOC Generation"]
```

### Network Communication Functions

| Function | Malware Usage | Emulation Response |
|----------|---------------|-------------------|
| `URLDownloadToFile` | Download payloads | Log URL and file path |
| `Navigate` | Web requests | Capture destination URLs |
| `Open` (HTTP) | HTTP communications | Track GET requests |
| `SetRequestHeader` | HTTP headers | Log header values |

### File System Manipulation

| Function | Malware Usage | Emulation Response |
|----------|---------------|-------------------|
| `CreateTextFile` | Drop files | Track file creation |
| `DeleteFile` | Clean up traces | Log file deletion |
| `FileCopy` | Stage payloads | Track file operations |
| `Kill` | Delete evidence | Log file removal |

Sources: [vipermonkey/core/vba_library.py:1279-1316](), [vipermonkey/core/vba_library.py:392-411](), [vipermonkey/core/vba_library.py:5213-5249]()

## Excel Integration Functions

The library provides comprehensive Excel object model emulation for analyzing Excel-based malware.

### Cell Access Functions

```mermaid
graph LR
    A["Excel Functions"] --> B["Cells(row, col)"]
    A --> C["Range('A1:B10')"]
    A --> D["Worksheets(name)"]
    A --> E["Value property"]
    
    B --> F["_read_cell()"]
    C --> G["_read_cell_list()"]
    D --> H["Sheet Selection"]
    E --> I["Cell Content Extraction"]
    
    F --> J["Cell Dictionary"]
    G --> K["Cell Array"]
    H --> L["Sheet Object"]
    I --> M["Cell Value"]
```

### Workbook Navigation

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `Cells` | Cell access | Row/column indexing, sheet selection |
| `Range` | Range operations | Single cells and cell ranges |
| `Sheets`/`Worksheets` | Sheet selection | Name and index-based access |
| `UsedRange` | Active area | Identifies populated cells |

Sources: [vipermonkey/core/vba_library.py:4435-4547](), [vipermonkey/core/vba_library.py:4650-4859](), [vipermonkey/core/vba_library.py:4549-4601]()

## Action Reporting and IOC Generation

Functions integrate with the analysis framework to generate Indicators of Compromise (IOCs) and track malicious behavior.

### Behavior Tracking Pattern

```mermaid
graph TD
    A["Function Execution"] --> B["Extract Parameters"]
    B --> C["Identify Malicious Patterns"]
    C --> D["context.report_action()"]
    
    D --> E["Action Type"]
    D --> F["Action Data"]
    D --> G["Function Context"]
    
    E --> H["'Execute Command'"]
    E --> I["'Download URL'"]
    E --> J["'Write File'"]
    E --> K["'Registry Write'"]
    
    H --> L["IOC Database"]
    I --> L
    J --> L
    K --> L
```

### Common Action Types

| Action Type | Triggered By | Information Captured |
|-------------|--------------|---------------------|
| Execute Command | `Shell`, `WScript.Shell.Run` | Command line strings |
| Download URL | `URLDownloadToFile`, `Navigate` | URLs and file paths |
| Write File | `WriteLine`, `CreateTextFile` | File paths and content |
| Registry Write | `RegWrite`, `SetStringValue` | Registry keys and values |
| External Call | DLL functions | Function names and parameters |

Sources: [vipermonkey/core/vba_library.py:143-145](), [vipermonkey/core/vba_library.py:397-401](), [vipermonkey/core/vba_library.py:488-490]()

## VBA Constants Library

The library includes essential VBA constants used throughout macro code.

### Message Box Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `vbOKOnly` | 0 | OK button only |
| `vbOKCancel` | 1 | OK and Cancel buttons |
| `vbYesNo` | 4 | Yes and No buttons |
| `vbCritical` | 16 | Critical message icon |

### String Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `vbCrLf` | '\r\n' | Carriage return + line feed |
| `vbTab` | '\t' | Tab character |
| `vbNullChar` | '\x00' | Null character |
| `vbNullString` | '' | Empty string |

Sources: [vipermonkey/core/vba_library.py:5561-5608]()

## Integration with Execution Context

The function library integrates tightly with the VBA execution context to maintain state and provide realistic emulation.

### Context Integration Points

```mermaid
graph TB
    A["VBA Function Call"] --> B["run_function()"]
    B --> C["VBA_LIBRARY Lookup"]
    C --> D["Function.eval(context, params)"]
    
    D --> E["Context Operations"]
    E --> F["Variable Access"]
    E --> G["File Management"]
    E --> H["Action Reporting"]
    E --> I["Error Handling"]
    
    F --> J["context.get()/set()"]
    G --> K["context.open_file()"]
    H --> L["context.report_action()"]
    I --> M["context.set_error()"]
```

### State Management

Functions access shared execution state through the context parameter:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Variable access | `context.get()`, `context.set()` | Read/write variables |
| File operations | `context.open_file()`, `context.write_file()` | File I/O tracking |
| Error handling | `context.set_error()` | Exception simulation |
| IOC reporting | `context.report_action()` | Behavior logging |

Sources: [vipermonkey/core/vba_library.py:147-161](), [vipermonkey/core/vba_library.py:85-130]()

---

# Page: Object Model and Evaluation

# Object Model and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/vba_context.py](vipermonkey/core/vba_context.py)
- [vipermonkey/core/vba_object.py](vipermonkey/core/vba_object.py)

</details>



This document covers the core object model and evaluation framework that powers ViperMonkey's VBA emulation engine. It explains how VBA language constructs are represented as Python objects, how these objects are evaluated during emulation, and the Just-In-Time (JIT) compilation system that optimizes performance.

For information about the built-in VBA functions that are emulated, see [Built-in Function Library](#4.1). For details about VBA language parsing and grammar implementation, see [Grammar and Parsing](#3.1).

## Core Object Model

ViperMonkey represents all VBA language constructs as Python objects inheriting from the `VBA_Object` base class. This unified object model enables consistent evaluation, visitor pattern traversal, and JIT compilation across all VBA elements.

### VBA_Object Base Class

The `VBA_Object` class serves as the foundation for all emulated VBA constructs including statements, expressions, procedures, and literals.

```mermaid
graph TB
    subgraph "VBA Object Model"
        VBA_Object["VBA_Object<br/>Base Class"]
        VbaLibraryFunc["VbaLibraryFunc<br/>Marker Interface"]
        
        subgraph "Core Methods"
            eval_method["eval(context, params)"]
            to_python_method["to_python(context, indent)"]
            get_children_method["get_children()"]
            accept_method["accept(visitor)"]
        end
        
        subgraph "Object Attributes"
            original_str["original_str"]
            location["location"]
            tokens["tokens"]
            children["_children"]
        end
        
        VBA_Object --> eval_method
        VBA_Object --> to_python_method
        VBA_Object --> get_children_method
        VBA_Object --> accept_method
        VBA_Object --> original_str
        VBA_Object --> location
        VBA_Object --> tokens
        VBA_Object --> children
    end
```

Every VBA object contains parsing metadata and implements core evaluation methods:

- `eval()` - Executes the VBA construct in the given context
- `to_python()` - Generates equivalent Python code for JIT compilation
- `get_children()` - Returns child VBA objects for tree traversal
- `accept()` - Supports visitor pattern for analysis passes

Sources: [vipermonkey/core/vba_object.py:129-194]()

### Context Management System

The `Context` class manages the execution environment during VBA emulation, including variable scoping, file operations, error handling, and execution state.

```mermaid
graph TB
    subgraph "Context Management Architecture"
        Context["Context<br/>Execution Environment"]
        
        subgraph "Variable Storage"
            globals_dict["globals<br/>Global Variables"]
            locals_dict["locals<br/>Local Variables"]
            doc_vars["doc_vars<br/>Document Variables"]
            types_dict["types<br/>Variable Types"]
        end
        
        subgraph "Execution State"
            call_stack["call_stack<br/>Function Call Stack"]
            loop_stack["loop_stack<br/>Loop Nesting"]
            error_handler["error_handler<br/>On Error Handler"]
            with_prefix["with_prefix<br/>With Statement Context"]
        end
        
        subgraph "File Operations"
            open_files["open_files<br/>Simulated Open Files"]
            closed_files["closed_files<br/>Completed File Contents"]
            file_id_map["file_id_map<br/>File ID Mapping"]
        end
        
        Context --> globals_dict
        Context --> locals_dict
        Context --> doc_vars
        Context --> types_dict
        Context --> call_stack
        Context --> loop_stack
        Context --> error_handler
        Context --> with_prefix
        Context --> open_files
        Context --> closed_files
        Context --> file_id_map
    end
```

The context provides methods for variable access with complex resolution logic:
- `get()` - Retrieves variables with scope resolution and wildcard matching
- `set()` - Stores variables with automatic type conversion
- `contains()` - Checks variable existence across all scopes

Sources: [vipermonkey/core/vba_context.py:161-359](), [vipermonkey/core/vba_context.py:831-1007]()

## Evaluation Framework

The evaluation system processes VBA objects through a multi-stage pipeline that handles argument resolution, type coercion, caching, and execution.

### Argument Evaluation Pipeline

```mermaid
flowchart TD
    A["eval_arg(arg, context)"] --> B{"Check Limits<br/>limits_exceeded()"}
    B --> |"Limits OK"| C{"Constant Math?<br/>is_constant_math()"}
    B --> |"Limits Exceeded"| ERROR["Throw RuntimeError"]
    
    C --> |"Yes"| D{"Cached Value?<br/>get_cached_value()"}
    C --> |"No"| E["Continue Evaluation"]
    
    D --> |"Found"| RETURN_CACHED["Return Cached Result"]
    D --> |"Not Found"| E
    
    E --> F{"Excel Cell?<br/>_read_from_excel()"}
    F --> |"Yes"| G["Evaluate Excel Reference"]
    F --> |"No"| H{"Object Text?<br/>_read_from_object_text()"}
    
    H --> |"Yes"| I["Extract Shape/Object Text"]
    H --> |"No"| J{"VBA_Object?"}
    
    J --> |"Yes"| K["Call obj.eval(context)"]
    J --> |"No"| L{"String Variable?"}
    
    L --> |"Yes"| M["context.get(variable_name)"]
    L --> |"No"| N["Return Literal Value"]
    
    G --> O{"Cache Result?"}
    I --> O
    K --> O
    M --> O
    N --> FINAL["Return Final Result"]
    
    O --> |"Constant Math"| P["set_cached_value()"]
    O --> |"Not Constant"| FINAL
    P --> FINAL
```

The `eval_arg()` function handles complex resolution including Excel cell references, object text extraction, variable lookups, and document properties.

Sources: [vipermonkey/core/vba_object.py:1217-1534]()

### Type Coercion System

ViperMonkey implements VBA's type coercion rules through specialized conversion functions that handle the nuances of VBA data types.

```mermaid
graph TB
    subgraph "Type Coercion Functions"
        coerce_to_str["coerce_to_str(obj)<br/>Convert to String"]
        coerce_to_int["coerce_to_int(obj)<br/>Convert to Integer"]  
        coerce_to_num["coerce_to_num(obj)<br/>Convert to Number"]
        coerce_args["coerce_args(args)<br/>Coerce Argument Lists"]
        
        subgraph "String Conversion Rules"
            str_null["None/NULL → ''"]
            str_unicode["Unicode → UTF-8"]
            str_bytelist["[bytes] → string"]
            str_excel["Excel Dict → value"]
        end
        
        subgraph "Integer Conversion Rules"
            int_null["None/NULL → 0"]
            int_float_str["'3.14' → 3"]
            int_hex["'&hFF' → 255"]
            int_nullbytes["'\\x00\\x00' → 0"]
        end
        
        subgraph "Number Conversion Rules"  
            num_comma["'123,456' → 123"]
            num_float["'3.14' → 3.14"]
            num_hex["'&hFF' → 255"]
        end
        
        coerce_to_str --> str_null
        coerce_to_str --> str_unicode
        coerce_to_str --> str_bytelist
        coerce_to_str --> str_excel
        
        coerce_to_int --> int_null
        coerce_to_int --> int_float_str
        coerce_to_int --> int_hex
        coerce_to_int --> int_nullbytes
        
        coerce_to_num --> num_comma
        coerce_to_num --> num_float
        coerce_to_num --> num_hex
    end
```

The coercion system handles VBA-specific behaviors like treating NULL as empty string or zero, parsing hex literals with `&h` prefix, and converting byte arrays to strings.

Sources: [vipermonkey/core/vba_object.py:1613-1884]()

## JIT Compilation System

ViperMonkey includes a Just-In-Time compilation feature that converts VBA loops to equivalent Python code for dramatically improved performance on computation-heavy macros.

### JIT Compilation Pipeline

```mermaid
flowchart TD
    A["_eval_python(loop, context)"] --> B{"JIT Enabled?<br/>context.do_jit"}
    B --> |"No"| RETURN_FALSE["Return False"]
    B --> |"Yes"| C{"Check Exclusions<br/>Execute/Eval calls?"}
    
    C --> |"Has Dynamic Code"| LOG_SKIP["Log Skip Reason<br/>Return False"]
    C --> |"Safe for JIT"| D{"Cached Result?<br/>jit_cache"}
    
    D --> |"Found"| E["Apply Cached Results"]
    D --> |"Not Cached"| F["Generate Python Code"]
    
    F --> G["_loop_vars_to_python()<br/>Initialize Variables"]
    G --> H["_called_funcs_to_python()<br/>Convert Functions"]
    H --> I["loop.to_python()<br/>Convert Loop Body"]
    I --> J["_updated_vars_to_python()<br/>Save Results"]
    
    J --> K["Add Boilerplate<br/>_boilerplate_to_python()"]
    K --> L{"Extended ASCII?<br/>VBA vs VBScript"}
    
    L --> |"VBA + Extended ASCII"| LOG_SKIP
    L --> |"Safe"| M["exec(python_code)"]
    
    M --> N{"Execution Success?"}
    N --> |"Exception"| O["Cache Error<br/>Return False"]
    N --> |"Success"| P["Update Context Variables"]
    
    E --> RETURN_TRUE["Return True"]
    P --> Q["Cache Results"]
    Q --> RETURN_TRUE
    O --> RETURN_FALSE
```

The JIT system performs safety checks to avoid compiling code with dynamic execution (`Execute`, `Eval`) or VBA-specific extended ASCII handling that doesn't translate cleanly to Python.

Sources: [vipermonkey/core/vba_object.py:1084-1215]()

### Variable Initialization for JIT

```mermaid
graph TB
    subgraph "JIT Variable Setup Process"
        get_var_vals["_get_var_vals(loop, context)"]
        
        subgraph "Variable Analysis"
            var_visitor["var_in_expr_visitor<br/>Find RHS Variables"]
            lhs_visitor["lhs_var_visitor<br/>Find LHS Variables"]
            infer_type["_infer_type()<br/>Type Inference"]
        end
        
        subgraph "Value Resolution"
            context_get["context.get(var_name)<br/>Current Values"]
            type_inference["Infer from Usage<br/>STRING vs INTEGER"]
            default_values["Default: 0 or ''"]
        end
        
        subgraph "Python Code Generation"
            loop_vars_python["_loop_vars_to_python()<br/>Variable Initialization"]
            to_python_calls["var.to_python()<br/>Value Conversion"]
            boilerplate["_boilerplate_to_python()<br/>Import Statements"]
        end
        
        get_var_vals --> var_visitor
        get_var_vals --> lhs_visitor
        var_visitor --> context_get
        lhs_visitor --> context_get
        context_get --> infer_type
        infer_type --> type_inference
        type_inference --> default_values
        default_values --> loop_vars_python
        loop_vars_python --> to_python_calls
        to_python_calls --> boilerplate
    end
```

The JIT compiler analyzes variable usage patterns to infer types for undefined variables, choosing between STRING and INTEGER based on how variables are used in expressions.

Sources: [vipermonkey/core/vba_object.py:631-663](), [vipermonkey/core/vba_object.py:665-834](), [vipermonkey/core/vba_object.py:836-860]()

## Caching and Optimization

ViperMonkey employs several caching strategies to avoid redundant computation during emulation.

### Expression Caching System

```mermaid
graph LR
    subgraph "Constant Expression Cache"
        constant_expr_cache["constant_expr_cache<br/>Global Cache Dict"]
        
        subgraph "Cache Operations"
            is_constant_math["is_constant_math()<br/>Check if Cacheable"]
            get_cached_value["get_cached_value()<br/>Retrieve if Exists"]
            set_cached_value["set_cached_value()<br/>Store Result"]
        end
        
        subgraph "Cache Criteria"
            no_variables["No Variables<br/>All Literals"]
            no_excel["No Excel Objects<br/>Static References"]
            numeric_result["Numeric Result<br/>int/float/complex"]
        end
        
        is_constant_math --> no_variables
        is_constant_math --> no_excel
        get_cached_value --> constant_expr_cache
        set_cached_value --> numeric_result
        set_cached_value --> constant_expr_cache
    end
```

The caching system uses regex patterns to identify pure mathematical expressions with literal values, avoiding expensive re-evaluation of constant calculations.

### JIT Result Caching

```mermaid
graph TB
    subgraph "JIT Cache Management"
        jit_cache["jit_cache<br/>Global JIT Results"]
        
        subgraph "Cache Keys"
            python_code["Generated Python Code<br/>Complete Code String"]
            code_hash["Content-Based Key<br/>Exact Match Required"]
        end
        
        subgraph "Cache Values"
            var_updates["Variable Updates<br/>Final Variable States"]
            error_marker["'ERROR' Marker<br/>Failed Execution"]
            shellcode_data["Shellcode Bytes<br/>Memory Modifications"]
        end
        
        jit_cache --> python_code
        python_code --> code_hash
        jit_cache --> var_updates
        jit_cache --> error_marker
        var_updates --> shellcode_data
    end
```

JIT compilation results are cached using the complete generated Python code as the key, allowing identical loops to reuse previous execution results without recompilation.

Sources: [vipermonkey/core/vba_object.py:424-470](), [vipermonkey/core/vba_object.py:472-504](), [vipermonkey/core/vba_object.py:1080-1082]()

---

# Page: Data Extraction and Processing

# Data Extraction and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/.prospector.yaml](vipermonkey/.prospector.yaml)
- [vipermonkey/core/.prospector.yaml](vipermonkey/core/.prospector.yaml)
- [vipermonkey/core/excel.py](vipermonkey/core/excel.py)
- [vipermonkey/core/read_ole_fields.py](vipermonkey/core/read_ole_fields.py)

</details>



This document covers ViperMonkey's data extraction and processing capabilities, which extract and normalize various types of data from Office documents beyond just VBA macro code. This includes extracting text from OLE objects, form controls, embedded shapes, Excel spreadsheet cells, and other document elements that malicious VBA code may reference during execution.

For information about VBA code parsing and emulation, see [VBA Language Implementation](#3). For details about the execution context that uses extracted data, see [Execution Context and State Management](#2.2).

## Data Extraction Pipeline

ViperMonkey's data extraction system operates on multiple types of Office document formats and extracts various embedded data elements that VBA macros may access at runtime. The extraction process runs parallel to VBA code parsing and feeds extracted values into the execution context.

```mermaid
flowchart TD
    A[Office Document] --> B["filetype detection"]
    B --> C{"Office Format?"}
    
    C -->|Office 97| D["read_ole_fields"]
    C -->|Office 2007+| E["ZIP extraction"]
    C -->|Excel| F["excel.py processing"]
    
    subgraph OLE["OLE Data Extraction"]
        D --> G["get_ole_textbox_values1()"]
        D --> H["get_ole_textbox_values2()"]
        D --> I["get_msftedit_variables()"]
    end
    
    subgraph Modern["2007+ Document Processing"]
        E --> J["get_shapes_text_values_2007()"]
        E --> K["get_drawing_titles()"]
        E --> L["get_customxml_text()"]
        E --> M["get_defaulttargetframe_text()"]
        E --> N["get_vbaprojectbin()"]
    end
    
    subgraph Excel["Excel Processing"]
        F --> O["load_excel_libreoffice()"]
        F --> P["load_excel_xlrd()"]
        O --> Q["ExcelBook"]
        P --> Q
        Q --> R["pull_cells_workbook()"]
    end
    
    G --> S["VBA Context Integration"]
    H --> S
    I --> S
    J --> S
    K --> S
    L --> S
    M --> S
    R --> S
    
    S --> T["Variable/Value Pairs"]
    T --> U["Runtime Emulation"]
```

**Sources:** [vipermonkey/core/read_ole_fields.py:1-2000](), [vipermonkey/core/excel.py:1-807]()

## OLE Object Processing

The `read_ole_fields` module provides the core functionality for extracting text values from OLE objects embedded in Office 97 documents. This system uses pattern matching and binary data parsing to locate and extract text associated with form controls, text boxes, and other interactive elements.

```mermaid
graph TB
    subgraph MainFunctions["Primary Extraction Functions"]
        A["get_ole_textbox_values1()"] --> B["Pattern: DPB/GC chunk extraction"]
        C["get_ole_textbox_values2()"] --> D["Pattern: ID chunk extraction"] 
        E["get_msftedit_variables()"] --> F["Rich edit control parsing"]
    end
    
    subgraph HelperFunctions["Supporting Functions"]
        G["_get_field_names()"] --> H["VBA code analysis for object references"]
        I["_read_large_chunk()"] --> J["Binary chunk extraction with anchors"]
        K["_get_specific_names()"] --> L["Object name pattern matching"]
        M["_get_specific_values()"] --> N["Value extraction with regex patterns"]
    end
    
    subgraph Utilities["Utility Functions"]
        O["clean_names()"] --> P["Name validation and cleaning"]
        Q["remove_duplicates()"] --> R["Subsequence deduplication"]
        S["entropy()"] --> T["String randomness analysis"]
        U["is_garbage_vba()"] --> V["VBA quality assessment"]
    end
    
    A --> G
    C --> G
    C --> I
    I --> K
    I --> M
    K --> O
    M --> Q
    M --> S
```

**Sources:** [vipermonkey/core/read_ole_fields.py:937-1028](), [vipermonkey/core/read_ole_fields.py:1030-1172](), [vipermonkey/core/read_ole_fields.py:413-446]()

### OLE Data Extraction Methods

The system employs two primary approaches for extracting OLE object data, each targeting different document structures:

| Method | Function | Target Pattern | Use Case |
|--------|----------|----------------|----------|
| Method 1 | `get_ole_textbox_values1()` | `DPB=".*"` chunk | ActiveX object embedding with separated names/values |
| Method 2 | `get_ole_textbox_values2()` | `ID="{"` chunk | Standard form objects with co-located names/values |
| Rich Edit | `get_msftedit_variables()` | RTF pattern matching | Microsoft Rich Edit controls with embedded text |

**Sources:** [vipermonkey/core/read_ole_fields.py:1030-1172](), [vipermonkey/core/read_ole_fields.py:937-1028](), [vipermonkey/core/read_ole_fields.py:413-446]()

### Binary Pattern Recognition

The OLE extraction system uses specific binary patterns and anchors to locate data chunks within Office document streams:

```mermaid
graph LR
    subgraph Anchors["Chunk Anchors"]
        A["'ID=\"{'"] --> AA["Object definitions"]
        B["'\\x05\\x00\\x00\\x00\\x17\\x00'"] --> BB["Value sections"]
        C["'\\xd7\\x8c\\xfe\\xfb'"] --> CC["Alternative value markers"]
        D["'\\x00V\\x00B\\x00F\\x00r\\x00a\\x00m\\x00e\\x00'"] --> DD["VBFrame objects"]
    end
    
    subgraph Patterns["Extraction Patterns"]
        E["cruft_pats[]"] --> EE["Noise filtering"]
        F["name_pat1"] --> FF["Object name extraction"]
        G["val_pat"] --> GG["Value extraction with delimiters"]
        H["ascii_pat"] --> HH["ASCII string identification"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

**Sources:** [vipermonkey/core/read_ole_fields.py:614-629](), [vipermonkey/core/read_ole_fields.py:782-786](), [vipermonkey/core/read_ole_fields.py:902-914]()

## Office 2007+ Document Processing

For modern Office formats (DOCX, XLSX, PPTX), ViperMonkey extracts data from the underlying ZIP structure by parsing specific XML files and custom document properties.

```mermaid
flowchart TD
    A["unzip_data()"] --> B["ZIP file validation"]
    B --> C{"Extract Target Files"}
    
    C --> D["word/document.xml"]
    C --> E["docProps/custom.xml"] 
    C --> F["customXml/itemN.xml"]
    C --> G["word/vbaProject.bin"]
    C --> H["xl/vbaProject.bin"]
    
    D --> I["get_drawing_titles()"]
    E --> J["get_defaulttargetframe_text()"]
    F --> K["get_customxml_text()"]
    G --> L["get_vbaprojectbin()"]
    H --> L
    
    I --> M["Drawing object titles"]
    J --> N["Custom document properties"]
    K --> O["Custom XML part values"]
    L --> P["VBA project binary"]
    
    M --> Q["_clean_2007_text()"]
    N --> Q
    O --> Q
    
    Q --> R["XML entity decoding"]
    R --> S["Variable/Value pairs"]
```

**Sources:** [vipermonkey/core/read_ole_fields.py:127-175](), [vipermonkey/core/read_ole_fields.py:195-253](), [vipermonkey/core/read_ole_fields.py:304-361]()

## Excel Spreadsheet Processing

The Excel processing subsystem provides comprehensive support for reading spreadsheet data from both legacy (XLS) and modern (XLSX) formats through multiple extraction methods.

```mermaid
graph TB
    subgraph LoadingStrategies["Excel Loading Strategies"]
        A["load_excel()"] --> B["load_excel_libreoffice()"]
        A --> C["load_excel_xlrd()"]
        B --> D["subprocess soffice conversion"]
        C --> E["xlrd2 library parsing"]
    end
    
    subgraph DataStructures["Core Data Structures"]
        F["ExcelBook"] --> G["sheets[]"]
        F --> H["active_sheet_name"]
        G --> I["ExcelSheet"]
        I --> J["cells{(row,col): value}"]
        I --> K["name"]
    end
    
    subgraph CellAccess["Cell Access Methods"]
        L["cell(row, col)"] --> M["Direct cell lookup"]
        N["cell_dict(row, col)"] --> O["Cell with metadata"]
        P["pull_cells_sheet()"] --> Q["All cells as list"]
        R["pull_cells_workbook()"] --> S["All workbook cells"]
    end
    
    A --> F
    D --> T["_read_sheet_from_csv()"]
    E --> F
    T --> F
    F --> L
    F --> N
    F --> P
    F --> R
```

**Sources:** [vipermonkey/core/excel.py:292-319](), [vipermonkey/core/excel.py:719-806](), [vipermonkey/core/excel.py:599-717]()

### Excel Data Integration

The Excel processing system integrates with VBA emulation by providing cell data that macros can access through object model references:

| Access Pattern | Implementation | Example Reference |
|----------------|----------------|-------------------|
| Cell by index | `ExcelSheet.cell(row, col)` | `Cells(1, 1)` |
| Cell by name | Alpha-numeric conversion | `Range("A1")` |
| Sheet by index | `ExcelBook.sheet_by_index()` | `Worksheets(1)` |
| Sheet by name | `ExcelBook.sheet_by_name()` | `Worksheets("Sheet1")` |
| Workbook cells | `pull_cells_workbook()` | `ActiveWorkbook.Cells` |

**Sources:** [vipermonkey/core/excel.py:669-697](), [vipermonkey/core/excel.py:765-795](), [vipermonkey/core/excel.py:563-597]()

## Data Quality and Filtering

ViperMonkey implements several data quality mechanisms to filter out noise and identify meaningful extracted content:

```mermaid
graph TD
    subgraph QualityChecks["Data Quality Assessment"]
        A["is_garbage_vba()"] --> B["Non-ASCII character ratio analysis"]
        C["entropy()"] --> D["String randomness calculation"]
        E["is_name()"] --> F["Valid identifier pattern matching"]
    end
    
    subgraph Filtering["Content Filtering"]
        G["cruft_pats[]"] --> H["Microsoft Forms cruft removal"]
        I["clean_names()"] --> J["Object name sanitization"]
        K["remove_duplicates()"] --> L["Subsequence deduplication"]
    end
    
    subgraph Validation["Data Validation"]
        M["filetype detection"] --> N["PE file rejection"]
        O["stream_names filtering"] --> P["OLE stream name exclusion"]
        Q["bad_pct threshold"] --> R["Garbage ratio limits"]
    end
    
    A --> G
    C --> K
    E --> I
    B --> M
    D --> O
    F --> Q
```

**Sources:** [vipermonkey/core/read_ole_fields.py:62-111](), [vipermonkey/core/read_ole_fields.py:476-497](), [vipermonkey/core/read_ole_fields.py:1232-1270]()

The extracted data undergoes multiple validation and cleaning stages before integration with the VBA execution context, ensuring that only meaningful content influences macro behavior analysis while filtering out document formatting artifacts and Microsoft Office metadata.

---

# Page: OLE and Office Document Processing

# OLE and Office Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/.prospector.yaml](vipermonkey/.prospector.yaml)
- [vipermonkey/core/read_ole_fields.py](vipermonkey/core/read_ole_fields.py)

</details>



This section covers ViperMonkey's capability to extract and process embedded objects, form fields, and other OLE (Object Linking and Embedding) items from Microsoft Office documents. This functionality is essential for malware analysis as malicious VBA macros often store payloads or commands in OLE objects like text boxes, shapes, and custom document properties.

For information about Excel-specific processing, see [Excel and Spreadsheet Handling](#5.2). For VBA parsing and emulation details, see [VBA Language Implementation](#3).

## Processing Architecture

ViperMonkey's OLE processing system handles both legacy Office 97 (.doc, .xls) and modern Office 2007+ (.docx, .xlsx) formats using distinct extraction strategies. The system maps extracted object values to VBA variable names referenced in macro code.

```mermaid
graph TB
    subgraph "Office Document Types"
        DOC97["Office 97 Files<br/>(.doc, .xls)"]
        DOC2007["Office 2007+ Files<br/>(.docx, .xlsx)"]
    end
    
    subgraph "Extraction Engine"
        MAIN["get_ole_textbox_values()"]
        METHOD1["get_ole_text_method_1()"]
        METHOD2["get_ole_textbox_values1()"]
        METHOD3["get_ole_textbox_values2()"]
    end
    
    subgraph "Office 2007+ Processors"
        ZIP["unzip_data()"]
        DRAWINGS["get_drawing_titles()"]
        CUSTOMXML["get_customxml_text()"]
        DEFAULTFRAME["get_defaulttargetframe_text()"]
        VBAPROJECT["get_vbaprojectbin()"]
    end
    
    subgraph "Text Processing"
        CLEAN["_clean_text_for_name()"]
        VALIDATE["is_name() / clean_names()"]
        MERGE["_merge_ole_form_results()"]
    end
    
    DOC97 --> MAIN
    DOC2007 --> ZIP
    ZIP --> DRAWINGS
    ZIP --> CUSTOMXML
    ZIP --> DEFAULTFRAME
    ZIP --> VBAPROJECT
    
    MAIN --> METHOD1
    MAIN --> METHOD2
    MAIN --> METHOD3
    
    METHOD1 --> CLEAN
    METHOD2 --> CLEAN
    METHOD3 --> CLEAN
    
    CLEAN --> VALIDATE
    VALIDATE --> MERGE
```

**Sources:** [vipermonkey/core/read_ole_fields.py:2470-2664]()

## Core Extraction Functions

### Primary Extraction Interface

The `get_ole_textbox_values()` function serves as the main entry point for OLE text extraction. It automatically detects document format and applies appropriate extraction methods.

| Function | Purpose | Document Types |
|----------|---------|----------------|
| `get_ole_textbox_values()` | Main extraction interface | Office 97 & 2007+ |
| `get_ole_text_method_1()` | Campaign-specific heuristics | Office 97 |
| `get_ole_textbox_values1()` | ActiveX object embedding | Office 97 |
| `get_ole_textbox_values2()` | General form processing | Office 97 |

**Sources:** [vipermonkey/core/read_ole_fields.py:2470-2484](), [vipermonkey/core/read_ole_fields.py:1488-1502](), [vipermonkey/core/read_ole_fields.py:1030-1045](), [vipermonkey/core/read_ole_fields.py:937-954]()

### Office 2007+ Specialized Extractors

Modern Office formats store data in ZIP archives containing XML files. Each extractor targets specific XML components:

```mermaid
graph LR
    subgraph "Office 2007+ Archive"
        WORD["word/document.xml"]
        CUSTOM["docProps/custom.xml"]
        CUSTOMXML["customXml/itemNN.xml"]
        VBABIN["word/vbaProject.bin"]
    end
    
    subgraph "Extraction Functions"
        DRAWINGS["get_drawing_titles()"]
        DEFAULTFRAME["get_defaulttargetframe_text()"]
        CUSTOMXMLTEXT["get_customxml_text()"]
        VBAPROJECT["get_vbaprojectbin()"]
    end
    
    WORD --> DRAWINGS
    CUSTOM --> DEFAULTFRAME
    CUSTOMXML --> CUSTOMXMLTEXT
    VBABIN --> VBAPROJECT
```

**Sources:** [vipermonkey/core/read_ole_fields.py:195-253](), [vipermonkey/core/read_ole_fields.py:255-302](), [vipermonkey/core/read_ole_fields.py:304-361](), [vipermonkey/core/read_ole_fields.py:1174-1217]()

## Object Name Resolution

The system uses multiple heuristics to match extracted text values with VBA object references. It analyzes VBA code to identify referenced object names, then applies pattern matching against OLE data chunks.

### VBA Reference Analysis

```mermaid
graph TB
    VBACODE["VBA Macro Code"]
    
    subgraph "Pattern Extraction"
        FIELDPAT["r'(?:ThisDocument|ActiveDocument|\\w+)\\.(\\w+)'"]
        CAPTIONPAT["r'(\\w+)\\.Caption'"]
        PAGEPAT["r'(?:ThisDocument|ActiveDocument|\\w+)\\.(Pages\\(.+\\))'"]
    end
    
    subgraph "Name Sets"
        OBJECTNAMES["object_names"]
        PAGENAMES["page_names"]
        CONTROLTIP["control_tip_var_names"]
    end
    
    VBACODE --> FIELDPAT
    VBACODE --> CAPTIONPAT
    VBACODE --> PAGEPAT
    
    FIELDPAT --> OBJECTNAMES
    CAPTIONPAT --> OBJECTNAMES
    PAGEPAT --> PAGENAMES
    
    OBJECTNAMES --> CONTROLTIP
```

**Sources:** [vipermonkey/core/read_ole_fields.py:553-596](), [vipermonkey/core/read_ole_fields.py:1819-1850]()

### Data Chunk Analysis

The system processes OLE data chunks using regex patterns to extract object names and associated text values. Multiple extraction patterns handle different OLE storage formats.

| Pattern Type | Regex | Purpose |
|--------------|-------|---------|
| Name Pattern | `r"(?:(?:\x17\x00)|(?:\x00\x80))(\w{2,})"` | Extract object names |
| Value Pattern | `r"(?:[\x02\x10]\x00\x00([\x09\x20-\x7f]{2,}))"` | Extract text values |
| ASCII Pattern | `r"(?:[\x20-\x7f]|\x0d\x0a){5,}"` | General string extraction |

**Sources:** [vipermonkey/core/read_ole_fields.py:902-935](), [vipermonkey/core/read_ole_fields.py:781-880](), [vipermonkey/core/read_ole_fields.py:1077-1097]()

## Text Processing and Validation

### Cruft Removal

The system removes Microsoft Office formatting artifacts and structural elements from extracted text using predefined patterns:

```mermaid
graph TB
    RAWTEXT["Raw Extracted Text"]
    
    subgraph "Cruft Patterns"
        FORMS["'Microsoft Forms 2.0 Form'"]
        RTF["'\\{\\\\rtf1\\\\ansi\\\\ansicpg\\d+'"]
        GUIDS["'&H\\d+=\\{[A-Z0-9]+'"]
        SCHEMAS["'http://schemas.openxmlformats.org/'"]
    end
    
    subgraph "Cleanup Functions"
        CLEANTEXT["_clean_text_for_name()"]
        REMOVECRUFT["cruft_pats removal"]
        STRIPNAMES["strip_name()"]
    end
    
    RAWTEXT --> REMOVECRUFT
    FORMS --> REMOVECRUFT
    RTF --> REMOVECRUFT
    GUIDS --> REMOVECRUFT
    SCHEMAS --> REMOVECRUFT
    
    REMOVECRUFT --> CLEANTEXT
    CLEANTEXT --> STRIPNAMES
```

**Sources:** [vipermonkey/core/read_ole_fields.py:500-529](), [vipermonkey/core/read_ole_fields.py:2104-2194](), [vipermonkey/core/read_ole_fields.py:1219-1230]()

### Name Validation

Object names undergo validation to ensure they conform to VBA identifier rules and exclude system artifacts:

| Function | Purpose | Validation Rules |
|----------|---------|------------------|
| `is_name()` | Basic name validation | Must start with letter, max 5 bad chars |
| `clean_names()` | Batch name cleaning | Apply `is_name()` to name set |
| `strip_name()` | Character removal | Remove non-alphanumeric except underscore |

**Sources:** [vipermonkey/core/read_ole_fields.py:1232-1254](), [vipermonkey/core/read_ole_fields.py:1256-1270](), [vipermonkey/core/read_ole_fields.py:1219-1230]()

## Rich Edit Control Processing

ViperMonkey handles embedded rich edit controls that store variable/value mappings in RTF format. The `get_msftedit_variables()` function processes both Office 97 and 2007+ variants.

```mermaid
graph TB
    RICHEDIT["Rich Edit Control Data"]
    
    subgraph "Format Detection"
        OFFICE97["Office 97 Format"]
        OFFICE2007["Office 2007+ Format"]
    end
    
    subgraph "Processing Functions"
        MSFTEDIT97["get_msftedit_variables_97()"]
        RTFPARSE["RTF Pattern Parsing"]
    end
    
    subgraph "Output Format"
        VARNAME["Variable Name"]
        VARVALUE["Variable Value"]
        PAIRS["[(name, value), ...]"]
    end
    
    RICHEDIT --> OFFICE97
    RICHEDIT --> OFFICE2007
    
    OFFICE97 --> MSFTEDIT97
    MSFTEDIT97 --> RTFPARSE
    
    RTFPARSE --> VARNAME
    RTFPARSE --> VARVALUE
    VARNAME --> PAIRS
    VARVALUE --> PAIRS
```

**Sources:** [vipermonkey/core/read_ole_fields.py:413-446](), [vipermonkey/core/read_ole_fields.py:363-411]()

## Integration with VBA Emulation

The extracted OLE data integrates with ViperMonkey's VBA emulation engine by populating the execution context with object name/value mappings. This allows VBA code referencing form controls to access their extracted text values during emulation.

**Sources:** [vipermonkey/core/read_ole_fields.py:2470-2664](), [vipermonkey/core/read_ole_fields.py:2656-2704]()

---

# Page: Excel and Spreadsheet Handling

# Excel and Spreadsheet Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/.prospector.yaml](vipermonkey/core/.prospector.yaml)
- [vipermonkey/core/excel.py](vipermonkey/core/excel.py)
- [vipermonkey/export_all_excel_sheets.py](vipermonkey/export_all_excel_sheets.py)
- [vipermonkey/export_doc_text.py](vipermonkey/export_doc_text.py)

</details>



This document covers ViperMonkey's Excel and spreadsheet processing capabilities, including how Excel files are loaded, parsed, and integrated into VBA macro emulation. The system provides abstracted access to Excel workbook and worksheet data that can be referenced by VBA code during emulation.

For information about general Office document processing and OLE field extraction, see [OLE and Office Document Processing](#5.1).

## System Overview

ViperMonkey's Excel handling system provides a dual-strategy approach for reading Excel files, with fallback mechanisms to ensure broad compatibility across different Excel file formats and system configurations. The system abstracts Excel data into Python objects that can be accessed during VBA emulation.

```mermaid
flowchart TD
    A["Excel File Data"] --> B["load_excel()"]
    B --> C["load_excel_libreoffice()"]
    B --> D["load_excel_xlrd()"]
    
    C --> E["export_all_excel_sheets.py"]
    E --> F["CSV Files"]
    F --> G["_read_sheet_from_csv()"]
    
    D --> H["xlrd Library"]
    
    G --> I["ExcelBook"]
    H --> I
    
    I --> J["ExcelSheet Objects"]
    J --> K["Cell Access Methods"]
    
    K --> L["VBA Emulation Context"]
```

**Excel Loading Strategy Flow**

The system attempts LibreOffice-based loading first, then falls back to the xlrd Python library if needed.

Sources: [vipermonkey/core/excel.py:292-319]()

## Excel Loading Strategies

### Primary Strategy: LibreOffice Integration

The primary approach uses LibreOffice's headless mode and UNO API to export Excel sheets as CSV files, which are then parsed into ViperMonkey's internal data structures.

```mermaid
flowchart LR
    A["Excel File"] --> B["Temporary File"]
    B --> C["LibreOffice Headless"]
    C --> D["UNO API"]
    D --> E["export_all_excel_sheets.py"]
    E --> F["CSV Export"]
    F --> G["Sheet Parsing"]
    G --> H["ExcelBook Object"]
```

**LibreOffice Processing Pipeline**

The `load_excel_libreoffice()` function orchestrates this process by writing the Excel data to a temporary file, calling the export script, and parsing the resulting CSV files.

Sources: [vipermonkey/core/excel.py:168-264](), [vipermonkey/export_all_excel_sheets.py:185-260]()

### Fallback Strategy: xlrd Library

When LibreOffice is unavailable or fails, the system falls back to using the Python xlrd library for direct Excel file parsing.

| Strategy | File Types | Dependencies | Advantages |
|----------|------------|--------------|------------|
| LibreOffice | All Excel formats | LibreOffice, unotools | Comprehensive format support |
| xlrd | Excel 97 (.xls) | xlrd2/xlrd Python package | Lightweight, direct parsing |

Sources: [vipermonkey/core/excel.py:266-290]()

## Core Data Structures

### ExcelBook Class

The `ExcelBook` class represents an Excel workbook containing multiple sheets. It provides methods for sheet access by name or index.

```mermaid
classDiagram
    class ExcelBook {
        +List~ExcelSheet~ sheets
        +String active_sheet_name
        +sheet_names() List~String~
        +sheet_by_index(int) ExcelSheet
        +sheet_by_name(String) ExcelSheet
    }
    
    class ExcelSheet {
        +Dict cells
        +String name
        +cell(int, int) Object
        +cell_value(int, int) Object
        +cell_dict(int, int) Dict
        +num_rows() int
        +num_cols() int
    }
    
    ExcelBook "1" --> "*" ExcelSheet : contains
```

**Excel Data Structure Relationships**

Sources: [vipermonkey/core/excel.py:719-806](), [vipermonkey/core/excel.py:599-717]()

### ExcelSheet Class

Individual worksheets are represented by `ExcelSheet` objects, which store cell data in a dictionary mapping `(row, col)` tuples to cell values.

```python
# Cell storage format
cells = {
    (0, 0): "Header1",
    (0, 1): "Header2", 
    (1, 0): "Data1",
    (1, 1): 42
}
```

The class provides multiple cell access methods:
- `cell(row, col)` - Direct cell value access
- `cell_dict(row, col)` - Returns cell as dictionary with metadata
- Coordinate conversion between numeric and alphabetic formats (A1, B2, etc.)

Sources: [vipermonkey/core/excel.py:669-717]()

## Cell Access and Manipulation

### Cell Indexing and Coordinate Systems

The system supports both numeric `(row, col)` indexing and Excel-style alphanumeric references like "A1", "B2".

```mermaid
flowchart TD
    A["Cell Reference"] --> B["Numeric (0,0)"]
    A --> C["Alphanumeric 'A1'"] 
    
    B --> D["_get_alphanum_cell_index()"]
    C --> E["Coordinate Parsing"]
    
    D --> F["Cell Dictionary"]
    E --> F
    
    F --> G["'value': cell_data"]
    F --> H["'row': row_index"]
    F --> I["'col': col_index"] 
    F --> J["'index': 'A1'"]
```

**Cell Reference Conversion System**

Sources: [vipermonkey/core/excel.py:333-356](), [vipermonkey/core/excel.py:699-717]()

### Cell Data Extraction

The system provides comprehensive cell extraction capabilities through several utility functions:

- `pull_cells_sheet()` - Extract all cells from a single sheet
- `pull_cells_workbook()` - Extract cells from all sheets in a workbook  
- `get_largest_sheet()` - Identify the sheet with the most data

```mermaid
flowchart LR
    A["Sheet Object"] --> B["pull_cells_sheet()"]
    B --> C["_pull_cells_sheet_xlrd()"]
    B --> D["_pull_cells_sheet_internal()"]
    
    C --> E["Cell Dictionary List"]
    D --> E
    
    E --> F["Cell Metadata"]
    F --> G["value, row, col, index"]
```

**Cell Extraction Method Selection**

Sources: [vipermonkey/core/excel.py:542-597](), [vipermonkey/core/excel.py:442-540]()

## LibreOffice Integration Architecture

### Headless LibreOffice Process Management

The external script `export_all_excel_sheets.py` manages a headless LibreOffice instance for Excel processing.

```mermaid
flowchart TD
    A["is_office_running()"] --> B{"LibreOffice Running?"}
    B -->|No| C["run_soffice()"]
    B -->|Yes| D["connect()"]
    
    C --> E["Start Headless Process"]
    E --> F["wait_for_uno_api()"]
    F --> D
    
    D --> G["UNO Socket Connection"]
    G --> H["Calc Component"]
    H --> I["Sheet Enumeration"]
    I --> J["CSV Export"]
    
    J --> K["Clean Up Process"]
```

**LibreOffice Process Lifecycle**

The system automatically starts, manages, and terminates LibreOffice processes as needed for Excel processing.

Sources: [vipermonkey/export_all_excel_sheets.py:130-156](), [vipermonkey/export_all_excel_sheets.py:90-108]()

### UNO API Sheet Processing

The LibreOffice UNO API provides comprehensive access to Excel workbook structure and data.

| Operation | UNO Method | Purpose |
|-----------|------------|---------|
| Load Workbook | `Calc(context, url)` | Open Excel file |
| Get Active Sheet | `controller.ActiveSheet` | Identify current sheet |
| Enumerate Sheets | `sheets.createEnumeration()` | Iterate through worksheets |
| Export CSV | `store_to_url()` | Convert sheet to CSV |

Sources: [vipermonkey/export_all_excel_sheets.py:157-170](), [vipermonkey/export_all_excel_sheets.py:214-252]()

## CSV Processing and Sheet Reconstruction

### CSV Parsing with Embedded Data Handling

The system handles complex CSV data including embedded commas and newlines within cell values through an escaping mechanism.

```mermaid
flowchart TD
    A["CSV Data"] --> B["Character Parsing"]
    B --> C{"Inside Quotes?"}
    
    C -->|Yes| D["Escape Commas as #A_COMMA!!#"]
    C -->|Yes| E["Escape Newlines as #A_NEWLINE!!#"]
    C -->|No| F["Keep Original"]
    
    D --> G["Split by Commas"]
    E --> G
    F --> G
    
    G --> H["Restore Escaped Characters"]
    H --> I["Cell Value Dictionary"]
```

**CSV Cell Value Processing**

Sources: [vipermonkey/core/excel.py:69-140]()

### Sheet Name Processing

Sheet names undergo character fixing to handle hexadecimal character representations and special characters.

```python
# Sheet name fixing example
"Sheet0x200x30" → "Sheet 0"  # 0x20 becomes space, 0x30 becomes '0'
```

Sources: [vipermonkey/core/excel.py:142-166](), [vipermonkey/export_all_excel_sheets.py:172-183]()

## Integration with VBA Emulation

The Excel handling system integrates with ViperMonkey's VBA emulation engine by providing worksheet and cell data that VBA code can reference during execution. The `ExcelBook` and `ExcelSheet` objects are designed to be compatible with VBA object model expectations.

Key integration points:
- Cell references in VBA code resolve to `ExcelSheet.cell()` calls
- Worksheet names map to `ExcelSheet.name` properties  
- Range operations utilize the cell extraction utilities
- The largest sheet identification helps prioritize data for analysis

Sources: [vipermonkey/core/excel.py:358-398](), [vipermonkey/core/excel.py:321-331]()

---

# Page: Utilities and Support Systems

# Utilities and Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/utils.py](vipermonkey/core/utils.py)
- [vipermonkey/core/vb_str.py](vipermonkey/core/vb_str.py)
- [vipermonkey/core/vba_constants.py](vipermonkey/core/vba_constants.py)

</details>



This section covers the supporting infrastructure that enables VBA macro emulation in ViperMonkey. These utilities provide essential functionality for string handling, constant management, type conversion, and various helper functions that the core emulation engine depends on. The utilities handle the complex nuances of VBA's loosely-typed nature, character encoding differences, and provide Python-VBA compatibility layers.

For information about the core VBA emulation engine that uses these utilities, see [VBA Function Emulation](#4). For string-specific VBA constant definitions, see [String Handling and Constants](#6.1).

## System Architecture

The utilities and support systems form a foundational layer that enables accurate VBA emulation by handling the quirks and complexities of the VBA language that differ from Python's behavior.

```mermaid
graph TB
    subgraph "Core Emulation Engine"
        CONTEXT["vba_context.py<br/>Execution Context"]
        LIBRARY["vba_library.py<br/>Built-in Functions"]
        OBJECTS["vba_object.py<br/>Core Evaluation"]
    end
    
    subgraph "Utilities and Support Systems"
        UTILS["utils.py<br/>Core Utilities"]
        CONSTANTS["vba_constants.py<br/>VBA Constants"]
        VBSTR["vb_str.py<br/>String Handling"]
    end
    
    subgraph "Utility Functions"
        CONVERT["safe_str_convert()<br/>safe_plus()<br/>safe_equals()"]
        INFIX["Infix Class<br/>Custom Operators"]
        REGEXP["vb_RegExp<br/>Pattern Matching"]
        TYPECONV["int_convert()<br/>str_convert()"]
    end
    
    subgraph "Constants Management"
        CONSTMAP["VbaConstants Class<br/>Global Constants Map"]
        LOOKUP["is_constant()<br/>get_constant()<br/>get_type()"]
    end
    
    subgraph "String Processing"
        VBSTRCLASS["VbStr Class<br/>Mixed ASCII/Wide Chars"]
        ENCODING["ASCII Mapping<br/>Wide Char Conversion"]
        STRUTILS["String Utilities<br/>Character Handling"]
    end
    
    CONTEXT --> UTILS
    LIBRARY --> UTILS
    OBJECTS --> UTILS
    
    CONTEXT --> CONSTANTS
    LIBRARY --> CONSTANTS
    
    LIBRARY --> VBSTR
    OBJECTS --> VBSTR
    
    UTILS --> CONVERT
    UTILS --> INFIX
    UTILS --> REGEXP
    UTILS --> TYPECONV
    
    CONSTANTS --> CONSTMAP
    CONSTANTS --> LOOKUP
    
    VBSTR --> VBSTRCLASS
    VBSTR --> ENCODING
    VBSTR --> STRUTILS
```

Sources: [vipermonkey/core/utils.py:1-395](), [vipermonkey/core/vba_constants.py:1-1881](), [vipermonkey/core/vb_str.py:1-447]()

## Core Utility Functions

The `utils.py` module provides essential utility functions that handle VBA's unique behavior patterns, particularly around type coercion and operator semantics.

```mermaid
graph TB
    subgraph "Type Conversion Utilities"
        SAFESTR["safe_str_convert()<br/>Unicode-safe string conversion"]
        INTCONV["int_convert()<br/>VBA NULL handling"]
        STRCONV["str_convert()<br/>Type coercion"]
    end
    
    subgraph "VBA Operator Emulation"
        INFIX["Infix Class<br/>Custom operator definition"]
        SAFEPLUS["safe_plus()<br/>String concat vs addition"]
        SAFEEQUALS["safe_equals()<br/>Loosely-typed comparison"]
        OPERATORS["plus, eq, neq<br/>Infix operators"]
    end
    
    subgraph "Helper Functions"
        SAFEPRINT["safe_print()<br/>Docker-safe output"]
        PYTHONFIX["fix_python_overlap()<br/>Keyword conflicts"]
        B64DECODE["b64_decode()<br/>Base64 decoding"]
        NUMBYTES["get_num_bytes()<br/>Integer sizing"]
    end
    
    subgraph "VBA Object Simulation"
        REGEXP["vb_RegExp Class<br/>Pattern matching<br/>Test(), Replace()"]
        STRIPCHARS["strip_nonvb_chars()<br/>Invalid character removal"]
    end
    
    INFIX --> OPERATORS
    SAFEPLUS --> OPERATORS
    SAFEEQUALS --> OPERATORS
    
    REGEXP --> STRIPCHARS
```

Sources: [vipermonkey/core/utils.py:56-72](), [vipermonkey/core/utils.py:73-88](), [vipermonkey/core/utils.py:90-144](), [vipermonkey/core/utils.py:244-288]()

### VBA Type Coercion Handling

One of the most critical aspects of VBA emulation is handling its loose typing system. The utility functions provide Python implementations that match VBA's behavior:

| Function | Purpose | VBA Behavior Emulated |
|----------|---------|----------------------|
| `safe_plus()` | Addition/concatenation | `1 + "3" = 4` but `"1" + 3 = "13"` |
| `safe_equals()` | Equality comparison | Type-aware comparison with NULL handling |
| `int_convert()` | Integer conversion | Handles VBA NULL, hex strings, floats |
| `str_convert()` | String conversion | VBA NULL becomes empty string |

Sources: [vipermonkey/core/utils.py:90-144](), [vipermonkey/core/utils.py:149-170](), [vipermonkey/core/utils.py:308-352](), [vipermonkey/core/utils.py:354-368]()

## VBA Constants Management System

The `vba_constants.py` module contains an extensive mapping of VBA built-in constants, providing a centralized system for constant lookup and type information.

```mermaid
graph TB
    subgraph "VbaConstants Class"
        INIT["__init__()<br/>Initialize constant maps"]
        GLOBALS["globals Dict<br/>Constant name -> value"]
        TYPES["types Dict<br/>Constant name -> type"]
    end
    
    subgraph "Constant Categories"
        KEYBOARD["Keyboard Constants<br/>vbKey*, vbKeyTab, etc."]
        COLORS["Color Constants<br/>vbBlack, vbRed, etc."]
        ENUMS["VBA Enumerations<br/>vbMsgBox*, vbFile*, etc."]
        SYSTEM["System Constants<br/>Operating system info"]
        EXCEL["Excel Constants<br/>xl*, error codes"]
        WORD["Word Constants<br/>wd*, document types"]
        OFFICE["Office Constants<br/>mso*, shared objects"]
    end
    
    subgraph "Access Functions"
        ISCONST["is_constant(name)<br/>Check existence"]
        GETCONST["get_constant(name)<br/>Retrieve value"]
        GETTYPE["get_type(name)<br/>Get data type"]
    end
    
    INIT --> GLOBALS
    INIT --> TYPES
    
    GLOBALS --> KEYBOARD
    GLOBALS --> COLORS
    GLOBALS --> ENUMS
    GLOBALS --> SYSTEM
    GLOBALS --> EXCEL
    GLOBALS --> WORD
    GLOBALS --> OFFICE
    
    ISCONST --> GLOBALS
    GETCONST --> GLOBALS
    GETTYPE --> TYPES
```

Sources: [vipermonkey/core/vba_constants.py:45-59](), [vipermonkey/core/vba_constants.py:70-79](), [vipermonkey/core/vba_constants.py:83-195]()

### Constant Categories and Implementation

The constants system organizes thousands of VBA constants into logical categories:

| Category | Examples | Count Range |
|----------|----------|-------------|
| Keyboard | `vbKeyEnter`, `vbKeyTab`, `vbKeyA` | ~100 |
| Colors | `vbBlack`, `vbRed`, `vb3DFace` | ~40 |
| Message Box | `vbOKCancel`, `vbCritical` | ~30 |
| File Attributes | `vbReadOnly`, `vbHidden` | ~10 |
| Excel Errors | `xlErrDiv0`, `xlErrNA` | ~10 |
| Word Enums | `wdStyleNormal`, `wdPageBreak` | ~500+ |

Sources: [vipermonkey/core/vba_constants.py:83-195](), [vipermonkey/core/vba_constants.py:202-240](), [vipermonkey/core/vba_constants.py:842-849]()

## VBA String Handling System

The `vb_str.py` module handles the complex reality of VBA strings, which can contain a mix of ASCII and wide characters, and uses Microsoft's proprietary extended ASCII character set.

```mermaid
graph TB
    subgraph "VbStr Class Architecture"
        CONSTRUCTOR["__init__(orig_str, is_vbscript)<br/>Create VB string object"]
        VBSTR["vb_str List<br/>Character array"]
        ORIGSTR["orig_str<br/>Original Python string"]
        ISVBS["is_vbscript<br/>VBScript vs VBA mode"]
    end
    
    subgraph "String Analysis Functions"
        ISWIDE["is_wide_str()<br/>Detect wide strings"]
        CONVERTWIDE["convert_wide_to_ascii()<br/>Wide to ASCII conversion"]
        ISMIXED["is_mixed_wide_ascii_str()<br/>Mixed character detection"]
        GETASCII["get_ms_ascii_value()<br/>MS ASCII code lookup"]
    end
    
    subgraph "Character Encoding"
        ASCIIMAP["ascii_map Dict<br/>MS extended ASCII mapping"]
        STRTOASCII["str_to_ascii_map<br/>String to code lookup"]
        WIDECHARS["Wide Character Handling<br/>Multi-byte sequences"]
    end
    
    subgraph "String Operations"
        TOPYSTR["to_python_str()<br/>Convert to Python string"]
        GETCHUNK["get_chunk(start, end)<br/>Extract substring"]
        UPDATECHUNK["update_chunk()<br/>Replace substring"]
        LEN["len()<br/>Character count"]
    end
    
    CONSTRUCTOR --> VBSTR
    CONSTRUCTOR --> ORIGSTR
    CONSTRUCTOR --> ISVBS
    
    CONSTRUCTOR --> ISWIDE
    CONSTRUCTOR --> CONVERTWIDE
    
    ASCIIMAP --> WIDECHARS
    GETASCII --> STRTOASCII
    STRTOASCII --> ASCIIMAP
    
    VBSTR --> TOPYSTR
    VBSTR --> GETCHUNK
    VBSTR --> UPDATECHUNK
    VBSTR --> LEN
```

Sources: [vipermonkey/core/vb_str.py:136-273](), [vipermonkey/core/vb_str.py:50-68](), [vipermonkey/core/vb_str.py:94-134](), [vipermonkey/core/vb_str.py:276-372]()

### Microsoft Extended ASCII Handling

VBA uses a different extended ASCII character set for byte values 128-255. The `VbStr` class maintains a comprehensive mapping to handle these characters correctly:

```mermaid
graph LR
    subgraph "ASCII Range 0-127"
        STANDARD["Standard ASCII<br/>Single byte chars"]
    end
    
    subgraph "Extended ASCII 128-255"
        MSEXTENDED["MS Extended ASCII<br/>Multi-byte UTF-8 sequences"]
        MAPPING["ascii_map<br/>Code -> byte arrays"]
    end
    
    subgraph "String Processing"
        PARSE["String Parsing<br/>Identify character types"]
        VBARRAY["VB String Array<br/>Mixed character storage"]
        OUTPUT["Python String Output<br/>UTF-8 compatible"]
    end
    
    STANDARD --> PARSE
    MSEXTENDED --> MAPPING
    MAPPING --> PARSE
    PARSE --> VBARRAY
    VBARRAY --> OUTPUT
```

Sources: [vipermonkey/core/vb_str.py:143-274](), [vipermonkey/core/vb_str.py:316-372]()

## Integration with Core Systems

The utilities and support systems are deeply integrated with ViperMonkey's core emulation engine, providing essential services that enable accurate VBA behavior simulation.

```mermaid
graph TB
    subgraph "Parser Layer"
        STATEMENTS["statements.py"]
        EXPRESSIONS["expressions.py"]
    end
    
    subgraph "Emulation Layer"
        CONTEXT["vba_context.py<br/>Execution Context"]
        LIBRARY["vba_library.py<br/>Function Library"]
        OBJECTS["vba_object.py<br/>Object Evaluation"]
    end
    
    subgraph "Support Systems"
        UTILS["utils.py<br/>Type conversion, operators"]
        CONSTANTS["vba_constants.py<br/>Constant lookup"]
        VBSTR["vb_str.py<br/>String handling"]
    end
    
    STATEMENTS --> CONTEXT
    EXPRESSIONS --> OBJECTS
    
    CONTEXT --> UTILS
    CONTEXT --> CONSTANTS
    
    LIBRARY --> UTILS
    LIBRARY --> CONSTANTS
    LIBRARY --> VBSTR
    
    OBJECTS --> UTILS
    OBJECTS --> VBSTR
    
    UTILS -.->|"safe_plus()<br/>safe_equals()<br/>type conversion"| LIBRARY
    CONSTANTS -.->|"get_constant()<br/>is_constant()"| CONTEXT
    VBSTR -.->|"VbStr objects<br/>string operations"| OBJECTS
```

Sources: [vipermonkey/core/utils.py:1-45](), [vipermonkey/core/vba_constants.py:45-69](), [vipermonkey/core/vb_str.py:136-273]()

---

# Page: String Handling and Constants

# String Handling and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/utils.py](vipermonkey/core/utils.py)
- [vipermonkey/core/vb_str.py](vipermonkey/core/vb_str.py)
- [vipermonkey/core/vba_constants.py](vipermonkey/core/vba_constants.py)

</details>



This document covers ViperMonkey's string handling capabilities and VBA constant management systems. These components provide accurate emulation of VBA string operations, character encoding handling, and the extensive library of built-in VBA constants required for proper macro analysis.

For information about VBA function emulation that uses these string utilities, see [Built-in Function Library](#4.1). For general utility functions beyond string handling, see [Metadata and Document Analysis](#6.2).

## String Representation and Encoding

ViperMonkey implements sophisticated string handling to accurately emulate VBA's unique approach to character encoding, particularly Microsoft's non-standard extended ASCII character set and mixed ASCII/wide character strings.

### VbStr Class Architecture

The core string representation is handled by the `VbStr` class, which manages VBA strings containing mixed ASCII and wide characters.

```mermaid
graph TB
    subgraph "String Input Processing"
        RAWSTR["Raw Python String"]
        UNICODE["Unicode Input"]
        VBSCRIPT["VBScript Mode"]
    end
    
    subgraph "VbStr Core"
        VBSTR["VbStr.__init__()"]
        ASCIIMAP["ascii_map Dictionary"]
        VBSTRLIST["vb_str List"]
        ORIGSTR["orig_str Storage"]
    end
    
    subgraph "String Operations"
        GETCHUNK["get_chunk()"]
        UPDATECHUNK["update_chunk()"]
        TOPYTHON["to_python_str()"]
        GETASCII["get_ms_ascii_value()"]
    end
    
    subgraph "Character Processing"
        WIDETEST["is_wide_str()"]
        ASCIICONV["convert_wide_to_ascii()"]
        MIXEDTEST["is_mixed_wide_ascii_str()"]
    end
    
    RAWSTR --> VBSTR
    UNICODE --> VBSTR
    VBSCRIPT --> VBSTR
    VBSTR --> ASCIIMAP
    VBSTR --> VBSTRLIST
    VBSTR --> ORIGSTR
    
    VBSTR --> GETCHUNK
    VBSTR --> UPDATECHUNK
    VBSTR --> TOPYTHON
    
    WIDETEST --> ASCIICONV
    MIXEDTEST --> GETASCII
    GETASCII --> ASCIIMAP
```

Sources: [vipermonkey/core/vb_str.py:136-447]()

### Microsoft Extended ASCII Mapping

VBA uses a non-standard extended ASCII character set for byte values above 127, which ViperMonkey handles through a comprehensive mapping system.

| ASCII Code Range | Handling Method | Purpose |
|------------------|-----------------|---------|
| 0-127 | Direct mapping | Standard ASCII characters |
| 128-255 | `ascii_map` lookup | Microsoft extended ASCII set |
| Multi-byte | Unicode conversion | Wide character support |

The `ascii_map` dictionary maps VBA ASCII codes to their multi-byte Unicode representations:

```mermaid
graph LR
    subgraph "VBA ASCII Codes"
        CODE128["128: Euro Symbol"]
        CODE130["130: Single Quote"]
        CODE147["147: Left Quote"]
        CODE148["148: Right Quote"]
    end
    
    subgraph "Unicode Byte Arrays"
        EURO["[226, 130, 172]"]
        SQUOTE["[226, 128, 154]"]
        LQUOTE["[226, 128, 156]"]
        RQUOTE["[226, 128, 157]"]
    end
    
    CODE128 --> EURO
    CODE130 --> SQUOTE
    CODE147 --> LQUOTE
    CODE148 --> RQUOTE
```

Sources: [vipermonkey/core/vb_str.py:143-274]()

## String Utility Functions

ViperMonkey provides a comprehensive set of utility functions that handle VBA's loose typing system and special string behaviors.

### Safe Type Conversion Functions

```mermaid
graph TB
    subgraph "Input Values"
        INTVAL["Integer Values"]
        STRVAL["String Values"]
        NULLVAL["NULL Values"]
        EXCELCELL["Excel Cell Objects"]
    end
    
    subgraph "Conversion Functions"
        SAFESTR["safe_str_convert()"]
        INTCONV["int_convert()"]
        STRCONV["str_convert()"]
    end
    
    subgraph "Special Handling"
        NULLHAND["NULL → 0 or ''"]
        HEXCONV["&H prefix → int"]
        UNICODEFILTER["Unicode filtering"]
        EXCELEXT["Excel value extraction"]
    end
    
    subgraph "Output"
        CLEANSTR["Clean String"]
        VALIDINT["Valid Integer"]
        SAFETYPE["Type-safe Value"]
    end
    
    INTVAL --> INTCONV
    STRVAL --> SAFESTR
    NULLVAL --> NULLHAND
    EXCELCELL --> EXCELEXT
    
    INTCONV --> HEXCONV
    SAFESTR --> UNICODEFILTER
    STRCONV --> NULLHAND
    
    HEXCONV --> VALIDINT
    UNICODEFILTER --> CLEANSTR
    NULLHAND --> SAFETYPE
```

Sources: [vipermonkey/core/utils.py:56-369]()

### VBA Arithmetic and Comparison Operations

The `safe_plus()` and `safe_equals()` functions implement VBA's loose typing rules for arithmetic and comparison operations.

| Operation | VBA Behavior | Implementation |
|-----------|--------------|----------------|
| `1 + "3"` | Numeric addition → 4 | First operand determines type |
| `"1" + 3` | String concatenation → "13" | First operand determines type |
| `NULL + x` | NULL treated as 0 or "" | Context-dependent conversion |
| `x == y` | Type coercion comparison | Automatic type conversion |

Sources: [vipermonkey/core/utils.py:90-174]()

## VBA Constants System

ViperMonkey maintains an extensive database of VBA built-in constants to ensure accurate macro emulation.

### VbaConstants Class Structure

```mermaid
graph TB
    subgraph "Constant Categories"
        KEYBOARD["Keyboard Constants<br/>vbKey*, vbShift"]
        COLORS["Color Constants<br/>vbBlack, vbRed, vbBlue"]
        MSGBOX["MessageBox Constants<br/>vbOKCancel, vbCritical"]
        FILEATTR["File Attributes<br/>vbReadOnly, vbHidden"]
        VARTYPE["Variable Types<br/>vbString, vbInteger"]
        WORDCONST["Word Constants<br/>wd*, xl*"]
    end
    
    subgraph "VbaConstants Class"
        GLOBALS["globals Dictionary"]
        TYPES["types Dictionary"]
        ADDMETHODS["add_*_macro() Methods"]
    end
    
    subgraph "Access Functions"
        ISCONST["is_constant()"]
        GETCONST["get_constant()"]
        GETTYPE["get_type()"]
    end
    
    KEYBOARD --> GLOBALS
    COLORS --> GLOBALS
    MSGBOX --> GLOBALS
    FILEATTR --> GLOBALS
    VARTYPE --> GLOBALS
    WORDCONST --> GLOBALS
    
    GLOBALS --> ISCONST
    GLOBALS --> GETCONST
    TYPES --> GETTYPE
    ADDMETHODS --> GLOBALS
```

Sources: [vipermonkey/core/vba_constants.py:70-1742]()

### Constant Categories and Usage

The VBA constants system includes thousands of predefined values across multiple categories:

| Category | Example Constants | Value Range | Usage |
|----------|------------------|-------------|-------|
| Keyboard | `vbKeyA`, `vbKeyReturn` | 65, 13 | Key code mappings |
| Colors | `vbRed`, `vbBlue` | 225, 16711680 | Color value definitions |
| MessageBox | `vbOKCancel`, `vbCritical` | 1, 16 | Dialog box styles |
| File Attributes | `vbReadOnly`, `vbHidden` | 1, 2 | File property flags |
| Data Types | `vbString`, `vbInteger` | 8, 2 | Variable type identifiers |

### Constant Lookup Mechanism

```mermaid
graph LR
    subgraph "Constant Request"
        CONSTNAME["Constant Name<br/>(case-insensitive)"]
        NORMALIZE["str.lower()"]
    end
    
    subgraph "Lookup Process"
        ISCONST["is_constant()"]
        CHECKGLOBALS["Check globals dict"]
        GETVALUE["get_constant()"]
        GETDATATYPE["get_type()"]
    end
    
    subgraph "Results"
        CONSTVALUE["Constant Value"]
        DATATYPE["Data Type"]
        NOTFOUND["None (not found)"]
    end
    
    CONSTNAME --> NORMALIZE
    NORMALIZE --> ISCONST
    ISCONST --> CHECKGLOBALS
    CHECKGLOBALS --> GETVALUE
    CHECKGLOBALS --> GETDATATYPE
    
    GETVALUE --> CONSTVALUE
    GETVALUE --> NOTFOUND
    GETDATATYPE --> DATATYPE
```

Sources: [vipermonkey/core/vba_constants.py:45-68]()

## Regular Expression Support

ViperMonkey implements VBA's RegExp object functionality through the `vb_RegExp` class, providing pattern matching capabilities used in macro analysis.

### RegExp Object Implementation

```mermaid
graph TB
    subgraph "vb_RegExp Properties"
        PATTERN["Pattern Property"]
        GLOBAL["Global Property"]
    end
    
    subgraph "Pattern Processing"
        GETPATTERN["_get_python_pattern()"]
        ESCAPE["Special Character Escaping"]
        DASHFIX["Dash Pattern Fixes"]
    end
    
    subgraph "RegExp Methods"
        TEST["Test(string)"]
        REPLACE["Replace(string, replacement)"]
        MATCH["Pattern Matching"]
    end
    
    subgraph "Pattern Conversions"
        VBAPATTERN["VBA Pattern Syntax"]
        PYTHONPATTERN["Python Regex Syntax"]
        GROUPREFS["$1, $2 → \\1, \\2"]
    end
    
    PATTERN --> GETPATTERN
    GLOBAL --> TEST
    GETPATTERN --> ESCAPE
    ESCAPE --> DASHFIX
    DASHFIX --> PYTHONPATTERN
    
    TEST --> MATCH
    REPLACE --> GROUPREFS
    VBAPATTERN --> PYTHONPATTERN
```

Sources: [vipermonkey/core/utils.py:244-289]()

## Character Encoding and Filtering

ViperMonkey provides several functions for handling character encoding issues commonly encountered in malicious macros.

### Non-VB Character Filtering

The `strip_nonvb_chars()` function removes invalid VB characters and handles Unicode encoding issues:

```mermaid
graph LR
    subgraph "Input Processing"
        UNICODEIN["Unicode String"]
        STRINGIN["Regular String"]
        ASCIICONV["ASCII Conversion"]
    end
    
    subgraph "Character Filtering"
        PRINTABLECHECK["Printable Range Check<br/>\\x09-\\x7e"]
        NULLREMOVAL["NULL String Removal"]
        REGEXFILTER["Regex Filtering"]
    end
    
    subgraph "Output"
        CLEANSTRING["Clean VB String"]
        FILTEREDCHARS["Filtered Characters"]
    end
    
    UNICODEIN --> ASCIICONV
    STRINGIN --> PRINTABLECHECK
    ASCIICONV --> PRINTABLECHECK
    PRINTABLECHECK --> REGEXFILTER
    REGEXFILTER --> NULLREMOVAL
    NULLREMOVAL --> CLEANSTRING
```

Sources: [vipermonkey/core/utils.py:370-394]()

### Base64 Decoding Support

The `b64_decode()` function provides robust Base64 decoding with validation and padding correction:

| Validation Step | Purpose | Implementation |
|----------------|---------|----------------|
| ASCII Check | Ensure valid characters | `isascii()` filter |
| Pattern Match | Validate Base64 format | `^[A-Za-z0-9+/=]+$` |
| Padding Fix | Correct missing padding | Add `=` characters |
| Decode | Convert to bytes | `base64.b64decode()` |

Sources: [vipermonkey/core/utils.py:212-242]()

---

# Page: Metadata and Document Analysis

# Metadata and Document Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vipermonkey/core/meta.py](vipermonkey/core/meta.py)
- [vipermonkey/export_all_excel_sheets.py](vipermonkey/export_all_excel_sheets.py)
- [vipermonkey/export_doc_text.py](vipermonkey/export_doc_text.py)

</details>



This document covers ViperMonkey's capabilities for extracting metadata and document properties from Microsoft Office files to provide contextual information during VBA macro analysis. This includes file type detection, metadata extraction using external tools, and document content extraction for analysis purposes.

For information about processing VBA code extracted from documents, see [VBA Language Implementation](#3). For details about OLE data extraction specifically, see [OLE and Office Document Processing](#5.1).

## Document Type Detection and Validation

ViperMonkey implements file type detection to determine the appropriate extraction methods for different Office document formats. The system uses both system utilities and metadata validation to ensure accurate document classification.

```mermaid
flowchart TD
    A[Input_File] --> B["is_excel_file()"]
    A --> C["is_word_file()"]
    
    B --> D["subprocess.check_output(['file', maldoc])"]
    B --> E["subprocess.check_output(['exiftool', maldoc])"]
    
    C --> F["subprocess.check_output(['file', fname])"]
    
    D --> G{Check_Magic_Bytes}
    E --> H{Check_MIME_Types}
    F --> I{Check_Office_Signatures}
    
    G --> J["Excel" in typ]
    G --> K["Microsoft OOXML" in typ]
    H --> L["vnd.ms-excel" in typ]
    
    I --> M["Microsoft Office Word" in typ]
    I --> N["Word 2007+" in typ]
    I --> O["Microsoft OOXML" in typ]
    
    J --> P[Excel_File_Detected]
    K --> P
    L --> P
    
    M --> Q[Word_File_Detected]
    N --> Q
    O --> Q
```

**Document Type Detection Workflow**

The system implements separate validation functions for different document types:

- `is_excel_file()` in [vipermonkey/export_all_excel_sheets.py:75-87]() uses both `file` command magic number detection and `exiftool` MIME type validation
- `is_word_file()` in [vipermonkey/export_doc_text.py:30-41]() checks for Word document signatures and OOXML format indicators

Sources: [vipermonkey/export_all_excel_sheets.py:75-87](), [vipermonkey/export_doc_text.py:30-41]()

## Metadata Extraction Architecture

ViperMonkey's metadata extraction system relies on the `exiftool` external utility to extract comprehensive document properties and metadata fields.

```mermaid
graph TD
    A["get_metadata_exif(filename)"] --> B["subprocess.check_output(['exiftool', filename])"]
    B --> C[Raw_Exiftool_Output]
    C --> D[Parse_Output_Lines]
    D --> E[Split_Field_Value_Pairs]
    E --> F["FakeMeta()"]
    F --> G["setattr(r, field, val)"]
    G --> H[Metadata_Object]
    
    subgraph "Error Handling"
        I[Exception_Caught] --> J[Log_Error]
        J --> K[Return_Empty_Dict]
    end
    
    B -.-> I
    
    subgraph "Output Processing"
        L[field_name] --> M[line_index_colon]
        N[field_value] --> O[strip_replace_ellipsis]
        O --> P[Convert_Newlines]
    end
    
    E --> L
    E --> N
```

**Metadata Extraction Process**

The `get_metadata_exif()` function in [vipermonkey/core/meta.py:23-52]() implements the core metadata extraction logic:

1. **External Tool Invocation**: Calls `subprocess.check_output(["exiftool", filename])` to extract metadata
2. **Output Parsing**: Splits the output into field-value pairs using colon delimiters
3. **Dynamic Object Creation**: Creates a `FakeMeta` object and uses `setattr()` to dynamically add metadata fields
4. **Error Handling**: Returns empty dictionary on extraction failures with appropriate logging

The `FakeMeta` class in [vipermonkey/core/meta.py:20-21]() serves as a simple container object for dynamically assigned metadata attributes.

Sources: [vipermonkey/core/meta.py:20-52]()

## LibreOffice-Based Content Extraction

For deeper document analysis, ViperMonkey leverages LibreOffice's UNO API to extract document content, tables, and structural information from Office files.

```mermaid
graph TB
    subgraph "LibreOffice_Infrastructure"
        A["run_soffice()"] --> B["is_office_running()"]
        B --> C["get_office_proc()"]
        C --> D[Start_Headless_LibreOffice]
        D --> E["wait_for_uno_api()"]
        E --> F["connect(Socket(HOST, PORT))"]
    end
    
    subgraph "Excel_Processing"
        G["convert_csv(fname)"] --> H["get_component(fname, context)"]
        H --> I["Calc(context, url)"]
        I --> J["component.getSheets()"]
        J --> K["controller.setActiveSheet(sheet)"]
        K --> L["component.store_to_url()"]
    end
    
    subgraph "Word_Processing"
        M["get_document(fname, connection)"] --> N["Writer(connection, url)"]
        N --> O["get_text(document)"]
        N --> P["get_tables(document)"]
        O --> Q["document.getText().getString()"]
        P --> R["document.getTextTables()"]
    end
    
    F --> G
    F --> M
    
    L --> S[CSV_Sheet_Files]
    Q --> T[Document_Text]
    R --> U[Table_Data_Arrays]
```

**LibreOffice UNO API Integration**

The system maintains persistent LibreOffice processes for document processing:

### Process Management
- `run_soffice()` functions in both [vipermonkey/export_all_excel_sheets.py:140-155]() and [vipermonkey/export_doc_text.py:93-108]() start headless LibreOffice instances
- `get_office_proc()` and `is_office_running()` functions monitor process state using `psutil`
- `wait_for_uno_api()` ensures API availability before processing

### Excel Content Extraction  
- `convert_csv()` in [vipermonkey/export_all_excel_sheets.py:185-260]() extracts all sheets as CSV files
- `get_component()` creates `Calc` objects for spreadsheet manipulation
- Active sheet detection and enumeration of all worksheets

### Word Content Extraction
- `get_document()` in [vipermonkey/export_doc_text.py:111-125]() creates `Writer` objects
- `get_text()` in [vipermonkey/export_doc_text.py:128-139]() extracts document text with embedded image simulation
- `get_tables()` in [vipermonkey/export_doc_text.py:142-161]() extracts tabular data as 2D arrays

Sources: [vipermonkey/export_all_excel_sheets.py:140-260](), [vipermonkey/export_doc_text.py:93-201]()

## Data Integration and Processing Pipeline

The metadata and content extraction systems integrate with ViperMonkey's broader analysis pipeline to provide contextual information for VBA macro analysis.

| Component | Function | Output Format | Integration Point |
|-----------|----------|---------------|-------------------|
| `get_metadata_exif()` | Document metadata extraction | `FakeMeta` object with dynamic attributes | Document analysis context |
| `convert_csv()` | Excel sheet extraction | List of CSV file paths | Spreadsheet data access |
| `get_text()` | Word document text | String with embedded markers | Document content analysis |
| `get_tables()` | Word table extraction | List of 2D arrays | Structured data processing |

### File Naming and Output Handling

The system implements file naming strategies for extracted content:

- `fix_file_name()` in [vipermonkey/export_all_excel_sheets.py:172-183]() sanitizes filenames by replacing non-printable characters with hex codes
- CSV output files follow the pattern: `/tmp/sheet_{filename}-{position}--{sheetname}.csv`
- Temporary file cleanup and LibreOffice process termination via `os.kill()`

### Error Handling and Robustness

- Connection retry logic in `wait_for_uno_api()` with 3-attempt limit
- Exception handling for missing processes in `get_office_proc()`
- Graceful fallback to empty results when tools are unavailable
- Process cleanup to prevent resource leaks

Sources: [vipermonkey/core/meta.py:23-52](), [vipermonkey/export_all_excel_sheets.py:172-260](), [vipermonkey/export_doc_text.py:128-201]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/dockermonkey.sh](docker/dockermonkey.sh)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers advanced usage scenarios, deployment options, and development information for ViperMonkey. It includes containerized deployment with Docker, using ViperMonkey as a Python library, performance optimization techniques, and integration patterns for embedding ViperMonkey into larger malware analysis systems.

For basic command-line usage, see [Basic Usage](#1.2). For information about the core processing pipeline, see [Processing Pipeline](#2.1).

## Docker Deployment Architecture

ViperMonkey provides a containerized deployment option that isolates malware analysis in a secure environment. The Docker deployment creates a sandboxed execution environment with network isolation and artifact collection capabilities.

### Docker Container Lifecycle

```mermaid
sequenceDiagram
    participant U as "User"
    participant DS as "dockermonkey.sh"
    participant DH as "Docker Host"
    participant VM as "ViperMonkey Container"
    participant LO as "LibreOffice Service"
    
    U->>DS: "dockermonkey.sh sample.doc"
    DS->>DH: "docker pull haroldogden/vipermonkey:latest"
    DS->>DH: "docker run --rm -d -t"
    DH->>VM: "Container Started"
    DS->>VM: "Start LibreOffice listener"
    VM->>LO: "soffice.bin --headless --accept=socket"
    DS->>DH: "docker network disconnect bridge"
    DS->>VM: "docker cp sample.doc"
    DS->>VM: "vmonkey.py -s --ioc --jit sample.doc"
    VM->>DS: "Analysis Results"
    DS->>VM: "docker cp report.json"
    DS->>VM: "zip artifacts"
    DS->>DH: "docker stop"
```

**Docker Container Components**

The ViperMonkey Docker container includes several key components that work together to provide a complete malware analysis environment:

```mermaid
graph TB
    subgraph "Docker Container Environment"
        VMONKEY["vmonkey.py<br/>Main Analysis Engine"]
        LIBREOFFICE["LibreOffice Service<br/>Document Conversion"]
        PYTHON["Python Runtime<br/>Core Dependencies"]
        ARTIFACTS["Artifact Collection<br/>/root/artifacts/"]
        REPORTS["JSON Reports<br/>/root/report.json"]
    end
    
    subgraph "Host Environment"
        DOCKERSH["dockermonkey.sh<br/>Container Management"]
        INPUTFILE["Input Document<br/>sample.doc"]
        OUTPUTZIP["Artifact Archive<br/>sample.doc_artifacts.zip"]
        JSONOUT["Analysis Report<br/>report.json"]
    end
    
    DOCKERSH --> VMONKEY
    INPUTFILE --> VMONKEY
    VMONKEY --> LIBREOFFICE
    VMONKEY --> ARTIFACTS
    VMONKEY --> REPORTS
    ARTIFACTS --> OUTPUTZIP
    REPORTS --> JSONOUT
```

**Sources:** [docker/dockermonkey.sh:1-92]()

### Network Isolation and Security

The Docker deployment implements security measures to prevent malware from accessing external networks during analysis:

```mermaid
graph TD
    subgraph "Isolated Analysis Environment"
        CONTAINER["ViperMonkey Container<br/>Network Disconnected"]
        ANALYSIS["Malware Analysis<br/>vmonkey.py"]
        ARTIFACTS["Dropped Files<br/>Artifact Collection"]
    end
    
    subgraph "Host Network"
        DOCKER["Docker Bridge<br/>Disconnected"]
        HOST["Host System<br/>Protected"]
    end
    
    CONTAINER -.-> DOCKER
    DOCKER -.-> HOST
    
    ANALYSIS --> ARTIFACTS
    
    style DOCKER fill:#ffeeee
    style CONTAINER fill:#eeffee
```

The network isolation is implemented through Docker's network management:
- Container starts with bridge network access
- Network is disconnected after file transfer: `docker network disconnect bridge $docker_id`
- Malware cannot communicate with external systems during analysis

**Sources:** [docker/dockermonkey.sh:51-52]()

## Development and API Usage

ViperMonkey can be integrated as a Python library into larger malware analysis systems. The package provides programmatic access to the VBA parsing and emulation engine through its core API.

### Package Installation and Entry Points

The ViperMonkey package defines two main entry points for different usage scenarios:

```mermaid
graph TB
    subgraph "Installation Methods"
        PIP["pip install vipermonkey"]
        SETUP["python setup.py install"]
        DEV["pip install -e ."]
    end
    
    subgraph "Entry Points"
        VMONKEY["vmonkey<br/>Command Line Interface"]
        VBASHELL["vbashell<br/>Interactive Shell"]
    end
    
    subgraph "API Access"
        CORE["vipermonkey.core<br/>Core Engine"]
        VBALIB["vipermonkey.vba_library<br/>Function Library"]
        CONTEXT["vipermonkey.vba_context<br/>Execution Context"]
    end
    
    PIP --> VMONKEY
    PIP --> VBASHELL
    SETUP --> VMONKEY
    SETUP --> VBASHELL
    DEV --> CORE
    DEV --> VBALIB
    DEV --> CONTEXT
```

**Sources:** [setup.py:35-40](), [setup.py:65]()

### Dependency Management

ViperMonkey has specific dependency requirements that must be managed carefully for compatibility:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `oletools` | `>= 0.56.1` | Office document parsing |
| `pyparsing` | `== 2.2.0` | VBA grammar parsing |
| `unidecode` | `== 1.2.0` | Character encoding |
| `xlrd` | Latest | Excel file processing |
| `regex` | Platform-specific | Advanced pattern matching |

**Critical Version Constraints:**
- `pyparsing 2.4.0` triggers memory errors on large samples
- `pyparsing 2.3.0` breaks VBA construct parsing
- `oletools < 0.56.1` has antivirus false positives
- `regex` is not installable on PyPy+Windows

**Sources:** [setup.py:51-64](), [requirements.txt:1-12]()

### Programmatic API Usage

```mermaid
graph LR
    subgraph "API Integration Pattern"
        CLIENT["Client Application"]
        IMPORT["Import ViperMonkey"]
        INIT["Initialize Context"]
        PARSE["Parse VBA Code"]
        EXECUTE["Execute Emulation"]
        RESULTS["Extract Results"]
    end
    
    CLIENT --> IMPORT
    IMPORT --> INIT
    INIT --> PARSE
    PARSE --> EXECUTE
    EXECUTE --> RESULTS
    
    subgraph "Core API Classes"
        VBACONTEXT["VBA_Context<br/>Execution State"]
        VBAPARSER["VBA Parser<br/>Code Parsing"]
        VBALIBRARY["VBA_Library<br/>Function Emulation"]
    end
    
    INIT --> VBACONTEXT
    PARSE --> VBAPARSER
    EXECUTE --> VBALIBRARY
```

Example integration pattern for embedding ViperMonkey:

```python
# Import core components
from vipermonkey.core import vba_context
from vipermonkey.core import vba_library
from vipermonkey import vmonkey

# Initialize execution context
context = vba_context.VBA_Context()

# Parse and execute VBA code
vmonkey.process_file(filename, context)

# Extract analysis results
iocs = context.get_actions()
dropped_files = context.get_dropped_files()
```

**Sources:** [setup.py:65]()

## Performance Optimization

ViperMonkey implements several performance optimization techniques for handling large and complex VBA samples efficiently.

### JIT Compilation and Execution

The JIT (Just-In-Time) compilation feature optimizes VBA execution by compiling frequently executed code paths:

```mermaid
graph TB
    subgraph "JIT Compilation Pipeline"
        VBACODE["VBA Source Code"]
        PARSER["VBA Parser<br/>statements.py"]
        OPTIMIZER["Code Optimizer<br/>strip_lines.py"]
        JIT["JIT Compiler<br/>--jit flag"]
        EXECUTION["Optimized Execution"]
    end
    
    subgraph "Performance Benefits"
        HOTPATHS["Hot Path Detection"]
        CACHING["Compiled Code Cache"]
        SPEEDUP["10x-100x Speedup"]
    end
    
    VBACODE --> PARSER
    PARSER --> OPTIMIZER
    OPTIMIZER --> JIT
    JIT --> EXECUTION
    
    JIT --> HOTPATHS
    HOTPATHS --> CACHING
    CACHING --> SPEEDUP
```

JIT compilation is enabled through command-line flags:
- `vmonkey.py --jit sample.doc` enables JIT compilation
- Hot paths are identified during initial execution
- Compiled code is cached for repeated execution

**Sources:** [docker/dockermonkey.sh:78]()

### Memory Management Strategies

For large documents and complex VBA code, ViperMonkey implements memory optimization strategies:

```mermaid
graph TB
    subgraph "Memory Optimization Techniques"
        STREAMING["Streaming Parser<br/>Process chunks"]
        CLEANUP["Context Cleanup<br/>Free unused variables"]
        CACHING["Smart Caching<br/>LRU eviction"]
        LIMITS["Execution Limits<br/>Prevent infinite loops"]
    end
    
    subgraph "Resource Management"
        VARIABLES["Variable Scope<br/>Automatic cleanup"]
        FUNCTIONS["Function Cache<br/>Parsed procedures"]
        OBJECTS["Object Pool<br/>Reusable instances"]
    end
    
    STREAMING --> VARIABLES
    CLEANUP --> VARIABLES
    CACHING --> FUNCTIONS
    LIMITS --> OBJECTS
```

**Sources:** Based on architecture from core parsing components

## Integration Scenarios

ViperMonkey can be integrated into larger malware analysis pipelines and security platforms through several patterns.

### Batch Processing Pipeline

```mermaid
graph LR
    subgraph "Batch Analysis Pipeline"
        QUEUE["Sample Queue<br/>Redis/RabbitMQ"]
        WORKER["ViperMonkey Worker<br/>Docker Container"]
        STORAGE["Result Storage<br/>Database/S3"]
        AGGREGATION["Result Aggregation<br/>Analytics Engine"]
    end
    
    subgraph "Scaling Components"
        LOAD["Load Balancer"]
        MONITOR["Health Monitor"]
        SCALE["Auto Scaling"]
    end
    
    QUEUE --> WORKER
    WORKER --> STORAGE
    STORAGE --> AGGREGATION
    
    LOAD --> WORKER
    MONITOR --> WORKER
    SCALE --> WORKER
```

### SIEM Integration

Security Information and Event Management (SIEM) systems can integrate ViperMonkey for automated VBA analysis:

```mermaid
graph TB
    subgraph "SIEM Integration Architecture"
        EMAIL["Email Gateway<br/>Office Attachments"]
        SANDBOX["Analysis Sandbox<br/>ViperMonkey"]
        ENRICHMENT["IOC Enrichment<br/>Threat Intelligence"]
        ALERTS["Security Alerts<br/>SOC Dashboard"]
    end
    
    subgraph "Data Flow"
        EXTRACT["Document Extraction"]
        ANALYZE["VBA Analysis"]
        CORRELATE["IOC Correlation"]
        RESPOND["Incident Response"]
    end
    
    EMAIL --> EXTRACT
    EXTRACT --> SANDBOX
    SANDBOX --> ANALYZE
    ANALYZE --> ENRICHMENT
    ENRICHMENT --> CORRELATE
    CORRELATE --> ALERTS
    ALERTS --> RESPOND
```

JSON output format supports integration with security platforms:
- IOCs extracted in structured format
- Dropped files collected with metadata
- Analysis timeline for forensic reconstruction

**Sources:** [docker/dockermonkey.sh:66-67](), [docker/dockermonkey.sh:81-82]()

## Troubleshooting and Common Issues

### Dependency Conflicts

Common dependency issues and their resolutions:

| Issue | Symptom | Resolution |
|-------|---------|------------|
| `pyparsing` version | Memory errors on large samples | Downgrade to `pyparsing==2.2.0` |
| `oletools` too old | Antivirus false positives | Upgrade to `oletools>=0.56.1` |
| `regex` on PyPy+Windows | Installation failure | Skip regex dependency |
| Missing `unidecode` | Unicode encoding errors | Install `unidecode==1.2.0` |

### Docker Deployment Issues

Docker-specific troubleshooting scenarios:

```mermaid
graph TD
    subgraph "Common Docker Issues"
        PRIVILEGES["Docker Privileges<br/>docker ps fails"]
        NETWORK["Network Issues<br/>Container isolation"]
        MEMORY["Memory Limits<br/>Large documents"]
        PORTS["Port Conflicts<br/>LibreOffice service"]
    end
    
    subgraph "Solutions"
        SUDO["Use sudo/admin rights"]
        BRIDGE["Check bridge network"]
        INCREASE["Increase memory limits"]
        PORTMAP["Map different ports"]
    end
    
    PRIVILEGES --> SUDO
    NETWORK --> BRIDGE
    MEMORY --> INCREASE
    PORTS --> PORTMAP
```

The Docker script includes privilege checking:
```bash
docker ps
if [ $? -ne 0 ]; then
    echo "[!] 'docker ps' failed - you may not have privileges to run docker. Try using sudo."
    exit
fi
```

**Sources:** [docker/dockermonkey.sh:21-27]()

### Performance Tuning

Performance optimization strategies for different scenarios:

- **Large Documents**: Enable JIT compilation with `--jit` flag
- **Complex VBA**: Use streaming mode to reduce memory usage  
- **Batch Processing**: Implement container pooling for Docker deployment
- **Memory Constraints**: Adjust Python heap size and garbage collection

**Sources:** [docker/dockermonkey.sh:78]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/dockermonkey.sh](docker/dockermonkey.sh)

</details>



This document covers ViperMonkey's containerized deployment capabilities for isolated malware analysis. Docker deployment provides a secure, sandboxed environment for analyzing potentially malicious VBA macros without affecting the host system.

For information about general installation and setup, see [Installation and Setup](#1.1). For development and API usage patterns, see [Development and API Usage](#7.2).

## Overview

ViperMonkey provides Docker-based deployment through the `dockermonkey.sh` wrapper script, which automates the process of running ViperMonkey analysis in an isolated container environment. This approach is particularly valuable for malware analysis workflows where containment and reproducibility are critical.

The Docker deployment system handles:
- Automated container lifecycle management
- Secure file transfer to and from containers
- Network isolation for malware containment
- Artifact collection and packaging
- Cross-platform compatibility (including macOS with docker-machine)

Sources: [docker/dockermonkey.sh:1-92]()

## Docker Wrapper Script Architecture

The `dockermonkey.sh` script provides a comprehensive wrapper around Docker operations for ViperMonkey analysis.

### Docker Wrapper Script Flow

```mermaid
flowchart TD
    A["`dockermonkey.sh`"] --> B["Argument Validation"]
    B --> C["Platform Detection"]
    C --> D{"macOS with docker-machine?"}
    D -->|Yes| E["Start docker-machine"]
    D -->|No| F["Check Docker Privileges"]
    E --> F
    F --> G["Pull haroldogden/vipermonkey:latest"]
    G --> H["Create Container Instance"]
    H --> I["Start LibreOffice Service"]
    I --> J["Update Dependencies"]
    J --> K["Disconnect Network"]
    K --> L["Copy Input File"]
    L --> M["Execute ViperMonkey Analysis"]
    M --> N["Copy JSON Report"]
    N --> O["Package Dropped Files"]
    O --> P["Cleanup Container"]
    
    style A fill:#f9f9f9
    style H fill:#e8f4f8
    style K fill:#fff2cc
    style P fill:#f8cecc
```

Sources: [docker/dockermonkey.sh:3-91]()

### Container Lifecycle Management

The script manages a complete container lifecycle for each analysis:

| Phase | Operations | Security Considerations |
|-------|------------|------------------------|
| **Initialization** | Platform detection, privilege validation | Ensures Docker access, handles macOS docker-machine |
| **Container Setup** | Pull image, create instance, start services | Uses official `haroldogden/vipermonkey:latest` image |
| **Security Isolation** | Network disconnection, file isolation | Prevents malware network communication |
| **Analysis Execution** | File transfer, ViperMonkey execution | Isolated execution environment |
| **Result Collection** | JSON reports, artifact packaging | Secure file extraction with password protection |
| **Cleanup** | Container termination | Ensures no persistent containers |

Sources: [docker/dockermonkey.sh:33-91]()

## File Transfer and Isolation System

### Input File Handling

The Docker deployment system handles secure file transfer using Docker's copy mechanisms:

```mermaid
graph TB
    subgraph "Host System"
        A["Input File"] --> B["`file_basename`<br/>extraction"]
        B --> C["`docker cp`<br/>transfer"]
    end
    
    subgraph "Docker Container"
        C --> D["`/root/$file_basename`"]
        D --> E["`vmonkey.py`<br/>analysis"]
        E --> F["`/root/report.json`"]
        E --> G["`/root/${file_basename}_artifacts/`"]
    end
    
    subgraph "Output Collection"
        F --> H["`docker cp`<br/>JSON report"]
        G --> I["`zip --password=infected`<br/>artifact packaging"]
        H --> J["Host JSON File"]
        I --> K["Host Artifact ZIP"]
    end
    
    style D fill:#fff2cc
    style F fill:#e8f4f8
    style G fill:#e8f4f8
```

Sources: [docker/dockermonkey.sh:37-88]()

### Security Isolation Features

The Docker deployment implements several security layers:

#### Network Isolation
The script disconnects the container from the bridge network to prevent malware network communication:
```bash
docker network disconnect bridge $docker_id
```

#### Artifact Protection
Dropped files are packaged with password protection:
```bash
zip -r --password=infected - /root/${file_basename}_artifacts/
```

Sources: [docker/dockermonkey.sh:51-88]()

## Analysis Configuration and Execution

### Command-Line Interface Integration

The Docker wrapper supports the same command-line options as the native ViperMonkey installation:

| Usage Pattern | Docker Wrapper Syntax | Container Execution |
|---------------|----------------------|-------------------|
| **Basic Analysis** | `dockermonkey.sh file.doc` | `vmonkey.py -s --ioc --jit file.doc` |
| **JSON Output** | `dockermonkey.sh file.doc output.json` | `vmonkey.py -s --ioc --jit file.doc -o /root/report.json` |
| **Entry Point** | `dockermonkey.sh file.doc -i Main` | `vmonkey.py -s --ioc --jit file.doc -i Main` |
| **Combined** | `dockermonkey.sh file.doc out.json -i Main` | `vmonkey.py -s --ioc --jit file.doc -o /root/report.json -i Main` |

Sources: [docker/dockermonkey.sh:56-78]()

### Container Environment Setup

The Docker container includes several automated setup steps:

#### LibreOffice Service Initialization
```bash
/usr/lib/libreoffice/program/soffice.bin --headless --invisible \
  --accept="socket,host=127.0.0.1,port=2002,tcpNoDelay=1;urp;StarOffice.ComponentContext"
```

#### Dependency Updates
The script updates ViperMonkey and its dependencies within the container:
```bash
cd /opt; for d in *; do cd $d; git pull > /dev/null 2>&1; cd /opt; done
```

Sources: [docker/dockermonkey.sh:45-49]()

## Platform Compatibility and Prerequisites

### macOS Docker-Machine Support

The script includes specific handling for macOS environments using docker-machine:

```mermaid
flowchart TD
    A["Platform Detection<br/>`uname`"] --> B{"Darwin (macOS)?"}
    B -->|Yes| C["Check docker-machine status"]
    B -->|No| E["Standard Docker Check"]
    C --> D{"docker-machine Stopped?"}
    D -->|Yes| F["Start docker-machine<br/>Configure environment"]
    D -->|No| E
    F --> E["Verify Docker Access<br/>`docker ps`"]
    E --> G{"Docker Access OK?"}
    G -->|Yes| H["Proceed with Analysis"]
    G -->|No| I["Exit with Error"]
    
    style C fill:#e8f4f8
    style F fill:#fff2cc
    style I fill:#f8cecc
```

Sources: [docker/dockermonkey.sh:11-27]()

### Docker Privilege Validation

The system validates Docker access before proceeding:

| Check | Command | Purpose |
|-------|---------|---------|
| **Access Test** | `docker ps` | Verify user has Docker privileges |
| **Container Detection** | `docker ps -f status=running -f ancestor=haroldogden/vipermonkey` | Check for existing ViperMonkey containers |
| **Image Pull** | `docker pull haroldogden/vipermonkey:latest` | Ensure latest image availability |

Sources: [docker/dockermonkey.sh:21-34]()

## Output Management and Artifact Collection

### Analysis Result Types

The Docker deployment collects multiple types of analysis outputs:

#### JSON Analysis Reports
When specified, JSON reports are generated within the container and copied to the host:
```bash
docker exec $docker_id sh -c "vmonkey.py ... -o /root/report.json ..."
docker cp "$docker_id:/root/report.json" "$json_file"
```

#### Dropped File Artifacts
Malware-dropped files are automatically packaged:
```bash
[ -d "/root/${file_basename}_artifacts/" ] && \
  zip -r --password=infected - /root/${file_basename}_artifacts/ > /root/test.zip
```

Sources: [docker/dockermonkey.sh:78-88]()

### Artifact Security and Packaging

The system implements secure artifact handling:

1. **Password Protection**: All dropped files are packaged with the password `infected`
2. **Conditional Packaging**: Only creates archives when artifacts exist
3. **Automatic Naming**: Archives use the pattern `${file_basename}_artifacts.zip`
4. **Size Validation**: Empty archives are automatically removed

This approach ensures that potentially malicious dropped files are safely contained and clearly identified.

Sources: [docker/dockermonkey.sh:85-88]()

---

# Page: Development and API Usage

# Development and API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [vipermonkey/core/__init__.py](vipermonkey/core/__init__.py)

</details>



This document covers using ViperMonkey as a Python library for programmatic analysis, extending its functionality with custom components, and development guidelines for contributors. 

For basic command-line usage, see [Basic Usage](#1.2). For understanding the core architecture, see [Core Architecture](#2).

## Using ViperMonkey as a Python Library

ViperMonkey can be imported and used programmatically as a Python library, providing fine-grained control over VBA macro analysis workflows.

### Basic Library Usage Pattern

```mermaid
flowchart TD
    A["Import ViperMonkey"] --> B["Create ViperMonkey instance"]
    B --> C["Load VBA modules"]
    C --> D["Set metadata/context"]
    D --> E["Execute trace()"]
    E --> F["Extract results"]
    
    B --> B1["ViperMonkey(filename, data)"]
    C --> C1["add_module(vba_code)"]
    C --> C2["add_compiled_module(module)"]
    D --> D1["set_metadata(meta)"]
    E --> E1["trace(entrypoint)"]
    F --> F1["dump_actions()"]
    F --> F2["actions list"]
    F --> F3["external_funcs list"]
```

**ViperMonkey Library Usage Flow**

Sources: [vipermonkey/core/__init__.py:215-798]()

### Core API Classes

The primary interface is the `ViperMonkey` class which extends `StubbedEngine`:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `ViperMonkey` | Main analysis engine | `__init__()`, `add_module()`, `trace()`, `eval()` |
| `Context` | Execution state management | Created internally during `trace()` |
| `StubbedEngine` | Base engine interface | Inherited functionality |

### Essential API Methods

#### ViperMonkey.__init__(filename, data, do_jit=False)

Initializes the analysis engine with source document data.

- **filename**: Path to Office document or None for raw data
- **data**: Raw document data when filename is None  
- **do_jit**: Enable JIT compilation optimizations

[vipermonkey/core/__init__.py:218-268]()

#### ViperMonkey.add_module(vba_code)

Parses and adds VBA source code as a module for analysis.

- **vba_code**: String containing VBA source code
- Handles line continuation parsing via `vba_collapse_long_lines()`
- Populates `self.globals` with functions, subs, and variables

[vipermonkey/core/__init__.py:362-378]()

#### ViperMonkey.trace(entrypoint='*auto')

Executes VBA emulation and captures analysis results.

- **entrypoint**: Starting function name or '*auto' for automatic detection
- Populates `self.actions` with observed behaviors
- Returns execution results and IOCs

[vipermonkey/core/__init__.py:542-737]()

#### ViperMonkey.eval(expr)

Evaluates a single VBA expression in isolation.

- **expr**: VBA expression string to evaluate
- Returns the computed value
- Useful for testing expression parsing

[vipermonkey/core/__init__.py:738-755]()

Sources: [vipermonkey/core/__init__.py:215-798]()

## Programmatic Usage Examples

### Basic Analysis Workflow

```python
from vipermonkey.core import ViperMonkey

# Initialize engine with document
engine = ViperMonkey(filename="malware.docm", data=None)

# Add VBA module code
vba_code = """
Sub AutoOpen()
    Shell "cmd.exe /c calc.exe"
End Sub
"""
engine.add_module(vba_code)

# Execute analysis
engine.trace()

# Get results
actions_table = engine.dump_actions()
print(actions_table)
```

### Working with Document Metadata

```python
# Set document metadata for analysis context
metadata = {
    'author': 'John Doe',
    'title': 'Document Title',
    'comments': ['Comment 1', 'Comment 2']
}
engine.set_metadata(metadata)

# Set document variables
engine.doc_vars = {'CustomVar': 'CustomValue'}

# Set document text content
engine.doc_text = ["Line 1 of document", "Line 2 of document"]
```

Sources: [vipermonkey/core/__init__.py:309-318](), [vipermonkey/core/__init__.py:254-260]()

## Extension Architecture

ViperMonkey provides multiple extension points for adding custom functionality:

```mermaid
graph TB
    subgraph "Extension Points"
        A["Custom VBA Functions<br/>vba_library.py"]
        B["Custom Statement Types<br/>statements.py"]
        C["Custom Expression Types<br/>expressions.py"] 
        D["Custom Visitors<br/>*_visitor.py"]
        E["Custom File Handlers<br/>read_ole_fields.py"]
    end
    
    subgraph "Core System"
        F["ViperMonkey Engine<br/>__init__.py"]
        G["Context<br/>vba_context.py"]
        H["Parser<br/>Grammar Rules"]
    end
    
    A --> G
    B --> H
    C --> H
    D --> F
    E --> F
    
    F --> G
    H --> F
```

**ViperMonkey Extension Architecture**

Sources: [vipermonkey/core/__init__.py:139-142](), [vipermonkey/core/__init__.py:105-111]()

### Adding Custom VBA Functions

Extend the VBA function library by adding to `vba_library.VBA_LIBRARY`:

```python
from vipermonkey.core.vba_library import VBA_LIBRARY

def custom_function(context, params):
    """Custom VBA function implementation"""
    # Process parameters
    # Return result
    pass

# Register the function
VBA_LIBRARY['CustomFunction'] = custom_function
```

### Custom Visitors for AST Analysis

Implement visitor classes to analyze parsed VBA AST:

- `function_call_visitor` - Tracks function calls
- `function_defn_visitor` - Tracks function definitions  
- `var_defn_visitor` - Tracks variable definitions
- `function_import_visitor` - Tracks imported functions

[vipermonkey/core/__init__.py:105-111]()

## Development Setup

### Package Structure

```mermaid
graph TD
    A["vipermonkey/"]
    A --> B["core/"]
    A --> C["vmonkey.py"]
    A --> D["vbashell.py"]
    
    B --> E["__init__.py<br/>Main ViperMonkey class"]
    B --> F["vba_*.py<br/>Core modules"]
    B --> G["*_visitor.py<br/>AST visitors"]
    
    subgraph "Entry Points"
        C --> H["vmonkey CLI"]
        D --> I["vbashell Interactive"]
    end
```

**ViperMonkey Package Structure**

Sources: [setup.py:35-40](), [setup.py:65]()

### Development Dependencies

The `setup.py` defines core dependencies for development:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `oletools` | >=0.56.1 | Office document parsing |
| `pyparsing` | ==2.2.0 | Grammar parsing engine |
| `prettytable` | - | Results formatting |
| `unidecode` | ==1.2.0 | Character encoding |
| `xlrd` | - | Excel file processing |

[setup.py:51-64]()

### Installation for Development

```bash
# Install in development mode
pip install -e .

# Or install with requirements
pip install -r requirements.txt
```

Sources: [setup.py:6-12](), [requirements.txt:1-12]()

### Entry Points Configuration

The package defines console script entry points:

- `vmonkey` → `vipermonkey.vmonkey:main`
- `vbashell` → `vipermonkey.vbashell:main`

These create command-line tools when the package is installed.

[setup.py:35-40]()

## Advanced API Usage

### Context Management

The `Context` class manages execution state during VBA emulation:

```python
# Access the context after trace()
engine.trace()
context = engine.context  # If exposed

# Context contains:
# - globals: Global variables and functions
# - locals: Local scope variables  
# - actions: Recorded behaviors
# - intermediate_iocs: IOCs found during execution
```

### Custom Entry Points

Override default entry point detection:

```python
# Run specific entry point
engine.trace(entrypoint='MyCustomSub')

# Engine automatically tries these entry points:
# autoopen, document_open, autoclose, document_close,
# auto_open, autoexec, autoexit, document_beforeclose,
# workbook_open, workbook_activate, auto_close, etc.
```

[vipermonkey/core/__init__.py:262-268]()

### External Function Analysis

Analyze external function calls made by VBA code:

```python
engine.trace()

# Get list of external functions called
external_funcs = engine.external_funcs
print("External functions called:", external_funcs)

# Access external function definitions
externals = engine.externals
for func_name, func_def in externals.items():
    print(f"Function: {func_name}, Alias: {func_def.alias_name}")
```

[vipermonkey/core/__init__.py:504-540](), [vipermonkey/core/__init__.py:664-666]()

Sources: [vipermonkey/core/__init__.py:215-798](), [setup.py:1-74](), [requirements.txt:1-12]()