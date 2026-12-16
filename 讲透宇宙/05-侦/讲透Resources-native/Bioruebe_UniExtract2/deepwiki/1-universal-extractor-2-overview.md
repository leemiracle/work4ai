<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 1 Universal Extractor 2 Overview · fetched 2026-11-16 -->

# Universal Extractor 2 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GuiScaler.au3](GuiScaler.au3)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [UniExtract.au3](UniExtract.au3)
- [def/sgb.ini](def/sgb.ini)
- [def/sim.ini](def/sim.ini)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/changelog.txt](docs/changelog.txt)
- [docs/helper_binaries_info.txt](docs/helper_binaries_info.txt)

</details>



Universal Extractor 2 (UniExtract2) is a versatile tool designed to extract files from virtually any type of extractable archive, installer, disk image, or multimedia container. Unlike conventional archiving utilities that only support standard formats like ZIP or RAR, Universal Extractor 2 is designed to handle hundreds of different file formats through a unified interface. This document provides a comprehensive overview of the application's architecture, components, and core functionality.

For details about specific extraction methods, see [Extraction Process](#2.2). For information about the command-line interface, see [Command-line Interface](#2.3).

## Purpose and History

Universal Extractor 2 is an unofficial continuation and enhancement of the original Universal Extractor created by Jared Breland. As development of the original version ceased, Bioruebe took over the project and substantially expanded its capabilities, resulting in version 2.0.0. The tool now supports over 500 file formats, includes batch processing, scan-only mode, and numerous other improvements.

The primary purpose of Universal Extractor 2 is to provide a single application that can extract content from virtually any archive or installer file, eliminating the need to install multiple extraction utilities.

Sources: [UniExtract.au3:18-31](), [README.md:1-25]()

## System Architecture

### High-Level Architecture Overview

```mermaid
flowchart TB
    subgraph "UniExtract2 Architecture"
        CoreSystem["Core System\n(UniExtract.au3)"] --> FileDetection["File Detection System"]
        CoreSystem --> ExtractionEngine["Extraction Engine"]
        CoreSystem --> GUISystem["GUI System"]
        CoreSystem --> LocalizationSystem["Localization System"]
        CoreSystem --> UpdateSystem["Update System"]
        
        FileDetection --> TrID["TrID Detection"]
        FileDetection --> ExeinfoPE["Exeinfo PE Detection"]
        FileDetection --> PEiD["PEiD Detection"]
        FileDetection --> ExtensionBased["Extension-based Detection"]
        
        ExtractionEngine --> HelperBinaries["Helper Binaries\n(50+ external tools)"]
        ExtractionEngine --> PluginSystem["Plugin System\n(.ini definitions)"]
        
        LocalizationSystem --> LanguageFiles["Language Files\n(.ini files)"]
        
        UpdateSystem --> MainUpdater["Main Program Updates\n(UniExtractUpdater)"]
        UpdateSystem --> HelperUpdater["Helper Binary Updates"]
    end
```

The architecture of Universal Extractor 2 consists of five primary subsystems that work together to provide its functionality. The Core System orchestrates the interactions between the other components, managing the overall workflow of file detection and extraction.

Sources: [UniExtract.au3:32-104](), [UniExtract.au3:373-463]()

### Component Roles

#### Core System
The central controller of Universal Extractor 2, responsible for coordinating the detection, analysis, and extraction processes. It's implemented in the main script file `UniExtract.au3`.

#### File Detection System
Identifies file types using multiple methods:
1. TrID for binary signature analysis
2. Exeinfo PE and PEiD for executable files
3. Extension-based detection as a fallback

#### Extraction Engine
Manages the actual extraction process by:
1. Selecting the appropriate helper binary based on file type
2. Executing the extraction tool with correct parameters
3. Monitoring the extraction process
4. Evaluating success or failure

#### GUI System
Provides the user interface, including:
1. Main application window
2. Status box during extraction
3. Context menu integration with Windows Explorer
4. Various dialog boxes for user interaction

#### Localization System
Handles internationalization through:
1. Language files in INI format
2. Dynamic text replacement with translated strings
3. Support for right-to-left languages

#### Update System
Manages updates for:
1. The main application
2. Helper binaries
3. Supports both stable and nightly update channels

Sources: [UniExtract.au3:373-497](), [README.md:12-23]()

## Extraction Workflow

```mermaid
sequenceDiagram
    participant User
    participant GUI as "GUI System"
    participant Core as "Core System (StartExtraction)"
    participant Detection as "File Detection System"
    participant Extraction as "Extraction Engine"
    participant Helpers as "Helper Binaries"
    
    User->>GUI: Select file
    GUI->>Core: Process file
    Core->>Core: FilenameParse
    Core->>Core: ValidateOutputDirectory
    Core->>Core: MoveInputFileIfNecessary
    Core->>Detection: Identify file type
    Note over Detection: InitialCheckExt
    Note over Detection: IsExe (if executable)
    Note over Detection: FileScan_Trid
    Note over Detection: FileScan_ExeInfo
    Detection-->>Core: Return file type
    
    alt Scan mode only
        Core->>GUI: Display file type info
        GUI->>User: Show results
    else Extract mode
        Core->>Extraction: Extract file contents
        Extraction->>Helpers: Use appropriate helper
        Helpers-->>Extraction: Return extraction result
        Extraction-->>Core: Return status
        Core->>Core: Clean up (if configured)
        Core->>GUI: Update status
        GUI->>User: Show extraction result
    end
```

This diagram illustrates the typical extraction workflow in Universal Extractor 2, from file selection to result presentation.

Sources: [UniExtract.au3:373-463](), [UniExtract.au3:464-497]()

## File Detection System

Universal Extractor 2 employs a multi-layered approach to identify file types accurately:

### Detection Methods and Priority

1. **Special Extension Checks** - For file extensions that require specific handling
2. **Executable Analysis** - For .exe and .dll files:
   - Exeinfo PE to identify installers and packed executables
   - PEiD as a secondary executable analyzer
3. **TrID Analysis** - Binary signature analysis for all files
4. **Unix File Tool** - Provides additional file type information
5. **File Extension Fallback** - Uses extension mapping as a last resort

This layered approach ensures high accuracy in file type identification, which is crucial for selecting the correct extraction method.

Sources: [UniExtract.au3:427-443]()

### File Type Detection Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| TrID | Signature-based file type detection | Uses TrIDLib.dll and definition files to analyze binary patterns |
| Exeinfo PE | Specialized executable analyzer | Detects installers, self-extracting archives, and packed executables |
| PEiD | Secondary executable analyzer | Uses userdb.txt signature database to identify executable types |
| File Extension Mapping | Fallback method | Maps extensions to known file types when signature detection fails |

Sources: [UniExtract.au3:899-941](), [UniExtract.au3:942-1003]()

## Extraction Engine

The Extraction Engine selects and manages the appropriate tools to extract content from the identified file types:

### Extraction Categories

```mermaid
flowchart TB
    ExtractionEngine["Extraction Engine"] --> Archives["Compressed Archives"]
    ExtractionEngine --> Installers["Software Installers"]
    ExtractionEngine --> DiskImages["Disk Images"]
    ExtractionEngine --> Multimedia["Multimedia Files"]
    ExtractionEngine --> GameArchives["Game Archives"]
    ExtractionEngine --> TextBased["Text-based Files"]
    
    Archives --> |"7z.exe"| SevenZip["7-Zip Archives\n.7z, .zip, etc."]
    Archives --> |"UnRAR.exe"| RAR["RAR Archives\n.rar, .r00, etc."]
    Archives --> |"unzip.exe"| ZIP["ZIP Archives\n.zip, .jar, etc."]
    
    Installers --> |"innoextract.exe"| Inno["Inno Setup\n.exe"]
    Installers --> |"lessmsi.exe"| MSI["Windows Installer\n.msi, .msm, etc."]
    Installers --> |"dark.exe"| WiX["WiX Installers\n.exe"]
    
    DiskImages --> |"7z.exe"| ISO["ISO Images\n.iso"]
    DiskImages --> |"unisz.exe"| ISZ["ISO Zipped\n.isz"]
    
    Multimedia --> |"ffmpeg.exe"| Video["Video Files\n.mp4, .mkv, etc."]
    Multimedia --> |"swfextract.exe"| SWF["Flash Files\n.swf"]
    
    GameArchives --> |"GARbro.Console.exe"| GARbro["GARbro supported\n500+ formats"]
    GameArchives --> |"ttarchext.exe"| Telltale["Telltale Archives\n.ttarch"]
    
    TextBased --> |"pdftotext.exe"| PDF["PDF Documents\n.pdf"]
    TextBased --> |"sqlite3.exe"| SQLite["SQLite Databases\n.sqlite, .db"]
```

The Extraction Engine supports over 500 file formats through a collection of more than 50 specialized helper binaries.

Sources: [UniExtract.au3:204-298](), [docs/FORMATS.md:1-166](), [docs/helper_binaries_info.txt:9-164]()

### Plugin System

For complex extraction scenarios or specialized formats, Universal Extractor 2 employs a plugin system defined through INI configuration files:

- Located in the `def` directory
- Each plugin defines:
  - Display name
  - Target executable
  - Command-line parameters
  - Success evaluation method
  - Requirements (e.g., .NET Framework)

Example plugin configuration:

```ini
[Plugin]
display=Smile Game Builder %TERM_GAME% %TERM_ARCHIVE%
useCmd=1
executable=sgbdec.exe
parameters=%file% %outdir%
hide=1
log=1
patternSearch=1
initialShow=1
requireNetFramework=4.5
```

Sources: [def/sgb.ini:1-10](), [def/sim.ini:1-10]()

## GUI System

The GUI System provides the interface through which users interact with Universal Extractor 2:

### Main GUI Components

- File selection input
- Destination directory input
- Extract/Scan buttons
- Status box for extraction progress
- Batch mode management
- Options menu for preferences
- Context menu integration with Windows Explorer

The GUI scales correctly on high-DPI displays using the GuiScaler component.

Sources: [UniExtract.au3:134-193](), [GuiScaler.au3:1-440]()

### Context Menu Integration

Universal Extractor 2 can integrate with the Windows Explorer context menu, providing options to:

1. Extract files (open selection dialog)
2. Extract here (to current directory)
3. Extract to subdirectory
4. Extract to last used directory
5. Scan file (identify without extracting)

The context menu integration can be configured per-user or for all users (with administrator privileges).

Sources: [UniExtract.au3:300-318]()

## Localization System

The Localization System enables Universal Extractor 2 to be used in different languages:

```mermaid
flowchart TB
    LocalizationSystem["Localization System\n(t function)"] --> LanguageDetection["Language Detection"]
    LocalizationSystem --> TranslationFiles["Translation Files"]
    LocalizationSystem --> TextReplacement["Text Replacement"]
    
    LanguageDetection --> OSLanguage["OS Language"]
    LanguageDetection --> UserSelection["User Selection"]
    
    TranslationFiles --> EnglishIni["English.ini\n(Base file)"]
    TranslationFiles --> LocalizedIni["Localized .ini files\n(lang directory)"]
    
    TextReplacement --> PlaceholderRepl["Placeholder Replacement\n(%1, %2, etc.)"]
    TextReplacement --> SpecialRepl["Special Replacement\n(%name, %n, %t)"]
```

The localization system uses INI files with key-value pairs for each translatable string. The `t()` function handles translation lookups and parameter substitution.

Sources: [UniExtract.au3:558-586](), [UniExtract.au3:776-786](), [UniExtract.au3:881-893]()

## Update System

The Update System ensures Universal Extractor 2 stays current with the latest improvements and helper binary updates:

### Update Types

1. **Main Program Updates** - Updates the core application files
2. **Helper Binary Updates** - Updates individual extraction tools
3. **Definition Updates** - Updates plugin definitions for extractors

### Update Channels

- **Stable Channel** - Regular releases (default)
- **Nightly/Beta Channel** - Development builds for testing

The updater can operate with or without administrator privileges, adapting to the installation location's write permissions.

Sources: [UniExtract.au3:74-82](), [UniExtract.au3:89-90](), [UniExtract.au3:776-778]()

## Conclusion

Universal Extractor 2 represents a significant advancement over the original Universal Extractor, offering extensive format support, improved reliability, and modern features. Its modular architecture allows for easy extension and maintenance, while its multi-layered detection approach ensures accurate file type identification. The combination of a user-friendly interface and powerful extraction capabilities makes it a valuable tool for users who need to work with a wide variety of archive formats.

Sources: [README.md:1-131](), [docs/changelog.txt:1-96]()

---

