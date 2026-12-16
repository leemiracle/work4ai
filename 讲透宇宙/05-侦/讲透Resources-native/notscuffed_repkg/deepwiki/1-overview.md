<!-- source: DeepWiki mcp.deepwiki.com · repo notscuffed/repkg · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Publish.bat](Publish.bat)
- [README.md](README.md)
- [RePKG.Application/Constants.cs](RePKG.Application/Constants.cs)
- [RePKG.Application/RePKG.Application.csproj](RePKG.Application/RePKG.Application.csproj)
- [RePKG.Core/RePKG.Core.csproj](RePKG.Core/RePKG.Core.csproj)
- [RePKG/Program.cs](RePKG/Program.cs)
- [RePKG/RePKG.csproj](RePKG/RePKG.csproj)

</details>



RePKG is a command-line tool designed for unpacking Wallpaper Engine PKG files and converting TEX files to standard image formats. This document provides a high-level understanding of the tool's purpose, architecture, and core functionality.

For detailed information about using the command-line interface, see [Command-Line Interface](#2). For specifics on package processing, see [Package Processing](#3), and for texture handling, see [Texture Processing](#4).

## Purpose and Capabilities

RePKG allows users to:

- Extract content from PKG files (Wallpaper Engine's package format)
- Convert TEX files to standard image formats (PNG, GIF, MP4)
- Convert PKG files into complete Wallpaper Engine projects
- Display detailed information about PKG and TEX files

The tool is particularly useful for creators and modders working with Wallpaper Engine content who need to extract, examine, or modify assets.

Sources: [README.md:1-13]()

## System Architecture

RePKG follows a layered architecture with clear separation of concerns between different components:

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface<br>(Program.cs)"]
    end

    subgraph "Command Layer"
        EXTRACT["Extract Command"]
        INFO["Info Command"]
    end

    subgraph "Application Layer"
        PKG_PROC["Package Processing"]
        TEX_PROC["Texture Processing"]
        CONVERTER["Format Conversion"]
    end

    subgraph "Core Layer"
        DATA_MODELS["Data Models<br>(Tex, Package)"]
        CONSTANTS["System Constants"]
    end

    CLI --> EXTRACT
    CLI --> INFO
    EXTRACT --> PKG_PROC
    EXTRACT --> TEX_PROC
    EXTRACT --> CONVERTER
    INFO --> PKG_PROC
    INFO --> TEX_PROC
    PKG_PROC --> DATA_MODELS
    TEX_PROC --> DATA_MODELS
    CONVERTER --> DATA_MODELS
    TEX_PROC --> CONSTANTS
```

Sources: [RePKG/Program.cs:11-24](), [README.md:14-38]()

## Project Structure

The solution consists of three main projects:

```mermaid
graph TD
    CLI["RePKG<br>(Executable)"] --> APP["RePKG.Application<br>(Business Logic)"]
    APP --> CORE["RePKG.Core<br>(Data Structures)"]
    
    subgraph "External Dependencies"
        CLI_DEP["CommandLineParser"]
        APP_DEP1["K4os.Compression.LZ4"]
        APP_DEP2["Newtonsoft.Json"]
        APP_DEP3["SixLabors.ImageSharp"]
        APP_DEP4["System.Drawing.Common"]
    end
    
    CLI --> CLI_DEP
    APP --> APP_DEP1
    APP --> APP_DEP2
    APP --> APP_DEP3
    APP --> APP_DEP4
```

| Project | Primary Responsibility |
|---------|------------------------|
| RePKG   | Command-line interface, argument parsing, and user interaction |
| RePKG.Application | Core functionality including package and texture processing, conversion logic |
| RePKG.Core | Fundamental data structures, interfaces, and constants |

Sources: [RePKG/RePKG.csproj:1-26](), [RePKG.Application/RePKG.Application.csproj:1-18](), [RePKG.Core/RePKG.Core.csproj:1-8]()

## Command Flow

The tool operates through a command-based interface that processes user input and routes it to the appropriate functionality:

```mermaid
sequenceDiagram
    participant User
    participant Program as "Program.cs"
    participant Parser as "CommandLineParser"
    participant Extract as "Extract Command"
    participant Info as "Info Command"
    participant Handlers as "Processing Handlers"

    User->>Program: Execute with arguments
    Program->>Parser: Parse arguments
    
    alt Extract command
        Parser->>Extract: Process ExtractOptions
        Extract->>Handlers: Process files
        Handlers-->>Extract: Operation results
        Extract-->>User: Extracted files/messages
    else Info command
        Parser->>Info: Process InfoOptions
        Info->>Handlers: Retrieve information
        Handlers-->>Info: File information
        Info-->>User: Display information
    end
```

Sources: [RePKG/Program.cs:11-24](), [README.md:14-38]()

## Core Components

### Command-Line Interface

RePKG provides two main commands:

1. **Extract Command**: Extracts content from PKG files and/or converts TEX files
   - Supports multiple options for output location, file filtering, recursive processing, etc.
   - Can generate complete Wallpaper Engine projects with project.json and preview files

2. **Info Command**: Displays information about PKG and TEX files
   - Shows details about file structure, content, and metadata
   - Provides sorting and filtering options
   - Can extract specific project information

The tool also supports an interactive mode where users can input commands repeatedly.

Sources: [README.md:14-38](), [RePKG/Program.cs:33-48]()

### Package and Texture Processing

The application's core functionality centers around processing two key file types:

```mermaid
graph LR
    subgraph "Package Processing"
        PKG["PKG File"] --> PKG_READER["Package Reader"]
        PKG_READER --> PKG_ENTRIES["Package Entries"]
        PKG_ENTRIES --> EXTRACT["Entry Extraction"]
    end

    subgraph "Texture Processing"
        TEX["TEX File"] --> TEX_READER["Texture Reader"]
        TEX_READER --> TEX_DATA["Texture Data Model"]
        TEX_DATA --> CONVERTER["Format Converter"]
        CONVERTER --> OUT["PNG/GIF/MP4"]
    end

    PKG_ENTRIES -.-> TEX
```

Package processing handles the extraction of content from PKG files, while texture processing deals with reading TEX files and converting them to standard image formats. These components work together, as PKG files often contain TEX files that need processing.

The system enforces safety limits when processing potentially large files, as defined in the Constants class:

- Maximum frame count: 100,000
- Maximum image count: 100
- Maximum mipmap count: 32
- Maximum mipmap byte size: 250 MB

Sources: [README.md:1-13](), [RePKG.Application/Constants.cs:1-10]()

## Use Cases

### Basic PKG Extraction

```
repkg extract path/to/scene.pkg
```

This extracts a PKG file, automatically converting any TEX files to images in the process.

### Batch Project Creation

```
repkg extract -c path/to/workshop/content
```

This recursively searches for PKG files and converts them into Wallpaper Engine projects, copying project.json and preview files.

### Texture Conversion Only

```
repkg extract -t path/to/tex/files
```

This converts all TEX files in a directory to standard image formats without requiring a PKG file.

### File Information Display

```
repkg info -p * -e path/to/pkg/file
```

This displays all project information and lists all entries contained in the PKG file.

Sources: [README.md:40-56]()

## Development and Distribution

The repository includes a Publish.bat script that:
1. Builds the solution in Release configuration
2. Uses ILRepack to merge all dependencies into a single executable
3. Creates a ZIP archive of the final output

This produces a standalone application that can be easily distributed and used without installation.

Sources: [Publish.bat:1-18]()

---

RePKG implements a clean separation of concerns through its layered architecture, making the codebase maintainable and extensible. The command-line interface provides a flexible way to interact with the core functionality, while the underlying processing components handle the complexities of working with Wallpaper Engine's file formats.

---

