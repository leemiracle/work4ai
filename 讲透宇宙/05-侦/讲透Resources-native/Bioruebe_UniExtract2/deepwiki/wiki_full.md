# Page: Universal Extractor 2 Overview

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

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UniExtract.au3](UniExtract.au3)
- [todo.txt](todo.txt)

</details>



The Core System is the central component of Universal Extractor 2 that orchestrates the entire extraction process, from file detection to content extraction. It serves as the foundation upon which all other systems are built, coordinating between the File Detection System, Extraction Engine, GUI System, and other components.

For information about specific extraction methods, see [Extraction Process](#2.2). For GUI-related functionality, see [User Interface](#3).

## Architecture Overview

The Core System acts as the central controller for Universal Extractor 2, connecting all the different subsystems and providing the main execution flow. It handles command-line arguments, manages user preferences, coordinates file type detection, and executes the appropriate extraction methods.

**Core System Architecture**

```mermaid
flowchart TD
    subgraph "Core System"
        CM["Command-line Handling"]
        FP["File Processing"]
        EF["Extraction Flow"]
        PM["Preference Management"]
        US["Utility Services"]
    end
    
    subgraph "External Systems"
        FD["File Detection System"]
        EE["Extraction Engine"]
        GUI["GUI System"]
        LOC["Localization System"]
        UPD["Update System"]
    end
    
    CM -->|"ParseCommandLine()"| FP
    FP -->|"FilenameParse()"| EF
    EF -->|"StartExtraction()"| FD
    FD -->|"FileScan_*()"| EE
    EE -->|"extract()"| EF
    PM -->|"ReadPrefs()/WritePrefs()"| CM
    PM -->|"LoadPref()/SavePref()"| US
    GUI --> CM
    GUI --> EF
    LOC -->|"t()"| US
    US --> FP
    US --> EF
    UPD --> CM
```

Sources: [UniExtract.au3:372-373](), [UniExtract.au3:376-463](), [UniExtract.au3:587-693](), [UniExtract.au3:695-791]()

## Main Components

### Initialization and Setup

The Core System initializes the application by setting up constants, loading preferences, and preparing the environment. It defines all the necessary paths, helper binary locations, and application settings.

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant PM as "Preference Management"
    participant CL as "Command Line Handler"
    participant GUI as "GUI System"
    participant EM as "Extraction Module"
    
    Main->>PM: ReadPrefs()
    PM-->>Main: Load configuration
    Main->>CL: ParseCommandLine()
    
    alt Command Line Mode
        CL->>EM: StartExtraction()
    else GUI Mode
        CL->>GUI: CreateGUI()
        GUI-->>EM: StartExtraction() (when user initiates)
    end
```

Sources: [UniExtract.au3:67-132](), [UniExtract.au3:133-194](), [UniExtract.au3:695-791]()

### Preference Management

The Core System manages user preferences through a set of functions that read from and write to an INI file. This includes application settings, extraction options, history, and user interface preferences.

**Key functions:**
- `ReadPrefs()` - Loads all preferences from the configuration file
- `WritePrefs()` - Saves all preferences to the configuration file
- `LoadPref()` - Loads a single preference
- `SavePref()` - Saves a single preference
- `ReadHist()` - Reads file and directory history
- `WriteHist()` - Updates file and directory history

The preferences are stored in one of two locations:
1. Global settings: `UniExtract.ini` in the application directory (if writable)
2. User settings: `%AppData%\Bioruebe\UniExtract\UniExtract.ini` (when global settings are not writable)

Sources: [UniExtract.au3:695-791](), [UniExtract.au3:792-855](), [UniExtract.au3:856-878]()

### Command-line Processing

The Core System parses command-line arguments to determine the execution mode and parameters. It supports various commands for extraction, scanning, updating, and configuring the application.

**Command-line processing flow:**

```mermaid
flowchart TD
    Start["ParseCommandLine()"] --> HasArgs{"Has arguments?"}
    
    HasArgs -->|"No"| GUI["Set prompt=True\n(Show GUI)"]
    HasArgs -->|"Yes"| CheckCommand{"Check first\nargument"}
    
    CheckCommand -->|"/help"| ShowHelp["Show syntax information"]
    CheckCommand -->|"/update"| RunUpdate["Check for updates"]
    CheckCommand -->|"/updatehelper"| UpdateHelper["Update helper binaries"]
    CheckCommand -->|"/plugins"| ShowPlugins["Display plugins interface"]
    CheckCommand -->|"/uninstall"| Uninstall["Uninstall application"]
    CheckCommand -->|"/batchclear"| ClearBatch["Clear batch queue"]
    CheckCommand -->|"File path"| ProcessFile["Process file for extraction"]
    
    ProcessFile --> CheckMode{"Check second\nargument"}
    CheckMode -->|"/scan"| ScanOnly["Set extract=False\n(Scan mode)"]
    CheckMode -->|"output directory"| SetOutDir["Set output directory"]
    CheckMode -->|"/type=..."| SetArcType["Override archive type"]
    
    CheckBatch{"Check for /batch"}
    ProcessFile --> CheckBatch
    CheckBatch -->|"Yes"| AddBatch["Add to batch queue"]
    CheckBatch -->|"No"| Continue["Continue processing"]
```

Sources: [UniExtract.au3:587-693]()

### File Processing

The file processing component handles file path parsing, output directory validation, and file identification. It prepares the file for extraction by determining its characteristics and ensuring the output location is valid.

**Key functions:**
- `FilenameParse()` - Breaks down a file path into directory, name, and extension components
- `ValidateOutputDirectory()` - Validates and normalizes the output directory path
- `MoveInputFileIfNecessary()` - Handles files with Unicode characters in the path

Sources: [UniExtract.au3:500-570](), [UniExtract.au3:571-586](), [UniExtract.au3:2216-2266]()

## Extraction Workflow

The extraction process is the core functionality of Universal Extractor 2. It consists of file type detection followed by extraction using the appropriate method.

```mermaid
sequenceDiagram
    participant US as "User/System"
    participant CS as "Core System"
    participant FD as "File Detection"
    participant EE as "Extraction Engine"
    participant HB as "Helper Binaries"
    
    US->>CS: StartExtraction()
    CS->>CS: FilenameParse()
    CS->>CS: ValidateOutputDirectory()
    CS->>CS: MoveInputFileIfNecessary()
    
    alt Special file extension
        CS->>FD: InitialCheckExt()
    end
    
    alt Is executable
        CS->>FD: IsExe()
        FD->>FD: FileScan_ExeInfo()
        FD->>FD: FileScan_Peid()
    end
    
    CS->>FD: FileScan_Trid()
    CS->>FD: FileScan_UnixFile()
    
    alt Scan mode only
        CS->>FD: FileScan_MediaInfo()
        CS-->>US: Display file info and terminate
    end
    
    CS->>FD: Check additional methods
    FD-->>CS: Return file type
    
    CS->>EE: extract()
    EE->>HB: Use appropriate helper binary
    HB-->>EE: Return extraction result
    EE-->>CS: Return status
    CS-->>US: Display result
```

Sources: [UniExtract.au3:376-463](), [UniExtract.au3:2267-2818]()

### File Type Detection Hierarchy

The Core System uses a hierarchical approach to determine file types:

1. **Initial Extension Check** - Identifies special file extensions that require specific handling
2. **Executable Analysis** - For .exe files, uses Exeinfo PE and PEiD to determine the type
3. **TrID Analysis** - Uses TrID for binary pattern recognition
4. **Unix File Analysis** - Uses the Unix file tool for additional identification
5. **Format-Specific Checks** - Specialized checks for ISO, game archives, etc.
6. **Final Extension Check** - Falls back to extension-based identification if all else fails
7. **7-Zip Test** - Last resort check to see if 7-Zip can handle the file

```mermaid
flowchart TD
    Start["StartExtraction()"] --> CheckExt["InitialCheckExt()"]
    CheckExt --> IsExe{"fileext = exe\nor dll?"}
    
    IsExe -->|"Yes"| ExeAnalysis["IsExe()"]
    ExeAnalysis --> ExeInfo["FileScan_ExeInfo()"]
    ExeInfo --> Peid["FileScan_Peid()"]
    
    IsExe -->|"No"| TridAnalysis["FileScan_Trid()"]
    Peid --> TridAnalysis
    
    TridAnalysis --> UnixFile["FileScan_UnixFile()"]
    
    UnixFile --> ScanOnly{"extract=False?"}
    ScanOnly -->|"Yes"| MediaInfo["FileScan_MediaInfo()"]
    MediaInfo --> EndScan["Display file info\nand terminate"]
    
    ScanOnly -->|"No"| SpecificChecks["Format-specific checks\n(ISO, Game, etc.)"]
    SpecificChecks --> ExtCheck["CheckExt()"]
    ExtCheck --> SevenZip["check7z()"]
    SevenZip --> Unknown["Unknown file type"]
```

Sources: [UniExtract.au3:464-497](), [UniExtract.au3:901-1003](), [UniExtract.au3:1033-1095](), [UniExtract.au3:1096-1395](), [UniExtract.au3:1396-1801](), [UniExtract.au3:2168-2215]()

### Extraction Process

Once a file type is identified, the Core System calls the appropriate extraction method. The `extract()` function is the central dispatcher that handles all extraction operations based on the archive type.

**Key extraction functions:**
- `extract()` - Main extraction function that dispatches to the appropriate handler
- `check7z()` - Tests and extracts using 7-Zip
- `checkInno()` - Tests and extracts Inno Setup installers
- `checkIE()` - Tests and extracts using InstallExplorer
- `checkNSIS()` - Tests and extracts NSIS installers
- `CheckIso()` - Tests and extracts disk images
- `CheckGame()` - Tests and extracts game archives

The extraction process includes:
1. Creating the output directory
2. Checking available disk space
3. Selecting the appropriate extraction tool
4. Extracting the content
5. Handling errors and reporting status

Sources: [UniExtract.au3:2267-2818](), [UniExtract.au3:1916-1942](), [UniExtract.au3:1084-1095](), [UniExtract.au3:2066-2082](), [UniExtract.au3:2141-2153](), [UniExtract.au3:2114-2130]()

## Utility Functions

The Core System provides various utility functions to support its operations:

### Translation Support

The `t()` function handles text localization, retrieving strings from language files based on the current language setting.

```
t($t, $aVars = 0, $lang = $language, $sDefault = 0)
```

Sources: [UniExtract.au3:558-586]()

### Console Output

The `Cout()` function (defined elsewhere in the codebase) provides console output for debugging and logging purposes.

### Error Handling

The Core System uses a `terminate()` function to handle different extraction outcomes and display appropriate messages. It defines various status codes like:
- `$STATUS_SUCCESS` - Successful extraction
- `$STATUS_FAILED` - Extraction failed
- `$STATUS_UNKNOWNEXT` - Unknown file extension
- `$STATUS_UNKNOWNEXE` - Unknown executable type
- `$STATUS_NOTPACKED` - File is not packed/compressed

Sources: [UniExtract.au3:106-110]()

## Interaction with Other Systems

The Core System interacts with multiple other systems:

```mermaid
flowchart TD
    subgraph "Core System"
        direction LR
        CE["Central Engine\n(StartExtraction)"]
        CP["Configuration\n(ReadPrefs/WritePrefs)"]
        CL["Command Line\n(ParseCommandLine)"]
        UT["Utilities\n(t/EnvParse)"]
    end
    
    subgraph "File Detection System"
        FD["File Type Detection\n(FileScan_* functions)"]
        TD["TrID Detection"]
        EP["Exeinfo PE Detection"]
        PD["PEiD Detection"]
    end
    
    subgraph "Extraction Engine"
        EX["extract() function"]
        HB["Helper Binary Management"]
        PL["Plugin System"]
    end
    
    subgraph "GUI System"
        GM["Main GUI"]
        TS["Tray Status"]
        PG["Progress Indication"]
    end
    
    subgraph "Localization System"
        LS["Language Selection"]
        TR["Translation System\n(t function)"]
    end
    
    subgraph "Update System"
        UP["Update Checking"]
        HD["Helper Download"]
        MU["Main Updater"]
    end
    
    CE --> FD
    CE --> EX
    CP --> LS
    CP --> UP
    CL --> CE
    CL --> UP
    UT --> TR
    
    FD --> TD
    FD --> EP
    FD --> PD
    
    EX --> HB
    EX --> PL
    
    CE --> GM
    CE --> TS
    EX --> PG
    
    TR --> CE
    TR --> GM
```

Sources: [UniExtract.au3:372-373](), [UniExtract.au3:325-329](), [UniExtract.au3:587-693](), [UniExtract.au3:558-586]()

## Configuration Constants

The Core System defines numerous constants used throughout the application:

| Category | Examples | Purpose |
|----------|----------|---------|
| Application Info | `$name`, `$sVersion`, `$title` | Define application name and version |
| URLs | `$sUrlWebsite`, `$sUrlGithub`, `$sUrlUpdateStable` | Various URLs for updates and resources |
| File Paths | `$bindir`, `$langdir`, `$defdir` | Directory paths for application components |
| Enumerations | `$OPTION_KEEP`, `$RESULT_SUCCESS`, `$STATUS_FAILED` | Status and option codes |
| Helper Binaries | `$7z`, `$rar`, `$innoextract` | Paths to extraction tools |

Sources: [UniExtract.au3:67-132](), [UniExtract.au3:204-297](), [UniExtract.au3:97-131]()

## Error Handling and Logging

The Core System implements comprehensive error handling to manage various failure scenarios:

1. **File not found** - Validates file existence before processing
2. **Extraction failures** - Captures and reports extraction tool errors
3. **Unicode path handling** - Special handling for files with Unicode characters
4. **Disk space checking** - Ensures sufficient space before extraction
5. **Timeout monitoring** - Prevents hanging on unresponsive operations

For detailed logging, the application can create log files of extraction activities and file scanning results.

Sources: [UniExtract.au3:180-183](), [UniExtract.au3:2216-2266]()

## Summary

The Core System is the heart of Universal Extractor 2, providing the central coordination and processing logic for the application. It handles the entire extraction workflow from command-line parsing to file identification and content extraction, interacting with all other systems to deliver the application's functionality. Its modular design allows for easy extension and maintenance, supporting the wide range of file formats that Universal Extractor can process.

---

# Page: File Detection System

# File Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UniExtract.au3](UniExtract.au3)
- [def/registry.ini](def/registry.ini)

</details>



The File Detection System in Universal Extractor 2 is responsible for determining file types and formats before extraction. This critical component analyzes files using multiple detection methods to accurately identify file formats, which is essential for selecting the appropriate extraction technique. This document covers the architecture, workflow, and implementation details of the File Detection System.

For information about the actual extraction process after a file type has been identified, see [Extraction Process](#2.2).

## Overview

The File Detection System employs a multi-stage detection approach that combines several methods to accurately identify file types. It uses both external tools (TrID, Exeinfo PE, PEiD) and internal mechanisms (file extension analysis) to determine the most appropriate extraction method for each file.

### File Detection Architecture

```mermaid
graph TD
    subgraph "File Detection System"
        A["Initial Detection Process"]
        B["TrID Detection"]
        C["Exeinfo PE Detection"]
        D["PEiD Detection"]
        E["Unix File Tool Detection"]
        F["Extension-based Detection"]
        G["Registry.ini Mappings"]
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
    
    G --> H["Extraction Engine"]
    
    I["Input File"] --> A
```

Sources: [UniExtract.au3:376-463](), [UniExtract.au3:900-941](), [UniExtract.au3:1033-1051](), [UniExtract.au3:1096-1279](), [UniExtract.au3:2174-2190]()

## Detection Process

The File Detection System follows a methodical approach to determine file types. The process begins with special case handling based on file extensions, then progresses through multiple detection methods in order of specificity and reliability.

### Detection Workflow

```mermaid
sequenceDiagram
    participant File as Input File
    participant Start as StartExtraction
    participant Initial as InitialCheckExt
    participant Exe as IsExe
    participant Trid as FileScan_Trid
    participant Exeinfo as FileScan_ExeInfo
    participant PEiD as FileScan_Peid
    participant Unix as FileScan_UnixFile
    participant MediaInfo as FileScan_MediaInfo
    participant Ext as CheckExt
    participant Registry as Registry.ini
    participant Extract as Extraction Engine
    
    File->>Start: Process file
    Start->>Initial: Check special case extensions
    
    alt File is executable (.exe or .dll)
        Start->>Exe: Analyze executable
        Exe->>Exeinfo: Scan with Exeinfo PE
        Exeinfo-->>Registry: Match results
        Exe->>PEiD: Scan with PEiD
        PEiD-->>Registry: Match results
    end
    
    Start->>Trid: Scan with TrID
    Trid->>Unix: Scan with Unix File Tool
    
    alt Scan-only mode
        Unix->>MediaInfo: Analyze media file
        MediaInfo-->>Start: Return file info
    end
    
    Trid-->>Registry: Match results
    Unix-->>Registry: Match results
    
    Start->>Ext: Fall back to extension matching
    Ext-->>Registry: Look up extension
    
    Registry-->>Extract: Pass file type to extraction engine
```

Sources: [UniExtract.au3:376-463](), [UniExtract.au3:466-497](), [UniExtract.au3:900-941](), [UniExtract.au3:1096-1279](), [UniExtract.au3:1284-1395]()

## Detection Methods

Universal Extractor 2 employs five primary detection methods in sequence:

1. **File extensions for special cases**: Handles specific extensions that require special treatment
2. **Binary file analysis with TrID**: Analyzes binary patterns to identify file types
3. **Executable analysis with Exeinfo PE**: Specialized analysis for executable files
4. **Additional executable analysis with PEiD**: Focused on identifying packed executables
5. **Unix File Tool analysis**: Content-based file type detection
6. **Extension-based fallback**: Uses file extension when other methods fail

The system processes these methods in a specific order designed to maximize accuracy and performance.

### Detection Priority Table

| Priority | Detection Method | Used For | Function |
|----------|------------------|----------|----------|
| 1 | Special Extension Check | Files with extensions requiring special handling | `InitialCheckExt` |
| 2 | Exeinfo PE | .exe and .dll files | `FileScan_ExeInfo` |
| 3 | PEiD | .exe and .dll files | `FileScan_Peid` |
| 4 | TrID | All non-executable files | `FileScan_Trid` |
| 5 | Unix File Tool | All files | `FileScan_UnixFile` |
| 6 | Extension Fallback | When other methods fail | `CheckExt` |

Sources: [UniExtract.au3:376-463]()

## TrID Detection

TrID is a utility that identifies file types from their binary signatures. Universal Extractor 2 integrates with TrID in two ways:

1. Direct execution of the TrID executable (`trid.exe`)
2. Using a DLL interface (`TrIDLib.dll`) for faster, programmatic access

The TrID detection process analyzes file binary patterns and compares them against a database of known signatures to determine the file type.

### TrID Integration

```mermaid
graph TD
    A["FileScan_Trid"]
    B["TridLib_Load"]
    C["TridLib_Analyse"]
    D["TridLib_GetType"]
    E["TridLib_GetExtension"]
    F["tridcompare"]
    G["TrID Definition Database"]
    H["File Type Registry"]
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> I["RenameWithTridExtension"]
    F --> H
    G --> C
```

Sources: [UniExtract.au3:900-941](), [UniExtract.au3:942-1007](), [UniExtract.au3:1489-1802]()

The `FileScan_Trid` function is the main entry point for TrID detection. It either:

- Uses the DLL interface (`TridLib_Analyse`) to analyze files efficiently
- Or executes the TrID command-line tool and parses its output

After obtaining the TrID results, the system:

1. Adds the detected file type to the file type registry
2. Optionally renames the file with the suggested extension via `RenameWithTridExtension`
3. Compares the result with known file types in `tridcompare` to determine the appropriate extraction method

### TrID Detection Code Flow

```mermaid
flowchart TD
    A["FileScan_Trid"] --> B{"Is TrID DLL available?"}
    B -->|Yes| C["TridLib_Analyse"]
    B -->|No| D["Execute trid.exe"]
    C --> E["TridLib_GetType"]
    D --> F["Parse TrID output"]
    E --> G["_FiletypeAdd"]
    F --> G
    G --> H["tridcompare"]
    H --> I["FileScan_UnixFile"]
```

Sources: [UniExtract.au3:900-941]()

## Exeinfo PE Detection

Exeinfo PE is specialized in analyzing executable files (.exe, .dll) to identify packers, compressors, and other executable-specific characteristics. This detection is crucial for handling self-extracting archives and installers.

### Exeinfo PE Integration Process

```mermaid
graph TD
    A["FileScan_ExeInfo"]
    B{"Use command line?"}
    C["Run exeinfope with /log parameter"]
    D["OpenExeInfo"]
    E["Parse output"]
    F["_FiletypeAdd"]
    G["Match patterns"]
    H["Extraction method"]
    
    A --> B
    B -->|Yes| C
    B -->|No| D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [UniExtract.au3:1096-1279](), [UniExtract.au3:1821-1914]()

The system uses Exeinfo PE in two ways:

1. **Command-line mode**: Faster but less detailed, suitable for most cases
2. **GUI mode**: More comprehensive analysis, used in scan-only mode or when command-line fails

The output is then matched against known patterns to determine the appropriate extraction method.

### Pattern Matching from Exeinfo PE

The `FileScan_ExeInfo` function performs extensive pattern matching on the Exeinfo PE output. It checks for specific strings that indicate the file type, such as:

- "Inno Setup" for Inno Setup installers
- "RAR SFX" for self-extracting RAR archives
- "Nullsoft" for NSIS installers
- "WiX Installer" for WiX installers

Sources: [UniExtract.au3:1141-1278]()

## PEiD Detection

PEiD provides additional analysis for executable files, particularly focusing on identifying packers and compressors. It serves as a backup method when Exeinfo PE cannot definitively identify an executable file type.

### PEiD Integration Flow

```mermaid
flowchart TD
    A["FileScan_Peid"] --> B["Backup PEiD settings"]
    B --> C["Configure PEiD options"]
    C --> D["Run PEiD"]
    D --> E["Retrieve results"]
    E --> F["Restore PEiD settings"]
    F --> G["_FiletypeAdd"]
    G --> H["Pattern matching"]
```

Sources: [UniExtract.au3:1284-1395]()

PEiD is particularly useful for identifying:

- Self-extracting ARJ archives
- Visual C++ SFX installers
- Specific packers like UPX and ASPack

## Unix File Tool Detection

The Unix File Tool (`file.exe`) is used to analyze file contents regardless of file extension. It examines file headers and data structures to determine the file type.

### Unix File Tool Process

```mermaid
flowchart TD
    A["FileScan_UnixFile"] --> B["Execute file.exe"]
    B --> C["Parse output"]
    C --> D["_FiletypeAdd"]
    D --> E{"Extract mode?"}
    E -->|Yes| F["filecompare"]
    E -->|No| G["Return"]
    F --> H["Match against known patterns"]
```

Sources: [UniExtract.au3:1033-1051](), [UniExtract.au3:1397-1487]()

The Unix File Tool is particularly effective at identifying:

- Archive formats (ZIP, RAR, 7z)
- Compressed files (bzip2, gzip)
- Media files (audio, video)
- Disk images

## Extension-based Detection

When all other detection methods fail, Universal Extractor 2 falls back to identifying the file type based on its extension. This method uses the `registry.ini` file to map file extensions to appropriate extractors.

### Extension Fallback Process

```mermaid
flowchart TD
    A["CheckExt"] --> B["Load registry.ini"]
    B --> C["Look up file extension"]
    C --> D{"Extension found?"}
    D -->|Yes| E["extract"]
    D -->|No| F["check7z"]
```

Sources: [UniExtract.au3:2174-2190]()

## File Type Registry (registry.ini)

The `registry.ini` file is the central repository that maps detection results to extraction methods. It contains four main sections:

1. **[Trid]**: Maps TrID detection results to extractors
2. **[File]**: Maps Unix File Tool results to extractors
3. **[Exeinfo]**: Maps Exeinfo PE results to extractors
4. **[Extensions]**: Maps file extensions to extractors

### Registry.ini Structure

```mermaid
graph TD
    subgraph "registry.ini"
        A["[Trid] Section"]
        B["[File] Section"]
        C["[Exeinfo] Section"]
        D["[Extensions] Section"]
    end
    
    E["TrID Detection"] --> A
    F["Unix File Tool"] --> B
    G["Exeinfo PE"] --> C
    H["Extension Fallback"] --> D
    
    A --> I["Extraction Method"]
    B --> I
    C --> I
    D --> I
```

Sources: [def/registry.ini:1-100]()

### Example Registry Entries

From the registry.ini file:

```ini
[Trid]
adf=Amiga Disk image File
arc=ARC Compressed archive
bsa=Bethesda Archive
garbro=NScripter archive, version 2

[File]
adf=Amiga DOS disk
bsa=BSArc archive data
arc=ARC archive data

[Exeinfo]
bitrock=BitRock InstallBuilder
sim=Smart Install Maker

[Extensions]
arc=arc
ba2=bsa
bsa=bsa
fsb=fsb
```

Sources: [def/registry.ini:34-99]()

## Special Case Handling

Some file types require special handling before the regular detection process. This is managed by the `InitialCheckExt` function, which checks for specific extensions that need custom processing.

### Special Case Extensions

| Extension | Special Handling |
|-----------|------------------|
| 001 | Checks for split files (additional .002 file) |
| ipk, tbz2, tgz, tz, tlz, txz | Treated as compressed tar archives |
| bin, cdi, mdf | Checked as disk images |
| dmg | Extracted as DMG image |
| cue, gdi, iso, mds | Checked as disk images |
| unitypackage | Extracted as Unity Engine Asset Package |

Sources: [UniExtract.au3:2193-2215]()

## Integration with Extraction System

After file detection, the identified file type is passed to the extraction system, which selects and executes the appropriate extraction method. This process is handled by the `extract` function, which is called with the detected file type.

### Detection to Extraction Flow

```mermaid
flowchart LR
    A["File Detection System"] --> B["File Type Identified"]
    B --> C["extract() Function"]
    C --> D["Select Extraction Method"]
    D --> E["Execute Extraction"]
    E --> F["Process Extracted Files"]
```

Sources: [UniExtract.au3:2268-2345]()

## Conclusion

The File Detection System is a sophisticated component of Universal Extractor 2 that employs multiple detection methods to accurately identify file types. By combining specialized tools like TrID, Exeinfo PE, and PEiD with traditional extension-based detection, the system can handle a wide variety of file formats.

This multi-layered approach ensures high accuracy in file type detection, which is critical for selecting the appropriate extraction method. The system's modular design also allows for easy extension to support new file formats as they emerge.

---

# Page: Extraction Process

# Extraction Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GuiScaler.au3](GuiScaler.au3)
- [UniExtract.au3](UniExtract.au3)
- [def/sgb.ini](def/sgb.ini)
- [def/sim.ini](def/sim.ini)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/changelog.txt](docs/changelog.txt)
- [docs/helper_binaries_info.txt](docs/helper_binaries_info.txt)
- [todo.txt](todo.txt)

</details>



This page documents the detailed workflow of how Universal Extractor 2 (UniExtract2) identifies file types and extracts their contents. It covers the steps from initial file selection through detection to successful extraction, including status handling and error reporting. For information about the command-line interface that can control this process, see [Command-line Interface](#2.3).

## Overview

Universal Extractor employs a sophisticated multi-stage detection and extraction process to handle over 500 different file formats. The system first identifies the file type using various detection methods, then selects and executes the appropriate extraction tool, and finally processes the results.

```mermaid
flowchart TD
    A["File Selection"] --> B["File Type Detection"]
    B --> C["Extractor Selection"]
    C --> D["Extraction Execution"]
    D --> E["Status Handling"]
    E --> F["Cleanup"]
```

Sources: [UniExtract.au3:376-463]()

## File Type Detection

UniExtract2 uses a hierarchical approach to file type detection, employing multiple detection engines to accurately identify files even when extensions are missing or misleading.

```mermaid
flowchart TD
    A["Input File"] --> B{"File Extension\nSpecial Cases"}
    B -->|"Yes"| C["Handle Special Case"]
    B -->|"No"| D{"Is .exe or .dll?"}
    D -->|"Yes"| E["Executable Detection"]
    D -->|"No"| F["TrID Analysis"]
    E --> G["ExeInfo PE Scan"]
    E --> H["PEiD Scan"]
    F --> I["Unix File Tool"]
    G --> J{"Type Identified?"}
    H --> J
    I --> J
    J -->|"No"| K["Extension-based Detection"]
    K --> L["7z Test"]
    L --> M{"Type Identified?"}
    M -->|"No"| N["Report Unknown Type"]
    J -->|"Yes"| O["Return Detected Type"]
    M -->|"Yes"| O
```

The detection process follows this sequence:

1. Check for special file extensions that require specific handling
2. If the file is an executable (.exe or .dll), use specialized executable scanners
3. Analyze the file with TrID to identify its type based on binary signatures
4. Use the Unix File Tool for additional pattern detection
5. If still unidentified, try detection based on file extension
6. As a last resort, test if 7-Zip can extract the file

This multi-layered approach ensures high accuracy in file type identification, even for obscure or deliberately mislabeled files.

Sources: [UniExtract.au3:428-462](), [UniExtract.au3:465-497](), [UniExtract.au3:901-941]()

## Preparation for Extraction

Before the actual extraction begins, UniExtract2 performs several preparation steps to ensure a smooth process:

### Filename Parsing and Validation

```mermaid
flowchart TD
    A["Parse Input Path"] --> B["Extract Components"]
    B --> C["Convert to Full Path"]
    B --> D["Extract Directory"]
    B --> E["Extract Filename"]
    B --> F["Extract Extension"]
    E --> G["Determine Output Directory"]
    G --> H["Validate Output Directory"]
    H --> I{"Output Directory\nExists?"}
    I -->|"No"| J["Create Directory"]
    I -->|"Yes"| K["Check Write Permissions"]
    J --> L["Check Free Space"]
    K --> L
```

The process includes:

1. Parsing the input file path to extract its components
2. Creating a normalized full path
3. Determining the appropriate output directory
4. Validating the output directory (creating it if necessary)
5. Checking for adequate free disk space
6. Handling special cases like Unicode paths

Sources: [UniExtract.au3:500-524](), [UniExtract.au3:525-546]()

### Unicode File Handling

Files with Unicode characters in their paths require special handling to ensure compatibility with extraction tools that don't support Unicode. When such files are detected, UniExtract2 can:

1. Move the file to a temporary directory with ASCII-only path
2. Perform the extraction from the temporary location
3. Move the extracted contents back to the desired output directory

Sources: [UniExtract.au3:60-63](), [UniExtract.au3:99-101](), [UniExtract.au3:378]()

## Extraction Execution

Once the file type is identified, UniExtract2 selects the appropriate extraction method and executes it.

```mermaid
sequenceDiagram
    participant User
    participant ExtractProcess as "StartExtraction()"
    participant Detector as "File Detection Methods"
    participant Extractor as "Extraction Function"
    participant Helper as "Helper Binary"
    participant Status as "Status Handler"

    User->>ExtractProcess: Select file
    ExtractProcess->>ExtractProcess: Parse and validate
    ExtractProcess->>Detector: Identify file type
    Detector-->>ExtractProcess: Return file type
    ExtractProcess->>Extractor: Call extract() with file type
    Extractor->>Helper: Execute appropriate helper binary
    Helper-->>Extractor: Return execution result
    Extractor->>Status: Evaluate extraction success
    Status-->>Extractor: Return status code
    Extractor-->>ExtractProcess: Return final status
    ExtractProcess-->>User: Display result message
```

The extraction process involves:

1. Selecting the appropriate extraction tool based on the detected file type
2. Building the command line with the correct parameters
3. Executing the extraction command
4. Monitoring the progress of the extraction
5. Evaluating the success of the extraction

UniExtract2 uses a variety of helper binaries to perform the actual extraction, each specialized for specific file types. These include tools like 7-Zip, UnRAR, Inno Setup Unpacker, and many others.

Sources: [UniExtract.au3:376-463](), [UniExtract.au3:203-267]()

## Helper Binary Selection

The system contains references to over 50 different extraction tools that can be called depending on the file type. These are categorized into:

| Category | Examples | Purpose |
|----------|----------|---------|
| Archivers | 7z.exe, UnRAR.exe, unzip.exe | Extract common compression formats |
| Installer Extractors | innounp.exe, innoextract.exe, unshield.exe | Extract installer packages |
| Media Extractors | ffmpeg.exe, swfextract.exe | Extract media content |
| Game Archive Extractors | ttarchext.exe, RgssDecrypter.exe | Extract game resource files |
| Document Extractors | pdftotext.exe, helpdeco.exe | Extract document contents |
| Plugins | Various .wcx files | Handle specialized formats |

The selection of the appropriate helper binary is crucial to the extraction process, as different tools have different capabilities and command-line parameters.

Sources: [UniExtract.au3:203-267](), [docs/helper_binaries_info.txt:7-164]()

## Plugin System

For file types not directly supported by the core program, UniExtract2 uses a plugin system defined by configuration files in the `def/` directory.

```mermaid
flowchart TD
    A["Plugin INI File"] --> B["Load Plugin Config"]
    B --> C{"Required Framework\nInstalled?"}
    C -->|"No"| D["Show Warning"]
    C -->|"Yes"| E["Build Command Line"]
    E --> F["Execute Plugin Executable"]
    F --> G["Process Output"]
    G --> H["Evaluate Success"]
```

Each plugin configuration includes:
- Display name for the file type
- Executable path
- Command-line parameters
- Output handling options
- Requirements like .NET Framework

Sources: [def/sgb.ini:1-10](), [def/sim.ini:1-10]()

## Status Handling and Error Reporting

Throughout the extraction process, UniExtract2 maintains detailed status information to inform the user of progress and any issues.

```mermaid
flowchart TD
    A["Extraction Process"] --> B{"Success?"}
    B -->|"Yes"| C["Report Success"]
    B -->|"No"| D["Determine Error Type"]
    D --> E["Unknown File Type"]
    D --> F["Missing Executable"]
    D --> G["Password Required"]
    D --> H["Timeout"]
    D --> I["No Free Space"]
    D --> J["General Failure"]
    E --> K["Display Error Message"]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    C --> L["Perform Cleanup"]
    K --> L
```

Status reporting includes:
1. A status box showing real-time progress
2. Progress indicators for supported tools
3. Success/failure evaluation based on tool output
4. Detailed error messages for different failure scenarios
5. Cleanup actions based on user preferences

Sources: [UniExtract.au3:106-110](), [UniExtract.au3:97-103]()

## Cleanup and Finalization

After extraction, UniExtract2 performs several cleanup and finalization steps:

1. Processing the extracted files based on user preferences
2. Handling the source file (keeping, deleting, or moving it)
3. Opening the output directory if requested
4. Generating log files if enabled
5. Reporting statistics if enabled

The user can configure various preferences for how these steps are handled, providing flexibility in the extraction workflow.

Sources: [UniExtract.au3:140-165]()

## Conclusion

The extraction process in Universal Extractor 2 is a sophisticated system that combines multiple detection methods with specialized extraction tools to handle a wide variety of file formats. Its modular design allows for easy extension to support new file types, while its comprehensive error handling ensures a user-friendly experience even when extraction challenges arise.

---

# Page: Command-line Interface

# Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [English.ini](English.ini)
- [UniExtract.au3](UniExtract.au3)

</details>



Universal Extractor 2 provides a robust command-line interface that allows automated extraction and scanning of archives without requiring user interaction through the graphical interface. This page documents all available command-line arguments and how to use them effectively.

For information about batch processing multiple files, see [Batch Processing](#9).

## Overview

Universal Extractor's command-line interface allows users to:
- Extract archives directly to specified locations
- Scan archives to identify their type without extraction
- Add files to the batch processing queue
- Perform maintenance operations like updates and uninstallation

## Basic Syntax

The general syntax for using Universal Extractor from the command line is:

```
UniExtract.exe [file] [output_directory] [options]
```

When called without any parameters, the application will start in GUI mode.

Sources: [UniExtract.au3:588-597]()

## Command-Line Parameters Flow

The following diagram illustrates how command-line parameters are processed by Universal Extractor:

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B{"Parse Arguments"}
    B --> C{"Number of Arguments"}
    C -- "0" --> D["Show GUI"]
    C -- "1+" --> E{"Parse Command"}
    
    E -- "/help, /?..." --> F["Show Syntax Help"]
    E -- "/afterupdate" --> G["Process Post-Update Tasks"]
    E -- "/update" --> H["Check For Updates"]
    E -- "/updatehelper" --> I["Update Helper Binaries"]
    E -- "/plugins" --> J["Show Plugins Interface"]
    E -- "/uninstall" --> K["Uninstall Application"]
    E -- "/batchclear" --> L["Clear Batch Queue"]
    E -- "file path" --> M["Process File"]
    
    M --> N{"Additional Args?"}
    N -- "No" --> O["Prompt for Output Dir"]
    N -- "Yes" --> P{"Check Arg Type"}
    
    P -- "/scan" --> Q["Scan Mode Only"]
    P -- "output path" --> R["Set Output Directory"]
    P -- "/type=arctype" --> S["Override Archive Type"]
    P -- "/batch" --> T["Add to Batch Queue"]
    P -- "/close" --> U["Exit After Processing"]
```

Sources: [UniExtract.au3:588-694]()

## Available Parameters

### File Operation Parameters

| Parameter | Description |
|-----------|-------------|
| `[file]` | Path to the file to extract or scan |
| `[output_directory]` | Destination directory for extracted files |
| `/sub` | Extract to a subfolder named after the file |
| `/last` | Extract to the last used output directory |
| `/scan` | Only identify the file type, don't extract |
| `/type=arctype` | Manually specify the archive type to use for extraction |
| `/batch` | Add the file to the batch processing queue rather than extracting immediately |

Sources: [UniExtract.au3:638-690]()

### Application Control Parameters

| Parameter | Description |
|-----------|-------------|
| `/help`, `/?`, `-h`, `/h`, `-?`, `--help` | Display help information |
| `/silent` | Run without showing GUI or prompts |
| `/nolog` | Disable logging for this operation |
| `/nostats` | Don't send usage statistics |
| `/close` | Exit after processing the current operation |

Sources: [UniExtract.au3:601-605]()

### Maintenance Parameters

| Parameter | Description |
|-----------|-------------|
| `/afterupdate` | Run post-update tasks (used internally) |
| `/update` | Check for updates |
| `/updatehelper`, `/updatehelpers` | Update helper binaries |
| `/plugins` | Show plugins management interface |
| `/uninstall` | Uninstall Universal Extractor |
| `/batchclear` | Clear the batch queue |

Sources: [UniExtract.au3:608-632]()

## Command-Line Processing Architecture

The following diagram shows how the command-line interface interacts with Universal Extractor's core components:

```mermaid
graph TD
    subgraph "Command-Line Interface"
        A["ParseCommandLine()"]
        B["Command Arguments"]
    end
    
    subgraph "Core System"
        C["StartExtraction()"]
        D["FilenameParse()"]
        E["ValidateOutputDirectory()"]
        F["FileScan_Trid()"]
        G["FileScan_ExeInfo()"]
        H["extract()"]
    end
    
    subgraph "File Detection System"
        I["TridLib_Analyse()"]
        J["FileScan_UnixFile()"]
        K["CheckExt()"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    F --> I
    F --> J
    C --> K
    C --> H
```

Sources: [UniExtract.au3:376-463](), [UniExtract.au3:588-694]()

## Silent Operation

Universal Extractor can be run completely silently without displaying any user interface by using the `/silent` parameter. This is particularly useful for scripting or automation scenarios.

When running in silent mode:
- No GUI windows will be displayed
- No progress or status information will be shown
- The application will automatically terminate after completion
- Any errors will be reflected in the exit code

Example:
```
UniExtract.exe "C:\path\to\archive.zip" "C:\extraction\destination" /silent
```

Sources: [UniExtract.au3:601-603](), [UniExtract.au3:163-166]()

## Extraction Type Override

Sometimes Universal Extractor may not correctly identify an archive type. In these cases, you can manually specify the extraction method using the `/type` parameter:

```
UniExtract.exe "C:\path\to\archive.file" "C:\extraction\destination" /type=7z
```

This will force Universal Extractor to use the 7-Zip extraction method regardless of the file's detected type.

When no value is provided after `/type=`, a selection dialog will appear allowing you to choose from available extraction methods.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line"
    participant Core as "Core System"
    participant Detection as "File Detection"
    participant Extraction as "Extraction Engine"
    
    User->>CLI: UniExtract.exe file.dat /type=7z
    CLI->>Core: Parse Command Line
    Core->>CLI: Get Extraction Override
    CLI->>Core: Set arctype="7z"
    Core->>Extraction: extract(TYPE_7Z)
    Extraction-->>User: Extracted Files
    
    User->>CLI: UniExtract.exe file.dat /type=
    CLI->>Core: Parse Command Line
    Core->>User: Show Method Selection Dialog
    User->>Core: Select Method
    Core->>Extraction: extract(selected_type)
    Extraction-->>User: Extracted Files
```

Sources: [UniExtract.au3:652-681]()

## Scan Mode

The `/scan` parameter puts Universal Extractor in scan-only mode, where it analyzes the file and reports information about its type without performing extraction:

```
UniExtract.exe "C:\path\to\archive.file" /scan
```

This is useful for:
- Identifying unknown file types
- Checking if a file is supported before attempting extraction
- Gathering information about an archive's contents

When in scan mode, Universal Extractor uses multiple detection methods:
1. TrID for file signature analysis
2. Unix File Tool for additional file type detection
3. Exeinfo PE and PEiD for executable file analysis
4. MediaInfo for media file analysis

Sources: [UniExtract.au3:639-642](), [UniExtract.au3:444-447]()

## Exit Codes

Universal Extractor returns different exit codes depending on the operation result. These can be used in scripts to determine if an operation succeeded or failed:

| Status | Description |
|--------|-------------|
| `STATUS_SYNTAX` | Command-line syntax error |
| `STATUS_FILEINFO` | File information displayed (scan mode) |
| `STATUS_UNKNOWNEXE` | Unknown executable type |
| `STATUS_UNKNOWNEXT` | Unknown file extension |
| `STATUS_INVALIDFILE` | File does not exist or is invalid |
| `STATUS_INVALIDDIR` | Directory does not exist or is invalid |
| `STATUS_NOTPACKED` | File is not packed/archived |
| `STATUS_BATCH` | File added to batch queue |
| `STATUS_NOTSUPPORTED` | File type not supported |
| `STATUS_MISSINGEXE` | Required helper executable missing |
| `STATUS_TIMEOUT` | Operation timed out |
| `STATUS_PASSWORD` | Archive requires password |
| `STATUS_MISSINGDEF` | Required definition file missing |
| `STATUS_MOVEFAILED` | Failed to move file |
| `STATUS_NOFREESPACE` | Not enough free space available |
| `STATUS_MISSINGPART` | Multi-part archive is incomplete |
| `STATUS_FAILED` | Extraction failed |
| `STATUS_SUCCESS` | Extraction successful |
| `STATUS_SILENT` | Silent termination |
| `STATUS_TRAYEXIT` | Exit from tray icon |

Sources: [UniExtract.au3:105-110]()

## Examples

Here are some examples of common command-line usage:

### Basic Extraction
Extract an archive to a specific folder:
```
UniExtract.exe "C:\path\to\archive.zip" "C:\extraction\destination"
```

### Extract to Subfolder
Extract an archive to a subfolder with the same name as the archive:
```
UniExtract.exe "C:\path\to\archive.zip" /sub
```

### Scan Archive
Identify an archive's type without extracting it:
```
UniExtract.exe "C:\path\to\archive.file" /scan
```

### Silent Extraction
Extract an archive silently without displaying any UI:
```
UniExtract.exe "C:\path\to\archive.zip" "C:\extraction\destination" /silent
```

### Force Extraction Method
Extract using a specific method regardless of detected file type:
```
UniExtract.exe "C:\path\to\archive.file" "C:\extraction\destination" /type=rar
```

### Batch Queue
Add a file to the batch processing queue:
```
UniExtract.exe "C:\path\to\archive.zip" "C:\extraction\destination" /batch
```

Sources: [UniExtract.au3:588-694]()

## Integration with External Scripts

Universal Extractor's command-line interface makes it easy to integrate with batch scripts, PowerShell scripts, or other automation tools. When integrating with scripts, consider:

1. Using `/silent` to prevent UI disruption
2. Checking exit codes to determine success or failure
3. Using absolute paths to avoid working directory issues
4. Adding `/nolog` to prevent log file generation for automated tasks

Example batch script for extracting multiple files:
```batch
@echo off
set UE="C:\Program Files\UniExtract\UniExtract.exe"
set DEST="C:\Extracted"

%UE% "C:\Archives\file1.zip" %DEST%\file1 /silent
if errorlevel 1 echo Failed to extract file1.zip

%UE% "C:\Archives\file2.rar" %DEST%\file2 /silent
if errorlevel 1 echo Failed to extract file2.rar

echo Extraction complete
```

Sources: [UniExtract.au3:601-605]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GuiScaler.au3](GuiScaler.au3)
- [UniExtract.au3](UniExtract.au3)
- [def/sgb.ini](def/sgb.ini)
- [def/sim.ini](def/sim.ini)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/changelog.txt](docs/changelog.txt)
- [docs/helper_binaries_info.txt](docs/helper_binaries_info.txt)

</details>



This document describes the user interface components and architecture of Universal Extractor 2. It covers the main application window, dialog boxes, status display, tray icon functionality, context menu integration, and accessibility features. For information about the extraction process itself, see [Extraction Process](#2.2). For command-line usage, see [Command-line Interface](#2.3).

## UI Architecture Overview

Universal Extractor 2's user interface is designed to be intuitive and efficient, providing access to the application's extensive extraction capabilities while remaining accessible to users of all levels. The UI is built using AutoIt, with a focus on adaptability for different screen resolutions, languages, and accessibility needs.

### UI Component Architecture

```mermaid
graph TD
    MainUI["Main Window<br>(CreateGUI function)"] --> FileSel["File Selection<br>(filecont, filebut)"]
    MainUI --> DirSel["Directory Selection<br>(dircont, dirbut)"]
    MainUI --> ActionButtons["Action Buttons<br>(GUI_Main_Extract, GUI_Main_Scan)"]
    MainUI --> OptionsUI["Options<br>(GUI_Main_Lock)"]
    
    MainUI --> StatusBox["Status Box<br>(Tray_Statusbox)"]
    MainUI --> TrayIcon["Tray Icon<br>(Tray_Create function)"]
    
    MainUI --> Dialogs["Dialog Windows"]
    
    Dialogs --> PrefsDlg["Preferences<br>(GUI_Prefs)"]
    Dialogs --> BatchDlg["Batch Processing<br>(GUI_Batch_*)"]
    Dialogs --> MethodDlg["Method Selection<br>(GUI_MethodSelectList)"]
    Dialogs --> FirstStartDlg["First Start Assistant<br>(GUI_FirstStart)"]
    Dialogs --> FeedbackDlg["Feedback<br>(GUI_Feedback)"]
    
    MainUI --> CMIntegration["Context Menu Integration<br>(CM_Shells array)"]
```

Sources: [UniExtract.au3:133-194](), [UniExtract.au3:305-318]()

## Main Window

The main window is the primary interface for selecting files and initiating extractions. It provides fields for selecting input files and configuring output locations, along with buttons to start extraction or scanning operations.

### Main Window Layout

```mermaid
graph TD
    subgraph "Main Window"
        FileLabel["File Label"] --> FileInput["File Input Field<br>(filecont)"]
        FileInput --> FileHistory["File History Dropdown"]
        FileInput --> FileBrowse["Browse Button<br>(filebut)"]
        
        DirLabel["Output Directory Label<br>(GUI_Main_Destination_Label)"] --> DirInput["Directory Input Field<br>(dircont)"]
        DirInput --> DirHistory["Directory History Dropdown"]
        DirInput --> DirBrowse["Browse Button<br>(dirbut)"]
        
        LockDir["Lock Directory Checkbox<br>(GUI_Main_Lock)"]
        
        Extract["Extract Button<br>(GUI_Main_Extract)"]
        Scan["Scan Button<br>(GUI_Main_Scan)"]
        
        MenuBar["Menu Bar"]
        MenuBar --> FileMenu["File Menu"]
        MenuBar --> EditMenu["Edit Menu"]
        MenuBar --> HelpMenu["Help Menu"]
    end
```

Sources: [UniExtract.au3:186-188]()

The main window components include:

| Component | Description | Variable |
|-----------|-------------|----------|
| File input field | Text field with dropdown for file history | `$filecont` |
| File browse button | Opens file selection dialog | `$filebut` |
| Directory input field | Text field with dropdown for directory history | `$dircont` |
| Directory browse button | Opens folder selection dialog | `$dirbut` |
| Lock directory checkbox | Keeps the same output directory for sequential extractions | `$GUI_Main_Lock` |
| Extract button | Starts extraction of the selected file | `$GUI_Main_Extract` |
| Scan button | Identifies file type without extraction | `$GUI_Main_Scan` |
| Menu bar | Provides access to additional functions | Multiple menu items |

Sources: [UniExtract.au3:186-188]()

### Menu System

The main window includes a menu bar with several menus:

1. **File Menu**: Options for opening files, directories, and history management
2. **Edit Menu**: Access to preferences and operational settings
3. **Help Menu**: Access to help documentation, about information, and web resources

Sources: [UniExtract.au3:186-188]()

## Status Box

During extraction, a status box is displayed to provide real-time feedback about the ongoing operation:

```mermaid
graph TD
    StatusBox["Status Box<br>(Tray_Statusbox)"] --> TitleBar["Title Bar<br>(File name)"]
    StatusBox --> ProgressIndicator["Progress Indicator<br>(idProgress)"]
    StatusBox --> StatusText["Status Text<br>(Current operation)"]
    StatusBox --> OutputInfo["Output Directory Info<br>(Size, Files count)"]
```

Sources: [UniExtract.au3:146-148](), [UniExtract.au3:183-184]()

The status box includes:
- Progress indicator (percentage or activity indicator)
- Current operation details
- Success or failure messages
- Output directory size information

Key features of the status box:
- Can be configured to hide automatically when a fullscreen application is running ("Game Mode")
- Can be disabled entirely through preferences
- In newer versions, allows clicking through the status box to access windows behind it

Sources: [UniExtract.au3:146-148](), [docs/changelog.txt:31-32](), [docs/changelog.txt:48-49]()

## Dialog Windows

Universal Extractor 2 includes several specialized dialog windows for various functions:

### Preferences Dialog

The preferences dialog allows configuration of application settings, including:

```mermaid
graph TD
    PrefsDialog["Preferences Dialog<br>(GUI_Prefs)"] --> GeneralTab["General Settings"]
    PrefsDialog --> ExtractTab["Extraction Settings"]
    PrefsDialog --> UpdateTab["Update Settings"]
    PrefsDialog --> UITab["Interface Settings"]
    
    GeneralTab --> LangSelect["Language Selection<br>(langselect)"]
    GeneralTab --> HistoryOpt["History Option<br>(historyopt)"]
    
    ExtractTab --> DeleteSrc["Delete Source File<br>(idOptDeleteSourceFile)"]
    ExtractTab --> ExtractVideo["Extract Video Tracks<br>(VideoTrackOpt)"]
    ExtractTab --> WarnExec["Warn Before Executing<br>(idOptWarnExecute)"]
    ExtractTab --> SpaceCheck["Check Free Space<br>(idOptCheckFreeSpace)"]
    
    UITab --> NoTrayIcon["No Tray Icon<br>(idOptNoTrayIcon)"]
    UITab --> NoStatusBox["No Status Box<br>(idOptNoStatusBox)"]
    UITab --> GameMode["Game Mode<br>(idOptGameMode)"]
    UITab --> RememberPos["Remember Window Position<br>(StoreGUIPositionOpt)"]
```

Sources: [UniExtract.au3:187-192](), [docs/changelog.txt:210-211]()

### Batch Processing Interface

The batch processing interface allows extracting multiple files sequentially:

```mermaid
graph TD
    BatchUI["Batch Processing UI<br>(GUI_Batch)"] --> FileList["File Queue List"]
    BatchUI --> AddButton["Add Files Button"]
    BatchUI --> AddDirButton["Add Directory Button"]
    BatchUI --> RemoveButton["Remove Selected Button"]
    BatchUI --> ClearButton["Clear All Button"]
    BatchUI --> StartButton["Start Processing Button"]
```

Files can be added to the batch queue via:
- The batch interface
- Drag and drop operation
- Command-line parameter (`/batch`)
- Context menu with multiple file selection

Sources: [UniExtract.au3:367-369](), [docs/changelog.txt:120-121](), [docs/changelog.txt:298]()

### Method Selection Dialog

When Universal Extractor cannot automatically determine the file type or when multiple extraction methods are available, the Method Selection dialog allows users to manually choose the extraction method.

Sources: [UniExtract.au3:661-681]()

### First Start Assistant

When first launched, Universal Extractor displays a First Start Assistant that guides new users through initial setup:

```mermaid
graph LR
    Step1["Welcome Page"] --> Step2["Privacy Settings"]
    Step2 --> Step3["FFmpeg Download"]
    Step3 --> Step4["Context Menu Setup"]
    Step4 --> Step5["Completion"]
```

Sources: [UniExtract.au3:342-347]()

## Tray Icon and Menu

Universal Extractor 2 includes a system tray icon that provides quick access to common functions:

```mermaid
graph TD
    TrayIcon["Tray Icon<br>(Tray_Create)"] --> TrayMenu["Tray Menu"]
    
    TrayMenu --> ShowHide["Show/Hide Main Window"]
    TrayMenu --> OpenOutDir["Open Output Directory"]
    TrayMenu --> OpenLogDir["Open Log Directory"]
    TrayMenu --> OpenConfFile["Open Configuration File"]
    TrayMenu --> ClearQueue["Clear Batch Queue"]
    TrayMenu --> Exit["Exit Application"]
```

The tray icon can be disabled through preferences if desired.

Sources: [UniExtract.au3:133-136](), [UniExtract.au3:332](), [docs/changelog.txt:23]()

## Context Menu Integration

Universal Extractor 2 can integrate with the Windows Explorer context menu, allowing direct extraction from File Explorer:

```mermaid
graph TD
    ContextMenu["Windows Explorer<br>Context Menu"] --> UniExtractMenu["Universal Extractor Entries<br>(CM_Shells array)"]
    
    UniExtractMenu --> ExtractFiles["Extract Files<br>(uniextract_files)"]
    UniExtractMenu --> ExtractHere["Extract Here<br>(uniextract_here)"]
    UniExtractMenu --> ExtractSub["Extract to Subdirectory<br>(uniextract_sub)"]
    UniExtractMenu --> ExtractLast["Extract to Last Directory<br>(uniextract_last)"]
    UniExtractMenu --> ScanFile["Scan File<br>(uniextract_scan)"]
```

The context menu integration can be configured in two modes:
1. **Simple Menu**: Individual entries directly in the context menu
2. **Cascading Menu**: A Universal Extractor submenu containing extraction options

The integration is managed through the registry keys defined in the variables `$regcurrent` and `$regall`.

Sources: [UniExtract.au3:299-318](), [docs/changelog.txt:294-295]()

## GUI Scaling and Accessibility

Universal Extractor 2 includes comprehensive support for different display configurations and accessibility needs:

### DPI Awareness

The application automatically scales its UI elements based on the system's DPI settings, ensuring correct appearance on high-resolution displays:

```mermaid
graph TD
    DPIChange["DPI Change Event<br>(_GUI_WM_DPICHANGED)"] --> Resize["GUI Resize<br>(_GUI_Resize)"]
    
    Resize --> ScaleControls["Scale Controls<br>(Position, Size)"]
    Resize --> ScaleFonts["Scale Fonts<br>(Size)"]
    Resize --> SpecialHandling["Special Handling<br>(ListView, TreeView)"]
    
    InitialScaling["Initial UI Creation<br>(_GUI_SetResizing)"] --> StoreInfo["Store Original Info<br>(Size, Position, DPI)"]
    
    MonitorChange["Monitor Change<br>(Different DPI)"] --> ReapplyScaling["Reapply Scaling<br>For New DPI"]
```

This functionality is implemented in `GuiScaler.au3`, which handles:
- Initial scaling based on monitor DPI
- Dynamic rescaling when moved between monitors with different DPI
- Proper scaling of all UI elements including fonts and controls
- Special handling for complex controls like ListViews

Sources: [GuiScaler.au3:10-16](), [GuiScaler.au3:50-59](), [UniExtract.au3:64]()

### High Contrast Support

The UI adapts to Windows high contrast mode, ensuring all UI elements remain visible when accessibility features are enabled:

```mermaid
graph TD
    StartUp["Application Start"] --> CheckContrast["Check High Contrast Mode<br>(_IsHighContrastMode)"]
    CheckContrast --> CheckTheme["Check System Theme<br>(_AppsUseLightTheme)"]
    CheckContrast --> AdjustUI["Adjust UI Colors and Contrast"]
```

Sources: [UniExtract.au3:306-307](), [docs/changelog.txt:33-34]()

### Additional Accessibility Features

- Window position and size memory
- Support for right-to-left UI for languages like Arabic and Hebrew
- Adaptable to system themes (light/dark)

Sources: [UniExtract.au3:171-172](), [docs/changelog.txt:271]()

## Localization System

Universal Extractor 2 supports multiple languages through a comprehensive localization system:

```mermaid
graph TD
    LangFiles["Language Files<br>(.ini files in lang directory)"] --> LangLoad["Language Loading<br>(t function)"]
    
    LangLoad --> UIElements["UI Text Elements"]
    
    UIElements --> Labels["Labels & Buttons"]
    UIElements --> Menus["Menu Items"]
    UIElements --> Messages["Dialog Messages"]
    UIElements --> StatusText["Status Messages"]
    
    SystemLang["System Language<br>(_WinAPI_GetLocaleInfo)"] --> LangDetect["Language Detection"]
    LangDetect --> FallbackChain["Fallback Chain<br>(System → _GetOSLanguage → English)"]
```

The application automatically detects the system language on first run and selects the appropriate language file. If no matching language file is found, it falls back to English.

Key aspects of the localization system:
- Language files stored as INI files in the `lang` directory
- Translation function `t()` handles string substitution and formatting
- Default fallback to English if a translation is missing
- Language can be manually selected in preferences dialog

Sources: [UniExtract.au3:84-85](), [UniExtract.au3:557-586](), [UniExtract.au3:725-741](), [UniExtract.au3:776-785]()

## Summary

The Universal Extractor 2 user interface provides a comprehensive and adaptable way to access the application's file extraction capabilities. Its design focuses on usability, accessibility, and integration with the Windows environment, making it suitable for users of all skill levels while providing advanced features for power users.

---

# Page: GUI Elements

# GUI Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [English.ini](English.ini)
- [UniExtract.au3](UniExtract.au3)

</details>



This page details the user interface components of Universal Extractor 2. It covers the main application window, dialog boxes, status displays, tray icon functionality, and other UI elements that users interact with. For information about context menu integration with Windows Explorer, see [Context Menu Integration](#3.2), and for details on GUI scaling for different screen resolutions, see [GUI Scaling](#3.3).

## GUI System Overview

Universal Extractor 2 uses AutoIt's GUI framework for its user interface. The application includes a main window for file selection and extraction, various dialog boxes for configuration and status information, a system tray icon for background operations, and Windows Explorer context menu integration.

```mermaid
flowchart TD
    subgraph "Universal Extractor 2 GUI Components"
        A["Main Window"] --> B["File Selection Controls"]
        A --> C["Output Directory Controls"]
        A --> D["Action Buttons"]
        A --> E["Menu Bar"]
        
        F["Dialog Windows"] --> G["First Start Wizard"]
        F --> H["Preferences Dialog"]
        F --> I["Method Selection Dialog"]
        F --> J["Batch Processing"]
        
        K["Status Displays"] --> L["Tray Icon Notifications"]
        K --> M["Progress Indicators"]
        K --> N["Status Message Boxes"]
        
        O["Context Menu Integration"] --> P["Extract Files"]
        O["Context Menu Integration"] --> Q["Extract Here"]
        O["Context Menu Integration"] --> R["Extract to Subfolder"]
        O["Context Menu Integration"] --> S["Extract to Last Directory"]
        O["Context Menu Integration"] --> T["Scan File"]
    end
```

Sources: [UniExtract.au3:133-136](), [UniExtract.au3:312-318](), [UniExtract.au3:184-190]()

## Main Application Window

The main window is the primary interface for Universal Extractor 2. It allows users to select files, configure extraction options, and initiate extraction or scanning operations.

### Main Window Components

```mermaid
flowchart TD
    subgraph "Main Window"
        A["File Input Field"] --> B["File Browse Button"]
        C["Directory Input Field"] --> D["Directory Browse Button"]
        E["Extract Button"]
        F["Scan Button"]
        G["Lock Output Directory Option"]
        H["Batch Mode Button"]
        I["Status Bar"]
    end
    
    J["File Selection Dialog"] --> A
    K["Directory Selection Dialog"] --> C
    E --> L["Extraction Process"]
    F --> M["File Scanning Process"]
```

Sources: [UniExtract.au3:186-187]()

The main window is created through the `CreateGUI()` function and is represented by the `$guimain` variable. Key elements include:

- **File Input Control** (`$filecont`): Text field for entering the file path to extract
- **Directory Input Control** (`$dircont`): Text field for entering the output directory
- **Extract Button** (`$GUI_Main_Extract`): Initiates extraction of the selected file
- **Scan Button** (`$GUI_Main_Scan`): Analyzes the file without extracting
- **Lock Output Directory Option** (`$GUI_Main_Lock`): Maintains the same output directory for multiple extractions
- **Batch Mode Button** (`$BatchBut`): Enables batch processing of multiple files

Sources: [UniExtract.au3:186-187]()

### Menu Bar

The main window includes a menu bar with the following options:

- **File Menu**: Contains options for opening files, directories, and exiting the application
- **Options Menu**: Access to preferences and configuration settings
- **About Menu**: Information about the application, version, and help resources

### Input Fields

The main window provides input fields for specifying files and output directories:

1. **File Selection**:
   - Text input field for manually entering file paths
   - Drop-down history of recently used files
   - Browse button to open a file selection dialog

2. **Output Directory**:
   - Text input field for manually entering directory paths
   - Drop-down history of recently used directories
   - Browse button to open a directory selection dialog
   - Lock checkbox to maintain the same output directory for multiple extractions

Sources: [UniExtract.au3:860-879]()

## Dialog Windows

Universal Extractor 2 includes several dialog windows for various functions.

### First Start Wizard

When Universal Extractor is started for the first time, a wizard guides the user through initial configuration. The wizard is implemented through the `GUI_FirstStart()` function and displays through the `$FS_GUI` variable.

```mermaid
flowchart TD
    subgraph "First Start Wizard Flow"
        A["Welcome Screen"] --> B["Privacy Policy"]
        B --> C["Context Menu Integration"]
        C --> D["Finish Screen"]
    end
```

Sources: [UniExtract.au3:342-346]()

### Preferences Dialog

The preferences dialog allows users to configure application settings. It contains several tabs for different categories of settings:

1. **General**: Basic application settings
2. **Extraction**: Options for extraction behavior
3. **Updates**: Configuration for update checks
4. **Context Menu**: Windows Explorer integration settings
5. **Advanced**: Technical configuration options

### Method Selection Dialog

When multiple extraction methods are available for a file, the method selection dialog (`GUI_MethodSelectList()`) allows users to choose the appropriate method. This dialog presents a list of available extractors and allows the user to select one for use.

Sources: [UniExtract.au3:676-677]()

### Batch Processing Interface

The batch processing interface allows users to queue multiple files for extraction. It's triggered through the batch mode button (`$BatchBut`) and includes:

- List of files in the queue
- Add/Remove file controls
- Batch extraction controls
- Queue management options

Functions related to batch processing include `GUI_Batch_AddDirectory()` and `GUI_Batch_Clear()`.

Sources: [UniExtract.au3:382](), [UniExtract.au3:631-632]()

## Status Displays and Notifications

### Progress Indicators

Universal Extractor 2 displays extraction progress through:

- **Progress Bar** (`$idProgress`): Shows extraction progress in the main window
- **Status Message Box**: Displays detailed extraction status
- **Console Output**: Detailed logging information (when enabled)

Sources: [UniExtract.au3:174](), [UniExtract.au3:184]()

### Tray Icon and Notifications

The application includes a system tray icon for background operations. The tray icon provides:

- **Status Notifications**: Updates on extraction progress
- **Tray Menu**: Quick access to common functions
- **Minimized Operation**: Allows running in the background

The tray icon is initialized in the `Tray_Create()` function and is configured with event handling mode enabled.

```mermaid
flowchart TD
    subgraph "Tray Notification System"
        A["Tray Icon"] --> B["Status Update Notifications"]
        A --> C["Tray Context Menu"]
        C --> D["Show/Hide Application"]
        C --> E["Stop Current Operation"]
        C --> F["Exit Application"]
    end
```

Sources: [UniExtract.au3:133-137](), [UniExtract.au3:398-401]()

### Status Message Boxes

Status message boxes provide information about ongoing operations. These are implemented through functions:

- `_CreateTrayMessageBox()`: Creates a status message box
- `_DeleteTrayMessageBox()`: Removes the status message box
- `_SetTrayMessageBoxText()`: Updates the text in the status message box

The status box can be disabled through the preferences option `$bOptNoStatusBox`.

Sources: [UniExtract.au3:147](), [UniExtract.au3:189]()

## Context Menu Integration

Universal Extractor 2 integrates with Windows Explorer through context menu entries. These entries allow users to extract files directly from Explorer without opening the main application.

The context menu options are defined in the `$CM_Shells` array and include:

- **Extract Files**: Opens the main application with the selected file
- **Extract Here**: Extracts files to the current folder
- **Extract to Subfolder**: Extracts files to a subfolder named after the archive
- **Extract to Last Directory**: Extracts files to the last used directory
- **Scan File**: Analyzes the file without extracting

The context menu configuration dialog allows users to customize which menu entries appear in Explorer.

```mermaid
flowchart TD
    subgraph "Context Menu System"
        A["Windows Registry"] --> B["Shell Integration"]
        B --> C["Context Menu Entries"]
        
        C --> D["uniextract_files"]
        C --> E["uniextract_here"]
        C --> F["uniextract_sub"]
        C --> G["uniextract_last"]
        C --> H["uniextract_scan"]
        
        I["Context Menu Configuration Dialog"] --> A
    end
```

Sources: [UniExtract.au3:299-302](), [UniExtract.au3:312-318]()

## Localization System Integration

The GUI elements support multiple languages through the localization system. Text displayed in the interface is retrieved using the `t()` function, which looks up translations from language files.

```mermaid
flowchart LR
    subgraph "GUI Localization Flow"
        A["GUI Element Creation"] --> B["Text Label Creation"]
        B --> C["t() Function Call"]
        C --> D["Language File Lookup"]
        D --> E["Translated Text"]
        E --> F["Displayed GUI Element"]
    end
```

Sources: [UniExtract.au3:559-586](), [UniExtract.au3:783-786]()

The language selection dropdown (`$langselect`) in the preferences dialog allows users to change the interface language. Available languages are retrieved using the `GetLanguageList()` function.

Sources: [UniExtract.au3:881-894](), [UniExtract.au3:188]()

## Additional UI Features

### Confirmation Dialogs

Various confirmation dialogs are displayed throughout the application for actions like:
- Confirming extraction of potentially harmful files
- Prompting for passwords for encrypted archives
- Confirming deletion of source files
- Warning about free disk space

### File Operation Status

The application provides feedback on file operations through:
- Success/failure notifications
- Error messages with troubleshooting information
- Extraction summary information

### Drag and Drop Support

The main window supports drag and drop file selection, allowing users to drag files from Windows Explorer directly into the application for extraction.

## Technical Implementation

The GUI is built using AutoIt's GUI functions. Key components in the implementation include:

1. **GUI Mode Configuration**:
   ```autoit
   Opt("GUIOnEventMode", 1)  ; Enable event-driven GUI
   Opt("TrayOnEventMode", 1) ; Enable event-driven tray icon
   ```

2. **GUI Element Storage**:
   All GUI handles are stored in global variables for reference throughout the application.

3. **Global GUI Arrays**:
   ```autoit
   Global $aGUIs[0]  ; Array to store all GUI handles
   ```

4. **Window Positioning**:
   The application supports remembering window positions between sessions through the `$bOptRememberGuiSizePosition` option.

Sources: [UniExtract.au3:134-136](), [UniExtract.au3:757-764]()

## Relationships Between GUI Components

```mermaid
flowchart TD
    subgraph "GUI Component Relationships"
        A["Main Window"] --> B["Preferences Dialog"]
        A --> C["Method Selection Dialog"]
        A --> D["Batch Processing Interface"]
        
        E["System Tray"] --> F["Status Message Box"]
        E --> A
        
        G["Context Menu"] --> A
        G --> H["Direct Extraction"]
        
        I["First Start Wizard"] --> B
        
        B --> J["Localization System"]
        B --> K["GUI Scaling"]
    end
```

Sources: [UniExtract.au3:184-190](), [UniExtract.au3:342-346]()

The GUI elements in Universal Extractor 2 work together to provide a comprehensive interface for extracting files. The main window serves as the central hub, with other components extending functionality. The application's modular design allows for easy navigation between different interfaces while maintaining consistency in the user experience.

---

# Page: Context Menu Integration

# Context Menu Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [English.ini](English.ini)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [UniExtract.au3](UniExtract.au3)

</details>



This page documents the Context Menu Integration feature of Universal Extractor 2, which enables users to extract files directly from Windows Explorer's right-click context menu. For information about other user interface features, see [GUI Elements](#3.1).

## Overview

Universal Extractor 2 integrates with the Windows Explorer context menu, allowing users to quickly extract files without needing to open the main application window. This integration provides several extraction options directly in the right-click menu of files.

```mermaid
flowchart TD
    subgraph "Windows Explorer"
        ContextMenu["Right-click Context Menu"]
    end
    
    subgraph "UniExtract2 Integration"
        SimpleMenu["Simple Menu\n(Individual Entries)"]
        CascadingMenu["Cascading Menu\n(Submenu Structure)"]
        ContextMenu --> SimpleMenu
        ContextMenu --> CascadingMenu
    end
    
    subgraph "Context Menu Actions"
        Extract["Extract files"]
        ExtractHere["Extract here"]
        ExtractSub["Extract to subfolder"]
        ExtractLast["Extract to last folder"]
        ScanFile["Scan file"]
        
        SimpleMenu --> Extract
        SimpleMenu --> ExtractHere
        SimpleMenu --> ExtractSub
        SimpleMenu --> ExtractLast
        SimpleMenu --> ScanFile
        
        CascadingMenu --> Extract
        CascadingMenu --> ExtractHere
        CascadingMenu --> ExtractSub
        CascadingMenu --> ExtractLast
        CascadingMenu --> ScanFile
    end
    
    subgraph "UniExtract2 Processing"
        CommandLine["Command-line processing"]
        Extraction["File extraction"]
        
        Extract --> CommandLine
        ExtractHere --> CommandLine
        ExtractSub --> CommandLine
        ExtractLast --> CommandLine
        ScanFile --> CommandLine
        
        CommandLine --> Extraction
    end
```

Sources: [UniExtract.au3:310-318](), [English.ini:281-289]()

## Context Menu Entries

Universal Extractor 2 provides five different context menu options:

| Entry | Description | Command-line Parameter |
|-------|-------------|------------------------|
| Extract files | Default extraction to selected destination | *(none)* |
| Extract here | Extract to the current directory | ` .` |
| Extract to subfolder | Extract to a subdirectory named after the file | `/sub` |
| Extract to last used folder | Extract to the most recently used directory | `/last` |
| Scan file | Scan and display file information without extracting | `/scan` |

Each context menu entry launches Universal Extractor 2 with the corresponding command-line parameter, which determines the extraction behavior.

Sources: [UniExtract.au3:310-318]()

## Menu Display Styles

Universal Extractor 2 offers two ways to display context menu items:

1. **Simple menu style**: Displays all enabled options as individual entries directly in the context menu.
2. **Cascading menu style**: Groups all options under a single "Universal Extractor" submenu to keep the context menu cleaner.

The cascading menu style requires Windows 7 or newer.

```mermaid
flowchart LR
    subgraph "Simple Menu Style"
        S1["Right-click File"] --> S2["Windows Context Menu"]
        S2 --> S3["Extract files with Universal Extractor"]
        S2 --> S4["Extract here with Universal Extractor"]
        S2 --> S5["Extract to subfolder with Universal Extractor"]
        S2 --> S6["Extract to last used folder with Universal Extractor"]
        S2 --> S7["Scan with Universal Extractor"]
    end
    
    subgraph "Cascading Menu Style"
        C1["Right-click File"] --> C2["Windows Context Menu"]
        C2 --> C3["Universal Extractor"]
        C3 --> C4["Extract files"]
        C3 --> C5["Extract here"]
        C3 --> C6["Extract to subfolder"]
        C3 --> C7["Extract to last used folder"]
        C3 --> C8["Scan file"]
    end
```

Sources: [UniExtract.au3:285-288](), [English.ini:287-289]()

## Technical Implementation

### Registry Integration

Context menu entries in Windows are implemented through registry keys. Universal Extractor 2 uses the following registry paths:

```mermaid
graph TD
    subgraph "Registry Structure"
        HKCU["HKEY_CURRENT_USER"]
        HKCR["HKEY_CLASSES_ROOT"]
        
        Software["Software"]
        Classes["Classes"]
        Shell["*\shell"]
        
        HKCU --> Software
        Software --> UniExtract["UniExtract\n(Settings)"]
        
        HKCU --> Classes
        Classes --> Shell
        
        HKCR --> Shell2["*\shell"]
        
        Shell --> Menu1["uniextract_files"]
        Shell --> Menu2["uniextract_here"]
        Shell --> Menu3["uniextract_sub"]
        Shell --> Menu4["uniextract_last"]
        Shell --> Menu5["uniextract_scan"]
        
        Shell2 --> Menu6["uniextract_files\n(all users)"]
        Shell2 --> Menu7["uniextract_here\n(all users)"]
        Shell2 --> Menu8["uniextract_sub\n(all users)"]
        Shell2 --> Menu9["uniextract_last\n(all users)"]
        Shell2 --> Menu10["uniextract_scan\n(all users)"]
    end
```

The configuration uses two different registry paths:
- `HKCU\Software\Classes\*\shell\` - For current user context menu entries
- `HKCR\*\shell\` - For all users context menu entries (requires administrator privileges)

Sources: [UniExtract.au3:299-303]()

### Context Menu Shell Command Structure

Each context menu entry follows this registry structure:

```
HKEY_CURRENT_USER\Software\Classes\*\shell\uniextract_files
    (Default) = "Extract files with Universal Extractor"
    Icon = "C:\Path\to\UniExtract.exe"
    
HKEY_CURRENT_USER\Software\Classes\*\shell\uniextract_files\command
    (Default) = "C:\Path\to\UniExtract.exe" "%1"
```

The registry entries define:
- The menu text displayed in the context menu
- The icon displayed next to the menu item
- The command executed when the menu item is selected

Sources: [UniExtract.au3:310-318]()

## Configuration

Users can configure context menu integration through the preferences dialog or the dedicated Context Menu Entries dialog, accessible from the Edit menu.

### Settings Available

1. **Enable context menu integration**: Activates or deactivates the feature
2. **Context menu style**: Choose between simple or cascading menu style
3. **Context menu entries**: Select which entries to show
4. **Apply for all users**: Apply context menu integration system-wide (requires administrator rights)

```mermaid
sequenceDiagram
    participant User
    participant ContextMenuDialog as "Context Menu Dialog"
    participant Registry as "Windows Registry"
    
    User->>ContextMenuDialog: Open Context Menu Settings
    ContextMenuDialog->>User: Display current settings
    
    User->>ContextMenuDialog: Enable context menu
    User->>ContextMenuDialog: Select menu style
    User->>ContextMenuDialog: Choose entries to display
    User->>ContextMenuDialog: Set user scope (current/all)
    
    User->>ContextMenuDialog: Save settings
    
    alt All Users Selected
        ContextMenuDialog->>User: Request Administrator Privileges
        User->>ContextMenuDialog: Confirm elevation
    end
    
    ContextMenuDialog->>Registry: Write registry entries
    Registry-->>ContextMenuDialog: Confirm success
    ContextMenuDialog->>User: Settings applied
```

Sources: [UniExtract.au3:155](), [UniExtract.au3:277-280](), [English.ini:277-280]()

## Security Considerations

When modifying the registry to add context menu entries for all users, administrator privileges are required. Universal Extractor 2 will prompt for elevation if needed. 

Changing file associations can potentially impact system stability, especially when modifying associations for executable files. Universal Extractor displays a warning message before making such changes.

Sources: [English.ini:281-283]()

## Command-line Implementation

When a context menu option is selected, Universal Extractor 2 is launched with specific command-line parameters that determine its behavior:

```mermaid
flowchart TD
    subgraph "Context Menu Selection"
        CM1["Extract files"]
        CM2["Extract here"]
        CM3["Extract to subfolder"]
        CM4["Extract to last folder"]
        CM5["Scan file"]
    end
    
    subgraph "Command Line"
        CL1["UniExtract.exe \"C:\path\to\file.zip\""]
        CL2["UniExtract.exe \"C:\path\to\file.zip\" ."]
        CL3["UniExtract.exe \"C:\path\to\file.zip\" /sub"]
        CL4["UniExtract.exe \"C:\path\to\file.zip\" /last"]
        CL5["UniExtract.exe \"C:\path\to\file.zip\" /scan"]
    end
    
    subgraph "ParseCommandLine() Function"
        PC["Process parameters\nSet extraction mode\nSet destination"]
    end
    
    CM1 --> CL1
    CM2 --> CL2
    CM3 --> CL3
    CM4 --> CL4
    CM5 --> CL5
    
    CL1 --> PC
    CL2 --> PC
    CL3 --> PC
    CL4 --> PC
    CL5 --> PC
```

The `ParseCommandLine()` function in Universal Extractor 2 processes these parameters and sets appropriate variables to control the extraction behavior.

Sources: [UniExtract.au3:587-695]()

## Troubleshooting

### Common Issues

1. **Context menu entries not appearing**: The registry entries may not have been created correctly. Check if context menu integration is enabled in preferences.

2. **"Access denied" errors**: Adding entries for all users requires administrator rights. Right-click on Universal Extractor and select "Run as administrator" before configuring.

3. **Context menu still present after uninstallation**: The registry entries need to be manually removed. You can do this by running Universal Extractor with the `/uninstall` parameter or using Registry Editor.

### Manual Registry Cleanup

If context menu entries persist after uninstallation, they can be manually removed using Registry Editor:

1. Press Win+R, type `regedit`, and press Enter
2. Navigate to `HKEY_CURRENT_USER\Software\Classes\*\shell\`
3. Look for keys starting with `uniextract_` and delete them

For all-users entries, navigate to `HKEY_CLASSES_ROOT\*\shell\` and perform the same cleanup.

Sources: [UniExtract.au3:620-627]()

## Related Features

The context menu integration works closely with the command-line interface and extraction process. For more information about:

- Command-line parameters and options, see [Command-line Interface](#2.3)
- The extraction process that runs after context menu selection, see [Extraction Process](#2.2)

---

# Page: GUI Scaling

# GUI Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GuiScaler.au3](GuiScaler.au3)
- [def/sgb.ini](def/sgb.ini)
- [def/sim.ini](def/sim.ini)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/changelog.txt](docs/changelog.txt)
- [docs/helper_binaries_info.txt](docs/helper_binaries_info.txt)

</details>



This document explains the GUI Scaling system in Universal Extractor 2, which enables proper display on high DPI screens and correctly handles Windows display scaling settings. The system automatically adjusts the position, size, and font of GUI elements based on the DPI settings of the monitor where the application is displayed.

## Overview

Universal Extractor 2 added support for high DPI screens in version 2.0.0 RC 4, allowing the application to scale correctly on modern displays with higher pixel densities. The GUI scaling system prevents issues such as:

- Text and controls appearing too small on high resolution displays
- GUI elements being cut off when Windows display scaling is enabled
- Inconsistent UI appearance when moving the application between monitors with different DPI settings

The system uses Windows' DPI awareness APIs to detect display settings and adjusts the entire user interface proportionally, including fonts, control positions, and window sizes.

Sources: [docs/changelog.txt:22-22](), [docs/changelog.txt:33-33]()

## Architecture

The GUI scaling system is implemented through a dedicated AutoIt UDF (User Defined Function) library that handles all scaling operations transparently.

### GUI Scaling System Architecture

```mermaid
flowchart TD
    subgraph "GUI Scaling System"
        A["DPI Awareness Setup"] --> B["GUI Message Handler"]
        B --> C["GUI Resizing Engine"]
        C --> D["Control Position Scaler"]
        C --> E["Font Scaling Engine"]
        C --> F["Special Control Handler"]
    end

    G["Windows DPI API"] --> A
    G --> B
    
    B --> H["WM_DPICHANGED Message"]
    
    F --> I["TreeView Handler"]
    F --> J["ListView Handler"]
    
    K["Main GUI System"] --> A
    C --> K
```

Sources: [GuiScaler.au3:1-9](), [GuiScaler.au3:34-48]()

## Key Components

### DPI Awareness Setup

The system begins by setting the process as DPI-aware using the `SetProcessDpiAwarenessContext` API with the `DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2` flag on Windows 8.1 and later. This tells Windows that the application handles DPI scaling itself rather than relying on the system's bitmap scaling.

```mermaid
flowchart LR
    A["Process Startup"] --> B["Check OS Version"]
    B -->|"Win 8.1 or later"| C["Set DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2"]
    B -->|"Earlier Windows"| D["Use AppliedDPI from Registry"]
    C --> E["Register WM_DPICHANGED Handler"]
    D --> E
```

Sources: [GuiScaler.au3:37-38](), [GuiScaler.au3:40-41](), [GuiScaler.au3:438-439](), [GuiScaler.au3:441-456]()

### Data Structures

The system uses two global dictionary objects to track GUI and control information:

1. `$__o_GUIControlInfos`: Stores information about each control in a GUI
   - Control ID
   - Font handle
   - Creation DPI
   - Resizing method
   - Control position
   - New font handle

2. `$__o_GUIInfos`: Stores information about each GUI
   - Original width (at 100% DPI)
   - Original height (at 100% DPI)
   - Current DPI
   - Resizing status flag

Sources: [GuiScaler.au3:19-35]()

### GUI Resizing Process

When a DPI change is detected (typically when moving a window to a monitor with different scaling settings), the system performs the following steps:

1. Captures the new DPI value
2. Locks the GUI to prevent visual artifacts during resize
3. Resets controls to their original sizes
4. Calculates the new scaling factor based on the new DPI
5. Adjusts the position and size of each control
6. Handles special cases for certain control types (TreeView, ListView)
7. Scales and updates fonts for all controls
8. Applies the new size to the entire GUI
9. Restores original control resizing behavior
10. Unlocks the GUI for display

Sources: [GuiScaler.au3:50-57](), [GuiScaler.au3:65-206]()

## Implementation Details

### DPI Change Detection

The system registers a message handler for the Windows `WM_DPICHANGED` message. When this message is received (typically when moving a window between monitors with different DPI settings), the handler extracts the new DPI value and suggested window rectangle, then initiates the resizing process.

```mermaid
sequenceDiagram
    participant Windows
    participant MessageHandler as "WM_DPICHANGED Handler"
    participant Resizer as "GUI Resizer"
    
    Windows->>MessageHandler: WM_DPICHANGED message
    MessageHandler->>MessageHandler: Extract new DPI value
    MessageHandler->>MessageHandler: Extract suggested rectangle
    MessageHandler->>Resizer: Call _GUI_Resize
    Resizer->>Resizer: Scale GUI and controls
    Resizer-->>MessageHandler: Return
    MessageHandler-->>Windows: GUI_RUNDEFMSG
```

Sources: [GuiScaler.au3:50-59]()

### Font Scaling

One of the most important aspects of GUI scaling is font handling. The system:

1. Retrieves the logical font structure for each control
2. Normalizes the font height based on the original DPI
3. Calculates the new height based on the new DPI
4. Creates a new font with the adjusted height
5. Deletes the old font to prevent memory leaks
6. Applies the new font to the control

Special handling is implemented for TreeView and ListView controls, which have their own font scaling behavior.

Sources: [GuiScaler.au3:143-168]()

### Control Type-Specific Handling

Different types of controls require special handling during scaling:

1. **TreeView controls**: Font scaling is handled by Windows automatically
2. **ListView controls**: Column widths need to be explicitly adjusted
3. **Standard controls**: Position, size, and font need adjustment

The system detects control types using the `_WinAPI_GetClassName` function and applies the appropriate scaling logic.

```mermaid
flowchart TD
    A["Control to Scale"] --> B{"Control Type?"}
    B -->|"SysTreeView32"| C["Skip Font Scaling"]
    B -->|"SysListView32"| D["Scale Column Widths"]
    B -->|"Other Controls"| E["Scale Position, Size, and Font"]
    D --> F["Update Control DPI Value"]
    E --> G["Apply New Font"]
```

Sources: [GuiScaler.au3:114-140](), [GuiScaler.au3:268-281]()

### Window Positioning

The `_GUI_Move` function handles window positioning with DPI awareness. It supports:

- Maintaining current position (Default)
- Centering on screen (-1)
- Aligning to the left/top edge of the monitor (-2)
- Aligning to the right/bottom edge of the monitor (-3)

The function calculates the correct position taking into account:
- The DPI scaling factor
- Window borders
- Monitor information

Sources: [GuiScaler.au3:304-400]()

## Usage in Universal Extractor 2

The GUI scaling system is integrated into Universal Extractor 2's main interface and all dialog boxes. When creating a new GUI or dialog, developers need to:

1. Call `_GUI_SetResizing` after creating all controls, passing:
   - GUI handle
   - Original width and height
   - Array of controls with resizing information
   - Creation DPI

2. Use `_GUI_Move` instead of `WinMove` when positioning windows

This ensures all parts of the interface scale correctly regardless of display settings.

## Monitoring Support

The system can properly handle multiple monitors with different DPI settings. When a window is moved from one monitor to another:

1. The `WM_DPICHANGED` message is triggered
2. The new DPI is obtained from the target monitor
3. The window and all its controls are resized accordingly
4. The system ensures the window remains fully visible on the new monitor

This provides a seamless experience when using Universal Extractor 2 in multi-monitor environments with mixed scaling settings.

Sources: [GuiScaler.au3:189-200](), [GuiScaler.au3:402-435]()

## Related Features

The GUI scaling system works alongside other user interface features in Universal Extractor 2:

- **GUI Elements**: For details on the main interface components, see [GUI Elements](#3.1)
- **Context Menu Integration**: For information about the Explorer context menu integration, see [Context Menu Integration](#3.2)

## Conclusion

The GUI scaling system in Universal Extractor 2 ensures the application displays correctly on modern high-resolution displays and respects the user's Windows scaling settings. By automatically adjusting all interface elements, it maintains a consistent user experience across different devices and display configurations.

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [English.ini](English.ini)
- [lang/Bulgarian.ini](lang/Bulgarian.ini)
- [lang/German.ini](lang/German.ini)
- [lang/Greek.ini](lang/Greek.ini)
- [lang/Hungarian.ini](lang/Hungarian.ini)
- [lang/Italian.ini](lang/Italian.ini)
- [lang/Polish.ini](lang/Polish.ini)
- [lang/Portuguese.ini](lang/Portuguese.ini)
- [lang/Spanish.ini](lang/Spanish.ini)
- [lang/Ukrainian.ini](lang/Ukrainian.ini)

</details>



The Localization System in Universal Extractor 2 manages the translation of the user interface and messages into multiple languages. This allows users worldwide to interact with the software in their preferred language.

For information about contributing translations, see [Translation Contribution](#10.1).

## System Architecture

The Localization System acts as a bridge between the Core System and the user interface, providing translated text for all UI elements and messages. It loads language-specific strings from language files stored in the `lang` directory and makes them available to other components.

```mermaid
graph TD
    A["Core System"] --> B["Localization System"]
    B --> C["Language File Loader"]
    B --> D["String Processor"]
    
    C --> E["Language Files"]
    E --> E1["English.ini"]
    E --> E2["German.ini"]
    E --> E3["Other languages"]
    
    D --> F["Variable Replacement"]
    D --> G["Special Character Processing"]
    
    H["GUI System"] --> B
    I["Extraction Engine"] --> B
    J["File Detection System"] --> B
    
    K["User Preferences"] --> L["Language Selection"]
    L --> C
```

Sources: [lang/English.ini:1-85](), [lang/German.ini:1-85]()

## Language File Structure

Language files are stored as INI files in the `lang` directory, with each file named after the corresponding language (e.g., `English.ini`, `German.ini`). These files use UTF-16/UCS-2 Little Endian encoding and follow a consistent structure.

### Header Section

Each language file begins with a header containing:
- Author information
- Translation instructions
- Special symbol explanations
- Updating guidelines

### Main Section

The main section, marked as `[UniExtract]`, contains all translatable strings organized into logical groups:

```mermaid
graph TD
    A["[UniExtract] Section"] --> B["GUI Labels and Buttons"]
    A --> C["Menu Items"]
    A --> D["Preferences Labels"]
    A --> E["Status Messages"]
    A --> F["Common Terms"]
    A --> G["Custom Prompts"]
    A --> H["Help Text"]
    
    B --> B1["OK_BUT = '&OK'"]
    B --> B2["CANCEL_BUT = '&Cancel'"]
    
    C --> C1["MENU_FILE_LABEL = '&File'"]
    C --> C2["MENU_EDIT_LABEL = '&Edit'"]
    
    D --> D1["PREFS_LANG_LABEL = '&Language:'"]
    
    E --> E1["SCANNING_FILE = 'Scanning file with %1'"]
    
    F --> F1["TERM_ARCHIVE = 'Archive'"]
    
    G --> G1["UNPACK_PROMPT = 'This file may be compressed with %1...'"]
    
    H --> H1["HELP_TITLE = '%name: Command-line Usage'"]
```

Sources: [lang/English.ini:83-543](), [lang/German.ini:83-543]()

### Key Naming Conventions

Translation keys follow a structured naming pattern that indicates their purpose:

| Prefix | Purpose | Example |
|--------|---------|---------|
| `MENU_` | Menu items | `MENU_FILE_OPEN_LABEL` |
| `PREFS_` | Preference dialog | `PREFS_LANG_LABEL` |
| `TERM_` | Common terms | `TERM_ARCHIVE` |
| `*_BUT` | Button labels | `OK_BUT` |
| `*_LABEL` | Text labels | `MAIN_FILE_LABEL` |
| `*_TOOLTIP` | Tooltip text | `PREFS_CHECK_UNICODE_TOOLTIP` |

Sources: [lang/English.ini:87-261](), [lang/German.ini:87-261]()

## Special Syntax and Variable Substitution

The localization system supports several special syntax elements and variables:

### 1. Hotkey Indicators

The ampersand character (`&`) precedes the letter that will be used as a keyboard shortcut in menus and buttons:

```
MENU_FILE_LABEL = "&File"     // Alt+F activates this menu
MENU_EDIT_LABEL = "&Edit"     // Alt+E activates this menu
```

### 2. Program Name Variable

The `%name` placeholder is automatically replaced with "Universal Extractor":

```
ABOUT_INFO_LABEL = "developed by %1%nVersion 2.0.0 by Bioruebe <%2>%n%n%3%n%nEnglish language file by Jared Breland/Bioruebe%n%nReleased under the %4"
```

### 3. Formatting Characters

Special escape sequences for formatting:
- `%n` - newline character
- `%t` - tab character

### 4. Dynamic Variables

Numbered variables (`%1`, `%2`, etc.) are placeholders for dynamic content:

```
MENU_HELP_WEB_LABEL = "%1 &Web Site"  // %1 is replaced with "Universal Extractor"
UPDATE_TERM_PROGRAM_FILES = "the %name program files"
```

The order of these variables can be changed to accommodate different language structures.

Sources: [lang/English.ini:59-75](), [lang/German.ini:59-75]()

## Language Selection and Loading

Users can select their preferred language through the Preferences dialog. The setting is stored in the application's configuration and loaded at startup.

```mermaid
sequenceDiagram
    participant User
    participant GUI as "GUI System"
    participant Prefs as "Preferences"
    participant LangSystem as "Localization System"
    participant LangFile as "Language File"
    
    User->>GUI: Open preferences
    GUI->>Prefs: Display preferences dialog
    User->>Prefs: Select language
    Prefs->>LangSystem: Request language change
    LangSystem->>LangFile: Load selected language file
    LangFile-->>LangSystem: Return translated strings
    LangSystem-->>GUI: Update UI with new language
    GUI-->>User: Display UI in selected language
```

Sources: [lang/English.ini:181-201](), [lang/German.ini:181-201]()

## Available Languages

Universal Extractor 2 includes translations for multiple languages:

| Language | File | Author(s) |
|----------|------|-----------|
| English | English.ini | Jared Breland, updated for version 2 by Bioruebe |
| German | German.ini | Arno Krumpholz, Bioruebe |
| Hungarian | Hungarian.ini | Simon László, Hevesi János |
| Polish | Polish.ini | Barnaba, dmocha, Mirosław Żylewicz |
| Greek | Greek.ini | gvp9000 |
| Ukrainian | Ukrainian.ini | Yurii Petrashko |
| Italian | Italian.ini | *Not fully visible in provided excerpts* |

Sources: [lang/English.ini:9-11](), [lang/German.ini:9-11](), [lang/Hungarian.ini:9-11](), [lang/Polish.ini:9-11](), [lang/Greek.ini:9-11](), [lang/Ukrainian.ini:9-11](), [lang/Italian.ini:9-11]()

## Adding New Translations

To create a new language translation:

1. Copy an existing language file (preferably English.ini) to a new file named after the target language
2. Update the author and contact information at the top of the file
3. Translate all strings while preserving special characters and formatting
4. Save the file in Unicode format (UTF-16/UCS-2 Little Endian)
5. Submit the translation to the developers

When updating existing translations, it's recommended to:
1. Use the current development version of Universal Extractor 2
2. Compare with the latest English language file
3. Update any outdated or missing translations

Sources: [lang/English.ini:13-55](), [lang/German.ini:13-55]()

## Considerations for Translators

Several important considerations when creating or updating translations:

### Character Encoding

All language files must be saved in Unicode format (UTF-16/UCS-2 Little Endian) to properly support international characters.

### Hotkey Uniqueness

Each hotkey (denoted by `&`) must be unique within a menu to avoid conflicts. Translators should ensure that each letter is only used once per menu section.

### Variable Order

The order of numbered variables (`%1`, `%2`, etc.) can be changed to accommodate different language structures and word orders, making it easier to create natural-sounding translations.

### Special Characters

When translating strings containing special characters like `%n`, `%t`, `%name`, and `%1`, these must be preserved in the translation to maintain functionality.

Sources: [lang/English.ini:57-75](), [lang/German.ini:57-75]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UniExtract.au3](UniExtract.au3)
- [def/arc.ini](def/arc.ini)
- [def/bsa.ini](def/bsa.ini)
- [def/lit.ini](def/lit.ini)
- [def/pex.ini](def/pex.ini)
- [def/registry.ini](def/registry.ini)
- [def/rpgmvp.ini](def/rpgmvp.ini)
- [def/spoon.ini](def/spoon.ini)
- [def/utage.ini](def/utage.ini)
- [def/uu.ini](def/uu.ini)

</details>



## Purpose and Scope

The Universal Extractor 2 Plugin System is a flexible architecture that enables support for a wide variety of archive and installer formats without modifying the core application code. This page describes how plugins are defined, detected, and executed within the application. For information about developing new plugins, see [Plugin Development](#10.2).

## Overview

The plugin system uses a registry-based approach with configuration files to define how different file formats should be handled. Each plugin specifies the extraction method, command-line parameters, and display information for a particular file format.

```mermaid
graph TD
    A["Main Program"] --> B["File Detection System"]
    A --> C["Extraction Engine"]
    C --> D["Plugin Registry"]
    D --> E["Plugin Definitions"]
    
    B -- "File Type Information" --> C
    D -- "Looks Up" --> E
    E -- "Provides Extraction Method" --> C
    
    E --> F["Individual Plugin Files (.ini)"]
    F --> G["Extraction Parameters"]
    F --> H["Display Settings"]
    F --> I["Command Options"]
```

Sources: [UniExtract.au3:83-87](), [def/registry.ini:1-14]()

## Plugin Registry Structure

The plugin system uses a central registry file (`registry.ini`) located in the `def` directory. This registry maps detected file types to their corresponding plugin definition files.

```mermaid
graph LR
    A["registry.ini"] --> B["File Type Detection Mappings"]
    
    B --> C["TrID Detection"]
    B --> D["Unix File Tool Detection"]
    B --> E["ExeInfo PE Detection"]
    B --> F["File Extension Fallback"]
    
    C --> G["Plugin Definition Files"]
    D --> G
    E --> G
    F --> G
    
    G --> H["uu.ini"]
    G --> I["arc.ini"]
    G --> J["lit.ini"]
    G --> K["...other plugin files"]
```

Sources: [def/registry.ini:6-33]()

The registry contains four main sections:

1. **TrID Detection** - Maps output from the TrID file identification tool to plugin definition files
2. **Unix File Tool Detection** - Maps output from the Unix file identification tool to plugin definition files
3. **ExeInfo PE Detection** - Maps output from the ExeInfo PE tool to plugin definition files
4. **File Extension Fallback** - Maps file extensions to plugin definition files when other detection methods fail

Example from the registry:

```ini
[Trid]
adf=Amiga Disk image File
arc=ARC Compressed archive
sit=Stuffit

[File]
arc=ARC archive data
lit=Microsoft Reader eBook Data

[Extensions]
arc=arc
sit=sit
ttarch=ttarch
```

Sources: [def/registry.ini:34-100]()

## Plugin Definition Files

Each plugin is defined in its own .ini file in the `def` directory. These files contain the necessary information for extracting content from the associated file type.

### Structure of Plugin Definition Files

All plugin definition files have a `[Plugin]` section containing various parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| display | Display name of the plugin | `UUencode %TERM_ENCODED%` |
| useCmd | Whether to use command line (1) or not (0) | `1` |
| executable | The executable to use for extraction | `uudeview.exe` |
| parameters | Command line parameters | `%file% %outdir%` |
| hide | Whether to hide the extraction process | `1` |
| log | Whether to log the extraction process | `1` |
| patternSearch | Whether to use pattern searching | `0` |
| initialShow | Whether to initially show the extraction process | `0` |

Sources: [def/uu.ini:1-9](), [def/arc.ini:1-9](), [def/utage.ini:1-9]()

### Example Plugin Definition

Here's an example of a plugin definition file for the UUencode format (`uu.ini`):

```ini
[Plugin]
display=UUencode %TERM_ENCODED%
useCmd=1
executable=uudeview.exe
parameters=-p %outdir% -i %file%
hide=1
patternSearch=0
initialShow=0
workingdir=%filedir%
```

Sources: [def/uu.ini:1-9]()

## Plugin Detection and Execution Flow

The Universal Extractor 2 uses a sophisticated multi-stage detection process to identify file types and select the appropriate plugin for extraction.

```mermaid
sequenceDiagram
    participant User
    participant Core as "Core System"
    participant Detection as "File Detection System"
    participant TrID as "TrID Detection"
    participant ExeInfo as "ExeInfo PE Detection"
    participant FileExt as "Extension Detection"
    participant Registry as "Plugin Registry"
    participant Plugin as "Plugin Definition"
    participant Extraction as "Extraction Engine"
    
    User->>Core: Select file for extraction
    Core->>Detection: Identify file type
    
    Detection->>TrID: Scan file
    TrID-->>Registry: Look up detected type
    
    alt If executable
        Detection->>ExeInfo: Scan executable
        ExeInfo-->>Registry: Look up detected type
    end
    
    alt If detection fails
        Detection->>FileExt: Check file extension
        FileExt-->>Registry: Look up extension
    end
    
    Registry->>Plugin: Load plugin definition
    Plugin-->>Extraction: Provide extraction parameters
    Extraction->>User: Extract file contents
```

Sources: [UniExtract.au3:375-463](), [UniExtract.au3:901-1010]()

## Key Components

### 1. Registry File

The `registry.ini` file serves as the central mapping system that connects detection outputs to plugin definition files.

### 2. Plugin Definition Files

Individual `.ini` files in the `def` directory that define how to extract specific file types.

### 3. Detection Methods

Several methods are used to identify file types:

1. **TrID** - Identifies file types based on binary signatures
2. **ExeInfo PE** - Identifies executable file types
3. **PEiD** - Additional analysis for executables
4. **File Extension** - Fallback method when other detection methods fail

Sources: [UniExtract.au3:425-463]()

### 4. Extraction Parameters

Each plugin definition includes parameters that tell Universal Extractor how to extract the contents:

- Which executable to use
- What command-line arguments to pass
- How to display information to the user
- Whether to log the extraction process

## Adding New Plugins

To add support for a new file format:

1. Create a new plugin definition file (e.g., `newformat.ini`) in the `def` directory
2. Define the extraction parameters in the plugin file
3. Add mappings in `registry.ini` to connect detection outputs to your plugin

For a detailed guide on developing new plugins, see the [Plugin Development](#10.2) page.

## System Integration 

The Plugin System integrates with the core Universal Extractor 2 architecture as shown below:

```mermaid
graph TD
    A["User Interface"] --> B["Core System"]
    B --> C["File Detection System"]
    B --> D["Extraction Engine"]
    
    C --> E["TrID"]
    C --> F["ExeInfo PE"]
    C --> G["PEiD"]
    C --> H["File Extension"]
    
    D --> I["Plugin System"]
    I --> J["Plugin Registry (registry.ini)"]
    J --> K["Plugin Definitions (*.ini)"]
    
    D --> L["Helper Binaries"]
    I --> L
    
    K --> M["External Extractors"]
    L --> M
```

Sources: [UniExtract.au3:375-463]()

## Special Variables in Plugin Parameters

Plugins can use special placeholders in their parameters that will be replaced at runtime:

| Variable | Description |
|----------|-------------|
| %file% | Path to the input file |
| %outdir% | Path to the output directory |
| %filedir% | Directory containing the input file |
| %TERM_XXX% | Localized terms from the language files |

Sources: [def/uu.ini:5](), [def/utage.ini:5](), [def/lit.ini:5]()

## Troubleshooting Plugin Issues

If a plugin fails to extract a file:

1. Check if the required external tool is installed and accessible
2. Verify that the plugin definition contains correct parameters
3. Ensure the file type is correctly mapped in the registry
4. Check the log file for any error messages from the extraction process

For more detailed troubleshooting information, see the [Troubleshooting](#11) page.

---

# Page: Helper Binaries

# Helper Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GuiScaler.au3](GuiScaler.au3)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [def/sgb.ini](def/sgb.ini)
- [def/sim.ini](def/sim.ini)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/changelog.txt](docs/changelog.txt)
- [docs/helper_binaries_info.txt](docs/helper_binaries_info.txt)

</details>



This page documents the external tools (helper binaries) that Universal Extractor 2 uses to extract files from various archive formats, installers, and other file types. These binaries form a critical component of the extraction engine, enabling support for hundreds of different file formats without having to implement extraction algorithms from scratch.

For information about the plugin system that defines how helper binaries are integrated, see [Plugin System](#5).

## What Are Helper Binaries?

Helper binaries are standalone executable programs, libraries, and plugins developed by third parties that Universal Extractor 2 leverages to handle the extraction of specific file formats. Rather than reimplementing extraction algorithms for hundreds of formats, Universal Extractor 2 acts as an orchestration layer that:

1. Identifies the file type
2. Selects the appropriate helper binary
3. Executes the helper with correct parameters
4. Manages the extraction process
5. Processes the output

This approach allows Universal Extractor 2 to support over 500 file formats while maintaining a manageable codebase.

Sources: [README.md:5-9](), [docs/helper_binaries_info.txt:3-185]()

### Architecture Overview

The following diagram illustrates how Helper Binaries fit into the overall architecture of Universal Extractor 2:

```mermaid
graph TD
    subgraph "Core System"
        CoreSystem["UniExtract.au3"]
    end
    
    subgraph "Extraction Engine"
        ExtractionEngine["Extraction Engine"]
        PluginSystem["Plugin System"]
        HelperBinaries["Helper Binaries"]
    end
    
    subgraph "File Detection"
        FileDetection["File Detection System"]
        TrID["TrID"]
        ExeinfoPE["Exeinfo PE"]
        PEiD["PEiD"]
        ExtensionBasedDetection["Extension-based Detection"]
    end

    CoreSystem --> FileDetection
    CoreSystem --> ExtractionEngine
    ExtractionEngine --> HelperBinaries
    ExtractionEngine --> PluginSystem
    FileDetection --> TrID
    FileDetection --> ExeinfoPE
    FileDetection --> PEiD
    FileDetection --> ExtensionBasedDetection
    
    PluginSystem --> PluginDefinitions["Plugin Definitions (*.ini)"]
```

Sources: [README.md:11-23]()

## Helper Binary Categories

Universal Extractor 2 uses over 50 different helper binaries, which can be categorized based on the types of files they process:

| Category | Description | Key Examples |
|----------|-------------|-------------|
| Archive Extractors | Extract common and uncommon archive formats | 7-Zip, UnRAR, unar, zpaq |
| Installer Extractors | Extract application installers | innounp, lessmsi, innoextract, dark |
| Disk Image Extractors | Extract and convert disk images | chdman, unadf, daa2iso, uif2iso |
| Multimedia Extractors | Extract audio/video content | FFmpeg, swfextract |
| Game Archive Extractors | Extract game-specific archives | GARbro, ttarchext, unrpa, sgbdec |
| File Analysis Tools | Identify file types | TrID, Exeinfo PE, PEiD, file.exe |
| Text-Based File Processors | Process documents and text formats | pdftotext, msgunfmt, helpdeco |

Sources: [docs/helper_binaries_info.txt:8-160](), [docs/FORMATS.md:3-166]()

### Extraction Process Flow

This diagram illustrates how a file is processed through the extraction system, showing the role of helper binaries:

```mermaid
sequenceDiagram
    participant User
    participant Core as "Core System"
    participant Detection as "File Detection"
    participant Engine as "Extraction Engine"
    participant Plugin as "Plugin System"
    participant Helpers as "Helper Binaries"
    
    User->>Core: Select file to extract
    Core->>Detection: Identify file type
    Detection-->>Core: Return identified file type
    Core->>Engine: Request extraction
    
    alt Using Plugin
        Engine->>Plugin: Load plugin definition
        Plugin->>Helpers: Execute appropriate helper binary
    else Direct Execution
        Engine->>Helpers: Execute appropriate helper binary directly
    end
    
    Helpers-->>Engine: Perform extraction
    Engine-->>Core: Return extraction status
    Core-->>User: Display extraction result
```

Sources: [README.md:11-23](), [docs/helper_binaries_info.txt:173-185]()

## Core Helper Binaries

The following are the most frequently used helper binaries in Universal Extractor 2:

### 7-Zip

7-Zip is one of the most important helper binaries in Universal Extractor 2, providing support for numerous archive formats including its native .7z format, as well as ZIP, TAR, GZIP, BZIP2, and many more. It's also used as a fallback for extracting files that other specialized extractors fail to handle.

**Files:**
- x86\7z.exe, x64\7z.exe - Command line executables
- x86\7z.dll, x64\7z.dll - Dynamic libraries
- Various format plugins in x86\Formats and x64\Formats directories

**License:** GNU LGPL with unRAR restriction

Sources: [docs/helper_binaries_info.txt:10-14](), [docs/helper_binaries_info.txt:133-151]()

### UnRAR

UnRAR is used specifically for RAR archives, providing better support for this format than general archive handlers like 7-Zip.

**Files:** UnRAR.exe
**License:** Freeware (with specific distribution restrictions)

Sources: [docs/helper_binaries_info.txt:106]()

### innounp

The Inno Setup Unpacker is used to extract files from installers created with Inno Setup, a popular installer for Windows applications.

**Files:** innounp.exe
**License:** GNU GPL v2

Sources: [docs/helper_binaries_info.txt:49]()

### FFmpeg

FFmpeg is used for extracting audio and video tracks from various multimedia files, as well as converting between formats.

**Files:** x86\ffmpeg.exe, x64\ffmpeg.exe
**License:** LGPL/GPL v2+

Sources: [docs/helper_binaries_info.txt:38-39](), [docs/FORMATS.md:105-113]()

### GARbro

GARbro is a comprehensive tool for extracting game archives, supporting hundreds of game-specific formats.

**Files:** \GARbro directory (containing multiple files)
**License:** MIT

Sources: [docs/helper_binaries_info.txt:42](), [docs/FORMATS.md:114-136]()

## Plugin-Based Helper Binaries

Some helper binaries are integrated through the plugin system, which allows for more flexible configuration and easier addition of new extractors. Plugin definitions are stored in .ini files in the `def` directory.

### Plugin Definition Structure

```mermaid
graph TD
    subgraph "Plugin System"
        PluginDefinition["Plugin Definition (.ini file)"]
        DefRegistry["def/registry.ini"]
    end
    
    subgraph "Plugin Definition Components"
        DisplayName["display: Human-readable name"]
        Executable["executable: Binary filename"]
        Parameters["parameters: Command line params"]
        LogSetting["log: Enable/disable logging"]
        HideSetting["hide: Hide console window"]
        PatternSearch["patternSearch: Monitor progress"]
    end
    
    PluginDefinition --> DisplayName
    PluginDefinition --> Executable
    PluginDefinition --> Parameters
    PluginDefinition --> LogSetting
    PluginDefinition --> HideSetting
    PluginDefinition --> PatternSearch
    DefRegistry --> PluginDefinition
```

Example plugin definition for Smile Game Builder archives:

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

## Helper Binary Management

### Directory Structure

Helper binaries are organized in the following directory structure:

```
UniExtract2/
├── bin/           # Main binary directory
│   ├── x86/       # 32-bit executables
│   │   └── Formats/   # 7-Zip plugins (32-bit)
│   ├── x64/       # 64-bit executables
│   │   └── Formats/   # 7-Zip plugins (64-bit)
│   └── [tool-specific directories]
├── def/           # Plugin definitions
└── docs/          # Documentation including licenses
```

Universal Extractor 2 selects the appropriate version (32-bit or 64-bit) of helper binaries based on the operating system architecture.

Sources: [docs/helper_binaries_info.txt:7-165]()

### Updates

Helper binaries are updated through Universal Extractor 2's built-in updater system. Updates to individual helper binaries can be delivered independently of the main application.

From the RC 1 changelog: "Changed updater: each file is now updated on its own instead of using update packages, this way extractors can be updated much easier and faster"

Sources: [docs/changelog.txt:305-307]()

## Success Evaluation and Progress Monitoring

Universal Extractor 2 uses several methods to evaluate whether extractions are successful and to monitor progress:

| Feature | Description | Supported By |
|---------|-------------|-------------|
| Success Evaluation | Checks console output for success messages | QuickBMS, ARJ32, others |
| File Listing | Shows individual files as they're extracted | innounp, others |
| Percentage Indicator | Shows extraction progress as percentage | 7-Zip plugins, uif2iso, others |

These features are indicated in the helper_binaries_info.txt file with `x` (supported), `o` (partially supported), or `-` (not supported).

Sources: [docs/helper_binaries_info.txt:173-185]()

## Licensing Considerations

Helper binaries come with various licenses, including:

| License Type | Examples | Commercial Use |
|--------------|----------|---------------|
| GNU GPL v2/v3 | QuickBMS, innounp | Allowed with restrictions |
| GNU LGPL | 7-Zip | Allowed with fewer restrictions |
| MIT | GARbro, lessmsi | Allowed |
| BSD | cicdec, sgbdec | Allowed |
| Freeware | Exeinfo PE, PEiD | Check individual licenses |
| Other | Various | Check individual licenses |

**Important Note:** Some helper binaries do not allow commercial use. If you intend to use Universal Extractor 2 for commercial purposes, review the licenses in the `/docs` directory and the helper binary info file.

Sources: [README.md:126-130](), [docs/helper_binaries_info.txt:165-167]()

## Complete Helper Binary List

For a comprehensive list of all helper binaries included in Universal Extractor 2, including detailed information about versions, licenses, and features, refer to the file `docs/helper_binaries_info.txt` in the Universal Extractor 2 installation directory.

The file is regularly updated with each new release to reflect the current set of helper binaries.

Sources: [docs/helper_binaries_info.txt:1-187]()

---

# Page: Update System

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [UniExtractUpdater.au3](UniExtractUpdater.au3)
- [UniExtractUpdater_Elevated.au3](UniExtractUpdater_Elevated.au3)
- [support/Deprecated/CreateUpdatePackage.au3](support/Deprecated/CreateUpdatePackage.au3)
- [support/Deprecated/Language_NameUpdate.au3](support/Deprecated/Language_NameUpdate.au3)
- [support/Deprecated/Language_SUpdate.au3](support/Deprecated/Language_SUpdate.au3)
- [support/Icons/Bioruebe.png](support/Icons/Bioruebe.png)

</details>



The Update System in Universal Extractor 2 is responsible for checking for, downloading, and installing updates to the main program and its helper binaries. It provides both automated update checks and manual update capabilities, with support for both stable and beta update channels.

## Overview

The Update System consists of two main components:
1. The update check functionality within the main Universal Extractor program
2. A dedicated updater application (`UniExtractUpdater.exe`) that handles the actual download and installation process

```mermaid
flowchart TD
    subgraph "Main Application"
        A["Update Check Function"]
    end
    
    subgraph "Update System"
        B["UniExtractUpdater.exe"]
        C["UniExtractUpdater_NoAdmin.exe"]
        D["Update Server"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
```

Sources: [UniExtractUpdater.au3:1-51](), [UniExtractUpdater_Elevated.au3:1-20]()

## Update Types

Universal Extractor 2's update system supports multiple types of updates:

1. **Main Program Updates**: Updates to the core executable (`UniExtract.exe`)
2. **Helper Binary Updates**: Updates to the various helper programs that Universal Extractor uses for extraction
3. **FFmpeg Updates**: Specific updates for the FFmpeg tool, which is used for multimedia file extraction

```mermaid
flowchart TD
    A["Update System"] --> B["Main Program Updates"]
    A --> C["Helper Binary Updates"]
    A --> D["FFmpeg Updates"]
    A --> E["Plugin Installation"]
    
    B --> F["UniExtract.exe"]
    C --> G["Various Helper Tools"]
    D --> H["FFmpeg.exe"]
    E --> I["Plugin Files"]
```

Sources: [UniExtractUpdater.au3:42-51]()

## Update Process

The update process follows a specific workflow to ensure safe and reliable updates:

```mermaid
sequenceDiagram
    participant User
    participant Main as "UniExtract.exe"
    participant Updater as "UniExtractUpdater.exe"
    participant Server as "Update Server"
    
    User->>Main: Check for updates
    Main->>Server: Request version information
    Server-->>Main: Provide available version
    
    alt New version available
        Main->>User: Notify of available update
        User->>Main: Confirm update
        Main->>Updater: Launch with appropriate flags
        Updater->>Main: Close main application
        Updater->>Server: Download update
        Server-->>Updater: Provide update files
        Updater->>Updater: Create backup of existing files
        Updater->>Updater: Install update
        Updater->>Main: Restart with "/afterupdate" flag
        Main->>User: Show update completed message
    end
```

Sources: [UniExtractUpdater.au3:53-61](), [UniExtractUpdater.au3:85-129]()

## Update Channels

Universal Extractor 2 provides two update channels:

1. **Stable Channel**: Contains officially released versions that have been thoroughly tested
2. **Beta Channel (Nightly Builds)**: Contains development versions with new features and fixes, but potentially less stable

Users can opt-in to the beta channel through the application preferences dialog.

```mermaid
flowchart TD
    A["Update System"] --> B["Stable Channel"]
    A --> C["Beta Channel"]
    
    B --> D["https://update.bioruebe.com/uniextract/data/"]
    C --> E["https://update.bioruebe.com/uniextract/nightly/"]
    
    F["User Preference"] --> |"Controls"| G["Channel Selection"]
    G --> A
```

Sources: [UniExtractUpdater.au3:27-28](), [README.md:91-94]()

## Implementation Details

### Update Checker

The update check functionality is integrated into the main Universal Extractor application. It can be triggered:
- Automatically when the application starts (configurable)
- Manually through the "Check for Updates" option in the Help menu

### Update Downloader

The actual download and installation of updates is handled by the `UniExtractUpdater.exe` application, which operates in two modes:

1. **Regular Mode** (`UniExtractUpdater_NoAdmin.exe`): Used for most updates
2. **Elevated Mode** (`UniExtractUpdater.exe`): Used when administrative privileges are needed (for updating system-protected files)

The updater performs the following key functions:

1. **Download files** with progress indication
2. **Create backups** of files being replaced
3. **Install updates** to appropriate locations
4. **Restart the application** after updating

### Command-Line Parameters

The updater responds to several command-line parameters that control its behavior:

| Parameter | Function |
|-----------|----------|
| `/main` | Updates the main executable |
| `/helper` | Updates helper binaries |
| `/ffmpeg` | Updates FFmpeg specifically |
| `/pluginst` | Installs plugins |
| `/nightly` | Uses the beta channel for updates |

Sources: [UniExtractUpdater.au3:38-51](), [UniExtractUpdater.au3:53-61](), [UniExtractUpdater.au3:62-83]()

## Download Mechanism

The update system uses a custom download function that provides visual feedback to the user:

```mermaid
flowchart TD
    A["_Download() Function"] --> B["Create Progress GUI"]
    B --> C["Get File Size"]
    C --> D["Create Backup if Required"]
    D --> E["Download File"]
    E --> F["Update Progress Bar"]
    F --> G["File Downloaded?"]
    G --> |"Yes"| H["Close GUI"]
    G --> |"No"| F
    H --> I["Verify Download"]
    I --> |"Success"| J["Remove Backup"]
    I --> |"Failure"| K["Restore Backup"]
    K --> L["Show Error Message"]
    J --> M["Return File Path"]
```

Sources: [UniExtractUpdater.au3:85-129](), [UniExtractUpdater.au3:131-133]()

## FFmpeg Update Process

FFmpeg updates follow a specific process due to the structure of FFmpeg releases:

```mermaid
flowchart TD
    A["_GetFFMPEG() Function"] --> B["Get FFmpeg URL"]
    B --> C["Download FFmpeg Package"]
    C --> D["Extract FFmpeg.exe"]
    D --> E["Move to Correct Directory"]
    E --> F["Download License Information"]
    F --> G["Restart Main Application"]
```

Sources: [UniExtractUpdater.au3:62-83]()

## Update Security

The Update System ensures security in several ways:

1. **File Backup**: Creates backups of files before replacing them
2. **Download Verification**: Verifies downloaded files before installation
3. **Elevated Mode**: Uses a dedicated elevated-privileges version for protected locations
4. **Official Sources**: Downloads updates only from official sources

## Best Practices

1. **Always use the built-in updater**  
   Do not manually replace files in the Universal Extractor program directory, as this can break the application.

2. **Check update logs**  
   After updating, review any logs to ensure the update completed successfully.

3. **Backup important settings**  
   Before updating, consider backing up custom settings if you've made significant customizations.

Sources: [README.md:48-55]()

## Troubleshooting

If you encounter issues with the update system:

1. **Update fails to download**  
   Ensure your internet connection is working and that firewall settings are not blocking the updater.

2. **Update fails to install**  
   Try running Universal Extractor as an administrator, as some installations may require elevated privileges.

3. **Application fails after update**  
   If the application fails to start after an update, try running the updater manually to repair the installation.

Sources: [UniExtractUpdater.au3:132-133]()

## Related Systems

For information about the Helper Binaries that may be updated through this system, see the [Helper Binaries](#6) page.

---

# Page: Supported File Formats

# Supported File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GuiScaler.au3](GuiScaler.au3)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [def/sgb.ini](def/sgb.ini)
- [def/sim.ini](def/sim.ini)
- [docs/FORMATS.md](docs/FORMATS.md)
- [docs/changelog.txt](docs/changelog.txt)
- [docs/helper_binaries_info.txt](docs/helper_binaries_info.txt)

</details>



This document provides a comprehensive overview of the file formats supported by Universal Extractor 2. It details the categories of supported formats, how file types are detected, and the extraction mechanisms used for each format type.

Universal Extractor 2 supports over 500 different file formats, ranging from common archives to specialized game formats and proprietary installers. This broad support is enabled through a combination of built-in extraction capabilities, external helper applications, and a plugin system.

For information about the underlying extraction process, see [Extraction Process](#2.2).

## File Format Categories

Universal Extractor 2 organizes supported file formats into several major categories:

| Category | Description | Examples |
|----------|-------------|----------|
| Compressed Archives | General-purpose file compression formats | 7z, ZIP, RAR, TAR |
| Installers | Software installation packages | Inno Setup, NSIS, MSI |
| Disk Images | Virtual disk and optical media images | ISO, BIN, NRG, DMG |
| Multimedia | Audio, video, and image formats | MP3, MP4, GIF |
| Game Archives | Game-specific resource packages | Unity, Unreal Engine, RPG Maker |
| Text-based Files | Document and data formats | PDF, CHM, Databases |
| Other | Miscellaneous formats | Thumbnail caches, executable packers |

Sources: [docs/FORMATS.md:1-167](), [README.md:1-13]()

## File Format Detection System

Universal Extractor employs multiple methods to identify file types before extraction:

```mermaid
flowchart TD
    F["Input File"] --> E["File Extension Analysis"]
    F --> T["TrID Detection"]
    F --> P["Exeinfo PE/PEiD Analysis"]
    F --> C["Content Pattern Matching"]
    
    E --> D["Format Determination"]
    T --> D
    P --> D
    C --> D
    
    D --> EX["Select Extraction Method"]
```

Sources: [docs/helper_binaries_info.txt:95-96]()

### Detection Methods

1. **File Extension Analysis**: Identifies files based on their extension (.zip, .rar, etc.)
2. **TrID Detection**: Uses TrID signatures to identify file types regardless of extension
3. **Exeinfo PE/PEiD**: Specialized analysis for executable files to detect installers and self-extracting archives
4. **Content Pattern Matching**: Examines file contents to identify formats when other methods fail

Sources: [docs/helper_binaries_info.txt:36-39](), [docs/helper_binaries_info.txt:67-68](), [docs/helper_binaries_info.txt:95-96]()

## Extraction Mechanisms

Universal Extractor uses three primary mechanisms to extract files:

```mermaid
flowchart TD
    F["File Format"] --> I["Internal Extractors"]
    F --> H["Helper Binaries"]
    F --> P["Plugin System"]
    
    H --> H1["7-Zip"]
    H --> H2["UnRAR"]
    H --> H3["FFmpeg"]
    H --> H4["GARbro"]
    H --> H5["...Other Helpers"]
    
    P --> PD["Plugin Definitions"]
    PD --> INI["def/*.ini Files"]
```

Sources: [docs/helper_binaries_info.txt:6-186](), [def/sgb.ini:1-10](), [def/sim.ini:1-10]()

### 1. Internal Extractors

Some formats are handled by built-in extraction capabilities directly within Universal Extractor.

### 2. Helper Binaries

Most formats are extracted using specialized external tools integrated into Universal Extractor:

| Helper Binary | Used For | License | Author |
|---------------|----------|---------|--------|
| 7-Zip | Various archives and formats | LGPL + unRAR restriction | Igor Pavlov |
| UnRAR | RAR archives | Freeware | Eugene and Alexander Roshal |
| innounp/innoextract | Inno Setup installers | GPL | Various |
| FFmpeg | Multimedia files | LGPL/GPL | FFmpeg project |
| GARbro | Game archives | MIT | mørkt |
| lessmsi | MSI installers | MIT | Scott Willeke |
| QuickBMS | Various game archives | GPL | Luigi Auriemma |

Sources: [docs/helper_binaries_info.txt:10-130]()

### 3. Plugin System

Some formats use a plugin system with definitions in .ini files:

```
[Plugin]
display=Smart Install Maker %TERM_INSTALLER%
useCmd=1
executable=simdec.exe
parameters=%file% %outdir%
hide=1
log=1
patternSearch=1
initialShow=0
requireNetFramework=4
```

Sources: [def/sim.ini:1-10](), [def/sgb.ini:1-10]()

## Detailed Format Support

### Compressed Archives

| Archive Type | Extensions | Extract Method | Added In |
|--------------|------------|----------------|----------|
| 7-zip | .7z, .exe, .001 | 7-Zip | Original |
| ACE | .ace, .exe | ACE | Original |
| ALZip | .alz | unalz | 2.0 |
| ARJ | .arj, .exe | ARJ | Original |
| Asar | .asar | Asar7z | RC 4 |
| BCM | .bcm | BCM | RC 2 |
| bzip2 | .bz2, .tbz2, .tar.bz2 | 7-Zip | Original |
| gzip | .gz, .tgz, .tar.gz | 7-Zip | Original |
| RAR | .rar, .exe, .001, .r00 | UnRAR | Original |
| ZIP | .zip, .jar, .xpi, .wz, .exe | 7-Zip/UnZip | Original |
| TAR | .tar and variants | 7-Zip | Original |
| XZ | .xz, .txz, .tar.xz | 7-Zip | 1.6.1 |
| LZMA | .lzma | 7-Zip | 1.6 |
| FreeArc | .arc | FreeArc | Beta 1 |
| ZPAQ | .zpaq | ZPAQ | Beta 3 |
| LBR | .lbr, .lzr, .lqr | lbrate | RC 4 |
| LZIP | .lz | lzip | RC 4 |
| Split files | .001, .002,... | 7-Zip | RC 4 |

Sources: [docs/FORMATS.md:7-41](), [docs/changelog.txt:9]()

### Installers

| Installer Type | Extensions | Extract Method | Added In |
|----------------|------------|----------------|----------|
| Inno Setup | .exe | innounp/innoextract | Original |
| NSIS | .exe | 7-Zip | Original |
| InstallShield | .exe, .cab | unshield | Original |
| Windows Installer | .msi, .msm, .msp, .msu | lessmsi | Original/.msu in RC 4 |
| WiX | .exe | dark | RC 1 |
| Wise | .exe | E_WISE | Original |
| Smart Install Maker | .exe | simdec | RC 4 |
| Actual Installer | .exe | Internal | RC 1 |
| Advanced Installer | .exe | Internal | Beta 2 |
| Bitrock Install Builder | .exe | Plugin | RC 4 |
| Clickteam Install Creator | .exe | cicdec | RC 3 |
| InstallAware | .exe | Internal | Beta 4 |
| InstallForge | .exe | Internal | RC 4 |
| MSCF | .exe | Internal | RC 3 |
| Spoon Installer | .exe | spoondec | RC 1 |

Sources: [docs/FORMATS.md:43-75](), [docs/changelog.txt:2-11]()

### Disk Images

| Image Type | Extensions | Extract Method | Added In |
|------------|------------|----------------|----------|
| ISO 9660 | .iso | 7-Zip | Original |
| BIN/CUE | .bin, .cue | 7-Zip | Original |
| Nero | .nrg | 7-Zip | 1.6 |
| DMG | .dmg | 7-Zip | Beta 4 |
| VHD | .vhd | ExFat7z | RC 1 |
| VMDK | .vmdk | 7-Zip | RC 1 |
| WIM | .wim | 7-Zip | 1.6 |
| CloneCD | .ccd, .gdi | Iso7z | RC 4 |
| Compressed ISO | .cso | Iso7z | RC 4 |
| CHD | .chd | chdman | RC 4 |
| ECM | .ecm | Internal | RC 1 |
| Amiga disk format | .adf | unADF | RC 3 |
| PowerISO | .daa | daa2iso | RC 1 |
| DiscJuggler | .cdi | cdirip | 1.6 |

Sources: [docs/FORMATS.md:77-101](), [docs/changelog.txt:14-20]()

### Multimedia Files

| File Type | Extensions | Extract Method | Notes |
|-----------|------------|----------------|-------|
| Video files | .mp4, .mkv, .avi, etc. | FFmpeg | Extracts audio/video tracks |
| Audio files | .mp3, .ogg, .flac, etc. | FFmpeg | Converts to WAV |
| Flash files | .swf, .exe | swfextract | Extracts resources |
| FMOD Sample Bank | .fsb | fsbext | Full support |
| Animated images | .gif, .png | FFmpeg | Extracts frames |
| sfArk soundfonts | .sfark | sfarkxtc | Beta 3 |
| Smacker video | .smk | FFmpeg | RC 1 |

Sources: [docs/FORMATS.md:103-113](), [docs/changelog.txt:12-14]()

### Game Archives

| Game Archive Type | Extensions | Extract Method | Added In |
|-------------------|------------|----------------|----------|
| Bethesda Archives | .bsa, .ba2 | BSA Browser | RC 2 |
| Unity | .assets, .unity3d, .unitypackage | GARbro | RC 1/RC 4 (.unitypackage) |
| Unreal Engine | .pak | GARbro/TotalObserver | RC 1 |
| RPG Maker | .rgssad, .rgss2a, .rpgmvp, etc. | RGSS Decryptor | Beta 1/RC 1 (.rpgmvp) |
| Ren'Py | .rpa | unrpa | Beta 1/RC 4 (newer versions) |
| Telltale | .ttarch | ttarchext | Beta 1 |
| Godot Engine | .pck | godotdec | RC 3 |
| Smile Game Builder | .sgbpack | sgbdec | RC 4 |
| Visionaire Engine | .vis, .vc001 | QuickBMS | RC 1 |
| Wolf RPG Editor | .wolf | WolfDec | RC 2 |
| NScripter | .nsa, .ns2 | ns2dec/GARbro | RC 1 |
| UTAGE | .utage | utagedec | RC 1 |

Sources: [docs/FORMATS.md:115-136](), [docs/changelog.txt:4-8]()

### Text-based Files

| File Type | Extensions | Extract Method | Added In |
|-----------|------------|----------------|----------|
| Microsoft CHM | .chm | 7-Zip | Original |
| Microsoft HLP | .hlp | helpdeco | Original |
| PDF | .pdf | Xpdf tools | RC 3 |
| SQLite database | .sqlite, .db | sqlite3 | Beta 2 |
| MIME HTML | .mht | 7-Zip | Original |
| E-Mail message | .eml | eDecoder | RC 4 |
| GNU Gettext | .mo | msgunfmt | RC 2 |
| Qt Message | .qm | lconvert | RC 2 |
| Encoded files | .b64, .uu, etc. | eDecoder | RC 4 |
| Php archive | .phar | Phar7z | RC 4 |

Sources: [docs/FORMATS.md:139-156](), [docs/changelog.txt:12-13]()

### Other Formats

| File Type | Extensions | Extract Method | Added In |
|-----------|------------|----------------|----------|
| Enigma Virtual Box | .exe | EnigmaVB | Beta 4 |
| MoleBox | .exe | Internal | RC 1 |
| Windows thumbnail cache | Thumbs.db | Thumbs7z | RC 4 |
| Android boot image | .img | bootimg | Beta 3 |

Sources: [docs/FORMATS.md:158-165]()

## Extraction Process

The following diagram illustrates the typical workflow when extracting files with Universal Extractor 2:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant FD as "File Detection"
    participant EE as "Extraction Engine"
    participant HB as "Helper Binary"
    participant PS as "Plugin System"
    
    User->>UI: Select file for extraction
    UI->>FD: Identify file type
    FD-->>UI: Return file type
    
    alt Scan mode only
        UI-->>User: Display file type information
    else Extract mode
        UI->>EE: Request extraction
        
        alt Internal extractor
            EE->>EE: Use built-in extraction
        else Helper binary
            EE->>HB: Call appropriate helper
            HB-->>EE: Return extraction result
        else Plugin
            EE->>PS: Call plugin extractor
            PS-->>EE: Return extraction result
        end
        
        EE-->>UI: Return extraction status
        UI-->>User: Show extraction result
    end
```

Sources: [docs/helper_binaries_info.txt:10-165](), [docs/changelog.txt:1-96]()

## Recent Additions

Universal Extractor 2 continues to add support for new file formats. The most recent version (RC 4) added support for:

- Smart Install Maker installers
- Additional Inno Setup installers
- MSU update packages
- Unity package files
- BitRock InstallBuilder installers
- CP/M LBR archives
- Newer .sgbpack files
- Split files (.001, .002,...)
- InstallForge installers
- Asar (Electron) archives
- Base64, BinHex and MacBinary encoded files
- Web Archive files
- Chromium .pak archives
- Various disk image formats via Iso7z
- CHD disk images

Sources: [docs/changelog.txt:1-21]()

## Limitations and Partial Support

Some file formats have limitations or partial support:

1. **Unity packages**: Some Unity asset formats may not extract completely
2. **Unreal Engine packages**: Complex packages might have extraction issues
3. **PDF files**: Only certain elements can be extracted
4. **Encrypted archives**: Require password or may not extract fully
5. **Custom installers**: Highly customized installers might not extract properly
6. **Game archives**: Some game-specific formats might have limited extraction capabilities

Sources: [docs/FORMATS.md:166-167](), [README.md:7]()

## File Format Detection in Action

The diagram below shows how different detection methods are used to identify file types:

```mermaid
flowchart TD
    subgraph "File Format Detection System"
        I["Input File"] --> E["File Extension Check"]
        I --> T["TrID Detection"]
        I --> P["PEiD/Exeinfo PE Scan"]
        
        E --> HE["Extension Handler"]
        T --> HT["TrID Signature Handler"]
        P --> HP["Executable Analyzer"]
        
        HE --> D["Detection Results"]
        HT --> D
        HP --> D
        
        D --> S["Selection of Appropriate Extractor"]
    end
    
    S --> Z["7-Zip"]
    S --> R["UnRAR"]
    S --> IN["innounp"]
    S --> F["FFmpeg"]
    S --> G["GARbro"]
    S --> PL["Plugins"]
```

Sources: [docs/helper_binaries_info.txt:36-39](), [docs/helper_binaries_info.txt:67-68](), [docs/helper_binaries_info.txt:95-96]()

## Helper Binaries and Plugins

Universal Extractor 2 uses numerous helper binaries to support the wide range of file formats. Each binary is specialized for certain file types and integrated into the extraction workflow.

The main helper binaries include:

- **7-Zip**: Primary extractor for many archive formats
- **UnRAR**: Specialized for RAR archives
- **innounp/innoextract**: For Inno Setup installers
- **FFmpeg**: Handles multimedia file extraction
- **GARbro**: Extracts numerous game archives
- **lessmsi**: Works with Windows Installer packages
- **Dark**: Extracts WiX installers
- **QuickBMS**: General-purpose extraction engine with scripts
- **Format-specific extractors**: Specialized tools for specific formats (sgbdec, cicdec, etc.)

Additionally, several 7-Zip plugins extend the functionality:

- **Asar7z**: For Electron application archives
- **eDecoder**: For encoded files and email formats
- **ExFat7z**: For ExFat disk images
- **Forensic7z**: For forensic file formats
- **Iso7z**: For various disk image formats
- **Phar7z**: For PHP archives
- **Py7z**: For Python/PyInstaller packages
- **Thumbs7z**: For Windows thumbnail cache files

Sources: [docs/helper_binaries_info.txt:10-151](), [docs/changelog.txt:12-19]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UniExtract.au3](UniExtract.au3)
- [todo.txt](todo.txt)

</details>



Batch Processing in Universal Extractor 2 allows users to queue multiple files for extraction, processing them sequentially without requiring manual intervention for each file. This functionality is particularly useful when extracting numerous archive files or when working with directories containing multiple extractable files.

## Overview

Universal Extractor's batch processing system manages a queue of files to be extracted, enabling users to add files to the queue through various methods and process them one after another automatically. This document explains how to use batch processing, how it works internally, and its limitations.

## Enabling Batch Processing

Batch processing is controlled by a global setting in Universal Extractor. By default, batch processing is disabled (`$batchEnabled = 0`).

Sources: [UniExtract.au3:140]()

## Adding Files to Batch Queue

### Via GUI

When batch processing is enabled, Universal Extractor provides GUI options to add files to the batch queue. The main interface includes a "Batch" button that allows users to add the current file to the batch queue instead of extracting it immediately.

### Adding Directories

When a directory is provided as input instead of a file, Universal Extractor will add all extractable files in that directory to the batch queue:

```mermaid
flowchart TD
    A["User provides directory as input"] --> B["_IsDirectory($file) check"]
    B -->|"Yes"| C["GUI_Batch_AddDirectory($file)"]
    C --> D["Add files to batch queue"]
    D --> E["terminate($STATUS_BATCH)"]
    B -->|"No"| F["Process as regular file"]
```

Sources: [UniExtract.au3:380-383]()

### Via Command Line

Universal Extractor provides command-line parameters for batch processing:

- `/batch`: Adds the current file to the batch queue instead of extracting it immediately
- `/batchclear`: Clears the batch queue

```mermaid
flowchart TD
    A["Command line parsing"] --> B{"Command check"}
    B -->|"/batch"| C["AddToBatch()"]
    C --> D["terminate($STATUS_SILENT)"]
    B -->|"/batchclear"| E["GUI_Batch_Clear()"]
    E --> F["terminate($STATUS_SILENT)"]
    B -->|"other commands"| G["Continue normal processing"]
```

Sources: [UniExtract.au3:631-633](), [UniExtract.au3:687-690]()

## Batch Queue Management

### Queue Storage

Universal Extractor maintains a batch queue file at the location specified by `$batchQueue` (default: `$settingsdir & "\batch.queue"`). This file contains the list of files waiting to be processed.

Sources: [UniExtract.au3:148](), [UniExtract.au3:730-731]()

### Multiple Instances Handling

When Universal Extractor detects that another instance is already running and extraction is enabled, it automatically adds the current file to the batch queue instead of attempting to process it immediately, then terminates with a silent status:

```mermaid
flowchart TD
    A["Application starts"] --> B["Check for mutex ($hMutex)"]
    B -->|"Mutex = 0 (another instance running) AND $extract = True"| C["AddToBatch()"]
    C --> D["terminate($STATUS_SILENT)"]
    B -->|"No other instance or not extracting"| E["StartExtraction()"]
```

Sources: [UniExtract.au3:366-369]()

## Batch Processing Workflow

The following diagram illustrates the overall workflow of batch processing in Universal Extractor 2:

```mermaid
sequenceDiagram
    participant User
    participant GUI as GUI System
    participant Core as Core System
    participant Batch as Batch Queue
    participant Extraction as Extraction Engine
    
    User->>GUI: Add file(s) to batch
    GUI->>Batch: Store file path in batch queue
    
    loop For each file in queue
        Batch->>Core: Provide next file
        Core->>Extraction: Process file
        Extraction-->>Core: Return extraction result
        Core->>Batch: Mark file as processed
        Core->>GUI: Update status (if visible)
    end
    
    Batch-->>GUI: Queue empty notification
    GUI-->>User: Processing complete
```

## Interacting with Other Components

Batch processing interacts with several other components of Universal Extractor 2:

```mermaid
graph TD
    subgraph "Batch Processing System"
        A["Batch Queue File"]
        B["AddToBatch() Function"]
        C["GUI_Batch_AddDirectory() Function"]
        D["GUI_Batch_Clear() Function"]
    end
    
    subgraph "Core System"
        E["StartExtraction() Function"]
        F["ParseCommandLine() Function"]
    end
    
    subgraph "User Interface"
        G["Main GUI"]
        H["Command Line Interface"]
    end
    
    G -->|"Add to batch button"| B
    H -->|"/batch parameter"| B
    H -->|"/batchclear parameter"| D
    
    B --> A
    C --> A
    D --> A
    
    A --> E
    F -->|"Process batch commands"| B
    F -->|"Process batch commands"| D
    
    E -->|"Check if directory"| C
```

Sources: [UniExtract.au3:366-369](), [UniExtract.au3:380-383](), [UniExtract.au3:631-633](), [UniExtract.au3:687-690]()

## Limitations and Considerations

There are some important considerations when using batch processing:

1. **User Interaction**: Batch processing may stop if an extractor requires user input, such as password prompts or confirmation dialogs. As noted in the todo list, it's recommended to ensure output files don't already exist to avoid interruptions.

2. **Instance Management**: When batch processing is active and a new instance of Universal Extractor is launched, the new instance will add its file to the batch queue and exit, allowing the existing instance to handle the queue.

3. **Directory Handling**: When a directory is provided as input, Universal Extractor will add all suitable files from that directory to the batch queue rather than attempting to extract the directory itself.

Sources: [todo.txt:54]()

## Command-Line Usage Examples

To add a file to the batch queue:
```
UniExtract.exe "C:\path\to\archive.zip" /batch
```

To clear the batch queue:
```
UniExtract.exe /batchclear
```

## Related Wiki Pages

For information about command-line parameters in general, see [Command-line Interface](#2.3).

For information about how extracted files are processed, see [Extraction Process](#2.2).

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [todo.txt](todo.txt)

</details>



This page provides comprehensive guidance for individuals interested in contributing to Universal Extractor 2 (UniExtract2). Universal Extractor 2 is an open-source project that welcomes contributions from the community in various forms, including code, translations, bug reports, and feature suggestions.

For specific information about creating translations, see [Translation Contribution](#10.1). For details on developing plugins, see [Plugin Development](#10.2).

## Ways to Contribute

There are several ways you can contribute to Universal Extractor 2:

```mermaid
graph TD
    A["Contribution Types"] --> B["Code Contributions"]
    A --> C["Translations"]
    A --> D["Bug Reports"]
    A --> E["Feature Suggestions"]
    A --> F["Documentation"]
    
    B --> G["Pull Requests on GitHub"]
    C --> H["Language Files in /lang/*.ini"]
    D --> I["GitHub Issues"]
    D --> J["In-app Feedback"]
    E --> K["GitHub Issues"]
    F --> L["Wiki Improvements"]
```

| Contribution Type | Description | How to Contribute |
|-------------------|-------------|-------------------|
| Code Contributions | Enhancing functionality, fixing bugs, or improving performance | Fork repository, make changes, submit pull request |
| Translations | Help translate the application to different languages | Update language files in `/lang` directory |
| Bug Reports | Identify and report issues | Submit GitHub issue or use in-app feedback |
| Feature Suggestions | Propose new features or improvements | Create GitHub issue with detailed description |
| Documentation | Improve or expand documentation | Submit pull request with documentation changes |

Sources: README.md:117-121, README.md:96-102

## Building from Source

Before contributing code to Universal Extractor 2, you'll need to set up a development environment and build the project from source.

```mermaid
flowchart TD
    A["Install AutoIt"] --> B["Clone Repository"]
    B --> C["Open UniExtract.au3 in SciTE"]
    C --> D["Run Program F5"]
    D --> E["Download Program Files"]
    E --> F["Install Beta Updates"]
    F --> G["Rebuild if Necessary"]
```

### Prerequisites

- [AutoIt](https://www.autoitscript.com/site/autoit/downloads/) - Required to compile and run the source code
- [SciTE](https://www.autoitscript.com/site/autoit-script-editor/downloads/) - Optional but recommended for debugging

### Build Steps

1. Clone the repository or download a snapshot
2. Open `UniExtract.au3` in SciTE
   - Press F5 to run in debug mode (with real-time logging in the console)
   - Press F7 to build an executable file
   - Alternatively, run UniExtract.au3 through Aut2Exe
3. Download the necessary program files:
   - Run the program
   - When prompted that program files are incomplete, select "No"
   - Go to Edit/Preferences and check "Install beta updates"
   - When the update notification appears (or manually check via Help/Check for Updates), select "Yes"
4. If the main executable gets overwritten during the update, rebuild it

Sources: README.md:103-114

## Project Architecture

Understanding the code architecture will help you contribute more effectively to the project.

```mermaid
graph TD
    A["UniExtract.au3\n(Core System)"] --> B["File Detection System"]
    A --> C["Extraction Engine"]
    A --> D["GUI System"]
    A --> E["Localization System\n(/lang/*.ini)"]
    A --> F["Update System"]
    
    B --> I["TrID Detection"]
    B --> J["Exeinfo PE Analysis"]
    B --> K["PEiD Signatures"]
    
    C --> G["Helper Binaries\n(/bin/* executables)"]
    C --> H["Plugin System\n(/def/*.ini)"]
    
    E --> L["Localization Files\n(/lang/*.ini)"]
    
    F --> M["UniExtractUpdater"]
    F --> N["Helper Binary Updates"]
    
    D --> O["GUI Scaling Functions"]
    D --> P["Context Menu Integration"]
```

The diagram above shows the main components of Universal Extractor 2. The core system controls several subsystems that handle file detection, extraction, user interface, localization, and updates.

Sources: High-level architecture overview from provided system diagrams

## Reporting Bugs

Effective bug reporting helps improve Universal Extractor 2. There are three main ways to report issues:

```mermaid
flowchart TD
    A["Bug Discovered"] --> B{"Type of Issue?"}
    B -->|"Feature Request/\nGeneral Problem"| C["GitHub Issue"]
    B -->|"Failed Extraction"| D["In-app Feedback"]
    B -->|"No GitHub Account"| E["Email Contact"]
    C --> F["Issue Tracked\nand Resolved"]
    D --> F
    E --> F
```

1. **GitHub Issues**: Preferred for feature requests, suggestions, and general technical problems
2. **In-app Feedback**: Select "Give feedback" from the "Help" menu. This is best for reporting failed extractions as it automatically includes debug information
3. **Direct Email**: For users without a GitHub account

When reporting bugs, include:
- Universal Extractor version
- Operating system
- Steps to reproduce
- Error messages
- File type (for extraction problems)

Sources: README.md:96-102

## Contributing Translations

Translations are a valuable contribution to Universal Extractor 2. The application supports multiple languages through files in the `/lang` directory.

```mermaid
flowchart TD
    A["Choose Language"] --> B{"Language File\nExists?"}
    B -->|"Yes"| C["Open Existing File\n(/lang/YourLanguage.ini)"]
    B -->|"No"| D["Copy /lang/English.ini\nto /lang/NewLanguage.ini"]
    C --> E["Find Empty Strings\nin INI File"]
    D --> F["Translate All Strings"]
    E --> G["Translate Missing Strings"]
    F --> H["Submit Translation"]
    G --> H
    H --> I["Pull Request on GitHub"]
    H --> J["Email Translation File"]
```

### Translation Process

1. Check if a translation file already exists in the `/lang` directory for your language
2. If yes, open the file and look for empty strings that need translation
3. If no, create a new file by copying English.ini and renaming it to your language
4. Use English.ini or German.ini as reference (they are always up-to-date)
5. Submit your translation either via GitHub pull request or email

For more detailed information about contributing translations, see the [Translation Contribution](#10.1) page.

Sources: README.md:117-118

## Contributing Code

Code contributions to Universal Extractor 2 are made through pull requests on GitHub.

### Development Workflow

1. Fork the repository
2. Create a branch for your feature or bug fix
3. Make your changes
4. Test thoroughly
5. Submit a pull request with a clear description

### Common Development Tasks

The `todo.txt` file contains a list of pending improvements and known issues that need attention. These are categorized into:

- Unpacker changes
- New unpackers to add
- Extraction logic updates
- Usability improvements
- Bug fixes
- Long-term features

If you're looking for a place to start contributing, fixing one of the known bugs in the `todo.txt` file is a good option.

Sources: todo.txt:1-67

## Plugin Development

Universal Extractor 2 uses a plugin system to support various file formats. Plugins are defined in `.ini` files in the `def` directory.

For detailed information about developing plugins, see the [Plugin Development](#10.2) page.

Sources: High-level architecture overview from provided system diagrams

## License Information

```mermaid
flowchart TD
    A["Universal Extractor 2\nLicense Structure"] --> B["Main Program (GPLv2)"]
    A --> C["Original Code\n(BSD 3-clause option)"]
    A --> D["Third-party Components\n(Various Licenses)"]
    D --> E["Some Extractors\n(No Commercial Use)"]
    D --> F["Open Source\nComponents"]
```

Universal Extractor 2 is licensed under the GNU General Public License version 2 (GPLv2). Before contributing, ensure you understand:

- Your contributions will also be under the GPLv2 license
- Code written from scratch (not under copyleft) can also be used under the terms of a BSD 3-clause license
- The project includes third-party software with different licenses; some extractors do not allow commercial use

The full license text can be found in the LICENSE file in the repository.

Sources: README.md:122-130, LICENSE

## Best Practices for Contributors

To ensure your contributions are accepted and integrated smoothly:

1. **Follow existing code style**: Maintain consistency with the existing codebase
2. **Document your changes**: Add comments to explain complex logic
3. **Test thoroughly**: Ensure your changes work correctly across different scenarios
4. **Keep changes focused**: Each pull request should address a single issue or feature
5. **Communicate**: Discuss significant changes before implementing them

By following these guidelines, you'll help maintain the quality and reliability of Universal Extractor 2.

Sources: README.md:117-121

---

# Page: Translation Contribution

# Translation Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [English.ini](English.ini)
- [lang/German.ini](lang/German.ini)
- [lang/Hungarian.ini](lang/Hungarian.ini)
- [lang/Spanish.ini](lang/Spanish.ini)
- [support/Deprecated/CreateUpdatePackage.au3](support/Deprecated/CreateUpdatePackage.au3)
- [support/Deprecated/Language_NameUpdate.au3](support/Deprecated/Language_NameUpdate.au3)
- [support/Deprecated/Language_SUpdate.au3](support/Deprecated/Language_SUpdate.au3)

</details>



This document provides comprehensive guidance for contributing translations to Universal Extractor 2. It covers the process for creating new language files as well as updating existing translations. For information about the overall localization system architecture, see [Localization System](#4).

## Overview of the Translation System

Universal Extractor 2 uses a straightforward ini-based translation system. Each supported language has a dedicated file in the `lang` directory, containing key-value pairs that map interface elements and messages to their translated equivalents.

```mermaid
graph TD
    A["User Interface"] --> B["Localization System"]
    B --> C["Language Files (.ini)"]
    C --> D["English.ini (Base File)"]
    C --> E["German.ini"]
    C --> F["Spanish.ini"]
    C --> G["Hungarian.ini"]
    C --> H["...(Other Languages)"]
    
    I["Translation Contributors"] --> |"Submit"| J["New/Updated Translations"]
    J --> |"Pull Request/Email"| C
```

Sources: [lang/English.ini:1-80](), [lang/German.ini:1-80](), [lang/Hungarian.ini:1-75]()

## Language File Structure

Each language file follows a standardized format to ensure consistency across translations.

```mermaid
graph TD
    A["Language File (.ini)"] --> B["Header Comments"]
    B --> B1["Author Information"]
    B --> B2["Translation Instructions"]
    B --> B3["Special Syntax Guide"]
    
    A --> C["Section: [UniExtract]"]
    C --> D["GUI Labels and Buttons"]
    C --> E["Menu Items"]
    C --> F["Preference Options"]
    C --> G["Status Messages"]
    C --> H["Dialog Text"]
    C --> I["Common Terms"]
```

Sources: [lang/English.ini:1-80](), [lang/German.ini:1-80]()

### File Naming and Location

Language files are stored in the `lang` directory of the UniExtract2 repository. Each file is named after the language it represents (e.g., `English.ini`, `German.ini`, `Spanish.ini`).

### File Format

Language files use the ini format with UTF-16/UCS-2 Little Endian encoding. Each translation entry consists of a key-value pair:

```
KEY = "Translated Text"
```

Sections are marked with square brackets, like `[UniExtract]`.

Sources: [lang/English.ini:50-51](), [lang/German.ini:50-51]()

## Creating a New Translation

To create a translation for a language not yet supported by Universal Extractor 2, follow these steps:

1. **Prepare your environment**:
   - Ensure you have the latest development version of Universal Extractor 2
   - Enable beta updates in preferences and check for updates

2. **Create a new language file**:
   - Copy `English.ini` from the `lang` directory to a new file named after your target language (e.g., `French.ini`)
   - Keep the file in the same directory

3. **Update the file header**:
   - Update the author information with your name and contact details
   - Remove or update the homepage information if needed

4. **Translate the content**:
   - Replace English phrases with their equivalent in your language
   - Maintain the same key names and formatting
   - Pay special attention to special characters and variables (see below)

5. **Save the file**:
   - Ensure you save in Unicode format (UTF-16/UCS-2 Little Endian)

6. **Submit your translation**:
   - Via GitHub: Create an issue at https://github.com/Bioruebe/UniExtract2/issues/2
   - Via email: Send to the address listed at https://bioruebe.com/contact/

Sources: [lang/English.ini:33-55](), [lang/German.ini:33-55]()

## Updating an Existing Translation

When updating an existing translation, follow these steps:

1. **Get the latest version**:
   - Enable "Install beta updates" in preferences
   - Check for updates to ensure you have the current development version

2. **Identify changes needed**:
   - Review the "Breaking changes" messages at https://github.com/Bioruebe/UniExtract2/issues/2
   - Compare the translation with the up-to-date English language file
   - Focus on terms that have been modified or added

3. **Update the translation**:
   - Edit the language file to reflect the changes
   - Ensure consistency in terminology and phrasing

4. **Submit the updated translation**:
   - Follow the same submission process as for new translations

Sources: [lang/English.ini:15-29](), [lang/German.ini:15-29]()

## Special Syntax Elements

When translating, pay special attention to these syntax elements:

| Symbol | Meaning | Example |
|--------|---------|---------|
| `&` | Hotkey indicator in GUI labels or buttons | `"&Cancel"` (makes 'C' the hotkey) |
| `%name` | Will be replaced with 'Universal Extractor' | `"Welcome to %name"` |
| `%n` | Newline character | `"First line%nSecond line"` |
| `%t` | Tab character | `"Column1%tColumn2"` |
| `%1`, `%2`, etc. | String variables that will be replaced | `"File %1 of %2"` |

Important notes:
- Each letter for a hotkey (`&`) should only be used once per menu
- The order of numbered variables (`%1`, `%2`, etc.) can be switched to fit your language's word order
- The content of each variable is hardcoded into Universal Extractor

Sources: [lang/English.ini:57-75](), [lang/German.ini:57-75]()

### Example Translation

Below is an example from the English and German language files showing how translations should be formatted:

**English.ini**:
```
MENU_FILE_LABEL = "&File"
MENU_FILE_OPEN_LABEL = "&Open& "
```

**German.ini**:
```
MENU_FILE_LABEL = "&Datei"
MENU_FILE_OPEN_LABEL = "&Öffnen& "
```

Notice how the hotkey indicator (`&`) is preserved, but placed before different letters appropriate for each language.

Sources: [lang/English.ini:131-133](), [lang/German.ini:131-133]()

## Translation Workflow

The following diagram illustrates the workflow for contributing translations to Universal Extractor 2:

```mermaid
flowchart TD
    A["Get latest UniExtract2 version"] --> B["Copy English.ini or open existing translation"]
    B --> C["Update Author information"]
    C --> D["Translate/update text entries"]
    D --> E["Save file in UTF-16 format"]
    E --> F["Test in UniExtract2"]
    F --> G["Submit via GitHub or email"]
    G --> H["Translation incorporated in next release"]

    D <--> I["Reference English.ini for context"]
    D <--> J["Check special syntax"]
    F --> |"Issues found"| D
```

Sources: [lang/English.ini:33-55](), [lang/German.ini:33-55]()

## Best Practices for Translators

For high-quality translations that integrate seamlessly with Universal Extractor 2:

1. **Maintain consistency**:
   - Match the English phrasing and case-sensitivity as closely as possible
   - Ensure terminology is consistent throughout your translation

2. **Respect formatting**:
   - Preserve special characters and variable placeholders
   - Maintain spacing and punctuation where possible

3. **Test your translation**:
   - Replace the existing language file with your translation
   - Run Universal Extractor 2 and verify all text displays correctly
   - Check that hotkeys work properly and don't conflict

4. **Update existing translations incrementally**:
   - Focus only on changed or new text rather than retranslating everything
   - Compare with the English file to identify what has changed

Sources: [lang/English.ini:39-43](), [lang/German.ini:39-43]()

## Translation Management in the Codebase

Universal Extractor 2 loads translations dynamically from the language files, as shown in this flow diagram:

```mermaid
sequenceDiagram
    participant User
    participant UniExtract as "Universal Extractor 2"
    participant LangFile as "Language File (.ini)"
    
    User->>UniExtract: Select language in preferences
    UniExtract->>LangFile: Load corresponding language file
    LangFile-->>UniExtract: Return translations
    UniExtract->>UniExtract: Apply translations to UI elements
    UniExtract->>User: Display localized interface
    
    Note over UniExtract,LangFile: English.ini used as fallback for missing translations
```

The program uses the localization system to replace keys with their translated values throughout the interface, with English serving as the default fallback language.

Sources: [lang/English.ini:1-14](), [lang/German.ini:1-14]()

## Submitting Your Translation

After completing your translation:

1. **For new languages**:
   - Save the file with the language's name (e.g., `French.ini`)
   - Ensure it's encoded in UTF-16/UCS-2 Little Endian format

2. **For updated translations**:
   - Maintain the same filename
   - Update the author information if you've made significant changes

3. **Submit through one of these channels**:
   - Create an issue on GitHub: https://github.com/Bioruebe/UniExtract2/issues/2
   - Send by email to the address listed at: https://bioruebe.com/contact/

4. **Include in your submission**:
   - Your name and contact information
   - A brief description of your changes (for updates)
   - Any notes about specific translation challenges or decisions

Sources: [lang/English.ini:51-55](), [lang/German.ini:51-55]()

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [def/arc.ini](def/arc.ini)
- [def/bsa.ini](def/bsa.ini)
- [def/lit.ini](def/lit.ini)
- [def/pex.ini](def/pex.ini)
- [def/registry.ini](def/registry.ini)
- [def/rpgmvp.ini](def/rpgmvp.ini)
- [def/spoon.ini](def/spoon.ini)
- [def/utage.ini](def/utage.ini)
- [def/uu.ini](def/uu.ini)

</details>



This guide explains how to create custom plugins for Universal Extractor 2. Plugins extend the functionality of Universal Extractor by adding support for new file formats. For information about the overall plugin system architecture, see [Plugin System](#5).

## Plugin System Overview

Universal Extractor 2 uses a plugin-based architecture to handle different file formats. The plugin system consists of two primary components:

1. A central plugin registry that maps detected file types to specific plugins
2. Individual plugin definition files that specify extraction commands for each format

```mermaid
graph TD
    A["Input File"] --> B["File Detection System"]
    B --> C["Plugin Registry (registry.ini)"]
    C --> D["Plugin Definition Files (*.ini)"]
    D --> E["External Helper Programs"]
    E --> F["Extracted Content"]
```

Sources: [def/registry.ini:1-33]()

## Plugin Registry Structure

The central registry for all plugins is located in `registry.ini` in the `def` directory. This file maps detected file types to specific plugin definition files and has the following sections:

### Detection Sections

The registry contains three detection mapping sections:

| Section | Purpose |
|---------|---------|
| [Trid]  | Maps TrID detection strings to plugins |
| [File]  | Maps Unix File tool detection strings to plugins |
| [Exeinfo] | Maps Exeinfo PE detection strings to plugins |

### Extensions Section

When file type detection fails, Universal Extractor falls back to the file extension:

| Section | Purpose |
|---------|---------|
| [Extensions] | Maps file extensions to plugins |

```mermaid
classDiagram
    class "registry.ini" {
        [Trid]
        [File]
        [Exeinfo]
        [Extensions]
    }
    class "TridSection" {
        pluginName=Detection String
    }
    class "FileSection" {
        pluginName=Detection String
    }
    class "ExeinfoSection" {
        pluginName=Detection String
    }
    class "ExtensionsSection" {
        extension=pluginName
    }
    "registry.ini" --> "TridSection"
    "registry.ini" --> "FileSection"
    "registry.ini" --> "ExeinfoSection"
    "registry.ini" --> "ExtensionsSection"
```

Sources: [def/registry.ini:6-100]()

## Plugin Definition Files

Each plugin has its own definition file (`.ini`) in the `def` directory. These files specify how to handle a specific file format.

### Plugin Definition Structure

```mermaid
classDiagram
    class "PluginDefinition" {
        [Plugin]
        display: String
        useCmd: Boolean
        executable: String
        parameters: String
        hide: Boolean
        log: Boolean
        patternSearch: Boolean
        initialShow: Boolean
        workingdir: String (optional)
        requireNetFramework: Integer (optional)
    }
```

### Common Parameters

The [Plugin] section in each definition file contains parameters that control extraction:

| Parameter | Type | Description | 
|-----------|------|-------------|
| display | String | Name shown in UI, can include localized terms |
| useCmd | Boolean | Whether to use command line (1=yes) |
| executable | String | Helper program filename |
| parameters | String | Command-line arguments |
| hide | Boolean | Hide console window (1=yes) |
| log | Boolean | Log command output (1=yes) |
| patternSearch | Boolean | Use pattern search for detection (1=yes) |
| initialShow | Boolean | Show extraction window initially (0=no) |

### Optional Parameters

Some plugins have additional configuration options:

| Parameter | Type | Description |
|-----------|------|-------------|
| workingdir | String | Working directory for execution |
| requireNetFramework | Integer | Minimum .NET Framework version required |

Sources: [def/uu.ini:1-9](), [def/utage.ini:1-9](), [def/bsa.ini:1-10]()

## Creating a New Plugin

The process of creating a plugin consists of creating a definition file and registering it in the plugin registry.

```mermaid
flowchart TD
    A["1. Identify File Format"] --> B["2. Find/Create Extraction Tool"]
    B --> C["3. Create Plugin Definition File (.ini)"]
    C --> D["4. Register Plugin in registry.ini"]
    D --> E["5. Test Plugin"]
```

### Step 1: Create a Plugin Definition File

Create a new `.ini` file in the `def` directory. Name it after the format you want to support (e.g., `myformat.ini`):

```ini
[Plugin]
display=My Format Archive
useCmd=1
executable=myformatextractor.exe
parameters=extract %file% -o %outdir%
hide=1
log=1
patternSearch=0
initialShow=0
```

### Special Placeholders

The `parameters` field supports several special placeholders:

| Placeholder | Description |
|-------------|-------------|
| %file% | Full path to the file being extracted |
| %outdir% | Full path to the output directory |
| %filedir% | Directory containing the input file |
| %filename% | Name of the file without extension |

### Localization Tokens

The `display` field can include tokens that are translated according to the selected language:

| Token | Description |
|-------|-------------|
| %TERM_ARCHIVE% | Translated word for "archive" |
| %TERM_ENCRYPTED% | Translated word for "encrypted" |
| %TERM_INSTALLER% | Translated word for "installer" |
| %TERM_COMPILED% | Translated word for "compiled" |
| %TERM_EBOOK% | Translated word for "ebook" |
| %TERM_SCRIPT% | Translated word for "script" |
| %TERM_ENCODED% | Translated word for "encoded" |

Sources: [def/arc.ini:1-9](), [def/lit.ini:1-9](), [def/rpgmvp.ini:1-9]()

### Step 2: Register the Plugin in registry.ini

Add entries to the appropriate sections in `registry.ini`:

1. In the **[Trid]** section, add the mapping between the TrID detection string and your plugin:

   ```
   myformat=My Format Archive
   ```

2. In the **[File]** section, add a mapping for Unix File detection:

   ```
   myformat=my archive data
   ```

3. Optionally, in the **[Extensions]** section, add any relevant file extensions:

   ```
   mfmt=myformat
   mfa=myformat
   ```

To determine the correct detection strings, run Universal Extractor in scan mode on a sample file.

Sources: [def/registry.ini:34-55](), [def/registry.ini:56-64](), [def/registry.ini:79-100]()

## Example Plugins

Let's examine some existing plugins to understand common patterns.

### Simple Plugin: UUEncode (uu.ini)

```ini
[Plugin]
display=UUencode %TERM_ENCODED%
useCmd=1
executable=uudeview.exe
parameters=-p %outdir% -i %file%
hide=1
patternSearch=0
initialShow=0
workingdir=%filedir%
```

This plugin handles UUencoded files using the `uudeview.exe` helper program. Note the use of `workingdir` to set the working directory.

### Plugin with .NET Requirement: Bethesda Archive (bsa.ini)

```ini
[Plugin]
display=Bethesda %TERM_ARCHIVE%
useCmd=1
executable=bsab.exe
parameters=/e %file% %outdir%
hide=1
log=1
patternSearch=1
initialShow=0
requireNetFramework=4
```

This plugin handles Bethesda archives and requires .NET Framework 4.

Sources: [def/uu.ini:1-9](), [def/bsa.ini:1-10]()

## Testing and Debugging Plugins

After creating your plugin, test it thoroughly:

1. Place the helper program in the appropriate directory (usually `bin`)
2. Create or obtain sample files of the format you're targeting
3. Run Universal Extractor in scan mode to verify detection
4. Run in extraction mode to test extraction
5. Check the log file if extraction fails

### Common Issues and Solutions

| Issue | Possible Solution |
|-------|-------------------|
| File not detected | Check/adjust detection strings in registry.ini |
| Extraction fails | Verify helper program works in command line outside of Universal Extractor |
| Helper not found | Ensure executable path is correct |
| Wrong parameters | Test extraction command manually to verify parameters |

## Contributing Plugins

If you've created a useful plugin, consider contributing it to the Universal Extractor 2 project:

1. Make sure your plugin works correctly
2. Verify your helper program can be legally distributed
3. Submit a pull request on GitHub with:
   - Your plugin definition file (*.ini)
   - Helper program (if allowed)
   - Documentation and test files

## Advanced Plugin Features

### Pattern Search

When `patternSearch=1`, Universal Extractor uses a more flexible pattern matching approach for file detection. This is useful for formats with variable detection strings.

### Custom Working Directory

Some helper programs need to run from a specific directory. Use the `workingdir` parameter to set this:

```
workingdir=%filedir%  ; Run from input file's directory
```

Sources: [def/spoon.ini:1-9](), [def/pex.ini:1-9]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [UniExtract.au3](UniExtract.au3)
- [todo.txt](todo.txt)

</details>



This guide addresses common issues users may encounter when using Universal Extractor 2 and provides solutions for resolving them. For information about installation and basic usage, see [Universal Extractor 2 Overview](#1).

## Understanding Error Handling in UniExtract2

When Universal Extractor encounters an issue, it uses a system of status codes to identify specific problems. These codes are crucial for diagnosing extraction issues.

### Error Status Codes System

```mermaid
flowchart TD
    A["terminate() Function"] --> B["STATUS Constants"]
    B --> C["File Issues"]
    B --> D["Process Issues"]
    B --> E["Output Issues"]
    
    C --> C1["STATUS_INVALIDFILE\n(Invalid File)"]
    C --> C2["STATUS_UNKNOWNEXT\n(Unknown Extension)"]
    C --> C3["STATUS_UNKNOWNEXE\n(Unknown Executable)"]
    C --> C4["STATUS_NOTPACKED\n(Not Packed)"]
    
    D --> D1["STATUS_TIMEOUT\n(Process Timeout)"]
    D --> D2["STATUS_MISSINGEXE\n(Missing Helper Binary)"]
    D --> D3["STATUS_NOTSUPPORTED\n(Format Not Supported)"]
    D --> D4["STATUS_PASSWORD\n(Password Required)"]
    
    E --> E1["STATUS_INVALIDDIR\n(Invalid Directory)"]
    E --> E2["STATUS_NOFREESPACE\n(No Free Space)"]
    E --> E3["STATUS_MOVEFAILED\n(Failed to Move Files)"]
    E --> E4["STATUS_MISSINGPART\n(Missing File Part)"]
```

Sources: [UniExtract.au3:106-110]()

### Recommended Troubleshooting Workflow

This diagram illustrates the systematic approach to diagnose and resolve extraction problems:

```mermaid
flowchart TD
    A["Issue Encountered"] --> B{"File Recognized?"}
    B -->|No| C["Use FileScan_Trid()\nand FileScan_ExeInfo()"]
    C --> D["Try Extraction with\nOverride (/type=arctype)"]
    B -->|Yes| E{"Extraction Failed?"}
    E -->|Yes| F{"Known Error?"}
    F -->|Yes| G["Apply Specific Solution\nBased on STATUS Code"]
    F -->|No| H["Submit Feedback via\nGUI_Feedback() Function"]
    E -->|No| I["Success!"]
```

Sources: [UniExtract.au3:375-463](), [UniExtract.au3:901-1001]()

## Common Issues and Solutions

### File Type Detection Problems

#### Unknown File Format

**Symptoms:**
- Error messages: "Unknown file type" or "Unknown executable"
- Status codes: `$STATUS_UNKNOWNEXT` or `$STATUS_UNKNOWNEXE`

**Solutions:**
1. Use scan mode to identify the file type:
   ```
   UniExtract.exe file.ext /scan
   ```

2. Override the file type detection:
   ```
   UniExtract.exe file.ext /type=arctype
   ```
   Where `arctype` is one of the extraction types defined in the `$aExtractionTypes` array.

3. For executable files, specialized unpacking may be necessary:
   - UPX-packed executables are handled by the `unpack()` function with `$PACKER_UPX`
   - ASPack-packed executables use `$PACKER_ASPACK` with `AspackDie.exe`

**Technical Notes:**
- File type detection uses multiple methods in sequence: file extensions, TrID, Exeinfo PE, and PEiD
- The detection hierarchy is managed by the `StartExtraction()` function

Sources: [UniExtract.au3:375-463](), [UniExtract.au3:901-1001]()

#### TrID Detection Fails from UNC Path

**Symptoms:**
- File type detection fails when running from a network path (\\server\share)

**Solution:**
- Copy the file to a local drive before extraction
- Use the `/type` parameter to specify the file type manually

Sources: [todo.txt:28]()

### Password-Protected Archives

**Symptoms:**
- Prompt for password during extraction
- Status code: `$STATUS_PASSWORD`

**Solutions:**
1. Enter the correct password when prompted
2. Create a password list file at the location defined by `$sPasswordFile`:
   ```
   %APPDATA%\Bioruebe\UniExtract\passwords.txt
   ```
   Format: One password per line

Sources: [UniExtract.au3:726]()

### Output Location Issues

#### Files Not Extracted to Expected Location

**Symptoms:**
- Files appear in unexpected locations
- Status code: `$STATUS_MOVEFAILED`

**Solutions:**
1. Check if the output directory has write permissions
2. Verify path doesn't contain special characters
3. Use the `/sub` parameter to extract to a subdirectory of the input file's location

**Technical Notes:**
- Output directory processing is handled by `ValidateOutputDirectory()`
- Special parameters `/sub` and `/last` modify output behavior

Sources: [UniExtract.au3:525-556]()

#### Extracting to Root Directories

**Symptoms:**
- When extracting to C:\ or another root directory, files appear in UniExtract's directory

**Solution:**
- Use a subdirectory as the output location (e.g., C:\extracted)
- Ensure you have write permissions for the destination

Sources: [todo.txt:25]()

#### Insufficient Disk Space

**Symptoms:**
- Extraction fails due to lack of space
- Status code: `$STATUS_NOFREESPACE`

**Solutions:**
1. Free up space on the destination drive
2. Choose a different output location with more space
3. Make sure the "Check free space" option (`$bOptCheckFreeSpace`) is enabled in preferences

Sources: [UniExtract.au3:145]()

#### Unicode Filename Issues

**Symptoms:**
- Files with non-ASCII characters aren't handled correctly
- Unicode files not moved to the output directory when using the `unpack()` function

**Solutions:**
1. Enable Unicode filename handling with `$checkUnicode = 1`
2. Avoid paths with Unicode characters for command-line operations
3. For Unicode files, the application can use either `$UNICODE_MOVE` or `$UNICODE_COPY` modes

Sources: [UniExtract.au3:100](), [todo.txt:26](), [UniExtract.au3:896-901]()

### Helper Binary Issues

#### Missing Helper Applications

**Symptoms:**
- Error indicating a missing extractor
- Status code: `$STATUS_MISSINGEXE`

**Solutions:**
1. When prompted about missing files, select "Yes" to download them
2. Check if any helper application is blocked by anti-virus software
3. The repair function will attempt to download required binaries

**Technical Notes:**
- Helper binaries are defined as constants in `UniExtract.au3`
- The application checks for their existence before attempting extraction

Sources: [UniExtract.au3:204-297]()

#### Helper Application Crashes

**Symptoms:**
- Error messages from specific extractors
- Incomplete extraction results

**Solutions:**
1. Check logs stored in `$logdir` for specific error messages
2. Try an alternative extraction method:
   ```
   UniExtract.exe file.ext /type=7z
   ```
   7-Zip can handle many archive formats as a fallback

**Known Issues:**
- is6cab extractor might crash with "... is not working anymore"
- lit extraction fails if output directory contains spaces
- Converting to ISO fails when ISO file already exists

Sources: [todo.txt:27-32](), [todo.txt:52-56]()

### Batch Processing Issues

**Symptoms:**
- Batch extraction stops in the middle of processing multiple files
- Status code: `$STATUS_BATCH`

**Solutions:**
1. Some extractors may request user input (like overwrite confirmations)
2. Extract files individually if batch processing fails
3. Ensure none of the files require passwords or other user interaction

**Technical Notes:**
- When multiple instances of UniExtract run, files are added to the batch queue
- This behavior is controlled by the `AddToBatch()` function and the Singleton check

Sources: [UniExtract.au3:367-369](), [todo.txt:54]()

### Installation and Update Issues

#### Update Problems

**Symptoms:**
- Updater fails to download or apply updates
- Program crashes after updating

**Solutions:**
1. Do not manually replace files in the program directory
2. Use the built-in updater through the `CheckUpdate()` function
3. If the updater fails, download the complete package from the official GitHub repository

**Technical Notes:**
- Updates are managed by `UniExtractUpdater.exe` or `UniExtractUpdater_NoAdmin.exe`
- The update URL is defined in `$sUpdateURL`
- Nightly builds are available by setting `$bOptNightlyUpdates = 1`

Sources: [UniExtract.au3:76-79](), [UniExtract.au3:89-90]()

#### Anti-virus and SmartScreen Warnings

**Symptoms:**
- Anti-virus software flags UniExtract components as malicious
- Windows SmartScreen shows "Windows protected your PC" message

**Solutions:**
1. These are false positives - UniExtract uses many specialized tools
2. Add Universal Extractor to your anti-virus software's exception list
3. For SmartScreen warnings, click "More info" then "Run anyway"

Sources: [README.md:30-36]()

#### Context Menu Integration Issues

**Symptoms:**
- Context menu entries don't appear or don't work correctly

**Solutions:**
1. Reinstall context menu entries from Edit → Context Menu Entries
2. Check registry permissions
3. For "all users" integration, run as administrator

**Technical Notes:**
- Context menu entries are defined in the `$CM_Shells` array
- Registry keys are defined in `$regcurrent` and `$regall` variables

Sources: [UniExtract.au3:301-302](), [UniExtract.au3:312-318]()

## Technical Reference

This table summarizes key troubleshooting components in the codebase:

| Component | Description | Code Location |
|-----------|-------------|--------------|
| Status Constants | Define error states for `terminate()` | [UniExtract.au3:106-110]() |
| FilenameParse() | Processes input file path | [UniExtract.au3:500-523]() |
| ValidateOutputDirectory() | Validates output paths | [UniExtract.au3:525-556]() |
| StartExtraction() | Main extraction workflow | [UniExtract.au3:375-463]() |
| FileScan_* Functions | File type detection methods | [UniExtract.au3:901-1093]() |
| Timeout Setting | Controls process timeout | [UniExtract.au3:744-747]() |
| MoveInputFileIfNecessary() | Handles Unicode filenames | Referenced in [UniExtract.au3:404]() |

## Reporting Bugs

If you encounter issues not covered in this guide:

1. Use the "Give feedback" option from the Help menu
2. Open an issue on the GitHub repository
3. Include detailed information:
   - File type (using scan mode results)
   - Exact error message
   - Steps to reproduce

The feedback system automatically collects diagnostic information including file type detection results, which helps in resolving the issue.

**Note:** When extraction fails, you'll be automatically prompted to send feedback (unless disabled in preferences with `$bOptAskForFeedback = 0`).

Sources: [README.md:97-102](), [UniExtract.au3:164]()