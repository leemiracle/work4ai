<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 2 Core System · fetched 2026-11-16 -->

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

