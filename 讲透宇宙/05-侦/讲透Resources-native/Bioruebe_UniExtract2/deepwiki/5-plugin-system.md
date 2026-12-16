<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 5 Plugin System · fetched 2026-11-16 -->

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

