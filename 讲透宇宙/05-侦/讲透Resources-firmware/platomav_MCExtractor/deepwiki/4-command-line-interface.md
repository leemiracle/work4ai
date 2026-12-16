<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MCExtractor · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)
- [README.md](README.md)

</details>



This document describes the command line parameters available in MCExtractor, their usage, and how they affect the tool's behavior. MCExtractor's command line interface allows users to control extraction, analysis, validation, comparison, and repository building functionality from the command prompt or through scripts.

For information on system architecture and database structure, see [System Architecture](#2) and [Database Structure](#2.1).

## Basic Usage

The basic syntax for using MCExtractor is:

```
MCE.py [FilePath] {Options}
```

Where:
- `[FilePath]` is the path to a file or directory to process
- `{Options}` are command line parameters that modify the tool's behavior

For example, to analyze a single firmware file:

```
MCE.py firmware.bin
```

To process multiple files, you can either provide multiple file paths or use the `-mass` parameter to scan an entire directory recursively.

## Command Line Parameters Overview

MCExtractor supports various parameters that can be combined to customize its operation:

```mermaid
mindmap
    root(["MCE.py Command Parameters"])
        Help
            "-?"["Display help & usage"]
        User Interface
            "-skip"["Skip welcome screen"]
            "-exit"["Skip exit prompt"]
            "-duc"["Disable update check"]
        Input Processing
            "-mass"["Scan directory recursively"]
            "-info"["Show microcode structure"]
        Database Operations
            "-add"["Add to database"]
            "-dbn"["Rename by DB name"]
            "-search"["Search by CPUID"]
            "-last"["Show latest status"]
        Output Operations
            "-repo"["Build repositories"]
            "-blob"["Build/extract MCB"]
```

Sources: [MCE.py:74-95](), [README.md:57-71]()

## Parameter Details

### Help and Display Options

#### `-?`
Displays a help message showing all available command line parameters and their descriptions, then exits.

Example:
```
MCE.py -?
```

#### `-skip`
Skips the welcome screen and options menu, allowing for faster processing in scripts or batch operations.

#### `-exit`
Skips the "Press enter to exit" prompt that appears when processing completes. This is particularly useful for automated scripts.

#### `-duc` (Disable Update Check)
Disables the automatic check for MCE and database updates. Useful in offline environments or to speed up execution.

Sources: [MCE.py:96-130](), [MCE.py:74-95]()

### Input Processing Options

#### `-mass`
Scans all files in a specified directory recursively. This enables batch processing of large firmware collections.

Example:
```
MCE.py C:\firmware\ -mass
```

#### `-info`
Displays detailed information about the microcode structure, including headers and technical details. This is especially valuable for researchers examining microcode structures.

Example:
```
MCE.py microcode.bin -info
```

Sources: [MCE.py:1000-1004](), [MCE.py:1007-1015]()

### Database Operations

#### `-add`
Adds the input microcode to the database if it's new. This helps maintain an up-to-date database of microcodes.

Example:
```
MCE.py new_microcode.bin -add
```

#### `-dbn` (Database Name)
Renames the input file based on its unique database name. This ensures consistent naming across your microcode collection.

Example:
```
MCE.py microcode.bin -dbn
```

#### `-search`
Searches for microcodes based on CPUID. After providing this parameter, you'll be prompted to enter search criteria.

Example:
```
MCE.py -search
```

#### `-last`
Shows the "Latest" status of microcodes based on user input, helping identify the most recent version.

Example:
```
MCE.py microcode.bin -last
```

Sources: [MCE.py:787-793](), [MCE.py:918-939](), [MCE.py:941-959]()

### Output Operations

#### `-repo` (Repository)
Builds microcode repositories from the input files, organizing microcodes in a structured manner.

Example:
```
MCE.py microcode.bin -repo
```

#### `-blob` (Microcode Blob)
Builds or extracts a Microcode Blob (MCB), which combines multiple microcode binaries into a single file for easier distribution.

Example:
```
MCE.py intel_microcode1.bin intel_microcode2.bin -blob
```

Sources: [MCE.py:631-686](), [MCE.py:961-965](), [README.md:72-79]()

## Parameter Processing Flow

The following diagram illustrates how command-line parameters are processed and how they affect the program flow:

```mermaid
flowchart TD
    START(["Start"]) --> PARSE["Parse Command Line Parameters"]
    PARSE --> HELP{"Help requested?"}
    
    HELP -- "-?" --> SHOW_HELP["Display Help & Usage"]
    SHOW_HELP --> EXIT_EARLY(["Exit"])
    
    HELP -- "No" --> INTERFACE["Process UI Parameters\n(-skip, -exit, -duc)"]
    INTERFACE --> INPUT_FILES{"Input Type?"}
    
    INPUT_FILES -- "Single/Multiple Files" --> PROCESS_FILES["Process Input Files"]
    INPUT_FILES -- "-mass" --> SCAN_DIR["Recursively Scan Directory"]
    
    SCAN_DIR --> FILE_LOOP["Process Each File"]
    PROCESS_FILES --> FILE_LOOP
    
    FILE_LOOP --> EXTRACT["Extract Microcode"]
    
    EXTRACT --> SHOW_INFO{"Show Info?"}
    SHOW_INFO -- "-info" --> DISPLAY_STRUCTURE["Display Microcode Structure"]
    SHOW_INFO -- "No" --> SKIP_INFO["Skip Structure Display"]
    
    DISPLAY_STRUCTURE --> DB_OPS["Process Database Operations"]
    SKIP_INFO --> DB_OPS
    
    DB_OPS --> ADD{"Add to DB?"}
    ADD -- "-add" --> ADD_TO_DB["Add to Database"]
    ADD -- "No" --> RENAME{"Rename File?"}
    
    ADD_TO_DB --> RENAME
    
    RENAME -- "-dbn" --> RENAME_FILE["Rename by DB Name"]
    RENAME -- "No" --> OUTPUT_OPS["Process Output Operations"]
    
    RENAME_FILE --> OUTPUT_OPS
    
    OUTPUT_OPS --> REPO{"Build Repo?"}
    REPO -- "-repo" --> BUILD_REPO["Build Repository"]
    REPO -- "No" --> BLOB{"Build/Extract Blob?"}
    
    BUILD_REPO --> BLOB
    
    BLOB -- "-blob" --> PROCESS_BLOB["Build or Extract MCB"]
    BLOB -- "No" --> NEXT_FILE{"More Files?"}
    
    PROCESS_BLOB --> NEXT_FILE
    
    NEXT_FILE -- "Yes" --> FILE_LOOP
    NEXT_FILE -- "No" --> CLEANUP["Cleanup Operations"]
    
    CLEANUP --> EXIT_CHECK{"Skip Exit Prompt?"}
    EXIT_CHECK -- "-exit" --> EXIT(["Exit"])
    EXIT_CHECK -- "No" --> WAIT["Wait for User Input"]
    WAIT --> EXIT
```

Sources: [MCE.py:74-95](), [MCE.py:688-712](), [MCE.py:979-1015]()

## Parameter Interaction with Core Components

The following diagram shows how command line parameters interact with MCExtractor's core components:

```mermaid
graph TD
    User(["User"]) -->|"Input Files & Parameters"| MCEpy["MCE.py (Main Script)"]
    MCEpy <-->|"Store/Query"| MCEDB[("MCE.db Database")]
    MCEpy -->|"Write Changes"| Changelog["Changelog.txt"]
    
    subgraph "Command Parameters"
        Help["-? (Help & Usage)"]
        UI_Params["User Interface\n-skip, -exit, -duc"]
        Input_Params["Input Processing\n-mass, -info"]
        DB_Params["Database Operations\n-add, -dbn, -search, -last"]
        Output_Params["Output Operations\n-repo, -blob"]
    end
    
    Help --> MCEpy
    UI_Params --> MCEpy
    Input_Params --> MCEpy
    DB_Params --> MCEpy
    Output_Params --> MCEpy
    
    subgraph "Core Components"
        Parser["Microcode Parser"]
        DBManager["Database Manager"]
        RepoBuilder["Repository Builder"]
        BlobHandler["MCB Handler"]
        UpdateChecker["Update Checker"]
    end
    
    MCEpy --> Parser
    MCEpy --> DBManager
    MCEpy --> RepoBuilder
    MCEpy --> BlobHandler
    MCEpy --> UpdateChecker
    
    DBManager <--> MCEDB
    
    subgraph "Outputs"
        Terminal["Terminal Output"]
        ExtractedFiles["Extracted Microcodes"]
        MCBFile["Microcode Blob (MCB)"]
        Repositories["Microcode Repositories"]
    end
    
    MCEpy --> Terminal
    Parser --> ExtractedFiles
    BlobHandler --> MCBFile
    RepoBuilder --> Repositories
```

Sources: [MCE.py:96-130](), [MCE.py:619-686](), [MCE.py:961-965]()

## Command Line Examples

### Basic Extraction

Extract and analyze microcodes from a single file:
```
MCE.py firmware.bin
```

### Batch Processing

Process all files in a directory recursively:
```
MCE.py C:\firmware_folder -mass
```

### Adding to Database

Extract microcodes and add new ones to the database:
```
MCE.py firmware.bin -add
```

### Building a Repository

Extract microcodes and build organized repositories:
```
MCE.py firmware.bin -repo
```

### Creating a Microcode Blob

Combine multiple microcode files into a single MCB file:
```
MCE.py intel_cpu1.bin intel_cpu2.bin intel_cpu3.bin -blob
```

### Extracting from a Microcode Blob

Extract the latest compatible microcode from an MCB file:
```
MCE.py user_microcode.bin -blob -search
```

### Automated Scripting

For automated scripts without user interaction:
```
MCE.py firmware.bin -skip -exit -add -dbn
```

### Viewing Detailed Structure

Display detailed microcode header information:
```
MCE.py microcode.bin -info
```

### Searching for Specific CPUIDs

Search the database for microcodes matching a specific CPUID:
```
MCE.py -search
```

## Parameter Combinations

Some parameters are particularly useful when combined:

| Combination | Description |
|-------------|-------------|
| `-skip -exit` | Non-interactive mode, useful for scripts |
| `-add -dbn` | Add to database and rename files in one operation |
| `-mass -repo` | Build repositories from all files in a directory |
| `-blob -search` | Extract the appropriate microcode from a blob |
| `-info -add` | Examine structure and add to database |

## Behind the Scenes: Parameter Handling

MCExtractor processes command line parameters through the `MCE_Param` class [MCE.py:97-130](), which parses input arguments and sets the appropriate flags for the main program to use.

Special dependencies are checked at startup [MCE.py:47-53](), ensuring that required Python modules like `colorama` and `pltable` are installed before attempting to use the command line interface.

Sources: [MCE.py:97-130](), [MCE.py:47-53]()

---

