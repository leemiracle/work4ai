<!-- source: DeepWiki mcp.deepwiki.com · repo orhun/binsider · page 2 Core Functionality · fetched 2026-11-16 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.rs](src/app.rs)
- [src/lib.rs](src/lib.rs)

</details>



This page documents the main binary analysis capabilities implemented in the Binsider application. It covers the essential components and processes involved in analyzing ELF (Executable and Linkable Format) binaries, including static analysis, string extraction, and system call tracing.

For information about the Terminal User Interface, see [Terminal User Interface](#3). For details on command-line arguments and application startup, see [Application Entry Point](#2.1).

## Binary Analysis Workflow

Binsider follows a systematic workflow to analyze binary files, beginning with file loading and metadata extraction, followed by detailed structural analysis of the ELF format.

```mermaid
flowchart TD
    BinaryFile["Binary File"] --> FileLoading["File Loading"]
    FileLoading --> Metadata["Metadata Extraction"]
    Metadata --> ELFParsing["ELF Structure Parsing"]
    
    ELFParsing --> Headers["Headers Analysis"]
    ELFParsing --> Symbols["Symbols Analysis"] 
    ELFParsing --> Dependencies["Dependencies Analysis"]
    
    FileLoading --> StringExtraction["String Extraction (Async)"]
    FileLoading --> HexDump["Hexdump View"]
    
    FileLoading --> |"Optional"| SystemCallTracing["System Call Tracing"]
    
    subgraph "Analysis Results"
        Headers
        Symbols
        Dependencies
        StringExtraction
        HexDump
        SystemCallTracing
    end
```

Sources: [src/lib.rs:41-65](), [src/app.rs:59-81]()

### File Loading and Metadata Extraction

The process begins by loading the binary file and extracting basic metadata:

1. **Path Resolution**: The `run` function resolves the binary path, searching the system `PATH` using the `which` crate if the file is not found directly. [src/lib.rs:53-59]()
2. **File Reading**: The file content is read into memory as a byte slice. [src/lib.rs:60-61]()
3. **FileInfo Creation**: A `FileInfo` instance is created to store the path, optional arguments, and raw bytes. [src/lib.rs:62]()
4. **Analyzer Initialization**: The `Analyzer` is instantiated, triggering immediate ELF parsing and dependency extraction. [src/lib.rs:63](), [src/app.rs:61-81]()

For details, see [Application Entry Point](#2.1) and [File Information Handling](#2.4).

### ELF Structure Analysis

The core of Binsider's functionality is its ELF binary analysis capabilities. The analyzer parses the ELF structure using the `elf` crate to extract:

- File headers (architecture, entry point, etc.)
- Program headers/segments
- Section headers
- Symbol tables and Dynamic symbols
- Relocations and Notes

Sources: [src/app.rs:66-67](), [src/elf/mod.rs:82-99]()

For details, see [ELF Parsing](#2.3).

### String Extraction

Binsider asynchronously extracts printable strings from the binary file:

1. **Configuration**: Uses a configurable minimum string length (`strings_len`) passed from CLI arguments. [src/app.rs:114]()
2. **Async Execution**: The `extract_strings` method spawns a new thread using `thread::spawn` to avoid blocking the TUI. [src/app.rs:115]()
3. **Event Propagation**: Results are sent back to the main event loop via an `mpsc::Sender` as an `Event::FileStrings` variant. [src/app.rs:116-121]()

For details, see [Analyzer System](#2.2).

### Dynamic Analysis

When enabled via the `dynamic-analysis` feature flag, Binsider can perform dynamic analysis through system call tracing:

1. **Execution**: Traces the binary using `tracer::trace_syscalls`. [src/lib.rs:118]()
2. **Data Capture**: Captures system calls and generates a summary stored in `TraceData`. [src/app.rs:21-27]()
3. **UI Feedback**: Updates the `Analyzer.tracer` field and triggers a TUI refresh once the `Event::TraceResult` is received. [src/lib.rs:121-133]()

For details, see [Dynamic Analysis](#2.5).

## Key Components

The core functionality of Binsider is implemented through several key components that work together to analyze binary files.

```mermaid
classDiagram
    class Analyzer {
        +Vec~PathBuf~ files
        +FileInfo file
        +Elf elf
        +Option~Vec~ strings
        +Heh heh
        +TraceData tracer
        +Vec~Line~ system_calls
        +Vec~Tuple~ dependencies
        +new(file_info, strings_len, files)
        +extract_libs(file_info)
        +extract_strings(event_sender)
    }
    
    class FileInfo {
        +&[u8] bytes
        +String path
        +Option~Vec~String~~ args
        +bool is_read_only
        +new(path, args, bytes)
        +open_file()
    }
    
    class Elf {
        +FileHeaders file_headers
        +ProgramHeaders program_headers
        +SectionHeaders section_headers
        +Symbols symbols
        +DynamicSymbols dynamic_symbols
        +Dynamic dynamic
        +Relocations relocations
        +Notes notes
    }
    
    class TraceData {
        +Vec~u8~ syscalls
        +Vec~u8~ summary
    }
    
    Analyzer --> FileInfo : "manages"
    Analyzer --> Elf : "contains"
    Analyzer --> TraceData : "holds results"
    Analyzer --> Heh : "integrates hexdump"
```

Sources: [src/app.rs:21-49](), [src/file.rs:10-18](), [src/elf/mod.rs:82-99]()

### Analyzer

The `Analyzer` struct is the central component of Binsider's core functionality. It orchestrates the analysis process by:

1. **Dependency Analysis**: Uses `lddtree::DependencyAnalyzer` to extract shared library dependencies. [src/app.rs:84-110]()
2. **Hexdump Integration**: Initializes a `heh::app::Application` (referred to as `heh`) for binary exploration. [src/app.rs:68-69]()
3. **State Management**: Holds the results of both static (ELF, strings) and dynamic (tracer) analysis for the TUI to consume. [src/app.rs:30-49]()

For details, see [Analyzer System](#2.2).

### ELF Parser

The ELF parser is responsible for extracting and interpreting the structure of ELF binary files. It leverages the `elf` crate for low-level parsing and then wraps the results in custom structs that implement the `Property` trait for consistent presentation.

Key ELF components parsed include:
- **FileHeaders**: Architecture and OS metadata. [src/elf/header.rs:24-108]()
- **ProgramHeaders**: Segment information for loading. [src/elf/header.rs:110-163]()
- **SectionHeaders**: Linker-view sections. [src/elf/header.rs:165-253]()
- **Symbols**: Function and variable definitions. [src/elf/symbols.rs:43-163]()

For details, see [ELF Parsing](#2.3).

### File Information

The `FileInfo` struct encapsulates the basic information about the binary file being analyzed. It is initialized in `src/lib.rs` and provides the raw data source for all other analysis modules. [src/lib.rs:62](), [src/file.rs:10-18]()

For details, see [File Information Handling](#2.4).

## Data Flow in Binary Analysis

The following diagram illustrates the data flow during the binary analysis process, showing how information moves between components:

```mermaid
flowchart LR
    subgraph "Input Space"
        BinaryFile["Binary File"]
        Args["src/args.rs (Args)"]
    end
    
    subgraph "Core Processing"
        FileInfo["src/file.rs (FileInfo)"]
        Analyzer["src/app.rs (Analyzer)"]
        ElfParser["src/elf/mod.rs (Elf)"]
        StringExtractor["rust-strings crate"]
        DependencyAnalyzer["lddtree crate"]
    end
    
    subgraph "Analysis Results"
        Headers["ELF Headers"]
        Symbols["Symbol Tables"]
        Strings["Extracted Strings"]
        Libraries["Shared Libs"]
        Syscalls["TraceData (Dynamic)"]
    end
    
    BinaryFile --> FileInfo
    Args --> Analyzer
    FileInfo --> Analyzer
    
    Analyzer --> ElfParser
    Analyzer --> StringExtractor
    Analyzer --> DependencyAnalyzer
    
    ElfParser --> Headers
    ElfParser --> Symbols
    StringExtractor --> Strings
    DependencyAnalyzer --> Libraries
    
    %% Dynamic Analysis Path
    Analyzer -- "if feature enabled" --> Syscalls
```

Sources: [src/app.rs:30-47](), [src/lib.rs:41-158](), [src/app.rs:61-81]()

## Properties Interface

Binsider uses a common interface for accessing ELF structure information through the `Property` trait. This provides a consistent way to retrieve and format data from various ELF components for display in the user interface.

```mermaid
classDiagram
    class Property {
        <<interface>>
        +items() Vec~Vec~String~~
    }
    
    class FileHeaders {
        +items()
    }
    
    class ProgramHeaders {
        +items()
    }
    
    class SectionHeaders {
        +items()
    }
    
    class Symbols {
        +items()
    }
    
    Property <|.. FileHeaders
    Property <|.. ProgramHeaders
    Property <|.. SectionHeaders
    Property <|.. Symbols
```

Sources: [src/elf/mod.rs:19-23](), [src/elf/header.rs:24-107](), [src/elf/symbols.rs:43-163]()

The `Property` trait defines a single method `items()` that returns a vector of string vectors, representing rows and columns of data. This allows the TUI to render different ELF structures using a generic table interface.

| Component | Information Presented |
|-----------|----------------------|
| `FileHeaders` | ELF header fields (class, type, architecture, etc.) |
| `ProgramHeaders` | Program header entries (segments) |
| `SectionHeaders` | Section header entries |
| `Symbols` | Symbol table entries |
| `DynamicSymbols` | Dynamic symbol table entries with version requirements |

Sources: [src/elf/mod.rs:126-139]()

---

