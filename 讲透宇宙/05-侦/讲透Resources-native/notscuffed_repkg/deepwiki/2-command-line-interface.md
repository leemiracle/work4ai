<!-- source: DeepWiki mcp.deepwiki.com · repo notscuffed/repkg · page 2 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Publish.bat](Publish.bat)
- [README.md](README.md)
- [RePKG.Application/Constants.cs](RePKG.Application/Constants.cs)
- [RePKG.Core/RePKG.Core.csproj](RePKG.Core/RePKG.Core.csproj)
- [RePKG/Command/Extract.cs](RePKG/Command/Extract.cs)
- [RePKG/Command/Info.cs](RePKG/Command/Info.cs)
- [RePKG/Program.cs](RePKG/Program.cs)

</details>



This document provides a detailed reference for the RePKG command-line interface, which is the primary way users interact with the tool. RePKG is a command-line utility designed for unpacking Wallpaper Engine package (PKG) files and converting texture (TEX) files to standard image formats.

For information about the core package processing functionality, see [Package Processing](#3). For details on texture handling, see [Texture Processing](#4).

## Overview

RePKG's command-line interface provides two main commands - `extract` and `info` - along with an interactive mode for executing multiple commands in sequence.

```mermaid
graph TD
    subgraph "Command-Line Interface"
        CLI["Command-Line Entry Point"] --> Parser["CommandLineParser"]
        Parser --> Commands["Commands"]
        Commands --> Extract["Extract Command"]
        Commands --> Info["Info Command"]
        Commands --> Help["Help Command"]
        
        CLI --> Interactive["Interactive Mode"]
        Interactive --> Parser
    end
    
    Extract --> PackageProcessing["Package Processing"]
    Extract --> TextureProcessing["Texture Processing"]
    Info --> PackageProcessing
    Info --> TextureProcessing
```

Sources: [RePKG/Program.cs:11-24](), [RePKG/Program.cs:33-48]()

## Command Structure

RePKG uses the CommandLine library to parse command-line arguments and map them to command handler methods. The basic structure of a RePKG command is:

```
RePKG [command] [options] [input]
```

Where:
- `command` is either `extract` or `info`
- `options` are command-specific flags and parameters
- `input` is the file or directory to process

```mermaid
sequenceDiagram
    participant User
    participant Program as "Program.Main()"
    participant Parser as "CommandLineParser"
    participant ExtractHandler as "Extract.Action()"
    participant InfoHandler as "Info.Action()"
    
    User->>Program: Run with arguments
    Program->>Parser: ParseArguments(args)
    
    alt extract command
        Parser->>ExtractHandler: WithParsed<ExtractOptions>
        ExtractHandler->>User: Extraction Result
    else info command
        Parser->>InfoHandler: WithParsed<InfoOptions>
        InfoHandler->>User: Information Result
    end
```

Sources: [RePKG/Program.cs:11-24]()

## Available Commands

### Extract Command

The `extract` command is used to unpack PKG files and convert TEX files to standard image formats.

```mermaid
classDiagram
    class ExtractOptions {
        +string OutputDirectory
        +string IgnoreExts
        +string OnlyExts
        +bool TexDirectory
        +bool SingleDir
        +bool Recursive
        +bool CopyProject
        +bool UseName
        +bool NoTexConvert
        +bool Overwrite
        +string Input
    }
    
    class Extract {
        +Action(ExtractOptions options)
        -ExtractFile(FileInfo)
        -ExtractPkg(FileInfo)
        -ExtractTexDirectory(DirectoryInfo)
        -ExtractPkgDirectory(DirectoryInfo)
        -ExtractEntry(PackageEntry, string)
        -LoadTex(byte[], string)
        -ConvertToImageAndSave(ITex, string, bool)
    }
```

#### Extract Command Options

| Option | Short | Long | Description | Default |
|--------|-------|------|-------------|---------|
| Output directory | `-o` | `--output` | Directory where extracted files will be saved | `./output` |
| Ignore extensions | `-i` | `--ignoreexts` | File extensions to exclude from extraction | - |
| Only extensions | `-e` | `--onlyexts` | File extensions to exclusively include | - |
| TEX directory mode | `-t` | `--tex` | Convert all TEX files in the input directory | `false` |
| Single directory | `-s` | `--singledir` | Put all files in one directory instead of preserving structure | `false` |
| Recursive search | `-r` | `--recursive` | Search subdirectories for files to process | `false` |
| Copy project files | `-c` | `--copyproject` | Copy project.json and preview image | `false` |
| Use project name | `-n` | `--usename` | Use name from project.json for output folder | `false` |
| Skip TEX conversion | `--no-tex-convert` | - | Don't convert TEX files to images | `false` |
| Overwrite files | `--overwrite` | - | Overwrite existing files | `false` |

Sources: [RePKG/Command/Extract.cs:377-415]()

#### Extract Command Examples

Extract a PKG file to the default output directory:
```
repkg extract path/to/scene.pkg
```

Extract all PKG files in a directory and its subdirectories, copying project metadata:
```
repkg extract -c -r path/to/directory
```

Extract only TEX files from a PKG and convert them to images:
```
repkg extract -e tex -s path/to/scene.pkg
```

Convert all TEX files in a directory to images:
```
repkg extract -t path/to/directory
```

Sources: [README.md:41-56]()

### Info Command

The `info` command displays metadata about PKG and TEX files, including package entries and project information.

```mermaid
classDiagram
    class InfoOptions {
        +string Input
        +bool Sort
        +string SortBy
        +bool TexDirectory
        +string ProjectInfo
        +bool PrintEntries
        +string TitleFilter
    }
    
    class Info {
        +Action(InfoOptions options)
        -InfoFile(FileInfo)
        -InfoPkg(FileInfo, string)
        -InfoTex(FileInfo)
        -InfoPkgDirectory(DirectoryInfo)
        -InfoTexDirectory(DirectoryInfo)
        -GetProjectInfo(FileInfo)
        -MatchesFilter(dynamic)
    }
```

#### Info Command Options

| Option | Short | Long | Description | Default |
|--------|-------|------|-------------|---------|
| Sort entries | `-s` | `--sort` | Sort entries alphabetically | `false` |
| Sort by | `-b` | `--sortby` | Field to sort by (name, extension, size) | `name` |
| TEX directory mode | `-t` | `--tex` | Process all TEX files in the input directory | `false` |
| Project info | `-p` | `--projectinfo` | Keys to display from project.json | - |
| Print entries | `-e` | `--printentries` | List package entries | `false` |
| Title filter | - | `--title-filter` | Filter projects by title | - |

Sources: [RePKG/Command/Info.cs:181-204]()

#### Info Command Examples

Display information about a PKG file:
```
repkg info path/to/scene.pkg
```

Display entry list for a PKG file:
```
repkg info -e path/to/scene.pkg
```

Display project information from project.json:
```
repkg info -p title,author path/to/scene.pkg
```

Display all project information:
```
repkg info -p * path/to/scene.pkg
```

Sources: [README.md:30-38]()

### Interactive Mode

RePKG supports an interactive mode where you can execute multiple commands without restarting the application. This is activated by running:

```
repkg interactive
```

In this mode, you can type commands as you would on the command line, and they will be executed immediately.

```mermaid
flowchart TD
    Start["Start RePKG in interactive mode"] --> ReadCommand["Read command from console"]
    ReadCommand --> ParseCommand["Parse command"]
    ParseCommand --> ExecuteCommand["Execute command"]
    ExecuteCommand --> Exit{"Exit?"}
    Exit -- "Yes" --> End["End"]
    Exit -- "No" --> ReadCommand
```

Sources: [RePKG/Program.cs:33-48]()

## Command Processing Flow

The following diagram illustrates how RePKG processes commands internally:

```mermaid
flowchart TD
    Start["Program.Main()"] --> ParseArgs["Parse command line arguments"]
    ParseArgs --> CheckCommand{"Which command?"}
    
    CheckCommand -- "extract" --> ExtractCommand["Extract.Action()"]
    CheckCommand -- "info" --> InfoCommand["Info.Action()"]
    
    subgraph "Extract Command"
        ExtractCommand --> CheckInputType{"Input type?"}
        CheckInputType -- "File" --> ProcessFile["ExtractFile()"]
        CheckInputType -- "Directory" --> CheckMode{"Mode?"}
        CheckMode -- "Normal" --> ProcessPkgDir["ExtractPkgDirectory()"]
        CheckMode -- "TEX mode" --> ProcessTexDir["ExtractTexDirectory()"]
        
        ProcessFile --> FileExt{"File extension?"}
        FileExt -- ".pkg" --> ExtractPkg["ExtractPkg()"]
        FileExt -- ".tex" --> ConvertTex["LoadTex() and convert"]
        
        ExtractPkg --> FilterEntries["FilterEntries()"]
        FilterEntries --> ProcessEntries["Process each entry"]
        ProcessEntries --> SaveFiles["Save extracted files"]
        ProcessEntries --> ConvertTexFiles["Convert TEX files if enabled"]
    end
    
    subgraph "Info Command"
        InfoCommand --> CheckInfoInput{"Input type?"}
        CheckInfoInput -- "File" --> InfoFile["InfoFile()"]
        CheckInfoInput -- "Directory" --> InfoCheckMode{"Mode?"}
        InfoCheckMode -- "Normal" --> InfoPkgDir["InfoPkgDirectory()"]
        InfoCheckMode -- "TEX mode" --> InfoTexDir["InfoTexDirectory()"]
        
        InfoFile --> InfoFileExt{"File extension?"}
        InfoFileExt -- ".pkg" --> InfoPkg["InfoPkg()"]
        InfoFileExt -- ".tex" --> InfoTex["InfoTex()"]
        
        InfoPkg --> GetProjectMeta["GetProjectInfo()"]
        InfoPkg --> CheckFilter["MatchesFilter()"]
        InfoPkg --> DisplayInfo["Display package info"]
        InfoPkg --> CheckPrintEntries{"Print entries?"}
        CheckPrintEntries -- "Yes" --> ReadPackage["Read package"]
        ReadPackage --> SortEntries["Sort entries if needed"]
        SortEntries --> DisplayEntries["Display entries"]
    end
```

Sources: [RePKG/Program.cs:11-24](), [RePKG/Command/Extract.cs:39-77](), [RePKG/Command/Info.cs:25-57]()

## Extract Command Implementation

The extract command is the most frequently used command in RePKG. It handles:

1. Extracting PKG files (Wallpaper Engine packages)
2. Converting TEX files to standard image formats
3. Creating Wallpaper Engine projects from package contents

```mermaid
flowchart TD
    subgraph "Extract Command Implementation"
        Action["Extract.Action()"] --> ParseOptions["Parse and validate options"]
        ParseOptions --> CheckInputType{"Input type?"}
        CheckInputType -- "File" --> ExtractFile["ExtractFile()"]
        CheckInputType -- "Directory" --> CheckMode{"Mode?"}
        
        CheckMode -- "TEX Directory Mode" --> ExtractTexDir["ExtractTexDirectory()"]
        CheckMode -- "PKG Directory Mode" --> ExtractPkgDir["ExtractPkgDirectory()"]
        
        ExtractFile --> CheckFileType{"File type?"}
        CheckFileType -- "PKG File" --> ExtractPkg["ExtractPkg()"]
        CheckFileType -- "TEX File" --> LoadAndConvertTex["LoadTex() and convert"]
        
        ExtractPkg --> ReadPkg["Read package using PackageReader"]
        ReadPkg --> FilterEntries["FilterEntries() based on extensions"]
        FilterEntries --> ProcessEntries["ExtractEntry() for each entry"]
        ProcessEntries --> CopyProjectFiles["Copy project files if enabled"]
        
        ExtractEntry["ExtractEntry()"] --> SaveFile["Save raw file"]
        SaveFile --> CheckTex{"Is TEX and conversion enabled?"}
        CheckTex -- "Yes" --> ConvertTextureFile["Convert TEX to image"]
        
        LoadTex["LoadTex()"] --> ReadTexFile["Read TEX file with TexReader"]
        ConvertToImageAndSave["ConvertToImageAndSave()"] --> GetFormat["Get output format"]
        GetFormat --> ConvertTexture["Convert using TexToImageConverter"]
        ConvertTexture --> SaveImage["Save converted image"]
    end
```

Sources: [RePKG/Command/Extract.cs:39-77](), [RePKG/Command/Extract.cs:153-182](), [RePKG/Command/Extract.cs:184-220](), [RePKG/Command/Extract.cs:257-301](), [RePKG/Command/Extract.cs:340-361](), [RePKG/Command/Extract.cs:363-374]()

## Info Command Implementation

The info command allows users to inspect and analyze package and texture files without extracting them.

```mermaid
flowchart TD
    subgraph "Info Command Implementation"
        Action["Info.Action()"] --> ParseOptions["Parse options"]
        ParseOptions --> SetupProjectInfo["Set up project info filters"]
        SetupProjectInfo --> CheckInputType{"Input type?"}
        
        CheckInputType -- "File" --> InfoFile["InfoFile()"]
        CheckInputType -- "Directory" --> CheckMode{"Mode?"}
        
        CheckMode -- "TEX Directory Mode" --> InfoTexDir["InfoTexDirectory()"]
        CheckMode -- "PKG Directory Mode" --> InfoPkgDir["InfoPkgDirectory()"]
        
        InfoFile --> CheckFileType{"File type?"}
        CheckFileType -- "PKG File" --> InfoPkg["InfoPkg()"]
        CheckFileType -- "TEX File" --> InfoTex["InfoTex()"]
        
        InfoPkg --> GetProjectMeta["GetProjectInfo()"]
        GetProjectMeta --> ApplyFilter["MatchesFilter()"]
        ApplyFilter -- "Matches" --> DisplayInfo["Display package info"]
        DisplayInfo --> CheckPrintEntries{"Print entries?"}
        
        CheckPrintEntries -- "Yes" --> ReadPkg["Read package"]
        ReadPkg --> ApplySorting["Apply sorting if enabled"]
        ApplySorting --> PrintEntries["Print entry details"]
    end
```

Sources: [RePKG/Command/Info.cs:25-57](), [RePKG/Command/Info.cs:76-84](), [RePKG/Command/Info.cs:86-146]()

## Command Processing Architecture

The following diagram shows how the command-line interface integrates with the rest of the RePKG system:

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Program.Main()"]
        Interactive["Interactive Console"]
    end
    
    subgraph "Command Processing Layer"
        Parser["CommandLineParser"]
        ExtractHandler["Extract.Action()"]
        InfoHandler["Info.Action()"]
    end
    
    subgraph "Core Processing Layer"
        PackageReader["PackageReader"]
        TexReader["TexReader"]
        TexConverter["TexToImageConverter"]
        TexJsonInfoGenerator["TexJsonInfoGenerator"]
    end
    
    subgraph "Data Model Layer"
        Package["Package"]
        PackageEntry["PackageEntry"]
        Tex["ITex"]
        TexImage["ITexImage"]
        TexMipmap["ITexMipmap"]
    end
    
    CLI --> Parser
    Interactive --> Parser
    Parser --> ExtractHandler
    Parser --> InfoHandler
    
    ExtractHandler --> PackageReader
    ExtractHandler --> TexReader
    ExtractHandler --> TexConverter
    
    InfoHandler --> PackageReader
    InfoHandler --> TexJsonInfoGenerator
    
    PackageReader --> Package
    Package --> PackageEntry
    TexReader --> Tex
    Tex --> TexImage
    TexImage --> TexMipmap
```

Sources: [RePKG/Program.cs:11-24](), [RePKG/Command/Extract.cs:25-37](), [RePKG/Command/Info.cs:18-23]()

## Common Usage Patterns

The following table summarizes the most common usage patterns for the RePKG command-line interface:

| Scenario | Command | Description |
|----------|---------|-------------|
| Simple extraction | `repkg extract file.pkg` | Extract a PKG file and convert its TEX files to the default output directory |
| Batch extraction | `repkg extract -r directory` | Extract all PKG files in a directory and its subdirectories |
| Wallpaper Engine project creation | `repkg extract -c -n file.pkg` | Extract a PKG file and copy project files, using the project name for the output folder |
| TEX conversion | `repkg extract -t directory` | Convert all TEX files in a directory to images |
| Package inspection | `repkg info -e file.pkg` | Display information about a PKG file and list its entries |
| Multiple commands | `repkg interactive` | Enter interactive mode to execute multiple commands in sequence |

Sources: [README.md:41-56]()

## Error Handling

The command-line interface includes basic error handling for common issues:

1. Input file or directory does not exist
2. Unsupported file types
3. Errors during extraction or TEX conversion
4. Termination via Ctrl+C

When errors occur during processing, they are typically displayed to the console with contextual information.

Sources: [RePKG/Program.cs:26-31](), [RePKG/Command/Extract.cs:119-123]()

---

