# Page: Overview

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Publish.bat](Publish.bat)
- [README.md](README.md)
- [RePKG.Application/Constants.cs](RePKG.Application/Constants.cs)
- [RePKG.Application/RePKG.Application.csproj](RePKG.Application/RePKG.Application.csproj)
- [RePKG.Core/RePKG.Core.csproj](RePKG.Core/RePKG.Core.csproj)
- [RePKG.Tests/RePKG.Tests.csproj](RePKG.Tests/RePKG.Tests.csproj)
- [RePKG/RePKG.csproj](RePKG/RePKG.csproj)
- [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)

</details>



## Purpose and Scope
This page details the organization of the RePKG codebase, explaining the relationship between the main projects and their responsibilities. It provides a technical overview of how the solution is structured, the dependencies between projects, and their target frameworks.

For information about the architectural patterns used in the system and how data flows through components, see [Architecture](#1.2).

## Solution Overview

The RePKG solution is organized into a layered architecture consisting of four main projects, each with specific responsibilities:

### Solution Projects Diagram

```mermaid
graph TD
    REPKG["RePKG (.NET Framework 4.7.2)"]
    APP["RePKG.Application (.NET Standard 2.0)"]
    CORE["RePKG.Core (.NET Standard 2.0)"]
    TESTS["RePKG.Tests (.NET Framework 4.7.2)"]
    
    REPKG -->|"references"| APP
    REPKG -->|"references"| CORE
    APP -->|"references"| CORE
    TESTS -->|"references"| APP
```

Sources: [RePKG/RePKG.csproj:10-13](), [RePKG.Application/RePKG.Application.csproj:8-10](), [RePKG.Tests/RePKG.Tests.csproj:14-16]()

## Project Responsibilities

### RePKG Project
The `RePKG` project is the main executable that provides the command-line interface. It handles parsing of command-line arguments and routes commands to the appropriate handlers in the application layer.

**Target Framework**: .NET Framework 4.7.2

**Main responsibilities**:
- Parsing command-line arguments using CommandLineParser
- Routing to Extract and Info commands
- Providing user feedback through console output

**External dependencies**:
- CommandLineParser: Handles command-line argument parsing
- Microsoft.CSharp: Provides dynamic language support

Sources: [RePKG/RePKG.csproj:1-26]()

### RePKG.Application Project
The `RePKG.Application` project contains the business logic and core implementation of PKG unpacking and TEX conversion. It implements the interfaces defined in RePKG.Core and contains the actual processing logic.

**Target Framework**: .NET Standard 2.0

**Main responsibilities**:
- Package reading and extraction (PackageReader)
- Texture reading and conversion (TexReader)
- Format conversion (TexToImageConverter)
- File I/O operations

**External dependencies**:
- K4os.Compression.LZ4: Used for LZ4 decompression of mipmaps
- Newtonsoft.Json: Handles JSON serialization/deserialization for project metadata
- SixLabors.ImageSharp: Provides image processing capabilities
- System.Drawing.Common: Used for image handling

Sources: [RePKG.Application/RePKG.Application.csproj:1-18](), [RePKG.Application/Constants.cs:1-10]()

### RePKG.Core Project
The `RePKG.Core` project defines the fundamental data structures and interfaces used throughout the application. It serves as the domain model layer.

**Target Framework**: .NET Standard 2.0

**Main responsibilities**:
- Defining interfaces for package and texture data models (ITex, ITexHeader, etc.)
- Defining interfaces for readers and writers
- Providing enumerations and constant values

Sources: [RePKG.Core/RePKG.Core.csproj:1-8]()

### RePKG.Tests Project
The `RePKG.Tests` project contains unit tests for the application functionality.

**Target Framework**: .NET Framework 4.7.2

**Main responsibilities**:
- Testing the functionality of package reading and extraction
- Testing texture reading and conversion
- Ensuring correctness of implementations

**External dependencies**:
- NUnit: Testing framework
- NUnit3TestAdapter: Visual Studio test adapter
- Microsoft.NET.Test.Sdk: Testing infrastructure

Sources: [RePKG.Tests/RePKG.Tests.csproj:1-17]()

## External Dependencies

The following table lists the external dependencies used by each project:

| Dependency | Version | Used By | Purpose |
|------------|---------|---------|---------|
| CommandLineParser | 2.9.1 | RePKG | Parsing command-line arguments |
| Microsoft.CSharp | - | RePKG | Dynamic language features |
| K4os.Compression.LZ4 | 1.3.8 | RePKG.Application | LZ4 compression/decompression |
| Newtonsoft.Json | 13.0.3 | RePKG.Application | JSON serialization/deserialization |
| SixLabors.ImageSharp | 2.1.9 | RePKG.Application | Image processing |
| System.Drawing.Common | 9.0.0 | RePKG.Application | Image handling |
| NUnit | 3.14.0 | RePKG.Tests | Unit testing framework |
| NUnit3TestAdapter | 4.6.0 | RePKG.Tests | Visual Studio test adapter |
| Microsoft.NET.Test.Sdk | 17.12.0 | RePKG.Tests | Testing infrastructure |

Sources: [RePKG/RePKG.csproj:15-21](), [RePKG.Application/RePKG.Application.csproj:12-17](), [RePKG.Tests/RePKG.Tests.csproj:8-12](), [THIRD-PARTY-NOTICES.txt:1-9]()

## Component Interaction Diagram

The following diagram illustrates how the key components in the codebase interact with each other, showing the flow from command-line input to actual processing:

```mermaid
graph TD
    CLI["Command-Line Interface (RePKG.exe)"]
    CMD["CommandLineParser"]
    EXT["Extract Command Handler"]
    INFO["Info Command Handler"]
    PKG_READER["PackageReader"]
    TEX_READER["TexReader"]
    CONVERTER["TexToImageConverter"]
    
    CLI -->|"parses arguments using"| CMD
    CMD -->|"routes to"| EXT
    CMD -->|"routes to"| INFO
    EXT -->|"extracts packages with"| PKG_READER
    EXT -->|"reads textures with"| TEX_READER
    EXT -->|"converts textures using"| CONVERTER
    INFO -->|"reads packages with"| PKG_READER
    INFO -->|"gets info from"| TEX_READER
```

Sources: [README.md:14-38]()

## Build and Deployment

The solution includes a `Publish.bat` script that handles the build and deployment process:

```mermaid
graph LR
    BUILD["Build in Release Mode"]
    MERGE["Merge assemblies (ILRepack)"]
    PACKAGE["Create ZIP package"]
    
    BUILD -->|"produces assemblies"| MERGE
    MERGE -->|"produces single EXE"| PACKAGE
```

The script performs these key operations:
1. Cleans the output directory
2. Builds the solution in Release configuration
3. Uses ILRepack to merge all DLLs into a single executable
4. Packages the executable into a ZIP file for distribution

The resulting executable is a self-contained application that can be distributed without dependencies.

Sources: [Publish.bat:1-18]()

## Directory Structure

The repository follows a standard .NET solution structure with the following organization:

```
repkg/
├── RePKG/                   # Main executable project
├── RePKG.Application/       # Business logic implementation
├── RePKG.Core/              # Domain models and interfaces
├── RePKG.Tests/             # Unit tests
│   ├── Output/              # Test output (ignored by git)
│   ├── TestTextures/        # Test texture files (ignored by git)
│   └── TestTexturesValidated/ # Validated test results (ignored by git)
├── Publish/                 # Build output directory (ignored by git)
├── Publish.bat              # Build and packaging script
└── THIRD-PARTY-NOTICES.txt  # Third-party licenses
```

Sources: [.gitignore:1-9]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Publish.bat](Publish.bat)
- [README.md](README.md)
- [RePKG.Application/Constants.cs](RePKG.Application/Constants.cs)
- [RePKG.Application/RePKG.Application.csproj](RePKG.Application/RePKG.Application.csproj)
- [RePKG.Core/RePKG.Core.csproj](RePKG.Core/RePKG.Core.csproj)
- [RePKG/Command/Extract.cs](RePKG/Command/Extract.cs)
- [RePKG/Command/Info.cs](RePKG/Command/Info.cs)
- [RePKG/Program.cs](RePKG/Program.cs)
- [RePKG/RePKG.csproj](RePKG/RePKG.csproj)

</details>



This page describes the architectural organization of the RePKG system, explaining the component structure, interactions between subsystems, and data flow within the application. For information about the specific project structure and file organization, see [Project Structure](#1.1).

## High-Level Architecture

RePKG follows a layered architecture with clear separation of concerns between components. The system is organized into three main layers:

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface (Program.cs)"]
    end

    subgraph "Application Layer"
        CMD["Command Handlers (Extract.cs, Info.cs)"]
        CONV["Converters"]
    end

    subgraph "Core Layer"
        PKG_PROC["Package Processing"]
        TEX_PROC["Texture Processing"]
        DS["Data Structures"]
    end

    CLI --> CMD
    CMD --> PKG_PROC
    CMD --> TEX_PROC
    TEX_PROC --> CONV
    PKG_PROC --> DS
    TEX_PROC --> DS
```

Sources: [RePKG/Program.cs:11-24](), [RePKG/Command/Extract.cs:18-37](), [RePKG/Command/Info.cs:14-23]()

1. **User Interface Layer**: Provides the command-line interface for users to interact with the system.
2. **Application Layer**: Contains the business logic for processing commands and performing operations.
3. **Core Layer**: Contains fundamental data structures, interfaces, and low-level processing functions.

## System Components

The following diagram shows the main components and their relationships:

```mermaid
classDiagram
    class Program {
        +Main(args)
        +InteractiveConsole()
    }
    
    class Extract {
        +Action(ExtractOptions)
        -ExtractPkg(FileInfo)
        -ExtractEntry(PackageEntry)
        -LoadTex(byte[], string)
        -ConvertToImageAndSave(ITex, string, bool)
    }
    
    class Info {
        +Action(InfoOptions)
        -InfoPkg(FileInfo, string)
        -InfoTex(FileInfo)
    }
    
    class PackageReader {
        +ReadFrom(BinaryReader)
    }
    
    class TexReader {
        +ReadFrom(BinaryReader)
    }
    
    class TexToImageConverter {
        +ConvertToImage(ITex)
        +GetConvertedFormat(ITex)
    }
    
    Program --> Extract
    Program --> Info
    Extract --> PackageReader
    Extract --> TexReader
    Extract --> TexToImageConverter
    Info --> PackageReader
```

Sources: [RePKG/Program.cs:7-50](), [RePKG/Command/Extract.cs:18-375](), [RePKG/Command/Info.cs:14-178]()

## Command Processing Flow

The following sequence diagram illustrates how commands are processed in the system:

```mermaid
sequenceDiagram
    participant User
    participant Program as "Program"
    participant Parser as "CommandLineParser"
    participant ExtractCommand as "Extract"
    participant InfoCommand as "Info"
    participant PkgReader as "PackageReader"
    participant TexReader as "TexReader"
    participant Converter as "TexToImageConverter"
    
    User->>Program: Execute with arguments
    Program->>Parser: Parse arguments
    
    alt extract command
        Parser->>ExtractCommand: ExtractOptions
        ExtractCommand->>PkgReader: ReadFrom(reader)
        PkgReader-->>ExtractCommand: Package data
        
        loop For each entry
            ExtractCommand->>ExtractCommand: ExtractEntry(entry)
            
            alt if TEX file
                ExtractCommand->>TexReader: ReadFrom(reader)
                TexReader-->>ExtractCommand: Texture data
                ExtractCommand->>Converter: ConvertToImage(tex)
                Converter-->>ExtractCommand: Converted image
            end
        end
        
        ExtractCommand-->>User: Extracted files
    else info command
        Parser->>InfoCommand: InfoOptions
        InfoCommand->>PkgReader: ReadFrom(reader)
        PkgReader-->>InfoCommand: Package data
        InfoCommand-->>User: Display information
    end
```

Sources: [RePKG/Program.cs:11-24](), [RePKG/Command/Extract.cs:39-102](), [RePKG/Command/Info.cs:25-57]()

## Texture Processing Pipeline

A significant part of the system is dedicated to processing texture files. The pipeline for reading and converting textures is illustrated below:

```mermaid
graph LR
    subgraph "Input"
        TEX_FILE["TEX File"]
    end
    
    subgraph "Reading"
        TEX_READER["TexReader"]
        TEX_HEADER["TexHeaderReader"]
        TEX_IMG_CONTAINER["TexImageContainerReader"]
        TEX_FRAME_INFO["TexFrameInfoContainerReader"]
    end
    
    subgraph "Processing"
        TEX_IMG["TexImageReader"]
        TEX_MIPMAP["TexMipmapDecompressor"]
    end
    
    subgraph "Conversion"
        CONVERTER["TexToImageConverter"]
    end
    
    subgraph "Output"
        PNG["PNG"]
        GIF["GIF"]
        MP4["MP4"]
    end
    
    TEX_FILE --> TEX_READER
    TEX_READER --> TEX_HEADER
    TEX_READER --> TEX_IMG_CONTAINER
    TEX_READER --> TEX_FRAME_INFO
    TEX_IMG_CONTAINER --> TEX_IMG
    TEX_IMG --> TEX_MIPMAP
    TEX_READER --> CONVERTER
    CONVERTER --> PNG
    CONVERTER --> GIF
    CONVERTER --> MP4
```

Sources: [RePKG/Command/Extract.cs:340-374]()

## Package Processing Flow

For package files (PKG), the processing flow is as follows:

```mermaid
graph TD
    subgraph "Input"
        PKG_FILE["PKG File"]
    end
    
    subgraph "Reading"
        PKG_READER["PackageReader"]
        FILTER["Filter Entries"]
    end
    
    subgraph "Processing"
        EXTRACT_ENTRIES["Extract Entries"]
        PROCESS_TEX["Process TEX Files"]
        PROCESS_OTHER["Process Other Files"]
    end
    
    subgraph "Output"
        SAVE_TEX["Save as Images"]
        SAVE_OTHER["Save Raw Files"]
    end
    
    PKG_FILE --> PKG_READER
    PKG_READER --> FILTER
    FILTER --> EXTRACT_ENTRIES
    EXTRACT_ENTRIES --> PROCESS_TEX
    EXTRACT_ENTRIES --> PROCESS_OTHER
    PROCESS_TEX --> SAVE_TEX
    PROCESS_OTHER --> SAVE_OTHER
```

Sources: [RePKG/Command/Extract.cs:184-301]()

## Command-Line Arguments Processing

The system uses CommandLineParser to handle command-line arguments and route them to the appropriate handlers:

```mermaid
graph TD
    subgraph "Command-Line Arguments"
        ARGS["User Input"]
    end
    
    subgraph "Parser"
        CMD_PARSER["CommandLineParser"]
    end
    
    subgraph "Command Options"
        EXTRACT_OPT["ExtractOptions"]
        INFO_OPT["InfoOptions"]
    end
    
    subgraph "Command Handlers"
        EXTRACT["Extract.Action()"]
        INFO["Info.Action()"]
    end
    
    ARGS --> CMD_PARSER
    CMD_PARSER --> EXTRACT_OPT
    CMD_PARSER --> INFO_OPT
    EXTRACT_OPT --> EXTRACT
    INFO_OPT --> INFO
```

Sources: [RePKG/Program.cs:11-24](), [RePKG/Command/Extract.cs:377-415](), [RePKG/Command/Info.cs:181-204]()

## Dependencies and External Libraries

RePKG relies on several external libraries to perform its functions:

| Library | Purpose |
|---------|---------|
| CommandLineParser | Parsing command-line arguments |
| Newtonsoft.Json | JSON processing for project files |
| SixLabors.ImageSharp | Image processing and conversion |
| K4os.Compression.LZ4 | LZ4 compression/decompression |

Sources: [RePKG/RePKG.csproj:10-21](), [RePKG.Application/RePKG.Application.csproj:8-17]()

## Design Patterns

The RePKG codebase implements several design patterns:

1. **Command Pattern**: Used for implementing the different command handlers (Extract, Info).
2. **Factory Pattern**: For creating readers and converters for different file types.
3. **Strategy Pattern**: For handling different texture formats and conversion strategies.

## Conclusion

The architecture of RePKG follows a clean, layered approach with clear separation of concerns. The command-line interface interacts with command handlers, which in turn use core components to process files. The system is designed to be modular and extensible, allowing for the addition of new file formats and processing capabilities.

The key strength of the architecture is its pipeline-based approach to file processing, which allows for flexible handling of different file types and formats while maintaining a consistent interface for users.

---

# Page: Command-Line Interface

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

# Page: Extract Command

# Extract Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Publish.bat](Publish.bat)
- [README.md](README.md)
- [RePKG.Application/Constants.cs](RePKG.Application/Constants.cs)
- [RePKG.Core/RePKG.Core.csproj](RePKG.Core/RePKG.Core.csproj)
- [RePKG/Command/Extract.cs](RePKG/Command/Extract.cs)
- [RePKG/Command/Info.cs](RePKG/Command/Info.cs)

</details>



The Extract Command is a core feature of RePKG that enables users to extract content from Wallpaper Engine package files (PKG) and convert Texture files (TEX) to standard image formats. This document details the functionality, options, and workflow of this command. For information about viewing metadata without extracting, see [Info Command](#2.2).

## Purpose and Scope

The Extract Command serves several key functions:
- Extracting contents from PKG files
- Converting TEX files to standard image formats (PNG, GIF, etc.)
- Processing directories containing multiple PKG or TEX files
- Creating Wallpaper Engine projects from extracted files

## Command Syntax and Options

The basic syntax for the extract command is:

```
repkg extract [options] <input>
```

Where `<input>` can be a file (PKG or TEX) or a directory.

### Available Options

| Option | Short Form | Description |
|--------|------------|-------------|
| --output | -o | Specifies the output directory (default: ./output) |
| --ignoreexts | -i | Don't extract files with specified extensions (comma-separated) |
| --onlyexts | -e | Only extract files with specified extensions (comma-separated) |
| --tex | -t | Convert all TEX files from the specified directory |
| --singledir | -s | Extract all files to a single directory instead of maintaining paths |
| --recursive | -r | Search recursively in all subfolders |
| --copyproject | -c | Copy project.json and preview image from PKG directory |
| --usename | -n | Use name from project.json as output folder name instead of ID |
| --no-tex-convert | | Don't convert TEX files to images when extracting PKG |
| --overwrite | | Overwrite existing files |

Sources: [RePKG/Command/Extract.cs:377-414]()

## Extract Command Workflow

The Extract Command follows different workflows depending on the input and options provided:

```mermaid
flowchart TD
    Start["Extract Command"] --> CheckInput["Check Input Path"]
    CheckInput -->|"File"| FileType["Determine File Type"]
    CheckInput -->|"Directory"| DirMode["Check Directory Mode"]
    
    FileType -->|"PKG File"| ExtractPkg["Extract PKG File"]
    FileType -->|"TEX File"| ConvertTex["Convert TEX File"]
    FileType -->|"Other"| Error["Show Error Message"]
    
    DirMode -->|"TexDirectory=true"| FindTexFiles["Find TEX Files"]
    DirMode -->|"TexDirectory=false"| FindPkgFiles["Find PKG Files"]
    
    FindTexFiles --> ProcessTexFiles["Process TEX Files"]
    FindPkgFiles --> ProcessPkgFiles["Process PKG Files"]
    
    ExtractPkg --> FilterEntries["Filter Entries"]
    FilterEntries --> ProcessEntries["Process Entries"]
    
    ProcessEntries -->|"For each entry"| SaveRaw["Save Raw File"]
    SaveRaw -->|"If TEX & !NoTexConvert"| ConvertTexEntry["Convert to Image"]
    
    ConvertTex --> ReadTex["Read TEX Data"]
    ReadTex --> ToImage["Convert to Image"]
    ToImage --> SaveImage["Save Image"]
    ToImage --> SaveMeta["Save JSON Metadata"]
```

Sources: [RePKG/Command/Extract.cs:39-77]()

## Processing Files

### PKG File Extraction

When extracting a PKG file, the command:
1. Reads the PKG file using the PackageReader component
2. Optionally filters entries based on extension criteria
3. Extracts each entry to the output directory
4. Optionally converts TEX entries to images
5. Optionally copies project.json and preview images

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Extract" as Extract
    participant "PackageReader" as PkgReader
    participant "TexReader" as TexReader
    participant "TexToImageConverter" as Converter
    
    User->>Extract: "extract pkg_file.pkg"
    Extract->>PkgReader: "ReadFrom(binary_reader)"
    PkgReader-->>Extract: "Package object"
    
    Extract->>Extract: "FilterEntries()"
    
    loop "For each entry"
        Extract->>Extract: "ExtractEntry()"
        Extract->>Extract: "Create output directories"
        Extract->>Extract: "Save raw file"
        
        alt "Entry is TEX & !NoTexConvert"
            Extract->>TexReader: "ReadFrom(entry_bytes)"
            TexReader-->>Extract: "ITex object"
            Extract->>Converter: "ConvertToImage(tex)"
            Converter-->>Extract: "Image result"
            Extract->>Extract: "Save image"
            Extract->>Extract: "Save TEX JSON info"
        end
    end
    
    alt "CopyProject=true"
        Extract->>Extract: "Copy project.json and preview"
    end
    
    Extract-->>User: "Extraction complete"
```

Sources: [RePKG/Command/Extract.cs:184-220](), [RePKG/Command/Extract.cs:258-301]()

### TEX File Conversion

When processing a TEX file, the command:
1. Reads the TEX file data
2. Converts it to an appropriate image format
3. Saves the converted image and JSON metadata

The conversion process handles different texture types including static images, GIFs, and video textures.

Sources: [RePKG/Command/Extract.cs:153-179](), [RePKG/Command/Extract.cs:340-361](), [RePKG/Command/Extract.cs:363-374]()

## Processing Directories

### TEX Directory Processing

When using the `-t` option to process a directory containing TEX files:
1. The command scans the specified directory for .tex files
2. Loads each TEX file and converts it to an appropriate image format
3. Saves both the image file and JSON metadata

```mermaid
flowchart TD
    ExtractTexDir["ExtractTexDirectory()"] --> CreateOutput["Create Output Directory"]
    CreateOutput --> EnumerateFiles["Enumerate TEX Files"]
    EnumerateFiles -->|"For each .tex file"| LoadTex["Load TEX Data"]
    LoadTex --> ConvertToImage["Convert to Image"]
    ConvertToImage --> SaveImage["Save Image"]
    ConvertToImage --> GenerateJsonInfo["Generate TEX JSON Info"]
    GenerateJsonInfo --> SaveJsonInfo["Save JSON Info"]
```

Sources: [RePKG/Command/Extract.cs:91-125]()

### PKG Directory Processing

When processing a directory containing PKG files:
1. The command locates PKG files based on directory structure and recursive flag
2. For each PKG file, it performs the standard PKG extraction process
3. Output directories are structured based on the input organization

Sources: [RePKG/Command/Extract.cs:127-151]()

## Filtering Entries

The Extract Command provides options to filter which files are extracted:

1. Using `-i` (ignoreexts): Skips files with specified extensions
2. Using `-e` (onlyexts): Only extracts files with specified extensions

The filtering logic is implemented in the `FilterEntries` method which applies the extension filters to the package entries.

```mermaid
flowchart TD
    FilterEntries["FilterEntries()"] --> CheckFilters["Check Filter Options"]
    
    CheckFilters -->|"IgnoreExts specified"| SkipExts["Skip Files with\nSpecified Extensions"]
    CheckFilters -->|"OnlyExts specified"| KeepExts["Keep Files with\nSpecified Extensions"]
    CheckFilters -->|"No filters"| ReturnAll["Return All Entries"]
    
    SkipExts --> Return["Return Filtered Entries"]
    KeepExts --> Return
    ReturnAll --> Return
```

Sources: [RePKG/Command/Extract.cs:238-255]()

## Key Components

The Extract Command relies on several core components:

1. **PackageReader**: Reads and parses PKG files
2. **TexReader**: Reads and parses TEX files
3. **TexToImageConverter**: Converts TEX data to standard image formats
4. **TexJsonInfoGenerator**: Generates JSON metadata for TEX files

These components are initialized once and reused throughout the extraction process:

```mermaid
classDiagram
    class "Extract" {
        -ExtractOptions _options
        -string[] _skipExtArray
        -string[] _onlyExtArray
        -ITexReader _texReader
        -ITexJsonInfoGenerator _texJsonInfoGenerator
        -IPackageReader _packageReader
        -TexToImageConverter _texToImageConverter
        +Action(ExtractOptions)
        -ExtractFile(FileInfo)
        -ExtractPkg(FileInfo)
        -ExtractTexDirectory(DirectoryInfo)
        -ExtractPkgDirectory(DirectoryInfo)
        -FilterEntries(IEnumerable~PackageEntry~)
        -ExtractEntry(PackageEntry)
        -LoadTex(byte[], string)
        -ConvertToImageAndSave(ITex, string, bool)
    }
    
    class "ExtractOptions" {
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
    
    "Extract" --> "ExtractOptions"
```

Sources: [RePKG/Command/Extract.cs:18-37](), [RePKG/Command/Extract.cs:377-415]()

## Use Cases and Examples

### Basic PKG Extraction

Extract a PKG file and convert any TEX entries to images:

```
repkg extract scene.pkg
```

### Extract Only Specific Files

Extract only texture files from a PKG:

```
repkg extract -e tex scene.pkg
```

### Process Multiple Projects

Extract all PKG files from a directory recursively, creating complete projects:

```
repkg extract -c -r -n wallpapers/
```

### Convert TEX Files Only

Convert all TEX files in a directory to images:

```
repkg extract -t textures/
```

### Extract to Single Directory

Extract all files to a flat structure:

```
repkg extract -s scene.pkg
```

Sources: [README.md:40-56]()

## Project Integration

The Extract Command works together with other components of the RePKG system:

- Depends on the Package Processing system for reading PKG files
- Integrates with the Texture Processing system for converting TEX files
- Complements the Info Command which provides metadata without extraction

This command serves as a primary entry point for users working with Wallpaper Engine files, enabling the creation of fully functional projects or individual asset extraction.

Sources: [RePKG/Command/Extract.cs](), [README.md:8-38]()

---

# Page: Info Command

# Info Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Publish.bat](Publish.bat)
- [README.md](README.md)
- [RePKG.Application/Constants.cs](RePKG.Application/Constants.cs)
- [RePKG.Core/RePKG.Core.csproj](RePKG.Core/RePKG.Core.csproj)
- [RePKG/Command/Extract.cs](RePKG/Command/Extract.cs)
- [RePKG/Command/Info.cs](RePKG/Command/Info.cs)

</details>



The Info Command in RePKG allows users to display metadata and content information about PKG and TEX files without extracting them. This tool provides a way to inspect Wallpaper Engine packages, list their contents, and view associated project metadata.

## Command Overview

The Info Command serves as a diagnostic and exploration tool for examining Wallpaper Engine files. It can display information about individual files or process multiple files in a directory.

```mermaid
graph TD
    subgraph "Command Flow"
        CLI["Command Line Interface"]
        INFO["Info Command"]
        PARSER["Command Parser"]
        PKG_READER["Package Reader"]
        PROJECT_INFO["Project.json Parser"]
    end

    CLI --> PARSER
    PARSER --> INFO
    INFO --> PKG_READER
    INFO --> PROJECT_INFO
    PKG_READER --> OUTPUT["Information Display"]
    PROJECT_INFO --> OUTPUT
```

Sources: [RePKG/Command/Info.cs:25-57]()

## Command Options

The Info Command supports several options to customize output:

| Option | Short Form | Description | Default Value |
|--------|------------|-------------|---------------|
| `--sort` | `-s` | Sort entries alphabetically | `false` |
| `--sortby` | `-b` | Sort by attribute | `"name"` |
| `--tex` | `-t` | Process TEX files in directory | `false` |
| `--projectinfo` | `-p` | Keys to extract from project.json | - |
| `--printentries` | `-e` | Print entries in packages | `false` |
| `--title-filter` | - | Filter packages by title | - |

Sources: [RePKG/Command/Info.cs:182-204]()

## Command Execution Process

The following sequence diagram illustrates how the Info Command processes a request:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Command Line" as CLI
    participant "Info.Action()" as Info
    participant "InfoPkg()" as InfoPkg
    participant "PackageReader" as PkgReader
    participant "GetProjectInfo()" as ProjectInfo

    User->>CLI: "repkg info file.pkg"
    CLI->>Info: Parse options and execute
    
    alt Input is a file
        Info->>InfoPkg: Process single file
        InfoPkg->>ProjectInfo: Get project metadata
        InfoPkg->>PkgReader: Read package data
        
        alt PrintEntries option enabled
            PkgReader-->>InfoPkg: Return package entries
            
            alt Sort option enabled
                InfoPkg->>InfoPkg: Sort entries
            end
            
            InfoPkg-->>CLI: Display entries
        end
        
        alt ProjectInfo option specified
            ProjectInfo-->>InfoPkg: Return project data
            InfoPkg-->>CLI: Display project info
        end
        
    else Input is a directory
        Info->>Info: Process all PKG files
        loop For each PKG file
            Info->>InfoPkg: Process file
        end
    end
    
    CLI-->>User: Display results
```

Sources: [RePKG/Command/Info.cs:25-57](), [RePKG/Command/Info.cs:86-146]()

## Implementation Details

The Info Command is implemented in the `Info` class which contains several methods for processing different types of input:

```mermaid
classDiagram
    class "Info" {
        +Action(InfoOptions)
        -InfoPkgDirectory(DirectoryInfo)
        -InfoTexDirectory(DirectoryInfo)
        -InfoFile(FileInfo)
        -InfoPkg(FileInfo, string)
        -InfoTex(FileInfo)
        -GetProjectInfo(FileInfo)
        -MatchesFilter(dynamic)
    }
    
    class "InfoOptions" {
        +string Input
        +bool Sort
        +string SortBy
        +bool TexDirectory
        +string ProjectInfo
        +bool PrintEntries
        +string TitleFilter
    }
    
    class "PackageReader" {
        +ReadFrom(BinaryReader)
    }
    
    Info --> InfoOptions : uses
    Info --> PackageReader : uses
```

Sources: [RePKG/Command/Info.cs:13-179]()

### Key Methods

1. `Action(InfoOptions options)`: Entry point that processes the command based on provided options
2. `InfoPkg(FileInfo file, string name)`: Displays information about a PKG file 
3. `GetProjectInfo(FileInfo packageFile)`: Retrieves metadata from the project.json file
4. `MatchesFilter(dynamic project)`: Filters packages based on title

## Usage Examples

### Basic Package Information

To display basic information about a PKG file:

```
repkg info path/to/scene.pkg
```

This will show basic package information and, if available, some metadata from the associated project.json file.

### Listing Package Contents

To list all entries in a package:

```
repkg info -e path/to/scene.pkg
```

Output example:
```
### Package info: path/to/scene.pkg
Package entries:
* materials/1.json - 1254 bytes
* materials/2.json - 987 bytes
* scene.json - 5421 bytes
* textures/background.tex - 2456789 bytes
* textures/overlay.tex - 1234567 bytes
```

### Displaying Project Metadata

To display specific project metadata:

```
repkg info -p "title,author,preview" path/to/scene.pkg
```

Output example:
```
### Package info: path/to/scene.pkg
title: Mountain Landscape
author: WallpaperCreator
preview: preview.jpg
```

To display all project metadata:

```
repkg info -p "*" path/to/scene.pkg
```

### Filtering and Sorting

To sort entries by size:

```
repkg info -e -s -b size path/to/scene.pkg
```

To only display packages with specific titles:

```
repkg info --title-filter "Mountain" -p "title,author" directory/with/packages
```

Sources: [RePKG/Command/Info.cs:86-146](), [README.md:30-38]()

## Implementation Notes and Limitations

- **TEX File Support**: While the command infrastructure includes methods for TEX file processing (`InfoTex` and `InfoTexDirectory`), these methods appear to be empty in the current implementation, suggesting TEX file information display is not fully implemented.

- **Sorting Behavior**: When sorting by "extension" using the `-b extension` option, the code actually sorts by full path rather than by file extension alone.

- **Project Filtering**: The title filter performs a case-insensitive contains check on the project title, not an exact match.

Sources: [RePKG/Command/Info.cs:72-74](), [RePKG/Command/Info.cs:131-138](), [RePKG/Command/Info.cs:165-178]()

## Related Commands

For extracting and converting PKG/TEX files rather than just viewing information, see the [Extract Command](#2.1).

---

# Page: Package Processing

# Package Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Package/PackageReader.cs](RePKG.Application/Package/PackageReader.cs)
- [RePKG.Application/Package/PackageWriter.cs](RePKG.Application/Package/PackageWriter.cs)
- [RePKG.Core/Package/Interfaces/IPackageReader.cs](RePKG.Core/Package/Interfaces/IPackageReader.cs)
- [RePKG.Core/Package/Interfaces/IPackageWriter.cs](RePKG.Core/Package/Interfaces/IPackageWriter.cs)
- [RePKG.Tests/PkgWriterTests.cs](RePKG.Tests/PkgWriterTests.cs)
- [RePKG.Tests/TestHelper.cs](RePKG.Tests/TestHelper.cs)
- [RePKG/Command/Extract.cs](RePKG/Command/Extract.cs)
- [RePKG/Command/Info.cs](RePKG/Command/Info.cs)

</details>



## Introduction

Package Processing is a core component of RePKG that handles reading, writing, and manipulating PKG files from Wallpaper Engine. PKG files are container formats that store multiple files such as textures, scripts, and other assets in a single archive. This document explains how the Package Processing component works, including the PKG file format structure, how packages are read and written, and how they integrate with the command-line interface.

For information about processing the texture files contained within packages, see [Texture Processing](#4).

Sources: [RePKG/Command/Extract.cs:9-13](), [RePKG.Application/Package/PackageReader.cs:1-9]()

## Package File Format

The PKG file format consists of a header, an entry table listing all files in the package, and a data section containing the actual file contents.

```mermaid
graph TD
    subgraph "PKG File Structure"
        header["Header Section"] --> magic["Magic String (e.g., PKGV0005)"]
        header --> entryCount["Entry Count (32-bit integer)"]
        
        entryTable["Entry Table"] --> entry1["Entry 1"]
        entryTable --> entry2["Entry 2"]
        entryTable --> entryN["..."]
        
        entry1 --> path1["Full Path (string with length prefix)"]
        entry1 --> offset1["Offset (32-bit integer)"]
        entry1 --> length1["Length (32-bit integer)"]
        
        dataSection["Data Section"] --> data1["Entry 1 Data"]
        dataSection --> data2["Entry 2 Data"]
        dataSection --> dataN["..."]
    end
```

The header contains a magic string identifier (like "PKGV0005") and the number of entries in the package. The entry table lists metadata for each file including its path, offset in the data section, and length. The data section contains the actual file contents for each entry.

Sources: [RePKG.Application/Package/PackageReader.cs:13-34](), [RePKG.Application/Package/PackageWriter.cs:11-22]()

## Package Data Model

The package processing system uses the following core data structures:

```mermaid
classDiagram
    class Package {
        +string Magic
        +List~PackageEntry~ Entries
        +int HeaderSize
    }
    
    class PackageEntry {
        +string FullPath
        +int Offset
        +int Length
        +EntryType Type
        +byte[] Bytes
        +string Name
        +string Extension
        +string DirectoryPath
    }
    
    class IPackageReader {
        <<interface>>
        +bool ReadEntryBytes
        +Package ReadFrom(BinaryReader reader)
    }
    
    class IPackageWriter {
        <<interface>>
        +void WriteTo(BinaryWriter writer, Package package)
    }
    
    class PackageReader {
        +Package ReadFrom(BinaryReader reader)
        -ReadEntries(List~PackageEntry~ list, BinaryReader reader)
        -PopulateEntriesWithData(int dataStart, List~PackageEntry~ entries, BinaryReader reader)
    }
    
    class PackageWriter {
        +void WriteTo(BinaryWriter writer, Package package)
        -WriteEntriesHeader(ICollection~PackageEntry~ entries, BinaryWriter writer)
        -WriteBody(ICollection~PackageEntry~ entries, BinaryWriter writer)
    }
    
    Package "1" *-- "*" PackageEntry : contains
    IPackageReader <|.. PackageReader : implements
    IPackageWriter <|.. PackageWriter : implements
```

The key classes and interfaces are:

- `Package`: Represents a complete PKG file with its metadata and entries
- `PackageEntry`: Represents a single file within the package, including its path, size, and binary content
- `IPackageReader`/`PackageReader`: Handles reading PKG files from binary streams
- `IPackageWriter`/`PackageWriter`: Handles writing PKG files to binary streams

Sources: [RePKG.Core/Package/Interfaces/IPackageReader.cs:1-9](), [RePKG.Core/Package/Interfaces/IPackageWriter.cs:1-9](), [RePKG.Application/Package/PackageReader.cs:9-34](), [RePKG.Application/Package/PackageWriter.cs:9-22]()

## Reading Packages

The `PackageReader` class is responsible for parsing PKG files and converting them into `Package` objects. The reading process follows these steps:

```mermaid
sequenceDiagram
    participant Client
    participant PackageReader
    participant BinaryReader
    participant Package
    participant PackageEntry
    
    Client->>PackageReader: ReadFrom(reader)
    PackageReader->>BinaryReader: Read Magic String
    BinaryReader-->>PackageReader: Magic String
    PackageReader->>Package: Create Package with Magic
    
    PackageReader->>PackageReader: ReadEntries(package.Entries, reader)
    loop For Each Entry
        PackageReader->>BinaryReader: Read Full Path
        BinaryReader-->>PackageReader: Full Path
        PackageReader->>BinaryReader: Read Offset
        BinaryReader-->>PackageReader: Offset
        PackageReader->>BinaryReader: Read Length
        BinaryReader-->>PackageReader: Length
        PackageReader->>PackageEntry: Create Entry
        PackageReader->>Package: Add Entry
    end
    
    alt ReadEntryBytes is true
        PackageReader->>PackageReader: PopulateEntriesWithData(dataStart, entries, reader)
        loop For Each Entry
            PackageReader->>BinaryReader: Seek to Entry Offset
            PackageReader->>BinaryReader: Read Entry Bytes
            BinaryReader-->>PackageReader: Entry Bytes
            PackageReader->>PackageEntry: Set Bytes
        end
    end
    
    PackageReader-->>Client: Return Package
```

Key aspects of the implementation:
- The `ReadEntryBytes` property controls whether file contents are loaded (defaults to true)
- It calculates the header size based on the position after reading all entries
- Entry types are determined based on file extensions using `PackageEntryTypeGetter`

Sources: [RePKG.Application/Package/PackageReader.cs:13-34](), [RePKG.Application/Package/PackageReader.cs:36-52](), [RePKG.Application/Package/PackageReader.cs:54-61]()

## Writing Packages

The `PackageWriter` class handles serializing `Package` objects back to the PKG file format. The writing process involves:

```mermaid
sequenceDiagram
    participant Client
    participant PackageWriter
    participant BinaryWriter
    participant Package
    participant PackageEntry
    
    Client->>PackageWriter: WriteTo(writer, package)
    PackageWriter->>BinaryWriter: Write Magic String
    
    PackageWriter->>PackageWriter: WriteEntriesHeader(package.Entries, writer)
    PackageWriter->>BinaryWriter: Write Entry Count
    
    loop For Each Entry
        PackageWriter->>BinaryWriter: Write Full Path
        PackageWriter->>BinaryWriter: Write Offset
        PackageWriter->>BinaryWriter: Write Length
        PackageWriter->>PackageEntry: Update Offset and Length
    end
    
    PackageWriter->>PackageWriter: WriteBody(package.Entries, writer)
    loop For Each Entry
        PackageWriter->>BinaryWriter: Write Entry Bytes
    end
    
    PackageWriter-->>Client: Return
```

Important implementation details:
- Offsets for each entry are calculated sequentially based on the length of previous entries
- The writer validates that entries have all required properties set
- Entry offsets and lengths are updated during the writing process to maintain consistency

Sources: [RePKG.Application/Package/PackageWriter.cs:11-22](), [RePKG.Application/Package/PackageWriter.cs:24-51](), [RePKG.Application/Package/PackageWriter.cs:53-59]()

## Integration with RePKG Commands

The Package Processing component integrates with the primary commands in RePKG:

### Extract Command Integration

The Extract command uses the package processing system to:
1. Load packages from PKG files
2. Filter entries based on extension criteria
3. Extract entries to the filesystem
4. Optionally convert TEX files to standard image formats

```mermaid
graph TD
    subgraph "Extract Command Flow"
        cmd["Extract Command"] --> pkgFile{Is PKG file?}
        
        pkgFile -- Yes --> readPkg["Read PKG with PackageReader"]
        pkgFile -- No --> texFile{Is TEX file?}
        
        readPkg --> filter["Filter Entries (by extension)"]
        filter --> loopEntries["Process Each Entry"]
        
        loopEntries --> saveRaw["Save Raw File"]
        saveRaw --> checkTex{Is TEX file?}
        checkTex -- Yes --> convertTex["Convert to Image"]
        checkTex -- No --> next["Next Entry"]
        convertTex --> next
        next --> loopEntries
        
        texFile -- Yes --> readTex["Read and Convert TEX"]
        texFile -- No --> unsupported["Unsupported File Type"]
    end
```

The Extract command supports various options for controlling how packages are processed, including:
- Filtering entries by extension (include or exclude patterns)
- Preserving directory structure or flattening to a single directory
- Copying associated project files (project.json and preview images)

Sources: [RePKG/Command/Extract.cs:39-76](), [RePKG/Command/Extract.cs:184-220](), [RePKG/Command/Extract.cs:238-255]()

### Info Command Integration

The Info command uses package processing to:
1. Read package metadata
2. Display information about project files (project.json)
3. List package entries with optional sorting and filtering

```mermaid
graph TD
    subgraph "Info Command Flow"
        info["Info Command"] --> loadInfo["Get Project Info"]
        loadInfo --> filter["Apply Filters (title, etc.)"]
        filter --> display["Display Package Info"]
        
        display --> printEntries{Print Entries?}
        printEntries -- Yes --> readPkg["Read PKG with PackageReader"]
        printEntries -- No --> done["Done"]
        
        readPkg --> sort{Sort Entries?}
        sort -- Yes --> sortEntries["Sort by Name/Extension/Size"]
        sort -- No --> listEntries["List All Entries"]
        
        sortEntries --> listEntries
        listEntries --> done
    end
```

The Info command provides options for:
- Sorting entries by name, extension, or size
- Filtering packages based on project title
- Selecting specific project.json properties to display

Sources: [RePKG/Command/Info.cs:25-57](), [RePKG/Command/Info.cs:86-145](), [RePKG/Command/Info.cs:152-163]()

## Testing

The package processing component includes unit tests to verify functionality:

| Test | Purpose |
|------|---------|
| `TestWriteAndRead` | Verifies that a package can be written and then read back with the same contents |

The tests create test packages with known content, write them to a stream, read them back, and verify that all properties match the original data.

Sources: [RePKG.Tests/PkgWriterTests.cs:14-62]()

## Performance Considerations

When working with large packages, several performance considerations apply:

1. The `ReadEntryBytes` property of `PackageReader` can be set to `false` to avoid loading file contents into memory when only metadata is needed
2. Package entries are loaded sequentially, which minimizes memory usage but may affect performance when searching for specific files
3. When writing packages, all entry data must be available in memory, which could be a concern for very large packages

Sources: [RePKG.Application/Package/PackageReader.cs:11-34]()

---

# Page: Package Format

# Package Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Extensions.cs](RePKG.Application/Extensions.cs)
- [RePKG.Application/Package/PackageReader.cs](RePKG.Application/Package/PackageReader.cs)
- [RePKG.Application/Package/PackageWriter.cs](RePKG.Application/Package/PackageWriter.cs)
- [RePKG.Core/Package/Interfaces/IPackageReader.cs](RePKG.Core/Package/Interfaces/IPackageReader.cs)
- [RePKG.Core/Package/Interfaces/IPackageWriter.cs](RePKG.Core/Package/Interfaces/IPackageWriter.cs)
- [RePKG.Tests/PkgWriterTests.cs](RePKG.Tests/PkgWriterTests.cs)
- [RePKG.Tests/TestHelper.cs](RePKG.Tests/TestHelper.cs)

</details>



## Purpose and Scope

This document describes the binary structure of PKG files used in the RePKG system. It details the format specifications including the header structure, entry types, and how data is stored within these files. For information about reading and writing packages programmatically, see [Reading and Writing Packages](#3.2).

## Overview

PKG files serve as containers for various resources used by Wallpaper Engine. They store multiple files in a single archive with a simple directory structure. The file format consists of a header section containing metadata followed by the actual file data.

```mermaid
graph TD
    subgraph "PKG File Structure"
        Header["Header Section"] --> Magic["Magic String"]
        Header --> EntryCount["Entry Count"]
        Header --> EntryList["Entry List"]
        EntryList --> Entry1["Entry 1 Metadata"]
        EntryList --> Entry2["Entry 2 Metadata"]
        EntryList --> EntryN["Entry N Metadata"]
        DataSection["Data Section"] --> Data1["Entry 1 Data"]
        DataSection --> Data2["Entry 2 Data"]
        DataSection --> DataN["Entry N Data"]
    end
```

Sources: [RePKG.Application/Package/PackageReader.cs:13-34](), [RePKG.Application/Package/PackageWriter.cs:11-22]()

## Header Structure

The header section contains:

1. **Magic String**: Identifies the package version (e.g., "PKGV0005")
2. **Entry Count**: Number of files contained in the package
3. **Entry List**: Metadata for each file in the package

### Magic String Format

The magic string is stored as a length-prefixed UTF-8 string:
- 4 bytes (Int32): Length of the string
- N bytes: UTF-8 encoded string content (e.g., "PKGV0005")

```mermaid
graph LR
    subgraph "Magic String Format"
        Length["Length (4 bytes)"] --> StringData["String Data (N bytes)"]
    end
```

Sources: [RePKG.Application/Package/PackageReader.cs:18-21](), [RePKG.Application/Extensions.cs:34-49]()

## Entry Metadata Format

Each entry in the entry list contains the following information:

1. **Full Path**: Path of the file within the package (length-prefixed UTF-8 string)
2. **Offset**: Position of the file data in the data section (4 bytes, Int32)
3. **Length**: Size of the file data in bytes (4 bytes, Int32)
4. **Type**: Derived from the file extension (not stored explicitly)

```mermaid
graph LR
    subgraph "Package Entry Format"
        PathLength["Path Length (4 bytes)"] --> PathData["Path Data (N bytes)"]
        PathData --> Offset["Offset (4 bytes)"]
        Offset --> Length["Length (4 bytes)"]
    end
```

Sources: [RePKG.Application/Package/PackageReader.cs:36-51](), [RePKG.Application/Package/PackageWriter.cs:24-51]()

## Entry Types

The `PackageEntryType` is determined based on the file extension. Common types include:

| Extension | Entry Type | Description |
|-----------|------------|-------------|
| .tex      | Texture    | Texture files used for images |
| .json     | JSON       | Configuration and metadata files |
| .js       | Script     | JavaScript files for behaviors |
| .frag     | Shader     | Fragment shader files |
| .vert     | Shader     | Vertex shader files |
| Others    | Other      | Any other file type |

The entry type is not stored in the file but is inferred during reading based on the file extension.

Sources: [RePKG.Application/Package/PackageReader.cs:49]()

## Data Section

The data section follows immediately after the header and contains the raw bytes of each file concatenated together. Each file's data starts at the position specified by its offset (relative to the beginning of the data section).

```mermaid
graph TD
    subgraph "PKG File Layout"
        Header["Header"]
        Data["Data Section"]
        Header --> Data
        
        subgraph "Data Section Detail"
            File1["File 1 Data (Length1 bytes)"]
            File2["File 2 Data (Length2 bytes)"]
            FileN["File N Data (LengthN bytes)"]
            File1 --> File2 --> FileN
        end
        
        Data --> File1
    end
```

Sources: [RePKG.Application/Package/PackageReader.cs:54-61](), [RePKG.Application/Package/PackageWriter.cs:53-59]()

## Reading Process

The reading process follows these steps:

1. Read the magic string to identify the package version
2. Read the number of entries (Int32)
3. For each entry:
   - Read the full path as a length-prefixed UTF-8 string
   - Read the offset (Int32)
   - Read the length (Int32)
   - Determine the type based on the file extension
4. Record the start position of the data section
5. For each entry:
   - Seek to the entry's offset relative to the data section start
   - Read the specified number of bytes

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "PackageReader" as Reader
    participant "BinaryReader" as BR
    
    Client->>Reader: "ReadFrom(binaryReader)"
    Reader->>BR: "ReadStringI32Size()"
    BR-->>Reader: "Magic string"
    Reader->>BR: "ReadInt32()"
    BR-->>Reader: "Entry count"
    
    loop For each entry
        Reader->>BR: "ReadStringI32Size()"
        BR-->>Reader: "Full path"
        Reader->>BR: "ReadInt32()"
        BR-->>Reader: "Offset"
        Reader->>BR: "ReadInt32()"
        BR-->>Reader: "Length"
        Reader->>Reader: "Determine entry type"
    end
    
    Reader->>Reader: "Record data section start"
    
    loop For each entry
        Reader->>BR: "Seek to entry offset"
        Reader->>BR: "ReadBytes(length)"
        BR-->>Reader: "Entry data"
    end
    
    Reader-->>Client: "Package object"
```

Sources: [RePKG.Application/Package/PackageReader.cs:13-61]()

## Writing Process

The writing process follows these steps:

1. Write the magic string as a length-prefixed UTF-8 string
2. Write the number of entries (Int32)
3. Calculate and store offsets for each entry:
   - Initialize current offset to 0
   - For each entry:
     - Write the full path as a length-prefixed UTF-8 string
     - Write the current offset (Int32)
     - Write the length of the entry data (Int32)
     - Add the length to the current offset for the next entry
4. Write the data for each entry in sequence

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "PackageWriter" as Writer
    participant "BinaryWriter" as BW
    
    Client->>Writer: "WriteTo(binaryWriter, package)"
    Writer->>BW: "WriteStringI32Size(magic)"
    Writer->>BW: "Write(entries.Count)"
    
    Note over Writer,BW: Calculate offsets and write entries header
    
    Writer->>Writer: "Initialize currentOffset = 0"
    
    loop For each entry
        Writer->>BW: "WriteStringI32Size(fullPath)"
        Writer->>BW: "Write(currentOffset)"
        Writer->>BW: "Write(entry.Bytes.Length)"
        Writer->>Writer: "Update currentOffset += entry.Bytes.Length"
    end
    
    Note over Writer,BW: Write entry data
    
    loop For each entry
        Writer->>BW: "Write(entry.Bytes)"
    end
    
    Writer-->>Client: "Return"
```

Sources: [RePKG.Application/Package/PackageWriter.cs:11-59]()

## Example Package Structure

Below is an example of a simple package structure based on the test code:

```
PKGV0005 (Magic)
2 (Entry Count)

Entry 1:
  Path: "hello_world.txt"
  Offset: 0
  Length: 12
  
Entry 2:
  Path: "test.txt"
  Offset: 12
  Length: 4

Data:
  "Hello world!" (Entry 1 data)
  "Test" (Entry 2 data)
```

Sources: [RePKG.Tests/PkgWriterTests.cs:14-62]()

## Binary Layout Example

This table shows the binary layout of a simple package with two entries:

| Offset | Size (bytes) | Description                   | Value                         |
|--------|--------------|-------------------------------|-------------------------------|
| 0      | 4            | Magic string length           | 8                             |
| 4      | 8            | Magic string                  | "PKGV0005"                    |
| 12     | 4            | Entry count                   | 2                             |
| 16     | 4            | Entry 1 path length           | 14                            |
| 20     | 14           | Entry 1 path                  | "hello_world.txt"             |
| 34     | 4            | Entry 1 offset                | 0                             |
| 38     | 4            | Entry 1 length                | 12                            |
| 42     | 4            | Entry 2 path length           | 8                             |
| 46     | 8            | Entry 2 path                  | "test.txt"                    |
| 54     | 4            | Entry 2 offset                | 12                            |
| 58     | 4            | Entry 2 length                | 4                             |
| 62     | 12           | Entry 1 data                  | "Hello world!"                |
| 74     | 4            | Entry 2 data                  | "Test"                        |

Sources: [RePKG.Tests/PkgWriterTests.cs:14-62](), [RePKG.Application/Package/PackageReader.cs:13-61](), [RePKG.Application/Package/PackageWriter.cs:11-59]()

## Package Class Structure

In the RePKG codebase, PKG files are represented by the following class structure:

```mermaid
classDiagram
    class "Package" {
        +string Magic
        +List~PackageEntry~ Entries
        +int HeaderSize
    }
    
    class "PackageEntry" {
        +string FullPath
        +int Offset
        +int Length
        +byte[] Bytes
        +PackageEntryType Type
        +string Extension
    }
    
    class "PackageEntryType" {
        <<enumeration>>
        Texture
        Script
        JSON
        Shader
        Other
    }
    
    Package "1" o-- "*" PackageEntry
    PackageEntry --> PackageEntryType
```

Sources: [RePKG.Application/Package/PackageReader.cs:13-61](), [RePKG.Application/Package/PackageWriter.cs:11-59]()

---

# Page: Reading and Writing Packages

# Reading and Writing Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Extensions.cs](RePKG.Application/Extensions.cs)
- [RePKG.Application/Package/PackageReader.cs](RePKG.Application/Package/PackageReader.cs)
- [RePKG.Application/Package/PackageWriter.cs](RePKG.Application/Package/PackageWriter.cs)
- [RePKG.Core/Package/Interfaces/IPackageReader.cs](RePKG.Core/Package/Interfaces/IPackageReader.cs)
- [RePKG.Core/Package/Interfaces/IPackageWriter.cs](RePKG.Core/Package/Interfaces/IPackageWriter.cs)
- [RePKG.Tests/PkgWriterTests.cs](RePKG.Tests/PkgWriterTests.cs)
- [RePKG.Tests/TestHelper.cs](RePKG.Tests/TestHelper.cs)
- [RePKG.Tests/TexDecompressingTests.cs](RePKG.Tests/TexDecompressingTests.cs)
- [RePKG.Tests/TexWriterTests.cs](RePKG.Tests/TexWriterTests.cs)

</details>



This document describes the implementation details of how RePKG reads and writes package files (.pkg) for Wallpaper Engine. The package processing system provides functionality to extract data from PKG files and create new packages. For information about the package file format structure, see [Package Format](#3.1).

## Overview

The package processing system is built around two core interfaces: `IPackageReader` and `IPackageWriter`. These interfaces define the contract for reading and writing package files, while their implementations handle the binary serialization and deserialization.

```mermaid
classDiagram
    class IPackageReader {
        +Package ReadFrom(BinaryReader reader)
    }

    class IPackageWriter {
        +void WriteTo(BinaryWriter writer, Package package)
    }

    class PackageReader {
        +bool ReadEntryBytes
        +Package ReadFrom(BinaryReader reader)
        -void ReadEntries(List~PackageEntry~ list, BinaryReader reader)
        -void PopulateEntriesWithData(int dataStart, List~PackageEntry~ entries, BinaryReader reader)
    }

    class PackageWriter {
        +void WriteTo(BinaryWriter writer, Package package)
        -void WriteEntriesHeader(ICollection~PackageEntry~ entries, BinaryWriter writer)
        -void WriteBody(ICollection~PackageEntry~ entries, BinaryWriter writer)
    }

    class Package {
        +string Magic
        +int HeaderSize
        +List~PackageEntry~ Entries
    }

    class PackageEntry {
        +string FullPath
        +int Offset
        +int Length
        +byte[] Bytes
        +EntryType Type
        +string Extension
    }

    IPackageReader <|.. PackageReader
    IPackageWriter <|.. PackageWriter
    PackageReader --> Package : creates
    PackageWriter --> Package : writes
    Package *-- "0..*" PackageEntry
```

Sources: 
- [RePKG.Core/Package/Interfaces/IPackageReader.cs]()
- [RePKG.Core/Package/Interfaces/IPackageWriter.cs]()
- [RePKG.Application/Package/PackageReader.cs]()
- [RePKG.Application/Package/PackageWriter.cs]()

## Package Reading

The `PackageReader` class implements the `IPackageReader` interface, providing functionality to read package files into a structured `Package` object.

### Reading Process

```mermaid
flowchart TD
    A["Start Reading"] --> B["Read Package Magic"]
    B --> C["Read Entry Metadata"]
    C --> D{"ReadEntryBytes?"}
    D -->|"Yes"| E["Read Entry Data"]
    D -->|"No"| F["Return Package"]
    E --> F
    
    subgraph "ReadEntries"
        C1["Read Entry Count"] --> C2["For Each Entry"]
        C2 --> C3["Read Full Path"]
        C3 --> C4["Read Offset"]
        C4 --> C5["Read Length"]
        C5 --> C6["Determine Entry Type"]
        C6 --> C7["Add to Entries List"]
    end
    
    subgraph "PopulateEntriesWithData"
        E1["For Each Entry"] --> E2["Seek to Entry Offset"]
        E2 --> E3["Read Entry Bytes"]
        E3 --> E4["Assign Bytes to Entry"]
    end
    
    C -.-> C1
    E -.-> E1
```

Sources:
- [RePKG.Application/Package/PackageReader.cs:13-34]()

The package reading process consists of the following steps:

1. Read the package magic string (identifier)
2. Read the list of entries (files) contained in the package
3. Optionally read the actual data for each entry (controlled by the `ReadEntryBytes` property)
4. Calculate the header size and return the populated `Package` object

### Reading Entries

The `ReadEntries` method reads the metadata for each entry in the package:

1. Read the number of entries in the package
2. For each entry:
   - Read the full path of the file (length-prefixed string)
   - Read the offset of the file data within the package
   - Read the length of the file data
   - Determine the entry type based on the file extension

Source:
- [RePKG.Application/Package/PackageReader.cs:36-52]()

### Reading Entry Data

If `ReadEntryBytes` is set to `true`, the `PopulateEntriesWithData` method reads the actual file data for each entry:

1. For each entry:
   - Seek to the entry's offset within the package data section
   - Read the specified number of bytes
   - Assign the bytes to the entry's `Bytes` property

Source:
- [RePKG.Application/Package/PackageReader.cs:54-61]()

## Package Writing

The `PackageWriter` class implements the `IPackageWriter` interface, providing functionality to write `Package` objects to binary files.

### Writing Process

```mermaid
flowchart TD
    A["Start Writing"] --> B["Write Package Magic"]
    B --> C["Write Entries Header"]
    C --> D["Write Entry Data"]
    
    subgraph "WriteEntriesHeader"
        C1["Write Entry Count"] --> C2["For Each Entry"]
        C2 --> C3["Write Full Path"]
        C3 --> C4["Write Offset"]
        C4 --> C5["Write Length"]
        C5 --> C6["Update Entry Metadata"]
    end
    
    subgraph "WriteBody"
        D1["For Each Entry"] --> D2["Write Entry Bytes"]
    end
    
    C -.-> C1
    D -.-> D1
```

Sources:
- [RePKG.Application/Package/PackageWriter.cs:11-22]()

The package writing process consists of the following steps:

1. Write the package magic string
2. Write the entries header (metadata about each file)
3. Write the entry data (the actual file contents)

### Writing Entries Header

The `WriteEntriesHeader` method writes the metadata for each entry in the package:

1. Write the number of entries in the package
2. For each entry:
   - Validate the entry (check for null values)
   - Write the full path of the file (length-prefixed string)
   - Write the offset of the file data (calculated based on entry order)
   - Write the length of the file data
   - Update the entry's metadata with the calculated offset and length

Source:
- [RePKG.Application/Package/PackageWriter.cs:24-51]()

### Writing Entry Data

The `WriteBody` method writes the actual file data for each entry:

1. For each entry:
   - Write the entry's bytes to the output stream

Source:
- [RePKG.Application/Package/PackageWriter.cs:53-59]()

## String Handling

Package reading and writing involves handling strings in specific formats. The `Extensions` class provides extension methods for `BinaryReader` and `BinaryWriter` to handle these string formats.

| Method | Description |
|--------|-------------|
| `ReadNString` | Reads a null-terminated string |
| `WriteNString` | Writes a string followed by a null terminator |
| `ReadStringI32Size` | Reads a string prefixed with its length as a 32-bit integer |
| `WriteStringI32Size` | Writes a string prefixed with its length as a 32-bit integer |

Package files use the `ReadStringI32Size`/`WriteStringI32Size` methods for reading and writing strings. These methods ensure that strings are properly encoded and decoded during the package processing.

Sources:
- [RePKG.Application/Extensions.cs:9-58]()

## Usage Example

The following example demonstrates how to create a package, write it to a stream, and then read it back:

```mermaid
sequenceDiagram
    participant Client
    participant Package
    participant PackageWriter
    participant Stream
    participant PackageReader
    
    Client->>Package: Create Package
    Client->>Package: Add Entries
    Client->>PackageWriter: Create Writer
    Client->>Stream: Create Stream
    Client->>PackageWriter: WriteTo(writer, package)
    PackageWriter->>Stream: Write Magic
    PackageWriter->>Stream: Write Entries Header
    PackageWriter->>Stream: Write Entry Data
    
    Client->>Stream: Reset Position
    Client->>PackageReader: Create Reader
    Client->>PackageReader: ReadFrom(reader)
    PackageReader->>Stream: Read Magic
    PackageReader->>Stream: Read Entries
    PackageReader->>Stream: Read Entry Data
    PackageReader->>Client: Return Package
```

The test case in `PkgWriterTests.cs` provides a concrete example of this process:

1. Create a new `Package` with a magic value of "PKGV0005"
2. Add entries to the package (text files in this example)
3. Create a `PackageWriter` and write the package to a memory stream
4. Reset the stream position
5. Create a `PackageReader` and read the package from the stream
6. Verify that the read package matches the original package

Source:
- [RePKG.Tests/PkgWriterTests.cs:14-62]()

## Integration with External Systems

The package reading and writing functionality is used by the CLI commands (like the extract command) to process package files. The `PackageReader` is used to extract files from packages, and the `PackageWriter` can be used to create new packages.

When a package contains texture files (.tex), the extracted files can be further processed by the texture processing components of the system.

## Error Handling

Both the `PackageReader` and `PackageWriter` include validation and error handling:

- The `PackageReader` validates the package format and throws exceptions for invalid data
- The `PackageWriter` validates the package entries before writing and throws exceptions for invalid entries (null values, empty paths, etc.)

Sources:
- [RePKG.Application/Package/PackageReader.cs:15-16]()
- [RePKG.Application/Package/PackageWriter.cs:13-17]()
- [RePKG.Application/Package/PackageWriter.cs:32-39]()

## Conclusion

The package reading and writing functionality in RePKG provides a robust system for handling Wallpaper Engine package files. The `PackageReader` and `PackageWriter` classes implement the core functionality, while the `Extensions` class provides support for handling string formats used in the package file format. The system is designed to be flexible and efficient, with options to control whether entry data is read or just metadata.

---

# Page: Texture Processing

# Texture Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Texture/TexImageContainerReader.cs](RePKG.Application/Texture/TexImageContainerReader.cs)
- [RePKG.Application/Texture/TexImageReader.cs](RePKG.Application/Texture/TexImageReader.cs)
- [RePKG.Core/Texture/Enums/FreeImageFormat.cs](RePKG.Core/Texture/Enums/FreeImageFormat.cs)
- [RePKG.Core/Texture/Enums/MipmapFormat.cs](RePKG.Core/Texture/Enums/MipmapFormat.cs)
- [RePKG.Core/Texture/Enums/TexFlags.cs](RePKG.Core/Texture/Enums/TexFlags.cs)
- [RePKG.Core/Texture/Enums/TexImageContainerVersion.cs](RePKG.Core/Texture/Enums/TexImageContainerVersion.cs)
- [RePKG.Core/Texture/Helpers/EnumExtensions.cs](RePKG.Core/Texture/Helpers/EnumExtensions.cs)
- [RePKG.Core/Texture/Helpers/MipmapFormatExtensions.cs](RePKG.Core/Texture/Helpers/MipmapFormatExtensions.cs)
- [RePKG.Core/Texture/Helpers/TexMipmapFormatGetter.cs](RePKG.Core/Texture/Helpers/TexMipmapFormatGetter.cs)
- [RePKG.Core/Texture/Interfaces/Data/ITex.cs](RePKG.Core/Texture/Interfaces/Data/ITex.cs)
- [RePKG.Core/Texture/Tex.cs](RePKG.Core/Texture/Tex.cs)
- [RePKG.Tests/TexDecompressingTests.cs](RePKG.Tests/TexDecompressingTests.cs)
- [RePKG.Tests/TexWriterTests.cs](RePKG.Tests/TexWriterTests.cs)

</details>



## Overview

The Texture Processing component of RePKG is responsible for reading, writing, and converting texture files used by Wallpaper Engine. This system handles various texture formats and container versions, providing functionality to extract image data from TEX files and convert them to standard image formats like PNG, GIF, and MP4.

For information about package processing, which may contain texture files, see [Package Processing](#3).

Sources: RePKG.Tests/TexDecompressingTests.cs, RePKG.Application/Texture/TexToImageConverter.cs

## Texture Data Model

The texture data model in RePKG consists of a hierarchical structure of interfaces and classes that represent different aspects of texture files.

### Texture Class Hierarchy

```mermaid
classDiagram
    class "ITex" {
        +string Magic1
        +string Magic2
        +ITexHeader Header
        +ITexImageContainer ImagesContainer
        +ITexFrameInfoContainer FrameInfoContainer
        +bool IsGif
        +bool IsVideoTexture
        +ITexImage FirstImage
        +bool HasFlag(TexFlags flag)
    }
    
    class "ITexHeader" {
        +TexFormat Format
        +TexFlags Flags
        +int ImageWidth
        +int ImageHeight
    }
    
    class "ITexImageContainer" {
        +string Magic
        +List~ITexImage~ Images
        +FreeImageFormat ImageFormat
        +TexImageContainerVersion ImageContainerVersion
    }
    
    class "ITexImage" {
        +List~ITexMipmap~ Mipmaps
        +ITexMipmap FirstMipmap
    }
    
    class "ITexMipmap" {
        +int Width
        +int Height
        +byte[] Bytes
        +bool IsLZ4Compressed
        +int DecompressedBytesCount
        +MipmapFormat Format
    }
    
    class "ITexFrameInfoContainer" {
        +string Magic
        +List~ITexFrameInfo~ Frames
        +int GifWidth
        +int GifHeight
    }
    
    class "ITexFrameInfo" {
        +int ImageId
        +float Frametime
        +float X
        +float Y
        +float Width
        +float Height
    }
    
    "ITex" *-- "ITexHeader" : contains
    "ITex" *-- "ITexImageContainer" : contains
    "ITex" *-- "ITexFrameInfoContainer" : contains
    "ITexImageContainer" *-- "ITexImage" : contains
    "ITexImage" *-- "ITexMipmap" : contains
    "ITexFrameInfoContainer" *-- "ITexFrameInfo" : contains
```

Sources: RePKG.Core/Texture/Interfaces/Data/ITex.cs, RePKG.Core/Texture/Tex.cs

### Key Components

- **ITex**: The main interface representing a texture file, containing header information and image data
- **ITexHeader**: Contains metadata about the texture like format, dimensions, and flags
- **ITexImageContainer**: Contains a collection of images and information about the container format
- **ITexImage**: Represents an image with multiple mipmap levels
- **ITexMipmap**: Contains the actual image data for a specific mipmap level
- **ITexFrameInfoContainer**: Contains frame information for animated textures (GIFs)
- **ITexFrameInfo**: Information about a single frame in an animated texture

Sources: RePKG.Core/Texture/Interfaces/Data/ITex.cs, RePKG.Core/Texture/Tex.cs

## Texture Reading Process

The texture reading process involves several specialized reader classes that work together to parse the different sections of a TEX file.

### Texture Reading Pipeline

```mermaid
flowchart TD
    subgraph "Input"
        input[".tex file"] --> reader["TexReader"]
    end
    
    subgraph "Reading Process"
        reader --> headerReader["TexHeaderReader"]
        reader --> imageContainerReader["TexImageContainerReader"]
        reader --> frameInfoReader["TexFrameInfoContainerReader"]
        
        imageContainerReader --> imageReader["TexImageReader"]
        imageReader --> mipmapDecompressor["TexMipmapDecompressor"]
    end
    
    subgraph "Output"
        headerReader --> texHeader["TexHeader"]
        imageContainerReader --> texImageContainer["TexImageContainer"]
        frameInfoReader --> texFrameInfoContainer["TexFrameInfoContainer"]
        
        texHeader --> texObject["Tex object"]
        texImageContainer --> texObject
        texFrameInfoContainer --> texObject
    end
```

Sources: RePKG.Application/Texture/TexReader.cs, RePKG.Tests/TexDecompressingTests.cs

### Container Versions

Texture image containers come in four versions, indicated by the magic string at the beginning of the container section:

| Version | Magic String | Description |
|---------|--------------|-------------|
| Version1 | TEXB0001 | Basic texture container |
| Version2 | TEXB0002 | Supports compressed mipmaps |
| Version3 | TEXB0003 | Adds support for image formats |
| Version4 | TEXB0004 | Adds support for MP4 videos |

Sources: RePKG.Application/Texture/TexImageContainerReader.cs, RePKG.Core/Texture/Enums/TexImageContainerVersion.cs

### Reading Process Details

1. **TexReader**: Coordinates the reading of all parts of the texture file
2. **TexHeaderReader**: Reads the header section containing format, dimensions, and flags
3. **TexImageContainerReader**: Reads the container magic and metadata, then delegates to TexImageReader
4. **TexImageReader**: Reads individual images and their mipmaps, handling different versions
5. **TexMipmapDecompressor**: Decompresses the mipmap data if it's compressed

Sources: RePKG.Application/Texture/TexImageContainerReader.cs, RePKG.Application/Texture/TexImageReader.cs

## Supported Texture Formats

RePKG supports various texture formats for both raw pixel data and compressed textures.

### Raw Pixel Formats

| Format | Description |
|--------|-------------|
| RGBA8888 | 4 bytes per pixel (Red, Green, Blue, Alpha) |
| R8 | 1 byte per pixel (Red channel only) |
| RG88 | 2 bytes per pixel (Red and Green channels) |

### Compressed Formats

| Format | Description |
|--------|-------------|
| DXT1 | Block compression format (1:8 compression ratio) |
| DXT3 | Block compression format (1:4 compression ratio) |
| DXT5 | Block compression format (1:4 compression ratio) |

### Special Types

- **GIF Textures**: Identified by the `IsGif` flag in `TexFlags`
- **Video Textures**: Identified by the `IsVideoTexture` flag in `TexFlags`

Sources: RePKG.Core/Texture/Enums/TexFormat.cs, RePKG.Core/Texture/Enums/MipmapFormat.cs, RePKG.Core/Texture/Enums/TexFlags.cs

## Texture Conversion

The TexToImageConverter class is responsible for converting texture data into standard image formats.

### Conversion Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        tex["Tex Object"] --> converter["TexToImageConverter"]
    end
    
    subgraph "Processing"
        converter --> formatDetection["Format Detection"]
        formatDetection --> |"Static Image"| pngConversion["PNG Conversion"]
        formatDetection --> |"Animated (IsGif)"| gifConversion["GIF Conversion"]
        formatDetection --> |"Video (IsVideoTexture)"| mp4Extraction["MP4 Extraction"]
    end
    
    subgraph "Output"
        pngConversion --> pngResult["PNG Image"]
        gifConversion --> gifResult["GIF Image"]
        mp4Extraction --> mp4Result["MP4 Video"]
    end
```

Sources: RePKG.Tests/TexDecompressingTests.cs

### Format Detection

The conversion process begins by examining the `TexFlags` in the header:

1. If `IsGif` flag is set, the texture is processed as an animated GIF
2. If `IsVideoTexture` flag is set, the texture is processed as a video
3. Otherwise, it's processed as a static image

Sources: RePKG.Core/Texture/Tex.cs, RePKG.Core/Texture/Enums/TexFlags.cs

## Testing and Validation

The system includes tests for validation of texture reading, writing, and conversion to ensure correct handling of all supported formats.

### Texture Decompression Tests

The `TexDecompressingTests` class validates texture decompression for various formats and versions, ensuring that:

1. The texture can be successfully read
2. The decompressed pixel data is correct
3. The texture can be converted to an image format

### Texture Writer Tests

The `TexWriterTests` class validates that:

1. Textures can be written to a binary format
2. The written texture matches the original when read back

Sources: RePKG.Tests/TexDecompressingTests.cs, RePKG.Tests/TexWriterTests.cs

## Implementation Details

### Reading Different Container Versions

The `TexImageContainerReader` class reads texture containers based on their version, identified by the magic string:

```
switch (container.Magic)
{
    case "TEXB0001":
    case "TEXB0002":
        break;
    case "TEXB0003":
        container.ImageFormat = (FreeImageFormat) reader.ReadInt32();
        break;
    case "TEXB0004":
        var format = (FreeImageFormat)reader.ReadInt32();
        var isVideoMp4 = reader.ReadInt32() == 1;
        if (format == FreeImageFormat.FIF_UNKNOWN)
        {
            if (isVideoMp4)
            {
                format = FreeImageFormat.FIF_MP4;
            }
        }
        container.ImageFormat = format;
        break;
    default:
        throw new UnknownMagicException(nameof(TexImageContainerReader), container.Magic);
}
```

Sources: RePKG.Application/Texture/TexImageContainerReader.cs

### Reading Mipmaps

The `TexImageReader` uses different methods to read mipmaps based on the container version:

```mermaid
flowchart TD
    start["PickMipmapReader"] --> containerVersion{"Container Version?"}
    
    containerVersion --> |"Version1"| readV1["ReadMipmapV1"]
    containerVersion --> |"Version2/3"| readV2V3["ReadMipmapV2And3"]
    containerVersion --> |"Version4"| readV4["ReadMipmapV4"]
    
    readV1 --> |"Width, Height, Bytes"| mipmapV1["TexMipmap"]
    readV2V3 --> |"Width, Height, IsLZ4Compressed, DecompressedBytesCount, Bytes"| mipmapV2V3["TexMipmap"]
    readV4 --> |"Additional params, Width, Height, IsLZ4Compressed, DecompressedBytesCount, Bytes"| mipmapV4["TexMipmap"]
```

Sources: RePKG.Application/Texture/TexImageReader.cs

---

# Page: Texture Data Model

# Texture Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Texture/TexHeaderReader.cs](RePKG.Application/Texture/TexHeaderReader.cs)
- [RePKG.Core/Texture/Enums/MipmapFormat.cs](RePKG.Core/Texture/Enums/MipmapFormat.cs)
- [RePKG.Core/Texture/Enums/TexFlags.cs](RePKG.Core/Texture/Enums/TexFlags.cs)
- [RePKG.Core/Texture/Helpers/MipmapFormatExtensions.cs](RePKG.Core/Texture/Helpers/MipmapFormatExtensions.cs)
- [RePKG.Core/Texture/Interfaces/Data/ITex.cs](RePKG.Core/Texture/Interfaces/Data/ITex.cs)
- [RePKG.Core/Texture/Interfaces/Data/ITexFrameInfo.cs](RePKG.Core/Texture/Interfaces/Data/ITexFrameInfo.cs)
- [RePKG.Core/Texture/Interfaces/ITexFrameInfoContainerReader.cs](RePKG.Core/Texture/Interfaces/ITexFrameInfoContainerReader.cs)
- [RePKG.Core/Texture/Interfaces/ITexHeaderReader.cs](RePKG.Core/Texture/Interfaces/ITexHeaderReader.cs)
- [RePKG.Core/Texture/Interfaces/ITexReader.cs](RePKG.Core/Texture/Interfaces/ITexReader.cs)
- [RePKG.Core/Texture/Tex.cs](RePKG.Core/Texture/Tex.cs)
- [RePKG.Core/Texture/TexFrameInfo.cs](RePKG.Core/Texture/TexFrameInfo.cs)
- [RePKG.Core/Texture/TexFrameInfoContainer.cs](RePKG.Core/Texture/TexFrameInfoContainer.cs)
- [RePKG.Core/Texture/TexMipmap.cs](RePKG.Core/Texture/TexMipmap.cs)

</details>



## Introduction

The Texture Data Model is a comprehensive set of interfaces and classes that define the structure of texture files in Wallpaper Engine. This model serves as the foundation for texture processing operations in RePKG, including reading, writing, and converting textures to standard image formats.

The model represents both static and animated textures, supporting various image formats, compression methods, and special features like GIFs and video textures.

For information about reading texture files, see [Reading Textures](#4.2). For converting textures to standard formats, see [Texture Conversion](#4.4).

## Class Hierarchy and Relationships

The Texture Data Model follows a hierarchical structure where each component has specific responsibilities:

```mermaid
classDiagram
    class "ITex" {
        +string Magic1
        +string Magic2
        +ITexHeader Header
        +ITexImageContainer ImagesContainer
        +ITexFrameInfoContainer FrameInfoContainer
        +bool IsGif
        +bool IsVideoTexture
        +ITexImage FirstImage
        +bool HasFlag(TexFlags flag)
    }
    
    class "ITexHeader" {
        +TexFormat Format
        +TexFlags Flags
        +int TextureWidth
        +int TextureHeight
        +int ImageWidth
        +int ImageHeight
        +uint UnkInt0
    }
    
    class "ITexImageContainer" {
        +string Magic
        +List~ITexImage~ Images
    }
    
    class "ITexImage" {
        +List~ITexMipmap~ Mipmaps
    }
    
    class "ITexMipmap" {
        +byte[] Bytes
        +int Width
        +int Height
        +int DecompressedBytesCount
        +bool IsLZ4Compressed
        +MipmapFormat Format
        +Stream GetBytesStream()
    }
    
    class "ITexFrameInfoContainer" {
        +string Magic
        +List~ITexFrameInfo~ Frames
        +int GifWidth
        +int GifHeight
    }
    
    class "ITexFrameInfo" {
        +int ImageId
        +float Frametime
        +float X
        +float Y
        +float Width
        +float WidthY
        +float HeightX
        +float Height
    }
    
    "ITex" *-- "ITexHeader" : contains
    "ITex" *-- "ITexImageContainer" : contains
    "ITex" *-- "ITexFrameInfoContainer" : contains
    "ITexImageContainer" *-- "ITexImage" : contains
    "ITexImage" *-- "ITexMipmap" : contains
    "ITexFrameInfoContainer" *-- "ITexFrameInfo" : contains
```

Sources: [RePKG.Core/Texture/Interfaces/Data/ITex.cs](), [RePKG.Core/Texture/Tex.cs](), [RePKG.Core/Texture/TexFrameInfoContainer.cs](), [RePKG.Core/Texture/Interfaces/Data/ITexFrameInfo.cs](), [RePKG.Core/Texture/TexFrameInfo.cs](), [RePKG.Core/Texture/TexMipmap.cs]()

## Texture File Structure

At a high level, a TEX file in Wallpaper Engine consists of:

```mermaid
graph TD
    subgraph "TEX File Structure"
        MG1["Magic1 (TEXV0005)"] --> HDR["Header Section"]
        HDR --> MG2["Magic2 (TEXI0001)"]
        MG2 --> IC["Image Container"]
        IC --> FIC["Frame Info Container (optional)"]
    end
    
    subgraph "Image Container"
        IC_MG["Magic"] --> IMG_LIST["List of Images"]
        IMG_LIST --> MIPMAP["List of Mipmaps per Image"]
    end
    
    subgraph "Frame Info Container"
        FIC_MG["Magic"] --> FRM_LIST["List of Frames"]
        FRM_LIST --> GIF_DIM["GIF Dimensions"]
    end
```

Sources: [RePKG.Core/Texture/Tex.cs:7-11](), [RePKG.Core/Texture/TexFrameInfoContainer.cs]()

## Core Components

### Tex

The `Tex` class is the primary implementation of the `ITex` interface, representing a complete texture file:

```mermaid
graph TD
    subgraph "Tex Class Structure"
        TEX["Tex"] --> MAGIC1["Magic1: TEXV0005"]
        TEX --> MAGIC2["Magic2: TEXI0001"]
        TEX --> HEADER["Header"]
        TEX --> IMGCONT["ImagesContainer"]
        TEX --> FRAMECONT["FrameInfoContainer"]
        TEX --> FLAG_METHODS["Flag Methods"]
    end
    
    subgraph "Flag Methods"
        FLAG_METHODS --> ISGIF["IsGif: HasFlag(TexFlags.IsGif)"]
        FLAG_METHODS --> ISVIDEO["IsVideoTexture: HasFlag(TexFlags.IsVideoTexture)"]
        FLAG_METHODS --> FIRSTIMG["FirstImage: First image in ImagesContainer"]
    end
```

The `Tex` class contains the following key properties:

| Property | Description |
|----------|-------------|
| `Magic1` | Always "TEXV0005", identifies the file as a TEX file |
| `Magic2` | Always "TEXI0001", indicates the beginning of the image data |
| `Header` | Contains metadata about the texture |
| `ImagesContainer` | Contains the actual image data |
| `FrameInfoContainer` | Contains animation data (for GIFs and videos) |
| `IsGif` | Indicates if the texture is an animated GIF |
| `IsVideoTexture` | Indicates if the texture is a video |

Sources: [RePKG.Core/Texture/Tex.cs](), [RePKG.Core/Texture/Interfaces/Data/ITex.cs]()

### TexHeader

The `TexHeader` contains metadata about the texture, including its format, dimensions, and special flags:

| Property | Description |
|----------|-------------|
| `Format` | The format of the texture (see `TexFormat` enum) |
| `Flags` | Special flags indicating texture properties (see `TexFlags` enum) |
| `TextureWidth` | Width of the texture |
| `TextureHeight` | Height of the texture |
| `ImageWidth` | Width of the image |
| `ImageHeight` | Height of the image |
| `UnkInt0` | Unknown value (possibly used for internal processing) |

Sources: [RePKG.Application/Texture/TexHeaderReader.cs:14-23]()

### TexImageContainer and TexImage

The `TexImageContainer` holds a collection of images, while each `TexImage` contains a set of mipmaps:

```mermaid
graph TD
    subgraph "Image Container Structure"
        IMG_CONT["TexImageContainer"] --> MAGIC["Magic: Container Identifier"]
        IMG_CONT --> IMAGES["Images: List of TexImage"]
    end
    
    subgraph "TexImage Structure"
        TEXIMG["TexImage"] --> MIPMAPS["Mipmaps: List of TexMipmap"]
    end
```

Sources: [RePKG.Core/Texture/Interfaces/Data/ITex.cs:10]()

### TexMipmap

The `TexMipmap` class represents a single mipmap level of an image, containing the actual pixel data:

| Property | Description |
|----------|-------------|
| `Bytes` | Raw byte array containing the image data |
| `Width` | Width of the mipmap |
| `Height` | Height of the mipmap |
| `DecompressedBytesCount` | Size of the decompressed data in bytes |
| `IsLZ4Compressed` | Indicates if the data is compressed using LZ4 |
| `Format` | Format of the mipmap data (see `MipmapFormat` enum) |
| `GetBytesStream()` | Method to get a stream of the mipmap bytes |

Sources: [RePKG.Core/Texture/TexMipmap.cs]()

### TexFrameInfoContainer and TexFrameInfo

For animated textures, the `TexFrameInfoContainer` holds information about each frame of the animation:

```mermaid
graph TD
    subgraph "Frame Info Container"
        FIC["TexFrameInfoContainer"] --> MAGIC["Magic: Container Identifier"]
        FIC --> FRAMES["Frames: List of TexFrameInfo"]
        FIC --> GIFW["GifWidth: Width of the GIF"]
        FIC --> GIFH["GifHeight: Height of the GIF"]
    end
    
    subgraph "Frame Info"
        FI["TexFrameInfo"] --> IMG_ID["ImageId: Index to the image"]
        FI --> FTIME["Frametime: Duration of the frame"]
        FI --> POS["X, Y: Position coordinates"]
        FI --> DIM["Width, Height: Dimensions"]
        FI --> EXDIM["WidthY, HeightX: Additional dimensions"]
    end
```

Sources: [RePKG.Core/Texture/TexFrameInfoContainer.cs](), [RePKG.Core/Texture/TexFrameInfo.cs](), [RePKG.Core/Texture/Interfaces/Data/ITexFrameInfo.cs]()

## Enumerations

### TexFlags

The `TexFlags` enum defines special flags for textures, implemented as a bit field:

| Flag | Value | Description |
|------|-------|-------------|
| `None` | 0 | No flags set |
| `NoInterpolation` | 1 | Disable interpolation when rendering |
| `ClampUVs` | 2 | Clamp texture coordinates to the range [0,1] |
| `IsGif` | 4 | Texture is an animated GIF |
| `IsVideoTexture` | 32 | Texture is a video |

Sources: [RePKG.Core/Texture/Enums/TexFlags.cs]()

### MipmapFormat

The `MipmapFormat` enum defines the various formats that can be used for mipmaps:

```mermaid
graph TD
    subgraph "MipmapFormat Categories"
        ROOT["MipmapFormat"] --> RAW["Raw Formats"]
        ROOT --> COMP["Compressed Formats"]
        ROOT --> VIDEO["Video Formats"]
        ROOT --> IMG["Image Formats (≥ 1000)"]
    end
    
    subgraph "Raw Formats"
        RAW --> RGBA["RGBA8888 (1)"]
        RAW --> R8["R8 (2)"]
        RAW --> RG88["RG88 (3)"]
    end
    
    subgraph "Compressed Formats"
        COMP --> DXT5["CompressedDXT5"]
        COMP --> DXT3["CompressedDXT3"]
        COMP --> DXT1["CompressedDXT1"]
    end
    
    subgraph "Video Formats"
        VIDEO --> MP4["VideoMp4"]
    end
    
    subgraph "Image Formats"
        IMG --> PNG["ImagePNG"]
        IMG --> GIF["ImageGIF"]
        IMG --> JPG["ImageJPEG"]
        IMG --> OTHERS["Other standard formats..."]
    end
```

The `MipmapFormat` enum includes over 40 different formats, broadly categorized as:

1. **Raw pixel formats** (values 1-3): Uncompressed pixel data
2. **Compressed formats**: DXT1, DXT3, DXT5 compression
3. **Video format**: MP4
4. **Standard image formats** (values ≥ 1000): PNG, GIF, JPEG, etc.

Sources: [RePKG.Core/Texture/Enums/MipmapFormat.cs]()

## Helper Extensions

### MipmapFormatExtensions

The `MipmapFormatExtensions` class provides utility methods for working with the `MipmapFormat` enum:

| Method | Description |
|--------|-------------|
| `IsImage(this MipmapFormat format)` | Checks if the format is an image format (value ≥ 1000) |
| `IsRawFormat(this MipmapFormat format)` | Checks if the format is a raw format (values 1-3) |
| `IsCompressed(this MipmapFormat format)` | Checks if the format is compressed (DXT1, DXT3, DXT5) |
| `GetFileExtension(this MipmapFormat format)` | Gets the file extension for the format |

These extension methods help determine the characteristics of a mipmap format and provide the appropriate file extension for saving converted textures.

Sources: [RePKG.Core/Texture/Helpers/MipmapFormatExtensions.cs]()

## Relationships with Other Components

The Texture Data Model interacts with several other components in the RePKG system:

```mermaid
graph TD
    subgraph "Data Model"
        MODEL["Texture Data Model"]
    end
    
    subgraph "Readers"
        TR["TexReader"]
        THR["TexHeaderReader"]
        TICR["TexImageContainerReader"]
        TFICR["TexFrameInfoContainerReader"]
    end
    
    subgraph "Writers"
        TW["TexWriter"]
        TICW["TexImageContainerWriter"]
        TFICW["TexFrameInfoContainerWriter"]
    end
    
    subgraph "Conversion"
        CONV["TexToImageConverter"]
    end
    
    TR --> MODEL
    THR --> MODEL
    TICR --> MODEL
    TFICR --> MODEL
    MODEL --> TW
    MODEL --> TICW
    MODEL --> TFICW
    MODEL --> CONV
```

Sources: [RePKG.Core/Texture/Interfaces/ITexReader.cs](), [RePKG.Core/Texture/Interfaces/ITexHeaderReader.cs](), [RePKG.Core/Texture/Interfaces/ITexFrameInfoContainerReader.cs]()

## Summary

The Texture Data Model provides a structured representation of texture files used in Wallpaper Engine. It supports various texture formats, compression methods, and special features like animations and videos. The model serves as the foundation for all texture-related operations in RePKG, including reading, writing, and converting textures to standard image formats.

---

# Page: Reading Textures

# Reading Textures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Texture/TexFrameInfoContainerReader.cs](RePKG.Application/Texture/TexFrameInfoContainerReader.cs)
- [RePKG.Application/Texture/TexImageContainerReader.cs](RePKG.Application/Texture/TexImageContainerReader.cs)
- [RePKG.Application/Texture/TexImageReader.cs](RePKG.Application/Texture/TexImageReader.cs)
- [RePKG.Application/Texture/TexJsonInfoGenerator.cs](RePKG.Application/Texture/TexJsonInfoGenerator.cs)
- [RePKG.Application/Texture/TexReader.cs](RePKG.Application/Texture/TexReader.cs)
- [RePKG.Core/Texture/Enums/FreeImageFormat.cs](RePKG.Core/Texture/Enums/FreeImageFormat.cs)
- [RePKG.Core/Texture/Enums/TexFormat.cs](RePKG.Core/Texture/Enums/TexFormat.cs)
- [RePKG.Core/Texture/Enums/TexImageContainerVersion.cs](RePKG.Core/Texture/Enums/TexImageContainerVersion.cs)
- [RePKG.Core/Texture/Helpers/EnumExtensions.cs](RePKG.Core/Texture/Helpers/EnumExtensions.cs)
- [RePKG.Core/Texture/Helpers/TexMipmapFormatGetter.cs](RePKG.Core/Texture/Helpers/TexMipmapFormatGetter.cs)
- [RePKG.Core/Texture/Interfaces/ITexJsonInfoGenerator.cs](RePKG.Core/Texture/Interfaces/ITexJsonInfoGenerator.cs)
- [RePKG.Core/Texture/TexImage.cs](RePKG.Core/Texture/TexImage.cs)
- [RePKG.Tests/TexDecompressingTests.cs](RePKG.Tests/TexDecompressingTests.cs)
- [RePKG.Tests/TexWriterTests.cs](RePKG.Tests/TexWriterTests.cs)

</details>



## Purpose and Scope

This document details the process of reading texture (.tex) files within the RePKG system. It covers the core components involved in parsing TEX files, the reading process flow, and how different versions of the texture format are handled. For information about converting textures to standard image formats, see [Texture Conversion](#4.4). For writing texture files, see [Writing Textures](#4.3).

## Texture Reading Architecture

The texture reading system is composed of specialized components that work together to parse different parts of a TEX file. The following diagram shows the key components and their relationships:

```mermaid
graph TD
    Client["Client Code"] --> TexReader["TexReader"]
    TexReader --> TexHeaderReader["TexHeaderReader"]
    TexReader --> TexImageContainerReader["TexImageContainerReader"]
    TexReader --> TexFrameInfoContainerReader["TexFrameInfoContainerReader"]
    
    TexImageContainerReader --> TexImageReader["TexImageReader"]
    TexImageReader --> TexMipmapDecompressor["TexMipmapDecompressor"]
```

Sources: [RePKG.Application/Texture/TexReader.cs:23-36](), [RePKG.Tests/TexWriterTests.cs:18-28]()

## Texture Reading Process Flow

Reading a texture file involves several steps, coordinated by the `TexReader` class:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant TR as "TexReader"
    participant THR as "TexHeaderReader"
    participant TICR as "TexImageContainerReader"
    participant TIR as "TexImageReader"
    participant TFICR as "TexFrameInfoContainerReader"
    
    Client->>TR: ReadFrom(BinaryReader)
    TR->>TR: Read Magic Strings
    Note over TR: Verify Magic1 = "TEXV0005" and Magic2 = "TEXI0001"
    
    TR->>THR: ReadFrom(BinaryReader)
    THR-->>TR: Return ITexHeader
    
    TR->>TICR: ReadFrom(BinaryReader, texFormat)
    
    TICR->>TICR: Read Container Magic
    TICR->>TICR: Read Image Count
    
    loop For each image
        TICR->>TIR: ReadFrom(BinaryReader, container, texFormat)
        TIR-->>TICR: Return ITexImage
    end
    
    TICR-->>TR: Return ITexImageContainer
    
    alt If texture is a GIF
        TR->>TFICR: ReadFrom(BinaryReader)
        TFICR-->>TR: Return ITexFrameInfoContainer
    end
    
    TR-->>Client: Return ITex
```

Sources: [RePKG.Application/Texture/TexReader.cs:38-59]()

## Key Components

### TexReader

The `TexReader` class is the main entry point for reading texture files. It orchestrates the reading process by delegating to specialized readers for different parts of the texture.

| Method | Description |
|--------|-------------|
| `ReadFrom(BinaryReader)` | Reads a complete texture from the provided binary stream |
| `static Default` | Factory property that creates a default instance with all required dependencies |

Sources: [RePKG.Application/Texture/TexReader.cs:8-60]()

### TexHeaderReader

Responsible for reading the texture header information, which contains metadata about the texture.

### TexImageContainerReader

Reads the image container data, which includes information about the image format and the actual image data.

```mermaid
flowchart TD
    Start["Start Reading Container"] --> ReadMagic["Read Container Magic String"]
    ReadMagic --> ReadImageCount["Read Image Count"]
    
    ReadImageCount --> CheckMagic{"Check Magic Version"}
    
    CheckMagic -->|"TEXB0001" or "TEXB0002"| ReadImages["Read Images"]
    CheckMagic -->|"TEXB0003"| ReadFormat["Read Image Format"]
    CheckMagic -->|"TEXB0004"| ReadFormatAndFlags["Read Format and Video Flag"]
    
    ReadFormat --> ReadImages
    ReadFormatAndFlags --> ReadImages
    
    ReadImages --> ReturnContainer["Return Container"]
```

The container magic string (like "TEXB0001", "TEXB0002", etc.) indicates the version of the container format. Each version has slightly different data structures.

Sources: [RePKG.Application/Texture/TexImageContainerReader.cs:17-77]()

### TexImageReader

Reads individual images from the container, which consist of multiple mipmaps.

```mermaid
flowchart TD
    Start["Start Reading Image"] --> ReadMipmapCount["Read Mipmap Count"]
    ReadMipmapCount --> SelectReader["Select Mipmap Reader Based on Container Version"]
    
    SelectReader --> ReadMipmaps["Read Mipmaps"]
    
    ReadMipmaps --> CheckDecompress{"Decompress Mipmaps?"}
    CheckDecompress -->|Yes| DecompressMipmaps["Decompress Mipmaps"]
    CheckDecompress -->|No| ReturnImage
    
    DecompressMipmaps --> ReturnImage["Return Image"]
```

Sources: [RePKG.Application/Texture/TexImageReader.cs:19-52]()

### Handling Different Mipmap Versions

The `TexImageReader` supports different versions of the mipmap format:

| Version | Method | Format Structure |
|---------|--------|------------------|
| Version 1 | `ReadMipmapV1` | Width, Height, Bytes |
| Version 2/3 | `ReadMipmapV2And3` | Width, Height, IsLZ4Compressed, DecompressedBytesCount, Bytes |
| Version 4 | `ReadMipmapV4` | Additional metadata parameters, Width, Height, IsLZ4Compressed, DecompressedBytesCount, Bytes |

Sources: [RePKG.Application/Texture/TexImageReader.cs:54-106](), [RePKG.Application/Texture/TexImageReader.cs:133-150]()

### TexFrameInfoContainerReader

Reads frame information for animated textures (GIFs), including frame timing and positioning data.

```mermaid
flowchart TD
    Start["Start Reading Frame Info"] --> ReadMagic["Read Container Magic String"]
    ReadMagic --> ReadFrameCount["Read Frame Count"]
    
    ReadFrameCount --> CheckMagic{"Check Magic Version"}
    
    CheckMagic -->|"TEXS0001"| ReadFramesV1["Read Frames (Integer Coordinates)"]
    CheckMagic -->|"TEXS0002" or "TEXS0003"| ReadFramesV2V3["Read Frames (Float Coordinates)"]
    
    CheckMagic -->|"TEXS0003"| ReadDimensions["Read GIF Width and Height"]
    
    ReadFramesV1 --> CalculateDimensions["Calculate GIF Dimensions from First Frame"]
    ReadFramesV2V3 --> CalculateDimensions
    ReadDimensions --> ReturnContainer["Return Container"]
    CalculateDimensions --> ReturnContainer
```

Sources: [RePKG.Application/Texture/TexFrameInfoContainerReader.cs:10-90]()

## Container Versions and Format Support

The texture reading system supports multiple container versions:

| Container Version | Magic String | Additional Features |
|-------------------|--------------|---------------------|
| Version 1 | "TEXB0001" | Basic image data |
| Version 2 | "TEXB0002" | Compressed mipmaps |
| Version 3 | "TEXB0003" | Image format specification |
| Version 4 | "TEXB0004" | Additional metadata and MP4 support |

Similarly for frame info containers:

| Frame Info Version | Magic String | Features |
|--------------------|--------------|----------|
| Version 1 | "TEXS0001" | Integer coordinates |
| Version 2 | "TEXS0002" | Float coordinates |
| Version 3 | "TEXS0003" | Float coordinates, explicit GIF dimensions |

These versions correspond to the `TexImageContainerVersion` enum values.

Sources: [RePKG.Core/Texture/Enums/TexImageContainerVersion.cs:1-10](), [RePKG.Application/Texture/TexImageContainerReader.cs:35-57](), [RePKG.Application/Texture/TexFrameInfoContainerReader.cs:24-37]()

## Format Validation

All texture formats are validated during the reading process to ensure they are supported:

```mermaid
flowchart TD
    Start["Start Format Validation"] --> CheckTexFormat{"Is TexFormat Valid?"}
    
    CheckTexFormat -->|Yes| CheckImageFormat{"Is ImageFormat Valid?"}
    CheckTexFormat -->|No| ThrowException["Throw EnumNotValidException"]
    
    CheckImageFormat -->|Yes| FormatValid["Format Valid"]
    CheckImageFormat -->|No| ThrowException2["Throw EnumNotValidException"]
```

The system supports various texture formats including RGBA8888, DXT1, DXT3, DXT5, RG88, and R8, as well as numerous image formats like JPEG, PNG, and MP4.

Sources: [RePKG.Core/Texture/Helpers/EnumExtensions.cs:6-29](), [RePKG.Core/Texture/Enums/TexFormat.cs:1-12](), [RePKG.Core/Texture/Enums/FreeImageFormat.cs:1-195]()

## Test Cases

The system includes comprehensive tests for various texture formats and versions, ensuring robust texture reading:

| Test Case Category | Examples |
|--------------------|----------|
| DXT Formats | DXT1, DXT3, DXT5 |
| Raw Formats | RGBA8888, RG88, R8 |
| Animated | GIF (with rotated frames) |
| Compressed | JPEG |
| Video | MP4 |

Sources: [RePKG.Tests/TexDecompressingTests.cs:29-47]()

## Using the Texture Reader

To read a texture file, instantiate a `TexReader` and call its `ReadFrom` method with a `BinaryReader`:

```csharp
// Create a default TexReader with all dependencies
var reader = TexReader.Default;

// Read a texture from a file
using (var fileStream = File.OpenRead("path/to/texture.tex"))
using (var binaryReader = new BinaryReader(fileStream, Encoding.UTF8))
{
    ITex texture = reader.ReadFrom(binaryReader);
    // Now you can access the texture data
}
```

Alternatively, you can manually construct a `TexReader` with custom components:

```csharp
var headerReader = new TexHeaderReader();
var mipmapDecompressor = new TexMipmapDecompressor();
var mipmapReader = new TexImageReader(mipmapDecompressor);
var containerReader = new TexImageContainerReader(mipmapReader);
var frameInfoReader = new TexFrameInfoContainerReader();

var reader = new TexReader(headerReader, containerReader, frameInfoReader);
```

Sources: [RePKG.Application/Texture/TexReader.cs:24-35](), [RePKG.Tests/TexDecompressingTests.cs:24-25]()

---

# Page: Writing Textures

# Writing Textures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Texture/Writer/TexFrameInfoContainerWriter.cs](RePKG.Application/Texture/Writer/TexFrameInfoContainerWriter.cs)
- [RePKG.Application/Texture/Writer/TexImageContainerWriter.cs](RePKG.Application/Texture/Writer/TexImageContainerWriter.cs)
- [RePKG.Application/Texture/Writer/TexImageWriter.cs](RePKG.Application/Texture/Writer/TexImageWriter.cs)
- [RePKG.Application/Texture/Writer/TexWriter.cs](RePKG.Application/Texture/Writer/TexWriter.cs)
- [RePKG.Tests/TexDecompressingTests.cs](RePKG.Tests/TexDecompressingTests.cs)
- [RePKG.Tests/TexWriterTests.cs](RePKG.Tests/TexWriterTests.cs)

</details>



This page documents the texture writing functionality in RePKG, focusing on how the system writes texture data back to binary format. For information about reading textures, see [Reading Textures](#4.2), and for details about the texture data model, refer to [Texture Data Model](#4.1).

## Overview

The texture writing subsystem provides functionality to serialize texture data (represented by the `ITex` interface) to binary format. This process is essential for:

1. Preserving textures after modification
2. Creating new textures programmatically
3. Supporting the round-trip workflow (extract → modify → repackage)

```mermaid
graph TD
    subgraph "Texture Writing System"
        TW["TexWriter"]
        THW["TexHeaderWriter"]
        TICW["TexImageContainerWriter"]
        TIW["TexImageWriter"]
        TFICW["TexFrameInfoContainerWriter"]
        
        TW --> THW
        TW --> TICW
        TW --> TFICW
        TICW --> TIW
    end

    ITex["ITex object"] --> TW
    TW --> Binary["Binary Output"]
```

Sources: [RePKG.Application/Texture/Writer/TexWriter.cs:8-57]()

## TexWriter

The `TexWriter` class serves as the main entry point for writing textures. It orchestrates the writing process by delegating to specialized writer components.

### Structure

`TexWriter` depends on three specialized writer components:

1. `ITexHeaderWriter` - For writing texture header data
2. `ITexImageContainerWriter` - For writing image container data
3. `ITexFrameInfoContainerWriter` - For writing frame information (for animated textures)

### Creating a TexWriter

The simplest way to obtain a `TexWriter` instance is through the static `Default` property:

```mermaid
sequenceDiagram
    participant Client
    participant TexWriter
    participant HeaderWriter as "TexHeaderWriter"
    participant ImageWriter as "TexImageWriter"
    participant ContainerWriter as "TexImageContainerWriter"
    participant FrameInfoWriter as "TexFrameInfoContainerWriter"
    
    Client->>TexWriter: Default
    TexWriter->>HeaderWriter: new TexHeaderWriter()
    TexWriter->>ImageWriter: new TexImageWriter()
    TexWriter->>ContainerWriter: new TexImageContainerWriter(mipmapWriter)
    TexWriter->>FrameInfoWriter: new TexFrameInfoContainerWriter()
    TexWriter-->>Client: return new TexWriter(writers...)
```

Sources: [RePKG.Application/Texture/Writer/TexWriter.cs:24-35]()

### Basic Usage

To write a texture:

1. Create a `BinaryWriter`
2. Get a `TexWriter` instance
3. Call `WriteTo` with the writer and texture

Example usage pattern:

```mermaid
sequenceDiagram
    participant Client
    participant TexWriter
    participant BinaryWriter
    
    Client->>BinaryWriter: Create with stream
    Client->>TexWriter: Get instance (Default or custom)
    Client->>TexWriter: WriteTo(writer, tex)
    TexWriter->>BinaryWriter: Write texture data
    BinaryWriter-->>Client: (File written)
```

Sources: [RePKG.Tests/TexWriterTests.cs:63-69]()

## Writing Process

The texture writing process follows a hierarchical pattern that matches the structure of the texture data model.

### Main Process Flow

```mermaid
graph TD
    subgraph "TexWriter.WriteTo"
        WriteMagic["Write Magic Strings"]
        WriteHeader["Write Header"]
        WriteImages["Write Images Container"]
        WriteFrameInfo["Write Frame Info Container (if GIF)"]
    end
    
    WriteMagic --> WriteHeader
    WriteHeader --> WriteImages
    WriteImages --> WriteFrameInfo
```

Sources: [RePKG.Application/Texture/Writer/TexWriter.cs:37-56]()

### Validation

The `TexWriter` performs validation checks before writing:

1. Ensures the writer and texture are not null
2. Validates the magic strings ("TEXV0005" and "TEXI0001")

If any validation fails, exceptions are thrown to prevent corrupted output.

Sources: [RePKG.Application/Texture/Writer/TexWriter.cs:39-46]()

## Component Writers

### TexHeaderWriter

The header writer serializes the basic metadata about the texture, including:
- Format
- Flags 
- Image dimensions

### TexImageContainerWriter

This component writes the image container data, which includes:

1. The container magic (determining version)
2. Number of images
3. Image format (for Version 3 containers)
4. The images themselves (delegated to `TexImageWriter`)

```mermaid
graph TD
    subgraph "TexImageContainerWriter.WriteTo"
        WriteMagic["Write Magic"]
        WriteImageCount["Write Image Count"]
        CheckVersion["Check Container Version"]
        WriteImageFormat["Write Image Format (V3 only)"]
        WriteImages["Write Each Image"]
    end
    
    WriteMagic --> WriteImageCount
    WriteImageCount --> CheckVersion
    CheckVersion -->|"Version 3"| WriteImageFormat
    CheckVersion -->|"Version 1/2"| WriteImages
    WriteImageFormat --> WriteImages
```

Sources: [RePKG.Application/Texture/Writer/TexImageContainerWriter.cs:17-43]()

### TexImageWriter

This component handles writing individual texture images and their mipmaps. It adapts its behavior based on the container version.

```mermaid
graph TD
    subgraph "TexImageWriter.WriteTo"
        SelectWriter["Select Mipmap Writer"]
        WriteMipmapCount["Write Mipmap Count"]
        ForEachMipmap["For Each Mipmap"]
        WriteMipmap["Write Mipmap"]
    end
    
    SelectWriter --> WriteMipmapCount
    WriteMipmapCount --> ForEachMipmap
    ForEachMipmap --> WriteMipmap
```

Sources: [RePKG.Application/Texture/Writer/TexImageWriter.cs:9-22]()

### Mipmap Writing

The mipmap writing process varies by container version:

1. **Version 1**:
   - Width and height
   - Bytes length
   - Uncompressed bytes
   
2. **Version 2/3**:
   - Width and height
   - LZ4 compression flag
   - Decompressed bytes count
   - Bytes length
   - Bytes data

Sources: [RePKG.Application/Texture/Writer/TexImageWriter.cs:24-70]()

### TexFrameInfoContainerWriter

Handles writing frame information for animated textures (GIFs). Supports multiple versions:

```mermaid
graph TD
    subgraph "TexFrameInfoContainerWriter.WriteTo"
        WriteMagic["Write Magic"]
        WriteFrameCount["Write Frame Count"]
        CheckMagic["Check Magic Version"]
        WriteV1["Write V1 Format"]
        WriteV2["Write V2 Format"]
        WriteV3["Write V3 Format"]
    end
    
    WriteMagic --> WriteFrameCount
    WriteFrameCount --> CheckMagic
    CheckMagic -->|"TEXS0001"| WriteV1
    CheckMagic -->|"TEXS0002"| WriteV2
    CheckMagic -->|"TEXS0003"| WriteV3
```

The key differences between versions:

- **V1**: Integer coordinates
- **V2**: Float coordinates
- **V3**: Adds GIF width and height information

Sources: [RePKG.Application/Texture/Writer/TexFrameInfoContainerWriter.cs:8-79]()

## Version Support

The texture writing system supports multiple versions of the texture format, accommodating different Wallpaper Engine texture variations.

### Supported Texture Containers

| Container Version | Magic String | Features |
|-------------------|--------------|----------|
| Version 1         | TEXB0001     | Basic format, no compression |
| Version 2         | TEXB0002     | LZ4 compression support |
| Version 3         | TEXB0003     | Image format information |

### Supported Frame Info Containers

| Container Version | Magic String | Features |
|-------------------|--------------|----------|
| Version 1         | TEXS0001     | Integer coordinates |
| Version 2         | TEXS0002     | Float coordinates |
| Version 3         | TEXS0003     | GIF dimensions added |

Sources: [RePKG.Tests/TexWriterTests.cs:37-50](), [RePKG.Application/Texture/Writer/TexFrameInfoContainerWriter.cs:18-34]()

## Testing and Validation

The texture writing functionality is validated through comprehensive tests that ensure:

1. Writer output matches the expected binary format
2. Round-trip operations (read → write → read) produce identical results

This ensures that the writing system can accurately serialize all supported texture formats.

```mermaid
sequenceDiagram
    participant TestCase
    participant Reader as "TexReader"
    participant Writer as "TexWriter"
    participant Memory as "MemoryStream"
    
    TestCase->>Reader: Read input texture
    Reader-->>TestCase: ITex object
    TestCase->>Memory: Create MemoryStream
    TestCase->>Writer: WriteTo(writer, tex)
    TestCase->>TestCase: Compare input and output bytes
```

Sources: [RePKG.Tests/TexWriterTests.cs:52-84]()

## Usage Example

To use the texture writing system:

1. Load or create an `ITex` object
2. Set up a destination stream and BinaryWriter
3. Write the texture using `TexWriter`

```mermaid
graph TD
    subgraph "Usage Example"
        Begin["Start"]
        CreateTex["Create/Modify ITex object"]
        CreateWriter["Get TexWriter.Default"]
        SetupStream["Set up output stream"]
        WriteTex["writer.WriteTo(stream, tex)"]
        End["End"]
    end
    
    Begin --> CreateTex
    CreateTex --> CreateWriter
    CreateWriter --> SetupStream
    SetupStream --> WriteTex
    WriteTex --> End
```

Sources: [RePKG.Tests/TexWriterTests.cs:65-69]()

---

# Page: Texture Conversion

# Texture Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Texture/Helpers/RG88.cs](RePKG.Application/Texture/Helpers/RG88.cs)
- [RePKG.Application/Texture/TexToImageConverter.cs](RePKG.Application/Texture/TexToImageConverter.cs)
- [RePKG.Tests/TexDecompressingTests.cs](RePKG.Tests/TexDecompressingTests.cs)
- [RePKG.Tests/TexWriterTests.cs](RePKG.Tests/TexWriterTests.cs)

</details>



This document details the process of converting Wallpaper Engine's TEX files into standard image formats such as PNG, GIF, and MP4. This functionality represents the final stage in the texture extraction process, where parsed TEX data structures are transformed into usable image files. For information about reading TEX files prior to conversion, see [Reading Textures](#4.2).

## Overview

The texture conversion functionality is implemented primarily in the `TexToImageConverter` class. This component takes ITex objects (described in [Texture Data Model](#4.1)) and converts them into one of three target formats depending on the source material:

- Static images → PNG
- Animated sequences → GIF
- Video textures → MP4

The converter produces an `ImageResult` containing the converted binary data and format information, which can then be written to disk.

## Conversion Decision Flow

The conversion process follows different paths based on the texture type:

```mermaid
flowchart TD
    A["ConvertToImage(ITex)"] --> B{"tex.IsVideoTexture?"}
    B -- Yes --> C["Extract MP4 Data"]
    B -- No --> D{"tex.IsGif?"}
    D -- Yes --> E["ConvertToGif(tex)"]
    D -- No --> F{"Is Raw Format?"}
    F -- Yes --> G["Convert to PNG"]
    F -- No --> H["Return Raw Data"]
    
    C --> I["Return MP4 Result"]
    E --> J["Return GIF Result"]
    G --> K["Return PNG Result"]
    H --> L["Return Original Format"]
```

Sources: [RePKG.Application/Texture/TexToImageConverter.cs:15-77]()

## Core Components

The main classes involved in texture conversion:

```mermaid
classDiagram
    class TexToImageConverter {
        +ConvertToImage(ITex) ImageResult
        +GetConvertedFormat(ITex) MipmapFormat
        -ConvertToGif(ITex) ImageResult
        -ImageFromRawFormat(MipmapFormat, byte[], int, int) Image
    }
    
    class ImageResult {
        +byte[] Bytes
        +MipmapFormat Format
    }
    
    class ITex {
        +ITexHeader Header
        +ITexImageContainer ImagesContainer
        +ITexFrameInfoContainer FrameInfoContainer
        +bool IsGif
        +bool IsVideoTexture
    }
    
    TexToImageConverter ..> ImageResult : "creates"
    TexToImageConverter ..> ITex : "converts"
```

Sources: [RePKG.Application/Texture/TexToImageConverter.cs:1-188]()

## Conversion Processes by Texture Type

### Video Texture Conversion

Video textures are essentially MP4 files embedded within TEX containers. The conversion process for these is straightforward:

1. Extract the raw bytes from the first mipmap
2. Verify the MP4 header by checking for standard magic signatures:
   - "ftypisom"
   - "ftypmsnv"
   - "ftypmp42"
3. Return the bytes with `MipmapFormat.VideoMp4` format

```mermaid
sequenceDiagram
    participant Converter as "TexToImageConverter"
    participant Texture as "ITex"
    participant Mipmap as "First Mipmap"
    
    Converter->>Texture: Check IsVideoTexture flag
    Texture-->>Converter: true
    Converter->>Mipmap: Get Bytes
    Mipmap-->>Converter: Return byte array
    Converter->>Converter: Verify MP4 magic header
    Note over Converter: Check for "ftypisom", "ftypmsnv", or "ftypmp42"
    Converter->>Converter: Return bytes with VideoMp4 format
```

Sources: [RePKG.Application/Texture/TexToImageConverter.cs:24-45]()

### GIF Texture Conversion

Converting TEX files to GIFs is more complex as it involves reconstructing an animated GIF from multiple frames:

1. Create a base image with dimensions from `FrameInfoContainer`
2. Generate individual images for each frame in the `ImagesContainer`
3. For each frame defined in the `FrameInfoContainer`:
   - Calculate crop coordinates and rotation angle
   - Crop and rotate the corresponding frame image
   - Set the frame delay based on the `Frametime` property
   - Add the frame to the base image
4. Remove the initialization frame
5. Encode the result as a GIF

```mermaid
flowchart TD
    A["ConvertToGif(ITex)"] --> B["Create base image with\nFrameInfoContainer dimensions"]
    B --> C["Create images for each frame\nin ImagesContainer"]
    C --> D["Process each FrameInfo"]
    D --> E["Calculate crop coordinates\nand rotation angle"]
    E --> F["Crop and rotate frame"]
    F --> G["Set frame delay using Frametime"]
    G --> H["Add frame to base image"]
    H --> I["Loop for all frames"]
    I --> J["Remove initialization frame"]
    J --> K["Encode as GIF"]
    K --> L["Return ImageResult"]
```

Sources: [RePKG.Application/Texture/TexToImageConverter.cs:96-156]()

### Static Image Conversion

For static images, the conversion depends on the pixel format:

1. Get the first mipmap from the first image
2. If the format is compressed, throw an exception (compression must be decoded first)
3. If the format is a raw format (R8, RG88, or RGBA8888):
   - Convert from raw pixel data to an image
   - Crop if necessary to match header dimensions
   - Encode as PNG
4. Otherwise, return the raw bytes with their original format

```mermaid
sequenceDiagram
    participant Converter as "TexToImageConverter"
    participant Texture as "ITex"
    participant Mipmap as "First Mipmap"
    participant ImageSharp as "SixLabors.ImageSharp"
    
    Converter->>Texture: Get FirstImage.FirstMipmap
    Texture-->>Converter: Return mipmap
    Converter->>Mipmap: Check Format
    
    alt Format is compressed
        Converter-->>Converter: Throw exception
    else Format is raw (R8, RG88, RGBA8888)
        Converter->>Converter: Call ImageFromRawFormat
        Converter->>ImageSharp: Create image from pixel data
        
        alt Dimensions need adjustment
            Converter->>ImageSharp: Crop to match header dimensions
        end
        
        Converter->>ImageSharp: Encode as PNG
        ImageSharp-->>Converter: Return PNG bytes
    else Other format
        Converter->>Converter: Return raw bytes with original format
    end
```

Sources: [RePKG.Application/Texture/TexToImageConverter.cs:47-77](), [RePKG.Application/Texture/TexToImageConverter.cs:158-180]()

## Raw Format Support

The `ImageFromRawFormat` method handles conversion from raw pixel formats to images:

| Format | Description | Implementation |
|--------|-------------|----------------|
| R8 | 8-bit grayscale | `L8` pixel format |
| RG88 | Red-Green channels | Custom `RG88` pixel format |
| RGBA8888 | Full color with alpha | `Rgba32` pixel format |

The converter uses the SixLabors.ImageSharp library for image processing, with a custom `RG88` pixel format implementation to handle Wallpaper Engine's specific format:

```mermaid
classDiagram
    class RG88 {
        +byte R
        +byte G
        +FromVector4(Vector4)
        +ToVector4() Vector4
        +ToRgba32(ref Rgba32)
    }
    
    class IPixel {
        +Interface methods
    }
    
    class IPackedVector {
        +Interface methods
    }
    
    RG88 ..|> IPixel
    RG88 ..|> IPackedVector
```

Sources: [RePKG.Application/Texture/Helpers/RG88.cs:10-176]()

## Testing and Validation

The texture conversion functionality is thoroughly tested in the `TexDecompressingTests` class, which ensures correct conversion for various texture formats:

```mermaid
flowchart TD
    A["TestTexDecompressing(string name)"] --> B["Load test TEX file"]
    B --> C["Read into ITex object"]
    C --> D["Convert to image"]
    D --> E["Validate output bytes"]
    D --> F["Save to output directory"]
```

The tests cover a wide range of formats:
- Static textures (DXT1, DXT3, DXT5, RGBA8888)
- GIF textures
- Video textures
- Various container versions (V1, V2, V3, V4)

Sources: [RePKG.Tests/TexDecompressingTests.cs:29-69]()

## Integration with RePKG

The texture conversion component is used in the extraction workflow as follows:

```mermaid
flowchart LR
    A["Extract Command"] --> B["Read PKG File"]
    B --> C["Extract TEX Entries"]
    C --> D["Read TEX Data using TexReader"]
    D --> E["Convert TEX to Images using TexToImageConverter"]
    E --> F["Save to Output Directory"]
```

When a user executes the `extract` command, the system automatically converts extracted TEX files to standard formats, making them immediately usable outside of Wallpaper Engine.

Sources: [RePKG.Tests/TexDecompressingTests.cs:70-78]()

## Summary

The texture conversion component in RePKG efficiently transforms Wallpaper Engine's proprietary TEX format into standard image formats. It handles various texture types and formats, including static images, animated GIFs, and video textures. The component is well-integrated with the rest of the system and thoroughly tested to ensure reliable conversion results.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [RePKG.Application/RePKG.Application.csproj](RePKG.Application/RePKG.Application.csproj)
- [RePKG.Tests/RePKG.Tests.csproj](RePKG.Tests/RePKG.Tests.csproj)
- [RePKG/RePKG.csproj](RePKG/RePKG.csproj)
- [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)

</details>



## Purpose and Scope

This guide is intended for developers who want to understand, extend, or contribute to the RePKG codebase. It provides information about the project structure, development environment setup, testing framework, and third-party dependencies. For detailed information about specific subsystems, please refer to the relevant sections:

- For command-line usage, see [Command-Line Interface](#2)
- For texture processing details, see [Texture Processing](#4)
- For package handling, see [Package Processing](#3)

## Project Setup

### Repository Structure

RePKG follows a multi-project solution structure that separates concerns and promotes maintainability.

```mermaid
graph TD
    subgraph "Solution Structure"
        ROOT["Repository Root"]
        REPKG["RePKG - Command-line executable"]
        APP["RePKG.Application - Business logic"]
        CORE["RePKG.Core - Domain models and interfaces"]
        TESTS["RePKG.Tests - Unit tests"]
        
        ROOT --> REPKG
        ROOT --> APP
        ROOT --> CORE
        ROOT --> TESTS
        
        REPKG --> APP
        APP --> CORE
        TESTS --> APP
    end
```

Sources: [RePKG/RePKG.csproj:10-13](), [RePKG.Application/RePKG.Application.csproj:8-10](), [RePKG.Tests/RePKG.Tests.csproj:14-16]()

### Technology Stack

The project uses the following technology stack:

| Component | Technology |
|-----------|------------|
| Framework | .NET Framework 4.7.2 (executable), .NET Standard 2.0 (libraries) |
| Build System | MSBuild / .NET SDK |
| Testing | NUnit |
| Package Management | NuGet |
| Image Processing | SixLabors.ImageSharp |
| Serialization | Newtonsoft.Json |
| Compression | K4os.Compression.LZ4 |
| CLI Parsing | CommandLineParser |

Sources: [RePKG/RePKG.csproj:5-6](), [RePKG.Application/RePKG.Application.csproj:3-4](), [RePKG.Tests/RePKG.Tests.csproj:3-5]()

### Development Environment Setup

To set up your development environment for RePKG:

1. Clone the repository
2. Open the solution in Visual Studio 2019 or later
3. Restore NuGet packages
4. Build the solution

```mermaid
flowchart LR
    subgraph "Development Workflow"
        CLONE["Clone Repository"] --> OPEN["Open Solution"]
        OPEN --> RESTORE["Restore Packages"]
        RESTORE --> BUILD["Build Solution"]
        BUILD --> TEST["Run Tests"]
        TEST --> DEVELOP["Develop Features"]
        DEVELOP --> COMMIT["Commit Changes"]
    end
```

## Project Architecture

### Component Relationships

The codebase is organized into three main projects with distinct responsibilities:

```mermaid
classDiagram
    class "RePKG (Executable)" {
        Command-line parsing
        User interaction
        Program entry point
    }
    
    class "RePKG.Application" {
        Package/Texture processing
        Business logic
        File I/O operations
        Format conversions
    }
    
    class "RePKG.Core" {
        Data models
        Interfaces
        Constants
        Enumerations
    }
    
    class "RePKG.Tests" {
        Unit tests
        Integration tests
        Test data
    }
    
    "RePKG (Executable)" --> "RePKG.Application" : uses
    "RePKG.Application" --> "RePKG.Core" : uses
    "RePKG.Tests" --> "RePKG.Application" : tests
```

Sources: [RePKG/RePKG.csproj:10-13](), [RePKG.Application/RePKG.Application.csproj:8-10](), [RePKG.Tests/RePKG.Tests.csproj:14-16]()

## Testing Framework

The project uses NUnit for testing. Tests are organized in the `RePKG.Tests` project.

### Test Project Structure

```mermaid
graph TD
    subgraph "Test Organization"
        TESTS["RePKG.Tests"]
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        FIXTURES["Test Fixtures"]
        OUTPUT["Test Output"]
        TEXTURES["Test Textures"]
        
        TESTS --> UNIT
        TESTS --> INTEGRATION
        TESTS --> FIXTURES
        TESTS --> OUTPUT
        TESTS --> TEXTURES
    end
```

Sources: [RePKG.Tests/RePKG.Tests.csproj:9-11](), [.gitignore:7-9]()

### Running Tests

Tests can be run using:
- Visual Studio Test Explorer
- NUnit Console Runner
- `dotnet test` command

The test project is configured with special directories for test assets and outputs:
- `RePKG.Tests/TestTextures/` - Contains test texture files
- `RePKG.Tests/TestTexturesValidated/` - Contains reference files for validation
- `RePKG.Tests/Output/` - Contains test output files

These directories are excluded from source control in the `.gitignore` file.

Sources: [.gitignore:7-9]()

## Dependencies and Licensing

RePKG uses several third-party libraries, all included via NuGet packages. Below is a table of the main dependencies and their licenses:

| Library | Purpose | License |
|---------|---------|---------|
| CommandLineParser | Parsing command-line arguments | MIT |
| K4os.Compression.LZ4 | LZ4 compression/decompression | MIT |
| Newtonsoft.Json | JSON serialization/deserialization | MIT |
| SixLabors.ImageSharp | Image processing and conversion | Apache 2.0 |
| System.Drawing.Common | Graphics functionality | MIT |
| NUnit | Testing framework | MIT |

The full licensing information is available in the `THIRD-PARTY-NOTICES.txt` file included with the application.

```mermaid
flowchart TD
    subgraph "External Dependencies"
        REPKG["RePKG Executable"]
        APP["RePKG.Application"]
        TESTS["RePKG.Tests"]
        
        CMD["CommandLineParser"]
        LZ4["K4os.Compression.LZ4"]
        JSON["Newtonsoft.Json"]
        IMG["SixLabors.ImageSharp"]
        SYS["System.Drawing.Common"]
        NUNIT["NUnit"]
        
        REPKG --> CMD
        APP --> LZ4
        APP --> JSON
        APP --> IMG
        APP --> SYS
        TESTS --> NUNIT
    end
```

Sources: [RePKG/RePKG.csproj:15-17](), [RePKG.Application/RePKG.Application.csproj:12-17](), [RePKG.Tests/RePKG.Tests.csproj:8-12](), [THIRD-PARTY-NOTICES.txt:1-8]()

## Contributing Guidelines

### Coding Standards

When contributing to RePKG, follow these general guidelines:

1. Maintain the existing code style
2. Write unit tests for new functionality
3. Document public APIs
4. Include appropriate error handling

### Development Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "GitHub Repository"
    participant CI as "CI/CD Pipeline"
    
    Dev->>Dev: Fork repository
    Dev->>Dev: Create feature branch
    Dev->>Dev: Implement changes
    Dev->>Dev: Run tests locally
    Dev->>Repo: Create pull request
    Repo->>CI: Trigger CI tests
    CI->>Repo: Report test results
    Repo->>Dev: Request changes (if needed)
    Dev->>Repo: Address feedback
    Repo->>Repo: Merge changes
```

### Test Data Management

When adding new test cases:

1. Place test input files in `RePKG.Tests/TestTextures/`
2. Add validated output files to `RePKG.Tests/TestTexturesValidated/`
3. Update tests to use these files

All test output will be directed to `RePKG.Tests/Output/`, which is ignored by git.

Sources: [.gitignore:7-9]()

## Building and Packaging

The project is configured to target .NET Framework 4.7.2 for the executable and .NET Standard 2.0 for the libraries. This ensures compatibility with a wide range of systems and potential integrations with other tools.

Publishing the application can be done using standard .NET SDK commands:

```
dotnet publish -c Release
```

The `THIRD-PARTY-NOTICES.txt` file is automatically included in the published output.

Sources: [RePKG/RePKG.csproj:23-25]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Tests/RePKG.Tests.csproj](RePKG.Tests/RePKG.Tests.csproj)
- [RePKG.Tests/TexDecompressingTests.cs](RePKG.Tests/TexDecompressingTests.cs)
- [RePKG.Tests/TexWriterTests.cs](RePKG.Tests/TexWriterTests.cs)

</details>



## Purpose and Scope

This document describes the testing approach used in the RePKG project. It covers the structure of the testing framework, the methodologies employed, and the specific test cases implemented to validate the functionality of the RePKG texture processing system. The document focuses primarily on how textures of various formats are tested for correct reading, writing, and decompression.

For information about the texture data model being tested, see [Texture Data Model](#4.1). For details on the utility functions that support these tests, see [Utilities and Helpers](#5.2).

## Testing Framework Overview

The RePKG testing system is built using NUnit, a widely-used testing framework for .NET applications. The tests focus on validating the core functionality of the texture processing system, ensuring that textures can be correctly read, decompressed, converted, and written back without data loss.

```mermaid
graph TD
    subgraph "Testing Framework"
        NUnit["NUnit Test Framework"]
        TestAdapter["NUnit3TestAdapter"]
        TestSdk["Microsoft.NET.Test.Sdk"]
    end
    
    subgraph "Test Classes"
        TDT["TexDecompressingTests"]
        TWT["TexWriterTests"]
    end
    
    subgraph "Test Data"
        TestTextures["Test Textures Directory"]
        ValidatedData["Validated Data Directory"]
        OutputDir["Output Directory"]
    end
    
    subgraph "Components Under Test"
        TexReader["TexReader"]
        TexWriter["TexWriter"]
        TexConverter["TexToImageConverter"]
    end
    
    NUnit --> TDT
    NUnit --> TWT
    TestAdapter --> NUnit
    TestSdk --> TestAdapter
    
    TDT --> TestTextures
    TDT --> ValidatedData
    TDT --> OutputDir
    TWT --> TestTextures
    
    TDT --> TexReader
    TDT --> TexConverter
    TWT --> TexReader
    TWT --> TexWriter
```

*Test Framework Components Diagram*

Sources: [RePKG.Tests/RePKG.Tests.csproj:9-11](), [RePKG.Tests/TexDecompressingTests.cs:4-15](), [RePKG.Tests/TexWriterTests.cs:4-13]()

## Test Project Structure

The testing project is configured as a standard .NET test project targeting .NET Framework 4.7.2. It references the main RePKG.Application project and includes the necessary NUnit dependencies.

```mermaid
classDiagram
    class "RePKG.Tests" {
        +TexDecompressingTests
        +TexWriterTests
        +TestHelper
    }
    
    class "NUnit Dependencies" {
        +Microsoft.NET.Test.Sdk
        +NUnit
        +NUnit3TestAdapter
    }
    
    class "Project Configuration" {
        TargetFramework: net472
        IsPackable: false
        AllowUnsafeBlocks: true
    }
    
    "RePKG.Tests" --> "NUnit Dependencies": Uses
    "RePKG.Tests" --> "Project Configuration": Configured with
    "RePKG.Tests" --> "RePKG.Application": Tests
```

*Test Project Structure Diagram*

Sources: [RePKG.Tests/RePKG.Tests.csproj:1-17]()

## Test Data Organization

The test suite uses a structured approach for organizing test files and validation data:

| Directory | Purpose |
|-----------|---------|
| TestTextures | Contains source .tex files for testing different formats and versions |
| TestTexturesValidated | Contains validated byte outputs for comparison |
| Output | Destination for test-generated images and files |

Sources: [RePKG.Tests/TexDecompressingTests.cs:12-14](), [RePKG.Tests/TexDecompressingTests.cs:20-22]()

## Texture Decompression Testing

The `TexDecompressingTests` class validates that textures of various formats and versions can be correctly read and decompressed. It tests a comprehensive range of texture formats including DXT1, DXT3, DXT5, RGBA8888, and specialized formats like video textures and GIFs.

```mermaid
sequenceDiagram
    participant Test as "TexDecompressingTests"
    participant Reader as "TexReader"
    participant Converter as "TexToImageConverter"
    participant FileSystem as "File System"
    
    Test->>Reader: ReadFrom(texFile)
    Reader-->>Test: Return ITex object
    
    alt Validate Texture Flags
        Test->>Test: Assert flags match expected values
    end
    
    alt Validate Bytes
        Test->>FileSystem: Load validated bytes
        FileSystem-->>Test: Return reference bytes
        Test->>Test: Compare decompressed vs. reference
    else Save for Future Validation
        Test->>FileSystem: Save decompressed bytes
        Test->>Converter: ConvertToImage(tex)
        Converter-->>Test: Return converted image
        Test->>FileSystem: Save image file
    end
```

*Texture Decompression Test Flow Diagram*

Sources: [RePKG.Tests/TexDecompressingTests.cs:29-68](), [RePKG.Tests/TexDecompressingTests.cs:101-117]()

### Test Cases

The decompression tests cover various texture formats and versions, including:

1. Version 1 (V1) textures: DXT5, RGBA8888
2. Version 2 (V2) textures: DXT5, RGBA8888, R8, RG88, RGBA8888N, GIF
3. Version 3 (V3) textures: JPEG-compressed RGBA8888, DXT1, DXT3, DXT5, GIF, Video textures
4. Version 4 (V4) textures: PNG, DXT5, MP4

Each test case validates either:
- The decompressed byte pattern matches a known good reference
- The texture flags match expected values (for special formats like GIFs and video textures)

Sources: [RePKG.Tests/TexDecompressingTests.cs:30-46]()

## Texture Writing Tests

The `TexWriterTests` class validates that the `TexWriter` can correctly write texture data that can later be read back without data loss. This ensures the round-trip integrity of texture data processing.

```mermaid
flowchart TD
    subgraph "TexWriterTests"
        A["Set Up Test Environment"] --> B["Load Test Texture File"]
        B --> C["Read Texture with TexReader"]
        C --> D["Write Texture with TexWriter"]
        D --> E["Compare Original and Written Bytes"]
        E --> F{"Bytes Match?"}
        F -->|"Yes"| G["Test Passes"]
        F -->|"No"| H["Test Fails with Detailed Error"]
    end
    
    subgraph "Test Setup Components"
        TexReader["TexReader with:
        - TexHeaderReader
        - TexImageContainerReader
        - TexFrameInfoContainerReader
        - TexImageReader
        - TexMipmapDecompressor"]
        
        TexWriter["TexWriter.Default"]
    end
    
    A --> TexReader
    A --> TexWriter
```

*Texture Writer Test Flow Diagram*

Sources: [RePKG.Tests/TexWriterTests.cs:15-32](), [RePKG.Tests/TexWriterTests.cs:52-84]()

### Test Reader Configuration

For writing tests, the `TexReader` is configured to:
- Not decompress mipmap bytes (`DecompressMipmapBytes = false`)
- Read raw mipmap bytes (`ReadMipmapBytes = true`)

This ensures that byte-for-byte comparison can be performed without normalized processing.

Sources: [RePKG.Tests/TexWriterTests.cs:25-26]()

## Testing Methodology

The testing approach follows these key principles:

1. **Comprehensive Format Coverage**: Tests include all supported texture formats and versions
2. **Byte-level Validation**: Ensures exact binary compatibility for texture processing
3. **Flag Validation**: Verifies correct identification of special texture types (GIFs, videos)
4. **Round-trip Testing**: Validates that reading and writing operations preserve data integrity

```mermaid
graph TD
    subgraph "Testing Methodologies"
        BV["Byte Validation"]
        FV["Flag Validation"]
        RT["Round-trip Testing"]
        IC["Image Conversion"]
    end
    
    subgraph "Test Utilities"
        LTF["LoadTestFile()"]
        SVB["SaveValidatedBytes()"]
        VB["ValidateBytes()"]
        CTIAS["ConvertToImageAndSave()"]
    end
    
    BV --> VB
    FV --> VB
    RT --> LTF
    RT --> VB
    IC --> CTIAS
    
    VB --> LTF
    CTIAS --> LTF
```

*Testing Methodologies and Utilities Diagram*

Sources: [RePKG.Tests/TexDecompressingTests.cs:71-117](), [RePKG.Tests/TexWriterTests.cs:53-83]()

## Test Utilities

The test framework includes several utility methods to facilitate testing:

| Method | Purpose |
|--------|---------|
| `LoadTestFile(name)` | Loads a test texture file from the TestTextures directory |
| `SaveValidatedBytes(bytes, name)` | Saves validated bytes for future comparisons |
| `ValidateBytes(bytes, name)` | Compares decompressed bytes with known good reference |
| `ConvertToImageAndSave(tex, name)` | Converts a texture to an image and saves it to the output directory |

Sources: [RePKG.Tests/TexDecompressingTests.cs:71-117]()

## Running the Tests

The tests use standard NUnit conventions and can be run using:
- Visual Studio's Test Explorer
- NUnit Console Runner
- dotnet test command-line interface

Tests will report failures with detailed error messages indicating exactly where the data mismatch occurred, including the byte index and expected vs. actual values.

Sources: [RePKG.Tests/TexDecompressingTests.cs:112-116](), [RePKG.Tests/TexWriterTests.cs:79-83]()

## Future Test Development

The testing framework is designed to be extensible. When adding support for new texture formats or versions, corresponding test cases should be added to ensure compatibility.

Note: As indicated in the source code comments, V4 texture formats may have incomplete writing support, though reading functionality is fully tested.

Sources: [RePKG.Tests/TexWriterTests.cs:51]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Extensions.cs](RePKG.Application/Extensions.cs)
- [RePKG/Extensions.cs](RePKG/Extensions.cs)

</details>



This page documents the utility classes and extension methods that support the main functionality of RePKG. These utilities provide essential helper methods for file I/O operations, string manipulation, and command-line argument processing that are used throughout the codebase. For information about the main functionality these utilities support, see [Package Processing](#3) and [Texture Processing](#4).

## Overview of Utility Classes

The RePKG codebase includes several extension methods that enhance standard .NET classes with functionality specific to the needs of the application. These extensions are organized into two primary namespaces:

1. `RePKG.Application.Extensions` - Internal utilities focused on binary I/O operations
2. `RePKG.Extensions` - Public utilities for string manipulation and argument processing

```mermaid
classDiagram
    class "BinaryReader" {
        +ReadNString(int maxLength)
        +ReadStringI32Size(int maxLength)
    }
    
    class "BinaryWriter" {
        +WriteNString(string input)
        +WriteStringI32Size(string input)
    }
    
    class "String" {
        +Contains(string needle, StringComparison comparer)
        +GetSafeFilename()
        +SplitArguments()
    }
    
    note for BinaryReader "Defined in\nRePKG.Application"
    note for BinaryWriter "Defined in\nRePKG.Application"
    note for String "Defined in\nRePKG"
```

Sources: [RePKG.Application/Extensions.cs](), [RePKG/Extensions.cs]()

## Binary I/O Extensions

The `RePKG.Application` namespace contains extension methods for `BinaryReader` and `BinaryWriter` that streamline reading and writing string data in various formats. These methods are crucial for processing PKG and TEX files, which contain structured binary data.

### String Reading Extensions

```mermaid
flowchart TD
    subgraph "BinaryReader Extensions"
        A["ReadNString(int maxLength)"] --> B["Read null-terminated string"]
        C["ReadStringI32Size(int maxLength)"] --> D["Read string with length prefix"]
    end
    
    subgraph "Behavior"
        B --> E["Read chars until null or\nreach maxLength"]
        D --> F["Read int32 length prefix\nRead specified bytes\nConvert to UTF-8 string"]
    end
```

Sources: [RePKG.Application/Extensions.cs:9-49]()

The `BinaryReader` extensions provide two methods for reading strings from binary data:

1. **ReadNString** - Reads a null-terminated string (similar to C-style strings)
   - Optional parameter `maxLength` limits the maximum characters to read
   - Stops reading when either a null character is encountered or the maximum length is reached
   - Commonly used to read strings in PKG file headers

2. **ReadStringI32Size** - Reads a string prefixed with a 32-bit integer length
   - First reads a 32-bit integer that specifies the string length
   - Then reads that many bytes and converts them to a UTF-8 string
   - Provides bounds checking to prevent reading too much data

### String Writing Extensions

```mermaid
flowchart TD
    subgraph "BinaryWriter Extensions"
        A["WriteNString(string input)"] --> B["Write null-terminated string"]
        C["WriteStringI32Size(string input)"] --> D["Write string with length prefix"]
    end
    
    subgraph "Behavior"
        B --> E["Write string bytes\nAppend null byte"]
        D --> F["Write int32 length prefix\nWrite string bytes"]
    end
```

Sources: [RePKG.Application/Extensions.cs:25-58]()

The `BinaryWriter` extensions complement the reader methods:

1. **WriteNString** - Writes a string followed by a null terminator
   - Converts the string to UTF-8 bytes and writes them
   - Appends a null byte (0) at the end
   - Used when writing null-terminated strings to PKG files

2. **WriteStringI32Size** - Writes a string prefixed with its length
   - First writes the string length as a 32-bit integer
   - Then writes the string bytes in UTF-8 encoding
   - Used when the structure requires a length-prefixed string format

## String Handling Extensions

The `RePKG` namespace provides extension methods for the `string` class to help with common string operations needed throughout the application.

### String Operations Overview

| Method | Purpose | Description |
|--------|---------|-------------|
| `Contains(string needle, StringComparison comparer)` | Case-sensitive/insensitive search | Checks if a string contains another using specified comparison rules |
| `GetSafeFilename()` | File path sanitization | Removes invalid filename characters to create a valid file name |
| `SplitArguments()` | Command-line parsing | Splits a command line into individual arguments, handling quotes properly |

Sources: [RePKG/Extensions.cs:8-42]()

### Safe Filename Generation

The `GetSafeFilename()` extension method is particularly important for the extraction functionality, as it ensures that extracted file paths are valid for the current operating system.

```mermaid
flowchart LR
    A["Original Filename\n(May contain invalid chars)"] --> B["GetSafeFilename()"]
    B --> C["Replace invalid chars with '_'"]
    C --> D["Safe Filename\n(Valid for OS)"]
```

Sources: [RePKG/Extensions.cs:13-18]()

This method works by:
1. Splitting the input string on any characters that are invalid in file names (using `Path.GetInvalidFileNameChars()`)
2. Joining the resulting segments with underscores
3. Returning a valid filename string that preserves as much of the original name as possible

## Command Line Argument Handling

The `SplitArguments()` extension method provides robust command-line argument parsing functionality that supports both single and double quotes.

```mermaid
flowchart TD
    A["Command Line String"] --> B["SplitArguments()"]
    B --> C["Process char by char"]
    C --> D{"In quote?"}
    D -- Yes --> E["Replace quote with newline\nToggle quote state"]
    D -- No --> F{"Is space?"}
    F -- Yes --> G["Replace with newline"]
    F -- No --> H["Keep character"]
    E --> C
    G --> C
    H --> C
    C --> I["Split on newlines\nRemove empty entries"]
    I --> J["Array of arguments"]
```

Sources: [RePKG/Extensions.cs:20-42]()

This method handles:
- Single quotes (`'`) and double quotes (`"`)
- Nested quotes (quotes of one type inside another)
- Spaces inside quoted strings (preserved as part of the argument)
- Spaces outside quotes (used as argument separators)

The algorithm replaces quote characters and spaces with newlines according to specific rules, then splits the resulting string on newlines to produce the final array of arguments.

## Usage Patterns

The utility methods follow common patterns that make them easy to use throughout the codebase:

1. **Extension Method Pattern** - All utilities are implemented as extension methods, allowing them to be called as if they were instance methods on the extended types.

2. **Null Checking** - Methods that take reference type parameters perform null checks and throw appropriate exceptions with parameter names.

3. **Bounds Checking** - Methods that work with binary data include bounds checking to prevent buffer overflows or other memory issues.

```mermaid
sequenceDiagram
    participant PackageReader
    participant BinaryReader
    participant Extensions
    
    PackageReader->>BinaryReader: Create from file stream
    PackageReader->>BinaryReader: Read header magic
    BinaryReader->>Extensions: ReadNString()
    Extensions-->>BinaryReader: Magic string value
    PackageReader->>BinaryReader: Read entry count
    PackageReader->>BinaryReader: Read entry path
    BinaryReader->>Extensions: ReadStringI32Size()
    Extensions-->>BinaryReader: Entry path string
```

Sources: [RePKG.Application/Extensions.cs](), [RePKG/Extensions.cs]()

## Implementation Notes

Both extension classes follow similar patterns:

1. `RePKG.Application.Extensions` is marked as `internal`, limiting its visibility to within the assembly. This encapsulates the binary I/O operations within the application layer.

2. `RePKG.Extensions` is marked as `public`, making these utilities available to any code that references the RePKG assembly, including potential external consumers.

3. All methods include appropriate input validation and error handling to ensure robust operation.

These utilities serve as the foundation for the more complex operations performed by the package and texture processing components detailed in [Package Processing](#3) and [Texture Processing](#4).

---

# Page: Dependencies and Licensing

# Dependencies and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [RePKG.Application/RePKG.Application.csproj](RePKG.Application/RePKG.Application.csproj)
- [RePKG/RePKG.csproj](RePKG/RePKG.csproj)
- [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)

</details>



This document provides a comprehensive overview of the third-party dependencies used by the RePKG tool and their associated licensing information. It covers the external libraries that RePKG relies on for functionality such as command-line parsing, compression, image processing, and JSON serialization.

## Dependency Structure

The RePKG solution consists of multiple projects, each with its own dependencies. Understanding how these dependencies are organized is important for maintenance and future development.

### Project Dependencies Overview

```mermaid
graph TD
    subgraph "RePKG Projects"
        RePKG["RePKG.exe"]
        RePKGApp["RePKG.Application"]
        RePKGCore["RePKG.Core"]
    end
    
    subgraph "External Dependencies"
        CMD["CommandLineParser"]
        LZ4["K4os.Compression.LZ4"]
        JSON["Newtonsoft.Json"]
        IMGSHARP["SixLabors.ImageSharp"]
        SYSDRAW["System.Drawing.Common"]
        MSCSHARP["Microsoft.CSharp"]
    end
    
    RePKG --> RePKGApp
    RePKG --> RePKGCore
    RePKGApp --> RePKGCore
    
    RePKG --> CMD
    RePKG --> MSCSHARP
    RePKGApp --> LZ4
    RePKGApp --> JSON
    RePKGApp --> IMGSHARP
    RePKGApp --> SYSDRAW
```

Sources: [RePKG/RePKG.csproj:10-21](), [RePKG.Application/RePKG.Application.csproj:8-17]()

### Dependency Inclusion

The following diagram shows how dependencies are included in the build output:

```mermaid
flowchart TD
    subgraph "Build Process"
        NUGET["NuGet Package Restore"]
        COMPILE["Compilation"]
        PUBLISH["Publish/Package"]
    end
    
    subgraph "Output"
        DEPS["Dependency DLLs"]
        NOTICES["THIRD-PARTY-NOTICES.txt"]
        EXE["RePKG.exe"]
    end
    
    NUGET --> COMPILE
    COMPILE --> PUBLISH
    PUBLISH --> DEPS
    PUBLISH --> EXE
    
    NOTICES_SRC["THIRD-PARTY-NOTICES.txt\nSource"]
    NOTICES_SRC --> NOTICES
```

Sources: [RePKG/RePKG.csproj:23-25]()

## External Dependencies

RePKG relies on several external libraries to provide its functionality. These dependencies are managed through NuGet packages and are described below.

### Main Dependencies

| Library | Version | Purpose | License | Used By |
|---------|---------|---------|---------|---------|
| CommandLineParser | 2.9.1 | Provides command-line argument parsing | MIT | RePKG.exe |
| K4os.Compression.LZ4 | 1.3.8 | LZ4 compression algorithm for texture decompression | MIT | RePKG.Application |
| Newtonsoft.Json | 13.0.3 | JSON serialization/deserialization | MIT | RePKG.Application |
| SixLabors.ImageSharp | 2.1.9 | Image processing and conversion | Apache 2.0 | RePKG.Application |
| System.Drawing.Common | 9.0.0 | .NET drawing functionality | MIT | RePKG.Application |
| Microsoft.CSharp | - | Dynamic language runtime support | MIT | RePKG.exe |

Sources: [RePKG/RePKG.csproj:16-20](), [RePKG.Application/RePKG.Application.csproj:12-17]()

### Custom Code Inclusions

In addition to the NuGet packages, RePKG uses custom code for certain functionalities:

| Code | Purpose | License |
|------|---------|---------|
| DXT Decompression code by Xalcon | Texture decompression for DXT formats | MIT |

Sources: [THIRD-PARTY-NOTICES.txt:4-4](), [THIRD-PARTY-NOTICES.txt:37-58]()

## License Details

The following section provides detailed information about the licenses for each third-party dependency used in RePKG.

### License Types Overview

```mermaid
pie
    title "Distribution of License Types"
    "MIT" : 5
    "Apache 2.0" : 1
```

Sources: [THIRD-PARTY-NOTICES.txt:9-286]()

### License Management

RePKG includes a `THIRD-PARTY-NOTICES.txt` file that contains the full text of all licenses for the dependencies used. This file is copied to the output directory during the build process to ensure that the license information is always available alongside the executable.

```mermaid
graph LR
    subgraph "License Management"
        NOTICES["THIRD-PARTY-NOTICES.txt"]
        BUILD["Build Process"]
        OUTPUT["Output Directory"]
    end
    
    NOTICES --> BUILD
    BUILD --> OUTPUT
```

Sources: [RePKG/RePKG.csproj:23-25](), [THIRD-PARTY-NOTICES.txt:1-286]()

## License Compliance

When using or contributing to RePKG, it's important to understand the license requirements of its dependencies:

1. **MIT Licensed components** (CommandLineParser, DXT Decompression code, K4os.Compression.LZ4, Newtonsoft.Json, System.Drawing.Common):
   - Require attribution in the form of the copyright notice
   - Allow for use, modification, and distribution
   - Include disclaimers of warranty and liability

2. **Apache 2.0 Licensed components** (SixLabors.ImageSharp):
   - Require attribution and notices
   - Allow for use, modification, and distribution
   - Include patent grants
   - Require identification of changes to original files
   - Include disclaimers of warranty and liability

## Dependency Usage in Project Modules

Understanding which project modules depend on which external libraries helps with maintenance and potential future refactoring.

| Project | External Dependencies | Internal Dependencies |
|---------|----------------------|----------------------|
| RePKG.exe | CommandLineParser, Microsoft.CSharp | RePKG.Application, RePKG.Core |
| RePKG.Application | K4os.Compression.LZ4, Newtonsoft.Json, SixLabors.ImageSharp, System.Drawing.Common | RePKG.Core |
| RePKG.Core | None | None |

Sources: [RePKG/RePKG.csproj:10-21](), [RePKG.Application/RePKG.Application.csproj:8-17]()

## Third-Party Dependency Versions and Updates

The project uses specific versions of dependencies to ensure stability. For maintenance purposes, it's important to periodically check for updates to these dependencies, especially for security patches.

Current dependency versions:
- CommandLineParser: 2.9.1
- K4os.Compression.LZ4: 1.3.8
- Newtonsoft.Json: 13.0.3
- SixLabors.ImageSharp: 2.1.9
- System.Drawing.Common: 9.0.0

Sources: [RePKG/RePKG.csproj:16-16](), [RePKG.Application/RePKG.Application.csproj:13-16]()

## Conclusion

RePKG relies on a small set of well-established third-party libraries to provide its functionality. All dependencies are properly documented and licensed under permissive open-source licenses (MIT and Apache 2.0), which allow for use, modification, and distribution of the software.

The `THIRD-PARTY-NOTICES.txt` file contains the full text of all licenses and is included in the build output, ensuring that license information is always available to users of the software.