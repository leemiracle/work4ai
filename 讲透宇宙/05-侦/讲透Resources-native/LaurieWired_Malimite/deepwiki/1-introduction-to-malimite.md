<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 1 Introduction to Malimite · fetched 2026-11-16 -->

# Introduction to Malimite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/malimite_features_github.png](media/malimite_features_github.png)
- [media/malimite_logo.png](media/malimite_logo.png)
- [src/main/java/com/lauriewired/malimite/Malimite.java](src/main/java/com/lauriewired/malimite/Malimite.java)

</details>



Malimite is an iOS and macOS decompiler designed to help researchers analyze and decode IPA files and Application Bundles. Built on top of Ghidra, it provides specialized support for Swift, Objective-C, and Apple resources, offering an integrated environment for mobile application reverse engineering.

This page provides an overview of the Malimite system, its architecture, and core components. For detailed installation instructions, see [Installation Guide](#1.1). To get started with basic usage, see [Getting Started](#1.2).

## Purpose and Target Audience

Malimite aims to simplify the complex process of iOS/macOS application analysis by combining Ghidra's powerful decompilation capabilities with specialized features for Apple platforms. The tool is designed for:

- Security researchers analyzing iOS/macOS applications
- Mobile application developers debugging third-party code
- Reverse engineers studying application behavior
- Malware analysts examining suspicious iOS applications

## Key Features

Malimite offers several advantages over general-purpose decompilers:

| Feature | Description |
|---------|-------------|
| Multi-Platform | Runs on Mac, Windows, and Linux [README.md:20-21]() |
| Native IPA/Bundle Support | Direct loading of iOS app packages without manual extraction [README.md:22]() |
| Resource Decoding | Auto-decodes iOS resources including strings and assets [README.md:23]() |
| Library Filtering | Avoids decompiling standard library code to focus on app logic [README.md:24]() |
| Swift Reconstruction | Specialized handling for reconstructing Swift classes [README.md:25]() |
| AI Assistance | Built-in LLM method translation and analysis [README.md:26]() |

Sources: [README.md:10-26]()

## System Architecture Overview

Malimite follows a layered architecture with UI components at the top, processing components in the middle, and data storage at the bottom.

### Core System Architecture

```mermaid
graph TD
    User(["User"]) --> Malimite["class Malimite"]
    
    subgraph "UI Layer"
        Malimite --> AnalysisWindow["class AnalysisWindow"]
        AnalysisWindow --> ApplicationMenu["class ApplicationMenu"]
        AnalysisWindow --> SelectFile["class SelectFile (Tabs)"]
        AnalysisWindow --> SearchResultsDialog["class SearchResultsDialog"]
        AnalysisWindow --> ReferencesDialog["class ReferencesDialog"]
        Malimite --> PreferencesDialog["class PreferencesDialog"]
    end
    
    subgraph "Processing Layer"
        AnalysisWindow --> DynamicDecompile["class DynamicDecompile"]
        DynamicDecompile --> DecompilerBridge["DecompilerBridge (Ghidra)"]
        DynamicDecompile --> SyntaxParser["class SyntaxParser (ANTLR)"]
        AnalysisWindow --> FileProcessing["class FileProcessing"]
        FileProcessing --> PlistUtils["class PlistUtils"]
        FileProcessing --> MobileProvision["class MobileProvision"]
    end
    
    subgraph "Data Layer"
        DynamicDecompile --> SQLiteDBHandler["class SQLiteDBHandler"]
        SyntaxParser --> SQLiteDBHandler
        AnalysisWindow --> SQLiteDBHandler
    end
    
    subgraph "Configuration"
        Malimite --> Config["class Config"]
        PreferencesDialog --> Config
    end
    
    subgraph "AI Integration"
        AnalysisWindow --> AIBackend["class AIBackend"]
        AIBackend --> KeyEncryption["class KeyEncryption"]
    end
```

The main application entry point is the `Malimite` class, which initializes the UI and configuration [src/main/java/com/lauriewired/malimite/Malimite.java:31-55](). The `AnalysisWindow` serves as the central component, coordinating all analysis activities and user interactions [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java]().

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:31-95](), [src/main/java/com/lauriewired/malimite/configuration/Config.java:12-25]()

## Data Flow Architecture

The following diagram illustrates how data flows through the Malimite system, from input files to the user interface:

```mermaid
flowchart LR
    Input["Input Files\nIPA/APP Bundle"] --> FileProcessing["class FileProcessing"]
    FileProcessing --> |"getCFBundleExecutable"| Macho["Mach-O Executable"]
    FileProcessing --> |"PlistUtils.parse"| InfoPlist["Info.plist"]
    FileProcessing --> |"Resource Extraction"| Resources["Resources (.strings)"]
    
    Macho --> DynamicDecompile["class DynamicDecompile"]
    
    DynamicDecompile --> |"DecompilerBridge"| DecompiledCode["Decompiled C/C++"]
    
    DecompiledCode --> SyntaxParser["class SyntaxParser"]
    SyntaxParser --> |"CrossReferenceVisitor"| CrossReferences["XREFs"]
    
    DecompiledCode --> SQLiteDB[("SQLite: malimite.db")]
    CrossReferences --> SQLiteDB
    Resources --> SQLiteDB
    
    SQLiteDB --> AnalysisWindow["class AnalysisWindow"]
    AnalysisWindow --> |"Prompt Construction"| AIBackend["class AIBackend"]
    AIBackend --> |"Function Assist"| AnalysisWindow
```

When a file is loaded into Malimite, it goes through the following process:
1. `FileProcessing` extracts the Mach-O executable, parses `Info.plist`, and extracts resources [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:12-40]().
2. The Mach-O executable is processed by `DynamicDecompile` via the `DecompilerBridge` to interface with Ghidra [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java]().
3. Decompiled code is parsed by `SyntaxParser` to extract cross-references and structure [src/main/java/com/lauriewired/malimite/decompile/SyntaxParser.java]().
4. All data is stored in a SQLite database via `SQLiteDBHandler` for efficient querying [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java]().
5. The `AnalysisWindow` presents the information to the user using `RSyntaxTextArea` for code display [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:130-150]().

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:136-294](), [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:12-40]()

## Core Components

### Main Application

The `Malimite` class serves as the entry point for the application, handling initial setup and configuration loading [src/main/java/com/lauriewired/malimite/Malimite.java:34-55](). Key responsibilities include:

- Initializing the `Config` system [src/main/java/com/lauriewired/malimite/Malimite.java:36]()
- Setting up platform-specific properties for macOS [src/main/java/com/lauriewired/malimite/Malimite.java:39-43]()
- Configuring the application theme using `FlatLaf` [src/main/java/com/lauriewired/malimite/Malimite.java:46-52]()
- Creating the main `JFrame` and UI components [src/main/java/com/lauriewired/malimite/Malimite.java:57-97]()

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:31-55]()

### User Interface Components

The main UI consists of several key components:

- **AnalysisWindow**: The primary container for the decompilation interface [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java]().
- **File Tree**: Navigates classes and files extracted from the binary.
- **RSyntaxTextArea**: Provides the code view with custom highlighting via `SyntaxHighlighter` [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java]().
- **Function Assist**: A panel for AI-driven code analysis [src/main/java/com/lauriewired/malimite/ui/FunctionAssistPanel.java]().

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:137-233](), [src/main/java/com/lauriewired/malimite/ui/SyntaxHighlighter.java:1-20]()

### File Processing System

Malimite handles various file types including IPA packages, APP bundles, and Mach-O executables. The `FileProcessing` utility determines the file type and initiates the appropriate processing flow [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:42-100]().

Key components in the file processing system:
- **Macho Handler**: Processes macOS/iOS executables and handles architecture slices.
- **PlistUtils**: Extracts application metadata from `Info.plist` [src/main/java/com/lauriewired/malimite/utils/PlistUtils.java]().
- **Resource Parser**: Processes application resources like `.strings` files.

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:264-294](), [src/main/java/com/lauriewired/malimite/utils/FileProcessing.java:12-40]()

### Decompilation System

The decompilation system is centered around Ghidra integration via `DynamicDecompile` [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java](). Malimite initiates Ghidra projects, runs specialized scripts like `DumpClassData.java` to extract information, and parses the decompiled output.

When analyzing applications, Malimite requires a valid path to Ghidra, which can be configured in the `PreferencesDialog` [src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java]().

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:265-279](), [src/main/java/com/lauriewired/malimite/decompile/DynamicDecompile.java:15-50]()

### Database System

Malimite uses a SQLite database to store all analysis information via `SQLiteDBHandler` [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java](). The database schema includes tables for:

| Table | Purpose |
|-------|---------|
| `CLASSES` | Stores class definitions and relationships |
| `FUNCTIONS` | Contains decompiled function code and metadata |
| `FUNCTION_REFERENCES` | Tracks cross-references between functions |
| `MACHO_STRINGS` | Contains strings extracted from the Mach-O binary |

Sources: [src/main/java/com/lauriewired/malimite/database/SQLiteDBHandler.java:50-150]()

### AI Integration

Malimite includes integration with AI language models to assist with code understanding via `AIBackend` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](). The AI backend can connect to OpenAI, Claude, or local models (Ollama/LM Studio).

AI capabilities include:
- Code summarization and translation.
- Vulnerability detection.
- Automatic fixing of decompilation artifacts.

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:20-60](), [src/main/java/com/lauriewired/malimite/ui/FunctionAssistPanel.java:10-40]()

## Getting Started

To begin using Malimite, you need to:

1. Install the application (see [Installation Guide](#1.1)).
2. Configure the Ghidra path in `PreferencesDialog` [src/main/java/com/lauriewired/malimite/ui/PreferencesDialog.java:45-70]().
3. Open an IPA file or Application Bundle.
4. Initiate analysis by clicking the "Analyze File" button [src/main/java/com/lauriewired/malimite/Malimite.java:165]().

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:137-233]()

## Related Wiki Pages

For more detailed information about specific aspects of Malimite, refer to these wiki pages:

- [Installation Guide](#1.1) - Detailed instructions for installing on different platforms.
- [Getting Started](#1.2) - Basic operations and UI navigation.
- [User Interface Guide](#2) - Comprehensive explanation of UI components.
- [Decompilation System](#3) - How Malimite decompiles iOS and macOS applications.
- [AI-Assisted Analysis](#5) - Using AI features for code analysis.

---

