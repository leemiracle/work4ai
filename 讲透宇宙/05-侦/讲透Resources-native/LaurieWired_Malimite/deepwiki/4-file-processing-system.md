<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 4 File Processing System · fetched 2026-11-16 -->

# File Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/files/InfoPlist.java](src/main/java/com/lauriewired/malimite/files/InfoPlist.java)
- [src/main/java/com/lauriewired/malimite/files/Macho.java](src/main/java/com/lauriewired/malimite/files/Macho.java)
- [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java](src/main/java/com/lauriewired/malimite/utils/FileProcessing.java)

</details>



## Purpose and Scope

The File Processing System in Malimite is responsible for handling, extracting, and processing various file types used in iOS and macOS applications. This system performs the critical first steps in the analysis pipeline, converting raw input files into structured projects that can be decompiled and analyzed.

This document explains how Malimite processes input files, extracts executables and resources, creates project structures, and prepares files for further analysis. For details on how iOS application structures are analyzed, see [iOS App Structure Analysis](#4.1). For information on resource parsing, see [Resource Parsing](#4.2).

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:32-166]()

## System Overview

The File Processing system serves as the entry point for all file analysis in Malimite. It handles different types of input files, extracts relevant components, manages project directories, and prepares files for decompilation.

```mermaid
flowchart TD
    InputFile["Input File"]
    ProjectDir["Project Directory"]
    ConfigFile["project.json"]
    
    subgraph "FileProcessing"
        direction TB
        FileTypeDetection["isArchiveFile()"]
        ArchiveExtraction["unzipExecutable()"]
        ProjectManagement["openProject()"]
        ConfigManagement["saveProjectConfig()"]
    end
    
    Macho["Macho Analysis"]
    GhidraDecompile["Ghidra Decompilation"]
    
    InputFile --> FileTypeDetection
    FileTypeDetection --> |"Archive (.ipa, .zip)"| ArchiveExtraction
    FileTypeDetection --> |"Directory (.app)"| ProjectManagement
    FileTypeDetection --> |"Binary (Mach-O)"| ProjectManagement
    ArchiveExtraction --> ProjectManagement
    ProjectManagement --> ProjectDir
    ProjectManagement --> ConfigManagement
    ConfigManagement --> ConfigFile
    ProjectDir --> Macho
    Macho --> GhidraDecompile
```

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:214-221](), [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:138-200]()

## File Type Processing

The File Processing System handles different types of files that contain iOS and macOS applications or components. The system identifies file types and processes them accordingly.

### Supported File Types

```mermaid
classDiagram
    class "File Types" {
        Archives
        Directories
        Binaries
    }
    
    class "Archives" {
        .ipa (iOS App Archive)
        .zip
        .tar
        .gz
        .7z
    }
    
    class "Directories" {
        .app (Application Bundle)
        Regular directories
    }
    
    class "Binaries" {
        Mach-O (Single Architecture)
        Universal Binary (Fat Binary)
    }
    
    "File Types" --> "Archives"
    "File Types" --> "Directories"
    "File Types" --> "Binaries"
```

The `isArchiveFile()` method determines if a file is an archive by examining its extension:

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:214-221]()

### Archive Extraction Process

For archive files like IPAs (iOS application archives), the system extracts the Mach-O executable and other necessary components.

```mermaid
sequenceDiagram
    participant InputFile as "Input File (.ipa)"
    participant FP as "FileProcessing"
    participant ZipStream as "ZipInputStream"
    participant ProjectDir as "Project Directory"
    
    InputFile ->> FP: openProject()
    FP ->> ProjectDir: Create project directory
    FP ->> ZipStream: Open archive
    loop For each entry
        ZipStream ->> FP: getNextEntry()
        FP ->> FP: Check if entry ends with executableName
        alt Is executable
            FP ->> FP: extractFile()
            FP ->> ProjectDir: Write binary
        end
    end
    FP ->> ProjectDir: saveProjectConfig()
```

The key methods involved in archive extraction:
- `unzipExecutable()`: Extracts a specific executable from a zip archive [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:49-68]()
- `extractFile()`: Helper method to extract a file from a zip stream using a `BufferedOutputStream` [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:70-78]()
- `readContentFromZip()`: Reads content from a specific entry in a zip file into a byte array [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:80-99]()

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:49-99](), [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:138-200]()

## Project Management

When processing files, Malimite creates a project directory structure to organize extracted files and analysis results.

### Project Directory Structure

```mermaid
graph TD
    ProjectDir["ProjectName_malimite/"]
    Executable["Executable binary"]
    ProjectConfig["project.json"]
    
    ProjectDir --> Executable
    ProjectDir --> ProjectConfig
```

The project name is derived from the input file name, with `_malimite` appended [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:128-129](). This directory contains the extracted executable and configuration files.

### Project Configuration

The system maintains a project configuration file (`project.json`) that contains metadata about the analyzed file. This is handled by the `Project` class [src/main/java/com/lauriewired/malimite/configuration/Project.java]().

```mermaid
classDiagram
    class "Project" {
        String fileName
        String filePath
        long size
        boolean isMachO
        boolean isSwift
        String fileType
    }
    
    class "Macho" {
        boolean isUniversal
        boolean isSwift
        List cpuTypes
        List offsets
    }
    
    "Project" ..> "Macho" : Information extracted from
```

The `openProject()` method creates a new project directory or reopens an existing one, and the `saveProjectConfig()` method writes the project configuration to disk [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:138-200]().

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:138-200](), [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:292-305]()

## File Info Management

The system provides functionality to update and manage file information, especially for Mach-O binaries.

```mermaid
flowchart TD
    File["Input File"] --> UpdateFileInfo["updateFileInfo()"]
    Macho["Macho Class"] --> UpdateFileInfo
    UpdateFileInfo --> Project["Project Object"]
    Project --> |"saveProjectConfig()"| ProjectJson["project.json"]
```

The `updateFileInfo()` method examines the input file and updates the project with:
- Basic file properties (name, path, size)
- Mach-O specific information via the `Macho` class [src/main/java/com/lauriewired/malimite/files/Macho.java:15-43]()
- File type identification (Universal Binary vs. Single Architecture)
- Swift detection via `detectSwift()` [src/main/java/com/lauriewired/malimite/files/Macho.java:148-165]()

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:232-266](), [src/main/java/com/lauriewired/malimite/files/Macho.java:113-146]()

## Integration with UI Components

The File Processing System integrates with the UI by providing functionality to update UI components with file information.

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant FP as "FileProcessing"
    participant DB as "SQLiteDBHandler"
    
    UI ->> FP: updateFunctionList()
    FP ->> DB: getAllClassesAndFunctions()
    DB -->> FP: Return function list
    FP ->> UI: setListData()
```

The `updateFunctionList()` method updates a UI panel with functions from a selected class, retrieving the data from the SQLite database [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:268-290]().

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:268-290]()

## Detailed Processing Flow

This diagram illustrates the complete file processing workflow from input file to project setup.

```mermaid
flowchart TD
    InputFile["Input File"] --> FileTypeCheck{"isArchiveFile()"}
    
    FileTypeCheck -->|"Archive (.ipa, .zip)"| ExtractArchive["unzipExecutable()"]
    FileTypeCheck -->|"Directory/App Bundle"| FindExecutable["InfoPlist.getExecutableName()"]
    FileTypeCheck -->|"Mach-O Binary"| CreateProject["openProject()"]
    
    ExtractArchive --> CreateProject
    FindExecutable --> CreateProject
    
    CreateProject --> ProjectDir["mkdir()"]
    ProjectDir --> SaveConfig["saveProjectConfig()"]
    SaveConfig --> MachoAnalysis["Macho.processMacho()"]
    
    MachoAnalysis --> CheckUniversal{"isUniversal"}
    CheckUniversal -->|"Yes"| ArchSelect["processUniversalMacho()"]
    CheckUniversal -->|"No"| SingleArch["detectSwift()"]
    
    ArchSelect --> ExtractSlice["extractSlice()"]
    ExtractSlice --> PrepareDecompile["Ghidra Integration"]
    SingleArch --> PrepareDecompile
```

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:138-200](), [src/main/java/com/lauriewired/malimite/files/Macho.java:45-51](), [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:19-49]()

## Key Classes and Dependencies

The File Processing System relies on several other components and classes:

| Class | Role |
|-------|------|
| `FileProcessing` | Orchestrates file extraction, project creation, and UI updates. |
| `Macho` | Parses Mach-O headers, detects Swift, and handles universal binary slicing. |
| `InfoPlist` | Parses `Info.plist` to identify the bundle executable and identifier. |
| `Project` | Data model for project-specific metadata stored in `project.json`. |
| `SQLiteDBHandler` | Provides the data source for function and class lists during processing. |

Sources: [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:24-32](), [src/main/java/com/lauriewired/malimite/files/Macho.java:15-31](), [src/main/java/com/lauriewired/malimite/files/InfoPlist.java:15-18]()

## Summary

The File Processing System in Malimite serves as the foundation for all file analysis operations. It handles the initial processing of input files, extracting executables from archives, creating project structures, and preparing files for decompilation and analysis. This system supports various file formats common in iOS and macOS development, including IPAs, app bundles, and Mach-O binaries.

The system integrates with other components such as the `Macho` analysis system, `SQLiteDBHandler`, and UI components to provide a seamless analysis experience. By properly extracting and organizing application components, it enables deeper analysis of the application structure, code, and resources in subsequent processing steps. For more specific details on these steps, refer to [iOS App Structure Analysis](#4.1) and [Resource Parsing](#4.2).

---

