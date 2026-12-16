<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 6 Helper Binaries · fetched 2026-11-16 -->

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

